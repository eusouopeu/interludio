"""Reclassifica no v54 (3.2.1) as quatro divergências da auditoria dos acervos como inconclusivas, fora da
taxa de erro: 0 em 196, Wilson 1,92% (decisão do autor, 19/12/2026). Roda depois de
editar_v54_auditoria_acervos.py. Troca só o texto no document.xml e no espelho 3_metodologia.md.
"""
import os
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v54.docx"
MD = RAIZ / "textos-tcc" / "capitulos" / "3_metodologia.md"

ANTES = (
    "Nos outros quatro – dois preços alterados, um jogo retirado do acervo e um indisponível –, a página salva no "
    "dia da coleta mostra o valor gravado, e a diferença vem, portanto, de mudança da fonte, e não de erro de "
    "leitura. O limite superior da taxa de erro é de 1,88% (Wilson, 95%). "
)
DEPOIS = (
    "Os outros quatro – dois com preço diferente, um ausente do acervo e um indisponível – são inconclusivos e "
    "ficam fora da taxa de erro, pois a página salva no dia da coleta mostra o valor gravado. Sem erro nos 196 "
    "jogos, o limite superior da taxa é de 1,92% (Wilson, 95%). "
)


def troca(texto, nome):
    assert texto.count(ANTES) == 1, (nome, texto.count(ANTES))
    return texto.replace(ANTES, DEPOIS)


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
