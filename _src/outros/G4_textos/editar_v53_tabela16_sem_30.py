"""
Tabela 16 do v53 sem as colunas de -30% e +30% do ticket médio (pedido do autor, 11/12/2026): a matriz
fica com -20% a +20%, e sai a frase do 9.5 sobre o ticket 30% acima.

Uso: python3 _src/outros/G4_textos/editar_v53_tabela16_sem_30.py
"""
import shutil
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

from editar_v53_comentarios_autor import DOCX, ROOT, q, texto, trocar_todos


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    doc = etree.parse(str(tmp / "word" / "document.xml"))
    body = doc.getroot().find(q("body"))

    tab = next(t for t in body.iter(q("tbl")) if "4,73 (três menores)" in texto(t))
    larg = [2061] + [1402] * 5
    grid = tab.find(q("tblGrid"))
    cols = grid.findall(q("gridCol"))
    assert len(cols) == 8
    for gc in (cols[1], cols[7]):
        grid.remove(gc)
    for gc, w in zip(grid.findall(q("gridCol")), larg):
        gc.set(q("w"), str(w))
    for tr in tab.findall(q("tr")):
        tcs = tr.findall(q("tc"))
        assert len(tcs) == 8
        for tc in (tcs[1], tcs[7]):
            tr.remove(tc)
        for tc, w in zip(tr.findall(q("tc")), larg):
            tc.find(f"{q('tcPr')}/{q('tcW')}").set(q("w"), str(w))
    cab = [texto(tc) for tc in tab.findall(q("tr"))[0].findall(q("tc"))]
    assert cab[1].startswith("R$ 64,54") and cab[-1].startswith("R$ 96,80"), cab

    trocar_todos(body, ", e um ticket 30% acima, até o fluxo pessimista.", ".")

    doc.write(str(tmp / "word" / "document.xml"), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    shutil.rmtree(tmp)
    print("OK:", DOCX.relative_to(ROOT))


if __name__ == "__main__":
    main()


def nota_tabela17():
    """Nota da Tabela 17: de onde vêm as 6,02 horas de pico equivalentes (pergunta do autor, 11/12/2026)."""
    from editar_v53_comentarios_autor import linkar
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    doc = etree.parse(str(tmp / "word" / "document.xml"))
    body = doc.getroot().find(q("body"))
    trocar_todos(body, "horas de pico equivalentes por dia aberto, de 6,02 em média;", NOVO)
    linkar(body, "horários de pico (seção 6.6)", "6.6", "_Secao_6_6")
    doc.write(str(tmp / "word" / "document.xml"), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    shutil.rmtree(tmp)
    print("OK nota da Tabela 17")


NOVO = ("horas de pico equivalentes por dia aberto, isto é, quantas horas no fluxo do pico somariam o movimento do "
        "dia inteiro, lidas da curva de horários de pico (seção 6.6): 7,69 na sexta e no sábado e 4,90 de terça a "
        "quinta, com média ponderada de 6,02 nos cinco dias abertos ((7,69 × 2 + 4,90 × 3) ÷ 5);")
