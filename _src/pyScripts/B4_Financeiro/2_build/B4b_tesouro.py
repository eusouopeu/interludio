"""
Trata o histórico do Tesouro Direto coletado por B4c_tesouro.py.

Saída em dados-agregados/B4_financeiro/:
  "[B4] Tesouro IPCA+ 2035 Taxa Anual {período} (Tesouro Nacional).csv"
      média anual da taxa de compra (juro real, % a.a.) do Tesouro IPCA+ 2035 nos 10 anos
      até o último dia de mercado, com o número de dias; a última linha ("10 anos") é a média
      diária da janela inteira, que o modelo financeiro usa como taxa livre de risco real.
"""

# Caminhos: _src/outros/ (log comum) e outros/ do objeto (auxiliares); log em ../logs/
import sys
from pathlib import Path
_AQUI = Path(__file__).resolve()
sys.path[:0] = [*map(str, (_AQUI.parents[3] / "outros").glob("G[0-9]_*")), str(_AQUI.parents[1] / "5_outros"), str(_AQUI.parents[2] / "B4_Multiuso" / "5_outros")]
from log_execucao import registrar_execucao  # noqa: E402
if __name__ == "__main__":
    registrar_execucao(__file__)

import pandas as pd

from bases_comum import caminho_saida, pasta_bruta

TITULO, VENCIMENTO = "Tesouro IPCA+", 2035


def main() -> None:
    df = pd.read_csv(pasta_bruta("tesouro") / "PrecoTaxaTesouroDireto.csv", sep=";", decimal=",")
    df["data"] = pd.to_datetime(df["Data Base"], dayfirst=True)
    df["venc"] = pd.to_datetime(df["Data Vencimento"], dayfirst=True)
    t = df[(df["Tipo Titulo"] == TITULO) & (df["venc"].dt.year == VENCIMENTO) & (df["Taxa Compra Manha"] > 0)]
    fim = df["data"].max()
    t = t[t["data"] > fim - pd.DateOffset(years=10)]
    anual = (t.groupby(t["data"].dt.year)["Taxa Compra Manha"].agg(["mean", "count"])
             .rename(columns={"mean": "taxa_media", "count": "dias"}).reset_index(names="ano"))
    anual["ano"] = anual["ano"].astype(str)
    total = pd.DataFrame([{"ano": "10 anos", "taxa_media": t["Taxa Compra Manha"].mean(), "dias": len(t)}])
    saida = pd.concat([anual, total], ignore_index=True)
    saida["taxa_media"] = saida["taxa_media"].round(4)
    saida.insert(0, "titulo", f"{TITULO} {VENCIMENTO}")
    saida["janela"] = f"{t['data'].min().date()} a {fim.date()}"
    periodo = f"{t['data'].min().year}-{fim.year}"
    saida.to_csv(caminho_saida("financeiro", f"Tesouro IPCA+ {VENCIMENTO} Taxa Anual", periodo, "Tesouro Nacional"), index=False)
    print(saida.to_string(index=False))


if __name__ == "__main__":
    main()
