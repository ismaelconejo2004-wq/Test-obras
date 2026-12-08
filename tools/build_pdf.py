"""PDF catalogue: each work with its 3 photos (Catalan). Usage: build_pdf.py <imgdir> <out.pdf>"""
import json, os, re, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image
imgdir, out = sys.argv[1], sys.argv[2]
pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")).read()
W = json.loads(re.search(r"window\.WORKS = (\[.*?\]);</script>", html, re.S).group(1))
W = sorted(W, key=lambda w: 0)  # keep the order of the list
PW, PH = A4; M = 14 * mm
c = canvas.Canvas(out, pagesize=A4)
c.setTitle("Test d'identificació d'obres: fotos de referència"); c.setAuthor("")
def header(title, sub=None):
    c.setFillColorRGB(0.56, 0.11, 0.08); c.rect(0, PH - 22 * mm, PW, 22 * mm, fill=1, stroke=0)
    c.setFillColorRGB(1, 0.96, 0.93); c.setFont("DVB", 14); c.drawString(M, PH - 10 * mm, title)
    if sub: c.setFont("DV", 9); c.drawString(M, PH - 17 * mm, sub)
# cover / index
header("Test d'identificació d'obres", "Fotografies de referència · 63 obres · 3 fotos per obra")
y = PH - 34 * mm; c.setFillColorRGB(0.1, 0.1, 0.1)
cur = None
for w in W:
    if w["period"] != cur:
        if y < 30 * mm: c.showPage(); header("Test d'identificació d'obres"); y = PH - 34 * mm
        cur = w["period"]; y -= 4 * mm; c.setFont("DVB", 10); c.setFillColorRGB(0.56, 0.11, 0.08); c.drawString(M, y, cur); y -= 5 * mm
    if y < 15 * mm: c.showPage(); header("Test d'identificació d'obres"); y = PH - 34 * mm
    c.setFont("DV", 9); c.setFillColorRGB(0.1, 0.1, 0.1); c.drawString(M + 4 * mm, y, w["name"]); y -= 4.6 * mm
# per-work pages: one work per page with its three photos
for w in W:
    c.showPage()
    header(w["name"], w["period"])
    cols = 3; gap = 4 * mm; cw = (PW - 2 * M - (cols - 1) * gap) / cols; ch = cw * 1.25
    top = PH - 34 * mm
    for n, im in enumerate(w["images"][:3]):
        x = M + n * (cw + gap); y0 = top - ch
        p = os.path.join(imgdir, f"{w['id']}-{n + 1}.jpg")
        c.setStrokeColorRGB(0.85, 0.82, 0.78); c.rect(x, y0, cw, ch, fill=0, stroke=1)
        if os.path.exists(p):
            iw, ih = Image.open(p).size; s = min(cw / iw, ch / ih); dw, dh = iw * s, ih * s
            c.drawImage(ImageReader(p), x + (cw - dw) / 2, y0 + (ch - dh) / 2, dw, dh)
        else:
            c.setFont("DV", 9); c.setFillColorRGB(0.5, 0.5, 0.5); c.drawCentredString(x + cw / 2, y0 + ch / 2, "Foto no disponible")
        c.setFont("DV", 7); c.setFillColorRGB(0.35, 0.35, 0.35)
        c.drawString(x, y0 - 4 * mm, f"Foto {n + 1}")
        cred = (im.get("credit") or "")[:60]; lic = (im.get("license") or "")
        c.drawString(x, y0 - 7.5 * mm, cred)
        c.drawString(x, y0 - 10.5 * mm, lic)
    yb = top - ch - 22 * mm
    c.setFillColorRGB(0.1, 0.1, 0.1); c.setFont("DVB", 16); c.drawString(M, yb, w["name"])
    c.setFont("DV", 11); c.setFillColorRGB(0.56, 0.11, 0.08); c.drawString(M, yb - 7 * mm, w["period"])
    c.setFont("DV", 8); c.setFillColorRGB(0.35, 0.35, 0.35)
    c.drawString(M, M, "Fotos: Wikimedia Commons (autoria i llicència indicades sota cada imatge).")
c.save(); print("pages", c.getPageNumber(), out)
