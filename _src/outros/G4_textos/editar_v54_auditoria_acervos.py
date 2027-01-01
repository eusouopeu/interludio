"""Inclui no v54 o resultado da auditoria dos acervos (B1.5A): 3.2.1, Quadro 4 e 3.3 (19/12/2026).

Troca só o texto no document.xml; as demais partes do .docx são copiadas como estão. Aplica a mesma
troca ao espelho 3_metodologia.md. Roda uma vez: para se o trecho não for único.
"""
import os
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v54.docx"
MD = RAIZ / "textos-tcc" / "capitulos" / "3_metodologia.md"

RESULTADO = (
    "O autor conferiu na fonte 200 jogos sorteados nos 39 acervos, com semente fixa, quanto à presença no "
    "acervo, ao preço e aos dias de aluguel: 196 estão iguais ao coletado. Nos outros quatro – dois preços "
    "alterados, um jogo retirado do acervo e um indisponível –, a página salva no dia da coleta mostra o valor "
    "gravado, e a diferença vem, portanto, de mudança da fonte, e não de erro de leitura. O limite superior da "
    "taxa de erro é de 1,88% (Wilson, 95%). Os 49 jogos sorteados nas 11 casas com lista prévia estão todos no "
    "acervo; como são poucos, o limite só desse grupo é de 7,27%. "
)
TROCAS = [
    ("extraídos por inteligência artificial. ", "extraídos por inteligência artificial. " + RESULTADO),
    ("200 avaliações sorteadas conferidas;", "200 avaliações e 200 jogos dos acervos sorteados e conferidos;"),
    (", salvo a extração dos títulos, cuja conferência por amostra está em andamento.",
     " – a extração dos títulos, por amostra (seção 3.2.1)."),
]


def troca(texto, nome):
    for antes, _ in TROCAS:
        assert texto.count(antes) == 1, (nome, antes, texto.count(antes))
    for antes, depois in TROCAS:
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
