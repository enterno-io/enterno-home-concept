/* SEO-аудит: прогноз балла по плану правок, предпросмотр сниппета, фильтр 41 проверки. Запросов к серверу нет. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var fill = function (s, k, v) { return s.split('{' + k + '}').join(v); };

  var plan = $('[data-splan]');
  if (plan) {
    var boxes = $$('input[type="checkbox"]', plan), res = $('.spl__r', plan), say = $('[role="status"]', res), tile = $('[data-tile]', res);
    var sum = function (k) { return boxes.reduce(function (n, b) { return n + (b.checked ? +b.dataset[k] : 0); }, 0); };
    var part = function (el, k) { return Math.round((+el.dataset.got + sum(k)) / +el.dataset.max * 100); };
    var calc = function (ev) {
      var n = part(res, 'o');
      $('[data-n]', tile).textContent = n;
      $('[data-mini]', plan).textContent = n;
      $('.gr__l', tile).textContent = n >= 85 ? 'A' : n >= 70 ? 'B' : 'C'; /* границы букв: src/seo-audit.php, _seoBuildReport */
      tile.classList.toggle('gr--ok', n >= 85); tile.classList.toggle('gr--mid', n < 85);
      $$('[data-e]', res).forEach(function (li) {
        var v = part(li, li.dataset.e);
        $('[data-v]', li).textContent = v;
        $('.mb__f', li).setAttribute('width', v);
      });
      if (ev) say.textContent = say.dataset.say + n;
    };
    plan.addEventListener('change', calc);
    $$('[data-all]', plan).forEach(function (b) { b.addEventListener('click', function () { boxes.forEach(function (x) { x.checked = !!b.dataset.all; }); calc(true); }); });
    calc();
  }

  var snip = $('[data-snip]');
  if (snip) {
    var t = $('#ss-t'), d = $('#ss-d'), pen = document.createElement('canvas').getContext('2d');
    var measure = function (el, font) {
      var v = el.value.trim(), n = Array.from(v).length, out = $('#ss-' + el.dataset.out + 'n');
      pen.font = font;
      var k = !n ? 'no' : n < +el.dataset.lo ? 'lo' : n > +el.dataset.hi ? 'hi' : 'ok';
      out.textContent = (n ? fill(fill(snip.dataset.len, 'n', n), 'p', Math.round(pen.measureText(v).width)) + ': ' : '') + snip.dataset[k];
      out.className = 'snp__n snp__n--' + k;
      return v;
    };
    var show = function () {
      var a = measure(t, '20px Arial, "Liberation Sans", sans-serif'), b = measure(d, '14px Arial, "Liberation Sans", sans-serif');
      $$('[data-pt]', snip).forEach(function (p) { p.textContent = a || location.hostname; });
      $$('[data-pd]', snip).forEach(function (p) { p.textContent = b || snip.dataset.frag; p.classList.toggle('is-auto', !b); });
      $('[data-fragn]', snip).hidden = !!b;
    };
    snip.addEventListener('input', show); show();
  }

  /* сравнение: в концепте данные есть только для двух адресов из примера */
  var kf = $('[data-comp]');
  if (kf) {
    var kin = $$('input', kf), ks = $('#k-s'), kt = $('.sdt--k', kf.parentNode), known = kin.map(function (i) { return i.value; });
    kf.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var host = function (i) { return i.value.trim().toLowerCase().replace(/^https?:\/\//, '').split('/')[0]; };
      var alien = function (i) { return !!host(i) && known.indexOf(host(i)) < 0; };
      var hosts = kin.map(host).filter(Boolean), bad = kin.some(alien);
      kin.forEach(function (i) { i.setAttribute('aria-invalid', String(alien(i))); });
      if (!bad) $$('tr', kt).forEach(function (tr) { known.forEach(function (h, n) { tr.children[n + 2].hidden = hosts.indexOf(h) < 0; }); });
      kt.hidden = bad || !hosts.length;
      $('[data-kn]', kf.parentNode).hidden = kt.hidden || hosts.indexOf(known[0]) < 0; /* вывод написан про первую страницу */
      ks.textContent = bad ? kf.dataset.bad : hosts.length ? kf.dataset.done : kf.dataset.none;
    });
  }

  var all = $('[data-checks]');
  if (all) {
    var cat = $('#af-c'), num = $('.af__n', all), none = $('.af__0', all), box = $('.mx', all);
    var run = function () {
      var st = $('input[name="sf"]:checked', all).value, n = 0;
      $$('tbody tr', all).forEach(function (tr) {
        var ok = (!st || tr.dataset.st === st) && (!cat.value || tr.dataset.sec === cat.value);
        tr.hidden = !ok; if (ok) n++;
      });
      num.textContent = fill(num.dataset.n, 'n', n);
      none.hidden = !!n; box.hidden = !n;
    };
    /* на телефоне 41 карточка подряд слишком длинная: начинаем с замечаний, все проверки в одном касании */
    if (window.matchMedia('(max-width:600px)').matches) $('input[name="sf"][value="iss"]', all).checked = true;
    all.addEventListener('change', run); run();
  }
})();
