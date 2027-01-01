"""Padroniza volume e timbre dos trechos gravados em sessões diferentes.

Uso: python3 normalizar_voz.py pasta_de_trabalho   (reescreve clip/*.wav; o video_estatico.sh chama este script)
1. Timbre: mede, em cada trecho, a energia dos graves (80–250 Hz) e dos agudos (3–8 kHz) em relação aos médios
   (250 Hz–3 kHz) e corrige a diferença para a mediana dos trechos com um shelf de graves (200 Hz) e um de agudos
   (4 kHz), limitada a ±6 dB para não criar artefato.
2. Volume: cada trecho vai para -20 LUFS (loudnorm linear, sem compressão), e o loudnorm final do vídeo acerta o todo.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

W = Path(sys.argv[1]); CLIP = W / "clip"; LIM = 6.0


def ler(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", "48000", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def bandas(x):
    n = 4096; win = np.hanning(n); f = np.fft.rfftfreq(n, 1 / 48000); spec = np.zeros(len(f))
    quadros = [x[i:i + n] for i in range(0, len(x) - n, n // 2)]
    rms = np.array([np.sqrt(np.mean(q ** 2)) for q in quadros])
    for q, r in zip(quadros, rms):
        if r > 0.25 * np.median(rms[rms > 0]):  # só quadros com voz
            spec += np.abs(np.fft.rfft(q * win)) ** 2
    e = lambda a, b: spec[(f >= a) & (f < b)].sum()
    meio = e(250, 3000)
    return 10 * np.log10(e(80, 250) / meio), 10 * np.log10(e(3000, 8000) / meio)


fs = sorted(CLIP.glob("*.wav"))
med = {f: bandas(ler(f)) for f in fs}
g0 = np.median([v[0] for v in med.values()]); a0 = np.median([v[1] for v in med.values()])
for f in fs:
    g, a = med[f]
    cg = float(np.clip(g0 - g, -LIM, LIM)); ca = float(np.clip(a0 - a, -LIM, LIM))
    eq = f"bass=g={cg:.2f}:f=200:w=0.7,treble=g={ca:.2f}:f=4000:w=0.7"
    tmp = f.with_suffix(".tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", eq, str(tmp)], check=True)
    m = subprocess.run(["ffmpeg", "-i", str(tmp), "-af", "loudnorm=I=-20:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I=-20:TP=-2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", ln, "-ar", "48000", str(f)], check=True)
    tmp.unlink()
    print(f"{f.stem:8s} graves {g - g0:+5.1f} dB → {cg:+5.1f}   agudos {a - a0:+5.1f} dB → {ca:+5.1f}   volume {float(j['input_i']):6.1f} LUFS")
