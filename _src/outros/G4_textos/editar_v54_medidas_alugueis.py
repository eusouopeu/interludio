"""Aplica no v54 a segunda rodada de respostas do autor à banca (31/12/2026).

Expansão por "medidas", como no slide, e não por "etapas" (caps. 4, 6 a 11, Quadros 13, 14, 17 e 18, Apêndices D e G).
3.2.4, Quadros 4 e 5 e Apêndice J: resultado da auditoria dos aluguéis (B5.1A, L55).
9.1 e Quadro 5: limpeza, manutenção e descartáveis fora do modelo (L45).
11.2: contribuição social, que retoma a terceira razão do 1.2.
3.1 e 5.1: coleta de setembro a novembro; 5.4.1: sete casas cobram mais que a São Jogue (Tabela A2).
Referências: letras a e b nas duas entradas de Teles (2026).

Uso: editar_v54_medidas_alugueis.py [docx]   (sem argumento, altera o v54 e os espelhos)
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
    ("crescem por etapas, quando indicadores-chave atingem", "crescem por medidas de expansão, acionadas quando indicadores-chave atingem", 1, {"4": 1}),
    ("só entra com a etapa de equipe", "só entra com a medida de equipe", 1, {"6": 1}),
    ("As etapas de expansão futuras", "As medidas de expansão futuras", 1, {"7": 1}),
    ("A etapa de equipe (", "A medida de equipe (", 1, {"7": 1}),
    ("A etapa de ampliação da equipe", "A medida de ampliação da equipe", 1, {"7": 1}),
    ("da etapa de equipe; os dois", "da medida de equipe; os dois", 1, {"7": 1}),
    ("aciona a medida – ampliar o acervo, etapa de equipe ou cardápio de contingência",
     "aciona a medida – ampliação do acervo, ampliação da equipe ou cardápio de contingência", 1, {"7": 1}),
    ("na etapa de equipe (", "na medida de equipe (", 1, {"8": 1}),
    ("Quatro elementos ficam fora do modelo", "Cinco elementos ficam fora do modelo", 1, {"9": 1}),
    ("; e as etapas de expansão, que ficam fora do fluxo base porque",
     "; os gastos com manutenção, material de limpeza e descartáveis, que não tiveram cotação própria, o que deixa o custo fixo "
     "um pouco subestimado; e as medidas de expansão, que ficam fora do fluxo base porque", 1, {"9": 1}),
    ("Desenho enxuto e investimento por etapas", "Desenho enxuto e investimento por medidas de expansão", 1, {"10": 1}),
    ("nenhuma etapa prevê", "nenhuma medida prevê", 1, {"10": 1}),
    ("As etapas futuras só são exercidas se a demanda medida pedir e se o caixa gerado pagar a etapa",
     "As medidas de expansão só são acionadas se a demanda observada pedir e se o caixa gerado pagar o investimento", 1, {"10": 1}),
    ("Ampliar o acervo e a equipe em etapas, em vez de", "Ampliar o acervo e a equipe aos poucos, em vez de", 1, {"10": 1}),
    ("resume as duas etapas operacionais futuras", "resume as duas medidas de expansão", 1, {"10": 1}),
    ("Etapas de expansão", "Medidas de expansão", 2, {"10": 1}),
    ("A etapa de equipe aumenta", "A medida de equipe aumenta", 1, {"10": 1}),
    ("No Monte Carlo, a etapa entra", "No Monte Carlo, a medida entra", 1, {"10": 1}),
    ("Suspensão das etapas de expansão", "Suspensão das medidas de expansão", 1, {"10": 1}),
    ("que já inclui as etapas de expansão", "que já inclui as medidas de expansão", 1, {"11": 1}),
    ("liberam duas etapas de expansão", "liberam duas medidas de expansão", 1, {"11": 1}),
    ("e as etapas de expansão e os gatilhos", "e as medidas de expansão e os gatilhos", 1, {"11": 1}),
    ("Etapas com limites medidos", "Medidas com limites medidos", 1, {}),
    ("Cenários com a etapa de equipe", "Cenários com a medida de equipe", 1, {}),
    ("realizada entre outubro e novembro de 2026", "realizada de setembro a novembro de 2026", 1, {"3": 1}),
    (", de outubro a novembro de 2026", ", de setembro a novembro de 2026", 1, {"5": 1}),
    ("apenas seis concorrentes cobram mais", "apenas sete concorrentes cobram mais", 1, {"5": 1}),
    ("O trabalho deixa contribuições em três esferas.", "O trabalho deixa contribuições em quatro esferas.", 1, {"11": 1}),
    ("faixa em torno da mediana", "faixa em torno da mediana; conferência dos 26 anúncios de aluguel usados no modelo, 22 deles ainda no ar", 1, {"3": 1}),
    ("Os resultados do B1 e do B2 estão nas seções ", "Os resultados do B1, do B2 e dos aluguéis estão nas seções ", 1, {}),
    ("Salvador: GitHub, 2026.", "Salvador: GitHub, 2026a.", 1, {}),
    ("plano de negócios Dados em jogo. Salvador, 2026.", "plano de negócios Dados em jogo. Salvador, 2026b.", 1, {}),
]
ALUGUEIS = (
    "O autor conferiu à mão, em 16 de dezembro de 2026, os 26 anúncios usados no modelo, com tolerância de 15% nos valores. "
    "Quatro já tinham sido retirados do ar. Nos outros 22, o bairro, o tipo de imóvel, a área e o condomínio estão corretos em "
    "todos; o aluguel, em 21; e o IPTU, em 20. O aluguel fora da faixa está abaixo do valor coletado, e os dois de IPTU, acima. "
    "Como a conferência veio um mês depois da coleta, ela não separa o erro de leitura do anúncio alterado nesse intervalo. Em "
    "dois anúncios, o condomínio ou o IPTU aparece como R$ 1,00, valor que o anunciante usa para preencher o campo; ele entrou "
    "assim no custo total, que nesses dois casos pode estar subestimado.")
SOCIAL = (
    "Na esfera social, que retoma a terceira razão da justificativa (seção [[1.2|%s]]), o trabalho indica em que condições "
    "Salvador pode receber mais um espaço de lazer e de interação presencial, alternativo ao entretenimento mediado por telas e à "
    "socialização mediada pelo álcool. A região metropolitana tem uma única luderia entre as 63 analisadas e a terceira menor "
    "densidade das 15 metrópoles. Os dados e os scripts abertos permitem que outras pessoas avaliem o mesmo formato nas outras "
    "metrópoles do levantamento sem refazer a coleta.")
LINHAS_Q5 = [
    ("Anúncios de aluguel retirados ou alterados depois da coleta", "4 de 26 sem conferência; 1 aluguel e 2 valores de IPTU fora da faixa de 15%",
     "Mediana e quartis, que um anúncio isolado pouco desloca; cotação do ponto"),
    ("Manutenção, material de limpeza e descartáveis sem cotação própria", "Custo fixo um pouco subestimado", "Limitação declarada (seção 9.1)"),
]


def quadro5(x):
    i = x.index("Autosseleção de quem avalia")
    a, f = x.rindex("<w:tbl>", 0, i), x.index("</w:tbl>", i)
    tb = x[a:f]
    ls = LIN.findall(tb)
    cor = [re.search(r'<w:shd w:fill="(\w+)"', l)[1] for l in ls]
    novas = ""
    for k, textos in enumerate(LINHAS_Q5):
        molde = ls[-2 - k]   # as duas últimas cores alternam; a ordem da zebra segue a do quadro
        n = molde
        for c, t in zip(CEL.findall(molde), textos):
            n = n.replace(c, celula(c, t), 1)
        novas += tinge(n, cor[-1] if k % 2 == 0 else cor[-2])
    ult = tinge(ls[-1], cor[-1])
    return x[:a] + tb.replace(ls[-1], novas + ult, 1) + x[f:]


def main():
    docx = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    with zipfile.ZipFile(docx) as z:
        x = z.read("word/document.xml").decode()
    assert "Medidas de expansão" not in x, "já aplicado"
    for antes, depois, n, _ in TROCAS:
        x = troca(x, antes, depois, n, "docx")
    i = x.index(">Quadro 17") if ">Quadro 17" in x else x.index("Quadro 17 – ")
    i = x.index("<w:tbl>", x.rindex("Medidas de expansão"))
    x = x[:i] + troca(x[i:x.index("</w:tbl>", i)], ">Etapa<", ">Medida<", 1, "Quadro 17") + x[x.index("</w:tbl>", i):]
    # parágrafo da auditoria, depois do que apresenta o B5
    a, f = par_de(x, "O Bloco B5 orça os ")
    x = x[:f] + paragrafo(*moldes(x[a:f]), ALUGUEIS) + x[f:]
    # Apêndice J: a seção 3.2.4 entra na lista de seções com resultado
    a, f = par_de(x, "Os resultados do B1, do B2 e dos aluguéis estão nas seções ")
    p = x[a:f]
    l = re.search(r'<w:hyperlink w:anchor="_Secao_3_2_1"[^>]*>.*?</w:hyperlink>', p, re.S)[0]
    l4 = l.replace("_Secao_3_2_1", "_Secao_3_2_4").replace(">3.2.1<", ">3.2.4<")
    assert 'w:name="_Secao_3_2_4"' in x and l4.count("3.2.4") == 1
    r = re.search(r"<w:r>(<w:rPr>.*?</w:rPr>)", p, re.S)[1]
    x = x[:a] + p.replace(l, l + f'<w:r>{r}<w:t xml:space="preserve">, </w:t></w:r>' + l4, 1) + x[f:]
    # 11.2, depois da esfera gerencial
    sec12 = re.search(r'w:name="(_Secao_1_2)"', x)[1]
    a, f = par_de(x, "Na esfera gerencial, o resultado")
    m = moldes(x[slice(*par_de(x, "O Bloco B5 orça os "))])
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", x[a:f], re.S)[0]
    x = x[:f] + paragrafo(ppr, m[1], m[2], SOCIAL % sec12) + x[f:]
    x = quadro5(x)
    mds = {}
    if docx == DOCX:
        nomes = {p.name.split("_")[0]: p for p in CAP.glob("[0-9]*.md")}
        mds = {k: p.read_text() for k, p in nomes.items()}
        for antes, depois, _, onde in TROCAS:
            for k, n in onde.items():
                mds[k] = troca(mds[k], antes, depois, n, f"md {k}")
        mds["10"] = troca(mds["10"], "| Etapa | O que muda |", "| Medida | O que muda |", 1, "md 10")
        for k, trecho, novo in (("3", "O Bloco B5 orça os ", ALUGUEIS), ("11", "Na esfera gerencial, o resultado", limpo(SOCIAL % "x"))):
            ls = mds[k].split("\n")
            j = [n for n, l in enumerate(ls) if l.startswith(trecho)]
            assert len(j) == 1, (k, j)
            ls[j[0]:j[0] + 1] = [ls[j[0]], "", novo]
            mds[k] = "\n".join(ls)
        ult = "| Acervo dimensionado por título |"
        mds["3"] = troca(mds["3"], ult, "".join("| " + " | ".join(l) + " |\n" for l in LINHAS_Q5) + ult, 1, "md Q5")
    grava(docx, {"word/document.xml": x.encode()})
    for k, t in mds.items():
        if t != nomes[k].read_text():
            nomes[k].write_text(t)
    print("ok", docx)


if __name__ == "__main__":
    main()
