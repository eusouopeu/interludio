"""Gera os estados intermediários (slides com partes ocultas) para a animação.
Uso: python estados.py deck.pptx pasta_saida"""
import sys, os, json, subprocess, glob
from pptx import Presentation
DECK, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
EMU = 914400

ONDAS = [["São Paulo"], ["Rio de Janeiro", "Belo Horizonte", "Brasília", "Curitiba"],
         ["Campinas", "Florianópolis", "Fortaleza", "Porto Alegre"],
         ["Belém", "Goiânia", "Recife", "Vitória", "Manaus"]]
mapa = lambda ns: {f"anim:bolha:{n}" for n in ns} | {f"anim:rot:{n}" for n in ns}
# slide: (resolução, ocultos sempre (ids), [(chave, nomes/prefixos a mostrar a partir desse estado, transição)])
PLANO = {
    12: (3840, set(), [("m0", set(), "fade")] +
         [(f"m{k + 1}", mapa(o), "fade") for k, o in enumerate(ONDAS)] +
         [("m5", {"anim:b1"}, "fade"), ("m6", mapa(["Salvador"]), "fade"), ("m7", {"anim:cartoes"}, "fade")]),
    15: (1920, {27}, [("e0", set(), "fade"), ("e1", {"anim:stat:0", "anim:stat:1"}, "fade"), ("e2", {"anim:stat:2"}, "fade"),
                      ("e3", {"anim:ocup:rotulo", "anim:ocup:trilho"}, "fade"), ("e4", {"anim:ocup:barra"}, "wipe"),
                      ("e5", {"anim:ocup:legenda"}, "fade")]),
    17: (1920, {10, 16, 22}, [("k0", set(), "fade"), ("k1", {"anim:inv:rotulo"}, "fade")] +
         [(f"k{2 + j}", {f"anim:inv:{j}"}, "wipe") for j in range(3)] +
         [("k5", {"anim:inv:3", "anim:inv:4", "anim:inv:5"}, "wipe"), ("k6", {"anim:pes:rotulo", "anim:pes:barra"}, "wipe"),
          ("k7", {"anim:pes:eq"}, "fade"), ("k8", {"anim:pes:folga"}, "fade")]),
    19: (1920, set(), [("g0", set(), "fade"), ("g1", {"anim:gat:rotulo"}, "fade")] +
         [(f"g{2 + j}", {f"anim:gat:{j}"}, "wipe_up") for j in range(6)]),
}
meta, arquivos = {}, []
for n, (res, ids_ocultos, estados) in PLANO.items():
    animaveis = None
    vis = set()
    for chave, novos, trans in estados:
        vis |= novos
        p = Presentation(DECK)
        lst = p.slides._sldIdLst
        for k, sid in enumerate(list(lst)):
            if k != n - 1: lst.remove(sid)
        sl = p.slides[0]
        caixas = []
        for s in list(sl.shapes):
            nm = s.name
            anim = nm.startswith("anim:") and nm != "anim:mapa"
            if s.shape_id in ids_ocultos or (anim and nm not in vis):
                s._element.getparent().remove(s._element)
            elif anim and nm in novos:
                caixas.append((s.left / EMU, s.top / EMU, (s.left + s.width) / EMU, (s.top + s.height) / EMU))
        bb = [min(c[0] for c in caixas), min(c[1] for c in caixas), max(c[2] for c in caixas), max(c[3] for c in caixas)] if caixas else None
        f = os.path.join(OUT, f"{chave}.pptx"); p.save(f); arquivos.append(f)
        meta[chave] = {"slide": n, "res": res, "trans": trans, "bbox": bb}
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1, ensure_ascii=False)
subprocess.run(["/Applications/LibreOffice.app/Contents/MacOS/soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT] + arquivos,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for chave, m in meta.items():
    subprocess.run(["pdftoppm", "-png", "-singlefile", "-scale-to-x", str(m["res"]), "-scale-to-y", "-1",
                    os.path.join(OUT, f"{chave}.pdf"), os.path.join(OUT, chave)], check=True)
print(len(meta), "estados")
