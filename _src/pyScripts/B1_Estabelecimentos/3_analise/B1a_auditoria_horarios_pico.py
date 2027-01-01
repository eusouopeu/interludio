"""
Bloco B1 - sorteio da auditoria dos "Horários de pico" do Google Maps.

População: as 63 casas do B1 com registro na coleta de horários de pico
(B1_horarios_pico_concorrentes.csv; situação ok ou vazia), mais a São Jogue de
Pernambués, lida por prints (B1_horarios_pico_sao_jogue.csv), que entra sempre:
a curva dela dá as horas de pico equivalentes da R02 e da R03 (seção 6.6).

Desenho: 20% das 63 casas, estratificado pela situação da coleta (ok; vazia),
com ao menos uma casa por estrato, pelos maiores restos; semente 20261015, a
mesma das demais auditorias. Em cada casa ok, três barras com movimento
(índice > 0) sorteadas pela mesma semente, para o conferente comparar a altura.

Entradas (dados-agregados/B1_estabelecimentos/):
  - B1_horarios_pico_concorrentes.csv (situação, dia e hora mais cheios);
  - B1_horarios_pico_concorrentes_horas.csv (índice por casa × dia × hora);
  - B1_horarios_pico_sao_jogue.csv (índice da São Jogue lido dos prints);
  - dados-brutos/B1_estabelecimentos/horarios_pico/maps_horarios_pico_*.csv (link do Maps).
Saídas (dados-agregados/B1_estabelecimentos/_auditoria/):
  - B1_auditoria_horarios_pico.csv: uma linha por casa sorteada;
  - auditoria_registro.csv (uma linha por sorteio).

Conferência: abrir link_google_maps, rolar até "Horários de pico" e anotar
grafico_existe (sim/nao); nas casas ok, se o dia e a hora mais cheios conferem
e se cada barra sorteada confere, com tolerância de 10 pontos no índice (0 a
100, 100 = hora mais cheia da semana). O gráfico muda com o tempo: diferença
pequena desde coletado_em vai para observacao, não é erro de coleta.

Uso:
    python3 "_src/pyScripts/B1_Estabelecimentos/3_analise/B1a_auditoria_horarios_pico.py"
    python3 "_src/pyScripts/B1_Estabelecimentos/3_analise/B1a_auditoria_horarios_pico.py" --ampliar 14
        (acrescenta 14 casas sorteadas entre as de fora, mantendo as já conferidas)
"""
# Caminhos: _src/outros/ (log comum e sorteio); log em ../4_logs/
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
AGR = ROOT / "dados-agregados" / "B1_estabelecimentos"
CASAS = AGR / "B1_horarios_pico_concorrentes.csv"
HORAS = AGR / "B1_horarios_pico_concorrentes_horas.csv"
SAO_JOGUE = AGR / "B1_horarios_pico_sao_jogue.csv"
BRUTOS = ROOT / "dados-brutos" / "B1_estabelecimentos" / "horarios_pico"
SAIDA = AGR / "_auditoria"
SEMENTE = 20261015
FRACAO = 0.20
N_BARRAS = 3
TOLERANCIA = 10
CONFERIR = ["grafico_existe", "dia_mais_cheio_confere", "hora_mais_cheia_confere",
            "barra_1_confere", "barra_2_confere", "barra_3_confere"]


DIAS = {"terca": "terça", "sabado": "sábado"}


def dia(d: str) -> str:
    return DIAS.get(d, d)


def faixa(barra: str) -> str:
    """"sábado 22h: 62" -> "52 a 72"."""
    if not barra:
        return ""
    v = int(barra.rsplit(":", 1)[1])
    return f"{max(0, v - TOLERANCIA)} a {min(100, v + TOLERANCIA)}"


def ler(caminho: Path) -> pd.DataFrame:
    return pd.read_csv(caminho, sep=";", dtype=str, encoding="utf-8-sig")


def links() -> pd.DataFrame:
    """Link do Maps por place_id e o da São Jogue de Pernambués, do arquivo bruto mais recente de cada casa."""
    brutos = pd.concat([ler(f) for f in sorted(BRUTOS.glob("maps_horarios_pico_*.csv"))])
    return brutos.dropna(subset=["url"]).drop_duplicates(["place_id", "nome"], keep="last")


def barras(horas: pd.DataFrame, chave: str, ident: str) -> list[str]:
    """Três barras com movimento, sorteadas pela menor chave; texto "sábado 21h: 100"."""
    h = horas[horas[chave] == ident].copy()
    h["indice"] = h["indice"].astype(float)
    h = h[h.indice > 0]
    h["k"] = [aa.chave(SEMENTE, f"{ident}|{d}|{x}") for d, x in zip(h.dia_semana, h.hora)]
    h = h.nsmallest(N_BARRAS, "k").sort_values("k")
    return [f"{dia(d)} {int(float(x))}h: {round(i)}" for d, x, i in zip(h.dia_semana, h.hora, h.indice)]


def preparar(amostra: pd.DataFrame, horas: pd.DataFrame, lk: pd.DataFrame) -> pd.DataFrame:
    """Link do Maps, barras sorteadas e dias com acento para as casas sorteadas."""
    url = lk.dropna(subset=["place_id"]).set_index("place_id").url
    amostra = amostra.copy()
    amostra["link_google_maps"] = amostra.place_id.map(url)
    for i in range(N_BARRAS):
        amostra[f"barra_{i + 1}"] = ""
    for idx, r in amostra.iterrows():
        if r.estrato == "ok":
            for i, b in enumerate(barras(horas, "place_id", r.place_id)):
                amostra.at[idx, f"barra_{i + 1}"] = b
    for c in ("dia_mais_cheio", "hora_mais_cheia"):
        amostra[c] = amostra[c].fillna("").map(lambda t: " ".join(dia(w) for w in t.split()))
    for i in range(1, N_BARRAS + 1):
        amostra[f"barra_{i}_faixa"] = amostra[f"barra_{i}"].map(faixa)
    return amostra


def ampliar_amostra(k: int):
    """Acrescenta k casas à amostra já gravada, sem trocar as conferidas (12/12/2026: 13 + São Jogue -> 27 +
    São Jogue, a pedido do autor)."""
    arq = SAIDA / "B1_auditoria_horarios_pico.csv"
    am = pd.read_csv(arq, sep=";", dtype=str, encoding="utf-8-sig", keep_default_na=False)
    casas = ler(CASAS)
    casas["estrato"] = casas.situacao.str.split(":").str[0]
    lk = links()
    # a São Jogue de Pernambués entra sempre sem place_id; o mesmo lugar aparece entre as concorrentes como
    # "São Jogue - Bela Vista" (mesmo link do Maps) e não pode ser sorteado de novo
    url_sj = am.loc[am.place_id == "", "link_google_maps"]
    sj_ids = lk.loc[lk.url.isin(url_sj), "place_id"].dropna()
    sj_ids = pd.concat([sj_ids, casas.loc[casas.nome.str.strip().str.startswith("São Jogue"), "place_id"]])
    ja = pd.concat([am.place_id[am.place_id != ""], sj_ids])
    novas = aa.ampliar(casas, "place_id", ja, k, SEMENTE, estrato="estrato")
    novas = preparar(novas, ler(HORAS).rename(columns={"ocupacao_relativa": "indice"}), lk)
    novas["chave_sorteio"] = novas.chave_sorteio.map(str)
    final = pd.concat([am, novas[[c for c in am.columns if c in novas.columns]]], ignore_index=True).fillna("")
    assert len(final) == len(am) + k and final.link_google_maps.ne("").all()
    final.to_csv(arq, sep=";", index=False, encoding="utf-8-sig")
    aa.registrar(SAIDA, script=__file__, arquivo=arq.name, semente=SEMENTE, populacao=len(casas),
                 n=len(final), origem=[CASAS, HORAS, SAO_JOGUE],
                 desenho=f"ampliação: +{k} casas sorteadas entre as de fora da amostra, estratificado pela "
                         f"situação da coleta, maiores restos; as {len(am)} anteriores mantidas")
    aa.resumo("B1 horários de pico (ampliada)", len(casas), novas)
    print(novas[["estrato_sorteio", "nome", "situacao", "barra_1", "barra_2", "barra_3"]].to_string())


def main():
    casas = ler(CASAS)
    assert casas.place_id.is_unique
    casas["estrato"] = casas.situacao.str.split(":").str[0]
    n = math.ceil(FRACAO * len(casas))
    amostra = aa.sortear(casas, "place_id", n, SEMENTE, estrato="estrato", minimo=1)

    horas = ler(HORAS).rename(columns={"ocupacao_relativa": "indice"})
    lk = links()
    url = lk.dropna(subset=["place_id"]).set_index("place_id").url
    amostra["link_google_maps"] = amostra.place_id.map(url)
    for i in range(N_BARRAS):
        amostra[f"barra_{i + 1}"] = ""
    for idx, r in amostra.iterrows():
        if r.estrato == "ok":
            for i, b in enumerate(barras(horas, "place_id", r.place_id)):
                amostra.at[idx, f"barra_{i + 1}"] = b

    # São Jogue de Pernambués: entra sempre (curva do plano), lida dos prints de 10/11/2026
    sj = ler(SAO_JOGUE).rename(columns={"indice_semana": "indice"})
    sj["casa"] = "sao_jogue"
    linha_sj = lk[lk.nome.str.strip() == "São Jogue"].iloc[-1]
    b_sj = barras(sj, "casa", "sao_jogue")
    pico = sj.assign(i=sj.indice.astype(float)).sort_values("i").iloc[-1]
    extra = pd.DataFrame([{
        "estrato_sorteio": "certa (curva do plano)", "chave_sorteio": "", "place_id": "",
        "nome": "São Jogue (Pernambués)", "capital": "Salvador", "situacao": "ok (prints)",
        "coletado_em": "2026-11-10", "dia_mais_cheio": dia(pico.dia_semana),
        "hora_mais_cheia": f"{dia(pico.dia_semana)} {int(float(pico.hora))}h",
        "link_google_maps": linha_sj.url, **{f"barra_{i + 1}": b for i, b in enumerate(b_sj)}}])

    cols = ["estrato_sorteio", "chave_sorteio", "place_id", "nome", "capital", "situacao", "coletado_em",
            "dia_mais_cheio", "hora_mais_cheia", "barra_1", "barra_2", "barra_3", "link_google_maps"]
    for c in ("dia_mais_cheio", "hora_mais_cheia"):
        amostra[c] = amostra[c].fillna("").map(lambda t: " ".join(dia(w) for w in t.split()))
    final = pd.concat([extra[cols], amostra[cols]], ignore_index=True)
    # faixa aceita em cada barra: índice coletado ± TOLERANCIA, limitado a 0-100 (12/12/2026)
    for i in range(1, N_BARRAS + 1):
        final[f"barra_{i}_faixa"] = final[f"barra_{i}"].map(faixa)
    assert final.link_google_maps.notna().all(), "casa sem link do Maps"
    caminho = aa.gravar(final, SAIDA, "B1_auditoria_horarios_pico.csv", CONFERIR,
                        script=__file__, semente=SEMENTE, populacao=len(casas), origem=[CASAS, HORAS, SAO_JOGUE],
                        desenho=f"{FRACAO:.0%} estratificado pela situação da coleta (mínimo 1), maiores restos, "
                                f"{N_BARRAS} barras por casa; São Jogue de Pernambués incluída sempre")
    aa.resumo("B1 horários de pico", len(casas), amostra)
    print(final[["estrato_sorteio", "nome", "situacao", "barra_1", "barra_2", "barra_3"]].to_string())
    print(f"gravado: {caminho.relative_to(ROOT)}")


if __name__ == "__main__":
    if "--ampliar" in sys.argv:
        ampliar_amostra(int(sys.argv[sys.argv.index("--ampliar") + 1]))
    else:
        main()
