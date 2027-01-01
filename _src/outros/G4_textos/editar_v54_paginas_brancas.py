"""Tira as duas páginas em branco do Apêndice A do v54 (31/12/2026).

Um parágrafo vazio com quebra de página caía sozinho na página seguinte quando a anterior terminava cheia.
A quebra passa para o próprio parágrafo seguinte ("quebrar página antes"): a legenda da Tabela A1 e o que cita a Tabela A2.

Uso: editar_v54_paginas_brancas.py [docx]. Depois: editar_v54_correcoes_banca.py paginas <pdf>
"""
import re
import sys
import zipfile
from pathlib import Path

from editar_v54_correcoes_banca import DOCX, grava

ALVOS = ('w:name="_Lista_Tabela_A1"', 'A Tabela </w:t></w:r><w:hyperlink w:anchor="_Lista_Tabela_A2"')


def main():
    docx = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    with zipfile.ZipFile(docx) as z:
        x = z.read("word/document.xml").decode()
    for alvo in ALVOS:
        assert x.count(alvo) == 1, alvo
        a = x.rfind("<w:p>", 0, x.index(alvo))
        b = x.rfind("<w:p>", 0, a)
        vazio = x[b:a]
        assert '<w:br w:type="page"/>' in vazio and not re.sub(r"<[^>]+>", "", vazio).strip(), "já aplicado"
        e = x.index("</w:pPr>", a)
        ppr = re.sub(r"<w:pageBreakBefore[^>]*/>", "", x[a:e])
        ppr = re.sub(r"(<w:pStyle [^>]*/>)", r"\1<w:pageBreakBefore/>", ppr, count=1)
        x = x[:b] + ppr + x[e:]
    grava(docx, {"word/document.xml": x.encode()})
    print("ok", docx)


if __name__ == "__main__":
    main()
