"""Notas do apresentador v10 (16/12/2026): o autor regravou a fala dos slides 3 a 30 (Parte 4), com redação própria e
algumas frases deixadas de fora; as notas desses slides passam a ser o texto falado (legenda/falas.txt, transcrição
corrigida na ortografia, na pontuação e nos nomes), na ordem do roteiro_audios.txt. Os slides 1, 2, 31 e 32 ficam como
estavam. O docx é refeito com o formato do v9.

Uso: python3 notas_v10.py   (lê e grava textos-tcc/slides-video/slides-vfinal.pptx e notas-do-apresentador_v10.docx)
"""
import re
from pathlib import Path
from docx import Document
from pptx import Presentation

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[3]; SV = RAIZ / "textos-tcc/slides-video"
FALAS = dict(l.split("|", 1) for l in (AQUI / "legenda/falas.txt").read_text().splitlines() if l and not l.startswith("#"))
prs = Presentation(SV / "slides-vfinal.pptx")
sl = [prs.part.related_part(x.rId).slide for x in prs.part._element.sldIdLst]
nota = {i: s.notes_slide.notes_text_frame.text for i, s in enumerate(sl, 1)}
for l in (AQUI / "roteiro_audios.txt").read_text().splitlines():
    s, cs = l.split(":"); s = int(s); cs = cs.split()
    if all(c.startswith("Q") for c in cs): nota[s] = " ".join(FALAS[c] for c in cs)
for i, s in enumerate(sl, 1):
    if s.notes_slide.notes_text_frame.text != nota[i]: s.notes_slide.notes_text_frame.text = nota[i]
prs.save(SV / "slides-vfinal.pptx")

palavras = sum(len(re.findall(r"\S+", nota[n])) for n in nota)
doc = Document(SV / "notas-do-apresentador_v9.docx"); corpo = doc.element.body
for p in list(doc.paragraphs): corpo.remove(p._element)
doc.core_properties.title = "notas-do-apresentador_v10"
doc.add_paragraph("notas-do-apresentador_v10", style="Title")
doc.add_paragraph("Notas do apresentador", style="Heading 1")
doc.add_paragraph("Dados em jogo: plano de negócios baseado em evidências para uma luderia em Salvador", style="Normal")
doc.add_paragraph(f"Pedro Caio Feitosa Teles · 32 lâminas · {palavras:,} palavras".replace(",", "."), style="Normal")
for i, s in enumerate(sl, 1):
    ft = {sh.shape_id: sh.text_frame.text for sh in s.shapes if sh.has_text_frame}
    olho = "AGENDA" if i == 2 else ft.get(4, "").split("\n")[0]
    titulo = "Obrigado" if i == 32 else (ft.get(5, "").split("\n")[0] or ft.get(6, "").split("\n")[0])
    doc.add_paragraph(f"{i:02d} · {olho}", style="Normal")
    doc.add_paragraph(titulo, style="Heading 1")
    for par in nota[i].split("\n"):
        if par.strip(): doc.add_paragraph(par.strip(), style="Normal")
doc.save(SV / "notas-do-apresentador_v10.docx")
print(palavras, "palavras")
