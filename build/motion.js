/* MedEdfill — the quick-jump capsule (vanilla, no dependencies).
   Opens and closes the small jump menu; everything else is plain links. */
(function () {
  'use strict';
  var cap = document.getElementById('lg-capsule');
  if (!cap) return;
  var btn = cap.querySelector('.capsule-btn');
  var card = cap.querySelector('.capsule-card');
  function set(open) {
    cap.setAttribute('data-open', open ? 'true' : 'false');
    if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open && card) {
      var first = card.querySelector('a,button');
      if (first) { try { first.focus({ preventScroll: true }); } catch (err) { first.focus(); } }
    }
  }
  if (btn) {
    btn.addEventListener('click', function () {
      set(cap.getAttribute('data-open') !== 'true');
    });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && cap.getAttribute('data-open') === 'true') {
      set(false);
      if (btn) btn.focus();
    }
  });
  document.addEventListener('pointerdown', function (e) {
    if (cap.getAttribute('data-open') === 'true' && !cap.contains(e.target)) set(false);
  }, true);
  if (card) {
    card.addEventListener('click', function (e) {
      if (e.target && e.target.closest('a')) set(false);
    });
  }
})();
