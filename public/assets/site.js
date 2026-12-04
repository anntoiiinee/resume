/* Portfolio : comportements partagés par les pages FR et EN. */
(function () {
  var en = document.documentElement.lang === 'en';
  var T = en ? {
    auj: 'today',
    diplomes: ['BTS SIO', 'Bachelor’s', 'Master’s, CESI'],
    postes: ['Malherbe', 'Devoteam, for Airbus', 'SQUAD, for Airbus DS']
  } : {
    auj: 'aujourd’hui',
    diplomes: ['BTS SIO', 'Licence pro', 'Master CESI'],
    postes: ['Malherbe', 'Devoteam, pour Airbus', 'SQUAD, pour Airbus DS']
  };

  // En-tête : un filet apparaît dès qu'on fait défiler
  var entete = document.querySelector('[data-entete]');
  function surDefilement() { entete.classList.toggle('is-colle', window.scrollY > 8); }
  window.addEventListener('scroll', surDefilement, { passive: true });
  surDefilement();

  // Changer de langue sans perdre la section en cours
  document.querySelectorAll('[data-langue]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (location.hash) a.href = a.getAttribute('href').split('#')[0] + location.hash;
    });
  });

  // Lien de la section visible souligné dans la navigation
  var liens = {};
  document.querySelectorAll('.entete__nav a').forEach(function (a) { liens[a.getAttribute('href').slice(1)] = a; });
  if ('IntersectionObserver' in window) {
    var espion = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) {
        var a = liens[e.target.id];
        if (a) a.classList.toggle('is-actif', e.isIntersecting);
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(liens).forEach(function (id) { var s = document.getElementById(id); if (s) espion.observe(s); });
  }

  // Adresse e-mail assemblée au clic, pour limiter les robots
  document.querySelectorAll('[data-mail]').forEach(function (a) {
    a.addEventListener('click', function () { a.href = 'mailto:' + ['antoinelecarpentier', 'protonmail.com'].join('@'); });
  });

  // Le nom en pied de page occupe toute la largeur
  var nom = document.querySelector('[data-ajuste]');
  function ajuster() {
    if (!nom) return;
    nom.style.fontSize = '100px';
    var cible = nom.parentElement.clientWidth - parseFloat(getComputedStyle(nom.parentElement).paddingLeft) * 2;
    nom.style.fontSize = (100 * cible / nom.getBoundingClientRect().width) + 'px';
  }

  // Frise : une graduation par mois depuis septembre 2019
  var regle = document.querySelector('[data-regle]');
  var zone = regle && regle.querySelector('.regle__zone');
  var NS = 'http://www.w3.org/2000/svg';
  var debut = [2019, 9];
  var auj = new Date();
  var fin = [auj.getFullYear(), auj.getMonth() + 1];
  function rang(d) { return (d[0] - debut[0]) * 12 + (d[1] - debut[1]); }
  var total = rang(fin) + 3;
  var diplomes = [
    { de: [2019, 9], a: [2021, 8], txt: T.diplomes[0] },
    { de: [2021, 9], a: [2022, 8], txt: T.diplomes[1] },
    { de: [2022, 9], a: [2024, 8], txt: T.diplomes[2] }
  ];
  var postes = [
    { de: [2019, 9], a: [2022, 8], txt: T.postes[0], cran: [2021, 8] },
    { de: [2022, 9], a: [2025, 6], txt: T.postes[1] },
    { de: [2025, 6], a: fin, txt: T.postes[2], enCours: true }
  ];
  // Les variables CSS passent par style.setProperty : la CSP interdit les attributs style
  function el(nom, attrs, parent) {
    var e = document.createElementNS(NS, nom);
    for (var k in attrs) {
      if (k.indexOf('--') === 0) e.style.setProperty(k, attrs[k]);
      else e.setAttribute(k, attrs[k]);
    }
    if (parent) parent.appendChild(e);
    return e;
  }
  function dessiner() {
    if (!zone) return;
    var W = Math.max(zone.clientWidth - 4, 640), H = 126;
    var x = function (d) { return Math.round(rang(d) / total * (W - 1)) + .5; };
    zone.replaceChildren();
    var svg = el('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true', focusable: 'false' }, zone);
    function couloir(items, yTxt, yLigne, cls) {
      items.forEach(function (it, i) {
        var x1 = x(it.de), x2 = x(it.a);
        el('line', { x1: x1, x2: x2, y1: yLigne, y2: yLigne, 'class': 'cote ' + cls, '--i': i }, svg);
        el('line', { x1: x1, x2: x1, y1: yLigne - 5, y2: yLigne + 5, 'class': 'bout ' + cls, '--i': i }, svg);
        if (!it.enCours) el('line', { x1: x2, x2: x2, y1: yLigne - 5, y2: yLigne + 5, 'class': 'bout ' + cls, '--i': i }, svg);
        if (it.cran) { var xc = x(it.cran); el('line', { x1: xc, x2: xc, y1: yLigne - 3, y2: yLigne + 3, 'class': 'bout ' + cls, '--i': i }, svg); }
        el('text', { x: x1 + 1, y: yTxt, 'class': 'etiq ' + cls, '--i': i }, svg).textContent = it.txt;
      });
    }
    couloir(diplomes, 14, 25, 'is-formation');
    couloir(postes, 50, 61, 'is-poste');
    var yA = 88;
    el('line', { x1: 0, x2: W, y1: yA, y2: yA, 'class': 'axe' }, svg);
    for (var i = 0; i <= total; i++) {
      var m = (debut[1] - 1 + i) % 12 + 1;
      var a = debut[0] + Math.floor((debut[1] - 1 + i) / 12);
      var xi = Math.round(i / total * (W - 1)) + .5;
      var an = (m === 1 || i === 0);
      el('line', { x1: xi, x2: xi, y1: yA, y2: an ? yA + 14 : yA + 6, 'class': an ? 'grad grad--an' : 'grad', '--i': i }, svg);
      if (an && xi + 40 < W) el('text', { x: xi + 5, y: yA + 30, 'class': 'an' }, svg).textContent = a;
    }
    var xn = x(fin);
    el('line', { x1: xn, x2: xn, y1: 2, y2: yA + 14, 'class': 'maintenant' }, svg);
    el('text', { x: xn - 7, y: 14, 'class': 'auj', 'text-anchor': 'end' }, svg).textContent = T.auj;
  }

  // L'animation de la frise ne se joue qu'au premier affichage
  if (regle) {
    regle.classList.add('is-anime');
    setTimeout(function () { regle.classList.remove('is-anime'); }, 2600);
  }

  function tout() { dessiner(); ajuster(); }
  var minuteur;
  window.addEventListener('resize', function () { clearTimeout(minuteur); minuteur = setTimeout(tout, 120); });
  tout();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ajuster);
})();
