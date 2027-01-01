"""Slide 5 (objetivos): os dois cards dos objetivos específicos dão lugar à tabela objetivo × dimensão × variáveis ×
instrumento do slide 10 (Apêndice D), copiada e comprimida na vertical para caber abaixo do objetivo geral.

Uso: python3 tabela_objetivos.py   (lê e grava textos-tcc/slides-video/slides-vfinal.pptx)
"""
import copy
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu
from pptx.oxml.ns import qn

RAIZ = Path(__file__).resolve().parents[4]; PPTX = RAIZ / "textos-tcc/slides-video/slides-vfinal.pptx"
E = 9525
prs = Presentation(PPTX)
sl = [prs.part.related_part(x.rId).slide for x in prs.part._element.sldIdLst]
s5, s10 = sl[4], sl[9]
assert "OBJETIVOS" in s5.shapes[1].text_frame.text and "MATRIZ" in s10.shapes[1].text_frame.text

for sh in [x for x in s5.shapes if x.shape_id in (10, 21)]:  # cards dos objetivos específicos
    sh._element.getparent().remove(sh._element)

TOPO0, TOPO, K = 355, 465, 0.88  # tabela do slide 10 começa em y = 355; aqui, em 465, com as linhas 12% mais juntas
prox = 200
for sh in s10.shapes:
    if not (6 <= sh.shape_id <= 43): continue
    el = copy.deepcopy(sh._element); s5.shapes._spTree.append(el)
    for c in el.iter(qn("p:cNvPr")):
        c.set("id", str(prox)); prox += 1
    el.find(".//" + qn("p:cNvPr")).set("name", f"anim:tabobj:{sh.name}")
    novo = s5.shapes[-1]
    y = sh.top / E; novo.top = Emu(int(round((TOPO + (y - TOPO0) * K) * E)))
    if sh.shape_id == 6: novo.height = Emu(int(round(sh.height * K)))
prs.save(PPTX)
print("tabela copiada:", prox - 200, "formas")
# a fonte do slide passou a citar o Apêndice D (feito à mão na primeira rodada, 16/12/2026)
