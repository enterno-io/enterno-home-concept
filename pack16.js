/* Доступность из 8 городов: причина по картине ответов и ход проверки по городам. Расчет в pack16-core.js, запросов к серверу нет. */
(function () {
  'use strict';
  var C = window.P16, $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var el = function (tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text !== undefined) x.textContent = text; return x; };
  var fill = function (s, k, v) { return s.split('{' + k + '}').join(v); };
  var box = $('[data-avx]');
  if (!box) return;
  var t = JSON.parse(box.dataset.t), sel = $$('[data-city]', box), inp = $('#av-h'), out = $('#av-out'), copy = $('[data-copy="av-out"]');
  var MARK = { ok: 'ok', s403: 'warn', s5: 'bad', time: 'bad', dns: 'bad', tls: 'bad' };

  /* проверенный адрес приходит в ссылке */
  var q = new URLSearchParams(location.search), asked = C.host(q.get('url') || '');
  if (asked) inp.value = asked;

  function draw() {
    var st = {}, h = C.host(inp.value), ul = $('[data-l]', box), head = $('[data-h]', box);
    sel.forEach(function (s) { st[s.dataset.city] = s.value; });
    var r = C.cause(st), c = t.cause[r.id], names = function (x) { return x.map(function (k) { return t.names[k]; }).join(', '); };
    head.textContent = c[1]; head.dataset.k = c[0];
    $('[data-p]', box).textContent = r.also && r.id !== 'mixed' ? t.also : c[2];
    ul.textContent = '';
    r.groups.forEach(function (g) { var li = el('li', 'r6 r6--' + MARK[g[0]]), d = el('div'); li.appendChild(el('span', 'r6__m', t[g[0]])); d.appendChild(el('b', '', names(g[1]))); li.appendChild(d); ul.appendChild(li); });
    $('#av-e').textContent = h ? '' : t.bad; inp.setAttribute('aria-invalid', String(!h));
    var list = function (a) { return a.map(function (x, i) { return (i + 1) + '. ' + x; }).join('\n'); }, steps = list(c[3]), asks = t.asks[c[4]], kind = $('input[name="avs"]:checked', box).value;
    var facts = r.groups.map(function (g) { return t[g[0]] + ': ' + names(g[1]) + '.'; }).join('\n');
    var text = !h ? '' : kind === 'cmd' ? fill(t.cmd[c[4]], 'h', h) : kind === 'mail' ? asks && fill(t.hello, 'h', h) + '\n\n' + facts + '\n\n' + fill(t.look, 'c', c[1].charAt(0).toLowerCase() + c[1].slice(1)) + '\n\n' + t.ask + '\n' + list(asks) : t.site + ': ' + h + '\n' + c[1] + '\n\n' + steps;
    out.textContent = text || (h ? t.nomail : t.wait); copy.disabled = !text;
  }
  box.addEventListener('change', function (ev) {
    if (ev.target.name === 'avp') { var p = C.PRESET[ev.target.value]; sel.forEach(function (s) { s.value = p[s.dataset.city] || 'ok'; }); }
    /* картину поправили руками: готовый случай больше не отмечен */
    else if (ev.target.dataset.city) $$('input[name="avp"]', box).forEach(function (r) { r.checked = false; });
    draw();
  });
  inp.addEventListener('input', draw);
  draw();

  /* ход проверки: город загорается, когда ответил. Порядок и коды взяты из примера отчета */
  var li = $$('.prg__inc li'), rows = $$('.sx .ct16 li'), T = [];
  if (li.length !== rows.length) return;
  li.forEach(function (x) { x.classList.add('pg16'); x.appendChild(el('span', 'pg16__s')); });
  var run = function (on) {
    T.forEach(clearTimeout); T = [];
    li.forEach(function (x, i) {
      var s = $('.pg16__s', x), m = $('.ct16__m', rows[i]).textContent, code = $('.ct16__c', rows[i]).lastChild.textContent;
      x.classList.remove('is-ok', 'is-bad'); s.textContent = t.asked;
      if (on) T.push(setTimeout(function () { x.classList.add(rows[i].classList.contains('ct16--ok') ? 'is-ok' : 'is-bad'); s.textContent = code + ', ' + m; }, 400 + parseInt(m, 10) * 4));
    });
  };
  var last = null, look = function () { var on = document.body.getAttribute('data-view') === 'progress'; if (on !== last) { last = on; run(on); } };
  new MutationObserver(look).observe(document.body, { attributes: true, attributeFilter: ['data-view'] });
  look();
})();
