"""
Aplica no TCC_luderia_v53.docx as respostas aos comentários do autor de 11/12/2026, sobre o arquivo
salvo por ele (as reescritas dele ficam como estão):

c0) objetivo geral sem "em caso positivo" (resumo, abstract, 1.1 e 11);
c1) Quadro 9: custo de levar o acervo de 249 à mediana de 312 títulos (R$ 12,65 mil, seção 7.6);
c2) Tabela 14: rótulos padronizados e o parágrafo que a apresenta;
c3) 9.5: "só com os cinco anos projetados" explicitado (sem recuperação nem perpetuidade);
c5) Tabela 16: ticket de -30% a +30% (coluna nova de +30%);
c6) Tabela 16: linha da ruptura no valor exato (5,0048), com VPL zero;
c7) nota da Tabela 16: regra do valor residual igual para todas as células;
além de -R$ 225,50 → -R$ 225,55 (valor da Tabela 16), "são jogue" e "bloco b4" nos títulos dos
apêndices, fonte das tabelas e quadros dos apêndices de 9 para 10 pt e remoção dos comentários.

Uso: python3 _src/outros/G4_textos/editar_v53_comentarios_autor.py
"""
import copy
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parents[3]
DOCX = ROOT / "textos-tcc" / "TCC_luderia_v53.docx"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda n: f"{{{W}}}{n}"


def texto(el):
    return "".join(t.text or "" for t in el.iter(q("t")))


def trocar(p, velho, novo, obrig=True):
    """Troca um trecho dentro do parágrafo, mesmo partido em vários w:t; o formato é o do 1º run tocado."""
    nos = [t for t in p.iter(q("t"))]
    s = "".join(t.text or "" for t in nos)
    i = s.find(velho)
    if i < 0:
        if obrig:
            raise ValueError(f"não achei: {velho[:60]}")
        return False
    fim, pos, primeiro = i + len(velho), 0, True
    for t in nos:
        a, b = pos, pos + len(t.text or "")
        pos = b
        if b <= i or a >= fim:
            continue
        txt = t.text or ""
        ini, fi = max(i - a, 0), min(fim - a, len(txt))
        t.text = txt[:ini] + (novo if primeiro else "") + txt[fi:]
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        primeiro = False
    return True


def trocar_todos(body, velho, novo, minimo=1):
    n = sum(trocar(p, velho, novo, obrig=False) for p in body.iter(q("p")) if velho in texto(p))
    if n < minimo:
        raise ValueError(f"{velho[:60]}: {n} ocorrências")
    return n


def celula_texto(tc, novo):
    ts = list(tc.iter(q("t")))
    ts[0].text = novo
    for t in ts[1:]:
        t.text = ""


def linkar(body, contexto, alvo, marcador):
    """Transforma a última ocorrência de `alvo` no w:t que contém `contexto` em link interno, preto e sem sublinhado."""
    t = next(t for t in body.iter(q("t")) if contexto in (t.text or ""))
    r = t.getparent()
    antes, depois = t.text.rsplit(alvo, 1)
    t.text = antes
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    h = etree.Element(q("hyperlink"))
    h.set(q("anchor"), marcador)
    rl = copy.deepcopy(r)
    for x in rl.findall(q("t"))[1:]:
        rl.remove(x)
    rl.find(q("t")).text = alvo
    h.append(rl)
    rd = copy.deepcopy(rl)
    rd.find(q("t")).text = depois
    rd.find(q("t")).set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.addnext(h)
    h.addnext(rd)


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    doc = etree.parse(str(tmp / "word" / "document.xml"))
    body = doc.getroot().find(q("body"))

    # c0) objetivo geral
    trocar_todos(body, "e, em caso positivo, identificar as condições de ponto, formato, preço, acervo e investimento "
                       "necessárias à sua implantação",
                 "e identificar as condições de ponto, formato, preço, acervo e investimento das quais essa viabilidade "
                 "depende", minimo=3)
    trocar_todos(body, "and, if viable, to identify the conditions of location, format, price, game library and "
                       "investment required for its implementation",
                 "and to identify the conditions of location, format, price, game library and investment on which "
                 "that viability depends")

    # c1) Quadro 9
    trocar_todos(body, "abaixo da mediana de 312 títulos (B1)",
                 "abaixo da mediana de 312 títulos (B1); chegar à mediana custaria mais R$ 12,65 mil (seção 7.6)")
    linkar(body, "custaria mais R$ 12,65 mil (seção 7.6)", "7.6", "_Secao_7_6")

    # c2) Tabela 14 e parágrafo
    for velho, novo in (("Cinco anos, sem valor no fim", "Cinco anos, sem recuperação nem perpetuidade"),
                        ("Encerramento no ano 5, com caução, capital de giro e revenda dos ativos",
                         "Cinco anos, com encerramento e recuperação dos recursos"),
                        ("Perpetuidade (valor residual da equação 6)", "Cinco anos, com perpetuidade (equação 6)"),
                        ("Valor presente do valor residual", "Valor presente da perpetuidade"),
                        ("Parcela do VPL que vem da perpetuidade (%)", "Peso da perpetuidade no VPL (%)")):
        trocar_todos(body, velho, novo)
    trocar_todos(body, "No primeiro, entram só os fluxos dos cinco anos projetados, sem valor no fim. No segundo, a "
                       "luderia encerra no fim do ano 5 e recupera",
                 "No primeiro, entram só os fluxos dos cinco anos projetados, sem recuperação de recursos nem "
                 "perpetuidade no fim. No segundo, a luderia encerra no fim do ano 5 e recupera")

    # c3) 9.5
    trocar_todos(body, "só com os cinco anos projetados, o VPL fica em -R$ 192,95 mil",
                 "considerando só os cinco anos projetados, sem recuperação de recursos nem perpetuidade no fim "
                 "(primeira linha da Tabela 14), o VPL fica em -R$ 192,95 mil")

    # -225,50 → -225,55 (a Tabela 16 traz -225,55)
    trocar_todos(body, "-R$ 225,50 mil", "-R$ 225,55 mil", minimo=2)

    # c5 e c6) Tabela 16
    tab = next(t for t in body.iter(q("tbl")) if "4,73 (três menores)" in texto(t))
    nova_col = {"Fluxo no pico (pessoas por hora)": "R$ 104,87 (+30%)", "4,03 (pessimista)": "64,59",
                "4,50": "415,74", "4,73 (três menores)": "585,28", "5,00 (ruptura)": "787,89",
                "5,08 (mediana)": "843,30", "5,50": "1.152,92", "6,00": "1.520,87", "6,40 (provável)": "1.815,12",
                "7,00": "2.256,49"}
    ruptura = ["-524,51", "-405,16", "-266,12", "0,00", "266,27", "527,51"]
    larg = [1770] + [1043] * 7
    grid = tab.find(q("tblGrid"))
    grid.append(copy.deepcopy(grid.findall(q("gridCol"))[-1]))
    for gc, w in zip(grid.findall(q("gridCol")), larg):
        gc.set(q("w"), str(w))
    for tr in tab.findall(q("tr")):
        tcs = tr.findall(q("tc"))
        rot = texto(tcs[0])
        novo = copy.deepcopy(tcs[-1])
        celula_texto(novo, nova_col[rot])
        tcs[-1].addnext(novo)
        if rot == "5,00 (ruptura)":
            for tc, v in zip(tcs[1:], ruptura):
                celula_texto(tc, v)
        for tc, w in zip(tr.findall(q("tc")), larg):
            tc.find(f"{q('tcPr')}/{q('tcW')}").set(q("w"), str(w))

    # c7) nota da Tabela 16
    trocar_todos(body, "com as demais premissas no provável. O valor residual só entra quando o LAJIDA do ano 5 supera "
                       "o reinvestimento, o que explica os saltos nas linhas de fluxo baixo; os valores",
                 "com as demais premissas no provável; a linha da ruptura usa o valor exato, de 5,0048 pessoas por "
                 "hora. Todas as células seguem a mesma regra do modelo: se o LAJIDA do ano 5 supera o reinvestimento "
                 "anual, a luderia continua aberta e entra a perpetuidade da equação 6; se não supera, a perpetuidade "
                 "seria negativa, a luderia encerra no ano 5 e recupera só a caução e o capital de giro. A troca de "
                 "uma regra pela outra explica os saltos nas linhas de fluxo baixo; os valores")
    trocar_todos(body, "Em sentido inverso, um ticket 10% acima do provável mantém o VPL positivo até a média das três "
                       "visitas de menor movimento.",
                 "Em sentido inverso, um ticket 10% acima do provável mantém o VPL positivo até a média das três "
                 "visitas de menor movimento, e um ticket 30% acima, até o fluxo pessimista.")

    # títulos dos apêndices (corpo e sumário), mantida a caixa que o autor escolheu
    trocar_todos(body, "na são jogue", "na São Jogue", minimo=2)
    trocar_todos(body, "(bloco b4)", "(bloco B4)", minimo=1)
    for h in body.iter(q("hyperlink")):
        tip = h.get(q("tooltip"))
        if tip:
            h.set(q("tooltip"), tip.replace("na são jogue", "na São Jogue").replace("(bloco b4)", "(bloco B4)"))

    # tabelas e quadros dos apêndices: 9 → 10 pt
    no_apendice, n = False, 0
    for el in body:
        if el.tag == q("p") and texto(el).startswith("APÊNDICE A –"):
            no_apendice = True
        if no_apendice and el.tag == q("tbl"):
            for tag in ("sz", "szCs"):
                for s in el.iter(q(tag)):
                    if s.get(q("val")) == "18":
                        s.set(q("val"), "20")
                        n += 1
    print("tamanhos 9 → 10 pt:", n)

    # comentários resolvidos: sai tudo
    for tag in ("commentRangeStart", "commentRangeEnd"):
        for el in list(body.iter(q(tag))):
            el.getparent().remove(el)
    for ref in list(body.iter(q("commentReference"))):
        r = ref.getparent()
        r.getparent().remove(r)
    com = tmp / "word" / "comments.xml"
    if com.exists():
        c = etree.parse(str(com))
        for cm in list(c.getroot()):
            c.getroot().remove(cm)
        c.write(str(com), xml_declaration=True, encoding="UTF-8", standalone=True)

    doc.write(str(tmp / "word" / "document.xml"), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome, compress_type=zipfile.ZIP_STORED if nome == "mimetype" else zipfile.ZIP_DEFLATED)
    shutil.move(saida, DOCX)
    shutil.rmtree(tmp)
    print("OK:", DOCX.relative_to(ROOT))


if __name__ == "__main__":
    main()
