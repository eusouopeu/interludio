"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho), 12/12/2026: auditoria do entorno no Google Maps.

O autor conferiu, no banco "1A - Auditoria Google Maps (entorno)" do Notion, os 91 itens da amostra de 15/11/2026
(13 casas sorteadas, semente 20261015; a Cineplay, de Florianópolis, não tem item):
- 21 itens contados pela coleta (15 shoppings com 1.000 avaliações ou mais e 6 estações): todos existem, estão no
  grupo certo e ficaram a até 50 m da distância coletada, sem trocar de raio;
- 70 itens não contados: 3 não existem (Shopping Contorno, ARENA STRIKE, "Shopping"), 6 não são shopping, 3 com grupo
  "similar"; 1 distância a mais de 50 m (Shopping Manhattan, 861 → 500 m) e 2 trocas de raio (Shopping Manhattan e
  Contorno Plaza, 502 → 483 m), nenhum com 1.000 avaliações ou mais;
- nenhum shopping cruza o corte de 1.000 avaliações; as 6 estações fora de ±5% nas avaliações não entram em contagem.
Nenhuma contagem a 500 m ou a 1.000 m muda (0 em 91; Wilson 95%, limite superior de 4,0%). A recontagem casa a casa
dos itens que faltaram (Completude) não foi feita.

Texto novo em vermelho: 3.2.1 e Quadro 4.

Uso: python3 _src/outros/G4_textos/editar_v53_entorno.py
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_auditorias import DOCX, paragrafo, trocar_vermelho  # noqa: E402
from editar_v53_comentarios_autor import q  # noqa: E402

TROCAS = [
    ("De cada concorrente, são registrados",
     "que dão as horas de pico equivalentes (R02 e R03).",
     "que dão as horas de pico equivalentes (R02 e R03). No entorno, o autor conferiu os 91 shoppings e estações que "
     "a coleta encontrou em volta de 13 casas sorteadas por metrópole, com semente fixa. Os 21 itens contados (15 "
     "shoppings de grande porte e 6 estações) existem, são do tipo registrado e ficaram a menos de 50 m da distância "
     "coletada. Os erros apareceram só entre os 70 não contados – 3 lugares que não existem, 6 que não são shopping e "
     "2 que mudam de raio –, todos com menos de 1.000 avaliações, e por isso nenhuma contagem a 500 m ou a 1.000 m "
     "muda. A busca de itens que a coleta tenha deixado de fora no raio não entrou nessa conferência."),
    ("Conferência manual das 63 casas no Google Maps",
     "com a coleta repetida no mesmo dia)",
     "com a coleta repetida no mesmo dia; entorno de 13 casas sorteadas, em 91 itens)"),
]


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    for inicio, velho, novo in TROCAS:
        trocar_vermelho(paragrafo(corpo, inicio), velho, novo)
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("ok:", DOCX.name)


if __name__ == "__main__":
    main()
