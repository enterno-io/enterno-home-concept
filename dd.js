/* Выпадающий список как в кабинете enterno.io (перенос из cab.js). Сам select остается в разметке как источник значения;
   без скрипта виден он же, со стрелкой из dd.css. */
(function () {
  'use strict';
  var $ = function (q, r) { return (r || document).querySelector(q); }, $$ = function (q, r) { return Array.prototype.slice.call((r || document).querySelectorAll(q)); };
  var T = document.documentElement.lang === 'en' ? { ph: 'Search', none: 'Nothing found', find: 'Search the list: ' } : { ph: 'Найти', none: 'Ничего не нашлось', find: 'Найти в списке: ' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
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
    $$('main select:not([data-native]):not(.dd-src)', root).forEach(function (s) {
      var k = ++ddK, b = document.createElement('button');
      b.type = 'button'; b.className = (s.className + ' dd').trim(); b.id = 'dd' + k;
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
      /* значение могут поменять из скрипта: событий у select при этом нет */
      ['value', 'selectedIndex'].forEach(function (k) {
        var d = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, k);
        Object.defineProperty(s, k, { configurable: true, get: function () { return d.get.call(s); }, set: function (v) { d.set.call(s, v); ddSync1(s); } });
      });
      if (s.form) s.form.addEventListener('reset', function () { setTimeout(function () { ddSync1(s); }); });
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
    ddClose(false);
    var b = s.dd, n = ddName(s), many = s.options.length > 8, h = '';
    function opt(o) { return '<div class="ddp__o" role="option" id="' + b.id + 'o' + o.index + '" data-i="' + o.index + '" aria-selected="' + (o.index === s.selectedIndex) + '"' + (o.disabled ? ' aria-disabled="true"' : '') + '>' + esc(o.textContent.trim()) + '</div>'; }
    Array.prototype.forEach.call(s.children, function (c, j) {
      if (c.tagName === 'OPTGROUP') h += '<div role="group" aria-labelledby="' + b.id + 'g' + j + '"><div class="ddp__g" role="presentation" id="' + b.id + 'g' + j + '">' + esc(c.label) + '</div>' + $$('option', c).map(opt).join('') + '</div>';
      else if (c.tagName === 'OPTION') h += opt(c);
    });
    var p = document.createElement('div'); p.className = 'ddp' + (matchMedia('(max-width:560px)').matches ? ' ddp--sheet' : '');
    p.innerHTML = '<p class="ddp__h" aria-hidden="true">' + esc(n) + '</p>' + (many ? '<input class="inp ddp__s" type="text" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="true" aria-autocomplete="list">' : '') +
      '<div class="ddp__l" role="listbox" id="' + b.id + 'l">' + h + '</div><p class="ddp__e" hidden>' + T.none + '</p>';
    $('.ddp__l', p).setAttribute('aria-label', n);
    if (p.classList.contains('ddp--sheet')) { ddScr = document.createElement('div'); ddScr.className = 'ddp-scrim'; document.body.appendChild(ddScr); }
    document.body.appendChild(p); ddPop = p; ddCur = s;
    b.setAttribute('aria-expanded', 'true'); b.setAttribute('aria-controls', b.id + 'l');
    p.addEventListener('mousedown', function (e) { if (!e.target.closest('.ddp__s')) e.preventDefault(); });
    p.addEventListener('mousemove', function (e) { var o = e.target.closest('.ddp__o'); if (o && !o.classList.contains('is-act') && o.getAttribute('aria-disabled') !== 'true') ddAct(o); });
    p.addEventListener('click', function (e) { var o = e.target.closest('.ddp__o'); if (o && o.getAttribute('aria-disabled') !== 'true') ddPick(+o.getAttribute('data-i')); });
    var srch = $('.ddp__s', p);
    if (srch) {
      srch.placeholder = T.ph; srch.setAttribute('aria-label', T.find + n); srch.setAttribute('aria-controls', b.id + 'l');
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

  document.addEventListener('mousedown', function (e) {
    if (ddScr && e.target === ddScr) { e.preventDefault(); ddClose(true); return; }
    if (ddPop && !ddPop.contains(e.target) && !ddCur.dd.contains(e.target)) ddClose(false);
  });
  window.addEventListener('scroll', function (e) { if (ddPop && !ddScr && !ddPop.contains(e.target)) ddClose(false); }, true);
  var ddW = innerWidth;
  window.addEventListener('resize', function () { if (innerWidth !== ddW) { ddW = innerWidth; ddClose(false); } });  /* экранная клавиатура меняет только высоту */
  ddInit(document);
})();
