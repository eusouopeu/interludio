"""
Reduz o recuo vertical das células do corpo de tabelas e quadros do v54 de
0,15 cm (85 twips) para 0,1 cm (57 twips). O cabeçalho dos quadros fica em 0,2 cm.

Uso: python3 _src/outros/G4_textos/editar_v54_recuo_celulas.py
"""
import re
import zipfile

from editar_v54_correcoes_banca import DOCX, grava

ANTIGO, NOVO = "85", "57"

with zipfile.ZipFile(DOCX) as z:
    x = z.read("word/document.xml").decode()


def reduz(m):
    return re.sub(r"<w:(?:top|bottom)\b[^>]*>", lambda t: t[0].replace(f'w:w="{ANTIGO}"', f'w:w="{NOVO}"'), m[0])


novo, n = re.subn(r"<w:(tcMar|tblCellMar)>.*?</w:\1>", reduz, x, flags=re.S)
assert novo != x, "nenhum recuo de 85 twips encontrado"
# células do corpo que herdam o recuo da tabela
herda = 0
for t in re.findall(r"<w:tbl>.*?</w:tbl>", novo, re.S):
    if re.search(r'<w:tblCellMar>(?:(?!</w:tblCellMar>).)*w:w="113"', t, re.S):
        for linha in re.findall(r"<w:tr\b.*?</w:tr>", t, re.S)[1:]:
            herda += sum(not re.search(r'<w:tcMar>(?:(?!</w:tcMar>).)*<w:top', c, re.S) for c in re.findall(r"<w:tc>.*?</w:tc>", linha, re.S))
grava(DOCX, {"word/document.xml": novo.encode()})
print(n, "blocos de margem lidos; células do corpo que herdam 113:", herda)

# Quadro E1: a coluna "Otimista" quebrava os números no meio ("15.416,8 / 3")
VELHAS = [618, 1997, 1297, 1186, 1075, 1935, 954]
NOVAS = [618, 1950, 1297, 1186, 1186, 1871, 954]
assert sum(VELHAS) == sum(NOVAS)
with zipfile.ZipFile(DOCX) as z:
    x = z.read("word/document.xml").decode()


def larguras(m):
    t = m[0]
    if [int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"', t)] != VELHAS:
        return t
    it = iter(NOVAS)
    t = re.sub(r'(<w:gridCol w:w=")\d+', lambda g: g[1] + str(next(it)), t)

    def linha(l):
        cels = re.findall(r"<w:tc>", l[0])
        if len(cels) != len(NOVAS):
            return l[0]
        it = iter(NOVAS)
        return re.sub(r"<w:tcW\b[^>]*/>", lambda c: re.sub(r'w:w="\d+"', f'w:w="{next(it)}"', c[0]), l[0])
    return re.sub(r"<w:tr\b.*?</w:tr>", linha, t, flags=re.S)


y = re.sub(r"<w:tbl>.*?</w:tbl>", larguras, x, flags=re.S)
assert y != x, "Quadro E1 não encontrado"
grava(DOCX, {"word/document.xml": y.encode()})
