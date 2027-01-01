"""Aplica no v54 os pedidos do autor de 01/01/2027.

1. Análise de conteúdo nas 1.958 avaliações da coleta de 16/11/2026 (antes, 1.628 de outubro), com o Gráfico 4 e o Apêndice F.
2. 3.4: Quadro 5 com a medida usada em cada dado (média ou mediana) e as outras informadas; os quadros seguintes andam um número.
3. Citações com autor e ano nas normas e fontes citadas só pelo nome, "nº" nos atos normativos, cópia arquivada da Asakura,
   data de acesso onde faltava e referências da NR-1, da NR-7 e do RICMS-BA.

Uso: editar_v54_avaliacoes_1958.py [docx]   (sem argumento, altera o v54 e os espelhos)
Depois: editar_v54_correcoes_banca.py paginas <pdf>
"""
import csv
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from editar_v54_correcoes_banca import CAP, DOCX, grava, troca
from editar_v54_validacoes_auditorias import CEL, LIN, celula, limpo, moldes, par_de, paragrafo, run, tinge

RAIZ = Path(__file__).resolve().parents[3]
GRAF4 = RAIZ / "textos-tcc" / "graficos" / "6-1_temas_avaliacoes.png"
FREQ = RAIZ / "dados-agregados" / "B2_avaliacoes" / "analise_conteudo" / "B2_temas_frequencia.csv"
NOVO = 5
HOJE = "1 jan. 2027"
NR = "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/"
NR1 = NR + "normas-regulamentadora/normas-regulamentadoras-vigentes/nr-01-atualizada-2025-i-3.pdf"
ASAKURA = "http://web.archive.org/web/20240512131813/http://cic.fio.edu.br/anaisCIC/anais2018/pdf/05_01.pdf"

# 1. números do B2: (antes, depois, vezes no .docx)
B2 = [
    ("1.628 avaliações", "1.958 avaliações", None),
    ("1,628 text reviews", "1,958 text reviews", 1),
    ("coletadas em outubro de 2026, com o identificador",
     "coletadas em 16 de novembro de 2026 em 62 das 63 casas – uma não teve avaliação com texto nesse período –, com o identificador", 1),
    ("coletadas de 9 a 30 de outubro de 2026", "coletadas em 16 de novembro de 2026", 2),
    ("em 55,59% delas, e a crítica a ele derruba a nota média para 1,93", "em 55,01% delas, e a crítica a ele derruba a nota média para 2,00", 1),
    ("aparece em 55,59% delas, seguido da comida (34,09%), do ambiente e decoração (26,23%) e da variedade do acervo (20,09%)",
     "aparece em 55,01% delas, seguido da comida (34,53%), do ambiente e decoração (24,72%) e da variedade do acervo (18,90%)", 1),
    ("aparece em 14,31% e, quando criticada, acompanha nota média de 2,62", "aparece em 13,28% e, quando criticada, acompanha nota média de 2,67", 1),
    ("aparecem em 4,55% e 2,76%", "aparecem em 4,95% e 2,76%", 1),
    ("citado em apenas 4,55%", "citado em apenas 4,95%", 1),
    ("aparece em 55,59% das", "aparece em 55,01% das", 1),
    ("seguido por comida (34,09%), ambiente e decoração (26,23%) e variedade do acervo (20,09%)",
     "seguido por comida (34,53%), ambiente e decoração (24,72%) e variedade do acervo (18,90%)", 1),
    ("citada em 14,31%", "citada em 13,28%", 1),
    ("nota média de 4,88, apenas 0,18 acima", "nota média de 4,89, apenas 0,19 acima", 1),
    ("e 0,15 acima da média (4,73)", "e 0,16 acima da média (4,73)", 1),
    ("para 1,93, quase três pontos abaixo da mediana", "para 2,00, ou 2,70 pontos abaixo da mediana", 1),
    ("(4,85 no elogio e 2,62 na crítica)", "(4,86 no elogio e 2,67 na crítica)", 1),
    ("Quatro temas têm mais críticas que elogios: regras da casa (53 contra 17), preço do cardápio (48 contra 27), rapidez do serviço "
     "(42 contra 27) e preço da entrada (25 contra 21). Nas críticas às regras, as palavras mais frequentes tratam de reserva (12 das 53) "
     "e horário (10).",
     "Três temas têm mais críticas que elogios: regras da casa (62 contra 15), preço do cardápio (53 contra 45) e preço da entrada "
     "(36 contra 19). Na rapidez do serviço, as duas quase se igualam (45 críticas e 48 elogios). Das 62 críticas às regras, 18 citam "
     "reserva, fila ou espera.", 1),
    ("com 212 elogios", "com 239 elogios", 1),
    ("com 13 críticas e nota média de 1,46 quando criticado, a segunda mais baixa da grade",
     "com 15 críticas e nota média de 1,73 quando criticado, a mais baixa da grade", 1),
    ("citadas em 17 das 53 críticas às regras da casa, com nota média de 2,59", "citadas em 18 das 62 críticas às regras da casa, com nota média de 2,50", 1),
    ("com 316 elogios e só 13 críticas – cuja nota média é de 3,38", "com 356 elogios e só 16 críticas – cuja nota média é de 3,44", 1),
    ("com 42 críticas e 27 elogios, um dos quatro temas com mais críticas que elogios",
     "com 45 críticas e 48 elogios, quase uma crítica por elogio – no atendimento presencial, são dez elogios por crítica", 1),
    ("Nota média de 2,50 quando criticada", "Nota média de 2,58 quando criticada", 1),
    ("em 3,62% das avaliações", "em 3,32% das avaliações", 1),
    ("Nota média de 1,25 nas 4 críticas", "Nota média de 1,75 nas 4 críticas", 1),
    ("aparece em 34,09% delas, com 503 elogios e 67 críticas", "aparece em 34,53% delas, com 625 elogios e 71 críticas", 1),
    ("45 citam o preço da entrada – 25 de forma negativa e 21 positiva", "54 citam o preço da entrada – 36 de forma negativa e 19 positiva", 1),
    ("74 citam o preço do cardápio, 48 de forma negativa", "97 citam o preço do cardápio, 53 de forma negativa", 1),
    ("abaixo dos 5,65%", "abaixo dos 5,06%", 1),
    ("(55,59%), com nota média de 1,93", "(55,01%), com nota média de 2,00", 1),
    ("de 1.628.", "de 1.958.", 1),
    ("A recodificação cega cobriu 199 avaliações sorteadas com estratificação",
     "As duas primeiras rodadas da recodificação cega cobriram 199 avaliações da coleta de outubro, sorteadas com estratificação", 1),
    ("aparece assim: loja, 115; amigos, 56; família, 40; aniversário, 39; apenas loja, 35; aluguel, 15; casal, 13.",
     "aparece assim: amigos, 81; loja, 68; aniversário, 58; família, 48; apenas loja, 42; casal, 20; aluguel, 18.", 1),
    ("os mesmos para elogio e crítica: a coluna",
     "os mesmos para elogio e crítica. Delas, 1.280 já tinham código da coleta de outubro, e 678 foram codificadas em 16 de novembro. A coluna", 1),
]

# 2. Quadro 5 e texto do 3.4
T_MED = "Medida usada em cada dado do plano"
MEDIDAS = [
    ("Dado (bloco)", "Medida usada", "Outras medidas informadas", "Motivo da escolha"),
    ("Fluxo no pico (B3)", "Média das quatro visitas: 6,40 pessoas por hora",
     "Mediana, 5,08; média das três menos cheias, 4,73; ponderada pelas horas, 6,77", "O mês soma as noites, inclusive as cheias"),
    ("Tamanho do grupo e permanência (B3)", "Média das visitas: 3,60 pessoas e 109 minutos", "Menor e maior visita: 83 e 137 minutos",
     "As mesas ocupadas no pico são um total"),
    ("Curva dos horários de pico (B1)", "Média das 56 curvas: 7,69 e 4,90 horas de pico por dia",
     "Mediana das curvas, no cenário pessimista: 7,50 e 4,37", "O dia soma as horas"),
    ("Taxa livre de risco (B4)", "Média de dez anos: 5,55% ao ano", "Médias anuais: de 3,89% (2019) a 7,62% (2026)",
     "O negócio dura mais que um pico de juros"),
    ("Nota por tema (B2)", "Média das avaliações que citam o tema", "–", "Na escala de 1 a 5, a mediana esconde diferenças entre os temas"),
    ("Nota de referência dos concorrentes (B1)", "Mediana: 4,70", "Média: 4,73", "A referência é a casa típica"),
    ("Ticket médio (B1 e B2)", "Mediana dos 21 concorrentes: R$ 80,67", "Média simples, R$ 80,42; ponderada pelas declarações, R$ 88,63",
     "A luderia é uma só casa, comparada com a casa típica"),
    ("Taxa de entrada (B1)", "Medianas do menor e do maior valor nas 21 casas com preço por dia: R$ 15,00 e R$ 25,00",
     "Mediana das 32 casas que cobram: R$ 20,00", "A referência é a casa típica"),
    ("Cesta de consumo (B1)", "Mediana: R$ 54,80", "1º e 3º quartis: R$ 47,50 e R$ 67,92", "Poucos itens caros não deslocam o valor"),
    ("Acervo e seguidores (B1)", "Medianas: 312 títulos e 14.153 seguidores", "Menor e maior acervo: 59 e 1.833 títulos",
     "Poucas casas muito grandes puxariam a média"),
    ("Aluguel por m² (B5)", "Mediana dos 26 anúncios: R$ 68,45", "1º e 3º quartis, nos cenários: R$ 48,30 e R$ 91,69",
     "Imóveis atípicos não deslocam o valor"),
    ("Mobiliário, cozinha e informática (B5)", "Mediana das ofertas de cada item", "1º e 3º quartis, nos cenários",
     "Ofertas atípicas não deslocam o valor"),
    ("Preço dos jogos (B1)", "Mediana entre as lojas", "Preço médio por título, R$ 200,72, nos jogos sem preço", "Ofertas atípicas não deslocam o valor"),
    ("Salário de admissão (B4)", "Mediana", "3º quartil, no cenário pessimista e no pró-labore", "A contratação segue o salário típico do cargo"),
    ("VPL (modelo financeiro)", "Valor com as premissas prováveis: R$ 818 mil", "Mediana da simulação: R$ 683 mil",
     "A mediana resume os sorteios, e não o cenário provável"),
]
P34 = [
    "A escolha entre a média e a mediana segue a pergunta que cada dado responde. A média entra quando o plano soma um período – a receita "
    "de um mês, as mesas ocupadas no pico –, porque o total corresponde ao número de ocorrências multiplicado pela média, nunca pela "
    "mediana. Por isso, as noites de movimento excepcional não são tratadas como desvios a eliminar, pois também ocorrerão na operação e "
    "compõem a receita anual. A mediana, por sua vez, é empregada quando a pergunta é o valor típico de uma unidade – o preço de um "
    "concorrente, o aluguel de um imóvel –, em que poucos valores extremos deslocam a média para longe do que o plano efetivamente "
    "contrataria. Assim, a média projeta o desempenho da própria casa, e a mediana a situa no mercado. O Quadro [[5|_Lista_Quadro_5]] traz "
    "a medida usada em cada dado e as outras medidas informadas ao longo do texto.",
    "No fluxo, a unidade que se repete na operação é a noite, e não a hora observada. A média simples das visitas dá a cada noite o mesmo "
    "peso, enquanto a ponderada pelas horas daria quase um terço do peso à visita mais longa, que foi também a de maior movimento. Com "
    "quatro visitas, a mediana corresponde à média das duas visitas centrais e descarta metade das observações, de modo que perde a "
    "robustez que justificaria preferi-la. Entretanto, nenhuma das medidas corrige um viés comum a todas as visitas, como o das datas em "
    "que a coleta ocorreu (seção [[3.6|_Secao_3_6]]). Por isso, o cenário provável adota a média das visitas, o otimista a maior visita e o "
    "pessimista 63% do provável, equivalente à visita menos cheia (seção [[9.1|_Secao_9_1]]), e a incerteza da amostra aparece no intervalo "
    "de resultados, e não em uma única estimativa.",
    "No ticket médio, a regra tem dois níveis. Dentro de cada casa, vale a média das declarações, porque o gasto da casa representa quanto "
    "ela fatura por cliente, um total em que as declarações altas também entram. Entre as casas, vale a mediana, porque o plano não soma os "
    "21 concorrentes – a luderia será uma única casa –, e a pergunta passa a ser quanto gasta o cliente de uma luderia típica; desse modo, "
    "nenhum restaurante de cardápio completo e nenhuma casa com poucas declarações deslocam a referência.",
]
VELHOS34 = ["Os parâmetros que entram no cálculo da receita", "A mediana, por sua vez, é empregada quando a pergunta",
            "Na contagem direta (B3), a escolha da média decorre"]

# 3. citações: (antes, depois, vezes no .docx); [[texto|trecho da URL]] vira link, como as demais citações do texto
CIT = [
    ("com kappa de Cohen de 0,79 (Apêndice ", "com kappa de 0,79 (Cohen, 1960; Apêndice ", 1),
    ("No kappa de Cohen, cada", "No kappa (Cohen, 1960), cada", 1),
    ("(CNS) nº 510/2016", "(CNS) nº 510/2016 (Brasil, 2016)", 1),
    ("nº 13.709/2018 (LGPD)", "nº 13.709/2018 (LGPD; [[Brasil, 2018b|2018/lei/l13709]])", 1),
    ("Emenda Constitucional n. 132/2023", "Emenda Constitucional nº 132/2023 ([[Brasil, 2023|emc/emc132]])", 1),
    ("Lei Complementar n. 214/2025", "Lei Complementar nº 214/2025 ([[Brasil, 2025a|lcp/lcp214]])", 1),
    ("FIPE, Índice FipeZAP", "Índice FipeZAP; FIPE, 2026", 1),
    ("20 a 39 anos no Censo 2022. A faixa", "20 a 39 anos no Censo 2022 ([[IBGE, 2023|tabela/9514]]). A faixa", 1),
    ("a proporção do Censo 2022 (IBGE). A seção", "a proporção do Censo 2022. A seção", 1),
    ("a proporção do Censo 2022 (IBGE).", "a proporção do Censo 2022 ([[IBGE, 2023|tabela/9514]]).", 1),
    ("da Lei n. 13.146/2015 e da ABNT NBR 9050; entre outros", "da Lei nº 13.146/2015 ([[Brasil, 2015b|2015/lei/l13146]]) e da NBR 9050 "
     "([[ABNT, 2020|NBR9050_20]]); entre outros", 1),
    (">ABNT NBR 9050:2020<", ">NBR 9050 (ABNT, 2020)<", 1),
    (">ABNT NBR 9050<", ">NBR 9050 (ABNT, 2020)<", 1),
    ("RDC n. 216/2004", "RDC nº 216/2004 (Brasil, 2004a)", 1),
    ("RDC Anvisa n. 216/2004", "RDC Anvisa nº 216/2004 (Brasil, 2004a)", 2),
    (">LOUOS de Salvador<", ">LOUOS (Salvador, 2016)<", 4),
    ("Lei estadual n. 12.929/2013", "Lei estadual nº 12.929/2013 (Bahia, 2013)", 2),
    ("Lei municipal n. 5.354/1998<", "Lei municipal nº 5.354/1998 (Salvador, 1998)<", 2),
    ("disposto na CLT (art. 71)", "disposto na CLT ([[Brasil, 1943, art. 71|del5452]])", 1),
    ("Lei n. 11.598/2007", "Lei nº 11.598/2007 (Brasil, 2007)", 1),
    (">RICMS-BA<", ">RICMS-BA (Bahia, 2012)<", 1),
    (">Código de Obras de Salvador<", ">Código de Obras (Salvador, 2017)<", 1),
    ("Lei n. 13.146/2015", "Lei nº 13.146/2015 (Brasil, 2015b)", 1),
    ("Lei n. 8.069/1990, art. 243", "Lei nº 8.069/1990, art. 243", 1),
    (">CLT<", ">CLT (Brasil, 1943)<", -1),
    ("Lei n. 605/1949", "Lei nº 605/1949 (Brasil, 1949)", 1),
    ("Portaria MTP n. 671/2021", "Portaria MTP nº 671/2021 (Brasil, 2021)", 1),
    (">NR-1<", ">NR-1 (Brasil, 2025b)<", 1),
    (">NR-7<", ">NR-7 (Brasil, 2022)<", 1),
    (">NR-24<", ">NR-24 (Brasil, 2019)<", 1),
    ("Lei n. 8.078/1990", "Lei nº 8.078/1990 (Brasil, 1990c)", 1),
    ("Lei n. 12.291/2010", "Lei nº 12.291/2010 (Brasil, 2010)", 1),
    ("Lei n. 10.962/2004", "Lei nº 10.962/2004 (Brasil, 2004b)", 1),
    ("Lei n. 13.419/2017", "Lei nº 13.419/2017 (Brasil, 2017a)", 1),
    ("Lei n. 13.709/2018", "Lei nº 13.709/2018 (Brasil, 2018b)", 1),
    ("Lei n. 9.610/1998, art. 68", "Lei nº 9.610/1998, art. 68 (Brasil, 1998a)", 1),
    (">Lei n. 9.610/1998<", ">Lei nº 9.610/1998 (Brasil, 1998a)<", 1),
    ("LC n. 123/2006", "LC nº 123/2006 (Brasil, 2006)", 2),
    ("Lei n. 9.279/1996", "Lei nº 9.279/1996 (Brasil, 1996)", 1),
    ("CLT e Lei n. 8.036/1990 (FGTS, 13º, férias, aviso prévio e multa de 40%), Lei n. 7.418/1985 (vale-transporte)",
     "CLT (Brasil, 1943) e Lei nº 8.036/1990 (Brasil, 1990a), para FGTS, 13º, férias, aviso prévio e multa de 40%; Lei nº 7.418/1985 "
     "(Brasil, 1985), para o vale-transporte", 1),
    ("AGERSA n. 001/2026", "AGERSA nº 001/2026", 1),
    ("RFB nº 1.700/2017, de 10 anos", "RFB nº 1.700/2017 (Brasil, 2017c), de 10 anos", 1),
    ("Portarias MTE n. 1.590 e n. 1.591", "Portarias MTE nº 1.590 e nº 1.591", 1),
    ("Brasília, DF, 16 jan. 2025.", "Brasília, DF, 16 jan. 2025a.", 1),
]

# 4. revisão do texto e dos apêndices
REV = [
    ("(Brasil, 2023, 2025)", "(Brasil, 2023; Brasil, 2025a)", 1),
    ("(B2), depois da recodificação da seção ", "(B2), com a codificação descrita na seção ", 1),
    ("valor da taxa conhecido, cardápio coletado e gasto declarado", "valor da taxa conhecido e gasto declarado", 1),
    ("33 dos 43 cardápios coletados", "33 dos 43 cardápios com comida", 1),
    ("80,67 − 7,16 − 18,17 − 2,42", "80,67 − 7,15 − 18,17 − 2,42", 1),
    (">25,03<", ">25,02<", 1),
    ("Média da taxa nas 21 casas que cobram conforme o dia", "Medianas do menor e do maior valor da taxa nas 21 casas que cobram conforme o dia", 1),
    ("lazer e  alimentação", "lazer e alimentação", 1),
    ("Equilíbrio operacional  (", "Equilíbrio operacional (", 1),
]


def n_mais(m):
    n = int(m[2])
    return m[1] + str(n + 1 if n >= NOVO else n)


def renumera(x):
    x = re.sub(r'((?:(?:w:name|w:anchor)="|PAGEREF )_Lista_Quadro_)(\d+)(?=["\s])', n_mais, x)
    x = re.sub(r'(\bQuadro )(\d+)\b', n_mais, x)
    # número do quadro sozinho no link
    return re.sub(r'(<w:hyperlink w:anchor="_Lista_Quadro_)(\d+)("[^>]*><w:r>(?:(?!</w:hyperlink>).)*?<w:t(?: [^>]*)?>)(\d+)(?=</w:t>)',
                  lambda m: m[1] + m[2] + m[3] + m[2], x, flags=re.S)


def rica(x, antes, depois, rels, rlink):
    """Troca dentro de um trecho de texto comum, partindo-o para receber links externos."""
    i = x.index(antes)
    assert x.count(antes) == 1, (antes, x.count(antes))
    a, f = x.rindex("<w:r>", 0, i), x.index("</w:r>", i) + 6
    m = re.fullmatch(r"<w:r>(<w:rPr>.*?</w:rPr>)?<w:t(?: [^>]*)?>([^<]*)</w:t></w:r>", x[a:f], re.S)
    assert m, x[a:f][:200]
    t, s = m[2].replace(antes, depois), ""
    for p in re.split(r"(\[\[[^\]]+\]\])", t):
        if p.startswith("[["):
            txt, url = p[2:-2].split("|")
            rid = [r for r, u in re.findall(r'<Relationship Id="([^"]+)"[^>]*Target="([^"]+)"', rels) if url in u]
            assert rid, url
            s += f'<w:hyperlink r:id="{rid[0]}"><w:r>{rlink(m[1])}<w:t xml:space="preserve">{txt}</w:t></w:r></w:hyperlink>'
        elif p:
            s += f'<w:r>{m[1] or ""}<w:t xml:space="preserve">{p}</w:t></w:r>'
    return x[:a] + s + x[f:]


def quadro_medidas(x):
    """Monta o quadro a partir do Quadro 4 (três colunas → quatro)."""
    a = x.index("<w:tbl>", x.index('w:name="_Lista_Quadro_4"'))
    f = x.index("</w:tbl>", a) + 8
    tb = x[a:f]
    ini = max(x.rfind("<w:p>", 0, x.index('w:name="_Lista_Quadro_4"')), 0)
    leg = x[ini:a]
    fonte = x[f:x.index("</w:p>", f) + 6]
    ls = LIN.findall(tb)
    cores = [re.search(r'<w:shd w:fill="(\w+)"', CEL.findall(ls[k])[0])[1] for k in (1, 2)]
    larg = [1750, 2650, 2500, 2171]

    def linha(tr, textos):
        c = CEL.findall(tr)
        novas = []
        for k, (tc, t) in enumerate(zip((c[0], c[1], c[1], c[2]), textos)):
            tc = re.sub(r'<w:tcW w:w="\d+"', f'<w:tcW w:w="{larg[k]}"', celula(tc, t))
            if tr is not ls[0]:
                tc = re.sub(r'<w:jc w:val="\w+"/>', '<w:jc w:val="start"/>', tc)
            novas.append(tc)
        return tr[:tr.index("<w:tc>")] + "".join(novas) + "</w:tr>"

    # linhas-molde com um só trecho por célula
    def simples(tr):
        return all(len(re.findall(r"<w:t[ >]", c)) == 1 for c in CEL.findall(tr))

    meio = next(l for l in ls[1:-1] if simples(l))
    assert simples(ls[-1]) and simples(ls[0])
    corpo = [linha(ls[0], MEDIDAS[0])]
    for k, r in enumerate(MEDIDAS[1:], 1):
        corpo.append(tinge(linha(ls[-1] if k == len(MEDIDAS) - 1 else meio, r), cores[(k - 1) % 2]))
    grade = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in larg) + "</w:tblGrid>"
    leg = re.sub(r'(<w:bookmark(?:Start|End) w:id=")\d+"', r'\g<1>9501"', leg).replace("_Lista_Quadro_4", "_Lista_Quadro_5")
    leg = troca(leg, "Quadro 4 – Validação por bloco", f"Quadro 5 – {T_MED}", 1, "legenda")
    fonte = re.sub(r"Fonte: elaborado pelo autor[^<]*", "Fonte: elaborado pelo autor, com base nos Blocos B1 a B5 e no modelo financeiro.", fonte)
    assert "Fonte:" in fonte
    return leg + tb[:tb.index("<w:tblGrid>")] + grade + "".join(corpo) + "</w:tbl>" + fonte


def grade_f1(x):
    """Quadro F1: frequências e nota média da crítica, lidas do CSV, em ordem de menções."""
    d = {r["tema"]: r for r in csv.DictReader(open(FREQ, encoding="utf-8-sig"), delimiter=";")}
    a = x.index("<w:tbl>", x.index('w:name="_Lista_Quadro_F1"'))
    f = x.index("</w:tbl>", a)
    tb = x[a:f]
    ls = LIN.findall(tb)
    dados, usados = [], set()
    for l in ls[1:]:
        cs = [re.sub("<[^>]+>", "", c) for c in CEL.findall(l)]
        r = d[cs[0].lower()]
        usados.add(cs[0].lower())
        e, c = int(r["comentarios_elogio"]), int(r["comentarios_critica"])
        nota = f'{float(r["nota_media_critica"].replace(",", ".")):.2f}'.replace(".", ",")
        dados.append((int(r["comentarios_com_tema"]), [cs[0], cs[1], str(e), str(c), nota]))
    assert usados == set(d), set(d) ^ usados
    dados.sort(key=lambda t: -t[0])
    novo = tb
    for l, (_, v) in zip(ls[1:], dados):
        nl = l
        for c, t in zip(CEL.findall(l), v):
            nl = nl.replace(c, celula(c, t.replace("&amp;", "&")), 1)
        novo = novo.replace(l, nl, 1)
    return x[:a] + novo + x[f:]


def referencias(x, rels):
    x = troca(x, "http://www.cic.fio.edu.br/anaisCIC/anais2018/pdf/05_01.pdf", ASAKURA, 1, "asakura")
    rels = re.sub(r'Target="http://www\.cic\.fio\.edu\.br/anaisCIC/anais2018/pdf/05_01\.pdf"', f'Target="{ASAKURA}"', rels)
    assert ASAKURA in rels
    for ini in ("ASAKURA, P. N.", "COMISSÃO NACIONAL DE CLASSIFICAÇÃO (CONCLA). ", "FIGUEIREDO, Caio Moretti de;", "KAM INSIGHT. "):
        a, f = par_de(x, ini)
        p = x[a:f]
        k = max(p.rfind(">.</w:t>"), 0)
        assert k, ini
        x = x[:a] + p[:k] + f">. Acesso em: {HOJE}.</w:t>" + p[k + 8:] + x[f:]
    rels = re.sub(r'Target="[^"]*nr-01-atualizada-2022-1\.pdf"', f'Target="{NR1}"', rels)
    nr7 = re.search(r'Target="([^"]*nr-07-atualizada-2022-1\.pdf)"', rels)[1]
    dec = re.search(r'Target="([^"]*decreto-no-13780-de-16-de-marco-de-2012[^"]*)"', rels)[1]
    a, f = par_de(x, "Norma Regulamentadora nº 24: condições")
    molde, novas = x[a:f], {}
    for k, (tit, ano, url) in {1: ("1: disposições gerais e gerenciamento de riscos ocupacionais", "2025b", NR1),
                               7: ("7: programa de controle médico de saúde ocupacional – PCMSO", "2022", nr7)}.items():
        novas[k] = troca_p(molde, {
            "Norma Regulamentadora nº 24: condições sanitárias e de conforto nos locais de trabalho": f"Norma Regulamentadora nº {tit}",
            "MTE, 2019.": f"MTE, {ano}.", "@url": url,
            ". Acesso em: 16 nov. 2026. Alterada pelas Portarias MTE nº 1.590 e nº 1.591, de 11 de setembro de 2026.": f". Acesso em: {HOJE}."}, f"rIdNR{k}")
        rels = liga(rels, f"rIdNR{k}", url)
    ordem = novas[1] + molde + novas[7]  # alfabética por caractere do número: 1, 24, 7
    x = x[:a] + ordem + x[f:]
    a, f = par_de(x, "BAHIA. Lei nº 12.929, de 27")
    ric = troca_p(molde, {
        "BRASIL. Ministério do Trabalho e Emprego. ": "BAHIA. Decreto nº 13.780, de 16 de março de 2012. Regulamento do ICMS do Estado da Bahia (RICMS-BA). ",
        "Norma Regulamentadora nº 24: condições sanitárias e de conforto nos locais de trabalho": "Diário Oficial do Estado da Bahia",
        ". Brasília, DF: MTE, 2019. Disponível em: ": ", Salvador, 2012. Disponível em: ", "@url": dec,
        ". Acesso em: 16 nov. 2026. Alterada pelas Portarias MTE nº 1.590 e nº 1.591, de 11 de setembro de 2026.": f". Acesso em: {HOJE}."}, "rIdRicms")
    rels = liga(rels, "rIdRicms", dec)
    return x[:a] + ric + x[a:], rels


def liga(rels, rid, url):
    return rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                        f'relationships/hyperlink" Target="{escape(url)}" TargetMode="External"/></Relationships>')


def troca_p(p, subst, rid=None):
    for a, d in subst.items():
        if a == "@url":
            p = re.sub(r">https://www\.gov\.br/[^<]*<", f">{d}<", p)
            p = re.sub(r'r:id="\w+"', f'r:id="{rid}"', p)
        else:
            p = troca(p, a, d, 1, "referência")
    return p


def main():
    docx = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    with zipfile.ZipFile(docx) as z:
        x = z.read("word/document.xml").decode()
        rels = z.read("word/_rels/document.xml.rels").decode()
    rid = re.search(r'r:embed="([^"]+)"', x[x.index('w:name="_Lista_Grafico_4"'):])[1]
    assert x.count(f'"{rid}"') == 1
    media = ["word/" + re.search(rf'Id="{rid}"[^>]*Target="([^"]+)"', rels)[1]]
    assert "1.958 avaliações" not in x, "já aplicado"
    x = renumera(x)
    for antes, depois, n in B2:
        x = troca(x, antes, depois, n or x.count(antes), "docx B2")
    x = grade_f1(x)
    # 3.4
    q = quadro_medidas(x)
    a, _ = par_de(x, VELHOS34[0])
    _, f = par_de(x, VELHOS34[2])
    bloco = x[a:f]
    assert bloco.count("</w:p>") == 3
    m = list(moldes(x[slice(*par_de(x, VELHOS34[2]))]))
    for s in ("_Secao_3_6", "_Secao_9_1"):
        assert f'w:name="{s}"' in x, s
    x = x[:a] + paragrafo(*m, P34[0]) + q + paragrafo(*m, P34[1]) + paragrafo(*m, P34[2]) + x[f:]
    # lista de quadros
    i = x.index('<w:hyperlink w:anchor="_Lista_Quadro_4">')
    a, f = x.rindex("<w:p>", 0, i), x.index("</w:p>", i) + 6
    p = x[a:f].replace("_Lista_Quadro_4", "_Lista_Quadro_5").replace("Quadro 4", "Quadro 5")
    p = troca(p, "Validação por bloco", T_MED, 1, "lista")
    x = x[:f] + p + x[f:]
    # citações
    az = re.search(r'<w:hyperlink r:id="[^"]+"[^>]*><w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)<w:t[^>]*>IBGE, 2026a<', x, re.S)[1]
    for antes, depois, n in CIT:
        if "[[" in depois:
            x = rica(x, antes, depois, rels, lambda r: az)
        elif n == -1:  # só a última (a primeira está na lista de siglas)
            i = x.rindex(antes)
            x = x[:i] + depois + x[i + len(antes):]
        else:
            x = troca(x, antes, depois, n, "docx citação")
    for antes, depois, n in REV:
        x = troca(x, antes, depois, n, "docx revisão")
    x, rels = referencias(x, rels)
    partes = {"word/document.xml": x.encode(), "word/_rels/document.xml.rels": rels.encode()}
    print("imagem do Gráfico 4:", media)
    for n in media:
        partes[n] = GRAF4.read_bytes()
    if docx == DOCX:
        for arq in sorted([*CAP.glob("[0-9]*.md"), CAP / "resumo_abstract.md"]):
            t0 = t = arq.read_text()
            t = re.sub(r'(\bQuadro )(\d+)\b', n_mais, t)
            for antes, depois, _ in B2 + CIT + REV:
                antes, depois = antes.strip("<>"), limpo(depois).strip("<>")
                if antes == "CLT" or antes.startswith("NR-"):
                    continue
                t = t.replace(antes, depois)
            if arq.name.startswith("3_"):
                ls = t.split("\n")
                ks = [next(k for k, l in enumerate(ls) if l.startswith(v)) for v in VELHOS34]
                qd = [f"**Quadro 5 – {T_MED}**", "", "| " + " | ".join(MEDIDAS[0]) + " |", "|---|---|---|---|",
                      *["| " + " | ".join(r) + " |" for r in MEDIDAS[1:]], "",
                      "Fonte: elaborado pelo autor, com base nos Blocos B1 a B5 e no modelo financeiro."]
                ls[ks[0]:ks[2] + 1] = [limpo(P34[0]), "", *qd, "", limpo(P34[1]), "", limpo(P34[2])]
                t = "\n".join(ls)
            if t != t0:
                arq.write_text(t)
                print("espelho", arq.name)
    grava(docx, partes)
    print("aplicado em", docx.name)


if __name__ == "__main__":
    main()
