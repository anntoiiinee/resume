/* CV : le bouton « Imprimer ». Fichier séparé, car la CSP interdit les scripts en ligne. */
(function () {
  var bouton = document.querySelector('[data-imprimer]');
  if (bouton) bouton.addEventListener('click', function () { window.print(); });
})();
