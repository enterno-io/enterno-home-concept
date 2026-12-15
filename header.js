/* Концепт шапки enterno.io: меню, поиск по сайту, мобильное меню. Без зависимостей. */
(function () {
  'use strict';
  var L = document.documentElement.lang === 'en' ? 'en' : 'ru';
  var S = window.ENT_I18N[L];
  var TD = (window.ENT_TOOLS || {})[L] || { groups: [], popular: [] };
  var TOOLS = TD.groups;
  var BASE = 'https://enterno.io' + (L === 'en' ? '/en' : '');
  function turl(h) { return BASE + (h === '/' && L === 'en' ? '/' : h); }
  function svg(name, cls) { return '<svg class="' + (cls || 'ico') + '" aria-hidden="true"><use href="#i-' + name + '"></use></svg>'; }
  var hdr = document.querySelector('.hdr');
  var desktop = window.matchMedia('(min-width:1024px)');

  /* ── выпадающие панели (кнопка-раскрывашка, а не role=menu) ── */
  var openBtn = null;
  function panelOf(btn) { return document.getElementById(btn.getAttribute('aria-controls')); }
  function closePanel(focusBack) {
    if (!openBtn) return;
    openBtn.setAttribute('aria-expanded', 'false');
    panelOf(openBtn).hidden = true;
    closeTeams();
    if (focusBack) openBtn.focus();
    openBtn = null;
  }
  function openPanel(btn) {
    if (openBtn === btn) return;
    closePanel(false);
    openBtn = btn;
    btn.setAttribute('aria-expanded', 'true');
    panelOf(btn).hidden = false;
  }
  document.querySelectorAll('[data-panel]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (openBtn === btn) closePanel(false); else openPanel(btn);
    });
    btn.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') {
        e.preventDefault(); openPanel(btn);
        var f = panelOf(btn).querySelector('a,button'); if (f) f.focus();
      }
    });
  });
  document.addEventListener('click', function (e) {
    if (openBtn && !e.target.closest('.panel') && !e.target.closest('[data-panel]')) closePanel(false);
  });
  document.addEventListener('focusin', function (e) {
    if (openBtn && !e.target.closest('.panel') && e.target !== openBtn) closePanel(false);
  });

  /* ── инструменты: раздел → проверки с иконкой и описанием ── */
  var total = TOOLS.reduce(function (n, c) { return n + c.items.length; }, 0);
  var byHref = {};
  TOOLS.forEach(function (g) { g.items.forEach(function (it) { byHref[it.h] = it; }); });
  /* недавние инструменты: последние 5 открытых, в localStorage этого браузера */
  var byUrl = {};
  TOOLS.forEach(function (g) { g.items.forEach(function (it) { byUrl[turl(it.h)] = it; }); });
  var RK = 'ent-recent';
  function recentGet() { try { var v = JSON.parse(localStorage.getItem(RK) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
  function recentPut(h) {
    if (!byUrl[h]) return;
    try { localStorage.setItem(RK, JSON.stringify([h].concat(recentGet().filter(function (x) { return x !== h; })).slice(0, 5))); } catch (e) { /* приватный режим */ }
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href]'); if (a) recentPut(a.href.split('?')[0]);
  });
  var CATS = [{ name: S.grpPop, i: 'flame', a: '/tools', items: TD.popular.map(function (h) { return byHref[h]; }).filter(Boolean) }].concat(TOOLS);
  function toolLink(it, cls) {
    var a = document.createElement('a');
    a.className = cls; a.href = turl(it.h);
    a.innerHTML = '<span class="tile' + (cls === 'p-item' ? '' : ' tile--sm') + '">' + svg(it.i || 'search') + '</span><span><b></b><small></small></span>';
    a.querySelector('b').textContent = it.t; a.querySelector('small').textContent = it.d || '';
    return a;
  }
  var cats = document.querySelector('.cats');
  var tlist = document.getElementById('tlist');
  var tHead = document.getElementById('tpane-h');
  var tAll = document.getElementById('tpane-all');
  function renderCat(i) {
    var c = CATS[i]; if (!c) return;
    cats.querySelectorAll('.cat').forEach(function (b, k) { b.setAttribute('aria-selected', k === i ? 'true' : 'false'); b.tabIndex = k === i ? 0 : -1; });
    tlist.innerHTML = '';
    tHead.textContent = c.name;
    tAll.href = turl(c.a);
    tAll.textContent = i === 0 ? S.allTools + ': ' + total : S.allIn + ': ' + c.items.length;
    tlist.setAttribute('aria-labelledby', 'cat-' + i);
    c.items.forEach(function (it) { tlist.appendChild(toolLink(it, 'p-item')); });
  }
  if (cats) {
    CATS.forEach(function (c, i) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'cat'; b.setAttribute('role', 'tab'); b.id = 'cat-' + i;
      b.setAttribute('aria-controls', 'tlist');
      b.innerHTML = svg(c.i) + '<span></span><em>' + c.items.length + '</em>';
      b.querySelector('span').textContent = c.name;
      b.addEventListener('click', function () { renderCat(i); });
      b.addEventListener('mouseenter', function () { if (desktop.matches) renderCat(i); });
      b.addEventListener('keydown', function (e) {
        var n = CATS.length, k = null;
        if (e.key === 'ArrowDown') k = (i + 1) % n; else if (e.key === 'ArrowUp') k = (i - 1 + n) % n;
        else if (e.key === 'ArrowRight') { e.preventDefault(); var a = tlist.querySelector('a'); if (a) a.focus(); return; }
        if (k !== null) { e.preventDefault(); renderCat(k); cats.children[k].focus(); }
      });
      cats.appendChild(b);
    });
    renderCat(0);
  }
  document.querySelectorAll('[data-tools-total]').forEach(function (el) { el.textContent = total; });

  /* мобильное меню: каждый раздел инструментов раскрывается отдельно */
  var dTools = document.getElementById('d-tools-list');
  if (dTools) {
    TOOLS.forEach(function (c, k) {
      var sec = document.createElement('div'); sec.className = 'd-sec d-sec--sub';
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-controls', 'd-tg-' + k);
      b.innerHTML = '<span class="d-sec__t"><span class="tile tile--sm">' + svg(c.i) + '</span><span></span></span><em>' + c.items.length + '</em>';
      b.querySelector('.d-sec__t>span:last-child').textContent = c.name;
      var box = document.createElement('div'); box.id = 'd-tg-' + k; box.hidden = true;
      var ul = document.createElement('ul');
      c.items.forEach(function (it) { var li = document.createElement('li'); li.appendChild(toolLink(it, '')); ul.appendChild(li); });
      box.appendChild(ul); sec.appendChild(b); sec.appendChild(box); dTools.appendChild(sec);
    });
  }

  /* ── поиск по сайту ── */
  var idx = [];
  function add(group, t, h, icon, hint, auth, extra) { idx.push({ g: group, t: t, h: h, i: icon, k: hint || '', a: auth || '', x: extra || '' }); }
  S.actions.forEach(function (x) { add(S.grpAct, x[0], x[1], x[2], x[3], x[4]); });
  var seen = {};
  document.querySelectorAll('[data-idx]').forEach(function (a) {
    var b = a.querySelector('b'), t = (b ? (b.firstChild ? b.firstChild.textContent : b.textContent) : a.textContent).trim(), h = a.getAttribute('href');
    if (seen[t + h]) return; seen[t + h] = 1;
    var sm = a.querySelector('small');
    add(a.getAttribute('data-idx'), t, h, a.getAttribute('data-icon') || 'file-text', a.getAttribute('data-idx'), a.hasAttribute('data-member') ? 'in' : '', sm ? sm.textContent : (a.getAttribute('data-desc') || ''));
  });
  TOOLS.forEach(function (c) { c.items.forEach(function (it) { add(S.grpTools, it.t, turl(it.h), it.i || 'search', c.name, '', it.d); }); });
  function visible(x) { return !x.a || x.a === document.body.getAttribute('data-auth'); }

  var cmd = document.getElementById('cmd');
  var input = document.getElementById('cmd-input');
  var list = document.getElementById('cmd-list');
  var opts = [], sel = 0, lastFocus = null;
  function norm(s) { return s.toLowerCase().replace(/ё/g, 'е'); }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function hl(t, q) {
    if (!q) return esc(t);
    var i = norm(t).indexOf(q); if (i < 0) return esc(t);
    return esc(t.slice(0, i)) + '<mark>' + esc(t.slice(i, i + q.length)) + '</mark>' + esc(t.slice(i + q.length));
  }
  function isDomain(q) { return /^(https?:\/\/)?[a-z0-9а-я-]+(\.[a-z0-9а-я-]+)+(\/\S*)?$/i.test(q); }
  function render() {
    var raw = input.value.trim(), q = norm(raw), res = [];
    if (raw && isDomain(raw)) {
      var host = raw.replace(/^https?:\/\//, '').split('/')[0];
      // ?url= сейчас подхватывает только /health (health.php); SSL и DNS адрес из ссылки не берут
      res.push({ g: S.grpCheck, t: S.chkHealth.replace('%s', host), h: turl('/health') + '?url=' + encodeURIComponent(host), i: 'activity', k: 'Health Score' });
    }
    if (!q) res = res.concat(recentGet().map(function (h) {
      var f = byUrl[h]; return f && { g: S.grpRecent, t: f.t, h: h, i: f.i || 'clock', k: f.d };
    }).filter(Boolean), idx.filter(function (x) { return x.g === S.grpAct && visible(x); }), S.popular.map(function (p) {
      var f = byHref[p]; return f && recentGet().indexOf(turl(f.h)) < 0 && { g: S.grpPop, t: f.t, h: turl(f.h), i: f.i, k: f.d };
    }).filter(Boolean));
    else {
      var words = q.split(/\s+/);
      var inTitle = function (x) { var t = norm(x.t); return words.every(function (w) { return t.indexOf(w) >= 0; }); };
      var pool = idx.filter(visible);
      var byTitle = pool.filter(inTitle);
      byTitle.sort(function (a, b) { return (norm(a.t).indexOf(q) === 0 ? 0 : 1) - (norm(b.t).indexOf(q) === 0 ? 0 : 1); });
      // совпадение только по разделу или описанию — в конце и не больше 8, чтобы «dns» не выводил весь раздел
      var byHint = pool.filter(function (x) { return !inTitle(x) && words.every(function (w) { return norm(x.t + ' ' + x.k + ' ' + x.x).indexOf(w) >= 0; }); }).slice(0, 8);
      res = res.concat(byTitle.slice(0, 40), byHint);
    }
    list.innerHTML = ''; opts = []; sel = 0;
    if (!res.length) {
      list.innerHTML = '<div class="cmd__empty" role="status">' + S.none.replace('%s', esc(raw)) + '</div>';
      input.setAttribute('aria-activedescendant', ''); return;
    }
    var g = null;
    res.forEach(function (r, n) {
      if (r.g !== g) { g = r.g; var h = document.createElement('div'); h.className = 'cmd__grp'; h.setAttribute('role', 'presentation'); h.textContent = g; list.appendChild(h); }
      var o = document.createElement('a');
      o.className = 'cmd__opt'; o.id = 'opt-' + n; o.href = r.h; o.setAttribute('role', 'option'); o.tabIndex = -1;
      o.innerHTML = '<svg class="ico" aria-hidden="true"><use href="#i-' + r.i + '"></use></svg><span>' + hl(r.t, q) + '</span>' + (r.k ? '<small>' + esc(r.k) + '</small>' : '');
      o.addEventListener('mousemove', function () { select(n); });
      list.appendChild(o); opts.push(o);
    });
    select(0);
  }
  function select(n) {
    if (!opts.length) return;
    opts[sel] && opts[sel].setAttribute('aria-selected', 'false');
    sel = (n + opts.length) % opts.length;
    opts[sel].setAttribute('aria-selected', 'true');
    input.setAttribute('aria-activedescendant', opts[sel].id);
    opts[sel].scrollIntoView({ block: 'nearest' });
  }
  function openCmd() {
    closePanel(false); closeDrawer(false);
    lastFocus = document.activeElement; cmd.hidden = false; document.body.classList.add('lock');
    input.value = ''; render(); input.focus();
  }
  function closeCmd() {
    cmd.hidden = true; document.body.classList.remove('lock');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  input.addEventListener('input', render);
  input.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown') { e.preventDefault(); select(sel + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); select(sel - 1); }
    else if (e.key === 'Enter' && opts[sel]) { e.preventDefault(); opts[sel].click(); }
  });
  cmd.addEventListener('click', function (e) { if (e.target === cmd) closeCmd(); });
  cmd.addEventListener('keydown', function (e) { if (e.key === 'Tab') { e.preventDefault(); input.focus(); } });
  document.querySelectorAll('[data-cmd-open]').forEach(function (b) { b.addEventListener('click', openCmd); });

  /* ── мобильное меню ── */
  var drawer = document.getElementById('drawer');
  var burger = document.getElementById('burger');
  function closeDrawer(focusBack) {
    if (drawer.hidden) return;
    drawer.hidden = true; burger.setAttribute('aria-expanded', 'false'); burger.setAttribute('aria-label', S.menuOpen);
    burger.querySelector('use').setAttribute('href', '#i-menu');
    document.body.classList.remove('lock'); if (focusBack) burger.focus();
  }
  burger.addEventListener('click', function () {
    if (!drawer.hidden) { closeDrawer(false); return; }
    drawer.hidden = false; burger.setAttribute('aria-expanded', 'true'); burger.setAttribute('aria-label', S.menuClose);
    burger.querySelector('use').setAttribute('href', '#i-x');
    document.body.classList.add('lock');
  });
  drawer.querySelectorAll('.d-sec>button').forEach(function (b) {
    b.addEventListener('click', function () {
      var on = b.getAttribute('aria-expanded') !== 'true';
      b.setAttribute('aria-expanded', on ? 'true' : 'false');
      document.getElementById(b.getAttribute('aria-controls')).hidden = !on;
    });
  });
  desktop.addEventListener('change', function (e) { if (e.matches) closeDrawer(false); else closePanel(false); });

  /* ── клавиатура ── */
  document.addEventListener('keydown', function (e) {
    var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable;
    if ((e.key === 'k' || e.key === 'K' || e.key === 'л' || e.key === 'Л') && (e.ctrlKey || e.metaKey)) { e.preventDefault(); cmd.hidden ? openCmd() : closeCmd(); return; }
    if (e.key === '/' && !typing && cmd.hidden) { e.preventDefault(); openCmd(); return; }
    if (e.key === 'Escape') {
      if (!cmd.hidden) closeCmd();
      else if (openBtn) closePanel(true);
      else if (!drawer.hidden) closeDrawer(true);
    }
  });

  /* ── рабочее пространство (команда) ── */
  function closeTeams() {
    document.querySelectorAll('.team__btn[aria-expanded="true"]').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); document.getElementById(b.getAttribute('aria-controls')).hidden = true; });
  }
  document.querySelectorAll('.team__btn').forEach(function (b) {
    var box = document.getElementById(b.getAttribute('aria-controls'));
    b.addEventListener('click', function () { var o = b.getAttribute('aria-expanded') === 'true'; closeTeams(); if (!o) { b.setAttribute('aria-expanded', 'true'); box.hidden = false; } });
  });
  document.querySelectorAll('[data-team]').forEach(function (o) {
    o.addEventListener('click', function () {
      var k = o.getAttribute('data-team'), name = o.querySelector('b').textContent;
      document.querySelectorAll('[data-team]').forEach(function (x) { x.setAttribute('aria-current', String(x.getAttribute('data-team') === k)); });
      document.querySelectorAll('[data-team-name]').forEach(function (x) { x.textContent = name; });
      document.querySelectorAll('[data-team-ini]').forEach(function (x) { x.textContent = name.charAt(0); });
      var btn = o.closest('.team').querySelector('.team__btn'); closeTeams(); btn.focus();
    });
  });
  document.addEventListener('keydown', function (e) {
    var open = document.querySelector('.team__btn[aria-expanded="true"]');
    if (e.key === 'Escape' && open) { e.stopImmediatePropagation(); closeTeams(); open.focus(); }
  }, true);

  /* ── прототип: состояние аккаунта (лимит, инцидент, тариф, команды) ── */
  var ST = S.st, body = document.body;
  function applyState() {
    var plan = body.getAttribute('data-plan'), u = ST.usage[plan + '-' + body.getAttribute('data-usage')];
    document.querySelectorAll('[data-st-used]').forEach(function (x) { x.textContent = u[0]; });
    document.querySelectorAll('.bar__fill').forEach(function (x) { x.setAttribute('data-w', u[1]); });
    document.querySelectorAll('.plan-use .bar').forEach(function (x) { x.setAttribute('aria-label', x.getAttribute('aria-label').replace(/:.*/, ': ' + u[0])); });
    document.querySelectorAll('[data-st-left]').forEach(function (x) { x.textContent = ST.left[plan]; });
    document.querySelectorAll('[data-st-plan-btn]').forEach(function (x) { x.textContent = ST.btnPlan[plan]; });
    var aria = ST.aria.replace('%s', u[0]).replace('%p', ST.plan[plan]);
    document.querySelectorAll('.usage, .d-usage').forEach(function (x) { x.setAttribute('aria-label', aria); });
  }
  var ON = { usage: 'high', inc: '1', plan: 'paid', teams: '3' }, OFF = { usage: 'low', inc: '0', plan: 'free', teams: '1' };
  document.querySelectorAll('[data-st]').forEach(function (b) {
    b.addEventListener('click', function () {
      var k = b.getAttribute('data-st'), on = b.getAttribute('aria-pressed') !== 'true';
      b.setAttribute('aria-pressed', String(on)); body.setAttribute('data-' + k, on ? ON[k] : OFF[k]); applyState();
    });
  });

  /* ── прототип: гость или вошедший ── */
  document.querySelectorAll('[data-set-auth]').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-set-auth');
      document.body.setAttribute('data-auth', v);
      document.querySelectorAll('[data-set-auth]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    });
  });
  hdr && (hdr.dataset.ready = '1');
})();
