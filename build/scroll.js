/* MedEdfill — small interaction helpers (vanilla, no dependencies).
   Score field validation, the "browse all colleges" toggle, and the sticky
   header state. Everything here is optional: with JavaScript off the page is
   complete and static. */
(function () {
  'use strict';
  var doc = document;

  /* ---------- score field: invalid state ---------- */
  var error = doc.getElementById('form-error');
  var score = doc.getElementById('score');
  if (error && score) {
    var box = score.closest('.field') || score.closest('.scorebox');
    var mark = function () {
      if (!box) return;
      var bad = !error.hidden && !!error.textContent;
      box.classList.toggle('invalid', bad);
    };
    new MutationObserver(mark).observe(error, { attributes: true, childList: true, subtree: true });
    mark();
  }

  /* ---------- header hairline state ---------- */
  var hdr = doc.getElementById('hdr');
  if (hdr) {
    var apply = function () {
      hdr.classList.toggle('scrolled', (window.scrollY || doc.documentElement.scrollTop || 0) > 6);
    };
    window.addEventListener('scroll', apply, { passive: true });
    apply();
  }

  /* ---------- the directory opens on a shortlist ---------- */
  (function () {
    var list = doc.getElementById('clist');
    if (!list) return;
    var bar = doc.createElement('div');
    bar.className = 'clist-more';
    var btn = doc.createElement('button');
    btn.type = 'button';
    btn.textContent = 'Browse all colleges';
    bar.appendChild(btn);
    list.parentNode.insertBefore(bar, list.nextSibling);

    var sync = function () {
      var total = list.children.length;
      var open = doc.body.classList.contains('list-open');
      btn.hidden = total <= 12;
      btn.textContent = open ? 'Show fewer' : 'Browse all ' + total + ' colleges';
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      var showing = doc.getElementById('c-showing');
      if (showing && total > 12) {
        showing.textContent = open
          ? 'Showing all ' + total + ' colleges'
          : 'Showing the first 12 of ' + total + ' colleges';
      }
    };

    btn.addEventListener('click', function () {
      var open = doc.body.classList.toggle('list-open');
      if (!open) {
        var top = list.getBoundingClientRect().top + window.scrollY - 90;
        window.scrollTo({ top: top });
      }
      sync();
    });

    new MutationObserver(sync).observe(list, { childList: true });
    sync();
  })();
})();
