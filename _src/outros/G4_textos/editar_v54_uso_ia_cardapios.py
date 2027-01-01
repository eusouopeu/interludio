"""Corrige no v54 a origem por IA ou por script (31/12/2026, pedido do autor).

3.3: a transcrição dos cardápios em foto, imagem ou PDF vira a sexta frente de uso de IA, com os scripts
que trataram o resto; os horários de pico passam a constar como lidos por script.
3.6, Quadro 5: sai "índice lido das barras por inteligência artificial" (a leitura foi do userscript
maps_horarios_pico e, na São Jogue de Pernambués, do B1b_horarios_pico_prints.py).

Uso: editar_v54_uso_ia_cardapios.py [docx]   (sem argumento, altera o v54 e o espelho do cap. 3)
"""
import sys
from pathlib import Path

from editar_v54_correcoes_banca import CAP, DOCX, grava, troca
import zipfile

TROCAS = [
    ("O trabalho usou inteligência artificial em cinco frentes", "O trabalho usou inteligência artificial em seis frentes"),
    ("a extração dos títulos de sete acervos de jogos, a codificação",
     "a extração dos títulos de sete acervos de jogos, a transcrição dos cardápios, a codificação"),
    ("a extração dos títulos, por amostra (seção 3.2.1).",
     "a extração dos títulos e a transcrição dos cardápios, por amostra (seção 3.2.1). Nos cardápios em foto, em "
     "imagem ou em PDF, a inteligência artificial leu os itens e os preços; já os cardápios digitais legíveis por "
     "código foram extraídos por script, e outro script reuniu os itens em uma planilha. Os horários de "
     "pico também foram lidos por script, sem inteligência artificial."),
    ("Índice lido das barras por inteligência artificial",
     "Horários de pico lidos por script e recalculados pelo Google entre a coleta e a conferência"),
    ("sem direção definida; índice recalculado pelo Google no mês entre a coleta e a conferência", "sem direção definida"),
]


def quebra_do_cap4(x):
    """Passa a quebra manual, que ficava no parágrafo da fonte do Quadro 5, para o título do cap. 4 (sem isso,
    a fonte ia sozinha para outra página)."""
    i = x.index('w:name="_Secao_4"')
    ini = x.rindex('<w:pStyle w:val="Heading1"/>', 0, i)
    b = x.rindex('<w:br w:type="page"/>', 0, ini)
    r = x.rindex("<w:r>", 0, b)
    f = x.index("</w:r>", b) + len("</w:r>")
    assert x[f:f + 6] == "</w:p>" and ini - f < 60, (x[f:f + 20], ini - f)
    h = '<w:pStyle w:val="Heading1"/>'
    p = x.rindex("<w:p>", 0, r)
    fonte = troca(x[p:r], 'w:before="60" w:after="240"', 'w:before="0" w:after="240"', 1, "fonte do Quadro 5")
    return x[:p] + fonte + x[f:ini] + h + "<w:pageBreakBefore/>" + x[ini + len(h):]


def main():
    docx = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    with zipfile.ZipFile(docx) as z:
        x = z.read("word/document.xml").decode()
    for a, d in TROCAS:
        x = troca(x, a, d, 1, docx.name)
    x = quebra_do_cap4(x)
    if len(sys.argv) == 1:
        md = CAP / "3_metodologia.md"
        t = md.read_text(encoding="utf-8")
        for a, d in TROCAS:
            t = troca(t, a, d, 1, md.name)
        md.write_text(t, encoding="utf-8")
    grava(docx, {"word/document.xml": x.encode()})
    print("aplicado em", docx.name)


if __name__ == "__main__":
    main()
