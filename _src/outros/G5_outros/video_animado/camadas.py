"""Camadas animáveis dos slides e linha do tempo sincronizada com a fala.

Uso: python3 camadas.py pasta_de_trabalho
Precisa, na pasta de trabalho (a mesma do video_estatico.sh): seg/aNN.wav (áudio de cada slide), rap/<clipe>.wav
(trechos acelerados) e palavras/<clipe>.txt (whisper-cli -ml 1, tempo por palavra). Grava camadas/ e linha.js
(lido pelo player.html).

1. Grupos: nos slides do destaques.py, as áreas de lá (AREAS) com o gatilho do clipe (FOCO); nos outros, os grupos do
   grupos.py, com o gatilho na primeira palavra falada que aparece no texto do grupo (números valem mais).
2. Render cumulativo: a variante v do deck mostra, em cada slide, só os v primeiros grupos (os outros ficam com
   hidden="1"); o LibreOffice renderiza as variantes, e a camada do grupo v é o que muda entre as variantes v−1 e v
   (assim o texto de um card sai já sobre o card). Capa (1) e referências (31) ficam inteiras, sem animação.
"""
import ast, json, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

sys.path.insert(0, str(Path(__file__).parent))
from grupos import grupos_auto, caixa, contem

AQUI = Path(__file__).parent
RAIZ = AQUI.parents[3]
PPTX = RAIZ / "textos-tcc/slides-video/slides-vfinal.pptx"
DEST = AQUI.parent / "video_apresentacao/destaques.py"
ROT = AQUI.parent / "video_apresentacao/roteiro_audios.txt"
W = Path(sys.argv[1]).resolve(); C = W / "camadas"; C.mkdir(exist_ok=True)
FIXOS = {1, 31}
INI, GAP = 0.5, 0.35            # mesmo arranjo do video_estatico.sh: 0,5 s antes do 1º trecho, 0,35 s entre trechos
ATRASO_WHISPER = 0.15           # o whisper marca a palavra um pouco depois de ela começar
ESCALONA = 0.18                 # grupos com o mesmo gatilho entram um depois do outro
CHICOTE = 0.55                  # nada entra antes de a troca de slide terminar
PRIMEIRO = 3.0                  # o 1º grupo entra em até 3 s: a fala costuma abrir repetindo o título
IMEDIATOS = {32}                # slides curtos em que tudo entra logo após a troca
JUNTOS = {13}                   # tudo de uma vez, no gatilho do 1º grupo
ABERTURA = {16: 3}              # os n primeiros grupos entram logo após a troca; o resto, quando a fala cita

# efeito por grupo (o padrão é "sobe"): dir = revela da esquerda para a direita, baixo = de cima para baixo
EFEITO = {7: {"g0": "baixo"}, 8: {"mapa": "fade"}, 11: {"graf": "dir"}, 12: {"graf": "fade"},
          14: {"renda": "dir"}, 16: {"g4": "dir"}, 17: {"fig": "fade", "abertas": "fade"}, 19: {"inv": "dir", "pes": "dir"},
          23: {"barras": "cresce", "valores": "fade"}, 26: {"set1": "dir", "set2": "dir"}, 27: {"g13": "dir", "g46": "dir"},
          28: {"probtit": "fade", "prob": "passos", "probrot": "fade", "faixa": "fade"}, 32: {"g3": "dir"}}
ATRASO = {23: {"valores": 1.0}, 28: {"probrot": 2.5}}   # segundos a mais depois do gatilho do grupo

# tabelas que entram linha a linha (moldura primeiro), no ritmo da fala; a linha citada fica em destaque e as outras
# esmaecem (palavras do rótulo da linha, nas duas primeiras células)
TABELAS = {5: "anim:tabobj", 10: set(range(6, 44)), 24: "anim:matriz"}
PASSO_LINHA = {24: 0.3}                  # a fala do 24 cita as linhas logo no começo
TRANSICAO = {16: "funde", 24: "funde"}   # mesmo tema do slide anterior: o cabeçalho fica e o conteúdo se funde
FRONTEIRA = {24: ("Q113", 5.5)}          # linha do VPL = 0 desenhada na matriz depois das linhas, nesse clipe, depois as negativas piscam
SEM_CONTAGEM = {2, 4, 25}                # números grandes que não contam de zero (agenda, contadores 0 e 1, numeração)

# AREAS e FOCO vêm do destaques.py (lidos sem executar o script)
ns = {"r": range, "set": set}
for no in ast.parse(DEST.read_text()).body:
    if isinstance(no, ast.Assign) and isinstance(no.targets[0], ast.Name) and no.targets[0].id in ("AREAS", "FOCO"):
        exec(compile(ast.Module([no], []), "destaques", "exec"), ns)
AREAS, FOCO = ns["AREAS"], ns["FOCO"]


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


def norm(t):
    t = unicodedata.normalize("NFD", t.lower()); t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w,%]", "", t).replace(",", "").replace("%", "")


def palavras(clipe):
    out = []
    for ln in (W / "palavras" / f"{clipe}.txt").read_text().splitlines():
        m = re.match(r"\[(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)\]\s*(.*)", ln)
        if m and m.group(7).strip():
            t0 = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
            out.append((t0, norm(m.group(7))))
    return out


PARADAS = set("para pela pelo como entre sobre mais menos cada ainda desse dessa nesse nessa esse essa este esta isso "
              "foram sera pode podem todas todos quando onde cujo cuja apenas tambem porque depois antes".split())


def fichas(texto):
    """Palavras que identificam o grupo na fala: números e palavras de 4+ letras que não são de ligação."""
    fs = []
    for p in re.findall(r"[\wÀ-ÿ%,]+", texto):
        n = norm(p)
        if n.isdigit() and len(n) >= 1: fs.append((n, 3))
        elif len(n) >= 5 and n not in PARADAS: fs.append((n, 1))
    return fs


# 1. Linha do tempo da fala
prs = Presentation(PPTX)
for n, areas in AREAS.items():  # prefixos de nome ("anim:eq") viram os shape_id do deck
    for a, v in areas.items():
        ids = {i for i in v if isinstance(i, int)}
        for p in (i for i in v if isinstance(i, str)):
            achou = {sh.shape_id for sh in prs.slides[n - 1].shapes if sh.name.startswith(p)}
            assert achou, (n, a, p); ids |= achou
        areas[a] = ids
slides = []; t = 0.0
for ln in ROT.read_text().splitlines():
    if ":" not in ln: continue
    n_txt, cs = ln.split(":"); n = int(n_txt); clipes = cs.split()
    d = dur(W / f"seg/a{n:02d}.wav"); ini = {}; x = INI; fala = []
    for c in clipes:
        ini[c] = x; fala += [(x + w0 - ATRASO_WHISPER, w) for w0, w in palavras(c)]; x += dur(W / f"rap/{c}.wav") + GAP
    slides.append(dict(n=n, inicio=t, dur=d, clipes=clipes, ini=ini, fala=fala)); t += d
assert [s["n"] for s in slides] == list(range(1, len(prs.slides) + 1))


# 2. Grupos e gatilhos
def gatilhos_foco(s):
    n = s["n"]; ordem = []
    for c in s["clipes"]:
        if c in FOCO[n]:
            for k, a in enumerate(FOCO[n][c].partition("|")[0].split()):
                if a not in [o[0] for o in ordem]: ordem.append((a, s["ini"][c] + k * ESCALONA))
    sl = prs.slides[n - 1]; formas = {sh.shape_id: sh for sh in sl.shapes}
    gs = []
    for a, tg in ordem:
        sh = [formas[i] for i in AREAS[n][a]]; cx = [caixa(x) for x in sh]
        gs.append(dict(nome=a, ids=set(AREAS[n][a]), cx=(min(c[0] for c in cx), min(c[1] for c in cx),
                                                          max(c[2] for c in cx), max(c[3] for c in cx)), t=tg))
    return gs


def linhas_tabela(sl, alvo):
    """Moldura e linhas de uma tabela feita de formas soltas: agrupa pelo centro vertical (folga de 22 px)."""
    fs = [sh for sh in sl.shapes if (sh.name.startswith(alvo) if isinstance(alvo, str) else sh.shape_id in alvo)]
    moldura = [sh for sh in fs if sh.height / 9525 > 120]
    cel = sorted([sh for sh in fs if sh not in moldura], key=lambda sh: sh.top + sh.height / 2)
    linhas = []
    for sh in cel:
        cy = (sh.top + sh.height / 2) / 9525
        if linhas and cy - linhas[-1]["cy"] < 22: linhas[-1]["sh"].append(sh)
        else: linhas.append(dict(cy=cy, sh=[sh]))
    out = []
    if moldura: out.append(("moldura", moldura))
    out += [(f"lin{i}", l["sh"]) for i, l in enumerate(linhas)]
    return [(nome, {sh.shape_id for sh in shs}, tuple(f(c[k] for c in map(caixa, shs)) for k, f in ((0, min), (1, min), (2, max), (3, max))),
             " ".join(sh.text_frame.text for sh in sorted(shs, key=lambda x: x.left)[:2] if sh.has_text_frame)) for nome, shs in out]


def gatilhos_auto(s):
    sl = prs.slides[s["n"] - 1]
    gs = [dict(nome=nome, ids=ids, cx=cx, txt=txt) for nome, ids, cx, txt in grupos_auto(sl)]
    if s["n"] in TABELAS:
        tab = linhas_tabela(sl, TABELAS[s["n"]]); ids_tab = set().union(*(x[1] for x in tab))
        gs = [g for g in gs if not g["ids"] & ids_tab]
        for g in gs: g["tab"] = False
        gs += [dict(nome=nome, ids=ids, cx=cx, txt=txt, tab=True) for nome, ids, cx, txt in tab]
        gs.sort(key=lambda g: (g["tab"], g["cx"][1]))
    fala = s["fala"]; ant = CHICOTE
    fim_fala = fala[-1][0] if fala else s["dur"] * 0.6
    for i, g in enumerate(gs):
        fs = dict(fichas(g["txt"])); achou = None
        for tw, w in fala:  # primeira palavra falada depois do grupo anterior que está no texto do grupo
            if tw >= ant - 0.05 and w in fs and (fs[w] == 3 or len(w) >= 6):
                achou = tw; break
        if achou is None:  # sem palavra em comum: distribui entre o anterior e o fim da fala
            achou = ant + (fim_fala - ant) / (len(gs) - i + 1)
        if i == 0: achou = min(achou, PRIMEIRO)
        if s["n"] in IMEDIATOS or i < ABERTURA.get(s["n"], 0): achou = CHICOTE + i * ESCALONA
        g["t"] = max(achou, ant + (ESCALONA if i else 0)); ant = g["t"]
    if s["n"] in TABELAS:  # linhas no ritmo da fala: da entrada da moldura até 65% da fala, no máximo 0,9 s entre linhas
        tab = [g for g in gs if g.get("tab")]; t0 = min(tab[0]["t"], max([g["t"] for g in gs if not g.get("tab")] + [CHICOTE]) + 0.4)
        passo = PASSO_LINHA.get(s["n"]) or min(0.9, max(0.25, (0.65 * fim_fala - t0) / max(1, len(tab))))
        for k, g in enumerate(tab): g["t"] = t0 + k * passo; g["fx"] = "fade"
    return gs


plano = {}
for s in slides:
    n = s["n"]
    if n in FIXOS: plano[n] = []; continue
    gs = gatilhos_foco(s) if n in FOCO else gatilhos_auto(s)
    if n in JUNTOS:
        for g in gs: g["t"] = gs[0]["t"]
    for g in gs:
        g["t"] = max(g["t"], CHICOTE) + ATRASO.get(n, {}).get(g["nome"], 0)
        g["fx"] = g.get("fx") or EFEITO.get(n, {}).get(g["nome"], "sobe")
    plano[n] = gs


def numero(txt):
    """'R$ 4.624,80' → ('R$ ', 4624.8, 2, True, ''); None se não for um número para contar."""
    m = re.fullmatch(r"([^\d]*?)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?([^\d]*)", txt.strip())
    if not m or " a " in txt: return None
    inteiro = m.group(2).replace(".", ""); dec = m.group(3) or ""
    v = float(inteiro + "." + dec) if dec else float(inteiro)
    if v < 10 and not dec: return None
    return m.group(1), v, len(dec), "." in m.group(2) or v >= 1000, m.group(4)


# números grandes (40 pt ou mais) contam de zero até o valor: viram um grupo próprio logo depois do grupo dono
for n, gs in plano.items():
    if n in SEM_CONTAGEM: continue
    formas = {sh.shape_id: sh for sh in prs.slides[n - 1].shapes}
    novos = []
    for g in gs:
        novos.append(g)
        for i in sorted(g["ids"]):
            sh = formas.get(i)
            if sh is None or not sh.has_text_frame: continue
            runs = [r for p in sh.text_frame.paragraphs for r in p.runs]
            if not runs or max((r.font.size.pt for r in runs if r.font.size), default=0) < 40: continue
            num = numero(sh.text_frame.text)
            if not num: continue
            r = runs[0]; al = sh.text_frame.paragraphs[0].alignment
            cor = str(r.font.color.rgb) if r.font.color and r.font.color.type is not None else "334155"
            g["ids"] = g["ids"] - {i}
            novos.append(dict(nome=f"{g['nome']}-n{i}", ids={i}, cx=caixa(sh), t=g["t"] + (0.45 if g["fx"] == "sobe" else 0.2),
                              fx="conta", conta=dict(pre=num[0], v=num[1], dec=num[2], mil=num[3], suf=num[4],
                                                     pt=r.font.size.pt, fonte=r.font.name or "Rubik", cor=cor,
                                                     alinha="left" if al is not None and int(al) == 1 else "center")))
    plano[n] = novos

# formas soltas dentro de um grupo (filete de card, marcador) andam com ele, como no destaques.py
for n, gs in plano.items():
    todos = set().union(*(g["ids"] for g in gs)) if gs else set()
    for sh in prs.slides[n - 1].shapes:
        if sh.width is None or sh.shape_id in todos: continue
        c = caixa(sh)
        if c[1] >= 980 or c[1] <= 190: continue
        donos = [g for g in gs if contem((g["cx"][0] - 8, g["cx"][1] - 8, g["cx"][2] + 8, g["cx"][3] + 8), c)]
        if donos: donos[0]["ids"].add(sh.shape_id)


# 3. Variantes do deck e render
NV = max(len(g) for g in plano.values())


def variante(v):
    p = Presentation(PPTX); lst = p.part._element.sldIdLst  # sem p.slides: ele renomeia as partes deste deck
    for n, gs in plano.items():
        ocultar = set().union(*(g["ids"] for g in gs[v:])) if gs[v:] else set()
        if not ocultar: continue
        sl = p.part.related_part(lst[n - 1].rId).slide
        for sh in sl.shapes:
            if sh.shape_id in ocultar:
                sh._element.xpath("./*[1]/p:cNvPr")[0].set("hidden", "1")
                if sh.shape_type == MSO_SHAPE_TYPE.LINE: sh.line.fill.background()  # o LibreOffice ignora hidden em linha
    f = C / f"v{v:02d}.pptx"; p.save(f); return f


arqs = [variante(v) for v in range(NV + 1)]
subprocess.run(["/Applications/LibreOffice.app/Contents/MacOS/soffice", "--headless", "--convert-to", "pdf", "--outdir", str(C)]
               + [str(a) for a in arqs], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
for v in range(NV + 1):
    subprocess.run(["pdftoppm", "-png", "-scale-to-x", "1920", "-scale-to-y", "1080", str(C / f"v{v:02d}.pdf"), str(C / f"v{v:02d}")], check=True)
    (C / f"v{v:02d}.pptx").unlink(); (C / f"v{v:02d}.pdf").unlink()


def png(v, n):
    return np.asarray(Image.open(C / f"v{v:02d}-{n:02d}.png").convert("RGB")).astype(np.int16)


def fronteira(n, s):
    """Escada entre as células negativas e as positivas da matriz (VPL = 0) e as caixas das negativas, para o player."""
    sl = prs.slides[n - 1]; alvo = TABELAS[n]
    txt = [sh for sh in sl.shapes if sh.name.startswith(alvo) and sh.has_text_frame and re.fullmatch(r"[−-]?[\d.]+,\d\d", sh.text_frame.text.strip())]
    cel = []
    for sh in txt:
        v = float(sh.text_frame.text.strip().replace("−", "-").replace(".", "").replace(",", "."))
        if sh.left / 9525 > 300: cel.append(dict(c=caixa(sh), v=v))   # fora da coluna dos rótulos (4,50, 5,50…)
    ys = sorted({round(c["c"][1]) for c in cel}); xs = sorted({round(c["c"][0]) for c in cel})
    larg = cel[0]["c"][2] - cel[0]["c"][0]; alt = min(b - a for a, b in zip(ys, ys[1:]))
    pts = []
    for y in ys:
        neg = [c for c in cel if round(c["c"][1]) == y and c["v"] < 0]
        if not neg:  # a primeira linha sem negativas fecha a escada na borda esquerda da matriz
            pts.append([round(xs[0] - 4, 1), pts[-1][1]]); break
        xb = max(c["c"][2] for c in neg) + 2
        top = y - 2; pts += [[round(xb, 1), round(top, 1)], [round(xb, 1), round(top + alt, 1)]]
    clipe, atraso = FRONTEIRA[n]
    return dict(t=round(s["ini"][clipe] + atraso, 3), pts=pts,
                negativas=[[round(c["c"][0], 1), round(c["c"][1], 1), round(larg, 1), round(c["c"][3] - c["c"][1], 1)] for c in cel if c["v"] < 0])


# 4. Camadas: diferença entre variantes consecutivas, recortada na caixa do que mudou
linha = []
for s in slides:
    n = s["n"]; gs = plano[n]
    base = png(0, n).copy(); cheio = png(len(gs), n); dentro = np.zeros(base.shape[:2], bool)
    for g in gs:
        dentro[int(max(0, g["cx"][1] - 24)):int(min(1080, g["cx"][3] + 24)), int(max(0, g["cx"][0] - 24)):int(min(1920, g["cx"][2] + 24))] = True
    base[~dentro] = cheio[~dentro]  # fora dos grupos vale o slide completo (a tabela oculta deixa um marcador no canto)
    Image.fromarray(base.astype(np.uint8)).save(C / f"s{n:02d}_base.png")
    cams = []
    for j, g in enumerate(gs):
        a, b = png(j, n), png(j + 1, n)
        m = (np.abs(b - a).max(axis=2) > 3)
        x0g, y0g, x1g, y1g = (int(max(0, g["cx"][0] - 24)), int(max(0, g["cx"][1] - 24)), int(min(1920, g["cx"][2] + 24)),
                              int(min(1080, g["cx"][3] + 24)))
        fora = np.ones_like(m); fora[y0g:y1g, x0g:x1g] = False; m[fora] = False  # pixel solto fora do grupo é ruído do render
        if not m.any(): print(f"slide {n}: grupo {g['nome']} não muda nada na imagem"); continue
        m = np.pad(m, 1); m = (m[1:-1, 1:-1] | m[:-2, 1:-1] | m[2:, 1:-1] | m[1:-1, :-2] | m[1:-1, 2:])  # 1 px de folga
        ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = np.dstack([b[y0:y1, x0:x1], (m[y0:y1, x0:x1] * 255)]).astype(np.uint8)
        f = f"s{n:02d}_{j:02d}_{g['nome']}.png"; Image.fromarray(rgba, "RGBA").save(C / f)
        cam = dict(src=f, x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0), t=round(g["t"], 3), fx=g["fx"], nome=g["nome"])
        if "conta" in g: cam["conta"] = g["conta"]
        if g.get("tab") and g["nome"] != "moldura": cam["lin"] = True
        cams.append(cam)
    extra = dict(trans=TRANSICAO.get(n, "chicote"))
    # destaque de linha de tabela: a palavra do rótulo dita na fala acende a linha e esmaece as outras por 3 s
    focos = []
    for k, c in enumerate(cams):
        if not c.get("lin"): continue
        g = [x for x in gs if x["nome"] == c["nome"]][0]
        if not re.match(r"[(\d]", g["txt"].strip()): continue   # título e cabeçalho da tabela não entram em foco
        chaves = {norm(p) for p in re.findall(r"[\wÀ-ÿ,]+", g["txt"])}
        chaves = {x for x in chaves if (x.isdigit() and len(x) >= 3) or (len(x) >= 5 and x not in PARADAS)}
        for tw, w in s["fala"]:
            if tw > c["t"] - 4 and any(w == ch or w in (ch + "s", ch + "es") or ch in (w + "s", w + "es") for ch in chaves):
                ini_f = max(tw, c["t"] + 0.4); focos.append([round(ini_f, 3), round(ini_f + 3.0, 3), k]); break
    focos.sort()
    for a, b in zip(focos, focos[1:]): a[1] = min(a[1], b[0])
    if focos: extra["focos"] = focos
    if n in FRONTEIRA:
        extra["fronteira"] = fronteira(n, s)
    linha.append(dict(n=n, inicio=round(s["inicio"], 3), dur=round(s["dur"], 3), base=f"s{n:02d}_base.png", camadas=cams, **extra))
for f in C.glob("v*.png"): f.unlink()

(W / "linha.js").write_text("window.LINHA = " + json.dumps(linha, ensure_ascii=False) + ";\n"
                            f"window.DURACAO = {sum(s['dur'] for s in slides):.3f};\n")
for s in linha:
    print(f"slide {s['n']:2d}  {s['inicio']:7.1f} s  " + "  ".join(f"{c['nome']}@{c['t']:.1f}{'' if c['fx'] == 'sobe' else '/' + c['fx']}" for c in s["camadas"]))
print(f"total {sum(s['dur'] for s in slides):.1f} s; {sum(len(s['camadas']) for s in linha)} camadas; {NV + 1} variantes")
