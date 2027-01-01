"""Leva ao TCC_luderia_v53_alteracoes-parecer.docx os números do modelo financeiro depois da
unificação das semanas por mês na M02 (52 ÷ 12) e das fórmulas de I06, refeições, pessoal e
utilidades (15/12/2026). Troca também os gráficos do tornado (image16) e do Monte Carlo (image18).

Uso: python3 editar_v53_semanas_m02.py <entrada.docx> <saída.docx> <tornado.png> <monte_carlo.png>
Cada edição: (âncora única do parágrafo ou da linha de tabela, [opcional: nº de unidades], [(antigo, novo, ocorrências)]).
"""

E = [
 ("No cenário provável, o investimento é de R$ 391 mil, o valor presente líquido de R$ 818 mil", [("51,72%", "51,75%", 1), ("78,91%", "79,01%", 1)]),
 ("Net present value is positive in", [("51.72%", "51.75%", 1), ("78.91%", "79.01%", 1)]),
 # Tabela 1 e Tabelas 12 e 13 (mesmas linhas)
 ("390,60 | 376,51", 2, [("390,60", "390,59", 1), ("376,51", "376,46", 1), ("398,74", "398,71", 1), ("422,96", "422,90", 1)]),
 ("47,59 | 68,56", 2, [("47,59", "47,63", 1), ("68,56", "68,60", 1), ("95,96", "95,88", 1)]),
 ("41,67 | 44,85", 2, [("44,65", "44,63", 1), ("41,67", "41,66", 1), ("44,85", "44,84", 1)]),
 ("LAJIDA do ano 5 | 185,41", [("185,41", "185,51", 1), ("31,81", "31,95", 1), ("184,62", "184,76", 1), ("383,15", "382,62", 1)]),
 ("VPL a 13,25% real (R$ mil)", 2, [("817,56", "818,36", 1), ("-339,48", "-338,35", 1), ("681,97", "682,74", 1), ("2.035,09", "2.033,75", 1)]),
 ("VPL sem valor residual (R$ mil)", 2, [("200,80", "201,17", 1), ("-325,66", "-324,34", 1), ("190,20", "190,37", 1), ("842,35", "841,54", 1)]),
 ("TIR real (%) |", 2, [("51,72", "51,75", 1), ("-20,54", "-20,44", 1), ("47,63", "47,66", 1), ("93,36", "93,31", 1)]),
 ("TIR real sem valor residual (%)", [("29,37", "29,40", 1), ("-17,50", "-17,37", 1)]),
 ("Payback simples (anos)", [("2,74", "2,73", 1)]),
 ("Probabilidade de VPL positivo (%)", [("78,91", "79,01", 1)]),
 ("Ganho total do sócio (R$ mil)", [("1.102,84", "1.103,65", 1), ("-54,19", "-53,07", 1), ("967,25", "968,02", 1), ("2.320,38", "2.319,03", 1)]),
 # cap. 3/4 conclusão parcial
 ("O modelo indica viabilidade financeira nas premissas prováveis", [("R$ 154 mil", "R$ 155 mil", 1), ("51,72%", "51,75%", 1), ("124,73", "124,78", 1), ("R$ 44,59 mil", "R$ 45,39 mil", 1), ("-R$ 163,03 mil", "-R$ 162,22 mil", 1), ("-R$ 225,55 mil", "-R$ 224,74 mil", 1), ("78,91%", "79,01%", 1), ("-R$ 339 mil", "-R$ 338 mil", 1), ("R$ 2,04 milhões", "R$ 2,03 milhões", 1)]),
 ("Aluguel | Até R$ 124,73", [("124,73", "124,78", 1)]),
 # cap. 7
 ("são 65 refeições por mês", [("R$ 782,40", "R$ 780,00", 1)]),
 ("Com as refeições, o custo total com os empregados chega a", [("8.966,57", "8.959,70", 1), ("13,15%", "13,14%", 1), ("17,77%", "17,76%", 1)]),
 ("Atendente | 2 |", [("5.410,46", "5.407,49", 1)]),
 ("Cozinheiro-chefe | 1 |", [("2.773,71", "2.772,21", 1)]),
 ("Total da folha dos empregados", [("8.184,17", "8.179,70", 1)]),
 # cap. 8, Tabela 4
 ("o Simples custa 37% menos que o Lucro Presumido", [("R$ 115,47 mil", "R$ 115,46 mil", 1)]),
 ("Contribuição patronal sobre a folha (27,80%)", [("21.167,62", "21.162,48", 1)]),
 ("Total | 72.901,53", [("115.467,69", "115.462,55", 1)]),
 ("A Tabela 4 parte da receita e da folha do ano maduro", [("5.710,69", "5.709,30", 1)]),
 # cap. 9, premissas de maior impacto (Quadro 14)
 ("11,43 | 4.157,42", [("4.157,42", "4.157,85", 1)]),
 ("R04 | Ticket médio (R$) | 37,50 | 80,67 | 112,74 |", [("2.751,65", "2.752,08", 1)]),
 ("M01 | Taxa mínima de atratividade real", [("189,40", "189,52", 1)]),
 ("C09 | Utilidades (R$ por mês)", [("4.174,94", "4.172,61", 1), ("3.339,95", "3.338,09", 1), ("2.838,96", "2.837,38", 1), ("123,67", "123,60", 1)]),
 ("C06 | Acréscimo sobre o salário de admissão (% do salário) |", [("86,21", "86,17", 1)]),
 # 9.2 investimento (Tabela 5), capital de giro, caixa, balanço (Tabela 6)
 ("Gastos pré-operacionais | 85.976,00", [("85.976,00", "85.973,88", 1), ("61.785,34", "61.786,59", 1), ("41.488,00", "41.485,64", 1)]),
 ("Capital de giro | 72.205,04", [("72.205,04", "72.184,42", 1), ("58.939,34", "58.921,87", 1), ("49.078,34", "49.067,90", 1)]),
 ("Total | 542.006,58", [("542.006,58", "541.983,84", 1), ("390.601,28", "390.585,06", 1), ("296.738,95", "296.726,16", 1)]),
 ("No cenário provável, o caixa acumulado da operação chega ao ponto mais baixo", [("R$ 24,80 mil", "R$ 24,76 mil", 1), ("R$ 62,81 mil", "R$ 62,79 mil", 1), ("R$ 92,87 mil", "R$ 92,84 mil", 1), ("R$ 72,21 mil", "R$ 72,18 mil", 1), ("R$ 20,67 mil", "R$ 20,66 mil", 1), ("R$ 105,43 mil", "R$ 105,39 mil", 1), ("R$ 250,65 mil", "R$ 250,55 mil", 1)]),
 ("Ativo circulante | 58.939,34", [("58.939,34", "58.921,87", 1)]),
 ("Caixa (capital de giro) | 58.939,34", [("58.939,34", "58.921,87", 1)]),
 ("Ativo não circulante | 269.876,60", [("328.815,94", "328.798,47", 1)]),
 ("Caução do aluguel | 27.414,22 | Capital social", [("390.601,28", "390.585,06", 1)]),
 ("Prejuízos acumulados (gastos pré-operacionais)", [("-61.785,34", "-61.786,59", 1)]),
 ("Total do ativo | 328.815,94", [("328.815,94", "328.798,47", 2)]),
 # 9.3 receitas, custos, DRE e fluxo
 ("pagam juntos os custos fixos, de R$ 29,47 mil por mês", [("R$ 29,47 mil", "R$ 29,46 mil", 1)]),
 ("o equilíbrio exige 542 pessoas por mês", [("25,03 por dia aberto", "25,02 por dia aberto", 1), ("R$ 44,65 mil", "R$ 44,63 mil", 1)]),
 ("Custos fixos | (29.469,67)", [("29.469,67", "29.460,93", 1), ("43,21", "43,20", 1)]),
 ("Salários com encargos | (8.184,17)", [("8.184,17", "8.179,70", 1), ("12,00", "11,99", 1)]),
 ("Refeição da equipe | (782,40)", [("782,40", "780,00", 1), ("1,15", "1,14", 1)]),
 ("Pró-labore e despesas gerais | (10.056,45)", [("10.056,45", "10.054,59", 1), ("14,75", "14,74", 1)]),
 ("Resultado operacional (LAJIDA) | 15.450,41", [("15.450,41", "15.459,14", 1), ("22,66", "22,67", 1)]),
 ("encargos, provisões e vale-transporte de 43,31%", [("43,31%", "43,27%", 1)]),
 ("leva o ganho total do sócio a R$ 1.102,84 mil", [("1.102,84", "1.103,65", 1)]),
 ("A partir do ano 2, o LAJIDA é de R$ 185 mil por ano", [("R$ 185 mil por ano", "R$ 186 mil por ano", 1)]),
 ("(-) Custos fixos | 0 | -353.636", [("-353.636", "-353.531", 5)]),
 ("LAJIDA | 0 | 68.631", [("68.631", "68.736", 1), ("185.405", "185.510", 4)]),
 ("(-) Despesas pré-operacionais | -61.785", [("-61.785", "-61.787", 1)]),
 ("Lucro líquido | -61.785 | 25.996", 2, [("-61.785", "-61.787", 1), ("25.996", "26.101", 1), ("142.770", "142.875", 4)]),
 ("(-) Investimento em imobilizado, caução e capital de giro | -328.816", [("-328.816", "-328.798", 1)]),
 ("(+) Valor residual | 0 | 0 | 0 | 0 | 0 | 1.235.323", [("1.235.323", "1.236.114", 1)]),
 ("Fluxo de caixa | -390.601", [("-390.601", "-390.585", 1), ("68.631", "68.736", 1), ("185.405", "185.510", 3), ("1.420.728", "1.421.624", 1)]),
 ("Fluxo descontado a 13,25% | -390.601", [("-390.601", "-390.585", 1), ("60.602", "60.694", 1), ("144.559", "144.641", 1), ("127.646", "127.718", 1), ("112.712", "112.775", 1), ("762.640", "763.121", 1)]),
 ("com LAJIDA de R$ 185.405 e reinvestimento", [("185.405", "185.510", 1), ("1.235.323", "1.236.114", 1)]),
 # 9.4 horizontes, Monte Carlo, ruptura, matriz
 ("Como a perpetuidade pesa no resultado, a Tabela 14", [("R$ 121,25 mil", "R$ 121,23 mil", 1), ("R$ 663,12 mil", "R$ 663,54 mil", 1), ("R$ 817,56 mil", "R$ 818,36 mil", 1)]),
 ("Cinco anos, sem recuperação nem perpetuidade |", [("-1.497,87", "-1.497,43", 1), ("154,44", "154,82", 1), ("3.286,46", "3.286,70", 1)]),
 ("Cinco anos, com encerramento e recuperação dos recursos |", [("-1.423,28", "-1.422,84", 1), ("219,53", "219,90", 1), ("3.342,83", "3.343,06", 1)]),
 ("Cinco anos, com perpetuidade (equação 6) |", [("-1.441,91", "-1.441,48", 1), ("817,56", "818,36", 1), ("7.968,56", "7.969,08", 1)]),
 ("Valor presente da perpetuidade |", [("663,12", "663,54", 1), ("4.682,09", "4.682,38", 1)]),
 ("Na simulação conjunta de 10 mil sorteios", [("78,91%", "79,01%", 1), ("R$ 682 mil", "R$ 683 mil", 1), ("67,06%", "67,07%", 1)]),
 ("R04 | Ticket médio (R$) | 80,67 | 61,05", [("61,05", "61,03", 1)]),
 ("C04 | Aluguel comercial (R$ por m² ao mês) | 68,45 | 124,73", [("124,73", "124,78", 1)]),
 ("C01 | CMV de alimentos e bebidas (% do A&B) | 30,00% | 48,35%", [("48,35%", "48,37%", 1)]),
 ("R03 | Horas de pico equivalentes por dia comum | 4,90 | 2,66", [("2,66", "2,65", 1)]),
 ("Para medir a influência da noite mais cheia", [("R$ 817,56 mil", "R$ 818,36 mil", 1), ("R$ 44,59 mil", "R$ 45,39 mil", 1), ("51,72%", "51,75%", 1), ("16,13%", "16,18%", 1), ("-R$ 192,95 mil", "-R$ 192,57 mil", 1), ("-R$ 163,03 mil", "-R$ 162,22 mil", 1), ("0,62%", "0,70%", 1)]),
 ("4,03 (pessimista) |", [("-618,69", "-618,32", 1), ("-522,13", "-521,75", 1), ("-426,06", "-425,69", 1), ("-363,99", "-363,18", 1), ("-149,87", "-149,06", 1)]),
 ("4,50 | -515,37", [("-515,37", "-515,00", 1), ("-408,28", "-407,91", 1), ("-299,46", "-298,66", 1), ("-60,12", "-59,32", 1), ("179,03", "179,84", 1)]),
 ("4,73 (três menores) |", [("-465,16", "-464,78", 1), ("-352,57", "-352,20", 1), ("-163,03", "-162,22", 1), ("88,58", "89,38", 1), ("339,29", "340,10", 1)]),
 ("5,00 (ruptura) |", [("-405,16", "-405,08", 1), ("-266,12", "-266,05", 1), ("266,27", "266,20", 1), ("527,51", "527,39", 1)]),
 ("5,08 (mediana) |", [("-388,75", "-388,37", 1), ("-225,55", "-224,74", 1), ("44,59", "45,39", 1), ("314,87", "315,67", 1), ("578,99", "579,79", 1)]),
 ("5,50 | -290,78", [("-290,78", "-289,97", 1), ("1,20", "2,01", 1), ("293,73", "294,54", 1), ("580,96", "581,77", 1), ("866,63", "867,44", 1)]),
 ("6,00 | -47,47", [("-47,47", "-46,67", 1), ("271,14", "271,94", 1), ("585,43", "586,24", 1), ("897,27", "898,08", 1), ("1.209,07", "1.209,88", 1)]),
 ("6,40 (provável) |", [("147,17", "147,98", 1), ("485,25", "486,05", 1), ("817,56", "818,36", 1), ("1.150,33", "1.151,14", 1), ("1.482,52", "1.483,33", 1)]),
 ("7,00 | 439,14", [("439,14", "439,95", 1), ("802,04", "802,85", 1), ("1.165,75", "1.166,56", 1), ("1.529,38", "1.530,18", 1), ("1.892,56", "1.893,37", 1)]),
 ("A matriz mostra o que as rupturas isoladas escondem", [("-R$ 225,55 mil", "-R$ 224,74 mil", 1)]),
 # cap. 10
 ("O plano é viável no cenário provável, com VPL de R$ 818 mil", [("51,72%", "51,75%", 1), ("R$ 154 mil", "R$ 155 mil", 1)]),
 ("As rupturas do fluxo e do ticket médio ficam 22% e 24%", [("124,73", "124,78", 1)]),
 ("A chance de cada risco segue critério do autor", [("R$ 817,56 mil", "R$ 818,36 mil", 1)]),
 ("Ticket médio abaixo de R$ 61,05 | Média", [("61,05", "61,03", 1), ("-R$ 611,96", "-R$ 611,58", 1)]),
 ("Fluxo no pico abaixo de 5,00 pessoas por hora | Média", [("-426,06", "-425,69", 1)]),
 ("CMV acima de 30% do A&B | Média", [("594,82", "595,63", 1)]),
 ("Fluxo dos dias comuns abaixo da curva média dos concorrentes | Média", [("626,49", "627,30", 1)]),
 ("Reforma e cozinha acima do provável | Média", [("702,28", "703,08", 1)]),
 ("Aluguel acima de R$ 124,73 por m² | Baixa", [("124,73", "124,78", 1), ("479,93", "480,74", 1)]),
 ("Salários acima da admissão do Novo CAGED | Média", [("731,35", "732,20", 1)]),
 ("Perda e desgaste do acervo acima de 10% ao ano | Média", [("798,28", "799,09", 1)]),
 ("O investimento depende de quatro validações", [("124,73", "124,78", 1), ("R$ 61,05", "R$ 61,03", 1)]),
 ("Ticket médio abaixo de R$ 61,05 (ruptura", [("61,05", "61,03", 1)]),
 ("Receita abaixo do equilíbrio operacional (R$ 44,65", [("R$ 44,65 mil", "R$ 44,63 mil", 1)]),
 # cap. 11
 ("Este trabalho teve como objetivo geral avaliar", [("51,72%", "51,75%", 1), ("154", "155", 1)]),
 ("Há, entretanto, duas premissas críticas", [("R$ 61,05", "R$ 61,03", 1), ("R$ 44,59 mil", "R$ 45,39 mil", 1), ("-R$ 163,03 mil", "-R$ 162,22 mil", 1), ("78,91%", "79,01%", 1), ("-R$ 339 mil", "-R$ 338 mil", 1), ("R$ 2,04 milhões", "R$ 2,03 milhões", 1)]),
 ("A capacidade comporta a demanda, mesmo no pico", [("12,00% da receita", "11,99% da receita", 1), ("13,15% com as refeições", "13,14% com as refeições", 1)]),
 # Apêndice E (registro de premissas)
 ("C07 | Encargos, provisões e vale-transporte (% da remuneração) |", [("49,16", "49,12", 1), ("43,31", "43,27", 1)]),
 ("C09 | Utilidades (energia, água e esgoto, gás, internet) (R$ por mês) |", [("4.174,94", "4.172,61", 1), ("3.339,95", "3.338,09", 1), ("2.838,96", "2.837,38", 1)]),
 ("I06 | Gastos pré-operacionais (R$) |", [("85.976,00", "85.973,88", 1), ("61.785,34", "61.786,59", 1), ("41.488,00", "41.485,64", 1)]),
 ("Nota: utilidades (C09) com 1.485 kWh", [("1.485 kWh", "1.483 kWh", 1)]),
 # Apêndice: memória de cálculo
 ("Pessoas no equilíbrio (equação 5)", [("29.469,67", "29.460,93", 1)]),
 ("Valor residual (equação 6) |", [("185.405", "185.510", 1), ("1.235.323", "1.236.114", 1)]),
 ("Valor presente líquido (VPL) | soma dos fluxos", [("817,56", "818,36", 1)]),
 ("Taxa interna de retorno (TIR) | taxa que zera o VPL", [("51,72%", "51,75%", 1)]),
 ("Ganho total do sócio | VPL + pró-labore", [("817,56 + 285,28 = R$ 1.102,84", "818,36 + 285,28 = R$ 1.103,65", 1)]),
 # Apêndice G
 ("Probabilidade de VPL > 0 (%)", [("78,91", "79,01", 1)]),
 ("VPL médio (R$ mil)", [("801,11", "800,75", 1)]),
 ("VPL, percentil 5 (R$ mil)", [("-409,77", "-408,48", 1)]),
 ("VPL, percentil 10 (R$ mil)", [("-339,48", "-338,35", 1)]),
 ("VPL, percentil 25 (R$ mil)", [("107,65", "108,75", 1)]),
 ("VPL, mediana (R$ mil)", [("681,97", "682,74", 1)]),
 ("VPL, percentil 75 (R$ mil)", [("1.365,09", "1.365,25", 1)]),
 ("VPL, percentil 90 (R$ mil)", [("2.035,09", "2.033,75", 1)]),
 ("VPL, percentil 95 (R$ mil)", [("2.467,01", "2.456,98", 1)]),
 ("Cenários com a etapa de equipe (%)", [("0,56", "0,55", 1)]),
 ("Cenários com o gatilho G5 (%)", [("5,36", "5,30", 1)]),
 ("Cenários encerrados pelo gatilho G6 (%)", [("2,08", "2,04", 1)]),
 ("Cenários com payback descontado em até 5 anos, sem o valor residual (%)", [("67,06", "67,07", 1)]),
 # Apêndice H
 ("Adicional noturno (35%) | 62,92", [("62,92", "62,70", 1), ("64,68", "64,46", 1)]),
 ("Hora noturna reduzida (hora extra de 50%) | 52,01", [("52,01", "51,83", 1), ("53,46", "53,28", 1)]),
 ("Repouso semanal sobre os adicionais | 25,43", [("25,43", "25,37", 1), ("26,14", "26,08", 1)]),
 ("Remuneração | 1.885,98", [("1.885,98", "1.885,52", 1), ("1.938,73", "1.938,26", 1)]),
 ("FGTS (8%) | 150,88", [("150,88", "150,84", 1), ("155,10", "155,06", 1)]),
 ("13º salário (1/12) | 157,17", [("157,17", "157,13", 1), ("161,56", "161,52", 1)]),
 ("Férias com 1/3 (1/12 × 4/3) | 209,55", [("209,55", "209,50", 1), ("215,41", "215,36", 1)]),
 ("FGTS sobre 13º e férias | 29,34", [("29,34", "29,33", 1), ("30,16", "30,15", 1)]),
 ("Multa de 40% do FGTS (provisão) | 73,32", [("73,32", "73,30", 1), ("75,37", "75,35", 1)]),
 ("Vale-transporte (parte do empregador) | 157,32", [("157,32", "156,44", 1), ("154,54", "153,67", 1)]),
 ("Custo mensal | 2.705,23", [("2.705,23", "2.703,74", 1), ("2.773,71", "2.772,21", 1)]),
 ("Custo mensal total do cargo (R$)", [("5.410,46", "5.407,49", 1), ("2.773,71", "2.772,21", 1)]),
 ("Folha mensal total dos empregados (R$)", [("8.184,17", "8.179,70", 1)]),
]

import re, sys, zipfile, shutil
from lxml import etree
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
src, dst = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src)
root = etree.fromstring(z.read('word/document.xml'))
body = root.find(W + 'body')
unidades = []  # (texto, [w:t])
for tr in root.iter(W + 'tr'):
    cels = []
    ts = []
    for tc in tr.findall(W + 'tc'):
        cts = list(tc.iter(W + 't'))
        cels.append(''.join(t.text or '' for t in cts)); ts += cts
    unidades.append((' | '.join(cels), ts))
for p in root.iter(W + 'p'):
    if any(a.tag == W + 'tc' for a in p.iterancestors()):
        continue
    ts = list(p.iter(W + 't'))
    unidades.append((''.join(t.text or '' for t in ts), ts))
erros, feitos = [], 0
for item in E:
    anc, n_un, subs = (item[0], 1, item[1]) if len(item) == 2 else item
    alvo = [u for u in unidades if anc in u[0]]
    if len(alvo) != n_un:
        erros.append(f'âncora {anc!r}: {len(alvo)} unidades (esperado {n_un})'); continue
    for texto, ts in alvo:
        for old, new, n in subs:
            pat = re.compile(r'(?<![\d.,])' + re.escape(old) + r'(?!\d|,\d)')
            achados = len(pat.findall(texto))
            if achados != n:
                erros.append(f'{anc!r}: {old!r} {achados}x no texto (esperado {n})'); continue
            k = 0
            for t in ts:
                if t.text and pat.search(t.text):
                    k += len(pat.findall(t.text)); t.text = pat.sub(new, t.text)
            if k != n:
                erros.append(f'{anc!r}: {old!r} só {k}x dentro de um run (esperado {n}); partido entre runs')
            feitos += k
print('substituições:', feitos)
print('\n'.join(erros) or 'sem erros')
if erros and '--forcar' not in sys.argv:
    sys.exit(1)
novo = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
imgs = {'word/media/image16.png': sys.argv[3], 'word/media/image18.png': sys.argv[4]}
with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as out:
    for it in z.infolist():
        if it.filename == 'word/document.xml':
            out.writestr(it, novo)
        elif it.filename in imgs:
            out.writestr(it, open(imgs[it.filename], 'rb').read())
        else:
            out.writestr(it, z.read(it.filename))
