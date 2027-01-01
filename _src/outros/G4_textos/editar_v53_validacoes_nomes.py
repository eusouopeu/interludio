"""
TCC_luderia_v53_alteracoes-parecer.docx, 15/12/2026, a pedido do autor: os nomes das quatro
validações seguem os do 10.4 em todo o texto (inventário do _docs/_instrucoes/0_coerencia.md).
- Resumo e abstract: a segunda validação era a "curva de horários de pico em Salvador", nome da
  versão de 10/12; no 10.4 ela é o fluxo dos dias comuns (contagem de terça a quinta na São Jogue).
- Quadro do 7.7 (linha 1): "ticket local e noites de jogos" misturava nome de validação e teste;
  passa aos nomes do 10.4 (ticket médio local e capacidade de captar clientes).

Uso: python3 _src/outros/G4_textos/editar_v53_validacoes_nomes.py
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
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v53_alteracoes-parecer.docx"

TROCAS = [
    ("a curva de horários de pico em Salvador, o ticket médio local",
     "o fluxo dos dias comuns, o ticket médio local"),
    ("the peak-hour curve in Salvador, the local average ticket",
     "the flow on ordinary weekdays, the local average ticket"),
    ("fluxo dos dias comuns, ticket local e noites de jogos",
     "fluxo dos dias comuns, ticket médio local e captação de clientes"),
]


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot()
    for velho, novo in TROCAS:
        n = trocar_todos(corpo, velho, novo)
        if n != 1:
            raise SystemExit(f"{velho[:50]}: {n} ocorrências, esperava 1")
        print(f"ok: {velho[:50]}")
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp")
    with zipfile.ZipFile(DOCX) as zi, zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            zo.write(tmp / item.filename, item.filename) if not item.is_dir() else None
    shutil.move(saida, DOCX)
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
