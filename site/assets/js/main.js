/* dr Natalija Đurić — interactions */
(function () {
  'use strict';

  /* ---------- Theme ---------- */
  var root = document.documentElement;
  function applyTheme(t) {
    root.setAttribute('data-theme', t);
    try { localStorage.setItem('nd-theme', t); } catch (e) {}
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute('content', t === 'dark' ? '#0F1626' : '#FAFAFB');
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.theme-btn');
    if (!b) return;
    applyTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
  });

  /* ---------- Header scroll state ---------- */
  var header = document.querySelector('.site-header');
  var toTop = document.querySelector('.totop');
  var progress = document.querySelector('.progress');
  var buybar = document.querySelector('.buybar');
  var buybarTrigger = document.querySelector('[data-buybar-after]');

  function onScroll() {
    var y = window.scrollY || window.pageYOffset;
    if (header) header.classList.toggle('scrolled', y > 24);
    if (toTop) toTop.classList.toggle('show', y > 600);

    if (progress) {
      var doc = document.documentElement;
      var h = doc.scrollHeight - doc.clientHeight;
      progress.style.width = (h > 0 ? (y / h) * 100 : 0) + '%';
    }
    if (buybar && buybarTrigger) {
      var r = buybarTrigger.getBoundingClientRect();
      var footer = document.querySelector('.site-footer');
      var nearFooter = footer && footer.getBoundingClientRect().top < window.innerHeight - 60;
      buybar.classList.toggle('show', r.bottom < 0 && !nearFooter);
    }
  }
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () { onScroll(); ticking = false; });
  }, { passive: true });
  onScroll();

  if (toTop) toTop.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  /* ---------- Mobile drawer ---------- */
  var drawer = document.querySelector('.drawer');
  var burger = document.querySelector('.burger');
  function closeDrawer() {
    if (!drawer) return;
    drawer.classList.remove('open');
    document.body.classList.remove('no-scroll');
    if (burger) burger.setAttribute('aria-expanded', 'false');
  }
  if (burger && drawer) {
    burger.addEventListener('click', function () {
      var open = drawer.classList.toggle('open');
      document.body.classList.toggle('no-scroll', open);
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open) {
        drawer.querySelectorAll('.d-link').forEach(function (a, i) {
          a.style.animationDelay = (60 + i * 55) + 'ms';
        });
      }
    });
    drawer.addEventListener('click', function (e) {
      if (e.target.closest('a')) closeDrawer();
    });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeDrawer();
  });

  /* ---------- Reveal on scroll ---------- */
  var revealEls = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && revealEls.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -6% 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('in'); });
  }

  /* auto-stagger children of [data-stagger] */
  document.querySelectorAll('[data-stagger]').forEach(function (group) {
    var step = parseInt(group.getAttribute('data-stagger'), 10) || 90;
    Array.prototype.forEach.call(group.children, function (child, i) {
      if (child.hasAttribute('data-reveal') && !child.style.getPropertyValue('--d')) {
        child.style.setProperty('--d', (i * step) + 'ms');
      }
    });
  });

  /* ---------- Accordion ---------- */
  document.addEventListener('click', function (e) {
    var q = e.target.closest('.acc-q');
    if (!q) return;
    var item = q.parentElement;
    var group = item.parentElement;
    var isOpen = item.classList.contains('open');
    if (group.hasAttribute('data-single')) {
      group.querySelectorAll('.acc-item.open').forEach(function (o) {
        o.classList.remove('open');
        var ob = o.querySelector('.acc-q');
        if (ob) ob.setAttribute('aria-expanded', 'false');
      });
    }
    item.classList.toggle('open', !isOpen);
    q.setAttribute('aria-expanded', String(!isOpen));
  });

  /* ---------- Copy to clipboard ---------- */
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-copy]');
    if (!btn) return;
    var txt = btn.getAttribute('data-copy');
    var label = btn.querySelector('.copy-label');
    var done = function () {
      btn.classList.add('done');
      if (label) { var old = label.textContent; label.textContent = 'Kopirano!'; setTimeout(function () { label.textContent = old; btn.classList.remove('done'); }, 1800); }
      else setTimeout(function () { btn.classList.remove('done'); }, 1800);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(done).catch(function () {});
    } else {
      var ta = document.createElement('textarea');
      ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); done(); } catch (err) {}
      document.body.removeChild(ta);
    }
  });

  /* ---------- Count-up numbers ---------- */
  var counters = document.querySelectorAll('[data-count]');
  if ('IntersectionObserver' in window && counters.length) {
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        cio.unobserve(el);
        var target = parseFloat(el.getAttribute('data-count'));
        var suffix = el.getAttribute('data-suffix') || '';
        var dur = 1300, t0 = null;
        function tick(ts) {
          if (!t0) t0 = ts;
          var p = Math.min((ts - t0) / dur, 1);
          var eased = 1 - Math.pow(1 - p, 3);
          el.textContent = Math.round(target * eased) + suffix;
          if (p < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
      });
    }, { threshold: 0.5 });
    counters.forEach(function (el) { cio.observe(el); });
  }

  /* ---------- Year ---------- */
  document.querySelectorAll('[data-year]').forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });

  /* ---------- Filter (data-filter-scope / data-filter / data-tags) ---------- */
  document.querySelectorAll('[data-filter-scope]').forEach(function (scope) {
    var param = scope.getAttribute('data-filter-param');
    var btns = scope.querySelectorAll('[data-filter]');
    var items = scope.querySelectorAll('[data-tags]');
    var count = scope.querySelector('[data-filter-count]');
    function word(n) {
      var d = n % 10, h = n % 100;
      if (d === 1 && h !== 11) return 'tekst';
      if (d >= 2 && d <= 4 && (h < 12 || h > 14)) return 'teksta';
      return 'tekstova';
    }
    function apply(val, push) {
      var valid = false;
      btns.forEach(function (b) { if (b.getAttribute('data-filter') === val) valid = true; });
      if (!valid) val = '';
      btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-filter') === val ? 'true' : 'false'); });
      var n = 0;
      items.forEach(function (it) {
        var show = !val || (' ' + it.getAttribute('data-tags') + ' ').indexOf(' ' + val + ' ') > -1;
        it.hidden = !show;
        if (show) { n++; it.classList.add('in'); }
      });
      if (count) count.textContent = n + ' ' + word(n);
      if (push && param && window.history && history.replaceState) {
        try {
          var u = new URL(location.href);
          if (val) u.searchParams.set(param, val); else u.searchParams.delete(param);
          history.replaceState(null, '', u.pathname + u.search + u.hash);
        } catch (e) {}
      }
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () { apply(b.getAttribute('data-filter'), true); });
    });
    var init = '';
    if (param) { try { init = new URLSearchParams(location.search).get(param) || ''; } catch (e) {} }
    apply(init, false);
  });

  /* ---------- Async form (data-async-form, data-form-success, data-form-error) ----------
     Šalje formu (Web3Forms) bez napuštanja stranice. Odgovor je JSON {success: true|false}.
     Bez JS-a forma se šalje običnim POST-om na adresu iz action. */
  document.querySelectorAll('form[data-async-form]').forEach(function (form) {
    var wrap = form.parentNode;
    var ok = wrap.querySelector('[data-form-success]');
    var err = form.querySelector('[data-form-error]');
    var btn = form.querySelector('[type="submit"]');
    form.addEventListener('submit', function (e) {
      if (!window.fetch || !window.FormData) return;
      e.preventDefault();
      if (err) err.hidden = true;
      if (btn) btn.disabled = true;
      fetch(form.getAttribute('action'), {
        method: 'POST',
        headers: { 'Accept': 'application/json' },
        body: new FormData(form)
      }).then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) {
          if (!r.ok || j.success === false) throw new Error(r.status);
        });
      }).then(function () {
        form.reset();
        form.hidden = true;
        if (ok) { ok.hidden = false; ok.focus(); }
      }).catch(function () {
        if (err) err.hidden = false;
      }).then(function () {
        if (btn) btn.disabled = false;
      });
    });
  });

  /* ---------- Share ---------- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-share]');
    if (!b) return;
    if (navigator.share) {
      navigator.share({ title: document.title, url: location.href }).catch(function () {});
    } else {
      b.setAttribute('data-copy', location.href);
      b.click();
    }
  });
})();
