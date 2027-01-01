"""Legenda do vídeo: legenda.srt e o vídeo com a legenda gravada na imagem.
Uso: python3 legenda.py pasta_de_trabalho video_entrada.mp4 video_saida.mp4 [quadros.json]
Com quadros.json (gerado pelo video_animado/camadas_figma.py, deck do Figma): o slide fica em tela cheia e a legenda entra
na faixa "Área da legenda" do próprio slide; na capa e no encerramento, que não têm a faixa, numa tarja escura entre o subtítulo e o nome do autor.
Lê da pasta de trabalho do video_estatico.sh as listas seg/l<nn>.txt (ordem e duração de cada trecho da narração) e, de
palavras/<clipe>.txt (whisper com uma palavra por linha), o tempo das palavras; o texto vem de falas.txt (transcrição
corrigida). Cada clipe vira blocos de até duas linhas, quebrados de preferência na pontuação; o tempo de cada bloco sai da
palavra do whisper na mesma proporção do texto. O slide é reduzido a 87% numa moldura escura e a legenda ocupa a faixa de
baixo, sem cobrir conteúdo nem a fonte do slide; entra por sobreposição de PNGs (este ffmpeg não tem libass)."""
import re, sys, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
W, ENT, SAI = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
QUADROS = __import__("json").loads(Path(sys.argv[4]).read_text()) if len(sys.argv) > 4 else None
FONTE = ImageFont.truetype(str(AQUI.parent.parent / "video_animado/fontes/Poppins-Regular.ttf"), 37)
LARG_MAX, VW, VH = 1150, 1920, 1080          # largura máxima da linha (px) e tamanho do quadro
SW, SH, SX, SY, MOLDURA = 1664, 936, 128, 12, "0x1B1029"   # slide reduzido, posição e cor da moldura; faixa da legenda: y 948–1080
FALAS = dict(l.rstrip("\n").split("|", 1) for l in (AQUI / "falas.txt").read_text().splitlines() if l and not l.startswith("#"))


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


def palavras(clipe):
    """[(início, fim)] das palavras do whisper no clipe acelerado."""
    out = []
    for l in (W / "palavras" / f"{clipe}.txt").read_text().splitlines():
        m = re.match(r"\[(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)\]\s+(\S.*)", l)
        if m:
            a = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]); b = int(m[4]) * 3600 + int(m[5]) * 60 + float(m[6])
            out.append((a, b))
    return out


def larg(t):
    return FONTE.getlength(t)


def blocos(texto):
    """Divide o texto em blocos de até duas linhas; cada bloco é uma lista de palavras."""
    texto = re.sub(r"(R\$|−R\$) (\S+)( mil| milhões| milhão)?", lambda m: m[0].replace(" ", "\u00a0"), texto)  # valor inteiro numa linha
    ps = texto.split(" "); out = []; i = 0
    while i < len(ps):
        # maior trecho que cabe em duas linhas; recua até uma pontuação se ela estiver na segunda metade
        j = i + 1
        while j < len(ps) and len(linhas(ps[i:j + 1])) <= 2: j += 1
        if j < len(ps):
            for k in range(j, i + (j - i) // 2, -1):
                if re.search(r"[.,:;?!]$", ps[k - 1]): j = k; break
            if len(ps) - j <= 2: j = len(ps) if len(linhas(ps[i:])) <= 2 else j - 3  # sem sobra de uma ou duas palavras soltas
        out.append(ps[i:j]); i = j
    return out


def linhas(ps):
    """Quebra equilibrada em linhas que cabem em LARG_MAX."""
    t = " ".join(ps)
    if larg(t) <= LARG_MAX * 0.6: return [t]
    melhor = None
    for k in range(1, len(ps)):
        a, b = " ".join(ps[:k]), " ".join(ps[k:])
        if larg(a) <= LARG_MAX and larg(b) <= LARG_MAX:
            d = abs(larg(a) - larg(b))
            if melhor is None or d < melhor[0]: melhor = (d, [a, b])
    return melhor[1] if melhor else [t, ""] * 2


def caixa_em(t):
    """Faixa da legenda do quadro do Figma no instante t; None na capa e no encerramento."""
    for q in QUADROS:
        if q["inicio"] <= t < q["inicio"] + q["dur"]: return q["leg"]
    return QUADROS[-1]["leg"]


def quadro(ls, f, t=0):
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); alt = 47
    y0 = (SY + SH + VH) / 2 - alt * len(ls) / 2
    if QUADROS:
        cx = caixa_em(t)
        if cx: x0, ya, x1, yb = cx; xm = (x0 + x1) / 2
        else:
            ya, yb, xm = VH - 308, VH - 208, VW / 2   # entre o subtítulo e o nome do autor
            d.rounded_rectangle((xm - 720, ya, xm + 720, yb), 16, fill=(27, 16, 41, 215))
        y0 = (ya + yb) / 2 - alt * len(ls) / 2
        for k, l in enumerate(ls):
            d.text((xm, y0 + alt * k + alt / 2), l, font=FONTE, fill=(255, 255, 255, 255), anchor="mm")
        im.save(f); return
    for k, l in enumerate(ls):
        d.text((VW / 2, y0 + alt * k + alt / 2), l, font=FONTE, fill=(255, 255, 255, 255), anchor="mm")
    im.save(f)


def hms(t):
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)):03d}".replace(",1000", ",999")


# 1. Início de cada clipe na narração, somando os trechos das listas seg/l<nn>.txt
cues = []; t = 0.0
for L in sorted((W / "seg").glob("l*.txt")):
    for l in L.read_text().splitlines():
        f = Path(l.split("'")[1]); d = dur(f)
        if f.parent.name == "rap":
            c = f.stem; ws = palavras(c); bl = blocos(FALAS[c]); n = sum(len(b) for b in bl); k = 0
            for b in bl:
                i0 = round(k / n * len(ws)); i1 = max(i0, round((k + len(b)) / n * len(ws)) - 1)
                a = ws[min(i0, len(ws) - 1)][0] if ws else 0; z = ws[min(i1, len(ws) - 1)][1] if ws else d
                cues.append([t + a, t + max(z, a + 1.0), linhas(b)]); k += len(b)
        t += d
for a, b in zip(cues, cues[1:]):   # segura o bloco até o próximo, se a pausa for curta, e nunca sobrepõe
    a[1] = b[0] if b[0] - a[1] < 0.6 else min(a[1] + 0.3, b[0])
(W / "legenda").mkdir(exist_ok=True)
with open(W / "legenda.srt", "w") as o:
    for k, (a, b, ls) in enumerate(cues, 1): o.write(f"{k}\n{hms(a)} --> {hms(b)}\n" + "\n".join(ls) + "\n\n")

# 2. PNGs e lista de concatenação (vazio entre blocos), sobrepostos ao vídeo
Image.new("RGBA", (VW, VH), (0, 0, 0, 0)).save(W / "legenda/vazio.png")
lst = []; agora = 0.0
for k, (a, b, ls) in enumerate(cues):
    quadro(ls, W / f"legenda/c{k:04d}.png", a)
    if a > agora: lst.append(("vazio.png", a - agora))
    lst.append((f"c{k:04d}.png", b - a)); agora = b
lst.append(("vazio.png", 1.0))
with open(W / "legenda/lista.txt", "w") as o:
    for f, d in lst: o.write(f"file '{W}/legenda/{f}'\nduration {d:.3f}\n")
    o.write(f"file '{W}/legenda/vazio.png'\n")
FUNDO = "[0:v]null[b];" if QUADROS else f"[0:v]scale={SW}:{SH},pad={VW}:{VH}:{SX}:{SY}:color={MOLDURA}[b];"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ENT, "-f", "concat", "-safe", "0", "-i", str(W / "legenda/lista.txt"),
                "-filter_complex", FUNDO + f"[1:v]fps=30,format=rgba[l];[b][l]overlay=0:0:eof_action=pass:shortest=0,format=yuv420p",
                "-c:v", "libx264", "-crf", "20", "-threads", "4", "-c:a", "copy", "-movflags", "+faststart", SAI], check=True)
print(f"{len(cues)} blocos de legenda")
