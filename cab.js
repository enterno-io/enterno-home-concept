/* Концепт кабинета enterno.io: состояния тарифов, экраны, команды (Ctrl+K), окна. Без сетевых запросов. */
(function () {
  'use strict';
  var C = window.CAB, body = document.body;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var acct = 'free', view = 'overview', prod = '', lastFocus = null;
  var PLANKEY = { 'new': 'free', free: 'free', overdue: 'free', trial: 'pro', starter: 'starter', pro: 'pro', business: 'business' };
  var PRICE = C.price;

  function rank() { return C.states[acct].rank; }
  function locked(el) { var m = el.getAttribute('data-min'); return m ? rank() < C.rank[m] : false; }
  function fmt(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }

  /* ── тариф ── */
  function applyAcct() {
    var s = C.states[acct];
    body.setAttribute('data-acct', acct);
    body.setAttribute('data-rank', s.rank);
    var down = s.mon ? 1 : 0;
    var vals = {
      plan: s.plan, mon: s.mon, monL: s.monL, monOf: s.mon + ' из ' + fmt(s.monL), monUp: Math.max(0, s.mon - down),
      intv: s.intv, hist: s.hist, ai: s.ai, aiL: fmt(s.aiL), w: s.w, wL: s.wL, dns: s.dns, team: s.team, teamL: s.teamL,
      api: fmt(s.api), wh: s.wh, inc: s.inc, price: PRICE[PLANKEY[acct]] || ''
    };
    $$('[data-k]').forEach(function (el) { var k = el.getAttribute('data-k'); if (k in vals) el.textContent = vals[k]; });
    $$('[data-k="inc"]').forEach(function (el) { el.hidden = !s.inc; });
    var sys = $('[data-sys]'); sys.hidden = !s.inc;
    $$('[data-meter]').forEach(function (m) {
      var k = m.getAttribute('data-meter'), p = { mon: [s.mon, s.monL], ai: [s.ai, s.aiL], w: [s.w, s.wL] }[k], r = p[1] ? p[0] / p[1] : 0;
      m.firstElementChild.style.width = Math.max(r ? 3 : 0, Math.round(r * 100)) + '%';
      m.classList.toggle('is-hi', r >= 0.8 && r < 1); m.classList.toggle('is-full', r >= 1);
      m.setAttribute('role', 'img'); m.setAttribute('aria-label', 'Занято ' + Math.round(r * 100) + '%');
    });
    $$('[data-show]').forEach(function (el) { el.hidden = el.getAttribute('data-show').split(' ').indexOf(acct) < 0; });
    $$('[data-min]').forEach(function (el) { el.classList.toggle('is-locked', locked(el)); });
    $$('[data-min-svg]').forEach(function (g) { g.style.display = rank() < C.rank[g.getAttribute('data-min-svg')] ? 'none' : ''; });
    var pk = PLANKEY[acct];
    $$('[data-plan-col]').forEach(function (td) { td.classList.toggle('cur', td.getAttribute('data-plan-col') === pk); });
    $$('[data-acct]').forEach(function (b) { if (b.tagName === 'BUTTON') b.setAttribute('aria-pressed', String(b.getAttribute('data-acct') === acct)); });
  }

  /* ── экраны ── */
  function showView(v, p, push, focus) {
    var own = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
    if (v === 'prod' && !own(C.products, p)) v = 'products';
    if (v !== 'prod' && !own(C.views, v)) v = 'overview';
    body.setAttribute('data-view', v);
    view = v; prod = v === 'prod' ? p : '';
    $$('.view').forEach(function (s) { s.hidden = s.getAttribute('data-v') !== v; });
    if (v === 'prod') {
      var P = C.products[p];
      $('[data-prod-t]').textContent = P.t; $('[data-prod-d]').textContent = P.d;
      $('[data-prod-w]').textContent = P.w; $('[data-prod-a]').href = P.u;
    }
    $$('.side a[data-go], .tabbar a[data-go]').forEach(function (a) {
      var on = a.getAttribute('data-go') === v && (v !== 'prod' || a.getAttribute('data-p') === p);
      if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    $$('.stw [data-view]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === v)); });
    document.title = (v === 'prod' ? C.products[p].t : (C.views[v] || 'Кабинет')) + ' · Кабинет enterno.io — концепт';
    if (push !== false) {
      var q = '?acct=' + acct + '&view=' + v + (prod ? '&p=' + prod : '');
      history[push === 'replace' ? 'replaceState' : 'pushState'](null, '', q);
    }
    if (focus) {
      var h = $$('.view[data-v="' + v + '"] h1').filter(function (x) { return !x.closest('[hidden]'); })[0];
      if (h) h.focus(); window.scrollTo(0, 0);
    }
  }

  function readUrl() {
    var q = new URLSearchParams(location.search);
    var a = q.get('acct'); if (a && Object.prototype.hasOwnProperty.call(C.states, a)) acct = a;
    applyAcct();
    showView(q.get('view') || 'overview', q.get('p') || '', false);
  }

  /* ── окна ── */
  var openPop = null;
  function closePop(back) {
    if (!openPop) return;
    var b = $('[data-pop="' + openPop.id + '"]');
    openPop.hidden = true; if (b) b.setAttribute('aria-expanded', 'false');
    if (back && b) b.focus();
    openPop = null;
  }
  function togglePop(btn) {
    var p = document.getElementById(btn.getAttribute('data-pop'));
    if (openPop === p) { closePop(false); return; }
    closePop(false); openPop = p; p.hidden = false; btn.setAttribute('aria-expanded', 'true');
    var f = p.querySelector('a,button'); if (f) f.focus();
  }

  var openDlg = null;
  function dlgOpen(d) {
    lastFocus = document.activeElement; closePop(false); closeSide();
    $('[data-scrim]').hidden = false; d.hidden = false; openDlg = d;
    var f = d.querySelector('input,button,a'); if (f) f.focus();
  }
  function dlgClose() {
    if (!openDlg) return;
    openDlg.hidden = true; $('[data-scrim]').hidden = true; openDlg = null;
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  function paywall(el) {
    var m = el.getAttribute('data-min') || el.closest('[data-min]').getAttribute('data-min');
    $$('[data-pw-plan]').forEach(function (s) { s.textContent = C.plans[m]; });
    var why = el.getAttribute('data-why') || (el.querySelector('b') || el).textContent.trim();
    $('[data-pw-why]').textContent = why.replace(/с тарифа.*$/, '').trim() || 'Эта функция';
    dlgOpen($('#paywall'));
  }

  var side = $('#side'), sideOpener = null;
  function closeSide() {
    if (!side.classList.contains('is-open')) return;
    side.classList.remove('is-open');
    $$('[data-burger]').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
    if (!openDlg) $('[data-scrim]').hidden = true;
  }

  var toastT;
  function toast(msg) {
    var t = $('[data-toast-el]'); t.textContent = '';
    clearTimeout(toastT);
    setTimeout(function () { t.textContent = msg; toastT = setTimeout(function () { t.textContent = ''; }, 2600); }, 60);
  }

  /* ── команды ── */
  var CMDS = [];
  function buildCmds() {
    Object.keys(C.views).forEach(function (v) { if (v !== 'monitor' && v !== 'incidents') CMDS.push({ g: 'Разделы', t: C.views[v], ic: 'chevron-right', run: function () { showView(v, '', true, true); } }); });
    Object.keys(C.products).forEach(function (p) { CMDS.push({ g: 'Разделы', t: C.products[p].t, ic: 'chevron-right', run: function () { showView('prod', p, true, true); } }); });
    C.mons.forEach(function (m) {
      CMDS.push({ g: 'Мониторы', t: m[0], s: m[1], ic: 'monitor-check', run: function () { showView('monitor', '', true, true); } });
    });
    [['Добавить монитор', 'plus', function () { showView('add', '', true, true); }],
     ['Открыть инцидент: API корзины', 'alert-triangle', function () { showView('incidents', '', true, true); }],
     ['Поставить old.romashka.ru на паузу', 'pause', function () { toast('Демо: old.romashka.ru на паузе'); }],
     ['Плановые работы для группы «Магазин»', 'calendar', function () { toast('Демо: плановые работы на 1 час, уведомления не придут'); }],
     ['Пригласить коллегу', 'user-plus', function () { showView('team', '', true, true); }],
     ['Отправить тестовое уведомление', 'send', function () { toast('Тестовое уведомление отправлено в Telegram'); }],
     ['Проверить сайт в Health Score', 'heart-pulse', function () { location.href = 'https://enterno.io/health'; }]
    ].forEach(function (a) { CMDS.push({ g: 'Действия', t: a[0], ic: a[1], run: a[2] }); });
  }
  var cmdIn = $('[data-cmdk-in]'), cmdL = $('#cmdk-l'), cmdSel = 0, cmdHits = [];
  function svg(n) { return '<svg class="ico" aria-hidden="true"><use href="#i-' + n + '"></use></svg>'; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function renderCmds() {
    var q = cmdIn.value.trim().toLowerCase();
    cmdHits = CMDS.filter(function (c) { return !q || (c.t + ' ' + (c.s || '')).toLowerCase().indexOf(q) >= 0; }).slice(0, q ? 12 : 10);
    if (!q) cmdHits = CMDS.filter(function (c) { return c.g !== 'Разделы'; }).concat(CMDS.filter(function (c) { return c.g === 'Разделы'; }).slice(0, 4));
    if (cmdSel >= cmdHits.length) cmdSel = 0;
    if (!cmdHits.length) { cmdL.innerHTML = '<li class="cmdk__e" role="presentation">Ничего не нашлось. Попробуйте адрес сайта или название раздела.</li>'; cmdIn.removeAttribute('aria-activedescendant'); return; }
    var html = '', g = '';
    cmdHits.forEach(function (c, i) {
      if (c.g !== g) { g = c.g; html += '<li class="cmdk__g" role="presentation">' + esc(g) + '</li>'; }
      html += '<li class="cmdk__o" role="option" id="co' + i + '" data-i="' + i + '" aria-selected="' + (i === cmdSel) + '">' + svg(c.ic) + '<span>' + esc(c.t) + '</span>' + (c.s ? '<small>' + esc(c.s) + '</small>' : '') + '</li>';
    });
    cmdL.innerHTML = html;
    cmdIn.setAttribute('aria-activedescendant', 'co' + cmdSel);
  }
  function cmdRun(i) { var c = cmdHits[i]; if (!c) return; dlgClose(); c.run(); }
  function cmdOpen() { cmdIn.value = ''; cmdSel = 0; renderCmds(); dlgOpen($('#cmdk')); cmdIn.focus(); }
  cmdIn.addEventListener('input', function () { cmdSel = 0; renderCmds(); });
  cmdIn.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); if (!cmdHits.length) return;
      cmdSel = (cmdSel + (e.key === 'ArrowDown' ? 1 : -1) + cmdHits.length) % cmdHits.length; renderCmds();
      var o = document.getElementById('co' + cmdSel); if (o) o.scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') { e.preventDefault(); cmdRun(cmdSel); }
  });
  cmdL.addEventListener('click', function (e) { var o = e.target.closest('[data-i]'); if (o) cmdRun(+o.getAttribute('data-i')); });

  /* ── клики ── */
  document.addEventListener('click', function (e) {
    var t = e.target;
    var lk = t.closest('[data-min].is-locked');
    if (lk && !t.closest('a[data-go]')) { e.preventDefault(); paywall(t.closest('[data-min]')); return; }
    var b;
    if ((b = t.closest('[data-acct]')) && b.tagName === 'BUTTON') { closePop(false); acct = b.getAttribute('data-acct'); applyAcct(); showView(view, prod, true); return; }
    if ((b = t.closest('.stw [data-view]'))) { closePop(false); showView(b.getAttribute('data-view'), '', true, false); return; }
    if ((b = t.closest('[data-go]'))) {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault(); closePop(false); closeSide(); dlgClose();
      showView(b.getAttribute('data-go'), b.getAttribute('data-p') || '', true, true); return;
    }
    if ((b = t.closest('[data-pop]'))) { togglePop(b); return; }
    if (openPop && !t.closest('.pop')) closePop(false);
    if ((b = t.closest('[data-cmdk]'))) { cmdOpen(); return; }
    if (t.closest('[data-burger]')) {
      var open = !side.classList.contains('is-open');
      side.classList.toggle('is-open', open); $('[data-scrim]').hidden = !open;
      $$('[data-burger]').forEach(function (x) { x.setAttribute('aria-expanded', String(open)); });
      if (open) { sideOpener = t.closest('[data-burger]'); var f = side.querySelector('a'); if (f) f.focus(); }
      return;
    }
    if (t.closest('[data-scrim]')) { dlgClose(); closeSide(); return; }
    if (t.closest('[data-close]')) { dlgClose(); return; }
    if ((b = t.closest('[data-toast]'))) { toast(b.getAttribute('data-toast')); return; }
    if ((b = t.closest('.mg__h, .nv__h'))) {
      var x = b.getAttribute('aria-expanded') === 'true';
      b.setAttribute('aria-expanded', String(!x)); document.getElementById(b.getAttribute('aria-controls')).hidden = x; return;
    }
    if ((b = t.closest('.seg button'))) { $$('button', b.parentNode).forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); }); return; }
    if ((b = t.closest('.tabs button'))) { $$('button', b.parentNode).forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); }); return; }
    if ((b = t.closest('.sw'))) { b.setAttribute('aria-checked', String(b.getAttribute('aria-checked') !== 'true')); return; }
    if (t.closest('[data-read]')) {
      $$('#pop-nt li.un').forEach(function (li) { li.classList.remove('un'); });
      $('[data-nt-n]').hidden = true; $('[data-pop="pop-nt"]').setAttribute('aria-label', 'Уведомления, новых нет'); return;
    }
  });
  document.addEventListener('change', function (e) {
    if (!e.target.matches('[data-sel]')) return;
    var v = $('.view[data-v="monitors"]'), n = $$('[data-sel]:checked', v).length;
    $('[data-bulk]').hidden = !n; $('[data-bulk-n]').textContent = n;
  });
  var flt = $('[data-filter]');
  if (flt) flt.addEventListener('input', function () {
    var q = flt.value.trim().toLowerCase();
    $$('.view[data-v="monitors"] .mr').forEach(function (r) { r.hidden = q && r.textContent.toLowerCase().indexOf(q) < 0; });
  });
  document.addEventListener('submit', function (e) {
    var f = e.target; e.preventDefault();
    if (f.matches('[data-demo-add]')) { showView('add', '', true, true); return; }
    if (f.matches('[data-demo-ask]')) { toast('Демо: ответ AI показан ниже как пример'); return; }
    if (f.matches('[data-demo-comment]')) { toast('Демо: комментарий добавлен в хронологию'); }
  });
  document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K' || e.key === 'л' || e.key === 'Л')) { e.preventDefault(); if (openDlg) dlgClose(); else cmdOpen(); return; }
    if (e.key === 'Escape') {
      if (openDlg) { dlgClose(); return; }
      if (openPop) { closePop(true); return; }
      if (side.classList.contains('is-open')) { closeSide(); (sideOpener || $('[data-burger]')).focus(); }
    }
    if (e.key === 'Tab' && !openDlg && side.classList.contains('is-open') && getComputedStyle(side).position === 'fixed') {
      var g = $$('a[href],button', side).filter(function (x) { return x.offsetParent !== null; });
      if (g.length && e.shiftKey && document.activeElement === g[0]) { e.preventDefault(); g[g.length - 1].focus(); }
      else if (g.length && !e.shiftKey && document.activeElement === g[g.length - 1]) { e.preventDefault(); g[0].focus(); }
    }
    if (e.key === 'Tab' && openDlg) {
      var f = $$('input,button,a[href]', openDlg).filter(function (x) { return x.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  window.addEventListener('popstate', readUrl);

  buildCmds();
  readUrl();
})();
