"""Troca texto por visuais nos slides 12, 15, 16, 17, 19 e 21.
Uso: python visuais.py entrada.pptx saida.pptx"""
import json, re, math, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "estetica.py")).read()
     .split("# ---------------------------------------------------------------- 6 e 7")[0])
from pptx.enum.shapes import MSO_CONNECTOR
CUR = None
def _nomeia(f):
    def g(*a, **k):
        s = f(*a, **k)
        if CUR: s.name = CUR
        return s
    return g
caixa, retangulo = _nomeia(caixa), _nomeia(retangulo)
D = os.path.dirname(os.path.abspath(__file__))
ICO = lambda n: os.path.join(D, "icones", n + ".png")
REPO = "/Users/pedro/Codigos/analise-dados/tcc-luderia"
BORDA, TRILHO = "E2E8F0", "CBD5E1"
sl = lambda n: p.slides[n - 1]


def apagar_faixa(n, a, b):
    apagar(n, *range(a, b + 1))


def rotulo(slide, x, y, w, texto, cor=ROXO_M, pt=13, alin="l"):
    tb = caixa(slide, x, y, w, 0.3, texto, pt, cor, negrito=True, alin=alin)
    for r in tb._element.iter(qn("a:rPr")): r.set("spc", "150")
    return tb


def alfa(s, v):
    c = s._element.find(".//" + qn("a:solidFill")).find(qn("a:srgbClr"))
    etree.SubElement(c, qn("a:alpha")).set("val", str(int(v * 1000)))


def oval(slide, cx, cy, d, cor, linha=None, lw=1.0):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, I(cx - d / 2), I(cy - d / 2), I(d), I(d))
    s.fill.solid(); s.fill.fore_color.rgb = RGBColor.from_string(cor)
    if linha: s.line.color.rgb = RGBColor.from_string(linha); s.line.width = Pt(lw)
    else: s.line.fill.background()
    s.shadow.inherit = False
    return s


def cartao(slide, x, y, w, h):
    retangulo(slide, x, y, w, h, BRANCO, linha=BORDA)
    retangulo(slide, x, y, w, 0.07, ROXO_M)


def icone(slide, nome, x, y, t):
    return slide.shapes.add_picture(ICO(nome), I(x), I(y), I(t), I(t))


def linha(slide, x1, y1, x2, y2, cor, pt):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x1), I(y1), I(x2), I(y2))
    c.line.color.rgb = RGBColor.from_string(cor); c.line.width = Pt(pt)
    return c


oval, icone, linha = _nomeia(oval), _nomeia(icone), _nomeia(linha)

# ================================================================ 1 · slide 15: fluxo e ocupação
s = sl(15)
for sid, txt in [(12, "pessoas por hora no pico (mediana de 5,08)"),
                 (20, "horas de pico equivalentes por semana"),
                 (28, "pessoas por mês: 192 por semana × 4,33")]:
    trocar_texto(forma(15, sid), [txt])
for g, ic in [(6, "Users-outline-7E22CE"), (14, "Clock-outline-7E22CE"), (22, "CalendarDays-outline-7E22CE")]:
    c = forma(15, g); x = c.left / 914400 + c.width / 914400 - 0.78; y = c.top / 914400 + 0.3
    icone(s, ic, x, y, 0.5)
apagar_faixa(15, 29, 44)
X0, W = 1.32, 17.35
CUR = "anim:ocup:rotulo"
rotulo(s, X0, 7.15, 10, "OCUPAÇÃO DO SALÃO NA DEMANDA MADURA")
CUR = "anim:ocup:trilho"
retangulo(s, X0, 7.6, W, 0.62, "E9E5F0", arred=True)
CUR = "anim:ocup:barra"
f = retangulo(s, X0, 7.6, W * 0.27, 0.62, ROXO_M, arred=True)
caixa(s, X0 + 0.25, 7.6, 4, 0.62, "27% da capacidade", 20, BRANCO, True, ancora="m")
CUR = "anim:ocup:legenda"
caixa(s, X0 + W * 0.27 + 0.3, 7.6, 8, 0.62, "capacidade diária: 8 mesas, 48 lugares", 16, CINZA, ancora="m")
for k, (num, txt) in enumerate([("3,6", "pessoas por grupo"), ("109 min", "de permanência"), ("1,3", "grupo por mesa por dia")]):
    x = X0 + k * W / 3; CUR = f"anim:stat:{k}"
    tb = caixa(s, x, 8.55, W / 3 - 0.2, 0.7, num, 30, ROXO, True)
    r = tb.text_frame.paragraphs[0].add_run(); r.text = "  " + txt
    r.font.size = Pt(18); r.font.name = "Poppins"; r.font.color.rgb = RGBColor.from_string(TEXTO)

# ================================================================ 2 · slide 16: planta, horário e equipe
s = sl(16)
apagar_faixa(16, 6, 29)
PW = 9.2; PH = PW * 1649 / 2400
retangulo(s, 1.32, 3.0, PW + 0.3, PH + 0.3, BRANCO, linha=BORDA)
s.shapes.add_picture(f"{REPO}/textos-tcc/figuras/7-1_planta_salao_48_lugares.png", I(1.47), I(3.15), I(PW), I(PH))
caixa(s, 1.32, 3.0 + PH + 0.42, PW + 0.3, 0.4, "Figura 3 – estudo compacto de layout do salão", 14, CINZA)
XR, WR = 11.3, 7.37
caixa(s, XR, 2.95, WR, 0.7, "8 mesas · 48 lugares", 34, ROXO, True)
caixa(s, XR, 3.7, WR, 0.7, ["ponto de 100 a 150 m² nos dez bairros", "até 143 pessoas por dia"], 18, TEXTO)
rotulo(s, XR, 4.75, WR, "45 H POR SEMANA, DAS 14H ÀS 23H")
dw, gap = 0.97, (WR - 7 * 0.97) / 6
for k, d in enumerate(["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]):
    aberto = 1 <= k <= 5
    retangulo(s, XR + k * (dw + gap), 5.15, dw, 0.7, ROXO_M if aberto else "E9E5F0", arred=True)
    caixa(s, XR + k * (dw + gap), 5.15, dw, 0.7, d, 16, BRANCO if aberto else CINZA, aberto, "c", ancora="m")
caixa(s, XR, 5.95, WR, 0.4, "cobre o pico dos concorrentes", 18, TEXTO)
rotulo(s, XR, 6.75, WR, "EQUIPE: 3 EMPREGADOS + O SÓCIO")
for k, (ics, txt) in enumerate([(["User-solid-7E22CE"] * 2, "2 atendentes"), (["Fire-solid-7E22CE"], "1 cozinheiro-chefe"),
                                 (["Briefcase-solid-581C87"], "sócio na gestão")]):
    cx = XR + k * WR / 3
    for j, ic in enumerate(ics):
        icone(s, ic, cx + j * 0.62, 7.15, 0.72)
    caixa(s, cx, 7.95, WR / 3, 0.4, txt, 17, TEXTO)
rotulo(s, XR, 8.75, WR, "TRIBUTAÇÃO")
caixa(s, XR, 9.1, WR, 0.8, ["Simples Nacional: 7,95% sobre A&B e 11,64% sobre serviços", "sociedade limitada"], 17, TEXTO)

# ================================================================ 3 · slide 17: investimento e equilíbrio
s = sl(17)
apagar_faixa(17, 24, 32)
XL, WL = 1.32, 8.4
CUR = "anim:inv:rotulo"
rotulo(s, XL, 7.3, WL, "INVESTIMENTO DE R$ 391 MIL", LILAS)
partes = [("Reforma", 28, "F3E8FF"), ("Pré-operac.", 16, "E9D5FF"), ("Capital de giro", 15, "D8B4FE"),
          ("Acervo", 13, "C084FC"), ("Cozinha", 10, "A855F7"), ("Demais", 18, "9333EA")]
x = XL
for k, (nome, pct, cor) in enumerate(partes):
    CUR = f"anim:inv:{k}"
    w = WL * pct / 100
    retangulo(s, x, 7.75, w - 0.04, 0.62, cor)
    caixa(s, x, 7.75, w - 0.04, 0.62, f"{pct}%", 16, ROXO if pct >= 13 else BRANCO, True, "c", ancora="m")
    caixa(s, x, 8.5, w - 0.04, 0.8, nome, 14, BRANCO, alin="c")
    x += w
XB, WB, MAX = 10.27, 8.4, 834
CUR = "anim:pes:rotulo"
rotulo(s, XB, 7.3, WB, "PESSOAS POR MÊS: PREVISTO E EQUILÍBRIO", LILAS)
CUR = "anim:pes:barra"
retangulo(s, XB, 7.75, WB * 834 / MAX, 0.62, LILAS)
caixa(s, XB + 0.2, 7.75, 6, 0.62, "834 previstos · R$ 68,20 mil/mês", 16, ROXO, True, ancora="m")
xm = XB + WB * 542 / MAX
CUR = "anim:pes:eq"
linha(s, xm, 7.62, xm, 8.5, BRANCO, 2.5)
caixa(s, xm - 4.0, 8.55, 3.95, 0.7, ["equilíbrio: 542 pessoas", "R$ 44,65 mil/mês"], 14, BRANCO, alin="r")
CUR = "anim:pes:folga"
caixa(s, xm + 0.15, 8.55, 4.0, 0.4, "53% acima do equilíbrio", 17, LILAS, True)
CUR = None

# ================================================================ 4 · slide 19: escada de gatilhos
s = sl(19)
for g in (6, 12, 18):
    geo(forma(19, g), h=3.85)
for a in (11, 17):
    geo(forma(19, a), y=3.97 + 3.85 / 2 - 0.5)
apagar(19, 23)
CUR = "anim:gat:rotulo"
rotulo(s, 1.32, 8.0, 17, "6 GATILHOS DE CONTINGÊNCIA, ANALISADOS EM ORDEM, DA TAXA DE ENTRADA AO ENCERRAMENTO")
gat = ["Pessoas por mesa", "Consumo baixo", "Dias comuns fracos", "Demanda baixa", "Caixa negativo", "Saída"]
cores = ["E9D5FF", "D8B4FE", "C084FC", "A855F7", "7E22CE", "581C87"]
sw, sg = (17.35 - 5 * 0.12) / 6, 0.12
for k, (t, cor) in enumerate(zip(gat, cores)):
    CUR = f"anim:gat:{k}"
    h = 0.95 + 0.11 * k; y = 9.95 - h; x = 1.32 + k * (sw + sg)
    retangulo(s, x, y, sw, h, cor)
    claro = k < 3
    tb = caixa(s, x + 0.18, y + 0.1, sw - 0.3, h - 0.15, f"G{k + 1}", 20, ROXO if claro else BRANCO, True)
    par = tb.text_frame.add_paragraph(); r = par.add_run(); r.text = t
    r.font.size = Pt(16); r.font.name = "Poppins"; r.font.color.rgb = RGBColor.from_string(ROXO if claro else BRANCO)

CUR = None
# ================================================================ 8 · slide 21: checklist de condições
s = sl(21)
apagar(21, 11)
lab = forma(21, 10); trocar_texto(lab, ["SÍNTESE · VIÁVEL NAS PREMISSAS PROVÁVEIS, SE"]); geo(lab, x=1.62, w=7.96)
itens = ["Fluxo no pico acima de 5,00 pessoas por hora", "Ticket médio acima de R$ 61,05",
         "Ponto nos dez bairros de maior renda", "Entrada de R$ 15 a R$ 25, abaixo da São Jogue"]
y0 = lab.top / 914400 + 0.45
for k, t in enumerate(itens):
    y = y0 + k * 0.44
    icone(s, "CheckCircle-solid-7E22CE", 1.75, y, 0.38)
    caixa(s, 2.25, y - 0.02, 7.4, 0.42, t, 19, TEXTO, ancora="m")

# ================================================================ 5 · slide 12: mapa das metrópoles + blocos B2 a B5
s = sl(12)
apagar_faixa(12, 6, 37)
cartao(s, 1.32, 3.1, 8.4, 6.82)
mapa = json.load(open("/Users/pedro/Codigos/apps/todavia/src/data/mapaBrasil.json"))
MX, MY, MS = 2.4, 3.3, 6.55          # canto e lado do mapa, em polegadas (100 unidades = MS)
esc = I(MS) / 100
grp = s.shapes.add_group_shape()
CUR = None
for uf, d in mapa["ufs"].items():
    sub = [m for m in re.split(r"(?=M)", d) if m.strip()]
    b = None
    for parte in sub:
        nums = list(map(float, re.findall(r"-?\d+\.?\d*", parte)))
        pts = list(zip(nums[0::2], nums[1::2]))
        if b is None: b = grp.shapes.build_freeform(pts[0][0], pts[0][1], scale=esc)
        else: b.move_to(*pts[0])
        b.add_line_segments(pts[1:], close=True)
    ff = b.convert_to_shape(I(MX), I(MY))
    ff.fill.solid(); ff.fill.fore_color.rgb = RGBColor.from_string("EDE4FA")
    ff.line.color.rgb = RGBColor.from_string(BRANCO); ff.line.width = Pt(0.75); ff.shadow.inherit = False
    ff.name = f"UF {uf}"
grp.name = "anim:mapa"
def xy(lat, lon):
    return MX + (lon + 73.99) / 39.2 * MS, MY + (5.27 - lat) / 39.02 * 99.6 / 100 * MS
# (nome, luderias, lat, lon, posição do rótulo)
met = [("São Paulo", 23, -23.55, -46.63, "br"), ("Rio de Janeiro", 7, -22.91, -43.17, "r"), ("Belo Horizonte", 6, -19.92, -43.94, "tr"),
       ("Brasília", 6, -15.79, -47.88, "t"), ("Curitiba", 6, -25.43, -49.27, "l"), ("Campinas", 3, -22.91, -47.06, "lt"),
       ("Florianópolis", 3, -27.59, -48.55, "l"), ("Fortaleza", 2, -3.73, -38.52, "r"), ("Porto Alegre", 2, -30.03, -51.23, "l"),
       ("Belém", 1, -1.46, -48.49, "t"), ("Goiânia", 1, -16.68, -49.25, "l"), ("Recife", 1, -8.05, -34.88, "l"),
       ("Salvador", 1, -12.97, -38.50, "r"), ("Vitória", 1, -20.32, -40.34, "r"), ("Manaus", 0, -3.12, -60.02, "t")]
dia = lambda n: 0.17 * math.sqrt(n) if n else 0.18
for nome, n, lat, lon, pos in sorted(met, key=lambda m: -m[1]):
    cx, cy = xy(lat, lon); d = dia(n); CUR = f"anim:bolha:{nome}"
    if n == 0: oval(s, cx, cy, d, BRANCO, ROXO_M, 1.5)
    elif nome == "Salvador": oval(s, cx, cy, 0.26, "DB2777", BRANCO, 1.5)
    else: o = oval(s, cx, cy, d, ROXO_M, BRANCO, 1.0); alfa(o, 85)
for nome, n, lat, lon, pos in met:
    cx, cy = xy(lat, lon); r = max(dia(n), 0.2) / 2 + 0.07; w = 2.6; CUR = f"anim:rot:{nome}"
    ssa = nome == "Salvador"
    cor, pt = ("DB2777", 14) if ssa else (TEXTO, 13)
    if pos == "lt":   # Campinas: dentro da bolha de São Paulo, rótulo à esquerda com linha de chamada
        lx, ly = cx - 0.75, cy - 0.45
        linha(s, cx, cy, lx + 0.05, ly + 0.16, CINZA, 0.75)
        bx, by, al = lx - w, ly, "r"
    else:
        bx, by, al = {"r": (cx + r, cy - 0.17, "l"), "l": (cx - r - w, cy - 0.17, "r"),
                      "t": (cx - w / 2, cy - r - 0.32, "c"), "br": (cx + 0.22, cy + 0.3, "l"),
                      "tr": (cx + 0.05, cy - r - 0.33, "l")}[pos]
    tb = caixa(s, bx, by, w, 0.32, nome + " ", pt, cor, ssa, al)
    rn = tb.text_frame.paragraphs[0].add_run(); rn.text = str(n)
    rn.font.size = Pt(pt); rn.font.name = "Poppins Bold"; rn.font.bold = True
    rn.font.color.rgb = RGBColor.from_string("DB2777" if ssa else ROXO)
CUR = "anim:b1"
rotulo(s, 1.62, 3.4, 4, "B1 · ORGANIZAÇÕES")
caixa(s, 1.62, 7.75, 3.3, 0.8, "63", 48, ROXO, True)
caixa(s, 1.62, 8.55, 3.3, 0.4, "luderias", 20, ROXO, True)
caixa(s, 1.62, 8.95, 3.2, 0.9, "em 14 das 15 metrópoles; de 164 candidatos, com mais de 100 avaliações", 13, CINZA)
XC, WC, HC = 10.2, 8.47, 2.1
CUR = "anim:cartoes"
for k, (kick, num, lab, desc) in enumerate([
        ("B2 · DOCUMENTOS", "1.628", "Avaliações", "Com texto, publicadas nos 3 meses antes da coleta, em outubro de 2026"),
        ("B3 · OBSERVAÇÃO", "4", "Visitas", "Nos dias de sexta e sábado, das 18h30 às 22h, nas duas unidades da São Jogue"),
        ("B4 E B5 · BASES", "26", "Anúncios de aluguel", "De 100 a 150 m², nos 10 bairros de maior renda; 75 itens orçados")]):
    y = 3.1 + k * (HC + 0.26)
    cartao(s, XC, y, WC, HC)
    rotulo(s, XC + 0.35, y + 0.3, 2.6, kick, pt=12)
    caixa(s, XC + 0.35, y + 0.65, 2.6, 1.0, num, 44, ROXO, True)
    caixa(s, XC + 3.0, y + 0.3, WC - 3.3, 0.5, lab, 22, ROXO, True)
    caixa(s, XC + 3.0, y + 0.85, WC - 3.3, 1.1, desc, 16, TEXTO)

CUR = None
p.save(SAI)
print("salvo", SAI)
