import sys, json, glob, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
out = {}
for f in (sys.argv[2:] or sorted(glob.glob("/Users/pedro/Codigos/analise-dados/tcc-luderia/vozes/*.wav"))):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
    audio = np.frombuffer(raw, np.float32)
    segs, _ = m.transcribe(audio, language="pt", word_timestamps=True)
    out[f] = [[w.start, w.end, w.word] for s in segs for w in s.words]
    print(f, len(out[f]), flush=True)
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False)
print("FIM", flush=True)
