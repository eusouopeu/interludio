"""
Planilha com os quadros do texto, lidos do docx em vigor.

Lê o `textos-tcc/TCC_luderia_v<n>.docx` de maior número (fonte da verdade; a cópia de trabalho `_v<n>_<sufixo>.docx`, quando existe) e grava
`textos-tcc/planilhas/quadros_do_texto.xlsx`: aba "sumario" (quadro, título, seção e
fonte) e uma aba por quadro, na ordem do texto, com título, cabeçalho, linhas, fonte
e nota. Quadros são texto: Arial 10, fundo branco e grade completa (skill
formatacao-tabelas-xlsx). Rodar de novo a cada versão do docx que mexer num quadro.

Uso: python3 _src/outros/G1_planilhas/gerar_quadros_do_texto.py
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.hyperlink import Hyperlink

ROOT = Path(__file__).resolve().parents[3]
TEXTOS = ROOT / "textos-tcc"
SAIDA = TEXTOS / "planilhas" / "quadros_do_texto.xlsx"

FONTE = Font(name="Arial", size=10, color="000000")
NEGRITO = Font(name="Arial", size=10, color="000000", bold=True)
LINK = Font(name="Arial", size=10, color="0563C1", underline="single")
LINHA = Side(style="thin", color="000000")
GRADE = Border(left=LINHA, right=LINHA, top=LINHA, bottom=LINHA)
ESQ = Alignment(horizontal="left", vertical="top", wrap_text=True)
CEN = Alignment(horizontal="center", vertical="center", wrap_text=True)


def docx_atual() -> Path:
    """Maior versão; dentro dela, a cópia de trabalho (ex.: `_v53_alteracoes-parecer.docx`; `_v-entregue` não tem número e fica fora) vence a base,
    porque é a que o autor está editando."""
    def chave(p: Path):
        m = re.search(r"_v(\d+)(_[^.]+)?\.docx$", p.name)
        return (int(m.group(1)), bool(m.group(2))) if m else (-1, False)
    return max(TEXTOS.glob("TCC_luderia_v*.docx"), key=chave)


def sombreada(celula) -> bool:
    """Célula vazia com fundo colorido (barras do cronograma): vira "■" na planilha, que é toda branca."""
    shd = celula._tc.find(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}shd")
    cor = shd.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}fill") if shd is not None else None
    return bool(cor) and cor.upper() not in ("AUTO", "FFFFFF", "F3F4F6")  # F3F4F6: zebrado


def quadros(doc) -> list[dict]:
    """Percorre o corpo em ordem: guarda a última seção numerada e cada quadro com sua fonte e nota."""
    saida, secao, legenda, atual = [], "", None, None
    for el in doc.element.body.iterchildren():
        tag = el.tag.split("}")[1]
        if tag == "p":
            par = Paragraph(el, doc)
            t = par.text.strip()
            estilo = (par.style.name or "") if par.style is not None else ""
            if estilo.startswith("Heading") or re.match(r"^APÊNDICE [A-Z] ", t) or re.match(r"^\d+(\.\d+)* ", t) and t.upper() == t:
                if t:
                    secao = t
            if re.match(r"^Quadro \S+ – ", t) and "\t" not in t:
                legenda, atual = t, None
            elif atual is not None and t.startswith(("Fonte:", "Nota:")):
                atual["rodape"].append(t)
            elif atual is not None and t:
                atual = None
        elif tag == "tbl" and legenda:
            linhas = []
            for r in Table(el, doc).rows:
                cel, vistas = [], set()
                for c in r.cells:  # células mescladas aparecem repetidas
                    if id(c._tc) in vistas:
                        cel.append("")
                        continue
                    vistas.add(id(c._tc))
                    cel.append(c.text.strip() or ("■" if sombreada(c) else ""))
                linhas.append(cel)
            num, titulo = re.match(r"^(Quadro \S+) – (.+)$", legenda).groups()
            atual = dict(num=num, titulo=titulo, secao=secao, linhas=linhas, rodape=[])
            saida.append(atual)
            legenda = None
    return saida


def aba(wb, q):
    ws = wb.create_sheet(q["num"])
    ncol = max(len(r) for r in q["linhas"])
    ws.cell(1, 1, f"{q['num']} – {q['titulo']}").font = NEGRITO
    ws.cell(1, 1).alignment = CEN
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
    for i, linha in enumerate(q["linhas"], 2):
        for j, v in enumerate(linha, 1):
            c = ws.cell(i, j, v)
            c.font = NEGRITO if i == 2 else FONTE
            c.alignment = CEN if i == 2 else ESQ
            c.border = GRADE
    r = len(q["linhas"]) + 2
    for t in q["rodape"]:
        ws.cell(r, 1, t).font = FONTE
        ws.cell(r, 1).alignment = ESQ
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncol)
        ws.row_dimensions[r].height = 15 * max(1, len(t) // (18 * ncol) + 1)
        r += 1
    for j in range(1, ncol + 1):
        maior = max(len(str(l[j - 1])) if j <= len(l) else 0 for l in q["linhas"])
        ws.column_dimensions[get_column_letter(j)].width = min(60, max(12, maior * 0.55 + 4))


def main():
    arq = docx_atual()
    qs = quadros(Document(arq))
    wb = Workbook()
    ws = wb.active
    ws.title = "sumario"
    ws.cell(1, 1, f"Quadros do texto do trabalho ({arq.name})").font = NEGRITO
    ws.cell(1, 1).alignment = CEN
    ws.merge_cells("A1:D1")
    for j, h in enumerate(["Quadro", "Título", "Seção", "Fonte"], 1):
        c = ws.cell(2, j, h)
        c.font, c.alignment, c.border = NEGRITO, CEN, GRADE
    for i, q in enumerate(qs, 3):
        fonte = next((t for t in q["rodape"] if t.startswith("Fonte:")), "")
        for j, v in enumerate([q["num"], q["titulo"], q["secao"], fonte], 1):
            c = ws.cell(i, j, v)
            c.font, c.alignment, c.border = FONTE, ESQ, GRADE
        # título com link interno para a aba do quadro, como no sumário das planilhas de tabelas
        cel_t = ws.cell(i, 2)
        cel_t.hyperlink = Hyperlink(ref=cel_t.coordinate, location=f"'{q['num']}'!A1")
        cel_t.font = LINK
    for col, w in zip("ABCD", (12, 50, 45, 60)):
        ws.column_dimensions[col].width = w
    for q in qs:
        aba(wb, q)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    wb.save(SAIDA)
    print(f"{SAIDA.relative_to(ROOT)}: {len(qs)} quadros de {arq.name}")
    for q in qs:
        print(f"  {q['num']:10} {len(q['linhas']):3} linhas | {q['secao'][:40]:40} | {q['titulo'][:50]}")


if __name__ == "__main__":
    main()
