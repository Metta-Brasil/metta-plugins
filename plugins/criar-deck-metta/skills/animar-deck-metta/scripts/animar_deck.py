#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""animar-deck-metta v2: o Claude interpreta o proposito de cada slide, o usuario
aprova o plano, e este script so EXECUTA o plano aprovado.

Comandos:
  rascunho deck.pptx [-o pasta] [--modo auto|metta|externo]
      Le o deck e grava <pasta>/rascunho.md (para o Claude ler) e rascunho.json:
      objetos de cada slide com id, tipo, texto, posicao, paragrafos, papel fixo
      sugerido (so no modo metta) e cliques sugeridos pela geometria.
  aplicar deck.pptx plano.json [-o saida.pptx]
      Aplica exatamente o plano aprovado. Grava saida e <saida>-relatorio.md.
  conferir saida.pptx plano.json
      (Windows com PowerPoint) abre o arquivo e confere cliques e efeitos.

Formato do plano (plano.json):
{
  "modo": "metta" | "externo",
  "transicao": "morph" | "fade" | "nenhuma",
  "manter_animacao": [12, 40],          # slides de fora com animacao do autor: nao mexe
  "slides": {
    "3": {"tipo": "lista", "proposito": "...",
          "cliques": [
             {"entra": [["12"], ["14:p0"]], "nota": "o problema"},
             {"entra": [["14:p1-2"]], "nota": "as duas causas"}]}
  }
}
Cada clique tem grupos; os grupos entram em sequencia (150 ms entre eles), e os
alvos de um grupo entram juntos. Alvo = "id" (objeto inteiro) ou "id:pK" /
"id:pK-M" (paragrafos K a M de uma caixa de texto, contando do 0).
Slide fora do plano ou com "cliques": [] fica so com a transicao.
"""
import argparse, itertools, json, os, re, sys
from types import SimpleNamespace
from lxml import etree
from pptx import Presentation

# ---------- estilo de movimento padrao Metta (sobrio: sem mola, sem overshoot) ----------
DUR_ENTRADA = 400      # ms, fade + subida curta com desaceleracao
SUBIDA = ".03"         # fracao da altura do slide
STAGGER = 150          # ms entre grupos de um mesmo clique
DUR_TRANSICAO = 700    # ms
MAX_CLIQUES = 4
W, H = 13.333, 7.5     # atualizado pelo tamanho real do deck

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
}
EMU = 914400.0


def set_dims(prs):
    global W, H
    W, H = prs.slide_width / EMU, prs.slide_height / EMU


# ================================================================ geometria
def vis_bbox(sh):
    x, y, w, h = sh.left / EMU, sh.top / EMU, sh.width / EMU, sh.height / EMU
    r = sh._element.xpath(".//a:xfrm/@rot")
    rot = (int(r[0]) / 60000.0 if r else 0) % 180
    if abs(rot - 90) < 1:
        cx, cy = x + w / 2, y + h / 2
        w, h = h, w
        x, y = cx - w / 2, cy - h / 2
    return x, y, x + w, y + h


def area(b):
    return max(b[2] - b[0], 0.02) * max(b[3] - b[1], 0.02)


def inter(a, b):
    dx = min(a[2], b[2]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[1], b[1])
    return max(dx, 0) * max(dy, 0)


def gap(a, b):
    dx = max(b[0] - a[2], a[0] - b[2], 0)
    dy = max(b[1] - a[3], a[1] - b[3], 0)
    return (dx * dx + dy * dy) ** 0.5


def union_bbox(items):
    return (min(i.b[0] for i in items), min(i.b[1] for i in items),
            max(i.b[2] for i in items), max(i.b[3] for i in items))


def xoverlap(a, b):
    ov = min(a[2], b[2]) - max(a[0], b[0])
    return ov / max(min(a[2] - a[0], b[2] - b[0]), 0.01)


# ================================================================ leitura
def fonte_item(sh):
    m = 0
    if sh.has_text_frame:
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if r.font.size:
                    m = max(m, r.font.size.pt)
    return m


def placeholder_tipo(sh):
    try:
        if sh.is_placeholder:
            return str(sh.placeholder_format.type).split(".")[-1].split(" ")[0].lower()
    except Exception:
        pass
    return None


def read_items(slide):
    out = []
    for sh in slide.shapes:
        if sh.left is None or sh.width is None:
            continue
        tag = etree.QName(sh._element).localname
        b = vis_bbox(sh)
        paras = []
        if sh.has_text_frame:
            paras = [p.text if hasattr(p, "text") else "".join(r.text for r in p.runs)
                     for p in sh.text_frame.paragraphs]
        text = "\n".join(paras).strip()
        filled = sh._element.find("p:spPr/a:solidFill", NS) is not None or \
            sh._element.find("p:spPr/a:gradFill", NS) is not None or \
            sh._element.find("p:spPr/a:blipFill", NS) is not None
        has_chart = bool(getattr(sh, "has_chart", False))
        has_table = bool(getattr(sh, "has_table", False))
        out.append(SimpleNamespace(
            sh=sh, sid=sh.shape_id, tag=tag, b=b, text=text, paras=paras, filled=filled,
            line=(tag == "cxnSp"), pic=(tag == "pic"), chart=has_chart, table=has_table,
            group=(tag == "grpSp"), ph=placeholder_tipo(sh), fonte=fonte_item(sh)))
    return out


def tipo_legivel(it):
    if it.chart:
        return "grafico"
    if it.table:
        return "tabela"
    if it.group:
        return "grupo"
    if it.pic:
        return "imagem"
    if it.line:
        return "linha"
    if it.text:
        return "texto" if not it.filled else "caixa+texto"
    return "forma"


def fora_da_tela(it):
    return it.b[1] < -0.5 or it.b[3] > H + 0.5 or it.b[0] < -0.5 or it.b[2] > W + 0.5


def andaime_ids(items):
    ls = [i for i in items if i.line and not fora_da_tela(i) and max(i.b[2] - i.b[0], i.b[3] - i.b[1]) >= 2.5]
    h = [i for i in ls if (i.b[2] - i.b[0]) > (i.b[3] - i.b[1])]
    v = [i for i in ls if i not in h]
    return {i.sid for g in (h, v) if len(g) >= 3 for i in g}


def classify_fixed_metta(it, andaime=()):
    """Papel fixo no MOLDE METTA (13,33 x 7,5 in). So vale para deck Metta."""
    x0, y0, x1, y1 = it.b
    if y0 >= 6.7:
        return "rodape"
    if y0 < 0.8 and y1 <= 0.85 and (y1 - y0) < 0.7:
        return "cabecalho"
    if not it.line and not it.text:
        bleed = x0 <= 0.05 or y0 <= 0.05 or x1 >= W - 0.05 or y1 >= H - 0.05
        if it.pic or it.tag == "sp":
            if bleed or area(it.b) >= 0.35 * W * H:
                return "ornamento"
    if it.text and not it.line and 0.8 <= y0 <= 1.9 and (x1 - x0) >= 9 and (y1 - y0) <= 1.1:
        return "titulo"
    if it.line and fora_da_tela(it):
        return "ornamento"
    if it.line and it.sid not in andaime and max(x1 - x0, y1 - y0) >= 5:
        return "linha-base"
    return None


def classify_fixed_externo(it):
    """Deck de fora: so o que e seguro sem conhecer o molde. O resto quem decide
    e o Claude, olhando a imagem."""
    if it.ph in ("title", "center_title", "subtitle", "footer", "date", "slide_number"):
        return {"center_title": "titulo", "title": "titulo", "subtitle": "titulo"}.get(it.ph, "rodape")
    x0, y0, x1, y1 = it.b
    if not it.line and not it.text and (it.pic or it.tag == "sp"):
        if area(it.b) >= 0.6 * W * H:
            return "ornamento"
    if it.line and fora_da_tela(it):
        return "ornamento"
    return None


# ================================================================ rascunho por geometria
class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def f(self, i):
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


def build_units(items):
    n = len(items)
    dsu = DSU(n)
    lines = [i for i, it in enumerate(items) if it.line and max(it.b[2] - it.b[0], it.b[3] - it.b[1]) >= 2.5]
    horiz = [i for i in lines if (items[i].b[2] - items[i].b[0]) > (items[i].b[3] - items[i].b[1])]
    vert = [i for i in lines if i not in horiz]
    for grp in (horiz, vert):
        if len(grp) >= 3:
            ub = union_bbox([items[i] for i in grp])
            ex = (ub[0] - 2.4, ub[1] - 0.5, ub[2] + 0.1, ub[3] + 0.8)
            for i, it in enumerate(items):
                cx, cy = (it.b[0] + it.b[2]) / 2, (it.b[1] + it.b[3]) / 2
                if ex[0] <= cx <= ex[2] and ex[1] <= cy <= ex[3]:
                    dsu.u(i, grp[0])
    for i in range(n):
        for j in range(i + 1, n):
            m = min(area(items[i].b), area(items[j].b))
            if inter(items[i].b, items[j].b) / m >= 0.6:
                dsu.u(i, j)

    def groups():
        g = {}
        for i in range(n):
            g.setdefault(dsu.f(i), []).append(i)
        return list(g.values())

    def ub(idx):
        return union_bbox([items[k] for k in idx])

    changed = True
    while changed:
        changed = False
        gs = groups()
        for a in range(len(gs)):
            for b in range(a + 1, len(gs)):
                A, B = ub(gs[a]), ub(gs[b])
                vgap = max(B[1] - A[3], A[1] - B[3])
                hgap = max(B[0] - A[2], A[0] - B[2])
                col = xoverlap(A, B) >= 0.7 and vgap <= 0.25 and min(A[3] - A[1], B[3] - B[1]) <= 0.9
                ua = [items[k] for k in gs[a]] + [items[k] for k in gs[b]]
                tonly = all(not (k.pic or k.line or k.chart or k.filled) for k in ua)
                yov = min(A[3], B[3]) - max(A[1], B[1])
                lin = tonly and 0 <= hgap <= 0.2 and yov / max(min(A[3] - A[1], B[3] - B[1]), 0.01) >= 0.6
                if col or lin:
                    dsu.u(gs[a][0], gs[b][0])
                    changed = True
                    break
            if changed:
                break
    gs = groups()
    big = [g for g in gs if area(ub(g)) >= 1.5]
    small = [g for g in gs if area(ub(g)) < 1.5]
    if big:
        for g in small:
            gb = ub(g)
            best = min(big, key=lambda t: gap(gb, ub(t)))
            if gap(gb, ub(best)) <= 0.8:
                dsu.u(g[0], best[0])
    return [[items[k] for k in g] for g in groups()]


def bands(units):
    us = sorted(units, key=lambda u: union_bbox(u)[1])
    out = []
    for u in us:
        b = union_bbox(u)
        for f in out:
            ov = min(f[0][3], b[3]) - max(f[0][1], b[1])
            if ov / max(min(f[0][3] - f[0][1], b[3] - b[1]), 0.01) >= 0.5:
                f[1].append(u)
                f[0] = (min(f[0][0], b[0]), min(f[0][1], b[1]), max(f[0][2], b[2]), max(f[0][3], b[3]))
                break
        else:
            out.append([b, [u]])
    out.sort(key=lambda f: f[0][1])
    return [sorted(f[1], key=lambda t: (round(union_bbox(t)[0], 1), union_bbox(t)[1])) for f in out]


def sugerir_cliques(units):
    bs = bands(units)
    flat = [u for b in bs for u in b]
    if len(flat) <= MAX_CLIQUES:
        return [[u] for u in flat]
    steps = [b for b in bs]
    while len(steps) > MAX_CLIQUES:
        k = min(range(len(steps) - 1), key=lambda i: len(steps[i]) + len(steps[i + 1]))
        steps[k] = steps[k] + steps[k + 1]
        del steps[k + 1]
    return steps


def tem_animacao(sld):
    return sld.find("p:timing", NS) is not None


def modo_auto(caminho, prs):
    """Metta = tamanho 13,33 x 7,5 e o molde visual presente: imagem pequena no
    cabecalho (logo) e texto no rodape na maioria dos slides. O nome do arquivo
    com 'metta' so desempata."""
    if abs(W - 13.333) > 0.05 or abs(H - 7.5) > 0.05:
        return "externo"
    nome = "metta" in os.path.basename(caminho).lower()
    com_molde = 0
    for slide in prs.slides:
        items = read_items(slide)
        logo = any(i.pic and i.b[1] < 0.8 and i.b[3] <= 0.85 for i in items)
        rodape = any(i.text and i.b[1] >= 6.7 for i in items)
        com_molde += 1 if (logo and rodape) else 0
    fracao = com_molde / max(len(prs.slides), 1)
    return "metta" if fracao >= 0.6 or (nome and fracao >= 0.3) else "externo"


def curto(t, n=90):
    t = " ".join(t.split())
    return t if len(t) <= n else t[:n - 1] + "…"


def rascunho(deck, pasta, modo="auto"):
    prs = Presentation(deck)
    set_dims(prs)
    if modo == "auto":
        modo = modo_auto(deck, prs)
    os.makedirs(pasta, exist_ok=True)
    data = dict(deck=os.path.basename(deck), modo=modo, largura_in=round(W, 2), altura_in=round(H, 2), slides=[])
    md = ["# Rascunho de leitura: %s" % os.path.basename(deck), "",
          "- Modo: **%s** | slide %.2f x %.2f in | %d slides" % (modo, W, H, len(prs.slides)),
          "- Papel fixo sugerido: %s" % ("molde Metta (posicao)" if modo == "metta" else
                                         "so placeholders e fundos; o resto decidir pela imagem"),
          "- Cliques sugeridos sao so ponto de partida (geometria). Decida pelo proposito.", ""]
    for n, slide in enumerate(prs.slides, 1):
        sld = slide._element
        oculto = sld.get("show") == "0"
        items = read_items(slide)
        anda = andaime_ids(items)
        objs, conteudo = [], []
        for it in items:
            papel = classify_fixed_metta(it, anda) if modo == "metta" else classify_fixed_externo(it)
            if not papel:
                conteudo.append(it)
            objs.append(dict(id=it.sid, tipo=tipo_legivel(it), papel_fixo=papel, placeholder=it.ph,
                             x=round(it.b[0], 2), y=round(it.b[1], 2), w=round(it.b[2] - it.b[0], 2),
                             h=round(it.b[3] - it.b[1], 2), fonte=it.fonte,
                             paragrafos=[curto(p, 70) for p in it.paras] if len([p for p in it.paras if p.strip()]) > 1 else [],
                             texto=curto(it.text, 120)))
        units = build_units(conteudo) if conteudo else []
        cliques = [[[i.sid for i in u] for u in passo] for passo in sugerir_cliques(units)] if units else []
        data["slides"].append(dict(n=n, oculto=oculto, animacao_existente=tem_animacao(sld),
                                   objetos=objs, cliques_sugeridos=cliques))
        md.append("## Slide %d%s%s" % (n, " (OCULTO)" if oculto else "",
                                       " — JA TEM ANIMACAO DO AUTOR" if tem_animacao(sld) else ""))
        for o in objs:
            linha = "- `%s` %s @(%.1f,%.1f %.1fx%.1f)" % (o["id"], o["tipo"], o["x"], o["y"], o["w"], o["h"])
            if o["papel_fixo"]:
                linha += " **fixo:%s**" % o["papel_fixo"]
            if o["fonte"]:
                linha += " %gpt" % o["fonte"]
            if o["texto"]:
                linha += " — %s" % o["texto"]
            md.append(linha)
            for k, p in enumerate(o["paragrafos"]):
                if p.strip():
                    md.append("    - p%d: %s" % (k, p))
        for k, c in enumerate(cliques, 1):
            md.append("- sugestao geometria, clique %d: %s" % (k, " | ".join("+".join(map(str, u)) for u in c)))
        md.append("")
    json.dump(data, open(os.path.join(pasta, "rascunho.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(pasta, "rascunho.md"), "w", encoding="utf-8").write("\n".join(md))
    print("Rascunho gravado em %s (modo %s, %d slides)" % (pasta, modo, len(prs.slides)))


# ================================================================ XML de animacao
def tgt_xml(spid, par):
    if par is None:
        return '<p:tgtEl><p:spTgt spid="%d"/></p:tgtEl>' % spid
    return '<p:tgtEl><p:spTgt spid="%d"><p:txEl><p:pRg st="%d" end="%d"/></p:txEl></p:spTgt></p:tgtEl>' % (spid, par, par)


def effect(ids, spid, par, node, delay):
    a, b, c, d = (next(ids) for _ in range(4))
    t = tgt_xml(spid, par)
    return (
        '<p:par><p:cTn id="%d" presetID="42" presetClass="entr" presetSubtype="0" '
        'decel="100000" fill="hold" grpId="0" nodeType="%s"><p:stCondLst><p:cond delay="%d"/></p:stCondLst><p:childTnLst>'
        '<p:set><p:cBhvr><p:cTn id="%d" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>%s'
        '<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
        '<p:to><p:strVal val="visible"/></p:to></p:set>'
        '<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="%d" dur="%d" fill="hold"/>%s'
        '<p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
        '<p:tav tm="0"><p:val><p:strVal val="#ppt_y+%s"/></p:val></p:tav>'
        '<p:tav tm="100000"><p:val><p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst></p:anim>'
        '<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="%d" dur="%d"/>%s</p:cBhvr></p:animEffect>'
        '</p:childTnLst></p:cTn></p:par>'
    ) % (a, node, delay, b, t, c, DUR_ENTRADA, t, SUBIDA, d, DUR_ENTRADA, t)


def timing_xml(cliques, info):
    """cliques: [ [grupo, grupo...], ...]; grupo: [(spid, par|None), ...]"""
    ids = itertools.count(3)
    blocos, bld = [], {}
    for grupos in cliques:
        outer, inner = next(ids), next(ids)
        effs, first = [], True
        for k, grupo in enumerate(grupos):
            for spid, par in grupo:
                node = "clickEffect" if first else "withEffect"
                first = False
                effs.append(effect(ids, spid, par, node, k * STAGGER))
                it = info[spid]
                if it.chart:
                    bld[spid] = '<p:bldGraphic spid="%d" grpId="0"><p:bldAsOne/></p:bldGraphic>' % spid
                elif it.tag == "sp" and it.text:
                    bld[spid] = ('<p:bldP spid="%d" grpId="0" build="p"/>' % spid) if par is not None \
                        else ('<p:bldP spid="%d" grpId="0" animBg="1"/>' % spid)
        blocos.append(
            '<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
            '<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>%s'
            '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>' % (outer, inner, "".join(effs)))
    return (
        '<p:timing xmlns:p="%s"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
        '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>%s</p:childTnLst></p:cTn>'
        '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
        '</p:childTnLst></p:cTn></p:par></p:tnLst>%s</p:timing>'
    ) % (NS["p"], "".join(blocos), ("<p:bldLst>%s</p:bldLst>" % "".join(bld.values())) if bld else "")


def transition_xml(modo):
    p14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
    p159 = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
    if modo == "morph":
        return (
            '<mc:AlternateContent xmlns:mc="%s" xmlns:p="%s"><mc:Choice xmlns:p159="%s" xmlns:p14="%s" Requires="p159">'
            '<p:transition spd="slow" p14:dur="%d"><p159:morph option="byObject"/></p:transition></mc:Choice>'
            '<mc:Fallback><p:transition spd="med"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'
        ) % (NS["mc"], NS["p"], p159, p14, DUR_TRANSICAO)
    return (
        '<mc:AlternateContent xmlns:mc="%s" xmlns:p="%s"><mc:Choice xmlns:p14="%s" Requires="p14">'
        '<p:transition spd="med" p14:dur="%d"><p:fade/></p:transition></mc:Choice>'
        '<mc:Fallback><p:transition spd="med"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'
    ) % (NS["mc"], NS["p"], p14, DUR_TRANSICAO)


def nome_morph(it, role):
    """Nomes '!!' iguais em todos os slides para o Morph segurar o fixo parado (molde Metta)."""
    x0 = it.b[0]
    if role == "cabecalho":
        if it.pic:
            return "!!Logo"
        if it.line:
            return "!!LinhaTopo"
        if it.text:
            return "!!ClienteTopo" if x0 >= 7.5 else ("!!Eyebrow" if x0 >= 1.8 else None)
    if role == "rodape":
        if it.line:
            return "!!LinhaRodape"
        if it.text:
            return "!!RodapeData" if x0 < 3 else "!!RodapeCliente" if x0 < 9 else "!!RodapeSecao" if x0 < 12.3 else "!!RodapeSeta"
    if role == "titulo":
        return "!!Titulo"
    return None


ALVO = re.compile(r"^\s*(\d+)\s*(?::\s*p(\d+)(?:\s*-\s*(\d+))?)?\s*$")


def parse_alvo(s, paras_por_id):
    m = ALVO.match(str(s))
    if not m:
        raise ValueError("alvo invalido: %r (use 'id' ou 'id:pK' ou 'id:pK-M')" % s)
    spid = int(m.group(1))
    if m.group(2) is None:
        return [(spid, None)]
    a = int(m.group(2))
    b = int(m.group(3)) if m.group(3) else a
    n = paras_por_id.get(spid, 0)
    return [(spid, k) for k in range(a, b + 1) if k < n]


def remover_animacao(sld):
    n = 0
    for el in list(sld):
        ln = etree.QName(el).localname
        if ln in ("timing", "transition") or (ln == "AlternateContent" and el.find(".//p:transition", NS) is not None):
            sld.remove(el)
            n += 1
    return n


def tipo_norm(t):
    """'dinâmica' / 'Tabela de condução' / 'tabela-conducao' -> 'dinamica' / 'tabela-conducao'."""
    import unicodedata
    t = unicodedata.normalize("NFD", str(t or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[\s_]+", "-", t.strip().lower())


def aplicar(deck, plano_path, saida):
    plano = json.load(open(plano_path, encoding="utf-8"))
    prs = Presentation(deck)
    set_dims(prs)
    modo = plano.get("modo", "externo")
    trans = plano.get("transicao", "morph" if modo == "metta" else "fade")
    manter = set(int(x) for x in plano.get("manter_animacao", []))
    slides_plano = {int(k): v for k, v in plano.get("slides", {}).items()}
    rel, avisos = [], []
    for n, slide in enumerate(prs.slides, 1):
        sld = slide._element
        sp = slides_plano.get(n, {})
        if n in manter:
            rel.append(dict(n=n, tipo=sp.get("tipo", "-"), proposito=sp.get("proposito", ""),
                            notas=["mantida a animacao original do autor"], cliques=0))
            continue
        removidos = remover_animacao(sld)
        items = read_items(slide)
        info = {it.sid: it for it in items}
        paras = {it.sid: len(it.paras) for it in items}
        if modo == "metta":  # nomes do Morph nos fixos que nao animam
            alvos_ids = {int(ALVO.match(str(a)).group(1)) for c in sp.get("cliques", []) for g in c["entra"] for a in g
                         if ALVO.match(str(a))}
            anda, usados = andaime_ids(items), set()
            for it in items:
                if it.sid in alvos_ids:
                    continue
                nm = nome_morph(it, classify_fixed_metta(it, anda))
                if nm and nm not in usados:
                    it.sh.name = nm
                    usados.add(nm)
        cliques, vistos = [], set()
        for k, c in enumerate(sp.get("cliques", []), 1):
            grupos = []
            for g in c["entra"]:
                grupo = []
                for a in g:
                    for spid, par in parse_alvo(a, paras):
                        if spid not in info:
                            avisos.append("slide %d clique %d: objeto %s nao existe" % (n, k, spid))
                            continue
                        if (spid, par) in vistos or (spid, None) in vistos or (par is None and any(v[0] == spid for v in vistos)):
                            avisos.append("slide %d: objeto %s animado mais de uma vez" % (n, spid))
                        vistos.add((spid, par))
                        grupo.append((spid, par))
                if grupo:
                    grupos.append(grupo)
            if grupos:
                cliques.append(grupos)
        if len(cliques) > MAX_CLIQUES and not any(k in tipo_norm(sp.get("tipo")) for k in ("dinamica", "conducao")):
            avisos.append("slide %d: %d cliques (acima de %d) - conferir se foi pedido" % (n, len(cliques), MAX_CLIQUES))
        anchor = sld.find("p:clrMapOvr", NS)
        pos = (list(sld).index(anchor) + 1) if anchor is not None else len(sld)
        if trans != "nenhuma":
            sld.insert(pos, etree.fromstring(transition_xml(trans)))
            pos += 1
        if cliques:
            sld.insert(pos, etree.fromstring(timing_xml(cliques, info)))
        rel.append(dict(n=n, tipo=sp.get("tipo", "so transicao"), proposito=sp.get("proposito", ""),
                        notas=["%d elemento(s) de animacao antiga substituido(s)" % removidos] if removidos else [],
                        cliques=len(cliques), detalhe=[c.get("nota", "") for c in sp.get("cliques", [])]))
    prs.save(saida)
    L = ["# Relatorio de animacao", "", "- Entrada: `%s`" % os.path.basename(deck),
         "- Saida: `%s`" % os.path.basename(saida), "- Plano: `%s`" % os.path.basename(plano_path),
         "- Modo: %s | transicao: %s (%d ms) | entrada: fade + subida curta %d ms" % (modo, trans, DUR_TRANSICAO, DUR_ENTRADA), ""]
    if avisos:
        L += ["## Avisos", ""] + ["- " + a for a in avisos] + [""]
    for r in rel:
        L.append("## Slide %d - %s (%d clique%s)" % (r["n"], r["tipo"], r["cliques"], "" if r["cliques"] == 1 else "s"))
        if r["proposito"]:
            L.append("- Proposito: " + r["proposito"])
        for k, d in enumerate(r.get("detalhe", []), 1):
            L.append("- Clique %d: %s" % (k, d))
        for x in r["notas"]:
            L.append("- " + x)
        L.append("")
    md = "\n".join(L)
    open(os.path.splitext(saida)[0] + "-relatorio.md", "w", encoding="utf-8").write(md)
    print("Gravado: %s" % saida)
    print("Avisos: %d" % len(avisos))
    for a in avisos:
        print("  - " + a)


def conferir(saida, plano_path):
    import win32com.client
    plano = json.load(open(plano_path, encoding="utf-8"))
    esperado = {int(k): len(v.get("cliques", [])) for k, v in plano.get("slides", {}).items()}
    manter = set(int(x) for x in plano.get("manter_animacao", []))
    # efeitos esperados por slide (um por objeto ou por paragrafo)
    prs = Presentation(saida)
    efeitos_esp = {}
    for n, slide in enumerate(prs.slides, 1):
        sp = plano.get("slides", {}).get(str(n), {})
        paras = {it.sid: len(it.paras) for it in read_items(slide)}
        efeitos_esp[n] = sum(len(parse_alvo(a, paras)) for c in sp.get("cliques", [])
                             for g in c["entra"] for a in g)
    app = win32com.client.DispatchEx("PowerPoint.Application")
    pres = app.Presentations.Open(os.path.abspath(saida), ReadOnly=True, Untitled=False, WithWindow=False)
    erros = 0
    try:
        for i in range(1, pres.Slides.Count + 1):
            s = pres.Slides(i)
            seq = s.TimeLine.MainSequence
            cl = sum(1 for j in range(1, seq.Count + 1) if seq.Item(j).Timing.TriggerType == 1)
            if i in manter:
                continue
            esp = esperado.get(i, 0)
            if cl != esp:
                erros += 1
                print("slide %d: %d cliques no arquivo, %d no plano" % (i, cl, esp))
            if seq.Count != efeitos_esp.get(i, 0):
                erros += 1
                print("slide %d: %d efeitos no arquivo, %d no plano" % (i, seq.Count, efeitos_esp.get(i, 0)))
        print("Conferencia: %d slides, %d divergencia(s). Arquivo abriu sem reparo." % (pres.Slides.Count, erros))
    finally:
        pres.Close()
        try:
            if app.Presentations.Count == 0:
                app.Quit()
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rascunho")
    r.add_argument("deck")
    r.add_argument("-o", "--pasta")
    r.add_argument("--modo", default="auto", choices=["auto", "metta", "externo"])
    a = sub.add_parser("aplicar")
    a.add_argument("deck")
    a.add_argument("plano")
    a.add_argument("-o", "--saida")
    c = sub.add_parser("conferir")
    c.add_argument("saida")
    c.add_argument("plano")
    x = ap.parse_args()
    if x.cmd == "rascunho":
        rascunho(x.deck, x.pasta or os.path.splitext(x.deck)[0] + "-leitura", x.modo)
    elif x.cmd == "aplicar":
        saida = x.saida or os.path.splitext(x.deck)[0] + "-animado.pptx"
        if os.path.abspath(saida) == os.path.abspath(x.deck):
            sys.exit("A saida nao pode sobrescrever o original.")
        aplicar(x.deck, x.plano, saida)
    else:
        conferir(x.saida, x.plano)


if __name__ == "__main__":
    main()
