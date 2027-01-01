"""Aplica no v54 as correções pontuais da banca de 20/12/2026 (itens 12 a 21 da lista de 30/12/2026).

Texto: SWOT com 15,32%, objetivo geral com a dimensão jurídica, frase do Censo Ludopedia, público de
Salvador, Manaus, "nenhum", posicionamento sem a percepção "jovens ou nerds" e nota de rodapé do Interlúdio.
Formatação: paginação contínua (capa não conta; número impresso só a partir da introdução), parágrafo do
cap. 4 em Arial Unicode MS passado a Arial e espaço depois do parágrafo uniforme (120).

Uso: editar_v54_correcoes_banca.py texto [docx]           aplica as trocas no .docx e, sem argumento, nos .md
     editar_v54_correcoes_banca.py paginas <pdf> [docx]   grava nas listas e no sumário as páginas do PDF
"""
import os
import re
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DOCX = RAIZ / "textos-tcc" / "TCC_luderia_v54.docx"
CAP = RAIZ / "textos-tcc" / "capitulos"

VIAB = ("viabilidade mercadológica, operacional e financeira",
        "viabilidade mercadológica, operacional, jurídica e financeira")
NEM = ("desse modo, nem um restaurante de cardápio completo nem uma casa com poucas declarações deslocam",
       "desse modo, nenhum restaurante de cardápio completo e nenhuma casa com poucas declarações deslocam")
CENSO = "o dado mais concreto e robusto disponível sobre o público brasileiro é o perfil demográfico do Censo Ludopedia de 2020, com 4.166 participantes (Ludopedia, 2020)."
PUBLICO = ("Salvador tem público em número. A população estimada em 2026 é",
           "Em Salvador, a população estimada em 2026 é")
MANAUS = ("Manaus não tem nenhuma", "Manaus, incluída por ser uma das 15 metrópoles, não tem nenhuma")
POSIC = ("O posicionamento busca amenizar a percepção do espaço como um ambiente para jovens ou nerds, por meio da "
         "construção do ambiente (decoração e preocupação com o conforto físico e acústico), dos elementos visuais "
         "da marca e das estratégias comunicativas e promocionais do negócio.",
         "O posicionamento é comunicado por meio da construção do ambiente (decoração e preocupação com o conforto "
         "físico e acústico), dos elementos visuais da marca e das estratégias comunicativas e promocionais do negócio.")
SWOT = ("Aluguel com 15,37% da receita", "Aluguel com 15,32% da receita")
ABSTRACT = ("market, operational and financial viability", "market, operational, legal and financial viability")
NOTA = "Interlúdio é o nome da luderia fictícia criada para este plano de negócios."

# (antes, depois, ocorrências esperadas no document.xml)
NO_DOCX = [(*VIAB, 3), (*NEM, 1), (*PUBLICO, 1), (*MANAUS, 1), (*POSIC, 1), (*SWOT, 1), (*ABSTRACT, 1),
           ("o dado mais concreto e robusto disponível sobre o público brasileiro – o Censo Ludopedia de 2020, "
            "com 4.166 participantes –\u00a0não traz (", CENSO.split("Ludopedia, 2020)")[0], 1)]
NOS_MD = {
    "resumo_abstract.md": [VIAB, ABSTRACT],
    "1_introducao_plano_luderia.md": [VIAB],
    "3_metodologia.md": [NEM],
    "4_sumario_executivo.md": [("O Interlúdio é uma luderia em Salvador", "O Interlúdio[^interludio] é uma luderia em Salvador")],
    "5_analise_de_mercado.md": [MANAUS, PUBLICO, (
        "o perfil demográfico é o dado mais concreto e robusto disponível. O único levantamento de jogadores "
        "localizado no Brasil é o Censo Ludopedia, com 4.166 participantes (Ludopedia, 2020), e por isso ele é a "
        "base da definição.", CENSO)],
    "6_plano_de_marketing.md": [POSIC],
    "10_analise_estrategica_riscos.md": [SWOT],
    "11_consideracoes_finais.md": [VIAB],
}


def troca(t, antes, depois, n, nome):
    assert t.count(antes) == n, (nome, antes[:60], t.count(antes))
    return t.replace(antes, depois)


def grava(docx, partes):
    tmp = docx.with_suffix(".tmp")
    with zipfile.ZipFile(docx) as e, zipfile.ZipFile(tmp, "w") as s:
        for i in e.infolist():
            s.writestr(i, partes.get(i.filename, None) or e.read(i))
    os.replace(tmp, docx)


def nota_de_rodape(x, notas):
    run = re.search(r"<w:r>(?:(?!</w:r>).)*<w:footnoteReference w:id=\"2\"/></w:r>", x).group(0)
    m = re.search(r"<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)<w:t[^>]*>O Interlúdio( é uma luderia em Salvador)", x)
    # Ids na ordem do texto (a do Interlúdio vem antes): o LibreOffice casa as notas pela ordem no arquivo
    novo = (f'<w:r>{m[1]}<w:t>O Interlúdio</w:t></w:r>{run}'
            f'<w:r>{m[1]}<w:t xml:space="preserve">{m[2]}')
    assert m.start() < x.index(run)
    x = x[:m.start()] + novo + x[m.end():].replace(run, run.replace('w:id="2"', 'w:id="3"'))
    n2 = re.search(r'<w:footnote w:id="2">.*?</w:footnote>', notas, re.S).group(0)
    texto = re.findall(r"<w:t>([^<]+)</w:t>", n2)
    assert len(texto) == 1
    return x, notas.replace(n2, n2.replace(texto[0], NOTA) + n2.replace('w:id="2"', 'w:id="3"'))


def formata(x):
    # Paginação: a capa é a página 0, a contagem segue sem reinício e o sumário não imprime número
    s = re.findall(r"<w:sectPr.*?</w:sectPr>", x, re.S)
    assert len(s) == 3
    novos = [s[0].replace('w:start="1"', 'w:start="0"'),
             re.sub(r"<w:headerReference[^>]*/>", "", s[1]),
             s[2].replace(' w:start="12"', "")]
    for a, d in zip(s, novos):
        assert a != d
        x = troca(x, a, d, 1, "sectPr")
    # Parágrafos do corpo: fonte e espaço depois
    n = {"fonte": 0, "espaco": 0}

    def par(m):
        p = m.group(0)
        if "O modelo indica viabilidade financeira nas premissas" in p:
            n["fonte"] += p.count("Arial Unicode MS")
            p = p.replace("Arial Unicode MS", "Arial")
        ppr = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
        if ppr and 'w:line="360" w:before="0" w:after="170"' in ppr[0] and '<w:jc w:val="both"/>' in ppr[0] and "w:firstLine=" in ppr[0]:
            n["espaco"] += 1
            p = p.replace(ppr[0], ppr[0].replace('w:after="170"', 'w:after="120"'), 1)
        return p

    x = re.sub(r"<w:p>(?:(?!<w:p>).)*?</w:p>", par, x, flags=re.S)
    print("formatação:", n)
    return x


def texto(docx, com_md):
    with zipfile.ZipFile(docx) as z:
        x, notas, est = (z.read(f"word/{n}.xml").decode() for n in ("document", "footnotes", "styles"))
    assert 'w:id="3"' not in notas, "já aplicado"
    for a, d, n in NO_DOCX:
        x = troca(x, a, d, n, docx.name)
    x, notas = nota_de_rodape(x, notas)
    x = formata(x)
    bt = re.search(r'<w:style [^>]*w:styleId="BodyText".*?</w:style>', est, re.S).group(0)
    est = est.replace(bt, bt.replace('w:after="170"', 'w:after="120"'))
    mds = {}
    if com_md:
        for nome, trocas in NOS_MD.items():
            t = (CAP / nome).read_text(encoding="utf-8")
            for a, d in trocas:
                t = troca(t, a, d, 1, nome)
            if nome.startswith("4_"):
                t = t.rstrip("\n") + f"\n\n[^interludio]: {NOTA}\n"
            mds[nome] = t
    grava(docx, {"word/document.xml": x.encode(), "word/footnotes.xml": notas.encode(), "word/styles.xml": est.encode()})
    for nome, t in mds.items():
        (CAP / nome).write_text(t, encoding="utf-8")


def paginas(pdf, docx):
    """Página de cada PAGEREF, lida do destino do link correspondente no PDF (capa = página 0)."""
    from pypdf import PdfReader
    r = PdfReader(pdf)
    ids = {p.indirect_reference.idnum: i for i, p in enumerate(r.pages)}
    intro = next(i for i, p in enumerate(r.pages) if re.search(r"1 INTRODUÇÃO\s*\n(?!.*1\.1 OBJETIVOS)", p.extract_text() or "")
                 and "SUMÁRIO" not in p.extract_text())
    destinos = []
    for p in r.pages[:intro]:
        links = []
        for a in p.get("/Annots") or []:
            a = a.get_object()
            d = a.get("/Dest") or (a.get("/A") or {}).get("/D")
            if d is None:
                continue
            if isinstance(d, str):
                d = r.named_destinations[d].dest_array
            links.append((-round(float(a["/Rect"][1])), float(a["/Rect"][0]), (ids[d[0].idnum], *map(str, d[1:]))))
        linha = {}
        for y, _, alvo in sorted(links):
            linha[y] = alvo
        for alvo in linha.values():  # título em duas linhas repete o destino: conta uma vez
            if not destinos or destinos[-1] != alvo:
                destinos.append(alvo)
    with zipfile.ZipFile(docx) as z:
        x = z.read("word/document.xml").decode()
    campo = re.compile(r'(PAGEREF (\S+) \\h.*?fldCharType="separate"/></w:r>.*?<w:t[^>]*>)(\d+)(</w:t>)', re.S)
    n = len(campo.findall(x))
    assert n == len(destinos), (n, len(destinos))
    it = iter(destinos)
    x = campo.sub(lambda m: f"{m[1]}{next(it)[0]}{m[4]}", x)
    grava(docx, {"word/document.xml": x.encode()})
    print(n, "páginas gravadas; introdução na página", intro)


if __name__ == "__main__":
    if sys.argv[1] == "texto":
        texto(Path(sys.argv[2]) if len(sys.argv) > 2 else DOCX, len(sys.argv) < 3)
    elif sys.argv[1] == "paginas":
        paginas(sys.argv[2], Path(sys.argv[3]) if len(sys.argv) > 3 else DOCX)
