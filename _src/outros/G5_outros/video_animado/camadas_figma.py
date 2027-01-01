"""Camadas animáveis a partir dos slides do Figma (deck em vigor desde 17/12/2026) e linha do tempo sincronizada com a fala.

Uso: python3 camadas_figma.py pasta_de_trabalho pasta_do_audio
- pasta_de_trabalho: plano.json (grupos de cada slide, extraídos do Figma) e var/vNN.png (a grade de slides exportada
  do Figma em 1920 px por slide, com os grupos de índice >= NN em opacidade 0, na cópia da página "_video (temporária)").
- pasta_do_audio: a pasta do video_estatico.sh (seg/aNN.wav, seg/lNN.txt, rap/<clipe>.wav, palavras/<clipe>.txt,
  narracao.wav), cuja narração é a mesma do vídeo de 16/12.
Grava, na pasta de trabalho, camadas/ e linha.js (lidos pelo player.html) e copia narracao.wav.

Mesma lógica do camadas.py (que lia o pptx): a camada do grupo j é a diferença entre as variantes j e j+1, recortada
na caixa do grupo; o gatilho é a primeira palavra falada que está no texto do grupo; números grandes contam de zero;
tabelas entram linha a linha com foco na linha citada; a escada do VPL = 0 é desenhada na matriz.
O Figma tem 34 quadros para os 32 slides da fala: o slide 8 da fala vira os quadros 8 (até o mapa) e 9 (blocos B2 a
B5, a partir do Q37), e o 11 vira os quadros 12 (taxa) e 12-b (cesta e gasto, a partir do Q55, com fusão).
"""
import json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np
from PIL import Image

W = Path(sys.argv[1]).resolve(); A = Path(sys.argv[2]).resolve(); C = W / "camadas"; C.mkdir(exist_ok=True)
PLANO = json.loads((W / "plano.json").read_text())
SX = 1920 / 1428
FIXOS = {0, 32, 33}            # capa, referências e encerramento ficam inteiros
ATRASO_WHISPER, ESCALONA, CHICOTE, PRIMEIRO = 0.15, 0.18, 0.55, 3.0
JUNTOS = {14}                  # matriz ERRC: tudo de uma vez
ABERTURA = {17: 3}             # os 3 cards do salão entram logo após a fusão
PASSO_LINHA = {25: 0.3}
TRANSICAO = {12: "funde", 17: "funde", 25: "funde"}
FRONTEIRA = {25: ("Q113", 5.5)}
SEM_CONTAGEM = {1, 3, 26}
DIVISAO = {7: "Q37", 11: "Q55"}   # quadro que divide a fala de um slide com o seguinte, e o 1º clipe do seguinte


def fala_do_quadro(i):
    """Número do slide da fala (seg/aNN) de cada quadro do Figma."""
    if i <= 7: return i + 1
    if i == 8: return 8
    if i <= 11: return i
    if i == 12: return 11
    return i - 1


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


def norm(t):
    t = unicodedata.normalize("NFD", t.lower()); t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w,%]", "", t).replace(",", "").replace("%", "")


def palavras(clipe):
    out = []
    for ln in (A / "palavras" / f"{clipe}.txt").read_text().splitlines():
        m = re.match(r"\[(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)\]\s*(.*)", ln)
        if m and m.group(7).strip():
            out.append((int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)), norm(m.group(7))))
    return out


PARADAS = set("para pela pelo como entre sobre mais menos cada ainda desse dessa nesse nessa esse essa este esta isso "
              "foram sera pode podem todas todos quando onde cujo cuja apenas tambem porque depois antes".split())


def fichas(texto):
    fs = []
    for p in re.findall(r"[\wÀ-ÿ%,]+", texto):
        n = norm(p)
        if n.isdigit() or re.fullmatch(r"[a-z]\d", n): fs.append((n, 3))   # números e códigos de bloco (B2, B5)
        elif len(n) >= 5 and n not in PARADAS: fs.append((n, 1))
    return fs


# 1. Trechos de áudio de cada slide da fala, com o início de cada clipe
trechos = {}
for L in sorted((A / "seg").glob("l*.txt")):
    n = int(L.stem[1:]); t = 0.0; itens = []
    for ln in L.read_text().splitlines():
        f = Path(ln.split("'")[1]); d = dur(f)
        itens.append((f.stem if f.parent.name == "rap" else None, t, d)); t += d
    trechos[n] = dict(itens=itens, dur=dur(A / f"seg/a{n:02d}.wav"))

quadros = []; t0 = 0.0
for i in range(len(PLANO)):
    n = fala_do_quadro(i); tr = trechos[n]; ini_slide = 0.0; fim_slide = tr["dur"]
    if i in DIVISAO or i - 1 in DIVISAO:
        corte_clipe = DIVISAO.get(i) or DIVISAO[i - 1]
        k = [x[0] for x in tr["itens"]].index(corte_clipe)
        corte = tr["itens"][k][1] - tr["itens"][k - 1][2] / 2   # meio da pausa antes do clipe
        if i in DIVISAO: fim_slide = corte
        else: ini_slide = corte
    clipes = [(c, a - ini_slide) for c, a, d in tr["itens"] if c and ini_slide <= a < fim_slide]
    fala = [(a + w0 - ATRASO_WHISPER, w) for c, a in clipes for w0, w in palavras(c)]
    quadros.append(dict(i=i, n=n, inicio=t0, ini_audio=ini_slide, dur=fim_slide - ini_slide, ini={c: a for c, a in clipes},
                        fala=fala)); t0 += fim_slide - ini_slide


# 2. Gatilhos
def numero(txt):
    m = re.fullmatch(r"([^\d]*?)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?([^\d]*)", txt.strip())
    if not m or " a " in txt: return None
    inteiro = m.group(2).replace(".", ""); dec = m.group(3) or ""
    v = float(inteiro + "." + dec) if dec else float(inteiro)
    if v < 10 and not dec: return None
    return m.group(1), v, len(dec), "." in m.group(2) or v >= 1000, m.group(4)


def gatilhos(q, gs):
    fala = q["fala"]; ant = CHICOTE; fim_fala = fala[-1][0] if fala else q["dur"] * 0.6
    principais = [g for g in gs if g.get("fx") != "conta"]
    for k, g in enumerate(principais):
        fs = dict(fichas(g["t"])); achou = None
        for tw, w in fala:
            if tw >= ant - 0.05 and w in fs and (fs[w] == 3 or len(w) >= 6): achou = tw; break
        if achou is None: achou = ant + (fim_fala - ant) / (len(principais) - k + 1)
        if k == 0: achou = min(achou, PRIMEIRO)
        if k < ABERTURA.get(q["i"], 0): achou = CHICOTE + k * ESCALONA
        g["tt"] = max(achou, ant + (ESCALONA if k else 0)); ant = g["tt"]
    tab = [g for g in principais if g.get("tab")]
    if tab:
        fora = [g["tt"] for g in principais if not g.get("tab")]
        ini = min(tab[0]["tt"], max(fora + [CHICOTE]) + 0.4)
        passo = PASSO_LINHA.get(q["i"]) or min(0.9, max(0.25, (0.65 * fim_fala - ini) / max(1, len(tab))))
        for k, g in enumerate(tab): g["tt"] = ini + k * passo; g["fx"] = "fade"
    if q["i"] in JUNTOS:
        for g in principais: g["tt"] = principais[0]["tt"]
    dono = None
    for g in gs:   # números: logo depois do grupo dono
        if g.get("fx") == "conta":
            g["tt"] = dono["tt"] + (0.45 if dono.get("fx", "sobe") == "sobe" else 0.2)
            num = numero(g["c"]["txt"]) if q["i"] not in SEM_CONTAGEM else None
            if not num: g["fx"] = "sobe"; g["tt"] = dono["tt"]; g["sem_conta"] = True
            else: g["num"] = num
        else: dono = g
        g["tt"] = max(g["tt"], CHICOTE) + g.get("at", 0)


# 3. Variantes (grade do Figma) recortadas por quadro
NV = max(len(q["g"]) for q in PLANO)
grades = [Image.open(W / f"var/v{v:02d}.png").convert("RGB") for v in range(NV + 1)]


def recorte(v, i):
    x = (i % 4) * 1528 * SX; y = (i // 4) * 910 * SX
    im = grades[v].crop((round(x), round(y), round(x + 1428 * SX), round(y + 810 * SX))).resize((1920, 1080), Image.LANCZOS)
    return np.asarray(im).astype(np.int16)


def fronteira(q, cel):
    neg = [c for c in cel if c[4] < 0]; ys = sorted({c[1] for c in cel}); xs = sorted({c[0] for c in cel})
    alt = min(b - a for a, b in zip(ys, ys[1:])); pts = []
    for y in ys:
        ns = [c for c in neg if c[1] == y]
        if not ns: pts.append([xs[0] - 4, pts[-1][1]]); break
        xb = max(c[2] for c in ns) + 2; pts += [[xb, y - 2], [xb, y - 2 + alt]]
    clipe, atraso = FRONTEIRA[q["i"]]
    return dict(t=round(q["ini"][clipe] + atraso, 3), pts=pts, negativas=[[c[0], c[1], c[2] - c[0], c[3] - c[1]] for c in neg])


linha = []
for q in quadros:
    i = q["i"]; pl = PLANO[i]; gs = [] if i in FIXOS else pl["g"]; n = i + 1
    if gs: gatilhos(q, gs)
    q["tt"] = [round(g["tt"], 3) for g in gs]
    if i in FRONTEIRA: q["tt_fronteira"] = round(q["ini"][FRONTEIRA[i][0]] + FRONTEIRA[i][1], 3)
    base = recorte(0, i).copy(); cheio = recorte(len(pl["g"]), i); dentro = np.zeros(base.shape[:2], bool)
    for g in gs:
        x0, y0, x1, y1 = g["cx"]; dentro[max(0, y0 - 24):min(1080, y1 + 24), max(0, x0 - 24):min(1920, x1 + 24)] = True
    if not gs: base = cheio
    base[~dentro] = cheio[~dentro]
    Image.fromarray(base.astype(np.uint8)).save(C / f"s{n:02d}_base.png")
    cams = []; ant_img = recorte(0, i)
    for j, g in enumerate(gs):
        a, b = ant_img, recorte(j + 1, i); ant_img = b
        m = np.abs(b - a).max(axis=2) > 3
        x0, y0, x1, y1 = g["cx"]; fora = np.ones_like(m)
        fora[max(0, y0 - 24):min(1080, y1 + 24), max(0, x0 - 24):min(1920, x1 + 24)] = False; m[fora] = False
        if not m.any(): print(f"quadro {n}: grupo {g['n']} não muda nada"); continue
        m = np.pad(m, 1); m = m[1:-1, 1:-1] | m[:-2, 1:-1] | m[2:, 1:-1] | m[1:-1, :-2] | m[1:-1, 2:]
        ys, xs = np.nonzero(m); ya, yb, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = np.dstack([b[ya:yb, xa:xb], m[ya:yb, xa:xb] * 255]).astype(np.uint8)
        f = f"s{n:02d}_{j:02d}.png"; Image.fromarray(rgba, "RGBA").save(C / f)
        cam = dict(src=f, x=int(xa), y=int(ya), w=int(xb - xa), h=int(yb - ya), t=round(g["tt"], 3), fx=g.get("fx", "sobe"), nome=g["n"])
        if "num" in g:
            pre, v, dec, mil, suf = g["num"]; c = g["c"]
            cam["conta"] = dict(pre=pre, v=v, dec=dec, mil=mil, suf=suf, pt=round(c["pt"] * 0.75, 1), fonte=c["fonte"],
                                cor=c["cor"].lstrip("#").upper(), alinha=c["alinha"])
        if g.get("tab") and not g["n"].startswith(("moldura", "cab", "lin0")): cam["lin"] = True; cam["txt"] = g["t"]
        cams.append(cam)
    extra = dict(trans=TRANSICAO.get(i, "chicote"))
    focos = []
    for k, c in enumerate(cams):
        if not c.get("lin"): continue
        chaves = {norm(p) for p in re.findall(r"[\wÀ-ÿ,]+", c.pop("txt"))}
        chaves = {x for x in chaves if (x.isdigit() and len(x) >= 3) or (len(x) >= 5 and x not in PARADAS)}
        for tw, w in q["fala"]:
            if tw > c["t"] - 4 and any(w == ch or w in (ch + "s", ch + "es") or ch in (w + "s", w + "es") for ch in chaves):
                a = max(tw, c["t"] + 0.4); focos.append([round(a, 3), round(a + 3.0, 3), k]); break
    for c in cams: c.pop("txt", None)
    focos.sort()
    for a, b in zip(focos, focos[1:]): a[1] = min(a[1], b[0])
    if focos: extra["focos"] = focos
    if i in FRONTEIRA: extra["fronteira"] = fronteira(q, pl["cel"])
    linha.append(dict(n=n, inicio=round(q["inicio"], 3), dur=round(q["dur"], 3), base=f"s{n:02d}_base.png", camadas=cams, **extra))

(W / "linha.js").write_text("window.LINHA = " + json.dumps(linha, ensure_ascii=False) + ";\n"
                            f"window.DURACAO = {sum(q['dur'] for q in quadros):.3f};\n")
shutil.copy(A / "narracao.wav", W / "narracao.wav")
(W / "quadros.json").write_text(json.dumps([dict(i=q["i"], inicio=q["inicio"], dur=q["dur"], leg=PLANO[q["i"]]["leg"], tt=q.get("tt", []),
                                                 **({"tt_fronteira": q["tt_fronteira"]} if "tt_fronteira" in q else {})) for q in quadros]))
for s in linha:
    print(f"quadro {s['n']:2d} {s['inicio']:7.1f} s  " + "  ".join(f"{c['nome'][:10]}@{c['t']:.1f}{'' if c['fx'] == 'sobe' else '/' + c['fx']}" for c in s["camadas"]))
print(f"total {sum(q['dur'] for q in quadros):.1f} s; narração {dur(A / 'narracao.wav'):.1f} s; {sum(len(s['camadas']) for s in linha)} camadas")
