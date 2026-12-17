#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exporta cada slide de um .pptx como PNG, para o Claude LER o slide.

Ordem de tentativa:
  1. PowerPoint via COM (Windows com Office) - fiel ao que o publico vai ver.
  2. LibreOffice (soffice) -> PDF -> PNG com PyMuPDF - Linux/VPS (Hermes).
Se nenhum existir, avisa e sai com codigo 2: a leitura segue so pela estrutura.

Uso:
  python exportar_slides.py deck.pptx pasta_saida [--largura 1280] [--slides 1,5,9]
Gera pasta_saida/slide-01.png, slide-02.png ...
"""
import argparse, os, shutil, subprocess, sys, tempfile


def via_powerpoint(deck, saida, largura, slides):
    import win32com.client  # pywin32
    app = win32com.client.DispatchEx("PowerPoint.Application")
    pres = None
    try:
        pres = app.Presentations.Open(os.path.abspath(deck), ReadOnly=True,
                                      Untitled=False, WithWindow=False)
        w = pres.PageSetup.SlideWidth
        h = pres.PageSetup.SlideHeight
        altura = int(round(largura * h / w))
        feitos = []
        for i in range(1, pres.Slides.Count + 1):
            if slides and i not in slides:
                continue
            alvo = os.path.join(os.path.abspath(saida), "slide-%02d.png" % i)
            pres.Slides(i).Export(alvo, "PNG", largura, altura)
            feitos.append(alvo)
        return feitos
    finally:
        if pres is not None:
            pres.Close()
        try:
            if app.Presentations.Count == 0:
                app.Quit()
        except Exception:
            pass


def via_libreoffice(deck, saida, largura, slides):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise RuntimeError("LibreOffice nao encontrado")
    import fitz  # PyMuPDF
    tmp = tempfile.mkdtemp()
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp,
                    os.path.abspath(deck)], check=True, timeout=600,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pdf = os.path.join(tmp, os.path.splitext(os.path.basename(deck))[0] + ".pdf")
    doc = fitz.open(pdf)
    feitos = []
    for i, page in enumerate(doc, 1):
        if slides and i not in slides:
            continue
        zoom = largura / page.rect.width
        alvo = os.path.join(saida, "slide-%02d.png" % i)
        page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(alvo)
        feitos.append(alvo)
    shutil.rmtree(tmp, ignore_errors=True)
    return feitos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("saida")
    ap.add_argument("--largura", type=int, default=1280)
    ap.add_argument("--slides", default="", help="so estes slides, ex: 1,5,9")
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    slides = {int(x) for x in a.slides.split(",") if x.strip()}
    erros = []
    for nome, fn in (("PowerPoint", via_powerpoint), ("LibreOffice", via_libreoffice)):
        try:
            feitos = fn(a.deck, a.saida, a.largura, slides)
            print("Exportados %d slides via %s em %s" % (len(feitos), nome, a.saida))
            if nome == "LibreOffice":
                print("AVISO: render do LibreOffice pode diferir do PowerPoint (fontes, efeitos).")
            return
        except Exception as e:  # tenta o proximo
            erros.append("%s: %s" % (nome, e))
    print("Nao foi possivel exportar imagens. A leitura segue so pela estrutura.")
    for e in erros:
        print("  - " + e)
    sys.exit(2)


if __name__ == "__main__":
    main()
