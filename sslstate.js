/* Концепт /ssl: переключатель состояний (кто смотрит × экран) и демо-действия без запросов к enterno.io. */
(function () {
  'use strict';
  var body = document.body;
  var ACCT = ['guest', 'free', 'paid'], VIEW = ['landing', 'result', 'error'];
  var planBtn = document.querySelector('.stw [data-st="plan"]');
  var input = document.getElementById('chk-url');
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
    if (input && view !== lastView) input.value = view === 'landing' ? '' : host;
    lastView = view;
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

  /* PDF в концепте не скачивается: говорим об этом прямо на кнопке */
  document.querySelectorAll('[data-demo-pdf]').forEach(function (b) {
    b.addEventListener('click', function () { var sp = b.querySelector('span'); if (sp) sp.textContent = b.getAttribute('data-demo-pdf'); });
  });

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
