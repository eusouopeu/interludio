"""
TCC_luderia_v53_alteracoes-parecer.docx, 12/12/2026: cortes pequenos para tirar fins de parágrafo com uma ou duas
palavras na última linha e as páginas finais com uma ou duas linhas (cap. 6, cap. 8 e Apêndice A), medidos no PDF do
LibreOffice. Só se tiram palavras redundantes; nenhum número muda.

Roda depois de editar_v53_versao_orientador.py.

Uso: python3 _src/outros/G4_textos/editar_v53_linhas_curtas.py
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_auditorias import DOCX  # noqa: E402
from editar_v53_quadros_links import ligar_remissoes, q, texto  # noqa: E402
from editar_v53_versao_orientador import limpar_links_vazios, trocar  # noqa: E402

TROCAS = [
    # cap. 1 e 2
    ("Este é o caso das luderias", "das propostas e formatos já existentes no mercado. Este é o caso das luderias.",
     "dos formatos já existentes no mercado, como as luderias."),
    ("reúne os resultados em formato navegável", "reúne os resultados em formato navegável", "mostra os resultados"),
    ("O modelo Kano classifica os atributos de um serviço", "os atributos de um serviço pela", "os atributos pela"),
    ("por último, avaliação é a avaliação", "; por último, avaliação é a avaliação com texto publicada",
     "; e avaliação é a que tem texto, publicada"),
    # cap. 5
    ("fosse da cozinha", "num cenário extremo em que todo o custo de pessoal e de mercadorias",
     "no extremo em que todo o custo de pessoal e mercadorias"),
    ("o que o frequentador valoriza sai das avaliações", "sai das avaliações dos concorrentes (", "sai das avaliações ("),
    ("usa o sub-item de Salvador", "o reajuste de preço da análise financeira usa", "o reajuste de preço do modelo usa"),
    ("A decisão afetada é o plano de divulgação", "(Bloco B1, coletas de 12 e 16 de novembro de 2026)",
     "(Bloco B1, novembro de 2026)"),
    ("Entre eles, a mediana foi de 312 títulos", "Entre eles, a mediana foi de 312 títulos, variando de 59",
     "A mediana deles foi de 312 títulos, de 59"),
    ("A mediana deles foi de 312 títulos", "na Balboa's Hobby Games, em Fortaleza", "na Balboa's, em Fortaleza"),
    ("posicionando Salvador no meio da distribuição", "foi de R$ 41,00, posicionando Salvador no meio",
     ", de R$ 41,00, fica no meio"),
    # cap. 6
    ("depende desse reaproveitamento", "quando o grupo sai antes do fim, a mesa", "quando o grupo sai antes, a mesa"),
    ("depende desse reaproveitamento", "A capacidade do salão calculada na seção ", "A capacidade da seção "),
    ("referências da luderia típica", "de terça a quinta-feira, a taxa", "de terça a quinta, a taxa"),
    ("referências da luderia típica", "nas sextas e nos sábados", "nas sextas e sábados"),
    ("publicou 101 vezes em quatro meses", "medidos de 1º de julho a 1º de novembro de 2026",
     "medidos de julho a novembro de 2026"),
    ("publicou 101 vezes em quatro meses", "e publicou 101 vezes em quatro meses – cerca",
     "e fez 101 posts em quatro meses, cerca"),
    ("o ponto de ruptura da seção 9.5", "O fluxo no pico, lido toda semana, precisa", "O fluxo no pico, semanal, precisa"),
    ("O fluxo no pico, semanal, precisa", "por hora, o ponto de ruptura da seção", "por hora, a ruptura da seção"),
    # cap. 7
    ("é oferecida a quem espera no mesmo turno", "a reserva marca o horário de início, e a mesa liberada é oferecida a",
     "a reserva marca o início, e a mesa liberada passa a"),
    ("para R$ 779,68 mil", ", para R$ 779,68 mil.", "."),
    ("não como tarefa secundária", "é o processo que mais pesa", "é o que mais pesa"),
    ("não como tarefa secundária", "do serviço de mesa principal,", "do serviço de mesa,"),
    ("ou cardápio de contingência", "Quando um gatilho dispara, o sócio-gerente aciona a medida prevista –",
     "Se um gatilho dispara, o sócio-gerente aciona a medida –"),
    ("ou cardápio de contingência", "– ampliação do acervo,", "– ampliar o acervo,"),
    ("os meses que cada etapa ocupa", "cada uma só começa quando a anterior a libera", "cada uma só começa depois da anterior"),
    ("os meses que cada etapa ocupa", "os meses que cada etapa ocupa", "os meses de cada etapa"),
    ("primeiro mês de operação (seção", "aluguel entre o contrato e a abertura, somados", "aluguel antes da abertura, somados"),
    # cap. 8
    ("O formato de microempreendedor individual (MEI)",
     "O formato de microempreendedor individual (MEI) foi excluído pois",
     "O microempreendedor individual (MEI) foi excluído, pois"),
    ("premissa I06 dentro do investimento", "com o valor de R$ 20 mil no provável", "com R$ 20 mil no provável"),
    ("A solicitação de registro do nome da luderia",
     "A solicitação de registro do nome da luderia deverá ser feita no Instituto",
     "O registro do nome da luderia deve ser pedido ao Instituto"),
    ("O registro do nome da luderia deve ser pedido", "e da posterior criação das redes", "e da criação das redes"),
    # cap. 9
    ("Os demonstrativos apresentam a soma de cada ano", "assume-se um fluxo constante até o ano 5",
     "o fluxo fica constante até o ano 5"),
    ("no pessimista (5 pontos) sobe para 14,25%",
     "no cenário otimista (3 pontos), a TMA chega a 12,25%; no pessimista (5 pontos) sobe para 14,25%.",
     "no otimista (3 pontos), é de 12,25%, e no pessimista (5 pontos), de 14,25%."),
    ("Três itens da abertura ficaram sem preço", "Três itens da abertura ficaram sem preço",
     "Três itens ficaram sem preço"),
    ("Três itens ficaram sem preço", "(capas plásticas) das cartas do acervo.", "(capas plásticas) das cartas."),
    ("não vêm do mesmo sorteio", "P10, mediana e P90 são calculados sobre a distribuição",
     "P10, mediana e P90 vêm da distribuição"),
    ("representar parte do movimento normal", "O resultado positivo do provável, portanto, depende",
     "O resultado do provável, portanto, depende"),
    ("representar parte do movimento normal", "representar parte do movimento", "fazer parte do movimento"),
    # cap. 10
    ("interrompe a perda", "se o LAJIDA continua negativo no ano seguinte", "se ele segue negativo no ano seguinte"),
    ("interrompe a perda", "o VPL do pessimista seria", "o VPL pessimista seria"),
    ("não representa mês a mês a persistência", "a persistência operacional de três meses", "a persistência de três meses"),
    # cap. 11
    ("O mesmo roteiro serve a outros negócios de lazer em fase", "O ponto de ruptura do fluxo e do ticket médio vira",
     "A ruptura do fluxo e do ticket médio vira"),
    ("O mesmo roteiro serve a outros negócios de lazer em fase", "negócios de lazer em fase de estruturação", "negócios de lazer em estruturação"),
    # apêndices
    ("A busca inicial pela Google Places API levantou",
     "A busca inicial pela Google Places API levantou 164",
     "A busca inicial pela Google Places API, com 15 termos nas 27 capitais (Quadro A1), levantou 164"),
    ("A busca cruzou 15 termos com as 27 capitais",
     " A busca cruzou 15 termos com as 27 capitais, e só os candidatos das metrópoles entraram no recorte (Quadro A1).",
     ""),
    ("Fonte: elaborado pelo autor, com base no Bloco B1 (Google Places API, setembro a novembro",
     "(Google Places API, setembro a novembro de 2026)", "(Google Places API, set. a nov. 2026)"),
    ("Nota: contagens só dos 164 candidatos",
     "Nota: contagens só dos 164 candidatos do recorte da busca inicial (mais de 100 avaliações) e dos 63 aprovados. Um "
     "estabelecimento pode ser achado por vários termos, então as linhas não somam o total.",
     "Nota: um estabelecimento pode ser achado por vários termos, e as linhas não somam o total."),
    ("Dez aprovados não foram retornados",
     "Dez aprovados não foram retornados por nenhum termo e entraram pelo Acervo de Jogos ou pela segunda rodada de "
     "buscas:", "Dez aprovados vieram do Acervo de Jogos ou da segunda rodada, e não de um termo:"),
    ("puxada pela Bodogami", "A média simples das casas seria", "A média simples seria"),
    ("na Paralela (Tabela B1)", "Um aplicativo para Android, desenvolvido para o trabalho,",
     "Um aplicativo Android, feito para o trabalho,"),
    ("na Paralela (Tabela B1)", "proporção das mesas ocupadas, calculada minuto a minuto,",
     "proporção de mesas ocupadas, minuto a minuto,"),
    ("As siglas entre parênteses identificam", "Esses códigos não constituem uma", "Esses códigos não são uma"),
    ("As siglas entre parênteses identificam", "As siglas entre parênteses identificam as premissas do modelo financeiro",
     "As siglas entre parênteses são as premissas do modelo"),
    ("aparecem separadas no plano operacional", "os totais multiplicam os custos individuais pela quantidade de",
     "os totais multiplicam o custo individual pelo número de"),
    ("aparecem separadas no plano operacional", "está incluída no DAS", "está no DAS"),
]

# segunda passada (python3 ... --segunda): cap. 8 ainda terminava com 2 linhas; um fim de uma palavra no cap. 11
TROCAS_2 = [
    ("dependem das escolhas deste capítulo", "Por isso, eles moldam o negócio", "Eles moldam o negócio"),
    ("dependem das escolhas deste capítulo", "a carga tributária da análise financeira dependem",
     "a carga tributária dependem"),
    ("constatou-se que o Simples custa", "Na projeção financeira realizada, constatou-se que o Simples",
     "Na projeção, o Simples"),
    ("Na projeção, o Simples", "(R$ 818 mil), passa", "(R$ 818 mil) passa"),
    ("Na projeção, o Simples", "ela está dentro do Documento", "ela está no Documento"),
    ("diretamente ao consumidor final", "que vende seus serviços e produtos diretamente ao consumidor final",
     "que vende direto ao consumidor final"),
    ("que vende direto ao consumidor final", "no ano maduro, calculada pela tabela", "no ano maduro, pela tabela"),
    ("emissão por anexo funcionem", "a mesma escolha da São Jogue, que usa esse código como principal no CNPJ",
     "como a São Jogue, que usa esse código como principal"),
    ("emissão por anexo funcionem",
     "O código 5611-2/05 foi descartado (bar com entretenimento), pois a CONCLA define o entretenimento dessa subclasse",
     "O código 5611-2/05 (bar com entretenimento) foi descartado, pois a CONCLA define esse entretenimento"),
    ("emissão por anexo funcionem", "para que o cadastro e a emissão por anexo funcionem",
     "para o cadastro e a emissão por anexo"),
    ("O mesmo roteiro serve a outros negócios de lazer",
     "o resultado é apresentado como um conjunto de condições, que podem ser verificadas e ajustadas separadamente",
     "o resultado é um conjunto de condições, verificáveis e ajustáveis separadamente"),
]


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    lista = TROCAS_2 if "--segunda" in sys.argv else TROCAS
    for chave, velho, novo in lista:
        ps = [p for p in corpo.iter(q("p")) if chave in texto(p)]
        assert len(ps) == 1, (chave, len(ps))
        trocar(ps[0], velho, novo)
    limpar_links_vazios(corpo)
    marcadores = {b.get(q("name")) for b in corpo.iter(q("bookmarkStart"))}
    feitos, _ = ligar_remissoes(corpo, marcadores)
    print("remissões religadas:", sorted(set(feitos)))
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("ok:", len(lista), "cortes")


if __name__ == "__main__":
    main()
