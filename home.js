/* Главная enterno.io — концепт: проверка адреса, вкладки и примеры, калькулятор простоя, копирование, счетчики, подсветка карточек, подписка, тарифы. */
(function () {
  'use strict';

  /* форма проверки: пустой адрес не отправляем, показываем ошибку под полем */
  var form = document.querySelector('[data-chk]');
  if (form) {
    var input = form.querySelector('.chk__in');
    var err = form.querySelector('.chk__err');
    form.addEventListener('submit', function (ev) {
      var v = input.value.trim();
      /* редиректам важны схема и слеш в конце: там адрес уходит как введен */
      if (!form.hasAttribute('data-raw')) v = v.replace(/^https?:\/\//i, '').replace(/\/+$/, '');
      var priv = form.getAttribute('data-host'), inner = false;
      if (priv) {
        v = v.replace(/^[a-z]+:\/\//i, '').split(/[\/?#]/)[0].split('@').pop().replace(/:\d*$/, '');
        inner = /^(0|10|127|192\.168|169\.254|172\.(1[6-9]|2\d|3[01])|100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.[\d.]+$/.test(v);
      }
      var asn = form.hasAttribute('data-asn') && /^(as)?\d{1,10}$/i.test(v); /* номер сети точки не содержит */
      if (inner || !v || !asn && v.indexOf('.') < 1 || priv && v.indexOf(':') > -1 || /\s/.test(v)) {
        ev.preventDefault();
        err.textContent = inner ? priv : err.getAttribute('data-msg');
        input.setAttribute('aria-invalid', 'true');
        input.focus();
        return;
      }
      input.value = v;
    });
    input.addEventListener('input', function () {
      if (input.getAttribute('aria-invalid')) { input.removeAttribute('aria-invalid'); err.textContent = ''; }
    });

    /* вкладки: что проверить — меняют адрес формы и подпись кнопки; стрелки переключают, как у radiogroup */
    var tabs = Array.prototype.slice.call(form.querySelectorAll('.tab'));
    var btnL = form.querySelector('[data-btn-l]');
    var pick = function (tab, focus) {
      tabs.forEach(function (x) { var on = x === tab; x.setAttribute('aria-checked', on ? 'true' : 'false'); x.tabIndex = on ? 0 : -1; });
      form.action = tab.getAttribute('data-act');
      if (btnL) btnL.textContent = tab.getAttribute('data-btn');
      if (focus) tab.focus();
    };
    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { pick(tab, false); });
      tab.addEventListener('keydown', function (ev) {
        var k = ev.key, n = tabs.length, j = -1;
        if (k === 'ArrowRight' || k === 'ArrowDown') j = (i + 1) % n;
        else if (k === 'ArrowLeft' || k === 'ArrowUp') j = (i - 1 + n) % n;
        else if (k === 'Home') j = 0;
        else if (k === 'End') j = n - 1;
        if (j < 0) return;
        ev.preventDefault();
        pick(tabs[j], true);
      });
    });

    /* примеры адресов: подставить в поле, фокус на кнопку — остается нажать Enter */
    form.querySelectorAll('[data-ex]').forEach(function (b) {
      b.addEventListener('click', function () {
        input.value = b.getAttribute('data-ex');
        input.removeAttribute('aria-invalid');
        err.textContent = '';
        form.querySelector('button[type="submit"]').focus();
      });
    });
  }

  /* калькулятор простоя: прямые потери выручки за минуты простоя против месячной цены тарифа */
  var dc = document.querySelector('[data-dc]');
  if (dc) {
    var dcRev = dc.querySelector('#dc-rev'), dcMin = dc.querySelector('#dc-min'), dcOut = dc.querySelector('.dc__out');
    var dcLoc = dc.getAttribute('data-lang') === 'ru' ? 'ru-RU' : 'en-US';
    var dcCur = dc.getAttribute('data-cur'), dcPrice = +dc.getAttribute('data-price');
    var money = function (v) {
      var s = new Intl.NumberFormat(dcLoc, { maximumFractionDigits: 0 }).format(Math.round(v));
      return dcCur === '₽' ? s + ' ₽' : dcCur + s;
    };
    var dcCalc = function () {
      var rev = Math.max(0, parseFloat(dcRev.value) || 0), min = Math.max(0, parseFloat(dcMin.value) || 0);
      var loss = rev / 30 / 24 / 60 * min;
      if (!rev || !min) { dcOut.textContent = dc.getAttribute('data-empty'); dc.classList.remove('dc--big'); return; }
      var ratio = dcPrice > 0 ? loss / dcPrice : 0;
      var big = ratio >= 1.5;
      var x = new Intl.NumberFormat(dcLoc, { maximumFractionDigits: ratio < 10 ? 1 : 0 }).format(ratio);
      var tpl = dc.getAttribute(big ? 'data-big' : 'data-small');
      dcOut.textContent = tpl.replace('{loss}', loss < 1 ? dc.getAttribute('data-lt') : money(loss)).replace('{x}', x).replace('{plan}', dc.getAttribute('data-plan')).replace('{price}', money(dcPrice));
      dc.classList.toggle('dc--big', big);
    };
    dcRev.addEventListener('input', dcCalc);
    dcMin.addEventListener('input', dcCalc);
    dcCalc();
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

  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* подсветка карточек под курсором: только мышь, без анимации при reduced motion */
  if (!reduce && matchMedia('(pointer: fine)').matches) {
    document.querySelectorAll('.spot').forEach(function (el) {
      el.addEventListener('pointermove', function (ev) {
        var r = el.getBoundingClientRect();
        el.style.setProperty('--mx', (ev.clientX - r.left) + 'px');
        el.style.setProperty('--my', (ev.clientY - r.top) + 'px');
      });
    });
  }

  /* счетчики: досчитывают до значения, когда блок попадает в экран; в разметке уже итоговые числа */
  var lvs = document.querySelector('.lvs');
  if (lvs && !reduce && 'IntersectionObserver' in window) {
    var loc = lvs.getAttribute('data-lang') === 'ru' ? 'ru-RU' : 'en-US';
    var nums = Array.prototype.slice.call(lvs.querySelectorAll('.lv__n'));
    var fmt = function (v, d) { return new Intl.NumberFormat(loc, { minimumFractionDigits: d, maximumFractionDigits: d }).format(v); };
    var io = new IntersectionObserver(function (es) {
      if (!es.some(function (e) { return e.isIntersecting; })) return;
      io.disconnect();
      var t0 = performance.now(), dur = 1200;
      var step = function (t) {
        var k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
        nums.forEach(function (n) { var d = +n.getAttribute('data-dec'); n.textContent = fmt(+n.getAttribute('data-to') * e, d); });
        if (k < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }, { threshold: 0.4 });
    io.observe(lvs);
  }

  /* подписка: в концепте ничего не отправляет, только проверяет адрес и пишет пояснение */
  var nl = document.querySelector('[data-nl]');
  if (nl) {
    var nIn = nl.querySelector('input[type="email"]'), nMsg = nl.querySelector('.nl__msg');
    nl.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var ok = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(nIn.value.trim());
      nMsg.classList.toggle('is-err', !ok);
      nMsg.textContent = nMsg.getAttribute(ok ? 'data-demo' : 'data-err');
      if (ok) nIn.removeAttribute('aria-invalid'); else { nIn.setAttribute('aria-invalid', 'true'); nIn.focus(); }
    });
    nIn.addEventListener('input', function () {
      if (nIn.getAttribute('aria-invalid')) { nIn.removeAttribute('aria-invalid'); nMsg.textContent = ''; nMsg.classList.remove('is-err'); }
    });
  }

  /* копирование сниппета: при неудаче выделяем текст и просим скопировать вручную */
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    var label = b.querySelector('span');
    var orig = label.textContent;
    var src = document.getElementById(b.getAttribute('data-copy'));
    var say = function (msg) {
      label.textContent = msg;
      setTimeout(function () { label.textContent = orig; }, 2500);
    };
    var fail = function () {
      var r = document.createRange(); r.selectNodeContents(src);
      var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
      say(b.getAttribute('data-fail'));
    };
    b.addEventListener('click', function () {
      var text = src.textContent;
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(function () { say(b.getAttribute('data-done')); }, fail);
        return;
      }
      var ta = document.createElement('textarea'), ok = false;
      ta.value = text; ta.setAttribute('readonly', ''); ta.className = 'sr';
      document.body.appendChild(ta); ta.select();
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; /* старый браузер без copy: ниже ручной путь */ }
      ta.remove();
      if (ok) say(b.getAttribute('data-done')); else fail();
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
      
      plans.forEach(function (p) { p.classList.remove('plan--fit'); });
      for (var i = 0; i < plans.length; i++) if (n <= +plans[i].getAttribute('data-max')) { fit = plans[i]; break; }
      if (fit) {
        fit.classList.add('plan--fit');
        out.innerHTML = esc(out.getAttribute('data-fit')).replace('{n}', '<b>' + n + '</b>').replace('{p}', '<b>' + esc(fit.getAttribute('data-name')) + '</b>');
      } else out.textContent = out.getAttribute('data-big');
      range.setAttribute('aria-valuetext', out.textContent);
    };
    range.addEventListener('input', calc);
    calc();
  }

  /* инструменты: на телефоне разделы свернуты, на широком экране раскрыты и не сворачиваются */
  var mq = matchMedia('(max-width: 600px)');
  var groups = document.querySelectorAll('.tg');
  var syncTools = function () { groups.forEach(function (d) { d.open = !mq.matches; d.querySelector('summary').tabIndex = mq.matches ? 0 : -1; }); };
  groups.forEach(function (d) {
    d.querySelector('summary').addEventListener('click', function (ev) { if (!mq.matches) ev.preventDefault(); });
  });
  syncTools();
  if (mq.addEventListener) mq.addEventListener('change', syncTools);
})();
