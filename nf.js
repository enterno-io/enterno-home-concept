// Концепт 404: показывает запрошенный адрес и подбирает похожие страницы по каталогу инструментов.
// В продукте то же делает сервер (src/smart-404.php, suggestUrls), здесь считается в браузере.
(function () {
  'use strict';
  var main = document.getElementById('main');
  var list = document.getElementById('nf-sug');
  if (!main || !list || !window.ENT_TOOLS) return;
  var en = document.documentElement.lang === 'en';
  var base = main.getAttribute('data-base');
  var root = main.getAttribute('data-root');

  var path = location.pathname;
  if (path.indexOf(root) === 0) path = '/' + path.slice(root.length);
  // адрес мог прийти из переключателя языка или с русской 404: ?p=/путь
  var given = new URLSearchParams(location.search).get('p');
  var direct = path === '/' || /^\/404(-en)?\.html$/.test(path);
  if (direct && given && given.charAt(0) === '/' && given.length <= 300) { path = given; direct = false; }
  // открыта напрямую — остается пример адреса из разметки
  if (direct) path = main.getAttribute('data-demo');
  else {
    try { path = decodeURIComponent(path); } catch (err) { /* битая кодировка — показываем как есть */ }
    // GitHub Pages на любой адрес отдает русскую 404; адреса /en/ уводим на английскую
    if (!en && /^\/en(\/|$)/i.test(path)) {
      location.replace(root + '404-en.html?p=' + encodeURIComponent(path));
      return;
    }
    document.getElementById('nf-path').textContent = path;
    document.getElementById('nf-demo').hidden = true;
    // переключатель языка сохраняет запрошенный адрес
    [].forEach.call(document.querySelectorAll('a[hreflang]'), function (a) {
      var h = a.getAttribute('href');
      if (/404(-en)?\.html$/.test(h)) {
        var p2 = a.getAttribute('hreflang') === 'en' ? (/^\/en(\/|$)/i.test(path) ? path : '/en' + path) : path.replace(/^\/en(?=\/|$)/i, '') || '/';
        a.setAttribute('href', h + '?p=' + encodeURIComponent(p2));
      }
    });
  }

  var segs = path.toLowerCase().replace(/\.(html?|php)$/, '').split('/').filter(Boolean);
  if (segs[0] === 'en') segs.shift();
  if (!segs.length) return;
  // как src/smart-404.php: сравниваем последний сегмент, первый сегмент и весь путь
  var cands = [segs[segs.length - 1], segs[0], segs.join('/')].filter(function (c, i, a) { return c.length >= 2 && a.indexOf(c) === i; });
  var words = [];
  segs.forEach(function (sg) { sg.split(/[-_.]+/).forEach(function (w) { if (w.length >= 2 && words.indexOf(w) === -1) words.push(w); }); });
  if (!cands.length) return;

  function lev(a, b) {
    var prev = [], cur, i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      cur = [i];
      for (j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      }
      prev = cur;
    }
    return prev[b.length];
  }

  var seen = {}, found = [];
  window.ENT_TOOLS[en ? 'en' : 'ru'].groups.forEach(function (g) {
    g.items.forEach(function (it) {
      var slug = it.h.replace(/^\//, '');
      if (!slug || seen[slug]) return;
      seen[slug] = 1;
      // короткие адреса (ip, har, csp) — только точное совпадение, иначе /bar дает HAR
      var thr = slug.length <= 3 ? 0 : Math.max(1, Math.floor(slug.length / 3));
      var best = -1;
      cands.forEach(function (c) {
        var d = lev(c.replace(/_/g, '-'), slug);
        if (d <= thr && (best < 0 || d < best)) best = d;
      });
      // целое слово адреса совпало с адресом инструмента или стоит в его начале: /proverka-ssl, /broken
      if (best < 0 && words.some(function (w) { return w === slug || (w.length >= 4 && slug.indexOf(w) === 0); })) best = 2.5;
      if (best >= 0) found.push({ it: it, s: best, n: slug.length });
    });
  });
  if (!found.length) return;
  found.sort(function (a, b) { return a.s - b.s || a.n - b.n; });

  var ns = 'http://www.w3.org/2000/svg';
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }
  // найденное первым, ряд добивается популярными проверками из разметки
  var hits = found.slice(0, 5).map(function (f) { return f.it; });
  var have = {};
  hits.forEach(function (it) { have[base + it.h] = 1; });  // href из разметки собран так же: base + адрес
  var keep = [].slice.call(list.children).filter(function (li) {
    var a = li.querySelector('a');
    return a && !have[a.getAttribute('href')];
  }).slice(0, Math.max(0, 5 - hits.length));
  list.textContent = '';
  hits.forEach(function (it) {
    var a = el('a', 'cap spot');
    a.href = base + it.h;
    var ic = el('span', 'cap__ic');
    var svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('class', 'ico ico--sm');
    svg.setAttribute('aria-hidden', 'true');
    var use = document.createElementNS(ns, 'use');
    use.setAttribute('href', '#i-' + it.i);
    svg.appendChild(use);
    ic.appendChild(svg);
    a.appendChild(ic);
    a.appendChild(el('span', 'cap__h', it.t));
    a.appendChild(el('span', 'cap__p', it.d));
    var li = el('li');
    li.appendChild(a);
    list.appendChild(li);
  });
  keep.forEach(function (li) { list.appendChild(li); });
  document.getElementById('nf-sug-h').textContent = en ? 'Did you mean' : 'Возможно, вы искали';
  document.getElementById('nf-sug-p').textContent = en ? 'Pages similar to ' + path + (keep.length ? ', then popular checks' : '')
    : 'Страницы, похожие на ' + path + (keep.length ? ', и популярные проверки' : '');
})();
