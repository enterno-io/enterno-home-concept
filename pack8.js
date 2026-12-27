/* Восьмой пакет инструментов: рабочие блоки и карточка результата. Расчеты — в pack8-core.js. Все остается в браузере, запросов к серверу нет. */
(function () {
  'use strict';
  var C = window.P8;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var ru = document.documentElement.lang === 'ru';
  var val = function (n) { return $('input[name="' + n + '"]:checked').value; };
  var fill = function (s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return k in o ? o[k] : m; }); };
  var txt = function (el) { return JSON.parse(el.dataset.t); };
  var el = function (tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text !== undefined) x.textContent = text; return x; };
  var put = function (id, text, empty) { $('#' + id).textContent = text || empty || ''; $('[data-copy="' + id + '"]').disabled = !text; };
  var say = function (id, msg, boxes) { $('#' + id).textContent = msg || ''; (boxes || []).forEach(function (b) { b[0].setAttribute('aria-invalid', String(!!b[1])); }); };
  var live = function (r, fn) { r.addEventListener('change', fn); r.addEventListener('input', fn); fn(); };
  var num = function (n, d) { return n.toLocaleString(ru ? 'ru-RU' : 'en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); };
  var save = function (name, text) { var a = el('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' })); a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000); };
  var T7 = ru ? { ok: 'Верно', warn: 'Проверить', bad: 'Исправить', info: 'К сведению' } : { ok: 'Good', warn: 'Check', bad: 'Fix', info: 'Note' };
  var rowsTo = function (ul, rows, mark) {
    ul.textContent = '';
    rows.forEach(function (r) { var li = el('li', 'r6 r6--' + r[0]); li.appendChild(el('span', 'r6__m', (mark || T7)[r[0]])); var d = el('div'); d.appendChild(el('b', '', r[1])); if (r[2]) d.appendChild(el('span', '', r[2])); if (r[3]) d.appendChild(el('small', '', r[3])); li.appendChild(d); ul.appendChild(li); });
  };
  var pairs = function (ul, rows) { ul.textContent = ''; rows.forEach(function (x) { var li = el('li'); li.appendChild(el('span', '', x[0])); li.appendChild(el('b', '', x[1])); ul.appendChild(li); }); };
  var head = function (r, s, k) { var h = $('[data-h]', r); h.textContent = s || ''; h.dataset.k = k || ''; };
  var cut = function (s, n) { s = String(s); return s.length > n ? s.slice(0, n - 1) + '…' : s; };
  var cell = function (s) { return String(s).replace(/\|/g, '\\|').replace(/\s+/g, ' '); };
  var work = {}, mirror = function () {};
  $$('[data-put]').forEach(function (b) { b.addEventListener('click', function () { var t = $('#' + b.dataset.put); t.value = b.dataset.text; t.dispatchEvent(new Event('input', { bubbles: true })); }); });

  /* ── команда curl ── */
  var ex = $('[data-exx]');
  if (ex) {
    var et = txt(ex), ev = $('#ex-v');
    live(ex, function () {
      var r = C.curl(ev.value), ul = $('[data-l]', ex), p = $('[data-p]', ex);
      say('ex-e', r.err ? et.err[r.err] : '', [[ev, r.err]]);
      if (r.err) { head(ex, ''); p.textContent = ''; ul.textContent = ''; put('ex-out', '', et.wait); return; }
      var m = C.mask(r), rows = r.issues.map(function (k) { return et.i[k]; }), bad = rows.filter(function (x) { return x[0] === 'bad'; }).length, chk = rows.filter(function (x) { return x[0] !== 'info'; }).length;
      head(ex, r.method + ' ' + cut(m.url, 90), bad ? 'bad' : chk ? 'warn' : 'ok');
      var size = r.data === null ? 0 : new TextEncoder().encode(r.data).length;
      p.textContent = fill(et.sum, { h: r.headers.length, b: r.form.length ? fill(et.form, { n: r.form.length }) : size ? fill(et.byte, { n: num(size) }) : et.nob }) + '. ' + (bad ? fill(et.hb, { n: bad }) : chk ? fill(et.h, { n: chk }) : et.none) + '.';
      rowsTo(ul, rows); put('ex-out', C.code($('[data-keep]', ex).checked ? r : m, val('exs')), et.wait);
    });
  }

  /* POST без тела бесполезен: раскрываем поля сразу */
  var mr = $('.mr8'), me = $('#op-method');
  if (mr && me) me.addEventListener('change', function () { if (me.value === 'POST') mr.open = true; });

  /* ── список адресов ── */
  var ba = $('[data-bax]');
  if (ba) {
    var bt = txt(ba), bv = $('#ba-v'), bT;
    var plan = function (n) { var p = bt.plans.split(','), at = [[20, 0], [25, 1], [50, 2], [100, 3]].filter(function (x) { return n <= x[0]; })[0]; return n <= 5 ? bt.fits : n <= 10 ? bt.free : at ? fill(bt.paid, { p: p[at[1]], n: at[0] }) : fill(bt.many, { n: num(Math.ceil(n / 100)) }); };
    var some = function (a) { return cut(a.slice(0, 5).join(', '), 200) + (a.length > 5 ? ' …' : ''); };
    var baRun = function () {
      var o = C.urls(bv.value, +val('baz')), n = o.ok.length, ul = $('[data-l]', ba), p = $('[data-p]', ba), kind = val('bas'), list = o.ok.join('\n');
      say('ba-e', n ? '' : o.priv.length ? bt.priv + '. ' + bt.privp : bt.bad, [[bv, !n]]);
      if (!n) { head(ba, ''); p.textContent = ''; ul.textContent = ''; put('ba-out', '', bt.wait); work.urls = { err: o.priv.length ? bt.priv + '. ' + bt.privp : bt.bad }; mirror(); return; }
      var rows = []; if (o.sitemap) rows.push(['bad', bt.smap, bt.smapp]); if (o.bad.length) rows.push(['bad', bt.bad1 + ': ' + num(o.bad.length), some(o.bad)]); if (o.priv.length) rows.push(['warn', bt.priv + ': ' + num(o.priv.length), some(o.priv), bt.privp]);
      if (o.near) rows.push(['warn', bt.near + ': ' + num(o.near), bt.nearp]); if (o.dup) rows.push(['ok', bt.dup + ': ' + num(o.dup)]); if (o.hash) rows.push(['ok', bt.hash + ': ' + num(o.hash), bt.hashp]); if (!rows.length) rows.push(['ok', bt.ok]);
      head(ba, fill(bt.h, { n: num(n) }), o.sitemap || o.bad.length ? 'warn' : 'ok'); p.textContent = fill(bt.parts, { n: num(o.parts.length), h: num(o.hosts) }); rowsTo(ul, rows);
      var out = kind === 'csv' ? bt.url + ',' + bt.host + '\n' + o.ok.map(function (u) { return '"' + u.replace(/"/g, '""') + '",' + new URL(u).hostname; }).join('\n')
        : kind === 'sh' ? "while IFS= read -r u; do\n  curl -sS -o /dev/null -m 15 -w '%{http_code} %{time_total} %{url_effective}\\n' \"$u\"\ndone <<'LIST'\n" + list + '\nLIST'
          : o.parts.length < 2 ? list : o.parts.map(function (x, i) { return '# ' + fill(bt.part, { i: num(i + 1), n: num(o.parts.length) }) + '\n' + x.join('\n'); }).join('\n\n');
      put('ba-out', out);
      var viz = el('pre', 'js7__g', o.ok.slice(0, 8).join('\n') + (n > 8 ? '\n…' : '')); viz.tabIndex = 0;
      work.urls = { k: o.sitemap || o.bad.length ? 'warn' : 'ok', v: fill(bt.h, { n: num(n) }), s: o.sitemap ? bt.smap + '. ' + bt.smapp : plan(n), viz: viz, r: [[bt.own_dup, num(o.dup)], [bt.own_bad, num(o.bad.length + o.priv.length)], [bt.own_run, num(Math.ceil(n / 5))]], t: list, in: o.hosts === 1 ? new URL(o.ok[0]).hostname : bt.own_ok + ': ' + num(n) };
      work.dl = function () { save('urls.txt', list + '\n'); }; mirror();
    };
    live(ba, function () { clearTimeout(bT); if (bv.value.length < 100000) baRun(); else bT = setTimeout(baRun, 400); });
  }

  /* ── сигнал от задачи: допуск, срок тревоги, команда ── */
  var hb = $('[data-hbx]');
  if (hb) {
    var ht = txt(hb), hv = $('#hb-v'), hr = $('#hb-r'), hc = $('#hb-c');
    var dur = function (m) { var d = Math.floor(m / 1440), h = Math.floor(m % 1440 / 60), x = m % 60; return [d ? fill(ht.d, { n: num(d) }) : '', h ? fill(ht.hh, { n: h }) : '', x || !m ? fill(ht.m, { n: x }) : ''].filter(Boolean).join(' '); };
    var clock = function (m) { m = m % 1440; return ('0' + Math.floor(m / 60)).slice(-2) + ':' + ('0' + m % 60).slice(-2); };
    var tl = function (ol, rows) { ol.textContent = ''; rows.forEach(function (r) { var li = el('li', 'tl4--' + r[0]); li.appendChild(el('b', '', r[1])); li.appendChild(el('span', '', r[2])); ol.appendChild(li); }); };
    live(hb, function () {
      var r = C.plan(hv.value), run = /^\s*\d{1,4}\s*$/.test(hr.value) && +hr.value <= 1440 ? +hr.value : null, ul = $('[data-l]', hb), ol = $('[data-tl]', hb), m = !r ? ht.bad : r.err ? ht[r.err] : run === null ? ht.run : '';
      say('hb-e', m, [[hv, !r || r.err], [hr, r && !r.err && run === null]]);
      if (m) { head(hb, ''); ul.textContent = ol.textContent = ''; put('hb-out', '', ht.wait); work.beat = { err: m, two: !!r && !r.err }; mirror(); return; }
      var g = Math.min(1440, C.grace(r.gap, run)), over = run >= r.min, rows = [];
      if (over) rows.push(['bad', ht.over, ht.overp]); if (r.min < 5) rows.push(['warn', ht.free, ht.freep]); if (!r.expr) rows.push(['warn', ht.nocron, ht.nocronp]); if (!r.period && r.gap > r.min) rows.push(['info', ht.gap, dur(r.gap)]);
      var when = r.period ? [['ok', ht.now, ht.p0], ['ok', fill(ht.aft, { t: dur(r.gap) }), ht.p1], ['bad', fill(ht.aft, { t: dur(r.gap + g) }), ht.t3]] : [['ok', clock(r.at), ht.t1], ['ok', clock(r.at + run), ht.t2], ['bad', clock(r.at + g), ht.t3]];
      var title = r.period ? fill(ht.v2, { t: dur(r.gap + g) }) : fill(ht.v, { g: dur(g), t: clock(r.at + g) });
      head(hb, title, over ? 'bad' : rows.length && rows[0][0] === 'warn' ? 'warn' : 'ok'); rowsTo(ul, rows); tl(ol, when);
      var cmd = r.cmd || hc.value.trim() || '/opt/backup.sh', art = /artisan\s+([\w:.-]+)/.exec(cmd), o = { expr: r.expr, gap: r.gap, cmd: cmd, art: art ? art[1] : 'report:daily', once: ht.once };
      put('hb-out', !r.expr && val('hbs') === 'cron' ? '' : C.beat(o, val('hbs'), ht.url), ht.nocronp);
      var viz = el('ol', 'tl4'); tl(viz, when);
      work.beat = { k: over ? 'bad' : r.expr ? 'ok' : 'warn', v: title, s: over ? ht.over + '. ' + ht.overp : r.expr ? ht.own : ht.nocron + '. ' + ht.nocronp, viz: viz, r: [[ht.rs, r.period ? hv.value.trim() : r.expr], [ht.rr, dur(r.gap)], [ht.rg, dur(g)]], t: C.beat(o, r.expr ? 'cron' : 'sh', ht.url), in: cut(r.period ? hv.value.trim() : r.expr, 60) }; mirror();
    });
  }

  /* ── что загрузится до согласия ── */
  var cp = $('[data-cpx]');
  if (cp) {
    var ct = txt(cp), cv = $('#cp-v'), cT;
    var cpRun = function () {
      var r = C.trackers(cv.value), ul = $('[data-l]', cp), kind = val('cps');
      say('cp-e', r ? '' : ct.bad, [[cv, !r]]); if (!r) { head(cp, ''); ul.textContent = ''; put('cp-out', '', ct.wait); return; }
      var name = function (x) { var n = x.name.split('|'); return n[ru ? 0 : n.length - 1]; }, rows = r.list.map(function (x) { var early = r.early.indexOf(x) >= 0; return [early ? 'bad' : x.held ? 'ok' : x.id === 'gtm' ? 'warn' : 'info', name(x) + (x.held ? ': ' + ct.held : x.mode && x.id !== 'gtm' ? ': ' + ct.mode : ''), fill(ct.p, { l: num(x.line), c: ct.cat[x.cat] }), x.mode && x.id === 'gtm' ? ct.tmp : '']; }), mode = r.list.some(function (x) { return x.mode; });
      if (r.part) rows.unshift(['warn', ct.par, ct.parp]); if (r.region) rows.push(['bad', ct.reg, ct.regp]); if (r.other.length) rows.push(['info', ct.oth + ': ' + num(r.other.length), cut(r.other.slice(0, 5).join(', '), 160), ct.othp]);
      if (r.late) rows.push(['bad', ct.late, ct.latep]); if (r.list.length && !r.banner) rows.push(['info', ct.nob, ct.nobp]); else if (r.banner && !r.reject) rows.push(['warn', ct.norej, ct.norejp]); rows.push(r.policy ? ['ok', ct.pol] : ['warn', ct.nopol, ct.nopolp]);
      head(cp, r.early.length ? fill(ct.h, { n: num(r.early.length) }) : r.part ? ct.par : r.tm ? ct.h2 : mode ? ct.h1 : r.list.length ? ct.h0 : ct.none, r.early.length ? 'bad' : r.tm || r.part ? 'warn' : mode || !r.list.length ? 'info' : 'ok'); rowsTo(ul, rows);
      var fixed = C.hold(cv.value), cats = []; fixed.replace(/data-category="(\w+)"/g, function (m, k) { if (cats.indexOf(k) < 0) cats.push(k); return m; });
      put('cp-out', kind === 'html' ? fixed : kind === 'gtag' ? '<!-- ' + ct.gc + ' -->\n<script>\nwindow.dataLayer = window.dataLayer || [];\nfunction gtag(){dataLayer.push(arguments);}\n' + ct.gtag + '\n</script>' : fill(ct.js, { a: ct.ja, b: ct.jb, list: (cats.length ? cats : ['analytics']).map(function (k) { return "allow('" + k + "');"; }).join('\n') }), ct.wait);
    };
    live(cp, function () { clearTimeout(cT); if (cv.value.length < 100000) cpRun(); else cT = setTimeout(cpRun, 400); });
  }

  /* ── 152-ФЗ: что обязательно и текст согласия ── */
  var fz = $('[data-fzx]');
  if (fz) {
    var ft = txt(fz);
    live(fz, function () {
      var o = { org: val('fzw') === 'org' }, get = function (id, d) { return $('#' + id).value.trim() || d; }; $$('[data-fq]', fz).forEach(function (x) { o[x.dataset.fq] = x.checked; });
      var r = C.duty(o), must = r.filter(function (x) { return x[0] !== 'info'; }).length, ul = $('[data-l]', fz), kind = val('fzs'), v = { n: get('fz-n', ft.dn), m: get('fz-m', ft.dm), d: get('fz-d', ft.dd) };
      if (!r.length) { var half = o.out || o.abroad; head(fz, half ? ft.half : ft.none, half ? 'warn' : 'info'); $('[data-p]', fz).textContent = half ? ft.halfp : ft.nonep; ul.textContent = ''; put('fz-out', '', ft.wait); return; }
      head(fz, fill(ft.h, { n: must }), o.out ? 'bad' : 'warn'); $('[data-p]', fz).textContent = ft.p; rowsTo(ul, r.map(function (x) { var y = ft.i[x[1]]; return [x[0], y[0], y[1], y[2]]; }), ft.m);
      var out = kind === 'ad' ? (o.mail ? ft.ad : '') : kind === 'html' ? [o.form ? ft.box : '', o.mail ? ft.boxad : '', o.pub ? ft.boxpub : '', ft.boxp].filter(Boolean).join('\n') : kind === 'plan' ? r.map(function (x, i) { var y = ft.i[x[1]]; return i + 1 + '. ' + y[0] + ' (' + y[2] + ')\n   ' + y[1]; }).join('\n') : o.form ? ft.doc : '';
      put('fz-out', out && fill(out, v).replace('[[abroad]]\n', o.abroad ? ft.ab + '\n' : ''), kind === 'ad' ? ft.noad : ft.nodoc);
    });
  }

  /* ── кого называет ИИ: разбор вставленных ответов ── */
  var av = $('[data-avx]');
  if (av) {
    var at = txt(av), aT, avRun = function () {
      var g = function (id) { return $('#' + id).value.trim(); }, brand = g('av-b'), riv = g('av-r').split(/[,;\n]/).map(function (x) { return x.trim(); }).filter(Boolean).slice(0, 10), site = g('av-u'), r = C.answers($('#av-v').value, brand, riv, site), ul = $('[data-l]', av), bars = $('[data-bars]', av), p = $('[data-p]', av), kind = val('avs');
      var ask = at.q.filter(function (x) { return !/\{n\}/.test(x) || g('av-n'); }).filter(function (x) { return !/\{b\}/.test(x) || brand; }).filter(function (x) { return !/\{r\}/.test(x) || riv.length; }).map(function (x, i) { return i + 1 + '. ' + fill(x, { n: g('av-n'), b: brand, r: riv[0] }); }).join('\n');
      say('av-e', r ? '' : brand ? at.empty : at.nob, [[$('#av-b'), !brand], [$('#av-v'), brand && !r]]);
      if (!r) { head(av, ''); p.textContent = ''; ul.textContent = bars.textContent = ''; put('av-out', kind === 'q' ? ask : '', at.wait); return; }
      var tops = r.order.filter(function (x) { return !x.me && x.hit > r.me.hit && x.hit === r.order[0].hit; }), top = tops[0], of = function (a) { return fill(at.of, { a: num(a), b: num(r.n) }); };
      head(av, fill(at.h, { x: of(r.me.hit) }), !r.me.hit ? 'bad' : r.me.hit < r.n ? 'warn' : 'ok'); p.textContent = (top ? fill(tops.length > 1 ? at.tie : at.top, { r: tops.map(function (x) { return x.n; }).join(at.and), x: of(top.hit) }) : at.lead) + (site ? ' ' + fill(at.cite, { x: of(r.cited) }) : '');
      bars.textContent = ''; r.order.forEach(function (x) { var li = el('li'), m = el('meter', 'mo7--' + (x.me ? 'a' : 'b')); m.min = 0; m.max = r.n; m.value = x.hit; m.setAttribute('aria-hidden', 'true'); li.appendChild(el('span', '', x.n + (x.me ? ' ' + at.you : ''))); li.appendChild(el('b', '', of(x.hit))); li.appendChild(m); bars.appendChild(li); });
      rowsTo(ul, r.per.map(function (x, i) { return [x.pos === 1 ? 'ok' : x.pos ? 'warn' : 'bad', fill(at.a, { i: num(i + 1) }) + ': ' + (x.pos ? fill(at.pos, { p: num(x.pos), n: num(x.of) }) : x.of ? at.miss : at.nobody), x.cited ? at.cited : '']; }), at.m);
      if (r.n < 4) ul.appendChild((function () { var li = el('li', 'r6 r6--info'); li.appendChild(el('span', 'r6__m', at.m.info)); var d = el('div'); d.appendChild(el('b', '', at.few)); d.appendChild(el('span', '', at.fewp)); li.appendChild(d); return li; })());
      var q = function (s) { s = String(s); if (/^[=+\-@]/.test(s)) s = "'" + s; return '"' + s.replace(/"/g, '""') + '"'; }, tb = r.order.map(function (x) { return [x.n, x.hit, r.n, x.first, x.avg ? num(x.avg, 1) : '']; });
      put('av-out', kind === 'q' ? ask : kind === 'csv' ? [at.cols].concat(tb).map(function (x) { return x.map(q).join(','); }).join('\n') : [at.cols, at.cols.map(function () { return '---'; })].concat(tb).map(function (x) { return '| ' + x.map(cell).join(' | ') + ' |'; }).join('\n'));
    };
    live(av, function () { clearTimeout(aT); if ($('#av-v').value.length < 50000) avRun(); else aT = setTimeout(avRun, 400); });
  }

  /* ── доступность: контраст двух цветов и разбор кода ── */
  var ac = $('[data-acx]');
  if (ac) {
    var kt = txt(ac), af = $('#ac-f'), ab = $('#ac-b'), ah = $('#ac-v'), aT2, memo = [null, null], acRun = function (ev) {
      if (ev && /p$/.test(ev.target.id) && ev.target.type === 'color') $('#' + ev.target.id.slice(0, -1)).value = ev.target.value;
      var f = C.color(af.value), b = C.color(ab.value), need = val('acz') === 't' ? 4.5 : 3, kind = val('acs'), pv = $('[data-pv]', ac), pp = $$('p', pv), c2 = $('[data-c]', ac), cp2 = $('[data-cp]', ac), css = '', n1 = function (x) { return num(Math.floor(x * 10 + 1e-9) / 10, 1); };
      say('ac-ce', f && b ? '' : kt.badc, [[af, !f], [ab, !b]]); if (f) $('#ac-fp').value = C.hex(f); if (b) $('#ac-bp').value = C.hex(b); pv.hidden = !(f && b); c2.textContent = cp2.textContent = '';
      if (f && b) {
        var r = C.ratio(f, b), ok = r >= need, nf = C.fix(f, b, need); c2.textContent = fill(kt.cr, { r: n1(r) }); c2.dataset.k = ok ? 'ok' : 'bad'; cp2.textContent = ok ? fill(kt.fine, { n: num(need, need % 1 ? 1 : 0) }) : fill(kt.low, { n: num(need, need % 1 ? 1 : 0), c: C.hex(nf), x: n1(C.ratio(nf, b)) });
        [f, nf].forEach(function (x, i) { pp[i].style.background = C.hex(b); $('b', pp[i]).style.color = C.hex(x); $('b', pp[i]).style.fontSize = need < 4 ? '24px' : ''; }); pp[1].hidden = ok;
        css = '/* ' + (ok ? fill(kt.cssok, { a: n1(r) }) : fill(kt.cssn, { a: n1(C.ratio(nf, b)), b: n1(r) })) + ' */\n' + (val('acz') === 'i' ? 'border-color: ' : 'color: ') + C.hex(nf) + ';\nbackground-color: ' + C.hex(b) + ';';
      }
      if (memo[0] !== ah.value) memo = [ah.value, C.a11y(ah.value)];
      var o = memo[1], ul = $('[data-l]', ac); say('ac-e', o ? '' : kt.badh, [[ah, !o]]); if (!o) { head(ac, ''); ul.textContent = ''; }
      else {
        head(ac, o.length ? fill(kt.h, { n: num(o.length) }) : kt.h0, o.length ? 'bad' : 'info'); var soft = function (x) { return /^(jump|h1|tab)$/.test(x.k); }, rows = o.slice().sort(function (a, b) { return soft(a) - soft(b) || a.line - b.line; }).slice(0, 8).map(function (x) { var k = kt.k[x.k]; return [soft(x) ? 'warn' : 'bad', k[0], fill(kt.line, { l: num(x.line), f: k[1] }), k[2]]; });
        if (o.length > 8) rows.push(['info', fill(kt.more, { n: num(o.length - 8) }), kt.morep]); if (!o.length) rows.push(['info', kt.h0, kt.h0p]); rowsTo(ul, rows);
      }
      var task = o && o.map(function (x, i) { var k = kt.k[x.k]; return i + 1 + '. ' + k[0] + '\n   ' + fill(kt.where, { l: x.line, x: cut(x.raw, 90) }) + '\n   ' + fill(kt.fixw, { f: k[1] }) + (k[2] ? '\n   ' + fill(kt.rule, { r: k[2] }) : ''); }).join('\n\n');
      put('ac-out', kind === 'hand' ? kt.hand : kind === 'css' ? css : task, o && !o.length ? kt.h0p : kt.wait);
    };
    live(ac, function (ev) { clearTimeout(aT2); if (ah.value.length < 100000) acRun(ev); else aT2 = setTimeout(function () { acRun(ev); }, 400); });
  }

  /* ── записи домена: что закрыть сначала ── */
  var as = $('[data-asx]');
  if (as) {
    var zt = txt(as), sT, sd = $('#as-d'), sv = $('#as-v'), asRun = function () {
      var dom = sd.value.trim().toLowerCase().replace(/^https?:\/\//, '').replace(/[\/:?#].*$/, '').replace(/^www\./, '').replace(/\.$/, ''), good = /^[\p{L}\p{N}-]+(\.[\p{L}\p{N}-]+)+$/u.test(dom), r = good ? C.surface(sv.value, dom) : null, ul = $('[data-l]', as), kind = val('ass');
      say('as-e', !good ? zt.badd : r.all ? '' : zt.bad, [[sd, !good], [sv, good && !r.all]]); if (!good || !r.all) { head(as, ''); ul.textContent = ''; put('as-out', '', zt.wait); return; }
      var hot = r.rows.filter(function (x) { return x.w; }), why = function (x) { return x.f.map(function (f) { return zt.k[f[0]][0] + (f[1] ? ' (' + f[1] + ')' : ''); }).join('. '); }, todo = function (x) { return x.f.map(function (f) { return zt.k[f[0]][1]; }).join(' '); };
      head(as, hot.length ? fill(zt.h, { n: num(hot.length), a: num(r.all) }) : fill(zt.h0, { a: num(r.all) }), hot.some(function (x) { return x.lvl === 'bad'; }) ? 'bad' : hot.length ? 'warn' : 'info');
      var rows = hot.slice(0, 8).map(function (x) { return [x.lvl, x.h, why(x) + '.', todo(x)]; }); if (hot.length > 8) rows.push(['info', fill(zt.more, { n: num(hot.length - 8) }), zt.morep]); if (!hot.length) rows.push(['info', fill(zt.rest, { n: num(r.all) }), zt.h0p]); if (r.out) rows.push(['info', fill(zt.out, { n: num(r.out) })]); if (r.bad) rows.push(['info', fill(zt.junk, { n: num(r.bad) })]); rowsTo(ul, rows, zt.m);
      var q = function (s) { s = String(s); if (/^[=+\-@]/.test(s)) s = "'" + s; return '"' + s.replace(/"/g, '""') + '"'; }, real = hot.filter(function (x) { return x.h.charAt(0) !== '*' && /^[a-z0-9._-]+$/.test(x.h); }), has = function (x, k) { return x.f.some(function (f) { return f[0] === k; }); }, dbs = real.filter(function (x) { return has(x, 'db'); }), web = real.filter(function (x) { return !has(x, 'db') && !has(x, 'priv') && !has(x, 'vpn'); });
      put('as-out', kind === 'csv' ? [zt.cols].concat(r.rows.map(function (x) { return [x.h, zt.lv[x.lvl], why(x), todo(x)]; })).map(function (x) { return x.map(q).join(','); }).join('\n')
        : kind === 'cmd' ? [real.length ? '# ' + zt.c1 + '\n' + real.map(function (x) { return 'dig +short ' + x.h; }).join('\n') : '', dbs.length ? '# ' + zt.c2 + '\n' + dbs.map(function (x) { return 'for p in 3306 5432 6379 27017 9200; do nc -zvw3 ' + x.h + ' $p; done'; }).join('\n') : '', web.length ? '# ' + zt.c3 + '\n' + web.map(function (x) { return 'curl -sI --max-time 10 https://' + x.h + '/ | head -n 1'; }).join('\n') : ''].filter(Boolean).join('\n\n')
        : hot.length ? zt.top + ': ' + dom + '\n\n' + hot.map(function (x, i) { return i + 1 + '. ' + x.h + ' (' + zt.lv[x.lvl] + ')\n   ' + why(x) + '.\n   ' + todo(x); }).join('\n\n') + (r.all > hot.length ? '\n\n' + fill(zt.rest, { n: num(r.all - hot.length) }) : '') : '', zt.h0p);
    };
    live(as, function () { clearTimeout(sT); if (sv.value.length < 50000) asRun(); else sT = setTimeout(asRun, 400); });
  }

  /* ── первый экран: ответ встает на место примера. Страница никуда не уходит, ввод в адрес не попадает ── */
  var own = $('form[data-own]'), card = $('[data-mine]');
  if (own) {
    var kind = own.dataset.own, oi = $('#own-in'), o2 = $('#own-in2'), oe = $('#chk-err'), goal = $('#' + own.dataset.to), demo = card.previousElementSibling, asked = false, on = false;
    var clear = function () { oe.textContent = ''; [oi, o2].forEach(function (x) { if (x) x.removeAttribute('aria-invalid'); }); };
    var fail = function (m, w2) { asked = on = false; card.hidden = true; demo.hidden = false; clear(); oe.textContent = m || oe.dataset.msg; var b = o2 && w2 ? o2 : oi; b.setAttribute('aria-invalid', 'true'); b.focus(); };
    mirror = function () {
      if (!asked && !on) return; var w = work[kind]; if (!w) return;
      if (w.err) { if (asked) fail(w.err, w.two); else { on = false; card.hidden = true; demo.hidden = false; } return; }
      var vz = $('[data-own-viz]', card); on = true; clear();
      $('#own-v').textContent = w.v; card.dataset.k = w.k; $('#own-s').textContent = w.s; $('#own-t').textContent = w.t; $('[data-in]', card).textContent = w.in;
      vz.textContent = ''; vz.appendChild(w.viz); vz.hidden = false; pairs($('[data-rows]', card), w.r); card.hidden = false; demo.hidden = true;
      if (!asked) return; asked = false; $('#own-h').focus({ preventScroll: true });
      var top = card.getBoundingClientRect().top; if (top < 0 || top > innerHeight * .4) card.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    };
    var give = function () {
      if (!oi.value.trim()) { fail(); return; }
      var land = $('.stw [data-view="landing"]'), keep = oi.value, k2 = o2 && o2.value; if (land && document.body.dataset.view !== 'landing') { land.click(); oi.value = keep; if (o2) o2.value = k2; }
      asked = true; if (o2) $('#' + own.dataset.to2).value = k2.trim(); goal.value = keep.trim(); goal.dispatchEvent(new Event('change', { bubbles: true }));
    };
    own.addEventListener('submit', function (ev) { ev.preventDefault(); give(); }); own.addEventListener('input', clear);
    if (oi.tagName === 'TEXTAREA') oi.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); give(); } });
    $$('[data-fill]', own).forEach(function (b) { b.addEventListener('click', function () { oi.value = $('#' + b.dataset.fill).textContent; give(); }); });
    $$('[data-ex1]', own).forEach(function (b) { b.addEventListener('click', function () { oi.value = b.dataset.ex1; o2.value = b.dataset.ex1r; give(); }); });
    $$('[data-ex2]', own).forEach(function (b) { b.addEventListener('click', function () { o2.value = b.dataset.ex2; give(); }); });
    var dlo = $('[data-dl-own]', card); if (dlo) dlo.addEventListener('click', function () { work.dl(); });
  }
})();
