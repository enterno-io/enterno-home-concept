/* Концепты инструментов: калькулятор оценки, TTL, симулятор связи, матрица SEO, сборщик заголовков, поиск в каталоге. Запросов нет. */
(function () {
  'use strict';
  var ru = document.documentElement.lang === 'ru';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* Health Score: сырой балл из 120 → 0–100 → буква (src/health-score.php) */
  var c = $('[data-calc]');
  if (c) {
    var boxes = $$('input[type="checkbox"]', c), tile = $('[data-tile]', c);
    var calc = function () {
      var p = +c.getAttribute('data-base');
      boxes.forEach(function (b) { if (b.checked) p += +b.value; });
      var n = Math.round(p / +c.getAttribute('data-max') * 100);
      var g = n >= 95 ? 'A+' : n >= 85 ? 'A' : n >= 70 ? 'B' : n >= 50 ? 'C' : n >= 30 ? 'D' : 'F';
      $('.gr__l', tile).textContent = g;
      $('.gr__s', tile).textContent = c.getAttribute('data-of').replace('{n}', n);
      tile.className = 'gr gr--' + (n >= 85 ? 'ok' : 'mid');
      $('.tcalc__p', c).textContent = c.getAttribute('data-pts').replace('{n}', p);
      $$('[data-g]', c).forEach(function (li) { var on = li.getAttribute('data-g') === g; li.classList.toggle('is-on', on); if (on) li.setAttribute('aria-current', 'true'); else li.removeAttribute('aria-current'); });
    };
    boxes.forEach(function (b) { b.addEventListener('change', calc); });
    $('[data-reset]', c).addEventListener('click', function () { boxes.forEach(function (b) { b.checked = false; }); calc(); });
    calc();
  }

  /* DNS: шаги переезда под выбранный TTL */
  var tt = $('[data-ttl]');
  if (tt) {
    var ttl = function () {
      var v = $('input:checked', tt).getAttribute('data-t');
      $$('[data-tpl]', tt).forEach(function (el) { el.textContent = el.getAttribute('data-tpl').replace('{t}', v); });
    };
    tt.addEventListener('change', ttl); ttl();
  }

  /* Ping: та же формула MOS и те же пороги, что в src/ping-quality.php */
  var sim = $('[data-sim]');
  if (sim) {
    var rs = $$('input[type="range"]', sim), bands = JSON.parse(sim.getAttribute('data-bands'));
    var run = function () {
      var x = {};
      rs.forEach(function (r) { x[r.dataset.k] = +r.value; var t = r.value + ' ' + r.dataset.u; $('#so-' + r.dataset.k).textContent = t; r.setAttribute('aria-valuetext', t); });
      var R = Math.max(0, Math.min(100, 93.2 - x.lat / 40 - x.jit / 10 - x.loss * 2.5));
      var m = Math.max(1, Math.min(4.4, 1 + 0.035 * R + 0.000007 * R * (R - 60) * (100 - R)));
      $('[data-mos]', sim).textContent = m.toFixed(2).replace('.', ru ? ',' : '.');
      $('[data-band]', sim).textContent = bands.filter(function (b) { return m >= +b[0]; })[0][1];
      var ok = { voip: m >= 4, video: m >= 3.8 && x.jit < 30, game: x.lat < 50 && x.jit < 10, web: true, trade: x.lat < 20 && x.jit < 5 };
      $$('[data-use]', sim).forEach(function (li) { var o = ok[li.dataset.use]; li.classList.toggle('us--ok', o); li.classList.toggle('us--no', !o); });
    };
    rs.forEach(function (r) { r.addEventListener('input', run); });
    $$('[data-pre]', sim).forEach(function (b) { b.addEventListener('click', function () { b.dataset.pre.split(',').forEach(function (v, i) { rs[i].value = v; }); run(); }); });
    run();
  }

  /* SEO: критичное для выбранного поисковика — наверх */
  var mx = $('[data-mx]');
  if (mx) {
    var body = $('tbody', mx), sort = function () {
      var k = +$('input:checked', mx).value + 1;
      var rank = function (tr) { return 'cwin'.indexOf($('.sv', tr.children[k]).className.slice(-1)); };
      $$('tr', body).sort(function (a, b) { return rank(a) - rank(b); }).forEach(function (tr) { body.appendChild(tr); });
      $$('tr', mx).forEach(function (tr) { Array.prototype.forEach.call(tr.children, function (td, i) { td.classList.toggle('is-on', i === k); }); });
    };
    mx.addEventListener('change', sort); sort();
  }

  /* Безопасность: блок настройки для выбранного сервера */
  var gen = $('[data-gen]');
  if (gen) {
    var out = $('#gen-code'), copy = $('[data-copy="gen-code"]', gen), build = function () {
      var srv = $('input[name="srv"]:checked', gen).value;
      var ls = $$('[data-h]:checked', gen).map(function (i) {
        var h = i.dataset.h, v = '"' + i.dataset.v.replace(/"/g, '\\"') + '"';
        return srv === 'nginx' ? 'add_header ' + h + ' ' + v + ' always;' : srv === 'Apache' ? 'Header always set ' + h + ' ' + v : '\t' + h + ' ' + v;
      });
      copy.disabled = !ls.length;
      out.textContent = !ls.length ? gen.dataset.empty : srv === 'Caddy' ? 'header {\n' + ls.join('\n') + '\n}' : ls.join('\n');
    };
    gen.addEventListener('change', build); build();
  }

  /* каталог: поиск и разделы */
  var cat = $('[data-cat]');
  if (cat) {
    var q = $('#t-q'), n = $('.tcs__n', cat), none = $('.tcs__none', cat), tasks = $('[data-tasks]', cat);
    var norm = function (s) { return s.toLowerCase().replace(/\u0451/g, '\u0435').trim(); };
    var find = function () {
      var w = norm(q.value).split(/\s+/).filter(Boolean), sec = $('input[name="sec"]:checked', cat).value, all = 0;
      $$('.tcs', cat).forEach(function (s) {
        var k = 0;
        $$('[data-q]', s).forEach(function (li) {
          var hit = (!sec || sec === s.id) && w.every(function (x) { return norm(li.dataset.q).indexOf(x) >= 0; });
          li.hidden = !hit; if (hit) k++;
        });
        s.hidden = !k; all += k;
      });
      tasks.hidden = !!(w.length || sec);
      none.hidden = !!all;
      n.textContent = w.length || sec ? cat.dataset.found.replace('{n}', all) : '';
    };
    q.addEventListener('input', find);
    cat.addEventListener('change', find);
    $('[data-reset]', cat).addEventListener('click', function () { q.value = ''; $('input[name="sec"]', cat).checked = true; find(); q.focus(); });
    find();
  }
})();
