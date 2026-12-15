/* Статус-страницы, концепт: подсказка по дню на полосе uptime, подписка (в макете письмо не уходит),
   переключение темы и цвета на странице клиента. */
(function () {
  'use strict';
  var tip = document.getElementById('tip');

  // Подсказка по дню. Для клавиатуры и скринридера у полосы есть сводка в aria-label.
  function show(seg) {
    var r = seg.getBoundingClientRect();
    tip.textContent = seg.getAttribute('data-t');
    tip.hidden = false;
    var w = tip.offsetWidth, h = tip.offsetHeight;
    var x = Math.min(Math.max(8, r.left + r.width / 2 - w / 2), window.innerWidth - w - 8);
    var y = r.top - h - 8;
    if (y < 8) y = r.bottom + 8;
    tip.style.left = x + 'px';
    tip.style.top = y + 'px';
  }
  if (tip) {
    // Мышь — по наведению; касание — по нажатию, следующее касание мимо дня закрывает подсказку.
    document.addEventListener('pointerover', function (ev) {
      if (ev.pointerType !== 'mouse') return;
      var seg = ev.target.closest && ev.target.closest('.seg');
      if (seg) show(seg);
    });
    document.addEventListener('pointerout', function (ev) {
      if (ev.pointerType !== 'mouse') return;
      if (ev.target.closest && ev.target.closest('.seg')) tip.hidden = true;
    });
    document.addEventListener('pointerup', function (ev) {
      if (ev.pointerType === 'mouse') return;
      var seg = ev.target.closest && ev.target.closest('.seg');
      if (seg) show(seg); else tip.hidden = true;
    });
    window.addEventListener('scroll', function () { tip.hidden = true; }, { passive: true });
  }

  // Подписка: проверяем адрес и показываем, что будет дальше. В макете ничего не отправляем.
  var EN = document.documentElement.lang === 'en';
  var T = EN ? {
    ok: 'Almost done: on the live page a confirmation link is emailed here. The mockup sends nothing.',
    bad: 'Check the address: it is missing "@" or a domain.',
    empty: 'Enter your email address.'
  } : {
    ok: 'Почти готово: на живой странице сюда придет письмо со ссылкой для подтверждения. В макете письмо не отправляется.',
    bad: 'Проверьте адрес: в нем нет «@» или домена.',
    empty: 'Введите адрес почты.'
  };
  var form = document.querySelector('[data-sub]');
  if (form) {
    var input = form.querySelector('input[type="email"]');
    var msg = form.querySelector('.sub__msg');
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var v = input.value.trim();
      var ok = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
      input.setAttribute('aria-invalid', ok ? 'false' : 'true');
      msg.className = 'sub__msg ' + (ok ? 'sub__msg--ok' : 'sub__msg--err');
      msg.textContent = ok ? T.ok : (v ? T.bad : T.empty);
      if (!ok) input.focus();
    });
    input.addEventListener('input', function () {
      if (input.getAttribute('aria-invalid') === 'true') {
        input.removeAttribute('aria-invalid');
        msg.textContent = '';
        msg.className = 'sub__msg';
      }
    });
  }

  // Панель концепта: тема и цвет.
  function bind(attr, key) {
    var btns = document.querySelectorAll('[' + attr + ']');
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        document.documentElement.setAttribute(key, b.getAttribute(attr));
        btns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      });
    });
  }
  bind('data-set-theme', 'data-theme');
  bind('data-set-accent', 'data-accent');
})();
