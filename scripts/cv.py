#!/usr/bin/env python3
"""Génère le CV imprimable à partir du contenu du portfolio.

Le CV n'a pas de texte à lui : il relit public/index.html (FR) et
public/en/index.html (EN), reprend l'accroche, les postes, la formation, les
certifications, les outils, le partage et les loisirs, puis écrit
public/cv/index.html et public/en/cv/index.html.

Après une modification du portfolio :
    python3 scripts/cv.py

Puis refaire les deux PDF depuis Chrome : ouvrir /cv/ (et /en/cv/), Imprimer,
« Enregistrer au format PDF », format A4, marges par défaut, « Graphiques
d'arrière-plan » coché, « En-têtes et pieds de page » décoché. Les enregistrer
sous public/cv/antoine-lecarpentier-cv.pdf et public/en/cv/antoine-lecarpentier-cv.pdf.

Bibliothèque standard uniquement.
"""
import os
import re
from html import escape
from html.parser import HTMLParser

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = os.path.join(RACINE, "public")
SITE = "https://resume.alcpt.network"
EMAIL = "antoinelecarpentier@protonmail.com"

TEXTES = {
    "fr": {
        "source": "index.html",
        "chemin": "/cv/",
        "accueil": "/",
        "titre": "CV · Antoine Lecarpentier · {titre}",
        "description": "CV d’Antoine Lecarpentier, {titre} à {lieu}.",
        "retour": "Portfolio",
        "langue": "Langue",
        "imprimer": "Imprimer",
        "pdf": ("Télécharger le ", "PDF"),
        "pdf_nom": "Antoine-Lecarpentier-CV.pdf",
        "photo": "Portrait d’Antoine Lecarpentier",
        "coord": {"lieu": "Basé à", "email": "E-mail", "linkedin": "LinkedIn",
                  "github": "GitHub", "site": "Portfolio", "blog": "Blog"},
        "pays": "",
        "sections": {"profil": "Profil", "experience": "Expérience", "formation": "Formation",
                     "certifications": "Certifications", "competences": "Compétences",
                     "partage": "Partage", "interets": "Centres d’intérêt"},
        "certif": {"ACE:L5": "Arista Cloud Engineer, niveau 5, automatisation · avril 2025"},
        "verifier": "Vérifier sur Credly",
    },
    "en": {
        "source": os.path.join("en", "index.html"),
        "chemin": "/en/cv/",
        "accueil": "/en/",
        "titre": "CV · Antoine Lecarpentier · {titre}",
        "description": "CV of Antoine Lecarpentier, {titre} in {lieu}.",
        "retour": "Portfolio",
        "langue": "Language",
        "imprimer": "Print",
        "pdf": ("Download ", "PDF"),
        "pdf_nom": "Antoine-Lecarpentier-CV-EN.pdf",
        "photo": "Portrait of Antoine Lecarpentier",
        "coord": {"lieu": "Based in", "email": "Email", "linkedin": "LinkedIn",
                  "github": "GitHub", "site": "Portfolio", "blog": "Blog"},
        "pays": ", France",
        "sections": {"profil": "Profile", "experience": "Experience", "formation": "Education",
                     "certifications": "Certifications", "competences": "Skills",
                     "partage": "Teaching", "interets": "Interests"},
        "certif": {"ACE:L5": "Arista Cloud Engineer, level 5, automation · April 2025"},
        "verifier": "Verify on Credly",
    },
}

VIDES = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

FLECHE_G = ('<svg class="fleche" viewBox="0 0 16 16" aria-hidden="true"><path d="M15 8H2M6.5 3.5 2 8l4.5 4.5" '
            'fill="none" stroke="currentColor" stroke-width="1.5"/></svg>')
FLECHE_D = ('<svg class="fleche" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 12.5 12.5 3.5M5 3.5h7.5V11" '
            'fill="none" stroke="currentColor" stroke-width="1.5"/></svg>')
FLECHE_B = ('<svg class="fleche" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1v13M3.5 9.5 8 14l4.5-4.5" '
            'fill="none" stroke="currentColor" stroke-width="1.5"/></svg>')


# ---------- Lecture du HTML du portfolio ----------
class Noeud:
    def __init__(self, tag, attrs=(), parent=None):
        self.tag, self.attrs, self.enfants, self.parent = tag, dict(attrs), [], parent

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def descendants(self):
        for e in self.enfants:
            if isinstance(e, Noeud):
                yield e
                yield from e.descendants()

    def tous(self, classe=None, tag=None):
        return [n for n in self.descendants()
                if (classe is None or classe in n.classes) and (tag is None or n.tag == tag)]

    def un(self, classe=None, tag=None):
        trouves = self.tous(classe, tag)
        if not trouves:
            raise LookupError(f"élément {tag or ''}.{classe or ''} introuvable dans le portfolio")
        return trouves[0]

    def texte(self):
        return "".join(e if isinstance(e, str) else ("" if e.tag == "svg" else e.texte()) for e in self.enfants)

    def html(self):
        """Contenu interne, sans les SVG décoratifs."""
        morceaux = []
        for e in self.enfants:
            if isinstance(e, str):
                morceaux.append(escape(e, quote=False))
            elif e.tag != "svg":
                attrs = "".join(f' {k}="{escape(v)}"' if v is not None else f" {k}" for k, v in e.attrs.items())
                morceaux.append(f"<{e.tag}{attrs}>" + ("" if e.tag in VIDES else f"{e.html()}</{e.tag}>"))
        return "".join(morceaux)


class Lecteur(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.racine: Noeud = Noeud("#document")
        self.courant: Noeud = self.racine

    def handle_starttag(self, tag, attrs):
        n = Noeud(tag, attrs, self.courant)
        self.courant.enfants.append(n)
        if tag not in VIDES:
            self.courant = n

    def handle_startendtag(self, tag, attrs):
        self.courant.enfants.append(Noeud(tag, attrs, self.courant))

    def handle_endtag(self, tag):
        n = self.courant
        while n is not self.racine and n.tag != tag:
            n = n.parent or self.racine
        if n is not self.racine:
            self.courant = n.parent or self.racine

    def handle_data(self, data):
        self.courant.enfants.append(data)


def net(s):
    """Espaces normalisés, sans toucher aux espaces insécables."""
    return re.sub(r"[ \t\r\n]+", " ", s).strip()


def premiere_phrase(s):
    m = re.match(r"(.+?[.!?])\s", s + " ")
    return m.group(1) if m else s


def extraire(chemin):
    lecteur = Lecteur()
    with open(chemin, encoding="utf-8") as fh:
        lecteur.feed(fh.read())
    doc = lecteur.racine

    hero = doc.un("hero")
    titre, _, lieu = net(hero.un("label").texte()).rpartition(", ")
    d = {
        "titre": titre,
        "lieu": lieu,
        "lead": net(doc.un("hero__lead").texte()),
        "profil": net(doc.un("hero__texte").un(tag="p").html()),
        "postes": [],
        "diplomes": [],
        "certifs": [],
        "outils": [],
        "partage": [],
        "loisirs": [net(a.un(tag="h3").texte()) for a in doc.tous("loisir")],
        "liens": {},
    }
    for p in doc.tous("poste"):
        d["postes"].append({
            "dates": net(p.un("poste__dates").texte()),
            "titre": net(p.un("poste__titre").texte()),
            "lieu": net(p.un("poste__lieu").html()),
            "puces": [net(li.html()) for li in p.un("poste__liste").tous(tag="li")],
        })
    for dip in doc.tous("diplome"):
        nom = dip.un("diplome__nom")
        d["diplomes"].append({
            "dates": net(dip.un("diplome__dates").texte()),
            "nom": net("".join(e for e in nom.enfants if isinstance(e, str))),
            "niveau": net(nom.un(tag="span").texte()),
            "ecole": net(dip.un("diplome__ecole").texte()),
            "resultat": net(dip.un("diplome__resultat").texte()),
        })
    for bloc in doc.un("fiche").tous(tag="div"):
        if net(bloc.un(tag="dt").texte()) != "Certifications":
            continue
        for e in bloc.un(tag="dd").enfants:
            if isinstance(e, Noeud) and e.tag == "a":
                d["certifs"].append((net(e.texte()), e.attrs["href"]))
            elif isinstance(e, str):
                d["certifs"] += [(nom, None) for nom in (net(x) for x in e.split(",")) if nom]
    for g in doc.tous("outils__groupe"):
        d["outils"].append((net(g.un(tag="h3").texte()), [net(li.texte()) for li in g.tous(tag="li")]))
    for c in doc.tous("partage__carte"):
        d["partage"].append({
            "type": net(c.un("partage__type").texte()),
            "titre": net(c.un("partage__titre").texte()),
            "desc": premiere_phrase(net(c.un("partage__desc").texte())),
            "href": c.attrs["href"],
            "lien": net(c.un("partage__lien").texte()),
        })
    for a in doc.un("contact__liens").tous(tag="a"):
        href = a.attrs.get("href", "")
        for cle, motif in (("linkedin", "linkedin.com"), ("github", "github.com"), ("blog", "nexthop.")):
            if motif in href:
                d["liens"][cle] = href
    manquants = {"linkedin", "github", "blog"} - set(d["liens"])
    if manquants:
        raise LookupError(f"liens introuvables dans le contact : {', '.join(sorted(manquants))}")
    return d


# ---------- Écriture du CV ----------
def e(s):
    return escape(s, quote=True)


def dates(s):
    """« Sept. 2022 – juin 2025 » : la coupure se fait après le tiret, jamais au milieu d'une date."""
    return " ".join(f"<span>{e(x)}</span>" for x in re.sub(r" – ", " –\n", s).split("\n"))


def lien_court(url):
    return re.sub(r"^https?://(www\.)?", "", url).rstrip("/")


def ligne(rail, corps, classe="", rail_nom=False):
    cls = f"cv-ligne {classe}".strip()
    rail_cls = "cv-rail cv-rail--nom" if rail_nom else "cv-rail"
    return (f'        <li class="{cls}">\n'
            f'          <p class="{rail_cls}">{rail}</p>\n'
            f'          <div class="cv-corps">\n{corps}\n          </div>\n'
            f'        </li>')


def bloc(titre, lignes):
    return (f'    <section class="cv-bloc">\n'
            f'      <h2 class="cv-h2">{e(titre)}</h2>\n'
            f'      <ol class="cv-lignes">\n' + "\n".join(lignes) + '\n      </ol>\n'
            f'    </section>')


def rendre(langue, t, d):
    s = t["sections"]
    autre = "en" if langue == "fr" else "fr"
    chemins = {"fr": "/cv/", "en": "/en/cv/"}
    titre_min = d["titre"][:1].lower() + d["titre"][1:]
    lieu = d["lieu"] + t["pays"]
    pdf_href = t["chemin"] + "antoine-lecarpentier-cv.pdf"

    postes = []
    for p in d["postes"]:
        puces = "\n".join(f"              <li>{x}</li>" for x in p["puces"])
        postes.append(ligne(dates(p["dates"]),
            f'            <div class="cv-poste__tete">\n'
            f'              <h3 class="cv-titre">{e(p["titre"])}</h3>\n'
            f'              <p class="cv-detail">{p["lieu"]}</p>\n'
            f'            </div>\n'
            f'            <ul class="cv-puces">\n{puces}\n            </ul>', "cv-ligne--poste"))

    diplomes = [ligne(dates(x["dates"]),
        f'            <h3 class="cv-titre cv-titre--petit">{e(x["nom"])}</h3>\n'
        f'            <p class="cv-detail">{e(x["niveau"])} · <strong>{e(x["ecole"])}</strong> · {e(x["resultat"])}</p>')
        for x in d["diplomes"]]

    groupes = {}
    for nom, url in d["certifs"]:
        groupes.setdefault("Cisco" if nom.startswith("CC") else "Arista", []).append((nom, url))
    certifs = []
    for editeur, items in groupes.items():
        lignes_c = []
        for nom, url in items:
            if nom in t["certif"] or url:
                txt = f"<strong>{e(nom)}</strong>"
                if nom in t["certif"]:
                    txt += f", {e(t['certif'][nom])}"
                if url:
                    txt += f' · <a class="cv-verifier" href="{e(url)}">{e(t["verifier"])}{FLECHE_D}</a>'
                lignes_c.append(f'            <p class="cv-texte">{txt}</p>')
        simples = [f"<strong>{e(nom)}</strong>" for nom, url in items if not (nom in t["certif"] or url)]
        if simples:
            lignes_c.append(f'            <p class="cv-texte">{" · ".join(simples)}</p>')
        certifs.append(ligne(e(editeur), "\n".join(lignes_c), rail_nom=True))

    outils = [ligne(e(nom), f'            <p class="cv-texte">{" · ".join(e(x) for x in items)}</p>', rail_nom=True)
              for nom, items in d["outils"]]

    partage = [ligne(e(x["type"]),
        f'            <p class="cv-texte"><strong>{e(x["titre"])}</strong> · <a href="{e(x["href"])}">{e(x["lien"])}</a></p>\n'
        f'            <p class="cv-detail">{e(x["desc"])}</p>', rail_nom=True)
        for x in d["partage"]]

    coord = [
        ("lieu", e(lieu)),
        # email_off : empêche Cloudflare de masquer l'adresse avec un script, que la CSP bloquerait
        ("email", f'<!--email_off--><a href="mailto:{EMAIL}">{EMAIL}</a><!--/email_off-->'),
        ("linkedin", f'<a href="{e(d["liens"]["linkedin"])}">{e(lien_court(d["liens"]["linkedin"]))}</a>'),
        ("github", f'<a href="{e(d["liens"]["github"])}">{e(lien_court(d["liens"]["github"]))}</a>'),
        ("site", f'<a href="{SITE}{t["accueil"]}">{lien_court(SITE)}</a>'),
        ("blog", f'<a href="{e(d["liens"]["blog"])}">{e(lien_court(d["liens"]["blog"]))}</a>'),
    ]
    coord_html = "\n".join(f'    <div><dt>{e(t["coord"][k])}</dt><dd>{v}</dd></div>' for k, v in coord)

    return f"""<!doctype html>
<!-- Généré par scripts/cv.py à partir de public/{t["source"]}. Ne pas modifier à la main. -->
<html lang="{langue}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["titre"].format(titre=d["titre"]))}</title>
<meta name="description" content="{e(t["description"].format(titre=titre_min, lieu=lieu))}">
<meta name="theme-color" content="#1C1C1E">
<link rel="canonical" href="{SITE}{t["chemin"]}">
<link rel="alternate" hreflang="fr" href="{SITE}/cv/">
<link rel="alternate" hreflang="en" href="{SITE}/en/cv/">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/host-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/cv.css">
<script src="/assets/cv.js" defer></script>
</head>
<body>
<header class="barre">
  <a class="barre__retour" href="{t["accueil"]}">{FLECHE_G}{e(t["retour"])}</a>
  <div class="barre__actions">
    <nav class="langues" aria-label="{e(t["langue"])}">
      <a href="{chemins["fr"]}" hreflang="fr" lang="fr"{' aria-current="page"' if langue == "fr" else ""}>FR</a>
      <a href="{chemins["en"]}" hreflang="en" lang="en"{' aria-current="page"' if langue == "en" else ""}>EN</a>
    </nav>
    <button class="btn btn--contour" type="button" data-imprimer>{e(t["imprimer"])}</button>
    <a class="btn btn--plein" href="{pdf_href}" download="{t["pdf_nom"]}"><span><span class="long">{e(t["pdf"][0])}</span>{e(t["pdf"][1])}</span>{FLECHE_B}</a>
  </div>
</header>

<main class="feuille">
  <header class="cv-tete">
    <div class="cv-tete__texte">
      <p class="cv-label">{e(d["titre"])}</p>
      <h1 class="cv-nom">Antoine Lecarpentier</h1>
      <p class="cv-lead">{e(d["lead"])}</p>
    </div>
    <img class="cv-photo" src="/assets/portrait-cv.jpg" width="480" height="600" alt="{e(t["photo"])}">
  </header>

  <dl class="cv-coord">
{coord_html}
  </dl>

{bloc(s["profil"], [ligne("", f'            <p class="cv-texte">{d["profil"]}</p>')])}

{bloc(s["experience"], postes)}

{bloc(s["formation"], diplomes)}

{bloc(s["certifications"], certifs)}

{bloc(s["competences"], outils)}

{bloc(s["partage"], partage)}

{bloc(s["interets"], [ligne("", f'            <p class="cv-texte">{" · ".join(e(x) for x in d["loisirs"])}</p>')])}
</main>
</body>
</html>
"""


def main():
    for langue, t in TEXTES.items():
        d = extraire(os.path.join(PUBLIC, t["source"]))
        sortie = os.path.join(PUBLIC, t["chemin"].strip("/"), "index.html")
        os.makedirs(os.path.dirname(sortie), exist_ok=True)
        with open(sortie, "w", encoding="utf-8") as fh:
            fh.write(rendre(langue, t, d))
        print(f"{os.path.relpath(sortie, RACINE)} : {len(d['postes'])} postes, "
              f"{sum(len(p['puces']) for p in d['postes'])} lignes d’expérience, {len(d['diplomes'])} diplômes, "
              f"{len(d['certifs'])} certifications, {len(d['outils'])} groupes d’outils")


if __name__ == "__main__":
    main()
