/* Концепт /ssl и остальных инструментов: переключатель состояний (кто смотрит × экран) и демо-действия без запросов к enterno.io. */
(function () {
  'use strict';
  var body = document.body;
  var ACCT = ['guest', 'free', 'paid'], VIEW = ['landing', 'progress', 'result', 'error'].concat(document.querySelector('.v-lim') ? ['limit'] : []);
  var planBtn = document.querySelector('.stw [data-st="plan"]');
  var input = document.getElementById('chk-url') || document.querySelector('form[data-own="dkim"] #own-in');
  /* data-tool и data-mon — какой инструмент на странице; без них это /ssl */
  var tool = body.getAttribute('data-tool') || 'ssl', mon = body.getAttribute('data-mon') || tool;
  var host = (document.documentElement.lang === 'ru') ? 'example.ru' : 'example.com';
  var lastView = null;

  function press(attr, val) {
    document.querySelectorAll('.stw [data-' + attr + ']').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-' + attr) === val));
    });
  }

  function apply(acct, view, push) {
    if (ACCT.indexOf(acct) < 0) acct = 'guest';
    if (VIEW.indexOf(view) < 0) view = 'landing';
    body.setAttribute('data-acct', acct);
    body.setAttribute('data-view', view);
    /* шапка: гость или вошел; тариф переключаем ее же кнопкой, чтобы она пересчитала счетчик мониторов */
    body.setAttribute('data-auth', acct === 'guest' ? 'out' : 'in');
    var wantPlan = acct === 'paid' ? 'paid' : 'free';
    if (planBtn && body.getAttribute('data-plan') !== wantPlan) planBtn.click();
    press('acct', acct);
    press('view', view);
    /* поле трогаем только при смене экрана, введенное при смене аккаунта не теряется */
    var changed = view !== lastView;
    if (input && changed) input.value = view === 'landing' ? '' : host;
    lastView = view;
    syncDomain();
    if (changed) progress(view === 'progress');
    if (push && window.history && history.replaceState) {
      var q = new URLSearchParams(location.search);
      q.set('acct', acct); q.set('view', view);
      history.replaceState(null, '', location.pathname + '?' + q.toString() + location.hash);
    }
  }

  document.querySelectorAll('.stw [data-acct]').forEach(function (b) {
    b.addEventListener('click', function () { apply(b.getAttribute('data-acct'), body.getAttribute('data-view'), true); });
  });
  document.querySelectorAll('.stw [data-view]').forEach(function (b) {
    b.addEventListener('click', function () { apply(body.getAttribute('data-acct'), b.getAttribute('data-view'), true); });
  });

  /* Домен из формы уходит в регистрацию, как у кнопки после результата в продукте:
     гость — /register?m=<домен>&utm_source=tool_ssl (монитор SSL создастся после регистрации),
     вошедший — «Сразу следить» ведет на добавление монитора в один клик. */
  function hostOf(v) {
    v = String(v || '').trim().replace(/^https?:\/\//i, '');
    if (!v || /[\s@]/.test(v.split(/[\/?#]/)[0])) return '';
    var hn; try { hn = new URL('https://' + v).hostname.replace(/\.$/, ''); } catch (er) { return ''; }
    return /^[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(hn) && hn.length <= 253 ? hn : '';
  }
  /* register.php проверяет m через validateUrl(), ей нужна схема — поэтому https://домен; метки как в _tool-result-cta.php */
  var UTM = [['utm_source', 'tool_' + tool], ['utm_medium', 'internal'], ['utm_campaign', 'save_track']];
  var hint = document.querySelector('#chk-hint a');
  var hintHref = hint ? hint.getAttribute('href') : '';
  function syncDomain() {
    var h = hostOf(input && input.value), guest = body.getAttribute('data-acct') === 'guest';
    document.querySelectorAll('a[href]').forEach(function (a) {
      if (a === hint) return;
      var u; try { u = new URL(a.href); } catch (er) { return; }
      if (u.hostname !== 'enterno.io' || !/\/register$/.test(u.pathname)) return;
      var d = h || a.getAttribute('data-m'); /* data-m — домен отчета: кнопки результата знают его и при пустом поле */
      UTM.forEach(function (kv) { if (d) u.searchParams.set(kv[0], kv[1]); else u.searchParams.delete(kv[0]); });
      if (d) u.searchParams.set('m', 'https://' + d); else u.searchParams.delete('m');
      a.href = u.toString();
    });
    if (!hint) return;
    var u2 = new URL(hintHref, location.href);
    if (!guest) {
      u2.pathname = u2.pathname.replace(/\/register$/, '/monitors');
      u2.search = '';
      u2.searchParams.set('add', '1'); u2.searchParams.set('type', mon);
      if (h) u2.searchParams.set('url', h);
    } else if (h) { u2.searchParams.set('m', 'https://' + h); }
    if (h || !guest) UTM.forEach(function (kv) { u2.searchParams.set(kv[0], kv[1]); });
    hint.href = u2.toString();
  }
  if (input) input.addEventListener('input', syncDomain);
  /* примеры под формой (home.js) и «Проверить другой домен» меняют поле без события input */
  document.addEventListener('click', function (ev) {
    if (ev.target.closest && ev.target.closest('[data-ex],[data-again]')) setTimeout(syncDomain, 0);
  });

  /* «Идет проверка»: как Ent.form.setLoading в продукте — полоса без процентов, секунды и фраза по порогам
     15 и 60 с (ENT-016: этапов, которых страница не видит, не показываем). Кнопка формы занята. */
  var prg = document.querySelector('[data-prg]');
  var submit = document.querySelector('#check button[type="submit"]');
  var submitLabel = submit ? submit.querySelector('span') : null;
  var submitText = submitLabel ? submitLabel.textContent : '';
  var prgTimer = null, prgStart = 0, prgTick = null;
  function progress(on) {
    if (prgTimer) { clearInterval(prgTimer); prgTimer = null; }
    if (submit) {
      submit.disabled = on;
      submit.classList.toggle('is-busy', on);
      if (on) submit.setAttribute('aria-busy', 'true'); else submit.removeAttribute('aria-busy');
      if (submitLabel) submitLabel.textContent = on ? (prg ? prg.getAttribute('data-ph').split('|')[0] : submitText) : submitText;
    }
    if (!on || !prg) return;
    var ph = prg.getAttribute('data-ph').split('|'), unit = prg.getAttribute('data-sec');
    var phEl = prg.querySelector('.prg__ph'), tEl = prg.querySelector('.prg__t');
    prgStart = Date.now();
    function tick() {
      var sec = Math.floor((Date.now() - prgStart) / 1000);
      var label = sec >= 60 ? ph[2] : sec >= 15 ? ph[1] : ph[0];
      if (phEl.textContent !== label) phEl.textContent = label;
      tEl.textContent = sec > 0 ? sec + ' ' + unit : '';
      prg.classList.toggle('prg--slow', sec >= 15);
      prg.classList.toggle('prg--stuck', sec >= 60);
    }
    prgTick = tick;
    tick();
    prgTimer = setInterval(tick, 1000);
  }
  if (prg) {
    var cancel = prg.querySelector('[data-prg-cancel]');
    if (cancel) cancel.addEventListener('click', function () {
      apply(body.getAttribute('data-acct'), 'landing', true);
      if (input) { input.value = host; syncDomain(); input.focus(); }
    });
    prg.querySelectorAll('[data-prg-jump]').forEach(function (b) {
      b.addEventListener('click', function () {
        prgStart = Date.now() - parseInt(b.getAttribute('data-prg-jump'), 10) * 1000;
        if (prgTick) prgTick();
      });
    });
  }

  /* лимит обнуляется в полночь по Москве (UTC+3, без перехода на летнее время) */
  document.querySelectorAll('[data-left]').forEach(function (el) {
    var min = 1440 - Math.floor((Date.now() / 60000 + 180) % 1440), h = Math.floor(min / 60), m = min % 60;
    el.textContent = el.dataset.t.replace('{t}', (h ? h + ' ' + el.dataset.h : '') + (h && m ? ' ' : '') + (m || !h ? m + ' ' + el.dataset.m : ''));
  });

  var q = new URLSearchParams(location.search);
  apply(q.get('acct') || 'guest', q.get('view') || 'landing', false);

  /* «Проверить другой домен»: к форме, поле очищено и в фокусе */
  document.querySelectorAll('[data-again]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (!input) return;
      setTimeout(function () { input.value = ''; input.focus(); }, 0);
    });
  });

  /* «Проверить еще раз»: к форме, домен остается, поле в фокусе */
  document.querySelectorAll('[data-recheck]').forEach(function (a) {
    a.addEventListener('click', function () { if (input) setTimeout(function () { input.focus(); }, 0); });
  });

  /* гость: форма «Следить» ничего не отправляет */
  var wf = document.querySelector('[data-demo-watch]');
  if (wf) {
    wf.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var msg = document.getElementById('wt-msg'), mail = wf.elements.email, ok = wf.elements.consent;
      var mailOk = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail.value.trim()), valid = mailOk && ok.checked;
      mail.setAttribute('aria-invalid', String(!mailOk));
      ok.setAttribute('aria-invalid', String(!ok.checked));
      msg.textContent = valid ? msg.getAttribute('data-ok') : msg.getAttribute('data-err');
      msg.classList.toggle('wt__msg--err', !valid);
      if (!valid) (mailOk ? ok : mail).focus();
    });
  }

  /* «Разведчик»: монитор добавлен одной кнопкой */
  var fb = document.querySelector('[data-demo-follow]');
  if (fb) {
    fb.addEventListener('click', function () {
      var done = fb.parentNode.querySelector('.wt__done');
      fb.hidden = true;
      if (done) { done.hidden = false; var a = done.querySelector('a'); if (a) a.focus(); }
    });
  }
})();
