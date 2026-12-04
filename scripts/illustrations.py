"""Illustrations du portfolio (trait fin, 3 couleurs), insérées dans la page.

Les traits utilisent currentColor et les aplats var(--surface) : le même
dessin s'adapte aux sections claires et sombres. Le bleu reste un détail.
Les SVG sont écrits en ligne dans public/index.html, entre les marqueurs
<!-- illus:nom --> et <!-- /illus:nom -->, pour hériter des couleurs CSS.

Les pages public/index.html, public/en/index.html et public/404.html sont mises à jour.
Après une modification ici : python3 scripts/illustrations.py
"""
import math
import os

LIBELLES = {
    "fr": {
        "astronaute": "Un astronaute flotte en apesanteur, relié par un câble réseau terminé par une prise RJ45.",
        "satellite": "Un satellite relié à deux autres par des liaisons en pointillés, comme les nœuds d’un réseau.",
        "station": "Une station au sol : un abri technique avec sa baie réseau et une antenne parabolique qui émet vers le ciel.",
    },
    "en": {
        "astronaute": "An astronaut floating in zero gravity, tethered by a network cable that ends in an RJ45 plug.",
        "satellite": "A satellite linked to two others by dotted lines, like the nodes of a network.",
        "station": "A ground station: a small equipment shelter with its network rack, and a dish antenna transmitting to the sky.",
    },
}

T = 1.75  # épaisseur du trait principal


def f(n):
    return f"{n:.1f}".rstrip("0").rstrip(".")


def tube(points, larg, cls_ext="il-tube", cls_int="il-tube-int"):
    """Membre de combinaison : un trait épais, puis le même en couleur de fond.
    Le résultat est un tube cerné d'un trait fin, avec des articulations rondes."""
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in points)
    return (f'<path class="{cls_ext}" d="{d}" stroke-width="{f(larg)}"/>'
            f'<path class="{cls_int}" d="{d}" stroke-width="{f(larg - 2 * T)}"/>')


def anneau(p0, p1, t, demi, cls="il-trait"):
    """Petit trait en travers d'un membre (poignet, genou), à la fraction t du segment."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    cx, cy = x0 + dx * t, y0 + dy * t
    return (f'<path class="{cls}" d="M{f(cx - px * demi)} {f(cy - py * demi)} '
            f'L{f(cx + px * demi)} {f(cy + py * demi)}"/>')


def etincelle(x, y, r, cls="il-encre"):
    a = r * 0.2
    pts = [(0, -r), (a, -a), (r, 0), (a, a), (0, r), (-a, a), (-r, 0), (-a, -a)]
    d = "M" + " L".join(f"{f(x + px)} {f(y + py)}" for px, py in pts) + "Z"
    return f'<path class="{cls}" d="{d}"/>'


def point(x, y, r, cls="il-encre"):
    return f'<circle class="{cls}" cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/>'


def prise_rj45(x, y, angle):
    """Fiche RJ45 au bout du câble, orientée selon la tangente (angle en degrés)."""
    contacts = "".join(
        f'<path class="il-trait" d="M{f(cx)} -33 L{f(cx)} -28"/>' for cx in (-5, -2.5, 0, 2.5, 5))
    return (
        f'<g transform="translate({f(x)} {f(y)}) rotate({f(angle)})">'
        '<path class="il-bleu" d="M-2.5 1 L-6 -11 L6 -11 L2.5 1 Z"/>'
        '<rect class="il-plein" x="-8.5" y="-35" width="17" height="24" rx="2"/>'
        '<path class="il-trait" d="M-8.5 -18 H8.5"/>'
        f'{contacts}'
        '<path class="il-trait" d="M8.5 -14 L13 -27 L8.5 -29"/>'
        '</g>')


# ---------------------------------------------------------------- astronaute
def astronaute(libelle):
    s = []
    # Le câble réseau qui sert de cordon, dessiné derrière le corps
    cable = "M168 246 C 130 300, 58 318, 52 262 C 47 214, 108 222, 96 176 C 90 152, 66 146, 58 130"
    s.append(f'<path class="il-cable" d="{cable}"/>')
    s.append(prise_rj45(58, 130, -32))

    # Sac dorsal
    s.append('<rect class="il-plein" x="156" y="148" width="108" height="114" rx="16"/>')
    s.append('<path class="il-trait" d="M156 236 H264"/>')

    # Bras et jambe arrière
    bras_g = [(178, 176), (136, 206), (116, 168)]
    jambe_g = [(192, 250), (178, 298), (168, 334)]
    s.append(tube(jambe_g, 33))
    s.append(tube([(168, 330), (163, 348)], 38))
    s.append('<path class="il-bleu-trait" d="M150 351 L176 357" stroke-width="3"/>')
    s.append(tube(bras_g, 29))
    s.append(anneau(bras_g[1], bras_g[2], .62, 13.5))
    s.append('<circle class="il-plein" cx="112" cy="160" r="13"/>')

    # Torse
    s.append('<rect class="il-plein" x="168" y="156" width="84" height="102" rx="28"/>')
    s.append('<path class="il-trait" d="M171 228 H249"/>')
    s.append('<rect class="il-plein" x="190" y="182" width="40" height="27" rx="4"/>')
    s.append(point(201, 195.5, 3.6, "il-bleu"))
    s.append('<circle class="il-plein" cx="211.5" cy="195.5" r="3.6"/>')
    s.append('<path class="il-trait" d="M219 191.5 H225 M219 199.5 H225"/>')

    # Jambe et bras avant
    jambe_d = [(228, 250), (248, 292), (280, 310)]
    s.append(tube(jambe_d, 33))
    s.append(anneau(jambe_d[0], jambe_d[1], .82, 15))
    s.append(tube([(276, 308), (293, 318)], 38))
    s.append('<path class="il-bleu-trait" d="M303 304 L291 330" stroke-width="3"/>')
    bras_d = [(242, 176), (282, 204), (304, 236)]
    s.append(tube(bras_d, 29))
    s.append(anneau(bras_d[1], bras_d[2], .62, 13.5))
    s.append('<circle class="il-plein" cx="309" cy="244" r="13"/>')

    # Col et casque
    s.append('<rect class="il-plein" x="174" y="146" width="72" height="18" rx="9"/>')
    s.append('<circle class="il-plein" cx="210" cy="108" r="47"/>')
    s.append('<rect class="il-plein" x="158" y="96" width="9" height="20" rx="3"/>')
    s.append('<ellipse class="il-visiere" cx="217" cy="106" rx="34" ry="26"/>')
    s.append('<path class="il-reflet" d="M193 98 Q199 86 213 83"/>')
    s.append(point(224, 84, 2.4, "il-reflet-plein"))

    corps = "".join(s)
    deco = "".join([
        etincelle(344, 70, 9, "il-bleu"),
        etincelle(70, 62, 6),
        etincelle(372, 268, 6),
        etincelle(250, 378, 5, "il-bleu"),
        point(312, 28, 2), point(36, 196, 2), point(392, 176, 1.8), point(120, 396, 1.8),
        point(150, 40, 1.6),
    ])
    return (
        f'<svg class="illus illus--astronaute" viewBox="0 0 420 420" role="img" aria-label="{libelle}">'
        f'<g class="il-etoiles">{deco}</g>'
        f'<g class="il-flotte"><g transform="rotate(-16 210 230)">{corps}</g></g>'
        '</svg>')


# ---------------------------------------------------------------- satellite
def panneau(x, y, w, h):
    cell = w / 4
    lignes = "".join(f'<path class="il-cellule" d="M{f(x + cell * i)} {f(y)} V{f(y + h)}"/>' for i in (1, 2, 3))
    return (f'<rect class="il-bleu il-cerne" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"/>'
            f'{lignes}<path class="il-cellule" d="M{f(x)} {f(y + h / 2)} H{f(x + w)}"/>')


def mini_sat(x, y):
    return (f'<g transform="translate({f(x)} {f(y)})">'
            '<rect class="il-bleu il-cerne" x="-21" y="-4" width="13" height="8"/>'
            '<rect class="il-bleu il-cerne" x="8" y="-4" width="13" height="8"/>'
            '<path class="il-trait" d="M-8 0 H-6 M6 0 H8"/>'
            '<rect class="il-plein" x="-6" y="-6" width="12" height="12" rx="1.5"/>'
            '</g>')


def satellite(libelle):
    """Satellite droit et symétrique, relié à deux autres par des liaisons."""
    s = []
    # Liaisons inter-satellites : une constellation, c'est un réseau maillé
    s.append('<path class="il-liaison" d="M200 69 L60 24 M200 69 L340 24 M60 24 L340 24"/>')
    s.append(mini_sat(60, 24))
    s.append(mini_sat(340, 24))
    # Panneaux solaires, bras et caisson
    s.append(panneau(8, 124, 120, 42))
    s.append(panneau(272, 124, 120, 42))
    s.append('<path class="il-trait" d="M128 145 H164 M236 145 H272"/>')
    s.append('<circle class="il-plein" cx="146" cy="145" r="3.4"/><circle class="il-plein" cx="254" cy="145" r="3.4"/>')
    s.append('<rect class="il-plein" x="164" y="110" width="72" height="72" rx="4"/>')
    s.append('<path class="il-trait" d="M164 134 H236 M164 158 H236"/>')
    # Un port réseau sur la carcasse
    s.append('<path class="il-plein" d="M189 164 H211 V174 H205 V177 H195 V174 H189 Z"/>')
    # Antenne parabolique et signal
    s.append('<path class="il-trait" d="M200 110 V96"/>')
    s.append('<path class="il-plein" d="M174 86 Q200 114 226 86 Z"/>')
    s.append('<path class="il-trait" d="M200 86 V72"/><circle class="il-plein" cx="200" cy="69" r="3.4"/>')
    s.append('<path class="il-signal" d="M187 56 Q200 48 213 56 M178 44 Q200 31 222 44"/>')
    s.append(etincelle(24, 206, 6))
    s.append(etincelle(378, 202, 7, "il-bleu"))
    s.append(point(128, 214, 1.8))
    s.append(point(290, 220, 1.8))
    s.append(point(118, 84, 1.6))
    s.append(point(286, 88, 1.6))
    return (f'<svg class="illus illus--satellite" viewBox="0 0 400 230" role="img" aria-label="{libelle}">'
            f'<g class="il-flotte il-flotte--lent">{"".join(s)}</g></svg>')


# ---------------------------------------------------------------- station sol
def station(libelle):
    s = []
    s.append('<path class="il-trait" d="M14 236 H306"/>')
    # Abri technique avec sa baie : la station est aussi un nœud du réseau
    s.append('<rect class="il-plein" x="34" y="168" width="84" height="68"/>')
    s.append('<path class="il-trait" d="M34 168 L76 148 L118 168"/>')
    s.append('<rect class="il-plein" x="50" y="182" width="30" height="54"/>')
    for i, y in enumerate((192, 204, 216)):
        s.append(f'<path class="il-trait" d="M54 {y} H76"/>')
        s.append(point(73, y - 4, 1.6, "il-bleu" if i == 1 else "il-encre"))
    s.append('<rect class="il-plein" x="90" y="186" width="16" height="14"/>')
    # Câble entre l'abri et l'antenne
    s.append('<path class="il-cable il-cable--fin" d="M118 226 C 150 226, 160 232, 188 232"/>')
    # Pied et antenne
    s.append('<path class="il-plein" d="M190 236 L202 170 L222 170 L234 236 Z"/>')
    s.append('<path class="il-trait" d="M196 206 H228"/>')
    dish = []
    dish.append('<path class="il-plein" d="M-66 0 Q0 58 66 0 Z"/>')
    dish.append('<ellipse class="il-plein" cx="0" cy="0" rx="66" ry="16"/>')
    dish.append('<path class="il-trait" d="M-52 -6 L0 -62 L52 -6"/>')
    dish.append('<circle class="il-plein" cx="0" cy="-64" r="5"/>')
    dish.append('<path class="il-signal" d="M-16 -84 Q0 -94 16 -84 M-30 -102 Q0 -120 30 -102 M-44 -120 Q0 -146 44 -120"/>')
    s.append(f'<g transform="translate(212 150) rotate(32)">{"".join(dish)}</g>')
    s.append(etincelle(286, 40, 7, "il-bleu"))
    s.append(etincelle(40, 60, 5))
    s.append(point(150, 30, 1.8))
    s.append(point(296, 150, 1.8))
    return (f'<svg class="illus illus--station" viewBox="0 0 320 250" role="img" aria-label="{libelle}">'
            f'{"".join(s)}</svg>')


# ---------------------------------------------------------------- portrait
def sat_bleu(x, y, angle, echelle=1.0):
    """Petit satellite tout en bleu, posé sur l'orbite du portrait."""
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({f(angle)}) scale({f(echelle)})"><g class="il-flotte">'
            '<path class="pd-trait" d="M-9 0 H-6 M6 0 H9 M0 -6 V-9.5"/>'
            '<rect class="pd-plein" x="-22" y="-4.5" width="13" height="9"/>'
            '<rect class="pd-plein" x="9" y="-4.5" width="13" height="9"/>'
            '<path class="pd-trait pd-fin" d="M-15.5 -4.5 V4.5 M15.5 -4.5 V4.5"/>'
            '<rect class="pd-plein" x="-6" y="-6" width="12" height="12" rx="1.5"/>'
            '<circle class="il-bleu" cx="0" cy="-11.5" r="1.9"/>'
            '</g></g>')


def deco_portrait(_libelle=""):
    """Dessins bleus autour du portrait : une orbite qui passe derrière la photo,
    un satellite, une constellation tracée comme un réseau et quelques étincelles.
    Repère : la photo occupe 0..288 x 0..360 ; le dessin déborde de 72 à gauche,
    24 à droite et 48 en haut comme en bas (voir .portrait__deco dans site.css)."""
    cx, cy, rx, ry, rot = 118, 300, 186, 40, -9
    tourne = f'transform="rotate({rot} {cx} {cy})"'
    s = ['<defs><mask id="portrait-masque" maskUnits="userSpaceOnUse" x="-72" y="-48" width="384" height="456">'
         '<rect x="-72" y="-48" width="384" height="456" fill="#fff"/>'
         '<rect x="0" y="0" width="288" height="360" fill="#000"/></mask></defs>']
    # Orbite : la moitié arrière est masquée par la photo, la moitié avant passe devant
    s.append(f'<g mask="url(#portrait-masque)"><path class="pd-orbite" {tourne} '
             f'd="M{cx - rx} {cy} A{rx} {ry} 0 0 1 {cx + rx} {cy}"/></g>')
    s.append(f'<path class="pd-orbite" {tourne} d="M{cx - rx} {cy} A{rx} {ry} 0 0 0 {cx + rx} {cy}"/>')
    # Le satellite, sur la moitié avant de l'orbite, à gauche de la photo
    t = math.radians(152)
    lx, ly = rx * math.cos(t), ry * math.sin(t)
    a = math.radians(rot)
    sx = cx + lx * math.cos(a) - ly * math.sin(a)
    sy = cy + lx * math.sin(a) + ly * math.cos(a)
    dx, dy = -rx * math.sin(t), ry * math.cos(t)  # tangente à l'orbite
    tangente = math.degrees(math.atan2(dx * math.sin(a) + dy * math.cos(a), dx * math.cos(a) - dy * math.sin(a)))
    s.append(sat_bleu(sx, sy, tangente % 180 - 180 if tangente % 180 > 90 else tangente % 180, 1.35))
    # Une constellation, c'est un petit réseau : des nœuds et leurs liaisons
    noeuds = [(-44, 54), (-16, 10), (-54, -20), (28, -26)]
    for i, j in ((0, 1), (1, 2), (1, 3), (2, 3)):
        (x1, y1), (x2, y2) = noeuds[i], noeuds[j]
        s.append(f'<path class="il-liaison" d="M{x1} {y1} L{x2} {y2}"/>')
    for x, y in noeuds:
        s.append(f'<circle class="pd-plein" cx="{x}" cy="{y}" r="3.2"/>')
    # Étincelles et poussière d'étoiles
    s.append(etincelle(298, -22, 8.5, "il-bleu pd-scintille"))
    s.append(etincelle(-56, 190, 5, "il-bleu pd-scintille pd-scintille--2"))
    s.append(etincelle(300, 332, 4.5, "il-bleu pd-scintille pd-scintille--3"))
    for x, y, r in ((-28, 128, 1.8), (304, 120, 1.6), (70, -34, 1.6), (236, 396, 1.6), (-62, 250, 1.4)):
        s.append(point(x, y, r, "il-bleu"))
    return ('<svg class="illus portrait__deco" viewBox="-72 -48 384 456" aria-hidden="true" focusable="false">'
            + "".join(s) + '</svg>')


def injecter(chemin_html, langue):
    """Remplace le contenu entre <!-- illus:nom --> et <!-- /illus:nom --> par le SVG."""
    with open(chemin_html, encoding="utf-8") as fh:
        html = fh.read()
    for nom, fn in (("astronaute", astronaute), ("satellite", satellite), ("station", station),
                    ("portrait", deco_portrait)):
        debut, fin = f"<!-- illus:{nom} -->", f"<!-- /illus:{nom} -->"
        if debut not in html:
            continue
        i, j = html.index(debut) + len(debut), html.index(fin)
        html = html[:i] + "\n" + fn(LIBELLES[langue].get(nom, "")) + "\n" + html[j:]
    with open(chemin_html, "w", encoding="utf-8") as fh:
        fh.write(html)


if __name__ == "__main__":
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for langue, page in (("fr", "index.html"), ("en", os.path.join("en", "index.html")), ("fr", "404.html")):
        injecter(os.path.join(racine, "public", page), langue)
        print(f"illustrations injectées dans public/{page}")
