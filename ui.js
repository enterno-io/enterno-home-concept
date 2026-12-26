/* Элементы форм как в кабинете enterno.io (перенос из cab.js): списки, календарь; ползунки и выбор файла в той же системе.
   Исходное поле остается в разметке как источник значения, без скрипта видно его же. */
(function () {
  'use strict';
  var $ = function (q, r) { return (r || document).querySelector(q); }, $$ = function (q, r) { return Array.prototype.slice.call((r || document).querySelectorAll(q)); };
  var T = document.documentElement.lang === 'en' ? { ph: 'Search', none: 'Nothing found', prev: 'Previous month', next: 'Next month', keys: 'PageUp and PageDown: month, Esc: close', today: 'Today', cal: 'Calendar', pick: 'Choose a date in the calendar: ', ph_d: 'uf-s.mm.yyyy', ph_t: 'hh:mm', time: ', time', bad: 'Enter the date as uf-s.mm.yyyy', badt: 'Enter the date as uf-s.mm.yyyy and the time as hh:mm', file: 'Choose a file', nof: 'No file chosen', find: 'Search the list: ' } : { ph: 'Найти', none: 'Ничего не нашлось', prev: 'Предыдущий месяц', next: 'Следующий месяц', keys: 'PageUp и PageDown — месяц, Esc — закрыть', today: 'Сегодня', cal: 'Календарь', pick: 'Выбрать дату в календаре: ', ph_d: 'дд.мм.гггг', ph_t: 'чч:мм', time: ', время', bad: 'Введите дату в виде дд.мм.гггг', badt: 'Введите дату в виде дд.мм.гггг и время в виде чч:мм', file: 'Выбрать файл', nof: 'Файл не выбран', find: 'Найти в списке: ' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  /* значение могут поменять из скрипта: событий у поля при этом нет */
  function watch(el, keys, cb) {
    keys.forEach(function (k) {
      var d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), k);
      Object.defineProperty(el, k, { configurable: true, get: function () { return d.get.call(el); }, set: function (v) { d.set.call(el, v); cb(); } });
    });
  }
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
    if (!t) { var c = l.cloneNode(true); $$('.uf-s, select, [role=combobox], .uf-src', c).forEach(function (x) { x.remove(); }); t = c; }
    return t.textContent.replace('*', '').trim();
  }
  function ddSync1(s) {
    var b = s.dd; if (!b) return;
    var o = s.options[s.selectedIndex];
    b.lastChild.textContent = o ? o.textContent.trim() : ''; b.firstChild.textContent = ddName(s);
    b.disabled = s.disabled; b.hidden = s.hidden;
    ['aria-invalid', 'aria-describedby', 'aria-required'].forEach(function (k) { if (s.hasAttribute(k)) b.setAttribute(k, s.getAttribute(k)); else b.removeAttribute(k); });
  }
  function ddSync(root) { $$('select.uf-src', root).forEach(ddSync1); }
  function ddInit(root) {
    $$('main select:not([data-native]):not(.uf-src)', root).forEach(function (s) {
      var k = ++ddK, b = document.createElement('button');
      b.type = 'button'; b.className = (s.className + ' uf-s').trim(); b.id = 'dd' + k;
      b.setAttribute('role', 'combobox'); b.setAttribute('aria-haspopup', 'listbox'); b.setAttribute('aria-expanded', 'false');
      b.setAttribute('aria-labelledby', 'dd' + k + 'n uf-s' + k + 'v');
      b.innerHTML = '<span class="sr-only" id="uf-s' + k + 'n"></span><span class="uf-s__v" id="uf-s' + k + 'v"></span>';
      s.classList.add('uf-src'); s.tabIndex = -1; s.setAttribute('aria-hidden', 'true'); s.dd = b;
      s.parentNode.insertBefore(b, s.nextSibling);
      s.addEventListener('focus', function () { b.focus(); });
      s.addEventListener('change', function () { ddSync1(s); });
      new MutationObserver(function () { ddSync1(s); }).observe(s, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['disabled', 'hidden', 'aria-invalid', 'aria-describedby'] });
      b.addEventListener('click', function () { if (ddCur === s) ddClose(false); else ddOpen(s); });
      b.addEventListener('keydown', function (e) { ddKey(e, s); });
      watch(s, ['value', 'selectedIndex'], function () { ddSync1(s); });
      if (s.form) s.form.addEventListener('reset', function () { setTimeout(function () { ddSync1(s); }); });
      ddSync1(s);
    });
  }
  function ddItems() { return $$('.uf-l__o', ddPop).filter(function (o) { return !o.hidden && o.getAttribute('aria-disabled') !== 'true'; }); }
  function ddAct(o) {
    $$('.uf-l__o.is-act', ddPop).forEach(function (x) { x.classList.remove('is-act'); });
    var srch = $('.uf-l__s', ddPop);
    if (!o) { ddCur.dd.removeAttribute('aria-activedescendant'); if (srch) srch.removeAttribute('aria-activedescendant'); return; }
    o.classList.add('is-act'); ddCur.dd.setAttribute('aria-activedescendant', o.id); if (srch) srch.setAttribute('aria-activedescendant', o.id);
    o.scrollIntoView({ block: 'nearest' });
  }
  function ddOpen(s, q) {
    ddClose(false);
    var b = s.dd, n = ddName(s), many = s.options.length > 8, h = '';
    function opt(o) { return '<div class="uf-l__o" role="option" id="' + b.id + 'o' + o.index + '" data-i="' + o.index + '" aria-selected="' + (o.index === s.selectedIndex) + '"' + (o.disabled ? ' aria-disabled="true"' : '') + '>' + esc(o.textContent.trim()) + '</div>'; }
    Array.prototype.forEach.call(s.children, function (c, j) {
      if (c.tagName === 'OPTGROUP') h += '<div role="group" aria-labelledby="' + b.id + 'g' + j + '"><div class="uf-l__g" role="presentation" id="' + b.id + 'g' + j + '">' + esc(c.label) + '</div>' + $$('option', c).map(opt).join('') + '</div>';
      else if (c.tagName === 'OPTION') h += opt(c);
    });
    var p = document.createElement('div'); p.className = 'uf-l' + (matchMedia('(max-width:560px)').matches ? ' uf-l--sheet' : '');
    p.innerHTML = '<p class="uf-l__h" aria-hidden="true">' + esc(n) + '</p>' + (many ? '<input class="inp uf-l__s" type="text" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="true" aria-autocomplete="list">' : '') +
      '<div class="uf-l__l" role="listbox" id="' + b.id + 'l">' + h + '</div><p class="uf-l__e" role="status"></p>';
    $('.uf-l__l', p).setAttribute('aria-label', n);
    if (p.classList.contains('uf-l--sheet')) { ddScr = document.createElement('div'); ddScr.className = 'uf-l-scrim'; document.body.appendChild(ddScr); document.documentElement.classList.add('uf-lock'); }
    document.body.appendChild(p); ddPop = p; ddCur = s;
    b.setAttribute('aria-expanded', 'true'); b.setAttribute('aria-controls', b.id + 'l');
    p.addEventListener('mousedown', function (e) { if (!e.target.closest('.uf-l__s')) e.preventDefault(); });
    p.addEventListener('mousemove', function (e) { var o = e.target.closest('.uf-l__o'); if (o && !o.classList.contains('is-act') && o.getAttribute('aria-disabled') !== 'true') ddAct(o); });
    p.addEventListener('click', function (e) { var o = e.target.closest('.uf-l__o'); if (o && o.getAttribute('aria-disabled') !== 'true') ddPick(+o.getAttribute('data-i')); });
    var srch = $('.uf-l__s', p);
    if (srch) {
      srch.placeholder = T.ph; srch.setAttribute('aria-label', T.find + n); srch.setAttribute('aria-controls', b.id + 'l');
      srch.addEventListener('input', ddFilter); srch.addEventListener('keydown', function (e) { ddKey(e, s); });
    }
    if (!p.classList.contains('uf-l--sheet')) popPlace(p, b, 200);
    ddAct($('.uf-l__o[aria-selected="true"]', p) || ddItems()[0]);
    if (srch) { srch.focus(); if (q) { srch.value = q; ddFilter(); } } else if (q) ddType(q);
  }
  function ddFilter() {
    var q = $('.uf-l__s', ddPop).value.trim().toLowerCase(), any = false;
    $$('.uf-l__o', ddPop).forEach(function (o) { o.hidden = q && o.textContent.toLowerCase().indexOf(q) < 0; if (!o.hidden) any = true; });
    $$('[role="group"]', ddPop).forEach(function (g) { g.hidden = !$$('.uf-l__o', g).some(function (o) { return !o.hidden; }); });
    $('.uf-l__e', ddPop).textContent = any ? '' : T.none; ddAct(ddItems()[0]);
  }
  function ddType(ch) {
    var now = Date.now(); ddBuf = (now - ddBufT < 700 ? ddBuf : '') + ch.toLowerCase(); ddBufT = now;
    var it = ddItems(), cur = it.indexOf($('.uf-l__o.is-act', ddPop)), one = ddBuf.length === 1;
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
    if (ddScr) { ddScr.remove(); ddScr = null; document.documentElement.classList.remove('uf-lock'); }
    b.setAttribute('aria-expanded', 'false'); b.removeAttribute('aria-activedescendant'); b.removeAttribute('aria-controls');
    if (focus) b.focus();
  }
  function ddKey(e, s) {
    var k = e.key, open = ddCur === s, inSrch = e.target.classList.contains('uf-l__s');
    if (!open) {
      if (k === 'ArrowDown' || k === 'ArrowUp' || k === 'Enter' || k === ' ') { e.preventDefault(); ddOpen(s); }
      else if (k.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); ddOpen(s, k); }
      return;
    }
    var it = ddItems(), a = $('.uf-l__o.is-act', ddPop), i = it.indexOf(a);
    if (k === 'ArrowDown' || k === 'ArrowUp') { e.preventDefault(); ddAct(it[Math.max(0, Math.min(it.length - 1, i + (k === 'ArrowDown' ? 1 : -1)))]); }
    else if (k === 'Home' || k === 'End') { e.preventDefault(); ddAct(it[k === 'Home' ? 0 : it.length - 1]); }
    else if (k === 'PageDown' || k === 'PageUp') { e.preventDefault(); ddAct(it[Math.max(0, Math.min(it.length - 1, i + (k === 'PageDown' ? 8 : -8)))]); }
    else if (k === 'Enter' || (k === ' ' && !inSrch)) { e.preventDefault(); if (a) ddPick(+a.getAttribute('data-i')); else ddClose(true); }
    else if (k === 'Escape') { e.preventDefault(); e.stopPropagation(); ddClose(true); }
    else if (k === 'Tab') ddClose(true);
    else if (!inSrch && k.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); ddType(k); }
  }

  var LANG = document.documentElement.lang || 'ru', DP_TODAY = new Date(); DP_TODAY.setHours(0, 0, 0, 0);
  var CHEV = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
  var CAL = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 2v4M16 2v4M3 10h18"/><rect x="3" y="4" width="18" height="18" rx="2"/></svg>';
  function dmy(v) { var d = /^(\d{2})\.(\d{2})\.(\d{4})$/.exec(v || ''); if (!d) return null; var t = new Date(+d[3], d[2] - 1, +d[1]); return t.getDate() === +d[1] && t.getMonth() === d[2] - 1 ? t : null; }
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
    p.className = 'uf-c'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', btn ? btn.getAttribute('aria-label') : T.cal);
    p.innerHTML = '<div class="uf-c__h"><button type="button" class="uf-c__n uf-c__n--p" data-dp-m="-1" aria-label="' + T.prev + '">' + CHEV + '</button><p class="uf-c__t" id="uf-c-t" aria-live="polite"></p>' +
      '<button type="button" class="uf-c__n uf-c__n--n" data-dp-m="1" aria-label="' + T.next + '">' + CHEV + '</button></div><table role="grid" aria-labelledby="uf-c-t"><thead><tr></tr></thead><tbody></tbody></table>' +
      '<div class="uf-c__f"><span>' + T.keys + '</span><button type="button" class="uf-c__td" data-dp-today>' + T.today + '</button></div>';
    document.body.appendChild(p); dpPop = p;
    if (btn) btn.setAttribute('aria-expanded', 'true');
    p.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-dp-m')) { dpShift(+b.getAttribute('data-dp-m'), 'm'); dpDraw(false); }
      else if (b.hasAttribute('data-dp-today')) { dpFoc = DP_TODAY; dpDraw(true); }
      else if (b.classList.contains('uf-c__d')) dpPick(b);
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
    $('.uf-c__t', p).textContent = fm.charAt(0).toUpperCase() + fm.slice(1) + ' ' + y;
    for (var i = 0; i < 7; i++) { var wd = new Date(2026, 11, 13 + i + ws); hd += '<th scope="col" abbr="' + esc(wl.format(wd)) + '">' + esc(wsh.format(wd).replace('.', '')) + '</th>'; }
    var off = (new Date(y, m, 1).getDay() - ws + 7) % 7, dim = new Date(y, m + 1, 0).getDate(), c = 0;
    for (i = 0; i < off; i++, c++) bd += '<td role="gridcell"></td>';
    for (var d = 1; d <= dim; d++, c++) {
      if (c && c % 7 === 0) bd += '</tr><tr>';
      var dt = new Date(y, m, d), on = dpSame(dt, sel), inr = rg[0] && rg[1] && dt >= rg[0] && dt <= rg[1];
      bd += '<td role="gridcell"' + (on ? ' aria-selected="true"' : '') + (on ? '' : (dpSame(dt, rg[0]) || dpSame(dt, rg[1])) ? ' class="is-end"' : inr ? ' class="is-rng"' : '') + '><button type="button" class="uf-c__d" tabindex="' + (dpSame(dt, dpFoc) ? 0 : -1) + '" data-t="' + dt.getTime() + '" aria-label="' + esc(full.format(dt)) + '"' +
        (dpSame(dt, DP_TODAY) ? ' aria-current="date"' : '') + (mn && dt < mn ? ' aria-disabled="true"' : '') + '>' + d + '</button></td>';
    }
    for (; c % 7; c++) bd += '<td role="gridcell"></td>';
    $('thead tr', p).innerHTML = hd; $('tbody', p).innerHTML = bd + '</tr>';
    if (focus) $('.uf-c__d[tabindex="0"]', p).focus();
  }
  function dpPick(b) {
    if (b.getAttribute('aria-disabled') === 'true') return;
    var inp = dpInp; inp.value = dpFmt(new Date(+b.getAttribute('data-t'))); fire(inp); dpClose(false); inp.focus();
  }
  function dpKey(e) {
    var k = e.key, day = e.target.classList.contains('uf-c__d');
    if (k === 'Escape') { e.preventDefault(); e.stopPropagation(); dpClose(true); return; }
    if (k === 'Tab') {
      var f = $$('.uf-c__n, .uf-c__d[tabindex="0"], [data-dp-today]', dpPop), i = f.indexOf(document.activeElement);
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

  function mask(v, at, sep) { var d = v.replace(/\D/g, '').slice(0, at[at.length - 1]), o = '', p = 0; at.forEach(function (n) { if (d.length > p) o += (p ? sep : '') + d.slice(p, n); p = n; }); return o; }
  function hide(el, to) { el.classList.add('uf-src'); el.tabIndex = -1; el.setAttribute('aria-hidden', 'true'); el.addEventListener('focus', function () { to.focus(); }); }
  /* дата и время: видимые поля с маской и календарем, исходное поле хранит значение в виде гггг-мм-ддTчч:мм */
  $$('main input[type="date"], main input[type="datetime-local"]').forEach(function (s) {
    var tm = s.type !== 'date', raw = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value'), lb = s.labels && s.labels[0], name = lb ? lb.textContent.trim() : s.getAttribute('aria-label') || T.cal, id = s.id + '-d';
    var w = document.createElement('span'); w.className = 'uf-w';
    w.innerHTML = '<span class="uf-d"><input type="text" id="' + id + '" data-dp inputmode="numeric" maxlength="10" autocomplete="off" spellcheck="false" placeholder="' + T.ph_d + '"><button type="button" class="uf-d__b" data-dp-open aria-haspopup="dialog" aria-expanded="false" aria-label="' + esc(T.pick + name) + '">' + CAL + '</button></span>' +
      (tm ? '<input type="text" class="uf-d__tm" inputmode="numeric" maxlength="5" autocomplete="off" spellcheck="false" placeholder="' + T.ph_t + '" aria-label="' + esc(name + T.time) + '">' : '') + '<small class="uf-d__e" id="' + id + 'e" role="status"></small>';
    s.parentNode.insertBefore(w, s.nextSibling);
    var d = $('[data-dp]', w), t = $('.uf-d__tm', w), er = $('.uf-d__e', w), all = t ? [d, t] : [d];
    if (lb) lb.htmlFor = id;
    all.forEach(function (x) { x.setAttribute('aria-describedby', ((s.getAttribute('aria-describedby') || '') + ' ' + id + 'e').trim()); });
    hide(s, d);
    function good() { return !!dmy(d.value) && (!t || /^([01]\d|2[0-3]):[0-5]\d$/.test(t.value)); }
    function flag(own) { all.forEach(function (x) { x.setAttribute('aria-invalid', String(own || s.getAttribute('aria-invalid') === 'true')); }); }
    function show() { var v = raw.get.call(s), m = /^(\d{4})-(\d\d)-(\d\d)(?:T(\d\d:\d\d))?/.exec(v); d.value = m ? m[3] + '.' + m[2] + '.' + m[1] : ''; if (t) t.value = m && m[4] || ''; er.textContent = ''; flag(false); }
    function push(last) {
      if (t && last && dmy(d.value) && !t.value) t.value = '10:00';
      var ok = good(), x = d.value.split('.'), empty = !d.value && (!t || !t.value);
      raw.set.call(s, ok ? x[2] + '-' + x[1] + '-' + x[0] + (t ? 'T' + t.value : '') : '');
      var bad = !ok && !empty && last; er.textContent = bad ? (t ? T.badt : T.bad) : '';
      fire(s); flag(bad);
    }
    all.forEach(function (x) {
      x.addEventListener('input', function (e) {
        e.stopPropagation();
        if ((e.inputType || '').indexOf('delete') !== 0 && x.selectionStart === x.value.length) { var v = x === t ? mask(x.value, [2, 4], ':') : mask(x.value, [2, 4, 8], '.'); if (v !== x.value) x.value = v; }
        if (x === d && dpPop && dpInp === d) { var y = dmy(d.value); if (y) dpFoc = y; dpDraw(false); }
        push(false);
      });
      x.addEventListener('change', function (e) { e.stopPropagation(); push(true); });
    });
    d.addEventListener('keydown', function (e) { if (e.key === 'ArrowDown' && e.altKey) { e.preventDefault(); dpOpen(d); } });
    $('[data-dp-open]', w).addEventListener('click', function () { if (dpPop && dpInp === d) dpClose(true); else dpOpen(d); });
    watch(s, ['value'], show); new MutationObserver(function () { flag(!!er.textContent); }).observe(s, { attributes: true, attributeFilter: ['aria-invalid'] });
    show();
  });
  /* ползунок: закрашенная часть дорожки */
  $$('main input[type="range"]').forEach(function (r) {
    function f() { var a = +r.min || 0, b = r.max === '' ? 100 : +r.max; r.style.setProperty('--p', (100 * (r.value - a) / (b - a || 1)).toFixed(1) + '%'); }
    r.addEventListener('input', f); watch(r, ['value'], f); f();
  });
  /* выбор файла: своя кнопка вместо надписи на языке браузера; само поле лежит сверху прозрачным, поэтому нажатие и перетаскивание работают */
  $$('main input[type="file"]').forEach(function (s) {
    if (s.closest('.drop')) return;
    var w = document.createElement('span'); w.className = 'uf-f' + (s.classList.contains('chk__in') ? ' uf-f--chk' : '');
    w.innerHTML = '<span class="uf-f__b" aria-hidden="true">' + T.file + '</span><span class="uf-f__n" aria-hidden="true"></span>';
    s.parentNode.insertBefore(w, s); w.insertBefore(s, w.firstChild);
    function f() { var x = s.files && s.files[0]; $('.uf-f__n', w).textContent = x ? x.name : T.nof; w.classList.toggle('is-set', !!x); }
    s.addEventListener('change', f); watch(s, ['value', 'files'], f); f();
  });

  document.addEventListener('mousedown', function (e) {
    if (ddScr && e.target === ddScr) { e.preventDefault(); ddClose(true); return; }
    if (ddPop && !ddPop.contains(e.target) && !ddCur.dd.contains(e.target)) ddClose(false);
    if (dpPop && !dpPop.contains(e.target) && !dpInp.parentNode.contains(e.target)) dpClose(false);
  });
  window.addEventListener('scroll', function (e) { if (ddPop && !ddScr && !ddPop.contains(e.target)) ddClose(false); if (dpPop) dpClose(false); }, true);
  var ddW = innerWidth;
  window.addEventListener('resize', function () { if (innerWidth !== ddW) { ddW = innerWidth; ddClose(false); dpClose(false); } });  /* экранная клавиатура меняет только высоту */
  ddInit(document);
})();
