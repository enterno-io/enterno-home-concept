/* Меню разделов, план правок и таблица «Все проверки». Общий файл для /ssl и страниц инструментов. Запросов к серверу нет. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* меню разделов: подсвечиваем тот, что сейчас под меню */
  var nav = $('.tnav');
  if (nav) {
    var ls = $$('a', nav), strip = $('ul', nav), cur = null, wait = false;
    var spot = function () {
      wait = false;
      var y = nav.getBoundingClientRect().bottom + 40, now = null;
      ls.forEach(function (a) { var el = document.getElementById(a.hash.slice(1)); if (el && el.getClientRects().length && el.getBoundingClientRect().top <= y) now = a; });
      /* раздела «Чего не покажет» в меню нет: на нем ничего не подсвечиваем */
      var lim = $('#limits'), faq = $('#faq');
      if (lim && lim.getBoundingClientRect().top <= y && !(faq && faq.getBoundingClientRect().top <= y)) now = null;
      if (now === cur) return;
      if (cur) cur.removeAttribute('aria-current');
      cur = now;
      if (!cur) return;
      cur.setAttribute('aria-current', 'true');
      strip.scrollLeft = Math.max(0, cur.offsetLeft - strip.offsetLeft - 24);
    };
    window.addEventListener('scroll', function () { if (!wait) { wait = true; requestAnimationFrame(spot); } }, { passive: true });
    spot();
  }

  /* на печати нужен весь план, после печати возвращаем прежний вид */
  var shut = [];
  window.addEventListener('beforeprint', function () { shut = shut.concat($$('.dpl details, .spl__d').filter(function (d) { return !d.open; })); shut.forEach(function (d) { d.open = true; }); });
  window.addEventListener('afterprint', function () { shut.forEach(function (d) { d.open = false; }); shut = []; });

  /* план: раскрыт первый шаг, кнопка раскрывает или сворачивает все */
  var all = $('[data-dpl-all]');
  if (all) {
    var ds = $$('.dpl details'), full = function () { return ds.every(function (d) { return d.open; }); };
    var name = function () { all.textContent = full() ? all.dataset.less : all.dataset.more; };
    all.addEventListener('click', function () { var on = !full(); ds.forEach(function (d) { d.open = on; }); name(); });
    ds.forEach(function (d) { d.addEventListener('toggle', name); });
    all.hidden = ds.length < 2;
  }

  /* проверки: сначала то, что требует внимания, остальное по кнопке */
  var box = $('[data-dck]');
  if (!box) return;
  var say = $('[role="status"]', box), rows = $$('tbody tr', box), more = $('[data-dck-more]', box), MIN = 5, folded = rows.length > MIN + 2;
  var top = Math.max(MIN, rows.filter(function (tr) { return tr.dataset.st !== 'ok'; }).length);
  if (rows.length - top < 3) folded = false;
  var run = function (ev) {
    var k = $('input[name="dck"]:checked', box).value, n = 0;
    rows.forEach(function (tr, i) { tr.hidden = k ? tr.dataset.st !== k : folded && i >= top; if (!tr.hidden) n++; });
    more.hidden = !!k || !folded;
    if (ev) say.textContent = say.dataset.n.replace('{n}', n);
  };
  box.addEventListener('change', run);
  more.addEventListener('click', function () {
    folded = false; run(true);
    /* кнопка исчезла: фокус переходит на первую открывшуюся строку */
    rows[top].tabIndex = -1; rows[top].focus({ preventScroll: true });
  });
  var kept = null;
  window.addEventListener('beforeprint', function () { if (kept === null) kept = folded; folded = false; run(); });
  window.addEventListener('afterprint', function () { if (kept !== null) { folded = kept; kept = null; run(); } });
  run();
})();
