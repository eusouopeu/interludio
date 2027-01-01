"""
TCC_luderia_v54.docx, 18/12/2026, a pedido do autor: nomes das variáveis da recodificação cega
iguais aos da página "Dados e auditorias" do Notion (Apêndice F, Tabelas F1 e F2, e o 3.3).
- Temas (elogio e crítica) → Temas e polaridade
- Contexto (da visita) → Ocasião e companhia
- Frequência de visita declarada → Frequência relatada
- Intenção de voltar → Intenção de retorno

Uso: python3 _src/outros/G4_textos/editar_v54_variaveis_recodificacao.py
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_comentarios_autor import trocar_todos  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v54.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# (velho, novo, ocorrências esperadas)
TROCAS = [
    ("o contexto da visita ficou como dado exploratório e a frequência declarada foi excluída",
     "a variável ocasião e companhia ficou como dado exploratório e a frequência relatada foi excluída", 1),
    ("O contexto da visita, sem polaridade, é exploratório",
     "A variável ocasião e companhia, sem polaridade, é exploratória", 1),
    ("a frequência de visita e a intenção de voltar não foram comparadas",
     "a frequência relatada e a intenção de retorno não foram comparadas", 1),
    ("inclusive o contexto da visita e a frequência de visita declarada",
     "inclusive a ocasião e companhia e a frequência relatada", 1),
    ("agrupado nos temas e no contexto", "agrupado nos temas e em ocasião e companhia", 1),
    ("Temas (elogio e crítica)", "Temas e polaridade", 3),
    ("Frequência de visita declarada", "Frequência relatada", 2),
    ("Intenção de voltar", "Intenção de retorno", 2),
]
# Células cujo texto inteiro é "Contexto" (Tabelas F1 e F2); "Contexto da taxa de desconto" fica
CELULA = ("Contexto", "Ocasião e companhia", 3)


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot()
    for velho, novo, esperado in TROCAS:
        n = trocar_todos(corpo, velho, novo)
        if n != esperado:
            raise SystemExit(f"{velho[:50]}: {n} ocorrências, esperava {esperado}")
        print(f"ok ({n}): {velho[:50]}")
    n = 0
    for p in corpo.iter(W + "p"):
        ts = list(p.iter(W + "t"))
        if "".join(t.text or "" for t in ts) == CELULA[0]:
            ts[0].text = CELULA[1]
            for t in ts[1:]:
                t.text = ""
            n += 1
    if n != CELULA[2]:
        raise SystemExit(f"Contexto: {n} células, esperava {CELULA[2]}")
    print(f"ok ({n}): células Contexto")
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp")
    with zipfile.ZipFile(DOCX) as zi, zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            zo.write(tmp / item.filename, item.filename) if not item.is_dir() else None
    shutil.move(saida, DOCX)
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
