"""
Coleta o histórico de preços e taxas do Tesouro Direto (Tesouro Transparente).

Uso no plano: taxa livre de risco real da TMA (cap. 9, seção 9.1), pela média de 10 anos
da taxa de compra do Tesouro IPCA+ 2035.

Saída em dados-brutos/B4_financeiro/tesouro/:
  PrecoTaxaTesouroDireto.csv   todos os títulos, uma linha por título e dia de mercado
"""

# Caminhos: _src/outros/ (log comum) e outros/ do objeto (auxiliares); log em ../logs/
import sys
from pathlib import Path
_AQUI = Path(__file__).resolve()
sys.path[:0] = [*map(str, (_AQUI.parents[3] / "outros").glob("G[0-9]_*")), str(_AQUI.parents[1] / "5_outros"), str(_AQUI.parents[2] / "B4_Multiuso" / "5_outros")]
from log_execucao import registrar_execucao  # noqa: E402
if __name__ == "__main__":
    registrar_execucao(__file__)

from bases_comum import baixar, pasta_bruta

URL = ("https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/"
       "resource/796d2059-14e9-44e3-80c9-2d9e30b405c1/download/PrecoTaxaTesouroDireto.csv")


def main() -> None:
    destino = pasta_bruta("tesouro")
    destino.mkdir(parents=True, exist_ok=True)
    r = baixar(URL)
    (destino / "PrecoTaxaTesouroDireto.csv").write_bytes(r.content)
    print(f"Tesouro Direto: {len(r.content) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
