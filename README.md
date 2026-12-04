# resume.alcpt.network

Portfolio d’Antoine Lecarpentier, tech lead réseau, sécurité et automatisation.
Site statique, déployé par Cloudflare Workers (assets statiques) à chaque push sur `main`.

## Arborescence

| Chemin | Contenu |
| --- | --- |
| `public/index.html`, `public/en/index.html` | Le portfolio, en français et en anglais |
| `public/cv/`, `public/en/cv/` | Le CV imprimable et son PDF (générés, voir plus bas) |
| `public/404.html` | Page servie pour les adresses inconnues |
| `public/assets/` | CSS, JS, portrait |
| `public/fonts/` | Host Grotesk, auto-hébergée (licence OFL) |
| `public/_headers` | En-têtes HTTP : CSP, HSTS, etc. |
| `public/.well-known/security.txt` | Contact pour signaler une faille (à renouveler avant le 1er décembre 2027) |
| `scripts/` | Générateurs : illustrations, favicon, CV |

Seul `public/` est publié (`wrangler.jsonc`), le reste du dépôt ne l’est pas.

## Modifier le site

Les textes se modifient directement dans `public/index.html` et `public/en/index.html`.
Ensuite :

```sh
python3 scripts/cv.py             # régénère le CV à partir des deux pages
python3 scripts/illustrations.py  # seulement si les dessins ont changé
```

Le CV n’a pas de texte à lui : postes, formation, certifications, outils et partage
sont relus dans le portfolio. Après `cv.py`, refaire les deux PDF depuis Chrome :
ouvrir `/cv/` (puis `/en/cv/`), Imprimer, « Enregistrer au format PDF », A4,
marges par défaut, « Graphiques d’arrière-plan » coché, et enregistrer sous
`public/cv/antoine-lecarpentier-cv.pdf` (et `public/en/cv/antoine-lecarpentier-cv.pdf`).

## Sécurité

- CSP stricte : uniquement les fichiers du site, aucun script en ligne, Trusted Types.
  Tout nouveau script doit être un fichier `.js` servi par le site, sans `innerHTML`.
- Aucun cookie, aucun traceur, aucune ressource tierce (polices et images hébergées ici).
- L’adresse e-mail du portfolio est assemblée au clic pour limiter les robots.
