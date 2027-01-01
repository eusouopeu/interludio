"""Notas do apresentador para o deck de 32 slides (16/12/2026): a fala das notas do pptx, redistribuída pelos slides
novos (14, 24 e 25) e com os onze cortes da fala gravada. Grava as notas de volta no pptx e gera o docx v8 com os
estilos do v7.

Uso: python3 notas_v8.py   (lê e grava textos-tcc/slides-video/slides-vfinal.pptx e notas-do-apresentador_v8.docx)
"""
import copy, re
from pathlib import Path
from docx import Document
from pptx import Presentation

RAIZ = Path(__file__).resolve().parents[4]; SV = RAIZ / "textos-tcc/slides-video"
prs = Presentation(SV / "slides-vfinal.pptx")
sl = [prs.part.related_part(x.rId).slide for x in prs.part._element.sldIdLst]
nota = {i: (s.notes_slide.notes_text_frame.text if s.has_notes_slide else "") for i, s in enumerate(sl, 1)}


def tira(n, velho, novo=""):
    assert nota[n].count(velho) == 1, (n, velho); nota[n] = nota[n].replace(velho, novo)


# cortes da fala gravada (roteiro_audios.txt, sufixos ~)
tira(3, "Entretanto, apesar de ser uma das maiores do país, a região", "Entretanto, a região")
tira(8, "relatos espontâneos, em vez de em questionários e entrevistas.", "relatos espontâneos.")
tira(8, "pela API do Google Places nas 15 metrópoles brasileiras, a partir", "pela API do Google Places, a partir")
tira(8, ", como o mobiliário e a cozinha.", ".")
tira(9, "Outras, como as das avaliações dos clientes e das curvas de horário,", "Outras, como as das curvas de horário,")
tira(9, "\nNo modelo financeiro, os códigos N1 a N6 classificam o tipo de fonte da qual cada premissa se originou.")
tira(10, " Os objetivos (vi) e (vii) usam as 38 premissas do modelo financeiro.")
tira(11, "Com base na análise das curvas de horários dos estabelecimentos,", "Com base na análise dos horários de pico dos estabelecimentos,")
tira(15, ", variando de 491 no cenário pessimista a 1.490 no otimista.", ".")
tira(16, "de 38,5 clientes por dia em grupos de 3,6 pessoas, cada mesa recebe 1,3 grupo por dia, e o salão",
     "de 38,5 clientes por dia, o salão")
tira(23, ", de modo que o resultado provável depende da representatividade das visitas realizadas.", ".")

# slides novos: o trecho da fala que passou para eles
p13 = nota[13].split("\n"); nota[13], nota[14] = p13[0], "\n".join(p13[1:])
corte = " Com a mediana no lugar da média,"
i = nota[23].index(corte); nota[24] = nota[23][i + 1:]; nota[23] = nota[23][:i]
p26 = nota[26].split("\n"); nota[25], nota[26] = p26[0], "\n".join(p26[1:])
assert all(nota[n].strip() for n in range(1, 33))

for i, s in enumerate(sl, 1):
    s.notes_slide.notes_text_frame.text = nota[i]
prs.save(SV / "slides-vfinal.pptx")

# docx v8 com os estilos do v7
palavras = sum(len(re.findall(r"\S+", nota[n])) for n in nota)
doc = Document(SV / "notas-do-apresentador_v7.docx"); corpo = doc.element.body
for p in list(doc.paragraphs): corpo.remove(p._element)
doc.core_properties.title = "notas-do-apresentador_v8"
doc.add_paragraph("notas-do-apresentador_v8", style="Title")
doc.add_paragraph("Notas do apresentador", style="Heading 1")
doc.add_paragraph("Dados em jogo: plano de negócios baseado em evidências para uma luderia em Salvador", style="Normal")
doc.add_paragraph(f"Pedro Caio Feitosa Teles · 32 lâminas · {palavras:,} palavras".replace(",", "."), style="Normal")
for i, s in enumerate(sl, 1):
    ft = {sh.shape_id: sh.text_frame.text for sh in s.shapes if sh.has_text_frame}
    olho = ft.get(4, "").split("\n")[0]; titulo = ft.get(5, "").split("\n")[0] or ft.get(6, "").split("\n")[0]
    if i == 32: titulo = "Obrigado"
    if i == 2: olho = "AGENDA"
    doc.add_paragraph(f"{i:02d} · {olho}", style="Normal")
    doc.add_paragraph(titulo, style="Heading 1")
    for par in nota[i].split("\n"):
        if par.strip(): doc.add_paragraph(par.strip(), style="Normal")
doc.save(SV / "notas-do-apresentador_v8.docx")
print(palavras, "palavras")
