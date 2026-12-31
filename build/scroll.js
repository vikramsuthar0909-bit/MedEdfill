/* MedEdfill — scroll and interaction layer (vanilla, no dependencies).
   One IntersectionObserver reveals blocks as they enter the viewport, a single
   rAF loop moves the hero glow a few pixels, and small watchers keep the score
   field honest. Everything here is optional: with JavaScript off the page is
   fully visible and static. */
(function () {
  'use strict';

  var doc = document;
  var reduce = false;
  try { reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  /* ---------- 1. reveal on scroll ---------- */
  var TARGETS = [
    '.hero-copy', '.hero-art', '.metrics', '.chips', '.dir-filters', '.showing-bar',
    '.citysec', '.console', '.meter-card', '.tiles', '.stats', '.steps', '.faqs',
    '.share', '.foot',
    '.pg-lead', '.pg-badges', '.pg-kv', '.pg-tw', '.pg-cards', '.pg-side-card',
    '.pg-main > h2', '.pg-foot'
  ];

  var blocks = [];
  TARGETS.forEach(function (sel) {
    var list = doc.querySelectorAll(sel);
    for (var i = 0; i < list.length; i++) blocks.push(list[i]);
  });

  blocks.forEach(function (el, i) {
    el.setAttribute('data-rv', '');
    el.style.setProperty('--rv-i', String(i % 4));
  });

  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('rv-in');
        io.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });

    blocks.forEach(function (el) { io.observe(el); });
  } else {
    blocks.forEach(function (el) { el.classList.add('rv-in'); });
  }

  /* If the observer never fires (old browser, printing, a stalled frame),
     show everything rather than leaving the page blank. */
  setTimeout(function () {
    blocks.forEach(function (el) { el.classList.add('rv-in'); });
  }, 1500);

  /* ---------- 2. hero chart draws itself in ---------- */
  var chart = doc.querySelector('.chart');
  if (chart) {
    if (reduce) chart.classList.add('in');
    else requestAnimationFrame(function () { requestAnimationFrame(function () { chart.classList.add('in'); }); });
  }

  /* ---------- 3. hero glow drift ---------- */
  var glow = doc.querySelector('.hero-art-glow');
  if (glow && !reduce) {
    var ticking = false;
    var move = function () {
      ticking = false;
      if (window.innerWidth < 900) { glow.style.transform = ''; return; }
      var y = Math.min(window.scrollY, 640) * 0.07;
      glow.style.transform = 'translate3d(0,' + y.toFixed(1) + 'px,0)';
    };
    window.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(move);
    }, { passive: true });
  }

  /* ---------- 4. score field: invalid state + shake ---------- */
  var error = doc.getElementById('form-error');
  var score = doc.getElementById('score');
  if (error && score) {
    var box = score.closest('.field') || score.closest('.scorebox');
    var mark = function () {
      if (!box) return;
      var bad = !error.hidden && !!error.textContent;
      box.classList.toggle('invalid', bad);
      if (bad) {
        box.classList.remove('shake');
        void box.offsetWidth;
        box.classList.add('shake');
      }
    };
    new MutationObserver(mark).observe(error, { attributes: true, childList: true, subtree: true });
    mark();
  }

  /* ---------- 5. press feedback on touch devices ---------- */
  if (!reduce) {
    doc.addEventListener('pointerdown', function (e) {
      var t = e.target && e.target.closest ? e.target.closest('.cta,.chip,.preset,.ccard,.tile,.link,.pg-card') : null;
      if (t) t.classList.add('pressed');
    }, { passive: true });
    ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (type) {
      doc.addEventListener(type, function (e) {
        var t = e.target && e.target.closest ? e.target.closest('.pressed') : null;
        if (t) t.classList.remove('pressed');
      }, { passive: true });
    });
  }
  /* ---------- 6. glass bars: turn translucent once the page moves ---------- */
  (function () {
    var bars = [].slice.call(doc.querySelectorAll('.hdr,.nav,.pg-top,.capsule-btn'));
    if (!bars.length) return;
    var on = false;
    var apply = function () {
      var want = (window.scrollY || doc.documentElement.scrollTop || 0) > 6;
      if (want === on) return;
      on = want;
      bars.forEach(function (el) { el.classList.toggle('scrolled', want); });
    };
    var queued = false;
    window.addEventListener('scroll', function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () { queued = false; apply(); });
    }, { passive: true });
    apply();
  })();

  /* ---------- 7. hero follows the pointer with a soft light ---------- */
  (function () {
    var hero = doc.querySelector('.hero');
    if (!hero || reduce) return;
    var set = function (e) {
      var r = hero.getBoundingClientRect();
      hero.style.setProperty('--gx', (((e.clientX - r.left) / r.width) * 100).toFixed(1) + '%');
      hero.style.setProperty('--gy', (((e.clientY - r.top) / r.height) * 100).toFixed(1) + '%');
      hero.classList.add('lit');
    };
    hero.addEventListener('pointermove', set, { passive: true });
    hero.addEventListener('pointerdown', set, { passive: true });
    hero.addEventListener('pointerleave', function () { hero.classList.remove('lit'); }, { passive: true });
  })();
  /* ---------- 8. the directory opens on a shortlist ---------- */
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
