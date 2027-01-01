"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho), 12/12/2026: auditoria 2A completa.

O autor conferiu, no banco "2A - Auditoria Avaliações" do Notion, as 200 avaliações da amostra de 16/11/2026
(semente 20261015, estrato = estabelecimento, 62 casas):
- 195 encontradas e no idioma original: texto e nota conferem nas 195; gasto por pessoa conferido nas 46 em que a
  coleta trouxe o valor e notas por aspecto nas 77, sem nenhum "diverge" nem "faltou na coleta";
- 1 não encontrada (60 Minutos Escape, Hamburgueria e Boardgames) e 4 traduzidas pelo Google (Gruta BSB,
  Game Of Boards, LudoCafé e Ludoteca BGC), sem comparação de texto;
- 0 erros em 195: limite superior de Wilson (95%) de 1,9% para a taxa de erro do script (só na documentação; o
  texto não usa o intervalo desde 09/11/2026).

Texto novo em vermelho: 3.2.2, Quadro 4 e Quadro 5. Roda depois de editar_v53_auditorias.py.

Uso: python3 _src/outros/G4_textos/editar_v53_avaliacoes_200.py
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
    ("O Bloco B2 abrange",
     "das quais 104 foram conferidas à mão até 12 de dezembro de 2026. Nas 101 encontradas, texto, nota, gasto por "
     "pessoa e notas por aspecto conferem com a página; uma avaliação não foi encontrada, e duas aparecem traduzidas, "
     "o que impede comparar o texto. As 96 restantes ficam como limitação (seção 3.6).",
     "todas conferidas à mão até 12 de dezembro de 2026. Nas 195 encontradas no idioma original, texto e nota "
     "conferem com a página, assim como o gasto por pessoa e as notas por aspecto nas avaliações em que a coleta os "
     "trouxe (46 e 77). Uma avaliação não foi encontrada, e quatro aparecem traduzidas pelo Google, o que impede "
     "comparar o texto."),
    ("Conferência manual das 63 casas no Google Maps",
     "104 de 200 avaliações sorteadas conferidas",
     "200 avaliações sorteadas conferidas"),
    ("Recodificação cega (kappa de 0,79",
     "conferência do script em 104 de 200 avaliações sorteadas, sem divergência nas 101 encontradas",
     "conferência do script em 200 avaliações sorteadas, sem divergência nas 195 encontradas"),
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
