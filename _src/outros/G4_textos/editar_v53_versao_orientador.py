"""
TCC_luderia_v53_alteracoes-parecer.docx, 12/12/2026: versão para o orientador.

Parte do arquivo salvo pelo autor às 11h44 (larguras de colunas e reescritas do 11.3 preservadas) e:
- auditoria 2A: o autor achou mais duas avaliações (Game Of Boards e LudoCafé), antes dadas como só traduzidas:
  197 encontradas sem divergência, gasto em 47 e notas por aspecto em 78; 3 não encontradas (60 Minutos; Gruta BSB
  e Ludoteca BGC, só traduzidas);
- trechos em laranja dos caps. 9 a 11 e dos apêndices: retirados quando o sentido não muda, senão reescritos;
- inconsistências no que o parecer pediu: 10.2 com três VPL "sem valor residual" (fica o da Tabela 14), nota da
  Tabela 13 que remetia à Tabela 14 por um valor que ela não traz, 11.1 com "duas validações" (são quatro), 10.3 com
  "três premissas decidem" (duas zeram o VPL), 10.3 remetendo à 11.3 (é a 3.6);
- comentário do autor no último parágrafo do 11.3 ("Melhore") atendido e apagado;
- vermelho (FF0000) e laranja (FF8C00) passam para o preto do texto (000000).

Uso: python3 _src/outros/G4_textos/editar_v53_versao_orientador.py
"""
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_auditorias import DOCX, XML_SPACE  # noqa: E402
from editar_v53_quadros_links import ligar_remissoes, q, texto, tirar_comentarios  # noqa: E402

# (trecho que identifica o parágrafo, texto antigo, texto novo), aplicados em ordem
TROCAS = [
    # auditoria 2A
    ("O Bloco B2 abrange",
     "Nas 195 encontradas no idioma original, texto e nota conferem com a página, assim como o gasto por pessoa e as "
     "notas por aspecto nas avaliações em que a coleta os trouxe (46 e 77). Uma avaliação não foi encontrada, e quatro "
     "aparecem traduzidas pelo Google, o que impede comparar o texto.",
     "Nas 197 encontradas, texto e nota conferem com a página, assim como o gasto por pessoa e as notas por aspecto "
     "nas avaliações em que a coleta os trouxe (47 e 78). Três não foram encontradas: uma não aparece mais na página, "
     "e duas só aparecem traduzidas pelo Google, o que impede comparar o texto."),
    ("Recodificação cega (kappa de 0,79", "sem divergência nas 195 encontradas", "sem divergência nas 197 encontradas"),
    # cap. 9
    ("Para o fluxo no pico (R01)", "(79% a mais do que a média)", "(179% do provável)"),
    ("O custo das mercadorias vendidas (CMV)",
     "O custo das mercadorias vendidas (CMV), dos ingredientes e das bebidas que a casa revende, vem",
     "O custo das mercadorias vendidas (CMV) – os ingredientes e as bebidas que a casa revende – vem"),
    ("O spread sai da taxa", "O spread sai da taxa, e o risco-país entra uma só vez, no prêmio",
     "Para que o risco-país não entre duas vezes, esse spread é descontado da taxa, e o risco entra só no prêmio"),
    ("foi de 3,89% em 2019", "foi de 3,89% em 2019 a 7,62% em 2026, ano em que a Selic meta está em 13,75%",
     "variou de 3,89%, em 2019, a 7,62%, em 2026, com a Selic meta em 13,75%"),
    ("de R$ 11 mil a R$ 25 mil", " – de R$ 11 mil a R$ 25 mil nos cenários pessimista e otimista, respectivamente.",
     ", de R$ 11 mil no otimista a R$ 25 mil no pessimista."),
    ("O custo de oportunidade dela",
     "O custo de oportunidade dela também é baixo, uma vez que a principal vantagem da dívida",
     "Abrir mão da dívida também custa pouco, uma vez que a principal vantagem dela"),
    ("Os custos se dividem em dois tipos", " por mês com condomínio e IPTU, porque a área comporta as 8 mesas.",
     " por mês com condomínio e IPTU."),
    ("Os custos se dividem em dois tipos", "com remuneração de R$ 5,71 mil", "com remuneração somada de R$ 5,71 mil por mês"),
    ("Os custos se dividem em dois tipos",
     " O A&B é a maior receita, com 74,08%, porque a taxa de entrada, de R$ 20,11 por pessoa na média da semana, é "
     "cerca de um quarto do ticket médio.", ""),
    ("No ano 5 entra o valor residual", ", já que a luderia não fecha no ano 6.", "."),
    ("VPL sem valor residual = encerramento no ano 5", "sem a revenda dos ativos (Tabela 14).",
     "sem a revenda dos ativos, que a Tabela 14 inclui no segundo horizonte."),
    ("A faixa do Monte Carlo inclui",
     " A faixa do Monte Carlo inclui resultados negativos, o que torna demanda, ticket médio e aluguel determinantes "
     "para a decisão.", ""),
    ("examina esses limites", "esses limites.", "a faixa do Monte Carlo, que inclui resultados negativos."),
    ("As três seguintes, com efeito", " A TMA (M01) vem logo depois, com R$ 189 mil.", ""),
    ("ambas afetam a taxa de entrada", "; ambas afetam a taxa de entrada e a receita de A&B.", "."),
    ("abaixo dos 26,80% do consumo", "abaixo dos 26,80% do consumo de mercadorias no setor",
     "abaixo dos 26,80% do consumo de mercadorias no setor em 2024"),
    # cap. 10
    ("O capítulo parte do diagnóstico SWOT", "no plano de contingência e nos gatilhos de expansão e de contingência",
     "nos planos de expansão e de contingência"),
    ("A receita mensal madura (R$ 68,20 mil) cobre", " – 3,90 vezes a TMA, de 13,25%", ", acima da TMA de 13,25%"),
    ("A receita mensal madura (R$ 68,20 mil) cobre",
     " Mesmo sem o valor residual, o VPL segue positivo (R$ 201 mil), com TIR de 29,37% (Tabela 13), e fica em "
     "R$ 154 mil", " Mesmo sem o valor residual, o VPL segue positivo: R$ 154 mil"),
    ("A receita mensal madura (R$ 68,20 mil) cobre", " e em R$ 220 mil com o encerramento",
     " e R$ 220 mil com o encerramento"),
    ("A receita mensal madura (R$ 68,20 mil) cobre",
     " A faixa da simulação conjunta e suas hipóteses são apresentadas uma única vez na seção 9.5.", ""),
    ("Três premissas decidem a viabilidade",
     "Três premissas decidem a viabilidade: o fluxo no pico, o ticket médio e o aluguel",
     "No tornado, só o fluxo no pico e o ticket médio tornam o VPL negativo dentro da faixa testada; o aluguel, o "
     "terceiro, só o faria acima do 3º quartil dos anúncios"),
    ("O investimento depende de quatro validações", "confirmarem as premissas na altura do provável",
     "confirmarem valores próximos aos do cenário provável"),
    ("Abrir o acervo e a equipe em momentos distintos", "Abrir o acervo e a equipe em momentos distintos",
     "Ampliar o acervo e a equipe em etapas"),
    ("dá cobertura ao salão na capacidade prevista", " e dá cobertura ao salão na capacidade prevista", ""),
    # cap. 11
    ("e essa viabilidade é do modelo", ", e essa viabilidade é do modelo: as premissas", ", e as premissas"),
    ("Esse fluxo dimensionou a estrutura",
     "Esse fluxo dimensionou a estrutura operacional e jurídica (iv): 8 mesas, 3 empregados e o sócio, numa "
     "sociedade limitada unipessoal enquadrada no Simples Nacional.",
     "Esse fluxo dimensionou a estrutura operacional (iv) – 8 mesas, 3 empregados e o sócio –, e a forma jurídica "
     "escolhida é a sociedade limitada unipessoal, enquadrada no Simples Nacional."),
    ("testou cinco premissas críticas", "testou cinco premissas críticas, e apenas duas",
     "identificou cinco premissas críticas, das quais apenas duas"),
    ("condicionam o investimento a duas validações", "a duas validações prévias", "a quatro validações prévias"),
    ("inviável de ser realizada", "inviável de ser realizada por", "inviável para"),
    ("Antes de investir, é desejável realizar", "é desejável realizar as validações", "convém fazer as validações"),
    ("Antes de investir, convém fazer",
     " – as visitas aos imóveis anunciados, a mensuração do fluxo nos dias comuns e do ticket médio local, e a "
     "verificação da capacidade de captar clientes – para reduzir a incerteza das premissas e deslocar a análise da "
     "viabilidade do projeto para o plano empírico.",
     " – a visita aos imóveis anunciados, a medição do fluxo nos dias comuns e do ticket médio local e o teste da "
     "capacidade de captar clientes – para reduzir a incerteza das premissas e levar a análise de viabilidade do "
     "modelo para o plano empírico."),
    ("Antes de investir, convém fazer",
     "Deixa-se para estudos futuros a hipótese de um público potencial ainda não alcançado pelas luderias atualmente "
     "– de outras faixas etárias e/ou perfis psicográficos.",
     "Fica para estudos futuros a hipótese de um público que as luderias ainda não alcançam, de outras faixas etárias "
     "ou de outros perfis psicográficos."),
    # apêndices
    ("somou candidatos e a região",
     "Uma segunda rodada de buscas somou candidatos e a região metropolitana de Campinas",
     "Uma segunda rodada de buscas trouxe novos candidatos e incluiu a região metropolitana de Campinas"),
    ("A busca cruzou 15 termos com 27 capitais", "A busca cruzou 15 termos com 27 capitais (",
     "A busca cruzou 15 termos com as 27 capitais, e só os candidatos das metrópoles entraram no recorte ("),
    ("Dez aprovados não foram retornados",
     ": 60 Minutos Escape, Hamburgueria e Boardgames, CHQ Jogos, Cheio de Fome - Vila da Penha, Covil Game Bar SBC, "
     "Espaço 162 - Meu Karaokê Box, Metropoly Bar, Muito Geek | TCG • Board Games • Fliperama, Nergeek, Reduto, Toca "
     "do Rato - Pizzaria e Jogos de Tabuleiro.",
     ": 60 Minutos Escape, Hamburgueria e Boardgames; CHQ Jogos; Cheio de Fome; Covil Game Bar SBC; Espaço 162; "
     "Metropoly Bar; Muito Geek; Nergeek; Reduto; e Toca do Rato."),
    ("O observador fica sentado", "O observador fica sentado a uma mesa como cliente, e essa mesa sai dos",
     "O observador ficou sentado a uma mesa como cliente, e essa mesa saiu dos"),
    ("Os códigos não constituem uma escala", " (Quadro D1).", "."),
    ("Os códigos não constituem uma escala", "e à seção em que ela é detalhada.",
     "e à seção em que ela é detalhada (Quadro D1)."),
    ("Os códigos não constituem uma escala", "Os códigos não constituem", "Esses códigos não constituem"),
    ("Esses códigos não constituem", "Os códigos entre parênteses são as premissas",
     "As siglas entre parênteses identificam as premissas"),
    ("que a Figura E1 abre no celular", "que a Figura E1 abre no celular", "acessível pelo QR code da Figura E1"),
    ("O kappa de Cohen agrupa os temas",
     "O kappa de Cohen agrupa os temas: cada avaliação, tema e polaridade é uma unidade.",
     "No kappa de Cohen, cada combinação de avaliação, tema e polaridade conta como uma unidade."),
    ("sem código herdado da grade", "sem código herdado da grade", "que ainda não tinham código"),
    ("que só limitam o salão", "que só limitam o salão", "que só limitam a capacidade do salão"),
]


def trocar(p, velho, novo):
    """Troca `velho` por `novo`; o novo fica no 1º run tocado (com a formatação dele), fora de hyperlink."""
    nos = list(p.iter(q("t")))
    s = "".join(t.text or "" for t in nos)
    i = s.find(velho)
    assert i >= 0 and s.count(velho) == 1, (velho[:70], s.count(velho))
    fim, pos, primeiro = i + len(velho), 0, True
    for t in nos:
        a, b = pos, pos + len(t.text or "")
        pos = b
        if b <= i or a >= fim:
            continue
        txt = t.text or ""
        ini, fi = max(i - a, 0), min(fim - a, len(txt))
        if primeiro:
            assert not any(x.tag == q("hyperlink") for x in t.iterancestors()) or not novo, velho[:50]
            t.text = txt[:ini] + novo + txt[fi:]
            primeiro = False
        else:
            t.text = txt[:ini] + txt[fi:]
        t.set(XML_SPACE, "preserve")


def ajustar_link_secao(corpo):
    """10.3: a limitação do fluxo dos dias comuns está na seção 3.6, não na 11.3."""
    p = next(p for p in corpo.iter(q("p")) if "sem contagem própria em Salvador (seção" in texto(p))
    h = [h for h in p.iter(q("hyperlink")) if h.get(q("anchor")) == "_Secao_11_3"]
    assert len(h) == 1
    h[0].set(q("anchor"), "_Secao_3_6")
    ts = list(h[0].iter(q("t")))
    ts[0].text = "3.6"
    for t in ts[1:]:
        t.text = ""


def desembrulhar_links(corpo):
    """Links internos (seção, apêndice) que envolvem texto corrido além do número: os runs saem do link."""
    n = 0
    for h in list(corpo.iter(q("hyperlink"))):
        anc = h.get(q("anchor")) or ""
        if not anc.startswith(("_Secao", "_Apendice")):
            continue
        t = texto(h).strip()
        if re.fullmatch(r"(seç(ão|ões) |caps?\. |Apêndices? )?([\d.]+|[A-I])", t):
            continue
        pai, pos = h.getparent(), h.getparent().index(h)
        for k, filho in enumerate(list(h)):
            pai.insert(pos + k, filho)
        pai.remove(h)
        n += 1
    return n


def limpar_links_vazios(corpo):
    n = 0
    for h in list(corpo.iter(q("hyperlink"))):
        if not texto(h):
            h.getparent().remove(h)
            n += 1
    return n


def cor_padrao(raiz):
    n = 0
    for c in raiz.iter(q("color")):
        if (c.get(q("val")) or "").upper() in ("FF0000", "FF8C00"):
            c.set(q("val"), "000000")
            n += 1
    return n


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    arq_com = tmp / "word" / "comments.xml"
    com_arv = etree.parse(str(arq_com)) if arq_com.exists() else None

    soltos = desembrulhar_links(corpo)
    for chave, velho, novo in TROCAS:
        ps = [p for p in corpo.iter(q("p")) if chave in texto(p)]
        assert len(ps) == 1, (chave, len(ps))
        trocar(ps[0], velho, novo)
    ajustar_link_secao(corpo)
    vazios = limpar_links_vazios(corpo)
    marcadores = {b.get(q("name")) for b in corpo.iter(q("bookmarkStart"))}
    feitos, _ = ligar_remissoes(corpo, marcadores)
    tirar_comentarios(corpo, com_arv.getroot() if com_arv is not None else None)
    cores = cor_padrao(arv.getroot())

    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    if com_arv is not None:
        com_arv.write(str(arq_com), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print(f"ok: {len(TROCAS)} trocas | links desembrulhados: {soltos} | links vazios removidos: {vazios} | remissões religadas: {sorted(set(feitos))} "
          f"| cores para preto: {cores}")


if __name__ == "__main__":
    main()
