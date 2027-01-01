"""
Porta para o TCC_luderia_v53.docx as reescritas do autor feitas na cópia em vermelho
(TCC_luderia_v53_alteracoes-parecer.docx, 11/12/2026) e aplica as respostas aos comentários dela:

c0) resumo e abstract mais curtos na parte dos resultados;
c1-c4) parágrafo do uso de inteligência artificial (3.3): auditoria por amostra, recodificação cega,
       planilha com fórmulas e rastreabilidade dos números;
c6) sumário executivo: o gasto declarado na São Jogue em uma frase;
c7) 9.5: "fluxos de caixa" e "recuperação dos recursos" no lugar de "receita" e "valor residual";
c8) Quadro 6: p de cada teste ligado ao seu atributo (shopping 0,25; estação 0,34).

Uso: python3 _src/outros/G4_textos/editar_v53_comentarios_vermelho.py
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_comentarios_autor import DOCX, q, texto, trocar  # noqa: E402

IA = ("O trabalho usou inteligência artificial em quatro frentes: a construção dos scripts de coleta e de "
      "análise, a codificação das avaliações do B2, a construção do script do modelo financeiro e a revisão da "
      "redação. Todas usaram o modelo de linguagem Claude Opus 5.5, da Anthropic, e foram conferidas pelo autor. "
      "O script de coleta das avaliações do B2 foi corrigido por iteração: a cada erro que o autor encontrava nos "
      "dados ao recodificar as avaliações, como comentários cortados por reticências, o script era ajustado e a "
      "coleta, refeita, até a coleta completa de 16 de novembro de 2026. As coletas, inclusive a do B2, também são "
      "auditadas por amostras aleatórias estratificadas, de semente fixa, conferidas à mão contra a fonte original "
      "– Google Maps, Instagram, cardápios e sites (Quadro 4). A codificação das avaliações foi validada pela "
      "recodificação cega, feita pelo autor, de 100 comentários sorteados na rodada final, com kappa de Cohen "
      "de 0,79 (Apêndice F). "
      "O script do modelo financeiro gera a planilha com fórmulas, e não com valores fixos, o que permite conferir "
      "cada célula pela fórmula que a calcula. A revisão da redação corrigiu erros gramaticais e problemas de "
      "clareza e coesão. Cada número do trabalho pode ser rastreado até o dado coletado e o script que o processa, "
      "ambos no repositório público do trabalho (Teles, 2026a), onde podem ser conferidos e executados de novo.")

TROCAS = [
    # resumo: ordem do objetivo (reescrita do autor) e resultados mais curtos (c0)
    ("O consumo de experiências", [
        ("e identificar as condições de ponto, formato, preço, acervo e investimento das quais essa viabilidade "
         "depende, por meio de um plano de negócios baseado em evidências.",
         "e identificar, por meio de um plano de negócios baseado em evidências, as condições de ponto, formato, "
         "preço, acervo e investimento das quais essa viabilidade depende."),
        ("O modelo demonstra viabilidade financeira no cenário provável, que cobre a operação com folga de 53% sobre "
         "o ponto de equilíbrio, mas as premissas que a sustentam ainda não foram confirmadas empiricamente. "
         "A viabilidade depende fortemente do fluxo no pico e do ticket médio. Quedas de 22% no fluxo e de 24% no "
         "ticket médio levam o valor presente líquido a zero, e a margem na demanda é estreita: com a mediana das "
         "quatro visitas, de 5,08 pessoas por hora, o valor presente líquido cai para R$ 45 mil e, com a média das "
         "três visitas de menor movimento, de 4,73, fica negativo em R$ 163 mil. O plano condiciona o investimento "
         "a quatro validações: a visita aos imóveis anunciados nos dez bairros de maior renda de Salvador, que "
         "confirma o aluguel e define o orçamento da reforma; a confirmação da curva de horários de pico em "
         "Salvador; a do ticket médio local; e a da capacidade de captar clientes.",
         "A viabilidade depende do fluxo no pico e do ticket médio, ainda não confirmados empiricamente, e a margem "
         "na demanda é estreita: com a mediana das quatro visitas no lugar da média, o valor presente líquido cai "
         "para R$ 45 mil. O plano condiciona o investimento a quatro validações: o aluguel e o orçamento da reforma "
         "nos imóveis dos dez bairros de maior renda, a curva de horários de pico em Salvador, o ticket médio local "
         "e a capacidade de captar clientes."),
    ]),
    ("Experience consumption has gained", [
        ("and to identify the conditions of location, format, price, game library and investment on which that "
         "viability depends, through an evidence-based business plan.",
         "and to identify, through an evidence-based business plan, the conditions of location, format, price, "
         "game library and investment on which that viability depends."),
        ("The model shows financial viability in the likely scenario, which covers operations with a 53% margin "
         "above break-even, but the assumptions behind it have not yet been empirically confirmed. Viability "
         "depends heavily on peak customer flow and on the average ticket. Drops of 22% in flow and of 24% in the "
         "average ticket take net present value to zero, and the demand margin is narrow: at the median of the "
         "four visits, 5.08 people per hour, net present value falls to R$45,000 and, at the mean of the three "
         "quietest visits, 4.73, it turns negative at R$163,000. The plan makes the investment conditional on four "
         "validations: a visit to the listed properties in the ten highest-income neighbourhoods of Salvador, "
         "which confirms the rent and sets the renovation budget; confirmation of the peak-hour curve in Salvador; "
         "confirmation of the local average ticket; and confirmation of the capacity to attract customers.",
         "Viability depends on peak customer flow and on the average ticket, not yet empirically confirmed, and "
         "the demand margin is narrow: at the median of the four visits instead of the mean, net present value "
         "falls to R$45,000. The plan makes the investment conditional on four validations: the rent and the "
         "renovation budget at the listed properties in the ten highest-income neighbourhoods, the peak-hour "
         "curve in Salvador, the local average ticket and the capacity to attract customers."),
    ]),
    # 3.4 e 3.6: reescritas do autor
    ("Cada capítulo do plano usa os dados", [("A regressão do método original não é feita.",
                                              "A regressão do método original não é realizada.")]),
    ("A Resolução do Conselho Nacional de Saúde (CNS) nº 510/2016", [("A contagem direta registra só números agregados",
                                           "A contagem direta registra apenas números agregados")]),
    # sumário executivo (c6)
    ("Em 21 casas, incluída a São Jogue", [
        ("Na própria São Jogue, o gasto declarado é de R$ 83,33 por pessoa, média de apenas três avaliações com o "
         "valor informado (mediana de R$ 90,00): 3% acima da mediana das 21 casas, mas com base pequena demais "
         "para servir de premissa, o que torna a validação do ticket médio local uma condição anterior ao "
         "investimento (seção 10.4).",
         "Na São Jogue, só três avaliações informam o gasto, base pequena demais para servir de premissa; por isso, "
         "a validação do ticket médio local é condição anterior ao investimento (seção 10.4)."),
    ]),
    # 9.5 (reescrita do autor, com c7)
    ("O modelo indica viabilidade financeira nas premissas prováveis", [
        ("R$ 154 mil só com os cinco anos projetados e R$ 220 mil com o encerramento no ano 5 e a recuperação da "
         "caução, do capital de giro e da revenda dos ativos (Tabela 14). Essa viabilidade é do modelo; as "
         "premissas que a sustentam ainda dependem de confirmação empírica.",
         "R$ 154 mil só com os fluxos de caixa dos cinco anos projetados e R$ 220 mil com o encerramento no ano 5 "
         "e a recuperação dos recursos – caução, capital de giro e revenda dos ativos fixos (Tabela 14). As "
         "premissas que sustentam o modelo, no entanto, ainda dependem de confirmação empírica mais extensa."),
        ("o VPL cai para R$ 44,59 mil e, com a média", "o VPL cai para R$ 44,59 mil; com a média"),
    ]),
    # Quadro 10 (c8)
    ("Diferença não significativa nas avaliações (Mann-Whitney", [
        ("Diferença não significativa nas avaliações (Mann-Whitney, p = 0,34 e 0,25), que não basta para afirmar "
         "nem para descartar associação",
         "Diferença não significativa nas avaliações (Mann-Whitney; p de 0,25 para shopping e 0,34 para estação), "
         "insuficiente tanto para afirmar quanto para descartar associação"),
    ]),
]


def substituir_paragrafo(p, novo):
    ts = list(p.iter(q("t")))
    ts[0].text = novo
    ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    for t in ts[1:]:
        t.text = ""


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
    arq = tmp / "word" / "document.xml"
    arvore = etree.parse(str(arq))
    pars = [p for p in arvore.iter(q("p")) if p.getparent().tag != q("p")]
    for inicio, trocas in TROCAS:
        alvo = [p for p in pars if texto(p).startswith(inicio)]
        assert len(alvo) == 1, f"{inicio}: {len(alvo)} parágrafos"
        for velho, novo in trocas:
            trocar(alvo[0], velho, novo)
    ia = [p for p in pars if texto(p).startswith("O trabalho usou inteligência artificial")]
    assert len(ia) == 1
    substituir_paragrafo(ia[0], IA)
    arvore.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp")
    with zipfile.ZipFile(DOCX) as zi, zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            zo.writestr(it, (tmp / it.filename).read_bytes() if it.filename == "word/document.xml" else zi.read(it))
    saida.replace(DOCX)
    shutil.rmtree(tmp)
    print("ok")


if __name__ == "__main__":
    main()
