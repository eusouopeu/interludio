"""Inclui no v54 (3.2.1) o resultado da releitura de dez jogos da auditoria dos acervos (19/12/2026).

Roda depois de editar_v54_acervos_inconclusivos.py. Troca só o texto no document.xml e no espelho
3_metodologia.md.
"""
import os
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v54.docx"
MD = RAIZ / "textos-tcc" / "capitulos" / "3_metodologia.md"

ANTES = "o limite superior da taxa é de 1,92% (Wilson, 95%). "
DEPOIS = ANTES + (
    "Como controle da própria conferência, dez dos jogos foram lidos de novo sem o valor coletado à vista, e os "
    "oito que têm preço repetiram o valor. "
)


def troca(texto, nome):
    assert texto.count(ANTES) == 1 and DEPOIS not in texto, (nome, texto.count(ANTES))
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
