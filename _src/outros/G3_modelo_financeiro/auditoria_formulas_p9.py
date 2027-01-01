"""Lista os padrões de fórmula da planilha financeira (P9_financeiro.xlsx) para auditoria.

Um padrão é o conjunto de células de uma mesma linha de uma aba cuja fórmula, escrita
em referência relativa (R1C1), é a mesma: as 60 colunas de "Pessoas atendidas" em
receitas formam um padrão; células da linha com fórmula diferente formam outro.
Conferir um exemplar de cada padrão confere todas as células dele.

Saída: textos-tcc/planilhas/_auditoria/P9_auditoria_formulas.csv, uma linha por padrão,
com a fórmula exemplar, o valor calculado guardado no arquivo e os nomes definidos que
ela usa (P_R09 etc.), já resolvidos para a célula e o rótulo de origem. O arquivo não
guarda valores (é gravado pelo openpyxl): o valor vem de uma cópia recalculada no
LibreOffice, no cenário salvo na planilha (premissas!D2).
"""
import csv
import re
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

RAIZ = Path(__file__).resolve().parents[3]
PLANILHA = RAIZ / "textos-tcc/planilhas/P9_financeiro.xlsx"
SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
SAIDA = RAIZ / "textos-tcc/planilhas/_auditoria/P9_auditoria_formulas.csv"

REF = re.compile(r"(?<![A-Za-z_\d])(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(])")
NOME = re.compile(r"\b([A-Z][A-Z0-9_]*)\b(?![(!])")


def r1c1(formula, linha, coluna):
    """Reescreve as referências A1 em R1C1 relativo à célula, fora das strings."""

    def troca(m):
        c = column_index_from_string(m.group(2))
        r = int(m.group(4))
        rr = f"R{r}" if m.group(3) else f"R[{r - linha}]"
        cc = f"C{c}" if m.group(1) else f"C[{c - coluna}]"
        return rr + cc

    partes = re.split(r'("[^"]*")', formula)
    return "".join(p if p.startswith('"') else REF.sub(troca, p) for p in partes)


def intervalos(colunas):
    """[3, 4, 5, 9] → 'C:E, I' (colunas contíguas viram intervalo)."""
    blocos, ini, ant = [], colunas[0], colunas[0]
    for c in colunas[1:] + [None]:
        if c is not None and c == ant + 1:
            ant = c
            continue
        a, b = get_column_letter(ini), get_column_letter(ant)
        blocos.append(a if ini == ant else f"{a}:{b}")
        if c is not None:
            ini = ant = c
    return ", ".join(blocos)


def rotulo_linha(ws, linha):
    a = ws.cell(linha, 1).value
    b = ws.cell(linha, 2).value
    a = "" if a is None else str(a).strip()
    # Na aba premissas a coluna A é o código (O01, R09); o nome está na B
    if len(a) <= 4 and isinstance(b, str) and not b.startswith("="):
        return f"{a} {b.strip()}".strip()
    return a


def cabecalho_coluna(ws, linha, coluna):
    """Primeiro texto acima da célula, na mesma coluna (o cabeçalho dela)."""
    for r in range(linha - 1, 0, -1):
        v = ws.cell(r, coluna).value
        if isinstance(v, str) and not v.startswith("="):
            return v.strip()
    return ""


def recalculada(tmp: Path) -> Path:
    """Copia recalculada pelo LibreOffice, com perfil próprio (funciona com o app aberto)."""
    perfil = (tmp / "perfil").as_uri()
    subprocess.run([SOFFICE, f"-env:UserInstallation={perfil}", "--headless", "--calc",
                    "--convert-to", "xlsx", "--outdir", str(tmp / "out"), str(PLANILHA)],
                   check=True, capture_output=True, timeout=180)
    return tmp / "out" / PLANILHA.name


def main():
    wb = openpyxl.load_workbook(PLANILHA)
    with tempfile.TemporaryDirectory() as tmp:
        wv = openpyxl.load_workbook(recalculada(Path(tmp)), data_only=True)

    nomes = {}
    for nome, d in wb.defined_names.items():
        alvo = d.attr_text
        aba, _, cel = alvo.partition("!")
        cel = cel.replace("$", "")
        rot = ""
        if aba in wb.sheetnames and REF.fullmatch(cel):
            m = REF.fullmatch(cel)
            rot = rotulo_linha(wb[aba], int(m.group(4)))
        nomes[nome] = f"{nome} = {aba}!{cel}" + (f" ({rot})" if rot else "")

    grupos = defaultdict(list)
    ordem_abas = {n: i for i, n in enumerate(wb.sheetnames)}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cel in row:
                v = cel.value
                if isinstance(v, str) and v.startswith("="):
                    grupos[(ws.title, cel.row, r1c1(v, cel.row, cel.column))].append(cel)

    linhas = []
    for (aba, linha, padrao), cels in grupos.items():
        ws, wsv = wb[aba], wv[aba]
        cels.sort(key=lambda c: c.column)
        ex = cels[0]
        rot = rotulo_linha(ws, linha)
        cols = intervalos([c.column for c in cels])
        usados = sorted(set(NOME.findall(ex.value)) & set(nomes))
        valor = wsv[ex.coordinate].value
        if isinstance(valor, float):
            valor = round(valor, 6)
        linhas.append({
            "id": f"{aba}!{linha} {cols} – {rot}" if rot else f"{aba}!{linha} {cols}",
            "aba": aba,
            "linha": linha,
            "rotulo_linha": rot,
            "cabecalho_coluna": cabecalho_coluna(ws, linha, ex.column),
            "colunas": cols,
            "n_formulas": len(cels),
            "celula_exemplar": ex.coordinate,
            "formula_exemplar": ex.value,
            "valor_exemplar": "" if valor is None else valor,
            "nomes_usados": " | ".join(nomes[n] for n in usados),
            "padrao_r1c1": padrao,
            "_ordem": (ordem_abas[aba], linha, cels[0].column),
        })

    linhas.sort(key=lambda d: d["_ordem"])
    for d in linhas:
        del d["_ordem"]

    total = sum(d["n_formulas"] for d in linhas)
    contagem = sum(
        1 for ws in wb.worksheets for row in ws.iter_rows() for c in row
        if isinstance(c.value, str) and c.value.startswith("=")
    )
    assert total == contagem, (total, contagem)

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    with SAIDA.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    print(f"{len(linhas)} padrões, {total} fórmulas → {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
