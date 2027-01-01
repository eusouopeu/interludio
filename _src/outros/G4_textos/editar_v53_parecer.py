"""Aplica ao v50.docx (fonte do PDF v52) os ajustes do parecer da orientação de 10/12/2026 e grava o v53."""
import copy
import re
import sys

from docx import Document
from lxml import etree

SRC = "/Users/pedro/Codigos/analise-dados/arquivos-tcc-luderia/textos-tcc/trabalho/TCC_luderia_v50.docx"
DST = sys.argv[1]  # caminho de saída
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

d = Document(SRC)
body = d.element.body
log = []


def ptext(p):
    return "".join(t.text or "" for t in p.iter(W + "t"))


def all_pars():
    return list(body.iter(W + "p"))


def top_pars():
    return [e for e in body.iterchildren() if e.tag == W + "p"]


def find_par(sub, scope=None):
    ps = [p for p in (scope if scope is not None else all_pars()) if sub in ptext(p)]
    if len(ps) != 1:
        raise SystemExit(f"find_par: {len(ps)} parágrafos com {sub[:70]!r}")
    return ps[0]


def replace_in(p, old, new, primeira=False):
    """Troca old por new no texto do parágrafo, preservando a formatação dos runs fora do trecho."""
    ts = list(p.iter(W + "t"))
    full = "".join(t.text or "" for t in ts)
    k = full.find(old)
    if k < 0 or (not primeira and full.find(old, k + 1) >= 0):
        raise SystemExit(f"replace_in: {full.count(old)} ocorrências de {old[:70]!r}")
    end = k + len(old)
    pos = 0
    first = True
    for t in ts:
        s = t.text or ""
        a, b = pos, pos + len(s)
        pos = b
        if b <= k or a >= end:
            continue
        lo, hi = max(k, a) - a, min(end, b) - a
        if first:
            t.text = s[:lo] + new + s[hi:]
            first = False
        else:
            t.text = s[:lo] + s[hi:]
        t.set(XML_SPACE, "preserve")
    log.append(f"ok: {old[:60]!r}")


def rep(old, new):
    p = find_par(old)
    replace_in(p, old, new)
    return p


def find_caption(text):
    ps = [p for p in top_pars() if ptext(p).strip() == text and p.getnext() is not None and p.getnext().tag == W + "tbl"]
    if len(ps) != 1:
        raise SystemExit(f"find_caption: {len(ps)} para {text!r}")
    return ps[0]


def set_text(p, text):
    rs = [r for r in p.iter(W + "r") if r.find(W + "t") is not None]
    for r in rs[1:]:
        r.getparent().remove(r)
    t = rs[0].find(W + "t")
    t.text = text
    t.set(XML_SPACE, "preserve")
    for t2 in list(rs[0].findall(W + "t"))[1:]:
        rs[0].remove(t2)


def strip_bookmarks(el):
    for tag in ("bookmarkStart", "bookmarkEnd"):
        for b in list(el.iter(W + tag)):
            b.getparent().remove(b)


def clone_par(template, text, bookmark=None):
    p = copy.deepcopy(template)
    strip_bookmarks(p)
    for h in list(p.iter(W + "hyperlink")):  # achata hyperlinks do modelo
        parent = h.getparent()
        idx = parent.index(h)
        for c in list(h):
            parent.insert(idx, c)
            idx += 1
        parent.remove(h)
    set_text(p, text)
    if bookmark:
        bid = str(9000 + len(log))
        bs = etree.SubElement(p, W + "bookmarkStart")
        bs.set(W + "id", bid)
        bs.set(W + "name", bookmark)
        be = etree.SubElement(p, W + "bookmarkEnd")
        be.set(W + "id", bid)
        ppr = p.find(W + "pPr")
        p.remove(bs); p.remove(be)
        i = list(p).index(ppr) + 1 if ppr is not None else 0
        p.insert(i, bs); p.insert(i + 1, be)
    return p


def insert_after(ref, *els):
    for e in els:
        ref.addnext(e)
        ref = e
    return ref


def set_cell(tc, text):
    ps = tc.findall(W + "p")
    for p in ps[1:]:
        tc.remove(p)
    set_text(ps[0], text)


def make_table(template, header, rows, widths):
    t = copy.deepcopy(template)
    trs = t.findall(W + "tr")
    head, mid, last = trs[0], trs[1], trs[-1]
    for tr in trs:
        t.remove(tr)
    grid = t.find(W + "tblGrid")
    for g in list(grid):
        grid.remove(g)
    for w in widths:
        gc = etree.SubElement(grid, W + "gridCol")
        gc.set(W + "w", str(w))
    tw = t.find(W + "tblPr").find(W + "tblW")
    tw.set(W + "w", str(sum(widths)))

    def row(tpl, vals):
        tr = copy.deepcopy(tpl)
        tcs = tr.findall(W + "tc")
        first, other = tcs[0], tcs[-1]
        for tc in tcs:
            tr.remove(tc)
        for j, (v, w) in enumerate(zip(vals, widths)):
            tc = copy.deepcopy(first if j == 0 else (tcs[1] if len(tcs) > 2 and j < len(vals) - 1 else other))
            tc.find(W + "tcPr").find(W + "tcW").set(W + "w", str(w))
            set_cell(tc, v)
            tr.append(tc)
        return tr

    last = copy.deepcopy(last)
    for tag in ("b", "bCs"):
        for b in last.iter(W + tag):
            b.set(W + "val", "false")
    t.append(row(head, header))
    for i, r in enumerate(rows):
        t.append(row(last if i == len(rows) - 1 else mid, r))
    return t


# ------------------------------------------------------------------ (a) quadros 9 e 22 inteiros no PDF
def keep_table_together(caption_text):
    cap = find_caption(caption_text)
    tbl = cap.getnext()
    assert tbl.tag == W + "tbl"
    rows = tbl.findall(W + "tr")
    for tr in rows[:-1]:
        for p in tr.iter(W + "p"):
            ppr = p.find(W + "pPr")
            kn = ppr.find(W + "keepNext")
            if kn is None:
                kn = etree.SubElement(ppr, W + "keepNext")
            kn.set(W + "val", "true")
    log.append(f"ok: quadro mantido inteiro: {caption_text}")


keep_table_together("Quadro 9 – Grade ERRC da luderia")
keep_table_together("Quadro 22 – Matriz de riscos")

# ------------------------------------------------------------------ renumeração das tabelas 14 e 15 (antes de inserir as novas)
for p in all_pars():
    full = ptext(p)
    for velho, novo in (("Tabela 15", "Tabela §17"), ("Tabela 14", "Tabela §15")):
        while velho in ptext(p):
            replace_in(p, velho, novo, primeira=True)
for t in body.iter(W + "t"):
    if t.text and "§" in t.text:
        t.text = t.text.replace("Tabela §", "Tabela ")
log.append("ok: Tabela 14 → 15 e Tabela 15 → 17")

# ------------------------------------------------------------------ (b) objetivo geral
OBJ = ("avaliar a viabilidade mercadológica, operacional e financeira de uma luderia em Salvador e, em caso positivo, "
       "identificar as condições de ponto, formato, preço, acervo e investimento necessárias à sua implantação")
rep("O objetivo do trabalho é elaborar um plano de negócios baseado em evidências para uma luderia em Salvador, dimensionar o investimento e o retorno estimados e indicar as condições em que o negócio se sustenta.",
    f"O objetivo do trabalho é {OBJ}, por meio de um plano de negócios baseado em evidências.")
rep("The objective of this study is to build an evidence-based business plan for a board game cafe in Salvador, to size the estimated investment and return and to state the conditions under which the business holds.",
    "The objective of this study is to assess the market, operational and financial viability of a board game cafe in Salvador and, if viable, to identify the conditions of location, format, price, game library and investment required for its implementation, through an evidence-based business plan.")
rep("Este trabalho tem como objetivo avaliar a viabilidade mercadológica, operacional e financeira de uma luderia em Salvador, para indicar se o investimento deve ser feito e sob quais condições o negócio se sustenta.",
    f"Este trabalho tem como objetivo geral {OBJ}.")
rep("Este trabalho teve o escopo de elaborar um plano de negócios para uma luderia em Salvador, dimensionar seus gastos e suas receitas, e avaliar a viabilidade do negócio.",
    f"Este trabalho teve como objetivo geral {OBJ}.")

# ------------------------------------------------------------------ resumo e abstract (c, d, n)
rep("O negócio é viável no cenário provável e cobre a operação com folga de 53% sobre o ponto de equilíbrio. A viabilidade depende fortemente do fluxo no pico e do ticket médio. Quedas de 22% no fluxo e de 24% no ticket médio levam o valor presente líquido a zero – e a mediana das quatro visitas fica praticamente no ponto de ruptura do fluxo. O plano condiciona o investimento a duas validações: a visita aos imóveis anunciados nos dez bairros de maior renda de Salvador, que confirma o aluguel e define o orçamento da reforma, e a confirmação da curva de horários de pico em Salvador.",
    "O modelo demonstra viabilidade financeira no cenário provável, que cobre a operação com folga de 53% sobre o ponto de equilíbrio, mas as premissas que a sustentam ainda não foram confirmadas empiricamente. A viabilidade depende fortemente do fluxo no pico e do ticket médio. Quedas de 22% no fluxo e de 24% no ticket médio levam o valor presente líquido a zero, e a margem na demanda é estreita: com a mediana das quatro visitas, de 5,08 pessoas por hora, o valor presente líquido cai para R$ 45 mil e, com a média das três visitas de menor movimento, de 4,73, fica negativo em R$ 163 mil. O plano condiciona o investimento a quatro validações: a visita aos imóveis anunciados nos dez bairros de maior renda de Salvador, que confirma o aluguel e define o orçamento da reforma; a confirmação da curva de horários de pico em Salvador; a do ticket médio local; e a da capacidade de captar clientes.")
rep("The business is viable in the likely scenario and covers operations with a 53% margin above break-even. Viability depends heavily on peak customer flow and on the average ticket. Drops of 22% in flow and of 24% in the average ticket take net present value to zero – and the median of the four visits sits practically at the flow break point. The plan makes the investment conditional on two validations: a visit to the listed properties in the ten highest-income neighbourhoods of Salvador, which confirms the rent and sets the renovation budget, and confirmation of the peak-hour curve in Salvador.",
    "The model shows financial viability in the likely scenario, which covers operations with a 53% margin above break-even, but the assumptions behind it have not yet been empirically confirmed. Viability depends heavily on peak customer flow and on the average ticket. Drops of 22% in flow and of 24% in the average ticket take net present value to zero, and the demand margin is narrow: at the median of the four visits, 5.08 people per hour, net present value falls to R$45,000 and, at the mean of the three quietest visits, 4.73, it turns negative at R$163,000. The plan makes the investment conditional on four validations: a visit to the listed properties in the ten highest-income neighbourhoods of Salvador, which confirms the rent and sets the renovation budget; confirmation of the peak-hour curve in Salvador; confirmation of the local average ticket; and confirmation of the capacity to attract customers.")

# ------------------------------------------------------------------ sumário executivo
rep("Nesse conjunto, a mediana do gasto declarado é de R$ 80,67 por pessoa.",
    "Nesse conjunto, a mediana do gasto declarado é de R$ 80,67 por pessoa. Na própria São Jogue, o gasto declarado é de R$ 83,33 por pessoa, média de apenas três avaliações com o valor informado (mediana de R$ 90,00): 3% acima da mediana das 21 casas, mas com base pequena demais para servir de premissa, o que torna a validação do ticket médio local uma condição anterior ao investimento (seção 10.4).")
rep("O negócio é viável nas premissas prováveis, com VPL positivo mesmo sem o valor residual (R$ 201 mil).",
    "O modelo indica viabilidade financeira nas premissas prováveis, com VPL positivo mesmo sem a perpetuidade: R$ 154 mil só com os cinco anos projetados e R$ 220 mil com o encerramento no ano 5 e a recuperação da caução, do capital de giro e da revenda dos ativos (Tabela 14). Essa viabilidade é do modelo; as premissas que a sustentam ainda dependem de confirmação empírica.")
rep("A margem mais estreita está no fluxo, em que o ponto de ruptura, de 5,00 pessoas por hora, fica logo abaixo da mediana das quatro visitas de observação (5,08).",
    "A margem mais estreita está no fluxo, em que o ponto de ruptura, de 5,00 pessoas por hora, fica só 2% abaixo da mediana das quatro visitas de observação (5,08): com a mediana no lugar da média, o VPL cai para R$ 44,59 mil e, com a média das três visitas de menor movimento (4,73), fica em -R$ 163,03 mil. Com o fluxo na mediana, uma queda de 10% no ticket médio já leva o VPL a -R$ 225,50 mil (Tabela 16).")

# ------------------------------------------------------------------ cap. 3: PRC exploratória, conferência do script, uso de IA
rep("O tema com penalidade maior que a recompensa é tratado como obrigatório.",
    "O tema com penalidade maior que a recompensa é tratado como obrigatório. Como a nota vai de 1 a 5 e a referência, de 4,70, fica perto do teto, a recompensa de um tema não passa de 0,30 ponto, enquanto a penalidade pode chegar a 3,70; a adaptação tende, portanto, a classificar os temas como obrigatórios. Por isso, a classificação é exploratória: indica a direção e o peso relativo de cada tema na nota, sem substituir a classificação de Kano com dados de desempenho por atributo.")
rep("A conferência do script na página não foi concluída e permanece como limitação (seção 3.3).",
    "A conferência do script na página, por amostra de auditoria sorteada, não foi concluída nesta versão; ela e a auditoria manual das curvas de horários de pico usadas nas horas de pico equivalentes (R02 e R03) ficam como limitação (seção 3.3) e como verificação anterior ao investimento (seção 10.4).")
p_val = find_par("A codificação das avaliações foi validada por recodificação cega do autor (Quadro 4 e Apêndice F).")
insert_after(p_val, clone_par(p_val,
    "O trabalho usou inteligência artificial em três frentes, todas conferidas pelo autor. A primeira codificação das avaliações do B2 foi feita pelo modelo de linguagem Claude, da Anthropic, e validada por recodificação cega (Apêndice F). Os scripts de coleta e de análise e o modelo financeiro foram escritos com o apoio do assistente de programação Claude Code, da mesma empresa, e podem ser executados de novo a partir do repositório público do trabalho (Teles, 2026a). A revisão da redação também contou com esse apoio. Nenhum número do trabalho vem de resposta de modelo de linguagem sem fonte rastreável: cada valor sai de um dado coletado e de um script que o reproduz."))

# ------------------------------------------------------------------ cap. 5: Mann-Whitney
rep("Nem a estação sobre trilhos nem o shopping de grande porte se associam a mais avaliações. A decisão afetada é o ponto: nenhum dos dois entra como critério de escolha.",
    "Os testes não detectam diferença, mas isso não demonstra que estação e shopping deixem de se associar a mais avaliações: com 63 casas, grupos desiguais e a concentração em São Paulo, o teste tem pouco poder para detectar diferenças do tamanho das observadas nas medianas, de 20% e 23% a mais de avaliações. A decisão afetada é o ponto: os dois não entram como requisito, porque os dados não sustentam exigi-los, mas também não são descartados e ficam como critério complementar na comparação dos imóveis visitados (seção 10.4).")
q5 = find_par("Deixar shopping e estação sobre trilhos fora dos critérios do ponto")
replace_in(q5, "Deixar shopping e estação sobre trilhos fora dos critérios do ponto",
           "Não exigir shopping nem estação sobre trilhos no ponto, mas usá-los como critério complementar")
q5e = find_par("Sem diferença nas avaliações dos concorrentes (Mann-Whitney, p = 0,25)")
replace_in(q5e, "Sem diferença nas avaliações dos concorrentes (Mann-Whitney, p = 0,25)",
           "Diferença não significativa nas avaliações (Mann-Whitney, p = 0,34 e 0,25), que não basta para afirmar nem para descartar associação")

# ------------------------------------------------------------------ cap. 6: PRC
rep("Pela PRC adaptada (seção 3.4), o atendimento é atributo obrigatório.",
    "Pela PRC adaptada (seção 3.4), de caráter exploratório, o atendimento se comporta como atributo obrigatório.")
rep("A explicação de jogos segue o mesmo padrão (4,85 no elogio e 2,62 na crítica).",
    "A explicação de jogos segue o mesmo padrão (4,85 no elogio e 2,62 na crítica). Como a referência de 4,70 deixa pouco espaço para a recompensa numa escala que termina em 5, o resultado mostra sobretudo que a crítica a esses temas pesa muito mais na nota que o elogio; a classificação de Kano fica como indicação, e não como prova.")
rep("A escolha do turno de 3 horas se deve à simplicidade operacional – o período cobre com folga a permanência média medida nas visitas à São Jogue, de 109 minutos, e organiza as reservas em turnos fixos, sem reduzir a capacidade do salão abaixo do previsto nos dias e horários de pico.",
    "A escolha do turno de 3 horas se deve à simplicidade operacional: o período cobre com folga a permanência média medida nas visitas à São Jogue, de 109 minutos, e organiza as reservas pelo horário de início. O turno é o limite de permanência pago pela taxa, e não um bloqueio da mesa: quando o grupo sai antes do fim, a mesa volta a ser ocupada no mesmo turno. A capacidade do salão calculada na seção 7.2 depende desse reaproveitamento.")

# ------------------------------------------------------------------ cap. 7: capacidade e convenção coletiva
rep("O salão, portanto, não limita a demanda prevista, e a folga absorve os horários mais cheios sem mesas adicionais.",
    "O salão, portanto, não limita a demanda prevista, e a folga absorve os horários mais cheios sem mesas adicionais. Esse teto supõe que a mesa seja reaproveitada quando o grupo sai, em média depois de 109 minutos. Se cada grupo ocupasse a mesa pelo turno inteiro de 3 horas, o salão comportaria 9,60 pessoas por hora no pico (8 mesas × 3,60 pessoas ÷ 3 horas): ainda acima do provável, de 6,40, mas abaixo do otimista, de 11,43, que passaria a ser limitado pelo salão, com VPL de R$ 6,36 milhões em vez de R$ 7,97 milhões. Por isso, a reserva marca o horário de início, e a mesa liberada é oferecida a quem espera no mesmo turno.")
rep("O adicional de 35% adotado diz respeito à convenção coletiva da categoria em Salvador – acima dos 20% da CLT (CONVENÇÃO..., 2025).",
    "O adicional de 35% adotado diz respeito à convenção coletiva da categoria em Salvador – acima dos 20% da CLT (CONVENÇÃO..., 2025). Essa convenção vigorou de 1º de maio de 2024 a 30 de abril de 2026; nas buscas feitas em dezembro de 2026, a convenção seguinte não foi localizada, e o modelo mantém os 35%. O efeito no resultado é pequeno, porque os salários vêm das admissões do Novo CAGED, e não do piso da convenção: com adicional de 30% ou com os 20% da CLT, o VPL provável subiria R$ 5,35 mil e R$ 16,06 mil, e um reajuste de 5% na folha o reduziria em R$ 37,88 mil, para R$ 779,68 mil.")

# ------------------------------------------------------------------ cap. 9.1 e 9.2: capital de giro
rep("o investimento em marketing, o capital de giro e o preço do aluguel de jogos.",
    "o investimento em marketing, a regra do capital de giro e o preço do aluguel de jogos. O capital de giro é fixado em dois meses de custo fixo; como o custo fixo muda com o cenário, o valor em reais também muda (Tabela 5).")
p_giro = rep("Ele foi definido no valor de dois meses de custos fixos, R$ 59 mil, e cobre os primeiros meses da rampa, em que a receita ainda fica abaixo dos custos.",
    "Ele foi definido no valor de dois meses de custos fixos de cada cenário – R$ 49 mil no otimista, R$ 59 mil no provável e R$ 72 mil no pessimista – e cobre os primeiros meses da rampa, em que a receita ainda fica abaixo dos custos.")
insert_after(p_giro, clone_par(p_giro,
    "No provável, o caixa acumulado da operação chega ao ponto mais baixo no mês 4, com déficit de R$ 24,80 mil, 42% do capital de giro, e o LAJIDA mensal fica positivo a partir do mês 5; a necessidade máxima de caixa é o próprio investimento, sem aporte adicional. No otimista, o LAJIDA é positivo desde o primeiro mês. No pessimista, a reserva se esgota no mês 3: o déficit acumulado passa de R$ 62,81 mil no mês 2 para R$ 92,87 mil no mês 3, acima dos R$ 72,21 mil do capital de giro, e a operação exigiria aportes de R$ 20,67 mil até o mês 3, R$ 105,43 mil até o mês 6 e R$ 250,65 mil até o mês 12, além dos R$ 542 mil investidos. O plano de contingência interrompe essa trajetória antes: o G5 dispara com três meses seguidos de LAJIDA negativo ou caixa abaixo de um mês de custo fixo, e o G6 avalia a saída a partir do mês 12 (Quadro 24)."))

# ------------------------------------------------------------------ cap. 9.4: VPL por horizonte (f) e nota do payback (k)
rep("payback simples e descontado = anos até a soma dos fluxos, sem e com desconto, ficar positiva (Tabela 11).",
    "payback simples e descontado = anos até a soma dos fluxos, sem e com desconto, ficar positiva (Tabela 11), sem o valor residual; VPL sem valor residual = encerramento no ano 5 com a devolução da caução e do capital de giro, sem a revenda dos ativos (Tabela 14).")
p674 = find_par("Os indicadores do cenário provável superam a TMA e permanecem positivos sem depender do valor residual")
cap_tpl = find_caption("Tabela 15 – Ponto de ruptura das premissas críticas (VPL = 0)")
tab_rupt = cap_tpl.getnext()
fonte_tpl = tab_rupt.getnext()
nota_tpl = find_par("Nota: valores por pessoa do ano 5, arredondados")
tpl_tab5 = find_caption("Tabela 5 – Investimento inicial por cenário (R$)").getnext()

par_f = clone_par(p674, "Como a perpetuidade pesa no resultado, a Tabela 14 separa o VPL em três horizontes. No primeiro, entram só os fluxos dos cinco anos projetados, sem valor no fim. No segundo, a luderia encerra no fim do ano 5 e recupera a caução, o capital de giro e a revenda dos ativos pelo valor de revenda (I09), R$ 121,25 mil no provável. No terceiro, a operação continua, com o valor residual da equação 6. Na perpetuidade, os bens físicos se repõem pelo reinvestimento anual da Tabela 9 (R$ 21,72 mil no provável), descontado do LAJIDA, e não há revenda, porque os ativos seguem em uso; o acervo se repõe pela premissa C13, nos custos fixos. No provável, o valor presente da perpetuidade, de R$ 663,12 mil, responde por 81% do VPL de R$ 817,56 mil.")
cap_f = clone_par(cap_tpl, "Tabela 14 – VPL por horizonte e cenário (R$ mil)", "_Lista_Tabela_14h")
tab_f = make_table(tpl_tab5, ["Horizonte", "Pessimista", "Provável", "Otimista"], [
    ["Cinco anos, sem valor no fim", "-1.497,87", "154,44", "3.286,46"],
    ["Encerramento no ano 5, com caução, capital de giro e revenda dos ativos", "-1.423,28", "219,53", "3.342,83"],
    ["Perpetuidade (valor residual da equação 6)", "-1.441,91", "817,56", "7.968,56"],
    ["Valor presente do valor residual", "0,00", "663,12", "4.682,09"],
    ["Parcela do VPL que vem da perpetuidade (%)", "n.a.", "81,11", "58,76"],
], [4271, 1600, 1600, 1600])
fonte_f = clone_par(fonte_tpl, "Fonte: elaborado pelo autor, com base no modelo financeiro.")
nota_f = clone_par(nota_tpl, "Nota: sem os gatilhos de contingência. No pessimista, o LAJIDA do ano 5 é negativo, o valor residual é zero e a linha da perpetuidade só devolve a caução e o capital de giro; com os gatilhos G5 e G6, o VPL fica em -R$ 1,08 milhão (seção 10.2). n.a.: não se aplica.")
insert_after(p674, par_f, cap_f, tab_f, fonte_f, nota_f)

# ------------------------------------------------------------------ cap. 9.5: Monte Carlo (k), demanda (c), matriz (e), escada (d)
rep("A parametrização, as decisões simuladas e as demais frequências ficam no Apêndice G.",
    "A parametrização, as decisões simuladas e as demais frequências ficam no Apêndice G. Os gatilhos G5 e G6 do plano de contingência são mensais (Quadro 24), mas o modelo projeta o resultado por ano; na simulação, eles agem com o LAJIDA anual, o que atrasa a resposta e tende a ampliar a perda dos cenários adversos. O payback dos sorteios é calculado sem o valor residual: com a perpetuidade somada ao fluxo do ano 5, todo cenário de VPL positivo se pagaria no ano 5, e a proporção de payback em até cinco anos coincidiria com a de VPL positivo. Sem ela, 67,06% dos cenários se pagam em até cinco anos.")
p687 = rep("A ruptura do fluxo fica logo abaixo da mediana observada, de 5,08; sem a noite de 10/10, a média das outras três observações ficaria abaixo dela.",
    "A ruptura do fluxo fica só 2% abaixo da mediana observada, de 5,08, e acima da média das três visitas de menor movimento, de 4,73, que exclui a noite de 10/10.")
par_c = clone_par(p687, "Para medir a influência da noite mais cheia, o modelo foi recalculado com o fluxo no pico na mediana das quatro visitas e na média das três de menor movimento, com as demais premissas no provável. Não se trata de excluir a observação de 10/10, de 11,43 pessoas por hora, mas de medir quanto o resultado depende dela. Com a mediana, de 5,08 pessoas por hora, o VPL cai de R$ 817,56 mil para R$ 44,59 mil, a TIR, de 51,72% para 16,13%, e o payback descontado sobe de 3,51 para 4,84 anos; só com os cinco anos projetados, o VPL fica em -R$ 192,95 mil. Com a média das três visitas de menor movimento, de 4,73, o VPL fica em -R$ 163,03 mil, com TIR de 0,62% e sem payback descontado em cinco anos. O resultado positivo do provável depende, portanto, de a noite mais cheia representar parte do movimento real da luderia.")
par_e = clone_par(p687, "Cada ruptura da Tabela 15 supõe as demais premissas no provável. A Tabela 16 cruza o fluxo no pico e o ticket médio, as duas premissas críticas, e mostra o VPL quando as duas variam ao mesmo tempo.")
cap_e = clone_par(cap_tpl, "Tabela 16 – VPL por fluxo no pico e ticket médio (R$ mil)", "_Lista_Tabela_16m")
lin = [('4,03 (pessimista)', ['-715,31', '-618,69', '-522,13', '-426,06', '-363,99', '-149,87']),
       ('4,50', ['-623,32', '-515,37', '-408,28', '-299,46', '-60,12', '179,03']),
       ('4,73 (três menores)', ['-578,30', '-465,16', '-352,57', '-163,03', '88,58', '339,29']),
       ('5,00 (ruptura)', ['-525,45', '-406,21', '-268,73', '-2,87', '263,14', '524,20']),
       ('5,08 (mediana)', ['-509,79', '-388,75', '-225,55', '44,59', '314,87', '578,99']),
       ('5,50', ['-428,07', '-290,78', '1,20', '293,73', '580,96', '866,63']),
       ('6,00', ['-366,20', '-47,47', '271,14', '585,43', '897,27', '1.209,07']),
       ('6,40 (provável)', ['-192,89', '147,17', '485,25', '817,56', '1.150,33', '1.482,52']),
       ('7,00', ['67,08', '439,14', '802,04', '1.165,75', '1.529,38', '1.892,56'])]
tab_e = make_table(tpl_tab5, ["Fluxo no pico (pessoas por hora)", "56,47 (-30%)", "64,54 (-20%)", "72,60 (-10%)", "80,67 (0%)", "88,74 (+10%)", "96,80 (+20%)"],
                   [[a] + b for a, b in lin], [2063, 1168, 1168, 1168, 1168, 1168, 1168])
fonte_e = clone_par(fonte_tpl, "Fonte: elaborado pelo autor, com base no modelo financeiro.")
nota_e = clone_par(nota_tpl, "Nota: colunas com o ticket médio em R$ por pessoa e a variação sobre o provável, de R$ 80,67; demais premissas no provável. O valor residual só entra quando o LAJIDA do ano 5 supera o reinvestimento, o que explica os saltos nas linhas de fluxo baixo; os valores com encerramento no ano 5 estão na planilha P9_analises_parecer_v52.xlsx.")
par_e2 = clone_par(p687, "A matriz mostra o que as rupturas isoladas escondem. Com o fluxo na mediana das visitas, uma queda de 10% no ticket médio leva o VPL a -R$ 225,50 mil; com o ticket médio 10% abaixo do provável, o VPL só fica positivo a partir de cerca de 5,50 pessoas por hora. Em sentido inverso, um ticket 10% acima do provável mantém o VPL positivo até a média das três visitas de menor movimento.")
insert_after(p687, par_c, par_e, cap_e, tab_e, fonte_e, nota_e, par_e2)

esc = find_caption("Tabela 17 – Escada da demanda até a capacidade do salão").getnext()
replace_in(find_par("30,66", list(esc.iter(W + "p"))), "30,66", "30,11")
fonte_esc = esc.getnext()
insert_after(fonte_esc, clone_par(nota_tpl, "Nota: pessoas por dia aberto = fluxo no pico × horas de pico equivalentes por dia aberto, de 6,02 em média; o equilíbrio econômico corresponde à ruptura de 5,00 pessoas por hora (5,00 × 6,02 = 30,11)."))
rep("Segundo, o provável fica 26% acima do equilíbrio econômico: o negócio tolera perder 20% dos clientes do provável antes de o VPL zerar.",
    "Segundo, o provável fica 28% acima do equilíbrio econômico: o negócio tolera perder 22% dos clientes do provável antes de o VPL zerar, o mesmo recuo da ruptura do fluxo na Tabela 15.")
rep("A capacidade comporta a demanda, mesmo no pico do cenário otimista, que ocupa 5,77 das 8 mesas (seção 7.2).",
    "A capacidade comporta a demanda, mesmo no pico do cenário otimista, que ocupa 5,77 das 8 mesas, desde que a mesa seja reaproveitada quando o grupo sai; sem reaproveitamento, o otimista supera a capacidade do salão no pico (seção 7.2).")

# ------------------------------------------------------------------ cap. 10
rep("Mesmo sem o valor residual, o VPL segue positivo (R$ 201 mil), com TIR de 29,37% (Tabela 13).",
    "Mesmo sem o valor residual, o VPL segue positivo (R$ 201 mil), com TIR de 29,37% (Tabela 13), e fica em R$ 154 mil só com os cinco anos projetados e em R$ 220 mil com o encerramento e a recuperação dos recursos (Tabela 14).")
q20 = find_par("Investir só depois de visitar os imóveis e validar a curva de pico em Salvador com testes mais robustos")
replace_in(q20, "Investir só depois de visitar os imóveis e validar a curva de pico em Salvador com testes mais robustos",
           "Investir só depois de visitar os imóveis e validar a curva de pico em Salvador, o ticket médio local e a capacidade de captar clientes")
q20e = find_par("Aluguel abaixo da ruptura de R$ 124,73 por m² e proporção do pico da São Jogue")
replace_in(q20e, "Aluguel abaixo da ruptura de R$ 124,73 por m² e proporção do pico da São Jogue",
           "Aluguel abaixo da ruptura de R$ 124,73 por m², proporção do pico da São Jogue, três declarações de gasto na São Jogue e ruptura do fluxo 2% abaixo da mediana das visitas")
q18 = find_par("1. Validações: visita aos imóveis e curva de pico de Salvador")
replace_in(q18, "1. Validações: visita aos imóveis e curva de pico de Salvador", "1. Validações: imóveis, curva de pico, ticket local e captação")
rep("O investimento depende de duas validações.", "O investimento depende de quatro validações.")
rep("(horas de pico equivalentes por dia comum, R03, e por dia de pico, R02). O plano só segue se as duas confirmarem as premissas na altura do provável.",
    "(horas de pico equivalentes por dia comum, R03, e por dia de pico, R02); antes, a leitura das curvas dos concorrentes usada no modelo passa por auditoria manual, com a comparação com o gráfico do Google Maps numa amostra de casas. Em terceiro lugar, o ticket médio local: a São Jogue tem só três avaliações com gasto declarado (R$ 83,33 em média), e o consumo por pessoa em Salvador precisa ser confirmado, por exemplo pelos preços do cardápio e pelas comandas de eventos-teste. Por fim, a capacidade de captar clientes: o provável supõe 834 pessoas por mês ao fim da rampa, e a pré-venda do passaporte mensal e a lista de interessados antes da abertura indicam se o negócio alcança ao menos o equilíbrio econômico, de 30,11 pessoas por dia aberto (Tabela 17). Na visita aos imóveis, a proximidade de estação sobre trilhos ou de shopping de grande porte entra como critério complementar (seção 5.4.2). O plano só segue se as quatro validações confirmarem as premissas na altura do provável.")

# ------------------------------------------------------------------ cap. 11
rep("A projeção financeira da luderia se mostrou viável nas premissas prováveis do plano, com margem moderada na demanda.",
    "O modelo financeiro indica viabilidade nas premissas prováveis do plano, mas com margem estreita na demanda, e essa viabilidade é do modelo: as premissas que a sustentam ainda dependem de confirmação empírica.")
rep("e o investimento é remunerado mesmo sem o valor residual (VPL de R$ 201 mil e TIR de 29,37%).",
    "e o investimento é remunerado mesmo sem a perpetuidade, que responde por 81% do VPL provável: o VPL é de R$ 154 mil só com os cinco anos projetados e de R$ 220 mil com o encerramento no ano 5 e a recuperação da caução, do capital de giro e da revenda dos ativos (Tabela 14).")
rep("A ruptura do fluxo fica logo abaixo da mediana das quatro visitas, de 5,08 pessoas por hora.",
    "A ruptura do fluxo fica só 2% abaixo da mediana das quatro visitas, de 5,08 pessoas por hora: com a mediana no lugar da média, o VPL cai para R$ 44,59 mil e, com a média das três visitas de menor movimento, de 4,73, fica em -R$ 163,03 mil. A margem na demanda é, portanto, estreita, e a viabilidade depende de a noite mais cheia das visitas (11,43 pessoas por hora) não ser excepcional.")
rep("por isso, as duas passaram a ser acompanhadas como gatilhos de gestão.",
    "por isso, as duas passaram a ser acompanhadas como gatilhos de gestão. A matriz das duas premissas (Tabela 16) mostra que quedas pequenas e simultâneas bastam para zerar o VPL.")
rep("Antes de investir, as duas validações da seção 10.4 – a visita aos imóveis anunciados nos dez bairros de maior renda e a razão entre os dias comuns e os dias de pico nos horários de pico do Google Maps da São Jogue – reduzem a incerteza das premissas.",
    "Antes de investir, as quatro validações da seção 10.4 – a visita aos imóveis anunciados nos dez bairros de maior renda, a razão entre os dias comuns e os dias de pico nos horários de pico do Google Maps da São Jogue, o ticket médio local e a capacidade de captar clientes – reduzem a incerteza das premissas e separam a viabilidade demonstrada pelo modelo da confirmação empírica das premissas que a sustentam.")

# ------------------------------------------------------------------ apêndice G (k)
rep("A semente é fixa, e o resultado se repete a cada execução.",
    "A semente é fixa, e o resultado se repete a cada execução. Os gatilhos do Quadro 24 são mensais, e a simulação os aplica por ano, porque o modelo projeta o resultado anual: o G5 dispara com o LAJIDA anual negativo, no lugar de três meses seguidos, e o G6 com o LAJIDA negativo no ano seguinte, no lugar do acumulado de seis meses depois do mês 12. A aplicação anual atrasa a resposta e tende a ampliar a perda dos cenários adversos; as frequências dos gatilhos na Tabela G1 valem como ordem de grandeza. O payback é calculado sem o valor residual, para que o retorno no horizonte não se confunda com a perpetuidade.")
g1 = find_caption("Tabela G1 – Resultados da simulação de Monte Carlo").getnext()
for tr in g1.findall(W + "tr"):
    tcs = tr.findall(W + "tc")
    rot = "".join(t.text or "" for t in tcs[0].iter(W + "t"))
    if rot == "Cenários com payback em até 5 anos (%)":
        set_cell(tcs[0], "Cenários com payback descontado em até 5 anos, sem o valor residual (%)")
        set_cell(tcs[1], "67,06")
        log.append("ok: G1 payback")
    if rot == "Payback descontado mediano dos cenários que se pagam (anos)":
        set_cell(tcs[1], "2,61")
        log.append("ok: G1 payback mediano")

# ------------------------------------------------------------------ lista de tabelas: entradas novas (página atualizada pelo F9)
ent13 = find_par("Tabela 13 – Indicadores de viabilidade, provável e Monte Carlo", [p for p in top_pars() if p.find(".//" + W + "hyperlink") is not None])
ent15 = find_par("Tabela 15 – Ponto de ruptura das premissas críticas (VPL = 0)", [p for p in top_pars() if p.find(".//" + W + "hyperlink") is not None])


def entrada(ref, rotulo, titulo, marca):
    e = copy.deepcopy(ref)
    h = e.find(W + "hyperlink")
    h.set(W + "anchor", marca)
    ts = list(e.iter(W + "t"))
    ts[0].text = f"{rotulo} –"
    ts[1].text = f" {titulo}"
    ts[1].set(XML_SPACE, "preserve")
    ts[-1].text = "0"
    for it in e.iter(W + "instrText"):
        it.text = f" PAGEREF {marca} \\h "
    ref.addnext(e)


entrada(ent13, "Tabela 14", "VPL por horizonte e cenário (R$ mil)", "_Lista_Tabela_14h")
entrada(ent15, "Tabela 16", "VPL por fluxo no pico e ticket médio (R$ mil)", "_Lista_Tabela_16m")

W14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"
import random
vistos = set()
rnd = random.Random(53)
for el in body.iter():
    for at in (W14 + "paraId", W14 + "textId"):
        v = el.get(at)
        if v is None:
            continue
        if at == W14 + "paraId":
            if v in vistos:
                v = f"{rnd.randrange(0x10000000, 0x7FFFFFFF):08X}"
                el.set(at, v)
            vistos.add(v)
d.save(DST)
print("\n".join(log))
print("gravado:", DST)
