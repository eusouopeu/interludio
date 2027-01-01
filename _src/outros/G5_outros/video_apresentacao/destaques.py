"""Destaques que acompanham a fala, com câmera e transições no estilo de vídeo explicativo.

Uso: python3 destaques.py pasta_de_trabalho   (o video_estatico.sh chama este script com o 4º argumento "destaques")
Lê slides-vfinal.pdf (renderiza os slides em 3840 × 2160), rap/<clipe>.wav e seg/aNN.wav; grava os quadros em
quadros/ e reescreve lista_video.txt.
- Destaque cumulativo: a área citada num trecho aparece e fica até o fim do slide; o que ainda não foi citado fica
  oculto (16/12: sem esmaecido). Cada estado é o próprio slide renderizado pelo LibreOffice com as formas das áreas
  ainda não citadas ocultas no pptx, em png_estados/. A troca começa na pausa antes do trecho.
- Câmera: em cada destaque, a câmera se aproxima da área recém-acesa (até 1,3×) num movimento suave de 0,8 s.
- Entre slides: chicote lateral com desfoque de movimento; na troca de parte (PARTE n DE 5), mergulho com zoom.
As áreas são conjuntos de formas do slides-vfinal.pptx (shape_id), com a caixa calculada do próprio pptx.
Em FOCO, "a b|c" acende a e b e põe a câmera em c (sem "|", a câmera vai para as áreas que acenderam).
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

W = Path(sys.argv[1]); AQUI = Path(__file__).parent; ROT = AQUI / "roteiro_audios.txt"
PPTX = AQUI.parents[3] / "textos-tcc/slides-video/slides-vfinal.pptx"
FPS = 30; BORDA = 8; FOLGA = 0.82
ZMAX = 1.0  # sem zoom (16/12: o autor não gostou da aproximação)
T_CHICOTE = 0.55; T_MERGULHO = 0.7; T_CAMERA = 0.8; T_TROCA = 0.45
VW, VH = 1920, 1080; K = 2  # quadros saem em 1920 × 1080; slides renderizados em K × para o zoom não borrar

r = range
AREAS = {  # números dos slides do deck de 32 (16/12); um item em texto é prefixo do nome da forma ("anim:eq")
    3: dict(serv={6, 8, 10, 11, 12}, cult={13, 15, 17, 18, 19}, sal={20, 22, 24, 25, 26}, defi={27}),
    8: dict(pilulas={2006, 2010, 2024}, mapa={45, 46, 6} | set(r(47, 82)), b2=set(r(1000, 1006)), b3=set(r(1006, 1012)),
            b4=set(r(1012, 1018)), b5=set(r(1018, 1024))),
    9: dict(b1={6, 8, 10, 11, 26}, b2={12, 14, 16, 17, 21}, b3={18, 20, 22, 24, 25}, mod={27, 29, 31, 32, 33},
            cod={34}, qr={42, 901}, ia={900}),
    11: dict(graf={6}, taxa={10, 14, 15}, cesta={16, 20, 21}, ticket={22, 26, 27}),
    12: dict(graf={6, "anim:graf"}, cita={10, 14, 15}, nota={16, 20, 21}, par={22, 26, 27, 28}),
    14: dict(renda={"anim:renda"}, c0={"anim:c0"}, c1={"anim:c1"}, c2={"anim:c2"}),
    15: dict(fluxo={6, 8, 10, 11, 12, 52}, vezes={13}, horas={14, 16, 18, 19, 20, 53}, igual={21},
             dem={22, 24, 26, 27, 28, 54}),
    17: dict(fig={37, 38, 39}, mesas={40, 41}, horas=set(r(42, 58)), abertas={"anim:abertas"}),
    18: dict(equipe={58, "anim:eq"}, trib={66, "anim:trib"}),
    19: dict(inv=set(r(40, 59)), pes=set(r(59, 65))),
    22: dict(rot={65}, h5={66, 68, 70, 71, 72}, enc={73, 75, 77, 78, 79}, perp={80, 82, 84, 85, 86}),
    23: dict(graf={6, "anim:torn:tit", "anim:torn:r", "anim:torn:eixo"}, barras={"anim:torn:b"}, valores={"anim:torn:v"},
             fluxo={10, 12, 14, 15, 16}, ticket={17, 19, 21, 22, 23}),
    26: dict(et1={6, 8, 9, 10}, set1={11}, et2={12, 14, 15, 16}, set2={17}, et3={18, 20, 21, 22}, regra={"anim:regra"}),
    27: dict(rot={31}, g13=set(r(32, 38)), g46=set(r(38, 44))),
    28: dict(card={6}, probtit={35}, prob=set(r(36, 136)), probrot={136, 137}, faixa={"anim:faixa"}, c1={10, 14, 15}, c2={16, 20, 21}, c3={22, 26, 27}),
    29: dict(sint={6, 8, 10} | set(r(37, 45)), contr={12, 14, 16, "TextBox 17"}),
}
FOCO = {
    3: dict(Q8="serv cult", Q10="defi", Q13="sal"),
    8: dict(Q32="pilulas", Q36="mapa", Q37="b2", Q38="b3", Q39="b4", Q40="b5"),
    9: dict(Q42="ia", Q43="qr", Q45="b1 b2 b3 mod|b2", Q47="cod"),
    11: dict(Q51="graf", Q53="taxa", Q55="cesta", Q56="ticket"),
    12: dict(Q58="graf cita", Q60="nota", Q62="par"),
    14: dict(Q68="renda c1", Q69="c0 c2"),
    15: dict(Q71="fluxo", Q76="vezes horas", Q79="igual dem"),
    17: dict(Q84="fig mesas", Q85="horas abertas"),  # a frase da cobertura (85% e 82%) saiu da fala
    18: dict(Q88="equipe", Q92="trib"),
    19: dict(Q95="inv", Q97="pes"),
    22: dict(Q105="rot h5", Q106="enc perp|perp"),
    23: dict(Q108="graf barras valores", Q110="fluxo ticket"),
    26: dict(Q122="et1", Q123="set1 et2 set2 et3 regra"),  # a frase da regra de caixa saiu da fala
    27: dict(Q128="rot", Q129="g13", Q130="g46"),
    28: dict(Q134="card probtit prob probrot c1 faixa c2 c3"),  # a frase do veredito saiu; o Monte Carlo traz tudo
    29: dict(Q138="sint", Q139="contr"),
}


def resolve_areas(prs):
    """Troca os prefixos de nome das áreas pelos shape_id do deck (formas novas não têm id fixo)."""
    sl = [prs.part.related_part(x.rId).slide for x in prs.part._element.sldIdLst]
    for n, areas in AREAS.items():
        for a, v in areas.items():
            ids = {i for i in v if isinstance(i, int)}
            for p in (i for i in v if isinstance(i, str)):
                achou = {sh.shape_id for sh in sl[n - 1].shapes if sh.name.startswith(p)}
                assert achou, (n, a, p); ids |= achou
            areas[a] = ids


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


prs = Presentation(PPTX)
resolve_areas(prs)
PARTE = {}
for i, s in enumerate(prs.slides, 1):
    t = [x.text_frame.text for x in s.shapes if x.shape_id == 4 and x.has_text_frame]
    PARTE[i] = t[0][:13] if t else ""


def caixas(s):
    formas = {sh.shape_id: sh for sh in prs.slides[s - 1].shapes}
    out = {}
    for nome, ids in AREAS[s].items():
        sh = [formas[i] for i in ids]
        x0 = min(x.left for x in sh) / 9525; y0 = min(x.top for x in sh) / 9525
        x1 = max(x.left + x.width for x in sh) / 9525; y1 = max(x.top + x.height for x in sh) / 9525
        out[nome] = (x0 - BORDA, y0 - BORDA, x1 + BORDA, y1 + BORDA)
    return out


def base(s):
    f = W / f"png2/s-{s:02d}.png"
    return Image.open(f).convert("RGB")


def chave(s, acesas):
    return f"s{s:02d}_" + "-".join(sorted(acesas))


def render_estados(pedidos):
    """Um pptx por estado, com o deck inteiro e, no slide s, as formas das áreas apagadas ocultas; converte tudo de uma vez e
    extrai a página s (apagar os outros slides com o python-pptx duplica nomes de partes e o LibreOffice não abre)."""
    E = (W / "png_estados").resolve(); E.mkdir(exist_ok=True)
    feitos = json.loads((E / "feitos.json").read_text()) if (E / "feitos.json").exists() else {}
    sel = PPTX.stat().st_mtime_ns; novos = []
    for s, acesas in pedidos:
        k = chave(s, acesas)
        p = Presentation(PPTX)
        apagar = set().union(*(ids for nome, ids in AREAS[s].items() if nome not in acesas))
        # formas soltas (filete do card, marcador) inteiras dentro de uma área oculta e fora das visíveis também somem
        cx = caixas(s); dentro = lambda sh, c: (c[0] <= sh.left / 9525 and c[1] <= sh.top / 9525 and
                                                 (sh.left + sh.width) / 9525 <= c[2] and (sh.top + sh.height) / 9525 <= c[3])
        em_area = set().union(*AREAS[s].values())
        for sh in prs.slides[s - 1].shapes:
            if sh.shape_id in em_area or sh.width is None or sh.top / 9525 >= 980: continue  # rodapé e progresso ficam
            if any(dentro(sh, cx[n]) for n in AREAS[s] if n not in acesas) and not any(dentro(sh, cx[n]) for n in acesas):
                apagar.add(sh.shape_id)
        assinatura = [sel, sorted(apagar)]  # refaz o estado se o pptx ou as formas ocultas mudarem
        if feitos.get(k) == assinatura and (E / f"{k}.png").exists(): continue
        rid = p.part._element.sldIdLst[s - 1].rId  # sem p.slides: ele renomeia as partes e duplica nomes neste deck
        for sh in list(p.part.related_part(rid).slide.shapes):
            if sh.shape_id in apagar:  # oculta (hidden="1"); apagar quebra as animações do slide, que citam a forma
                sh._element.xpath("./*[1]/p:cNvPr")[0].set("hidden", "1")
                if sh.shape_type == MSO_SHAPE_TYPE.LINE: sh.line.fill.background()  # o LibreOffice ignora hidden em linha
        p.save(E / f"{k}.pptx"); novos.append(k); feitos[k] = assinatura
    if novos:
        subprocess.run(["/Applications/LibreOffice.app/Contents/MacOS/soffice", "--headless", "--convert-to", "pdf",
                        "--outdir", str(E)] + [str(E / f"{k}.pptx") for k in novos],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        for k in novos:
            pg = k[1:3]
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-f", pg, "-l", pg, "-scale-to-x", str(VW * K), "-scale-to-y", str(VH * K),
                            str(E / f"{k}.pdf"), str(E / k)], check=True)
            (E / f"{k}.pptx").unlink(); (E / f"{k}.pdf").unlink()
        (E / "feitos.json").write_text(json.dumps(feitos, indent=1))


def imagem(b, acesas, cx):
    return Image.open(W / "png_estados" / f"{chave(cx['_s'], acesas)}.png").convert("RGB")


VISAO = (1.0, VW / 2, VH / 2)


def camera(caixa):
    x0, y0, x1, y1 = caixa
    z = max(1.0, min(ZMAX, FOLGA * VW / (x1 - x0), FOLGA * VH / (y1 - y0)))
    w, h = VW / z, VH / z
    cx = min(max((x0 + x1) / 2, w / 2), VW - w / 2); cy = min(max((y0 + y1) / 2, h / 2), VH - h / 2)
    return (z, cx, cy)


def vista(img, cam, rapido=True):
    z, cx, cy = cam; w, h = VW / z, VH / z
    box = tuple(int(round(v * K)) for v in (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return img.resize((VW, VH), Image.BILINEAR if rapido else Image.LANCZOS, box=box)


def suave(a):
    return a * a * a * (a * (a * 6 - 15) + 10)


def interp(c0, c1, a):
    z = np.exp(np.log(c0[0]) + (np.log(c1[0]) - np.log(c0[0])) * a)
    return (z, c0[1] + (c1[1] - c0[1]) * a, c0[2] + (c1[2] - c0[2]) * a)


# 1. Estados: imagem, câmera, duração e tipo de entrada
PDF = W / "slides-vfinal.pdf"
if not (W / "png2").exists() or PDF.stat().st_mtime > (W / "png2").stat().st_mtime:  # deck novo: refaz as imagens
    (W / "png2").mkdir(exist_ok=True)
    subprocess.run(["pdftoppm", "-scale-to-x", str(VW * K), "-scale-to-y", str(VH * K), "-png",
                    str(PDF), str(W / "png2" / "s")], check=True)
    (W / "png2").touch()
estados = []  # dict(s, img_args, cam, d)
for linha in ROT.read_text().splitlines():
    if ":" not in linha: continue
    s_txt, cs = linha.split(":"); s = int(s_txt); clipes = cs.split(); total = dur(W / f"seg/a{s:02d}.wav")
    if s not in FOCO:
        estados.append(dict(s=s, acesas=None, cam=VISAO, d=total, novo=True)); continue
    assert set(FOCO[s]) <= set(clipes) and clipes[0] in FOCO[s], (s, set(FOCO[s]) - set(clipes))
    cx = caixas(s); cx["_s"] = s; ds = [dur(W / f"rap/{c}.wav") + (0.5 if i == 0 else 0.35) for i, c in enumerate(clipes)]
    ds[-1] += total - sum(ds); acesas = set(); novo = True
    for c, d in zip(clipes, ds):
        if c in FOCO[s]:
            acende, _, cam_areas = FOCO[s][c].partition("|")
            acesas |= set(acende.split()); alvo = (cam_areas or acende).split()
            cxs = [cx[a] for a in alvo]
            caixa = (min(c[0] for c in cxs), min(c[1] for c in cxs), max(c[2] for c in cxs), max(c[3] for c in cxs))
            estados.append(dict(s=s, acesas=set(acesas), cam=camera(caixa), d=d, novo=novo, cx=cx)); novo = False
        else:
            estados[-1]["d"] += d


render_estados({(e["s"], frozenset(e["acesas"])) for e in estados if e["acesas"] is not None})

# 2. Quadros
Q = W / "quadros"; Q.mkdir(exist_ok=True)
for f in Q.glob("*"): f.unlink()
lista = []; nq = 0


def grava(im, d):
    global nq
    f = Q / f"q{nq:05d}.jpg"; im.save(f, quality=92); nq += 1; lista.append((f, d))


def chicote(a_img, b_img, n):
    for i in range(1, n + 1):
        p = suave(i / (n + 1)); dx = int(p * VW)
        v = abs(suave(min(1, (i + 0.5) / (n + 1))) - suave(max(0, (i - 0.5) / (n + 1)))) * VW  # px por quadro
        quadro = np.concatenate([np.asarray(a_img)[:, dx:], np.asarray(b_img)[:, :dx]], axis=1).astype(np.float32)
        L = int(v * 0.35)
        if L > 2:  # desfoque de movimento horizontal
            acc = np.zeros_like(quadro)
            for k in np.linspace(-L / 2, L / 2, 7).astype(int): acc += np.roll(quadro, k, axis=1)
            quadro = acc / 7
        grava(Image.fromarray(quadro.astype(np.uint8)), 1 / FPS)


def mergulho(a_img, b_img, n):
    for i in range(1, n + 1):
        p = suave(i / (n + 1))
        za = 1 + 0.18 * p; zb = 1.1 - 0.1 * p
        w, h = VW / za, VH / za
        ia = a_img.resize((VW, VH), Image.BILINEAR, box=((VW - w) / 2, (VH - h) / 2, (VW + w) / 2, (VH + h) / 2))
        ib = vista(b_img, (zb, VW / 2, VH / 2))
        grava(Image.blend(ia, ib, p), 1 / FPS)


ant_img = None; ant_cam = None; ant_quadro = None; img_slide = None
for k, e in enumerate(estados):
    s = e["s"]
    if e["novo"]:
        b = base(s); img_slide = b
    img = img_slide if e["acesas"] is None else imagem(img_slide, e["acesas"], e["cx"])
    usado = 0.0
    if e["novo"] and k > 0:
        visao_nova = vista(img, VISAO)
        if False:  # mergulho em zoom desligado; toda troca de slide é chicote lateral
            n = int(T_MERGULHO * FPS); mergulho(ant_quadro, img, n)
        else:
            n = int(T_CHICOTE * FPS); chicote(ant_quadro, visao_nova, n)
        usado += n / FPS
        cam0 = VISAO; img0 = img
    elif e["novo"]:
        cam0 = VISAO; img0 = img
    else:
        cam0 = ant_cam; img0 = ant_img
    if e["cam"] != cam0 or img0 is not img:
        n = int(min(T_CAMERA, max(0.2, e["d"] - usado - 0.3)) * FPS); nt = int(T_TROCA * FPS)
        for i in range(1, n + 1):
            a = suave(i / n); cam = interp(cam0, e["cam"], a)
            fr = vista(img, cam)
            if img0 is not img and i <= nt:
                fr = Image.blend(vista(img0, cam), fr, suave(i / nt))
            grava(fr, 1 / FPS)
        usado += n / FPS
    final = vista(img, e["cam"], rapido=False)
    grava(final, max(e["d"] - usado, 1 / FPS))
    ant_img, ant_cam, ant_quadro = img, e["cam"], final
    if k + 1 < len(estados) and estados[k + 1]["novo"]:
        ant_quadro = final

with open(W / "lista_video.txt", "w") as o:
    for f, d in lista:
        o.write(f"file '{f}'\nduration {d:.5f}\n")
    o.write(f"file '{lista[-1][0]}'\n")
print(f"{len(estados)} estados, {nq} quadros, {sum(d for _, d in lista):.1f} s")
