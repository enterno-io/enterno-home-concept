/* Седьмой пакет инструментов: рабочие блоки и карточка результата. Расчеты — в pack7-core.js. Все остается в браузере, запросов к серверу нет. */
(function () {
  'use strict';
  var C = window.P7;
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
  var rowsTo = function (ul, rows) {
    ul.textContent = '';
    rows.forEach(function (r) { var li = el('li', 'r6 r6--' + r[0]); li.appendChild(el('span', 'r6__m', T7[r[0]])); var d = el('div'); d.appendChild(el('b', '', r[1])); if (r[2]) d.appendChild(el('span', '', r[2])); if (r[3]) d.appendChild(el('small', '', r[3])); li.appendChild(d); ul.appendChild(li); });
  };
  var pairs = function (ul, rows) { ul.textContent = ''; rows.forEach(function (x) { var li = el('li'); li.appendChild(el('span', '', x[0])); li.appendChild(el('b', '', x[1])); ul.appendChild(li); }); };
  var head = function (r, s, k) { var h = $('[data-h]', r); h.textContent = s || ''; h.dataset.k = k || ''; };
  var cut = function (s, n) { s = String(s); return s.length > n ? s.slice(0, n - 1) + '…' : s; };
  var cell = function (s) { return String(s).replace(/\|/g, '\\|').replace(/\s+/g, ' '); };
  var work = {}, mirror = function () {};
  $$('[data-put]').forEach(function (b) { b.addEventListener('click', function () { var t = $('#' + b.dataset.put); t.value = b.dataset.text; t.dispatchEvent(new Event('input', { bubbles: true })); }); });

  /* ── два ответа сервера ── */
  var hc = $('[data-hcx]');
  if (hc) {
    var ht = txt(hc), ha = $('#hc-a'), hb = $('#hc-b');
    live(hc, function () {
      var a = C.resp(ha.value), b = C.resp(hb.value), okA = a.n || a.status, okB = b.n || b.status, ok = okA && okB, ul = $('[data-l]', hc);
      say('hc-e', ok ? '' : ht.bad, [[ha, !okA], [hb, !okB]]);
      if (!ok) { head(hc, ''); ul.textContent = ''; $('[data-more]', hc).textContent = ''; put('hc-out', '', ht.wait); return; }
      var d = C.diff(a, b), name = function (r) { return r.k === 'status' ? ht.status : r.k; }, was = function (x) { return x === null ? ht.none : x; };
      head(hc, d.bad ? fill(ht.h, { n: d.bad }) : d.warn ? fill(ht.hw, { n: d.warn }) : ht.same, d.bad ? 'bad' : d.warn ? 'warn' : 'ok');
      $('[data-more]', hc).textContent = fill(ht.eq, { n: d.same }) + (d.noise.length ? '. ' + fill(ht.noise, { n: d.noise.length, l: d.noise.slice(0, 6).join(', ') }) : '') + '.';
      rowsTo(ul, d.rows.slice(0, 40).map(function (r) { return [r.sev, name(r), 'A: ' + cut(was(r.a), 160) + ' → B: ' + cut(was(r.b), 160), ht.why[r.why]]; }));
      var kind = val('hco'), o = '';
      if (kind === 'sh') o = $('.hw6', hc).textContent.match(/curl -sSI \S+/)[0].replace(/^(curl -sSI )\S+$/, function () { var arg = new URLSearchParams(location.search), adr = function (k, d) { try { var v = (arg.get(k) || '').trim(), u = new URL(/^https?:\/\//i.test(v) ? v : 'https://' + (v || d)); return /^[\w.:[\]-]+$/.test(u.host) ? u.href.replace(/'/g, '%27') : 'https://' + d + '/'; } catch (e) { return 'https://' + d + '/'; } }, d = ru ? 'example.ru' : 'example.com'; return 'for u in \'' + adr('urlA', d) + '\' \'' + adr('urlB', 'new.' + d) + '\'; do\n  echo "== $u"\n  curl -sS -o /dev/null -D - "$u"\ndone'; });
      else if (!d.rows.length) o = ht.clean;
      else if (kind === 'md') o = '| ' + ht.th + ' | A | B |\n|---|---|---|\n' + d.rows.map(function (r) { return '| ' + cell(name(r)) + ' | ' + cell(was(r.a)) + ' | ' + cell(was(r.b)) + ' |'; }).join('\n');
      else o = ht.task + '\n\n' + d.rows.filter(function (r) { return r.sev !== 'info' || !d.bad && !d.warn; }).map(function (r, i) { return (i + 1) + '. ' + name(r) + '\n   A: ' + was(r.a) + '\n   B: ' + was(r.b) + '\n   ' + ht.why[r.why]; }).join('\n');
      put('hc-out', o, ht.wait);
    });
  }

  /* ── две страницы ── */
  var cs = $('[data-csx]');
  if (cs) {
    var st = txt(cs), ca = $('#cs-a'), cb0 = $('#cs-b'), tick = $('.vs7 .is-win .ico');
    var csT, csRun = function () {
      var a = C.page(ca.value), b = C.page(cb0.value), box = $('[data-tab]', cs); say('cs-e', a && b ? '' : st.bad, [[ca, !a], [cb0, !b]]); box.textContent = '';
      if (!a || !b) { head(cs, ''); put('cs-out', '', st.wait); return; }
      var v = C.versus(a, b), lose = v.filter(function (r) { return r.win === 'b'; });
      head(cs, lose.length ? fill(st.h, { n: lose.length, m: v.length - 2 }) : st.win, lose.length ? 'warn' : 'ok');
      var show = function (k, x, p) { if (k === 'index') return x ? st.hid : st.open; if (k === 'h1') return x.join(' / ') || st.none; if (k === 'viewport') return x ? st.yes : st.none; if (k === 'og') return p.ogimg ? st.yes : st.none; if (k === 'ld') return (x.join(', ') || st.none) + (p.broken ? ' (' + st.brk + ')' : ''); if (k === 'alt') return fill(st.alt, { n: x[0], m: x[1] }); if (k === 'words' || k === 'h2') return num(x); if (k === 'title' || k === 'desc') return x ? cut(x, 90) + ' (' + fill(st.ch, { n: x.length }) + ')' : st.none; return x ? cut(x, 90) : st.none; };
      var t = el('table', 'vs7'), th = el('thead'), tr = el('tr'), tb = el('tbody'); tr.appendChild(el('td')); [st.you, st.he].forEach(function (x) { var h = el('th', '', x); h.scope = 'col'; tr.appendChild(h); }); th.appendChild(tr); t.appendChild(th);
      v.forEach(function (r) { var q = el('tr'), h = el('th', '', st.k[r.k]); h.scope = 'row'; q.appendChild(h); [['a', a], ['b', b]].forEach(function (s) { var on = r.win === s[0], c = el('td', on ? 'is-win' : ''); if (on && tick) c.appendChild(tick.cloneNode(true)); if (on) c.appendChild(el('span', 'sr', (s[0] === 'a' ? st.a : st.b) + ': ')); c.appendChild(el('span', '', show(r.k, r[s[0]], s[1]))); q.appendChild(c); }); tb.appendChild(q); }); t.appendChild(tb); box.appendChild(t);
      put('cs-out', val('cso') === 'md' ? '| | ' + st.you + ' | ' + st.he + ' |\n|---|---|---|\n' + v.map(function (r) { return '| ' + st.k[r.k] + ' | ' + cell(show(r.k, r.a, a)) + ' | ' + cell(show(r.k, r.b, b)) + ' |'; }).join('\n') : lose.length ? st.task + '\n\n' + lose.map(function (r, i) { return (i + 1) + '. ' + st.fix[r.k]; }).join('\n') : st.done);
    };
    live(cs, function () { clearTimeout(csT); if (ca.value.length + cb0.value.length < 100000) csRun(); else csT = setTimeout(csRun, 400); });
  }

  /* команды обновления: пакет, служба и проверка для выбранной системы */
  var list = function (ol, a) { ol.textContent = ''; a.forEach(function (x) { ol.appendChild(el('li', '', x)); }); };

  /* ── PHP ── */
  var ph = $('[data-phx]');
  if (ph) {
    var pt = txt(ph), pv = $('#ph-v');
    live(ph, function () {
      var r = C.php(pv.value), os = val('pho'); say('ph-e', r ? '' : pt.bad, [[pv, !r]]);
      if (!r) { head(ph, ''); $('[data-p]', ph).textContent = ''; list($('[data-l]', ph), []); put('ph-out', '', pt.wait); return; }
      var x = { v: r.ver, p: r.pkg && r.pkg.full, o: r.pkg && r.pkg.os, n: r.pkg && r.pkg.need, f: r.fix || '8.3.36', l: r.last || '8.3.38' }, good = /^(ok|pkgok|new)$/.test(r.state);
      head(ph, fill(pt.h[r.state], x), good ? 'ok' : /^(bad|pkgbad|old)$/.test(r.state) ? 'bad' : 'warn'); $('[data-p]', ph).textContent = fill(pt.p[r.pre && r.state === 'maybe' ? 'pre' : r.state], x) + (r.stale ? ' ' + fill(pt.p.stale, x) : '');
      list($('[data-l]', ph), (r.state === 'old' ? ['copy', 'mv', 're', 'ck', 'look'] : good && !r.stale ? ['ck', 'look'] : ['copy', 'up', 're', 'ck', 'look']).map(function (k) { return pt.st[k]; }));
      var b = r.fix || r.last ? r.branch : '8.3', c = pt.c, pre = b === r.branch || !r.ver ? 'php' + b : 'php' + r.branch; if (r.pkg || r.state === 'maybe') pre = 'php' + r.branch;
      var find = c.look + "\nfind /var/www \\( -name '*.php' -o -name '*.phtml' -o -name '.htaccess' \\) -newermt '2026-10-17' -ls";
      if (r.state === 'old' && os !== 'host') { put('ph-out', [c.copy, '', c.mv, os === 'deb' ? 'apt-get update\napt-cache policy php8.3-fpm\napt-get install php8.3-fpm php8.3-cli php8.3-common' : os === 'rpm' ? 'dnf module list php\ndnf module switch-to php:8.3' : 'FROM php:8.3-fpm', '', c.ck, os === 'doc' ? 'docker compose exec php php -v' : 'php -v', '', find].join('\n')); return; }
      put('ph-out', os === 'host' ? fill(c.host, { v: r.ver || c.unk }) : os === 'deb' ? [c.copy, '', c.up, 'apt-get update', 'apt-get install --only-upgrade ' + pre + '-common ' + pre + '-cli ' + pre + '-fpm', '', c.re, pre.replace('php', 'php-fpm') + ' -t && systemctl restart ' + pre + '-fpm', '', c.ck, "dpkg-query -W 'php*-fpm' 'php*-common'", '', find].join('\n') : os === 'rpm' ? [c.copy, '', c.up, 'dnf upgrade php-common php-cli php-fpm', '', c.re, 'php-fpm -t && systemctl restart php-fpm', '', c.ck, "rpm -q --changelog php-common | grep -m3 -E 'CVE-2026-10961[89]'", '', find].join('\n') : [c.copy, '', c.up, 'docker compose pull', 'docker compose build --pull', '', c.re, 'docker compose up -d', '', c.ck, 'docker compose exec php php -v', '', find].join('\n'));
    });
  }

  /* ── nginx ── */
  var ng = $('[data-ngx]');
  if (ng) {
    var nt = txt(ng), nv = $('#ng-v'), nc = $('#ng-c');
    live(ng, function () {
      var r = C.nginx(nv.value, nc.value), bad = !!nc.value.trim() && !C.nginxConf(nc.value), os = val('ngo'), ul = $('[data-l]', ng), sub = $('[data-p]', ng);
      say('ng-e', !r ? nt.bad : bad ? nt.badc : r.part && r.state !== 'ok' && r.state !== 'pkgok' ? nt.part : '', [[nv, !r], [nc, bad]]);
      if (!r || bad) { head(ng, ''); ul.textContent = ''; sub.textContent = ''; put('ng-out', '', nt.wait); return; }
      var x = { v: r.ver, n: r.open, p: r.pkg ? r.pkg.full : r.name, need: r.pkg && r.pkg.need, l: r.last };
      var lint = nc.value.trim() ? C.nginxLint(nc.value).slice(0, 20) : [];
      head(ng, fill(nt.h[r.state], x), /^(ok|pkgok)$/.test(r.state) ? lint.some(function (q) { return /^(alias|split)$/.test(q.k); }) ? 'warn' : 'ok' : /^(bad|pkgbad|ask)$/.test(r.state) ? 'bad' : 'warn'); sub.textContent = [r.stale ? fill(nt.stale, x) : '', lint.length ? fill(nt.lsum, { n: lint.length }) : ''].filter(Boolean).join(' ');
      var order = { bad: 0, warn: 1, info: 2, ok: 3 }; rowsTo(ul, (r.cves || []).map(function (q) { var may = r.state === 'maybe' && q.st === 'open'; return [q.st === 'open' ? may ? 'warn' : 'bad' : q.st === 'ask' ? 'warn' : q.st === 'before' ? 'info' : 'ok', q.id, q.st === 'open' ? may ? fill(nt.may, { x: nt.n[q.need] }) : nt.n[q.need] : q.st === 'off' ? nt.off[q.need] : q.st === 'ask' ? fill(nt.ask, { x: nt.n[q.need] }) : nt[q.st]]; }).concat(lint.map(function (q) { var g = nt.li[q.k]; return [/^(alias|split)$/.test(q.k) ? 'bad' : q.k === 'tokens' ? 'info' : 'warn', g[0], fill(nt.lin, { l: q.line, a: q.a }) + '. ' + g[1] + '.' + (q.b ? ' ' + fill(nt.lto, { b: q.b }) : '')]; })).sort(function (a, b) { return order[a[0]] - order[b[0]]; }));
      var c = nt.c, log = c.log + "\nzgrep -hE 'exited on signal (11|6)' /var/log/nginx/error.log* | tail -n 20";
      if (r.state === 'fork') { put('ng-out', '', nt.wait); return; }
      put('ng-out', os === 'off' ? c.off : os === 'doc' ? [c.copy, '', c.up, 'docker compose pull', 'docker compose up -d', '', c.ck, 'docker compose exec nginx nginx -v'].join('\n') : [c.copy, 'cp -a /etc/nginx /root/nginx-backup', '', c.up, os === 'deb' ? 'apt-get update\napt-get install --only-upgrade nginx' : 'dnf upgrade nginx', '', c.re, 'nginx -t && systemctl restart nginx', '', c.ck, os === 'deb' ? "dpkg-query -W 'nginx*'" : "rpm -q --changelog nginx | grep -m3 'CVE-2026-123007'", '', log].join('\n'));
    });
  }

  /* ── llms.txt ── */
  var lm = $('[data-lmx]');
  if (lm) {
    var lt = txt(lm), lv = $('#lm-v'), ld = $('#lm-d'), dl = $('[data-dl]', lm), file = '';
    live(lm, function () {
      var h = ld.value.trim().replace(/^https?:\/\//i, '').replace(/[\/?#].*$/, '').toLowerCase(), okd = /^[\p{L}\p{N}-]+(\.[\p{L}\p{N}-]+)+(:\d+)?$/u.test(h), r = C.llms(lv.value, h), e = !okd ? lt.badD : !r ? lt.empty : r.html ? lt.html : '';
      say('lm-e', e, [[ld, !okd], [lv, okd && !!e]]); dl.disabled = !!e; file = e ? '' : r.fixed; put('lm-out', file, lt.wait); $('[data-p]', lm).textContent = '';
      if (e) { head(lm, ''); $('[data-l]', lm).textContent = ''; return; }
      head(lm, r.bad.length ? lt.bad : r.warn.length ? lt.warn : lt.ok, r.bad.length ? 'bad' : r.warn.length ? 'warn' : 'ok'); $('[data-p]', lm).textContent = fill(lt.sum, { l: r.links, s: r.h2.length, k: num(r.size / 1024, 1) });
      var row = function (k) { return function (x) { return [k, fill(lt.n[x], { n: r.n[x] }), lt.p[x]]; }; }; rowsTo($('[data-l]', lm), r.bad.map(row('bad')).concat(r.warn.map(row('warn')), r.info.map(row('info'))));
    });
    dl.addEventListener('click', function () { if (file) save('llms.txt', file); });
  }

  /* ── углеродный след ── */
  var cb = $('[data-cbx]');
  if (cb) {
    var bt = txt(cb), bw = $('#cb-w'), bn = $('#cb-n');
    live(cb, function () {
      var w = parseFloat(bw.value.replace(',', '.')), okw = /^\s*\d{1,3}([.,]\d+)?\s*$/.test(bw.value) && w >= .01 && w <= 100, n = C.money(bn.value), okn = n !== null && n > 0, ul = $('[data-rows]', cb);
      say('cb-e', !okw ? bt.badw : !okn ? bt.badn : '', [[bw, !okw], [bn, !okn]]); var sc = $$('.sc7 li', cb);
      if (!okw || !okn) { head(cb, ''); ul.textContent = ''; sc.forEach(function (x) { x.className = ''; x.removeAttribute('aria-current'); }); put('cb-out', '', bt.wait); return; }
      var r = C.carbon(w, n, val('cbg') === '1'), g = num(r.g, r.g < .1 ? 3 : 2), k = r.year, off = r.need && w - r.need, mb = function (x) { return num(x, 2); };
      head(cb, fill(bt.v, { g: g, m: r.grade }), /A|B/.test(r.grade) ? 'ok' : r.grade === 'F' ? 'bad' : 'warn');
      sc.forEach(function (x) { var on = x.textContent === r.grade; x.className = on ? 'is-me' : ''; if (on) x.setAttribute('aria-current', 'true'); else x.removeAttribute('aria-current'); });
      pairs(ul, [[bt.year, k >= 1000 ? num(k / 1000, 1) + ' ' + bt.t : num(k, k < 10 ? 1 : 0) + ' ' + bt.kg], [bt.gb, num(r.gb, r.gb < 10 ? 1 : 0) + ' ' + bt.gbu], r.next ? [fill(bt.need, { m: r.next }), fill(bt.needv, { n: mb(r.need), d: off >= 1 ? mb(off) + ' ' + bt.mb : num(Math.ceil(off * 1000)) + ' ' + bt.kb })] : [bt.top, bt.topv]]);
      put('cb-out', r.next ? fill(bt.task, { n: mb(r.need), w: mb(w), g: g, m: r.grade, x: r.next }) : fill(bt.best, { w: mb(w), m: r.grade }));
    });
  }

  /* ── цена простоя ── */
  var dc = $('[data-dcx]');
  if (dc) {
    var dt = txt(dc), cash = function (n) { n = Math.round(n); return ru ? num(n) + ' ₽' : '$' + num(n); };
    live(dc, function () {
      var g = function (k) { return $('#dc-' + k); }, all = 'mtsbphruyck'.split('').map(g), mo = C.money(g('m').value), mh = /^\s*(\d+(?:[.,]\d+)?)\s*(ч|час|часа|часов|h|hours?)\.?\s*$/i.exec(g('t').value), mi = mh ? Math.round(parseFloat(mh[1].replace(',', '.')) * 60) : C.money(g('t').value), err = '', bad = null;
      if (mo === null) { err = dt.badm; bad = g('m'); } else if (mi === null || mi < 1 || mi > 43200) { err = dt.badt; bad = g('t'); }
      var o = {}; 'sbphruyck'.split('').forEach(function (k) { var i = g(k), v = C.money(i.value), pct = /[sbk]/.test(k); o[k] = v; if (!err && (v === null || pct && v > 100)) { err = fill(pct ? dt.badp : dt.badn, { f: $('label[for="' + i.id + '"]').textContent }); bad = i; } });
      say('dc-e', err, all.map(function (i) { return [i, i === bad]; })); var big = $('[data-big]', dc), sub = $('[data-p]', dc), ul = $('[data-rows]', dc), viz = $('[data-viz]', dc); viz.textContent = ''; ul.textContent = '';
      if (err) { big.textContent = sub.textContent = ''; put('dc-out', '', dt.wait); work.cost = { err: err }; mirror(); return; }
      var q = { month: mo, min: mi, peak: +val('dcp'), share: o.s, back: o.b, people: o.p, hours: o.h, rate: o.r, contracts: o.c, credit: o.k, seen: o.u, watch: 5, times: o.y }, r = C.cost(q);
      var len = mi < 60 ? fill(dt.min, { n: num(mi) }) : (fill(dt.h, { n: num(Math.floor(mi / 60)) }) + (mi % 60 ? ' ' + fill(dt.min, { n: num(mi % 60) }) : ''));
      big.textContent = cash(r.total); sub.textContent = fill(dt.sub, { t: len, m: cash(r.minute) });
      var parts = [['a', dt.lost, r.lost - r.back], ['b', dt.team, r.team], ['c', dt.sla, r.sla]].filter(function (x) { return x[2] > 0; });
      var bars = function () { var u = el('ul', 'mo7'); parts.forEach(function (x) { var li = el('li'); li.appendChild(el('span', '', x[1])); li.appendChild(el('b', '', cash(x[2]))); var m = el('meter', 'mo7--' + x[0]); m.min = 0; m.max = 100; m.value = r.total ? x[2] / r.total * 100 : 0; m.setAttribute('aria-hidden', 'true'); li.appendChild(m); u.appendChild(li); }); return u; };
      viz.appendChild(bars()); var rows = [[dt.hour, cash(r.hour)], [dt.blind, cash(r.blind)], [dt.save, cash(r.save)], [fill(dt.year, { n: num(o.y) }), cash(r.year)]]; if (r.back) rows.unshift([dt.back, '−' + cash(r.back)]); pairs(ul, rows);
      var text = fill(dt.out, { t: len, total: cash(r.total), month: cash(mo), hour: cash(r.hour), peak: q.peak !== 1 ? dt.peak : '', lost: cash(r.lost - r.back), team: cash(r.team), sla: r.sla ? fill(dt.slal, { x: cash(r.sla) }) : '', seen: fill(dt.min, { n: num(Math.min(o.u, mi)) }), blind: cash(r.blind), save: cash(r.save), n: num(o.y), year: cash(r.year) });
      put('dc-out', text); work.cost = { k: '', v: cash(r.total), s: sub.textContent, viz: bars(), r: [[dt.hour, cash(r.hour)], [dt.crew, fill(dt.crewv, { p: num(o.p), h: num(o.h, o.h % 1 ? 1 : 0), r: cash(o.r) })], [dt.save, cash(r.save)]], t: text, in: len }; mirror();
    });
  }

  /* ── JSON ── */
  var fm = $('[data-fmx]');
  if (fm) {
    var ft = txt(fm), fv = $('#fm-v'), fb = $('#fm-b'), at = $('[data-at]', fm), fdl = $('[data-dl]', fm), out = '', full2 = '', timer;
    var size = function (s) { var n = new TextEncoder().encode(s).length; return n < 1024 ? num(n) + ' ' + ft.by : num(n / 1024, 1) + ' ' + ft.kb; };
    var why = function (r, s) { return /^\s*<(!doctype|html|head|body|\?xml)/i.test(s) ? ft.html : ft.err[r.err] || ft.err.value; };
    var step = function () {
      var s = fv.value, m = val('fmm'), strict = C.parse(s), r = strict.err ? C.parse(s, true) : strict, p = $('[data-p]', fm), ul = $('[data-l]', fm);
      $('[data-b]', fm).hidden = m !== 'diff'; $('[data-fmt]', fm).hidden = m === 'path' || m === 'diff'; at.hidden = true; p.textContent = ''; ul.textContent = ''; out = '';
      if (r.err) {
        var msg = why(r, s), place = fill(ft.stop, { l: r.line, c: r.col }); say('fm-e', r.err === 'empty' ? msg : place + '. ' + msg, [[fv, 1]]); head(fm, ''); put('fm-out', '', ft.wait); fdl.disabled = true;
        if (r.err !== 'empty' && msg !== ft.html) { at.hidden = false; at.textContent = r.row + '\n' + ' '.repeat(r.off); at.appendChild(el('mark', '', '^')); }
        work.json = { err: r.err === 'empty' || msg === ft.html ? msg : place + '. ' + msg }; mirror(); return;
      }
      var kinds = Object.keys(r.fix), n = C.stat(r.tree), ind = +val('fmi'), sort = $('[data-sort]', fm).checked, e = '', all = null;
      head(fm, kinds.length ? fill(ft.fixed, { n: kinds.length }) : ft.ok, kinds.length ? 'warn' : 'ok'); p.textContent = fill(ft.sum, { k: num(n.keys), i: num(n.items), d: n.depth });
      var rows = kinds.map(function (k) { return ['ok', ft.fix[k], fill(ft.times, { n: num(r.fix[k]) })]; }); if (r.dup.length) rows.push(['bad', fill(ft.warn.dup, { k: cut(r.dup[0].key, 40) }), ft.warn.dupp]); if (r.big) rows.push(['warn', fill(ft.warn.big, { n: num(r.big) }), ft.warn.bigp]);
      if (m === 'diff') {
        var b = C.parse(fb.value, true);
        if (b.err) { e = fill(ft.badB, { l: b.line, c: b.col, m: why(b, fb.value) }); head(fm, ''); p.textContent = ''; rows = []; }
        else { var d = C.jdiff(r.tree, b.tree), mark = { add: '+ ', drop: '- ', change: '~ ' }; head(fm, d.length ? fill(ft.dif, { n: d.length }) : ft.same, d.length ? 'warn' : 'ok'); p.textContent = ''; rows = d.slice(0, 50).map(function (x) { return [x.how === 'change' ? 'warn' : 'info', x.p, x.how === 'add' ? ft.add + ': ' + cut(x.b, 80) : x.how === 'drop' ? ft.drop + ': ' + cut(x.a, 80) : fill(ft.was, { a: cut(x.a, 80), b: cut(x.b, 80) })]; }); if (d.length > 50) p.textContent = fill(ft.cut, { n: 50 }); out = d.length ? d.map(function (x) { return mark[x.how] + x.p + ': ' + (x.how === 'change' ? x.a + ' → ' + x.b : x.b || x.a); }).join('\n') : ft.same; }
      } else out = m === 'min' ? C.print(r.tree, 0, sort) : m === 'path' ? (all = C.paths(r.tree, 200000)).slice(0, 5000).map(function (x) { return x[0] + ' = ' + x[1]; }).join('\n') : C.print(r.tree, ind, sort);
      full2 = ''; if (all && all.length > 5000) { p.textContent = fill(ft.cutp, { n: num(5000) }); full2 = all.map(function (x) { return x[0] + ' = ' + x[1]; }).join('\n'); }
      say('fm-e', e, [[fv, 0], [fb, !!e]]); rowsTo(ul, rows); put('fm-out', out, ft.wait); fdl.disabled = !out;
      var full = C.print(r.tree, 2), pre = el('pre', 'js7__g', full.length > 6000 ? full.slice(0, 6000) + '\n…' : full); pre.tabIndex = 0;
      var sec = C.secrets(r.tree), secr = sec.length && [fill(ft.warn.sec, { n: sec.length }), fill(ft.warn.secp, { k: cut(sec.slice(0, 5).join(', '), 90) })]; if (sec.length && !e) rowsTo(ul, [['warn'].concat(secr)].concat(rows));
      var note = []; if (sec.length) note.push(secr); if (r.dup.length) note.push([fill(ft.warn.dup, { k: cut(r.dup[0].key, 40) }), ft.warn.dupp]); if (r.big) note.push([fill(ft.warn.big, { n: num(r.big) }), ft.warn.bigp]);
      work.json = { k: kinds.length || note.length ? 'warn' : 'ok', v: kinds.length ? fill(ft.fixed, { n: kinds.length }) : ft.ok, s: strict.err ? fill(ft.first, { l: strict.line, c: strict.col }) + '. ' + ft.err[strict.err] + '.' : fill(ft.sum, { k: num(n.keys), i: num(n.items), d: n.depth }), viz: pre, r: [[ft.rep, kinds.map(function (k) { return ft.fix[k]; }).join(', ') || ft.none]].concat(note, [[ft.keys, num(n.keys)], [ft.size, size(full)]]), t: full, in: 'JSON' };
      work.dl = function () { save('data.json', full); }; mirror();
    };
    fm.addEventListener('change', step); fm.addEventListener('input', function () { clearTimeout(timer); if (fv.value.length + fb.value.length < 200000) step(); else timer = setTimeout(step, 400); }); step();
    fdl.addEventListener('click', function () { if (out) save(/^(path|diff)$/.test(val('fmm')) ? 'json.txt' : 'data.json', full2 || out); });
  }

  /* ── два адреса: второй тоже обязателен ── */
  var two = $('form[data-err2]');
  if (two) {
    var b2 = $('.opts input', two), e2 = $('#chk-err');
    two.addEventListener('submit', function (ev) { if (b2.value.trim() || !$('#chk-url').value.trim()) return; ev.preventDefault(); ev.stopImmediatePropagation(); e2.textContent = two.dataset.err2; b2.setAttribute('aria-invalid', 'true'); b2.focus(); }, true);
    b2.addEventListener('input', function () { if (b2.hasAttribute('aria-invalid')) { b2.removeAttribute('aria-invalid'); e2.textContent = ''; } });
  }

  /* ── первый экран: ответ встает на место примера. Страница никуда не уходит, ввод в адрес не попадает ── */
  var own = $('form[data-own]'), card = $('[data-mine]');
  if (own) {
    var kind = own.dataset.own, oi = $('#own-in'), o2 = $('#own-in2'), oe = $('#chk-err'), goal = $('#' + own.dataset.to), demo = card.previousElementSibling, asked = false, on = false;
    var clear = function () { oe.textContent = ''; [oi, o2].forEach(function (x) { if (x) x.removeAttribute('aria-invalid'); }); };
    var fail = function (m) { asked = on = false; card.hidden = true; demo.hidden = false; clear(); oe.textContent = m || oe.dataset.msg; var b = o2 && C.money(oi.value) !== null ? o2 : oi; b.setAttribute('aria-invalid', 'true'); b.focus(); };
    mirror = function () {
      if (!asked && !on) return; var w = work[kind]; if (!w) return;
      if (w.err) { if (asked) fail(w.err); else { on = false; card.hidden = true; demo.hidden = false; } return; }
      var vz = $('[data-own-viz]', card); on = true; clear();
      $('#own-v').textContent = w.v; card.dataset.k = w.k; $('#own-s').textContent = w.s; $('#own-t').textContent = w.t; $('[data-in]', card).textContent = w.in;
      vz.textContent = ''; vz.appendChild(w.viz); vz.hidden = false; pairs($('[data-rows]', card), w.r); card.hidden = false; demo.hidden = true;
      if (!asked) return; asked = false; $('#own-h').focus({ preventScroll: true });
      var top = card.getBoundingClientRect().top; if (top < 0 || top > innerHeight * .4) card.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    };
    var give = function () {
      if (!oi.value.trim()) { fail(); return; }
      var land = $('.stw [data-view="landing"]'), keep = oi.value, k2 = o2 && o2.value; if (land && document.body.dataset.view !== 'landing') { land.click(); oi.value = keep; if (o2) o2.value = k2; }
      asked = true; if (o2) $('#' + own.dataset.to2).value = k2.trim(); goal.value = kind === 'json' ? keep : keep.trim(); goal.dispatchEvent(new Event('change', { bubbles: true }));
    };
    own.addEventListener('submit', function (ev) { ev.preventDefault(); give(); }); own.addEventListener('input', clear);
    if (oi.tagName === 'TEXTAREA') oi.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); give(); } });
    $$('[data-fill]', own).forEach(function (b) { b.addEventListener('click', function () { oi.value = $('#' + b.dataset.fill).textContent; give(); }); });
    $$('[data-ex2]', own).forEach(function (b) { b.addEventListener('click', function () { o2.value = b.dataset.ex2; give(); }); });
    var dlo = $('[data-dl-own]', card); if (dlo) dlo.addEventListener('click', function () { work.dl(); });
  }
})();
