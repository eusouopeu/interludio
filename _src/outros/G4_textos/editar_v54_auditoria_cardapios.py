"""Inclui no v54 o encerramento da auditoria dos cardápios (B1.4A): 3.2.1, Quadros 4 e 5 (19/12/2026).

Roda depois de editar_v54_releitura_acervos.py. Troca só o texto no document.xml e no espelho
3_metodologia.md; as demais partes do .docx são copiadas como estão.
"""
import os
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v54.docx"
MD = RAIZ / "textos-tcc" / "capitulos" / "3_metodologia.md"

ANCORA = "o limite só desse grupo é de 7,27%. "
RESULTADO = (
    "Nos cardápios, foram sorteados 200 itens de 47 casas, mas a auditoria teve de ser encerrada antes da "
    "conferência de todas as linhas sorteadas: 127 itens tiveram o preço comparado com a fonte, 2 não foram "
    "encontrados e 71 ficaram sem conferência. Dois preços divergem, o de uma cerveja e o de um drink, e a base "
    "usada nas análises, atualizada em 16 de novembro de 2026, já traz os valores da fonte. Com 2 erros em 127 itens "
    "(1,6%), o limite superior da taxa é de 5,56% (Wilson, 95%), acima do critério de 5% adotado no trabalho. As 41 "
    "taxas de entrada conferidas, de 49 sorteadas, estão iguais à fonte. Como a conferência seguiu a ordem das casas, "
    "e não a do sorteio, esse resultado descreve apenas os itens conferidos. "
)
TROCAS = [
    (ANCORA, ANCORA + RESULTADO),
    ("200 avaliações e 200 jogos dos acervos sorteados e conferidos;",
     "200 avaliações e 200 jogos dos acervos sorteados e conferidos; 127 de 200 itens de cardápio sorteados;"),
    ("sem divergência nas 197 encontradas",
     "sem divergência nas 197 encontradas; conferência parcial dos cardápios, com 2 erros em 127 preços"),
]


def troca(texto, nome):
    assert RESULTADO not in texto, (nome, "já aplicado")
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
