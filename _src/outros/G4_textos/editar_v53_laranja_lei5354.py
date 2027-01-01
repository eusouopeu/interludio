"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho), 12/12/2026:
- Lei municipal n. 5.354/1998 (sons urbanos) ligada ao PDF da Sedur nos Quadros 8 e 13 e na referência, que ganha
  a data (28 de janeiro de 1998) e o "Disponível em"; PDF conferido em 12/12/2026 (art. 6º, Alvará de Autorização
  para Utilização Sonora, é o que o Quadro 13 cita);
- trechos que soam estranhos nos caps. 9 a 11 e nos apêndices (lista da sessão de 12/12/2026) pintados de laranja
  para o autor decidir; nenhuma palavra muda.

Roda depois de editar_v53_avaliacoes_200.py.

Uso: python3 _src/outros/G4_textos/editar_v53_laranja_lei5354.py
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
from editar_v53_auditorias import DOCX, XML_SPACE, paragrafo, trocar_vermelho  # noqa: E402
from editar_v53_quadros_links import HL_TYPE, PR, R, dividir_e_ligar, em_link, q, texto  # noqa: E402

LARANJA = "FF8C00"
URL_5354 = "https://sedur.salvador.ba.gov.br/images/arquivos_processos/2014/11/lei5354_1998.pdf"

# (trecho que identifica o parágrafo, trecho a pintar); o trecho tem de existir uma vez só no parágrafo
LARANJAS = [
    # cap. 9
    ("Para o fluxo no pico (R01)", "o pessimista, ao valor mínimo (63% do provável), e o otimista, ao valor máximo "
     "(79% a mais do que a média)"),
    ("O custo das mercadorias vendidas (CMV)", "O custo das mercadorias vendidas (CMV), dos ingredientes e das "
     "bebidas que a casa revende, vem da PAS"),
    ("O spread sai da taxa", "O spread sai da taxa, e o risco-país entra uma só vez"),
    ("foi de 3,89% em 2019", "foi de 3,89% em 2019 a 7,62% em 2026, ano em que a Selic meta está em 13,75%"),
    ("de R$ 11 mil a R$ 25 mil", "de R$ 11 mil a R$ 25 mil nos cenários pessimista e otimista, respectivamente"),
    ("O custo de oportunidade dela", "O custo de oportunidade dela também é baixo"),
    ("Os custos se dividem em dois tipos", "porque a área comporta as 8 mesas"),
    ("Os custos se dividem em dois tipos", "com remuneração de R$ 5,71 mil"),
    ("Os custos se dividem em dois tipos", "O A&B é a maior receita, com 74,08%, porque a taxa de entrada, de "
     "R$ 20,11 por pessoa na média da semana, é cerca de um quarto do ticket médio."),
    ("No ano 5 entra o valor residual", "já que a luderia não fecha no ano 6"),
    ("A faixa do Monte Carlo inclui", "A faixa do Monte Carlo inclui resultados negativos, o que torna demanda, "
     "ticket médio e aluguel determinantes para a decisão."),
    ("As três seguintes, com efeito de R$ 190 mil", "com efeito de R$ 190 mil"),
    ("ambas afetam a taxa de entrada", "ambas afetam a taxa de entrada e a receita de A&B"),
    ("abaixo dos 26,80% do consumo", "abaixo dos 26,80% do consumo de mercadorias no setor"),
    # cap. 10
    ("O capítulo parte do diagnóstico SWOT", "no plano de contingência e nos gatilhos de expansão e de contingência"),
    ("3,90 vezes a TMA", "3,90 vezes a TMA"),
    ("3,90 vezes a TMA", "A faixa da simulação conjunta e suas hipóteses são apresentadas uma única vez na seção 9.5."),
    ("Três premissas decidem a viabilidade", "Três premissas decidem a viabilidade"),
    ("sem contagem própria em Salvador (seção 11.3)", "(seção 11.3)"),
    ("O investimento depende de quatro validações", "O investimento depende de quatro validações."),
    ("O investimento depende de quatro validações", "confirmarem as premissas na altura do provável"),
    ("Abrir o acervo e a equipe em momentos distintos", "Abrir o acervo e a equipe em momentos distintos"),
    ("dá cobertura ao salão na capacidade prevista", "dá cobertura ao salão na capacidade prevista"),
    # cap. 11
    ("e essa viabilidade é do modelo", "e essa viabilidade é do modelo"),
    ("Todos os sete objetivos foram cumpridos", "Por isso, a proposta de valor da luderia é que o atendente sugira o "
     "jogo ao grupo e ensine as regras, num ponto entre os dez bairros de maior renda, com 8 mesas e 48 lugares."),
    ("Esse fluxo dimensionou a estrutura", "Esse fluxo dimensionou a estrutura operacional e jurídica"),
    ("testou cinco premissas críticas", "testou cinco premissas críticas"),
    ("testou cinco premissas críticas", "condicionam o investimento a duas validações prévias"),
    ("inviável de ser realizada", "inviável de ser realizada"),
    ("separam a viabilidade demonstrada", "a razão entre os dias comuns e os dias de pico nos horários de pico do "
     "Google Maps da São Jogue"),
    ("separam a viabilidade demonstrada", "separam a viabilidade demonstrada pelo modelo da confirmação empírica"),
    # apêndices
    ("somou candidatos e a região metropolitana de Campinas", "Uma segunda rodada de buscas somou candidatos e a "
     "região metropolitana de Campinas"),
    ("A busca cruzou 15 termos com 27 capitais", "15 termos com 27 capitais"),
    ("Dez aprovados não foram retornados", "60 Minutos Escape, Hamburgueria e Boardgames"),
    ("O observador fica sentado", "O observador fica sentado"),
    ("Os códigos não constituem uma escala", "Os códigos entre parênteses são as premissas do modelo financeiro, "
     "com faixa e justificativa no Apêndice E (Quadro D1)."),
    ("que a Figura E1 abre no celular", "que a Figura E1 abre no celular"),
    ("O kappa de Cohen agrupa os temas", "O kappa de Cohen agrupa os temas"),
    ("sem código herdado da grade", "dos 678 comentários da coleta de 16 de novembro sem código herdado da grade"),
    ("que só limitam o salão", "que só limitam o salão"),
    ("o aluguel por m² (C04) é o custo total", "o aluguel por m² (C04) é o custo total dividido pela área e por 1,143"),
]


def achar(corpo, chave):
    ps = [p for p in corpo.iter(q("p")) if chave in texto(p)]
    assert len(ps) == 1, (chave, len(ps))
    return ps[0]


def separar(t, a, b):
    """Isola t.text[a:b] num run próprio e devolve esse run."""
    r = t.getparent()
    assert r.tag == q("r") and len(r.findall(q("t"))) == 1, "run com mais de um texto"
    s = t.text
    if a == 0 and b == len(s):
        return r
    meio = copy.deepcopy(r)
    meio.find(q("t")).text = s[a:b]
    meio.find(q("t")).set(XML_SPACE, "preserve")
    if b < len(s):
        dep = copy.deepcopy(r)
        dep.find(q("t")).text = s[b:]
        dep.find(q("t")).set(XML_SPACE, "preserve")
        r.addnext(dep)
    r.addnext(meio)
    if a > 0:
        t.text = s[:a]
        t.set(XML_SPACE, "preserve")
    else:
        r.getparent().remove(r)
    return meio


def colorir(r, cor):
    rpr = r.find(q("rPr"))
    if rpr is None:
        rpr = etree.Element(q("rPr"))
        r.insert(0, rpr)
    c = rpr.find(q("color"))
    if c is None:
        c = etree.SubElement(rpr, q("color"))
    for a in list(c.attrib):
        del c.attrib[a]
    c.set(q("val"), cor)


def pintar_trecho(p, trecho, cor=LARANJA):
    s = texto(p)
    i = s.find(trecho)
    assert i >= 0 and s.count(trecho) == 1, trecho[:60]
    fim, pos, alvos = i + len(trecho), 0, []
    for t in list(p.iter(q("t"))):
        a, b = pos, pos + len(t.text or "")
        pos = b
        if b <= i or a >= fim:
            continue
        alvos.append((t, max(i - a, 0), min(fim - a, b - a)))
    for t, a, b in alvos:
        colorir(separar(t, a, b), cor)


def ligar_5354(corpo, rels):
    modelo = next(h for h in corpo.iter(q("hyperlink"))
                  if h.get(f"{{{R}}}id") and "planalto" in rels_alvo(rels, h.get(f"{{{R}}}id")))
    rpr = modelo.find(q("r")).find(q("rPr"))
    ids = [int(x.get("Id")[3:]) for x in rels if x.get("Id", "").startswith("rId") and x.get("Id")[3:].isdigit()]
    rid = f"rId{max(ids) + 1}"
    el = etree.SubElement(rels, f"{{{PR}}}Relationship")
    el.set("Id", rid)
    el.set("Type", HL_TYPE)
    el.set("Target", URL_5354)
    el.set("TargetMode", "External")
    feitos = 0
    for tc in corpo.iter(q("tc")):
        for t in list(tc.iter(q("t"))):
            m = re.search(r"Lei municipal n\. 5\.354/1998|5\.354/1998", t.text or "")
            if m and not em_link(t):
                dividir_e_ligar(t, m.start(), m.end(), rid=rid, rpr_modelo=rpr)
                feitos += 1
    return rid, feitos


def rels_alvo(rels, rid):
    for x in rels:
        if x.get("Id") == rid:
            return x.get("Target", "")
    return ""


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arq_rels = tmp / "word" / "_rels" / "document.xml.rels"
    arv = etree.parse(str(arq))
    arv_rels = etree.parse(str(arq_rels))
    corpo = arv.getroot().find(q("body"))
    rels = arv_rels.getroot()

    rid, feitos = ligar_5354(corpo, rels)
    assert feitos == 2, feitos
    ref = paragrafo(corpo, "SALVADOR. Lei nº 5.354")
    trocar_vermelho(ref, "Lei nº 5.354, de 1998.", "Lei nº 5.354, de 28 de janeiro de 1998.")
    trocar_vermelho(ref, "Salvador, 1998.", "Salvador, 1998. Disponível em: ")
    # URL ligada no fim da referência, depois o acesso
    ultimo = [r for r in ref.iter(q("r"))][-1]
    r_url = copy.deepcopy(ultimo)
    for t2 in r_url.findall(q("t"))[1:]:
        r_url.remove(t2)
    r_url.find(q("t")).text = URL_5354
    r_url.find(q("t")).set(XML_SPACE, "preserve")
    h = etree.Element(q("hyperlink"))
    h.set(f"{{{R}}}id", rid)
    h.append(r_url)
    ultimo.addnext(h)
    r_ac = copy.deepcopy(ultimo)
    for t2 in r_ac.findall(q("t"))[1:]:
        r_ac.remove(t2)
    r_ac.find(q("t")).text = ". Acesso em: 12 dez. 2026."
    r_ac.find(q("t")).set(XML_SPACE, "preserve")
    h.addnext(r_ac)

    for chave, trecho in LARANJAS:
        pintar_trecho(achar(corpo, chave), trecho)

    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    arv_rels.write(str(arq_rels), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("ok:", DOCX.name, "| 5.354 ligada em", feitos, "células | laranjas:", len(LARANJAS))


if __name__ == "__main__":
    main()
