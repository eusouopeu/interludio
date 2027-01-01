"""Aplica no v54 as respostas finais do autor à banca (31/12/2026).

5.2: rentabilidade real da Selic; 5.4.2: por que as estações foram mapeadas (redações do autor).
3.6, 9.2 e Quadro 5: comandos (prompts) sem registro e investimento sem cenário com financiamento, como limitações.
6.3: peso da taxa na cesta com a cesta de R$ 82,00; 6.6: 491 pessoas no pessimista; 7.1: as duas medidas do layout.
Fontes das Tabelas do cap. 9 e do Quadro E1: coletas de setembro a novembro.
Referências: entram as Leis 7.418/1985 e 8.036/1990 (as letras de 1990 andam); autor repetido na segunda citação.

Uso: editar_v54_respostas_finais.py [docx]   (sem argumento, altera o v54 e os espelhos)
Depois: editar_v54_correcoes_banca.py paginas <pdf>
"""
import re
import sys
import zipfile
from pathlib import Path

from editar_v54_correcoes_banca import CAP, DOCX, grava, troca
from editar_v54_validacoes_auditorias import CEL, LIN, celula, limpo, moldes, par_de, paragrafo, tinge

# (antes, depois, vezes no .docx, {espelho: vezes})
TROCAS = [
    ("abaixo dos 28,39% que ela pesa na cesta", "próxima dos 24,39% que ela pesa na cesta", 1, {"6": 1}),
    ("variando de 474 no cenário pessimista", "variando de 491 no cenário pessimista", 1, {"6": 1}),
    ("com base no modelo financeiro e nos Blocos B1 a B5 (outubro e novembro de 2026)",
     "com base no modelo financeiro e nos Blocos B1 a B5 (setembro a novembro de 2026)", 1, {"9": 1}),
    ("Blocos B1 a B5 (10 de outubro a 16 de novembro de 2026)", "Blocos B1 a B5 (setembro a novembro de 2026)", 1, {"9": 1}),
    ("Blocos B1, B3 e B4 (outubro e novembro de 2026)", "Blocos B1, B3 e B4 (setembro a novembro de 2026)", 1, {}),
    (">2026b<", ">Brasil, 2026b<", 1, {}),
    (">2017b<", ">Brasil, 2017b<", 1, {}),
    ("Brasil, 1990a, art. 243", "Brasil, 1990b, art. 243", 1, {}),
    ("12 set. 1990b.", "12 set. 1990c.", 1, {}),
    ("16 jul. 1990a.", "16 jul. 1990b.", 1, {}),
    ("Ademais, o ponto ainda depende de zoneamento",
     "Os 109,52 m² são a medida do estudo compacto; para o layout completo, a estimativa é de 115 a 135 m² (Quadro 8), "
     "dentro da busca de 100 a 150 m². Ademais, o ponto ainda depende de zoneamento", 1, {"7": 1}),
]
SELIC = ("Com a Selic a 13,75% e a inflação de 4,63% em 12 meses (IPCA), a rentabilidade real do dinheiro aplicado é de cerca de "
         "8,72% ao ano – antes dos impostos ({BCB}).")
ESTACOES = (
    "As estações foram mapeadas porque as unidades da São Jogue (único estabelecimento da população na região metropolitana de "
    "Salvador) ficam perto de estações de metrô. O mapeamento verifica se esse padrão se repete nos demais concorrentes, mas o "
    "plano não supõe que o público chegue de metrô.")
PROMPTS = (
    "Os comandos (prompts) dados à inteligência artificial nas frentes descritas na seção [[3.3|%s]] não foram registrados, o que "
    "impede repetir exatamente a extração dos acervos, a transcrição dos cardápios e a codificação das avaliações. A conferência "
    "por amostra e a recodificação cega medem a qualidade do resultado, mas não substituem esse registro.")
FINANC = (
    "A falta de um cenário com parte do investimento financiada é uma limitação do trabalho: o efeito dos juros e das parcelas "
    "sobre o caixa e sobre o retorno do sócio não foi medido.")
LINHA_Q5 = ("Investimento só com capital próprio, sem cenário com financiamento",
            "Efeito dos juros e das parcelas sobre o caixa sem medida", "Limitação declarada (seção 9.2)")
LEIS = [
    ("BRASIL. Lei nº 7.418, de 16 de dezembro de 1985. Institui o Vale-Transporte e dá outras providências. ",
     "17 dez. 1985", "https://www.planalto.gov.br/ccivil_03/leis/l7418.htm"),
    ("BRASIL. Lei nº 8.036, de 11 de maio de 1990. Dispõe sobre o Fundo de Garantia do Tempo de Serviço, e dá outras providências. ",
     "14 maio 1990a", "https://www.planalto.gov.br/ccivil_03/leis/l8036consol.htm"),
]
ACESSO = "31 dez. 2026"


def quadro5(x):
    i = x.index("Autosseleção de quem avalia")
    a, f = x.rindex("<w:tbl>", 0, i), x.index("</w:tbl>", i)
    tb = x[a:f]
    ls = LIN.findall(tb)
    cor = [re.search(r'<w:shd w:fill="(\w+)"', l)[1] for l in ls]
    n = ls[-2]
    for c, t in zip(CEL.findall(n), LINHA_Q5):
        n = n.replace(c, celula(c, t), 1)
    return x[:a] + tb.replace(ls[-1], tinge(n, cor[-1]) + tinge(ls[-1], cor[-2]), 1) + x[f:]


def main():
    docx = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    with zipfile.ZipFile(docx) as z:
        x = z.read("word/document.xml").decode()
        rels = z.read("word/_rels/document.xml.rels").decode()
    assert "Lei nº 7.418" not in x, "já aplicado"
    for antes, depois, n, _ in TROCAS:
        x = troca(x, antes, depois, n, "docx")

    def depois_de(trecho, texto, rlink=None):
        nonlocal x
        a, f = par_de(x, trecho)
        p = x[a:f]
        ppr = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)[0]
        rpr = re.search(r"<w:r>(<w:rPr>.*?</w:rPr>)", p[p.index(ppr) + len(ppr):], re.S)[1]
        x = x[:f] + paragrafo(ppr, rpr, rlink, texto) + x[f:]

    azul = moldes(x[slice(*par_de(x, "O Bloco B5 orça os "))])[2]
    depois_de("A pesquisa também mapeou o entorno de cada", ESTACOES)
    depois_de("As quatro visitas da contagem direta ocorreram", PROMPTS % "_Secao_3_3", azul)
    assert 'w:name="_Secao_3_3"' in x
    depois_de("Todo o investimento vem do capital", FINANC)
    bcb = [h for h in re.findall(r"<w:hyperlink (?:(?!</w:hyperlink>).)*</w:hyperlink>", x, re.S) if ">BCB, 2026b<" in h][0]
    depois_de("A inflação da alimentação fora do domicílio nos", SELIC)
    a, f = par_de(x, "{BCB}")
    p = x[a:f]
    rpr = re.search(r"<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)<w:t", p, re.S)[1]
    x = x[:a] + p.replace("{BCB}", f'</w:t></w:r>{bcb}<w:r>{rpr}<w:t xml:space="preserve">') + x[f:]
    x = quadro5(x)
    # referências, depois da Lei 605/1949
    a, f = par_de(x, "BRASIL. Lei nº 605, de 5 de janeiro de 1949")
    molde, novas = x[a:f], ""
    for k, (ini, data, url) in enumerate(LEIS):
        n = re.sub(r"BRASIL\. Lei nº 605[^<]*", ini, molde)
        n = troca(n, ", Rio de Janeiro, 14 jan. 1949. Disponível em: ", f": seção 1, Brasília, DF, {data}. Disponível em: ", 1, "ref")
        n = troca(n, "https://www.planalto.gov.br/ccivil_03/leis/l0605.htm", url, 1, "ref")
        n = troca(n, "16 nov. 2026", ACESSO, 1, "ref")
        novas += re.sub(r'r:id="\w+"', f'r:id="rIdLei{k}"', n)
        rels = rels.replace("</Relationships>", f'<Relationship Id="rIdLei{k}" Type="http://schemas.openxmlformats.org/officeDocument/'
                            f'2006/relationships/hyperlink" Target="{url}" TargetMode="External"/></Relationships>')
    x = x[:f] + novas + x[f:]
    mds = {}
    if docx == DOCX:
        nomes = {p.name.split("_")[0]: p for p in CAP.glob("[0-9]*.md")}
        mds = {k: p.read_text() for k, p in nomes.items()}
        for antes, depois, _, onde in TROCAS:
            for k, n in onde.items():
                mds[k] = troca(mds[k], antes, depois, n, f"md {k}")
        mds["8"] = troca(mds["8"], "; 2026b)", "; Brasil, 2026b)", 1, "md 8")
        mds["7"] = troca(mds["7"], "; 2017b)", "; Brasil, 2017b)", 1, "md 7")
        for k, trecho, novo in (("5", "A pesquisa também mapeou", ESTACOES), ("3", "As quatro visitas da contagem", limpo(PROMPTS % "x")),
                                ("9", "Todo o investimento vem", FINANC),
                                ("5", "A inflação da alimentação fora", SELIC.replace("{BCB}", "BCB, 2026b"))):
            ls = mds[k].split("\n")
            j = [n for n, l in enumerate(ls) if l.startswith(trecho)]
            assert len(j) == 1, (k, trecho, j)
            ls[j[0]:j[0] + 1] = [ls[j[0]], "", novo]
            mds[k] = "\n".join(ls)
        ult = "| Acervo dimensionado por título |"
        mds["3"] = troca(mds["3"], ult, "| " + " | ".join(LINHA_Q5) + " |\n" + ult, 1, "md Q5")
    grava(docx, {"word/document.xml": x.encode(), "word/_rels/document.xml.rels": rels.encode()})
    for k, t in mds.items():
        if t != nomes[k].read_text():
            nomes[k].write_text(t)
    print("aplicado em", docx.name)


if __name__ == "__main__":
    main()
