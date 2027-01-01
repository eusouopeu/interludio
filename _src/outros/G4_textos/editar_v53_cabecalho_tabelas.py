"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho), 12/12/2026, a pedido do autor: a linha de
cabeçalho de todas as tabelas (texto e apêndices) passa a ter o fundo dos cabeçalhos dos quadros (7E22CE),
com o texto em branco, como nos quadros.

Uso: python3 _src/outros/G4_textos/editar_v53_cabecalho_tabelas.py
"""
import copy
import shutil
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

DOCX = Path("textos-tcc/TCC_luderia_v53_alteracoes-parecer.docx")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
COR = "7E22CE"


def texto(e):
    return "".join(t.text or "" for t in e.iter(W + "t"))


def filho(pai, tag, antes=()):
    e = pai.find(W + tag)
    if e is None:
        e = etree.SubElement(pai, W + tag)
    return e


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(W + "body")
    # modelo de sombreamento: célula de cabeçalho do Quadro 1
    modelo = None
    anterior, tabelas = None, []
    for el in corpo:
        if el.tag == W + "tbl" and anterior is not None:
            leg = texto(anterior)
            if leg.startswith("Tabela "):
                tabelas.append((leg[:12], el))
            elif modelo is None and leg.startswith("Quadro "):
                modelo = el.find(W + "tr").find(W + "tc").find(W + "tcPr").find(W + "shd")
        if el.tag == W + "p" and texto(el).strip():
            anterior = el
    assert modelo is not None and modelo.get(W + "fill") == COR
    for leg, tbl in tabelas:
        for tc in tbl.find(W + "tr").findall(W + "tc"):
            tcpr = tc.find(W + "tcPr")
            if tcpr is None:
                tcpr = etree.Element(W + "tcPr")
                tc.insert(0, tcpr)
            velho = tcpr.find(W + "shd")
            novo = copy.deepcopy(modelo)
            if velho is not None:
                velho.addprevious(novo)
                tcpr.remove(velho)
            else:
                # ordem do esquema: shd vem depois de tcW/gridSpan/vMerge/tcBorders
                pos = 0
                for i, c in enumerate(tcpr):
                    if etree.QName(c).localname in ("cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders"):
                        pos = i + 1
                tcpr.insert(pos, novo)
            for r in tc.iter(W + "r"):
                rpr = r.find(W + "rPr")
                if rpr is None:
                    rpr = etree.Element(W + "rPr")
                    r.insert(0, rpr)
                cor = rpr.find(W + "color")
                if cor is None:
                    cor = etree.SubElement(rpr, W + "color")
                    # color fica antes de sz/szCs/highlight/u... : reposiciona antes do primeiro desses
                    for c in rpr:
                        if etree.QName(c).localname in ("spacing", "w", "kern", "position", "sz", "szCs",
                                                         "highlight", "u", "effect", "vertAlign", "lang"):
                            c.addprevious(cor)
                            break
                for k in list(cor.attrib):
                    del cor.attrib[k]
                cor.set(W + "val", "FFFFFF")
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("tabelas pintadas:", len(tabelas))


if __name__ == "__main__":
    main()
