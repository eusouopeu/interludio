"""Acha o instante em que cada slide começa, casando o início da nota do
apresentador com a transcrição (palavras com tempo) dos áudios."""
import json, re, sys, unicodedata, difflib
from pptx import Presentation

PPTX, WORDS, OUT, GAP = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])

def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", w)

words = json.load(open(WORDS))
files = sorted(words)  # nomes trazem a hora: ordem cronológica
stream, offset, durs = [], 0.0, []
import subprocess
for f in files:
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
          "format=duration", "-of", "csv=p=0", f]).decode())
    for s, e, w in words[f]:
        n = norm(w)
        if n:
            stream.append((offset + s, n, f))
    durs.append(d)
    offset += d + GAP
total = offset - GAP

notes = [s.notes_slide.notes_text_frame.text for s in Presentation(PPTX).slides]
toks = [t for t in (norm(w) for w in " ".join(n.split()) .split()) if t]
seq = [w for _, w, _ in stream]

starts, pos = [0.0], 0
for i, n in enumerate(notes[1:], 2):
    head = [t for t in (norm(w) for w in n.split()) if t][:10]
    best, bi = -1, pos
    for j in range(pos, len(seq) - len(head) + 1):
        r = difflib.SequenceMatcher(None, head, seq[j:j + len(head)]).ratio()
        if r > best:
            best, bi = r, j
    if seq[bi] != head[0] and seq[bi+1] == head[0]: bi += 1
    starts.append(max(0.0, stream[bi][0] - 0.3))
    print(f"slide {i:2d} t={stream[bi][0]:7.2f} ratio={best:.2f} [{stream[bi][2][-11:-4]}] "
          f"{' '.join(seq[bi:bi+6])} | {' '.join(head[:6])}")
    pos = bi + 1

json.dump({"starts": starts, "total": total, "files": files, "durs": durs}, open(OUT, "w"))
