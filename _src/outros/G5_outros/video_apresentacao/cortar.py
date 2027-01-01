"""Corta trechos de um áudio de fala, com transição curta para não estalar.
Uso: python3 cortar.py clipe.wav "a-b,c-d"   (segundos no áudio já sem o silêncio das pontas; b = 99 vai até o fim)
O arquivo é reescrito no lugar. Chamado pelo video_estatico.sh para os clipes do roteiro com sufixo ~a-b.
"""
import sys, wave
import numpy as np

arq, spec = sys.argv[1], sys.argv[2]
w = wave.open(arq); sr = w.getframerate(); nch = w.getnchannels(); sw = w.getsampwidth()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); w.close()
F = int(sr * 0.015)  # 15 ms de transição em cada emenda
cortes = sorted((float(a), float(b)) for a, b in (p.split("-") for p in spec.split(",")))
pedacos, ini = [], 0
for a, b in cortes:
    pedacos.append(x[ini:int(a * sr)]); ini = min(len(x), int(b * sr))
pedacos.append(x[ini:])
y = pedacos[0]
for p in pedacos[1:]:
    if len(p) == 0:  # corte até o fim: só a saída suave
        y = y.copy(); n = min(F, len(y)); y[-n:] *= np.linspace(1, 0, n); continue
    n = min(F, len(y), len(p)); r = np.linspace(1, 0, n)
    y = np.concatenate([y[:-n], y[-n:] * r + p[:n] * (1 - r), p[n:]])
o = wave.open(arq, "wb"); o.setnchannels(nch); o.setsampwidth(sw); o.setframerate(sr)
o.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); o.close()
