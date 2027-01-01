"""Notas do apresentador v9 (16/12/2026): as frases regravadas pelo autor em "Parte 3/notas-do-apresentador_v8-<n>.m4a"
entram nas notas do pptx com a redação da gravação (reescrita do autor, só ortografia e concordância corrigidas), e o
docx é refeito com o mesmo formato do v8.

Uso: python3 notas_v9.py   (lê e grava textos-tcc/slides-video/slides-vfinal.pptx e notas-do-apresentador_v9.docx)
"""
import re
from pathlib import Path
from docx import Document
from pptx import Presentation

RAIZ = Path(__file__).resolve().parents[4]; SV = RAIZ / "textos-tcc/slides-video"
prs = Presentation(SV / "slides-vfinal.pptx")
sl = [prs.part.related_part(x.rId).slide for x in prs.part._element.sldIdLst]
nota = {i: s.notes_slide.notes_text_frame.text for i, s in enumerate(sl, 1)}

# (slide, começo da frase antiga, frase nova); a frase antiga vai até o ponto seguido de maiúscula ou do fim
NOVAS = [
    (4, "Novos investimentos", "Novos investimentos nesse formato enfrentam ainda um problema de falta de evidências."),
    (10, "A matriz de evidências", "A matriz de evidências, no Apêndice D, mostra as variáveis-chave trabalhadas em cada objetivo."),
    (11, "Foi encontrado couvert", "Foi encontrada taxa de entrada em 32 das 63 luderias do levantamento, e a mediana dessas taxas é de R$ 20 por pessoa."),
    (11, "Visando preservar", "Visando preservar a comparabilidade, a cesta de consumo foi definida como a mediana das bebidas somada à mediana dos hambúrgueres não vegetarianos do cardápio de cada casa. Essa combinação está presente em 31 dos 43 cardápios coletados."),
    (11, "Entre as 16 casas", "Entre as 16 casas que têm, ao mesmo tempo, gasto declarado nas avaliações, taxa de entrada conhecida e os dois itens da cesta de consumo no cardápio, a mediana do gasto declarado foi de R$ 84, e a da cesta somada à taxa de entrada, de R$ 82."),
    (12, "A crítica, por outro lado", "A crítica, por outro lado, derruba a nota média para 1,9, quase 3 pontos abaixo da mediana."),
    (12, "O mesmo ocorre", "O mesmo ocorre com a qualidade da comida, cujo elogio eleva a nota média para 4,8, e a crítica a derruba para 2,7."),
    (16, "Apesar de o salão", "Apesar de o salão não limitar a demanda prevista no cenário provável, no cenário otimista a absorção da demanda pode vir a exigir a redução da duração dos turnos, de 3 para 2 horas, o que ainda atenderia o tempo médio de permanência que foi observado nas mesas durante as visitas."),
    (19, "No cenário provável, o investimento", "No cenário provável, o investimento inicial é de R$ 391 mil e será realizado integralmente com capital próprio."),
    (22, "A perpetuidade", "O horizonte da perpetuidade, que pressupõe a continuidade do negócio após os cinco anos da projeção, responde por R$ 664 mil, ou 81% do VPL previsto no cenário provável."),
    (23, "Duas premissas", "Duas premissas concentram o risco do negócio: o fluxo no pico e o ticket médio, ambas com efeito de mais de R$ 2,5 milhões no VPL entre os extremos de suas faixas."),
    (24, "A matriz da Tabela 16", "A matriz do fluxo pelo ticket médio mostra um pouco melhor os impactos que a interação dessas duas premissas pode causar no negócio em cenários possíveis."),
    (26, "Uma delas", "Uma dessas medidas adiciona um cozinheiro e um atendente à equipe quando a demanda no pico mantém 7 das 8 mesas ocupadas, aliviando a demanda dos funcionários e permitindo ampliar o funcionamento para incluir também os domingos."),
    (26, "A outra", "A outra medida amplia o acervo quando ao menos 10% das mesas do período pedem jogos que não estão disponíveis."),
    (27, "O quarto é um alarme", "O quarto é um alarme geral para os casos que os três primeiros não atendem. Por fim, o quinto e o sexto são respostas a perdas persistentes e mudam o foco para o corte de gastos e a limitação das perdas."),
    (28, "Na simulação de Monte Carlo", "Na simulação de Monte Carlo de 10 mil sorteios, que já inclui as etapas de expansão e os gatilhos G5 e G6, o VPL fica positivo em 79% dos cenários, com mediana de R$ 683 mil, indo de -R$ 338 mil no P10 até R$ 2 milhões no P90."),
    (28, "Essa proporção", "Essa proporção não representa a probabilidade real de sucesso do negócio, uma vez que a simulação se limita às premissas, às faixas e à distribuição adotadas no modelo."),
]
for n, ini, nova in NOVAS:
    m = list(re.finditer(re.escape(ini) + r".*?[.](?=\s+[A-ZÀ-Ú]|\s*$)", nota[n], re.S))
    assert len(m) == 1, (n, ini, len(m))
    nota[n] = nota[n][:m[0].start()] + nova + nota[n][m[0].end():]

for i, s in enumerate(sl, 1):
    if s.notes_slide.notes_text_frame.text != nota[i]: s.notes_slide.notes_text_frame.text = nota[i]
prs.save(SV / "slides-vfinal.pptx")

palavras = sum(len(re.findall(r"\S+", nota[n])) for n in nota)
doc = Document(SV / "notas-do-apresentador_v8.docx"); corpo = doc.element.body
for p in list(doc.paragraphs): corpo.remove(p._element)
doc.core_properties.title = "notas-do-apresentador_v9"
doc.add_paragraph("notas-do-apresentador_v9", style="Title")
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
doc.save(SV / "notas-do-apresentador_v9.docx")
print(palavras, "palavras")
