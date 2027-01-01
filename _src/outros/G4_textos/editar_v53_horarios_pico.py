"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho), 12/12/2026: auditoria manual dos horários de pico.

O autor conferiu, no banco "1A - Auditoria Horários de pico" do Notion, três barras do gráfico
"Horários de pico" de cada uma das 56 casas com gráfico (63 da população, 7 sem gráfico):
- diferença absoluta mediana de 5 pontos (média de 5,9); 94 das 168 barras a até 5 pontos;
- 27 das 168 barras (16,1%; Wilson 95%: 11,3% a 22,4%) a mais de 10 pontos, em 18 casas;
- sem direção definida: diferença média com sinal de +1,2 ponto (91 acima, 60 abaixo, 17 iguais);
- São Jogue (Pernambués): as três barras fora (sexta 21h 59 → 73; segunda 18h 39 → 52; sábado 14h 79 → 59).
Contagens refeitas a partir dos valores "Barra n (auditoria)" do banco, com faixa de ±10 pontos.

Texto novo em vermelho: 3.2.1, 3.2.2 (sai a menção à auditoria pendente), Quadros 4 e 5 e 10.4.

Uso: python3 _src/outros/G4_textos/editar_v53_horarios_pico.py
"""
import copy
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_auditorias import DOCX, XML_SPACE, paragrafo, pintar, trocar_vermelho  # noqa: E402
from editar_v53_comentarios_autor import q, texto  # noqa: E402

MARCA = "⁣"  # separador invisível usado só durante a edição, onde entra o link

TROCAS = [
    ("De cada concorrente, são registrados",
     "sem efeito sobre a metrópole atribuída.",
     "sem efeito sobre a metrópole atribuída. Na mesma data, o autor comparou três barras do gráfico \"Horários de "
     "pico\" de cada uma das 56 casas que o têm com o índice coletado em novembro: a diferença mediana foi de 5 "
     "pontos, e 27 das 168 barras (16%) passaram da tolerância de 10 pontos, sem direção definida – a diferença "
     "média foi de 1,2 ponto. A diferença soma o erro de leitura e a atualização do índice pelo Google; ela pesa na "
     "curva de uma casa, como nas três barras da São Jogue, e se dilui na média e na mediana das 56 curvas, que dão "
     "as horas de pico equivalentes (R02 e R03)."),
    ("Conferência manual das 63 casas no Google Maps",
     "Conferência manual das 63 casas no Google Maps e dos 61 perfis do Instagram",
     "Conferência manual das 63 casas no Google Maps (nota, avaliações e endereço; horários de pico nas 56 com gráfico) e dos 61 perfis "
     "do Instagram"),
    ("O investimento depende de quatro validações.",
     "; antes, a leitura das curvas dos concorrentes usada no modelo passa por auditoria manual, com a comparação com "
     "o gráfico do Google Maps numa amostra de casas.",
     ". A conferência manual das curvas dos concorrentes (seção " + MARCA + ") deu diferença mediana de 5 pontos, sem "
     "direção definida, mas as três barras conferidas da São Jogue passaram da tolerância de 10 pontos, o que torna "
     "essa leitura no gráfico da própria casa ainda mais necessária."),
]
QUADRO5 = ("Índice lido das barras por inteligência artificial",
           ["Índice lido das barras por inteligência artificial",
            "27 de 168 barras conferidas (16%) a mais de 10 pontos, sem direção definida",
            "Média de 56 curvas, que dilui o erro de uma casa; pessimista pela mediana; curva da São Jogue conferida "
            "antes do investimento"])


def tirar_auditoria_pendente_b2(corpo):
    """No 3.2.2, a auditoria das curvas deixa de constar como pendente: fica só o fim "(seção 3.6)."."""
    p = paragrafo(corpo, "O Bloco B2 abrange as 1.628 avaliações")
    filhos = list(p)
    k = next(i for i, e in enumerate(filhos) if e.tag == q("r") and texto(e).startswith("), e a auditoria manual"))
    filhos[k].find(q("t")).text = ")."
    for e in filhos[k + 1:]:
        if e.tag in (q("r"), q("hyperlink")):
            p.remove(e)


def link_no_marcador(corpo, alvo, rotulo):
    """Troca o MARCA por um link interno vermelho para `alvo`, com o formato do primeiro link do documento."""
    t = next(t for t in corpo.iter(q("t")) if MARCA in (t.text or ""))
    r = t.getparent()
    antes, depois = t.text.split(MARCA)
    t.text = antes
    modelo = next(h for h in corpo.iter(q("hyperlink")) if (h.get(q("anchor")) or "").startswith("_Secao_"))
    h = copy.deepcopy(modelo)
    for e in list(h):
        h.remove(e)
    h.set(q("anchor"), alvo)
    r_link = copy.deepcopy(r)
    r_link.find(q("t")).text = rotulo
    r_link.find(q("t")).set(XML_SPACE, "preserve")
    pintar(r_link)
    h.append(r_link)
    r_dep = copy.deepcopy(r)
    r_dep.find(q("t")).text = depois
    r_dep.find(q("t")).set(XML_SPACE, "preserve")
    r.addnext(h)
    h.addnext(r_dep)


def quadro5(corpo):
    inicio, novos = QUADRO5
    trs = [tr for tr in corpo.iter(q("tr")) if texto(tr.findall(q("tc"))[0]).startswith(inicio)]
    assert len(trs) == 1, len(trs)
    for tc, novo in zip(trs[0].findall(q("tc")), novos):
        if texto(tc) == novo:
            continue
        ts = list(tc.iter(q("t")))
        ts[0].text = novo
        for t in ts[1:]:
            t.text = ""
        pintar(ts[0].getparent())


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    for inicio, velho, novo in TROCAS:
        trocar_vermelho(paragrafo(corpo, inicio), velho, novo)
    link_no_marcador(corpo, "_Secao_3_2_1", "3.2.1")
    tirar_auditoria_pendente_b2(corpo)
    quadro5(corpo)
    assert MARCA not in etree.tostring(corpo, encoding="unicode")
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("ok:", DOCX.name)


if __name__ == "__main__":
    main()
