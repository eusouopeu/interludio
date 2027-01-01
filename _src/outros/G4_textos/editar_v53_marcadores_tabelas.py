"""
TCC_luderia_v53_alteracoes-parecer.docx, 12/12/2026: marcadores das Tabelas 14 a 17 desalinhados desde o v53.

Antes: _Lista_Tabela_14h na Tabela 14, _Lista_Tabela_14 na 15, _Lista_Tabela_16m na 16 e _Lista_Tabela_15 na 17,
de modo que "Tabela 15" no texto levava à Tabela 17. Aqui cada legenda volta a ter o marcador do próprio número,
todo link cujo texto é só o número (ou a entrada da lista) passa a apontar para o marcador desse número, os links
que envolviam texto corrido por engano viram texto comum, e as remissões que ainda faltavam ganham link.

Uso: python3 _src/outros/G4_textos/editar_v53_marcadores_tabelas.py (depois de editar_v53_quadros_links.py)
"""
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editar_v53_auditorias import DOCX  # noqa: E402
from editar_v53_quadros_links import ALVO, ITEM, PAT, dividir_e_ligar, em_link, ligar_remissoes, q, texto  # noqa: E402

TIPOS = r"(Tabela|Quadro|Figura|Grafico|Equacao)"


def alinhar_marcadores(corpo):
    """Cada legenda "Tabela n –" (e demais tipos) fica com o marcador _Lista_<Tipo>_n."""
    trocas = {}
    for b in corpo.iter(q("bookmarkStart")):
        nome = b.get(q("name")) or ""
        m = re.fullmatch(rf"_Lista_{TIPOS}_(\w+)", nome)
        if not m:
            continue
        p = b.getparent()
        leg = re.match(r"^(Tabela|Quadro|Figura|Gráfico|Equação) ([A-Z]?\d+) –", texto(p))
        if not leg:
            continue
        certo = f"_Lista_{m.group(1)}_{leg.group(2)}"
        if certo != nome:
            trocas[nome] = certo
    for b in corpo.iter(q("bookmarkStart")):
        if b.get(q("name")) in trocas:
            b.set(q("name"), trocas[b.get(q("name"))])
    for it in corpo.iter(q("instrText")):
        s = it.text or ""
        m = re.search(r"PAGEREF (\S+)", s)
        if m and m.group(1) in trocas:
            it.text = s.replace(m.group(1), trocas[m.group(1)])
    return trocas


def corrigir_links(corpo, marcadores):
    redirecionados, desfeitos = 0, []
    for h in list(corpo.iter(q("hyperlink"))):
        a = h.get(q("anchor")) or ""
        m = re.fullmatch(rf"_Lista_{TIPOS}_(\w+)", a)
        if not m:
            continue
        s = texto(h).strip()
        num = None
        if re.fullmatch(r"[A-Z]?\d+", s):
            num = s
        else:
            e = re.match(r"^(?:Tabela|Quadro|Figura|Gráfico|Equação) ([A-Z]?\d+)( –|$)", s)
            if e:
                num = e.group(1)
        if num is None:  # link que envolve texto corrido: vira texto comum
            pai = h.getparent()
            i = pai.index(h)
            for filho in list(h):
                pai.insert(i, filho)
                i += 1
            pai.remove(h)
            desfeitos.append(s[:40])
            continue
        certo = f"_Lista_{m.group(1)}_{num}"
        if certo != a and certo in marcadores:
            h.set(q("anchor"), certo)
            redirecionados += 1
    return redirecionados, desfeitos


def ligar_entre_runs(corpo, marcadores):
    """Remissão cujo nome e número estão em runs diferentes ("Tabela " | "15"): casa no texto do parágrafo."""
    els = list(corpo)
    inicio = next(k for k, e in enumerate(els) if e.tag == q("p") and texto(e).strip() == "1 INTRODUÇÃO")
    ref = next(k for k, e in enumerate(els) if k > inicio and e.tag == q("p") and texto(e).strip() == "REFERÊNCIAS")
    apx = next(k for k, e in enumerate(els) if k > ref and e.tag == q("p") and texto(e).startswith("APÊNDICE"))
    feitos = []
    for k, bloco in enumerate(els):
        if not (inicio <= k < ref or k >= apx):
            continue
        for p in ([bloco] if bloco.tag == q("p") else list(bloco.iter(q("p")))):
            if re.match(r"^(Quadro|Tabela|Figura|Gráfico) [A-Z]?\d+ –", texto(p)) or p.find(f".//{q('instrText')}") is not None:
                continue
            mudou = True
            while mudou:
                mudou = False
                ts, pos = [], 0
                for t in p.iter(q("t")):
                    ts.append((t, pos, em_link(t)))
                    pos += len(t.text or "")
                s = "".join(t.text or "" for t, _, _ in ts)
                for m in PAT.finditer(s):
                    for it in re.finditer(ITEM, m.group(2)):
                        a, b = m.start(2) + it.start(), m.start(2) + it.end()
                        alvo = ALVO[m.group(1)].format(it.group().replace(".", "_"))
                        if alvo not in marcadores:
                            continue
                        dono = [(t, o, l) for t, o, l in ts if o <= a < o + len(t.text or "")]
                        if not dono or dono[0][2]:
                            continue
                        t, o, _ = dono[0]
                        if b > o + len(t.text):
                            continue
                        dividir_e_ligar(t, a - o, b - o, anchor=alvo)
                        feitos.append(alvo)
                        mudou = True
                        break
                    if mudou:
                        break
    return feitos


def main():
    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(tmp)
        nomes = z.namelist()
    arq = tmp / "word" / "document.xml"
    arv = etree.parse(str(arq))
    corpo = arv.getroot().find(q("body"))
    trocas = alinhar_marcadores(corpo)
    marcadores = {b.get(q("name")) for b in corpo.iter(q("bookmarkStart"))}
    red, desf = corrigir_links(corpo, marcadores)
    remissoes, sem_alvo = ligar_remissoes(corpo, marcadores)
    remissoes += ligar_entre_runs(corpo, marcadores)
    arv.write(str(arq), xml_declaration=True, encoding="UTF-8", standalone=True)
    saida = DOCX.with_suffix(".tmp.docx")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in nomes:
            z.write(tmp / nome, nome)
    shutil.move(saida, DOCX)
    print("marcadores trocados:", trocas)
    print("links redirecionados:", red)
    print("links desfeitos:", desf)
    print("remissões novas:", sorted(set(remissoes)), "sem marcador:", sorted(set(sem_alvo)))


if __name__ == "__main__":
    main()
