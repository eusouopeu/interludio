"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho, arquivo de trabalho), 12/12/2026:
- auditorias do autor no Notion: Google Maps básico (63 casas) e Instagram perfis (61 perfis) completas;
  104 das 200 avaliações da 2A conferidas. Texto novo em vermelho no 3.2.1, 3.2.2, 3.3 (uso de IA),
  Quadro 4 e Quadro 5; remissão do 3.2.2 corrigida de "seção 3.3" para "seção 3.6" (limitações);
- comentários do autor: 8.1 (reforma tributária) revisado; Quadro 17 com zebrado cinza de novo,
  reiniciado em cada linha de grupo; frase da "necessidade máxima de caixa" reescrita; os três
  comentários saem do arquivo.

Contagens lidas dos bancos 1A Maps (básico), 1A Instagram (perfis) e 2A Avaliações em 12/12/2026.

Uso: python3 _src/outros/G4_textos/editar_v53_auditorias.py
"""
import copy
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_comentarios_autor import q, texto  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v53_alteracoes-parecer.docx"
VERMELHO = "FF0000"
ZEBRA = "F3F4F6"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

# (início do parágrafo, trecho antigo, trecho novo); o novo sai em vermelho
TROCAS = [
    ("De cada concorrente, são registrados",
     "a até 1.000 m de cada concorrente.",
     "a até 1.000 m de cada concorrente. Em 12 de dezembro de 2026, o autor conferiu à mão, contra a página, a "
     "nota média, o número de avaliações e o endereço das 63 casas no Google Maps e o perfil, os seguidores, os "
     "posts e a bio dos 61 perfis do Instagram (Quadro 4). Todas as notas médias ficaram na faixa de 5% em torno "
     "do valor coletado, e todos os perfis eram da própria casa. Os números fora da faixa – avaliações em 4 casas, "
     "seguidores e posts em 3 perfis cada – ficaram, salvo os posts de um perfil, acima do teto, efeito do "
     "crescimento das contas entre a coleta de novembro e a conferência, e não de erro de leitura. Dos endereços, "
     "60 conferem, 2 omitem o setor de Brasília (Asa Sul) e 1 traz outro bairro de São Paulo, sem efeito sobre a "
     "metrópole atribuída."),
    ("O trabalho usou inteligência artificial em quatro frentes",
     "As coletas, inclusive a do B2, também são auditadas por amostras aleatórias estratificadas, de semente fixa, "
     "conferidas à mão contra a fonte original – Google Maps, Instagram, cardápios e sites (Quadro 4).",
     "As coletas também são conferidas à mão contra a fonte original – no B1, todas as casas no Google Maps e todos "
     "os perfis do Instagram; no B2, uma amostra aleatória estratificada, de semente fixa (Quadro 4)."),
    ("Amostra de auditoria sorteada (conferência pendente)",
     "Amostra de auditoria sorteada (conferência pendente)",
     "Conferência manual das 63 casas no Google Maps e dos 61 perfis do Instagram; 104 de 200 avaliações sorteadas "
     "conferidas"),
    ("Recodificação cega (kappa de 0,84); conferência do script pendente",
     "conferência do script pendente",
     "conferência do script em 104 de 200 avaliações sorteadas, sem divergência nas 101 encontradas"),
    # comentário 0 (9.1): concordância (da CBS, de o início), repetição de "vantagem" e quem aproveita o crédito
    ("A carga do Simples Nacional entra na análise financeira",
     "Apesar do início do período de transição de cobrança do IBS e do CBS – que substituirão PIS, Cofins, ICMS e "
     "ISS – estar previsto para 2027,",
     "Apesar de o período de transição para a cobrança do IBS e da CBS – que substituirão PIS, Cofins, ICMS e ISS – "
     "começar em 2027,"),
    ("A carga do Simples Nacional entra na análise financeira",
     "por entender que a principal vantagem de recolhê-los por fora – o aproveitamento do crédito – não traz "
     "vantagem a uma luderia – que fornece seus serviços e produtos diretamente ao consumidor final.",
     "porque a principal vantagem de recolhê-los por fora – o crédito aproveitado pelo cliente empresarial – não "
     "se aplica a uma luderia, que vende seus serviços e produtos diretamente ao consumidor final."),
    # comentário 2 (9.x): o que é "necessidade máxima de caixa"
    ("No cenário provável, o caixa acumulado da operação",
     "a necessidade máxima de caixa é o próprio investimento, sem aporte adicional.",
     "esse déficit é a necessidade máxima de caixa e cabe no capital de giro já incluído no investimento, sem aporte adicional do sócio."),
]


# 3.2.2: a frase antiga ficava dentro de um link para a 3.3 (que não é a de limitações) e sem link para a 10.4;
# o fim do parágrafo é refeito em runs vermelhos, com links para a 3.6 e a 10.4
B2_PARTES = [
    (None, ". A conferência do script na página usa uma amostra de 200 avaliações, sorteada com semente fixa e "
           "estratificada por estabelecimento, das quais 104 foram conferidas à mão até 12 de dezembro de 2026. Nas "
           "101 encontradas, texto, nota, gasto por pessoa e notas por aspecto conferem com a página; uma avaliação "
           "não foi encontrada, e duas aparecem traduzidas, o que impede comparar o texto. As 96 restantes ficam como "
           "limitação (seção "),
    ("_Secao_3_6", "3.6"),
    (None, "), e a auditoria manual das curvas de horários de pico usadas nas horas de pico equivalentes (R02 e R03), "
           "também como verificação anterior ao investimento (seção "),
    ("_Secao_10_4", "10.4"),
    (None, ")."),
]


def refazer_fim_b2(corpo):
    p = paragrafo(corpo, "O Bloco B2 abrange as 1.628 avaliações")
    filhos = list(p)
    k = next(i for i, e in enumerate(filhos) if e.tag == q("hyperlink") and e.get(q("anchor")) == "_Secao_3_3")
    link_f = filhos[k - 1]
    assert link_f.get(q("anchor")) == "_Apendice_F"
    r_modelo = next(e for e in filhos if e.tag == q("r") and e.find(q("t")) is not None)
    for e in filhos[k:]:
        if e.tag in (q("r"), q("hyperlink")):
            p.remove(e)
    ancora = link_f
    for alvo, txt in B2_PARTES:
        r = copy.deepcopy(link_f.find(q("r")) if alvo else r_modelo)
        for t2 in r.findall(q("t"))[1:]:
            r.remove(t2)
        r.find(q("t")).text = txt
        r.find(q("t")).set(XML_SPACE, "preserve")
        pintar(r)
        if alvo:
            h = copy.deepcopy(link_f)
            for e in list(h):
                h.remove(e)
            h.set(q("anchor"), alvo)
            h.append(r)
            r = h
        ancora.addnext(r)
        ancora = r


def pintar(r):
    rpr = r.find(q("rPr"))
    if rpr is None:
        rpr = etree.SubElement(r, q("rPr"))
        r.remove(rpr)
        r.insert(0, rpr)
    cor = rpr.find(q("color"))
    if cor is None:
        cor = etree.SubElement(rpr, q("color"))
    cor.set(q("val"), VERMELHO)
    for a in list(cor.attrib):
        if a != q("val"):
            del cor.attrib[a]


def trocar_vermelho(p, velho, novo):
    """Troca `velho` por `novo` no parágrafo; `novo` vai num run próprio, em vermelho, no lugar do 1º run tocado."""
    nos = [t for t in p.iter(q("t"))]
    s = "".join(t.text or "" for t in nos)
    i = s.find(velho)
    assert i >= 0 and s.count(velho) == 1, velho[:60]
    fim, pos, primeiro = i + len(velho), 0, True
    for t in nos:
        a, b = pos, pos + len(t.text or "")
        pos = b
        if b <= i or a >= fim:
            continue
        txt = t.text or ""
        ini, fi = max(i - a, 0), min(fim - a, len(txt))
        r = t.getparent()
        if primeiro:
            antes, depois = txt[:ini], txt[fi:]
            t.text = antes
            t.set(XML_SPACE, "preserve")
            r_novo = copy.deepcopy(r)
            for t2 in r_novo.findall(q("t"))[1:]:
                r_novo.remove(t2)
            r_novo.find(q("t")).text = novo
            r_novo.find(q("t")).set(XML_SPACE, "preserve")
            pintar(r_novo)
            r.addnext(r_novo)
            if depois:
                r_dep = copy.deepcopy(r)
                for t2 in r_dep.findall(q("t"))[1:]:
                    r_dep.remove(t2)
                r_dep.find(q("t")).text = depois
                r_dep.find(q("t")).set(XML_SPACE, "preserve")
                r_novo.addnext(r_dep)
            primeiro = False
        else:
            t.text = txt[:ini] + txt[fi:]
            t.set(XML_SPACE, "preserve")


def paragrafo(corpo, inicio):
    ps = [p for p in corpo.iter(q("p")) if texto(p).startswith(inicio)]
    assert len(ps) == 1, (inicio, len(ps))
    return ps[0]


def zebrar_quadro17(corpo):
    els = list(corpo)
    tb = next(els[k + 1] for k, e in enumerate(els) if e.tag == q("p") and texto(e).startswith("Quadro 17 –")
              and els[k + 1].tag == q("tbl"))
    n = 0
    for tr in tb.findall(q("tr"))[1:]:
        tcs = tr.findall(q("tc"))
        if len(tcs) == 1:  # linha de grupo: o zebrado recomeça em branco
            n = 0
            continue
        cor = "FFFFFF" if n % 2 == 0 else ZEBRA
        for tc in tcs:
            shd = tc.find(q("tcPr")).find(q("shd"))
            shd.set(q("fill"), cor)
        n += 1


def tirar_comentarios(corpo):
    for tag in ("commentRangeStart", "commentRangeEnd"):
        for e in list(corpo.iter(q(tag))):
            e.getparent().remove(e)
    for ref in list(corpo.iter(q("commentReference"))):
        r = ref.getparent()
        r.getparent().remove(r)


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    for inicio, velho, novo in TROCAS:
        trocar_vermelho(paragrafo(corpo, inicio), velho, novo)
    refazer_fim_b2(corpo)
    zebrar_quadro17(corpo)
    tirar_comentarios(corpo)
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    # comentários resolvidos: comments.xml fica vazio (as relações continuam válidas)
    com = tmp / "word" / "comments.xml"
    if com.exists():
        c = etree.parse(str(com))
        for cm in list(c.getroot()):
            c.getroot().remove(cm)
        c.write(str(com), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("ok:", DOCX.name)


if __name__ == "__main__":
    main()
