"""
Alarga a coluna "Otimista" do Quadro E1 do v54, que quebrava os números no meio
("15.416,8 / 3"). A largura total do quadro não muda.

Uso: python3 _src/outros/G4_textos/editar_v54_quadro_e1.py
"""
import re
import zipfile

from editar_v54_correcoes_banca import DOCX, grava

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
