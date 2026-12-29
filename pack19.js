/* Списки с поиском, рейтинг хостингов, поиск по сайту, подстановка домена, сравнение с отчетом. В сеть ничего не уходит. */
(function () {
  'use strict';
  var en = document.documentElement.lang === 'en', T = function (r, e) { return en ? e : r; };
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var norm = function (s) { return s.toLowerCase().replace(/ё/g, 'е').replace(/\s+/g, ' ').trim(); };
  var plural = function (n, a, b, c) { var d = n % 10, h = n % 100; return d === 1 && h !== 11 ? a : d > 1 && d < 5 && (h < 12 || h > 14) ? b : c; };
  var url = function (o) { var p = new URLSearchParams(); Object.keys(o).forEach(function (k) { if (o[k]) p.set(k, o[k]); }); try { history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : '') + location.hash); } catch (e) { /* файл открыт с диска */ } };
  var arg = new URLSearchParams(location.search);
  /* неверная раскладка: «ыыд» вместо «ssl» и «cthnbabrfn» вместо «сертификат» */
  var LA = "`qwertyuiop[]asdfghjkl;'zxcvbnm,.", CY = 'ёйцукенгшщзхъфывапролджэячсмитьбю';
  function swap(s) { return s.split('').map(function (c) { var i = LA.indexOf(c), j = CY.indexOf(c); return i > -1 ? CY[i] : j > -1 ? LA[j] : c; }).join(''); }

  /* знаки и служебные слова в запросе не мешают */
  var STOP = ' как что это такое не и в на с для ли у к по the a an is are to how what why do does i my of in for on ';
  function clean(s) { return norm(s.replace(/[?!,;:()«»"“”]/g, ' ').replace(/\.(?=\s|$)/g, ' ')); }
  function words(s) { var w = clean(s).split(' ').filter(Boolean), k = w.filter(function (x) { return STOP.indexOf(' ' + x + ' ') < 0; }); return k.length ? k : w; }

  /* список на странице: поле и кнопки разделов */
  var fl = $('[data-fl]');
  if (fl) (function () {
    var f = $('[data-ff]'), q = $('#of-q'), gw = $('[data-fg]'), gb = $$('[data-k]', gw), li = $$('[data-q]', fl), gr = $$('[data-gr]', fl), g = '', n = $('#of-n'), none = $('#of-0'), ws = $('#world'), wr = ws ? $$('tbody tr', ws) : [];
    f.hidden = gw.hidden = false;
    function draw(save) {
      var w = words(q.value), c = 0;
      var hit = function (ws) { return function (x) { return ws.every(function (y) { return norm(x.getAttribute('data-q')).indexOf(y) > -1; }); }; };
      if (w.length && !li.some(hit(w))) { var alt = norm(swap(q.value.toLowerCase())).split(' '); if (li.some(hit(alt))) w = alt; }
      li.forEach(function (x) { x.hidden = !((!g || x.getAttribute('data-g') === g) && hit(w)(x)); if (!x.hidden) c++; });
      gr.forEach(function (x) { x.hidden = !$('[data-q]:not([hidden])', x); });
      gb.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-k') === g)); });
      if (wr.length) { /* мировые сервисы стоят отдельной таблицей, часть ее свернута */
        var wc = 0; wr.forEach(function (x) { var ok = w.every(function (y) { return norm(x.textContent).indexOf(y) > -1; }); x.hidden = !ok; if (ok) wc++; });
        ws.hidden = !!g || !wc; $('details', ws).open = !!w.length && !!$('details tbody tr:not([hidden])', ws); if (!g && w.length) c += wc;
      }
      n.textContent = g || w.length ? T('Найдено: ', 'Found: ') + c : ''; none.hidden = c > 0; if (fl.tagName !== 'UL') fl.classList.toggle('is-0', !li.some(function (x) { return !x.hidden; }));
      if (save) url({ q: q.value.trim(), cat: g });
    }
    gb.forEach(function (b) { b.addEventListener('click', function () { g = b.getAttribute('data-k'); draw(true); }); });
    q.addEventListener('input', function () { draw(true); });
    f.addEventListener('submit', function (e) { e.preventDefault(); $('#list').scrollIntoView({ block: 'start' }); });
    $('#of-x').addEventListener('click', function () { g = ''; q.value = ''; draw(true); q.focus(); });
    if (gb.some(function (b) { return b.getAttribute('data-k') === arg.get('cat'); })) g = arg.get('cat') || '';
    q.value = (arg.get('q') || '').slice(0, 100); draw();
    if (q.value && li.filter(function (x) { return !x.hidden; }).length === 1) { var one = li.filter(function (x) { return !x.hidden; })[0]; if (one.tagName === 'DETAILS') one.open = true; }
    var so = $('#o-sort');
    if (so) {
      so.closest('p').hidden = false; var tb = $('tbody', fl), first = li.slice();
      so.addEventListener('change', function () { var k = so.value, r = first.slice(); if (k) r.sort(function (a, b) { var x = a.getAttribute('data-' + k), y = b.getAttribute('data-' + k); return k === 'n' ? x.localeCompare(y, en ? 'en' : 'ru') : k === 'u' ? (+x || 999) - (+y || 999) : (y === '99999' ? -1 : +y) - (x === '99999' ? -1 : +x); }); r.forEach(function (x) { tb.append(x); }); });
    }
  })();

  /* жалоба на странице сервиса */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-me]'); if (!b) return;
    if (b.getAttribute('aria-disabled')) return; b.setAttribute('aria-disabled', 'true'); b.textContent = T('Спасибо, учли', 'Thanks, noted'); $('#me-n').textContent = T('Вы первый за последний час. В макете жалоба никуда не уходит, на сайте повторить можно через 10 минут.', 'You are the first in the last hour. This mockup sends nothing, on the site you can report again in 10 minutes.');
  });

  /* рейтинг: фильтры и свои веса */
  var rf = $('#rf');
  if (rf) (function () {
    var ol = $('#rl'), li = $$('li.o-p', ol), W = $$('[data-w]', rf);
    rf.hidden = false;
    function draw() {
      var t = $$('[name=t]:checked', rf).map(function (x) { return x.value; }), f = $$('[name=f]:checked', rf).map(function (x) { return x.value; }), p = +$('#rf-p').value || 0, c = 0;
      var w = W.map(function (x) { $('output', x.parentNode).textContent = x.value; return +x.value; }), own = W.some(function (x) { return x.value !== x.getAttribute('data-w'); });
      li.forEach(function (x) {
        var has = x.getAttribute('data-f').split(' '), ty = x.getAttribute('data-t').split(' '), r = +x.getAttribute('data-r');
        x.hidden = !((!t.length || t.some(function (y) { return ty.indexOf(y) > -1; })) && f.every(function (y) { return has.indexOf(y) > -1; }) && (!p || r && r <= p)); if (!x.hidden) c++;
        var s = 0, d = 0; x.getAttribute('data-p').split(';').forEach(function (v, i) { if (v !== '') { s += w[i] * v; d += w[i]; } });
        x._s = own ? (d ? s / d * 100 : -1) : +x.getAttribute('data-b');
      });
      li.slice().sort(function (a, b) { return own && b._s - a._s || li.indexOf(a) - li.indexOf(b); }).forEach(function (x, i) {
        ol.append(x); $('.o-p__n', x).textContent = i + 1; $('.o-p__b b', x).textContent = x._s < 0 ? '—' : Math.round(x._s); $('.o-p__b small', x).textContent = own ? T('ваш балл', 'your score') : T('из 100', 'of 100');
      });
      $('#rl-0').hidden = c > 0;
      $('#rf-n').textContent = T(plural(c, 'Подходит ', 'Подходят ', 'Подходят ') + c + ' ' + plural(c, 'провайдер', 'провайдера', 'провайдеров'), c + (c === 1 ? ' provider fits' : ' providers fit')) + (own ? T(', порядок по вашим весам', ', ordered by your weights') : '');
    }
    rf.addEventListener('input', draw); rf.addEventListener('change', draw); rf.addEventListener('submit', function (e) { e.preventDefault(); });
    rf.addEventListener('reset', function () { setTimeout(function () { $('#rf-p').dispatchEvent(new Event('change', { bubbles: true })); draw(); }); }); draw();
  })();

  /* поиск по сайту */
  var os = $('#os');
  if (os) (function () {
    var D = JSON.parse($('#os-d').textContent), q = $('#os-q'), box = $('#os-r'), l = $('#os-l'), kb = $$('[data-kind]', box), kind = '', lim = 20, tm, near;
    D.r.forEach(function (r) { r[5] = clean(r[1]); r[6] = norm(r[1] + ' ' + r[2] + ' ' + r[4]); });
    var ORD = { tool: 0, error: 1, code: 1 };
    function find(s) {
      var w = words(s); if (!w.length) return [];
      /* окончания: «сертификаты» находит «сертификат» */
      var st = w.map(function (x) { return x.length > 5 ? x.slice(0, -2) : x; });
      return D.r.map(function (r) {
        if (!st.every(function (x) { return r[6].indexOf(x) > -1; })) return null;
        var p = 0; st.forEach(function (x, i) { var a = r[5].indexOf(x); p += a === 0 ? 8 : a > 0 ? 5 : 1; if ((' ' + r[5] + ' ').indexOf(' ' + w[i] + ' ') > -1) p += 4; });
        return [p + (ORD[r[0]] === 0 ? 1.5 : ORD[r[0]] ? 1 : 0), r];
      }).filter(Boolean).sort(function (a, b) { return b[0] - a[0]; }).map(function (x) { return x[1]; });
    }
    /* нет точного совпадения: чем реже слово, тем оно важнее */
    function some(s) {
      var st = words(s).filter(function (x) { return x.length > 2; }).map(function (x) { return x.length > 5 ? x.slice(0, -2) : x; }), df = st.map(function (x) { return D.r.filter(function (r) { return r[6].indexOf(x) > -1; }).length; });
      return D.r.map(function (r) { var p = 0; st.forEach(function (x, i) { if (r[6].indexOf(x) > -1) p += (r[5].indexOf(x) > -1 ? 2 : 1) / Math.sqrt(df[i]); }); return [p, r]; }).filter(function (x) { return x[0]; }).sort(function (a, b) { return b[0] - a[0]; }).slice(0, 20).map(function (x) { return x[1]; });
    }
    function mark(el, s, w) {
      var low = s.toLowerCase().replace(/ё/g, 'е'), i = 0;
      while (i < s.length) { var best = -1, len = 0; w.forEach(function (x) { var a = low.indexOf(x, i); if (a > -1 && (best < 0 || a < best)) { best = a; len = x.length; } }); if (best < 0) break; el.append(s.slice(i, best)); var m = document.createElement('mark'); m.textContent = s.slice(best, best + len); el.append(m); i = best + len; }
      el.append(s.slice(i));
    }
    function draw(save) {
      var s = q.value.trim(), h = s.replace(/^https?:\/\//i, '').replace(/[\/?#].*$/, '').toLowerCase(), dom = /^([a-zа-я0-9-]+\.)+[a-zа-я]{2,}$|^((25[0-5]|2[0-4]\d|1?\d?\d)(\.(?!$)|$)){4}$/.test(h) && !/\.(txt|xml|htaccess|js|css|html?|php|conf|json|ya?ml|ini|log|png|jpe?g|svg|webp)$/.test(h) && h.length < 100, go = $('#os-go');
      box.hidden = !s; $('#start').hidden = !!s; if (save) url({ q: s, type: kind }); if (!s) return;
      near = null; var all = find(s), used = s; if (!all.length && !dom) { var alt = swap(s.toLowerCase()); all = find(alt); if (all.length) used = alt; else all = near = some(s); }
      go.textContent = '';
      if (dom) {
        var d = document.createElement('div'), a = document.createElement('p'), u = document.createElement('div'); d.className = 'frame os-dom'; a.textContent = T('Проверить ', 'Check ') + h + ':'; u.className = 'ctas';
        D.t.forEach(function (t, i) { var x = document.createElement('a'); x.className = 'btn btn--sm btn--' + (i ? 'ghost' : 'primary'); x.href = t[1] + '?url=' + encodeURIComponent(h); x.textContent = t[0]; u.append(x); }); d.append(a, u); go.append(d);
      }
      var by = {}; all.forEach(function (r) { by[r[0]] = (by[r[0]] || 0) + 1; }); if (kind && !by[kind]) kind = '';
      kb.forEach(function (b) { var k = b.getAttribute('data-kind'), c = k ? by[k] || 0 : all.length; b.hidden = !!k && !c; $('small', b).textContent = c; b.setAttribute('aria-pressed', String(k === kind)); }); $('#os-k').hidden = !all.length;
      var r = all.filter(function (x) { return !kind || x[0] === kind; }), w = words(used).map(function (x) { return x.length > 5 ? x.slice(0, -2) : x; });
      l.textContent = '';
      r.slice(0, lim).forEach(function (x) { var i = document.createElement('li'), a = document.createElement('a'), p = document.createElement('p'), k = document.createElement('span'); a.href = x[3]; mark(a, x[1], w); mark(p, x[2], w); k.className = 'sv-k'; k.textContent = D.k[x[0]]; i.append(a, k, p); l.append(i); });
      $('#os-m').hidden = r.length <= lim; $('#os-0').hidden = all.length > 0 || dom;
      $('#os-s').textContent = ''; $('#os-h').textContent = near && all.length ? T('Точного совпадения нет, вот похожее', 'No exact match, here is the closest') : all.length ? T(plural(all.length, 'Нашелся ', 'Нашлось ', 'Нашлось ') + all.length + ' ' + plural(all.length, 'результат', 'результата', 'результатов') + ' по запросу «' + used + '»', all.length + (all.length === 1 ? ' result' : ' results') + ' for “' + used + '”') : dom ? T('Это адрес сайта', 'This is a website address') : T('По запросу «' + s + '» ничего нет', 'Nothing for “' + s + '”');
    }
    var say = draw; draw = function (v) { say(v); if (!box.hidden) $('#os-s').textContent = $('#os-h').textContent; };
    os.addEventListener('submit', function (e) { e.preventDefault(); lim = 20; draw(true); $('#os-r').scrollIntoView({ block: 'nearest' }); });
    q.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(function () { lim = 20; draw(true); }, 150); });
    $$('[data-sq]').forEach(function (b) { b.addEventListener('click', function () { q.value = b.getAttribute('data-sq'); kind = ''; lim = 20; draw(true); q.focus(); }); });
    kb.forEach(function (b) { b.addEventListener('click', function () { kind = b.getAttribute('data-kind'); lim = 20; draw(true); }); });
    $('#os-m').addEventListener('click', function () { var k = lim; lim += 20; draw(); var a = $$('a', l)[k]; if (a) a.focus(); });
    document.addEventListener('keydown', function (e) { if (e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName) && !e.ctrlKey && !e.metaKey) { e.preventDefault(); q.focus(); } });
    q.value = (arg.get('q') || '').slice(0, 100); kind = Object.prototype.hasOwnProperty.call(D.k, arg.get('type')) ? arg.get('type') : ''; draw();
  })();

  /* свой домен в командах */
  var ch = $('#ch');
  if (ch) (function () {
    var i = $('#ch-h'), c = $$('#cs code'), src = c.map(function (x) { return x.textContent; }), n = $('#ch-e'), hint = n.textContent;
    ch.hidden = false; ch.addEventListener('submit', function (e) { e.preventDefault(); });
    i.addEventListener('input', function () {
      var h = i.value.trim().toLowerCase().replace(/^https?:\/\//, '').replace(/\/.*$/, ''), ok = /^([a-z0-9-]+\.)+[a-z0-9-]{2,}$/.test(h);
      c.forEach(function (x, k) { x.textContent = ok ? src[k].replace(/example\\\.com/g, h.replace(/\./g, '\\.')).replace(/example\.com/g, h) : src[k]; });
      n.textContent = !h ? hint : ok ? T('Во всех командах теперь ', 'Every command now uses ') + h : T('Введите домен латиницей, например shop.example', 'Enter a domain, for example shop.example'); if (h && !ok) i.setAttribute('aria-invalid', 'true'); else i.removeAttribute('aria-invalid');
    });
  })();

  /* свой сайт против выборки */
  var yf = $('#you-f');
  if (yf) (function () {
    var r = $('#you-r');
    function draw() {
      r.textContent = ''; $$('input', yf).forEach(function (x) {
        var v = +x.getAttribute('data-v'), y = x.checked ? v : 100 - v, s = (Math.round(y * 10) / 10).toFixed(1), li = document.createElement('li'), b = document.createElement('b'); b.textContent = en ? s + '%' : s.replace('.', ',') + '\u00a0%';
        li.className = x.checked ? 'is-y' : ''; li.append(x.parentNode.textContent + ': ' + (x.checked ? T('как у ', 'same as ') : T('нет, как у ', 'no, same as ')), b, T(' сайтов', ' of sites')); r.append(li);
      });
    }
    yf.addEventListener('change', draw); draw();
  })();
})();
