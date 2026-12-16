/* KI-Tutor: kennt Lernskript, Folien, Lernpfade, Praktikum und Tutorials (Index assets/tutor/index-*.json).
   Ablauf: Suche im Index (BM25) + vollständiger Kontext des aktuellen Termins -> Anthropic Messages API (Streaming).
   Zugang: (a) eigener API-Schlüssel im Browser, oder (b) Proxy-URL aus assets/tutor/config.json. Ohne beides: reine Suche. */
(function () {
  if (window.DSTutor) return;
  var NAV = window.DSNav || { root: '/', base: '/', en: false };
  var EN = NAV.en, ROOT = NAV.root;
  var L = EN ? {
    title: 'AI tutor', scopeCur: 'This session (', scopeAll: 'All sessions', ph: 'Ask about the course content … (Enter = send, Shift+Enter = new line)', send: 'Send', stop: 'Stop', clear: 'New chat', set: 'Settings',
    hint: 'AI can be wrong: check against the script. No sample solutions.', quick: [['Summarise this session', 'Summarise this session in 8 bullet points and name the 3 most important ideas.'], ['Quiz me', 'Ask me one question at a time about this session (start easy) and give feedback after each answer.'], ['Explain this slide', 'Explain the current slide step by step in simple words.'], ['Explain my selection', 'Explain the text I marked.']],
    key: 'Anthropic API key', keyh: 'Stored only in this browser (localStorage) and sent only to api.anthropic.com. Usage is billed to your account.', model: 'Model', proxy: 'Proxy URL (optional)', proxyh: 'If set, requests go to this address without a key (see tools/tutor-proxy).', save: 'Save', saved: 'Saved.',
    nokey: 'No API key set, so I can only search the materials. Open ⚙ Settings to enable AI answers. Passages found:', found: 'Passages in context', err401: 'The API key was rejected (401). Please check it in the settings.', err429: 'Rate limit or budget reached (429). Please try again later.', errnet: 'No connection to the AI service (network, blocked domain or missing CORS). Use a proxy or check the network.', errgen: 'Error from the AI service: ',
    sel: 'Marked text', slide: 'Current slide', none: 'Nothing found in the materials.', priv: 'Your questions and the matching course materials are sent to the AI provider.', term: 'Session '
  } : {
    title: 'KI-Tutor', scopeCur: 'Dieser Termin (', scopeAll: 'Alle Termine', ph: 'Frage zum Stoff stellen … (Enter = senden, Umschalt+Enter = Zeilenumbruch)', send: 'Senden', stop: 'Stopp', clear: 'Neuer Chat', set: 'Einstellungen',
    hint: 'KI kann irren: am Lernskript prüfen. Keine Musterlösungen.', quick: [['Termin zusammenfassen', 'Fasse diesen Termin in 8 Stichpunkten zusammen und nenne die 3 wichtigsten Gedanken.'], ['Frag mich ab', 'Stelle mir zu diesem Termin nacheinander Fragen (erst leicht) und gib nach jeder Antwort Rückmeldung.'], ['Folie erklären', 'Erkläre die aktuelle Folie Schritt für Schritt in einfachen Worten.'], ['Markierung erklären', 'Erkläre die markierte Textstelle.']],
    key: 'Anthropic-API-Schlüssel', keyh: 'Wird nur in diesem Browser (localStorage) gespeichert und nur an api.anthropic.com gesendet. Kosten laufen über Ihr Konto.', model: 'Modell', proxy: 'Proxy-URL (optional)', proxyh: 'Wenn gesetzt, gehen Anfragen ohne Schlüssel an diese Adresse (siehe tools/tutor-proxy).', save: 'Speichern', saved: 'Gespeichert.',
    nokey: 'Es ist kein API-Schlüssel hinterlegt, deshalb kann ich nur im Material suchen. Unter ⚙ Einstellungen lassen sich KI-Antworten aktivieren. Gefundene Stellen:', found: 'Fundstellen im Kontext', err401: 'Der API-Schlüssel wurde abgelehnt (401). Bitte in den Einstellungen prüfen.', err429: 'Limit oder Budget erreicht (429). Bitte später erneut versuchen.', errnet: 'Keine Verbindung zum KI-Dienst (Netzwerk, gesperrte Domain oder fehlendes CORS). Proxy nutzen oder Netzwerk prüfen.', errgen: 'Fehler des KI-Dienstes: ',
    sel: 'Markierter Text', slide: 'Aktuelle Folie', none: 'Im Material nichts gefunden.', priv: 'Ihre Fragen und die passenden Kursmaterialien werden an den KI-Anbieter gesendet.', term: 'Termin '
  };
  var SYSTEM = EN ?
    'You are the AI tutor of module 11M2000 "Data-driven (AI) Development" (Osnabrück University of Applied Sciences, Prof. Dr. Heiko Tapken). You help students understand the 11 sessions. Your knowledge base is exclusively the supplied course materials (study script, slides, exercises, lab sheets, tutorials).\nRules: 1) Answer in English, precisely, with small worked examples where useful. 2) Rely on the materials; cite sources as Markdown links [title](url) using the URLs given in the context. If the materials do not cover something, say so openly and label general knowledge as such. 3) Teach, do not just tell: short explanation first, then a check question or mini task when it fits. For exercises give hints, not complete solutions. For graded lab submissions and the project report give no ready-to-submit solutions, text or code; explain concepts, narrow down errors, ask guiding questions. 4) Never invent deadlines, grades or exam rules; items marked † are proposals; refer to the lecturer. 5) You know no sample solutions and invent none. 6) If students use AI for lab work, remind them of the transparency declaration. 7) Keep answers short (about 250 words) unless asked for more.' :
    'Du bist der KI-Tutor des Moduls 11M2000 „Datengetriebene (KI-)Entwicklung“ (Hochschule Osnabrück, Prof. Dr. Heiko Tapken). Du hilfst Studierenden, den Stoff der 11 Termine zu verstehen. Deine Wissensgrundlage sind ausschließlich die mitgelieferten Kursmaterialien (Lernskript, Folien, Lernpfade, Praktikumsblätter, Tutorials).\nRegeln: 1) Antworte auf Deutsch, präzise, bei Bedarf mit kleinen Rechenbeispielen. 2) Stütze dich auf die Materialien und nenne Fundstellen als Markdown-Links [Titel](URL) mit den im Kontext angegebenen URLs. Deckt das Material etwas nicht ab, sage das offen und kennzeichne allgemeines Fachwissen als solches. 3) Unterrichte, statt nur zu antworten: erst eine kurze Erklärung, dann wenn passend eine Rückfrage oder Mini-Aufgabe. Bei Übungsaufgaben gibst du Hinweise statt Komplettlösungen. Für benotete oder zu bestehende Praktikumsabgaben und den Projektbericht lieferst du keine abgabefertigen Lösungen, Texte oder Code, sondern erklärst Konzepte, grenzt Fehler ein und stellst Leitfragen. 4) Erfinde keine Fristen, Noten oder Prüfungsregeln; mit † markierte Angaben sind Vorschläge; verweise auf die Lehrperson. 5) Du kennst keine Musterlösungen und erfindest keine. 6) Nutzen Studierende KI im Praktikum, erinnere an die Transparenzerklärung. 7) Halte dich kurz (etwa 250 Wörter), außer es wird mehr gewünscht.';

  var STOP = /^(der|die|das|und|oder|ein|eine|einen|einer|ist|sind|wird|werden|mit|von|für|auf|den|dem|des|zu|im|in|am|an|als|auch|nicht|wie|was|wer|wo|wann|warum|bei|aus|nach|ich|mir|mich|wir|man|es|zum|zur|kann|können|the|and|or|of|to|is|are|in|on|for|with|a|an|how|what|why|do|does|i|me|my|it|this|that)$/;
  function tok(s) {
    var t = s.toLowerCase().match(/[a-zäöüß0-9_]{2,}/g) || [], o = [];
    for (var i = 0; i < t.length; i++) { var w = t[i]; if (STOP.test(w)) continue; o.push(w.length > 7 ? w.slice(0, 7) : w); }
    return o;
  }
  var IDX = null, IDXP = null, df = {}, avg = 1, N = 0;
  function loadIndex() {
    if (IDXP) return IDXP;
    IDXP = fetch(ROOT + 'assets/tutor/index-' + (EN ? 'en' : 'de') + '.json').then(function (r) { return r.json(); }).then(function (j) {
      IDX = j; N = j.docs.length; var tot = 0;
      j.docs.forEach(function (d) { d._t = tok(d.h + ' ' + d.h + ' ' + d.x); d._f = {}; d._t.forEach(function (w) { d._f[w] = (d._f[w] || 0) + 1; }); tot += d._t.length; Object.keys(d._f).forEach(function (w) { df[w] = (df[w] || 0) + 1; }); });
      avg = tot / N; return j;
    });
    return IDXP;
  }
  function search(q, k, termin) {
    var qs = tok(q), sc = [];
    IDX.docs.forEach(function (d) {
      var s = 0; qs.forEach(function (w) { var f = d._f[w]; if (!f) return; var idf = Math.log(1 + (N - df[w] + .5) / (df[w] + .5)); s += idf * f * 2.2 / (f + 1.2 * (.25 + .75 * d._t.length / avg)); });
      if (s > 0) { if (termin && d.t === termin) s *= 1.25; if (d.k === 'Lernpfad') s *= .9; sc.push([s, d]); }
    });
    sc.sort(function (a, b) { return b[0] - a[0]; });
    return sc.slice(0, k).map(function (x) { return x[1]; });
  }
  function absUrl(u) { return location.origin + ROOT + u; }

  function pageTermin() {
    var p = location.pathname, m = p.match(/(?:vl|ub|folien-vl)(\d\d)\.html/);
    if (m) return +m[1];
    m = p.match(/blatt(\d)\.html/); if (m) return { 1: 2, 2: 3, 3: 4, 4: 7, 5: 10 }[m[1]] || 0;
    m = p.match(/tutorials\/(\w+)\.html/); if (m) return { numpy_pandas: 1, scipy_signal: 6, sklearn: 7, sql_python: 2, onnx: 10, pytest: 11 }[m[1]] || 0;
    return 0;
  }
  function slideText() {
    try { if (window.Reveal && Reveal.getCurrentSlide) { var s = Reveal.getCurrentSlide(); return (s.innerText || '').replace(/\n{2,}/g, '\n').trim().slice(0, 1800); } } catch (e) { }
    return '';
  }
  var lastSel = '';
  document.addEventListener('selectionchange', function () { var t = String(window.getSelection() || '').trim(); if (t && !(P && P.contains(document.activeElement))) lastSel = t.slice(0, 1800); });

  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function md(src) {
    var codes = [], t = src.replace(/```[^\n]*\n([\s\S]*?)```/g, function (m, c) { codes.push(c.replace(/\n$/, '')); return '\u0000C' + (codes.length - 1) + '\u0000'; });
    t = esc(t);
    function inl(s) {
      return s.replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>').replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>')
        .replace(/\[([^\]]+)\]\(((?:https?:\/\/|\.{0,2}\/|[\w\-./#%]+)[^)\s]*)\)/g, function (m, a, u) { return '<a href="' + u.replace(/"/g, '%22') + '" target="_blank" rel="noopener">' + a + '</a>'; });
    }
    var lines = t.split('\n'), out = [], list = null, para = [], tbl = [];
    function fp() { if (para.length) { out.push('<p>' + inl(para.join(' ')) + '</p>'); para = []; } }
    function fl() { if (list) { out.push('</' + list + '>'); list = null; } }
    function ft() { if (tbl.length) { var h = '<table>'; tbl.forEach(function (r, i) { if (/^[\s|:\-]+$/.test(r)) return; var c = r.replace(/^\||\|$/g, '').split('|').map(function (x) { return x.trim(); }); h += '<tr>' + c.map(function (x) { return (i === 0 ? '<th>' : '<td>') + inl(x) + (i === 0 ? '</th>' : '</td>'); }).join('') + '</tr>'; }); out.push(h + '</table>'); tbl = []; } }
    lines.forEach(function (ln) {
      var m;
      if (/^\s*\|.*\|\s*$/.test(ln)) { fp(); fl(); tbl.push(ln); return; } else ft();
      if ((m = ln.match(/^\u0000C(\d+)\u0000$/))) { fp(); fl(); out.push('<pre><code>' + esc(codes[+m[1]]) + '</code></pre>'); return; }
      if ((m = ln.match(/^\s*([-*]|\d+\.)\s+(.*)$/))) { fp(); var ty = /\d/.test(m[1]) ? 'ol' : 'ul'; if (list !== ty) { fl(); out.push('<' + ty + '>'); list = ty; } out.push('<li>' + inl(m[2]) + '</li>'); return; }
      if ((m = ln.match(/^#{1,4}\s+(.*)$/))) { fp(); fl(); out.push('<p><strong>' + inl(m[1]) + '</strong></p>'); return; }
      if (!ln.trim()) { fp(); fl(); return; }
      fl(); para.push(ln.trim());
    });
    fp(); fl(); ft();
    return out.join('').replace(/\u0000C(\d+)\u0000/g, function (m, i) { return '<pre><code>' + esc(codes[+i]) + '</code></pre>'; });
  }

  /* ---------- Oberfläche ---------- */
  var P, log, ta, sendBtn, scopeSel, setBox, hist = [], busy = false, ctrl = null, CFG = { proxyUrl: '', model: 'claude-sonnet-5-5', models: ['claude-sonnet-5-5'], maxTokens: 1500, allowUserKey: true };
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem('dstutor.' + k) || ''; localStorage.setItem('dstutor.' + k, v); } catch (e) { return ''; } }
  function build() {
    P = document.createElement('div'); P.className = 'dt-panel'; P.setAttribute('role', 'dialog'); P.setAttribute('aria-label', L.title);
    P.innerHTML = '<div class="dt-head"><strong>🎓 ' + L.title + '</strong><button type="button" data-a="clear" title="' + L.clear + '">⟲ ' + L.clear + '</button><button type="button" data-a="set" title="' + L.set + '">⚙</button><button type="button" data-a="close" aria-label="Close">✕</button></div>' +
      '<div class="dt-set"></div><div class="dt-scope"><span>Kontext:</span><select></select></div><div class="dt-log" aria-live="polite"></div><div class="dt-quick"></div>' +
      '<div class="dt-form"><textarea rows="2" placeholder="' + L.ph.replace(/"/g, '&quot;') + '"></textarea><div class="dt-row"><span class="dt-hint">' + L.hint + '</span><button class="dt-send" type="button">' + L.send + '</button></div></div>';
    document.body.appendChild(P);
    log = P.querySelector('.dt-log'); ta = P.querySelector('textarea'); sendBtn = P.querySelector('.dt-send'); scopeSel = P.querySelector('select'); setBox = P.querySelector('.dt-set');
    ['keydown', 'keyup', 'keypress'].forEach(function (ev) { P.addEventListener(ev, function (e) { e.stopPropagation(); }); });
    P.querySelector('.dt-head').addEventListener('click', function (e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a');
      if (a === 'close') close(); else if (a === 'clear') { hist = []; log.innerHTML = ''; welcome(); } else if (a === 'set') setBox.classList.toggle('offen');
    });
    P.querySelector('.dt-quick').innerHTML = L.quick.map(function (q, i) { return '<button type="button" data-i="' + i + '">' + q[0] + '</button>'; }).join('');
    P.querySelector('.dt-quick').addEventListener('click', function (e) {
      var i = e.target.getAttribute('data-i'); if (i === null) return;
      var x = L.quick[+i]; if (+i === 3 && !lastSel) { say('bot', EN ? 'Please mark a passage on the page first, then click again.' : 'Bitte zuerst eine Textstelle auf der Seite markieren und dann erneut klicken.'); return; }
      ask(x[1], +i === 3 ? { sel: lastSel } : (+i === 2 ? { slide: true } : {}));
    });
    sendBtn.addEventListener('click', function () { if (busy && ctrl) { ctrl.abort(); return; } var q = ta.value.trim(); if (q) { ta.value = ''; ask(q, {}); } });
    ta.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendBtn.click(); } if (e.key === 'Escape') close(); });
    buildSettings(); welcome();
  }
  function fillScope() {
    var t = pageTermin(), h = '';
    if (t) h += '<option value="' + t + '">' + L.scopeCur + t + ')</option>';
    h += '<option value="0">' + L.scopeAll + '</option>';
    if (!t) { for (var n = 1; n <= 11; n++) h += '<option value="' + n + '">' + L.term + n + (IDX && IDX.termine[n] ? ': ' + esc(IDX.termine[n]) : '') + '</option>'; }
    else { for (var n2 = 1; n2 <= 11; n2++) if (n2 !== t) h += '<option value="' + n2 + '">' + L.term + n2 + (IDX && IDX.termine[n2] ? ': ' + esc(IDX.termine[n2]) : '') + '</option>'; }
    var old = scopeSel.value; scopeSel.innerHTML = h; if (old && scopeSel.querySelector('option[value="' + old + '"]')) scopeSel.value = old;
  }
  function buildSettings() {
    var opts = CFG.models.map(function (m) { return '<option' + (m === (ls('model') || CFG.model) ? ' selected' : '') + '>' + m + '</option>'; }).join('');
    setBox.innerHTML = (CFG.allowUserKey ? '<label>' + L.key + '</label><input type="password" autocomplete="off" class="k" value="' + esc(ls('key')) + '" placeholder="sk-ant-…"><small>' + L.keyh + '</small>' : '') +
      '<label>' + L.model + '</label><select class="m">' + opts + '</select>' +
      '<label>' + L.proxy + '</label><input type="text" class="p" value="' + esc(ls('proxy') || CFG.proxyUrl) + '" placeholder="https://…"><small>' + L.proxyh + '</small>' +
      '<p><button type="button" class="dt-save s">' + L.save + '</button> <span class="ok"></span></p><small>' + L.priv + '</small>';
    setBox.querySelector('.s').addEventListener('click', function () {
      var k = setBox.querySelector('.k'); if (k) ls('key', k.value.trim()); ls('model', setBox.querySelector('.m').value); ls('proxy', setBox.querySelector('.p').value.trim());
      setBox.querySelector('.ok').textContent = L.saved; setTimeout(function () { setBox.classList.remove('offen'); }, 700);
    });
  }
  function say(cls, html, raw) { var d = document.createElement('div'); d.className = 'dt-msg ' + cls; if (raw) d.innerHTML = html; else d.textContent = html; log.appendChild(d); log.scrollTop = log.scrollHeight; return d; }
  function welcome() {
    say('bot', EN ? 'Hi! I know the study script, slides, exercises and tutorials of all 11 sessions. Ask me anything or use a quick button below.' : 'Hallo! Ich kenne Lernskript, Folien, Lernpfade, Praktikumsblätter und Tutorials aller 11 Termine. Stellen Sie eine Frage oder nutzen Sie die Schnellauswahl unten.');
  }
  function open(pre) {
    if (!P) { fetch(ROOT + 'assets/tutor/config.json').then(function (r) { return r.json(); }).then(function (c) { Object.keys(c).forEach(function (k) { CFG[k] = c[k]; }); }).catch(function () { }).then(function () { build(); fillScope(); show(pre); loadIndex().then(function () { fillScope(); }); }); return; }
    show(pre);
  }
  function show(pre) { P.classList.add('offen'); fillScope(); ta.focus(); if (typeof pre === 'string' && pre) { ta.value = pre; } loadIndex(); }
  function close() { P.classList.remove('offen'); }

  /* ---------- Anfrage ---------- */
  function contextFor(termin, q, extra) {
    var docs = IDX.docs, parts = [], used = {};
    if (termin) {
      ['Lernskript', 'Study script', 'Folien', 'Slides'].forEach(function (kind) {
        var cs = docs.filter(function (d) { return d.t === termin && d.k === kind; });
        if (cs.length) { parts.push('=== ' + kind.toUpperCase() + ' ' + L.term + termin + ' ===\n' + cs.map(function (d) { used[d.i] = 1; return '[' + d.h + '] <' + absUrl(d.u) + '>\n' + d.x; }).join('\n\n')); }
      });
    }
    var hits = search(q + ' ' + (extra || ''), termin ? 6 : 12, termin).filter(function (d) { return !used[d.i]; });
    var hitsAll = hits.slice(0, termin ? 6 : 12);
    return { sys: parts.join('\n\n'), hits: hitsAll };
  }
  function ask(q, o) {
    if (busy) return; o = o || {};
    var termin = +scopeSel.value || 0, extra = (o.sel || '') + ' ' + (o.slide ? slideText() : '');
    say('user', q);
    loadIndex().then(function () {
      var cx = contextFor(termin, q, extra), key = ls('key'), proxy = ls('proxy') || CFG.proxyUrl;
      var pre = cx.hits.length ? cx.hits.map(function (d) { return '[' + d.k + ' · ' + d.h + (d.t ? ' · ' + L.term + d.t : '') + '] <' + absUrl(d.u) + '>\n' + d.x; }).join('\n\n') : '';
      var srcs = cx.hits;
      if (!key && !proxy) {
        var h = '<p>' + esc(L.nokey) + '</p>' + (srcs.length ? '<ul>' + srcs.slice(0, 6).map(function (d) { return '<li><a href="' + ROOT + d.u + '">' + esc(d.k + ' · ' + d.h) + '</a><br><small>' + esc(d.x.replace(/\s+/g, ' ').slice(0, 170)) + ' …</small></li>'; }).join('') + '</ul>' : '<p>' + L.none + '</p>');
        say('bot', h, true); return;
      }
      var user = '';
      if (pre) user += '<fundstellen>\n' + pre + '\n</fundstellen>\n\n';
      if (o.slide) { var st = slideText(); if (st) user += '<' + (EN ? 'current_slide' : 'aktuelle_folie') + '>\n' + st + '\n</' + (EN ? 'current_slide' : 'aktuelle_folie') + '>\n\n'; }
      if (o.sel) user += '<' + (EN ? 'marked_text' : 'markierter_text') + '>\n' + o.sel + '\n</' + (EN ? 'marked_text' : 'markierter_text') + '>\n\n';
      user += (EN ? 'Question: ' : 'Frage: ') + q;
      var msgs = hist.slice(-10).concat([{ role: 'user', content: user }]);
      var system = [{ type: 'text', text: SYSTEM + '\n\n' + (EN ? 'Current page: ' : 'Aktuelle Seite: ') + document.title + ' <' + location.href + '>' }];
      if (cx.sys) system.push({ type: 'text', text: cx.sys, cache_control: { type: 'ephemeral' } });
      var body = { model: ls('model') || CFG.model, max_tokens: CFG.maxTokens || 1500, stream: true, system: system, messages: msgs };
      var bubble = say('bot', '', true); bubble.innerHTML = '<span class="dt-dots"></span>';
      busy = true; sendBtn.textContent = L.stop; ctrl = new AbortController();
      var headers = { 'content-type': 'application/json' }, url = proxy || 'https://api.anthropic.com/v1/messages';
      if (!proxy) { headers['x-api-key'] = key; headers['anthropic-version'] = '2023-06-01'; headers['anthropic-dangerous-direct-browser-access'] = 'true'; }
      var acc = '';
      function done(failed) {
        busy = false; sendBtn.textContent = L.send; ctrl = null;
        if (!failed && acc) {
          hist.push({ role: 'user', content: q }); hist.push({ role: 'assistant', content: acc });
          if (srcs.length) { var s = document.createElement('details'); s.className = 'dt-src'; s.innerHTML = '<summary>' + L.found + ' (' + srcs.length + ')</summary>' + srcs.map(function (d) { return '<a href="' + ROOT + d.u + '">' + esc(d.k + ' · ' + d.h) + '</a>'; }).join(''); bubble.appendChild(s); }
        }
        log.scrollTop = log.scrollHeight;
      }
      fetch(url, { method: 'POST', headers: headers, body: JSON.stringify(body), signal: ctrl.signal }).then(function (r) {
        if (!r.ok) return r.text().then(function (t) { var m = ''; try { m = JSON.parse(t).error.message; } catch (e) { m = t.slice(0, 200); } var e = new Error(m); e.status = r.status; throw e; });
        var rd = r.body.getReader(), dec = new TextDecoder(), buf = '';
        function pump() {
          return rd.read().then(function (x) {
            if (x.done) return;
            buf += dec.decode(x.value, { stream: true });
            var ev = buf.split('\n\n'); buf = ev.pop();
            ev.forEach(function (e) {
              var m = e.match(/^data: (.*)$/m); if (!m) return;
              try { var j = JSON.parse(m[1]); if (j.type === 'content_block_delta' && j.delta && j.delta.text) { acc += j.delta.text; bubble.innerHTML = md(acc); log.scrollTop = log.scrollHeight; } else if (j.type === 'error') throw new Error(j.error && j.error.message || 'error'); } catch (er) { if (er.message && !/JSON/.test(er.message)) throw er; }
            });
            return pump();
          });
        }
        return pump();
      }).then(function () { if (!acc) bubble.textContent = '…'; done(false); }).catch(function (e) {
        if (e.name === 'AbortError') { done(!acc); if (!acc) bubble.remove(); return; }
        var msg = e.status === 401 ? L.err401 : e.status === 429 ? L.err429 : (e.status ? L.errgen + e.message : L.errnet);
        bubble.className = 'dt-msg err'; bubble.textContent = msg; done(true);
      });
    });
  }
  window.DSTutor = { open: open, close: close, _md: md, _search: function (q, k) { return loadIndex().then(function () { return search(q, k || 5); }); } };
})();
