"""Revisão do deck de 16/12/2026: slides refeitos e três novos (ponto comercial, matriz fluxo x ticket, validações).

Uso: python3 revisar_deck.py entrada.pptx saida.pptx
Lê o deck de 29 slides e grava o de 32. Os números vêm do texto (TCC_vigente.md) e dos dados agregados:
notas por tema do B2 (B2_temas_frequencia.csv), renda dos bairros (Tabela 2), casas abertas por hora
(B1_abertos_por_hora.csv) e VPL por fluxo e ticket (Tabela 16). As formas novas levam nome "anim:<área>:..." para o
destaques.py e o camadas.py acharem as áreas pelo nome.
"""
import copy, csv, io, sys
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn

RAIZ = Path(__file__).resolve().parents[4]
ENT, SAI = sys.argv[1], sys.argv[2]
E = 9525
ROXO, ROXO2, LILAS, TXT, BORDA, ESCURO, CINZA = "581C87", "7E22CE", "D8B4FE", "334155", "E2E8F0", "3B0764", "64748B"


def px(v): return Emu(int(round(v * E)))


prs = Presentation(ENT)
lst = prs.part._element.sldIdLst

# uma nota antiga aponta para uma cópia órfã do slide 8: com outro nome, o python-pptx não duplica partes ao renumerar
from pptx.opc.packuri import PackURI
ok = {prs.part.related_part(s.rId) for s in lst}
for k, parte in enumerate(list(prs.part.package.iter_parts())):
    if str(parte.partname).startswith("/ppt/slides/slide") and parte not in ok:
        parte.partname = PackURI(f"/ppt/slides/orfao{k}.xml")
ORIG = [prs.part.related_part(s.rId).slide for s in lst]  # slides na ordem antiga, 1 a 29


def S(n): return ORIG[n - 1]


def forma(sl, sid): return next(sh for sh in sl.shapes if sh.shape_id == sid)


def apaga(sl, *ids):
    for i in ids:
        el = forma(sl, i)._element; el.getparent().remove(el)


def move(sl, sid, x=None, y=None, w=None, h=None):
    sh = forma(sl, sid)
    if x is not None: sh.left = px(x)
    if y is not None: sh.top = px(y)
    if w is not None: sh.width = px(w)
    if h is not None: sh.height = px(h)
    return sh


def tamanho(sh, sz):
    """Muda o corpo de todas as letras (pt) e a entrelinha fixa na mesma proporção."""
    el = sh._element; ant = None
    for rpr in el.iter(qn("a:rPr"), qn("a:endParaRPr")):
        if rpr.get("sz"): ant = ant or int(rpr.get("sz")); rpr.set("sz", str(int(sz * 100)))
    if ant:
        for sp in el.iter(qn("a:spcPts")):
            if sp.getparent().tag == qn("a:lnSpc"): sp.set("val", str(int(int(sp.get("val")) * sz * 100 / ant)))


def troca(sh, novo):
    """Troca o texto mantendo o estilo do primeiro trecho (quebras de linha com \\n viram parágrafos)."""
    tb = sh._element.find(qn("p:txBody")); ps = tb.findall(qn("a:p")); p0 = ps[0]
    r0 = copy.deepcopy(p0.find(qn("a:r"))); ppr = p0.find(qn("a:pPr"))
    for p in ps: tb.remove(p)
    for linha in novo.split("\n"):
        p = etree.SubElement(tb, qn("a:p"))
        if ppr is not None: p.append(copy.deepcopy(ppr))
        r = copy.deepcopy(r0); r.find(qn("a:t")).text = linha; p.append(r)


def alinha(sh, al):
    for p in sh._element.iter(qn("a:p")):
        ppr = p.find(qn("a:pPr"))
        if ppr is None: ppr = etree.Element(qn("a:pPr")); p.insert(0, ppr)
        ppr.set("algn", al)


def fonte(r, f):
    r.font.name = f; rpr = r._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs", "a:sym"):
        etree.SubElement(rpr, qn(tag)).set("typeface", f)


def texto(sl, x, y, w, h, pars, sz=18, font="Poppins", cor=TXT, al="l", anc="t", nome=None, entre=0, spc=None):
    tb = sl.shapes.add_textbox(px(x), px(y), px(w), px(h)); tf = tb.text_frame; tf.word_wrap = True
    bp = tf._txBody.find(qn("a:bodyPr"))
    for k in ("lIns", "tIns", "rIns", "bIns"): bp.set(k, "0")
    bp.set("anchor", {"t": "t", "m": "ctr", "b": "b"}[anc])
    for i, par in enumerate([pars] if isinstance(pars, str) else pars):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[al]
        if i and entre: p.space_before = Pt(entre)
        for t, o in ([(par, {})] if isinstance(par, str) else par):
            r = p.add_run(); r.text = t; f = o.get("font", font)
            fonte(r, f); r.font.size = Pt(o.get("sz", sz)); r.font.bold = "Bold" in f
            r.font.color.rgb = RGBColor.from_string(o.get("cor", cor))
            if spc: r._r.get_or_add_rPr().set("spc", str(spc))
    if nome: tb.name = nome
    return tb


def ret(sl, x, y, w, h, cor, raio=0, borda=None, bw=1.5, nome=None, tipo=None):
    tipo = tipo or (MSO_SHAPE.ROUNDED_RECTANGLE if raio else MSO_SHAPE.RECTANGLE)
    sh = sl.shapes.add_shape(tipo, px(x), px(y), px(w), px(h))
    st = sh._element.find(qn("p:style"))
    if st is not None: sh._element.remove(st)
    if raio: sh.adjustments[0] = min(0.5, raio / min(w, h))
    if cor: sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(cor)
    else: sh.fill.background()
    if borda: sh.line.color.rgb = RGBColor.from_string(borda); sh.line.width = Pt(bw)
    else: sh.line.fill.background()
    if nome: sh.name = nome
    return sh


def card(sl, x, y, w, h, nome, fundo="FFFFFF", borda=BORDA, barra=ROXO2):
    c = ret(sl, x, y, w, h, fundo, raio=20, borda=borda, bw=1.5, nome=nome)
    if barra:
        b = ret(sl, x + 1, y + 1, w - 2, 8, barra, nome=nome, tipo=MSO_SHAPE.ROUND_2_SAME_RECTANGLE)
        b.adjustments[0] = 0.5
    return c


def tracejado(sl, x1, y1, x2, y2, cor, nome=None, w=1.25):
    ln = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, px(x1), px(y1), px(x2), px(y2))
    st = ln._element.find(qn("p:style"))
    if st is not None: ln._element.remove(st)
    ln.line.color.rgb = RGBColor.from_string(cor); ln.line.width = Pt(w); ln.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if nome: ln.name = nome
    return ln


def atras(sl, *shs):
    """Põe as formas logo depois do fundo e do cabeçalho, atrás de todo o resto."""
    arv = sl.shapes._spTree; alvo = forma(sl, 5)._element
    for sh in shs:
        arv.remove(sh._element); alvo.addnext(sh._element); alvo = sh._element


def mistura(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (0, 2, 4)]; b = [int(c2[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(a[i] + (b[i] - a[i]) * t):02X}" for i in range(3))


def num(v, casas=2):
    s = f"{abs(v):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" if v < 0 else "") + s


def novo_slide(base, ids):
    """Slide novo com o fundo e as formas `ids` (cabeçalho, rodapé, progresso) copiados do slide `base`."""
    sl = prs.slides.add_slide(base.slide_layout)
    for ph in list(sl.placeholders): ph._element.getparent().remove(ph._element)
    bg = base._element.find(qn("p:cSld")).find(qn("p:bg"))
    if bg is not None: sl._element.find(qn("p:cSld")).insert(0, copy.deepcopy(bg))
    for sh in base.shapes:
        if sh.shape_id in ids or sh.name.startswith("Progresso"): sl.shapes._spTree.append(copy.deepcopy(sh._element))
    return sl


def rodape_ids(sl):
    return {sh.shape_id for sh in sl.shapes if sh.top and sh.top > px(970) and sh.has_text_frame}


def icone(sh, cor=ROXO2):
    im = Image.open(io.BytesIO(sh.image.blob)).convert("RGBA"); a = im.split()[3]
    novo = Image.new("RGBA", im.size, "#" + cor); novo.putalpha(a); b = io.BytesIO(); novo.save(b, "PNG"); b.seek(0)
    return b


# ---------- 11: ticket médio das 16 casas da cesta ----------
s = S(11); troca(forma(s, 26), "R$ 84,02"); troca(forma(s, 27), "Ticket médio declarado\nmediana de 16 casas")

# ---------- 12: nota média com elogio e com crítica, por tema ----------
s = S(12); apaga(s, 8)
temas = {r["tema"]: r for r in csv.DictReader(open(RAIZ / "dados-agregados/B2_avaliacoes/analise_conteudo/B2_temas_frequencia.csv", encoding="utf-8-sig"), delimiter=";")}
linhas = [("atendimento presencial", "atendimento presencial"), ("comida", "comida"), ("ambiente e decoração", "ambiente e decoração"),
          ("variedade do acervo", "variedade do acervo"), ("explicação de jogos", "explicação de jogos"),
          ("curadoria e conservação do acervo", "curadoria do acervo")]
G = "anim:graf:"
texto(s, 160, 376, 880, 30, "Nota média das avaliações que elogiam e que criticam cada tema (1 a 5)", sz=15, cor=CINZA, nome=G)
def X12(n): return 470 + (n - 1) * 130
lx = 470
for cor, rot in ((ROXO2, "Elogio"), ("94A3B8", "Crítica")):
    ret(s, lx, 420, 16, 16, cor, nome=G, tipo=MSO_SHAPE.OVAL); texto(s, lx + 24, 414, 120, 28, rot, sz=15, cor=TXT, nome=G); lx += 130
tracejado(s, lx, 428, lx + 28, 428, ROXO, nome=G); texto(s, lx + 36, 414, 300, 28, "mediana das casas: 4,70", sz=15, nome=G)
tracejado(s, X12(4.70), 458, X12(4.70), 838, ROXO, nome=G)
for i, (chave, rot) in enumerate(linhas):
    yc = 490 + i * 62; el, cr = float(temas[chave]["nota_media_elogio"]), float(temas[chave]["nota_media_critica"])
    texto(s, 150, yc - 15, 295, 30, rot, sz=16, font="Poppins Bold" if i == 0 else "Poppins", cor=ROXO if i == 0 else TXT, al="r", anc="m", nome=G)
    ret(s, X12(cr), yc - 2, X12(el) - X12(cr), 4, LILAS, nome=G)
    ret(s, X12(cr) - 11, yc - 11, 22, 22, "94A3B8", nome=G, tipo=MSO_SHAPE.OVAL)
    ret(s, X12(el) - 11, yc - 11, 22, 22, ROXO2, nome=G, tipo=MSO_SHAPE.OVAL)
    texto(s, X12(cr) - 84, yc - 14, 66, 28, num(cr), sz=15, cor=CINZA, al="r", anc="m", nome=G)
    texto(s, X12(el) + 16, yc - 14, 60, 28, num(el), sz=15, font="Poppins Bold", cor=ROXO, anc="m", nome=G)
ret(s, X12(1), 850, X12(5) - X12(1), 2, BORDA, nome=G)
for n in range(1, 6): texto(s, X12(n) - 20, 860, 40, 26, str(n), sz=14, cor=CINZA, al="c", nome=G)
troca(forma(s, 29), "Fonte: Bloco B2 (Gráfico 4; Quadro F1; seções 6.1 e 6.4); Picolo e Tontini (2008)")

# ---------- 13: só a grade ERRC; o ponto vai para um slide próprio ----------
s = S(13); apaga(s, 38)
troca(forma(s, 5), "Diferenciação pelo site que explica os jogos")
troca(forma(s, 30), "Fonte: Quadro 7 (grade ERRC); seção 6.1")

# ---------- novo (depois do 13): ponto comercial ----------
s13 = S(13)
n14 = novo_slide(s13, {2, 4, 5} | rodape_ids(s13))
troca(forma(n14, 4), "PARTE 4 DE 5 · RESULTADOS · OBJETIVO (II) · 6.4")
troca(forma(n14, 5), "Ponto nos dez bairros de maior renda de Salvador")
troca(forma(n14, 30), "Fonte: Tabela 2 e seção 6.4; QUALISalvador (Gomes et al., 2022)")
bairros = [("Pituba", 5742.28), ("Itaigara", 5438.74), ("Graça", 5425.88), ("Patamares", 5157.45),
           ("Caminho das Árvores", 4661.13), ("Vitória", 4385.77), ("Barra", 4163.10), ("Ondina/Chame-Chame", 3883.95),
           ("Rio Vermelho", 3713.90), ("Canela", 3675.82)]
assert abs(sum(v for _, v in bairros) / 10 - 4624.80) < 0.01
G = "anim:renda:"
card(n14, 127, 300, 1023, 625, G)
texto(n14, 160, 330, 960, 30, "Renda média familiar per capita por bairro, 2018 a 2020 (R$)", sz=15, cor=CINZA, nome=G)
for i, (b, v) in enumerate(bairros):
    yc = 405 + i * 52; w = 560 * v / bairros[0][1]
    texto(n14, 150, yc - 15, 280, 30, b, sz=16, al="r", anc="m", nome=G)
    ret(n14, 450, yc - 15, w, 30, ROXO2, nome=G)
    texto(n14, 450 + w + 10, yc - 15, 120, 30, num(v), sz=15, font="Poppins Bold", cor=ROXO, anc="m", nome=G)
for k, (y, grande, peq) in enumerate([(300, "R$ 4.624,80", "renda per capita média\ndos dez bairros"),
                                       (515, "160 bairros", "no ranking de renda do\nQUALISalvador (UFBA)"),
                                       (730, "100 a 150 m²", "área do ponto buscado\nnesses bairros")]):
    G = f"anim:c{k}:"
    card(n14, 1180, y, 612, 195, G)
    texto(n14, 1202, y + 38, 567, 56, grande, sz=40, font="Rubik Bold", cor=ROXO, al="c", nome=G)
    texto(n14, 1202, y + 100, 567, 70, peq.split("\n"), sz=18, al="c", nome=G)

# ---------- 15: números do salão em cima, aparecem na abertura; capacidade em clientes ----------
s = S(15)
for sid in (60, 61, 62): move(s, sid, y=380)
move(s, 55, y=560)
for sid in (56, 57, 58, 59): move(s, sid, y=610)
troca(forma(s, 59), "Capacidade diária: 143 clientes por dia")

# ---------- 16: coluna da direita com a matriz de casas abertas por dia e hora ----------
s = S(16)
for sid, y in ((40, 296), (41, 366), (42, 462)): move(s, sid, y=y)
for sid in range(43, 57): move(s, sid, y=500)
move(s, 57, y=576)
rot = copy.deepcopy(forma(s, 42)._element); s.shapes._spTree.append(rot)
rot_sh = s.shapes[-1]; rot_sh.name = "anim:abertas:rotulo"; rot_sh.top = px(642); troca(rot_sh, "LUDERIAS ABERTAS POR DIA E HORA")
ab = list(csv.DictReader(open(RAIZ / "dados-agregados/B1_estabelecimentos/B1_abertos_por_hora.csv", encoding="utf-8-sig"), delimiter=";"))
dias = [("segunda", "Seg"), ("terca", "Ter"), ("quarta", "Qua"), ("quinta", "Qui"), ("sexta", "Sex"), ("sabado", "Sáb"), ("domingo", "Dom")]
horas = list(range(10, 26)); vmax = max(int(r[d]) for r in ab for d, _ in dias)
G = "anim:abertas:"; X0, Y0, CW, RH = 1140, 680, 40.5, 27
for j, (d, rotd) in enumerate(dias):
    texto(s, 1085, Y0 + j * RH, 50, RH, rotd, sz=12, cor=CINZA, anc="m", nome=G)
    for i, h in enumerate(horas):
        v = int(ab[h][d]); cor = "E2E8F0" if v == 0 else mistura("F3E8FF", ROXO, (v / vmax) ** 0.8)
        ret(s, X0 + i * CW, Y0 + j * RH, CW - 2, RH - 2, cor, nome=G)
ret(s, X0 + 4 * CW - 2, Y0 + 1 * RH - 2, 9 * CW + 2, 5 * RH + 2, None, borda="F59E0B", bw=2.25, nome=G)
for i, h in enumerate(horas):
    if h % 2 == 0: texto(s, X0 + i * CW - 10, Y0 + 7 * RH + 4, CW + 20, 22, f"{h % 24}h", sz=11, cor=CINZA, al="c", nome=G)
texto(s, 1085, Y0 + 7 * RH + 30, 707, 24, [[("mais escuro: mais casas abertas (até 61 de 63); ", {}),
      ("contorno: o horário do plano", {"font": "Poppins Bold", "cor": "B45309"})]], sz=12, cor=CINZA, nome=G)
troca(forma(s, 30), "Fonte: capítulos 7 e 8; Figura 3; Bloco B1 (horário no Google Maps de 63 luderias)")

# ---------- 17: equipe em três cards, ícones da mesma cor; tributação com os números em destaque ----------
s = S(17)
pessoa, fogo, pasta = icone(forma(s, 59)), icone(forma(s, 62)), icone(forma(s, 64))
apaga(s, 59, 60, 61, 62, 63, 64, 65, 67)
move(s, 58, x=128, y=290, w=1664); move(s, 66, x=128, y=650, w=1664)
for k, (x, icones, rotulo) in enumerate([(128, [pessoa, pessoa], "2 atendentes"), (704, [fogo], "1 cozinheiro-chefe"),
                                          (1280, [pasta], "Sócio na gestão")]):
    G = f"anim:eq{k}:"; card(s, x, 340, 512, 260, G)
    larg = 96 * len(icones) + 8 * (len(icones) - 1); ix = x + 256 - larg / 2
    for ic in icones:
        ic.seek(0); pic = s.shapes.add_picture(ic, px(ix), px(372), px(96), px(96)); pic.name = G; ix += 104
    texto(s, x + 20, 492, 472, 50, rotulo, sz=24, font="Poppins Bold", cor=ROXO, al="c", nome=G)
G = "anim:trib:"; card(s, 128, 695, 1664, 225, G)
for k, (grande, peq) in enumerate([("Simples Nacional", "sociedade limitada"), ("7,95%", "sobre alimentos e bebidas"),
                                    ("11,64%", "sobre serviços")]):
    cx = 128 + 1664 / 6 * (2 * k + 1)
    texto(s, cx - 260, 740, 520, 70, grande, sz=40 if k else 32, font="Rubik Bold", cor=ROXO, al="c", anc="m", nome=G)
    texto(s, cx - 260, 820, 520, 40, peq, sz=19, al="c", nome=G)
    if k: ret(s, 128 + 1664 / 3 * k - 1, 735, 2, 150, BORDA, nome=G)

# ---------- 18: barras uma acima da outra, legendas maiores ----------
s = S(18)
move(s, 40, x=128, y=300, w=1664); tamanho(forma(s, 40), 16)
pcts = [28, 16, 15, 13, 10, 18]; x = 128; util = 1664 - 5 * 4
for k, p in enumerate(pcts):
    w = util * p / 100; a, b, c = 41 + 3 * k, 42 + 3 * k, 43 + 3 * k
    move(s, a, x=x, y=345, w=w, h=90); move(s, b, x=x, y=345, w=w, h=90); move(s, c, x=x, y=448, w=w, h=70)
    tamanho(forma(s, b), 24); tamanho(forma(s, c), 19); x += w + 4
    if k >= 4:  # letra branca nos dois tons mais escuros
        for sf in forma(s, b)._element.iter(qn("a:srgbClr")): sf.set("val", "FFFFFF")
move(s, 59, x=128, y=585, w=1664); tamanho(forma(s, 59), 16)
move(s, 60, x=128, y=630, w=1664, h=90); move(s, 61, x=152, y=630, w=1000, h=90); tamanho(forma(s, 61), 24)
xe = 128 + 1664 * 542 / 834
move(s, 62, x=xe, y=612, w=0, h=126)
move(s, 63, x=xe - 14 - 600, y=748, w=600, h=80); tamanho(forma(s, 63), 19)
move(s, 64, x=xe + 16, y=748, w=560, h=50); tamanho(forma(s, 64), 24)

# ---------- 19: sem o rótulo repetido; cards e letras maiores ----------
s = S(19); apaga(s, 65, 66, 68, 73, 75, 80, 82)
wc = (1664 - 48) / 3; novos = []
for k, (rt, fm, vl) in enumerate([(70, 71, 72), (77, 78, 79), (84, 85, 86)]):
    x = 128 + k * (wc + 24); G = f"anim:tma{k}:"
    novos += [ret(s, x, 360, wc, 440, ESCURO, raio=20, nome=G)]
    b = ret(s, x + 1, 361, wc - 2, 10, ROXO2, nome=G, tipo=MSO_SHAPE.ROUND_2_SAME_RECTANGLE); b.adjustments[0] = 0.5; novos.append(b)
    move(s, rt, x=x + 24, y=410, w=wc - 48, h=40); tamanho(forma(s, rt), 19)
    move(s, fm, x=x + 24, y=470, w=wc - 48, h=150); tamanho(forma(s, fm), 22)
    move(s, vl, x=x + 24, y=660, w=wc - 48, h=100); tamanho(forma(s, vl), 60)
atras(s, *novos)

# ---------- novo (depois do 22): VPL por fluxo e ticket (Tabela 16) ----------
s22 = S(22)
n24 = novo_slide(s22, {2, 4, 5} | rodape_ids(s22))
troca(forma(n24, 5), "Quedas pequenas e simultâneas zeram o VPL")
troca(forma(n24, 24), "Fonte: modelo financeiro (Tabela 16; seção 10.3); VPL em R$ mil")
tickets = ["R$ 64,54\n(−20%)", "R$ 72,60\n(−10%)", "R$ 80,67\n(provável)", "R$ 88,74\n(+10%)", "R$ 96,80\n(+20%)"]
mat = [("4,03 (pessimista)", [-618.32, -521.75, -425.69, -363.18, -149.06]), ("4,50", [-515.00, -407.91, -298.66, -59.32, 179.84]),
       ("4,73 (três menores)", [-464.78, -352.20, -162.22, 89.38, 340.10]), ("5,00 (ruptura)", [-405.08, -266.05, 0.00, 266.20, 527.39]),
       ("5,08 (mediana)", [-388.37, -224.74, 45.39, 315.67, 579.79]), ("5,50", [-289.97, 2.01, 294.54, 581.77, 867.44]),
       ("6,00", [-46.67, 271.94, 586.24, 898.08, 1209.88]), ("6,40 (provável)", [147.98, 486.05, 818.36, 1151.14, 1483.33]),
       ("7,00", [439.95, 802.85, 1166.56, 1530.18, 1893.37])]
G = "anim:matriz:"; card(n24, 127, 280, 1665, 650, G)
texto(n24, 560, 300, 1200, 28, "Ticket médio, em R$ por pessoa", sz=15, font="Poppins Bold", cor=ROXO, al="c", nome=G)
texto(n24, 160, 336, 370, 56, ["Fluxo no pico", "(pessoas por hora)"], sz=15, font="Poppins Bold", cor=ROXO, anc="b", nome=G)
CX, CWm, RY, RHm = 560, 240, 400, 56
for j, t in enumerate(tickets):
    texto(n24, CX + j * CWm, 336, CWm - 8, 56, t.split("\n"), sz=15, cor=TXT, al="c", anc="b", nome=G)
neg, pos = 618.32, 1893.37
destaque = {(7, 2), (4, 2), (2, 2), (4, 1)}  # provável e os três citados na fala
for i, (rot, vals) in enumerate(mat):
    y = RY + i * RHm
    texto(n24, 160, y, 370, RHm - 6, rot, sz=17, font="Poppins Bold" if "(" in rot else "Poppins", cor=ROXO if "(" in rot else TXT, anc="m", nome=G)
    for j, v in enumerate(vals):
        if v < 0: cor, ct = mistura("F8FAFC", "94A3B8", (-v / neg) ** 0.7), TXT
        elif v == 0: cor, ct = "FFFFFF", TXT
        else:
            t = (v / pos) ** 0.7; cor = mistura("EDE4FA", ROXO2, t); ct = "FFFFFF" if t > 0.55 else ROXO
        c = ret(n24, CX + j * CWm, y, CWm - 8, RHm - 6, cor, raio=6, borda=ROXO if (i, j) in destaque else (BORDA if v == 0 else None),
                bw=2.5 if (i, j) in destaque else 1.5, nome=G)
        texto(n24, CX + j * CWm, y, CWm - 8, RHm - 6, num(v), sz=17, font="Poppins Bold" if (i, j) in destaque else "Poppins",
              cor=ct, al="c", anc="m", nome=G)

# ---------- novo (antes do 23): as quatro validações ----------
s23 = S(23)
n25 = novo_slide(s23, {2, 4, 5} | rodape_ids(s23))
troca(forma(n25, 5), "Quatro validações antes de investir")
troca(forma(n25, 24), "Fonte: seção 10.4; Tabela 15")
vals4 = [("IMÓVEIS", "Visita aos imóveis de 100 a 150 m² nos dez bairros; o orçamento da reforma sai do imóvel escolhido",
          "Aluguel abaixo de R$ 124,78 por m², a ruptura"),
         ("FLUXO EM DIA COMUM", "Contagem direta na São Jogue de terça a quinta, com o protocolo das visitas",
          "Perto de 4,13 pessoas por hora, o que a curva indica"),
         ("CONSUMO POR MESA", "Nas mesmas visitas, os itens servidos em cada mesa, pelo cardápio da casa",
          "Acima de R$ 61,03 por pessoa, perto de R$ 80,67"),
         ("NOITES DE JOGOS", "Noites pagas num bar ou café parceiro do bairro, antes de assinar o aluguel",
          "Ao menos 5,00 pessoas por hora, a ruptura")]
wv = (1664 - 3 * 32) / 4
for k, (rot, desc, crit) in enumerate(vals4):
    x = 128 + k * (wv + 32); G = f"anim:val{k}:"
    card(n25, x, 300, wv, 560, G)
    texto(n25, x + 28, 332, 120, 70, str(k + 1), sz=48, font="Rubik Bold", cor=ROXO2, nome=G)
    texto(n25, x + 28, 415, wv - 56, 30, rot, sz=15, font="Poppins Bold", cor=ROXO, spc=120, nome=G)
    texto(n25, x + 28, 458, wv - 56, 170, desc, sz=19, nome=G)
    ret(n25, x + 28, 640, wv - 56, 2, BORDA, nome=G)
    texto(n25, x + 28, 662, wv - 56, 26, "CRITÉRIO", sz=13, font="Poppins Bold", cor=ROXO2, spc=150, nome=G)
    texto(n25, x + 28, 696, wv - 56, 140, crit, sz=19, font="Poppins Bold", cor=ROXO, nome=G)

# ---------- 23: abertura e as duas expansões, cada uma no seu card ----------
s = S(23)
troca(forma(s, 5), "Abertura enxuta; acervo e equipe crescem por etapas")
troca(forma(s, 24), "Fonte: seção 10.4; Quadro 17")
for (gx, lb, tt, bd), (l, t, b) in zip([(128, 8, 9, 10), (730, 14, 15, 16), (1333, 20, 21, 22)],
        [("ETAPA 1", "Abertura", "8 mesas, 249 jogos, de terça a sábado, das 14h às 23h"),
         ("ETAPA 2", "Acervo", "De 249 para 312 jogos, quando 10% das mesas pedem jogos fora do acervo"),
         ("ETAPA 3", "Equipe", "3º atendente, 2º cozinheiro e domingo, quando 7 das 8 mesas ficam ocupadas no pico")]):
    troca(forma(s, lb), l); troca(forma(s, tt), t); troca(forma(s, bd), b)
    move(s, lb, x=gx + 20, w=418); move(s, tt, x=gx + 20, w=418); move(s, bd, x=gx + 26, w=406)
    for sid in (lb, tt, bd): alinha(forma(s, sid), "ctr")
texto(s, 128, 830, 1664, 40, "Etapas 2 e 3: indicador por 3 meses seguidos e caixa para pagar a etapa", sz=19, al="c", nome="anim:regra:")

# ---------- 25: Monte Carlo em dois gráficos mais diretos ----------
s = S(25); apaga(s, *range(35, 62))
G = "anim:prob:"
texto(s, 166, 380, 930, 34, [[("Em cada 100 simulações, ", {}), ("79", {"font": "Poppins Bold", "cor": ROXO}), (" dão VPL positivo", {})]], sz=19, nome=G)
for k in range(100):
    c, r = divmod(k, 2)
    ret(s, 184 + c * 18, 428 + r * 18, 15, 15, ROXO2 if k < 79 else "CBD5E1", raio=3, nome=G)
texto(s, 184, 472, 400, 28, "79 positivos", sz=15, font="Poppins Bold", cor=ROXO2, nome=G)
texto(s, 681, 472, 400, 28, "21 negativos", sz=15, font="Poppins Bold", cor=CINZA, al="r", nome=G)
G = "anim:faixa:"
texto(s, 166, 560, 930, 34, "VPL nas 10 mil simulações, de P10 a P90 (R$ milhões)", sz=19, nome=G)
def X25(v): return 200 + (v + 0.5) * 290
ret(s, X25(-0.338), 690, X25(0) - X25(-0.338), 30, "CBD5E1", nome=G)
ret(s, X25(0), 690, X25(2.03) - X25(0), 30, LILAS, nome=G)
ret(s, X25(0.683) - 3, 676, 6, 58, ROXO, nome=G)
for v, rotulo, cor in ((-0.338, "P10: −R$ 338 mil", CINZA), (0.683, "mediana: R$ 683 mil", ROXO), (2.03, "P90: R$ 2,03 milhões", ROXO2)):
    texto(s, X25(v) - 140, 636, 280, 30, rotulo, sz=15, font="Poppins Bold", cor=cor, al="c", nome=G)
tracejado(s, X25(0), 672, X25(0), 760, ROXO, nome=G)
texto(s, X25(0) - 70, 764, 140, 26, "VPL = 0", sz=14, font="Poppins Bold", cor=ROXO, al="c", nome=G)
ret(s, X25(-0.5), 808, X25(2.5) - X25(-0.5), 2, BORDA, nome=G)
for v in (-0.5, 0, 0.5, 1, 1.5, 2, 2.5):
    texto(s, X25(v) - 30, 818, 60, 26, num(v, 1) if v else "0", sz=14, cor=CINZA, al="c", nome=G)

# ---------- 26: contribuições em três linhas, com o título em negrito ----------
s = S(26); sh = forma(s, 17); el = sh._element; el.getparent().remove(el)
texto(s, 1000, 572, 770, 210, [[("Acadêmica: ", {"font": "Poppins Bold", "cor": ROXO}), ("primeiro levantamento das luderias nas 15 metrópoles", {})],
                               [("Gerencial: ", {"font": "Poppins Bold", "cor": ROXO}), ("etapas das premissas documentadas", {})],
                               [("Social: ", {"font": "Poppins Bold", "cor": ROXO}), ("scripts e dados em repositório público", {})]],
      sz=19, entre=10, nome="TextBox 17")

# ---------- ordem final e numeração ----------
ids = list(lst); novos = {"n14": ids[29], "n24": ids[30], "n25": ids[31]}
ordem = ids[:13] + [novos["n14"]] + ids[13:22] + [novos["n24"], novos["n25"]] + ids[22:29]
for el in ids: lst.remove(el)
for el in ordem: lst.append(el)
for k, el in enumerate(ordem, 1):
    sl = prs.part.related_part(el.rId).slide
    for sh in sl.shapes:
        if sh.has_text_frame and sh.left and abs(sh.left - px(1744)) < px(4) and sh.text_frame.text.strip().isdigit():
            troca(sh, str(k))
prs.save(SAI)
print("slides:", len(ordem))
