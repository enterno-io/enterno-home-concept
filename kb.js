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

  /* содержание лонгрида */
  var toc = $('.kb-toc details');
  if (toc) {
    if (matchMedia('(max-width:1100px)').matches) toc.open = false;
    var hs = $$('.kb-text h2[id]'), wait;
    var mark = function () {
      wait = 0; var cur = null; hs.forEach(function (x) { if (x.getBoundingClientRect().top < innerHeight * .35) cur = x.id === 'chk-h' ? 'chk' : x.id; });
      $$('a', toc).forEach(function (a) { if (a.getAttribute('href') === '#' + cur) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    };
    addEventListener('scroll', function () { if (!wait) wait = requestAnimationFrame(mark); }, { passive: true }); mark();
  }
})();
