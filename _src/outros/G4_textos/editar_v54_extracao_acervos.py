"""Inclui no v54 a extração prévia dos títulos de 11 acervos (3.2.1 e 3.3), por IA em sete casas
(19/12/2026). Troca só o texto no document.xml; as demais partes do .docx são copiadas como estão.
Aplica a mesma troca ao espelho 3_metodologia.md. Roda uma vez: para se o trecho não for único.
"""
import os
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v54.docx"
MD = RAIZ / "textos-tcc" / "capitulos" / "3_metodologia.md"

ACERVOS = (
    "Em 11 dos 39 acervos, o script não leu a página, e sim uma lista de títulos extraída antes: "
    "em sete, publicados na Ludopedia, no Canva ou em cardápio digital, por inteligência artificial, "
    "no navegador; em quatro, publicados no site da casa, por código auxiliar. As 11 listas somam 3.651 "
    "dos 18.837 títulos (19,4%), dos quais 2.670 (14,2%) extraídos por inteligência artificial. "
)
TROCAS = [
    ("). O entorno conta as estações", "). " + ACERVOS + "O entorno conta as estações"),
    ("em quatro frentes: a construção dos scripts de coleta e de análise, a codificação",
     "em cinco frentes: a construção dos scripts de coleta e de análise, a extração dos títulos "
     "de sete acervos de jogos, a codificação"),
    ("da Anthropic, e foram conferidas pelo autor. ",
     "da Anthropic, e foram conferidas pelo autor, salvo a extração dos títulos, cuja conferência "
     "por amostra está em andamento. "),
]


def troca(texto, nome):
    for antes, depois in TROCAS:
        assert texto.count(antes) == 1, (nome, antes, texto.count(antes))
        texto = texto.replace(antes, depois)
    return texto


md = troca(MD.read_text(encoding="utf-8"), MD.name)
tmp = DOCX.with_suffix(".tmp")
with zipfile.ZipFile(DOCX) as e, zipfile.ZipFile(tmp, "w") as s:
    for i in e.infolist():
        b = e.read(i)
        if i.filename == "word/document.xml":
            b = troca(b.decode("utf-8"), DOCX.name).encode("utf-8")
        s.writestr(i, b)
os.replace(tmp, DOCX)
MD.write_text(md, encoding="utf-8")
print("ok")
