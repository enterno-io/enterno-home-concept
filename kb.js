/* База знаний: фигуры, которые читатель меняет сам. Все считается в браузере. */
(function () {
  'use strict';
  var C = window.P14, en = document.documentElement.lang === 'en', T = function (r, e) { return en ? e : r; };
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* статья: ключи цепочки и дата */
  var lab = $('#lab');
  if (lab) (function () {
    var d = $('#lab-d'), o = $('#lab-o'), h = $('#lab-h'), p = $('#lab-p');
    function draw() {
      var k = [0, 1, 2].map(function (n) { return $('[name=k' + n + ']:checked').value; }), at = new Date(Date.UTC(2026, 11, 28 + +d.value)), r = C.gate(k, at);
      o.textContent = at.toLocaleDateString(en ? 'en-US' : 'ru-RU', en ? { timeZone: 'UTC', month: 'short', day: 'numeric', year: 'numeric' } : { timeZone: 'UTC', day: '2-digit', month: '2-digit', year: 'numeric' });
      d.setAttribute('aria-valuetext', o.textContent); lab.classList.toggle('is-bad', r.no);
      $$('.kb-key', lab).forEach(function (f, n) { f.classList.toggle('is-bad', r.no && r.bad.indexOf(n) > -1); });
      h.textContent = r.no ? T('Chrome показывает предупреждение', 'Chrome shows a warning') : T('Сайт открывается', 'The site opens');
      p.textContent = r.no ? T('Ключ P-256 у центра: ', 'P-256 key at the authority: ') + r.bad.map(function (n) { return n === 1 ? T('промежуточный', 'intermediate') : T('корневой', 'root'); }).join(', ') + T('. Замените цепочку.', '. Replace the chain.')
        : !r.on ? r.bad.length ? T('Пока открывается. С 15 марта эта цепочка не пройдет.', 'It opens for now. From March 15 this chain fails.') : T('С этой цепочкой и после 15 марта все будет хорошо.', 'This chain stays fine after March 15.') : T('У центров нет ключей P-256, правило эту цепочку не затрагивает.', 'No authority has a P-256 key, so the rule does not affect this chain.');
    }
    lab.addEventListener('input', draw); window.addEventListener('pageshow', draw); draw();
  })();

  /* термин TTL: секунды в минуты, часы и дни */
  var tv = $('#tv');
  if (tv) (function () {
    var s = $('#tv-s'), o = $('#tv-o'), n = $('#tv-n'), say = n.textContent;
    function draw() { var r = C.dur(s.value, en); o.textContent = r || ''; o.hidden = !r; n.textContent = r ? say : n.getAttribute('data-e'); s.setAttribute('aria-invalid', String(!r)); $$('[data-tv]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-tv') === s.value.trim())); }); }
    s.addEventListener('input', draw); tv.addEventListener('submit', function (e) { e.preventDefault(); draw(); }); $$('[data-tv]').forEach(function (b) { b.addEventListener('click', function () { s.value = b.getAttribute('data-tv'); draw(); }); }); window.addEventListener('pageshow', draw);
  })();

  /* ссылка на статью */
  var cp = $('#cpl');
  if (cp) cp.addEventListener('click', function () {
    var say = function (k) { $('span', cp).textContent = cp.getAttribute(k); };
    if (!navigator.clipboard) return say('data-no');
    navigator.clipboard.writeText(cp.getAttribute('data-u')).then(function () { say('data-ok'); }, function () { say('data-no'); });
  });

  /* содержание статьи */
  var toc = $('.kb-toc details');
  if (toc) {
    if (matchMedia('(max-width:1100px)').matches) toc.open = false;
    var hs = $$('.kb-text h2[id]'), wait;
    var mark = function () {
      wait = 0; var cur = null; hs.forEach(function (x) { if (x.getBoundingClientRect().top < innerHeight * .35) cur = x.id === 'chk-h' ? 'chk' : x.id; });
      $$('a', toc).forEach(function (a) {
        if (a.getAttribute('href') !== '#' + cur) return a.removeAttribute('aria-current');
        if (a.hasAttribute('aria-current')) return;
        a.setAttribute('aria-current', 'true');
        var p = toc.getBoundingClientRect(), r = a.getBoundingClientRect(); /* список длиннее экрана: текущий пункт держим на виду */
        if (toc.scrollHeight > toc.clientHeight && (r.top < p.top + 40 || r.bottom > p.bottom - 40)) toc.scrollTop += r.top - p.top - p.height / 2;
      });
    };
    addEventListener('scroll', function () { if (!wait) wait = requestAnimationFrame(mark); }, { passive: true }); mark();
  }
})();
