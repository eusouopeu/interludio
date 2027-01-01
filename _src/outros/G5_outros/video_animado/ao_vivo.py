"""Deck animado para a apresentação ao vivo: um clipe de vídeo por clique, a partir dos slides do Figma.

Uso: python3 ao_vivo.py pasta_de_trabalho
- pasta_de_trabalho: plano.json e var/vNN.png, gerados como no vídeo narrado (figma_plano.js e figma_variante.js
  na cópia da grade, página "_video (temporária)"; ver README).
Grava camadas/, linha.js (lido pelo player.html), passos.json (início e duração de cada clipe) e cliques.md
(roteiro de cliques, para conferir). Depois: clipes.py (render e montagem do pptx).

Sem narração, o tempo não vem da fala: cada slide é dividido em passos, e cada passo é um clipe que toca as
entradas daquele passo e para no último quadro até o próximo clique. O passo 0 entra sozinho com o slide (chicote ou
fusão); os demais esperam o clique. Regras dos passos (ajustáveis em JUNTOS e ANEXA):
- cada grupo animado é um passo; os números grandes contam junto com o seu cartão;
- tabela inteira num passo só, linha a linha em cascata; a escada do VPL = 0 (slide 26) é um passo à parte;
- JUNTOS: grupos que entram no mesmo passo, em cascata; ANEXA: grupos que entram com o seguinte (operadores, seta).
"""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image

W = Path(sys.argv[1]).resolve(); C = W / "camadas"; C.mkdir(exist_ok=True)
PLANO = json.loads((W / "plano.json").read_text())
SX = 1920 / 1428
FIXOS = {0, 32, 33}                 # capa, referências e encerramento: inteiros, sem passos
CHICOTE, ESCALONA, LINHA, ESPERA = 0.55, 0.22, 0.09, 0.25
T_CONTA = 1.4                       # ao vivo, o número sobe mais devagar que no vídeo narrado (0,9 s)
TRANSICAO = {12: "funde", 17: "funde", 25: "funde"}
SEM_CONTAGEM = {1, 3, 26}
# índices de quadro (0 = capa) → listas de índices de grupos principais que entram juntos
JUNTOS = {1: [[0, 1, 2, 3, 4]], 9: [[0, 1, 2]], 18: [[1, 2]], 19: [[0, 1, 2]]}
ANEXA = {"Operador", "Seta"}        # entram com o grupo seguinte
DUR = dict(sobe=0.6, fade=0.8, dir=1.1, cresce=1.2, passos=2.6, conta=T_CONTA)
FAIXAS = {(29, "prob"): [342, 394]}   # cortes em y (px) da camada do waffle: título | quadradinhos | rótulos


def numero(txt):
    m = re.fullmatch(r"([^\d]*?)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?([^\d]*)", txt.strip())
    if not m or " a " in txt: return None
    inteiro = m.group(2).replace(".", ""); dec = m.group(3) or ""
    v = float(inteiro + "." + dec) if dec else float(inteiro)
    if v < 10 and not dec: return None
    return m.group(1), v, len(dec), "." in m.group(2) or v >= 1000, m.group(4)


def corpos(c, pre, suf):
    """Corpo (px) do prefixo, do número e do sufixo, quando o texto mistura tamanhos (R$ 818 mil)."""
    if not c.get("seg"): return None
    por_car = [pt for trecho, pt in c["seg"] for _ in trecho]
    txt = "".join(t for t, _ in c["seg"]); ini = len(txt) - len(txt.lstrip())
    def em(i): return por_car[min(len(por_car) - 1, ini + i)]
    p = next((i for i, ch in enumerate(pre) if not ch.isspace()), 0)
    s = len(txt.strip()) - len(suf) + next((i for i, ch in enumerate(suf) if not ch.isspace()), 0)
    return [em(p), em(len(pre)), em(s)]


def unidades(i, gs):
    """Agrupa os grupos do plano em unidades de passo: principal + números que contam + partes anexas."""
    us = []
    for k, g in enumerate(gs):
        if g.get("fx") == "conta" or g["n"] in ("barras", "valores"): us[-1]["gs"].append(k); continue
        if g.get("tab") and us and us[-1].get("tab"): us[-1]["gs"].append(k); continue
        us.append(dict(gs=[k], tab=bool(g.get("tab")), nome=g["n"]))
    # JUNTOS (índices de unidades principais, na ordem do plano)
    for grupo in sorted(JUNTOS.get(i, []), reverse=True):
        a, b = grupo[0], grupo[-1]
        us[a:b + 1] = [dict(gs=[k for u in us[a:b + 1] for k in u["gs"]], tab=False, nome=us[a]["nome"], cascata=True)]
    j = 0
    while j < len(us) - 1:
        if us[j]["nome"] in ANEXA: us[j + 1]["gs"] = us[j]["gs"] + us[j + 1]["gs"]; us[j + 1]["cascata"] = True; del us[j]
        else: j += 1
    return us


# 1. Passos e tempos locais de cada grupo
quadros = []; t0 = 0.0
for p in PLANO:
    i = p["i"]; gs = [] if i in FIXOS else p["g"]
    entra = 0.0 if i == 0 else CHICOTE
    passos = []; t = 0.0
    us = unidades(i, gs) if gs else []
    if i == 25 and us: us.append(dict(gs=[], fronteira=True, nome="VPL = 0"))
    if not us: passos.append(dict(ini=0.0, dur=entra + ESPERA if entra else 1 / 30, nomes=[]))
    for n, u in enumerate(us):
        ini = t; base = ini + (entra if n == 0 else 0.0) + (0.1 if n else 0.0); fim = base
        prin = [k for k in u["gs"] if gs[k].get("fx") != "conta"]
        dono = None
        for ordem, k in enumerate(u["gs"]):
            g = gs[k]
            if g.get("fx") == "conta":
                g["tt"] = dono["tt"] + (0.45 if dono.get("fx", "sobe") == "sobe" else 0.25)
                num = numero(g["c"]["txt"]) if i not in SEM_CONTAGEM else None
                if num: g["num"] = num
                else: g["fx"] = "sobe"; g["tt"] = dono["tt"]
            else:
                pos = prin.index(k)
                passo_cascata = LINHA if u.get("tab") else ESCALONA if (u.get("cascata") or len(prin) > 1) else 0
                g["tt"] = base + pos * passo_cascata
                if u.get("tab"): g["fx"] = "fade"
                dono = g
            g["tt"] += g.get("at", 0)
            fim = max(fim, g["tt"] + DUR.get(g.get("fx", "sobe"), 0.6))
            if (i, g["n"]) in FAIXAS: fim = max(fim, g["tt"] + 0.3 + DUR["passos"] + DUR["fade"])
        if u.get("fronteira"): u["t"] = base; fim = base + 1.6 + 0.1 + 0.9
        dur = fim - ini + ESPERA
        rot = lambda g: " ".join(g["t"].split()[:5]).rstrip(",;:") or g["n"]
        nums = [g["c"]["txt"] for k in u["gs"] if (g := gs[k]).get("num")]
        passos.append(dict(ini=round(ini, 3), dur=round(dur, 3), nomes=["tabela inteira, linha a linha"] if u.get("tab") else [rot(gs[k]) for k in prin if gs[k]["n"] not in ("barras", "valores")] or [u["nome"]],
                           contam=nums, gs=u["gs"], **({"fronteira": True} if u.get("fronteira") else {})))
        if u.get("fronteira"): p["_fronteira_t"] = base
        t = ini + dur
    total = sum(x["dur"] for x in passos)
    quadros.append(dict(i=i, inicio=t0, dur=total, passos=passos)); t0 += total

# 2. Camadas (iguais às do vídeo narrado: diferença entre variantes)
NV = max(len(q["g"]) for q in PLANO)
grades = [Image.open(W / f"var/v{v:02d}.png").convert("RGB") for v in range(NV + 1)]


def recorte(v, i):
    x = (i % 4) * 1528 * SX; y = (i // 4) * 910 * SX
    im = grades[v].crop((round(x), round(y), round(x + 1428 * SX), round(y + 810 * SX))).resize((1920, 1080), Image.LANCZOS)
    return np.asarray(im).astype(np.int16)


def fronteira(t, cel):
    neg = [c for c in cel if c[4] < 0]; ys = sorted({c[1] for c in cel}); xs = sorted({c[0] for c in cel})
    alt = min(b - a for a, b in zip(ys, ys[1:])); pts = []
    for y in ys:
        ns = [c for c in neg if c[1] == y]
        if not ns: pts.append([xs[0] - 4, pts[-1][1]]); break
        xb = max(c[2] for c in ns) + 2; pts += [[xb, y - 2], [xb, y - 2 + alt]]
    return dict(t=round(t, 3), pts=pts, negativas=[[c[0], c[1], c[2] - c[0], c[3] - c[1]] for c in neg])


linha = []
for q, pl in zip(quadros, PLANO):
    i = q["i"]; gs = [] if i in FIXOS else pl["g"]; n = i + 1
    base = recorte(0, i).copy(); cheio = recorte(len(pl["g"]), i); dentro = np.zeros(base.shape[:2], bool)
    for g in gs:
        x0, y0, x1, y1 = g["cx"]; dentro[max(0, y0 - 24):min(1080, y1 + 24), max(0, x0 - 24):min(1920, x1 + 24)] = True
    if not gs: base = cheio
    base[~dentro] = cheio[~dentro]
    Image.fromarray(base.astype(np.uint8)).save(C / f"s{n:02d}_base.png")
    Image.fromarray(cheio.astype(np.uint8)).save(C / f"s{n:02d}_cheio.png")
    cams = []; ant = recorte(0, i)
    for j, g in enumerate(gs):
        a, b = ant, recorte(j + 1, i); ant = b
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
            seg = corpos(c, pre, suf)
            if seg: cam["conta"]["seg"] = seg
        if (i, g["n"]) in FAIXAS:   # waffle: título sobe, quadradinhos coluna a coluna, rótulos no fim
            img = Image.open(C / f); y0c = cam["y"]; cortes = [0] + [y - y0c for y in FAIXAS[(i, g["n"])]] + [cam["h"]]
            fxs = [("sobe", 0.0), ("passos", 0.3), ("fade", 0.3 + DUR["passos"])]
            for z, ((fx, atraso), a, b) in enumerate(zip(fxs, cortes, cortes[1:])):
                fz = f"s{n:02d}_{j:02d}{'abc'[z]}.png"; img.crop((0, a, cam["w"], b)).save(C / fz)
                cams.append(dict(cam, src=fz, y=y0c + a, h=b - a, fx=fx, t=round(cam["t"] + atraso, 3)))
            continue
        cams.append(cam)
    extra = dict(trans=TRANSICAO.get(i, "chicote"))
    if "_fronteira_t" in pl: extra["fronteira"] = fronteira(pl["_fronteira_t"], pl["cel"])
    linha.append(dict(n=n, inicio=round(q["inicio"], 3), dur=round(q["dur"], 3), base=f"s{n:02d}_base.png", camadas=cams, **extra))

(W / "linha.js").write_text("window.LINHA = " + json.dumps(linha, ensure_ascii=False) + ";\n"
                            f"window.DURACAO = {sum(q['dur'] for q in quadros):.3f};\nwindow.T_CONTA = {T_CONTA};\n"
                            "window.PASSOS = " + json.dumps([[round(q["inicio"] + x["ini"], 3) for x in q["passos"]] for q in quadros]) + ";\n")
(W / "passos.json").write_text(json.dumps([dict(i=q["i"], inicio=round(q["inicio"], 3), passos=q["passos"]) for q in quadros]))

# 3. Roteiro de cliques (para o autor conferir)
TIT = {0: "Capa", 32: "Referências", 33: "Encerramento"}
ls = ["# Roteiro de cliques da apresentação ao vivo", "",
      "Gerado por `_src/outros/G5_outros/video_animado/ao_vivo.py`. O 1º passo de cada slide entra sozinho com ele; "
      "cada clique seguinte toca o passo da coluna da direita, na ordem. Números em **negrito** sobem de zero.", "",
      "| Slide | Entra com o slide | Cliques dentro do slide |", "|---|---|---|"]
def nm(p):
    txt = " + ".join(dict.fromkeys(p["nomes"])) or "slide inteiro"
    return txt + "".join(f" (**{c}**)" for c in p.get("contam", []))
for q in quadros:
    ps = q["passos"]
    cl = "<br>".join(f"{k}. {nm(p)}" for k, p in enumerate(ps[1:], 1)) or "–"
    ls.append(f"| {q['i'] + 1} | {TIT.get(q['i'], nm(ps[0]))} | {cl} |")
(W / "cliques.md").write_text("\n".join(ls) + "\n")
cont = [c for s in linha for c in s["camadas"] if c["fx"] == "conta"]
print(f"{len(quadros)} slides, {sum(len(q['passos']) for q in quadros)} clipes, "
      f"{sum(len(q['passos']) - 1 for q in quadros)} cliques dentro dos slides; {len(cont)} números que contam; "
      f"{sum(q['dur'] for q in quadros):.1f} s de animação")
