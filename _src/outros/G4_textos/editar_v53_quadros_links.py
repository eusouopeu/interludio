"""
TCC_luderia_v53_alteracoes-parecer.docx (cópia em vermelho), 12/12/2026, pedido do autor:

1. Saem os quadros de decisões do início dos caps. 5 a 10 (Quadros 6, 8, 10, 15, 18 e 20), com a frase que os
   apresenta e a entrada na lista de quadros; o conteúdo já está no Quadro D1 (matriz de evidências).
   Os quadros seguintes são renumerados (7 → 6, ..., 24 → 18): legenda, marcador, links, PAGEREF e texto.
2. Quadros com linha de grupo (ERRC e matriz de riscos) ganham o zebrado, que recomeça em branco a cada grupo,
   como no Quadro 17 (obrigações legais). O cronograma já tem zebrado; a SWOT cruzada tem uma linha por grupo.
3. Padding vertical das células de 0,1 cm (57 twips) para 0,15 cm (85 twips) em todos os quadros e tabelas;
   o cabeçalho segue com 0,2 cm.
4. Links: normas do Quadro de obrigações legais (comentários do autor) com URL oficial conferida; remissões a
   tabela, quadro, seção, equação e apêndice ainda sem link no texto; coluna "Seção" do Quadro D1 e do cronograma.
5. Comentários do autor resolvidos saem do documento.

Uso: python3 _src/outros/G4_textos/editar_v53_quadros_links.py
"""
import copy
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_auditorias import DOCX, XML_SPACE, ZEBRA  # noqa: E402

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
HL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"


def q(t):
    return f"{{{W}}}{t}"


def texto(e):
    return "".join(t.text or "" for t in e.iter(q("t")))


REMOVIDOS = [6, 8, 10, 15, 18, 20]
ANTIGOS = [n for n in range(6, 25) if n not in REMOVIDOS]
NOVO = {old: new for new, old in enumerate(ANTIGOS, start=6)}
for n in range(1, 6):
    NOVO[n] = n

PADDING_ANTIGO, PADDING_NOVO = "57", "85"

# Normas do quadro de obrigações legais: texto exato do item → URL (conferida em 12/12/2026; Planalto pelas referências)
NORMAS = {
    "RICMS-BA": "https://www.legislabahia.ba.gov.br/documentos/decreto-no-13780-de-16-de-marco-de-2012",
    "Lei n. 13.146/2015": "https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13146.htm",
    "ABNT NBR 9050:2020": "https://drive.prefeitura.sp.gov.br/cidade/secretarias/upload/NBR9050_20.pdf",
    "Lei estadual n. 12.929/2013": "https://www.legislabahia.ba.gov.br/documentos/lei-no-12929-de-27-de-dezembro-de-2013",
    "CLT": "https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm",
    "Lei n. 605/1949": "https://www.planalto.gov.br/ccivil_03/leis/l0605.htm",
    "Portaria MTP n. 671/2021": "https://www.in.gov.br/en/web/dou/-/portaria-359094139",
    "NR-1": "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-"
            "colegiados/comissao-tripartite-partitaria-permanente/arquivos/normas-regulamentadoras/nr-01-atualizada-2022-1.pdf",
    "NR-7": "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-"
            "colegiados/comissao-tripartite-partitaria-permanente/arquivos/normas-regulamentadoras/nr-07-atualizada-2022-1.pdf",
    "Lei n. 9.610/1998": "https://www.planalto.gov.br/ccivil_03/leis/l9610.htm",
}


def em_link(e):
    return any(a.tag == q("hyperlink") for a in e.iterancestors())


def elementos(corpo):
    return list(corpo)


def legenda(corpo, n):
    els = elementos(corpo)
    for k, e in enumerate(els):
        if e.tag == q("p") and texto(e).startswith(f"Quadro {n} –") and k + 1 < len(els) and els[k + 1].tag == q("tbl"):
            return k
    raise AssertionError(f"legenda do Quadro {n}")


# ---------- 1. quadros de decisões ----------

def tirar_frase_final(p, inicio):
    """Apaga do parágrafo o trecho que começa em `inicio` e vai até o fim."""
    s = texto(p)
    i = s.find(inicio)
    assert i > 0 and s.count(inicio) == 1, inicio
    pos = 0
    apagar = []
    for filho in list(p):
        if filho.tag not in (q("r"), q("hyperlink")):
            continue
        t = texto(filho)
        a, b = pos, pos + len(t)
        pos = b
        if b <= i:
            continue
        if a >= i:
            apagar.append(filho)
            continue
        ts = list(filho.iter(q("t")))  # corte dentro deste run
        assert filho.tag == q("r") and len(ts) == 1, "corte fora de run simples"
        ts[0].text = ts[0].text[: i - a].rstrip()
    for f in apagar:
        p.remove(f)


def tirar_quadros_decisoes(corpo):
    for n in REMOVIDOS:
        k = legenda(corpo, n)
        els = elementos(corpo)
        intro, cap, tbl, fonte = els[k - 1], els[k], els[k + 1], els[k + 2]
        assert texto(fonte).startswith("Fonte:"), texto(fonte)
        assert f"Quadro {n}" in texto(intro), texto(intro)[:80]
        if n == 18:
            tirar_frase_final(intro, "O Quadro 18 resume")
        else:
            corpo.remove(intro)
        for e in (cap, tbl, fonte):
            corpo.remove(e)
    # entradas da lista de quadros
    alvo = {f"_Lista_Quadro_{n}" for n in REMOVIDOS}
    for p in list(corpo.iter(q("p"))):
        st = p.find(f"{q('pPr')}/{q('pStyle')}")
        if st is not None and st.get(q("val")).startswith("ndice"):
            hs = [h.get(q("anchor")) for h in p.iter(q("hyperlink"))]
            if hs and hs[0] in alvo:
                p.getparent().remove(p)
    # link perdido do v53 (9.6): envolve texto corrido e aponta para o quadro de decisões; vira texto comum
    for h in [h for h in corpo.iter(q("hyperlink")) if h.get(q("anchor")) in alvo]:
        assert not re.fullmatch(r"\s*\d+\s*", texto(h)), texto(h)
        pai = h.getparent()
        i = pai.index(h)
        for filho in list(h):
            pai.insert(i, filho)
            i += 1
        pai.remove(h)


# ---------- renumeração ----------

def link_de_quadro(t):
    return any(a.tag == q("hyperlink") and (a.get(q("anchor")) or "").startswith("_Lista_Quadro_")
               for a in t.iterancestors())


def renumerar(corpo):
    # números em link: pelo marcador antigo
    for h in corpo.iter(q("hyperlink")):
        a = h.get(q("anchor")) or ""
        m = re.fullmatch(r"_Lista_Quadro_(\d+)", a)
        if not m:
            continue
        old = int(m.group(1))
        for t in h.iter(q("t")):
            if (t.text or "").strip() == str(old):
                t.text = t.text.replace(str(old), str(NOVO[old]))
            elif re.match(rf"^Quadro {old} –", t.text or ""):
                t.text = re.sub(rf"^Quadro {old} –", f"Quadro {NOVO[old]} –", t.text)
    # texto corrido e legendas: "Quadro 7", "Quadros 23 e 24", "Quadro 7 –"
    pat = re.compile(r"\b(Quadros?\s+)(\d+(?:(?:,\s*|\s+e\s+)\d+)*)(?![\d.,]\d)")
    for t in corpo.iter(q("t")):
        s = t.text or ""
        if "Quadro" not in s or link_de_quadro(t):
            continue
        t.text = pat.sub(lambda m: m.group(1) + re.sub(r"\d+", lambda d: str(NOVO[int(d.group())]), m.group(2)), s)
    # "Quadro " num run e o número no run seguinte, fora de link
    for p in corpo.iter(q("p")):
        ts = list(p.iter(q("t")))
        for t1, t2 in zip(ts, ts[1:]):
            if em_link(t2) or not re.search(r"\bQuadros?\s+$", t1.text or ""):
                continue
            t2.text = re.sub(r"^(\d+)(?![\d.,]\d)", lambda d: str(NOVO[int(d.group())]), t2.text or "")
    # marcadores, âncoras e PAGEREF
    ren = lambda nome: re.sub(r"^_Lista_Quadro_(\d+)$", lambda m: f"_Lista_Quadro_{NOVO[int(m.group(1))]}", nome)
    for b in corpo.iter(q("bookmarkStart")):
        b.set(q("name"), ren(b.get(q("name"))))
    for h in corpo.iter(q("hyperlink")):
        if h.get(q("anchor")):
            h.set(q("anchor"), ren(h.get(q("anchor"))))
    for it in corpo.iter(q("instrText")):
        it.text = re.sub(r"_Lista_Quadro_(\d+)\b", lambda m: f"_Lista_Quadro_{NOVO[int(m.group(1))]}", it.text or "")


# ---------- 2. zebrado ----------

def zebrar(tb):
    n = 0
    for tr in tb.findall(q("tr"))[1:]:
        tcs = tr.findall(q("tc"))
        if len(tcs) == 1:
            n = 0
            continue
        cor = "FFFFFF" if n % 2 == 0 else ZEBRA
        for tc in tcs:
            shd = tc.find(q("tcPr")).find(q("shd"))
            if shd.get(q("fill")) in ("FFFFFF", ZEBRA, "auto"):
                shd.set(q("fill"), cor)
        n += 1


def zebrar_quadros_com_grupo(corpo):
    feitos = []
    for titulo in ("Grade ERRC da luderia", "Matriz de riscos"):
        k = next(k for k, e in enumerate(elementos(corpo))
                 if e.tag == q("p") and re.match(rf"^Quadro \d+ – {titulo}$", texto(e)))
        zebrar(elementos(corpo)[k + 1])
        feitos.append(titulo)
    return feitos


# ---------- 3. padding ----------

def padding(corpo):
    els = elementos(corpo)
    primeiro_cap = next(k for k, e in enumerate(els) if e.tag == q("p") and texto(e).strip() == "1 INTRODUÇÃO")
    n = 0
    for tb in [e for e in els[primeiro_cap:] if e.tag == q("tbl")]:
        for mar in list(tb.iter(q("tcMar"))) + list(tb.iter(q("tblCellMar"))):
            for lado in ("top", "bottom"):
                el = mar.find(q(lado))
                if el is not None and el.get(q("w")) == PADDING_ANTIGO:
                    el.set(q("w"), PADDING_NOVO)
                    n += 1
    return n


# ---------- 4. links ----------

def dividir_e_ligar(t, a, b, anchor=None, rid=None, rpr_modelo=None):
    """Põe t.text[a:b] num hyperlink, separando o run em até três."""
    r = t.getparent()
    assert r.tag == q("r") and len(r.findall(q("t"))) == 1, "run com mais de um texto"
    s = t.text
    antes, meio, depois = s[:a], s[a:b], s[b:]
    r_meio = copy.deepcopy(r)
    r_meio.find(q("t")).text = meio
    r_meio.find(q("t")).set(XML_SPACE, "preserve")
    if rpr_modelo is not None:
        velho = r_meio.find(q("rPr"))
        if velho is not None:
            r_meio.remove(velho)
        r_meio.insert(0, copy.deepcopy(rpr_modelo))
    h = etree.Element(q("hyperlink"))
    if anchor:
        h.set(q("anchor"), anchor)
    else:
        h.set(f"{{{R}}}id", rid)
    h.append(r_meio)
    if depois:
        r_dep = copy.deepcopy(r)
        r_dep.find(q("t")).text = depois
        r_dep.find(q("t")).set(XML_SPACE, "preserve")
        r.addnext(r_dep)
    r.addnext(h)
    if antes:
        t.text = antes
        t.set(XML_SPACE, "preserve")
    else:
        r.getparent().remove(r)


def ligar_normas(corpo, rels):
    k = next(k for k, e in enumerate(elementos(corpo))
             if e.tag == q("p") and re.match(r"^Quadro \d+ – Obrigações legais", texto(e))
             and elementos(corpo)[k + 1].tag == q("tbl"))
    tb = elementos(corpo)[k + 1]
    modelo = next(h for h in tb.iter(q("hyperlink")) if h.get(f"{{{R}}}id")).find(q("r")).find(q("rPr"))
    ids = [int(x.get("Id")[3:]) for x in rels if x.get("Id", "").startswith("rId") and x.get("Id")[3:].isdigit()]
    prox = max(ids) + 1
    feitos = []
    for tr in tb.findall(q("tr")):
        tcs = tr.findall(q("tc"))
        if len(tcs) < 2:
            continue
        for t in list(tcs[1].iter(q("t"))):
            if em_link(t):
                continue
            for nome, url in NORMAS.items():
                s = t.text or ""
                m = re.search(rf"(?<![\w.]){re.escape(nome)}(?![\w/])", s)
                if not m:
                    continue
                rid = f"rId{prox}"
                prox += 1
                el = etree.SubElement(rels, f"{{{PR}}}Relationship")
                el.set("Id", rid)
                el.set("Type", HL_TYPE)
                el.set("Target", url)
                el.set("TargetMode", "External")
                dividir_e_ligar(t, m.start(), m.end(), rid=rid, rpr_modelo=modelo)
                feitos.append(nome)
                break
    return feitos


ALVO = {
    "Tabela": "_Lista_Tabela_{}", "Tabelas": "_Lista_Tabela_{}",
    "Quadro": "_Lista_Quadro_{}", "Quadros": "_Lista_Quadro_{}",
    "Figura": "_Lista_Figura_{}", "Figuras": "_Lista_Figura_{}",
    "Gráfico": "_Lista_Grafico_{}", "Gráficos": "_Lista_Grafico_{}",
    "equação": "_Lista_Equacao_{}", "equações": "_Lista_Equacao_{}",
    "seção": "_Secao_{}", "seções": "_Secao_{}",
    "Apêndice": "_Apendice_{}", "Apêndices": "_Apendice_{}",
    "cap.": "_Secao_{}", "caps.": "_Secao_{}",
}
ITEM = r"(?:[A-I]?\d+(?:\.\d+)*|[A-I](?![a-zà-ú]))"
PAT = re.compile(rf"\b({'|'.join(re.escape(x) for x in sorted(ALVO, key=len, reverse=True))})\s+({ITEM}(?:(?:,\s*|\s+[ae]\s+){ITEM})*)")


def ligar_remissoes(corpo, marcadores):
    els = elementos(corpo)
    inicio = next(k for k, e in enumerate(els) if e.tag == q("p") and texto(e).strip() == "1 INTRODUÇÃO")
    ref = next(k for k, e in enumerate(els) if k > inicio and e.tag == q("p") and texto(e).strip() == "REFERÊNCIAS")
    apx = next(k for k, e in enumerate(els) if k > ref and e.tag == q("p") and texto(e).startswith("APÊNDICE"))
    feitos, sem_alvo = [], []
    blocos = [e for k, e in enumerate(els) if inicio <= k < ref or k >= apx]
    for bloco in blocos:
        ps = [bloco] if bloco.tag == q("p") else list(bloco.iter(q("p")))
        for p in ps:
            if re.match(r"^(Quadro|Tabela|Figura|Gráfico) [A-Z]?\d+ –", texto(p)) or p.find(f".//{q('instrText')}") is not None:
                continue
            for t in list(p.iter(q("t"))):
                if em_link(t):
                    continue
                while True:
                    s = t.text or ""
                    achou = None
                    for m in PAT.finditer(s):
                        for it in re.finditer(ITEM, m.group(2)):
                            num = it.group()
                            alvo = ALVO[m.group(1)].format(num.replace(".", "_"))
                            if m.group(1).startswith("seç") and "." not in num and not num.isdigit():
                                continue
                            if alvo in marcadores:
                                achou = (m.start(2) + it.start(), m.start(2) + it.end(), alvo)
                                break
                            sem_alvo.append(f"{m.group(1)} {num}")
                        if achou:
                            break
                    if not achou:
                        break
                    a, b, alvo = achou
                    depois_t = None
                    dividir_e_ligar(t, a, b, anchor=alvo)
                    feitos.append(alvo)
                    # o resto do texto ficou num run novo depois do link; segue nele
                    h = next(h for h in p.iter(q("hyperlink")) if h.get(q("anchor")) == alvo and texto(h) == s[a:b])
                    prox = h.getnext()
                    if prox is not None and prox.tag == q("r") and prox.find(q("t")) is not None:
                        depois_t = prox.find(q("t"))
                    if depois_t is None:
                        break
                    t = depois_t
    return feitos, sem_alvo


def ligar_coluna_secao(corpo, marcadores):
    feitos = []
    for tb in corpo.iter(q("tbl")):
        trs = tb.findall(q("tr"))
        cab = [texto(tc).strip() for tc in trs[0].findall(q("tc"))]
        if "Seção" not in cab:
            continue
        j = cab.index("Seção")
        for tr in trs[1:]:
            tcs = tr.findall(q("tc"))
            if len(tcs) != len(cab):
                continue
            for t in list(tcs[j].iter(q("t"))):
                if em_link(t):
                    continue
                while True:
                    s = t.text or ""
                    m = next((m for m in re.finditer(r"\d+(?:\.\d+)+", s)
                              if f"_Secao_{m.group().replace('.', '_')}" in marcadores), None)
                    if not m:
                        break
                    alvo = f"_Secao_{m.group().replace('.', '_')}"
                    dividir_e_ligar(t, m.start(), m.end(), anchor=alvo)
                    feitos.append(alvo)
                    h = next(h for h in tcs[j].iter(q("hyperlink")) if h.get(q("anchor")) == alvo and texto(h) == m.group())
                    prox = h.getnext()
                    if prox is None or prox.tag != q("r") or prox.find(q("t")) is None:
                        break
                    t = prox.find(q("t"))
    return feitos


# ---------- 5. comentários ----------

def tirar_comentarios(corpo, comentarios):
    for tag in ("commentRangeStart", "commentRangeEnd"):
        for e in list(corpo.iter(q(tag))):
            e.getparent().remove(e)
    for ref in list(corpo.iter(q("commentReference"))):
        r = ref.getparent()
        r.getparent().remove(r)
    if comentarios is not None:
        for c in list(comentarios):
            comentarios.remove(c)


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    arq_rels = tmp / "word" / "_rels" / "document.xml.rels"
    rels_arv = etree.parse(str(arq_rels))
    arq_com = tmp / "word" / "comments.xml"
    com_arv = etree.parse(str(arq_com)) if arq_com.exists() else None

    tirar_quadros_decisoes(corpo)
    renumerar(corpo)
    zebrados = zebrar_quadros_com_grupo(corpo)
    n_pad = padding(corpo)
    normas = ligar_normas(corpo, rels_arv.getroot())
    marcadores = {b.get(q("name")) for b in corpo.iter(q("bookmarkStart"))}
    remissoes, sem_alvo = ligar_remissoes(corpo, marcadores)
    secoes = ligar_coluna_secao(corpo, marcadores)
    tirar_comentarios(corpo, com_arv.getroot() if com_arv is not None else None)

    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    rels_arv.write(str(arq_rels), xml_declaration=True, encoding="UTF-8", standalone=True)
    if com_arv is not None:
        com_arv.write(str(arq_com), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("zebrados:", zebrados)
    print("padding trocados:", n_pad)
    print("normas com link:", normas)
    print("remissões com link:", len(remissoes), sorted(set(remissoes)))
    print("sem marcador:", sorted(set(sem_alvo)))
    print("coluna Seção com link:", len(secoes))


if __name__ == "__main__":
    main()
