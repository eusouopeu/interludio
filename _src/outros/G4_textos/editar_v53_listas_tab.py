"""
TCC_luderia_v53_alteracoes-parecer.docx, 12/12/2026: nas listas de figuras, gráficos, quadros e tabelas, as entradas
dos apêndices traziam uma tabulação antes da última palavra do título, que ia para a margem direita e empurrava o
número da página para a linha seguinte. A tabulação extra sai; fica só a que leva ao número da página.

Uso: python3 _src/outros/G4_textos/editar_v53_listas_tab.py
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_auditorias import DOCX  # noqa: E402
from editar_v53_quadros_links import q  # noqa: E402

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    n = 0
    for p in corpo.iter(q("p")):
        instr = "".join(p.itertext() if False else [i.text or "" for i in p.iter(q("instrText"))])
        if "PAGEREF _Lista_" not in instr:
            continue
        tabs = list(p.iter(q("tab")))
        tabs = [t for t in tabs if t.getparent().tag == q("r")]
        while len(tabs) > 1:
            t = tabs.pop(0)
            t.getparent().remove(t)
            n += 1
        # sem a tabulação, o espaço que vinha antes dela já separa as palavras; tira espaço dobrado
        for t in p.iter(q("t")):
            if t.text and "  " in t.text:
                t.text = " ".join(filter(None, t.text.split(" "))) + (" " if t.text.endswith(" ") else "")
    # a lista de figuras não tinha a linha em branco antes das entradas dos apêndices, como as outras três
    for p in corpo.iter(q("p")):
        if any("PAGEREF _Lista_Figura_E1" in (i.text or "") for i in p.iter(q("instrText"))):
            ant = p.getprevious()
            if any((t.text or "").strip() for t in ant.iter(q("t"))):
                vazio = etree.SubElement(corpo, q("p"))
                vazio.append(etree.fromstring(etree.tostring(p.find(q("pPr")))))
                p.addprevious(vazio)
                print("linha em branco antes da Figura E1")
            break
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("tabulações extras retiradas:", n)


if __name__ == "__main__":
    main()
