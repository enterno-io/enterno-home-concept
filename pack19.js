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

  /* хранится только в браузере посетителя */
  var get = function (k) { try { return JSON.parse(localStorage.getItem('ent-' + k)); } catch (e) { return null; } };
  var put = function (k, v) { try { if (v == null || v === '' || Array.isArray(v) && !v.length) localStorage.removeItem('ent-' + k); else localStorage.setItem('ent-' + k, JSON.stringify(v)); } catch (e) { /* хранилище закрыто */ } };
  var list = function (k) { var v = get(k); return Array.isArray(v) ? v.filter(function (x) { return typeof x === 'string'; }).slice(0, 200) : []; };
  var host = function (v) { var h = String(v || '').trim().toLowerCase().replace(/^https?:\/\//, '').replace(/[\/?#:].*$/, ''); return h.length < 254 && /^([a-zа-я0-9]([a-zа-я0-9-]*[a-zа-я0-9])?\.)+(xn--[a-z0-9-]+|[a-zа-я]{2,})$/.test(h) ? h : ''; };
  var BAD = T('Введите адрес сайта, например shop.example', 'Enter a site address, for example shop.example');

  /* закрепить строку наверху: порядок остальных не меняется */
  $$('[data-pins]').forEach(function (box) {
    var key = box.getAttribute('data-pins'), on = list(key), li = $$('[data-id]', box), shelf = $('#mine', box), ul = $('[data-mine]', box);
    li.forEach(function (x) { x._home = x.parentNode; $('[data-pin]', x).hidden = false; });
    box._lay = function (order) {
      (order || li).forEach(function (x) { var p = on.indexOf(x.getAttribute('data-id')) > -1; $('[data-pin]', x).setAttribute('aria-pressed', String(p)); (p ? ul : order ? $('[data-flat]', box) : x._home).append(x); });
      shelf.hidden = !ul.children.length; var all = $('#o-all'); if (all) all.textContent = $$('code', ul).map(function (c) { return c.textContent; }).join('\n\n');
    };
    box.addEventListener('click', function (e) {
      var b = e.target.closest('[data-pin]'); if (!b) return;
      var id = b.closest('[data-id]').getAttribute('data-id'), i = on.indexOf(id), top = b.getBoundingClientRect().top; if (i > -1) on.splice(i, 1); else on.push(id); put(key, on);
      box._lay(box._order); box.dispatchEvent(new Event('lay')); b.focus({ preventScroll: true }); if (i < 0) window.scrollBy(0, box.getBoundingClientRect().top < 0 ? b.getBoundingClientRect().top - top : 0);
    });
    box._lay();
  });

  /* «Ваш сайт»: кнопки проверок открываются с этим адресом */
  var ms = $('[data-site]');
  if (ms) (function () {
    var i = $('input', ms), n = $('.chk__hint', ms), hint = n.textContent, a = $$('a[data-chk]'), tm;
    a.forEach(function (x) { x._h = x.getAttribute('href'); });
    function draw() {
      var h = host(i.value), bad = !!i.value.trim() && !h;
      a.forEach(function (x) { x.setAttribute('href', x._h + (h ? '?url=' + encodeURIComponent(h) : '')); var s = $('small', x); if (h) { if (!s) { s = document.createElement('small'); x.append(s); } s.textContent = h; } else if (s) s.remove(); });
      if (h || !i.value.trim()) put('site', h); clearTimeout(tm); tm = setTimeout(function () { n.textContent = bad ? BAD : h ? T('Проверки откроются для ', 'Checks will open for ') + h : hint; if (bad) i.setAttribute('aria-invalid', 'true'); else i.removeAttribute('aria-invalid'); }, bad ? 900 : 0);
    }
    ms.hidden = false; i.value = host(get('site')); i.addEventListener('input', draw); ms.addEventListener('submit', function (e) { e.preventDefault(); }); draw();
  })();

  /* содержание сбоку: где читатель сейчас */
  var toc = $$('.o-toc a[href^="#"]');
  if (toc.length && 'IntersectionObserver' in window) (function () {
    var seen = {}, H = toc.map(function (a) { var t = document.getElementById(a.getAttribute('href').slice(1)); return t && (t.closest('.of-gr') || t); });
    var o = new IntersectionObserver(function (r) { r.forEach(function (x) { seen[H.indexOf(x.target)] = x.isIntersecting; }); var k = -1; H.forEach(function (x, i) { if (k < 0 && seen[i]) k = i; }); if (k > -1) toc.forEach(function (a, i) { if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); }, { rootMargin: '-90px 0px -55% 0px' });
    H.forEach(function (x) { if (x) o.observe(x); });
  })();

  /* список на странице: поле и кнопки разделов */
  var fl = $('[data-fl]');
  if (fl) (function () {
    var f = $('[data-ff]'), q = $('#of-q'), gw = $('[data-fg]'), gb = $$('[data-k]', gw), li = $$('[data-q]', fl), gr = $$('[data-gr]', fl), g = '', n = $('#of-n'), none = $('#of-0');
    f.hidden = gw.hidden = false;
    function draw(save) {
      var w = words(q.value), c = 0;
      var hit = function (ws) { return function (x) { return ws.every(function (y) { return norm(x.getAttribute('data-q')).indexOf(y) > -1; }); }; };
      if (w.length && !li.some(hit(w))) { var alt = norm(swap(q.value.toLowerCase())).split(' '); if (li.some(hit(alt))) w = alt; }
      li.forEach(function (x) { x.hidden = !((!g || x.getAttribute('data-g') === g || one1 && x.closest('#mine')) && hit(w)(x)); if (!x.hidden) c++; });
      gr.forEach(function (x) { x.hidden = !$('[data-q]:not([hidden])', x); });
      gb.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-k') === g)); });
      n.textContent = g || w.length ? T('Найдено: ', 'Found: ') + c : ''; none.hidden = c > 0; fl.classList.toggle('is-0', !c); var mi = $('#mine', fl); if (mi) mi.hidden = !$('[data-q]:not([hidden])', mi); $$('[data-tl]').forEach(function (x) { x.hidden = !!g && x.getAttribute('data-tl') !== g; });
      if (save) url({ q: q.value.trim(), cat: g });
    }
    gb.forEach(function (b) { b.addEventListener('click', function () { g = b.getAttribute('data-k'); draw(true); }); });
    var one1 = fl.id === 'cs'; /* шпаргалки: сначала один инструмент, поиск идет по всем */
    q.addEventListener('input', function () { if (one1) g = ''; draw(true); });
    f.addEventListener('submit', function (e) { e.preventDefault(); $('#list').scrollIntoView({ block: 'start' }); });
    $('#of-x').addEventListener('click', function () { g = ''; q.value = ''; draw(true); q.focus(); });
    if (gb.some(function (b) { return b.getAttribute('data-k') === arg.get('cat'); })) g = arg.get('cat') || ''; else if (one1 && !arg.get('q')) g = (/^#(curl|nginx|htaccess)-/.exec(location.hash) || [0, 'curl'])[1];
    q.value = (arg.get('q') || '').slice(0, 100); draw();
    if (q.value && li.filter(function (x) { return !x.hidden; }).length === 1) { var one = li.filter(function (x) { return !x.hidden; })[0]; if (one.tagName === 'DETAILS') one.open = true; }
    fl.addEventListener('lay', function () { draw(); });
    var so = $('#o-sort'), first = li.slice();
    if (so) {
      $('[data-bar]').hidden = false; var flat = $('[data-flat]', fl);
      var sort = function () {
        var k = so.value, r = first.slice();
        if (k) r.sort(function (a, b) { var x = a.getAttribute('data-' + k), y = b.getAttribute('data-' + k); return k === 'n' ? x.localeCompare(y, en ? 'en' : 'ru') : k === 'u' ? (+x || 999) - (+y || 999) : (y === '99999' ? -1 : +y) - (x === '99999' ? -1 : +x); });
        flat.hidden = !k; fl._order = k ? r : null; fl._lay(fl._order); draw(); put('sort', k);
      };
      so.addEventListener('change', sort); if (['n', 'u', 'm'].indexOf(get('sort')) > -1 && $('option[value=' + get('sort') + ']', so)) { so.value = get('sort'); sort(); }
      var vb = $$('[data-view]'), view = function (v) { fl.classList.toggle('is-rows', v === 'rows'); vb.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === v)); }); };
      vb.forEach(function (b) { b.addEventListener('click', function () { var v = b.getAttribute('data-view'); view(v); put('view', v); }); }); view(get('view') === 'rows' ? 'rows' : '');
    }
    /* у каждого вопроса свой адрес */
    if (li[0] && li[0].tagName === 'DETAILS') {
      li.forEach(function (x) { x.addEventListener('toggle', function () { if (x.open) try { history.replaceState(null, '', '#' + x.id); } catch (e) { /* файл открыт с диска */ } }); });
      var at = function () { var t = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (t && t.tagName === 'DETAILS') { t.open = true; t.scrollIntoView({ block: 'center' }); } }; at(); window.addEventListener('hashchange', at);
    }
  })();

  /* жалоба на странице сервиса */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-me]'); if (!b) return;
    if (b.getAttribute('aria-disabled')) return; b.setAttribute('aria-disabled', 'true'); b.textContent = T('Спасибо, учли', 'Thanks, noted'); $('#me-n').textContent = T('Вы первый за последний час. В макете жалоба никуда не уходит, на сайте повторить можно через 10 минут.', 'You are the first in the last hour. This mockup sends nothing, on the site you can report again in 10 minutes.');
  });

  /* вопросы «не открывается только у вас» */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-to]'); if (!b) return;
    var box = b.closest('[data-dg]'); $$('[data-n]', box).forEach(function (x) { x.hidden = x.getAttribute('data-n') !== b.getAttribute('data-to'); }); $('[data-n]:not([hidden])', box).focus({ preventScroll: true });
  });

  /* рейтинги: что важнее */
  var way = $('#way');
  if (way) { var wd = function () { var v = $('input:checked', way).value; $$('[data-way]').forEach(function (x) { x.hidden = x.getAttribute('data-way') !== v; }); }; way.addEventListener('change', wd); wd(); }

  /* карточка провайдера: только различия */
  var vf = $('#vsf');
  if (vf) (function () {
    var D = JSON.parse($('#vs-d').textContent), me = D.p.filter(function (x) { return x.s === 'selectel'; })[0], sel = $('#vs-s'), out = $('#vs-r'), el = function (t, x, c) { var n = document.createElement(t); if (x) n.textContent = x; if (c) n.className = c; return n; };
    function draw() {
      var o = D.p.filter(function (x) { return x.s === sel.value; })[0], up = [], dn = [], same = 0, un = 0; out.textContent = '';
      D.k.forEach(function (k, i) { var a = me.f[i], b = o.f[i]; if (a === null || b === null) un++; else if (a > b) up.push(k); else if (a < b) dn.push(k); else same++; });
      var g = el('div', '', 'o-vs__g');
      [[me, up], [o, dn]].forEach(function (x) {
        var c = el('div'), h = el('p', '', 'o-vs__h'), l = el('ul'); h.append(el('b', x[0].b), el('span', x[0].n)); c.append(h, el('p', x[1].length ? T('Лучше в этом:', 'Better at:') : T('Преимуществ в проверках нет', 'No advantage in the checks')));
        x[1].forEach(function (k) { l.append(el('li', k)); }); if (x[1].length) c.append(l); c.append(el('p', x[0].r ? T('Цена от ', 'From ') + x[0].r.toLocaleString(en ? 'en' : 'ru') + T(' ₽ в месяц', ' ₽ a month') : T('Цену не нашли', 'Price not found'), 'o-note')); g.append(c);
      });
      var a = el('a', T('Полная таблица сравнения', 'Full comparison table'), 'o-l'); a.href = vf.getAttribute('data-u') + '?cmp=selectel,' + o.s;
      var p = el('p', T('Одинаковых результатов: ', 'Same results: ') + same + (un ? T(', не с чем сравнить: ', ', no data to compare: ') + un : '') + '. ', 'chk__hint'); p.append(a); out.append(g, p);
    }
    vf.hidden = false; sel.addEventListener('change', draw); draw();
  })();

  /* рейтинг: подборки, фильтры, свои веса, сравнение */
  var rf = $('#rf');
  if (rf) (function () {
    var ol = $('#rl'), li = $$('li.o-p', ol), W = $$('[data-w]', rf), so = $('#rf-s'), pr = $('#rf-p'), J = JSON.parse($('#rl-d').textContent), tray = $('#tray'), cmp = $('#cmp'), pick = [], psb = $$('[data-ps]');
    rf.hidden = $('#ps').hidden = false; $$('.o-cb').forEach(function (x) { x.hidden = false; });
    $('#rf-o').addEventListener('click', function () { this.setAttribute('aria-expanded', String(rf.classList.toggle('is-open'))); });
    var by = function (n) { return $$('[name=' + n + ']', rf); }, vals = function (n) { return by(n).filter(function (x) { return x.checked; }).map(function (x) { return x.value; }); };
    function state() { var own = W.some(function (x) { return x.value !== x.getAttribute('data-w'); }); return { t: vals('t').join(), f: vals('f').join(), p: pr.value, sort: so.value, w: own ? W.map(function (x) { return x.value; }).join('-') : '', cmp: cmp.hidden ? '' : pick.join() }; }
    function apply(q) {
      ['t', 'f'].forEach(function (n) { var v = (q.get(n) || '').split(','); by(n).forEach(function (x) { x.checked = v.indexOf(x.value) > -1; }); });
      pr.value = q.get('p') || ''; if (pr.selectedIndex < 0) pr.value = ''; so.value = q.get('sort') === 'price' ? 'price' : '';
      var w = /^\d+-\d+-\d+$/.test(q.get('w') || '') ? q.get('w').split('-') : null; W.forEach(function (x, i) { x.value = w ? w[i] : x.getAttribute('data-w'); }); if (w) $('.o-my', rf).open = true;
    }
    function draw(save) {
      var s = state(), t = vals('t'), f = vals('f'), p = +pr.value || 0, c = 0, own = !!s.w, w = W.map(function (x) { $('output', x.parentNode).textContent = x.value; return +x.value; });
      li.forEach(function (x) {
        var has = x.getAttribute('data-f').split(' '), ty = x.getAttribute('data-t').split(' '), r = +x.getAttribute('data-r');
        x.hidden = !((!t.length || t.some(function (y) { return ty.indexOf(y) > -1; })) && f.every(function (y) { return has.indexOf(y) > -1; }) && (!p || r && r <= p)); if (!x.hidden) c++;
        var a = 0, d = 0; x.getAttribute('data-p').split(';').forEach(function (v, i) { if (v !== '') { a += w[i] * v; d += w[i]; } });
        x._s = own ? (d ? a / d * 100 : -1) : +x.getAttribute('data-b');
      });
      var pos = 0;
      li.slice().sort(function (a, b) { return (so.value ? (+a.getAttribute('data-r') || 1e9) - (+b.getAttribute('data-r') || 1e9) : own && b._s - a._s) || li.indexOf(a) - li.indexOf(b); }).forEach(function (x) {
        ol.append(x); if (!x.hidden) pos++; $('.o-p__n', x).textContent = pos; $('.o-p__b b', x).textContent = x._s < 0 ? '—' : Math.round(x._s); $('.o-p__b small', x).textContent = own ? T('ваш балл', 'your score') : T('из 100', 'of 100');
      });
      $('#rl-0').hidden = c > 0; $('#rl-o').hidden = own || !!so.value || !c;
      $('#rf-n').textContent = T(plural(c, 'Подходит ', 'Подходят ', 'Подходят ') + c + ' ' + plural(c, 'провайдер', 'провайдера', 'провайдеров'), c + (c === 1 ? ' provider fits' : ' providers fit'));
      var cur = ['t', 'f', 'p', 'sort'].filter(function (k) { return s[k]; }).map(function (k) { return k + '=' + s[k].split(',').sort().join(); }).join('&');
      psb.forEach(function (b) { var q = new URLSearchParams(b.getAttribute('data-ps')); b.setAttribute('aria-pressed', String(!own && cur === ['t', 'f', 'p', 'sort'].filter(function (k) { return q.get(k); }).map(function (k) { return k + '=' + q.get(k).split(',').sort().join(); }).join('&'))); });
      if (save) url(s);
    }
    var row = function (id) { return li.filter(function (x) { return x.getAttribute('data-s') === id; })[0]; }, nm = function (x) { return $('h3 a', x).textContent; };
    function bar() {
      tray.hidden = !pick.length || !cmp.hidden; $('[role=status]', tray).textContent = pick.map(function (i) { return nm(row(i)); }).join(', ') + (pick.length < 2 ? T('. Добавьте еще одного', '. Add one more') : ''); $('[data-cg]', tray).disabled = pick.length < 2;
      $$('[data-cmp]').forEach(function (b) { b.checked = pick.indexOf(b.value) > -1; b.disabled = !b.checked && pick.length > 2; });
    }
    function table() {
      var R = pick.map(row), t = document.createElement('table'), th = document.createElement('thead'), tb = document.createElement('tbody'), cell = function (g, x, c, sc) { var n = document.createElement(g); n.textContent = x; if (c) n.className = c; if (sc) n.scope = sc; return n; }, box = $('#cmp-t');
      var h = document.createElement('tr'); h.append(cell('td', '')); R.forEach(function (x) { var c = cell('th', '', '', 'col'), a = document.createElement('a'); a.href = $('h3 a', x).getAttribute('href'); a.textContent = nm(x); c.append(a); h.append(c); }); th.append(h);
      function add(name, raw, show, less) {
        var ok = raw.filter(function (v) { return v !== null; }), best = less ? Math.min.apply(0, ok) : Math.max.apply(0, ok), diff = ok.some(function (v) { return v !== ok[0]; }), r = document.createElement('tr'); r.append(cell('th', name, '', 'row'));
        raw.forEach(function (v, i) { var b = diff && v === best, c = cell('td', show(v, i), b ? 'is-best' : ''); if (b) c.append(cell('span', T(', лучший результат', ', best result'), 'sr')); r.append(c); }); tb.append(r);
      }
      var na = T('нет данных', 'no data');
      add(T('Официальный балл', 'Official score'), R.map(function (x) { return +x.getAttribute('data-b'); }), String);
      J.p.forEach(function (n, i) { add(n, R.map(function (x) { var v = x.getAttribute('data-p').split(';')[i]; return v === '' ? null : Math.round(v * 100); }), function (v) { return v === null ? na : String(v); }); });
      add(T('Цена в месяц', 'Monthly price'), R.map(function (x) { return +x.getAttribute('data-r') || null; }), function (v) { return v ? T('от ', 'from ') + v.toLocaleString(en ? 'en' : 'ru') + ' ₽' : T('не нашли', 'not found'); }, true);
      J.f.forEach(function (f) { add(f[1], R.map(function (x) { return x.getAttribute('data-f').split(' ').indexOf(f[0]) > -1 ? 1 : x.getAttribute('data-z').split(' ').indexOf(f[0]) > -1 ? null : 0; }), function (v) { return v === null ? na : v ? T('есть', 'yes') : T('нет', 'no'); }); });
      var ty = document.createElement('tr'); ty.append(cell('th', T('Услуги', 'Services'), '', 'row')); R.forEach(function (x) { ty.append(cell('td', x.getAttribute('data-t').split(' ').filter(Boolean).map(function (k) { return J.t[k]; }).join(', ') || na)); }); tb.append(ty);
      t.append(th, tb); box.textContent = ''; box.append(t);
    }
    function open(go) { table(); cmp.hidden = false; bar(); url(state()); if (go) { cmp.scrollIntoView({ block: 'start' }); cmp.focus({ preventScroll: true }); } }
    ol.addEventListener('change', function (e) { var b = e.target.closest('[data-cmp]'); if (!b) return; var i = pick.indexOf(b.value); if (i > -1) pick.splice(i, 1); else if (pick.length < 3) pick.push(b.value); if (!cmp.hidden && pick.length > 1) open(); else { cmp.hidden = true; bar(); url(state()); } });
    document.addEventListener('click', function (e) { if (e.target.closest('[data-cg]')) open(true); if (e.target.closest('[data-cx]')) { var f = pick[0]; pick = []; cmp.hidden = true; bar(); url(state()); var to = f && !row(f).hidden ? row(f) : li.filter(function (x) { return !x.hidden; }).sort(function (a, b) { return a.compareDocumentPosition(b) & 4 ? -1 : 1; })[0]; (to ? $('[data-cmp]', to) : $('#rf-n')).focus(); } });
    psb.forEach(function (b) { b.addEventListener('click', function () { apply(new URLSearchParams(b.getAttribute('aria-pressed') === 'true' ? '' : b.getAttribute('data-ps'))); draw(true); $('#list').scrollIntoView({ block: 'start' }); }); });
    rf.addEventListener('input', function () { draw(true); }); rf.addEventListener('submit', function (e) { e.preventDefault(); });
    rf.addEventListener('reset', function () { setTimeout(function () { $$('select', rf).forEach(function (x) { x.dispatchEvent(new Event('change', { bubbles: true })); }); draw(true); }); });
    apply(arg); draw(); pick = (arg.get('cmp') || '').split(',').filter(function (x, i, a) { return x && a.indexOf(x) === i && row(x); }).slice(0, 3); if (pick.length > 1) open(); else bar();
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
      near = null; var all = find(s), used = s; if (!all.length && !dom && /[a-zа-я]/i.test(s)) { var alt = swap(s.toLowerCase()); all = find(alt); if (all.length) used = alt; else all = near = some(s); }
      go.textContent = '';
      if (dom) {
        var d = document.createElement('div'), a = document.createElement('p'), u = document.createElement('div'); d.className = 'frame os-dom'; a.textContent = T('Проверить ', 'Check ') + h + ':'; u.className = 'ctas';
        D.t.forEach(function (t, i) { var x = document.createElement('a'); x.className = 'btn btn--sm btn--' + (i ? 'ghost' : 'primary'); x.href = t[1] + '?url=' + encodeURIComponent(h); x.textContent = t[0]; u.append(x); }); d.append(a, u); go.append(d);
      }
      var by = {}; all.forEach(function (r) { by[r[0]] = (by[r[0]] || 0) + 1; }); if (kind && !by[kind]) kind = '';
      kb.forEach(function (b) { var k = b.getAttribute('data-kind'), c = k ? by[k] || 0 : all.length; b.hidden = !!k && !c; $('small', b).textContent = c; b.setAttribute('aria-pressed', String(k === kind)); }); $('#os-k').hidden = !all.length;
      var r = all.filter(function (x) { return !kind || x[0] === kind; }), best = $('#os-b'), top = !near && !kind && !dom && r.length > 1 ? r[0] : null, w = words(used).map(function (x) { return x.length > 5 ? x.slice(0, -2) : x; });
      l.textContent = ''; best.textContent = ''; best.hidden = !top;
      if (top) { r = r.slice(1); var bk = document.createElement('p'), ba = document.createElement('a'), bp = document.createElement('p'); bk.className = 'o-note'; bk.textContent = T('Лучшее совпадение, раздел «', 'Best match in “') + D.k[top[0]] + T('»', '”'); ba.href = top[3]; mark(ba, top[1], w); mark(bp, top[2], w); best.append(bk, ba, bp); }
      r.slice(0, lim).forEach(function (x) { var i = document.createElement('li'), a = document.createElement('a'), p = document.createElement('p'), k = document.createElement('span'); a.href = x[3]; mark(a, x[1], w); mark(p, x[2], w); k.className = 'sv-k'; k.textContent = D.k[x[0]]; i.append(a, k, p); l.append(i); });
      $('#os-m').hidden = r.length <= lim; $('#os-0').hidden = all.length > 0 || dom;
      $('#os-s').textContent = ''; $('#os-h').textContent = near && all.length ? T('Точного совпадения нет, вот похожее', 'No exact match, here is the closest') : all.length ? T(plural(all.length, 'Нашелся ', 'Нашлось ', 'Нашлось ') + all.length + ' ' + plural(all.length, 'результат', 'результата', 'результатов') + ' по запросу «' + used + '»', all.length + (all.length === 1 ? ' result' : ' results') + ' for “' + used + '”') : dom ? T('Это адрес сайта', 'This is a website address') : T('По запросу «' + s + '» ничего нет', 'Nothing for “' + s + '”');
    }
    var say = draw; draw = function (v) { say(v); if (!box.hidden) $('#os-s').textContent = $('#os-h').textContent; };
    os.addEventListener('submit', function (e) { e.preventDefault(); lim = 20; draw(true); $('#os-r').scrollIntoView({ block: 'nearest' }); });
    /* недавние запросы: только в этом браузере */
    var rb = $('#os-rec');
    function recent(v) {
      var a = list('find'); if (v && v.length > 1 && v.length < 101) { a = [v].concat(a.filter(function (x) { return x !== v; })).slice(0, 6); put('find', a); }
      rb.hidden = !a.length; var p = $('p', rb); p.textContent = ''; a.forEach(function (x) { var b = document.createElement('button'); b.type = 'button'; b.className = 'p12re'; b.textContent = x; b.addEventListener('click', function () { q.value = x; kind = ''; lim = 20; draw(true); q.focus(); }); p.append(b, ' '); });
    }
    $('[data-rx]').addEventListener('click', function () { put('find', null); recent(); q.focus(); });
    os.addEventListener('submit', function () { recent(q.value.trim()); }); box.addEventListener('click', function (e) { if (e.target.closest('a')) recent(q.value.trim()); });
    /* стрелки вниз и вверх ходят по результатам */
    document.addEventListener('keydown', function (e) {
      if (box.hidden || !/^Arrow(Up|Down)$/.test(e.key) || e.target !== q && !(e.target.closest && e.target.closest('#os-b a, #os-l a'))) return;
      var a = $$('#os-b a, #os-l a', box), i = a.indexOf(document.activeElement) + (e.key === 'ArrowDown' ? 1 : -1); if (i < -1 || i >= a.length) return; e.preventDefault(); (i < 0 ? q : a[i]).focus();
    });
    q.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(function () { lim = 20; draw(true); }, 150); });
    $$('[data-sq]').forEach(function (b) { b.addEventListener('click', function () { q.value = b.getAttribute('data-sq'); kind = ''; lim = 20; draw(true); q.focus(); }); });
    kb.forEach(function (b) { b.addEventListener('click', function () { kind = b.getAttribute('data-kind'); lim = 20; draw(true); }); });
    $('#os-m').addEventListener('click', function () { var k = $$('a', l).length; lim += 20; draw(); var a = $$('a', l)[k]; if (a) a.focus(); });
    document.addEventListener('keydown', function (e) { if (e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName) && !e.ctrlKey && !e.metaKey) { e.preventDefault(); q.focus(); } });
    q.value = (arg.get('q') || '').slice(0, 100); kind = Object.prototype.hasOwnProperty.call(D.k, arg.get('type')) ? arg.get('type') : ''; draw(); recent();
  })();

  /* свой домен в командах */
  var ch = $('#ch');
  if (ch) (function () {
    var i = $('#ch-h'), c = $$('#cs code, #cs-top code'), src = c.map(function (x) { return x.textContent; }), n = $('#ch-e'), hint = n.textContent, cs = $('#cs');
    ch.hidden = false; ch.addEventListener('submit', function (e) { e.preventDefault(); });
    function draw() {
      var v = i.value.trim(), h = host(v); if (/[а-я]/.test(h)) try { h = new URL('http://' + h).hostname; } catch (e) { h = ''; }
      c.forEach(function (x, k) { x.textContent = h ? src[k].replace(/example\\\.com/g, h.replace(/\./g, '\\.')).replace(/example\.com/g, h) : src[k]; });
      n.textContent = !v ? hint : h ? T('Во всех командах теперь ', 'Every command now uses ') + h : BAD; if (v && !h) i.setAttribute('aria-invalid', 'true'); else i.removeAttribute('aria-invalid');
      if (h || !v) put('site', h); cs._lay(); cs.dispatchEvent(new Event('lay'));
    }
    i.addEventListener('input', draw); i.value = host(get('site')); draw();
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

  /* отчет: из 100 сайтов */
  var wf = $('[data-waf]');
  if (wf) { wf.hidden = false; wf.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; $$('button', wf).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); $('.o-waf__n b').textContent = b.getAttribute('data-v'); $('.o-waf__n span').textContent = b.getAttribute('data-t'); $$('#waf rect').forEach(function (r, i) { r.setAttribute('class', i < +b.getAttribute('data-v') ? 'is-on' : ''); }); }); }

  /* путь клиента */
  var cn = $('#chain');
  if (cn) { var go = function (k) { $$('[data-ct]', cn).forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-ct') === k)); }); $$('[data-cp]').forEach(function (x) { x.hidden = x.getAttribute('data-cp') !== k; }); }; cn.classList.add('is-js'); cn.addEventListener('click', function (e) { var b = e.target.closest('[data-ct]'); if (b) go(b.getAttribute('data-ct')); }); go('4'); }

  /* набор мониторов и тариф */
  var sf = $('#kit-f');
  if (sf) (function () {
    var D = JSON.parse($('#set-d').textContent), n = $('#kit-n'), iv = $('#kit-i');
    function draw() {
      var k = $('[name=kind]:checked', sf).value, a = D.s[k], c = Math.min(500, Math.max(1, Math.floor(+n.value) || 1)), all = c * a.length, p = D.p.filter(function (x) { return x[2] >= all && x[3] <= +iv.value; })[0], l = $('#set-l');
      l.textContent = ''; a.forEach(function (x) { var i = document.createElement('li'); i.textContent = x; l.append(i); });
      var r = $('#set-r'), b = document.createElement('b'), m = document.createElement('span'); r.textContent = '';
      b.textContent = all + ' ' + T(plural(all, 'монитор', 'монитора', 'мониторов'), all === 1 ? 'monitor' : 'monitors'); m.textContent = p ? T('Хватит тарифа «' + p[0] + '», ' + p[1] + ' в месяц: до ' + p[2] + ' мониторов, проверка раз в ' + (p[3] === 1 ? 'минуту' : p[3] === 3 ? '3 минуты' : '5 минут') + '.', 'The ' + p[0] + ' plan is enough, ' + p[1] + ' a month: up to ' + p[2] + ' monitors, checked every ' + (p[3] === 1 ? 'minute' : p[3] + ' minutes') + '.') : T('Это больше 750 мониторов. Напишите на sales@enterno.io, подберем условия.', 'That is over 750 monitors. Write to sales@enterno.io and we will work out the terms.');
      r.append(b, m);
    }
    sf.hidden = false; sf.addEventListener('input', draw); sf.addEventListener('change', function () { n.value = Math.min(500, Math.max(1, Math.floor(+n.value) || 1)); draw(); }); sf.addEventListener('submit', function (e) { e.preventDefault(); }); draw();
  })();
})();
