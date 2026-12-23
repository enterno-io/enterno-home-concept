/* Фильтр таблицы «Все проверки». Запросов к серверу нет. */
(function () {
  'use strict';
  var box = document.querySelector('[data-dck]');
  if (!box) return;
  var say = box.querySelector('[role="status"]'), rows = Array.prototype.slice.call(box.querySelectorAll('tbody tr'));
  box.addEventListener('change', function (ev) {
    if (ev.target.name !== 'dck') return;
    var k = ev.target.value, n = 0;
    rows.forEach(function (tr) { tr.hidden = !!k && tr.dataset.st !== k; if (!tr.hidden) n++; });
    say.textContent = say.dataset.n.replace('{n}', n);
  });
})();
