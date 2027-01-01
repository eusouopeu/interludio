"""
Porta para a cópia em vermelho (TCC_luderia_v53_alteracoes-parecer.docx) o que mudou no v53 depois dela,
marcando em vermelho (FF0000, a cor que o autor usa) só o texto novo: em parágrafos, os trechos
inseridos; em tabelas, as células cujo texto não existia na tabela antiga. Texto apagado não aparece.
Também traz o Gráfico 1 em resolução cheia e a configuração que desliga a compressão de imagens.

Uso: python3 _src/outros/G4_textos/portar_v53_para_copia_vermelho.py
"""
import copy
import difflib
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

RAIZ = Path(__file__).resolve().parents[3]
V53 = RAIZ / "textos-tcc" / "TCC_luderia_v53.docx"
COPIA = RAIZ / "textos-tcc" / "TCC_luderia_v53_alteracoes-parecer.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
VERMELHO = "FF0000"
XML_ESPACO = "{http://www.w3.org/XML/1998/namespace}space"


def tx(e):
    return "".join(t.text or "" for t in e.iter(W + "t"))


def pintar(run):
    rpr = run.find(W + "rPr")
    if rpr is None:
        rpr = etree.Element(W + "rPr")
        run.insert(0, rpr)
    cor = rpr.find(W + "color")
    if cor is None:
        cor = etree.SubElement(rpr, W + "color")
    cor.set(W + "val", VERMELHO)


def faixas_novas(velho, novo):
    """Intervalos de caracteres de `novo` que não vêm de `velho` (diff por palavras)."""
    tv = re.findall(r"\S+|\s+", velho)
    tn = re.findall(r"\S+|\s+", novo)
    pos, ini = [], 0
    for tok in tn:
        pos.append(ini)
        ini += len(tok)
    pos.append(ini)
    faixas = []
    for op, _, _, j1, j2 in difflib.SequenceMatcher(None, tv, tn, autojunk=False).get_opcodes():
        if op in ("replace", "insert") and "".join(tn[j1:j2]).strip():
            faixas.append((pos[j1], pos[j2]))
    return faixas


def marcar_paragrafo(p, velho):
    """Divide os runs de texto de `p` nas fronteiras das faixas novas e pinta as faixas."""
    faixas = faixas_novas(velho, tx(p))
    if not faixas:
        return
    novo_em = lambda i: any(a <= i < b for a, b in faixas)  # noqa: E731
    cur = 0
    for r in list(p.iter(W + "r")):
        ts = r.findall(W + "t")
        if len(ts) != 1 or not ts[0].text:
            cur += sum(len(t.text or "") for t in ts)
            continue
        texto = ts[0].text
        # pedaços com o mesmo estado (novo ou não)
        pedacos, ini = [], 0
        for i in range(1, len(texto) + 1):
            if i == len(texto) or novo_em(cur + i) != novo_em(cur + ini):
                pedacos.append((texto[ini:i], novo_em(cur + ini)))
                ini = i
        cur += len(texto)
        ancora = r
        for k, (pedaco, eh_novo) in enumerate(pedacos):
            alvo = r if k == 0 else copy.deepcopy(r)
            t = alvo.find(W + "t")
            t.text = pedaco
            t.set(XML_ESPACO, "preserve")
            if eh_novo:
                pintar(alvo)
            if k:
                ancora.addnext(alvo)
                ancora = alvo


def marcar_tabela(tb_nova, tb_velha):
    antigos = {tx(tc) for tc in tb_velha.iter(W + "tc")}
    for tr in tb_nova.findall(W + "tr")[1:]:
        for tc in tr.findall(W + "tc"):
            if tx(tc) not in antigos:
                for r in tc.iter(W + "r"):
                    pintar(r)


def main():
    zv = zipfile.ZipFile(V53)
    corpo_v = etree.fromstring(zv.read("word/document.xml")).find(W + "body")
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(COPIA) as z:
        z.extractall(tmp)
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo_c = arv.getroot().find(W + "body")
    ec, ev = list(corpo_c), list(corpo_v)
    chave = lambda e: (e.tag, tx(e))  # noqa: E731
    trocados = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [chave(e) for e in ec], [chave(e) for e in ev],
                                                      autojunk=False).get_opcodes():
        if op == "equal":
            continue
        assert op == "replace" and i2 - i1 == j2 - j1, (op, i1, i2, j1, j2, [tx(e)[:60] for e in ec[i1:i2]])
        for velho, novo in zip(ec[i1:i2], ev[j1:j2]):
            assert velho.tag == novo.tag
            novo = copy.deepcopy(novo)
            if novo.tag == W + "tbl":
                marcar_tabela(novo, velho)
            else:
                marcar_paragrafo(novo, tx(velho))
            velho.addprevious(novo)
            corpo_c.remove(velho)
            trocados += 1
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    # Gráfico 1: mesma imagem do v53, no arquivo de mídia que a cópia usa
    rels = {r.get("Id"): r.get("Target") for r in etree.parse(str(tmp / "word/_rels/document.xml.rels")).getroot()}
    leg = next(p for p in corpo_c.iter(W + "p") if tx(p) == "Gráfico 1 – IPCA em 12 meses: geral e alimentação fora do domicílio")
    vizinhos, e = [leg], leg
    for _ in range(3):
        e = e.getnext()
        vizinhos.append(e)
    blip = next(b for p in vizinhos for b in p.iter(A + "blip"))
    midia = "word/" + rels[blip.get(R + "embed")]
    shutil.copy(RAIZ / "textos-tcc/graficos/5-3_ipca_alimentacao_fora.png", tmp / midia)
    cfg_v = etree.fromstring(zv.read("word/settings.xml"))
    cfg = tmp / "word" / "settings.xml"
    sarv = etree.parse(str(cfg))
    if sarv.getroot().find(W + "doNotAutoCompressPictures") is None and \
            cfg_v.find(W + "doNotAutoCompressPictures") is not None:
        ref = sarv.getroot().find(W + "themeFontLang")
        novo = etree.Element(W + "doNotAutoCompressPictures")
        (ref.addnext(novo) if ref is not None else sarv.getroot().append(novo))
        sarv.write(str(cfg), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = COPIA.with_suffix(".tmp")
    with zipfile.ZipFile(COPIA) as zi, zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            caminho = tmp / item.filename
            zo.writestr(item, caminho.read_bytes() if caminho.is_file() else zi.read(item))
    saida.replace(COPIA)
    shutil.rmtree(tmp)
    print(f"{trocados} elementos portados; Gráfico 1 em {midia}")


if __name__ == "__main__":
    main()
