"""Aplica as melhorias 1, 2, 3, 4, 6, 7 e 9 ao slides-vfinal.pptx.
Uso: python estetica.py entrada.pptx saida.pptx"""
import sys, copy
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

ENT, SAI = sys.argv[1], sys.argv[2]
p = Presentation(ENT)
ROXO, ROXO_M, LILAS, TEXTO, CINZA, CLARO, BRANCO = "581C87", "7E22CE", "D8B4FE", "334155", "64748B", "F8FAFC", "FFFFFF"
I = lambda v: int(Inches(v))


def forma(n, sid, raiz=None):
    for s in (raiz if raiz is not None else p.slides[n - 1].shapes):
        if s.shape_id == sid:
            return s
        if s.shape_type == 6:
            r = forma(n, sid, s.shapes)
            if r is not None:
                return r
    return None


def apagar(n, *ids):
    for sid in ids:
        s = forma(n, sid)
        if s is not None:
            s._element.getparent().remove(s._element)


def geo(s, x=None, y=None, w=None, h=None):
    if x is not None: s.left = I(x)
    if y is not None: s.top = I(y)
    if w is not None: s.width = I(w)
    if h is not None: s.height = I(h)


def body(s):
    return s._element.find(".//" + qn("a:bodyPr"))


def sem_quebra(s):
    b = body(s); b.set("wrap", "none")


def alinhar(s, a):
    for pPr in s._element.iter(qn("a:pPr")):
        pPr.set("algn", a)


def tamanho(s, pt):
    """Muda o corpo de todos os runs e escala a entrelinha fixa na mesma razão."""
    antigo = None
    for r in s._element.iter(qn("a:rPr")):
        antigo = antigo or int(r.get("sz"))
        r.set("sz", str(int(pt * 100)))
    for sp in s._element.iter(qn("a:spcPts")):
        if sp.getparent().tag == qn("a:lnSpc") and antigo:
            sp.set("val", str(round(int(sp.get("val")) * pt * 100 / antigo)))


def trocar_texto(s, linhas):
    """Mantém a formatação do primeiro run; cada item de `linhas` vira uma linha (quebra <a:br/>)."""
    a_p = s._element.find(".//" + qn("a:p"))
    runs = a_p.findall(qn("a:r"))
    modelo = runs[0]
    for r in runs + a_p.findall(qn("a:br")):
        a_p.remove(r)
    end = a_p.find(qn("a:endParaRPr"))
    for k, t in enumerate(linhas):
        if k:
            br = etree.SubElement(a_p, qn("a:br"))
            br.append(copy.deepcopy(modelo.find(qn("a:rPr"))))
            if end is not None: end.addprevious(br)
        r = copy.deepcopy(modelo); r.find(qn("a:t")).text = t
        if end is not None: end.addprevious(r)
        else: a_p.append(r)


def caixa(slide, x, y, w, h, texto, pt, cor, negrito=False, alin="l", fonte=None, ancora="t"):
    tb = slide.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE}[ancora]
    linhas = texto if isinstance(texto, list) else [texto]
    for k, t in enumerate(linhas):
        par = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        par.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[alin]
        r = par.add_run(); r.text = t
        f = r.font; f.size = Pt(pt); f.bold = negrito; f.color.rgb = RGBColor.from_string(cor)
        f.name = fonte or ("Poppins Bold" if negrito else "Poppins")
    return tb


def retangulo(slide, x, y, w, h, cor, arred=False, linha=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if arred else MSO_SHAPE.RECTANGLE, I(x), I(y), I(w), I(h))
    s.fill.solid(); s.fill.fore_color.rgb = RGBColor.from_string(cor)
    if linha: s.line.color.rgb = RGBColor.from_string(linha)
    else: s.line.fill.background()
    s.shadow.inherit = False
    if arred: s.adjustments[0] = 0.18
    return s


# ---------------------------------------------------------------- 6 e 7: etiqueta de parte e título-conclusão
PARTES = {1: "INTRODUÇÃO", 2: "REFERENCIAL TEÓRICO", 3: "METODOLOGIA", 4: "RESULTADOS", 5: "CONSIDERAÇÕES FINAIS"}
TIT = {  # slide: (parte, complemento da etiqueta, título)
    3: (1, "CONTEXTO", "Experiências crescem; Salvador tem só uma luderia"),
    4: (1, "PROBLEMA DE PESQUISA", "Falta evidência para investir em uma luderia"),
    5: (1, "1.1 OBJETIVOS", "Investir ou não, e sob quais condições"),
    6: (1, "1.2 JUSTIFICATIVA", "Três razões: rigor, decisão e lazer presencial"),
    7: (2, "CAPÍTULO 2", "Cinco blocos teóricos sustentam o plano"),
    8: (2, "QUADRO 1", "Cada conceito sustenta uma decisão do plano"),
    9: (3, "3.2 FONTES E INSTRUMENTOS", "Comportamento observado no lugar de questionários"),
    10: (3, "3.3 E 3.4 TRATAMENTO E ANÁLISE", "Cada bloco de dados tem sua técnica de análise"),
    11: (3, "APÊNDICE D · MATRIZ DE EVIDÊNCIAS", "Cada objetivo ligado a variáveis e a uma fonte"),
    12: (3, "3.2.1 A 3.2.4 BLOCOS DE COLETA", "63 luderias, 1.628 avaliações e 4 visitas"),
    13: (4, "OBJETIVO (I) · 5.4 E 6.3", "Entrada de R$ 15 a R$ 25, abaixo da São Jogue"),
    14: (4, "OBJETIVO (II) · 6.1 E 6.4", "Atendimento é obrigatório: a crítica derruba a nota"),
    15: (4, "OBJETIVO (III) · 6.6", "834 pessoas por mês, com 27% do salão ocupado"),
    16: (4, "OBJETIVO (IV) · 7 E 8", "8 mesas, 45 horas semanais e Simples Nacional"),
    17: (4, "OBJETIVO (V) · 9.2 E 9.4", "VPL de R$ 818 mil e payback em 3,51 anos"),
    18: (4, "OBJETIVO (VI) · 10.3", "Fluxo no pico e ticket médio concentram o risco"),
    19: (4, "OBJETIVO (VII) · 10.4", "Duas validações antes, seis gatilhos depois"),
    20: (5, "11 OBJETIVO GERAL", "Viável nas premissas prováveis, com faixa larga"),
    21: (5, "11.2 E 11.3", "Salvador comporta uma luderia, sob condições"),
}
for n, (parte, compl, titulo) in TIT.items():
    k = forma(n, 4)
    trocar_texto(k, [f"PARTE {parte} DE 5 · {PARTES[parte]} · {compl}"])
    geo(k, w=15.5)
    t = forma(n, 5)
    trocar_texto(t, [titulo]); tamanho(t, 40); geo(t, h=0.62)

# ---------------------------------------------------------------- 2: rodapé (número, fonte) + indicador de progresso
for n in range(2, 23):
    sl = p.slides[n - 1]
    for s in list(sl.shapes):
        if not s.has_text_frame or abs(s.top - I(10.25)) > I(0.05):
            continue
        txt = s.text_frame.text.strip()
        if txt.isdigit():
            geo(s, x=18.17, w=0.5); alinhar(s, "r"); sem_quebra(s)
        else:
            geo(s, w=15.4)
    if n in TIT:
        parte = TIT[n][0]
        escuro = n == 17
        for k in range(5):
            ativo = k + 1 == parte
            cor = (BRANCO if ativo else ROXO_M) if escuro else (ROXO_M if ativo else LILAS)
            d = sl.shapes.add_shape(MSO_SHAPE.OVAL, I(17.0 + k * 0.22), I(10.34), I(0.13), I(0.13))
            d.fill.solid(); d.fill.fore_color.rgb = RGBColor.from_string(cor); d.line.fill.background()
            d.shadow.inherit = False; d.name = f"Progresso {k + 1}"

# ---------------------------------------------------------------- 1: sobreposições
# slide 7: títulos dos cartões com a largura do cartão
for card, tit in [(6, 9), (11, 14), (16, 19), (21, 24), (26, 29)]:
    c, t = forma(7, card), forma(7, tit)
    t.left, t.width = c.left + I(0.2), c.width - I(0.4)
    alinhar(t, "ctr"); tamanho(t, 22.5)
# slide 2: "Resultados" com a largura do cartão; linha de cima sem quebra
r = forma(2, 24); r.left, r.width = forma(2, 23).left, forma(2, 23).width; alinhar(r, "ctr")
geo(forma(2, 4), w=17.0)
# slide 9: "Contagem direta", "Bases públicas de dados", "Ativos fixos" (coordenadas do grupo)
for sid, x, w in [(40, 0.33, 6.85), (48, 0.25, 10.92), (56, 0.25, 10.92)]:
    s = forma(9, sid); s.left, s.width = I(x), I(w); alinhar(s, "ctr")

# ---------------------------------------------------------------- 3: texto encostando na borda
# slide 19: cartões mais altos, setas centradas, frase de baixo descida
for g in (6, 12, 18):
    geo(forma(19, g), h=4.3)
for t in (10, 16, 22):
    geo(forma(19, t), h=2.7)
for a in (11, 17):
    geo(forma(19, a), y=5.6)
geo(forma(19, 23), y=8.6)
# slide 17: rótulo e valor em duas linhas
for chip, txt in [(24, 26), (27, 29), (30, 32)]:
    geo(forma(17, chip), h=1.12)
    s = forma(17, txt); geo(s, w=forma(17, chip).width / 914400 - 0.38, h=0.8)
    a_p = s._element.find(".//" + qn("a:p")); r1, r2 = a_p.findall(qn("a:r"))[:2]
    r1.find(qn("a:t")).text = r1.find(qn("a:t")).text.rstrip(":")
    r2.find(qn("a:t")).text = r2.find(qn("a:t")).text.strip()
    br = etree.Element(qn("a:br")); br.append(copy.deepcopy(r1.find(qn("a:rPr")))); r1.addnext(br)
# slide 13: descrições em duas linhas equilibradas
for sid, linhas in [(15, ["Entrada mediana de terça a quinta", "R$ 25,00 na sexta e no sábado (21 casas)"]),
                    (21, ["Taxa, bebida e hambúrguer", "mediana de 16 casas"]),
                    (27, ["Ticket médio declarado", "mediana de 21 casas"])]:
    s = forma(13, sid); trocar_texto(s, linhas); tamanho(s, 18); geo(s, h=0.7)
# slide 14: descrições dos números menores para caber no cartão
for sid in (15, 21):
    tamanho(forma(14, sid), 18)

# ---------------------------------------------------------------- 4: Quadro 1 e referências legíveis
sl = p.slides[7]
apagar(8, *range(6, 44))
LIN = [("Produto", "Economia da experiência", "Pine e Gilmore apud Fitzsimmons e Fitzsimmons (2014)"),
       ("Setor", "Cinco forças; PESTEL; SWOT", "Porter (2008); Kotler e Keller (2013)"),
       ("Cliente", "Atributo obrigatório e atrativo (PRC)", "Picolo e Tontini (2008)"),
       ("Capacidade", "Lei de Little; ponto de equilíbrio", "Fitzsimmons e Fitzsimmons (2014); Bruni (2018)"),
       ("Viabilidade", "TMA, VPL, TIR e payback", "Bruni (2018); Assaf Neto (2014)"),
       ("Risco", "Sensibilidade e ponto de ruptura", "Assaf Neto (2014); Pfeffer e Sutton (2006)")]
gf = sl.shapes.add_table(7, 3, I(1.33), I(2.97), I(17.33), I(6.4))
gf.name = "Quadro 1"
tbl = gf.table
tblPr = tbl._tbl.tblPr
for at in ("firstRow", "bandRow"):
    tblPr.set(at, "0")
sid = tblPr.find(qn("a:tableStyleId"))
if sid is not None: tblPr.remove(sid)
for c, w in enumerate((3.0, 6.4, 7.93)):
    tbl.columns[c].width = I(w)
tbl.rows[0].height = I(0.7)
for r in range(1, 7):
    tbl.rows[r].height = I(0.95)


def borda(cell, lados, cor, larg=12700):
    tcPr = cell._tc.get_or_add_tcPr()
    for lado in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = etree.SubElement(tcPr, qn(lado))
        if lado in lados:
            ln.set("w", str(larg)); f = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(f, qn("a:srgbClr")).set("val", cor)
        else:
            ln.set("w", "0"); etree.SubElement(ln, qn("a:noFill"))
    # lnL..lnB precisam vir antes do preenchimento
    fill = tcPr.find(qn("a:solidFill"))
    if fill is not None:
        tcPr.remove(fill); tcPr.append(fill)


CAB = ("Dimensão", "Conceito ou variável", "Autores")
for r in range(7):
    for c in range(3):
        cell = tbl.cell(r, c)
        cell.margin_left = cell.margin_right = I(0.2); cell.margin_top = cell.margin_bottom = I(0.06)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor.from_string(ROXO if r == 0 else (BRANCO if r % 2 else CLARO))
        par = cell.text_frame.paragraphs[0]
        run = par.add_run(); run.text = CAB[c] if r == 0 else LIN[r - 1][c]
        f = run.font; f.size = Pt(22)
        negrito = r == 0 or c == 0
        f.bold = negrito; f.name = "Poppins Bold" if negrito else "Poppins"
        f.color.rgb = RGBColor.from_string(BRANCO if r == 0 else (ROXO if c == 0 else TEXTO))
        borda(cell, ("a:lnB",), "E2E8F0")

# referências em duas colunas, corpo maior
sl = p.slides[21]
refs = [forma(22, i).text_frame.text.lstrip("• ").strip() for i in range(10, 23)]
apagar(22, *range(10, 23))
geo(forma(22, 6), y=3.0, h=6.0)
for b in list(p.slides[21].shapes):
    if b.shape_type == 6 and b.height < I(0.12):
        geo(b, y=3.0)
for col, (x, itens) in enumerate([(1.8, refs[:7]), (10.25, refs[7:])]):
    tb = caixa(sl, x, 3.35, 8.0, 6.0, itens, 21, TEXTO)
    tb.name = f"Referências {col + 1}"
    for par in tb.text_frame.paragraphs:
        pPr = par._p.get_or_add_pPr()
        pPr.set("marL", str(I(0.3))); pPr.set("indent", str(-I(0.3)))
        sa = etree.SubElement(pPr, qn("a:spcAft")); etree.SubElement(sa, qn("a:spcPts")).set("val", "900")
        bf = etree.SubElement(pPr, qn("a:buFont")); bf.set("typeface", "Arial")
        etree.SubElement(pPr, qn("a:buChar")).set("char", "•")
        # autor em versal fica em negrito até o primeiro parêntese
        r0 = par.runs[0]; t = r0.text; k = t.find(" (")
        if k > 0:
            r0.text = t[:k]; r0.font.bold = True; r0.font.name = "Poppins Bold"
            r1 = par.add_run(); r1.text = t[k:]
            r1.font.size = Pt(21); r1.font.name = "Poppins"; r1.font.color.rgb = RGBColor.from_string(TEXTO)

# ---------------------------------------------------------------- 9: slide 20 com números padronizados
trocar_texto(forma(20, 26), ["R$ 2,04 milhões"])
sl = p.slides[19]
g = forma(20, 8); x0, y0 = g.left / 914400, g.top / 914400
apagar(20, 8)
caixa(sl, x0, y0, 9.5, 0.4, "Em cada 100 simulações, quantas dão VPL positivo", 20, CINZA)
W = 9.3
retangulo(sl, x0 + 0.1, y0 + 0.5, W * 0.7891, 0.72, ROXO)
retangulo(sl, x0 + 0.1 + W * 0.7891, y0 + 0.5, W * (1 - 0.7891), 0.72, "CBD5E1")
caixa(sl, x0 + 0.35, y0 + 0.5, 5, 0.72, "VPL positivo", 24, BRANCO, True, ancora="m")
caixa(sl, x0 + 0.1 + W * 0.7891, y0 + 0.5, W * (1 - 0.7891), 0.72, "negativo", 20, "1E293B", True, "c", ancora="m")
caixa(sl, x0, y0 + 1.6, 9.5, 0.4, "VPL nas 10 mil simulações, de P10 a P90 (R$ milhões)", 20, CINZA)
esc = lambda v: x0 + 0.45 + (v + 0.5) * (8.8 / 3.0)
retangulo(sl, esc(-0.339), y0 + 2.62, esc(2.04) - esc(-0.339), 0.34, "D4C4E0", arred=True)
for v, cor, lg in [(0, ROXO_M, 0.05), (0.682, ROXO, 0.06)]:
    retangulo(sl, esc(v) - lg / 2, y0 + 2.48, lg, 0.62, cor)
caixa(sl, esc(0) - 1.75, y0 + 2.0, 1.65, 0.4, "VPL = 0", 22, ROXO_M, True, "r")
caixa(sl, esc(0.682) - 1.6, y0 + 2.0, 3.2, 0.4, "mediana R$ 682 mil", 22, ROXO, True, "c")
caixa(sl, esc(-0.339), y0 + 3.15, 3.5, 0.4, "P10: −R$ 339 mil", 22, ROXO, alin="l")
caixa(sl, esc(2.04) - 3.5, y0 + 3.15, 3.5, 0.4, "P90: R$ 2,04 milhões", 22, ROXO, alin="r")
for v in (-0.5, 0, 0.5, 1.0, 1.5, 2.0, 2.5):
    retangulo(sl, esc(v) - 0.01, y0 + 3.85, 0.02, 0.12, "94A3B8")
    caixa(sl, esc(v) - 0.5, y0 + 4.02, 1.0, 0.35, f"{v:.1f}".replace(".", ",").replace("-", "−") if v else "0", 18, CINZA, alin="c")

p.save(SAI)
print("ok", SAI)
