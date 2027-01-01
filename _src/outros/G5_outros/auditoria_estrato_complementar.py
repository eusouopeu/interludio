"""
Estrato complementar das auditorias que tinham conferido só o recorte do plano
(decisão do autor de 17/12/2026; protocolo_validacao_coleta.md, "Auditoria × triagem").

A auditoria confere a integridade do script sobre tudo o que ele coletou. Duas
conferências cobriram só as unidades que o plano usa (triagem). O que já foi
conferido vira o estrato 1 (recorte do plano); este script sorteia o estrato 2,
o resto da coleta, com 73 unidades: o mínimo que leva o limite superior de Wilson
abaixo de 5% com zero erros (3,8416 ÷ (73 + 3,8416) = 4,99%). A taxa da auditoria
é ponderada pelo tamanho de cada estrato na coleta.

| Auditoria | Coleta (população) | Estrato 1, já conferido | Estrato 2, sorteado aqui (subestrato) |
|---|---|---|---|
| B2.1 Avaliações | avaliações lidas pelo coletor (coletas/*_tudo.csv) | recorte de 3 meses com texto | resto das avaliações (casa) |
| B5.2 Mobiliário | ofertas lidas nas lojas (execução de 3/11/2026, 01h11) | 179 ofertas filtradas | resto das ofertas (categoria) |

O Google Maps (B1.1), o Instagram (B1.5) e os aluguéis (B5.1) ficam fora: são
censos do que o plano usa, e o resultado é a contagem exata das divergências (decisão do autor de
17/12/2026).

Sorteio: semente 20261015, chave SHA-256 por unidade, alocação proporcional por
subestrato pelos maiores restos (amostrar_auditoria.py). Saídas em
dados-agregados/<coleta>/_auditoria/*_complementar.csv, com linha no
auditoria_registro.csv da pasta.

Uso:
    python3 _src/outros/G5_outros/auditoria_estrato_complementar.py [b2_avaliacoes ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

_AQUI = Path(__file__).resolve()
sys.path[:0] = [str(p) for p in (_AQUI.parents[1]).glob("G[0-9]_*")]
from log_execucao import registrar_execucao  # noqa: E402

import amostrar_auditoria as aa  # noqa: E402

ROOT = _AQUI.parents[3]
BRUTOS = ROOT / "dados-brutos"
AGREG = ROOT / "dados-agregados"
SEMENTE = 20261015
N = 73
SCRIPT = __file__


def ler(caminho: Path, **kw) -> pd.DataFrame:
    return pd.read_csv(caminho, sep=None, engine="python", dtype=str, encoding="utf-8-sig",
                       keep_default_na=False, **kw)


def pesos(nome: str, pop: int, estrato1: int, amostra: pd.DataFrame) -> None:
    resto = pop - estrato1
    assert estrato1 + resto == pop
    aa.resumo(nome, resto, amostra)
    print(f"  coleta {pop} = estrato 1 {estrato1} ({estrato1 / pop:.1%}) + estrato 2 {resto} ({resto / pop:.1%})")


def b2_avaliacoes() -> None:
    pasta = AGREG / "B2_avaliacoes" / "_auditoria"
    origens = sorted((BRUTOS / "B2_avaliacoes" / "coletas").glob("*_tudo.csv"))
    pop = pd.concat([ler(o).assign(arquivo_coleta=o.name) for o in origens])
    pop = pop.sort_values("coletado_em").drop_duplicates("review_id", keep="last")
    base = ler(AGREG / "B2_avaliacoes" / "B2_avaliacoes_periodo.csv")
    estrato1 = set(base[(base.no_recorte == "sim") & (base.tem_texto == "sim")].review_id)
    resto = pop[~pop.review_id.isin(estrato1)]
    e1 = len(pop) - len(resto)
    cols = ["place_id", "nome_estabelecimento", "review_id", "autor_pseudonimo", "nota_avaliacao",
            "data_relativa", "editada", "tem_texto", "texto_avaliacao", "traduzida", "preco_por_pessoa",
            "notas_por_aspecto", "url", "coletado_em", "arquivo_coleta"]
    amostra = aa.sortear(resto[cols], "review_id", N, SEMENTE, estrato="place_id")
    aa.gravar(amostra, pasta, "B2_auditoria_avaliacoes_complementar.csv",
              ["avaliacao_encontrada", "texto_confere", "nota_confere", "data_relativa_na_pagina",
               "gasto_confere", "comida_confere", "servico_confere", "ambiente_confere"],
              script=SCRIPT, semente=SEMENTE, populacao=len(resto), origem=origens,
              desenho=f"estrato complementar: {N} das {len(resto)} avaliações fora do recorte com texto "
                      f"({e1}; coleta de {len(pop)}), proporcional por casa, maiores restos")
    pesos("B2.1 Avaliações", len(pop), e1, amostra)


def b5_mobiliario() -> None:
    pasta = AGREG / "B5_mobiliario" / "_auditoria"
    # Mesma execução do coletor de preços (3/11/2026, 01h11): três arquivos do mobiliário e o da obra,
    # de onde vêm OB40 e OB41 (ar-condicionado e kit de instalação), que entram no I04.
    origens = sorted((BRUTOS / "B5_mobiliario").glob("2026-11-03_0111_*_precos.csv")) + \
        [BRUTOS / "B5_reforma" / "2026-11-03_0111_obra_reforma_precos.csv"]
    pop = pd.concat([ler(o) for o in origens])
    pop["unidade"] = pop.id_item + "|" + pop.url
    pop = pop.drop_duplicates("unidade", keep="last")
    filtradas = ler(AGREG / "B5_mobiliario" / "[B5] Ofertas Filtradas Etapa 1 2026-09 (coletas).csv")
    estrato1 = set(filtradas.id_item + "|" + filtradas.url)
    resto = pop[~pop.unidade.isin(estrato1)]
    e1 = len(pop) - len(resto)
    assert e1 == len(estrato1), f"{e1} ofertas filtradas na coleta, esperadas {len(estrato1)}"
    amostra = aa.sortear(resto, "unidade", N, SEMENTE, estrato="categoria")
    aa.gravar(amostra, pasta, "B5_auditoria_mobiliario_complementar.csv",
              ["preco_confere", "unidades_conferem"], script=SCRIPT, semente=SEMENTE,
              populacao=len(resto), origem=origens,
              desenho=f"estrato complementar: {N} das {len(resto)} ofertas fora das {e1} filtradas "
                      f"(coleta de {len(pop)}), proporcional por categoria, maiores restos")
    pesos("B5.2 Mobiliário", len(pop), e1, amostra)


if __name__ == "__main__":
    # Sem argumento, roda as duas; com nomes (b2_avaliacoes, b5_mobiliario), só elas,
    # para não regravar uma amostra que já está em conferência.
    registrar_execucao(__file__)
    todas = {f.__name__: f for f in (b2_avaliacoes, b5_mobiliario)}
    for nome in sys.argv[1:] or todas:
        todas[nome]()
