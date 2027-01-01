"""
Análises pedidas no parecer do orientador sobre o v52 (10/12/2026), sobre o mesmo modelo do
gerar_modelo_financeiro.py (importado, sem duplicar a lógica):

c) VPL, TIR e paybacks com o fluxo no pico na mediana das quatro visitas e na média das três menores;
d) ponto de ruptura do VPL (R01) e ponto de equilíbrio do caixa no ano 5 em pessoas por hora e por dia;
e) matriz de VPL fluxo no pico × ticket médio;
f) VPL em três horizontes: cinco anos sem valor residual, encerramento no ano 5 com recuperação
   (caução, capital de giro e revenda dos ativos) e perpetuidade;
g) caixa acumulado mês a mês nos três cenários: necessidade máxima, mês do vale e aporte além do capital
   de giro;
k) proporção de simulações com payback descontado em até cinco anos sem o valor residual.

Saída: textos-tcc/planilhas/P9_analises_parecer_v52.xlsx e os números no terminal.
Uso: python3 _src/outros/G3_modelo_financeiro/analises_parecer_v52.py
"""
import random
import sys
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve()
sys.path[:0] = [str(AQUI.parent), *map(str, (AQUI.parents[1]).glob("G[0-9]_*"))]
import gerar_modelo_financeiro as g  # noqa: E402

SAIDA = g.ROOT / "textos-tcc" / "planilhas" / "P9_analises_parecer_v52.xlsx"


def preparar():
    f = g.ler_fontes()
    prem = sorted(g.premissas(f), key=lambda p: ("ORCIM".index(p["id"][0]), p["id"]))
    quadro = g.quadro_pessoal(f)
    det = g.pessoal_detalhe(quadro)
    folha = sum(q * det[c]["remuneracao"] for c, _, q, _, _ in quadro)
    q_exp = g.quadro_pessoal(f, "expansao")
    d_exp = g.pessoal_detalhe(q_exp, "expansao")
    f["exp"] = dict(O01=g.MESAS + g.MC_EXPANSAO, R02=f["r15_exp"], O06=3, refeicoes=g.refeicoes_mes("expansao"),
                    folha=sum(q * d_exp[c]["remuneracao"] for c, _, q, _, _ in q_exp))
    return f, prem, folha, quadro


def horizontes(f, v, folha):
    """VPL de 5 anos sem residual, com encerramento e recuperação, e com perpetuidade."""
    r = g.calcula(f, v, folha)
    inv, fc0 = r["inv"], [-r["investimento"]] + list(r["ano"]["ebitda"])
    revenda = v["I09"] * (inv["mobiliario"] + inv["cozinha"] + inv["ti"] + inv["acervo"])
    dsc = lambda fc: sum(x / (1 + v["M01"]) ** t for t, x in enumerate(fc))
    so5 = dsc(fc0)
    enc = list(fc0); enc[-1] += inv["caucao"] + inv["giro"] + revenda
    vp_res = r["residual"] / (1 + v["M01"]) ** g.ANOS
    return dict(vpl_5anos=so5, vpl_encerramento=dsc(enc), vpl_perpetuidade=r["vpl"], residual=r["residual"],
                vp_residual=vp_res, parcela_residual=vp_res / r["vpl"] if r["vpl"] else float("nan"),
                revenda=revenda, recupera=inv["caucao"] + inv["giro"], reinvest=g.reinvestimento(inv),
                payback_desc_sem=g.payback_de([x / (1 + v["M01"]) ** t for t, x in enumerate(fc0)]),
                payback_simples_sem=g.payback_de(fc0), tir_5anos=g.tir(fc0), tir_enc=g.tir(enc))


def caixa(f, v, folha):
    """Caixa mês a mês: o investimento sem o capital de giro sai no mês 0; o giro fica em caixa."""
    r = g.calcula(f, v, folha)
    m = r["m"]
    lajida_mes = m["bruta"] - m["simples"] - m["cmv"] - m["cartao"] - m["fixos"]
    acum = (-(r["investimento"] - r["inv"]["giro"]) + lajida_mes.cumsum()).tolist()
    sem_giro_mes0 = -(r["investimento"] - r["inv"]["giro"])
    vale = min(acum)
    mes_vale = acum.index(vale) + 1
    # caixa disponível depois do investimento = capital de giro; o aporte é o que o vale passa do giro
    queda = min(0.0, min(lajida_mes.cumsum().tolist()))
    mes_falta = next((i + 1 for i, x in enumerate(lajida_mes.cumsum()) if x < -r["inv"]["giro"]), None)
    return dict(giro=r["inv"]["giro"], queda_max=-queda, mes_vale=int(lajida_mes.cumsum().idxmin()) + 1 if queda < 0 else 0,
                aporte=max(0.0, -queda - r["inv"]["giro"]), mes_falta=mes_falta,
                necessidade_max=-sem_giro_mes0 - queda, primeiro_mes_positivo=next((i + 1 for i, x in enumerate(lajida_mes) if x > 0), None),
                lajida_mes=lajida_mes.tolist(), acum_operacional=lajida_mes.cumsum().tolist(), vale=vale, mes_vale_total=mes_vale)


def equilibrio_pessoas(f, v, folha):
    """Fluxo no pico (R01) que zera o LAJIDA do ano 5 (equilíbrio de caixa, sem investimento)."""
    def l5(x):
        return g.calcula(f, dict(v, R01=x), folha)["ebitda5"]
    lo, hi = 0.5, v["R01"] * 3
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if l5(lo) * l5(mid) <= 0 else (mid, hi)
    return (lo + hi) / 2


def mc_payback_sem_residual(f, prem, folha, quadro):
    """Repete o Monte Carlo (mesma semente) e mede o payback descontado sem o valor residual."""
    rng = random.Random(g.SEMENTE)
    base = g.valores(prem, "provavel")
    pos, pb_com, pb_sem, lista = 0, 0, 0, []
    for _ in range(g.N_SIMULACOES):
        v = dict(base)
        for p in prem:
            if p["id"] in g.MC_FIXAS or (p["pess"] == p["otim"] and p["id"] not in g.MC_FAIXA):
                continue
            lo, hi = g.MC_FAIXA.get(p["id"], (min(p["pess"], p["otim"]), max(p["pess"], p["otim"])))
            v[p["id"]] = g.pert(rng, lo, p["prov"], hi)
        r = g.calcula_mc(f, v, folha, quadro)
        pos += r["vpl"] > 0
        pb_com += r["payback"] == r["payback"]
        pb_sem += r["payback_sem"] == r["payback_sem"]
        lista.append(r["payback_sem"])
    n = g.N_SIMULACOES
    pb = pd.Series(lista)
    q = pb.fillna(float("inf")).quantile([.10, .50, .90], interpolation="nearest")
    return dict(prob_vpl_pos=pos / n, payback_5_com_residual=pb_com / n, payback_5_sem_residual=pb_sem / n,
                payback_sem_p10=q.iloc[0], payback_sem_mediana=q.iloc[1], payback_sem_p90=q.iloc[2],
                payback_sem_mediana_dos_que_pagam=pb.dropna().median())


def main():
    f, prem, folha, quadro = preparar()
    base = g.valores(prem, "provavel")
    pessoas_dia = lambda v, x: x * (v["R02"] * v["O06"] + v["R03"] * v["O07"]) / (v["O06"] + v["O07"])
    circ = f["circulacao_visitas"]
    print("Visitas (pessoas/h):", [round(x, 2) for x in circ], "média", round(circ.mean(), 2),
          "mediana", round(circ.median(), 2), "média 3 menores", round(sorted(circ)[:3] and sum(sorted(circ)[:3]) / 3, 2))
    linhas_c = []
    for nome, x in (("Média das quatro visitas (provável)", base["R01"]), ("Mediana das quatro visitas", float(circ.median())),
                    ("Média das três visitas de menor movimento", float(sum(sorted(circ)[:3]) / 3))):
        v = dict(base, R01=x)
        r = g.calcula(f, v, folha)
        h = horizontes(f, v, folha)
        linhas_c.append({"Cenário de fluxo": nome, "Pessoas por hora no pico": x, "VPL (R$)": r["vpl"], "TIR": r["tir"],
                         "Payback descontado (anos)": r["payback"], "Payback simples (anos)": r["payback_simples"],
                         "VPL 5 anos sem residual (R$)": h["vpl_5anos"], "VPL com encerramento (R$)": h["vpl_encerramento"],
                         "LAJIDA do ano 5 (R$)": r["ebitda5"], "Pessoas por mês (maduro)": r["pessoas_madura"]})
    dfc = pd.DataFrame(linhas_c)
    print("\n[c]\n", dfc.round(4).to_string())

    rup = g.ruptura(f, prem, folha, "R01")
    eq = equilibrio_pessoas(f, base, folha)
    r = g.calcula(f, base, folha)
    print(f"\n[d] ruptura VPL R01 = {rup:.4f} p/h ({pessoas_dia(base, rup):.2f} pessoas/dia aberto médio);"
          f" equilíbrio LAJIDA ano 5 = {eq:.4f} p/h; receita de equilíbrio R$ {r['receita_equilibrio']:,.2f}/mês;"
          f" pessoas/mês maduras {r['pessoas_madura']:,.1f}; horas equivalentes por semana"
          f" {base['R02'] * base['O06'] + base['R03'] * base['O07']:.3f}; dias abertos/semana {base['O06'] + base['O07']}")
    # pessoas por dia no equilíbrio pelo critério da Tabela 15 (receita de equilíbrio ÷ receita por pessoa)
    rp = (r["receita_madura"] - r["alug_madura"]) / r["pessoas_madura"]
    pess_eq_mes = (r["receita_equilibrio"] - r["alug_madura"]) / rp
    dias_mes = (base["O06"] + base["O07"]) * base["M02"]
    horas_eq_sem = base["R02"] * base["O06"] + base["R03"] * base["O07"]
    print(f"    receita por pessoa R$ {rp:.2f}; pessoas no equilíbrio {pess_eq_mes:.1f}/mês = {pess_eq_mes / dias_mes:.2f}/dia"
          f" = {pess_eq_mes / (horas_eq_sem * base['M02']):.3f} pessoas/h de pico; dias/mês {dias_mes:.3f}")

    # e) matriz fluxo × ticket
    # a linha da ruptura usa o valor exato (5,0048), para o VPL dar zero; ticket de -20% a +20%
    # (comentários do autor no v53, 11/12/2026)
    fluxos = [4.03, 4.5, 4.73, rup, 5.08, 5.5, 6.0, round(base["R01"], 2), 7.0]
    tickets = [round(base["R04"] * k, 2) for k in (0.8, 0.9, 1.0, 1.1, 1.2)]
    mat = pd.DataFrame(index=fluxos, columns=tickets, dtype=float)
    for x in fluxos:
        for t in tickets:
            mat.at[x, t] = g.calcula(f, dict(base, R01=x, R04=t), folha)["vpl"]
    mat_sem = pd.DataFrame(index=fluxos, columns=tickets, dtype=float)
    for x in fluxos:
        for t in tickets:
            mat_sem.at[x, t] = horizontes(f, dict(base, R01=x, R04=t), folha)["vpl_encerramento"]
    print("\n[e] VPL (R$ mil) fluxo × ticket (perpetuidade)\n", (mat / 1000).round(1).to_string())
    print("\n[e] VPL com encerramento (R$ mil)\n", (mat_sem / 1000).round(1).to_string())

    # f) horizontes
    linhas_f = []
    for c in g.CENARIOS:
        h = horizontes(f, g.valores(prem, c), folha)
        linhas_f.append(dict(cenario=c, **{k: h[k] for k in ("vpl_5anos", "vpl_encerramento", "vpl_perpetuidade", "residual",
                                                              "vp_residual", "parcela_residual", "revenda", "recupera", "reinvest",
                                                              "payback_desc_sem", "payback_simples_sem", "tir_5anos", "tir_enc")}))
    dff = pd.DataFrame(linhas_f)
    print("\n[f]\n", dff.round(4).T.to_string())

    # g) caixa
    linhas_g, meses = [], {}
    for c in g.CENARIOS:
        v = g.valores(prem, c)
        k = caixa(f, v, folha)
        meses[c] = k["acum_operacional"]
        linhas_g.append(dict(cenario=c, giro=k["giro"], I08=v["I08"], queda_max=k["queda_max"], mes_vale=k["mes_vale"],
                             aporte=k["aporte"], mes_falta=k["mes_falta"], primeiro_mes_positivo=k["primeiro_mes_positivo"],
                             investimento=g.calcula(f, v, folha)["investimento"]))
    dfg = pd.DataFrame(linhas_g)
    print("\n[g]\n", dfg.round(2).T.to_string())

    # k) Monte Carlo
    k = mc_payback_sem_residual(f, prem, folha, quadro)
    print("\n[k]", {a: round(b, 4) for a, b in k.items()})

    with pd.ExcelWriter(SAIDA) as w:
        dfc.to_excel(w, sheet_name="c_demanda", index=False)
        (mat.rename_axis("pessoas/h \\ ticket")).to_excel(w, sheet_name="e_matriz_perpetuidade")
        (mat_sem.rename_axis("pessoas/h \\ ticket")).to_excel(w, sheet_name="e_matriz_encerramento")
        dff.to_excel(w, sheet_name="f_horizontes", index=False)
        dfg.to_excel(w, sheet_name="g_capital_giro", index=False)
        pd.DataFrame(meses, index=range(1, g.MESES + 1)).rename_axis("mês").to_excel(w, sheet_name="g_caixa_mensal")
        pd.DataFrame([k]).to_excel(w, sheet_name="k_monte_carlo", index=False)
    print("\nOK:", SAIDA.relative_to(g.ROOT))


if __name__ == "__main__":
    main()
