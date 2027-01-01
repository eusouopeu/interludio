"""Vídeo narrado montado com os clipes da apresentação ao vivo (um clipe por clique), no ritmo da fala.

Uso: python3 narrado.py pasta_ao_vivo quadros.json narracao.wav saida.mp4
- pasta_ao_vivo: a pasta do ao_vivo.py e do clipes.py render (passos.json e clipes/sNN_pKK.mp4 e _fim.png).
- quadros.json: gerado pelo camadas_figma.py (início e duração de cada slide na narração e o gatilho de cada grupo,
  a primeira palavra falada que está no texto do grupo).
O vídeo e a apresentação ao vivo passam a ter as mesmas animações: o 1º clipe de cada slide entra no início da fala do
slide; cada clipe seguinte começa quando a fala chega ao 1º grupo do passo (0,1 s antes da palavra) ou, se o anterior
ainda estiver tocando, logo que ele termina; entre um clipe e outro fica o último quadro parado. Se os clipes não
couberem antes do fim da fala do slide, os de trás são puxados para mais cedo. Depois, a legenda:
../video_apresentacao/legenda/legenda.py pasta_do_audio saida.mp4 saida-legendado.mp4 quadros.json.
"""
import json, subprocess, sys
from pathlib import Path

FPS, ANTES = 30, 0.1
W, Q, AUDIO, SAIDA = Path(sys.argv[1]).resolve(), json.loads(Path(sys.argv[2]).read_text()), sys.argv[3], Path(sys.argv[4]).resolve()
PASSOS = json.loads((W / "passos.json").read_text())
CL = W / "clipes"; SEG = W / "narrado_seg"; SEG.mkdir(exist_ok=True)


def quadros(f):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)


def parado(png, n, nome):
    f = SEG / nome
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(png), "-frames:v", str(n),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS), str(f)], check=True)
    return f


lista = []; relato = []; total = 0
for q, p in zip(Q, PASSOS):
    assert q["i"] == p["i"]
    n = q["i"] + 1; F0 = round(q["inicio"] * FPS); L = round((q["inicio"] + q["dur"]) * FPS) - F0
    clipes = [CL / f"s{n:02d}_p{k:02d}.mp4" for k in range(len(p["passos"]))]
    nq = [quadros(c) for c in clipes]
    inis = [0]
    for k, ps in enumerate(p["passos"][1:], 1):
        if ps.get("fronteira"): t = q["tt_fronteira"]
        else: t = min(q["tt"][g] for g in ps["gs"])
        inis.append(max(round((t - ANTES) * FPS), inis[-1] + nq[k - 1]))
    if inis[-1] + nq[-1] > L:   # não cabe: puxa para trás, sem encavalar
        lim = L
        for k in range(len(inis) - 1, 0, -1):
            inis[k] = min(inis[k], lim - nq[k]); lim = inis[k]
    assert inis[-1] + nq[-1] <= L and all(b >= a + d for a, b, d in zip(inis, inis[1:], nq)), f"slide {n} não cabe"
    pos = 0
    for k, (c, a, d) in enumerate(zip(clipes, inis, nq)):
        if a > pos: lista.append(parado(CL / f"s{n:02d}_p{k - 1:02d}_fim.png", a - pos, f"s{n:02d}_g{k:02d}.mp4"))
        lista.append(c); pos = a + d
    if L > pos: lista.append(parado(CL / f"s{n:02d}_p{len(clipes) - 1:02d}_fim.png", L - pos, f"s{n:02d}_g{len(clipes):02d}.mp4"))
    total += L
    relato.append(f"slide {n:2d} {q['inicio']:7.1f} s: " + "  ".join(f"p{k}@{a / FPS:.1f}" for k, a in enumerate(inis)))

(SEG / "lista.txt").write_text("".join(f"file '{f}'\n" for f in lista))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(SEG / "lista.txt"), "-i", AUDIO,
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(SAIDA)], check=True)
print("\n".join(relato)); print(f"{total} quadros ({total / FPS:.1f} s), {len(lista)} trechos")
