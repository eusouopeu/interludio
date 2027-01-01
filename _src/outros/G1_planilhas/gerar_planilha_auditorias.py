"""
Planilha única com as auditorias manuais que o autor concluiu nos bancos do Notion.

Lê os bancos de auditoria "Bx.xA – ..." pelo cache local do app do Notion
(`G5_outros/ler_notion_offline.py`) e grava `textos-tcc/planilhas/auditorias_do_autor.xlsx`:
uma aba "Sumário" com links, uma aba "Resumo" com a contagem de cada conferência e
uma aba por auditoria com as linhas conferidas, linha a linha.

Entram só as auditorias concluídas (AGORA.md, 12/12/2026): Google Maps básico (63 casas),
Instagram perfis (61), horários de pico (56 casas com gráfico, 3 barras cada), entorno
(91 itens do Google Maps), avaliações do B2.1 (amostra de 16/11, 200) e aluguéis do B5.1
(26 anúncios do modelo, 16/12/2026), mobiliário do B5.2 (179 ofertas, 17/12/2026), bases públicas
(170 linhas, 18/12/2026) e acervos do B1.5 (200 jogos, 19/12/2026). Os cardápios (B1.4A) entram como auditoria
encerrada antes do fim (19/12/2026), com as 200 linhas sorteadas e a situação de cada uma. Os horários
de pico são julgados contra a coleta repetida de 12/12/2026, não a de novembro. Maps, Instagram e aluguéis são censos, sem estrato
complementar (decisão do autor de 17/12/2026); as linhas do estrato 2 ficam fora. As incompletas
(B2.2 Completude, entorno casa a casa, posts do Instagram)
ficam fora até o autor terminá-las; para incluí-las, acrescentar uma entrada em AUDITORIAS.

Uso: python _src/outros/G1_planilhas/gerar_planilha_auditorias.py
"""

from __future__ import annotations

import csv
import statistics as st
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path

from openpyxl import Workbook

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).parent))
import planilha_estilo as pe  # noqa: E402

SAIDA = RAIZ / "textos-tcc/planilhas/auditorias_do_autor.xlsx"
LEITOR = RAIZ / "_src/outros/G5_outros/ler_notion_offline.py"
FONTE = "Elaboração própria a partir dos bancos de auditoria do Notion (conferência manual do autor, 12 a 19/12/2026)"


# Colunas renomeadas no Notion em 16/12/2026 (nome novo -> chave usada nas funções abaixo).
# Aplicado só quando o nome novo aparece no banco, de modo que exportações antigas seguem valendo.
ALIAS = {
    "Nome": "nome", "Capital": "capital_endereco", "Faixa de volume": "faixa_volume",
    "Observação": "observacao", "Link do Google Maps": "link_google_maps",
    "Perfil coletado": "perfil_coleta", "Perfil é da casa": "perfil_e_da_casa",
    "Nº de posts": "No posts total", "Nº de posts confere": "No posts total confere",
    "Situação da coleta": "situacao", "Fora da amostra nova": "fora_da_amostra_nova",
    "Distância (auditoria, m)": "distancia_a", "Casa de origem": "origem_nome", "Grupo": "grupo",
    "Categoria no Maps": "categoria_maps", "Existe": "existe", "Grupo confere": "grupo_confere",
    "Distância (m)": "distancia_m", "Distância confere": "distancia_confere",
    "N de avaliações (auditoria)": "n_avaliacao_a", "N de avaliações confere": "n_avaliacoes_confere",
    "Nome da casa": "nome_estabelecimento", "ID da avaliação": "review_id",
    "Data relativa": "data_relativa", "Data relativa na página": "data_relativa_na_pagina",
    "Editada": "editada", "Traduzida": "traduzida", "Texto confere": "texto_confere",
    "Nota confere": "nota_confere", "Gasto confere": "gasto_confere", "Comida confere": "comida_confere",
    "Serviço confere": "servico_confere", "Ambiente confere": "ambiente_confere",
    # Sufixos (coletado)/(auditoria) padronizados em 18/12/2026
    "Nota média (coletado)": "Nota média", "N de avaliações (coletado)": "N de avaliações",
    "Seguidores (coletado)": "Seguidores", "Nº de posts (coletado)": "No posts total",
    "Distância (coletado, m)": "distancia_m", "Data relativa (coletado)": "data_relativa",
    "Data relativa (auditoria)": "data_relativa_na_pagina", "Nota (coletado)": "Nota da avaliação",
    "Valor (auditoria)": "Valor no portal",
    # Bancos renomeados e colunas reordenadas pelo autor até 19/12/2026
    "Foi encontrado": "existe", "Texto (auditoria)": "texto_confere", "Nota (auditoria)": "nota_confere",
    "Gasto declarado (coletado)": "Gasto por pessoa (coletado)", "Gasto declarado (auditoria)": "gasto_confere",
    "Nota comida (auditoria)": "comida_confere", "Nota serviço (auditoria)": "servico_confere",
    "Nota ambiente (auditoria)": "ambiente_confere",
}
# Chaves de data, que mudam de nome conforme o banco
ALIAS_DATA = {"Coletado em": ("data_coleta", "coletado_em")}


def ler_banco(nome: str, pasta: Path) -> list[dict]:
    arq = pasta / f"{nome}.csv"
    subprocess.run([sys.executable, str(LEITOR), nome, "--saida", str(arq)], check=True, capture_output=True)
    linhas = list(csv.DictReader(open(arq, encoding="utf-8-sig")))
    for r in linhas:
        for novo, velho in ALIAS.items():
            if novo in r:
                r.setdefault(velho, r[novo])
        # B1.3 tem "N de avaliações" coletado sob o nome antigo n_avaliacoes
        if "Casa de origem" in r and "N de avaliações" in r:
            r.setdefault("n_avaliacoes", r["N de avaliações"])
        # B1.2 guarda a capital em "Capital"; B1.1 a guardava em capital_endereco
        if "Capital" in r:
            r.setdefault("capital", r["Capital"])
        # B2.1 tinha a coluna url, hoje "Link do Google Maps"
        if "Link do Google Maps" in r:
            r.setdefault("url", r["Link do Google Maps"])
        for novo, velhos in ALIAS_DATA.items():
            if novo in r:
                for velho in velhos:
                    r.setdefault(velho, r[novo])
    return linhas


def num(v: str):
    v = (v or "").strip().replace(",", ".")
    try:
        f = float(v)
        return int(f) if f.is_integer() else f
    except ValueError:
        return v or None


SIM_NAO = {"Yes": "Sim", "No": "Não", "sim": "Sim", "não": "Não"}
pe.FMT.update({"dec1": "0.0", "data": "dd/mm/yyyy", "brl": "\"R$\" #,##0.00"})


def sn(v: str) -> str:
    return SIM_NAO.get(v, v)


def dt(v: str):
    v = (v or "").strip()[:10]
    try:
        return date.fromisoformat(v)
    except ValueError:
        return v or None


def wilson(erros: int, n: int, z: float = 1.96) -> float:
    """Limite superior do intervalo de Wilson de 95% para a taxa de erro."""
    p = erros / n
    return (p + z * z / (2 * n) + z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / (1 + z * z / n)


def contagem(linhas, col) -> str:
    trad = {**SIM_NAO, "": "em branco"}
    c = Counter(trad.get(l[col], l[col]) for l in linhas)
    return "; ".join(f"{k} {v}" for k, v in c.most_common())


# ---------------------------------------------------------------- auditorias


def maps_basico(rs):
    # Só o censo das 63 casas aprovadas: o estrato 2 (73 fichas) saiu por decisão do autor de 17/12/2026
    rs = [r for r in rs if not r.get("Estrato da auditoria", "").startswith("2")]
    cab = ["Estabelecimento", "Capital", "Faixa de volume", "Nota média (coleta)", "Nº de avaliações (coleta)",
           "Data da coleta", "Nota média (±5%)", "Nº de avaliações (±5%)", "Endereço", "Observação", "Link"]
    lin = [[r["nome"], r["capital_endereco"], r["faixa_volume"], num(r["Nota média"]), num(r["N de avaliações"]),
            dt(r["data_coleta"]), r["Nota média confere"], r["N de avaliações confere"], r["Endereço confere"],
            r["observacao"], r["link_google_maps"]] for r in rs]
    res = [("Nota média", len(rs), contagem(rs, "Nota média confere")),
           ("Nº de avaliações", len(rs), contagem(rs, "N de avaliações confere")),
           ("Endereço", len(rs), contagem(rs, "Endereço confere"))]
    return cab, lin, ["txt", "cen", "cen", "dec1", "int", "data", "cen", "cen", "cen", "txt", "txt"], res


def instagram_perfis(rs):
    rs = [r for r in rs if r["Instagram confere"].strip()]
    cab = ["Estabelecimento", "Perfil", "Seguidores (coleta)", "Posts (coleta)", "Coletado em", "Perfil correto",
           "Perfil é da casa", "Seguidores (±5%)", "Posts (±5%)", "Bio", "Observação"]
    lin = [[r["Estabelecimento"], r["perfil_coleta"], num(r["Seguidores"]), num(r["No posts total"]), dt(r["coletado_em"]),
            r["Instagram confere"], r["perfil_e_da_casa"], r["Seguidores confere"], r["No posts total confere"],
            r["Bio confere"], r["observacao"]] for r in rs]
    res = [("Perfil correto e da casa", len(rs), contagem(rs, "perfil_e_da_casa")),
           ("Seguidores", len(rs), contagem(rs, "Seguidores confere")),
           ("Posts", len(rs), contagem(rs, "No posts total confere")),
           ("Bio", len(rs), contagem(rs, "Bio confere"))]
    return cab, lin, ["txt", "txt", "int", "int", "data", "cen", "cen", "cen", "cen", "cen", "txt"], res


def horarios_pico(rs):
    # A auditoria mede o script: a leitura do autor é comparada com a coleta repetida no mesmo dia
    # (12/12/2026, maps_horarios_pico_2026-12-12_0654.csv), que é o critério (decisão de 17/12/2026).
    # A comparação com a coleta de novembro fica como informação: mede a mudança do índice no mês.
    rs = [r for r in rs if r["Barra 1 (auditoria)"].strip()]
    cab = ["Estabelecimento", "Capital", "Situação da coleta", "Coletado em"]
    tipos = ["txt", "cen", "cen", "data"]
    for i in (1, 2, 3):
        cab += [f"Barra {i}", f"Barra {i}: coleta 12/12", f"Barra {i}: auditoria", f"Barra {i}: diferença",
                f"Barra {i}: coleta de novembro"]
        tipos += ["cen", "int", "int", "int", "int"]
    cab += ["Dentro de ±10 pontos da coleta 12/12 (barras)", "Dentro de ±10 pontos da coleta de novembro (barras)"]
    tipos += ["int", "int"]
    lin, difs, difs_nov = [], [], []
    for k, r in enumerate(rs, 3):
        l = [r["nome"], r["capital"], r["situacao"], dt(r["coletado_em"])]
        cols_dif, cols_nov = [], []
        for i in (1, 2, 3):
            # Desde 18/12/2026 a barra (dia e hora) e o valor de novembro ficam em colunas separadas
            rot = r[f"Barra {i}"]
            nov = round(float(r[f"Barra {i} (coletado 12/11)"]) * 100)
            aud = round(float(r[f"Barra {i} (auditoria)"]) * 100)
            dez = round(float(r[f"Barra {i} (coletado 12/12)"]) * 100)
            difs.append(aud - dez)
            difs_nov.append(aud - nov)
            c_dez, c_aud = pe.get_column_letter(len(l) + 2), pe.get_column_letter(len(l) + 3)
            cols_dif.append(pe.get_column_letter(len(l) + 4))
            cols_nov.append((c_aud, pe.get_column_letter(len(l) + 5)))
            l += [rot.strip(), dez, aud, f"={c_aud}{k}-{c_dez}{k}", nov]
        l.append("=" + "+".join(f"(ABS({c}{k})<=10)" for c in cols_dif))
        l.append("=" + "+".join(f"(ABS({a}{k}-{n}{k})<=10)" for a, n in cols_nov))
        lin.append(l)
    fora = sum(abs(d) > 10 for d in difs)
    fora_nov = sum(abs(d) > 10 for d in difs_nov)
    res = [("Barras dentro de ±10 pontos da coleta 12/12 (critério)", len(difs), f"dentro {len(difs) - fora}; fora {fora}"),
           ("Diferença máxima para a coleta 12/12 (pontos)", len(difs), pe.br(max(abs(d) for d in difs), 0)),
           ("Limite superior de Wilson 95% (coleta 12/12)", len(difs), f"{pe.br(wilson(fora, len(difs)) * 100, 1)}%"),
           ("Barras dentro de ±10 pontos da coleta de novembro (mudança do índice)", len(difs_nov),
            f"dentro {len(difs_nov) - fora_nov}; fora {fora_nov}"),
           ("Diferença absoluta mediana para novembro (pontos)", len(difs_nov), pe.br(st.median(abs(d) for d in difs_nov), 1)),
           ("Diferença média para novembro, auditoria − coleta (pontos)", len(difs_nov),
            pe.br(sum(difs_nov) / len(difs_nov), 1))]
    return cab, lin, tipos, res


def entorno(rs):
    rs = [r for r in rs if r["fora_da_amostra_nova"] != "Yes"]
    cab = ["Estabelecimento de origem", "Item", "Grupo", "Categoria no Maps", "Contado na coleta", "Existe",
           "Grupo confere", "Distância: coleta (m)", "Distância: autor (m)", "Distância: diferença (m)",
           "Distância confere", "Nº de avaliações: coleta", "Nº de avaliações: autor", "Nº de avaliações confere"]
    lin = []
    for k, r in enumerate(rs, 3):
        aut = num(r["distancia_a"])
        lin.append([r["origem_nome"], r["nome"], r["grupo"], r["categoria_maps"], r["Contado"] or None, r["existe"],
                    r["grupo_confere"] or None, num(r["distancia_m"]), aut,
                    f"=I{k}-H{k}" if isinstance(aut, (int, float)) else None, r["distancia_confere"] or None,
                    num(r["n_avaliacoes"]), num(r["n_avaliacao_a"]), r["n_avaliacoes_confere"] or None])
    cont = [r for r in rs if r["Contado"] == "Sim"]
    dif = [abs(num(r["distancia_a"]) - num(r["distancia_m"])) for r in cont if isinstance(num(r["distancia_a"]), (int, float))]
    res = [("Existe", len(rs), contagem(rs, "existe")),
           ("Grupo", len(rs), contagem(rs, "grupo_confere")),
           ("Contado na coleta", len(rs), contagem(rs, "Contado")),
           ("Itens contados que existem", len(cont), contagem(cont, "existe")),
           ("Itens contados com grupo certo", len(cont), contagem(cont, "grupo_confere")),
           ("Itens contados a até 50 m da distância medida", len(cont),
            f"dentro {sum(d <= 50 for d in dif)}; fora {sum(d > 50 for d in dif)}; sem medida {len(cont) - len(dif)}"),
           # Wilson sobre os 91 itens, com zero erro nos que decidem a contagem (como na página do Notion)
           ("Limite superior de Wilson 95% (0 erro nos itens que decidem a contagem)", len(rs),
            f"{pe.br(wilson(0, len(rs)) * 100, 1)}%")]
    return cab, lin, ["txt", "txt", "cen", "txt", "cen", "cen", "cen", "int", "int", "int", "cen", "int", "int",
                      "cen"], res


def avaliacoes_2a(rs):
    rs = [r for r in rs if r["fora_da_amostra_nova"] == "No"]
    cab = ["Estabelecimento", "ID da avaliação", "Nota", "Data relativa (coleta)", "Data relativa (página)", "Editada",
           "Traduzida", "Texto confere", "Nota confere", "Gasto por pessoa (coleta)", "Gasto confere",
           "Notas por aspecto (coleta)", "Comida confere", "Serviço confere", "Ambiente confere", "Observação", "Link"]
    lin = [[r["nome_estabelecimento"], r["review_id"], num(r["Nota da avaliação"]), r["data_relativa"],
            r["data_relativa_na_pagina"] or None, sn(r["editada"]), sn(r["traduzida"]), r["texto_confere"],
            r["nota_confere"] or None, r["Gasto por pessoa (coletado)"] or None, r["gasto_confere"] or None,
            r["Notas por aspecto (coletado)"] or None, r["comida_confere"] or None, r["servico_confere"] or None,
            r["ambiente_confere"] or None, r["observacao"] or None, r["url"]] for r in rs]
    gasto = [r for r in rs if r["Gasto por pessoa (coletado)"].strip()]
    asp = [r for r in rs if r["Notas por aspecto (coletado)"].strip()]
    res = [("Texto", len(rs), contagem(rs, "texto_confere")),
           ("Nota", len(rs), contagem(rs, "nota_confere")),
           ("Gasto por pessoa (avaliações com gasto coletado)", len(gasto), contagem(gasto, "gasto_confere")),
           ("Notas por aspecto: comida (com nota coletada)", len(asp), contagem(asp, "comida_confere")),
           ("Notas por aspecto: serviço (com nota coletada)", len(asp), contagem(asp, "servico_confere")),
           ("Notas por aspecto: ambiente (com nota coletada)", len(asp), contagem(asp, "ambiente_confere")),
           ("Traduzida", len(rs), contagem(rs, "traduzida")),
           ("Avaliação não encontrada", len(rs),
            f"{sum('não encontrad' in r['observacao'].lower() for r in rs)} (coluna Observação)")]
    achadas = [r for r in rs if r["texto_confere"] == "Sim"]
    erros = sum(r["nota_confere"] not in ("Sim", "") for r in achadas)
    res.append(("Limite superior de Wilson 95% (avaliações encontradas)", len(achadas),
                f"{pe.br(wilson(erros, len(achadas)) * 100, 1)}%"))
    return cab, lin, ["txt", "txt", "int", "cen", "cen", "cen", "cen", "cen", "cen", "cen", "cen", "txt", "cen",
                      "cen", "cen", "txt", "txt"], res


def alugueis_b51(rs):
    # Censo dos 26 anúncios do modelo; o estrato 2 (73 do resto da coleta) saiu por decisão do autor de
    # 17/12/2026. Só a conformidade do que o script coleta; o térreo é triagem (B5.T).
    rs = sorted((r for r in rs if not r.get("Estrato da auditoria", "").startswith("2")),
                key=lambda r: (r["Portal"], r["Anúncio"]))
    cab = ["Anúncio", "Portal", "Anúncio no ar", "Bairro", "Bairro confere", "Tipo", "Tipo confere", "Área (m²)",
           "Área confere", "Aluguel (R$)", "Aluguel confere", "Condomínio (R$)", "Condomínio confere", "IPTU (R$)",
           "IPTU confere", "Custo total (R$)", "Conferido em", "Observação", "Link"]
    lin = [[r["Anúncio"], r["Portal"], r["Anúncio no ar"], r["Bairro"], r["Bairro confere"] or None,
            r["Tipo"] or None, r["Tipo confere"] or None, num(r["Área (m²)"]), r["Área confere"] or None,
            num(r["Aluguel (R$)"]), r["Aluguel confere"] or None, num(r["Condomínio (R$)"]),
            r["Condomínio confere"] or None, num(r["IPTU (R$)"]), r["IPTU confere"] or None,
            num(r["Custo total (R$)"]), dt(r["Conferido em"]), r["Observação"] or None, r["URL"]]
           for r in rs]
    ar = [r for r in rs if r["Anúncio no ar"] == "sim"]
    res = [("Anúncio no ar", len(rs), contagem(rs, "Anúncio no ar"))]
    res += [(f"{v} (anúncios no ar)", len(ar), contagem(ar, f"{v} confere"))
            for v in ("Bairro", "Tipo", "Área", "Aluguel", "Condomínio", "IPTU")]
    return cab, lin, ["txt", "cen", "cen", "txt", "cen", "cen", "cen", "int", "cen", "brl", "cen", "brl", "cen",
                      "brl", "cen", "brl", "data", "txt", "txt"], res


def mobiliario_b52(rs):
    # Censo das 179 ofertas que dão o preço dos itens (estrato 1, 3/11/2026), conferido em 17/12/2026.
    # É censo do que entrou no trabalho: contagem exata, sem Wilson (decisão do autor de 17/12/2026).
    rs = sorted((r for r in rs if not r.get("Estrato da auditoria", "").startswith("2")),
                key=lambda r: (r["Item"], r["Site"], r["Oferta"]))
    cab = ["Item", "Site", "Oferta", "Preço do anúncio (R$)", "Unidades no anúncio", "Preço por unidade (R$)",
           "Preço confere", "Unidades conferem", "Precisão do filtro", "Requisitos mínimos", "Observação", "Link"]
    lin = [[r["Item"], r["Site"], r["Oferta"], num(r["Preço do anúncio (R$)"]), num(r["Unidades no anúncio"]),
            num(r["Preço por unidade (R$)"]), r["Preço confere"] or None, r["Unidades conferem"] or None,
            r["Precisão do filtro"] or None, r["Requisitos mínimos"] or None, r["Observação"] or None, r["URL"]]
           for r in rs]
    res = []
    for rot, col, certo, ignora in (("Preço (±15%)", "Preço confere", {"dentro"}, {"não se aplica", "indisponível"}),
                                    ("Unidades", "Unidades conferem", {"igual"}, {"não se aplica"}),
                                    ("Precisão do filtro (regra do título)", "Precisão do filtro", {"atende à regra"},
                                     {"não se aplica"})):
        # Censo: contagem exata, sem Wilson (mesma regra de Maps, Instagram e aluguéis)
        conf = [r for r in rs if r[col] not in ignora]
        res.append((rot, len(conf), contagem(conf, col)))
    res.append(("Oferta sem conferência (link abre uma lista ou página fora do ar)", len(rs),
                str(sum(r["Preço confere"] == "não se aplica" for r in rs))))
    res.append(("Preço indisponível na conferência", len(rs), str(sum(r["Preço confere"] == "indisponível" for r in rs))))
    return cab, lin, ["txt", "cen", "txt", "brl", "int", "brl", "cen", "cen", "cen", "txt", "txt", "txt"], res


def bases_b41(rs):
    # Sorteio de 170 linhas do B4, finalizado em 18/12/2026. Fora da taxa de erro (decisão do autor):
    # "não conferido" (7, falta de tempo: CAGED, FipeZap, população por bairro, resumo por capital) e
    # "inconclusivo" (6: rendimento real da PNAD Contínua recalculado pelo IBGE; Selic de mês em curso).
    rs = sorted(rs, key=lambda r: (r["Base"], r["Arquivo"], num(r["Linha do arquivo"]) or 0))
    cab = ["Base", "Arquivo", "Linha", "Série conferida", "Valor no portal", "Valor confere", "Observação", "Portal"]
    lin = [[r["Base"], r["Arquivo"], num(r["Linha do arquivo"]), r["Série conferida"] or None,
            r["Valor no portal"] or None, r["Valor confere"] or None, r["Observação"] or None, r["Portal"] or None]
           for r in rs]
    conf = [r for r in rs if r["Valor confere"] in ("Sim", "Não")]
    erros = sum(r["Valor confere"] == "Não" for r in conf)
    res = [("Valor confere (todas as linhas sorteadas)", len(rs), contagem(rs, "Valor confere")),
           ("Limite superior de Wilson 95% (linhas conferidas)", len(conf), f"{pe.br(wilson(erros, len(conf)) * 100, 1)}%")]
    return cab, lin, ["cen", "txt", "int", "txt", "txt", "cen", "txt", "txt"], res


# Divergências com a página de dezembro, reabertas na página salva na coleta (dados-brutos/B1_acervo_jogos/
# acervos_luderias/, 17/10/2026): (casa, jogo) -> o que a página salva mostra. Nas quatro, é o valor gravado.
ACERVOS_PAGINA_SALVA = {
    ("Tubaleria", "Hanabi"): "R$ 15 / 7 dias (p06.html), igual ao coletado",
    ("Tubaleria", "Segue o Fluxo"): "R$ 30 / 7 dias (p01.html), igual ao coletado",
    ("Tubaleria", "Oath"): "presente, R$ 60 / 7 dias (p06.html), igual ao coletado",
    ("Nala Land - Bar de Jogos de Tabuleiro em Recife", "Azul: Vitrais de Sintra"):
        "R$ 30 / 1 dia, já indisponível (p02.html), igual ao coletado",
}


def acervos_b15(rs):
    # Sorteio de 200 jogos dos 39 acervos (15/11/2026). Erro do script é o que diverge também da página salva no
    # dia da coleta; o que só diverge da página de dezembro é inconclusivo e sai da taxa (decisão do autor, 19/12/2026).
    # Releitura: dez jogos marcados por clique (visão Redigitação); dois deles não têm preço na coleta.
    rs = sorted((r for r in rs if r["fora_da_amostra_nova"] != "Yes"), key=lambda r: (r["Casa na fonte"], r["Jogo"]))
    cab = ["Estabelecimento", "Jogo", "Fonte", "Jogo encontrado", "Aluguel (coleta)", "Aluguel (auditoria)",
           "Aluguel confere", "Aluguel (redigitado)", "Dias (coleta)", "Dias (auditoria)", "Dias conferem", "Página salva na coleta",
           "Motivo", "Observação", "Link"]
    lin = [[r["Casa na fonte"], r["Jogo"], r["Fonte"], r["Jogo encontrado"], num(r["Aluguel (coletado)"]),
            num(r["Aluguel (auditoria)"]), r["Aluguel confere"] or None, num(r["Aluguel (redigitado)"]), num(r["Dias de aluguel (coletado)"]),
            num(r["Dias de aluguel (auditoria)"]), sn(r["Dias de aluguel confere"]) or None,
            ACERVOS_PAGINA_SALVA.get((r["Casa na fonte"], r["Jogo"])), r["Motivo"] or None,
            r["observacao"] or None, r["Link da fonte"]] for r in rs]
    achados = [r for r in rs if r["Jogo encontrado"] == "presente"]
    preco = [r for r in achados if r["Aluguel (coletado)"]]
    dias = [r for r in achados if r["Dias de aluguel (coletado)"]]
    sem = [r for r in achados if not r["Aluguel (coletado)"]]
    previa = [r for r in rs if r["Fonte"] in ("lista", "ludopedia")]
    div = [r for r in rs if r["Jogo encontrado"] != "presente" or r["Aluguel confere"] != "Sim"
           or r["Dias de aluguel confere"] != "sim"]
    erros = sum((r["Casa na fonte"], r["Jogo"]) not in ACERVOS_PAGINA_SALVA for r in div)
    inconcl = len(div) - erros
    n = len(rs) - inconcl
    relidos = [r for r in rs if r["Aluguel (redigitado)"]]
    iguais = sum(num(r["Aluguel (redigitado)"]) == num(r["Aluguel (coletado)"]) for r in relidos)
    res = [("Jogo encontrado na página de dezembro", len(rs), contagem(rs, "Jogo encontrado")),
           ("Aluguel na página de dezembro (jogos com preço coletado)", len(preco), contagem(preco, "Aluguel confere")),
           ("Jogos sem preço na coleta e na fonte", len(sem), contagem(sem, "Aluguel confere")),
           ("Dias de aluguel na página de dezembro (jogos com período coletado)", len(dias),
            contagem(dias, "Dias de aluguel confere")),
           ("Títulos de listas extraídas antes do script (11 casas)", len(previa), contagem(previa, "Jogo encontrado")),
           ("Inconclusivos (divergem de dezembro, iguais à página salva na coleta)", len(rs), str(inconcl)),
           ("Releitura sem o valor coletado à vista (jogos com preço digitado)", len(relidos),
            f"igual {iguais}; diferente {len(relidos) - iguais}"),
           ("Erros do script (jogos conclusivos)", n, str(erros)),
           ("Limite superior de Wilson 95% (jogos conclusivos)", n, f"{pe.br(wilson(erros, n) * 100, 1)}%")]
    return cab, lin, ["txt", "txt", "cen", "cen", "brl", "brl", "cen", "brl", "int", "int", "cen", "txt", "cen", "txt",
                      "txt"], res


# Encerrada pelo autor em 19/12/2026 sem todas as linhas. O "Não" do Double Premium Cheddar não é erro: os R$ 28,90 são
# do cardápio de 12/2022 (Captura de Tela 2026-10-12 às 19.54.58.png) e os R$ 39,90, do de 04/2025 (19.54.37.png).
OBS_CARDAPIOS = "a auditoria teve de ser encerrada antes da conferência de todas as linhas sorteadas"
CARDAPIOS_NOTA = {
    ("Chef on Play", "Double Premium Cheddar"): "Não conta como erro: R$ 28,90 no cardápio de 12/2022 e R$ 39,90 no de 04/2025",
    ("Castelos Bar & Boardgames", "Heineken ou Heineken Zero"): "Erro; a transcrição atual já traz R$ 16,90",
    ("La Tabuleria", "Pink Mule Lemonade"): "Erro; a transcrição atual já traz R$ 28,00",
    ("Ludus Luderia", "Red Label"): "Os R$ 32,00 digitados são do Black Label, nome que a linha trazia por engano",
    ("Arcadea Gaming Pub", "Água mineral"): "Releitura digitada não bate com a fonte, que mostra R$ 7,00, igual ao coletado",
    ("Chef on Play", "Premium do Chef"): "Releitura digitada não bate com a fonte de 04/2025, que mostra R$ 37,90, igual ao coletado",
}


def cardapios_b14(rs):
    def situacao(r):
        if r["Item encontrado"] == "Não":
            return "não encontrado"
        return "preço conferido" if r["Preço confere"] else "não conferido"

    def item(r):
        return r["Item"].split(" · ", 1)[-1]

    rs = sorted((r for r in rs if r["Fora da amostra nova"] != "Yes"),
                key=lambda r: (r["Estabelecimento"], num(r["Linha do arquivo"]) or 0, item(r)))
    cab = ["Estabelecimento", "Item", "Variação", "Categoria", "Subcategoria", "Fonte da taxa", "Situação",
           "Preço (coleta)", "Preço (auditoria)", "Preço confere", "Preço (redigitado)", "Subcategoria confere",
           "Descrição confere", "Motivo", "Nota da auditoria", "Observação"]
    lin = [[r["Estabelecimento"], item(r), r["Variação"] or None, r["Categoria (coletado)"], r["Subcategoria (coletado)"],
            r["Fonte da taxa"] or None, situacao(r), num(r["Preço (coletado)"]), num(r["Preço (auditoria)"]),
            r["Preço confere"] or None, num(r["Preço (redigitado)"]), r["Subcategoria confere"] or None,
            r["Descrição confere"] or None, r["Motivo"] or None,
            CARDAPIOS_NOTA.get((r["Estabelecimento"], item(r))), r["Observação"] or None] for r in rs]
    conf = [r for r in rs if situacao(r) == "preço conferido"]
    taxa = [r for r in rs if "couvert" in r["Categoria (coletado)"]]
    taxa_conf = [r for r in taxa if situacao(r) == "preço conferido"]
    erros = sum(r["Preço confere"] == "Não" and item(r) != "Double Premium Cheddar" for r in conf)
    relidos = [r for r in rs if r["Preço (redigitado)"]]
    iguais = sum(num(r["Preço (redigitado)"]) == num(r["Preço (coletado)"]) for r in relidos)
    sit = Counter(situacao(r) for r in rs)
    res = [("Situação das linhas sorteadas", len(rs),
            "; ".join(f"{k} {v}" for k, v in sit.most_common()) + f". Observação: {OBS_CARDAPIOS}"),
           ("Preço (itens conferidos)", len(conf), f"igual {len(conf) - erros}; diferente {erros}"),
           ("Taxas de entrada conferidas", len(taxa), f"{len(taxa_conf)} de {len(taxa)}, com "
            f"{sum(r['Preço confere'] == 'Não' for r in taxa_conf)} erros"),
           ("Releitura do preço (itens com preço redigitado)", len(relidos),
            f"igual {iguais}; diferente {len(relidos) - iguais} (nas diferentes, a fonte confirma o valor coletado)"),
           ("Limite superior de Wilson 95% (itens conferidos)", len(conf),
            f"{pe.br(wilson(erros, len(conf)) * 100, 1)}%, acima do critério de 5%")]
    return cab, lin, ["txt", "txt", "txt", "cen", "cen", "txt", "cen", "brl", "brl", "cen", "brl", "cen", "cen", "cen",
                      "txt", "txt"], res


# Grupo de cada auditoria no resumo, na ordem da página do Notion (decisão do autor de 17/12/2026):
# censo prova os dados do trabalho; conformidade prova o script (com Wilson); completude, a cobertura.
GRUPOS = ["Auditoria de dados", "Auditoria de scripts – fidelidade", "Auditoria de scripts – cobertura"]
GRUPO = {"B1.1 Maps básico": 0, "B1.5 Instagram perfis": 0, "B5.1 Aluguéis": 0, "B5.2 Mobiliário": 0,
         "B1.2 Horários de pico": 1, "B1.3 Entorno": 1, "B1.4A Cardápios": 1, "B1.5A Acervos": 1, "B2.1 Avaliações": 1, "B4.1 Bases públicas": 1}

# (aba, título, banco do Notion, função, larguras)
AUDITORIAS = [
    ("B1.1 Maps básico", "Auditoria do Google Maps básico (63 casas)", "B1.1A – Perfis (google maps)",
     maps_basico, [34, 16, 14, 12, 13, 12, 12, 13, 12, 40, 30]),
    ("B1.5 Instagram perfis", "Auditoria dos perfis do Instagram (61 perfis)", "B1.6A – Perfis (instagram)",
     instagram_perfis, [32, 26, 12, 10, 12, 11, 11, 12, 10, 10, 40]),
    ("B1.2 Horários de pico", "Auditoria dos horários de pico (56 casas, 3 barras cada)",
     "B1.2A – Curvas de horário", horarios_pico, [34, 16, 16, 12] + [16, 10, 10, 11, 11] * 3 + [14, 14]),
    ("B1.3 Entorno", "Auditoria do entorno no Google Maps (91 itens)", "B1.3A – Entorno",
     entorno, [30, 34, 11, 22, 10, 9, 10, 11, 11, 11, 12, 12, 12, 12]),
    ("B1.4A Cardápios", "Auditoria dos cardápios (sorteio de 200 itens em 47 casas, encerrada antes do fim)",
     "B1.4A – Cardápios", cardapios_b14, [32, 34, 16, 18, 18, 34, 14, 11, 11, 10, 11, 12, 11, 14, 44, 40]),
    ("B1.5A Acervos", "Auditoria dos acervos de jogos (sorteio de 200 jogos em 39 casas)", "B1.5A – Acervos de Jogos",
     acervos_b15, [32, 34, 14, 12, 11, 11, 11, 12, 9, 10, 10, 34, 16, 34, 30]),
    ("B2.1 Avaliações", "Auditoria das avaliações do Google Maps (200 da amostra de 16/11)",
     "B2.1A – Avaliações", avaliacoes_2a, [30, 22, 8, 14, 14, 9, 10, 10, 10, 12, 10, 24, 10, 10, 10, 34, 30]),
    ("B5.1 Aluguéis", "Auditoria dos anúncios de aluguel do modelo (censo, 26 anúncios)",
     "B5.1A – Aluguéis", alugueis_b51,
     [34, 14, 10, 18, 12, 18, 10, 9, 10, 12, 10, 12, 10, 11, 10, 12, 12, 30, 30]),
    ("B5.2 Mobiliário", "Auditoria das ofertas do mobiliário (censo, 179 ofertas)",
     "B5.2A – Mobiliário", mobiliario_b52, [30, 13, 44, 12, 10, 12, 11, 11, 13, 34, 34, 30]),
    ("B4.1 Bases públicas", "Auditoria das bases públicas (sorteio de 170 linhas)", "B4.1A – Bases públicas",
     bases_b41, [14, 44, 8, 40, 14, 14, 50, 30]),
]


def main() -> None:
    pe.wb = Workbook()
    pe.wb.remove(pe.wb.active)
    pe.INDICE.clear()
    resumo = []
    with tempfile.TemporaryDirectory() as tmp:
        for aba, titulo, banco, func, larg in AUDITORIAS:
            cab, lin, tipos, res = func(ler_banco(banco, Path(tmp)))
            pe.nova_aba(aba, titulo, cab, lin, tipos, f"{FONTE}; banco “{banco}”", larguras=larg)
            resumo += [[GRUPO[aba], GRUPOS[GRUPO[aba]], titulo.split(" (")[0], item, n, r] for item, n, r in res]
    resumo = [l[1:] for l in sorted(resumo, key=lambda l: l[0])]
    # Auditoria de dados: concordância com a fonte em %, no lugar de "confere" (decisão do autor de 18/12/2026)
    # "similar" na bio é aceito (só horário ou data de evento mudou); "Anúncio no ar" é disponibilidade, não concordância
    certos = ("dentro", "igual", "Sim", "atende à regra", "similar")
    for l in resumo:
        if l[0] != GRUPOS[0] or l[2] == "Anúncio no ar":
            continue
        try:
            partes = {p.strip().rsplit(" ", 1)[0]: int(p.strip().rsplit(" ", 1)[1]) for p in l[4].split(";")}
        except (ValueError, IndexError):
            continue
        tot = sum(partes.values())
        if tot and any(k in certos for k in partes):
            ok = sum(v for k, v in partes.items() if k in certos)
            l[4] = f"{l[4]} (concordância {pe.br(ok / tot * 100, 1)}%)"
    ws = pe.nova_aba("Resumo", "Resumo das auditorias concluídas",
                     ["Grupo", "Auditoria", "Item conferido", "N", "Resultado"],
                     resumo, ["txt", "txt", "txt", "int", "txt"], FONTE, larguras=[34, 40, 36, 8, 60],
                     notas=("Auditoria de dados: concordância com a fonte, sem intervalo de Wilson. Auditoria de scripts: limite "
                            "superior de Wilson de 95% até 5%. Nos cardápios, a auditoria teve de ser encerrada antes da conferência de todas as linhas sorteadas. As auditorias de cobertura do B2 e do entorno, não feitas, ficam fora; a recodificação cega está no Apêndice F.",))
    pe.wb.move_sheet(ws, -(len(pe.wb.sheetnames) - 1))
    itens = [(i, t, f, a) for i, (a, t, f) in enumerate([pe.INDICE[-1], *pe.INDICE[:-1]], 1)]
    pe.escrever_indice(pe.wb, "Auditorias manuais do autor", itens)
    pe.wb.save(SAIDA)
    print(f"{SAIDA.relative_to(RAIZ)}: {len(AUDITORIAS)} auditorias, {len(resumo)} itens no resumo")


if __name__ == "__main__":
    main()
