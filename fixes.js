/* План правок: отметки «Сделано» в этом браузере. Счетчики вердикта открывают нужный фильтр проверок. */
(function () {
  'use strict';
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var bar = document.querySelector('[data-prog]'), steps = $$('[data-step]');
  if (bar && steps.length) {
    /* отметки привязаны к домену отчета и названию шага: чужой отчет их не покажет */
    var dom = document.querySelector('.rh__host'), key = 'enterno-plan:' + location.pathname + ':' + (dom ? dom.textContent.trim() : ''), done = {};
    var id = function (li) { return li.querySelector('h4').textContent.replace(/^\d+\.\s*/, ''); };
    try { done = JSON.parse(localStorage.getItem(key)) || {}; } catch (er) { done = {}; }
    var out = bar.querySelector('[role="status"]'), meter = bar.querySelector('progress'), fin = bar.querySelector('.fxp__f');
    var draw = function () {
      var n = steps.filter(function (li) {
        var on = !!done[id(li)];
        li.classList.toggle('is-done', on);
        li.querySelector('[data-tick]').checked = on;
        return on;
      }).length;
      out.textContent = bar.dataset.t.replace('{a}', n).replace('{b}', steps.length);
      meter.max = steps.length; meter.value = n;
      fin.hidden = n < steps.length;
      bar.hidden = false;
    };
    steps.forEach(function (li, i) {
      li.querySelector('[data-tick]').addEventListener('change', function (ev) {
        done[id(li)] = ev.target.checked ? 1 : 0;
        try { localStorage.setItem(key, JSON.stringify(done)); } catch (er) { /* хранилище закрыто: отметки живут до перезагрузки */ }
        draw();
        /* следующий несделанный шаг раскрывается сам, фокус остается на месте */
        var next = ev.target.checked && steps.filter(function (s, k) { return k > i && !done[id(s)]; })[0];
        if (next) next.querySelector('details').open = true;
      });
    });
    draw();
  }

  $$('[data-dck-go]').forEach(function (a) {
    a.addEventListener('click', function () {
      var r = document.querySelector('input[name="dck"][value="' + a.dataset.dckGo + '"]');
      if (r) { r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); }
    });
  });
})();
