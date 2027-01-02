/* MedEdfill — liquid glass dock capsule.
   Moves the active capsule between tabs on a spring and stretches it with its
   own velocity while it travels, then lets it settle. Respects reduced motion
   by snapping, and keeps the capsule aligned on resize. */
(function () {
  'use strict';
  var nav = document.getElementById('nav');
  if (!nav) return;
  var ind = nav.querySelector('.ind');
  if (!ind) return;
  var btns = Array.prototype.slice.call(nav.querySelectorAll('button[role="tab"]'));
  if (!btns.length) return;

  var reduce = false;
  try { reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  var cur = { x: 0, w: 0, vx: 0, vw: 0 };
  var target = { x: 0, w: 0 };
  var raf = 0;
  var last = 0;

  function measure() {
    var b = nav.querySelector('[aria-selected="true"]') || btns[0];
    if (!b) return;
    target.w = b.offsetWidth;
    target.x = b.offsetLeft + b.offsetWidth / 2;
  }

  function paint() {
    ind.style.left = '0px';
    ind.style.width = cur.w.toFixed(2) + 'px';
    ind.style.transform = 'translate3d(' + (cur.x - cur.w / 2).toFixed(2) + 'px,0,0)';
  }

  function snap() {
    measure();
    cur.x = target.x; cur.w = target.w; cur.vx = 0; cur.vw = 0;
    paint();
  }

  function tick(now) {
    raf = 0;
    var dt = Math.min(0.032, Math.max(0.008, (now - last) / 1000 || 0.016));
    last = now;
    /* centre: a slightly under-damped spring, so it overshoots a hair and lands */
    var k = 300, c = 24;
    cur.vx += ((target.x - cur.x) * k - cur.vx * c) * dt;
    cur.x += cur.vx * dt;
    /* width: stretches along the direction of travel, then settles to the tab */
    var stretch = Math.min(30, Math.abs(cur.vx) * 0.035);
    var wantW = target.w + stretch;
    cur.vw += ((wantW - cur.w) * 380 - cur.vw * 28) * dt;
    cur.w += cur.vw * dt;
    paint();
    if (Math.abs(target.x - cur.x) < 0.3 && Math.abs(cur.vx) < 2 &&
        Math.abs(wantW - cur.w) < 0.3 && Math.abs(cur.vw) < 2) {
      cur.x = target.x; cur.w = target.w; cur.vx = 0; cur.vw = 0;
      paint();
      return;
    }
    raf = requestAnimationFrame(tick);
  }

  function go(animate) {
    measure();
    if (!animate || reduce) { snap(); return; }
    paint();
    if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); }
  }

  var mo = new MutationObserver(function (muts) {
    for (var i = 0; i < muts.length; i++) {
      if (muts[i].attributeName === 'aria-selected') { go(true); break; }
    }
  });
  btns.forEach(function (b) { mo.observe(b, { attributes: true, attributeFilter: ['aria-selected'] }); });
  window.addEventListener('resize', function () { go(false); });
  if (document.readyState === 'loading') window.addEventListener('DOMContentLoaded', snap);
  else snap();
})();
