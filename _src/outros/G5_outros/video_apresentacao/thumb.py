from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, sys
O = sys.argv[1]; SAI = sys.argv[2]
F = lambda n, s: ImageFont.truetype(f"{O}/fontes/{n}.ttf", s)
W, H = 1280, 720
y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
t = np.clip(0.55 * x + 0.45 * y, 0, 1)[..., None]
c0, c1 = np.array([0x6B, 0x21, 0xA8]), np.array([0x2E, 0x10, 0x4A])
im = Image.fromarray((c0 * (1 - t) + c1 * t).astype(np.uint8))
# mapa do slide 12 (estado com Salvador em destaque), recortado do cartão
m = Image.open(f"{O}/th/mapa.png").convert("RGB"); e = m.width / 20
mapa = m.crop((int(2.25 * e), int(3.3 * e), int(9.72 * e), int(9.9 * e)))
mw = 530; mh = int(mapa.height * mw / mapa.width); mapa = mapa.resize((mw, mh), Image.LANCZOS)
cx, cy = 706, (H - mh - 40) // 2
sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sombra).rounded_rectangle((cx - 20 + 10, cy - 20 + 18, cx + mw + 20 + 10, cy + mh + 20 + 18), 30, fill=(10, 0, 25, 150))
im = Image.alpha_composite(im.convert("RGBA"), sombra.filter(ImageFilter.GaussianBlur(16)))
d = ImageDraw.Draw(im)
d.rounded_rectangle((cx - 20, cy - 20, cx + mw + 20, cy + mh + 20), 30, fill=(255, 255, 255, 255))
im.paste(mapa, (cx, cy))
d = ImageDraw.Draw(im)
X = 64
d.rectangle((X, 92, X + 8, 122), fill=(0xD8, 0xB4, 0xFE))
d.text((X + 22, 92), "DADOS EM JOGO · TCC UFBA", font=F("PoppinsBold", 26), fill=(0xD8, 0xB4, 0xFE))
ft = F("RubikBold", 84); y0 = 160; lh = 96
for k, partes in enumerate([[("Vale abrir", "FFFFFF")], [("uma luderia", "FFFFFF")], [("em ", "FFFFFF"), ("Salvador?", "F472B6")]]):
    xx = X
    for txt, cor in partes:
        d.text((xx, y0 + k * lh), txt, font=ft, fill="#" + cor); xx += d.textlength(txt, font=ft)
fs = F("Poppins", 26)
d.text((X, y0 + 3 * lh + 22), "Plano de negócios baseado em evidências", font=fs, fill=(0xF3, 0xE8, 0xFF))
pill = "63 luderias · 1.628 avaliações · 4 visitas"
fp = F("PoppinsBold", 24); pw = d.textlength(pill, font=fp)
py = y0 + 3 * lh + 92
d.rounded_rectangle((X, py, X + pw + 44, py + 54), 27, fill=(0xF4, 0x72, 0xB6))
d.text((X + 22, py + 11), pill, font=fp, fill=(0x2E, 0x10, 0x4A))
im.convert("RGB").save(SAI, quality=92)
print("ok")
