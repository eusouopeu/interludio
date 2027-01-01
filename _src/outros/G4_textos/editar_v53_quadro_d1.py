"""
Quadro D1 (Apêndice D) do TCC_luderia_v53.docx, 12/12/2026, a pedido do autor:
- sai a coluna "Pergunta" e entra "Seção", com link para a seção que detalha a decisão;
- entram as decisões dos quadros de decisões dos caps. 5 a 10 (Quadros 6, 8, 10, 15, 18 e 20) que
  ainda não estavam na matriz; os quadros dos capítulos continuam no texto por enquanto;
- linhas ordenadas pela seção, na ordem do plano.

Uso: python3 _src/outros/G4_textos/editar_v53_quadro_d1.py
"""
import copy
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_comentarios_autor import DOCX, q, texto, trocar  # noqa: E402

LARGURAS = [1700, 3300, 1900, 1171, 1000]  # Decisão, Dado usado, Fonte, Código(s), Seção (total 9.071)
CAB = ["Decisão", "Dado usado (premissas)", "Fonte", "Código(s)", "Seção"]

# Decisão, dado usado, fonte, código, seção
LINHAS = [
    ("Preço do jogo", "Preço como maior preocupação de 57% dos jogadores", "Figueiredo e Mantovani (2022)", "N4", "5.1"),
    ("Receita em A&B", "Peso da alimentação e das bebidas fora do lar na despesa das famílias; cardápios dos concorrentes",
     "POF (B4); B1", "N2 + N3", "5.2"),
    ("Música", "Retribuição ao ECAD pela execução pública", "Lei n. 9.610/1998", "N1", "5.2"),
    ("Shopping e estação", "Avaliações das casas com e sem shopping ou estação a até 1.000 m (Mann-Whitney)", "B1", "N3", "5.4.2"),
    ("Entrada no mercado", "Luderias por habitante nas 15 metrópoles", "B1; IBGE (B4)", "N3 + N2", "5.5"),
    ("Posicionamento", "Temas elogiados e criticados nas avaliações; grade ERRC", "B2", "N3", "6.1"),
    None,  # Modelo de cobrança (linha atual)
    None,  # Taxa de entrada
    None,  # Consumo
    None,  # Bairro
    None,  # Ponto
    ("Marketing", "Nota e crítica ao atendimento medianas dos concorrentes; orçamento mensal", "B2; autor", "N3 + N6", "6.5"),
    None,  # Demanda
    None,  # Dias comuns
    ("Imóvel", "Uso da capacidade diária do salão no cenário provável", "B3; autor", "N5 + N6", "7.1"),
    None,  # Mesas e grupo
    None,  # Horário
    None,  # Equipe
    ("Indicadores mensais", "Ocupação no pico, jogos pedidos, CMV e permanência", "Caixa e site de recomendação", "N6", "7.5"),
    None,  # Acervo inicial
    ("Conservação do acervo", "Sleeves e reposição de 10% do acervo por ano (C13)", "autor", "N6", "7.6"),
    ("Cronograma", "Dependência entre as etapas da implantação (Quadro 14)", "autor", "N6", "7.7"),
    ("Tipo societário", "Separação do patrimônio e responsabilidade limitada às quotas", "Código Civil", "N1", "8.1"),
    None,  # Regime tributário
    ("Contrato de locação", "Zona do ponto na LOUOS como condição do alvará", "LOUOS de Salvador", "N1", "8.2"),
    ("Marca", "Registro no INPI, classes 41 e 43", "Lei n. 9.279/1996", "N1", "8.3"),
    None,  # Custo das mercadorias
    None,  # Taxa de desconto
    None,  # Investimento
    ("Viabilidade", "VPL, TIR e payback do modelo (Tabela 13)", "Premissas do Apêndice E", "N1 a N6", "9.4"),
    ("Risco", "10 mil sorteios entre o pessimista e o otimista (Tabela G1)", "Premissas do Apêndice E", "N6", "9.4"),
    ("Premissas críticas", "Ruptura do fluxo no pico (R01) e do ticket médio (R04) (Tabela 15)", "B3; B1", "N5 + N3", "9.5"),
    ("Limiar de perdas", "VPL no pessimista com e sem os gatilhos de contingência", "autor", "N6", "10.2"),
    ("Validações prévias", "Aluguel diante da ruptura; curva de pico, gasto declarado e fluxo da São Jogue",
     "B5; B1; B3", "N2 + N3 + N5", "10.4"),
    ("Expansão", "Etapas com limites medidos por 3 meses seguidos (Quadro 23)", "autor", "N6", "10.4"),
    ("Contingência", "Gatilhos em ordem de análise (Quadro 24)", "autor", "N6", "10.4"),
]
# seção das linhas que já estavam na matriz, na ordem dos None acima
ATUAIS = [("Modelo de cobrança", "6.3"), ("Taxa de entrada", "6.3"), ("Consumo", "6.3"), ("Bairro", "6.4"),
          ("Ponto", "6.4"), ("Demanda", "6.6"), ("Dias comuns", "6.6"), ("Mesas e grupo", "7.1"), ("Horário", "7.2"),
          ("Equipe", "7.3"), ("Acervo inicial", "7.6"), ("Regime tributário", "8.1"), ("Custo das mercadorias", "9.1"),
          ("Taxa de desconto", "9.1"), ("Investimento", "9.2")]


def celula(tc, valor, link=None):
    """Põe o texto no 1º run da célula; com link, embrulha o run num hyperlink para a seção."""
    p = tc.find(q("p"))
    runs = p.findall(q("r")) + [r for h in p.findall(q("hyperlink")) for r in h.findall(q("r"))]
    modelo = copy.deepcopy(runs[0])
    for el in list(p):
        if el.tag in (q("r"), q("hyperlink")):
            p.remove(el)
    partes = re.split(r"( e )", valor) if link else [valor]
    for parte in partes:
        r = copy.deepcopy(modelo)
        for t in r.findall(q("t")):
            r.remove(t)
        t = etree.SubElement(r, q("t"))
        t.text = parte
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        if link and parte != " e ":
            h = etree.SubElement(p, q("hyperlink"))
            h.set(q("anchor"), "_Secao_" + parte.replace(".", "_"))
            h.append(r)
        else:
            p.append(r)


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    els = list(corpo)
    i = next(k for k, e in enumerate(els) if e.tag == q("p") and texto(e) == "Quadro D1 – Matriz de evidências"
             and els[k + 1].tag == q("tbl"))
    tb = els[i + 1]
    trs = tb.findall(q("tr"))
    cab, corpo_l = trs[0], trs[1:]
    atuais = {texto(tr.findall(q("tc"))[0]): tr for tr in corpo_l}
    assert set(atuais) == {n for n, _ in ATUAIS}, set(atuais) ^ {n for n, _ in ATUAIS}
    fills = [tr.findall(q("tc"))[0].find(q("tcPr")).find(q("shd")).get(q("fill")) for tr in corpo_l[:2]]

    def remodelar(tr):
        """5 colunas antigas → nova ordem: tira Pergunta e acrescenta Seção depois de Código(s)."""
        tcs = tr.findall(q("tc"))
        tr.remove(tcs[1])
        novo = copy.deepcopy(tcs[4])
        tcs[4].addnext(novo)
        # borda da direita só na última célula
        b = tcs[4].find(q("tcPr")).find(q("tcBorders"))
        for e in list(b):
            b.remove(e)
        for tc, w in zip(tr.findall(q("tc")), LARGURAS):
            tc.find(q("tcPr")).find(q("tcW")).set(q("w"), str(w))
        return tr

    remodelar(cab)
    for k, v in enumerate(CAB):
        celula(cab.findall(q("tc"))[k], v)
    modelo = copy.deepcopy(corpo_l[0])
    for tr in corpo_l:
        tb.remove(tr)
    it = iter(ATUAIS)
    for n, linha in enumerate(LINHAS):
        if linha is None:
            nome, sec = next(it)
            tr = remodelar(atuais[nome])
            vals = [texto(tc) for tc in tr.findall(q("tc"))][:4] + [sec]
        else:
            tr = remodelar(copy.deepcopy(modelo))
            vals = list(linha)
        for k, (tc, v) in enumerate(zip(tr.findall(q("tc")), vals)):
            celula(tc, v, link=(k == 4))
            tc.find(q("tcPr")).find(q("shd")).set(q("fill"), fills[n % 2])
            jc = tc.find(q("p")).find(q("pPr")).find(q("jc"))
            jc.set(q("val"), "center" if k >= 3 else "start")
        tb.append(tr)
    grade = tb.find(q("tblGrid"))
    for g in list(grade):
        grade.remove(g)
    for w in LARGURAS:
        etree.SubElement(grade, q("gridCol")).set(q("w"), str(w))
    # parágrafo de abertura do apêndice
    intro = next(p for p in corpo.iter(q("p")) if texto(p).startswith("A matriz liga cada decisão do plano"))
    trocar(intro, "A matriz liga cada decisão do plano à pergunta que ela responde, ao dado usado, à fonte e ao código do "
                  "tipo de evidência (N1–N6; Quadro 2).",
           "A matriz liga cada decisão do plano ao dado usado, à fonte, ao código do tipo de evidência (N1–N6; Quadro 2) "
           "e à seção em que ela é detalhada.")
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp")
    with zipfile.ZipFile(DOCX) as zi, zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            zo.writestr(item, arq.read_bytes() if item.filename == "word/document.xml" else zi.read(item))
    saida.replace(DOCX)
    shutil.rmtree(tmp)
    print(f"Quadro D1: {len(LINHAS)} decisões")


if __name__ == "__main__":
    main()
