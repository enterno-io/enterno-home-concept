/* Главная enterno.io — концепт: проверка адреса, вкладки «как это работает», копирование, тарифы и подбор тарифа. */
(function () {
  'use strict';

  /* форма проверки: пустой адрес не отправляем, показываем ошибку под полем */
  var form = document.querySelector('[data-chk]');
  if (form) {
    var input = form.querySelector('input[name="url"]');
    var err = form.querySelector('.chk__err');
    form.addEventListener('submit', function (ev) {
      var v = input.value.trim().replace(/^https?:\/\//i, '').replace(/\/+$/, '');
      if (!v || v.indexOf('.') < 1 || /\s/.test(v)) {
        ev.preventDefault();
        err.textContent = err.getAttribute('data-msg');
        input.setAttribute('aria-invalid', 'true');
        input.focus();
        return;
      }
      input.value = v;
    });
    input.addEventListener('input', function () {
      if (input.getAttribute('aria-invalid')) { input.removeAttribute('aria-invalid'); err.textContent = ''; }
    });
  }
  document.querySelectorAll('[data-focus-check]').forEach(function (a) {
    a.addEventListener('click', function (ev) {
      var inp = document.getElementById('chk-url');
      if (!inp) return;
      ev.preventDefault();
      inp.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' });
      inp.focus({ preventScroll: true });
    });
  });

  /* вкладки: стрелки, Home/End, без автопереключения */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.steps [role="tab"]'));
  function select(i, focus) {
    tabs.forEach(function (t, k) {
      var on = k === i;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    });
    if (focus) tabs[i].focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(i, false); });
    t.addEventListener('keydown', function (ev) {
      var n = tabs.length, k = null;
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowRight') k = (i + 1) % n;
      else if (ev.key === 'ArrowUp' || ev.key === 'ArrowLeft') k = (i - 1 + n) % n;
      else if (ev.key === 'Home') k = 0;
      else if (ev.key === 'End') k = n - 1;
      if (k !== null) { ev.preventDefault(); select(k, true); }
    });
  });

  /* копирование сниппета */
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    var label = b.querySelector('span');
    var orig = label.textContent;
    b.addEventListener('click', function () {
      var text = document.getElementById(b.getAttribute('data-copy')).textContent;
      var done = function () {
        label.textContent = b.getAttribute('data-done');
        setTimeout(function () { label.textContent = orig; }, 2000);
      };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, function () {});
      else {
        var ta = document.createElement('textarea');
        ta.value = text; ta.setAttribute('readonly', ''); ta.className = 'sr';
        document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); done(); } catch (e) {}
        ta.remove();
      }
    });
  });

  /* тарифы: период оплаты и подбор по числу мониторов */
  var pr = document.querySelector('.pricing');
  if (pr) {
    pr.querySelectorAll('[data-bill-set]').forEach(function (b) {
      b.addEventListener('click', function () {
        pr.setAttribute('data-bill', b.getAttribute('data-bill-set'));
        pr.querySelectorAll('[data-bill-set]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      });
    });
    var range = document.getElementById('calc-n');
    var out = document.getElementById('calc-out');
    var plans = Array.prototype.slice.call(pr.querySelectorAll('.plan'));
    var esc = function (s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
    var calc = function () {
      var steps = range.getAttribute('data-steps').split(',').map(Number), n = steps[+range.value], fit = null;
      range.setAttribute('aria-valuetext', String(n));
      plans.forEach(function (p) { p.classList.remove('plan--fit'); });
      for (var i = 0; i < plans.length; i++) if (n <= +plans[i].getAttribute('data-max')) { fit = plans[i]; break; }
      if (fit) {
        fit.classList.add('plan--fit');
        out.innerHTML = esc(out.getAttribute('data-fit')).replace('{n}', '<b>' + n + '</b>').replace('{p}', '<b>' + esc(fit.getAttribute('data-name')) + '</b>');
      } else out.textContent = out.getAttribute('data-big');
    };
    range.addEventListener('input', calc);
    calc();
  }

  /* инструменты: на телефоне разделы свернуты, на широком экране раскрыты и не сворачиваются */
  var mq = matchMedia('(max-width: 600px)');
  var groups = document.querySelectorAll('.tg');
  var syncTools = function () { groups.forEach(function (d) { d.open = !mq.matches; }); };
  groups.forEach(function (d) {
    d.querySelector('summary').addEventListener('click', function (ev) { if (!mq.matches) ev.preventDefault(); });
  });
  syncTools();
  if (mq.addEventListener) mq.addEventListener('change', syncTools);
})();
