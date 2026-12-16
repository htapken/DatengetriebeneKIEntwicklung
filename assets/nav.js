/* Navigationsleiste für alle Seiten, schwebende Knöpfe auf Folien, Start des KI-Tutors (assets/tutor.js). Wird über assets/loader.html eingebunden. */
(function () {
  if (window.__dsNav) return; window.__dsNav = 1;
  var SECT = ['vorlesung', 'skript', 'uebung', 'praktikum', 'tutorials', 'loesungen'];
  var segs = location.pathname.split('/'), idx = -1;
  for (var k = 0; k < segs.length - 1; k++) { if (segs[k] === 'en' || SECT.indexOf(segs[k]) >= 0) { idx = k; break; } }
  var ROOT = (idx >= 0 ? segs.slice(0, idx) : segs.slice(0, -1)).join('/') + '/';
  var EN = idx >= 0 && segs[idx] === 'en';
  var BASE = ROOT + (EN ? 'en/' : '');
  var rest = location.pathname.slice((ROOT + (EN ? 'en/' : '')).length);
  var SEC = rest.split('/')[0] || '';
  if (/^(index\.html)?$/.test(SEC)) SEC = 'index';
  var SLIDES = !!document.querySelector('.reveal') || /\/vorlesung\/vl\d+\.html$/.test(location.pathname);
  var T = {
    de: { start: 'Start', vor: 'Vorlesung', skr: 'Lernskript', pra: 'Praktikum', lp: 'Lernpfade', tut: 'Tutorials', plan: 'Ablaufplan', dl: 'Downloads', tutor: '🎓 KI-Tutor', term: 'Termin ', menu: 'Menü', pov: 'Übersicht', pbl: 'Blatt ', pbr: 'Projektbericht', pab: 'Abgabebogen', other: 'EN', otherT: 'English version', title: 'Datengetriebene (KI-)Entwicklung', anh: 'Folien als Anhang', alle: 'Alle Tutorials' },
    en: { start: 'Home', vor: 'Slides', skr: 'Study script', pra: 'Lab', lp: 'Exercises', tut: 'Tutorials', plan: 'Schedule', dl: 'Downloads', tutor: '🎓 AI tutor', term: 'Session ', menu: 'Menu', pov: 'Overview', pbl: 'Sheet ', pbr: 'Project report', pab: 'Submission form', other: 'DE', otherT: 'Deutsche Version', title: 'Data-driven (AI) Development', anh: 'Slides as appendix', alle: 'All tutorials' }
  }[EN ? 'en' : 'de'];
  var TUTS = [['numpy_pandas', 'NumPy und pandas'], ['scipy_signal', 'SciPy: Spektren'], ['sklearn', 'scikit-learn'], ['sql_python', 'SQL aus Python'], ['onnx', 'ONNX Runtime'], ['pytest', 'pytest']];
  var titles = {};

  function a(href, html, cls) { return '<a href="' + href + '"' + (cls ? ' class="' + cls + '"' : '') + '>' + html + '</a>'; }
  function termList(dir, prefix, ext) {
    var h = '';
    for (var n = 1; n <= 11; n++) { var nn = (n < 10 ? '0' : '') + n; h += a(BASE + dir + '/' + prefix + nn + '.html', '<b>' + n + '</b> ' + esc(titles[n] || (T.term + n))); }
    return h;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function items() {
    var L = [];
    L.push({ key: 'index', label: T.start, href: BASE + 'index.html' });
    L.push({ key: 'vorlesung', label: T.vor, menu: termList('vorlesung', 'vl') });
    L.push({ key: 'skript', label: T.skr, menu: termList('skript', 'vl') + (EN ? '' : '<div class="ds-sep"></div><h4 style="margin:2px 10px;font-size:12px;color:#5b7384">' + T.anh + '</h4>' + [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(function (n) { var nn = (n < 10 ? '0' : '') + n; return '<a style="display:inline-block;padding:3px 8px" href="' + BASE + 'skript/folien-vl' + nn + '.html">' + n + '</a>'; }).join('')) });
    if (!EN) {
      var p = a(BASE + 'praktikum/index.html', '<b>★</b> ' + T.pov) + [1, 2, 3, 4, 5].map(function (b) { return a(BASE + 'praktikum/blatt' + b + '.html', '<b>' + b + '</b> ' + T.pbl + b); }).join('') +
        '<div class="ds-sep"></div>' + a(BASE + 'praktikum/index.html#projektbericht', '<b>▣</b> ' + T.pbr) + a(BASE + 'praktikum/downloads/Abgabebogen.docx', '<b>⬇</b> ' + T.pab);
      L.push({ key: 'praktikum', label: T.pra, menu: p });
    }
    L.push({ key: 'uebung', label: T.lp, menu: a(BASE + 'uebung/index.html', '<b>★</b> ' + T.pov) + '<div class="ds-sep"></div>' + termList('uebung', 'ub') });
    if (!EN) L.push({ key: 'tutorials', label: T.tut, menu: a(BASE + 'tutorials/index.html', '<b>★</b> ' + T.alle) + '<div class="ds-sep"></div>' + TUTS.map(function (t) { return a(BASE + 'tutorials/' + t[0] + '.html', t[1]); }).join('') });
    L.push({ key: 'plan', label: T.plan, href: BASE + 'plan.html' });
    L.push({ key: 'downloads', label: T.dl, href: BASE + 'downloads.html' });
    return L;
  }
  function otherLang() {
    if (EN) { var p = ROOT + rest; return p; }
    if (['vorlesung', 'skript', 'uebung'].indexOf(SEC) >= 0 || SEC === 'plan.html' || SEC === 'downloads.html') {
      var r = rest.replace(/^skript\/folien-/, 'skript/'); return ROOT + 'en/' + r;
    }
    return ROOT + 'en/index.html';
  }

  function buildBar() {
    var nav = document.createElement('nav'); nav.className = 'ds-nav'; nav.setAttribute('aria-label', T.menu);
    var h = '<div class="ds-nav-in"><a class="ds-title" href="' + BASE + 'index.html">11M2000</a><button class="ds-burger" aria-label="' + T.menu + '" aria-expanded="false">☰</button><div class="ds-links">';
    items().forEach(function (it) {
      var akt = (SEC === it.key || (it.key === 'plan' && SEC === 'plan.html') || (it.key === 'downloads' && SEC === 'downloads.html') || (it.key === 'index' && SEC === 'index') || (it.key === 'skript' && SEC === 'skript') || (it.key === 'uebung' && SEC === 'loesungen')) ? ' aktiv' : '';
      if (it.menu) h += '<div class="ds-item hat' + akt + '"><a class="ds-top" href="' + BASE + it.key + (it.key === 'praktikum' || it.key === 'uebung' || it.key === 'tutorials' ? '/index.html' : '/vl01.html') + '" aria-haspopup="true">' + it.label + '<span class="car">▾</span></a><div class="ds-menu">' + it.menu + '</div></div>';
      else h += '<div class="ds-item' + akt + '">' + a(it.href, it.label, 'ds-top') + '</div>';
    });
    h += '</div><span class="ds-fill"></span><a class="ds-lang" title="' + T.otherT + '" href="' + otherLang() + '">' + T.other + '</a><button class="ds-tutorbtn" type="button">' + T.tutor + '</button></div>';
    nav.innerHTML = h;
    var burger = nav.querySelector('.ds-burger');
    burger.addEventListener('click', function () { var o = nav.classList.toggle('offen'); burger.setAttribute('aria-expanded', o); });
    nav.querySelectorAll('.ds-item.hat > .ds-top').forEach(function (t) {
      t.addEventListener('click', function (e) {
        if (window.matchMedia('(max-width: 980px)').matches) { e.preventDefault(); t.parentNode.classList.toggle('open'); }
      });
    });
    nav.querySelector('.ds-tutorbtn').addEventListener('click', openTutor);
    return nav;
  }

  function buildFloat() {
    var f = document.createElement('div'); f.className = 'ds-float';
    f.innerHTML = '<button type="button" class="ds-m" title="' + T.menu + '" aria-label="' + T.menu + '">☰</button><button type="button" class="ds-t" title="' + T.tutor.replace('🎓 ', '') + ' (Alt+T)" aria-label="' + T.tutor + '">🎓</button>';
    var d = document.createElement('div'); d.className = 'ds-drawer';
    function fill() {
      var h = '<a href="' + BASE + 'index.html"><b>⌂</b> ' + T.start + '</a><a href="' + BASE + 'plan.html"><b>▤</b> ' + T.plan + '</a><a href="' + BASE + 'downloads.html"><b>⬇</b> ' + T.dl + '</a>';
      h += '<h4>' + T.vor + '</h4>' + termList('vorlesung', 'vl') + '<h4>' + T.skr + '</h4>' + termList('skript', 'vl') + '<h4>' + T.lp + '</h4>' + termList('uebung', 'ub');
      if (!EN) h += '<h4>' + T.pra + '</h4>' + a(BASE + 'praktikum/index.html', '<b>★</b> ' + T.pov) + [1, 2, 3, 4, 5].map(function (b) { return a(BASE + 'praktikum/blatt' + b + '.html', '<b>' + b + '</b> ' + T.pbl + b); }).join('') + '<h4>' + T.tut + '</h4>' + a(BASE + 'tutorials/index.html', '<b>★</b> ' + T.alle);
      h += '<h4>' + T.other + '</h4>' + a(otherLang(), T.otherT);
      d.innerHTML = h;
    }
    fill(); d._fill = fill;
    f.querySelector('.ds-m').addEventListener('click', function (e) { e.stopPropagation(); d.classList.toggle('offen'); });
    f.querySelector('.ds-t').addEventListener('click', function (e) { e.stopPropagation(); d.classList.remove('offen'); openTutor(); });
    document.addEventListener('click', function (e) { if (!d.contains(e.target)) d.classList.remove('offen'); });
    ['keydown', 'keyup', 'keypress'].forEach(function (ev) { d.addEventListener(ev, function (e) { e.stopPropagation(); }); });
    document.body.appendChild(f); document.body.appendChild(d);
    return d;
  }

  var tutorLoading = null;
  function openTutor(pre) {
    function go() { window.DSTutor && window.DSTutor.open(pre); }
    if (window.DSTutor) return go();
    if (!tutorLoading) tutorLoading = new Promise(function (res, rej) {
      var s = document.createElement('script'); s.src = ROOT + 'assets/tutor.js'; s.onload = res; s.onerror = rej; document.head.appendChild(s);
    });
    tutorLoading.then(go);
  }
  window.DSNav = { root: ROOT, base: BASE, en: EN, openTutor: openTutor };

  function init() {
    var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = ROOT + 'assets/tools.css'; document.head.appendChild(css);
    var drawer = null, bar = null;
    if (SLIDES) drawer = buildFloat();
    else {
      bar = buildBar();
      document.body.insertBefore(bar, document.body.firstChild);
      var fab = document.createElement('button'); fab.className = 'dt-fab'; fab.type = 'button'; fab.textContent = T.tutor; fab.addEventListener('click', function () { openTutor(); });
      document.body.appendChild(fab);
    }
    document.addEventListener('keydown', function (e) { if (e.altKey && !e.ctrlKey && !e.metaKey && (e.key === 't' || e.key === 'T')) { e.preventDefault(); openTutor(); } });
    fetch(ROOT + 'assets/tutor/nav-' + (EN ? 'en' : 'de') + '.json').then(function (r) { return r.json(); }).then(function (j) {
      titles = j;
      if (bar) { var nb = buildBar(); bar.parentNode.replaceChild(nb, bar); bar = nb; }
      if (drawer) drawer._fill();
    }).catch(function () { });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
