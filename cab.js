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
    $('[data-demo-acct]').value = acct;
    var un = $$('#pop-nt li.un').filter(function (li) { return !li.hidden; }).length, nb = $('[data-nt-n]');
    nb.textContent = un; nb.hidden = !un;
    $('[data-pop="pop-nt"]').setAttribute('aria-label', 'Уведомления, ' + (un ? un + ' новых' : 'новых нет'));
  }

  /* ── экраны ── */
  function showView(v, p, push, focus) {
    var own = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
    if (v === 'prod' && !own(C.products, p)) v = 'products';
    if (v !== 'prod' && !own(C.views, v)) v = 'overview';
    body.setAttribute('data-view', v);
    view = v; prod = v === 'prod' ? p : '';
    var pv = v === 'prod' && $('.view[data-v="prod"][data-p="' + p + '"]') ? p : ''; /* у продукта свой экран или общий первый вход */
    $$('.view').forEach(function (s) { s.hidden = s.getAttribute('data-v') !== v || (v === 'prod' && (s.getAttribute('data-p') || '') !== pv); });
    if (v === 'prod') {
      $$('[data-prod-i]').forEach(function (d) { d.hidden = d.getAttribute('data-prod-i') !== p; });
      var P = C.products[p];
      $('[data-prod-t]').textContent = P.t; $('[data-prod-d]').textContent = P.d;
      $('[data-prod-a]').href = P.u;
    }
    $$('.side a[data-go], .tabbar a[data-go]').forEach(function (a) {
      var on = a.getAttribute('data-go') === v && (v !== 'prod' || a.getAttribute('data-p') === p);
      if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    $('[data-demo-view]').value = v === 'prod' ? 'products' : v;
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
  /* куда вернуть фокус: если он внутри поповера или меню строки, которые сейчас закроются, — на их кнопку */
  function backTarget() {
    var a = document.activeElement;
    if (openPop && openPop.contains(a)) return $('[data-pop="' + openPop.id + '"]');
    if (menuBtn && menu.contains(a)) return menuBtn;
    return a;
  }
  function dlgOpen(d, from) {
    lastFocus = from || backTarget(); closePop(false); closeSide(); menuClose(false);
    $('[data-scrim]').hidden = false; d.hidden = false; openDlg = d;
    /* в окне подтверждения фокус на безопасном действии, чтобы Enter не удалил сразу */
    var f = (d.getAttribute('role') === 'alertdialog' && d.querySelector('[data-close]')) || d.querySelector('input,button,a'); if (f) f.focus();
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

  var toastT, toastI, toastMs = 0, undoFn = null, toastFrom = null, toastEl = $('[data-toast-el]');
  function toastHide() { toastEl.classList.remove('is-on'); $('[data-toast-t]').textContent = ''; $('[data-toast-undo]').hidden = true; undoFn = null; }
  function toastArm(ms) { clearTimeout(toastT); if (toastMs) toastT = setTimeout(toastHide, ms || toastMs); }
  function toast(msg, undo) {
    var tt = $('[data-toast-t]'), ub = $('[data-toast-undo]');
    tt.textContent = ''; clearTimeout(toastT); clearTimeout(toastI); undoFn = undo || null; if (undo) toastFrom = document.activeElement;
    toastI = setTimeout(function () {
      tt.textContent = msg; ub.hidden = !undo; toastEl.classList.add('is-on');
      toastMs = undo ? 6000 : 3000; toastArm();
    }, 60);
  }
  /* пока указатель или фокус на тосте, он не исчезает (WCAG 2.2.1) */
  toastEl.addEventListener('mouseenter', function () { clearTimeout(toastT); });
  toastEl.addEventListener('focusin', function () { clearTimeout(toastT); });
  toastEl.addEventListener('mouseleave', function () { if (!toastEl.contains(document.activeElement)) toastArm(3000); });
  toastEl.addEventListener('focusout', function (e) { if (!toastEl.contains(e.relatedTarget)) toastArm(3000); });
  /* на время загрузки кнопка остается в фокусе: aria-disabled вместо disabled */
  function busy(b, on) { b.classList.toggle('is-loading', on); if (on) { b.setAttribute('aria-busy', 'true'); b.setAttribute('aria-disabled', 'true'); } else { b.removeAttribute('aria-busy'); b.removeAttribute('aria-disabled'); } }
  function loadBtn(b, msg) { busy(b, true); setTimeout(function () { busy(b, false); toast(msg); }, 900); }

  /* ── подсказки: наведение, фокус, касание ── */
  var tipEl = $('[data-tip-el]'), tipFor = null, tipT;
  function tipShow(el) {
    var txt = el.getAttribute('data-tip'); if (!txt) return;
    tipFor = el; tipEl.textContent = txt; tipEl.classList.add('is-on'); el.classList.add('is-tip');
    if (el.getAttribute('aria-label') !== txt && el.tagName === 'BUTTON') el.setAttribute('aria-describedby', 'tip');
    var r = el.getBoundingClientRect(), w = tipEl.offsetWidth, h = tipEl.offsetHeight;
    var x = Math.min(Math.max(8, r.left + r.width / 2 - w / 2), innerWidth - w - 8), y = r.bottom + 8;
    if (y + h > innerHeight - 8) y = r.top - h - 8;
    tipEl.style.transform = 'translate(' + Math.round(x) + 'px,' + Math.round(y) + 'px)';
  }
  function tipHide() {
    clearTimeout(tipT); if (!tipFor) return;
    tipEl.classList.remove('is-on'); tipFor.classList.remove('is-tip'); tipFor.removeAttribute('aria-describedby'); tipFor = null;
  }
  document.addEventListener('mouseover', function (e) {
    var el = e.target.closest('[data-tip]'); if (el === tipFor) return;
    tipHide(); if (el) tipT = setTimeout(function () { tipShow(el); }, 350);
  });
  document.addEventListener('focusin', function (e) { var el = e.target.closest('[data-tip]'); tipHide(); if (el && el.matches(':focus-visible')) tipShow(el); });
  document.addEventListener('focusout', tipHide);
  window.addEventListener('scroll', tipHide, true);

  /* ── меню строки и подтверждение ── */
  var menu = $('#rowmenu'), menuBtn = null, cfFrom = null;
  function menuClose(back) { if (!menuBtn) return; menu.hidden = true; menuBtn.setAttribute('aria-expanded', 'false'); if (back) menuBtn.focus(); menuBtn = null; }
  function menuOpen(b) {
    menuClose(false); tipHide(); menuBtn = b; b.setAttribute('aria-expanded', 'true'); menu.hidden = false;
    var r = b.getBoundingClientRect(), h = menu.offsetHeight, y = r.bottom + 4;
    if (y + h > innerHeight - 8) y = r.top - h - 4;
    menu.style.left = Math.max(8, r.right - menu.offsetWidth) + 'px'; menu.style.top = y + 'px';
    menu.querySelector('button').focus();
  }
  menu.addEventListener('keydown', function (e) {
    var it = $$('button', menu), i = it.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); it[(i + (e.key === 'ArrowDown' ? 1 : -1) + it.length) % it.length].focus(); }
    if (e.key === 'Tab') menuClose(false);
  });

  /* ── советы ── */
  function hintsInit() { $$('[data-hint]').forEach(function (h) { try { if (localStorage.getItem('cab-hint-' + h.getAttribute('data-hint'))) h.hidden = true; } catch (x) { /* localStorage недоступен (приватный режим): совет просто покажется снова */ } }); }

  /* ── экран добавления: счетчик и проверка адреса ── */
  function pickCount() {
    var n = $$('[data-pick]:checked').length, f = n % 10 === 1 && n % 100 !== 11 ? 0 : (n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14) ? 1 : 2);
    $('[data-pick-n]').textContent = n + ' ' + ['проверка', 'проверки', 'проверок'][f]; $('[data-pick-n2]').textContent = n; $('[data-pick-n3]').textContent = n + ' ' + ['монитор', 'монитора', 'мониторов'][f];
    var c = $('[data-create]'); if (n) c.removeAttribute('aria-disabled'); else c.setAttribute('aria-disabled', 'true'); c.setAttribute('data-tip', n ? '' : 'Отметьте хотя бы одну проверку');
  }
  function urlCheck(inp) {
    var v = inp.value.trim(), m = '';
    if (!v) m = 'Введите адрес сайта, например shop-romashka.ru';
    else if (/\s/.test(v)) m = 'В адресе пробел. Пример: shop-romashka.ru';
    else if (!/\./.test(v.replace(/^https?:\/\//, ''))) m = 'Похоже, не хватает домена: добавьте .ru, .com или другой';
    var er = $('#add-url-e'); er.hidden = !m; er.querySelector('span').textContent = m;
    if (m) inp.setAttribute('aria-invalid', 'true'); else inp.removeAttribute('aria-invalid');
    return !m;
  }

  /* ── тур для нового аккаунта ── */
  var TOUR = [
    { h: 'Добро пожаловать в кабинет', p: 'За минуту покажем главное: где добавить сайт, как найти любой раздел и куда придет тревога. Тур можно пропустить и вернуться к нему из меню «Справка».' },
    { s: '#first-url', h: 'Начните с адреса сайта', p: 'Мы сами определим, что проверять: доступность, SSL, срок домена и DNS. Набор можно поправить перед созданием.' },
    { s: '.cmdk-t', h: 'Поиск и команды', p: 'Ctrl+K находит монитор, раздел или действие: поставить на паузу, пригласить коллегу, отправить тестовое уведомление.' },
    { s: '.side .nv', alt: '.tabbar', h: 'Разделы по задачам', p: 'Наблюдение, активы, данные и подключения. Платные разделы видны с замком: по клику — что дает тариф.' },
    { s: '[data-pop="pop-nt"]', h: 'Уведомления', p: 'Здесь события кабинета. Куда присылать тревоги — почта, Telegram, MAX — настраивается в разделе «Уведомления».' },
    { s: '[data-pop="pop-help"]', alt: '.me', h: 'Справка всегда рядом', p: 'Тур, справочный центр и поддержка: на компьютере под знаком «?», на телефоне в меню профиля. Значок «?» у терминов объясняет их по наведению или касанию.' }
  ];
  var tour = $('[data-tour]'), tHole = $('[data-tour-hole]'), tBk = $('[data-tour-bk]'), tI = 0, tourFrom = null;
  function vis(sel) { var el = sel && $(sel); if (!el) return null; var r = el.getBoundingClientRect(); return r.width && r.height && r.right > 0 && r.left < innerWidth && getComputedStyle(el).visibility !== 'hidden' ? el : null; }
  function tourStep(i, keep) {
    tI = i; var st = TOUR[i], el = vis(st.s) || vis(st.alt);
    $('[data-tour-s]').textContent = 'Шаг ' + (i + 1) + ' из ' + TOUR.length;
    $('[data-tour-h]').textContent = st.h; $('[data-tour-p]').textContent = st.p;
    $('[data-tour-d]').innerHTML = TOUR.map(function (_, j) { return '<i' + (j === i ? ' class="on"' : '') + '></i>'; }).join('');
    $('[data-tour-prev]').hidden = !i; $('[data-tour-next]').textContent = i === TOUR.length - 1 ? 'Готово' : (i ? 'Далее' : 'Начать тур');
    $('[data-tour-skip]').hidden = i === TOUR.length - 1;
    tour.classList.toggle('tour--c', !el); tBk.classList.toggle('is-c', !el); tHole.hidden = !el;
    tour.style.left = ''; tour.style.top = '';
    if (el) {
      el.scrollIntoView({ block: 'center', behavior: 'instant' });
      var r = el.getBoundingClientRect(), pad = 6;
      if (r.height > innerHeight * .7) r = { left: r.left, top: Math.max(r.top, 64), width: r.width, height: Math.min(r.height, innerHeight * .6), right: r.right, bottom: Math.min(r.bottom, innerHeight * .6 + 64) };
      tHole.style.left = r.left - pad + 'px'; tHole.style.top = r.top - pad + 'px'; tHole.style.width = r.width + pad * 2 + 'px'; tHole.style.height = r.height + pad * 2 + 'px';
      var w = tour.offsetWidth, h = tour.offsetHeight, x, y;
      if (r.right + 16 + w < innerWidth && r.height > 200) { x = r.right + 16; y = Math.min(r.top, innerHeight - h - 12); }
      else { x = Math.min(Math.max(12, r.left), innerWidth - w - 12); y = r.bottom + 16; if (y + h > innerHeight - 12) y = Math.max(12, r.top - h - 16); }
      tour.style.left = x + 'px'; tour.style.top = y + 'px';
    }
    if (!keep) tour.focus();
  }
  function tourStart() {
    tourFrom = backTarget(); closePop(false); closeSide(); menuClose(false); dlgClose();
    tour.hidden = false; tBk.hidden = false; tour.setAttribute('tabindex', '-1'); tourStep(0);
  }
  function tourEnd(done) {
    tour.hidden = true; tBk.hidden = true; tHole.hidden = true;
    try { localStorage.setItem('cab-tour', '1'); } catch (x) { /* localStorage недоступен: тур покажется при следующем входе */ }
    var f = done && vis('#first-url'); if (f) $('#first-url').focus(); else if (tourFrom && tourFrom.focus) tourFrom.focus();
  }
  tour.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { e.stopPropagation(); tourEnd(false); }
    else if (e.key === 'ArrowRight' && tI < TOUR.length - 1) tourStep(tI + 1);
    else if (e.key === 'ArrowLeft' && tI) tourStep(tI - 1);
    else if (e.key === 'Tab') {
      var f = $$('button', tour).filter(function (x) { return !x.hidden; });
      if (e.shiftKey && (document.activeElement === f[0] || document.activeElement === tour)) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  window.addEventListener('resize', function () { if (!tour.hidden) tourStep(tI, true); });

  /* ── команды ── */
  var CMDS = [];
  function buildCmds() {
    Object.keys(C.views).forEach(function (v) { if (['monitor', 'incidents', 'invite', 'cancel'].indexOf(v) < 0) CMDS.push({ g: 'Разделы', t: C.views[v], ic: 'chevron-right', run: function () { showView(v, '', true, true); } }); });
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
     ['Тур по кабинету', 'compass', function () { tourStart(); }],
     ['Горячие клавиши', 'keyboard', function () { dlgOpen($('#keys')); }],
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
    if (!tour.hidden) {
      if (t.closest('[data-tour-next]')) { if (tI < TOUR.length - 1) tourStep(tI + 1); else tourEnd(true); }
      else if (t.closest('[data-tour-prev]')) tourStep(tI - 1);
      else if (t.closest('[data-tour-skip]')) tourEnd(false);
      return;
    }
    if (menuBtn && !t.closest('#rowmenu') && !t.closest('[data-menu]')) menuClose(false);
    var tp = t.closest('.qi, .term'); if (tp) { if (tipFor === tp) tipHide(); else { tipHide(); tipShow(tp); } return; }
    if (t.closest('[data-tour-start]')) { tourStart(); return; }
    if (t.closest('[data-keys]')) { dlgOpen($('#keys')); return; }
    if (t.closest('[data-toast-undo]')) { var u = undoFn, back = toastFrom; $('[data-toast-el]').classList.remove('is-on'); undoFn = null; /* кнопка «Отменить» сейчас скроется: фокус туда, откуда пришли */ if (back && back.focus && document.contains(back)) back.focus(); if (u) u(); return; }
    if ((b = t.closest('[data-hint-x]'))) { var hh = b.closest('[data-hint]'); hh.hidden = true; try { localStorage.setItem('cab-hint-' + hh.getAttribute('data-hint'), '1'); } catch (x) { /* localStorage недоступен: совет скрыт до перезагрузки */ } return; }
    if ((b = t.closest('[data-menu]'))) { if (menuBtn === b) menuClose(false); else menuOpen(b); return; }
    if ((b = t.closest('[data-confirm]'))) {
      cfFrom = b.getAttribute('data-confirm');
      $('[data-cf-n]').textContent = cfFrom === 'bulk' ? 'выбранные мониторы (' + $('[data-bulk-n]').textContent + ')' : cfFrom === 'acct' ? 'аккаунт и все данные' : cfFrom === 'member' ? 'участника из команды' : (menuBtn ? 'монитор ' + menuBtn.getAttribute('data-menu') : 'монитор api.shop-romashka.ru');
      dlgOpen($('#confirm'), menuBtn || b); return;
    }
    if (t.closest('[data-cf-ok]')) { dlgClose(); toast('Демо: удалено. В продукте здесь будет удаление без отмены'); return; }
    if ((b = t.closest('[aria-disabled="true"]'))) { e.preventDefault(); return; }
    if ((b = t.closest('[data-load]'))) { if (menu.contains(b)) { menuClose(true); toast(b.getAttribute('data-load')); } else loadBtn(b, b.getAttribute('data-load')); return; }
    if ((b = t.closest('[data-undo]'))) { var lab = b.getAttribute('data-undo'); menuClose(menu.contains(b)); toast(lab, function () { toast('Пауза отменена, проверки идут'); }); return; }
    if ((b = t.closest('[data-create]'))) { var ui = $('[data-url]'); if (!urlCheck(ui)) { ui.focus(); return; } busy(b, true); setTimeout(function () { busy(b, false); pickCount(); if (!$$('[data-pick]:checked').length) return; toast('Создано мониторов: ' + $('[data-pick-n2]').textContent + '. Первые проверки через минуту'); showView('monitors', '', true, true); }, 900); return; }
    if (t.closest('[data-sel-all], [data-sel-none]')) { var on = !!t.closest('[data-sel-all]'); $$('.view[data-v="monitors"] .mr:not([hidden]) [data-sel]').forEach(function (c) { c.checked = on; }); selCount(); return; }
    var lk = t.closest('[data-min].is-locked');
    if (lk && !t.closest('a[data-go]')) { e.preventDefault(); paywall(t.closest('[data-min]')); return; }
    var b;
    if ((b = t.closest('[data-go]'))) {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault(); closePop(false); closeSide(); dlgClose();
      showView(b.getAttribute('data-go'), b.getAttribute('data-p') || '', true, true); return;
    }
    if ((b = t.closest('[data-tab]'))) { e.preventDefault(); var tb = document.getElementById(b.getAttribute('data-tab')); if (tb) tabSel(tb, true); return; }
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
    if ((b = t.closest('[data-st-filter] button, [data-mview] button'))) {
      $$('button', b.parentNode).forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      if (b.hasAttribute('data-m')) $('.view[data-v="monitors"] .mrs').classList.toggle('is-flat', b.getAttribute('data-m') === 'list'); else monFilter();
      return;
    }
    if ((b = t.closest('.seg button'))) { $$('button', b.parentNode).forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); }); return; }
    if ((b = t.closest('.tabs [role="tab"]'))) { tabSel(b, false); return; }
    if ((b = t.closest('.sw'))) { b.setAttribute('aria-checked', String(b.getAttribute('aria-checked') !== 'true')); return; }
    if (t.closest('[data-read]')) {
      $$('#pop-nt li.un').forEach(function (li) { li.classList.remove('un'); });
      $('[data-nt-n]').hidden = true; $('[data-pop="pop-nt"]').setAttribute('aria-label', 'Уведомления, новых нет'); return;
    }
  });
  /* вкладки с панелями: клик и стрелки, панель показывается по aria-controls */
  function tabSel(b, focus) {
    $$('[role="tab"]', b.parentNode).forEach(function (o) {
      var on = o === b; o.setAttribute('aria-selected', String(on)); o.tabIndex = on ? 0 : -1;
      var pnl = document.getElementById(o.getAttribute('aria-controls')); if (pnl) pnl.hidden = !on;
    });
    if (focus) b.focus();
  }
  document.addEventListener('keydown', function (e) {
    var b = e.target.closest && e.target.closest('.tabs [role="tab"]'); if (!b) return;
    var all = $$('[role="tab"]', b.parentNode), i = all.indexOf(b), j = -1;
    if (e.key === 'ArrowRight') j = (i + 1) % all.length; else if (e.key === 'ArrowLeft') j = (i - 1 + all.length) % all.length;
    else if (e.key === 'Home') j = 0; else if (e.key === 'End') j = all.length - 1;
    if (j >= 0) { e.preventDefault(); tabSel(all[j], true); }
  });
  function selCount() { var n = $$('.view[data-v="monitors"] [data-sel]:checked').length; $('[data-bulk]').hidden = !n; $('[data-bulk-n]').textContent = n; }
  var lastSel = null;
  document.addEventListener('click', function (e) {
    var c = e.target.closest('[data-sel]'); if (!c) return;
    var all = $$('.view[data-v="monitors"] .mr:not([hidden]) [data-sel]');
    if (e.shiftKey && lastSel && all.indexOf(lastSel) >= 0) { var a = all.indexOf(lastSel), z = all.indexOf(c); all.slice(Math.min(a, z), Math.max(a, z) + 1).forEach(function (x) { x.checked = c.checked; }); }
    lastSel = c;
  }, true);
  document.addEventListener('change', function (e) {
    var t = e.target;
    if (t.matches('[data-sel]')) selCount();
    if (t.matches('[data-pick]')) pickCount();
    if (t.matches('[data-demo-acct]') && Object.prototype.hasOwnProperty.call(C.states, t.value)) { closePop(false); acct = t.value; applyAcct(); showView(view, prod, true); if (acct === 'new') tourAuto(); }
    if (t.matches('[data-demo-view]')) { closePop(false); showView(t.value, '', true, false); }
  });
  /* ошибку адреса показываем после правки поля, а не при простом проходе Tab-ом */
  document.addEventListener('focusout', function (e) { if (e.target.matches('[data-url]') && e.target.hasAttribute('data-dirty')) urlCheck(e.target); });
  document.addEventListener('input', function (e) { if (!e.target.matches('[data-url]')) return; e.target.setAttribute('data-dirty', ''); if (e.target.getAttribute('aria-invalid')) urlCheck(e.target); });
  function tourAuto() { var seen; try { seen = localStorage.getItem('cab-tour'); } catch (x) { seen = '1'; /* localStorage недоступен: тур сам не запускается, он есть в «Справке» */ } if (!seen && view === 'overview') setTimeout(tourStart, 300); }
  var flt = $('[data-filter]');
  function monFilter() {
    var q = flt.value.trim().toLowerCase(), fb = $('[data-st-filter] [aria-pressed="true"]'), f = fb ? fb.getAttribute('data-f') : '';
    $$('.view[data-v="monitors"] .mr[data-st]').forEach(function (r) {
      r.hidden = !!(q && r.textContent.toLowerCase().indexOf(q) < 0) || !!(f && r.getAttribute('data-st') !== f);
      var c = r.querySelector('[data-sel]'); if (r.hidden && c) c.checked = false;
    });
    $$('.view[data-v="monitors"] .mg').forEach(function (g) { g.hidden = !$$('.mr[data-st]', g).some(function (r) { return !r.hidden; }); });
    selCount(); /* скрытые фильтром строки не остаются выбранными: массовое действие — только над видимыми */
  }
  if (flt) flt.addEventListener('input', monFilter);
  document.addEventListener('submit', function (e) {
    var f = e.target; e.preventDefault();
    if (f.matches('[data-demo-add]')) { showView('add', '', true, true); return; }
    if (f.matches('[data-demo-ask]')) { toast('Демо: ответ AI показан ниже как пример'); return; }
    if (f.matches('[data-demo-comment]')) { toast('Демо: комментарий добавлен в хронологию'); return; }
    if (f.matches('[data-demo-save]')) { var sb = f.querySelector('[type="submit"]'); if (sb) loadBtn(sb, f.getAttribute('data-demo-save') || 'Сохранено'); }
  });
  document.addEventListener('keydown', function (e) {
    if (!tour.hidden) return; /* во время тура работают только его клавиши */
    if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K' || e.key === 'л' || e.key === 'Л')) { e.preventDefault(); if (openDlg) dlgClose(); else cmdOpen(); return; }
    var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName);
    if (!typing && !openDlg && !e.ctrlKey && !e.metaKey && !e.altKey) {
      /* перед переходом по клавише закрываем меню строки, поповер и выезжающее меню, как при клике по ссылке */
      var layersOff = function () { menuClose(false); closePop(false); closeSide(); };
      if (e.key === '?') { e.preventDefault(); dlgOpen($('#keys')); return; }
      if (gKey && Date.now() - gKey < 1200) { var gv = { o: 'overview', m: 'monitors', i: 'incidents', 'щ': 'overview', 'ь': 'monitors', 'ш': 'incidents' }[e.key.toLowerCase()]; gKey = 0; if (gv) { layersOff(); showView(gv, '', true, true); return; } }
      if (e.key === 'g' || e.key === 'G' || e.key === 'п' || e.key === 'П') { gKey = Date.now(); return; }
      if (e.key === 'n' || e.key === 'N' || e.key === 'т' || e.key === 'Т') { layersOff(); showView('add', '', true, true); return; }
    }
    if (e.key === 'Escape') {
      tipHide();
      if (menuBtn) { menuClose(true); return; }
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
      var f = $$('input,button,a[href],select', openDlg).filter(function (x) { return x.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  var gKey = 0;
  window.addEventListener('popstate', readUrl);

  buildCmds();
  readUrl();
  hintsInit(); pickCount();
  if (acct === 'new') tourAuto();
})();
