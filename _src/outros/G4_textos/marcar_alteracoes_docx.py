"""
Cópia do .docx atual com o texto novo em vermelho, em relação a uma versão anterior (pedido do autor,
11/12/2026: mudanças feitas desde o v52 para atender ao parecer da orientação).

Compara os parágrafos (corpo e células) em ordem; parágrafo novo sai todo em vermelho, e parágrafo alterado
tem em vermelho só as palavras novas. Texto apagado não aparece. Ficam de fora o sumário e as listas
(páginas e numeração) e as diferenças só de caixa (títulos dos apêndices).

Com um quarto arquivo (a versão entregue logo depois da base, com só as mudanças a marcar), parágrafo que
essa versão manteve igual à base não é pintado: o que mudou nele depois veio de outra rodada (ex.: reescritas
do próprio autor).

Uso: python3 _src/outros/G4_textos/marcar_alteracoes_docx.py <base.docx> <atual.docx> <saida.docx> [entregue.docx]
"""
import copy
import difflib
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda n: f"{{{W}}}{n}"
VERMELHO = "FF0000"
ESTILOS_FORA = re.compile(r"^(TOC|Sumrio|ndice|TableofFigures|Contents)", re.I)


def texto(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def paragrafos(doc):
    out = []
    for p in doc.iter(q("p")):
        st = p.find(f"{q('pPr')}/{q('pStyle')}")
        estilo = st.get(q("val")) if st is not None else ""
        if ESTILOS_FORA.match(estilo):
            continue
        out.append(p)
    return out


def runs_de(p):
    """Runs de texto do parágrafo, em ordem, com o deslocamento de caracteres de cada um."""
    res, pos = [], 0
    for r in p.iter(q("r")):
        n = sum(len(t.text or "") for t in r.findall(q("t")))
        res.append((r, pos, n))
        pos += n
    return res


def pintar(r):
    rpr = r.find(q("rPr"))
    if rpr is None:
        rpr = etree.SubElement(r, q("rPr"))
        r.remove(rpr)
        r.insert(0, rpr)
    cor = rpr.find(q("color"))
    if cor is None:
        cor = etree.SubElement(rpr, q("color"))
    cor.attrib.clear()
    cor.set(q("val"), VERMELHO)


def dividir(r, k):
    """Divide um run de um só w:t no caractere k; devolve o run da direita."""
    ts = r.findall(q("t"))
    if len(ts) != 1:
        return None
    t = ts[0]
    novo = copy.deepcopy(r)
    tn = novo.find(q("t"))
    tn.text, t.text = t.text[k:], t.text[:k]
    for x in (t, tn):
        x.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.addnext(novo)
    return novo


def pintar_faixas(p, faixas):
    for ini, fim in faixas:
        for r, a, n in runs_de(p):
            b = a + n
            if n == 0 or b <= ini or a >= fim:
                continue
            if len(r.findall(q("t"))) != 1:  # run com tab ou várias partes: pinta inteiro
                pintar(r)
                continue
            alvo = r
            if ini > a:
                alvo = dividir(r, ini - a)
                a = ini
            if fim < b:
                dividir(alvo, fim - a)
            pintar(alvo)


def faixas_novas(velho, novo):
    """Faixas de caracteres do texto novo que não existiam no velho, por palavra."""
    tok = lambda s: [(m.start(), m.end()) for m in re.finditer(r"\S+\s*", s)]
    tv, tn = tok(velho), tok(novo)
    pv = [velho[a:b].strip() for a, b in tv]
    pn = [novo[a:b].strip() for a, b in tn]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, pv, pn, autojunk=False).get_opcodes():
        if op in ("replace", "insert") and j2 > j1:
            out.append((tn[j1][0], tn[j2 - 1][1]))
    return out


def main(base, atual, saida, entregue=None):
    tmp_b, tmp_a = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
    zipfile.ZipFile(base).extractall(tmp_b)
    with zipfile.ZipFile(atual) as z:
        z.extractall(tmp_a)
        nomes = z.namelist()
    db = etree.parse(str(tmp_b / "word" / "document.xml"))
    da = etree.parse(str(tmp_a / "word" / "document.xml"))
    pb, pa = paragrafos(db), paragrafos(da)
    mantidos = set()
    if entregue:
        tmp_e = Path(tempfile.mkdtemp())
        zipfile.ZipFile(entregue).extractall(tmp_e)
        te = {texto(p) for p in paragrafos(etree.parse(str(tmp_e / "word" / "document.xml")))}
        mantidos = {texto(p) for p in pb if texto(p) in te}
        shutil.rmtree(tmp_e)
    tb, ta = [texto(p) for p in pb], [texto(p) for p in pa]
    n_novos = n_alt = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, tb, ta, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        velhos = list(range(i1, i2))
        for j in range(j1, j2):
            if not ta[j].strip():
                continue
            # par mais parecido no bloco da base
            melhor, nota = None, 0.0
            for i in velhos:
                s = difflib.SequenceMatcher(None, tb[i], ta[j], autojunk=False).ratio()
                if s > nota:
                    melhor, nota = i, s
            if melhor is not None and tb[melhor].lower() == ta[j].lower():
                continue  # só caixa
            if melhor is not None and nota >= 0.5 and tb[melhor] in mantidos:
                velhos.remove(melhor)
                continue  # a rodada marcada não mexeu nele
            if melhor is not None and nota >= 0.5:
                fx = faixas_novas(tb[melhor], ta[j])
                if fx:
                    pintar_faixas(pa[j], fx)
                    n_alt += 1
                velhos.remove(melhor)
            else:
                pintar_faixas(pa[j], [(0, len(ta[j]))])
                n_novos += 1
    da.write(str(tmp_a / "word" / "document.xml"), xml_declaration=True, encoding="UTF-8", standalone=True)
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp_a / nome, nome)
    shutil.rmtree(tmp_b)
    shutil.rmtree(tmp_a)
    print(f"parágrafos novos: {n_novos}; alterados: {n_alt}; saída: {saida}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
