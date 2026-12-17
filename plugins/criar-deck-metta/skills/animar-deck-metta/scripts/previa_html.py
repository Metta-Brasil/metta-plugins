#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera a PREVIA em HTML do plano de animacao: cada slide como imagem, com os
quadros riscados e numerados na ordem em que entram por clique. E o que o usuario
ve ANTES de a skill mexer no .pptx. Nao altera o deck.

Uso:
  python previa_html.py rascunho.json plano.json pasta_imagens saida.html [--titulo "Nome do deck"]

- rascunho.json: gerado por `animar_deck.py rascunho`.
- plano.json: o plano proposto (mesmo formato do plano aprovado). Campo opcional por
  slide: "duvida": "texto" marca o slide com a duvida (aparece primeiro no filtro).
- pasta_imagens: slide-01.png, slide-02.png ... (de exportar_slides.py).
O HTML sai com tudo embutido (imagens em JPEG). Nao usa internet.
"""
import argparse, base64, io, json, os, re, sys

ALVO = re.compile(r"^(\d+)(?::p(\d+)(?:-(\d+))?)?$")


def jpeg_b64(caminho):
    from PIL import Image
    im = Image.open(caminho).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def caixa_de(obj, a, W, H):
    """Retangulo (em %) de um alvo: objeto inteiro ou fatia de paragrafos."""
    x, y, w, h = obj["x"], obj["y"], obj["w"], obj["h"]
    m = ALVO.match(str(a))
    if m and m.group(2) is not None:
        n = max(len(obj.get("paragrafos") or []), 1)
        k0 = int(m.group(2)); k1 = int(m.group(3)) if m.group(3) else k0
        if n > 1:
            y2 = y + h * k0 / n
            h = h * (min(k1, n - 1) - k0 + 1) / n
            y = y2
    return [round(100 * x / W, 2), round(100 * y / H, 2), round(100 * w / W, 2), round(100 * h / H, 2)]


def montar(rasc, plano, pasta_img, titulo):
    W, H = rasc["largura_in"], rasc["altura_in"]
    modo = plano.get("modo", rasc.get("modo", ""))
    trans = plano.get("transicao", "morph" if modo == "metta" else "fade")
    slides_plano = {int(k): v for k, v in plano.get("slides", {}).items()}
    slides = []
    for s in rasc["slides"]:
        n = s["n"]
        objs = {str(o["id"]): o for o in s["objetos"]}
        sp = slides_plano.get(n, {})
        quadros, usados = [], set()
        for ci, c in enumerate(sp.get("cliques", []), 1):
            for gi, g in enumerate(c.get("entra", []), 1):
                caixas = []  # um retangulo por GRUPO (card inteiro), nao por objeto
                for a in g:
                    m = ALVO.match(str(a))
                    if not m or m.group(1) not in objs:
                        continue
                    usados.add(m.group(1))
                    caixas.append(caixa_de(objs[m.group(1)], a, W, H))
                if not caixas:
                    continue
                x0 = min(b[0] for b in caixas); y0 = min(b[1] for b in caixas)
                x1 = max(b[0] + b[2] for b in caixas); y1 = max(b[1] + b[3] for b in caixas)
                rot = str(ci) if gi == 1 else "%d.%d" % (ci, gi)  # 1.2 = segundo grupo do clique 1 (150 ms depois)
                quadros.append(dict(clique=ci, rot=rot, box=[round(x0, 2), round(y0, 2), round(x1 - x0, 2), round(y1 - y0, 2)]))
        fixos = [caixa_de(o, o["id"], W, H) for o in s["objetos"]
                 if o.get("papel_fixo") and str(o["id"]) not in usados]
        img = None
        for nome in ("slide-%02d.png" % n, "slide-%d.png" % n, "slide-%02d.jpg" % n):
            p = os.path.join(pasta_img, nome)
            if os.path.exists(p):
                img = jpeg_b64(p)
                break
        slides.append(dict(
            n=n, img=img, tipo=sp.get("tipo", ""), proposito=sp.get("proposito", ""),
            duvida=sp.get("duvida", ""), oculto=s.get("oculto", False),
            ja_animado=s.get("animacao_existente", False),
            cliques=[dict(n=i, nota=c.get("nota", "")) for i, c in enumerate(sp.get("cliques", []), 1)],
            quadros=quadros, fixos=fixos))
    dados = dict(titulo=titulo, modo=modo, transicao=trans, slides=slides,
                 manter=plano.get("manter_animacao", []))
    return MODELO.replace("{{DADOS}}", json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")) \
                 .replace("{{TITULO}}", titulo.replace("<", "&lt;"))


MODELO = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prévia da animação · {{TITULO}}</title>
<style>
:root{--noite:#0C161B;--amarelo:#FFBE18;--gelo:#EEF3F5;--azul:#2B6E8F;--borda:#D5DEE2;--cinza:#5C6F78}
*{box-sizing:border-box}html,body{margin:0;height:100%}
body{font-family:Segoe UI,Arial,sans-serif;background:var(--gelo);color:var(--noite);display:flex;flex-direction:column}
header{background:var(--noite);color:#fff;padding:12px 20px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
header h1{font-size:16px;margin:0;font-weight:700}
header .info{font-size:12.5px;color:#b9c6cc}
header .esp{flex:1}
header button{font:inherit;font-size:12.5px;background:transparent;color:#fff;border:1.5px solid #4a5b63;border-radius:999px;padding:6px 14px;cursor:pointer}
header button.on{background:var(--amarelo);color:var(--noite);border-color:var(--amarelo);font-weight:700}
main{flex:1;min-height:0;display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:16px;padding:16px 20px}
.palco-w{display:flex;flex-direction:column;min-height:0;gap:10px}
.palco{position:relative;width:100%;background:#fff;border-radius:10px;box-shadow:0 2px 12px rgba(12,22,27,.18);overflow:hidden}
.palco img{display:block;width:100%;height:auto}
.palco .sem{padding:80px 20px;text-align:center;color:var(--cinza)}
.cam{position:absolute;inset:0}
.qd{position:absolute;border:3px solid var(--amarelo);border-radius:6px;background:rgba(255,190,24,.10)}
.qd .t{position:absolute;top:-27px;left:-3px;background:var(--amarelo);color:var(--noite);font-weight:800;font-size:15px;min-width:26px;height:26px;line-height:26px;text-align:center;border-radius:6px 6px 0 0;padding:0 6px}
.qd.in .t{top:-3px;border-radius:6px 0 8px 0}
.fx{position:absolute;border:2px dashed #7d8f97;border-radius:4px}
.tira{display:flex;gap:8px;overflow-x:auto;padding:4px 2px 8px}
.mini{flex:0 0 auto;width:132px;border:2px solid transparent;border-radius:8px;background:#fff;padding:0;cursor:pointer;text-align:left;overflow:hidden;box-shadow:0 1px 4px rgba(12,22,27,.15)}
.mini img{display:block;width:100%;height:auto}
.mini span{display:block;font-size:11px;padding:3px 6px;color:var(--cinza)}
.mini.on{border-color:var(--amarelo)}
.mini.duv span::before{content:"\26A0  ";color:#c27b00}
aside{background:#fff;border-radius:10px;box-shadow:0 2px 12px rgba(12,22,27,.12);padding:16px 18px;overflow:auto;min-height:0}
aside h2{margin:0 0 2px;font-size:18px}
aside .tp{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--cinza);font-weight:700}
aside p{font-size:14px;line-height:1.45;margin:8px 0}
.duv-b{background:#FFF1CC;border-left:5px solid var(--amarelo);border-radius:8px;padding:10px 12px;font-size:13.5px;line-height:1.45;margin:10px 0}
.duv-b b{display:block;font-size:11px;letter-spacing:.1em;text-transform:uppercase;margin-bottom:2px}
ol.cl{padding:0;margin:10px 0;list-style:none;display:grid;gap:8px}
ol.cl li{display:flex;gap:10px;font-size:13.5px;line-height:1.4;align-items:flex-start}
ol.cl .n{flex:0 0 26px;height:26px;border-radius:6px;background:var(--amarelo);font-weight:800;text-align:center;line-height:26px}
.nota{font-size:12.5px;color:var(--cinza);margin-top:12px;border-top:1px solid var(--borda);padding-top:10px}
.leg{font-size:12px;color:var(--cinza);display:flex;gap:14px;align-items:center;flex-wrap:wrap}
.leg i{display:inline-block;width:18px;height:12px;border-radius:3px;vertical-align:-2px;margin-right:4px}
.leg .a{border:2px solid var(--amarelo);background:rgba(255,190,24,.15)}.leg .f{border:2px dashed #7d8f97}
@media (max-width:900px){main{grid-template-columns:1fr}}
@media print{header button{display:none}}
</style></head><body>
<header>
  <h1>Prévia da animação · {{TITULO}}</h1>
  <span class="info" id="info"></span><span class="esp"></span>
  <button type="button" id="fd">Só os slides com ⚠</button>
</header>
<main>
  <div class="palco-w">
    <div class="palco" id="palco"></div>
    <div class="leg"><span><i class="a"></i>quadro que entra, com o número do clique (1.2 = segundo quadro do clique 1, logo depois do primeiro)</span><span><i class="f"></i>fica parado</span><span>Setas do teclado trocam de slide</span></div>
    <div class="tira" id="tira"></div>
  </div>
  <aside id="lado"></aside>
</main>
<script id="dados" type="application/json">{{DADOS}}</script>
<script>
(function(){
  var D = JSON.parse(document.getElementById('dados').textContent), S = D.slides, atual = 0, soDuv = false;
  var el = function(t, c, x){ var e = document.createElement(t); if(c) e.className = c; if(x != null) e.textContent = x; return e; };
  var nAnim = S.filter(function(s){ return s.cliques.length; }).length, nDuv = S.filter(function(s){ return s.duvida; }).length;
  document.getElementById('info').textContent = S.length + ' slides · ' + nAnim + ' com entrada por clique · ' + nDuv + ' com ⚠ · modo ' + D.modo + ' · transição ' + D.transicao;
  var palco = document.getElementById('palco'), tira = document.getElementById('tira'), lado = document.getElementById('lado');
  function caixa(b, cls, txt){ var d = el('div', cls); d.style.left = b[0] + '%'; d.style.top = b[1] + '%'; d.style.width = b[2] + '%'; d.style.height = b[3] + '%'; if(txt != null){ d.appendChild(el('span', 't', txt)); if(b[1] < 5) d.classList.add('in'); } return d; }
  function visiveis(){ return S.map(function(s, i){ return i; }).filter(function(i){ return !soDuv || S[i].duvida; }); }
  function mostra(i){
    atual = i; var s = S[i];
    palco.innerHTML = '';
    if(s.img){ var im = el('img'); im.src = s.img; im.alt = 'Slide ' + s.n; palco.appendChild(im); } else palco.appendChild(el('div', 'sem', 'Sem imagem deste slide'));
    var cam = el('div', 'cam');
    s.fixos.forEach(function(b){ cam.appendChild(caixa(b, 'fx', null)); });
    s.quadros.forEach(function(q){ cam.appendChild(caixa(q.box, 'qd', q.rot)); });
    palco.appendChild(cam);
    lado.innerHTML = '';
    lado.appendChild(el('div', 'tp', 'Slide ' + s.n + ' de ' + S.length + (s.tipo ? ' · ' + s.tipo : '')));
    lado.appendChild(el('h2', null, s.cliques.length ? s.cliques.length + (s.cliques.length > 1 ? ' cliques' : ' clique') : 'Só a transição'));
    if(s.proposito) lado.appendChild(el('p', null, s.proposito));
    if(s.duvida){ var d = el('div', 'duv-b'); d.appendChild(el('b', null, '⚠ Preciso da sua confirmação')); d.appendChild(document.createTextNode(s.duvida)); lado.appendChild(d); }
    if(s.cliques.length){ var ol = el('ol', 'cl'); s.cliques.forEach(function(c){ var li = el('li'); li.appendChild(el('span', 'n', String(c.n))); li.appendChild(el('span', null, c.nota || 'entra')); ol.appendChild(li); }); lado.appendChild(ol); }
    if(s.ja_animado) lado.appendChild(el('p', 'nota', 'Este slide já tem animação do autor.' + (D.manter.indexOf(s.n) >= 0 ? ' Fica como está.' : '')));
    if(s.oculto) lado.appendChild(el('p', 'nota', 'Slide oculto: recebe a transição; a animação interna só se você pedir.'));
    lado.appendChild(el('p', 'nota', 'Para mudar, diga o número do slide e como quer. Exemplo: "7 não é assim, é tudo de uma vez".'));
    Array.prototype.forEach.call(tira.children, function(t){ t.classList.toggle('on', +t.dataset.i === i); });
  }
  function tiraDesenha(){
    tira.innerHTML = '';
    visiveis().forEach(function(i){
      var s = S[i], b = el('button', 'mini' + (s.duvida ? ' duv' : '')); b.type = 'button'; b.dataset.i = i;
      if(s.img){ var im = el('img'); im.src = s.img; im.alt = ''; b.appendChild(im); }
      b.appendChild(el('span', null, s.n + (s.cliques.length ? ' · ' + s.cliques.length + ' cl.' : ' · transição')));
      b.addEventListener('click', function(){ mostra(i); }); tira.appendChild(b);
    });
  }
  document.getElementById('fd').addEventListener('click', function(){
    soDuv = !soDuv; this.classList.toggle('on', soDuv); tiraDesenha();
    var v = visiveis(); if(v.length && v.indexOf(atual) < 0) mostra(v[0]); else mostra(atual);
  });
  document.addEventListener('keydown', function(e){
    var v = visiveis(), k = v.indexOf(atual);
    if(e.key === 'ArrowRight' && k < v.length - 1) mostra(v[k + 1]);
    if(e.key === 'ArrowLeft' && k > 0) mostra(v[k - 1]);
  });
  tiraDesenha(); var ini = S.findIndex(function(s){ return s.duvida; }); mostra(ini < 0 ? 0 : ini);
})();
</script></body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rascunho")
    ap.add_argument("plano")
    ap.add_argument("imagens")
    ap.add_argument("saida")
    ap.add_argument("--titulo", default="")
    x = ap.parse_args()
    rasc = json.load(open(x.rascunho, encoding="utf-8"))
    plano = json.load(open(x.plano, encoding="utf-8"))
    html = montar(rasc, plano, x.imagens, x.titulo or os.path.splitext(rasc.get("deck", "deck"))[0])
    open(x.saida, "w", encoding="utf-8").write(html)
    print("Previa gravada em %s (%d KB)" % (x.saida, os.path.getsize(x.saida) // 1024))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
