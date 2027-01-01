"""
Bloco B1 - amostra de auditoria da lista de estabelecimentos (Google Places):
fidelidade da nota média, do número de avaliações e do endereço à página do
Google Maps (_instrucoes/4_metodologia.md §3.4, etapa 1 do B1).

População: as 54 luderias do objeto (aprovadas na triagem manual, menos as que
saíram do objeto, mais as luderias novas do acervodejogos), lidas de
dados-agregados/B1_estabelecimentos/B1_resumo_estabelecimentos.xlsx. Até 15/10/2026 a população
era a lista de 164 candidatos antes da curadoria; por decisão do autor, a
auditoria cobre só as casas que entram nas análises.

Desenho: 20% dos estabelecimentos da população (arredondado para cima), estratificado
por capital do endereço e faixa de volume de avaliações (101 a 300, 301 a 1000,
mais de 1000), alocação proporcional pelos maiores restos e, dentro do estrato,
as menores chaves da semente (_src/extras/amostrar_auditoria.py).

Entradas: dados-agregados/B1_estabelecimentos/B1_resumo_estabelecimentos.xlsx (aba estabelecimentos; população)
          dados-agregados/B1_estabelecimentos/2_recorte/B1_curadoria_metro_f_av100.csv e
          dados-agregados/B1_acervo_jogos/B1_acervodejogos_luderias_novas.csv (data da coleta de cada casa)
          dados-agregados/B1_estabelecimentos/B1_notas_volume.csv (recoleta de nota e volume de 16/11/2026)
Saídas:
  dados-agregados/B1_estabelecimentos/_auditoria/B1_auditoria_estabelecimentos.csv
  dados-agregados/B1_estabelecimentos/_auditoria/auditoria_registro.csv (uma linha por sorteio)

Conferência: abrir link_google_maps e anotar nota_na_pagina e
volume_na_pagina como aparecem na página, e endereco_confere (sim/nao). Os
números são anotados, não julgados: nota e volume mudam desde data_coleta, e a
comparação (nota igual com uma casa decimal; volume na página maior ou igual ao
coletado) é feita depois, por script, com os dias decorridos ao lado.

Uso:
    python3 "_src/pyScripts/B1_Estabelecimentos/3_analise/B1a_auditoria_estabelecimentos.py"
    python3 "_src/pyScripts/B1_Estabelecimentos/3_analise/B1a_auditoria_estabelecimentos.py" --referencia-16-11
        (mantém as casas sorteadas e troca nota, volume e data pelos da recoleta de 16/11/2026)
    python3 "_src/pyScripts/B1_Estabelecimentos/3_analise/B1a_auditoria_estabelecimentos.py" --ampliar 14
        (acrescenta 14 casas sorteadas entre as de fora, mantendo as já conferidas)
"""
# Caminhos: _src/extras/ (log comum e sorteio); log em ../logs/
import sys
from pathlib import Path
_AQUI = Path(__file__).resolve()
sys.path[:0] = [*map(str, (_AQUI.parents[3] / "outros").glob("G[0-9]_*"))]
from log_execucao import registrar_execucao  # noqa: E402
if __name__ == "__main__":
    registrar_execucao(__file__)

import math

import pandas as pd

import amostrar_auditoria as aa

ROOT = Path(__file__).resolve().parents[4]
ENTRADA = ROOT / "dados-agregados" / "B1_estabelecimentos" / "B1_resumo_estabelecimentos.xlsx"
CURADORIA = ROOT / "dados-agregados" / "B1_estabelecimentos" / "2_recorte" / "B1_curadoria_metro_f_av100.csv"
NOVAS = ROOT / "dados-agregados" / "B1_acervo_jogos" / "B1_acervodejogos_luderias_novas.csv"
# Aprovadas na triagem (inclui as casas da repaginação de 12/11/2026, que não estão na curadoria antiga).
NOTAS = ROOT / "dados-agregados" / "B1_estabelecimentos" / "B1_notas_volume.csv"
APROVADAS = ROOT / "dados-agregados" / "B1_estabelecimentos" / "3_triagem" / "B1_aprovadas_metro_av100.xlsx"
SAIDA = ROOT / "dados-agregados" / "B1_estabelecimentos" / "_auditoria"

SEMENTE = 20261015
FRACAO = 0.20
FAIXAS = [(101, 300, "101 a 300"), (301, 1000, "301 a 1000"), (1001, math.inf, "mais de 1000")]
CONFERIR = ["nota_na_pagina", "volume_na_pagina", "endereco_confere"]


def faixa(volume) -> str:
    v = float(volume)
    return next(r for a, b, r in FAIXAS if a <= v <= b)


def referencia_16_11():
    """Troca nota, volume e data do sorteio já gravado pelos da recoleta de 16/11/2026, sem sortear de novo
    (11/12/2026: o sorteio de 15/11 levava os valores da busca de setembro, e a população mudou depois dele,
    então sortear de novo trocaria casas já conferidas)."""
    arq = SAIDA / "B1_auditoria_estabelecimentos.csv"
    am = pd.read_csv(arq, sep=";", dtype=str, encoding="utf-8-sig", keep_default_na=False)
    nv = pd.read_csv(NOTAS, sep=";", dtype=str, encoding="utf-8-sig").set_index("place_id")
    falta = set(am.place_id) - set(nv.index)
    assert not falta, f"casas sem recoleta de 16/11: {falta}"
    am["avaliacao_media"] = am.place_id.map(nv.nota_depois)
    am["volume_avaliacoes"] = am.place_id.map(nv.volume_depois)
    am["data_coleta"] = am.place_id.map(nv.data_depois)
    am.to_csv(arq, sep=";", index=False, encoding="utf-8-sig")
    print(am[["nome", "avaliacao_media", "volume_avaliacoes", "data_coleta"]].to_string())


def populacao() -> pd.DataFrame:
    pop = pd.read_excel(ENTRADA, sheet_name="estabelecimentos", dtype=str)
    assert pop.place_id.is_unique
    datas = pd.concat([pd.read_excel(APROVADAS, dtype=str)[["place_id", "data_coleta"]]]
                      + [pd.read_csv(f, sep=None, engine="python", dtype=str, encoding="utf-8-sig")[["place_id", "data_coleta"]]
                         for f in (CURADORIA, NOVAS)]).dropna().drop_duplicates("place_id", keep="last")
    pop = pop.merge(datas, on="place_id", how="left")
    assert pop.data_coleta.notna().all(), "casa sem data de coleta"
    pop["faixa_volume"] = pop["volume_avaliacoes"].map(faixa)
    pop["estrato"] = pop["capital_endereco"] + " · " + pop["faixa_volume"]
    return pop


COLS = ["estrato_sorteio", "chave_sorteio", "place_id", "nome", "capital_endereco", "faixa_volume",
        "avaliacao_media", "volume_avaliacoes", "endereco", "data_coleta", "link_google_maps"]


TOLERANCIA = 0.05  # 12/12/2026: faixa aceita de 5% abaixo a 5% acima do coletado, como no Instagram


def com_faixas(df: pd.DataFrame) -> pd.DataFrame:
    """Faixa aceita da nota e do número de avaliações (coletado ± 5%; nota limitada a 5)."""
    def nota(v):
        x = float(v)
        return f"{x * (1 - TOLERANCIA):.2f} a {min(5.0, x * (1 + TOLERANCIA)):.2f}".replace(".", ",")

    def volume(v):
        x = float(v)
        return f"{math.floor(x * (1 - TOLERANCIA))} a {math.ceil(x * (1 + TOLERANCIA))}"

    df = df.drop(columns=["nota_faixa", "volume_faixa"], errors="ignore")
    df.insert(df.columns.get_loc("avaliacao_media") + 1, "nota_faixa", df.avaliacao_media.map(nota))
    df.insert(df.columns.get_loc("volume_avaliacoes") + 1, "volume_faixa", df.volume_avaliacoes.map(volume))
    return df


def ampliar_amostra(k: int):
    """Acrescenta k casas à amostra já gravada, sem trocar as conferidas (12/12/2026: 13 -> 27, a pedido do
    autor); as casas novas levam nota, volume e data da recoleta de 16/11/2026, como as demais."""
    arq = SAIDA / "B1_auditoria_estabelecimentos.csv"
    am = pd.read_csv(arq, sep=";", dtype=str, encoding="utf-8-sig", keep_default_na=False)
    pop = populacao()
    novas = aa.ampliar(pop, "place_id", am.place_id, k, SEMENTE, estrato="estrato")[COLS].copy()
    nv = pd.read_csv(NOTAS, sep=";", dtype=str, encoding="utf-8-sig").set_index("place_id")
    novas["avaliacao_media"] = novas.place_id.map(nv.nota_depois)
    novas["volume_avaliacoes"] = novas.place_id.map(nv.volume_depois)
    novas["data_coleta"] = novas.place_id.map(nv.data_depois)
    assert novas[["avaliacao_media", "volume_avaliacoes", "data_coleta"]].notna().all().all()
    novas["chave_sorteio"] = novas.chave_sorteio.map(str)
    final = com_faixas(pd.concat([am, novas], ignore_index=True).fillna(""))
    assert final.place_id.is_unique and len(final) == len(am) + k
    final.to_csv(arq, sep=";", index=False, encoding="utf-8-sig")
    aa.registrar(SAIDA, script=__file__, arquivo=arq.name, semente=SEMENTE, populacao=len(pop), n=len(final),
                 origem=[ENTRADA, APROVADAS, CURADORIA, NOVAS, NOTAS],
                 desenho=f"ampliação: +{k} casas sorteadas entre as de fora da amostra, mesmo desenho "
                         f"(capital e faixa de volume, maiores restos); as {len(am)} anteriores mantidas")
    aa.resumo("B1 estabelecimentos (ampliada)", len(pop), final)
    print(novas[["estrato_sorteio", "nome", "avaliacao_media", "volume_avaliacoes"]].to_string())


def main():
    pop = populacao()
    n = math.ceil(FRACAO * len(pop))
    amostra = aa.sortear(pop, "place_id", n, SEMENTE, estrato="estrato")
    caminho = aa.gravar(com_faixas(amostra[COLS]), SAIDA, "B1_auditoria_estabelecimentos.csv", CONFERIR,
                        script=__file__, semente=SEMENTE, populacao=len(pop), origem=[ENTRADA, APROVADAS, CURADORIA, NOVAS],
                        desenho=f"{FRACAO:.0%} estratificado por capital e faixa de volume, maiores restos")
    aa.resumo("B1 estabelecimentos", len(pop), amostra)
    print(amostra.groupby("capital_endereco").size().to_string())
    print(f"gravado: {caminho.relative_to(ROOT)}")


if __name__ == "__main__":
    if "--referencia-16-11" in sys.argv:
        referencia_16_11()
    elif "--ampliar" in sys.argv:
        ampliar_amostra(int(sys.argv[sys.argv.index("--ampliar") + 1]))
    else:
        main()
