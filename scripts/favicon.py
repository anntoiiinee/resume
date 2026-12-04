"""Favicon du portfolio : le casque de l'astronaute, visière bleue, sur fond charbon.

Écrit dans public/ : favicon.svg, favicon.ico (16/32/48), apple-touch-icon.png
(180, plein cadre, iOS arrondit lui-même), icon-192.png et icon-512.png.
Lancer : python3 scripts/favicon.py  (nécessite Pillow)
"""
import os

from PIL import Image, ImageDraw

CHARBON = (0x1C, 0x1C, 0x1E, 255)
BLANC_CASSE = (0xF5, 0xF2, 0xEA, 255)
BLEU = (0x2D, 0x5B, 0xFF, 255)

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#1C1C1E"/>
  <rect x="9.6" y="26.5" width="4.6" height="11" rx="1.6" fill="#F5F2EA"/>
  <circle cx="32" cy="32" r="20.5" fill="#F5F2EA"/>
  <ellipse cx="34.6" cy="31" rx="14.2" ry="10.8" fill="#2D5BFF"/>
  <path d="M25.6 27.2 Q27.6 22.6 33 21.6" fill="none" stroke="#F5F2EA" stroke-width="2.6" stroke-linecap="round"/>
</svg>
"""


def dessiner(taille, arrondi=True, echelle=1.0):
    """Dessine à 1024 px puis réduit : les petites tailles restent nettes."""
    base = 1024
    s = base / 64
    img = Image.new("RGBA", (base, base), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if arrondi:
        d.rounded_rectangle([0, 0, base - 1, base - 1], radius=14 * s, fill=CHARBON)
    else:
        d.rectangle([0, 0, base - 1, base - 1], fill=CHARBON)

    def p(x, y):  # coordonnées 64 -> pixels, avec mise à l'échelle autour du centre
        return ((32 + (x - 32) * echelle) * s, (32 + (y - 32) * echelle) * s)

    def r(v):
        return v * echelle * s

    x0, y0 = p(9.6, 26.5)
    x1, y1 = p(14.2, 37.5)
    d.rounded_rectangle([x0, y0, x1, y1], radius=r(1.6), fill=BLANC_CASSE)
    cx, cy = p(32, 32)
    d.ellipse([cx - r(20.5), cy - r(20.5), cx + r(20.5), cy + r(20.5)], fill=BLANC_CASSE)
    vx, vy = p(34.6, 31)
    d.ellipse([vx - r(14.2), vy - r(10.8), vx + r(14.2), vy + r(10.8)], fill=BLEU)
    # Reflet : courbe de Bézier quadratique, bouts arrondis
    (ax, ay), (bx, by), (ex, ey) = p(25.6, 27.2), p(27.6, 22.6), p(33, 21.6)
    pts = []
    for i in range(41):
        t = i / 40
        pts.append(((1 - t) ** 2 * ax + 2 * (1 - t) * t * bx + t ** 2 * ex,
                    (1 - t) ** 2 * ay + 2 * (1 - t) * t * by + t ** 2 * ey))
    w = r(2.6)
    d.line(pts, fill=BLANC_CASSE, width=round(w), joint="curve")
    for (qx, qy) in (pts[0], pts[-1]):
        d.ellipse([qx - w / 2, qy - w / 2, qx + w / 2, qy + w / 2], fill=BLANC_CASSE)
    return img.resize((taille, taille), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pub = os.path.join(racine, "public")
    with open(os.path.join(pub, "favicon.svg"), "w", encoding="utf-8") as fh:
        fh.write(SVG)
    dessiner(256).save(os.path.join(pub, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    dessiner(180, arrondi=False, echelle=.8).convert("RGB").save(os.path.join(pub, "apple-touch-icon.png"))
    dessiner(192).save(os.path.join(pub, "icon-192.png"))
    dessiner(512).save(os.path.join(pub, "icon-512.png"))
    print("favicons écrits dans public/")
