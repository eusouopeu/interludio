"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho), 12/12/2026, a pedido do autor: o 3.2.1 e o
Quadro 5 passam a dizer que as auditorias foram feitas quase um mês depois da coleta (16/11 → 12/12/2026).

Simulação de tolerância (valores da página reconstruídos das observações do Notion):
- Maps avaliações e Instagram seguidores e posts: os 10 valores fora de ±5% ficam entre -5,8% e +8,5%
  (9 acima, 1 abaixo); com ±10%, nenhum fica fora;
- horários de pico: 27 de 168 barras fora de ±10 pontos; 9 (5,4%) fora de ±15; 2 (1,2%) fora de ±20.

Uso: python3 _src/outros/G4_textos/editar_v53_auditorias_intervalo.py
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
from editar_v53_horarios_pico import quadro5 as _q5  # noqa: E402,F401

TROCAS = [
    ("De cada concorrente, são registrados",
     "Os números fora da faixa – avaliações em 4 casas, seguidores e posts em 3 perfis cada – ficaram, salvo os "
     "posts de um perfil, acima do teto, efeito do crescimento das contas entre a coleta de novembro e a "
     "conferência, e não de erro de leitura.",
     "A conferência foi feita quase um mês depois da coleta, e os números fora da faixa – avaliações em 4 casas, "
     "seguidores e posts em 3 perfis cada – ficaram todos a menos de 10% do valor coletado e, salvo os posts de um "
     "perfil, acima dele: sinal de contas que cresceram nesse intervalo, e não de erro de leitura."),
    ("De cada concorrente, são registrados",
     "passaram da tolerância de 10 pontos, sem direção definida – a diferença média foi de 1,2 ponto. A diferença "
     "soma o erro de leitura e a atualização do índice pelo Google;",
     "passaram da tolerância de 10 pontos, e 9 (5%), da de 15, sem direção definida – a diferença média foi de 1,2 "
     "ponto. Como o Google recalcula o índice com frequência e a conferência veio quase um mês depois da coleta, a "
     "diferença soma essa atualização e o erro de leitura;"),
]
Q5_VELHO = "27 de 168 barras conferidas (16%) a mais de 10 pontos, sem direção definida"
Q5_NOVO = ("27 de 168 barras conferidas (16%) a mais de 10 pontos e 9 a mais de 15, sem direção definida; índice "
           "recalculado pelo Google no mês entre a coleta e a conferência")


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
    tcs = [tc for tc in corpo.iter(q("tc")) if texto(tc) == Q5_VELHO]
    assert len(tcs) == 1, len(tcs)
    ts = list(tcs[0].iter(q("t")))
    ts[0].text = Q5_NOVO
    for t in ts[1:]:
        t.text = ""
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("ok:", DOCX.name)


if __name__ == "__main__":
    main()
