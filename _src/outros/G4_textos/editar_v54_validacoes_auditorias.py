"""Aplica no v54 as respostas do autor à banca de 31/12/2026.

3.3: uso de IA em dois parágrafos (onde ela produziu dado e onde só escreveu script ou revisou a redação).
6.4, Quadro 5 e 11.3: interesse dos dez bairros de maior renda como limitação e estudo futuro.
10.4, 11.3, resumo e abstract: as quatro validações com os nomes do slide; cesta junto do ticket médio.
Apêndice J e Quadro J1: lista das auditorias concluídas, com link para o Notion (1.3, 3.3, sumário e lista).

Uso: editar_v54_validacoes_auditorias.py [docx]   (sem argumento, altera o v54 e os espelhos)
Depois: editar_v54_correcoes_banca.py paginas <pdf>
"""
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from editar_v54_correcoes_banca import CAP, DOCX, grava, troca

NOTION = "https://app.notion.com/p/"
PAGINA = NOTION + "436cde2e8c2481f4933ee2ca92535fa4"

# [[texto|âncora]] vira link interno no .docx e texto puro no .md
IA = [
    "O trabalho usou inteligência artificial em seis frentes, todas com o modelo de linguagem Claude Opus 5.5, da "
    "Anthropic, e todas conferidas pelo autor. Em três delas, a inteligência artificial produziu o dado: a extração "
    "dos títulos de sete acervos de jogos, a transcrição dos cardápios e a codificação das avaliações do B2. Como o "
    "resultado de um modelo de linguagem pode variar a cada execução, esses dados passaram por conferência própria. "
    "A extração dos títulos e a transcrição dos cardápios foram conferidas por amostra (seção [[3.2.1|_Secao_3_2_1]]), "
    "e a codificação das avaliações foi validada pela recodificação cega, feita pelo autor, de 100 comentários "
    "sorteados na rodada final, com kappa de Cohen de 0,79 (Apêndice [[F|_Apendice_F]]). Nos cardápios em foto, em "
    "imagem ou em PDF, a inteligência artificial leu os itens e os preços; já os cardápios digitais legíveis por "
    "código foram extraídos por script, e outro script reuniu os itens em uma planilha.",
    "Nas outras três frentes, a inteligência artificial não produziu dado: ela escreveu os scripts de coleta e de "
    "análise e o script do modelo financeiro e apoiou a revisão da redação. Os scripts rodam sem inteligência "
    "artificial e, com a mesma entrada, geram a mesma saída; foi assim que os horários de pico foram lidos. O script "
    "de coleta das avaliações do B2 foi corrigido por iteração: a cada erro que o autor encontrava nos dados ao "
    "recodificar as avaliações, como comentários cortados por reticências, o script era ajustado e a coleta, refeita, "
    "até a coleta completa de 16 de novembro de 2026. As coletas também são conferidas à mão contra a fonte original "
    "– no B1, todas as casas no Google Maps e todos os perfis do Instagram; no B2, uma amostra aleatória "
    "estratificada, de semente fixa (Quadro [[4|_Lista_Quadro_4]]). O Apêndice [[J|_Apendice_J]] lista as auditorias "
    "dos dados, com o link de cada uma. O script do modelo financeiro gera a planilha com fórmulas, e não com valores "
    "fixos, o que permite conferir cada célula pela fórmula que a calcula. A revisão da redação corrigiu erros "
    "gramaticais e problemas de clareza e coesão. Cada número do trabalho pode ser rastreado até o dado coletado e o "
    "script que o processa, ambos no repositório público do trabalho (Teles, 2026a), onde podem ser conferidos e "
    "executados de novo.",
]
VALIDACOES = [
    "O investimento depende de quatro validações: aluguel e adequação dos imóveis, fluxo em dias comuns, consumo "
    "local, e demanda e fluxo mínimos. A primeira, aluguel e adequação dos imóveis, é feita por visita. O aluguel já "
    "vem dos anúncios do B5 nos dez bairros de maior renda, e a visita aos imóveis de 100 a 150 m² com aluguel abaixo "
    "da ruptura de R$ 124,78 por m² confirma o valor e o atendimento ao Quadro [[8|_Lista_Quadro_8]]. A adequação "
    "também só se define no imóvel escolhido, porque parte considerável do que o orçamento da reforma não pôde prever "
    "vem de legislações que exigem dados específicos do imóvel, como a zona em que ele está, a lotação que comporta e "
    "a rota acessível até as mesas. Na mesma visita, a proximidade de estação sobre trilhos ou de shopping de grande "
    "porte entra como critério complementar (seção [[5.4.2|_Secao_5_4_2]]).",
    "A segunda validação é a do fluxo em dias comuns. As visitas do B3 mediram só as noites de sexta e sábado, e o "
    "movimento de terça a quinta vem do índice “Horários de pico” dos concorrentes, com a suposição de que o fluxo "
    "acompanha o índice (seção [[6.6|_Secao_6_6]]). Reler o índice não testa essa suposição, e a conferência manual "
    "das curvas (seção [[3.2.1|_Secao_3_2_1]]) mostrou que ele muda de um mês para outro: as três barras conferidas da "
    "São Jogue se afastaram mais de 10 pontos do valor de novembro. O teste é a contagem direta na São Jogue em noites "
    "de terça a quinta, com o mesmo protocolo e a mesma janela das visitas. Pela curva, o fluxo das 19h às 22h nesses "
    "dias seria de 4,13 pessoas por hora, 65% do medido nas sextas e nos sábados; uma contagem bem abaixo disso indica "
    "que as horas de pico equivalentes dos dias comuns (R03) estão superestimadas.",
    "A terceira é a do consumo local, que testa em Salvador a cesta de consumo e o ticket médio. A São Jogue tem só "
    "três avaliações com gasto declarado (R$ 83,33 em média), base pequena demais para confirmar o consumo por pessoa "
    "na cidade, e a cesta vem dos preços do cardápio, e não do que os clientes pedem (seção [[5.4.1|_Secao_5_4_1]]). "
    "Nas mesmas visitas da contagem, o observador registra os itens servidos em cada mesa, valorados pelo cardápio da "
    "casa, e divide o total pelas pessoas da mesa, também sem identificar clientes (seção [[3.5|_Secao_3_5]]). O "
    "consumo de alimentos e bebidas por pessoa confirma a cesta se ficar perto dos R$ 61,00 que uma bebida e um "
    "hambúrguer custam na São Jogue. Somado à taxa de entrada, ele dá o ticket médio, que precisa ficar acima da "
    "ruptura de R$ 61,03 e perto dos R$ 80,67 do provável.",
    "A quarta é a da demanda e do fluxo mínimos, porque as anteriores medem o público da São Jogue, e não o de uma "
    "casa nova. O teste é um produto mínimo viável em bares ou cafés já existentes: noites de jogos pagas, com a taxa "
    "de entrada do plano, num bar ou café parceiro do bairro escolhido e antes da assinatura do aluguel, que medem "
    "quantas pessoas pagam para jogar ali. O fluxo dessas noites precisa alcançar ao menos a ruptura de 5,00 pessoas "
    "por hora (Tabela [[15|_Lista_Tabela_15]]), e as comandas dão uma segunda medida do consumo local. O plano só "
    "segue se as quatro validações confirmarem valores próximos aos do cenário provável.",
]
PROXIMOS = [
    "Antes de investir, convém fazer as quatro validações propostas na seção [[10.4|_Secao_10_4]] – o aluguel e a "
    "adequação dos imóveis, por visita; o fluxo em dias comuns e o consumo local, por contagem e registro do consumo "
    "por mesa na São Jogue; e a demanda e o fluxo mínimos, por noites de jogos pagas em bares ou cafés já existentes – "
    "para reduzir a incerteza das premissas e levar a análise de viabilidade do modelo para o plano empírico. Depois "
    "da abertura, o site de recomendação de jogos e o caixa medem o que o plano não mediu: o fluxo real, o consumo por "
    "pessoa e os jogos mais procurados.",
    "Ficam para estudos futuros duas questões sobre o público. A primeira é se os moradores dos dez bairros de maior "
    "renda de Salvador se interessam por luderias e que lazer consomem: o plano escolhe esses bairros pela renda "
    "(seção [[6.4|_Secao_6_4]]), e nenhum dado do trabalho comprova esse interesse. A segunda é a hipótese de um "
    "público que as luderias ainda não alcançam, de outras faixas etárias ou de outros perfis psicográficos.",
]
PARAGRAFOS = [
    ("O trabalho usou inteligência artificial em seis", IA, "3_metodologia.md"),
    ("O investimento depende de quatro validações", VALIDACOES, "10_analise_estrategica_riscos.md"),
    ("Antes de investir, convém fazer as validações", PROXIMOS, "11_consideracoes_finais.md"),
]
TROCAS = [
    ("que delimitarão o recorte da coleta de anúncios de aluguel de ponto.",
     "que delimitarão o recorte da coleta de anúncios de aluguel de ponto. A renda, porém, indica capacidade de pagar, "
     "e não interesse: nenhum dado do trabalho comprova que os moradores desses dez bairros se interessam por luderias, "
     "nem mostra que tipo de lazer consomem (seções [[3.6|_Secao_3_6]] e [[11.3|_Secao_11_3]]).", "6_plano_de_marketing.md"),
    ("o aluguel e o orçamento da reforma nos imóveis dos dez bairros de maior renda, o fluxo dos dias comuns, o ticket "
     "médio local e a capacidade de captar clientes.",
     "o aluguel e a adequação dos imóveis nos dez bairros de maior renda, o fluxo em dias comuns, o consumo local e a "
     "demanda e o fluxo mínimos.", "resumo_abstract.md"),
    ("the rent and the renovation budget at the listed properties in the ten highest-income neighbourhoods, the flow on "
     "ordinary weekdays, the local average ticket and the capacity to attract customers.",
     "the rent and suitability of the properties in the ten highest-income neighbourhoods, the flow on ordinary "
     "weekdays, local consumption, and minimum demand and flow.", "resumo_abstract.md"),
    ("imóveis, fluxo dos dias comuns, ticket médio local e captação de clientes",
     "aluguel e adequação dos imóveis, fluxo em dias comuns, consumo local, e demanda e fluxo mínimos",
     "7_plano_operacional.md"),
]
LINHA_Q5 = ["Sem dado sobre o interesse dos dez bairros de maior renda por luderias, nem sobre o lazer que consomem",
            "Público do ponto deduzido da renda e do censo, sem prova de demanda no bairro",
            "Renda só para delimitar a área do ponto; demanda testada no bairro escolhido antes do aluguel (seção 10.4); "
            "estudo futuro"]
AUDITORIAS = [
    ("B1.1A – Perfis do Google Maps", "2469d5567db24c82849b3c001e934821",
     "Nota média, número de avaliações e endereço", "63 casas (todas)"),
    ("B1.2A – Curvas de horário", "434cde2e8c248137b75fc70ab79ca2fc",
     "Três barras do gráfico “Horários de pico” de cada casa", "168 barras de 56 casas"),
    ("B1.3A – Entorno", "2e28977d53344e0b8e0ba33003c2384c",
     "Existência, tipo e distância dos shoppings e das estações coletados", "91 itens de 13 casas sorteadas"),
    ("B1.4A – Cardápios", "c991389d7cd74860b0dcd3c0412504ec",
     "Presença e preço do item no cardápio original", "127 preços de 200 itens sorteados"),
    ("B1.5A – Acervos de jogos", "944bc40a0a144f1ca6b535067a660fbd",
     "Presença do jogo no acervo da casa e dados de aluguel", "200 jogos sorteados"),
    ("B1.6A – Perfis do Instagram", "f79f456e9abb40d6ae5b9c2d6086d64f",
     "Perfil, seguidores, posts e descrição", "61 perfis (todos)"),
    ("B2.1A – Avaliações", "2d45b962e412443cb2f43ce101825147",
     "Texto, nota, gasto declarado e notas de comida, serviço e ambiente", "200 avaliações sorteadas, 197 encontradas"),
    ("B2.1R – Recodificação cega", "438cde2e8c24819aa9e7d0859a5f9a3b",
     "Temas e demais variáveis da codificação das avaliações", "299 comentários em três rodadas (139, 60 e 100)"),
    ("B4.1A – Bases públicas", "8ef294625d4b4983a16a9122406e1520",
     "Valor do arquivo do trabalho contra o portal de origem", "157 de 170 linhas sorteadas"),
    ("B5.1A – Aluguéis", "438cde2e8c2481bca8bed38b57ffa037",
     "Bairro, tipo, área, aluguel, condomínio e IPTU dos anúncios usados no modelo", "26 anúncios (todos), 22 no ar"),
    ("B5.2A – Mobiliário", "438cde2e8c2481d98635ff30f107b259",
     "Título, unidades e preço das ofertas", "179 ofertas (todas), 171 abertas"),
]
APENDICE = [
    "As auditorias conferem os dados coletados contra a fonte original e a codificação das avaliações contra uma "
    "segunda leitura do autor. O Quadro [[J1|_Lista_Quadro_J1]] lista cada uma, com o que ela confere e quantas "
    "unidades foram conferidas. O código traz o número do bloco e o da base, seguidos da letra A, nas auditorias dos "
    "dados, ou R, na recodificação. Os resultados do B1 e do B2 estão nas seções [[3.2.1|_Secao_3_2_1]] e "
    "[[3.6|_Secao_3_6]] e no Apêndice [[F|_Apendice_F]].",
    "O nome de cada auditoria leva ao seu banco no Notion, com o valor coletado ao lado do valor conferido. Todos os "
    "bancos, junto das bases auditadas, também estão na página de dados e auditorias do trabalho, que abre sem "
    "cadastro: {PAGINA}.",
]
T_AP = "APÊNDICE J – Auditorias dos dados"
T_Q = "Lista das auditorias dos dados"


def par_de(x, trecho):
    assert x.count(trecho) == 1, (trecho, x.count(trecho))
    i = x.index(trecho)
    return max(x.rfind("<w:p>", 0, i), x.rfind("<w:p ", 0, i)), x.index("</w:p>", i) + 6


def limpo(t):
    return re.sub(r"\[\[([^|]+)\|[^\]]+\]\]", r"\1", t).replace("{PAGINA}", PAGINA)


def run(rpr, t):
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def azul(rpr):
    r = re.sub(r'<w:color [^>]*/>', '<w:color w:val="0563C1"/>', rpr)
    return re.sub(r'<w:u [^>]*/>', '<w:u w:val="single"/>', r).replace("<w:rPr>", '<w:rPr><w:rStyle w:val="Style2"/>', 1)


def paragrafo(ppr, rpr, rlink, texto):
    s = ""
    for p in re.split(r"(\[\[[^\]]+\]\]|\{PAGINA\})", texto):
        if p == "{PAGINA}":
            s += f'<w:hyperlink r:id="rIdAud0">{run(azul(rpr), PAGINA)}</w:hyperlink>'
        elif p.startswith("[["):
            t, a = p[2:-2].split("|")
            s += f'<w:hyperlink w:anchor="{a}">{run(rlink, t)}</w:hyperlink>'
        elif p:
            s += run(rpr, p)
    return f"<w:p>{ppr}{s}</w:p>"


def moldes(p):
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)[0]
    resto = p[p.index(ppr) + len(ppr):]
    return ppr, re.search(r"<w:r>(<w:rPr>.*?</w:rPr>)", resto, re.S)[1], \
        re.search(r"<w:hyperlink w:anchor[^>]*><w:r>(<w:rPr>.*?</w:rPr>)", resto, re.S)[1]


def celula(tc, textos):
    """Troca o texto da célula de um só trecho."""
    assert len(re.findall(r"<w:t[ >]", tc)) == 1, tc.count("<w:t>")
    return re.sub(r"<w:t(?: [^>]*)?>[^<]*</w:t>", lambda m: f'<w:t xml:space="preserve">{escape(textos)}</w:t>', tc)


def tinge(tr, cor):
    return re.sub(r'<w:shd w:fill="[0-9A-Fa-f]+|<w:shd w:fill="auto', f'<w:shd w:fill="{cor}', tr)


CEL = re.compile(r"<w:tc>.*?</w:tc>", re.S)
LIN = re.compile(r"<w:tr[ >].*?</w:tr>", re.S)


def quadro5(x):
    i = x.index("Autosseleção de quem avalia")
    a, f = x.rindex("<w:tbl>", 0, i), x.index("</w:tbl>", i)
    tb = x[a:f]
    ls = LIN.findall(tb)
    cor = [set(re.findall(r'<w:shd w:fill="(\w+)"', l)) for l in ls]
    print("zebra do Quadro 5:", cor[-3:])
    ult, pen, ante = ls[-1], ls[-2], ls[-3]
    cs = CEL.findall(ante)
    nova = ante
    for c, t in zip(cs, LINHA_Q5):
        nova = nova.replace(c, celula(c, t), 1)
    c_pen = cor[-2].pop()
    # a penúltima linha trazia a borda de baixo da tabela, que viraria um fio no meio do quadro
    sem = re.sub(r'<w:bottom w:val="single"[^>]*/>', "", pen)
    tb2 = tb.replace(pen + ult, sem + nova + tinge(ult, c_pen), 1)
    assert tb2 != tb
    return x[:a] + tb2 + x[f:]


def quadro_j1(x):
    i = x.index('w:name="_Lista_Quadro_F1"')
    a = x.index("<w:tbl>", i)
    tb = x[a:x.index("</w:tbl>", a) + 8]
    ls = LIN.findall(tb)
    larg = [2700, 3671, 2700]
    cores = [re.search(r'<w:shd w:fill="(\w+)"', ls[k])[1] for k in (1, 2)]

    def linha(tr, textos, rid=None):
        c = CEL.findall(tr)
        novas = []
        for k, (tc, t) in enumerate(zip((c[0], c[1], c[-1]), textos)):
            tc = celula(tc, t)
            tc = re.sub(r'<w:tcW w:w="\d+"', f'<w:tcW w:w="{larg[k]}"', tc)
            if rid:
                tc = re.sub(r'<w:jc w:val="\w+"/>', '<w:jc w:val="start"/>', tc)
                if k == 0:
                    r = re.search(r"<w:r>(<w:rPr>.*?</w:rPr>)(<w:t.*?</w:t>)</w:r>", tc, re.S)
                    tc = tc.replace(r[0], f'<w:hyperlink r:id="{rid}"><w:r>{azul(r[1])}{r[2]}</w:r></w:hyperlink>')
            novas.append(tc)
        return tr[:tr.index("<w:tc>")] + "".join(novas) + "</w:tr>"

    corpo = [linha(ls[0], ["Auditoria", "O que confere", "Unidades conferidas"])]
    n = len(AUDITORIAS)
    for k, (nome, _, oque, qtd) in enumerate(AUDITORIAS, 1):
        corpo.append(tinge(linha(ls[-1] if k == n else ls[k], [nome, oque, qtd], f"rIdAud{k}"), cores[(k - 1) % 2]))
    grade = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in larg) + "</w:tblGrid>"
    return tb[:tb.index("<w:tblGrid>")] + grade + "".join(corpo) + "</w:tbl>", x[max(x.rfind("<w:p>", 0, i), 0):a], \
        x[a + len(tb):x.index("</w:p>", a + len(tb)) + 6]


def apendice(x):
    # corpo do apêndice, antes do último sectPr
    a, f = par_de(x, 'w:name="_Apendice_I"')
    tit = x[a:f].replace("_Apendice_I", "_Apendice_J").replace("APÊNDICE I – Anúncios de aluguel comercial (bloco B5)", T_AP)
    tit = re.sub(r"__RefHeading___Toc\d+_\d+", "__RefHeading___Toc92801_2515456428", tit)
    tit = tit.replace('w:id="293"', 'w:id="296"').replace('w:id="294"', 'w:id="297"')
    tit = troca(tit, '<w:pStyle w:val="Closing"/>', '<w:pStyle w:val="Closing"/><w:pageBreakBefore/>', 1, "título do J")
    a, f = par_de(x, "O Bloco B5 reúne os anúncios de imóveis comerciais para alugar")
    m = moldes(x[a:f])
    tb, leg, fonte = quadro_j1(x)
    leg = leg.replace("_Lista_Quadro_F1", "_Lista_Quadro_J1").replace('w:id="281"', 'w:id="298"')
    leg = troca(leg, "Quadro F1 – Grade de temas e frequência nas avaliações", f"Quadro J1 – {T_Q}", 1, "legenda")
    fonte = re.sub(r"Fonte: elaborado pelo autor[^<]*", "Fonte: elaborado pelo autor.", fonte)
    corpo = tit + "".join(paragrafo(*m, t) for t in APENDICE) + leg + tb + fonte
    s = x.rindex("<w:sectPr>")
    x = x[:s] + corpo + x[s:]
    # sumário: o fim do campo do sumário passa do Apêndice I para o J
    a = x.index('<w:hyperlink w:anchor="_Apendice_I" w:history="1">')
    a = x.rindex("<w:p>", 0, a)
    f = x.index("</w:p>", a) + 6
    p = x[a:f]
    fim = '<w:r><w:rPr/><w:fldChar w:fldCharType="end"/></w:r></w:p>'
    assert p.endswith("</w:hyperlink>" + fim)
    novo = p.replace("_Apendice_I", "_Apendice_J").replace("APÊNDICE I – Anúncios de aluguel comercial (bloco B5)", T_AP)
    x = x[:a] + p[:-len(fim)] + "</w:p>" + novo + x[f:]
    # lista de quadros
    a = x.rindex("<w:p>", 0, x.index('<w:hyperlink w:anchor="_Lista_Quadro_F1">'))
    f = x.index("</w:p>", a) + 6
    p = x[a:f].replace("Quadro F1", "Quadro J1").replace("_Lista_Quadro_F1", "_Lista_Quadro_J1")
    p = troca(p, "Grade de temas e frequência nas avaliações", T_Q, 1, "lista")
    x = x[:f] + p + x[f:]
    # 1.3
    x = troca(x, "a memória de cálculo da folha (H) e os anúncios de aluguel (", "a memória de cálculo da folha (H), os anúncios de aluguel (", 1, "1.3")
    a, f = par_de(x, "Os apêndices trazem os concorrentes (A)")
    p = x[a:f]
    ppr, rpr, rlink = moldes(p)
    alvo = re.search(r'<w:t(?: [^>]*)?>\)\. O repositório público guarda', p)[0]
    r0 = p.rindex("<w:r>", 0, p.index(alvo))
    p = p[:r0] + run(rpr, ") e as auditorias dos dados (") + f'<w:hyperlink w:anchor="_Apendice_J">{run(rlink, "J")}</w:hyperlink>' + p[r0:]
    return x[:a] + p + x[f:]


def main():
    docx = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    with zipfile.ZipFile(docx) as z:
        x = z.read("word/document.xml").decode()
        rels = z.read("word/_rels/document.xml.rels").decode()
    assert "_Apendice_J" not in x, "já aplicado"
    mds = {}

    def md(nome):
        return mds.setdefault(nome, (CAP / nome).read_text(encoding="utf-8"))

    for ini, novos, nome in PARAGRAFOS:
        a, f = par_de(x, ini)
        p = x[a:f]
        assert "<w:i/>" not in p and "<w:b/>" not in p
        m = moldes(p)
        x = x[:a] + "".join(paragrafo(*m, t) for t in novos) + x[f:]
        ls = md(nome).split("\n")
        k = [i for i, l in enumerate(ls) if l.startswith(ini)]
        assert len(k) == 1, (nome, k)
        ls[k[0]] = "\n\n".join(limpo(t) for t in novos)
        mds[nome] = "\n".join(ls)
    for a, d, nome in TROCAS:
        x = troca(x, a, d, 1, docx.name)
        mds[nome] = troca(md(nome), a, limpo(d), 1, nome)
        if "[[" in d:
            i, f = par_de(x, d)
            ppr, rpr, rlink = moldes(x[i:f])
            p = re.sub(r"\[\[([^|]+)\|([^\]]+)\]\]", lambda m: f'</w:t></w:r><w:hyperlink w:anchor="{m[2]}">'
                       f'{run(rlink, m[1])}</w:hyperlink><w:r>{rpr}<w:t xml:space="preserve">', x[i:f])
            x = x[:i] + p + x[f:]
    x = apendice(quadro5(x))
    n = "1_introducao_plano_luderia.md"
    mds[n] = troca(md(n), "(H) e os anúncios de aluguel (I)", "(H), os anúncios de aluguel (I) e as auditorias dos dados (J)", 1, n)
    n = "3_metodologia.md"
    ls = md(n).split("\n")
    k = [i for i, l in enumerate(ls) if l.startswith("| Acervo dimensionado por título")]
    assert len(k) == 1
    ls.insert(k[0], "| " + " | ".join(LINHA_Q5) + " |")
    mds[n] = "\n".join(ls)
    alvo = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
    novos = "".join(f'<Relationship Id="rIdAud{k}" Type="{alvo}" Target="{u}" TargetMode="External"/>'
                    for k, u in enumerate([PAGINA] + [NOTION + a[1] for a in AUDITORIAS]))
    rels = rels.replace("</Relationships>", novos + "</Relationships>")
    grava(docx, {"word/document.xml": x.encode(), "word/_rels/document.xml.rels": rels.encode()})
    if len(sys.argv) == 1:
        for nome, t in mds.items():
            (CAP / nome).write_text(t, encoding="utf-8")
    print("aplicado em", docx.name, "| espelhos:", sorted(mds))


if __name__ == "__main__":
    main()
