"""Captura o player.html quadro a quadro (30 fps, 1920 × 1080) e exporta o vídeo com a narração.

Uso:
  python render.py conferir pasta_de_trabalho [s1 s2 ...]   # capturas de cada slide em 3 instantes (início, meio, fim)
  python render.py video pasta_de_trabalho saida.mp4 [de ate] # vídeo inteiro (ou o trecho de..ate, em s)
Precisa do Playwright com o Chromium (pip install playwright; playwright install chromium), do ffmpeg e de
pasta_de_trabalho/narracao.wav, linha.js e camadas/ (camadas.py). Quadro igual ao anterior não é capturado de novo.
"""
import shutil, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

FPS = 30
modo, W = sys.argv[1], Path(sys.argv[2]).resolve()
shutil.copy(Path(__file__).parent / "player.html", W / "player.html")
shutil.copytree(Path(__file__).parent / "fontes", W / "fontes", dirs_exist_ok=True)  # Rubik e Poppins (OFL) para os números que contam

with sync_playwright() as pw:
    nav = pw.chromium.launch()
    pg = nav.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    pg.goto((W / "player.html").as_uri()); pg.wait_for_function("window.pronto !== undefined"); pg.evaluate("window.pronto")
    linha = pg.evaluate("LINHA"); total = pg.evaluate("DURACAO")
    if modo == "conferir":
        pasta = W / "conferir"; pasta.mkdir(exist_ok=True)
        quais = {int(x) for x in sys.argv[3:]} or {s["n"] for s in linha}
        for s in linha:
            if s["n"] not in quais: continue
            for rot, f in (("a", 0.62), ("b", 0.5), ("c", 0.98)):
                t = s["inicio"] + (f if rot == "a" else s["dur"] * f)
                pg.evaluate(f"render({t})"); pg.screenshot(path=str(pasta / f"s{s['n']:02d}{rot}.png"))
        print(pasta)
    else:
        saida = Path(sys.argv[3]).resolve()
        de, ate = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.0, total)
        n0, n1 = round(de * FPS), round(ate * FPS)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png", "-i", "-",
                               "-ss", f"{de:.3f}", "-t", f"{ate - de:.3f}", "-i", str(W / "narracao.wav"),
                               "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
                               "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k",
                               "-shortest", "-movflags", "+faststart", str(saida)], stdin=subprocess.PIPE)
        ant_sig, ant_png, capt = None, None, 0
        for i in range(n0, n1):
            sig = pg.evaluate(f"render({i / FPS})")
            if sig != ant_sig:
                ant_png = pg.screenshot(type="png"); ant_sig = sig; capt += 1
            ff.stdin.write(ant_png)
            if (i - n0) % 3000 == 0: print(f"quadro {i - n0}/{n1 - n0} ({capt} capturados)", flush=True)
        ff.stdin.close(); ff.wait()
        print(f"{saida}: {n1 - n0} quadros, {capt} capturados")
    nav.close()
