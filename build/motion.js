/* MedEdfill — Living Flow motion layer (vanilla, no dependencies)
   Ambient luminous glow under the glass, tap ripple, elastic press,
   and the floating capsule that morphs into a detail card. */
(function () {
  var reduce = false;
  try { reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  var SEL = '.card,.ccard,.ncard,.tile,.link,.stat,.metric,.toggle,.console,' +
            '.meter-card,.hero-card,.capsule,.pg-side-card,.pg-card,.pg-tw,.pg-kv,' +
            '.pg-callout,.hdr-in,.nav';

  /* ---------- 1. cursor-tracked ambient glow ---------- */
  var hot = null, frame = 0, px = 0, py = 0;
  function paint() {
    frame = 0;
    if (!hot) return;
    var r = hot.getBoundingClientRect();
    hot.style.setProperty('--mx', (px - r.left) + 'px');
    hot.style.setProperty('--my', (py - r.top) + 'px');
    hot.classList.add('lg-hot');
  }
  if (!reduce) {
    document.addEventListener('pointermove', function (e) {
      px = e.clientX; py = e.clientY;
      var t = e.target && e.target.closest ? e.target.closest(SEL) : null;
      /* script.js already drives .glass-track cards on the directory */
      if (t && t.classList.contains('glass-track')) t = null;
      if (t !== hot) {
        if (hot) hot.classList.remove('lg-hot');
        hot = t;
      }
      if (t && !frame) frame = requestAnimationFrame(paint);
    }, { passive: true });

    document.addEventListener('pointerleave', function () {
      if (hot) hot.classList.remove('lg-hot');
      hot = null;
    }, { passive: true });
  }

  /* ---------- 2. tap / click light ripple ---------- */
  function ripple(el, x, y) {
    if (reduce) return;
    var r = el.getBoundingClientRect();
    var d = Math.max(r.width, r.height) * 1.9;
    var s = document.createElement('span');
    s.className = 'lg-ripple';
    s.style.width = s.style.height = d + 'px';
    s.style.left = (x - r.left - d / 2) + 'px';
    s.style.top = (y - r.top - d / 2) + 'px';
    el.appendChild(s);
    setTimeout(function () { if (s.parentNode) s.parentNode.removeChild(s); }, 800);
  }

  document.addEventListener('pointerdown', function (e) {
    var t = e.target && e.target.closest ? e.target.closest(SEL + ',.cta,.chip,.pg-side-cta') : null;
    if (!t) return;
    var cs = window.getComputedStyle(t);
    /* never turn a horizontal scroller (the wide cut-off tables) into a
       clipping box, and never re-parent a ripple into one */
    if (cs.overflowX === 'auto' || cs.overflowX === 'scroll') return;
    if (cs.overflowX === 'visible' && cs.overflowY === 'visible') t.style.overflow = 'hidden';
    if (cs.position === 'static') t.style.position = 'relative';
    ripple(t, e.clientX, e.clientY);
  }, { passive: true });

  /* ---------- 3. the morphing capsule ---------- */
  var cap = document.getElementById('lg-capsule');
  if (cap) {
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
  }
})();
