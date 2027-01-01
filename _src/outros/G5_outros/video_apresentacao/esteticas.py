"""Melhorias de estética anotadas em 16/12/2026 para depois da regravação dos áudios (README, seção "A fazer…").

- Cor de alerta única (VERMELHO) para o que é risco: rupturas (slide 23), células negativas da matriz (24), sorteios
  negativos e P10 do Monte Carlo (28); o contorno do horário do plano (17) deixa o âmbar e fica roxo escuro.
- Rodapé "Fonte:" um ponto maior e mais escuro em todos os slides.
- Tornado (23) redesenhado em formas nativas, com o valor na ponta de cada barra e sem eixo nem grade.
- Mapa do B1 (8) redesenhado a partir da malha das UFs do IBGE, com contorno suave no lugar dos degraus.

Uso: python3 esteticas.py   (lê e grava textos-tcc/slides-video/slides-vfinal.pptx)
"""
import json, re
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

RAIZ = Path(__file__).resolve().parents[4]; PPTX = RAIZ / "textos-tcc/slides-video/slides-vfinal.pptx"
MALHA = RAIZ / "_src/pyScripts/B1_Estabelecimentos/5_outros/malha_uf_ibge.geojson"
E = 9525; px = lambda v: Emu(int(round(v * E)))
VERMELHO, VERM_CLARO, VERM_ESCURO = "DC2626", "FCA5A5", "991B1B"
ROXO, ROXO_ESC, CINZA, TEXTO = "7E22CE", "3B0764", "94A3B8", "334155"

prs = Presentation(PPTX)
sl = [prs.part.related_part(x.rId).slide for x in prs.part._element.sldIdLst]
S = lambda n: sl[n - 1]


def todas(shs):
    for sh in shs:
        yield sh
        if sh.shape_type == 6: yield from todas(sh.shapes)


def pinta_texto(sh, cor):
    for p in sh.text_frame.paragraphs:
        for r in p.runs: r.font.color.rgb = RGBColor.from_string(cor)


def pinta_fundo(sh, cor):
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(cor)


def mistura(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (0, 2, 4)], [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def caixa(slide, x, y, w, h, texto, pt, cor=TEXTO, negrito=False, alinha=PP_ALIGN.LEFT, nome=None):
    tb = slide.shapes.add_textbox(px(x), px(y), px(w), px(h)); tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = True; p = tf.paragraphs[0]; p.alignment = alinha; r = p.add_run(); r.text = texto
    r.font.size = Pt(pt); r.font.bold = negrito; r.font.color.rgb = RGBColor.from_string(cor); r.font.name = "Poppins"
    if nome: tb.name = nome
    return tb


# ---------- rodapé "Fonte:" em todos os slides ----------
for s in sl:
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith("Fonte"):
            for p in sh.text_frame.paragraphs:
                for r in p.runs: r.font.size = Pt(19); r.font.color.rgb = RGBColor.from_string("1E293B")

# ---------- slide 17: contorno do horário do plano em roxo escuro ----------
for sh in S(17).shapes:
    if "F59E0B" in etree.tostring(sh._element).decode():
        sh.line.color.rgb = RGBColor.from_string(ROXO_ESC); sh.line.width = Pt(3)
    if sh.has_text_frame and "contorno" in sh.text_frame.text:
        for r in sh.text_frame.paragraphs[0].runs:
            if "contorno" in r.text: r.font.color.rgb = RGBColor.from_string(ROXO_ESC)

# ---------- slide 23: rupturas em vermelho e tornado nativo ----------
s23 = S(23)
for sh in s23.shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() in ("5,00", "R$ 61,03"): pinta_texto(sh, VERMELHO)
antigo = [sh for sh in s23.shapes if sh.shape_id == 8][0]
antigo._element.getparent().remove(antigo._element)
TORN = [("Fluxo no pico", 4157), ("Ticket médio", 2752), ("Aluguel comercial", 630),
        ("CMV de alimentos e bebidas", 401), ("Horas de pico do dia comum", 191)]
caixa(s23, 166, 390, 880, 34, "Amplitude de cada premissa no VPL entre os extremos da faixa (R$ mil)", 17, "64748B", nome="anim:torn:tit")
X0, LARG, Y0, PASSO, ALT = 600, 285, 450, 86, 40
for k, (nome, v) in enumerate(TORN):
    y = Y0 + k * PASSO; cor = ROXO if k < 2 else CINZA
    caixa(s23, 150, y, X0 - 165, ALT, nome, 18, TEXTO, negrito=k < 2, alinha=PP_ALIGN.RIGHT, nome=f"anim:torn:r{k}")
    b = s23.shapes.add_shape(MSO_SHAPE.RECTANGLE, px(X0), px(y), px(max(6, LARG * v / 4157)), px(ALT))
    pinta_fundo(b, cor); b.line.fill.background(); b.shadow.inherit = False; b.name = f"anim:torn:b{k}"
    caixa(s23, X0 + LARG * v / 4157 + 12, y, 200, ALT, f"R$ {v:,} mil".replace(",", "."), 19, ROXO if k < 2 else "64748B",
          negrito=k < 2, nome=f"anim:torn:v{k}")
eixo = s23.shapes.add_connector(1, px(X0), px(Y0 - 12), px(X0), px(Y0 + 4 * PASSO + ALT + 12))
eixo.line.color.rgb = RGBColor.from_string("CBD5E1"); eixo.line.width = Pt(1.5); eixo.name = "anim:torn:eixo"

# ---------- slide 24: células negativas da matriz em vermelho ----------
s24 = S(24); fundos = [sh for sh in s24.shapes if sh.shape_type == 1 and sh.fill.type == 1]
for sh in s24.shapes:
    t = sh.text_frame.text.strip().replace("−", "-") if sh.has_text_frame else ""
    if not re.fullmatch(r"-[\d.]+,\d\d", t): continue
    v = float(t[1:].replace(".", "").replace(",", ".")); f = min(1, v / 620)
    alvo = [b for b in fundos if abs(b.left - sh.left) < 6 * E and abs(b.top - sh.top) < 6 * E]
    for b in alvo: pinta_fundo(b, mistura("FEE2E2", "B91C1C", 0.15 + 0.85 * f))
    pinta_texto(sh, "FFFFFF" if f > 0.45 else VERM_ESCURO)

# ---------- slide 28: sorteios negativos, P10 e card do P10 em vermelho ----------
s28 = S(28)
for sh in s28.shapes:
    xml = etree.tostring(sh._element).decode()
    if sh.name.startswith("anim:prob") and sh.shape_type == 1 and "CBD5E1" in xml: pinta_fundo(sh, VERMELHO)
    if sh.has_text_frame and sh.text_frame.text.strip() in ("21 negativos", "P10: −R$ 338 mil", "−R$ 338 mil"): pinta_texto(sh, VERMELHO)
    if sh.name.startswith("anim:faixa") and sh.shape_type == 1 and abs(sh.left / E - 246) < 3: pinta_fundo(sh, VERM_CLARO)

# ---------- slide 8: mapa das UFs a partir da malha do IBGE ----------
s8 = S(8); grupo = [sh for sh in s8.shapes if sh.name == "anim:mapa"][0]
ufs = {sh.name[3:]: sh for sh in grupo.shapes if sh.name.startswith("UF ")}
malha = {f["properties"]["uf"]: f["geometry"] for f in json.load(open(MALHA))["features"]}


def aneis(g):
    return [p[0] for p in g["coordinates"]] if g["type"] == "MultiPolygon" else [g["coordinates"][0]]


# transformação lon/lat → px ajustada às caixas atuais dos estados (onde estão as bolhas)
import numpy as np
A, bx, by = [], [], []
for uf, sh in ufs.items():
    pts = np.array([c for a in aneis(malha[uf]) for c in a])
    A.append([pts[:, 0].min(), pts[:, 0].max(), pts[:, 1].min(), pts[:, 1].max()])
    bx.append([sh.left / E, (sh.left + sh.width) / E]); by.append([sh.top / E, (sh.top + sh.height) / E])
A, bx, by = np.array(A), np.array(bx), np.array(by)
lon = np.r_[A[:, 0], A[:, 1]]; X = np.r_[bx[:, 0], bx[:, 1]]
lat = np.r_[A[:, 3], A[:, 2]]; Y = np.r_[by[:, 0], by[:, 1]]
ax_, bx_ = np.polyfit(lon, X, 1); ay_, by_ = np.polyfit(lat, Y, 1)
print(f"ajuste do mapa: x = {ax_:.2f}·lon + {bx_:.1f}; y = {ay_:.2f}·lat + {by_:.1f}")


def simplifica(pts, tol):
    # Douglas–Peucker simples, em px
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]; d = np.abs((b - a)[0] * (pts - a)[:, 1] - (b - a)[1] * (pts - a)[:, 0]) / (np.hypot(*(b - a)) + 1e-9)
    i = int(d.argmax())
    if d[i] > tol: return np.vstack([simplifica(pts[:i + 1], tol)[:-1], simplifica(pts[i:], tol)])
    return np.vstack([a, b])


for uf, velho in ufs.items():
    for anel in aneis(malha[uf]):
        pts = np.array(anel); pts = np.c_[ax_ * pts[:, 0] + bx_, ay_ * pts[:, 1] + by_]
        if np.ptp(pts[:, 0]) < 4 and np.ptp(pts[:, 1]) < 4 and uf != "DF": continue   # ilhas minúsculas
        meio = len(pts) // 2   # anel fechado: simplifica as duas metades (a primeira e a última ponta coincidem)
        pts = np.vstack([simplifica(pts[:meio + 1], 0.35)[:-1], simplifica(pts[meio:], 0.35)])
        fb = grupo.shapes.build_freeform(px(pts[0][0]), px(pts[0][1]), scale=1.0)
        fb.add_line_segments([(px(x), px(y)) for x, y in pts[1:]], close=True)
        novo = fb.convert_to_shape(); novo.name = f"UF {uf}"
        pinta_fundo(novo, "E9D5FF"); novo.line.color.rgb = RGBColor.from_string("FFFFFF"); novo.line.width = Pt(1.25)
        novo.shadow.inherit = False
        velho._element.addprevious(novo._element)
    velho._element.getparent().remove(velho._element)

prs.save(PPTX)
print("estética aplicada")
