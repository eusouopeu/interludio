"""Grupos animáveis de cada slide do slides-vfinal.pptx: card com tudo que está dentro dele, ou formas soltas vizinhas.

Uso como módulo: grupos(prs, n) → lista de (nome, ids, caixa_px, texto), em ordem de leitura.
Uso direto: python3 grupos.py deck.pptx   (lista os grupos de todos os slides para conferência)
Cabeçalho (até 190 px), rodapé (de 980 px) e fundo de tela cheia ficam parados. Os slides do destaques.py usam as
áreas de lá (AREAS), que já casam com a fala; os outros, este agrupamento automático.
"""
import sys
from pptx import Presentation

PX = 9525


def caixa(sh):
    return (sh.left / PX, sh.top / PX, (sh.left + sh.width) / PX, (sh.top + sh.height) / PX)


def contem(a, b, tol=4):
    return a[0] - tol <= b[0] and a[1] - tol <= b[1] and b[2] <= a[2] + tol and b[3] <= a[3] + tol


def toca(a, b, folga=10):
    return not (a[2] + folga < b[0] or b[2] + folga < a[0] or a[3] + folga < b[1] or b[3] + folga < a[1])


def texto(sh):
    if sh.has_text_frame: return sh.text_frame.text
    if sh.shape_type == 6: return " ".join(texto(x) for x in sh.shapes)
    return ""


def moveis(s):
    out = []
    for sh in s.shapes:
        if sh.width is None: continue
        c = caixa(sh)
        if c[1] <= 190 or c[1] >= 980 or (c[2] - c[0] >= 1900 and c[3] - c[1] >= 1000): continue
        out.append((sh, c))
    return out


def grupos_auto(s):
    fs = moveis(s)
    area = lambda c: (c[2] - c[0]) * (c[3] - c[1])
    cont = sorted([(sh, c) for sh, c in fs if area(c) >= 40000 and sh.shape_type in (1, 6, 13)], key=lambda x: -area(x[1]))
    tops = []  # contêineres que não estão dentro de outro
    for sh, c in cont:
        if not any(contem(c2, c) for _, c2 in tops): tops.append((sh, c))
    gs = [dict(ids={sh.shape_id}, cx=c, txt=texto(sh)) for sh, c in tops]
    soltos = []
    for sh, c in fs:
        if any(sh.shape_id in g["ids"] for g in gs): continue
        dono = [g for g in gs if contem(g["cx"], c)]
        if dono: dono[0]["ids"].add(sh.shape_id); dono[0]["txt"] += " " + texto(sh)
        else: soltos.append(dict(ids={sh.shape_id}, cx=c, txt=texto(sh)))
    mudou = True  # soltos que se tocam viram um grupo só
    while mudou:
        mudou = False
        for i in range(len(soltos)):
            for j in range(i + 1, len(soltos)):
                a, b = soltos[i], soltos[j]
                if toca(a["cx"], b["cx"]):
                    a["ids"] |= b["ids"]; a["txt"] += " " + b["txt"]
                    a["cx"] = (min(a["cx"][0], b["cx"][0]), min(a["cx"][1], b["cx"][1]), max(a["cx"][2], b["cx"][2]), max(a["cx"][3], b["cx"][3]))
                    soltos.pop(j); mudou = True; break
            if mudou: break
    gs += soltos
    gs.sort(key=lambda g: (round(g["cx"][1] / 60), g["cx"][0]))
    return [(f"g{i}", g["ids"], g["cx"], " ".join(g["txt"].split())) for i, g in enumerate(gs)]


if __name__ == "__main__":
    prs = Presentation(sys.argv[1])
    for n, s in enumerate(prs.slides, 1):
        print(f"== {n}")
        for nome, ids, c, t in grupos_auto(s):
            print(f"  {nome} {sorted(ids)[:6]}{'…' if len(ids) > 6 else ''} ({len(ids)}) {[round(v) for v in c]} {t[:60]}")
