"""Renderiza um clipe por clique (ao_vivo.py) e monta o pptx da apresentação ao vivo.

Uso:
  python clipes.py render pasta_de_trabalho [slide ...]   # clipes/sNN_pKK.mp4 e o 1º quadro de cada um (poster)
  python3 clipes.py pptx pasta_de_trabalho deck_com_notas.pptx saida.pptx
render: precisa do Playwright com o Chromium (o mesmo Python do render.py) e do ffmpeg; lê linha.js e passos.json.
pptx: precisa do python-pptx. Cada clipe vira um slide do pptx com o vídeo em tela cheia, que toca sozinho ao entrar
e para no último quadro; o poster é o 1º quadro, igual ao último do clipe anterior, então a troca não aparece.
As notas do apresentador vêm do deck em vigor (slides-vfinal.pptx), no 1º clipe de cada slide.
"""
import json, shutil, subprocess, sys
from pathlib import Path

FPS = 30
modo, W = sys.argv[1], Path(sys.argv[2]).resolve()
CL = W / "clipes"; CL.mkdir(exist_ok=True)
PASSOS = json.loads((W / "passos.json").read_text())


def fala_do_quadro(i):
    """Número do slide da fala (e do slides-vfinal.pptx) de cada quadro do Figma (o mesmo do camadas_figma.py)."""
    if i <= 7: return i + 1
    if i == 8: return 8
    if i <= 11: return i
    if i == 12: return 11
    return i - 1


if modo == "render":
    from playwright.sync_api import sync_playwright
    shutil.copy(Path(__file__).parent / "player.html", W / "player.html")
    shutil.copytree(Path(__file__).parent / "fontes", W / "fontes", dirs_exist_ok=True)
    quais = {int(x) for x in sys.argv[3:]}
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pg = nav.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        pg.goto((W / "player.html").as_uri()); pg.wait_for_function("window.pronto !== undefined"); pg.evaluate("window.pronto")
        for q in PASSOS:
            n = q["i"] + 1
            if quais and n not in quais: continue
            for k, p in enumerate(q["passos"]):
                t0 = q["inicio"] + p["ini"]; nq = max(1, round(p["dur"] * FPS))
                saida = CL / f"s{n:02d}_p{k:02d}.mp4"
                ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png", "-i", "-",
                                       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS),
                                       "-movflags", "+faststart", str(saida)], stdin=subprocess.PIPE)
                ant_sig = ant_png = None
                for f in range(nq):
                    # último quadro: o estado final do passo (sem arredondar para o quadro seguinte, que é outro slide)
                    t = t0 + min(f / FPS, p["dur"] - 0.001)
                    sig = pg.evaluate(f"render({t})")
                    if sig != ant_sig: ant_png = pg.screenshot(type="png"); ant_sig = sig
                    if f == 0: (CL / f"s{n:02d}_p{k:02d}.png").write_bytes(ant_png)
                    ff.stdin.write(ant_png)
                ff.stdin.close(); ff.wait()
                (CL / f"s{n:02d}_p{k:02d}_fim.png").write_bytes(ant_png)
            print(f"slide {n}: {len(q['passos'])} clipes", flush=True)
        nav.close()

elif modo == "pptx":
    import copy
    from lxml import etree
    from pptx import Presentation
    from pptx.util import Emu
    origem = Presentation(sys.argv[3]); saida = Path(sys.argv[4]).resolve()
    notas = [s.notes_slide.notes_text_frame.text if s.has_notes_slide else "" for s in origem.slides]
    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(18288000), Emu(10287000)
    vazio = prs.slide_layouts[6]
    NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
    ja = set()
    for q in PASSOS:
        n = q["i"] + 1; fala = fala_do_quadro(q["i"])
        for k, p in enumerate(q["passos"]):
            s = prs.slides.add_slide(vazio)
            mp4, png = CL / f"s{n:02d}_p{k:02d}.mp4", CL / f"s{n:02d}_p{k:02d}.png"
            if k == 0 and q["i"] == 0:          # capa: imagem, sem vídeo
                s.shapes.add_picture(str(CL / f"s{n:02d}_p00_fim.png"), 0, 0, prs.slide_width, prs.slide_height)
            else:
                v = s.shapes.add_movie(str(mp4), 0, 0, prs.slide_width, prs.slide_height, poster_frame_image=str(png), mime_type="video/mp4")
                # toca sozinho ao entrar no slide (Iniciar: Automaticamente) e para no último quadro
                sid = v.shape_id
                xml = f"""<p:timing xmlns:p="{NS}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:par><p:cTn id="2" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="4" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="5" dur="{max(1, round(p['dur'] * 1000))}" fill="hold"/><p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl></p:cBhvr></p:cmd>
</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>
<p:video><p:cMediaNode vol="80000" showWhenStopped="1"><p:cTn id="6" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:endCondLst><p:cond evt="onStopAudio" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:endCondLst></p:cTn><p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl></p:cMediaNode></p:video>
</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>"""
                el = s._element
                for t in el.findall(f"{{{NS}}}timing"): el.remove(t)
                novo = etree.fromstring(xml)
                ext = el.find(f"{{{NS}}}extLst")
                if ext is not None: ext.addprevious(novo)
                else: el.append(novo)
            if fala not in ja:
                s.notes_slide.notes_text_frame.text = notas[fala - 1]; ja.add(fala)
            elif k == 0:
                s.notes_slide.notes_text_frame.text = "(continuação da fala do slide anterior)"
    prs.save(saida)
    print(f"{saida}: {len(prs.slides)} slides do pptx para {len(PASSOS)} slides do deck")
