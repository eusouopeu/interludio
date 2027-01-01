"""
TCC_luderia_v53.docx, 12/12/2026, a pedido do autor (cópia em vermelho, segunda rodada):
- reescritas do autor no cap. 8 (8.1 tipo societário, 8.2 prazo legal, 8.3 registro da marca), com
  ajustes de concordância;
- 9.1: a reforma tributária não altera o enquadramento no Simples Nacional (comentário do autor);
- Quadro 17: obrigações agrupadas por âmbito, não por órgão; o órgão fica entre parênteses na obrigação;
- Quadro 15: marca registrada antes do lançamento da marca, como no 8.3;
- Gráfico 1 trocado pelo PNG de resolução cheia e compressão automática de imagens desligada no Word.

Uso: python3 _src/outros/G4_textos/editar_v53_quadro17_ambito.py
"""
import copy
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_comentarios_autor import DOCX, q, texto, trocar  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]
GRAFICO1 = RAIZ / "textos-tcc" / "graficos" / "5-3_ipca_alimentacao_fora.png"

PARAGRAFOS = [
    ("A natureza jurídica da luderia será",
     "A natureza jurídica da luderia será a de sociedade limitada unipessoal, por ter apenas um sócio. Optou-se pela "
     "sociedade limitada porque, diferentemente do empresário individual, ela separa o patrimônio da empresa do "
     "pessoal e restringe a responsabilidade do sócio ao valor das suas quotas (Brasil, 2002, art. 1.052). O formato "
     "de microempreendedor individual (MEI) foi excluído pois não comporta a receita projetada nem o quadro de 3 "
     "empregados ("),  # as citações seguintes são hyperlinks e ficam como estão
]
TROCAS = [
    ("O contrato de locação deve ter prazo escrito de 5 anos. O prazo coincide",
     "O prazo coincide", "O prazo legal coincide"),
    ("O nome da luderia deverá ser registrado no Instituto",
     "O nome da luderia deverá ser registrado no Instituto Nacional da Propriedade Industrial (INPI) antes da reforma "
     "da fachada e da criação das redes sociais.",
     "A solicitação de registro do nome da luderia deverá ser feita no Instituto Nacional da Propriedade Industrial "
     "(INPI) antes do lançamento da marca e da posterior criação das redes sociais."),
    ("A carga do Simples Nacional entra na análise financeira",
     "A reforma tributária do consumo (Brasil, 2023, 2025) mantém o Simples Nacional como regime do plano, porque a "
     "empresa optante pode continuar a recolher o IBS e a CBS dentro do DAS.",
     "A reforma tributária do consumo, que substitui PIS, Cofins, ICMS e ISS pelo IBS e pela CBS – com a cobrança "
     "efetiva prevista a partir de 2027 –, não altera as regras de enquadramento no Simples Nacional (Brasil, 2023, "
     "2025). Por simplicidade, o plano mantém o regime, em que o IBS e a CBS continuam recolhidos dentro do DAS; a "
     "opção de recolhê-los por fora, que permite ao cliente empresarial tomar crédito, não traz vantagem a uma "
     "luderia que vende ao consumidor final."),
    ("A abertura e a operação dependem inicialmente de catorze obrigações",
     "agrupadas no Quadro 17 pelo órgão responsável.",
     "agrupadas no Quadro 17 por âmbito, com o órgão responsável indicado em cada uma."),
    ("Registrar a marca no INPI, classes 41 e 43, antes da fachada",
     "antes da fachada e das redes sociais", "antes do lançamento da marca e das redes sociais"),
]
# âmbito → [(início do texto da obrigação, órgão)]
AMBITOS = [
    ("Registro e tributação", [("Registro da empresa e CNPJ", "JUCEB e Receita Federal, pela Redesim"),
                               ("Nota fiscal ao consumidor", "Sefaz-BA")]),
    ("Imóvel e instalações", [("Viabilidade de localização", "Prefeitura, Sedur"),
                              ("Requisitos da obra", "Prefeitura, Sedur"),
                              ("Requisitos de acessibilidade", "Prefeitura, Sedur"),
                              ("Licença para som ambiente", "Prefeitura, Sedur"),
                              ("Auto de Vistoria do Corpo de Bombeiros", "CBMBA")]),
    ("Alimentos e bebidas", [("Licença sanitária", "Vigilância sanitária municipal"),
                             ("Venda de bebida alcoólica", "sem licença própria")]),
    ("Quadro de pessoal", [("Jornada e remuneração", "MTE"), ("Saúde e segurança do trabalho", "MTE")]),
    ("Direito do consumidor", [("Defesa do consumidor", "Procon-BA"), ("Dados de clientes", "ANPD")]),
    ("Direitos autorais", [("Música ambiente", "ECAD")]),
]


def paragrafo_unico(corpo, inicio):
    ps = [p for p in corpo.iter(q("p")) if texto(p).startswith(inicio)]
    assert len(ps) == 1, (inicio, len(ps))
    return ps[0]


def substituir_paragrafo(p, novo):
    """Troca o texto dos runs anteriores ao primeiro hyperlink (citações com link ficam intactas)."""
    filhos = list(p)
    fim = next((i for i, c in enumerate(filhos) if c.tag == q("hyperlink")), len(filhos))
    runs = [c for c in filhos[:fim] if c.tag == q("r")]
    for r in runs[1:]:
        p.remove(r)
    ts = runs[0].findall(q("t"))
    for t in ts[1:]:
        runs[0].remove(t)
    ts[0].text = novo


def por_texto(tc, valor):
    p = tc.find(q("p"))
    runs = p.findall(q("r"))
    for r in runs[1:]:
        p.remove(r)
    ts = runs[0].findall(q("t"))
    for t in ts[1:]:
        runs[0].remove(t)
    ts[0].text = valor


def quadro17(corpo):
    els = list(corpo)
    i = next(k for k, e in enumerate(els) if e.tag == q("p") and texto(e).startswith("Quadro 17 –")
             and els[k + 1].tag == q("tbl"))
    tb = els[i + 1]
    trs = tb.findall(q("tr"))
    grupos = [tr for tr in trs[1:] if len(tr.findall(q("tc"))) == 1]
    linhas = [tr for tr in trs[1:] if len(tr.findall(q("tc"))) == 3]
    assert len(linhas) == 14, len(linhas)
    bordas_meio = [copy.deepcopy(tc.find(q("tcPr")).find(q("tcBorders"))) for tc in linhas[0].findall(q("tc"))]
    bordas_fim = [copy.deepcopy(tc.find(q("tcPr")).find(q("tcBorders"))) for tc in linhas[-1].findall(q("tc"))]
    modelo_grupo = copy.deepcopy(grupos[0])
    for tr in trs[1:]:
        tb.remove(tr)
    usadas = set()
    nova = []
    for ambito, itens in AMBITOS:
        g = copy.deepcopy(modelo_grupo)
        por_texto(g.find(q("tc")), ambito)
        nova.append(g)
        for inicio, orgao in itens:
            achadas = [tr for tr in linhas if texto(tr.findall(q("tc"))[0]).startswith(inicio)]
            assert len(achadas) == 1, inicio
            tr = achadas[0]
            usadas.add(id(tr))
            tc0 = tr.findall(q("tc"))[0]
            r = tc0.find(q("p")).findall(q("r"))[-1]
            t = r.findall(q("t"))[-1]
            t.text = (t.text or "") + f" ({orgao})"
            nova.append(tr)
    assert len(usadas) == 14
    for tr in nova:
        tb.append(tr)
    ultimas = [tr for tr in nova if len(tr.findall(q("tc"))) == 3]
    for tr in ultimas:
        bs = bordas_fim if tr is nova[-1] else bordas_meio
        for tc, b in zip(tr.findall(q("tc")), bs):
            pr = tc.find(q("tcPr"))
            pr.replace(pr.find(q("tcBorders")), copy.deepcopy(b))


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    for inicio, novo in PARAGRAFOS:
        substituir_paragrafo(paragrafo_unico(corpo, inicio), novo)
    for inicio, velho, novo in TROCAS:
        trocar(paragrafo_unico(corpo, inicio), velho, novo)
    quadro17(corpo)
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    # configurações: não comprimir imagens ao salvar
    cfg = tmp / "word" / "settings.xml"
    sarv = etree.parse(str(cfg))
    if sarv.getroot().find(q("doNotAutoCompressPictures")) is None:
        # ordem do esquema: antes de forceUpgrade ... listSeparator e das extensões w14/w15
        depois = {"forceUpgrade", "captions", "readModeInkLockDown", "smartTagType", "schemaLibrary",
                  "shapeDefaults", "doNotEmbedSmartTags", "decimalSymbol", "listSeparator"}
        raiz = sarv.getroot()
        alvo = next((e for e in raiz if not e.tag.startswith(q("")) or etree.QName(e).localname in depois), None)
        novo = etree.Element(q("doNotAutoCompressPictures"))
        if alvo is None:
            raiz.append(novo)
        else:
            alvo.addprevious(novo)
        sarv.write(str(cfg), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp")
    with zipfile.ZipFile(DOCX) as zi, zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            if item.filename == "word/document.xml":
                dado = arq.read_bytes()
            elif item.filename == "word/settings.xml":
                dado = cfg.read_bytes()
            elif item.filename == "word/media/image4.png":
                dado = GRAFICO1.read_bytes()
            else:
                dado = zi.read(item)
            zo.writestr(item, dado)
    saida.replace(DOCX)
    shutil.rmtree(tmp)
    print("ok")


if __name__ == "__main__":
    main()
