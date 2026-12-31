!function(){"use strict";var e=document,t=!1;try{t=window.matchMedia("(prefers-reduced-motion: reduce)").matches}catch(e){}var r=[];if([".hero-copy",".hero-art",".metrics",".chips",".dir-filters",".showing-bar",".citysec",".console",".meter-card",".tiles",".stats",".steps",".faqs",".share",".foot",".pg-lead",".pg-badges",".pg-kv",".pg-tw",".pg-cards",".pg-side-card",".pg-main > h2",".pg-foot"].forEach(function(t){for(var s=e.querySelectorAll(t),i=0;i<s.length;i++)r.push(s[i])}),r.forEach(function(e,t){e.setAttribute("data-rv",""),e.style.setProperty("--rv-i",String(t%4))}),"IntersectionObserver"in window&&!t){var s=new IntersectionObserver(function(e){e.forEach(function(e){e.isIntersecting&&(e.target.classList.add("rv-in"),s.unobserve(e.target))})},{rootMargin:"0px 0px -6% 0px",threshold:.06});r.forEach(function(e){s.observe(e)})}else r.forEach(function(e){e.classList.add("rv-in")});setTimeout(function(){r.forEach(function(e){e.classList.add("rv-in")})},1500);var i=e.querySelector(".chart");i&&(t?i.classList.add("in"):requestAnimationFrame(function(){requestAnimationFrame(function(){i.classList.add("in")})}));var n=e.querySelector(".hero-art-glow");if(n&&!t){var a=!1,o=function(){if(a=!1,window.innerWidth<900)n.style.transform="";else{var e=.07*Math.min(window.scrollY,640);n.style.transform="translate3d(0,"+e.toFixed(1)+"px,0)"}};window.addEventListener("scroll",function(){a||(a=!0,requestAnimationFrame(o))},{passive:!0})}var c=e.getElementById("form-error"),d=e.getElementById("score");if(c&&d){var l=d.closest(".field")||d.closest(".scorebox"),f=function(){if(l){var e=!c.hidden&&!!c.textContent;l.classList.toggle("invalid",e),e&&(l.classList.remove("shake"),l.offsetWidth,l.classList.add("shake"))}};new MutationObserver(f).observe(c,{attributes:!0,childList:!0,subtree:!0}),f()}t||(e.addEventListener("pointerdown",function(e){var t=e.target&&e.target.closest?e.target.closest(".cta,.chip,.preset,.ccard,.tile,.link,.pg-card"):null;t&&t.classList.add("pressed")},{passive:!0}),["pointerup","pointercancel","pointerleave"].forEach(function(t){e.addEventListener(t,function(e){var t=e.target&&e.target.closest?e.target.closest(".pressed"):null;t&&t.classList.remove("pressed")},{passive:!0})}))}()  /* ---------- 6. glass bars: turn translucent once the page moves ---------- */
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

;