"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho), 12/12/2026, a pedido do autor:
- Quadro 5: kappa da última rodada (3ª, 16/11/2026, Tabela F2), 0,79, no lugar de 0,84 (rodada 2) (D165);
- 7.3: a convenção coletiva de 2024/2026 venceu em 30/04/2026 e, sem documento da nova, o plano usa os
  valores dela como referência (parecer, item m; L53). Nova busca em 12/12/2026 sem a CCT 2026/2027 de
  Salvador: os PDFs "2026/2027" do sindbares.com.br são do Espírito Santo.

Uso: python3 _src/outros/G4_textos/editar_v53_kappa_cct.py
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_auditorias import DOCX, paragrafo, trocar_vermelho  # noqa: E402
from editar_v53_comentarios_autor import q, texto  # noqa: E402

CCT_VELHO = ("Essa convenção vigorou de 1º de maio de 2024 a 30 de abril de 2026; nas buscas feitas em dezembro de "
             "2026, a convenção seguinte não foi localizada, e o modelo mantém os 35%.")
CCT_NOVO = ("Embora essa convenção tenha vigorado só até 30 de abril de 2026, nenhum documento de uma nova convenção "
            "foi localizado nas buscas feitas em dezembro de 2026, e o plano usa os valores dela como referência.")
K_VELHO = "Recodificação cega (kappa de 0,84)"
K_NOVO = "Recodificação cega (kappa de 0,79 na última rodada)"


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    trocar_vermelho(paragrafo(corpo, "Os funcionários trabalham cinco dias por semana"), CCT_VELHO, CCT_NOVO)
    ps = [p for p in corpo.iter(q("p")) if texto(p).startswith(K_VELHO)]
    assert len(ps) == 1, len(ps)
    trocar_vermelho(ps[0], K_VELHO, K_NOVO)
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("ok:", DOCX.name)


if __name__ == "__main__":
    main()
