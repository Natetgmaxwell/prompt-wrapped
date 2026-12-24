/* Prompt Wrapped 2026 — interaction + chart engine (no deps, ES2020, file:// safe)
 * Global: window.Wrapped. Styled by CSS vars: --bg --fg --accent --accent2 --muted (dark defaults).
 */
(function (global) {
  'use strict';
  var VERSION = '1.0.0';
  var DEF = { bg: '#0a0a0b', fg: '#f1ece2', accent: '#d6ff3f', accent2: '#ff5a30', muted: '#8a8a85' };
  var PAL = ['var(--accent)', 'var(--accent2)', '#7c8cff', 'var(--muted)', '#3ddc97', '#ffd166'];
  var NS = 'http://www.w3.org/2000/svg';
  var DAY = 86400000;
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var FFD = 'ui-sans-serif, system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif';
  var uidc = 0;

  /* ---------- CSS defaults (design can override; vars stay unset so design wins) ---------- */
  var CSS = [
    '.w-deck{height:100dvh;overflow-y:auto;scroll-snap-type:y mandatory;scroll-behavior:smooth;-webkit-overflow-scrolling:touch}',
    '.w-deck .slide{scroll-snap-align:start}',
    '[data-reveal]{opacity:0;transform:translateY(18px);transition:opacity .6s cubic-bezier(.2,.7,.2,1),transform .6s cubic-bezier(.2,.7,.2,1);transition-delay:calc(var(--i,0)*70ms)}',
    '[data-reveal].w-in{opacity:1;transform:none}',
    '[data-paused="true"] *,[data-paused="true"]{animation-play-state:paused!important}',
    '.w-typing::after{content:"";display:inline-block;width:.5ch;height:1em;background:var(--accent,#d6ff3f);margin-left:.08em;vertical-align:-.12em;animation:w-blink 1s steps(1) infinite}',
    '@keyframes w-blink{50%{opacity:0}}',
    '@keyframes w-fade{from{opacity:0}}',
    '@keyframes w-rise{from{opacity:0;transform:translateY(10px)}}',
    '@keyframes w-bob{50%{margin-bottom:6px}}',
    '.w-hm-cell{animation:w-fade .4s both}',
    '.w-rail{position:fixed;right:18px;top:50%;transform:translateY(-50%);z-index:60;display:flex;flex-direction:column;align-items:flex-end;gap:6px;font:600 10px/1.2 ui-sans-serif,system-ui,-apple-system,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--muted,#8a8a85);pointer-events:none}',
    '.w-rail>*{pointer-events:auto}',
    '.w-rail-label{color:var(--fg,#f1ece2);text-align:right;max-width:170px;text-shadow:0 1px 6px rgba(0,0,0,.6);margin-bottom:4px}',
    '.w-rail-dots{display:flex;flex-direction:column;align-items:flex-end;gap:7px}',
    '.w-rail-dot{appearance:none;border:0;padding:0;margin:0;width:7px;height:7px;border-radius:99px;background:var(--muted,#8a8a85);opacity:.45;cursor:pointer;transition:all .35s cubic-bezier(.2,.7,.2,1)}',
    '.w-rail-dot:hover{opacity:.9}',
    '.w-rail-dot[aria-current="step"]{opacity:1;background:var(--accent,#d6ff3f);height:22px}',
    '.w-next{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:60;appearance:none;border:0;background:var(--accent,#d6ff3f);color:var(--bg,#0a0a0b);width:34px;height:34px;border-radius:99px;cursor:pointer;display:grid;place-items:center;transition:opacity .3s,transform .3s;animation:w-bob 1.8s ease-in-out infinite}',
    '.w-next[hidden]{display:none}',
    '.w-next:hover{transform:translateX(-50%) scale(1.08)}',
    '.w-tip{position:absolute;left:0;top:0;z-index:20;pointer-events:none;background:var(--fg,#f1ece2);color:var(--bg,#0a0a0b);font:600 11px/1.35 ui-sans-serif,system-ui,-apple-system,sans-serif;padding:6px 9px;border-radius:7px;white-space:nowrap;opacity:0;transition:opacity .12s;box-shadow:0 6px 24px rgba(0,0,0,.35);max-width:260px}',
    '.w-tip.w-show{opacity:1}',
    '.w-tip small{display:block;font-weight:500;opacity:.65;font-size:10.5px}',
    '.w-chart{position:relative}',
    '.w-chart svg{display:block;width:100%;height:auto;overflow:visible}',
    '.w-chart text{font-family:inherit}',
    '.w-cloud text{cursor:default;transition:fill .2s}',
    '.w-cloud text:hover{fill:var(--accent2,#ff5a30)!important}',
    '.w-legend{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:8px;font:500 11px/1.3 ui-sans-serif,system-ui,sans-serif;color:var(--muted,#8a8a85)}',
    '.w-legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:-1px}',
    '.w-sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap;margin:-1px;padding:0;border:0}',
    '.w-share-overlay{position:fixed;inset:0;z-index:200;display:flex;align-items:center;justify-content:center;background:rgba(4,4,6,.86);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);padding:18px;font-family:ui-sans-serif,system-ui,-apple-system,sans-serif;color:var(--fg,#f1ece2)}',
    '.w-share-box{display:flex;flex-direction:column;align-items:center;gap:14px;max-height:100%}',
    '.w-share-box canvas{display:block;height:min(80vh,1150px);max-width:92vw;width:auto;border-radius:14px;box-shadow:0 30px 90px rgba(0,0,0,.65)}',
    '.w-share-actions{display:flex;gap:10px;align-items:center}',
    '.w-btn{appearance:none;border:0;cursor:pointer;padding:11px 20px;border-radius:99px;font:inherit;font-weight:700;font-size:13px;letter-spacing:.02em}',
    '.w-btn[disabled]{opacity:.6;cursor:default}',
    '.w-btn-p{background:var(--accent,#d6ff3f);color:var(--bg,#0a0a0b)}',
    '.w-btn-s{background:transparent;color:var(--fg,#f1ece2);box-shadow:inset 0 0 0 1px rgba(255,255,255,.22)}',
    '@media(max-width:720px){.w-rail{top:auto;bottom:12px;right:auto;left:50%;transform:translateX(-50%);align-items:center}.w-rail-label{text-align:center;margin-bottom:2px}.w-rail-dots{flex-direction:row;align-items:center}.w-rail-dot[aria-current="step"]{width:22px;height:7px}.w-next{bottom:62px}}',
    '@media(prefers-reduced-motion:reduce){.w-deck{scroll-behavior:auto}[data-reveal]{transition:none!important;transform:none!important;opacity:1!important}.w-next{animation:none}.w-typing::after{animation:none}.w-hm-cell,.w-cloud text{animation:none!important}}'
  ].join('\n');

  function injectCSS() {
    if (document.getElementById('wrapped-engine-css')) return;
    var st = document.createElement('style');
    st.id = 'wrapped-engine-css'; st.textContent = CSS;
    var head = document.head || document.documentElement;
    head.insertBefore(st, head.firstChild);
  }

  /* ---------- small utils ---------- */
  var reduceMQ = (typeof matchMedia === 'function') ? matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function reduced() { return !!reduceMQ.matches; }
  function elOf(x) { return typeof x === 'string' ? document.querySelector(x) : (x && x.nodeType === 1 ? x : null); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]; }); }
  function fmtNum(n) { n = +n || 0; return (Math.abs(n % 1) > 1e-9 ? n.toFixed(1) : Math.round(n)).toLocaleString('en-AU'); }
  function r2(n) { return Math.round(n * 100) / 100; }
  function iso2ms(s) { var p = String(s).split('-').map(Number); return Date.UTC(p[0], (p[1] || 1) - 1, p[2] || 1); }
  function ms2iso(ms) { return new Date(ms).toISOString().slice(0, 10); }
  function fmtDay(ms) { var d = new Date(ms); return d.getUTCDate() + ' ' + MON[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); }
  function fmtYM(ym) { var p = String(ym).split('-'); return (MON[(+p[1]) - 1] || p[1]) + ' ' + p[0]; }
  function mulberry32(a) {
    a = a >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hashStr(s) { s = String(s); var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function easeOutExpo(t) { return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t); }
  function easeOutCubic(t) { return 1 - Math.pow(1 - t, 3); }
  function niceMax(v) {
    if (!(v > 0)) return 1;
    var p = Math.pow(10, Math.floor(Math.log10(v))), n = v / p;
    var m = n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10;
    return m * p;
  }
  function cssVars(el) {
    var cs = getComputedStyle(el || document.documentElement), o = {};
    for (var k in DEF) { var v = cs.getPropertyValue('--' + k).trim(); o[k] = v || DEF[k]; }
    return o;
  }
  function sv(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    if (attrs) for (var k in attrs) { if (attrs[k] != null && attrs[k] !== false) n.setAttribute(k, attrs[k]); }
    if (parent) parent.appendChild(n);
    return n;
  }
  function txt(parent, x, y, s, attrs) {
    var a = { x: x, y: y };
    if (attrs) for (var k in attrs) a[k] = attrs[k];
    var t = sv('text', a); t.textContent = s; parent.appendChild(t); return t;
  }
  function emptyMsg(svg, W, H, msg) { txt(svg, W / 2, H / 2, msg || 'No data', { 'font-size': 12, 'text-anchor': 'middle', fill: 'var(--muted)' }); }
  function FF(el) { return (el && getComputedStyle(el).fontFamily) || FFD; }
  var MC = null;
  function mctx() { if (!MC) MC = document.createElement('canvas').getContext('2d'); return MC; }
  function textW(s, font) { var c = mctx(); c.font = font; return c.measureText(s).width; }
  function fit(s, maxW, font) {
    s = String(s);
    if (textW(s, font) <= maxW) return s;
    var lo = 0, hi = s.length;
    while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (textW(s.slice(0, mid) + '…', font) <= maxW) lo = mid; else hi = mid - 1; }
    return s.slice(0, lo).trimEnd() + '…';
  }
  function smoothPath(p) {
    if (p.length === 1) return 'M' + r2(p[0][0]) + ',' + r2(p[0][1]);
    var d = 'M' + r2(p[0][0]) + ',' + r2(p[0][1]);
    for (var i = 0; i < p.length - 1; i++) {
      var p0 = p[i - 1] || p[i], p1 = p[i], p2 = p[i + 1], p3 = p[i + 2] || p2;
      d += ' C' + r2(p1[0] + (p2[0] - p0[0]) / 6) + ',' + r2(p1[1] + (p2[1] - p0[1]) / 6) + ' ' +
        r2(p2[0] - (p3[0] - p1[0]) / 6) + ',' + r2(p2[1] - (p3[1] - p1[1]) / 6) + ' ' + r2(p2[0]) + ',' + r2(p2[1]);
    }
    return d;
  }
  function pol(cx, cy, r, a) { return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; }
  function wedgePath(cx, cy, r0, r1, a0, a1, pad) {
    a0 += pad; a1 -= pad;
    var A = pol(cx, cy, r1, a0), B = pol(cx, cy, r1, a1), C = pol(cx, cy, r0, a1), D = pol(cx, cy, r0, a0);
    var la = (a1 - a0) > Math.PI ? 1 : 0;
    return 'M' + r2(D[0]) + ',' + r2(D[1]) + ' L' + r2(A[0]) + ',' + r2(A[1]) +
      ' A' + r2(r1) + ',' + r2(r1) + ' 0 ' + la + ' 1 ' + r2(B[0]) + ',' + r2(B[1]) +
      ' L' + r2(C[0]) + ',' + r2(C[1]) + ' A' + r2(r0) + ',' + r2(r0) + ' 0 ' + la + ' 0 ' + r2(D[0]) + ',' + r2(D[1]) + ' Z';
  }

  /* ---------- tooltip + chart mount ---------- */
  function tipShow(tip, el, html, x, y) {
    tip.innerHTML = html; tip.classList.add('w-show');
    var tw = tip.offsetWidth, th = tip.offsetHeight, cw = el.clientWidth;
    var px = Math.max(tw / 2 + 4, Math.min(Math.max(cw, tw + 8) - tw / 2 - 4, x));
    tip.style.left = px + 'px';
    tip.style.top = Math.max(th + 8, y - 10) + 'px';
  }
  function tipHide(tip) { tip.classList.remove('w-show'); }

  /* Shared responsive SVG mount: redraws on width change, exposes anim + slide-enter replay. */
  function chartBase(el, opts) {
    el = elOf(el);
    if (!el) { console.warn('[Wrapped] chart: element not found'); return null; }
    if (el.__wObs) { try { el.__wObs.disconnect(); } catch (e) { } el.__wObs = null; }
    if (el.__wEnter) { try { el.__wEnter(); } catch (e) { } el.__wEnter = null; }
    el.classList.add('w-chart');
    el.innerHTML = '';
    if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
    var tip = document.createElement('div'); tip.className = 'w-tip'; el.appendChild(tip);
    var svgEl = null, anim = null, lastW = 0, raf = 0;
    function render() {
      var w = Math.round(el.clientWidth || el.getBoundingClientRect().width || 0);
      if (w < 60) return;
      lastW = w;
      Array.prototype.slice.call(el.children).forEach(function (n) { if (n !== tip) n.remove(); });
      svgEl = null; anim = null;
      var out = opts.draw(w, el, tip);
      if (!out || !out.svg) return;
      svgEl = out.svg; anim = out.anim || null;
      el.insertBefore(svgEl, tip);
      var a = anim;
      if (a) requestAnimationFrame(function () { if (anim === a) a(); });
    }
    render();
    var ro = new ResizeObserver(function () {
      var w = Math.round(el.clientWidth);
      if (Math.abs(w - lastW) > 4) { cancelAnimationFrame(raf); raf = requestAnimationFrame(render); }
    });
    ro.observe(el); el.__wObs = ro;
    var slide = el.closest ? el.closest('.slide') : null;
    if (slide) {
      var onEnter = function () { if (anim) anim(); };
      slide.addEventListener('wrapped:enter', onEnter);
      el.__wEnter = function () { slide.removeEventListener('wrapped:enter', onEnter); };
    }
    return { el: el, redraw: render, destroy: function () { ro.disconnect(); if (el.__wEnter) el.__wEnter(); } };
  }

  /* ============================================================
   * 1. REVEAL SYSTEM
   * ============================================================ */
  function fmtCount(v, dec, pre, suf) {
    var s;
    if (dec > 0) {
      s = v.toFixed(dec);
      var parts = s.split('.');
      s = (+parts[0]).toLocaleString('en-AU') + '.' + parts[1];
    } else s = Math.round(v).toLocaleString('en-AU');
    return pre + s + suf;
  }
  function runCount(el) {
    if (el.__wCountVal == null) {
      var a = (el.dataset.countup || '').trim();
      var v = a !== '' && isFinite(parseFloat(a)) ? parseFloat(a) : parseFloat(el.textContent.replace(/[^0-9.\-]/g, ''));
      el.__wCountVal = isFinite(v) ? v : 0;
    }
    var val = el.__wCountVal;
    var dec = Math.max(0, parseInt(el.dataset.decimals || '0', 10));
    var pre = el.dataset.prefix || '', suf = el.dataset.suffix || '';
    var dur = parseInt(el.dataset.duration || '1200', 10);
    var delay = +el.dataset.delay || 0;
    if (el.__wcRaf) cancelAnimationFrame(el.__wcRaf);
    if (reduced() || !(dur > 0)) { el.textContent = fmtCount(val, dec, pre, suf); return; }
    var t0 = performance.now() + delay;
    el.textContent = fmtCount(0, dec, pre, suf);
    var tick = function (now) {
      var t = Math.min(1, Math.max(0, (now - t0) / dur));
      el.textContent = fmtCount(val * easeOutExpo(t), dec, pre, suf);
      if (t < 1) el.__wcRaf = requestAnimationFrame(tick);
      else { el.__wcRaf = 0; el.textContent = fmtCount(val, dec, pre, suf); }
    };
    el.__wcRaf = requestAnimationFrame(tick);
  }
  function runTyped(el) {
    if (el.__wSrc == null) {
      var d = el.dataset.typed || '';
      el.__wSrc = el.dataset.text || (d && d !== 'true' ? d : el.textContent.trim());
    }
    var src = el.__wSrc;
    el.setAttribute('aria-label', src);
    if (el.__wTypRaf) cancelAnimationFrame(el.__wTypRaf);
    if (reduced()) { el.textContent = src; el.classList.remove('w-typing'); return; }
    var ms = Math.max(4, parseInt(el.dataset.speed || '24', 10));
    var start = performance.now() + (+el.dataset.delay || 0);
    var lastN = -1;
    el.textContent = ''; el.classList.add('w-typing');
    var tick = function (now) {
      var n = Math.min(src.length, Math.max(0, Math.floor((now - start) / ms)));
      if (n !== lastN) { lastN = n; el.textContent = src.slice(0, n); }
      if (n < src.length) el.__wTypRaf = requestAnimationFrame(tick);
      else { el.classList.remove('w-typing'); el.__wTypRaf = 0; }
    };
    el.__wTypRaf = requestAnimationFrame(tick);
  }
  function allIn(root, sel) {
    var out = [];
    if (root.matches && root.matches(sel)) out.push(root);
    return out.concat(Array.prototype.slice.call(root.querySelectorAll(sel)));
  }
  /* Reset and replay reveal/countup/typed inside root (slide activation or standalone). */
  function playReveal(root) {
    if (!root) return;
    var rev = allIn(root, '[data-reveal]');
    rev.forEach(function (el, i) {
      if (!el.style.getPropertyValue('--i')) el.style.setProperty('--i', i);
      el.classList.remove('w-in');
    });
    if (rev.length) {
      if (reduced()) rev.forEach(function (el) { el.classList.add('w-in'); });
      else {
        void root.offsetWidth;
        requestAnimationFrame(function () { rev.forEach(function (el) { el.classList.add('w-in'); }); });
      }
    }
    allIn(root, '[data-countup]').forEach(runCount);
    allIn(root, '[data-typed]').forEach(runTyped);
  }

  /* ============================================================
   * 2. DECK CONTROLLER
   * ============================================================ */
  function pretty(s) { return String(s).replace(/^\/+/, '').replace(/[-_]+/g, ' ').replace(/\b\w/g, function (c) { return c.toUpperCase(); }); }

  function deck(opts) {
    opts = opts || {};
    var root = elOf(opts.root) || document.querySelector('[data-deck]') || document.querySelector('.deck');
    if (!root) { console.warn('[Wrapped] deck: root not found'); return null; }
    if (root.__wDeck) { try { root.__wDeck.destroy(); } catch (e) { } }
    root.classList.add('w-deck');
    var slides = Array.prototype.slice.call(root.querySelectorAll(':scope > .slide'));
    if (!slides.length) slides = Array.prototype.slice.call(root.querySelectorAll('.slide'));
    if (!slides.length) { console.warn('[Wrapped] deck: no .slide children'); return null; }
    var chapters = slides.map(function (s, i) {
      var slug = (s.dataset.chapter || ('slide-' + (i + 1))).trim();
      return { slug: slug, name: s.dataset.title || pretty(slug) };
    });
    var dots = [], rail = null, labelEl = null, hint = null;

    function goTo(target, o) {
      o = o || {};
      var i = typeof target === 'number' ? target : chapters.findIndex(function (c) { return c.slug === String(target).replace(/^#\/?/, ''); });
      if (i < 0) { var n = parseInt(target, 10); if (!isNaN(n)) i = n - 1; }
      if (i < 0) i = 0;
      i = Math.min(slides.length - 1, Math.max(0, i));
      var smooth = o.smooth !== false && !reduced();
      lockUntil = performance.now() + (smooth ? 780 : 120);
      slides[i].scrollIntoView({ behavior: smooth ? 'smooth' : 'auto', block: 'start' });
      setActive(i);
      clearTimeout(goTimer);
      goTimer = setTimeout(function () { lockUntil = 0; recompute(); }, smooth ? 830 : 150);
    }
    function next() { goTo(cur + 1); }
    function prev() { goTo(cur - 1); }

    if (opts.rail !== false) {
      rail = document.createElement('nav'); rail.className = 'w-rail'; rail.setAttribute('aria-label', 'Chapters');
      labelEl = document.createElement('div'); labelEl.className = 'w-rail-label';
      var dw = document.createElement('div'); dw.className = 'w-rail-dots';
      rail.appendChild(labelEl); rail.appendChild(dw);
      chapters.forEach(function (c, i) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'w-rail-dot';
        b.setAttribute('aria-label', (i + 1) + '. ' + c.name); b.title = c.name;
        b.addEventListener('click', function () { goTo(i); });
        dw.appendChild(b); dots.push(b);
      });
      document.body.appendChild(rail);
    }
    if (opts.hint !== false) {
      hint = document.createElement('button'); hint.type = 'button'; hint.className = 'w-next';
      hint.setAttribute('aria-label', 'Next chapter');
      hint.innerHTML = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6l5 5 5-5"/></svg>';
      hint.addEventListener('click', next);
      document.body.appendChild(hint);
    }

    var cur = -1, lockUntil = 0, alive = true, recomputeT = 0, goTimer = 0;
    var ratios = new Map();
    slides.forEach(function (s) { s.setAttribute('data-paused', 'true'); s.classList.remove('w-active'); });

    function writeHash(h) {
      if (location.hash === h) return;
      try {
        var first = chapters[0] && chapters[0].slug;
        var target = h;
        if (h === '#/cover' || (first && h === '#/' + first)) target = location.pathname + location.search;
        history.replaceState(null, '', target);
      }
      catch (e) { try { location.hash = h; } catch (e2) { } }
    }
    function fire(el, name, detail) { try { el.dispatchEvent(new CustomEvent(name, { detail: detail || {} })); } catch (e) { } }

    function setActive(i) {
      if (i === cur || i < 0 || i >= slides.length) return;
      var p = cur; cur = i;
      slides.forEach(function (s, k) {
        var on = k === i;
        s.classList.toggle('w-active', on);
        if (on) s.removeAttribute('data-paused'); else s.setAttribute('data-paused', 'true');
      });
      dots.forEach(function (d, k) { if (k === i) d.setAttribute('aria-current', 'step'); else d.removeAttribute('aria-current'); });
      if (labelEl) labelEl.textContent = chapters[i].name;
      if (hint) hint.hidden = i >= slides.length - 1;
      writeHash('#/' + chapters[i].slug);
      playReveal(slides[i]);
      if (p >= 0) fire(slides[p], 'wrapped:leave', { index: p });
      fire(slides[i], 'wrapped:enter', { index: i, chapter: chapters[i].slug, prev: p });
      try { root.dispatchEvent(new CustomEvent('wrapped:slide', { detail: { index: i, chapter: chapters[i].slug, label: chapters[i].name, prev: p, el: slides[i] } })); } catch (e) { }
      if (snd.enabled && p >= 0) snd.whoosh();
      if (opts.onChange) { try { opts.onChange({ index: i, chapter: chapters[i].slug, label: chapters[i].name, el: slides[i], prev: p }); } catch (e) { console.error(e); } }
    }
    function recompute() {
      if (!alive) return;
      if (performance.now() < lockUntil) return;
      var best = -1, br = 0.18;
      slides.forEach(function (s, i) { var r = ratios.get(s) || 0; if (r > br) { br = r; best = i; } });
      if (best < 0) {
        var rr = root.getBoundingClientRect(), mid = rr.top + rr.height / 2, bd = Infinity;
        slides.forEach(function (s, i) { var r = s.getBoundingClientRect(), d = Math.abs((r.top + r.height / 2) - mid); if (d < bd) { bd = d; best = i; } });
      }
      if (best >= 0) setActive(best);
    }
    var io = new IntersectionObserver(function (ents) {
      ents.forEach(function (e) { ratios.set(e.target, e.intersectionRatio); });
      if (performance.now() >= lockUntil) recompute();
    }, { root: root, threshold: [0, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 0.95, 1] });
    slides.forEach(function (s) { io.observe(s); });
    var onScroll = function () {
      if (performance.now() < lockUntil) return;
      cancelAnimationFrame(recomputeT); recomputeT = requestAnimationFrame(recompute);
    };
    root.addEventListener('scroll', onScroll, { passive: true });

    function onKey(e) {
      if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
      if (document.querySelector('.w-share-overlay')) return;
      var t = e.target;
      if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName || ''))) return;
      var k = e.key, i = cur;
      if (k === 'ArrowDown' || k === 'ArrowRight' || k === 'PageDown') i = Math.min(slides.length - 1, cur + 1);
      else if (k === 'ArrowUp' || k === 'ArrowLeft' || k === 'PageUp') i = Math.max(0, cur - 1);
      else if (k === 'Home') i = 0;
      else if (k === 'End') i = slides.length - 1;
      else if (/^[1-9]$/.test(k)) { var n = (+k) - 1; if (n >= slides.length) return; i = n; }
      else return;
      e.preventDefault();
      if (i !== cur) goTo(i);
    }
    document.addEventListener('keydown', onKey);

    function onHash() {
      var m = /^#\/(.+)$/.exec(location.hash);
      if (!m) return;
      var slug; try { slug = decodeURIComponent(m[1]); } catch (e) { slug = m[1]; }
      var i = chapters.findIndex(function (c) { return c.slug === slug; });
      if (i >= 0 && i !== cur) goTo(i);
    }
    window.addEventListener('hashchange', onHash);

    var startHash = -1;
    (function () {
      var m = /^#\/(.+)$/.exec(location.hash);
      if (!m) return;
      var slug; try { slug = decodeURIComponent(m[1]); } catch (e) { slug = m[1]; }
      startHash = chapters.findIndex(function (c) { return c.slug === slug; });
    })();
    var start = startHash >= 0 ? startHash : 0;
    lockUntil = performance.now() + 160;
    setActive(start);
    if (start > 0) slides[start].scrollIntoView({ behavior: 'auto', block: 'start' });
    goTimer = setTimeout(function () { lockUntil = 0; recompute(); }, 190);

    var api = {
      root: root, slides: slides, chapters: chapters, rail: rail, hint: hint,
      goTo: goTo, next: next, prev: prev,
      current: function () { return cur; },
      activeSlide: function () { return slides[cur]; },
      refresh: function () { lockUntil = 0; recompute(); },
      destroy: function () {
        alive = false; io.disconnect();
        document.removeEventListener('keydown', onKey);
        window.removeEventListener('hashchange', onHash);
        root.removeEventListener('scroll', onScroll);
        clearTimeout(goTimer); cancelAnimationFrame(recomputeT);
        if (rail) rail.remove(); if (hint) hint.remove();
        root.classList.remove('w-deck');
        slides.forEach(function (s) { s.classList.remove('w-active'); s.removeAttribute('data-paused'); });
        if (root.__wDeck === api) root.__wDeck = null;
      }
    };
    root.__wDeck = api;
    return api;
  }

  /* ============================================================
   * 3. CHARTS
   * ============================================================ */

  /* 3a. Heatmap — GitHub-style calendar strip */
  function heatmap(el, opts) {
    opts = opts || {};
    return chartBase(el, {
      draw: function (W, el, tip) {
        var days = (opts.days || []).map(function (d) { return { date: d.date, n: +d.n || 0 }; });
        var map = new Map(days.map(function (d) { return [d.date, d.n]; }));
        var s = iso2ms(opts.start || (days[0] && days[0].date) || '2026-01-01');
        var e = iso2ms(opts.end || (days[days.length - 1] && days[days.length - 1].date) || ms2iso(s));
        if (e < s) e = s;
        var total = Math.round((e - s) / DAY) + 1;
        var off = (new Date(s).getUTCDay() + 6) % 7;
        var weeks = Math.ceil((off + total) / 7);
        var narrow = W < 520;
        var padL = narrow ? 2 : 26, padR = 2, padT = 18;
        var pitch = (W - padL - padR) / weeks;
        var gap = narrow ? 2 : 3;
        var cell = Math.max(3, Math.min(20, pitch - gap));
        var rg = cell >= 8 ? 3 : Math.max(1.5, gap - 1);
        var rp = cell + rg;
        var H = padT + 7 * rp + 2;
        var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, 'aria-hidden': 'true' });
        var sIso = ms2iso(s), eIso = ms2iso(e);
        var maxN = 0, busyIso = '';
        map.forEach(function (v, k) { if (k >= sIso && k <= eIso && v > maxN) { maxN = v; busyIso = k; } });
        // month labels
        var lastX = -99, d0 = new Date(s);
        var yy = d0.getUTCFullYear(), mm = d0.getUTCMonth(), eD = new Date(e), eY = eD.getUTCFullYear(), eM = eD.getUTCMonth();
        while (yy < eY || (yy === eY && mm <= eM)) {
          var first = Math.max(Date.UTC(yy, mm, 1), s);
          var idx = Math.round((first - s) / DAY);
          var col = Math.floor((off + idx) / 7);
          var x = padL + col * pitch;
          if (x - lastX > (narrow ? 30 : 26)) { txt(svg, r2(x), 11, MON[mm], { 'font-size': 10, fill: 'var(--muted)' }); lastX = x; }
          mm++; if (mm > 11) { mm = 0; yy++; }
        }
        if (!narrow) [['Mon', 0], ['Wed', 2], ['Fri', 4]].forEach(function (p) {
          txt(svg, 0, r2(padT + p[1] * rp + cell * 0.78), p[0], { 'font-size': 9.5, fill: 'var(--muted)' });
        });
        var g = sv('g', {}, svg), op = [0.3, 0.5, 0.72, 1];
        for (var k = 0; k < total; k++) {
          var iso = ms2iso(s + k * DAY), n = map.get(iso) || 0;
          var c = Math.floor((off + k) / 7), row = (off + k) % 7;
          var cx = padL + c * pitch + (pitch - cell) / 2, cy = padT + row * rp;
          var ratio = n / (maxN || 1);
          var lvl = n <= 0 ? 0 : ratio <= 0.25 ? 1 : ratio <= 0.5 ? 2 : ratio <= 0.75 ? 3 : 4;
          var rc = sv('rect', {
            x: r2(cx), y: r2(cy), width: r2(cell), height: r2(cell), rx: r2(Math.min(2.5, cell / 4)),
            fill: n > 0 ? 'var(--accent)' : 'var(--muted)', 'fill-opacity': n > 0 ? op[lvl - 1] : 0.15,
            'data-date': iso, 'data-n': n, class: 'w-hm-cell', style: 'animation-delay:' + Math.min(300, c * 7) + 'ms'
          }, g);
          if (n > 0 && iso === busyIso) { rc.setAttribute('stroke', 'var(--accent2)'); rc.setAttribute('stroke-width', cell < 7 ? 1.2 : 1.8); }
        }
        var onMove = function (ev) {
          var t = ev.target && ev.target.getAttribute && ev.target.getAttribute('data-date');
          if (!t) { tipHide(tip); return; }
          var n = +ev.target.getAttribute('data-n'), r = el.getBoundingClientRect();
          tipShow(tip, el, fmtDay(iso2ms(t)) + '<small>' + fmtNum(n) + ' prompt' + (n === 1 ? '' : 's') + (t === busyIso ? ' · busiest day' : '') + '</small>', ev.clientX - r.left, ev.clientY - r.top);
        };
        svg.addEventListener('pointermove', onMove);
        svg.addEventListener('pointerdown', onMove);
        svg.addEventListener('pointerleave', function () { tipHide(tip); });
        svg.addEventListener('pointercancel', function () { tipHide(tip); });
        var active = 0, sum = 0;
        map.forEach(function (v, k) { if (k >= sIso && k <= eIso) { sum += v; if (v > 0) active++; } });
        el.__data = { days: days, start: sIso, end: eIso, total: sum, activeDays: active, busiest: busyIso, busiestN: maxN };
        el.setAttribute('role', 'img');
        el.setAttribute('aria-label', 'Prompt activity heatmap, ' + fmtDay(s) + ' to ' + fmtDay(e) + ': ' + fmtNum(sum) + ' prompts on ' + active + ' active days. ' + (busyIso ? 'Busiest ' + fmtDay(iso2ms(busyIso)) + ' with ' + fmtNum(maxN) + ' prompts.' : 'No prompts.'));
        return { svg: svg, anim: null };
      }
    });
  }

  /* 3b. Bars — horizontal top-N */
  function bars(el, opts) {
    opts = opts || {};
    var items = opts.items || [];
    return chartBase(el, {
      draw: function (W, el, tip) {
        var n = items.length, narrow = W < 480;
        var svgH = 80;
        if (!n) { var s0 = sv('svg', { viewBox: '0 0 ' + W + ' ' + svgH, width: W, height: svgH, 'aria-hidden': 'true' }); emptyMsg(s0, W, svgH); return { svg: s0, anim: null }; }
        var max = opts.max || Math.max(1, Math.max.apply(null, items.map(function (d) { return +d.value || 0; })));
        var rowH = opts.rowH || (narrow ? 34 : 38);
        var padT = 4, H = padT + n * rowH + 2;
        var labelW = Math.min(narrow ? 104 : 176, W * 0.36);
        var countW = narrow ? 54 : 64;
        var bx0 = labelW + 10, bx1 = W - countW - 6;
        var bh = Math.min(12, rowH * 0.34);
        var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, 'aria-hidden': 'true' });
        var ff = FF(el), fills = [];
        items.forEach(function (d, i) {
          var v = +d.value || 0, y = padT + i * rowH, ty = y + rowH * 0.5;
          var g = sv('g', {}, svg);
          txt(g, 0, r2(ty + 4), fit(d.label, labelW, '600 12.5px ' + ff), { 'font-size': narrow ? 12 : 12.5, 'font-weight': 600, fill: 'var(--fg)' });
          sv('rect', { x: r2(bx0), y: r2(ty - bh / 2), width: r2(Math.max(0, bx1 - bx0)), height: r2(bh), rx: r2(bh / 2), fill: 'var(--fg)', 'fill-opacity': 0.08 }, g);
          var w = Math.max(bh, Math.min(1, v / max) * Math.max(1, bx1 - bx0));
          var fill = sv('rect', { x: r2(bx0), y: r2(ty - bh / 2), width: r2(w), height: r2(bh), rx: r2(bh / 2), fill: i === 0 ? 'var(--accent)' : 'var(--accent)', 'fill-opacity': i === 0 ? 1 : 0.72, style: 'transform-box:fill-box;transform-origin:left center' }, g);
          fills.push({ el: fill, delay: i * 55 });
          txt(g, W, r2(ty + (d.note ? 1 : 4)), fmtNum(v), { 'font-size': narrow ? 12 : 13, 'font-weight': 700, fill: 'var(--fg)', 'text-anchor': 'end' });
          if (d.note) txt(g, W, r2(ty + 14), d.note, { 'font-size': 10, fill: 'var(--muted)', 'text-anchor': 'end' });
          var mm = function (ev) {
            var r = el.getBoundingClientRect();
            tipShow(tip, el, esc(d.label) + '<small>' + fmtNum(v) + ' prompts' + (d.note ? ' · ' + esc(d.note) : '') + '</small>', ev.clientX - r.left, ev.clientY - r.top);
          };
          g.addEventListener('pointermove', mm); g.addEventListener('pointerdown', mm); g.addEventListener('pointerleave', function () { tipHide(tip); });
        });
        var anim = function () {
          if (reduced()) { fills.forEach(function (f) { f.el.style.transform = 'none'; }); return; }
          fills.forEach(function (f) { f.el.style.transition = 'none'; f.el.style.transform = 'scaleX(0)'; });
          void svg.getBoundingClientRect();
          fills.forEach(function (f) { f.el.style.transition = 'transform 820ms cubic-bezier(.22,1,.3,1) ' + f.delay + 'ms'; f.el.style.transform = 'scaleX(1)'; });
        };
        el.__data = { items: items, max: max };
        el.setAttribute('role', 'img');
        el.setAttribute('aria-label', 'Top ' + n + ' by prompts: ' + items.slice(0, 7).map(function (d) { return d.label + ' ' + fmtNum(d.value) + (d.note ? ' (' + d.note + ')' : ''); }).join(', ') + (n > 7 ? ', and ' + (n - 7) + ' more' : '') + '.');
        return { svg: svg, anim: anim };
      }
    });
  }

  /* 3c. Stack — smooth stacked area over months */
  function stack(el, opts) {
    opts = opts || {};
    var months = (opts.months || []).slice();
    var series = (opts.series || []).map(function (s, i) {
      return { name: s.name || ('Series ' + (i + 1)), color: s.color || PAL[i % PAL.length], values: (s.values || []).map(function (v) { return +v || 0; }) };
    });
    return chartBase(el, {
      draw: function (W, el, tip) {
        var H = opts.height || (W < 480 ? 232 : 274);
        var padL = 36, padR = 8, padT = 18, padB = 26;
        var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, 'aria-hidden': 'true' });
        var n = months.length;
        if (!n || !series.length) { emptyMsg(svg, W, H); return { svg: svg, anim: null }; }
        var totals = months.map(function (_, i) { return series.reduce(function (a, s) { return a + (s.values[i] || 0); }, 0); });
        var yMax = opts.yMax || niceMax(Math.max(1, Math.max.apply(null, totals)));
        var plotW = W - padL - padR, plotH = H - padT - padB;
        var X = function (i) { return padL + (n === 1 ? 0.5 : i / (n - 1)) * plotW; };
        var Y = function (v) { return padT + plotH - (v / yMax) * plotH; };
        var acc = months.map(function () { return 0; }), cum = [];
        series.forEach(function (s) {
          acc = acc.map(function (a, i) { return a + (s.values[i] || 0); });
          cum.push(acc.map(function (v, i) { return [X(i), Y(v)]; }));
        });
        var base = months.map(function (_, i) { return [X(i), Y(0)]; });
        [0, 0.5, 1].forEach(function (f) {
          var y = Y(yMax * f);
          sv('line', { x1: padL, x2: W - padR, y1: r2(y), y2: r2(y), stroke: 'var(--fg)', 'stroke-opacity': f === 0 ? 0.22 : 0.08, 'stroke-dasharray': f === 0 ? null : '2 4' }, svg);
          txt(svg, padL - 6, r2(y + 3.5), fmtNum(yMax * f), { 'font-size': 10, 'text-anchor': 'end', fill: 'var(--muted)' });
        });
        var hi = -1;
        if (opts.highlight != null) hi = typeof opts.highlight === 'number' ? opts.highlight : months.indexOf(opts.highlight);
        var uid = 'wst' + (uidc++);
        var defs = sv('defs', {}, svg);
        var cp = sv('clipPath', { id: uid }, defs);
        var clipR = sv('rect', { x: 0, y: 0, width: reduced() ? W : 0, height: H }, cp);
        var gl = sv('g', { 'clip-path': 'url(#' + uid + ')' }, svg);
        if (hi >= 0 && hi < n) {
          var bwid = n > 1 ? plotW / (n - 1) : plotW;
          sv('rect', { x: r2(Math.max(padL, X(hi) - bwid / 2)), y: padT, width: r2(Math.min(bwid, plotW)), height: plotH, fill: 'var(--fg)', 'fill-opacity': 0.05 }, gl);
        }
        series.forEach(function (s, k) {
          var top = cum[k], bot = k === 0 ? base : cum[k - 1];
          var topD = smoothPath(top);
          var botD = smoothPath(bot.slice().reverse()).replace(/^M/, 'L');
          sv('path', { d: topD + ' ' + botD + ' Z', fill: s.color, 'fill-opacity': 0.88, 'data-series': s.name }, gl);
        });
        if (hi >= 0 && hi < n) txt(svg, r2(Math.min(W - padR - 4, Math.max(padL + 4, X(hi) + 6))), padT - 4, fmtNum(totals[hi]), { 'font-size': 11, 'font-weight': 700, fill: 'var(--accent2)', 'text-anchor': X(hi) > W - 70 ? 'end' : 'start' });
        var every = W < 460 ? 2 : 1, lx = -99;
        months.forEach(function (m, i) {
          if (i % every && i !== n - 1) return;
          var x = X(i);
          if (lx > -99 && x - lx < 28) return;
          txt(svg, r2(x), H - 8, MON[(+String(m).slice(5, 7)) - 1] || String(m), { 'font-size': 10, 'text-anchor': n === 1 ? 'middle' : i === 0 ? 'start' : i === n - 1 ? 'end' : 'middle', fill: 'var(--muted)' });
          lx = x;
        });
        var hov = sv('line', { y1: padT, y2: padT + plotH, stroke: 'var(--fg)', 'stroke-opacity': 0.35, 'stroke-dasharray': '3 3', x1: -10, x2: -10, 'pointer-events': 'none' }, svg);
        var hit = sv('rect', { x: padL, y: padT, width: plotW, height: plotH + 14, fill: 'none', 'pointer-events': 'all' }, svg);
        var lastI = -1;
        var onMove = function (ev) {
          var r = svg.getBoundingClientRect();
          var mx = (ev.clientX - r.left) * (W / r.width);
          var i = n === 1 ? 0 : Math.max(0, Math.min(n - 1, Math.round(((mx - padL) / plotW) * (n - 1))));
          if (i !== lastI) {
            lastI = i; hov.setAttribute('x1', r2(X(i))); hov.setAttribute('x2', r2(X(i)));
            var tot = totals[i] || 1;
            var html = fmtYM(months[i]) + '<small>Total ' + fmtNum(totals[i]) + '</small>';
            series.forEach(function (s) { html += '<small>' + esc(s.name) + ' · ' + fmtNum(s.values[i] || 0) + ' · ' + Math.round((s.values[i] || 0) / tot * 100) + '%</small>'; });
            tip.innerHTML = html;
          }
          var er = el.getBoundingClientRect();
          tip.classList.add('w-show');
          var tw = tip.offsetWidth, th = tip.offsetHeight;
          tip.style.left = Math.max(tw / 2 + 4, Math.min(Math.max(el.clientWidth, tw + 8) - tw / 2 - 4, ev.clientX - er.left)) + 'px';
          tip.style.top = Math.max(th + 8, ev.clientY - er.top - 10) + 'px';
        };
        hit.addEventListener('pointermove', onMove);
        hit.addEventListener('pointerdown', onMove);
        hit.addEventListener('pointerleave', function () { lastI = -1; hov.setAttribute('x1', -10); hov.setAttribute('x2', -10); tipHide(tip); });
        var raf = 0;
        var anim = function () {
          cancelAnimationFrame(raf);
          if (reduced()) { clipR.setAttribute('width', W); return; }
          clipR.setAttribute('width', 0);
          var t0 = performance.now();
          var step = function (now) {
            var t = Math.min(1, (now - t0) / 900);
            clipR.setAttribute('width', r2(Math.max(0.01, W * easeOutCubic(t))));
            if (t < 1) raf = requestAnimationFrame(step);
          };
          raf = requestAnimationFrame(step);
        };
        var lg = document.createElement('div'); lg.className = 'w-legend';
        series.forEach(function (s) {
          var sp = document.createElement('span');
          sp.innerHTML = '<i style="background:' + esc(s.color) + '"></i>' + esc(s.name);
          lg.appendChild(sp);
        });
        el.appendChild(lg);
        var pk = 0; totals.forEach(function (v, i) { if (v > totals[pk]) pk = i; });
        el.__data = { months: months, series: series, totals: totals };
        el.setAttribute('role', 'img');
        el.setAttribute('aria-label', 'Stacked area chart of monthly prompts by ' + series.map(function (s) { return s.name; }).join(', ') + ', ' + fmtYM(months[0]) + ' to ' + fmtYM(months[n - 1]) + '. Peak ' + fmtYM(months[pk]) + ' with ' + fmtNum(totals[pk]) + ' prompts.');
        return { svg: svg, anim: anim };
      }
    });
  }

  /* 3d. Dial — 24-hour radial clock */
  function dial(el, opts) {
    opts = opts || {};
    var hours = [];
    for (var i = 0; i < 24; i++) hours.push(+(opts.hours && opts.hours[i]) || 0);
    var tot = hours.reduce(function (a, b) { return a + b; }, 0);
    return chartBase(el, {
      draw: function (W, el, tip) {
        var S = Math.round(Math.min(W, opts.size || 420)), H = S + 4;
        var cx = W / 2, cy = S / 2 + 2, R = S / 2 - 46;
        var r0 = Math.max(20, R * 0.40), span = Math.max(10, R - r0 - 2);
        var maxV = Math.max(1, Math.max.apply(null, hours));
        var peak = opts.peak != null ? +opts.peak : 0;
        if (opts.peak == null) hours.forEach(function (v, h) { if (v > hours[peak]) peak = h; });
        var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, 'aria-hidden': 'true' });
        var ang = function (h) { return -Math.PI / 2 + (h / 24) * Math.PI * 2; };
        // night arc 22:00 -> 05:00 (hours 22..29)
        sv('path', { d: wedgePath(cx, cy, R + 20, R + 26, ang(22), ang(29), 0), fill: 'var(--accent2)', 'fill-opacity': 0.32 }, svg);
        var rr = R + 38, pA = pol(cx, cy, rr, ang(22)), pB = pol(cx, cy, rr, ang(29));
        var arcId = 'wda' + (uidc++);
        var defs = sv('defs', {}, svg);
        sv('path', { id: arcId, d: 'M' + r2(pA[0]) + ',' + r2(pA[1]) + ' A' + r2(rr) + ',' + r2(rr) + ' 0 0 1 ' + r2(pB[0]) + ',' + r2(pB[1]), fill: 'none' }, defs);
        var tp = sv('text', { 'font-size': 10.5, 'font-weight': 700, fill: 'var(--accent2)', 'letter-spacing': '0.12em' }, svg);
        var tpe = sv('textPath', { href: '#' + arcId, startOffset: '50%', 'text-anchor': 'middle' }, tp);
        tpe.textContent = '22:00–05:00';
        var g = sv('g', {}, svg);
        hours.forEach(function (v, h) {
          var r1 = r0 + (v > 0 ? Math.max(3, (v / maxV) * span) : 1.2);
          var isPeak = h === peak;
          var p = sv('path', {
            d: wedgePath(cx, cy, r0, r1, ang(h), ang(h + 1), 0.012),
            fill: v > 0 ? (isPeak ? 'var(--accent2)' : 'var(--accent)') : 'var(--muted)',
            'fill-opacity': v > 0 ? (isPeak ? 1 : 0.22 + 0.5 * (v / maxV)) : 0.16,
            'data-hour': h, 'data-n': v
          }, g);
          p.style.cursor = 'pointer';
          var mm = function (ev) {
            var r = el.getBoundingClientRect(), pct = Math.round(v / Math.max(1, tot) * 100);
            tipShow(tip, el, String(h).padStart(2, '0') + ':00–' + String((h + 1) % 24).padStart(2, '0') + ':00<small>' + fmtNum(v) + ' prompts · ' + pct + '% of day' + (isPeak ? ' · peak' : '') + '</small>', ev.clientX - r.left, ev.clientY - r.top);
          };
          p.addEventListener('pointermove', mm); p.addEventListener('pointerdown', mm); p.addEventListener('pointerleave', function () { tipHide(tip); });
        });
        for (var h2 = 0; h2 < 24; h2 += 3) {
          var pt = pol(cx, cy, R + 13, ang(h2));
          txt(svg, r2(pt[0]), r2(pt[1] + 3), String(h2).padStart(2, '0'), { 'font-size': 10, 'text-anchor': 'middle', fill: 'var(--muted)' });
        }
        txt(svg, cx, r2(cy - 14), 'PEAK HOUR', { 'font-size': 9.5, 'font-weight': 700, 'letter-spacing': '0.16em', fill: 'var(--accent2)', 'text-anchor': 'middle' });
        txt(svg, cx, r2(cy + 16), String(peak).padStart(2, '0') + ':00', { 'font-size': r2(Math.max(20, Math.min(30, r0 * 0.52))), 'font-weight': 800, fill: 'var(--fg)', 'text-anchor': 'middle' });
        txt(svg, cx, r2(cy + 34), fmtNum(hours[peak]) + ' prompts', { 'font-size': 11, fill: 'var(--muted)', 'text-anchor': 'middle' });
        var night = hours.reduce(function (a, v, h) { return a + ((h >= 22 || h < 5) ? v : 0); }, 0);
        var quiet = 0; hours.forEach(function (v, h) { if (v < hours[quiet]) quiet = h; });
        el.__data = { hours: hours, peak: peak, night: night };
        el.setAttribute('role', 'img');
        el.setAttribute('aria-label', '24-hour prompt clock. Peak hour ' + String(peak).padStart(2, '0') + ':00 with ' + fmtNum(hours[peak]) + ' prompts. Quietest ' + String(quiet).padStart(2, '0') + ':00 with ' + fmtNum(hours[quiet]) + '. Night arc 22:00–05:00 holds ' + fmtNum(night) + ' prompts (' + Math.round(night / Math.max(1, tot) * 100) + '%).');
        return { svg: svg, anim: null };
      }
    });
  }

  /* 3e. Histogram — prompt length buckets */
  function histogram(el, opts) {
    opts = opts || {};
    var buckets = (opts.buckets || []).map(function (b) { return { label: String(b.label), value: +b.value || 0 }; });
    return chartBase(el, {
      draw: function (W, el, tip) {
        var H = opts.height || (W < 480 ? 212 : 246);
        var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, 'aria-hidden': 'true' });
        var n = buckets.length;
        if (!n) { emptyMsg(svg, W, H); return { svg: svg, anim: null }; }
        var padL = 38, padR = 8, padT = 20, padB = 30;
        var plotW = W - padL - padR, plotH = H - padT - padB;
        var maxV = Math.max(1, Math.max.apply(null, buckets.map(function (b) { return b.value; })));
        var yMax = opts.max || niceMax(maxV);
        var slot = plotW / n, bw = Math.max(6, Math.min(54, slot * 0.62));
        var Y = function (v) { return padT + plotH - (v / yMax) * plotH; };
        [0, 0.5, 1].forEach(function (f) {
          var y = Y(yMax * f);
          sv('line', { x1: padL, x2: W - padR, y1: r2(y), y2: r2(y), stroke: 'var(--fg)', 'stroke-opacity': f === 0 ? 0.22 : 0.08, 'stroke-dasharray': f === 0 ? null : '2 4' }, svg);
          txt(svg, padL - 6, r2(y + 3.5), fmtNum(yMax * f), { 'font-size': 10, 'text-anchor': 'end', fill: 'var(--muted)' });
        });
        var barsA = [], ff = FF(el), tot = buckets.reduce(function (a, q) { return a + q.value; }, 0) || 1;
        var labFont = '500 ' + (W < 480 ? 10 : 10.5) + 'px ' + ff;
        var needRot = buckets.some(function (b) { return textW(b.label, labFont) > slot - 2; });
        buckets.forEach(function (b, i) {
          var x = padL + i * slot + (slot - bw) / 2;
          var y = Y(b.value), hh = Math.max(0.5, padT + plotH - y);
          var r = sv('rect', { x: r2(x), y: r2(y), width: r2(bw), height: r2(hh), rx: r2(Math.min(5, bw / 3)), fill: 'var(--accent)', 'fill-opacity': 0.86, style: 'transform-box:fill-box;transform-origin:center bottom' }, svg);
          barsA.push({ el: r, delay: i * 45 });
          if (needRot) txt(svg, r2(x + bw / 2 + 3), H - 10, b.label, { 'font-size': 9.5, fill: 'var(--muted)', 'text-anchor': 'end', transform: 'rotate(-34 ' + r2(x + bw / 2 + 3) + ' ' + (H - 10) + ')' });
          else txt(svg, r2(x + bw / 2), H - 10, b.label, { 'font-size': 10.5, 'text-anchor': 'middle', fill: 'var(--muted)' });
          var hx = padL + i * slot;
          var hit = sv('rect', { x: r2(hx), y: padT, width: r2(slot), height: plotH + padB - 4, fill: 'none', 'pointer-events': 'all', 'data-i': i }, svg);
          var mm = function (ev) {
            var rr = el.getBoundingClientRect();
            tipShow(tip, el, esc(b.label) + '<small>' + fmtNum(b.value) + ' prompts · ' + Math.round(b.value / tot * 100) + '%</small>', ev.clientX - rr.left, ev.clientY - rr.top);
          };
          hit.addEventListener('pointermove', mm); hit.addEventListener('pointerdown', mm); hit.addEventListener('pointerleave', function () { tipHide(tip); });
        });
        var ml = opts.medianLine, mi = -1;
        if (typeof ml === 'number' && isFinite(ml)) mi = ml;
        else if (typeof ml === 'string') mi = buckets.findIndex(function (b) { return b.label === ml; });
        if (mi >= 0) {
          var mx = padL + (mi + 0.5) * slot;
          sv('line', { x1: r2(mx), x2: r2(mx), y1: padT - 6, y2: padT + plotH, stroke: 'var(--accent2)', 'stroke-width': 1.6, 'stroke-dasharray': '4 4' }, svg);
          txt(svg, r2(Math.min(W - 6, mx + 5)), padT - 3, opts.medianLabel || 'median', { 'font-size': 10, 'font-weight': 700, fill: 'var(--accent2)' });
        }
        var anim = function () {
          if (reduced()) { barsA.forEach(function (b) { b.el.style.transform = 'none'; }); return; }
          barsA.forEach(function (b) { b.el.style.transition = 'none'; b.el.style.transform = 'scaleY(0)'; });
          void svg.getBoundingClientRect();
          barsA.forEach(function (b) { b.el.style.transition = 'transform .75s cubic-bezier(.22,1,.3,1) ' + b.delay + 'ms'; b.el.style.transform = 'scaleY(1)'; });
        };
        var pk = 0; buckets.forEach(function (b, i) { if (b.value > buckets[pk].value) pk = i; });
        el.__data = { buckets: buckets, medianLine: ml };
        el.setAttribute('role', 'img');
        el.setAttribute('aria-label', 'Prompt length distribution: ' + buckets.map(function (b) { return b.label + ' ' + fmtNum(b.value); }).join(', ') + '. Most common ' + buckets[pk].label + ' with ' + fmtNum(buckets[pk].value) + ' prompts.' + (opts.medianLine != null ? ' Median marked at ' + (opts.medianLabel || opts.medianLine) + '.' : ''));
        return { svg: svg, anim: anim };
      }
    });
  }

  /* 3f. Cloud — deterministic packed word cloud */
  function cloud(el, opts) {
    opts = opts || {};
    var seedIn = opts.seed != null ? opts.seed : 7;
    var seed = typeof seedIn === 'number' ? seedIn >>> 0 : hashStr(seedIn);
    return chartBase(el, {
      draw: function (W, el, tip) {
        var H = opts.height || (W < 480 ? 330 : 320);
        var words = (opts.words || []).map(function (w) { return { text: String(w.text), weight: +w.weight || 1 }; })
          .sort(function (a, b) { return b.weight - a.weight || a.text.localeCompare(b.text); });
        var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, class: 'w-cloud', 'aria-hidden': 'true' });
        if (!words.length) { emptyMsg(svg, W, H); return { svg: svg, anim: null }; }
        var rng = mulberry32(seed), ff = FF(el);
        var wMax = words[0].weight, wMin = words[words.length - 1].weight;
        var minS = 11, maxS = Math.min(W < 480 ? 38 : 56, Math.max(24, W / 13));
        var placed = [], items = [];
        var aspect = Math.max(0.8, Math.min(3, (W - 16) / (H - 16)));
        var cx = W / 2, cy = H / 2, pad = 4;
        words.forEach(function (wd) {
          var t = (wd.weight - wMin) / ((wMax - wMin) || 1);
          var size = minS + (maxS - minS) * Math.pow(t, 0.85);
          var vert = W >= 240 && rng() < 0.22;
          var a0 = rng() * Math.PI * 2;
          var ok = false, rect = null;
          for (var attempt = 0; attempt < 5 && !ok; attempt++) {
            var font = '700 ' + size + 'px ' + ff;
            var tw = textW(wd.text, font), th = size * 0.86;
            var bw = vert ? th : tw, bh = vert ? tw : th;
            for (var a = 0; a < 900; a++) {
              var th2 = a * 0.24, rad = 2 + 2.4 * th2;
              var x = cx + Math.cos(th2 + a0) * rad * aspect, y = cy + Math.sin(th2 + a0) * rad;
              var x0 = x - bw / 2, y0 = y - bh / 2, x1 = x + bw / 2, y1 = y + bh / 2;
              if (x0 < pad || y0 < pad || x1 > W - pad || y1 > H - pad) continue;
              var hit = false;
              for (var k = 0; k < placed.length; k++) {
                var q = placed[k];
                if (x0 < q.x1 + pad && x1 > q.x0 - pad && y0 < q.y1 + pad && y1 > q.y0 - pad) { hit = true; break; }
              }
              if (hit) continue;
              ok = true; rect = { x: x, y: y, x0: x0, y0: y0, x1: x1, y1: y1, w: bw, h: bh, size: size, vert: vert, text: wd.text, weight: wd.weight, t: t }; break;
            }
            if (!ok) size *= 0.84;
          }
          if (ok && rect.size >= 8.5) { placed.push(rect); items.push(rect); }
        });
        items.forEach(function (it, i) {
          var fill = 'var(--fg)', op = 0.72;
          if (it.t >= 0.72) { fill = 'var(--accent)'; op = 1; }
          else if (it.t >= 0.4) { fill = 'var(--fg)'; op = 0.92; }
          else if (it.t < 0.12) { fill = 'var(--muted)'; op = 0.9; }
          var at = {
            x: r2(it.x), y: r2(it.y), 'text-anchor': 'middle', 'dominant-baseline': 'central',
            'font-size': r2(it.size), 'font-weight': 700, fill: fill, 'fill-opacity': op,
            style: 'animation:w-fade .45s both;animation-delay:' + (i * 18) + 'ms', 'data-text': it.text
          };
          if (it.vert) at.transform = 'rotate(-90 ' + r2(it.x) + ' ' + r2(it.y) + ')';
          var t = sv('text', at, svg);
          t.textContent = it.text;
          var mm = function (ev) {
            var r = el.getBoundingClientRect();
            tipShow(tip, el, esc(it.text) + '<small>weight ' + fmtNum(it.weight) + '</small>', ev.clientX - r.left, ev.clientY - r.top);
          };
          t.addEventListener('pointermove', mm); t.addEventListener('pointerdown', mm); t.addEventListener('pointerleave', function () { tipHide(tip); });
        });
        var ul = document.createElement('ul'); ul.className = 'w-sr'; ul.setAttribute('aria-label', 'Word cloud words by weight');
        words.forEach(function (wd) { var li = document.createElement('li'); li.textContent = wd.text + ' (' + fmtNum(wd.weight) + ')'; ul.appendChild(li); });
        el.appendChild(ul);
        el.__data = {
          words: words,
          placed: items.map(function (it) { return { text: it.text, x: r2(it.x), y: r2(it.y), w: r2(it.w), h: r2(it.h), size: r2(it.size), vert: it.vert, weight: it.weight }; })
        };
        el.setAttribute('role', 'group');
        el.setAttribute('aria-label', 'Word cloud of ' + words.length + ' words. Largest: ' + words.slice(0, 5).map(function (w) { return w.text; }).join(', ') + '. Full list follows.');
        return { svg: svg, anim: null };
      }
    });
  }

  /* 3g. Timeline — model journey eras + debut markers */
  function timeline(el, opts) {
    opts = opts || {};
    var erasIn = (opts.eras || []).map(function (e) { return { from: e.from, to: e.to || e.from, label: e.label || '', model: e.model || '', a: iso2ms(e.from), b: iso2ms(e.to || e.from) }; });
    var markersIn = (opts.markers || []).map(function (m) { return { date: m.date, label: m.label || '', d: iso2ms(m.date) }; });
    return chartBase(el, {
      draw: function (W, el, tip) {
        var laneH = 34, laneGap = 7, top = 46, bottomAxis = 24;
        var all = erasIn.map(function (e) { return e.a; }).concat(erasIn.map(function (e) { return e.b; }), markersIn.map(function (m) { return m.d; }));
        if (!all.length) {
          var sv0 = sv('svg', { viewBox: '0 0 ' + W + ' 90', width: W, height: 90, 'aria-hidden': 'true' });
          emptyMsg(sv0, W, 90); return { svg: sv0, anim: null };
        }
        var t0 = Math.min.apply(null, all), t1 = Math.max.apply(null, all);
        var padL = 6, padR = 6, plotW = W - padL - padR;
        var X = function (ms) { return padL + ((ms - t0) / ((t1 - t0) || 1)) * plotW; };
        var eras = erasIn.slice().sort(function (p, q) { return p.a - q.a || p.b - q.b; });
        var lanes = [];
        eras.forEach(function (e) {
          var li = -1;
          for (var k = 0; k < lanes.length; k++) { if (lanes[k] <= e.a - 4 * DAY) { li = k; break; } }
          if (li < 0) { li = lanes.length; lanes.push(0); }
          lanes[li] = Math.max(lanes[li], e.b); e.lane = li;
        });
        var L = Math.max(1, lanes.length);
        var axisY = top + L * (laneH + laneGap) + 2;
        var H = axisY + bottomAxis;
        var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, 'aria-hidden': 'true' });
        var ticks = [];
        (function () {
          var d0 = new Date(t0), y = d0.getUTCFullYear(), m = d0.getUTCMonth();
          for (var g = 0; g < 60; g++) {
            var t = Date.UTC(y, m, 1);
            if (t > t1) break;
            if (t >= t0) ticks.push(t);
            m++; if (m > 11) { m = 0; y++; }
          }
        })();
        ticks.forEach(function (t) { var x = X(t); sv('line', { x1: r2(x), x2: r2(x), y1: top - 4, y2: axisY, stroke: 'var(--fg)', 'stroke-opacity': 0.06 }, svg); });
        sv('line', { x1: padL, x2: W - padR, y1: axisY, y2: axisY, stroke: 'var(--fg)', 'stroke-opacity': 0.2 }, svg);
        var lx = -99;
        ticks.forEach(function (t) {
          var x = X(t);
          if (x - lx < 30) return;
          txt(svg, r2(x), axisY + 16, MON[new Date(t).getUTCMonth()], { 'font-size': 10, 'text-anchor': x > W - 24 ? 'end' : 'start', fill: 'var(--muted)' });
          lx = x;
        });
        var uid = 'wtl' + (uidc++), defs = sv('defs', {}, svg), animG = [];
        eras.forEach(function (e, i) {
          var x1 = X(e.a), x2 = Math.max(x1 + 4, X(e.b)), w = x2 - x1;
          var y = top + e.lane * (laneH + laneGap);
          var g = sv('g', {}, svg);
          var cid = uid + 'e' + i, cp = sv('clipPath', { id: cid }, defs);
          sv('rect', { x: r2(x1), y: y, width: r2(w), height: laneH, rx: 8 }, cp);
          sv('rect', { x: r2(x1), y: y, width: r2(w), height: laneH, rx: 8, fill: 'var(--accent)', 'fill-opacity': 0.14, stroke: 'var(--accent)', 'stroke-opacity': 0.5 }, g);
          var gt = sv('g', { 'clip-path': 'url(#' + cid + ')' }, g);
          var ff = FF(el), mAttrs = { 'font-size': 11.5, 'font-weight': 700, fill: 'var(--fg)' }, lAttrs = { 'font-size': 10, fill: 'var(--muted)' };
          txt(gt, r2(x1 + 10), y + 15, fit(e.model || e.label, Math.max(26, w - 18), '700 11.5px ' + ff), mAttrs);
          if (w > 82 && e.model && e.label) txt(gt, r2(x1 + 10), y + 27, fit(e.label, Math.max(26, w - 18), '500 10px ' + ff), lAttrs);
          var mm = function (ev) {
            var r = el.getBoundingClientRect();
            tipShow(tip, el, esc(e.model || e.label) + '<small>' + esc(e.label) + '</small><small>' + fmtDay(e.a) + ' – ' + fmtDay(e.b) + '</small>', ev.clientX - r.left, ev.clientY - r.top);
          };
          g.addEventListener('pointermove', mm); g.addEventListener('pointerdown', mm); g.addEventListener('pointerleave', function () { tipHide(tip); });
          animG.push({ el: g, delay: i * 70 });
        });
        var lastX = [-999, -999];
        markersIn.slice().sort(function (p, q) { return p.d - q.d; }).forEach(function (mk) {
          var x = X(mk.d);
          var row = (x - lastX[0] > 96) ? 0 : ((x - lastX[1] > 96) ? 1 : 0);
          lastX[row] = x;
          var y = row === 0 ? 12 : 27;
          var g = sv('g', {}, svg);
          sv('line', { x1: r2(x), x2: r2(x), y1: top - 8, y2: axisY, stroke: 'var(--accent2)', 'stroke-width': 1.2, 'stroke-dasharray': '3 4', 'stroke-opacity': 0.8 }, g);
          sv('circle', { cx: r2(x), cy: top - 8, r: 3.4, fill: 'var(--accent2)' }, g);
          txt(g, r2(x), y, mk.label, { 'font-size': 10, 'font-weight': 600, fill: 'var(--accent2)', 'text-anchor': x < 46 ? 'start' : x > W - 46 ? 'end' : 'middle' });
          var mm = function (ev) {
            var r = el.getBoundingClientRect();
            tipShow(tip, el, esc(mk.label) + '<small>' + fmtDay(mk.d) + '</small>', ev.clientX - r.left, ev.clientY - r.top);
          };
          g.addEventListener('pointermove', mm); g.addEventListener('pointerdown', mm); g.addEventListener('pointerleave', function () { tipHide(tip); });
          animG.push({ el: g, delay: 200 + animG.length * 45 });
        });
        var anim = function () {
          if (reduced()) return;
          animG.forEach(function (a) { a.el.style.animation = 'none'; a.el.style.opacity = '0'; });
          void svg.getBoundingClientRect();
          animG.forEach(function (a) { a.el.style.opacity = ''; a.el.style.animation = 'w-rise .55s cubic-bezier(.2,.7,.2,1) ' + a.delay + 'ms both'; });
        };
        el.__data = {
          eras: eras.map(function (e) { return { from: e.from, to: e.to, label: e.label, model: e.model, lane: e.lane }; }),
          markers: markersIn, t0: ms2iso(t0), t1: ms2iso(t1)
        };
        el.setAttribute('role', 'img');
        el.setAttribute('aria-label', 'Model timeline ' + fmtDay(t0) + ' to ' + fmtDay(t1) + ': ' + eras.map(function (e) { return (e.model || '') + ' (' + (e.label || '') + ') ' + fmtDay(e.a) + ' to ' + fmtDay(e.b); }).join('; ') + '. ' + (markersIn.length ? 'Debuts: ' + markersIn.map(function (m) { return m.label + ' ' + fmtDay(m.d); }).join('; ') + '.' : ''));
        return { svg: svg, anim: anim };
      }
    });
  }

  /* 3h. Dual limit bar */
  function dualLimit(el, opts) {
    opts = opts || {};
    var label = opts.label || '', value = +opts.value || 0, max = +opts.max || 1, maxLabel = opts.maxLabel || '';
    return chartBase(el, {
      draw: function (W, el) {
        var H = 78, pct = Math.max(0, Math.min(1, value / (max || 1)));
        var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, 'aria-hidden': 'true' });
        txt(svg, 0, 13, label, { 'font-size': 12.5, 'font-weight': 600, fill: 'var(--muted)' });
        txt(svg, 0, 45, fmtNum(value), { 'font-size': 28, 'font-weight': 800, fill: 'var(--fg)' });
        if (maxLabel) txt(svg, W, 45, maxLabel, { 'font-size': 11.5, fill: 'var(--muted)', 'text-anchor': 'end' });
        var ty = 57, th = 10;
        sv('rect', { x: 0, y: ty, width: W, height: th, rx: th / 2, fill: 'var(--fg)', 'fill-opacity': 0.1 }, svg);
        var fill = sv('rect', { x: 0, y: ty, width: r2(Math.max(th, W * pct)), height: th, rx: th / 2, fill: 'var(--accent)', style: 'transform-box:fill-box;transform-origin:left center' }, svg);
        var anim = function () {
          if (reduced()) { fill.style.transform = 'none'; return; }
          fill.style.transition = 'none'; fill.style.transform = 'scaleX(0)';
          void svg.getBoundingClientRect();
          fill.style.transition = 'transform .9s cubic-bezier(.22,1,.3,1)'; fill.style.transform = 'scaleX(1)';
        };
        el.__data = { label: label, value: value, max: max, maxLabel: maxLabel, pct: pct };
        el.setAttribute('role', 'img');
        el.setAttribute('aria-label', label + ': ' + fmtNum(value) + (maxLabel ? ' (' + maxLabel + ')' : '') + ', ' + Math.round(pct * 100) + '% of ' + fmtNum(max) + '.');
        return { svg: svg, anim: anim };
      }
    });
  }

  /* ============================================================
   * 4. CONFETTI
   * ============================================================ */
  function confetti(src) {
    if (reduced()) return false;
    var x = innerWidth / 2, y = innerHeight / 2, count = 96;
    if (src && src.nodeType === 1) {
      var r = src.getBoundingClientRect(); x = r.left + r.width / 2; y = r.top + r.height / 2;
    } else if (src && typeof src === 'object') {
      if (typeof src.x === 'number') x = src.x; if (typeof src.y === 'number') y = src.y;
      if (src.count) count = src.count;
    }
    var C = cssVars(document.documentElement);
    var cols = [C.accent, C.accent2, C.fg, C.accent, C.accent2];
    var cv = document.createElement('canvas');
    cv.className = 'w-confetti';
    cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:150';
    document.body.appendChild(cv);
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    cv.width = Math.round(innerWidth * dpr); cv.height = Math.round(innerHeight * dpr);
    var g = cv.getContext('2d'); g.scale(dpr, dpr);
    var parts = [];
    for (var i = 0; i < count; i++) {
      var a = Math.random() * Math.PI * 2, sp = 3 + Math.random() * 11;
      parts.push({
        x: x, y: y, vx: Math.cos(a) * sp * (0.55 + Math.random() * 0.8), vy: Math.sin(a) * sp - 4,
        w: 4 + Math.random() * 6, h: 6 + Math.random() * 8, rot: Math.random() * 6.28, vr: (Math.random() - 0.5) * 0.45,
        col: cols[i % cols.length], round: Math.random() < 0.35
      });
    }
    var DUR = 500, t0 = performance.now();
    var step = function (now) {
      var t = Math.min(1, (now - t0) / DUR);
      g.clearRect(0, 0, innerWidth, innerHeight);
      g.globalAlpha = Math.max(0, t < 0.55 ? 1 : 1 - (t - 0.55) / 0.45);
      for (var k = 0; k < parts.length; k++) {
        var p = parts[k];
        p.x += p.vx; p.y += p.vy; p.vx *= 0.985; p.vy = p.vy * 0.985 + 0.42; p.rot += p.vr;
        g.save(); g.translate(p.x, p.y); g.rotate(p.rot); g.fillStyle = p.col;
        if (p.round) { g.beginPath(); g.arc(0, 0, p.w / 2, 0, 6.2832); g.fill(); }
        else { g.fillRect(-p.w / 2, -p.h / 2, p.w, p.h * (0.4 + 0.6 * Math.abs(Math.cos(p.rot * 1.7)))); }
        g.restore();
      }
      if (t < 1) requestAnimationFrame(step); else cv.remove();
    };
    requestAnimationFrame(step);
    return true;
  }

  /* ============================================================
   * 5. SHARE CARD (pure canvas 9:16 PNG export)
   * ============================================================ */
  function rr(g, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }
  function wrapText(g, text, maxW) {
    var lines = [];
    String(text == null ? '' : text).split('\n').forEach(function (par) {
      var words = par.trim().split(/\s+/).filter(Boolean);
      if (!words.length) { lines.push(''); return; }
      var line = '';
      words.forEach(function (w) {
        var test = line ? line + ' ' + w : w;
        if (g.measureText(test).width > maxW && line) { lines.push(line); line = w; }
        else line = test;
      });
      if (line) lines.push(line);
    });
    return lines;
  }
  function readSpec(el) {
    function pick(name, sel) {
      var n = el && el.querySelector ? el.querySelector(sel) : null;
      return (n && n.textContent.trim()) || (el && el.dataset && el.dataset[name]) || (el && el.getAttribute && el.getAttribute('data-' + name)) || '';
    }
    var spec = { eyebrow: pick('eyebrow', '[data-eyebrow]'), big: pick('big', '[data-big]'), sub: pick('sub', '[data-sub]'), foot: pick('foot', '[data-foot]') };
    if (el && el.dataset && el.dataset.spec) { try { Object.assign(spec, JSON.parse(el.dataset.spec)); } catch (e) { } }
    var acc = pick('accent', '[data-accent]'); if (acc) spec.accent = acc;
    return spec;
  }
  function drawShareCard(spec, W, H, C) {
    var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var g = cv.getContext('2d');
    var UX = W / 1080;
    var FFx = C.font || FFD;
    var accent = spec.accent || C.accent, accent2 = C.accent2;
    var seed = hashStr([spec.eyebrow, spec.big, spec.sub, spec.foot].join('|'));
    var rng = mulberry32(seed);
    g.fillStyle = C.bg; g.fillRect(0, 0, W, H);
    // soft glows (concentric circles, works for any CSS colour)
    g.save(); g.fillStyle = accent;
    for (var i = 0; i < 16; i++) { g.globalAlpha = 0.018; g.beginPath(); g.arc(W * 0.86, H * 0.1, W * 0.95 * (1 - i / 16), 0, Math.PI * 2); g.fill(); }
    g.restore();
    g.save(); g.fillStyle = accent2;
    for (var j = 0; j < 12; j++) { g.globalAlpha = 0.012; g.beginPath(); g.arc(W * 0.08, H * 0.92, W * 0.8 * (1 - j / 12), 0, Math.PI * 2); g.fill(); }
    g.restore();
    // arcs bottom-right
    g.save(); g.strokeStyle = accent;
    [0.42, 0.58, 0.74, 0.9].forEach(function (r, k) { g.globalAlpha = 0.16 - k * 0.03; g.lineWidth = 2 * UX; g.beginPath(); g.arc(W * 0.96, H * 0.86, W * r, Math.PI * 1.05, Math.PI * 1.65); g.stroke(); });
    g.globalAlpha = 0.5; g.strokeStyle = accent2; g.lineWidth = 5 * UX; g.beginPath(); g.arc(W * 0.96, H * 0.86, W * 0.5, Math.PI * 1.1, Math.PI * 1.32); g.stroke();
    g.restore();
    // grain
    var nz = document.createElement('canvas'); nz.width = nz.height = 160;
    var ng = nz.getContext('2d'), id = ng.createImageData(160, 160);
    for (var p = 0; p < id.data.length; p += 4) { var v = (rng() * 255) | 0; id.data[p] = id.data[p + 1] = id.data[p + 2] = v; id.data[p + 3] = 40; }
    ng.putImageData(id, 0, 0);
    g.save(); g.fillStyle = g.createPattern(nz, 'repeat'); g.globalCompositeOperation = 'overlay'; g.fillRect(0, 0, W, H); g.restore();
    // frame
    g.save(); g.strokeStyle = C.fg; g.globalAlpha = 0.14; g.lineWidth = 2 * UX; rr(g, 30 * UX, 30 * UX, W - 60 * UX, H - 60 * UX, 44 * UX); g.stroke(); g.restore();
    var setLS = function (v) { try { g.letterSpacing = v; } catch (e) { } };
    var fitSize = function (text, maxW, start, weight, ls) {
      var size = start;
      for (var k = 0; k < 70; k++) {
        g.font = weight + ' ' + size + 'px ' + FFx; setLS(ls || '0px');
        if (g.measureText(text).width <= maxW || size <= 14) break;
        size *= 0.94;
      }
      return size;
    };
    var left = 86 * UX, maxW = W - left * 2;
    g.textBaseline = 'alphabetic';
    // eyebrow
    var eb = String(spec.eyebrow || '').toUpperCase();
    if (eb) {
      var es = fitSize(eb, maxW, 30 * UX, 700, '0.18em');
      g.font = '700 ' + es + 'px ' + FFx; setLS('0.18em'); g.fillStyle = accent2; g.textAlign = 'left';
      g.fillText(eb, left, H * 0.148);
    }
    // big
    var big = String(spec.big != null ? spec.big : '');
    var by = H * 0.43;
    if (big) {
      var bs = fitSize(big, maxW, 400 * UX, 800, '-0.04em');
      g.font = '800 ' + bs + 'px ' + FFx; setLS('-0.04em'); g.textAlign = 'left';
      g.save(); g.fillStyle = accent; g.shadowColor = accent; g.shadowBlur = 70 * UX; g.globalAlpha = 0.55; g.fillText(big, left, by); g.restore();
      g.fillStyle = accent; g.fillText(big, left, by);
      g.fillStyle = accent2; rr(g, left, by + 52 * UX, 120 * UX, 9 * UX, 5 * UX); g.fill();
    }
    setLS('0px');
    // sub
    var curY = by + 142 * UX;
    var sub = String(spec.sub || '');
    if (sub) {
      var sSize = 48 * UX, lines;
      for (var q = 0; q < 4; q++) {
        g.font = '500 ' + sSize + 'px ' + FFx; lines = wrapText(g, sub, maxW);
        if (curY + lines.length * sSize * 1.32 <= H - 430 * UX || sSize <= 30 * UX) break;
        sSize *= 0.9;
      }
      g.fillStyle = C.fg; g.textAlign = 'left'; g.font = '500 ' + sSize + 'px ' + FFx;
      lines.forEach(function (ln, k) { g.fillText(ln, left, curY + k * sSize * 1.32); });
    }
    // foot
    var foot = String(spec.foot || '');
    if (foot) {
      var fSize = 31 * UX, fl;
      g.font = '500 ' + fSize + 'px ' + FFx; fl = wrapText(g, foot, maxW);
      if (fl.length > 3) { fSize = 26 * UX; g.font = '500 ' + fSize + 'px ' + FFx; fl = wrapText(g, foot, maxW); }
      g.fillStyle = C.muted; g.textAlign = 'left'; g.font = '500 ' + fSize + 'px ' + FFx;
      var fy = H - 330 * UX;
      fl.slice(0, 4).forEach(function (ln, k) { g.fillText(ln, left, fy + k * fSize * 1.42); });
    }
    // divider + brand
    g.save(); g.strokeStyle = C.fg; g.globalAlpha = 0.16; g.lineWidth = 1.5 * UX; g.beginPath(); g.moveTo(left, H - 190 * UX); g.lineTo(W - left, H - 190 * UX); g.stroke(); g.restore();
    g.fillStyle = accent; rr(g, left, H - 152 * UX, 22 * UX, 22 * UX, 6 * UX); g.fill();
    g.font = '700 ' + (27 * UX) + 'px ' + FFx; g.fillStyle = C.fg; g.globalAlpha = 0.92; g.textAlign = 'left'; setLS('0.04em');
    g.fillText('TARS · Prompt Wrapped 2026', left + 38 * UX, H - 133 * UX);
    setLS('0px'); g.globalAlpha = 0.55; g.font = '600 ' + (22 * UX) + 'px ' + FFx; g.textAlign = 'right'; g.fillStyle = C.muted;
    g.fillText('2026', W - left, H - 133 * UX);
    g.globalAlpha = 1;
    return cv;
  }
  function openSharePreview(api) {
    Array.prototype.slice.call(document.querySelectorAll('.w-share-overlay')).forEach(function (n) { n.remove(); });
    var ov = document.createElement('div'); ov.className = 'w-share-overlay';
    ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Share card preview');
    var box = document.createElement('div'); box.className = 'w-share-box';
    box.appendChild(api.canvas);
    var actions = document.createElement('div'); actions.className = 'w-share-actions';
    var dl = document.createElement('button'); dl.type = 'button'; dl.className = 'w-btn w-btn-p'; dl.textContent = 'Download PNG';
    var cl = document.createElement('button'); cl.type = 'button'; cl.className = 'w-btn w-btn-s'; cl.textContent = 'Close';
    var status = document.createElement('span'); status.style.cssText = 'font-size:11px;color:var(--muted,#8a8a85)'; status.textContent = api.width + ' × ' + api.height;
    actions.appendChild(dl); actions.appendChild(cl); actions.appendChild(status); box.appendChild(actions); ov.appendChild(box);
    var onKey = function (e) { if (e.key === 'Escape') { e.stopPropagation(); close(); } };
    function close() { ov.remove(); document.removeEventListener('keydown', onKey, true); api._ov = null; }
    dl.addEventListener('click', function () {
      dl.disabled = true; status.textContent = 'Rendering…';
      api.download().then(function (sz) { status.textContent = 'Saved · ' + Math.round((sz || 0) / 1024) + ' KB'; dl.disabled = false; })
        .catch(function () { status.textContent = 'Download failed'; dl.disabled = false; });
    });
    cl.addEventListener('click', close);
    ov.addEventListener('click', function (e) { if (e.target === ov) close(); });
    document.addEventListener('keydown', onKey, true);
    document.body.appendChild(ov);
    api._ov = ov; api._close = close;
    return ov;
  }
  /* Wrapped.shareCard(el, {spec|dom attrs, filename, width, height, preview}) */
  function shareCard(el, opts) {
    opts = opts || {};
    el = elOf(el);
    var W = opts.width || 1080, H = opts.height || 1920;
    var C = cssVars(el || document.documentElement);
    C.font = (el && getComputedStyle(el).fontFamily) || FFD;
    var spec = opts.spec ? Object.assign({}, opts.spec) : readSpec(el);
    var canvas = drawShareCard(spec, W, H, C);
    var api = {
      canvas: canvas, spec: spec, width: W, height: H, filename: opts.filename || 'tars-prompt-wrapped-2026.png',
      _close: null, _ov: null,
      toBlob: function () { return new Promise(function (res) { canvas.toBlob(function (b) { res(b); }, 'image/png'); }); },
      dataUrl: function () { return canvas.toDataURL('image/png'); },
      redraw: function () { api.canvas = canvas = drawShareCard(spec, W, H, C); if (api._ov) openSharePreview(api); return canvas; },
      download: function () {
        return api.toBlob().then(function (b) {
          if (!b) throw new Error('PNG encode failed');
          var url = URL.createObjectURL(b), a = document.createElement('a');
          a.href = url; a.download = api.filename; a.style.display = 'none';
          document.body.appendChild(a); a.click(); a.remove();
          setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
          return b.size;
        });
      },
      openPreview: function () { return openSharePreview(api); },
      close: function () { if (api._close) api._close(); }
    };
    if (opts.preview !== false) openSharePreview(api);
    return api;
  }

  /* ============================================================
   * 6. SOUND — tiny WebAudio synth, off by default, silent without a gesture
   * ============================================================ */
  var snd = {
    enabled: false, ctx: null, master: null,
    init: function () {
      if (this.ctx) { if (this.ctx.state === 'suspended') { try { this.ctx.resume().catch(function () { }); } catch (e) { } } return this.ctx; }
      if (navigator.userActivation && !navigator.userActivation.isActive) return null;
      var AC = global.AudioContext || global.webkitAudioContext;
      if (!AC) return null;
      try {
        this.ctx = new AC();
        this.master = this.ctx.createGain(); this.master.gain.value = 0.5; this.master.connect(this.ctx.destination);
      } catch (e) { this.ctx = null; }
      return this.ctx;
    },
    ok: function () { return this.enabled && this.ctx && this.ctx.state === 'running'; },
    tone: function (f0, f1, t0, dur, type, vol) {
      if (!this.ok()) return;
      var c = this.ctx, t = c.currentTime + t0;
      var o = c.createOscillator(), g = c.createGain();
      o.type = type || 'sine';
      o.frequency.setValueAtTime(f0, t);
      if (f1 && f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + dur);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.linearRampToValueAtTime(vol == null ? 0.07 : vol, t + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g); g.connect(this.master);
      o.start(t); o.stop(t + dur + 0.03);
    },
    tick: function () { this.tone(1400, 900, 0, 0.05, 'triangle', 0.03); },
    click: function () { this.tone(392, 392, 0, 0.22, 'triangle', 0.06); this.tone(311.1, 293.7, 0.095, 0.42, 'sine', 0.075); },
    whoosh: function () {
      if (!this.ok()) return;
      var c = this.ctx, t = c.currentTime;
      var len = Math.floor(c.sampleRate * 0.4);
      var buf = c.createBuffer(1, len, c.sampleRate), d = buf.getChannelData(0);
      for (var i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len);
      var src = c.createBufferSource(); src.buffer = buf;
      var f = c.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 1.2;
      f.frequency.setValueAtTime(500, t); f.frequency.exponentialRampToValueAtTime(2400, t + 0.3);
      var g = c.createGain();
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.05, t + 0.06); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.38);
      src.connect(f); f.connect(g); g.connect(this.master); src.start(t);
    },
    bind: function () {
      if (this._bound) return;
      this._bound = true;
      var self = this;
      var onGesture = function () { self.init(); };
      document.addEventListener('pointerdown', onGesture, { passive: true, capture: true });
      document.addEventListener('keydown', onGesture, { capture: true });
      document.addEventListener('click', function (e) {
        if (!self.enabled) return;
        var b = e.target && e.target.closest && e.target.closest('button, a, [role="button"], [data-sound]');
        if (b) self.click();
      }, true);
    }
  };
  function sound(opts) {
    opts = opts || {};
    snd.enabled = opts.enabled === true;
    if (snd.enabled) snd.bind();
    return {
      get enabled() { return snd.enabled; },
      tick: function () { snd.tick(); },
      click: function () { snd.click(); },
      whoosh: function () { snd.whoosh(); },
      disable: function () { snd.enabled = false; }
    };
  }

  /* ---------- exports ---------- */
  global.Wrapped = {
    version: VERSION,
    deck: deck,
    reveal: playReveal,
    heatmap: heatmap,
    bars: bars,
    stack: stack,
    dial: dial,
    histogram: histogram,
    cloud: cloud,
    timeline: timeline,
    dualLimit: dualLimit,
    confetti: confetti,
    shareCard: shareCard,
    sound: sound,
    reducedMotion: reduced
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', injectCSS);
  else injectCSS();
  injectCSS();
})(window);
