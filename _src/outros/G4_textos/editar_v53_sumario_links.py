"""
TCC_luderia_v53_alteracoes-parecer.docx, 12/12/2026: o sumário estava como texto simples dentro do campo TOC, sem
hiperlinks, e não levava às seções. Cada entrada passa a ser um hiperlink para o marcador do título no corpo
(_Secao_x_y ou _Apendice_X, já existentes) e o número da página vira um campo PAGEREF, que o F9 do Word atualiza.

Uso: python3 _src/outros/G4_textos/editar_v53_sumario_links.py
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
from editar_v53_auditorias import DOCX  # noqa: E402
from editar_v53_quadros_links import q  # noqa: E402

XS = "{http://www.w3.org/XML/1998/namespace}space"


def texto(el):
    return "".join(t.text or "" for t in el.iter(q("t")))


def run(rpr, filho=None, txt=None):
    r = etree.Element(q("r"))
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    if txt is not None:
        t = etree.SubElement(r, q("t"))
        t.text = txt
        t.set(XS, "preserve")
    elif filho is not None:
        r.append(filho)
    return r


def fld(tipo):
    e = etree.Element(q("fldChar"))
    e.set(q("fldCharType"), tipo)
    return e


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    eh_toc = lambda p: any(re.fullmatch(r"TOC\d", s.get(q("val")) or "") for s in p.iter(q("pStyle")))  # noqa: E731

    # título no corpo -> marcador preferido
    alvo = {}
    for p in corpo.iter(q("p")):
        if eh_toc(p):
            continue
        marcas = [b.get(q("name")) for b in p.iter(q("bookmarkStart"))]
        boas = [m for m in marcas if m.startswith(("_Secao_", "_Apendice_"))]
        if boas:
            alvo.setdefault(texto(p).strip(), boas[0])
        elif texto(p).strip() == "REFERÊNCIAS" and marcas:
            # o título das referências não tem _Secao_; usa o marcador de título que o Word já pôs nele
            alvo.setdefault("REFERÊNCIAS", marcas[0])

    feitos, faltou = 0, []
    for p in list(corpo.iter(q("p"))):
        if not eh_toc(p) or p.find(".//" + q("hyperlink")) is not None:
            continue
        runs = [r for r in p if r.tag == q("r")]
        com_texto = [r for r in runs if r.find(q("t")) is not None or r.find(q("tab")) is not None]
        if not com_texto:
            continue
        ini, fim = runs.index(com_texto[0]), runs.index(com_texto[-1])
        meio = runs[ini:fim + 1]
        partes = "".join((t.text or "") if t.tag == q("t") else "\t" for r in meio for t in r if t.tag in (q("t"), q("tab")))
        if "\t" not in partes:
            faltou.append(partes)
            continue
        titulo, pagina = partes.rsplit("\t", 1)
        marcador = alvo.get(titulo.strip())
        if not marcador:
            faltou.append(titulo)
            continue
        rpr = com_texto[0].find(q("rPr"))
        link = etree.Element(q("hyperlink"))
        link.set(q("anchor"), marcador)
        link.set(q("history"), "1")
        link.append(run(rpr, txt=titulo))
        link.append(run(rpr, etree.Element(q("tab"))))
        link.append(run(rpr, fld("begin")))
        instr = etree.Element(q("instrText"))
        instr.text = f" PAGEREF {marcador} \\h "
        instr.set(XS, "preserve")
        link.append(run(rpr, instr))
        link.append(run(rpr, fld("separate")))
        link.append(run(rpr, txt=pagina))
        link.append(run(rpr, fld("end")))
        meio[0].addprevious(link)
        for r in meio:
            p.remove(r)
        feitos += 1
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("entradas ligadas:", feitos, "| sem marcador:", faltou)


if __name__ == "__main__":
    main()
