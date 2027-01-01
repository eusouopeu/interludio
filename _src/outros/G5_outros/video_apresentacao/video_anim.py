"""Monta o vídeo narrado com animações: câmera no mapa (12), avaliações com marca-texto (14),
revelação dos gráficos (15, 17, 19) e contadores (15, 17).
Uso: python video_anim.py saida.mp4 [--de s] [--ate s] [--eventos]"""
import sys, os, json, re, unicodedata, subprocess, argparse, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("saida"); ap.add_argument("--de", type=float, default=0); ap.add_argument("--ate", type=float)
ap.add_argument("--eventos", action="store_true"); ap.add_argument("--tempos", default="tempos2.json")
ap.add_argument("--palavras", default="words.json"); ap.add_argument("--audio", default="narracao.wav"); ap.add_argument("--fps", type=int, default=25)
A = ap.parse_args()
W, H, FPS, GAP, XF = 1920, 1080, A.fps, 0.8, 0.4
PX = W / 20.0                       # pixels por polegada no quadro final
FONTE = lambda n, s: ImageFont.truetype(os.path.join(D, "fontes", n + ".ttf"), s)

# ------------------------------------------------------------------ tempos e palavras
tem = json.load(open(os.path.join(D, A.tempos)))
starts, files = tem["starts"], tem["files"]
words = json.load(open(os.path.join(D, A.palavras)))
def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))
stream, off = [], 0.0
for f, d in zip(files, tem["durs"]):
    stream += [(off + s, norm(w)) for s, e, w in words[f] if norm(w)]
    off += d + GAP
TOTAL = off - GAP + 3.0
fim = lambda n: starts[n] if n < len(starts) else TOTAL          # n é 1-based: fim do slide n
ini = lambda n: starts[n - 1]
def kw(n, chaves, depois=None, frac=0.5):
    """Primeiro instante, dentro do slide n, de uma das palavras (ou prefixos terminados em *)."""
    a = depois if depois is not None else ini(n)
    for t, w in stream:
        if a <= t < fim(n) and any(w == c or (c.endswith("*") and w.startswith(c[:-1])) for c in chaves):
            return t
    t = ini(n) + frac * (fim(n) - ini(n))
    print(f"  aviso: {chaves} não achada no slide {n}; usando {t:.1f}s")
    return t

# ------------------------------------------------------------------ imagens
cache = {}
def img(caminho):
    if caminho not in cache:
        cache[caminho] = np.asarray(Image.open(os.path.join(D, caminho)).convert("RGB"), dtype=np.uint8)
    return cache[caminho]
base = lambda n: img(f"base/s-{n:02d}.png")
est = lambda k: img(f"est/{k}.png")
meta = json.load(open(os.path.join(D, "est", "meta.json")))
ease = lambda x: 0.5 - 0.5 * np.cos(np.pi * min(max(x, 0), 1))
ease_out = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3

def mistura(a, b, x):
    return (a.astype(np.float32) * (1 - x) + b.astype(np.float32) * x).astype(np.uint8)

# ------------------------------------------------------------------ linhas do tempo dos estados
def linha_do_tempo(n):
    if n == 12:
        t0 = ini(12)
        t63 = kw(12, ["63"], frac=0.25)
        tapr = kw(12, ["aprovados"], depois=t63, frac=0.3)
        ondas = np.linspace(t0 + 1.2, t63 - 0.6, 4)
        tb2 = kw(12, ["b2"], depois=tapr, frac=0.35)
        return [("m0", t0)] + [(f"m{k + 1}", float(t)) for k, t in enumerate(ondas)] + \
               [("m5", t63), ("m6", tapr), ("m7", max(tb2, tapr + 2.8) + 0.9)], {"sal": tapr, "b2": max(tb2, tapr + 2.8)}
    if n == 15:
        t360 = kw(15, ["360", "3"], depois=kw(15, ["3850", "38"], frac=0.6), frac=0.75)
        t134 = kw(15, ["134", "1"], depois=t360 + 0.5, frac=0.8)
        t27 = kw(15, ["27"], depois=t134, frac=0.85)
        return [("e0", ini(15)), ("e1", t360), ("e2", t134), ("e3", t27 - 0.9), ("e4", t27), ("e5", t27 + 1.6)], {}
    if n == 17:
        t391 = kw(17, ["391"], frac=0.05)
        tref = kw(17, ["reforma"], depois=t391, frac=0.08)
        tpre = kw(17, ["preoperacionais", "pre*"], depois=tref, frac=0.1)
        tcap = kw(17, ["capital"], depois=tpre, frac=0.12)
        t834 = kw(17, ["834"], depois=tcap, frac=0.2)
        t542 = kw(17, ["542"], depois=t834, frac=0.3)
        t53 = kw(17, ["53"], depois=t542, frac=0.35)
        return [("k0", ini(17)), ("k1", t391), ("k2", tref), ("k3", tpre), ("k4", tcap), ("k5", tcap + 1.4),
                ("k6", t834), ("k7", t542), ("k8", t53)], {}
    if n == 19:
        tg = kw(19, ["contingencia"], frac=0.6)
        return [("g0", ini(19)), ("g1", tg)] + [(f"g{2 + j}", tg + 0.8 + 0.55 * j) for j in range(6)], {}
    return None, {}

LT, EV = {}, {}
for n in (12, 15, 17, 19):
    LT[n], EV[n] = linha_do_tempo(n)
EV[14] = {"elogio": kw(14, ["elogio"], frac=0.3), "critica": kw(14, ["critica"], frac=0.4)}
EV[14]["fim"] = kw(14, ["isso"], depois=EV[14]["critica"], frac=0.55)
if A.eventos:
    for n in LT: print(n, [(k, round(t, 1)) for k, t in LT[n]], {k: round(v, 1) for k, v in EV[n].items()})
    print(14, {k: round(v, 1) for k, v in EV[14].items()})
    sys.exit()

def quadro_estados(n, t):
    lt = LT[n]
    atual = 0
    for i, (k, tk) in enumerate(lt):
        if t >= tk: atual = i
    k, tk = lt[atual]
    novo = est(k)
    if atual == 0: return novo, False, k
    ant = est(lt[atual - 1][0])
    m = meta[k]; dur = 0.7 if m["trans"].startswith("wipe") else 0.45
    x = (t - tk) / dur
    if x >= 1: return novo, False, k
    if m["trans"] == "fade" or not m["bbox"]:
        return mistura(ant, novo, ease(x)), True, k
    esc = novo.shape[1] / 20.0
    x0, y0, x1, y1 = [int(round(v * esc)) for v in m["bbox"]]
    out = ant.copy()
    if m["trans"] == "wipe":
        xc = x0 + int((x1 - x0) * ease_out(x)); out[y0:y1, x0:xc] = novo[y0:y1, x0:xc]
    else:  # wipe_up: sobe do pé do degrau
        yc = y1 - int((y1 - y0) * ease_out(x)); out[yc:y1, x0:x1] = novo[yc:y1, x0:x1]
    return out, True, k

# ------------------------------------------------------------------ câmera do slide 12
def camera(t):
    C0, C1, C2 = (5.52, 6.55, 7.3), (8.33, 6.35, 3.4), (10.0, 5.625, 11.25)
    sal, b2 = EV[12]["sal"], EV[12]["b2"]
    if t < sal: c = C0
    elif t < sal + 1.4: c = interp(C0, C1, ease((t - sal) / 1.4))
    elif t < b2: c = C1
    else: c = interp(C1, C2, ease((t - b2) / 2.0))
    return c, t < b2 + 2.0
def interp(a, b, x):
    return (a[0] + (b[0] - a[0]) * x, a[1] + (b[1] - a[1]) * x, float(np.exp(np.log(a[2]) + (np.log(b[2]) - np.log(a[2])) * x)))
MARG = 3.0                                   # margem em polegadas, na cor do fundo, para a câmera não sair do slide
def recorte(arr, c):
    cx, cy, h = c; w = h * 16 / 9; e = arr.shape[1] / 20.0
    cx = min(max(cx, w / 2 - MARG), 20 + MARG - w / 2); cy = min(max(cy, h / 2 - MARG), 11.25 + MARG - h / 2)
    if h >= 11.2: cx, cy = 10.0, 5.625
    m = int(MARG * e)
    im = Image.fromarray(arr)
    if (cx - w / 2) < 0 or (cy - h / 2) < 0 or (cx + w / 2) > 20 or (cy + h / 2) > 11.25:
        fundo = tuple(int(v) for v in arr[5, 5])
        big = Image.new("RGB", (arr.shape[1] + 2 * m, arr.shape[0] + 2 * m), fundo); big.paste(im, (m, m)); im, off = big, m
    else:
        off = 0
    box = ((cx - w / 2) * e + off, (cy - h / 2) * e + off, (cx + w / 2) * e + off, (cy + h / 2) * e + off)
    box = (max(0.0, box[0]), max(0.0, box[1]), min(im.width, box[2]), min(im.height, box[3]))
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=box))

# ------------------------------------------------------------------ contadores
def regiao_numero(cheio, vazio, caixa):
    x0, y0, x1, y1 = [int(v * PX) for v in caixa]
    d = np.abs(cheio[y0:y1, x0:x1].astype(int) - vazio[y0:y1, x0:x1].astype(int)).sum(2) > 40
    ys, xs = np.nonzero(d)
    return (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)
def prepara_contador(n, vazio_k, caixa, final, fmt, alvo, cor, t0):
    cheio, vazio = base(n), est(vazio_k)
    bb = regiao_numero(cheio, vazio, caixa)
    alt = bb[3] - bb[1]
    tam, f = 40, None
    for tam in range(40, 200):                       # mesmo corpo da renderização: altura da tinta igual
        f = FONTE("RubikBold", tam); b = f.getbbox(final)
        if b[3] - b[1] >= alt: break
    b = f.getbbox(final)
    return dict(bb=bb, f=f, fmt=fmt, alvo=alvo, cor=cor, t0=t0, cx=(bb[0] + bb[2]) / 2, base_y=bb[3] - b[3], n=n)
CONT = {
    15: [prepara_contador(15, "e5", (13.9, 4.0, 18.5, 5.0), "834", lambda v: f"{v:.0f}", 834, (0x58, 0x1C, 0x87), ini(15) + 0.6)],
    17: [prepara_contador(17, "k8", (1.5, 4.5, 7.2, 5.7), "R$ 818 mil", lambda v: f"R$ {v:.0f} mil", 818, (0xD8, 0xB4, 0xFE), ini(17) + 0.6),
         prepara_contador(17, "k8", (7.7, 4.5, 12.8, 5.7), "51,72%", lambda v: f"{v:.2f}%".replace(".", ","), 51.72, (0xD8, 0xB4, 0xFE), ini(17) + 0.9),
         prepara_contador(17, "k8", (13.3, 4.5, 18.5, 5.7), "3,51 anos", lambda v: f"{v:.2f} anos".replace(".", ","), 3.51, (0xD8, 0xB4, 0xFE), ini(17) + 1.2)],
}
DUR_C = 1.8
def aplica_contadores(n, arr, t):
    out = np.array(arr); anim = False; feitos = []
    for c in CONT[n]:
        x = (t - c["t0"]) / DUR_C; x0, y0, x1, y1 = c["bb"]
        feitos.append(x >= 1 if x > 0 else -1)
        if x >= 1:
            out[y0:y1, x0:x1] = base(n)[y0:y1, x0:x1]
        elif x > 0:
            anim = True; im = Image.fromarray(out)
            s = c["fmt"](c["alvo"] * ease_out(x)); b = c["f"].getbbox(s)
            ImageDraw.Draw(im).text((c["cx"] - (b[0] + b[2]) / 2, c["base_y"]), s, font=c["f"], fill=c["cor"])
            out = np.array(im)
    return out, anim, tuple(feitos)

# ------------------------------------------------------------------ avaliações com marca-texto (slide 14)
AVAL = [
    dict(nota=5, tit="Elogio ao atendimento", media="nota média com elogio ao atendimento: 4,88",
         texto="Atendimento e experiência muito incríveis!! Os funcionários são todos muito simpáticos e atenciosos, "
               "explicam os jogos com toda calma do mundo e a comida muito saborosa!",
         grifo=["explicam os jogos com toda calma do mundo"]),
    dict(nota=1, tit="Crítica ao atendimento", media="nota média com crítica ao atendimento: 1,93",
         texto="Péssimo atendimento, lugar lotado, atendente nao se dispos a apresentar o local e disse que so poderia "
               "entrar ou jogar com alguém que ja estivesse em mesa. Nunca mais volto",
         grifo=["Péssimo atendimento", "atendente nao se dispos a apresentar o local"]),
]
F_TXT, F_B, F_P = FONTE("Poppins", 40), FONTE("PoppinsBold", 26), FONTE("Poppins", 26)
def estrela(dr, cx, cy, r, cor):
    pts = []
    for i in range(10):
        a = -np.pi / 2 + i * np.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    dr.polygon(pts, fill=cor)
def layout(av, larg):
    """Posição de cada palavra e quais estão grifadas, em ordem de leitura."""
    pal = av["texto"].split(" "); linhas, cur = [], []
    for p in pal:
        tst = " ".join(cur + [p])
        if cur and F_TXT.getlength(tst) > larg: linhas.append(cur); cur = [p]
        else: cur.append(p)
    linhas.append(cur)
    grif = set()
    for g in av["grifo"]:
        gp = g.split(" ")
        for i in range(len(pal) - len(gp) + 1):
            if [norm(x) for x in pal[i:i + len(gp)]] == [norm(x) for x in gp]: grif |= set(range(i, i + len(gp)))
    itens, k = [], 0
    for li, ln in enumerate(linhas):
        x = 0
        for p in ln:
            w = F_TXT.getlength(p); itens.append((li, x, w, p, k in grif)); x += w + F_TXT.getlength(" "); k += 1
    return itens, len(linhas)
CARD_W, PAD, LH = 1240, 64, 62
for av in AVAL:
    av["itens"], av["nl"] = layout(av, CARD_W - 2 * PAD)
    av["h"] = PAD + 50 + 30 + av["nl"] * LH + 40 + 50 + PAD
def cartao(av, prog):
    """Cartão RGBA; prog de 0 a 1 é quanto do grifo já foi passado."""
    w, h = CARD_W, av["h"]
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sombra = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sombra).rounded_rectangle((30, 40, 30 + w, 40 + h), 28, fill=(20, 0, 40, 110))
    im = Image.alpha_composite(im, sombra.filter(ImageFilter.GaussianBlur(18)))
    dr = ImageDraw.Draw(im); ox, oy = 30, 30
    dr.rounded_rectangle((ox, oy, ox + w, oy + h), 28, fill=(255, 255, 255, 255))
    y = oy + PAD
    dr.text((ox + PAD, y), "AVALIAÇÃO NO GOOGLE MAPS · BLOCO B2", font=F_B, fill=(0x7E, 0x22, 0xCE))
    for i in range(5):
        estrela(dr, ox + w - PAD - 22 - (4 - i) * 46, y + 16, 19, (0xF5, 0x9E, 0x0B) if i < av["nota"] else (0xE2, 0xE8, 0xF0))
    y += 50 + 30
    grif = [it for it in av["itens"] if it[4]]
    tot = sum(it[2] for it in grif); feito = prog * tot
    for li, x, pw, p, g in av["itens"]:
        if g and feito > 0:
            ww = min(pw + (F_TXT.getlength(" ") if it_next_grif(av, li, x) else 0), feito) if True else 0
            dr.rectangle((ox + PAD + x - 4, y + li * LH + 6, ox + PAD + x + ww + 2, y + li * LH + LH - 2), fill=(0xFD, 0xE0, 0x47, 255))
            feito -= pw
    for li, x, pw, p, g in av["itens"]:
        dr.text((ox + PAD + x, y + li * LH), p, font=F_TXT, fill=(0x33, 0x41, 0x55))
    y += av["nl"] * LH + 40
    dr.line((ox + PAD, y, ox + w - PAD, y), fill=(0xE2, 0xE8, 0xF0), width=2)
    dr.text((ox + PAD, y + 20), av["tit"], font=F_B, fill=(0x58, 0x1C, 0x87))
    tm = F_P.getlength(av["media"])
    dr.text((ox + w - PAD - tm, y + 20), av["media"], font=F_P, fill=(0x64, 0x74, 0x8B))
    return im
def it_next_grif(av, li, x):
    its = av["itens"]
    for i, it in enumerate(its):
        if it[0] == li and it[1] == x:
            return i + 1 < len(its) and its[i + 1][4] and its[i + 1][0] == li
    return False
ROXO_F = np.array([0x2E, 0x10, 0x4A], np.float32)
def aplica_avaliacoes(arr, t):
    e = EV[14]
    seq = [(AVAL[0], e["elogio"], e["critica"]), (AVAL[1], e["critica"], max(e["fim"], e["critica"] + 7))]
    esc = 0.0; ativo = None
    for av, a, b in seq:
        if a <= t < b + 0.5:
            ativo = (av, a, b)
    if ativo is None:
        # escurecimento entra 0,4 s antes do primeiro cartão e sai depois do último
        return arr, False
    av, a, b = ativo
    entra = ease((t - a) / 0.5); sai = ease((t - b) / 0.5) if t >= b else 0
    vis = entra * (1 - sai)
    pri, ult = seq[0][1], seq[-1][2]
    dim = ease((t - pri) / 0.5) * (1 - (ease((t - ult) / 0.5) if t >= ult else 0))
    f = arr.astype(np.float32) * (1 - 0.62 * dim) + ROXO_F * 0.62 * dim
    im = Image.fromarray(f.astype(np.uint8)).convert("RGBA")
    c = cartao(av, ease_out((t - a - 0.9) / 1.6))
    if vis < 1:
        al = np.asarray(c).copy(); al[..., 3] = (al[..., 3] * vis).astype(np.uint8); c = Image.fromarray(al)
    dy = int(40 * (1 - vis))
    im.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2 + dy))
    return np.asarray(im.convert("RGB")), True

# ------------------------------------------------------------------ quadro de um slide no instante t
def quadro_slide(n, t):
    anim, sig = False, [n]
    if n in LT:
        arr, anim, k = quadro_estados(n, t); sig.append(k)
    else:
        arr = base(n)
    if n == 12:
        c, mov = camera(t); sig.append(tuple(round(v, 4) for v in c))
        arr = recorte(arr, c); anim = anim or mov
    if n in CONT:
        arr, a2, f = aplica_contadores(n, arr, t); anim = anim or a2; sig.append(f)
    if n == 14:
        arr, a3 = aplica_avaliacoes(arr, t); anim = anim or a3
    return arr, (None if anim else tuple(sig))

def slide_em(t):
    n = 1
    while n < len(starts) and t >= starts[n]: n += 1
    return n

# ------------------------------------------------------------------ áudio e codificação
aud = json.load(open(os.path.join(D, "audio.json")))
de, ate = A.de, A.ate or TOTAL
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-ss", str(de), "-t", str(ate - de), "-i", os.path.join(D, A.audio),
       "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "160k", "-shortest", A.saida]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
ult_chave, ult_bytes = None, None
nq = int((ate - de) * FPS)
for i in range(nq):
    t = de + i / FPS
    n = slide_em(t)
    arr, chave = quadro_slide(n, t)
    if n > 1 and t - ini(n) < XF:
        prev, _ = quadro_slide(n - 1, ini(n) - 1e-3)
        arr = mistura(prev, arr, ease((t - ini(n)) / XF)); chave = None
    if chave is not None and chave == ult_chave:
        pr.stdin.write(ult_bytes)
    else:
        b = np.ascontiguousarray(arr, dtype=np.uint8).tobytes(); pr.stdin.write(b)
        ult_chave, ult_bytes = chave, b
    if i % (FPS * 60) == 0: print(f"{t / 60:5.1f} min", flush=True)
pr.stdin.close(); pr.wait()
print("ok", A.saida)
