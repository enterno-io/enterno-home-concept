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
  function fmt(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, document.documentElement.lang === 'en' ? ',' : ' '); }

  /* ── тариф ── */
  function price70(pr) { var n = parseInt(String(pr || '').replace(/\D/g, ''), 10); if (EN) return { 3: '$2.10', 9: '$7.58', 19: '$16.08', 49: '$41.58' }[n] || ''; return n ? fmt(Math.round(n * 0.7)) + ' \u20bd' : ''; }
  function applyAcct() {
    var s = C.states[acct];
    body.setAttribute('data-acct', acct);
    body.setAttribute('data-rank', s.rank);
    /* одна разбивка на весь кабинет, как в списке: 1 не отвечает, 1 на паузе, остальные работают (2 из них с предупреждением) */
    var down = s.mon ? 1 : 0, paused = s.mon ? 1 : 0;
    var vals = {
      plan: s.plan, mon: fmt(s.mon), monL: s.monL, monOf: fmt(s.mon) + ' из ' + fmt(s.monL), monUp: fmt(Math.max(0, s.mon - down - paused)), pages: fmt(Math.ceil(s.mon / 10)),
      intv: s.intv, hist: s.hist, ai: s.ai, aiL: fmt(s.aiL), w: s.w, wL: s.wL, dns: s.dns, team: s.team, teamL: s.teamL,
      api: fmt(s.api), wh: s.wh, inc: s.inc, price: PRICE[PLANKEY[acct]] || '', price70: price70(PRICE[PLANKEY[acct]]),
      asQ: s.asQ, bpQ: s.bpQ, a11yQ: s.a11yQ, acQ: s.acQ
    };
    $$('[data-k]').forEach(function (el) { var k = el.getAttribute('data-k'); if (k in vals) el.textContent = vals[k]; });
    $$('[data-k="inc"]').forEach(function (el) { el.hidden = !s.inc; });
    var sys = $('[data-sys]'); sys.hidden = !s.inc;
    $$('[data-meter]').forEach(function (m) {
      var k = m.getAttribute('data-meter'), u = m.getAttribute('data-used'), p = u !== null ? [+u, s[k]] : { mon: [s.mon, s.monL], ai: [s.ai, s.aiL], w: [s.w, s.wL] }[k], r = p[1] ? Math.min(1, p[0] / p[1]) : 0;
      m.firstElementChild.style.width = Math.max(r ? 3 : 0, Math.round(r * 100)) + '%';
      m.classList.toggle('is-hi', r >= 0.8 && r < 1); m.classList.toggle('is-full', r >= 1);
      m.setAttribute('role', 'img'); m.setAttribute('aria-label', 'Занято ' + Math.round(r * 100) + '%');
    });
    $$('[data-show]').forEach(function (el) { el.hidden = el.getAttribute('data-show').split(' ').indexOf(acct) < 0; });
    /* меньше 10 мониторов — лишние строки примера уходят, счетчики групп считаются по оставшимся; больше 10 — пейджер */
    var cut = s.mon && s.mon < 10 ? 10 - s.mon : 0;
    $$('.mr[data-trim]').forEach(function (r) { r.toggleAttribute('data-out', +r.getAttribute('data-trim') <= cut); });
    $$('.view[data-v="monitors"] .mg').forEach(function (g) {
      var c = $('[data-gc="up"]', g); if (c) c.textContent = $$('.mr[data-st]:not([data-out])', g).filter(function (r) { return /up|wr/.test(r.getAttribute('data-st')); }).length; c.textContent = c.textContent + ' ' + plural(+c.textContent, ['работает', 'работают', 'работают']);
    });
    $$('[data-mpager]').forEach(function (n) { n.hidden = s.mon <= 10; });
    if (window.cabMonFilter) window.cabMonFilter();
    /* смена аккаунта показывает строки команды заново: фильтр участников — снова «Все» */
    $$('[data-tm-f] button').forEach(function (b) { b.setAttribute('aria-pressed', String(!b.getAttribute('data-v'))); }); $$('[data-tm-none]').forEach(function (x) { x.hidden = true; });
    $$('[data-min]').forEach(function (el) { el.classList.toggle('is-locked', locked(el)); });
    $$('[data-min-svg]').forEach(function (g) { g.style.display = rank() < C.rank[g.getAttribute('data-min-svg')] ? 'none' : ''; });
    var pk = PLANKEY[acct];
    $$('[data-plan-col]').forEach(function (td) { td.classList.toggle('cur', td.getAttribute('data-plan-col') === pk); });
    $('[data-demo-acct]').value = acct; ddSync1($('[data-demo-acct]'));
    wgVoid();
    ntCount(); ibxFilter(); pushRender(); evAgg();
  }

  /* ── экраны ── */
  var tabQ = '';
  function showView(v, p, push, focus, tab) {
    tabQ = '';
    var own = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
    /* значения из адреса сверяются со списками до любого поиска по странице: «?p="]» не ломает запуск */
    if (v === 'prod' && !own(C.products, p)) v = 'products';
    if (v !== 'prod' && !own(C.views, v)) v = 'overview';
    if (v !== 'prod') p = '';
    var secs = $$('.view').filter(function (s) { return s.getAttribute('data-v') === v && (v !== 'prod' || s.getAttribute('data-p') === p); });
    var sec0 = secs[0], tl0 = sec0 && sec0.querySelector('.tabs');
    if (tl0) { /* вкладка из адреса или пункта меню; без нее — первая, как в адресе без &tab */
      var tabs0 = $$('[role="tab"]', tl0), tb0 = null;
      if (tab) tabs0.forEach(function (o) { if (o.id.split('-').pop() === tab) tb0 = o; });
      tabSel(tb0 || tabs0[0], false, true); if (tb0 && tb0 !== tabs0[0]) tabQ = tab;
    }
    body.setAttribute('data-view', v);
    view = v; prod = v === 'prod' ? p : '';
    var pv = sec0 && v === 'prod' ? p : ''; /* у продукта свой экран или общий первый вход */
    $$('.view').forEach(function (s) { s.hidden = s.getAttribute('data-v') !== v || (v === 'prod' && (s.getAttribute('data-p') || '') !== pv); });
    if (v === 'prod') {
      $$('[data-prod-i]').forEach(function (d) { d.hidden = d.getAttribute('data-prod-i') !== p; });
      var P = C.products[p];
      $('[data-prod-t]').textContent = P.t; $('[data-prod-d]').textContent = P.d;
      $('[data-prod-a]').href = P.u;
    }
    if (v === 'cancel') cxGo('1', false);
    navCur(); if (v === 'overview') wgPack();
    var dv = $('[data-demo-view]'); if (v === 'prod') { dv.querySelector('option[value="prod"]').textContent = 'Продукт: ' + C.products[p].t; dv.value = 'prod'; } else dv.value = v; ddSync1(dv);
    title0 = (v === 'prod' ? C.products[p].t : (C.views[v] || 'Кабинет')) + ' · Кабинет enterno.io — концепт'; titleSet();
    var q = '?acct=' + acct + '&view=' + v + (prod ? '&p=' + prod : '') + (tabQ ? '&tab=' + tabQ : '');
    if (push !== false) history[push === 'replace' ? 'replaceState' : 'pushState'](null, '', q);
    else if (/[?&]view=/.test(location.search) && location.search !== q) history.replaceState(null, '', q); /* битые view, p или tab из адреса не остаются в строке браузера */
    if (focus) {
      var h = $$('.view[data-v="' + v + '"] h1').filter(function (x) { return !x.closest('[hidden]'); })[0];
      if (h) h.focus(); window.scrollTo(0, 0);
      if (tabQ && sec0) { var ts = sec0.querySelector('.tabs [role="tab"][aria-selected="true"]'); if (ts) { ts.focus(); ts.scrollIntoView({ block: 'center' }); } }
    }
  }

  function readUrl() {
    var q = new URLSearchParams(location.search);
    var a = q.get('acct'); if (a && Object.prototype.hasOwnProperty.call(C.states, a)) acct = a;
    applyAcct();
    showView(q.get('view') || 'overview', q.get('p') || '', false, false, q.get('tab') || '');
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
    var f = (d.getAttribute('role') === 'alertdialog' && d.querySelector('[data-close]')) || (d.classList.contains('sheet') && d.querySelector('.sheet__b input:not([type=radio]):not([type=checkbox]), .sheet__b textarea, .sheet__b select')) || d.querySelector('input,button,a'); if (f) f.focus();
  }
  function dlgClose(force) {
    if (!openDlg) return;
    /* в форме добавления есть введенные данные: сначала спросить, закрывать ли без сохранения */
    if (force !== true && openDlg.classList.contains('sheet')) {
      var lv = $('[data-sheet-leave]', openDlg);
      if ($('[type="submit"][aria-busy]', openDlg)) return; /* идет сохранение: закрыть можно после ответа */
      /* вопрос уже показан: Esc, подложка и Ctrl+K отменяют сам вопрос, данные отбрасывает только кнопка «Закрыть» */
      if (!lv.hidden) { sheetStay(lv); return; }
      if (sheetVals($('form', openDlg)) !== sheetSnap) { leaveShow(lv); return; }
    }
    openDlg.hidden = true; $('[data-scrim]').hidden = true; openDlg = null;
    if (lastFocus && lastFocus.focus && document.contains(lastFocus)) lastFocus.focus();
    else { var fb = $('.wgs.is-edit') && $('.wgbar [data-wg-gal]'); (fb || $('.view:not([hidden]) h1') || document.body).focus(); } /* кнопка, открывшая окно, пересоздана (ячейка «Добавить сюда») */
    if (tmPend) { var pr = tmPend; tmPend = null; setTimeout(function () { if (document.contains(pr)) tmLeave(pr); }, 0); } /* окно открыли из строки команды */
  }
  var tmPend = null;
  function paywall(el) {
    var m = el.getAttribute('data-min') || el.closest('[data-min]').getAttribute('data-min');
    $$('[data-pw-plan]').forEach(function (s) { s.textContent = C.plans[m]; });
    var why = el.getAttribute('data-why') || (el.querySelector('b') || el).textContent.trim();
    $('[data-pw-why]').textContent = why.replace(/с тарифа.*$/, '').trim() || 'Эта функция';
    dlgOpen($('#paywall'));
  }

  /* ── формы добавления в выдвижной панели: открыть, проверить, сохранить, показать результат ── */
  var sheetFrom = null, sheetSnap = '';
  function sheetVals(f) { return $$('input,select,textarea', f).map(function (x) { return /^(checkbox|radio)$/.test(x.type) ? (x.checked ? '1' : '0') : x.value; }).join('\u0001'); }
  function sheetWhen(f) {
    $$('[data-when]', f).forEach(function (w) {
      var p = w.getAttribute('data-when').split('='), c = f.querySelector('input[name="' + p[0] + '"]:checked');
      w.hidden = !(c && c.value === p.slice(1).join('='));
      if (w.hidden) sheetErr(w, '');
    });
  }
  function sheetOpen(id, from) {
    var d = document.getElementById('sh-' + id); if (!d) return;
    var f = $('form', d); f.reset(); sheetPreset(f, from); $$('textarea', f).forEach(function (t) { t.style.height = ''; }); $$('[data-f]', f).forEach(function (w) { sheetErr(w, ''); }); sheetWhen(f);
    leaveHide($('[data-sheet-leave]', d)); sheetSum(f); ddSync(f); pickInit(f); $$('fieldset', f).forEach(pickSync); $('.sheet__b', d).scrollTop = 0;
    sheetFrom = from; sheetSnap = sheetVals(f);
    dlgOpen(d, from);
  }
  function sheetPreset(f, from) {
    var p = from && from.getAttribute && from.getAttribute('data-sheet-set'); if (!p) return;
    p.split(';').forEach(function (kv) {
      var i = kv.indexOf('='); if (i < 1) return;
      var n = kv.slice(0, i), v = kv.slice(i + 1), vs = v.split('|');
      $$('[name="' + n + '"]', f).forEach(function (x) { if (x.type === 'radio') x.checked = x.value === v; else if (x.type === 'checkbox') x.checked = vs.indexOf(x.value) >= 0; else x.value = v; });
    });
  }
  /* окно вопроса: форма под ним приглушена и выключена (inert), фокус на «Остаться» */
  function leaveShow(lv) {
    var f = lv.closest('form'); $$('.sheet__h,.sheet__b,.sheet__ft', f).forEach(function (x) { x.inert = true; });
    lv.hidden = false; $('[data-sheet-stay]', lv).focus();
  }
  function leaveHide(lv) { lv.hidden = true; $$('.sheet__h,.sheet__b,.sheet__ft', lv.closest('form')).forEach(function (x) { x.inert = false; }); }
  /* итог неудачной отправки над полями: сколько исправить */
  function sheetSum(f, n) {
    var b = $('[data-sheet-sum]', f); if (!b) return;
    if (!n) { b.hidden = true; return; }
    $('span', b).textContent = 'Исправьте ' + n + ' ' + plural(n, ['поле', 'поля', 'полей']) + ', ' + (n === 1 ? 'оно отмечено' : 'они отмечены') + ' красным.'; b.hidden = false;
  }
  var EN = document.documentElement.lang === 'en';
  function plural(n, a) { if (EN) return a[n === 1 ? 0 : 2]; var m = n % 10, h = n % 100; return a[m === 1 && h !== 11 ? 0 : (m >= 2 && m <= 4 && (h < 12 || h > 14) ? 1 : 2)]; }
  /* дата дд.мм.гггг -> Date или null (31.02 и подобное — null) */
  function dmy(v) { var d = /^(\d{2})\.(\d{2})\.(\d{4})$/.exec(v || ''); if (!d) return null; var t = new Date(+d[3], d[2] - 1, +d[1]); return t.getDate() === +d[1] && t.getMonth() === d[2] - 1 ? t : null; }
  function lines(v) { return v.split('\n').map(function (x) { return x.trim(); }).filter(Boolean); }
  /* текст ошибки для поля или '': проверка формата (без контрольной суммы ИНН); сообщение говорит, как исправить */
  function fldMsg(w) {
    var ctl = $('input:not([type=radio]):not([type=checkbox]),select,textarea', w), src = ctl || w;
    var req = src.hasAttribute('data-req'), rule = src.getAttribute('data-rule') || '', need = src.getAttribute('data-need');
    if (!ctl) return req && !$$('input:checked', w).length ? (need || 'Выберите хотя бы один вариант') : '';
    var v = ctl.value.trim(), kind = ctl.getAttribute('data-kind'), m, n;
    if (!v) return req ? (need || (kind === 'url' ? 'Введите адрес, например shop-romashka.ru' : kind === 'path' ? 'Введите адрес страницы, например /catalog' : kind === 'email' ? 'Введите почту' : 'Заполните поле')) : '';
    if (kind === 'url') {
      if (/\s/.test(v)) return 'В адресе пробел. Пример: shop-romashka.ru';
      if (rule === 'https' && !/^https:\/\//i.test(v)) return 'Адрес вебхука начинается с https://';
      if (!/\./.test(v.replace(/^https?:\/\//i, '').split('/')[0])) return 'Похоже, не хватает домена: добавьте .ru, .com или другой';
    }
    if (kind === 'path' && (/\s/.test(v) || !(v.charAt(0) === '/' || /\./.test(v.replace(/^https?:\/\//i, '').split('/')[0])))) return 'Начните с косой черты, например /catalog, или вставьте полный адрес';
    if (kind === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) return 'Похоже, в почте опечатка. Пример: name@company.ru';
    if (rule === 'cron') { var p = v.split(/\s+/); if (p.length !== 5 || !p.every(function (x) { return /^[\d*\/,-]+$/.test(x); })) return 'Нужно 5 полей через пробел: минута, час, день, месяц, день недели. Пример: 0 3 * * *'; }
    if (rule === 'kv') { var bad = lines(ctl.value).findIndex(function (x) { return !/^[A-Za-z_][A-Za-z0-9_]*=/.test(x); }); if (bad >= 0) return 'Строка ' + (bad + 1) + ': нужно ИМЯ=значение, имя латиницей без пробелов'; }
    if ((m = /^lines:(\d+)-(\d+)$/.exec(rule))) {
      n = lines(ctl.value).length;
      if (n < +m[1]) return 'Нужно минимум ' + m[1] + ', сейчас ' + n + '. Добавьте еще ' + (m[1] - n);
      if (n > +m[2]) return 'Не больше ' + m[2] + ', сейчас ' + n + '. Уберите лишние ' + (n - m[2]);
    }
    if (rule === 'tagname') {
      if (/,/.test(v)) return 'Без запятых: запятая разделяет теги у монитора';
      if (v.length > 24) return 'Не длиннее 24 символов, сейчас ' + v.length;
      if ($$('[data-tag-filter] option').some(function (o) { return o.value && o.textContent.trim().toLowerCase() === v.toLowerCase(); })) return 'Тег «' + v + '» уже есть: поставьте его через «Назначить тег» или назовите новый иначе';
    }
    if ((rule === 'inn' || rule === 'kpp') && /\D/.test(v)) return 'Только цифры, без пробелов и букв';
    if (rule === 'inn' && !/^\d{10}(\d{2})?$/.test(v)) return 'ИНН — 10 цифр у организации или 12 у ИП, сейчас ' + v.replace(/\D/g, '').length + ' ' + plural(v.replace(/\D/g, '').length, ['цифра', 'цифры', 'цифр']);
    if (rule === 'kpp' && !/^\d{9}$/.test(v)) return 'КПП — 9 цифр';
    if ((m = /^digits:(\d+)(?:-(\d+))?$/.exec(rule))) { var re = new RegExp('^\\d{' + m[1] + (m[2] ? ',' + m[2] : '') + '}$'); if (!re.test(v)) return m[2] ? 'Только цифры, без пробелов' : 'Код — ' + m[1] + ' цифр из сообщения бота'; }
    if ((m = /^len:(\d+)$/.exec(rule)) && v.length !== +m[1]) return 'Ключ — ровно ' + m[1] + ' символа, сейчас ' + v.length;
    if (rule.indexOf('date') === 0 && !dmy(v)) return 'Дата в виде дд.мм.гггг, например 28.12.2026';
    /* «по» не раньше «с»; сравниваем только с верной датой «с» */
    if ((m = /^date-after:(\w+)$/.exec(rule))) {
      var fw = w.closest('form') && w.closest('form').querySelector('[data-f="' + m[1] + '"]'), da = fw && !fldMsg(fw) ? dmy($('input', fw).value.trim()) : null, db = dmy(v);
      if (da && db && db < da) return 'Дата окончания раньше начала: проверьте «С» и «По»';
    }
    /* время конца позже начала (значения ЧЧ:ММ сравниваются как строки) */
    if ((m = /^after:(\w+)$/.exec(rule))) {
      var tw = w.closest('form') && w.closest('form').querySelector('[data-f="' + m[1] + '"] select');
      if (tw && v <= tw.value) return (src.getAttribute('data-msg') || 'Выберите время позже начала');
    }
    /* значение не совпадает с человеком из другого поля: в смене «… — Имя», у отпускника «Имя (вы)» */
    if ((m = /^other:(\w+)$/.exec(rule))) {
      var sf = w.closest('form') && w.closest('form').querySelector('[data-f="' + m[1] + '"] select');
      if (sf && sf.value.split('— ').pop().replace(/ \(вы\)$/, '') === v) return (src.getAttribute('data-msg') || '{v} уже выбран: выберите другого').replace('{v}', v);
    }
    if (rule === 'tel' && !/^\d{10,11}$/.test(v.replace(/\D/g, ''))) return 'Нужно 10–11 цифр, например +7 900 000-00-00';
    if (rule === 'slug' && !/^[a-z0-9]([a-z0-9-]*[a-z0-9])?$/.test(v)) return 'Только строчные латинские буквы, цифры и дефис, например romashka-api';
    return '';
  }
  function sheetErr(w, msg) {
    var er = $('.fld__e span', w), ctl = $('input:not([type=radio]):not([type=checkbox]),select,textarea', w);
    if (er) er.textContent = msg; w.classList.toggle('is-err', !!msg);
    if (ctl) { if (msg) ctl.setAttribute('aria-invalid', 'true'); else ctl.removeAttribute('aria-invalid'); }
  }
  function sheetData(f) {
    var o = {};
    $$('[data-f]', f).forEach(function (w) {
      if (w.hidden) return;
      var k = w.getAttribute('data-f'), set = $$('input[type=checkbox]:not([data-all]),input[type=radio]', w), ctl = $('input:not([type=radio]):not([type=checkbox]),select,textarea', w);
      o[k] = ctl ? ctl.value.trim() : set.filter(function (x) { return x.checked; }).map(function (x) { return x.value; });
      if (w.querySelector('input[type=radio]')) o[k] = o[k][0] || '';
    });
    return o;
  }
  var TR = {
    keys: function (v) { return lines(v).map(function (x) { return x.split('=')[0]; }).join(', '); },
    lines: function (v) { return String(lines(v).length); },
    count: function (v) { return String(v.length); },
    and: function (v) { return v.join(' и '); },
    perh: function (v) { return v ? v + ' в час' : ''; },
    tagc: function (v) { return { 'Красный': 'dn', 'Желтый': 'wr', 'Зеленый': 'up', 'Фиолетовый': 'ac' }[v] || 'pr'; },
    pill: function (v, html) { return html ? '<span class="pill' + ({ 'Высокая': ' pill--dn', 'Средняя': ' pill--wr' }[v] || '') + '">' + esc(v) + '</span>' : v; }
  };
  /* {поле}, {поле:преобразование}, {a|b|=текст}: первое непустое; в разметку значения попадают экранированными */
  function fill(t, o, html) {
    return t.replace(/\{([^{}]+)\}/g, function (_, ex) {
      var parts = ex.split('|');
      for (var i = 0; i < parts.length; i++) {
        var p = parts[i];
        if (p.charAt(0) === '=') return html ? esc(p.slice(1)) : p.slice(1);
        var kt = p.split(':'), v = o[kt[0]];
        if (v === undefined) continue;
        var r = kt[1] && TR[kt[1]] ? TR[kt[1]](v, html) : (Array.isArray(v) ? v.join(', ') : v);
        if (r) return html && kt[1] !== 'pill' ? esc(r) : r;
      }
      return '';
    });
  }
  /* новая запись появляется первой строкой в таблице раздела, из которого открыли форму, и подсвечивается */
  function sheetRow(from, title, html) {
    var v = from.closest('.view'); if (!v) return null;
    var c = $$('.card', v).filter(function (x) { var h = $('.card__h h2', x); return h && h.textContent.trim() === title && x.offsetParent; })[0];
    var tb = c && $('tbody', c); if (!tb) return null;
    var tmp = document.createElement('tbody'); tmp.innerHTML = html; var tr = tmp.firstElementChild; if (!tr) return null;
    tr.classList.add('is-new'); tb.insertBefore(tr, tb.firstChild);
    setTimeout(function () { tr.classList.remove('is-new'); }, 5200);
    return tr;
  }
  /* сохранили из пустого состояния: на месте приглашения — что создано и что будет дальше */
  function sheetDone(em, msg, id) {
    em.classList.add('empty--done');
    em.innerHTML = '<h2><span class="up-t">' + svg('circle-check') + '</span> ' + esc(msg) + '</h2><p>Данные появятся здесь после первой проверки, обычно в течение минуты.</p><button type="button" class="btn btn--sec btn--sm" data-sheet="' + esc(id) + '">' + svg('plus') + 'Добавить еще</button>';
    return $('button', em);
  }
  /* канал уведомлений: вместо «Подключить» — «Подключен» и кнопка теста */
  function sheetMark(from, name) {
    var w = from.closest('.unlock-only') || from, s = document.createElement('span'), b = document.createElement('button');
    s.className = 'ch__ok'; s.innerHTML = '<span class="pill pill--up">Подключен</span>';
    b.type = 'button'; b.className = 'btn btn--sec btn--sm'; b.textContent = 'Тест'; b.setAttribute('data-load', name === 'Вебхуки' ? 'Тестовое событие отправлено на вебхук' : 'Тестовое уведомление отправлено в ' + name);
    s.appendChild(b); w.replaceWith(s);
    var li = s.closest('li'), d = li && $('.ch__t > span', li); if (d) d.textContent = 'Подключен только что';
    return b;
  }
  function sheetSubmit(f) {
    var bad = null;
    $$('[data-f]', f).forEach(function (w) { if (w.hidden) return; var m = fldMsg(w); sheetErr(w, m); if (m && !bad) bad = w; });
    sheetSum(f, $$('.fld.is-err', f).length);
    if (bad) { var c = $('input:not([type=radio]):not([type=checkbox]),select,textarea', bad) || $('input', bad); c.focus(); bad.scrollIntoView({ block: 'nearest' }); return; }
    var sb = $('[type="submit"]', f); if (sb.getAttribute('aria-busy')) return;
    busy(sb, true);
    var o = sheetData(f), from = sheetFrom, dlg = openDlg;
    setTimeout(function () {
      busy(sb, false);
      if (openDlg !== dlg) return;
      var into = f.getAttribute('data-into'), tpl = f.parentNode.querySelector('template[data-row]'), mk = f.getAttribute('data-mark'), row = null, next = null;
      if (into && tpl && from) row = sheetRow(from, into, fill(tpl.innerHTML, o, true));
      if (mk && from) next = sheetMark(from, mk);
      /* строки некуда вставить, а раздел пуст: показать итог вместо пустого блока, с какой бы кнопки ни открыли форму */
      var vw = from && from.closest('.view'), em = !row && !mk && from && (from.closest('.empty') || (vw && $$('.empty:not(.empty--done)', vw).filter(function (x) { return x.offsetParent; })[0]));
      if (em) next = sheetDone(em, fill(f.getAttribute('data-ok'), o, false), f.closest('.sheet').id.slice(3));
      dlgClose(true);
      if (next) next.focus();
      if (row) row.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      toast(fill(f.getAttribute('data-ok'), o, false));
      tagAfter(f.closest('.sheet').id, o);
    }, 900);
  }
  function sheetStay(lv) { leaveHide(lv); var f0 = $('.sheet__b input:not([type=radio]):not([type=checkbox]), .sheet__b textarea, .sheet__b select', openDlg); if (f0) f0.focus(); }
  function sheetClick(t) {
    var lv;
    if (t.closest('[data-sheet-stay]')) { sheetStay(t.closest('[data-sheet-leave]')); return true; }
    if (t.closest('[data-sheet-drop]')) { dlgClose(true); return true; }
    return false;
  }
  function sheetRecheck(f) { var b = $('[data-sheet-sum]', f); if (b && !b.hidden) sheetSum(f, $$('.fld.is-err', f).length); }
  /* поле изменилось: перепроверить его (если было с ошибкой) и поля, чье правило ссылается на него (ошибка «по раньше с» снимается правкой «с») */
  function sheetLive(w) {
    var f = w.closest('form'), k = w.getAttribute('data-f');
    if (w.classList.contains('is-err')) sheetErr(w, fldMsg(w));
    $$('[data-rule$=":' + k + '"]', f).forEach(function (c) { var d = c.closest('[data-f]'); if (d && d.classList.contains('is-err')) sheetErr(d, fldMsg(d)); });
    sheetRecheck(f);
  }
  document.addEventListener('change', function (e) { var f = e.target.closest('[data-sheet-form]'); if (!f) return; if (e.target.type === 'radio') sheetWhen(f); var w = e.target.closest('[data-f]'); if (w) sheetLive(w); else sheetRecheck(f); });
  document.addEventListener('input', function (e) { var w = e.target.closest('[data-sheet-form] [data-f]'); if (w) sheetLive(w); });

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
  function tipAuto(t) {
    var b = t.closest && t.closest('button[aria-label]:not([data-tip]), a[aria-label]:not([data-tip])');
    if (b && !b.textContent.trim() && !b.closest('.cmdk')) b.setAttribute('data-tip', b.getAttribute('aria-label'));
  }
  document.addEventListener('mouseover', function (e) {
    tipAuto(e.target);
    var el = e.target.closest('[data-tip]'); if (el === tipFor) return;
    tipHide(); if (el) tipT = setTimeout(function () { tipShow(el); }, 350);
  });
  document.addEventListener('focusin', function (e) { tipAuto(e.target); var el = e.target.closest('[data-tip]'); tipHide(); if (el && el.matches(':focus-visible')) tipShow(el); });
  document.addEventListener('focusout', tipHide);
  window.addEventListener('scroll', tipHide, true);

  /* ── меню строки и подтверждение ── */
  var menu = $('#rowmenu'), menuBtn = null, cfFrom = null;
  /* окно подтверждения одно на все действия: заголовок, текст, кнопку и итог берем из варианта [data-cf-v] (тексты в разметке, cab_build.py CONFIRMS) */
  var cfDef = null, cfDo = null;
  function cfApply(key, from) {
    var dl = $('#confirm'), h = $('#cf-h', dl), p = $('#cf-p', dl), ok = $('[data-cf-ok]', dl), v = $('[data-cf-v="' + key + '"]', dl);
    if (!cfDef) cfDef = { h: h.innerHTML, p: p.textContent, ok: ok.innerHTML, cls: ok.className };
    cfDo = null;
    if (!v) { h.innerHTML = cfDef.h; p.textContent = cfDef.p; ok.innerHTML = cfDef.ok; ok.className = cfDef.cls; return; }
    var row = from.closest('tr, li, .card'), rb = row && $('b', row);
    var n = from.getAttribute('data-cf-name') || (menuBtn ? menuBtn.getAttribute('data-menu') : '') || (rb ? rb.textContent.trim() : '') || (($('h1', from.closest('.view') || document) || {}).textContent || '').trim();
    function tx(k) { var x = $('[data-' + k + ']', v); return x ? x.textContent.split('{n}').join(n) : ''; }
    h.textContent = tx('h'); p.textContent = tx('p');
    ok.innerHTML = $('[data-i]', v).innerHTML + esc(tx('b'));
    ok.className = 'btn ' + (v.hasAttribute('data-cf-safe') ? 'btn--primary' : 'btn--danger');
    cfDo = { done: tx('d'), undo: tx('u'), row: v.hasAttribute('data-cf-hide') ? from.closest('tr') : null, show: v.getAttribute('data-cf-show') };
  }
  function cfDone() {
    var c = cfDo, sh = c.show && document.getElementById(c.show); cfDo = null;
    if (c.row) c.row.hidden = true;
    if (sh) sh.hidden = false;
    toast(c.done, c.undo ? function () { if (c.row) c.row.hidden = false; if (sh) sh.hidden = true; toast(c.undo); } : null);
  }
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
    tourFrom = backTarget(); closePop(false); closeSide(); menuClose(false); dlgClose(); if (openDlg) return;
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
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function svg(n) { return '<svg class="ico" aria-hidden="true"><use href="#i-' + n + '"></use></svg>'; }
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

  /* ── меню разделов: отметка текущего, поиск, свернутые группы ── */
  function navCur() {
    var links = $$('.side a[data-go], .tabbar a[data-go]');
    var tabOn = function (a) { var o = a.getAttribute('data-open'); var tb = o && document.getElementById(o); return !!(tb && tb.getAttribute('aria-selected') === 'true'); };
    var match = function (a) { return a.getAttribute('data-go') === view && (view !== 'prod' || a.getAttribute('data-p') === prod); };
    var withTab = links.filter(function (a) { return match(a) && a.hasAttribute('data-open') && tabOn(a); });
    links.forEach(function (a) {
      var on = match(a) && (a.hasAttribute('data-open') ? tabOn(a) : !withTab.some(function (w) { return w.closest('.side, .tabbar') === a.closest('.side, .tabbar'); }));
      if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
      if (on) { var ul = a.closest('.nv__g ul'); if (ul && ul.hidden && !nvQ()) { ul.hidden = false; var h = ul.parentNode.querySelector('.nv__h'); if (h) h.setAttribute('aria-expanded', 'true'); } }
    });
    evSeenCur();
  }
  var nvIn = $('[data-nav-q]');
  function nvQ() { return nvIn ? nvIn.value.trim().toLowerCase().replace(/ё/g, 'е') : ''; }
  function nvSave() { var st = {}; $$('.nv__g').forEach(function (g) { st[g.getAttribute('data-nv-g')] = g.querySelector('.nv__h').getAttribute('aria-expanded') === 'true'; }); try { localStorage.setItem('cab-nv', JSON.stringify(st)); } catch (x) { /* localStorage недоступен: группы вернутся к виду по умолчанию */ } }
  function nvRestore() {
    var st = null; try { st = JSON.parse(localStorage.getItem('cab-nv') || 'null'); } catch (x) { st = null; }
    $$('.nv__g').forEach(function (g) {
      var h = g.querySelector('.nv__h'), k = g.getAttribute('data-nv-g'), on = st && typeof st === 'object' && typeof st[k] === 'boolean' ? st[k] : h.getAttribute('data-nv-def') === 'true'; /* чужое или битое значение — вид по умолчанию */
      h.setAttribute('aria-expanded', String(on)); g.querySelector('ul').hidden = !on; g.hidden = false;
    });
  }
  function nvFilter() {
    var q = nvQ(), hits = 0;
    $$('.side .nv li').forEach(function (li) { var ok = !q || li.textContent.toLowerCase().replace(/ё/g, 'е').indexOf(q) >= 0; li.hidden = !ok; li.classList.toggle('is-hit', !!q && ok); if (ok && li.closest('.nv__g')) hits++; });
    if (!q) { nvRestore(); $$('.side .nv > ul > li').forEach(function (li) { li.hidden = false; }); }
    else $$('.nv__g').forEach(function (g) { var any = $$('li', g).some(function (li) { return !li.hidden; }); g.hidden = !any; g.querySelector('ul').hidden = false; g.querySelector('.nv__h').setAttribute('aria-expanded', 'true'); });
    var e = $('[data-nav-e]'); if (e) e.hidden = !q || hits > 0 || $$('.side .nv > ul > li').some(function (li) { return !li.hidden; });
    var ft = $('.side .nv__ft'); if (ft) ft.hidden = !!q;
  }
  function nvInit() {
    nvRestore();
    if (!nvIn) return;
    nvIn.addEventListener('input', nvFilter);
    nvIn.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nvIn.value) { e.stopPropagation(); nvIn.value = ''; nvFilter(); }
      if (e.key === 'Enter') { var a = $$('.side .nv li:not([hidden]) a').filter(function (x) { return x.offsetParent !== null; })[0]; if (a) { e.preventDefault(); a.click(); } }
      if (e.key === 'ArrowDown') { var f = $$('.side .nv li:not([hidden]) a').filter(function (x) { return x.offsetParent !== null; })[0]; if (f) { e.preventDefault(); f.focus(); } }
    });
  }

  /* ── обзор из виджетов: порядок, ширина, шаблоны, галерея, настройки; хранится в localStorage ── */
  var wgBox = $('[data-wgs]'), wgOrder0 = wgBox ? $$('.wg', wgBox).map(function (w) { return w.getAttribute('data-wg'); }) : [];
  var wgalQ0 = '', SZ = ['', 'треть строки', 'две трети', 'вся строка'], wgLive = null, dragW = null, galAfter = null, wgCfg = {};
  function wgT(w) { return w.getAttribute('aria-label'); }
  function wgSay(msg) { var gl = wgal && !wgal.hidden && $('[data-wgal-live]'); if (gl) { gl.textContent = ''; setTimeout(function () { gl.textContent = msg; }, 30); return; } if (wgLive) { wgLive.textContent = ''; setTimeout(function () { wgLive.textContent = msg; }, 30); } }
  function wgState() { return $$('.wg', wgBox).map(function (w) { return [w.getAttribute('data-wg'), w.hidden ? 0 : 1, +w.getAttribute('data-size')]; }); }
  function wgSave() { try { localStorage.setItem('cab-wg', JSON.stringify(wgState())); } catch (x) { /* localStorage недоступен: раскладка живет до перезагрузки */ } wgPresetMark(); }
  function wgSize(w, n) { w.setAttribute('data-size', n); $$('[data-wg-sz]', w).forEach(function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-wg-sz') === n)); }); }
  function wgVis(w) { return !w.hidden && !w.classList.contains('is-void'); }
  /* раскладка без дыр: если следующий виджет не влезает в строку, предыдущий дотягивается до ее конца;
     в режиме настройки на месте дыры — ячейка «Добавить виджет» */
  function wgPack() {
    if (!wgBox || !wgBox.offsetParent) return; /* обзор скрыт: колонки не посчитать, пересчитаем при возврате */
    $$('.wg-slot', wgBox).forEach(function (s) { s.parentNode.removeChild(s); });
    var cols = getComputedStyle(wgBox).gridTemplateColumns.split(' ').filter(Boolean).length || 1, edit = wgBox.classList.contains('is-edit');
    var cur = 0, prev = null;
    function fill(gap) {
      if (!prev || gap <= 0) return;
      if (edit) {
        var s = document.createElement('button'); s.type = 'button'; s.className = 'wg-slot'; s.setAttribute('data-wg-gal', ''); s.setAttribute('data-after', prev.getAttribute('data-wg'));
        s.setAttribute('data-span', gap); s.innerHTML = svg('plus') + '<span>Добавить виджет сюда</span>'; prev.parentNode.insertBefore(s, prev.nextSibling);
      } else prev.setAttribute('data-span', +prev.getAttribute('data-span') + gap);
    }
    $$('.wg', wgBox).filter(wgVis).forEach(function (w) {
      var s = Math.min(+w.getAttribute('data-size') || 1, cols);
      if (cur + s > cols) { fill(cols - cur); cur = 0; }
      w.setAttribute('data-span', s); cur += s; prev = w; if (cur === cols) cur = 0;
    });
    if (cur) fill(cols - cur);
    if (edit && !prev) { /* все убрано: в режиме настройки сетка не пустая, сразу видно, куда добавить */
      var e0 = document.createElement('button'); e0.type = 'button'; e0.className = 'wg-slot wg-slot--all'; e0.setAttribute('data-wg-gal', ''); e0.setAttribute('data-span', cols);
      e0.innerHTML = svg('plus') + '<span>Обзор пуст. Добавить виджет</span>'; wgBox.insertBefore(e0, wgBox.firstChild);
    }
  }
  function wgVoid() {
    if (!wgBox) return;
    $$('.wg', wgBox).forEach(function (w) { var kids = Array.prototype.filter.call(w.children, function (c) { return !c.classList.contains('wg__ed') && !c.classList.contains('wg__cfg'); }); w.classList.toggle('is-void', !kids.some(function (c) { return !c.hidden; })); });
    var none = $('[data-wg-none]'); /* все виджеты убраны: обзор не остается пустым, есть путь назад */
    if (none) none.hidden = $$('.wg', wgBox).some(wgVis) || wgBox.classList.contains('is-edit');
    wgPack(); if (!wgal.hidden) wgalRender();
  }
  function wgApply(list) {
    var by = {}; $$('.wg', wgBox).forEach(function (w) { by[w.getAttribute('data-wg')] = w; });
    list.forEach(function (it) { var w = by[it[0]]; if (!w) return; wgBox.appendChild(w); w.hidden = !it[1]; wgSize(w, it[2] || 1); delete by[it[0]]; });
    Object.keys(by).forEach(function (k) { wgBox.appendChild(by[k]); by[k].hidden = true; }); /* новые виджеты, которых не было в сохраненной раскладке, ждут в галерее */
    wgVoid(); wgPresetMark();
  }
  function wgOk(a) { return Array.isArray(a) && a.every(function (it) { return Array.isArray(it) && typeof it[0] === 'string' && (it[1] === 0 || it[1] === 1) && [1, 2, 3].indexOf(it[2]) >= 0; }); }
  function wgDefaults() { return wgOrder0.map(function (id) { var d = $('.wg[data-wg="' + id + '"]', wgBox).getAttribute('data-def'); return [id, +d[0], +d[1]]; }); }
  function wgPreset(k) { var P = C.presets[k], on = {}; P.w.forEach(function (x) { on[x[0]] = 1; }); return P.w.map(function (x) { return [x[0], 1, x[1]]; }).concat(wgOrder0.filter(function (id) { return !on[id]; }).map(function (id) { return [id, 0, +$('.wg[data-wg="' + id + '"]', wgBox).getAttribute('data-def')[1]]; })); }
  function wgPresetMark() { /* шаблон отмечен, пока раскладка с ним совпадает: видно, что вы уже поменяли */
    var cur = JSON.stringify(wgState().filter(function (x) { return x[1]; }));
    $$('[data-wg-preset]').forEach(function (b) { b.setAttribute('aria-pressed', String(JSON.stringify(wgPreset(b.getAttribute('data-wg-preset')).filter(function (x) { return x[1]; })) === cur)); });
  }
  function wgEdit(on) {
    var eb = $('[data-wg-edit]');
    wgBox.classList.toggle('is-edit', on); $('[data-wg-bar]').hidden = !on;
    if (eb) { eb.setAttribute('aria-pressed', String(on)); }
    $$('[data-wg-grip]', wgBox).forEach(function (g) { g.draggable = on; }); /* тащим только за ручку: текст карточек остается выделяемым */
    if (!on) $$('[data-wg-cfgp]', wgBox).forEach(function (p) { p.hidden = true; p.parentNode.querySelector('[data-wg-cfg]').setAttribute('aria-expanded', 'false'); });
    wgVoid();
  }
  /* настройки внутри виджета: что показывать */
  function wgOpt(id, k, v) {
    var w = $('.wg[data-wg="' + id + '"]', wgBox); if (!w) return;
    var g = $('[data-wg-opt="' + k + '"]', w); if (!g) return;
    $$('button', g).forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v') === String(v))); });
    if (id === 'mons') {
      var bad = (wgCfg.mons || {}).show === '1', few = (wgCfg.mons || {}).rows === '1', n = 0;
      $$('.mr[data-st]', w).forEach(function (r) { var ok = !bad || r.getAttribute('data-st') !== 'up'; if (ok) n++; r.hidden = !ok || (few && n > 3); });
    }
    if (id === 'sig') { $$('[data-sig]', w).forEach(function (d) { d.hidden = d.getAttribute('data-sig') !== String(v); }); $('[data-sig-per]', w).textContent = v === '1' || v === 1 ? 'за неделю' : 'за сутки'; }
  }
  function wgCfgLoad() {
    var c = null; try { c = JSON.parse(localStorage.getItem('cab-wgc') || 'null'); } catch (x) { c = null; }
    wgCfg = {}; if (c && typeof c === 'object' && !Array.isArray(c)) Object.keys(c).forEach(function (id) { /* только известные виджеты и их настройки: чужой ключ не попадает в селектор */
      var w = wgOrder0.indexOf(id) >= 0 && $('.wg[data-wg="' + id + '"]', wgBox); if (!w || !c[id] || typeof c[id] !== 'object') return;
      var keys = $$('[data-wg-opt]', w).map(function (g) { return g.getAttribute('data-wg-opt'); });
      Object.keys(c[id]).forEach(function (k) { if (keys.indexOf(k) >= 0 && (c[id][k] === '0' || c[id][k] === '1')) { wgCfg[id] = wgCfg[id] || {}; wgCfg[id][k] = c[id][k]; } }); });
    Object.keys(wgCfg).forEach(function (id) { Object.keys(wgCfg[id]).forEach(function (k) { wgOpt(id, k, wgCfg[id][k]); }); });
  }
  /* галерея виджетов: все виджеты по группам, с описанием, поиском и состоянием */
  var wgal = $('#wgal');
  function wgalRender() {
    var q = ($('[data-wgal-q]').value || '').trim().toLowerCase().replace(/ё/g, 'е'), cats = {}, order = [], n = 0;
    wgOrder0.forEach(function (id) {
      var w = $('.wg[data-wg="' + id + '"]', wgBox), t = wgT(w), d = w.getAttribute('data-desc'), c = w.getAttribute('data-cat');
      if (q && (t + ' ' + d + ' ' + c).toLowerCase().replace(/ё/g, 'е').indexOf(q) < 0) return;
      if (!cats[c]) { cats[c] = []; order.push(c); } cats[c].push(w); n++;
    });
    $('[data-wgal-b]').innerHTML = order.map(function (c) {
      return '<section class="wgal__g"><h3>' + esc(c) + '</h3><ul>' + cats[c].map(function (w) {
        var id = w.getAttribute('data-wg'), t = esc(wgT(w)), act, mn = w.getAttribute('data-min'), lk = mn && rank() < C.rank[mn];
        if (lk) act = '<button type="button" class="pill pill--lock lock-b" data-min="' + mn + '">' + svg('lock') + 'с тарифа «' + esc(C.plans[mn]) + '»</button>';
        else if (w.classList.contains('is-void')) act = '<span class="mut wgi__s">Не для этого аккаунта</span>';
        else if (!w.hidden) act = '<span class="pill pill--up">На обзоре</span><button type="button" class="btn btn--ghost btn--sm" data-wg-rm="' + id + '" aria-label="Убрать «' + t + '» с обзора">Убрать</button>';
        else act = '<button type="button" class="btn btn--sec btn--sm" data-wg-add="' + id + '" aria-label="Добавить «' + t + '» на обзор">' + svg('plus') + 'Добавить</button>';
        return '<li class="wgi' + (lk ? ' is-locked' : '') + '"' + (lk ? ' data-min="' + mn + '"' : '') + '><span class="wgi__ic">' + svg(w.getAttribute('data-ic')) + '</span><span class="wgi__t"><b>' + t + '</b><span>' + esc(w.getAttribute('data-desc')) + '</span></span><span class="wgi__a">' + act + '</span></li>';
      }).join('') + '</ul></section>';
    }).join('');
    $('[data-wgal-e]').hidden = n > 0;
    var gq = ($('[data-wgal-q]').value || '').trim(), gl2 = $('[data-wgal-live]'); if (gl2 && gq !== wgalQ0) gl2.textContent = !gq ? '' : n ? 'Найдено виджетов: ' + n : 'Такого виджета нет'; wgalQ0 = gq;
  }
  function wgalOpen(from, after) { galAfter = after || null; $('[data-wgal-q]').value = ''; wgalRender(); dlgOpen(wgal, from); $('[data-wgal-q]').focus(); }
  function wgInit() {
    if (!wgBox) return;
    wgLive = document.createElement('p'); wgLive.className = 'sr-only'; wgLive.setAttribute('aria-live', 'polite'); wgBox.parentNode.insertBefore(wgLive, wgBox);
    var saved = null; try { saved = JSON.parse(localStorage.getItem('cab-wg') || 'null'); } catch (x) { saved = null; }
    wgApply(wgOk(saved) ? saved : wgDefaults()); wgCfgLoad();
    $('[data-wgal-q]').addEventListener('input', wgalRender);
    var rz = 0; window.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(wgPack, 120); });
    wgBox.addEventListener('dragstart', function (e) {
      var gr = e.target.closest && e.target.closest('[data-wg-grip]'), w = gr && gr.closest('.wg');
      if (!wgBox.classList.contains('is-edit') || !w) { e.preventDefault(); return; }
      dragW = w; w.classList.add('is-drag'); e.dataTransfer.effectAllowed = 'move'; try { e.dataTransfer.setData('text/plain', w.getAttribute('data-wg')); } catch (x) { /* старые браузеры: перенос все равно работает по dragW */ }
    });
    wgBox.addEventListener('dragover', function (e) {
      var w = e.target.closest && e.target.closest('.wg'); if (!dragW || !w || w === dragW) return;
      e.preventDefault(); $$('.wg.is-over', wgBox).forEach(function (x) { if (x !== w) x.classList.remove('is-over'); }); w.classList.add('is-over');
    });
    wgBox.addEventListener('dragleave', function (e) { var w = e.target.closest && e.target.closest('.wg'); if (w && !w.contains(e.relatedTarget)) w.classList.remove('is-over'); });
    wgBox.addEventListener('drop', function (e) {
      var w = e.target.closest && e.target.closest('.wg'); if (!dragW || !w || w === dragW) return;
      e.preventDefault(); var r = w.getBoundingClientRect(), after = (e.clientY - r.top) > r.height / 2 || (e.clientX - r.left) > r.width * 0.66;
      wgBox.insertBefore(dragW, after ? w.nextSibling : w); w.classList.remove('is-over'); wgSave(); wgPack(); wgSay('«' + wgT(dragW) + '» перемещен');
    });
    wgBox.addEventListener('dragend', function () { if (dragW) dragW.classList.remove('is-drag'); $$('.wg.is-over', wgBox).forEach(function (x) { x.classList.remove('is-over'); }); dragW = null; });
  }
  function wgShow(aw, after) {
    var ref = after && $('.wg[data-wg="' + after + '"]', wgBox);
    aw.hidden = false; if (ref) wgBox.insertBefore(aw, ref.nextSibling); else wgBox.appendChild(aw);
    wgSave(); wgVoid();
  }
  function wgClick(t) {
    if (!wgBox) return false;
    var b;
    if ((b = t.closest('[data-wg-edit]'))) { var on = !wgBox.classList.contains('is-edit'); wgEdit(on); if (on) { var w0 = $$('.wg', wgBox).filter(wgVis)[0], g = (w0 && w0.querySelector('[data-wg-grip]')) || $('.wgbar [data-wg-gal]'); wgSay('Режим настройки обзора включен'); if (g) g.focus(); } return true; }
    if ((b = t.closest('[data-wg-done]'))) { wgEdit(false); wgSave(); toast('Обзор сохранен: так он будет выглядеть при следующем входе'); var eb = $('[data-wg-edit]'); if (eb) eb.focus(); return true; }
    if ((b = t.closest('[data-wg-gal]'))) { wgalOpen(b, b.getAttribute('data-after')); return true; }
    if ((b = t.closest('[data-wg-preset]'))) {
      var was = wgState(), k = b.getAttribute('data-wg-preset');
      wgApply(wgPreset(k)); wgSave(); b.focus();
      toast('Шаблон «' + C.presets[k].t + '» применен', function () { wgApply(was); wgSave(); toast('Прежняя раскладка восстановлена'); }); return true;
    }
    if ((b = t.closest('[data-wg-reset]'))) {
      var before = wgState(), fromNone = !!b.closest('[data-wg-none]');
      wgApply(wgDefaults()); try { localStorage.removeItem('cab-wg'); } catch (x) { /* нечего удалять */ }
      if (fromNone) { var w1 = $$('.wg', wgBox).filter(wgVis)[0], g1 = w1 && w1.querySelector('a, button:not([data-wg-grip]):not([data-wg-mv]):not([data-wg-sz]):not([data-wg-hide]):not([data-wg-cfg])'); (g1 || $('.ph [data-wg-edit]')).focus(); } /* кнопка спряталась вместе с пустым блоком */
      toast('Обзор вернулся к базовому виду', function () { wgApply(before); wgSave(); var nr = $('[data-wg-none]'); if (nr && !nr.hidden) nr.querySelector('[data-wg-reset]').focus(); toast('Ваша раскладка восстановлена'); }); return true;
    }
    if ((b = t.closest('[data-wg-add]'))) {
      var aw = $('.wg[data-wg="' + b.getAttribute('data-wg-add') + '"]', wgBox); if (!aw) return true;
      wgShow(aw, galAfter); galAfter = aw.getAttribute('data-wg'); /* следующий добавленный встанет за этим */
      wgSay('Виджет «' + wgT(aw) + '» добавлен на обзор');
      if (!wgal.hidden) { var rm = $('[data-wg-rm="' + aw.getAttribute('data-wg') + '"]', wgal); if (rm) rm.focus(); } else { var gg = aw.querySelector('[data-wg-grip]'); if (gg) gg.focus(); }
      return true;
    }
    if ((b = t.closest('[data-wg-rm]'))) {
      var rw = $('.wg[data-wg="' + b.getAttribute('data-wg-rm') + '"]', wgBox); if (!rw) return true;
      rw.hidden = true; wgSave(); wgVoid(); wgSay('Виджет «' + wgT(rw) + '» убран с обзора');
      var ad = $('[data-wg-add="' + rw.getAttribute('data-wg') + '"]', wgal); if (ad) ad.focus(); return true;
    }
    var w = t.closest('.wg');
    if ((b = t.closest('[data-wg-grip]')) && w) { wgSay('Перетащите «' + wgT(w) + '» мышью или двигайте кнопками «выше» и «ниже»'); return true; }
    if ((b = t.closest('[data-wg-mv]')) && w) {
      var dir = +b.getAttribute('data-wg-mv'), sib = w;
      do { sib = dir < 0 ? sib.previousElementSibling : sib.nextElementSibling; } while (sib && (sib.hidden || !sib.classList.contains('wg') || sib.classList.contains('is-void')));
      if (!sib) { wgSay('«' + wgT(w) + '» уже ' + (dir < 0 ? 'первый' : 'последний')); return true; }
      wgBox.insertBefore(w, dir < 0 ? sib : sib.nextSibling); b.focus(); wgSave(); wgPack(); wgSay('«' + wgT(w) + '» ' + (dir < 0 ? 'выше' : 'ниже')); return true;
    }
    if ((b = t.closest('[data-wg-sz]')) && w) { var n = +b.getAttribute('data-wg-sz'); wgSize(w, n); wgSave(); wgPack(); wgSay('Ширина «' + wgT(w) + '»: ' + SZ[n]); return true; }
    if ((b = t.closest('[data-wg-cfg]')) && w) { var pn = $('[data-wg-cfgp]', w), op = pn.hidden; pn.hidden = !op; b.setAttribute('aria-expanded', String(op)); if (op) { var f0 = $('[aria-pressed="true"]', pn); if (f0) f0.focus(); } return true; }
    if ((b = t.closest('[data-wg-opt] button')) && w) {
      var id = w.getAttribute('data-wg'), k2 = b.parentNode.getAttribute('data-wg-opt'), v = b.getAttribute('data-v');
      wgCfg[id] = wgCfg[id] || {}; wgCfg[id][k2] = v; try { localStorage.setItem('cab-wgc', JSON.stringify(wgCfg)); } catch (x) { /* живет до перезагрузки */ }
      wgOpt(id, k2, v); wgSay(b.parentNode.previousElementSibling.textContent + ': ' + b.textContent); return true;
    }
    if ((b = t.closest('[data-wg-hide]')) && w) {
      var vis = $$('.wg', wgBox).filter(wgVis), i = vis.indexOf(w), nx = vis[i + 1] || vis[i - 1];
      w.hidden = true; wgSave(); wgVoid();
      var f = (nx && nx.querySelector('[data-wg-grip]')) || $('.wgbar [data-wg-gal]'); if (f) f.focus();
      toast('Виджет «' + wgT(w) + '» убран. Вернуть можно в галерее виджетов', function () { w.hidden = false; wgSave(); wgVoid(); }); return true;
    }
    return false;
  }

  /* ── все события: фильтр и «прочитано» ── */
  function ntCount() {
    var un = $$('#pop-nt li.un').filter(function (li) { return !li.hidden; }).length, nb = $('[data-nt-n]');
    nb.textContent = un; nb.hidden = !un;
    $('[data-pop="pop-nt"]').setAttribute('aria-label', 'Уведомления, ' + (un ? un + (un % 10 === 1 && un % 100 !== 11 ? ' новое' : ' новых') : 'новых нет'));
    var ib = $('.side a[data-nk="inbox"] .nv__ev'); /* «Все события» в меню: столько же, сколько новых в колокольчике */
    if (ib) { ib.setAttribute('data-ev-n', un); ib.classList.toggle('is-off', !un); ib.firstChild.textContent = un; ib.lastChild.textContent = ', непрочитанных: ' + un; }
    titleSet();
  }
  var title0 = document.title;
  function titleSet() { var n = +$('[data-nt-n]').textContent || 0; document.title = (n && !$('[data-nt-n]').hidden ? '(' + n + ') ' : '') + title0; }
  function ibxRead(li) {
    li.classList.remove('un'); var r = li.querySelector('[data-ibx-read]'); if (r) r.hidden = true;
    var id = li.getAttribute('data-nid'); /* одно событие в ленте и в колокольчике: прочитал здесь — погасло и там */
    if (id) $$('#pop-nt li[data-nid]').forEach(function (n) { if (n.getAttribute('data-nid') === id) n.classList.remove('un'); });
    ntCount();
  }
  /* открыли уведомление из колокольчика — оно прочитано и здесь, и в ленте, как в почте и GitHub */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('#pop-nt li a'); if (!a) return;
    var li = a.closest('li'), id = li.getAttribute('data-nid'); li.classList.remove('un');
    if (id) $$('.ibx__i[data-nid="' + id + '"]').forEach(ibxRead);
    ntCount(); ibxFilter();
  }, true);
  function ibxFilter() {
    var fb = $('[data-ibx-f] [aria-pressed="true"]'), f = fb ? fb.getAttribute('data-f') : '', n = 0, un = 0;
    $$('[data-ibx]').forEach(function (li) { var sh = li.getAttribute('data-show'), ok = (!f || li.getAttribute('data-ibx').split(' ').indexOf(f) >= 0) && (!sh || sh.split(' ').indexOf(acct) >= 0); li.hidden = !ok; if (ok) { n++; if (li.classList.contains('un')) un++; } });
    $$('[data-ibx-d]').forEach(function (d) { d.hidden = !$$('[data-ibx]', d).some(function (li) { return !li.hidden; }); });
    var e = $('[data-ibx-e]'); if (e) e.hidden = n > 0;
    var c = $('[data-ibx-n]'); if (c) c.textContent = n ? 'Событий: ' + n + (un ? ', непрочитанных: ' + un : '') : '';
  }
  function ibxClick(t) {
    var b;
    if ((b = t.closest('[data-ibx-f] button'))) { $$('button', b.parentNode).forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); }); ibxFilter(); return true; }
    if ((b = t.closest('[data-ibx-read]'))) { var li = b.closest('[data-ibx]'), vis = $$('[data-ibx]').filter(function (x) { return !x.hidden; }), k = vis.indexOf(li), nx = vis[k + 1] || vis[k - 1]; ibxRead(li); ibxFilter(); var f = (nx && nx.querySelector('a, button:not([hidden])')) || $('[data-ibx-f] [aria-pressed="true"]'); if (f) f.focus(); toast('Отмечено прочитанным'); return true; }
    if ((b = t.closest('[data-ibx-all]'))) { $$('.ibx__i.un').forEach(ibxRead); ibxFilter(); var rd = $('[data-read]'); if (rd) rd.click(); toast('Все события прочитаны'); return true; }
    return false;
  }

  /* ── отмена продления: шаги, предложение по причине, без скрытых препятствий ── */
  var cxBox = $('[data-cx]');
  function cxGo(st, focus) {
    if (!cxBox) return;
    if (st === '1') $$('[data-cx-note]', cxBox).forEach(function (b) { if (b.disabled) { b.disabled = false; b.innerHTML = b.cxLab; } }); /* новый заход — кнопки снова активны */
    $$('[data-cx-step]', cxBox).forEach(function (s) { s.hidden = s.getAttribute('data-cx-step') !== st; });
    var n = +st || 5;
    $$('[data-cx-s]').forEach(function (li) {
      var i = +li.getAttribute('data-cx-s'); li.classList.toggle('is-on', i === n); li.classList.toggle('is-done', i < n);
      if (i === n) li.setAttribute('aria-current', 'step'); else li.removeAttribute('aria-current');
    });
    if (st === '3') {
      var r = $('input[name="why"]:checked', cxBox), key = r ? r.value : 'other', okb = $('[data-cx-ok]', cxBox); if (okb) okb.hidden = true;
      $$('[data-cx-offer]', cxBox).forEach(function (o) { o.hidden = o.getAttribute('data-cx-offer') !== key; });
    }
    if (focus) { var cur = $('[data-cx-step="' + st + '"]', cxBox), h = cur && (st === '3' ? $('[data-cx-offer]:not([hidden]) .cx__h', cur) : $('[tabindex="-1"]', cur)); if (h) h.focus(); }
  }
  function cxCur() { var s = $$('[data-cx-step]', cxBox).filter(function (x) { return !x.hidden; })[0]; return s ? s.getAttribute('data-cx-step') : '1'; }
  function cxClick(t) {
    if (!cxBox || !cxBox.contains(t)) return false;
    var b, c = cxCur();
    if (t.closest('[data-cx-next]')) { cxGo(String(Math.min(4, (+c || 1) + 1)), true); return true; }
    if (t.closest('[data-cx-back]')) { cxGo(String(Math.max(1, (+c || 2) - 1)), true); return true; }
    if (t.closest('[data-cx-skip]')) { cxGo('4', true); return true; }
    if (t.closest('[data-cx-done]')) { cxGo('done', true); toast('Продление отменено. Тариф работает до 15 января 2027'); return true; }
    if (t.closest('[data-cx-undo]')) { $('[data-cx-msg]', cxBox).textContent = 'Продление снова включено. Следующее списание 15 января 2027, условия прежние.'; cxGo('kept', true); return true; }
    if ((b = t.closest('[data-cx-note]'))) { /* отзыв и обращение — не согласие остаться: тариф и отмена не меняются */
      var ok = $('[data-cx-ok]', cxBox); ok.textContent = 'Спасибо. ' + b.getAttribute('data-cx-note') + ' Продление пока не отменено: если решение не изменилось, нажмите «Нет, отменить продление».';
      ok.hidden = false; b.cxLab = b.innerHTML; b.disabled = true; b.textContent = 'Отправлено'; ok.focus(); return true;
    }
    if ((b = t.closest('[data-cx-accept]'))) {
      var msg = b.getAttribute('data-cx-accept'), pz = b.parentNode.querySelector('[data-cx-pause] [aria-pressed="true"]');
      if (pz) msg = 'Тариф на паузе на ' + pz.textContent + ' Проверки возобновятся сами, напомним за 3 дня.';
      $('[data-cx-msg]', cxBox).textContent = msg; cxGo('kept', true); return true;
    }
    return false;
  }

  /* ── push в браузере: состояние разрешения, всплывающие уведомления, события в меню ── */
  var pushSt = 'default', PSEV = { bad: 3, warn: 2, 'new': 1, ok: 0 }, evSeen = {}, pushN = 0;
  function pushReal() { return 'Notification' in window ? Notification.permission : 'unsupported'; }
  function pushInit() {
    var q = new URLSearchParams(location.search).get('push'), ls = null; try { ls = localStorage.getItem('cab-push'); } catch (x) { ls = null; }
    if (['default', 'granted', 'denied', 'unsupported'].indexOf(q) >= 0) { pushSt = q; body.setAttribute('data-push-demo', ''); return; } /* ?push=… — показать состояние в концепте без запроса браузера */
    var r = pushReal(); pushSt = r === 'unsupported' || r === 'denied' ? r : (r === 'granted' && ls !== 'off' ? 'granted' : 'default');
  }
  function pushRender() {
    $$('[data-push-when]').forEach(function (d) { d.hidden = d.getAttribute('data-push-when') !== pushSt; });
    var later = null; try { later = localStorage.getItem('cab-push-later'); } catch (x) { later = null; }
    $$('[data-push-ask]').forEach(function (a) { if (pushSt !== 'default' || later || rank() < C.rank.starter) a.hidden = true; });
    var ua = navigator.userAgent, nm = /Edg\//.test(ua) ? 'Edge' : /YaBrowser/.test(ua) ? 'Яндекс Браузер' : /Firefox/.test(ua) ? 'Firefox' : /Chrome/.test(ua) ? 'Chrome' : /Safari/.test(ua) ? 'Safari' : 'браузер';
    $$('[data-push-ua]').forEach(function (s) { s.textContent = nm; });
  }
  function pushSet(st, keep) { pushSt = st; if (!keep) try { localStorage.setItem('cab-push', st === 'default' ? 'off' : st); } catch (x) { /* живет до перезагрузки */ } pushRender(); }
  function pushOs(ev, always) { /* системное уведомление: тест — всегда, событие — только если вкладка не на экране */
    if (pushSt !== 'granted' || pushReal() !== 'granted' || (!always && !document.hidden)) return;
    try { var n = new Notification(ev.t, { body: ev.d, tag: 'enterno-' + (ev.k || 'test'), icon: 'logo.svg' }); n.onclick = function () { window.focus(); if (ev.go) evGo(ev.go); n.close(); }; } catch (x) { /* браузер без конструктора Notification (Android): хватит всплывающего в кабинете */ }
  }
  function evGo(g) { var p = g.split(':'); showView(p[0], p[1] || '', true, true); }
  function pshClose(el) {
    if (!el || !el.parentNode) return;
    var hadF = el.contains(document.activeElement), rest = $$('.psh', $('[data-pushs]')).filter(function (x) { return x !== el; });
    clearTimeout(el.pshT); el.parentNode.removeChild(el);
    if (hadF) { var nx = rest[rest.length - 1]; (nx ? nx.querySelector('button') : $('[data-pop="pop-nt"]')).focus(); }
  }
  function pshArm(el) { clearTimeout(el.pshT); if (el.getAttribute('data-sev') !== 'bad') el.pshT = setTimeout(function () { pshClose(el); }, 8000); } /* сбой висит, пока не закроют */
  function pushShow(ev) {
    var box = $('[data-pushs]'), el = document.createElement('div'), list = $$('.psh', box);
    if (list.length >= 3) pshClose(list.filter(function (x) { return x.getAttribute('data-sev') !== 'bad'; })[0] || list[0]); /* сбой не вытесняется, пока есть что убрать вместо него */
    el.className = 'psh psh--' + ev.sev; el.setAttribute('data-sev', ev.sev); el.setAttribute('role', 'group'); el.setAttribute('aria-label', 'Уведомление: ' + ev.t);
    el.innerHTML = '<span class="psh__ic">' + svg(ev.ic) + '</span><div class="psh__b"><p class="psh__app">Enterno.io · сейчас</p><p class="psh__t">' + esc(ev.t) + '</p><p class="psh__d">' + esc(ev.d) + '</p>'
      + '<div class="psh__a">' + (ev.go ? '<button type="button" class="btn btn--primary btn--sm" data-psh-go="' + esc(ev.go) + '">Открыть</button>' : '') + (ev.a2 ? '<button type="button" class="btn btn--ghost btn--sm" data-psh-a2="' + esc(ev.a2[1]) + '">' + esc(ev.a2[0]) + '</button>' : '') + '</div></div>'
      + '<button type="button" class="ibtn ibtn--sm psh__x" data-psh-x aria-label="Скрыть уведомление">' + svg('x') + '</button>';
    box.appendChild(el); /* появление — CSS-анимацией: без скрипта карточка все равно видна */
    var lv = $(ev.sev === 'bad' ? '[data-push-alert]' : '[data-push-live]'); lv.textContent = ''; setTimeout(function () { lv.textContent = 'Уведомление: ' + ev.t + '. ' + ev.d; }, 30);
    el.addEventListener('mouseenter', function () { clearTimeout(el.pshT); }); el.addEventListener('focusin', function () { clearTimeout(el.pshT); });
    el.addEventListener('mouseleave', function () { if (!el.contains(document.activeElement)) pshArm(el); });
    el.addEventListener('focusout', function (e) { if (!el.contains(e.relatedTarget)) pshArm(el); });
    pshArm(el);
  }
  /* события в меню: число и цвет по важности; новое гаснет, когда раздел открыт; у свернутой группы — общий значок */
  function evAgg() {
    $$('.side .nv__g').forEach(function (g) {
      var top = '', agg = g.querySelector('[data-nv-agg]'), closed = g.querySelector('.nv__h').getAttribute('aria-expanded') === 'false';
      $$('.nv__ev', g).forEach(function (b) { if (b.hidden || b.classList.contains('is-off')) return; var s = b.getAttribute('data-ev'); if (!top || PSEV[s] > PSEV[top]) top = s; });
      agg.hidden = !closed || !top; agg.className = 'nv__agg nv__agg--' + top; agg.innerHTML = top ? '<span class="sr-only">, внутри ' + { bad: 'сбой', warn: 'нужно внимание', 'new': 'новое' }[top] + '</span>' : '';
    });
    var more = $$('.side .nv__ev').filter(function (b) { return !b.hidden && !b.classList.contains('is-off'); }), dot = $('[data-ev-more]'), top2 = '';
    more.forEach(function (b) { var s = b.getAttribute('data-ev'); if (!top2 || PSEV[s] > PSEV[top2]) top2 = s; });
    if (dot) { dot.hidden = !top2; dot.className = 'tabbar__dot tabbar__dot--' + top2; $('[data-ev-more-t]').textContent = top2 ? ', есть новые события' : ''; }
  }
  function evInit() {
    try { evSeen = JSON.parse(localStorage.getItem('cab-ev-seen') || '{}') || {}; } catch (x) { evSeen = {}; }
    if (typeof evSeen !== 'object' || Array.isArray(evSeen)) evSeen = {};
    $$('.side a[data-nk] .nv__ev').forEach(function (b) { var k = b.closest('a').getAttribute('data-nk'); if (b.getAttribute('data-ev') !== 'bad' && k !== 'inbox' && +evSeen[k] >= +b.getAttribute('data-ev-n')) b.classList.add('is-off'); });
  }
  function evSeenCur() { /* открыли раздел — его новое и «внимание» прочитаны */
    $$('.side a[aria-current="page"] .nv__ev').forEach(function (b) {
      var k = b.closest('a').getAttribute('data-nk'); if (k === 'inbox' || b.getAttribute('data-ev') === 'bad' || b.classList.contains('is-off')) return;
      b.classList.add('is-off'); evSeen[k] = Math.max(+evSeen[k] || 0, +b.getAttribute('data-ev-n')); try { localStorage.setItem('cab-ev-seen', JSON.stringify(evSeen)); } catch (x) { /* живет до перезагрузки */ }
    });
    evAgg();
  }
  function evBump(nk, sev) {
    var a = $('.side a[data-nk="' + nk + '"]'); if (!a) return;
    if (nk === 'incidents') { $$('[data-k="inc"]').forEach(function (c) { c.textContent = +c.textContent + 1; c.hidden = false; }); }
    else {
      var b = a.querySelector('.nv__ev');
      if (!b) { b = document.createElement('span'); b.setAttribute('data-ev-n', '0'); b.innerHTML = '<span aria-hidden="true"></span><span class="sr-only"></span>'; a.insertBefore(b, a.querySelector('.nv__c, .nv__m, .nv__lk')); }
      var was = b.classList.contains('is-off') ? 0 : +b.getAttribute('data-ev-n'), s = was && PSEV[b.getAttribute('data-ev')] > PSEV[sev] ? b.getAttribute('data-ev') : sev, n = was + 1;
      b.className = 'nv__ev nv__ev--' + s; b.hidden = false; b.setAttribute('data-ev', s); b.setAttribute('data-ev-n', n);
      b.firstChild.textContent = n; b.lastChild.textContent = ', ' + { bad: 'сбой', warn: 'требует внимания', 'new': 'новое' }[s] + ': ' + n;
    }
    a.classList.remove('is-flash'); void a.offsetWidth; a.classList.add('is-flash');
    if (a.getAttribute('aria-current') === 'page') evSeenCur(); else evAgg(); /* раздел уже открыт: новое сразу прочитано */
  }
  function evFire(k) {
    var E = C.events[k]; if (!E) return; pushN++;
    var ev = { k: k, sev: E.sev, ic: E.ic, t: E.t, d: E.d, go: E.go, a2: E.a2 };
    pushShow(ev); pushOs(ev, false);
    var li = document.createElement('li'), p = E.go.split(':'); li.className = 'un'; li.setAttribute('data-nid', 'ev-' + k + '-' + pushN);
    li.innerHTML = '<a href="?view=' + p[0] + (p[1] ? '&amp;p=' + p[1] : '') + '" data-go="' + p[0] + '"' + (p[1] ? ' data-p="' + p[1] + '"' : '') + '><span class="' + ({ bad: 'dn-t', warn: 'wr-t', ok: 'up-t' }[E.sev] || '') + '">' + svg(E.ic) + '</span><span class="nt__t"><b>' + esc(E.t) + '</b><small>Только что · ' + esc(E.d) + '</small></span></a>';
    var ul = $('#pop-nt .nt'); ul.insertBefore(li, ul.firstChild); ntCount();
    if (E.nk) evBump(E.nk, E.sev);
  }
  function pushClick(t) {
    var b;
    if (t.closest('[data-ev-fire]')) { evFire($('[data-demo-ev]').value); return true; }
    if ((b = t.closest('[data-psh-x]'))) { pshClose(b.closest('.psh')); return true; }
    if ((b = t.closest('[data-psh-go]'))) { var g = b.getAttribute('data-psh-go'); pshClose(b.closest('.psh')); evGo(g); return true; }
    if ((b = t.closest('[data-psh-a2]'))) { var m = b.getAttribute('data-psh-a2'); pshClose(b.closest('.psh')); toast(m); return true; }
    if ((b = t.closest('[data-push-open]'))) { if (b.closest('.is-locked')) return false; dlgOpen($('#push'), b.closest('.pop') ? $('[data-pop="pop-nt"]') : b); return true; }
    if (t.closest('[data-push-allow]')) {
      dlgClose();
      var done = function (r) {
        if (r === 'granted') { pushSet('granted'); toast('Push включены. Сейчас придет тестовое'); setTimeout(function () { var ev = { sev: 'ok', ic: 'bell-ring', t: 'Push работают', d: 'Так будут выглядеть тревоги, даже когда кабинет закрыт' }; pushShow(ev); pushOs(ev, true); }, 700); }
        else if (r === 'denied') { pushSet('denied', true); toast('Браузер запретил уведомления. Как разрешить — в карточке Push'); }
        else toast('Браузер закрыл запрос без ответа. Нажмите «Включить» еще раз');
      };
      if (body.hasAttribute('data-push-demo')) done('granted'); /* концепт без настоящего запроса */
      else if (!('Notification' in window)) { pushSet('unsupported', true); toast('Этот браузер не показывает push'); }
      else { var once = 0, d1 = function (r) { if (once++) return; done(r); }; /* браузеры вызывают и колбэк, и промис: ответ обрабатываем один раз */ var pr = Notification.requestPermission(d1); if (pr && pr.then) pr.then(d1); }
      return true;
    }
    if (t.closest('[data-push-test]')) { var tv = { sev: 'ok', ic: 'bell-ring', t: 'Тестовое уведомление', d: 'Если вы это видите, push в этом браузере работают' }; pushShow(tv); pushOs(tv, true); return true; }
    if ((b = t.closest('[data-push-off]'))) { pushSet('default'); var on = $('[data-push-card] [data-push-open]'); if (on) on.focus(); toast('Push в этом браузере выключены', function () { pushSet('granted'); }); return true; }
    if (t.closest('[data-push-recheck]')) { var r2 = body.hasAttribute('data-push-demo') ? 'denied' : pushReal(); if (r2 === 'denied') toast('Браузер все еще запрещает уведомления для enterno.io'); else { pushSet(r2 === 'granted' ? 'granted' : 'default'); toast(r2 === 'granted' ? 'Разрешение есть, push включены' : 'Запрет снят. Нажмите «Включить в этом браузере»'); } return true; }
    if ((b = t.closest('[data-push-later]'))) { try { localStorage.setItem('cab-push-later', '1'); } catch (x) { /* скроется до перезагрузки */ } b.closest('[data-push-ask]').hidden = true; var f = $('#pop-nt a'); if (f) f.focus(); toast('Хорошо. Включить можно в «Уведомлениях», раздел «Каналы»'); return true; }
    return false;
  }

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
    /* окно документа: чек, разбор прошлого инцидента — строки «название=значение» из data-doc */
    if ((b = t.closest('[data-doc]'))) {
      var dd = $('#doc'), dl = $('[data-doc-dl]', dd);
      $('#doc-h').textContent = b.getAttribute('data-doc-t'); dl.textContent = '';
      b.getAttribute('data-doc').split(';').forEach(function (kv) {
        var i = kv.indexOf('='), dt = document.createElement('dt'), de = document.createElement('dd');
        dt.textContent = kv.slice(0, i); de.textContent = kv.slice(i + 1); dl.appendChild(dt); dl.appendChild(de);
      });
      var ft = $('[data-doc-foot]', dd); ft.textContent = b.getAttribute('data-doc-f') || ''; ft.hidden = !ft.textContent;
      dlgOpen(dd, b); return;
    }
    if (t.closest('[data-toast-undo]')) { var u = undoFn, back = toastFrom; $('[data-toast-el]').classList.remove('is-on'); undoFn = null; /* кнопка «Отменить» сейчас скроется: фокус туда, откуда пришли */ if (back && back.focus && document.contains(back)) back.focus(); if (u) u(); return; }
    if ((b = t.closest('[data-hint-x]'))) { var hh = b.closest('[data-hint]'); hh.hidden = true; try { localStorage.setItem('cab-hint-' + hh.getAttribute('data-hint'), '1'); } catch (x) { /* localStorage недоступен: совет скрыт до перезагрузки */ } return; }
    if ((b = t.closest('[data-menu]'))) { if (menuBtn === b) menuClose(false); else menuOpen(b); return; }
    if ((b = t.closest('[data-confirm]'))) {
      cfFrom = b.getAttribute('data-confirm');
      cfApply(cfFrom, b);
      if (!cfDo) $('[data-cf-n]').textContent = cfFrom === 'bulk' ? 'выбранные мониторы (' + $('[data-bulk-n]').textContent + ')' : cfFrom === 'acct' ? 'аккаунт и все данные' : cfFrom === 'member' ? 'участника из команды' : (menuBtn ? 'монитор ' + menuBtn.getAttribute('data-menu') : 'монитор api.shop-romashka.ru');
      dlgOpen($('#confirm'), menuBtn || b); return;
    }
    if (t.closest('[data-cf-ok]')) { dlgClose(); if (cfDo) cfDone(); else toast('Демо: удалено. В продукте здесь будет удаление без отмены'); return; }
    if ((b = t.closest('[data-grace-x]'))) { var gr = document.getElementById('del-grace'); if (gr) gr.hidden = true; toast(b.getAttribute('data-toast')); return; }
    if ((b = t.closest('[aria-disabled="true"]'))) { e.preventDefault(); return; }
    if ((b = t.closest('[data-load]'))) { if (menu.contains(b)) { menuClose(true); toast(b.getAttribute('data-load')); } else loadBtn(b, b.getAttribute('data-load')); return; }
    if ((b = t.closest('[data-undo]'))) { var lab = b.getAttribute('data-undo'); menuClose(menu.contains(b)); toast(lab, function () { toast('Пауза отменена, проверки идут'); }); return; }
    if ((b = t.closest('[data-create]'))) { var ui = $('[data-url]'); if (!urlCheck(ui)) { ui.focus(); return; } busy(b, true); setTimeout(function () { busy(b, false); pickCount(); if (!$$('[data-pick]:checked').length) return; toast('Создано мониторов: ' + $('[data-pick-n2]').textContent + '. Первые проверки через минуту'); showView('monitors', '', true, true); }, 900); return; }
    if (t.closest('[data-sel-all], [data-sel-none]')) { var on = !!t.closest('[data-sel-all]'); $$('.view[data-v="monitors"] .mr:not([hidden]) [data-sel]').forEach(function (c) { c.checked = on; }); selCount(); return; }
    if (sheetClick(t) || tbulkClick(t) || wgClick(t) || pushClick(t) || ibxClick(t) || cxClick(t)) return;
    if ((b = t.closest('[data-focus]'))) { var fe = document.getElementById(b.getAttribute('data-focus')); if (fe) { fe.scrollIntoView({ block: 'center' }); fe.focus(); } return; }
    var lk = t.closest('[data-min].is-locked');
    if (lk && !t.closest('a[data-go]')) { e.preventDefault(); paywall(t.closest('[data-min]')); return; }
    if ((b = t.closest('[data-sheet]'))) { e.preventDefault(); sheetOpen(b.getAttribute('data-sheet'), b); return; }
    var b;
    if ((b = t.closest('[data-go]'))) {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault(); closePop(false); closeSide(); dlgClose(); if (openDlg) return; /* форма с данными спросила, закрывать ли */
      var op = b.getAttribute('data-open');
      showView(b.getAttribute('data-go'), b.getAttribute('data-p') || '', true, true, op ? op.split('-').pop() : ''); return;
    }
    if ((b = t.closest('[data-tab]'))) { e.preventDefault(); var tb = document.getElementById(b.getAttribute('data-tab')); if (tb) tabSel(tb, true); return; }
    if ((b = t.closest('[data-pop]'))) { togglePop(b); return; }
    if (openPop && !t.closest('.pop')) closePop(false);
    if ((b = t.closest('[data-cmdk]'))) { cmdOpen(); return; }
    if ((b = t.closest('[data-lang-sw]'))) { e.preventDefault(); location.href = b.getAttribute('href').split('?')[0] + location.search + location.hash; return; }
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
      b.setAttribute('aria-expanded', String(!x)); document.getElementById(b.getAttribute('aria-controls')).hidden = x;
      if (b.matches('.nv__h')) { nvSave(); evAgg(); } return;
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
      $$('.ibx__i.un').forEach(function (li) { ibxRead(li); }); ntCount(); ibxFilter(); return;
    }
  });
  /* вкладки с панелями: клик и стрелки, панель показывается по aria-controls */
  function tabSel(b, focus, quiet) { /* quiet: вызов из showView — адрес запишет он сам, иначе replaceState затрет прошлую запись истории */
    $$('[role="tab"]', b.parentNode).forEach(function (o) {
      var on = o === b; o.setAttribute('aria-selected', String(on)); o.tabIndex = on ? 0 : -1;
      var pnl = document.getElementById(o.getAttribute('aria-controls')); if (pnl) pnl.hidden = !on;
    });
    if (focus) b.focus();
    var vw = b.closest('.view'), tl = vw && vw.querySelector('.tabs');
    if (!quiet && tl === b.parentNode && vw && !vw.hidden && view) { /* выбор вкладки пользователем попадает в адрес: ссылку можно отправить коллеге */
      var first = b === tl.querySelector('[role="tab"]'); tabQ = first ? '' : b.id.split('-').pop();
      history.replaceState(null, '', '?acct=' + acct + '&view=' + view + (prod ? '&p=' + prod : '') + (tabQ ? '&tab=' + tabQ : ''));
    }
    navCur();
  }
  document.addEventListener('keydown', function (e) {
    var b = e.target.closest && e.target.closest('.tabs [role="tab"]'); if (!b) return;
    var all = $$('[role="tab"]', b.parentNode), i = all.indexOf(b), j = -1;
    if (e.key === 'ArrowRight') j = (i + 1) % all.length; else if (e.key === 'ArrowLeft') j = (i - 1 + all.length) % all.length;
    else if (e.key === 'Home') j = 0; else if (e.key === 'End') j = all.length - 1;
    if (j >= 0) { e.preventDefault(); tabSel(all[j], true); }
  });
  function selCount() {
    var n = $$('.view[data-v="monitors"] [data-sel]:checked').length; $('[data-bulk]').hidden = !n; $('[data-bulk-n]').textContent = n;
    var vis = $$('.view[data-v="monitors"] .mr:not([hidden]) [data-sel]'), on = vis.filter(function (c) { return c.checked; }).length, m = $('[data-sel-master]');
    if (m) { m.checked = on > 0 && on === vis.length; m.indeterminate = on > 0 && on < vis.length; }
  }
  var lastSel = null;

  /* ── «выбрать все»: группы галочек в формах и таблицы с выбором строк ── */
  function pickBoxes(g) { return $$('input[type=checkbox]:not([data-all])', g).filter(function (c) { return !c.disabled && !c.closest('[data-f][hidden], .pick__i[hidden]'); }); } /* скрытый раздел не в счет: прячутся только поля по условию */
  function pickSync(g) {
    var m = $('[data-all]', g); if (!m) return;
    var bx = pickBoxes(g), n = bx.filter(function (c) { return c.checked; }).length;
    m.checked = n > 0 && n === bx.length; m.indeterminate = n > 0 && n < bx.length; $('small', m.parentNode).textContent = n + ' из ' + bx.length;
  }
  function pickInit(root) {
    $$('fieldset.pick, fieldset.fld--set', root || document).forEach(function (g) {
      if ($('[data-all]', g)) return;
      if (g.querySelectorAll('input[type=checkbox]:not([disabled])').length < 3) return; /* разделы при запуске еще скрыты, поэтому считаем без учета видимости */
      var host = $('.pick__g, .chks', g), lab = document.createElement('label'), lg = $('legend', g);
      lab.className = 'pick__all'; lab.innerHTML = '<input type="checkbox" data-all> Выбрать все <small></small>';
      if (host) host.insertBefore(lab, host.firstChild); else if (lg) lg.after(lab); else g.insertBefore(lab, g.firstChild);
      pickSync(g);
    });
  }
  function tselSync(key) {
    var all = $('[data-tsel-all="' + key + '"]'); if (!all) return;
    var bx = $$('tbody .chk', all.closest('table')).filter(function (c) { return !c.closest('tr').hidden; }), n = bx.filter(function (c) { return c.checked; }).length;
    all.checked = n > 0 && n === bx.length; all.indeterminate = n > 0 && n < bx.length;
    var bar = $('[data-tbulk="' + key + '"]'); if (!bar) return;
    bar.hidden = !n; $('[data-tbulk-n]', bar).textContent = n;
    var cmp = $('[data-tbulk-cmp]', bar);
    if (n === 2) { cmp.removeAttribute('aria-disabled'); cmp.removeAttribute('data-tip'); } else { cmp.setAttribute('aria-disabled', 'true'); cmp.setAttribute('data-tip', 'Сравнить можно ровно две проверки, сейчас отмечено ' + n); }
  }
  /* общая галочка ставится раньше остальных обработчиков, чтобы проверка формы увидела уже отмеченные пункты */
  document.addEventListener('change', function (e) {
    var t = e.target, g, k;
    if (t.matches('[data-all]')) { var on = t.checked; g = t.closest('fieldset'); pickBoxes(g).forEach(function (c) { if (c.checked !== on) { c.checked = on; c.dispatchEvent(new Event('change', { bubbles: true })); } }); pickSync(g); return; }
    if (t.type === 'checkbox' && (g = t.closest('fieldset')) && $('[data-all]', g)) pickSync(g);
    if (t.matches('[data-tsel-all]')) { k = t.getAttribute('data-tsel-all'); $$('tbody .chk', t.closest('table')).forEach(function (c) { if (!c.closest('tr').hidden) c.checked = t.checked; }); tselSync(k); return; }
    if (t.matches('tbody .chk') && (k = t.closest('table').querySelector('[data-tsel-all]'))) tselSync(k.getAttribute('data-tsel-all'));
  }, true);
  function tbulkClick(t) {
    var b = t.closest('[data-tbulk-cmp], [data-tbulk-dl], [data-tbulk-none]'); if (!b) return false;
    var bar = b.closest('[data-tbulk]'), key = bar.getAttribute('data-tbulk'), all = $('[data-tsel-all="' + key + '"]'), n = +$('[data-tbulk-n]', bar).textContent;
    if (b.matches('[data-tbulk-none]')) { $$('tbody .chk', all.closest('table')).forEach(function (c) { c.checked = false; }); tselSync(key); all.focus(); return true; }
    if (b.matches('[data-tbulk-dl]')) { loadBtn(b, 'Демо: архив из ' + n + ' ' + plural(n, ['отчета', 'отчетов', 'отчетов']) + ' скачан'); return true; }
    toast(n === 2 ? 'Демо: сравнение двух проверок открыто, отличия подсвечены' : 'Отметьте ровно две проверки, чтобы сравнить'); return true;
  }

  /* ── комментарий к инциденту: пустой не уходит, добавленный появляется в хронологии ── */
  function hhmm() { var d = new Date(); return ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2); }
  function cmSubmit(f) {
    var ta = $('textarea', f), v = ta.value.trim(), sb = $('[type="submit"]', f);
    if (!v) { f.classList.add('is-err'); $('.fld__e span', f).textContent = 'Напишите комментарий: пустой в хронологию не добавить'; ta.setAttribute('aria-invalid', 'true'); ta.focus(); return; }
    f.classList.remove('is-err'); ta.removeAttribute('aria-invalid');
    if (sb.getAttribute('aria-busy')) return;
    busy(sb, true);
    setTimeout(function () {
      busy(sb, false);
      var ol = $('ol.tl', f.closest('.card')), li = document.createElement('li');
      li.className = 'is-new'; li.innerHTML = '<span class="tl__tm">' + hhmm() + '</span><div class="tl__b"><b>Вы: «' + esc(v) + '»</b><small>Комментарий, видно команде</small></div>';
      if (ol) { ol.appendChild(li); li.scrollIntoView({ block: 'nearest' }); setTimeout(function () { li.classList.remove('is-new'); }, 5200); }
      if (ta.value.trim() === v) { ta.value = ''; ta.style.height = ''; ta.dispatchEvent(new Event('input', { bubbles: true })); }
      ta.focus(); toast('Комментарий добавлен в хронологию');
    }, 600);
  }
  document.addEventListener('keydown', function (e) {
    var f = e.target.closest && e.target.closest('[data-demo-comment]');
    if (f && e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); f.requestSubmit(); }
  });
  /* ── сохранение карточек: «Сохранено в 14:32», после правки — «Есть несохраненные изменения» ── */
  function saveMark(f, dirty) {
    var sb = $('[type="submit"]', f), st = $('.saved', f); if (!sb) return;
    if (!st) { st = document.createElement('span'); st.className = 'saved'; st.setAttribute('role', 'status'); sb.parentNode.appendChild(st); }
    st.classList.toggle('is-dirty', dirty); f.classList.toggle('is-dirty', dirty);
    var at = f.getAttribute('data-saved-at');
    if (!dirty && !at) { st.remove(); return; } /* правку откатили, а сохранений еще не было: отмечать нечего */
    st.innerHTML = dirty ? svg('alert-triangle') + 'Есть несохраненные изменения' : svg('circle-check') + 'Сохранено в ' + at;
  }
  function saveSubmit(f) {
    var sb = $('[type="submit"]', f); if (!sb || sb.getAttribute('aria-busy')) return;
    busy(sb, true);
    setTimeout(function () { busy(sb, false); toast(f.getAttribute('data-demo-save') || 'Сохранено'); f.setAttribute('data-snap', sheetVals(f)); f.setAttribute('data-saved-at', hhmm()); saveMark(f, false); }, 900);
  }
  document.addEventListener('input', function (e) { var f = e.target.closest && e.target.closest('form[data-demo-save]'); if (f) saveMark(f, sheetVals(f) !== f.getAttribute('data-snap')); });
  document.addEventListener('change', function (e) { var f = e.target.closest && e.target.closest('form[data-demo-save]'); if (f) saveMark(f, sheetVals(f) !== f.getAttribute('data-snap')); });
  document.addEventListener('input', function (e) { var f = e.target.closest && e.target.closest('[data-demo-comment]'); if (f && f.classList.contains('is-err') && e.target.value.trim()) { f.classList.remove('is-err'); e.target.removeAttribute('aria-invalid'); } });

  /* ── подсказки там, где их не хватало: кнопки-иконки и термины в шапках таблиц и плитках ── */
  var GLOSS = {
    'Точка': 'Город, из которого шла проверка. Сбой из одной точки — чаще проблема сети, из нескольких сразу — сайта.',
    'Ответ': 'Время ответа сервера или код ответа: 200 — все хорошо, 4xx — ошибка запроса, 5xx — ошибка сервера.',
    'Допуск': 'Сколько ждем сигнала после срока, прежде чем поднять тревогу.',
    'Вкл.': 'Включено ли правило. Выключенное сохраняется, но не срабатывает.',
    'Охват': 'Сколько страниц обошли из найденных на сайте.',
    'Как похож': 'Насколько домен похож на ваш: замена букв, лишний дефис, другая доменная зона.',
    'Разница': 'Доля снимка, которая отличается от эталона. Выше порога — пришлем оба снимка и отметим, где изменилось.',
    'Ширина': 'Ширина экрана, на которой делаем снимок: компьютер, планшет или телефон.',
    'Важность': 'Насколько срочно реагировать: критичное будит дежурного, низкое приходит в сводку.',
    'От важности': 'Правило срабатывает на события этой важности и выше.',
    'Каждые': 'Как часто запускаем проверку.',
    'Права': 'Что разрешено ключу: только читать данные или еще и менять их.',
    'Попыток': 'Сколько раз отправляли событие: при ошибке повторяем с нарастающей паузой.',
    'LCP': 'Время до появления самого крупного элемента страницы. Хорошо — до 2,5 с.',
    'INP': 'Задержка отклика на нажатие или ввод. Хорошо — до 200 мс.',
    'CLS': 'Насколько сдвигается верстка во время загрузки. Хорошо — до 0,1.',
    'LCP p75': 'Время до появления самого крупного элемента у 75% визитов. Хорошо — до 2,5 с.',
    'CLS p75': 'Сдвиг верстки у 75% визитов. Хорошо — до 0,1.',
    'INP, p75': 'Задержка отклика на нажатие у 75% визитов. Хорошо — до 200 мс.',
    'CLS, p75': 'Сдвиг верстки у 75% визитов. Хорошо — до 0,1.',
    'Время до подтверждения': 'Сколько в среднем проходит от тревоги до ответа «Смотрю» от человека.',
    'Время до решения': 'Сколько в среднем длится сбой: от начала до восстановления.',
    'Молчит': 'Задачи, от которых не пришел сигнал в срок с учетом допуска.',
    'Отчитываются вовремя': 'Задачи, от которых сигнал пришел в срок.',
    'Доля упоминаний': 'В какой доле ответов AI-помощников на ваши вопросы упомянут бренд.',
    'Блокирует покупку': 'Ошибки, из-за которых посетитель не может оформить заказ.',
    'Ошибок 4xx за сутки': 'Запросы к API с ошибкой на стороне клиента: неверный ключ, нет прав, неверные параметры.',
    'Открытых портов': 'Порты, на которых снаружи что-то отвечает. Лишний открытый порт — лишняя дверь для атаки.',
    'Опасных': 'Похожие домены, на которых есть сайт или почта: ими могут воспользоваться мошенники.'
  };
  function hintsMore() {
    $$('button[aria-label]:not([data-tip]), a[aria-label]:not([data-tip])').forEach(function (b) { if (!b.textContent.trim() && !b.closest('.cmdk')) b.setAttribute('data-tip', b.getAttribute('aria-label')); });
    $$('.tbl th, .kpi__l').forEach(function (h) {
      if ($('.qi, input', h) || h.closest('a,button')) return;
      var t = h.textContent.trim(), d = GLOSS[t]; if (!d) return;
      var q = document.createElement('button'); q.type = 'button'; q.className = 'qi'; q.setAttribute('aria-label', 'Что такое «' + t + '»'); q.setAttribute('data-tip', d); q.innerHTML = svg('help');
      if (h.tagName === 'TH') { var w = document.createElement('span'); w.className = 'th-q'; while (h.firstChild) w.appendChild(h.firstChild); w.appendChild(q); h.appendChild(w); }
      else { h.appendChild(document.createTextNode(' ')); h.appendChild(q); }
    });
  }
  /* многострочные поля растут с текстом: в Chromium это делает CSS (field-sizing), в остальных браузерах — здесь */
  if (!(window.CSS && CSS.supports && CSS.supports('field-sizing', 'content'))) {
    var taFit = function (ta) { ta.style.height = 'auto'; ta.style.height = (ta.scrollHeight + 2) + 'px'; };
    document.addEventListener('input', function (e) { if (e.target.matches && e.target.matches('textarea.inp')) taFit(e.target); });
    $$('textarea.inp').forEach(function (ta) { if (ta.offsetParent) taFit(ta); });
  }
  pickInit(); hintsMore();
  $$('form[data-demo-save]').forEach(function (f) { f.setAttribute('data-snap', sheetVals(f)); });
  document.addEventListener('click', function (e) {
    var c = e.target.closest('[data-sel]'); if (!c) return;
    var all = $$('.view[data-v="monitors"] .mr:not([hidden]) [data-sel]');
    if (e.shiftKey && lastSel && all.indexOf(lastSel) >= 0) { var a = all.indexOf(lastSel), z = all.indexOf(c); all.slice(Math.min(a, z), Math.max(a, z) + 1).forEach(function (x) { x.checked = c.checked; }); }
    lastSel = c;
  }, true);
  document.addEventListener('change', function (e) {
    var t = e.target;
    if (t.matches('[data-sel]')) selCount();
    if (t.matches('[data-sel-master]')) { $$('.view[data-v="monitors"] .mr:not([hidden]) [data-sel]').forEach(function (c) { c.checked = t.checked; }); selCount(); }
    if (t.matches('[data-pick]')) pickCount();
    if (t.matches('[data-demo-acct]') && Object.prototype.hasOwnProperty.call(C.states, t.value)) { closePop(false); acct = t.value; applyAcct(); showView(view, prod, true, false, tabQ); if (acct === 'new') tourAuto(); }
    if (t.matches('[data-demo-view]')) { closePop(false); showView(t.value, '', true, false); }
  });
  /* ошибку адреса показываем после правки поля, а не при простом проходе Tab-ом */
  document.addEventListener('focusout', function (e) { if (e.target.matches('[data-url]') && e.target.hasAttribute('data-dirty')) urlCheck(e.target); });
  document.addEventListener('input', function (e) { if (!e.target.matches('[data-url]')) return; e.target.setAttribute('data-dirty', ''); if (e.target.getAttribute('aria-invalid')) urlCheck(e.target); });
  function tourAuto() { var seen; try { seen = localStorage.getItem('cab-tour'); } catch (x) { seen = '1'; /* localStorage недоступен: тур сам не запускается, он есть в «Справке» */ } if (!seen && view === 'overview') setTimeout(tourStart, 300); }
  var flt = $('[data-filter]');
  function monFilter() {
    var q = flt.value.trim().toLowerCase(), fb = $('[data-st-filter] [aria-pressed="true"]'), f = fb ? fb.getAttribute('data-f') : '', tf = $('[data-tag-filter]'), tv = tf ? tf.value : '';
    $$('.view[data-v="monitors"] .mr[data-st]').forEach(function (r) {
      r.hidden = r.hasAttribute('data-out') || !!(q && r.textContent.toLowerCase().indexOf(q) < 0) || !!(f && r.getAttribute('data-st') !== f) || !!(tv && (',' + r.getAttribute('data-tags') + ',').indexOf(',' + tv + ',') < 0);
      var c = r.querySelector('[data-sel]'); if (r.hidden && c) c.checked = false;
    });
    $$('.view[data-v="monitors"] .mg').forEach(function (g) { g.hidden = !$$('.mr[data-st]', g).some(function (r) { return !r.hidden; }); });
    selCount(); /* скрытые фильтром строки не остаются выбранными: массовое действие — только над видимыми */
  }
  if (flt) { flt.addEventListener('input', monFilter); window.cabMonFilter = monFilter; monFilter(); }
  if ($('[data-tag-filter]')) $('[data-tag-filter]').addEventListener('change', monFilter);
  /* теги: новый тег попадает в фильтр и в «Назначить тег», назначение меняет ярлыки у отмеченных мониторов */
  var TAGC = Object.create(null), TSITE = Object.create(null);
  TAGC['критично'] = 'dn'; TAGC['ночь'] = 'ac'; TAGC['магазин'] = 'pr'; TAGC['оплата'] = 'wr';
  TSITE['магазин'] = TSITE['оплата'] = 'shop-romashka.ru';
  /* тег сайта ставится только мониторам этого сайта: адрес монитора — сам сайт или его поддомен */
  function tagFits(r, t) {
    var s = TSITE[t]; if (!s) return true;
    var h = (r.getAttribute('data-mon') || '').split(' — ')[0].split(':')[0].toLowerCase();
    return h === s || h.slice(-(s.length + 1)) === '.' + s;
  }
  function tagRow(r, t, on) {
    var tg = (r.getAttribute('data-tags') || '').split(',').filter(Boolean), at = tg.indexOf(t);
    if (!on && at >= 0) tg.splice(at, 1); else if (on && at < 0) tg.push(t); else return;
    r.setAttribute('data-tags', tg.join(','));
    $('[data-tags-of]', r).innerHTML = tg.map(function (x) { return '<span class="tagc tagc--' + (TAGC[x] || 'pr') + '" data-tag="' + esc(x) + '">' + esc(x) + '</span>'; }).join('');
    r.classList.add('is-new'); setTimeout(function () { r.classList.remove('is-new'); }, 2600);
  }
  /* «Мониторов» в карточке «Теги» — по фактическим ярлыкам в списке */
  function tagCounts() {
    var rows = $$('.view[data-v="monitors"] .mr[data-tags]');
    $$('#tags-card tbody tr').forEach(function (tr) {
      var c = $('.tagc', tr), td = tr.children[2]; if (!c || !td) return;
      var t = c.textContent.trim();
      td.textContent = rows.filter(function (r) { return (',' + r.getAttribute('data-tags') + ',').indexOf(',' + t + ',') >= 0; }).length;
    });
  }
  function tagsetGroups() {
    var ts = $('#sh-tagset select'), tf = $('[data-tag-filter]'); if (!ts || !tf) return;
    ts.innerHTML = ''; $$('optgroup', tf).forEach(function (g) { ts.appendChild(g.cloneNode(true)); });
  }
  tagsetGroups();
  function tagSkipped(t, n) { if (n) toast('«' + t + '» — тег сайта ' + TSITE[t] + ': ' + n + ' ' + plural(n, ['монитору', 'мониторам', 'мониторам']) + ' других сайтов не поставлен'); }
  /* теги: новый тег попадает в фильтр и в «Назначить тег», назначение меняет ярлыки у мониторов */
  function tagAfter(id, o) {
    var skip = 0, t;
    if (id === 'sh-tag' && o.name) {
      t = o.name;
      var tf = $('[data-tag-filter]'), lab = o.site ? 'Сайт ' + o.site : 'Общие, для всех сайтов', g = $$('optgroup', tf).filter(function (x) { return x.label === lab; })[0];
      if (!g) { g = document.createElement('optgroup'); g.label = lab; tf.appendChild(g); }
      var op = document.createElement('option'); op.textContent = t; g.appendChild(op);
      tagsetGroups();
      TAGC[t] = TR.tagc(o.color); if (o.site) TSITE[t] = o.site;
      (o.mons || []).forEach(function (m) {
        var r = $$('.view[data-v="monitors"] .mr[data-mon]').filter(function (x) { return x.getAttribute('data-mon') === m; })[0];
        if (!r) return; if (tagFits(r, t)) tagRow(r, t, true); else skip++;
      });
    }
    if (id === 'sh-tagset' && o.tag) {
      t = o.tag;
      $$('.view[data-v="monitors"] .mr [data-sel]:checked').forEach(function (c) {
        var r = c.closest('.mr');
        if (o.act === 'Снять') tagRow(r, t, false); else if (tagFits(r, t)) tagRow(r, t, true); else skip++;
      });
      monFilter(); /* при фильтре по этому тегу строки, где его сняли, уходят из списка */
    }
    if (t) { tagCounts(); tagSkipped(t, skip); }
  }

  /* поддержка: разговоры, вкладки «Сообщения / enterno.io», состояния карточки */
  function supApp(a, st) { a.setAttribute('data-state', a.hasAttribute('data-nf') && st === 'ok' ? 'none' : st); }
  function supTab(t) {
    var tl = t.closest('[role=tablist]');
    $$('[role=tab]', tl).forEach(function (x) { var on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; document.getElementById(x.getAttribute('aria-controls')).hidden = !on; });
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-sup-c],[data-sup-tab],[data-sup-st],[data-sup-reload],[data-sup-ask]'); if (!t) return;
    if (t.matches('[data-sup-c]')) {
      var id = t.getAttribute('data-sup-c');
      $$('[data-sup-c]').forEach(function (x) { x.setAttribute('aria-current', x === t); });
      $$('[data-sup-conv]').forEach(function (c) { c.hidden = c.getAttribute('data-sup-conv') !== id; });
      var n = $('.cw__n', t); if (n) n.remove();
    } else if (t.matches('[data-sup-tab]')) supTab(t);
    else if (t.matches('[data-sup-st]')) {
      $$('[data-sup-st]').forEach(function (x) { x.setAttribute('aria-pressed', x === t); });
      $$('.sapp').forEach(function (a) { supApp(a, t.getAttribute('data-sup-st')); });
    } else if (t.matches('[data-sup-reload]')) {
      var a = t.closest('.sapp'), tm = $('[data-sup-time]', a); supApp(a, 'load'); if (tm) tm.textContent = 'загружаем…';
      setTimeout(function () { supApp(a, 'ok'); if (tm) tm.textContent = a.hasAttribute('data-nf') ? '' : 'обновлено в ' + hhmm(); }, 800);
    } else if (t.matches('[data-sup-ask]')) {
      var cv = t.closest('[data-sup-conv]'); supTab($('[data-sup-tab]', cv));
      var ta = $('textarea', cv); ta.value = 'Подскажите, пожалуйста, почту, на которую зарегистрирован кабинет enterno.io: так я быстрее найду ваши мониторы.'; ta.focus();
    }
  });
  document.addEventListener('keydown', function (e) {
    var t = e.target.closest && e.target.closest('[data-sup-tab]'); if (!t || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
    var all = $$('[data-sup-tab]', t.closest('[role=tablist]')), i = all.indexOf(t), nx = all[(i + (e.key === 'ArrowRight' ? 1 : all.length - 1)) % all.length];
    e.preventDefault(); supTab(nx); nx.focus();
  });
  function supSend(f) {
    var ta = $('textarea', f), v = ta.value.trim(); if (!v) { ta.focus(); toast('Напишите ответ: пустое сообщение не отправить'); return; }
    var li = document.createElement('li'); li.className = 'cw__m cw__m--me is-new'; li.innerHTML = esc(v) + '<small>Вы, ' + hhmm() + '</small>';
    $('.cw__msgs', f.parentNode).appendChild(li); ta.value = ''; ta.style.height = ''; ta.focus(); toast('Демо: ответ отправлен клиенту');
  }
  document.addEventListener('submit', function (e) {
    var f = e.target; e.preventDefault();
    if (f.matches('[data-sup-send]')) { supSend(f); return; }
    if (f.matches('[data-sheet-form]')) { sheetSubmit(f); return; }
    if (f.matches('[data-demo-add]')) { showView('add', '', true, true); return; }
    if (f.matches('[data-demo-ask]')) { toast('Демо: ответ AI показан ниже как пример'); return; }
    if (f.matches('[data-demo-comment]')) { cmSubmit(f); return; }
    if (f.matches('[data-demo-save]')) { saveSubmit(f); }
  });
  document.addEventListener('keydown', function (e) {
    if (!tour.hidden) return; /* во время тура работают только его клавиши */
    if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K' || e.key === 'л' || e.key === 'Л')) { e.preventDefault(); if (openDlg) dlgClose(); else cmdOpen(); return; }
    var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || !!(e.target.closest && e.target.closest('[role=combobox], .ddp, .dpp')) || e.defaultPrevented;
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
      if (e.defaultPrevented) return;
      if (ddPop) { ddClose(true); e.preventDefault(); return; }
      if (dpPop) { dpClose(true); e.preventDefault(); return; }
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
      var f = $$('input,button,a[href],select,textarea', openDlg).filter(function (x) { return x.offsetParent !== null && !(x.type === 'radio' && !x.checked) && !x.closest('[inert]') && !x.classList.contains('dd-src'); });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  var gKey = 0;
  window.addEventListener('popstate', readUrl);

  pushInit(); evInit(); nvInit(); wgInit(); ibxFilter();
  /* команда: фильтр участников (свой обработчик, общий .seg только переключает кнопки) */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-tm-f] button'); if (!b) return;
    tmApply(b.closest('.card'), b.getAttribute('data-v'), true);
  });
  function tmApply(card, v, say) {
    var n = 0;
    $$('tr[data-tm]', card).forEach(function (r) { var sh = r.getAttribute('data-show'), on = (!sh || sh.split(' ').indexOf(acct) >= 0) && (!v || r.getAttribute('data-tm').split(' ').indexOf(v) >= 0); r.hidden = !on; if (on) n++; });
    $('[data-tm-none]', card).hidden = n > 0;
    if (say) $('[data-tm-live]', card).textContent = n ? 'Показано участников: ' + n : 'Никого по этому фильтру';
    return n;
  }
  /* смена роли в строке: меняется «правит / только смотрит». Пока фокус в строке, она остается на месте (стрелки на списке перебирают роли);
     фильтр пересчитывается, когда фокус ушел из строки */
  function tmActive(card) { var p = $('[data-tm-f] [aria-pressed="true"]', card); return p ? p.getAttribute('data-v') : ''; }
  document.addEventListener('change', function (e) {
    var r = e.target.closest && e.target.closest('tr[data-tm]'); if (!r || e.target.tagName !== 'SELECT') return;
    var ed = ['Администратор', 'Участник'].indexOf(e.target.value) >= 0, t = r.getAttribute('data-tm').split(' ').filter(function (x) { return x !== 'edit' && x !== 'view'; });
    r.setAttribute('data-tm', [ed ? 'edit' : 'view'].concat(t).join(' '));
  });
  document.addEventListener('focusout', function (e) {
    var r = e.target.closest && e.target.closest('tr[data-tm]'); if (!r || r.hidden || (e.relatedTarget && r.contains(e.relatedTarget))) return;
    /* фокус ушел в окно, открытое из этой строки (удалить, доступ): строка остается, фокус вернется в нее; пересчет — когда уйдут из строки после окна */
    if (openDlg || (e.relatedTarget && e.relatedTarget.closest('[role=dialog],[role=alertdialog],dialog'))) { tmPend = r; return; }
    /* мышь нажата: пересчет после клика, иначе страница укоротится под курсором и клик уйдет мимо */
    if (tmPtr) { tmLater = function () { tmLeave(r); }; return; }
    tmLeave(r);
  });
  var tmPtr = false, tmLater = null; /* tmPend — строка, из которой открыли окно: после закрытия пересчитать, если фокус в нее не вернулся */
  document.addEventListener('pointerdown', function () { tmPtr = true; }, true);
  ['pointerup', 'pointercancel'].forEach(function (t) { document.addEventListener(t, function () { tmPtr = false; if (tmLater) { var fn = tmLater; tmLater = null; setTimeout(fn, 0); } }, true); });
  function tmLeave(r) {
    var card = r.closest('.card'), v = tmActive(card);
    if (r.hidden || r.contains(document.activeElement)) return;
    if (r.closest('.view[hidden]')) { tmApply(card, v, false); return; } /* ушли на другой экран (Ctrl+K, переход из окна): фильтр молча, без тоста о чужом экране */
    if ((v === 'edit' || v === 'view') && r.getAttribute('data-tm').split(' ').indexOf(v) < 0) {
      var n = tmApply(card, v, false), who = $('.who b', r).firstChild.textContent, role = $('select', r).value, f = $('[data-tm-f] [aria-pressed="true"]', card).textContent;
      $('[data-tm-live]', card).textContent = who + ': роль «' + role + '», строка скрыта фильтром «' + f + '». Показано участников: ' + n;
      toast(who + ': роль «' + role + '», строка скрыта фильтром «' + f + '»');
    }
  }
  /* сверка ролей: какие колонки показать и только строки, где роли расходятся */
  function rbacSync(box) {
    var card = box.closest('.card'), tb = $('[data-rbac]', card), on = $$('.rbx__r input', box).filter(function (x) { return x.checked; }).map(function (x) { return x.value; }),
      diff = $('[data-rbac-diff]', box).checked, shown = 0, total = 0;
    $$('[data-c]', tb).forEach(function (c) { c.hidden = on.indexOf(c.getAttribute('data-c')) < 0; });
    $$('tr[data-rr]', tb).forEach(function (r) {
      total++;
      var vals = $$('td[data-c]', r).filter(function (c) { return !c.hidden; }).map(function (c) { return c.getAttribute('data-v'); });
      var same = vals.every(function (x) { return x === vals[0]; });
      r.hidden = diff && same; if (!r.hidden) shown++;
    });
    $$('tr[data-rg]', tb).forEach(function (g) { var x = g.nextElementSibling, any = false; while (x && x.hasAttribute('data-rr')) { if (!x.hidden) any = true; x = x.nextElementSibling; } g.hidden = !any; $('th', g).colSpan = on.length + 1; });
    var msg = !on.length ? 'Выберите хотя бы одну роль' : diff ? (on.length < 2 ? 'Для различий выберите две роли или больше' : 'Различий: ' + shown + ' из ' + total) : 'Показаны все ' + total + ' ' + plural(total, ['действие', 'действия', 'действий']);
    $('[data-rbac-n]', box).textContent = msg;
  }
  document.addEventListener('change', function (e) {
    var box = e.target.closest('[data-rbac-ctl]'); if (box) { rbacSync(box); return; }
    var lf = e.target.closest('[data-log-f]'); if (!lf) return;
    var card = lf.closest('.card'), w = $('[data-log-f="w"]', card).value, k = $('[data-log-f="k"]', card).value, n = 0;
    $$('tr[data-lw]', card).forEach(function (r) { var on = (!w || r.getAttribute('data-lw') === w) && (!k || r.getAttribute('data-lk') === k); r.hidden = !on; if (on) n++; });
    $('[data-log-none]', card).hidden = n > 0;
    $('[data-log-live]', card).textContent = n ? 'Показано действий: ' + n : 'Нет действий по этому фильтру';
  });
  buildCmds();
  readUrl();
  hintsInit(); pickCount();
  if (acct === 'new') tourAuto();
  /* ===== элементы форм (16.12): свой список поверх select, календарь, загрузчик картинок, цвет акцента ===== */
  var LANG = document.documentElement.lang || 'ru', DP_TODAY = new Date(2026, 11, 16); /* сегодня в демо — фиксированно */
  function popPlace(p, a, minW) {
    var r = a.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = window.innerHeight;
    if (minW) p.style.minWidth = Math.min(Math.max(r.width, minW), vw - 16) + 'px';
    var below = vh - r.bottom - 12, above = r.top - 12, h = p.offsetHeight, up = h > below && above > below;
    if (h > (up ? above : below)) { p.style.maxHeight = Math.max(160, up ? above : below) + 'px'; h = p.offsetHeight; }
    p.style.left = Math.max(8, Math.min(r.left, vw - p.offsetWidth - 8)) + 'px';
    p.style.top = Math.max(8, up ? r.top - h - 4 : r.bottom + 4) + 'px';
  }
  function fire(el) { el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); }

  /* список: кнопка role=combobox показывает значение, поповер role=listbox; select остается в DOM как источник значения */
  var ddPop = null, ddCur = null, ddK = 0, ddBuf = '', ddBufT = 0;
  function ddName(s) {
    var a = s.getAttribute('aria-label'); if (a) return a;
    var l = s.labels && s.labels[0]; if (!l) return '';
    var t = l.contains(s) ? l.querySelector('.fld__l') : l;
    if (!t) { var c = l.cloneNode(true); $$('.dd, select, [role=combobox], .dd-src', c).forEach(function (x) { x.remove(); }); t = c; }
    return t.textContent.replace('*', '').trim();
  }
  function ddSync1(s) {
    var b = s.dd; if (!b) return;
    var o = s.options[s.selectedIndex];
    b.lastChild.textContent = o ? o.textContent.trim() : ''; b.firstChild.textContent = ddName(s);
    b.disabled = s.disabled; b.hidden = s.hidden;
    ['aria-invalid', 'aria-describedby', 'aria-required'].forEach(function (k) { if (s.hasAttribute(k)) b.setAttribute(k, s.getAttribute(k)); else b.removeAttribute(k); });
  }
  function ddSync(root) { $$('select.dd-src', root).forEach(ddSync1); }
  function ddInit(root) {
    $$('select.sel:not([data-native]):not(.dd-src), .fld select:not([data-native]):not(.dd-src)', root).forEach(function (s) {
      var k = ++ddK, b = document.createElement('button');
      b.type = 'button'; b.className = (s.classList.contains('sel') ? '' : 'sel ') + s.className + ' dd'; b.id = 'dd' + k;
      b.setAttribute('role', 'combobox'); b.setAttribute('aria-haspopup', 'listbox'); b.setAttribute('aria-expanded', 'false');
      b.setAttribute('aria-labelledby', 'dd' + k + 'n dd' + k + 'v');
      b.innerHTML = '<span class="sr-only" id="dd' + k + 'n"></span><span class="dd__v" id="dd' + k + 'v"></span>';
      s.classList.add('dd-src'); s.tabIndex = -1; s.setAttribute('aria-hidden', 'true'); s.dd = b;
      s.parentNode.insertBefore(b, s.nextSibling);
      s.addEventListener('focus', function () { b.focus(); });
      s.addEventListener('change', function () { ddSync1(s); });
      new MutationObserver(function () { ddSync1(s); }).observe(s, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['disabled', 'hidden', 'aria-invalid', 'aria-describedby'] });
      b.addEventListener('click', function () { if (ddCur === s) ddClose(false); else ddOpen(s); });
      b.addEventListener('keydown', function (e) { ddKey(e, s); });
      ddSync1(s);
    });
  }
  function ddItems() { return $$('.ddp__o', ddPop).filter(function (o) { return !o.hidden && o.getAttribute('aria-disabled') !== 'true'; }); }
  function ddAct(o) {
    $$('.ddp__o.is-act', ddPop).forEach(function (x) { x.classList.remove('is-act'); });
    var srch = $('.ddp__s', ddPop);
    if (!o) { ddCur.dd.removeAttribute('aria-activedescendant'); if (srch) srch.removeAttribute('aria-activedescendant'); return; }
    o.classList.add('is-act'); ddCur.dd.setAttribute('aria-activedescendant', o.id); if (srch) srch.setAttribute('aria-activedescendant', o.id);
    o.scrollIntoView({ block: 'nearest' });
  }
  function ddOpen(s, q) {
    ddClose(false); dpClose(false);
    var b = s.dd, n = ddName(s), many = s.options.length > 8, h = '';
    function opt(o) { return '<div class="ddp__o" role="option" id="' + b.id + 'o' + o.index + '" data-i="' + o.index + '" aria-selected="' + (o.index === s.selectedIndex) + '"' + (o.disabled ? ' aria-disabled="true"' : '') + '>' + esc(o.textContent.trim()) + '</div>'; }
    Array.prototype.forEach.call(s.children, function (c, j) {
      if (c.tagName === 'OPTGROUP') h += '<div role="group" aria-labelledby="' + b.id + 'g' + j + '"><div class="ddp__g" role="presentation" id="' + b.id + 'g' + j + '">' + esc(c.label) + '</div>' + $$('option', c).map(opt).join('') + '</div>';
      else if (c.tagName === 'OPTION') h += opt(c);
    });
    var p = document.createElement('div'); p.className = 'ddp' + (matchMedia('(max-width:560px)').matches ? ' ddp--sheet' : '');
    p.innerHTML = '<p class="ddp__h" aria-hidden="true">' + esc(n) + '</p>' + (many ? '<input class="inp ddp__s" type="text" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="true" aria-autocomplete="list">' : '') +
      '<div class="ddp__l" role="listbox" id="' + b.id + 'l">' + h + '</div><p class="ddp__e" hidden>' + 'Ничего не нашлось' + '</p>';
    $('.ddp__l', p).setAttribute('aria-label', n);
    if (p.classList.contains('ddp--sheet')) { ddScr = document.createElement('div'); ddScr.className = 'ddp-scrim'; document.body.appendChild(ddScr); }
    document.body.appendChild(p); ddPop = p; ddCur = s;
    b.setAttribute('aria-expanded', 'true'); b.setAttribute('aria-controls', b.id + 'l');
    p.addEventListener('mousedown', function (e) { if (!e.target.closest('.ddp__s')) e.preventDefault(); });
    p.addEventListener('mousemove', function (e) { var o = e.target.closest('.ddp__o'); if (o && !o.classList.contains('is-act') && o.getAttribute('aria-disabled') !== 'true') ddAct(o); });
    p.addEventListener('click', function (e) { var o = e.target.closest('.ddp__o'); if (o && o.getAttribute('aria-disabled') !== 'true') ddPick(+o.getAttribute('data-i')); });
    var srch = $('.ddp__s', p);
    if (srch) {
      srch.setAttribute('aria-label', 'Найти в списке: ' + n); srch.setAttribute('aria-controls', b.id + 'l');
      srch.addEventListener('input', ddFilter); srch.addEventListener('keydown', function (e) { ddKey(e, s); });
    }
    if (!p.classList.contains('ddp--sheet')) popPlace(p, b, 200);
    ddAct($('.ddp__o[aria-selected="true"]', p) || ddItems()[0]);
    if (srch) { srch.focus(); if (q) { srch.value = q; ddFilter(); } } else if (q) ddType(q);
  }
  function ddFilter() {
    var q = $('.ddp__s', ddPop).value.trim().toLowerCase(), any = false;
    $$('.ddp__o', ddPop).forEach(function (o) { o.hidden = q && o.textContent.toLowerCase().indexOf(q) < 0; if (!o.hidden) any = true; });
    $$('[role="group"]', ddPop).forEach(function (g) { g.hidden = !$$('.ddp__o', g).some(function (o) { return !o.hidden; }); });
    $('.ddp__e', ddPop).hidden = any; ddAct(ddItems()[0]);
  }
  function ddType(ch) {
    var now = Date.now(); ddBuf = (now - ddBufT < 700 ? ddBuf : '') + ch.toLowerCase(); ddBufT = now;
    var it = ddItems(), cur = it.indexOf($('.ddp__o.is-act', ddPop)), one = ddBuf.length === 1;
    for (var i = 0; i < it.length; i++) { var o = it[(cur + (one ? 1 : 0) + i) % it.length]; if (o.textContent.trim().toLowerCase().indexOf(ddBuf) === 0) { ddAct(o); return; } }
  }
  function ddPick(i) {
    var s = ddCur; if (!s) return;
    if (s.selectedIndex !== i) { s.selectedIndex = i; fire(s); }
    ddSync1(s); ddClose(true);
  }
  var ddScr = null;
  function ddClose(focus) {
    if (!ddPop) return;
    var b = ddCur.dd; ddPop.remove(); ddPop = null; ddCur = null;
    if (ddScr) { ddScr.remove(); ddScr = null; }
    b.setAttribute('aria-expanded', 'false'); b.removeAttribute('aria-activedescendant'); b.removeAttribute('aria-controls');
    if (focus) b.focus();
  }
  function ddKey(e, s) {
    var k = e.key, open = ddCur === s, inSrch = e.target.classList.contains('ddp__s');
    if (!open) {
      if (k === 'ArrowDown' || k === 'ArrowUp' || k === 'Enter' || k === ' ') { e.preventDefault(); ddOpen(s); }
      else if (k.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); ddOpen(s, k); }
      return;
    }
    var it = ddItems(), a = $('.ddp__o.is-act', ddPop), i = it.indexOf(a);
    if (k === 'ArrowDown' || k === 'ArrowUp') { e.preventDefault(); ddAct(it[Math.max(0, Math.min(it.length - 1, i + (k === 'ArrowDown' ? 1 : -1)))]); }
    else if (k === 'Home' || k === 'End') { e.preventDefault(); ddAct(it[k === 'Home' ? 0 : it.length - 1]); }
    else if (k === 'PageDown' || k === 'PageUp') { e.preventDefault(); ddAct(it[Math.max(0, Math.min(it.length - 1, i + (k === 'PageDown' ? 8 : -8)))]); }
    else if (k === 'Enter' || (k === ' ' && !inSrch)) { e.preventDefault(); if (a) ddPick(+a.getAttribute('data-i')); else ddClose(true); }
    else if (k === 'Escape') { e.preventDefault(); e.stopPropagation(); ddClose(true); }
    else if (k === 'Tab') ddClose(true);
    else if (!inSrch && k.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); ddType(k); }
  }

  /* поле даты: маска дд.мм.гггг, календарь role=grid, неделя с понедельника (ru) или воскресенья (en) */
  var dpPop = null, dpInp = null, dpFoc = null;
  function two(n) { return (n < 10 ? '0' : '') + n; }
  function dpFmt(d) { return two(d.getDate()) + '.' + two(d.getMonth() + 1) + '.' + d.getFullYear(); }
  function dpSame(a, b) { return a && b && a.getTime() === b.getTime(); }
  function dpMin(inp) { var m = document.getElementById(inp.getAttribute('data-dp-min') || ''); return m ? dmy(m.value.trim()) : null; }
  function dpRange(inp) {
    var m = document.getElementById(inp.getAttribute('data-dp-min') || ''), t = inp.id && document.querySelector('[data-dp-min="' + inp.id + '"]');
    return m ? [dmy(m.value.trim()), dmy(inp.value.trim())] : [dmy(inp.value.trim()), t ? dmy(t.value.trim()) : null];
  }
  function dpOpen(inp) {
    ddClose(false); dpClose(false);
    var sel = dmy(inp.value.trim()), mn = dpMin(inp), btn = $('[data-dp-open]', inp.parentNode), p = document.createElement('div');
    dpInp = inp; dpFoc = sel || (mn && mn > DP_TODAY ? mn : DP_TODAY);
    p.className = 'dpp'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', btn ? btn.getAttribute('aria-label') : 'Календарь');
    p.innerHTML = '<div class="dpp__h"><button type="button" class="dpp__n dpp__n--p" data-dp-m="-1" aria-label="' + 'Предыдущий месяц' + '">' + svg('chevron-down') + '</button><p class="dpp__t" id="dpp-t" aria-live="polite"></p>' +
      '<button type="button" class="dpp__n dpp__n--n" data-dp-m="1" aria-label="' + 'Следующий месяц' + '">' + svg('chevron-down') + '</button></div><table role="grid" aria-labelledby="dpp-t"><thead><tr></tr></thead><tbody></tbody></table>' +
      '<div class="dpp__f"><span>' + 'PageUp и PageDown — месяц, Esc — закрыть' + '</span><button type="button" class="btn btn--ghost btn--sm" data-dp-today>' + 'Сегодня' + '</button></div>';
    document.body.appendChild(p); dpPop = p;
    if (btn) btn.setAttribute('aria-expanded', 'true');
    p.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-dp-m')) { dpShift(+b.getAttribute('data-dp-m'), 'm'); dpDraw(false); }
      else if (b.hasAttribute('data-dp-today')) { dpFoc = DP_TODAY; dpDraw(true); }
      else if (b.classList.contains('dpp__d')) dpPick(b);
    });
    p.addEventListener('keydown', dpKey);
    dpDraw(true); popPlace(p, inp.parentNode);
  }
  function dpShift(n, u) {
    var y = dpFoc.getFullYear(), m = dpFoc.getMonth(), d = dpFoc.getDate();
    if (u === 'd') { dpFoc = new Date(y, m, d + n); return; }
    var t = new Date(y + (u === 'y' ? n : 0), m + (u === 'm' ? n : 0), 1);
    dpFoc = new Date(t.getFullYear(), t.getMonth(), Math.min(d, new Date(t.getFullYear(), t.getMonth() + 1, 0).getDate()));
  }
  function dpDraw(focus) {
    var p = dpPop, y = dpFoc.getFullYear(), m = dpFoc.getMonth(), ws = LANG === 'en' ? 0 : 1, mn = dpMin(dpInp), sel = dmy(dpInp.value.trim()), rg = dpRange(dpInp);
    var fm = new Intl.DateTimeFormat(LANG, { month: 'long' }).format(new Date(y, m, 1)), full = new Intl.DateTimeFormat(LANG, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
    var wl = new Intl.DateTimeFormat(LANG, { weekday: 'long' }), wsh = new Intl.DateTimeFormat(LANG, { weekday: 'short' }), hd = '', bd = '<tr>';
    $('.dpp__t', p).textContent = fm.charAt(0).toUpperCase() + fm.slice(1) + ' ' + y;
    for (var i = 0; i < 7; i++) { var wd = new Date(2026, 11, 13 + i + ws); hd += '<th scope="col" abbr="' + esc(wl.format(wd)) + '">' + esc(wsh.format(wd).replace('.', '')) + '</th>'; }
    var off = (new Date(y, m, 1).getDay() - ws + 7) % 7, dim = new Date(y, m + 1, 0).getDate(), c = 0;
    for (i = 0; i < off; i++, c++) bd += '<td role="gridcell"></td>';
    for (var d = 1; d <= dim; d++, c++) {
      if (c && c % 7 === 0) bd += '</tr><tr>';
      var dt = new Date(y, m, d), on = dpSame(dt, sel), inr = rg[0] && rg[1] && dt >= rg[0] && dt <= rg[1];
      bd += '<td role="gridcell"' + (on ? ' aria-selected="true"' : '') + (on ? '' : (dpSame(dt, rg[0]) || dpSame(dt, rg[1])) ? ' class="is-end"' : inr ? ' class="is-rng"' : '') + '><button type="button" class="dpp__d" tabindex="' + (dpSame(dt, dpFoc) ? 0 : -1) + '" data-t="' + dt.getTime() + '" aria-label="' + esc(full.format(dt)) + '"' +
        (dpSame(dt, DP_TODAY) ? ' aria-current="date"' : '') + (mn && dt < mn ? ' aria-disabled="true"' : '') + '>' + d + '</button></td>';
    }
    for (; c % 7; c++) bd += '<td role="gridcell"></td>';
    $('thead tr', p).innerHTML = hd; $('tbody', p).innerHTML = bd + '</tr>';
    if (focus) $('.dpp__d[tabindex="0"]', p).focus();
  }
  function dpPick(b) {
    if (b.getAttribute('aria-disabled') === 'true') return;
    var inp = dpInp; inp.value = dpFmt(new Date(+b.getAttribute('data-t'))); fire(inp); dpClose(false); inp.focus();
  }
  function dpKey(e) {
    var k = e.key, day = e.target.classList.contains('dpp__d');
    if (k === 'Escape') { e.preventDefault(); e.stopPropagation(); dpClose(true); return; }
    if (k === 'Tab') {
      var f = $$('.dpp__n, .dpp__d[tabindex="0"], [data-dp-today]', dpPop), i = f.indexOf(document.activeElement);
      e.preventDefault(); f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus(); return;
    }
    if (!day) return;
    var mv = { ArrowLeft: [-1, 'd'], ArrowRight: [1, 'd'], ArrowUp: [-7, 'd'], ArrowDown: [7, 'd'], PageUp: [-1, e.shiftKey ? 'y' : 'm'], PageDown: [1, e.shiftKey ? 'y' : 'm'] }[k];
    if (k === 'Home' || k === 'End') { var wd = (dpFoc.getDay() - (LANG === 'en' ? 0 : 1) + 7) % 7; mv = [k === 'Home' ? -wd : 6 - wd, 'd']; }
    if (mv) { e.preventDefault(); dpShift(mv[0], mv[1]); dpDraw(true); return; }
    if (k === 'Enter' || k === ' ') { e.preventDefault(); dpPick(e.target); }
  }
  function dpClose(focus) {
    if (!dpPop) return;
    var b = $('[data-dp-open]', dpInp.parentNode); dpPop.remove(); dpPop = null;
    if (b) { b.setAttribute('aria-expanded', 'false'); if (focus) b.focus(); }
  }
  /* маска: только цифры, точки ставятся сами; стирание не трогаем */
  document.addEventListener('input', function (e) {
    var t = e.target; if (!t.hasAttribute || !t.hasAttribute('data-dp') || (e.inputType || '').indexOf('delete') === 0 || t.selectionStart !== t.value.length) return;
    var d = t.value.replace(/\D/g, '').slice(0, 8), v = d.slice(0, 2) + (d.length > 2 ? '.' + d.slice(2, 4) : '') + (d.length > 4 ? '.' + d.slice(4) : '');
    if (v !== t.value) t.value = v;
    if (dpPop && dpInp === t) { var x = dmy(v); if (x) dpFoc = x; dpDraw(false); }
  }, true);
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-dp-open]'); if (!b) return;
    var inp = $('[data-dp]', b.parentNode); if (dpPop && dpInp === inp) dpClose(true); else dpOpen(inp);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown' && e.altKey && e.target.hasAttribute && e.target.hasAttribute('data-dp')) { e.preventDefault(); dpOpen(e.target); }
  });
  /* поповеры закрываются по клику вне, при прокрутке и смене размера окна */
  document.addEventListener('mousedown', function (e) {
    var t = e.target;
    if (ddScr && t === ddScr) { e.preventDefault(); ddClose(true); return; }
    if (ddPop && !ddPop.contains(t) && !ddCur.dd.contains(t)) ddClose(false);
    if (dpPop && !dpPop.contains(t) && !(t.closest && t.closest('[data-dp-open]') && $('[data-dp]', t.closest('.dp')) === dpInp)) dpClose(false);
  }, true);
  window.addEventListener('scroll', function (e) {
    if (ddPop && !ddPop.contains(e.target)) ddClose(false);
    if (dpPop && !dpPop.contains(e.target)) dpClose(false);
  }, true);
  window.addEventListener('resize', function () { ddClose(false); dpClose(false); });
  document.addEventListener('reset', function (e) { setTimeout(function () { ddSync(e.target); $$('[data-cpick]', e.target).forEach(function (fs) { fs.cpReset(); }); }, 0); }, true);

  /* загрузчик картинки: проверка типа и размера, превью через URL.createObjectURL, в сеть ничего не уходит */
  function kb(n) { return n < 1048576 ? Math.max(1, Math.round(n / 1024)) + ' ' + 'КБ' : (n / 1048576).toLocaleString(LANG, { maximumFractionDigits: 1 }) + ' ' + 'МБ'; }
  function upInit(u) {
    var inp = $('input[type=file]', u), z = $('[data-up-zone]', u), fb = $('[data-up-file]', u), er = $('[data-up-err]', u), kind = u.getAttribute('data-up'),
      max = +u.getAttribute('data-max') * 1024, ext = u.getAttribute('data-ext').split(','), url = '';
    er.id = inp.id + '-e';
    function err(m) {
      er.textContent = m; er.hidden = !m; u.classList.toggle('is-err', !!m);
      $$('[data-up-pick]', u).forEach(function (b) { var d = (b.getAttribute('aria-describedby') || '').replace(' ' + er.id, ''); b.setAttribute('aria-describedby', m ? d + ' ' + er.id : d); });
    }
    function show(f) {
      if (url) URL.revokeObjectURL(url);
      url = URL.createObjectURL(f);
      var pv = kind === 'ava' ? '<span class="up__pv up__pv--ava"><img alt=""></span>' :
        '<span class="up__pvs"><span class="up__pw"><span class="up__pv up__pv--light"><img alt=""></span>' + 'Светлая' + '</span><span class="up__pw"><span class="up__pv up__pv--dark"><img alt=""></span>' + 'Темная' + '</span></span>';
      fb.innerHTML = pv + '<span class="up__m"><b>' + esc(f.name) + '</b><span>' + kb(f.size) + '</span></span><span class="up__a"><button type="button" class="btn btn--sec btn--sm" data-up-pick>' + 'Заменить' + '</button><button type="button" class="btn btn--ghost btn--sm" data-up-del>' + 'Удалить' + '</button></span>';
      $$('img', fb).forEach(function (i) { i.src = url; });
      $('[data-up-pick]', fb).setAttribute('aria-describedby', u.querySelector('.fld__l').id);
      z.hidden = true; fb.hidden = false; $('[data-up-pick]', fb).focus();
    }
    function take(f) {
      if (!f) return;
      var e = (f.name.split('.').pop() || '').toLowerCase(), hm = u.getAttribute('data-human');
      if (ext.indexOf(e) < 0) { err('Файл «' + f.name + '» не подходит: нужен ' + hm + '. Сохраните картинку в одном из этих форматов и выберите снова'); return; }
      if (f.size > max) { err('Файл весит ' + kb(f.size) + ', а можно до ' + kb(max) + '. Уменьшите или сожмите картинку и выберите снова'); return; }
      if (kind !== 'fav' || e === 'ico') { err(''); show(f); return; }
      var im = new Image(), t = URL.createObjectURL(f);
      im.onload = function () {
        URL.revokeObjectURL(t); var w = im.naturalWidth, h = im.naturalHeight;
        if (w && h && w !== h) err('Фавикон должен быть квадратным, а этот ' + w + '×' + h + ' пикселей. Обрежьте его до квадрата, например 64×64');
        else { err(''); show(f); }
      };
      im.onerror = function () { URL.revokeObjectURL(t); err('Не удалось открыть картинку. Проверьте файл и выберите снова'); };
      im.src = t;
    }
    u.addEventListener('click', function (e) {
      if (e.target.closest('[data-up-pick]')) inp.click();
      else if (e.target.closest('[data-up-del]')) { if (url) URL.revokeObjectURL(url); url = ''; inp.value = ''; fb.hidden = true; fb.innerHTML = ''; z.hidden = false; err(''); $('[data-up-pick]', z).focus(); }
    });
    inp.addEventListener('change', function () { take(inp.files[0]); });
    ['dragenter', 'dragover'].forEach(function (n) { u.addEventListener(n, function (e) { e.preventDefault(); u.classList.add('is-over'); }); });
    u.addEventListener('dragleave', function (e) { if (!u.contains(e.relatedTarget)) u.classList.remove('is-over'); });
    u.addEventListener('drop', function (e) { e.preventDefault(); u.classList.remove('is-over'); take(e.dataTransfer && e.dataTransfer.files[0]); });
  }

  /* цвет акцента: образцы, свой HEX, системная палитра, превью и контраст с белым текстом */
  function lum(h) { var c = [1, 3, 5].map(function (i) { var x = parseInt(h.substr(i, 2), 16) / 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; }
  function cpInit(fs) {
    var hex = $('[data-cpick-hex]', fs), nat = $('[data-cpick-nat]', fs), er = $('[data-cpick-err]', fs), out = $('[data-cpick-c]', fs);
    function bad(m) { er.textContent = m; er.hidden = !m; if (m) hex.setAttribute('aria-invalid', 'true'); else hex.removeAttribute('aria-invalid'); }
    function apply(h, from, quiet) {
      h = h.toLowerCase(); fs.style.setProperty('--cpv', h);
      if (from !== 'hex') hex.value = h;
      if (from !== 'nat') nat.value = h;
      $$('input[type=radio]', fs).forEach(function (r) { r.checked = r.value === h; });
      var r = 1.05 / (lum(h) + 0.05), rs = r.toLocaleString(LANG, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
      if (quiet) out.removeAttribute('aria-live'); else out.setAttribute('aria-live', 'polite');
      out.textContent = r >= 4.5 ? 'Контраст с белым текстом ' + rs + ':1 — хорошо' : 'Контраст с белым текстом ' + rs + ':1 — мало, нужно от 4,5:1. Белые надписи будут читаться плохо: возьмите цвет темнее';
      out.classList.toggle('is-bad', r < 4.5);
    }
    function hexOk(v) { v = v.trim(); if (v.charAt(0) !== '#') v = '#' + v; return /^#[0-9a-f]{6}$/i.test(v) ? v : ''; }
    fs.addEventListener('change', function (e) { if (e.target.type === 'radio') { bad(''); apply(e.target.value, 'radio'); } });
    nat.addEventListener('input', function () { bad(''); apply(nat.value, 'nat', true); });
    nat.addEventListener('change', function () { apply(nat.value, 'nat'); });
    hex.addEventListener('input', function () { var v = hexOk(hex.value); if (v) { bad(''); apply(v, 'hex'); } });
    hex.addEventListener('blur', function () { bad(hexOk(hex.value) ? '' : 'Цвет в формате HEX: решетка и 6 знаков 0–9 или a–f, например #1565c0'); });
    fs.cpReset = function () { bad(''); apply(hex.defaultValue, ''); };
    apply(hex.value, '');
  }

  /* «Свой период» в отчетах: два поля даты появляются только при этом выборе */
  $$('[data-period-own]').forEach(function (b) {
    var box = document.getElementById(b.getAttribute('aria-controls'));
    b.parentNode.addEventListener('click', function (e) {
      if (!e.target.closest('button')) return;
      setTimeout(function () { var on = b.getAttribute('aria-pressed') === 'true'; box.hidden = !on; if (on && e.target.closest('[data-period-own]')) $('[data-dp]', box).focus(); }, 0);
    });
  });
  var DEMO_TODAY = new Date(2026, 11, 16);
  document.addEventListener('input', function (e) {
    var box = e.target.closest && e.target.closest('[data-period-box]'); if (!box || !e.target.hasAttribute('data-dp')) return;
    e.target.removeAttribute('aria-invalid'); if (!$$('[data-dp][aria-invalid]', box).length) $('[data-period-err]', box).hidden = true;
  });
  document.addEventListener('click', function (e) {
    var g = e.target.closest('[data-period-go]'); if (!g) return;
    var box = g.closest('[data-period-box]'), f = $$('[data-dp]', box), er = $('[data-period-err]', box);
    var a = dmy(f[0].value.trim()), z = dmy(f[1].value.trim()), m = '', badI = [];
    if (!a || !z) { m = 'Дата в виде дд.мм.гггг, например 28.12.2026'; badI = [!a, !z]; }
    else if (z < a) { m = 'Конец периода раньше начала: проверьте даты'; badI = [false, true]; }
    else if (z > DEMO_TODAY) { m = 'Конец периода позже сегодняшнего дня: данных еще нет'; badI = [false, true]; }
    f.forEach(function (x, i) { if (badI[i]) x.setAttribute('aria-invalid', 'true'); else x.removeAttribute('aria-invalid'); });
    er.textContent = m; er.hidden = !m;
    if (m) { e.stopImmediatePropagation(); e.preventDefault(); (f.filter(function (x) { return x.hasAttribute('aria-invalid'); })[0] || f[0]).focus(); }
  }, true);
  ddInit(document); $$('[data-up]').forEach(upInit); $$('[data-cpick]').forEach(cpInit);
})();
