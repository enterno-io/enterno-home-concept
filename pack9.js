/* Девятый пакет инструментов: рабочие блоки и карточка результата. Расчеты в pack9-core.js. Все остается в браузере, запросов к серверу нет. */
(function () {
  'use strict';
  var C = window.P9;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var ru = document.documentElement.lang === 'ru';
  var val = function (n) { return $('input[name="' + n + '"]:checked').value; };
  var fill = function (s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return k in o ? o[k] : m; }); };
  var txt = function (x) { return JSON.parse(x.dataset.t); };
  var el = function (tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text !== undefined) x.textContent = text; return x; };
  var put = function (id, text, empty) { $('#' + id).textContent = text || empty || ''; $('[data-copy="' + id + '"]').disabled = !text; };
  var say = function (id, msg, boxes) { $('#' + id).textContent = msg || ''; boxes.forEach(function (b) { b[0].setAttribute('aria-invalid', String(!!b[1])); }); };
  var num = function (n, d) { return n.toLocaleString(ru ? 'ru-RU' : 'en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d === undefined ? 2 : d }); };
  var cut = function (s, n) { s = String(s); return s.length > n ? s.slice(0, n - 1) + '…' : s; };
  var row = function (s) { s = String(s); if (/^[=+\-@\t\r]/.test(s)) s = "'" + s; return '"' + s.replace(/"/g, '""') + '"'; };
  var csv = function (rows) { return rows.map(function (r) { return r.map(function (x) { return typeof x === 'number' ? String(x) : row(x); }).join(','); }).join('\n'); };
  var rowsTo = function (ul, rows, mark) {
    ul.textContent = '';
    rows.forEach(function (r) { var li = el('li', 'r6 r6--' + r[0]), d = el('div'); li.appendChild(el('span', 'r6__m', r[4] || mark[r[0]])); d.appendChild(el('b', '', r[1])); if (r[2]) d.appendChild(el('span', '', r[2])); if (r[3]) d.appendChild(el('small', '', r[3])); li.appendChild(d); ul.appendChild(li); });
  };
  var head = function (r, s, k, p) { var h = $('[data-h]', r); h.textContent = s || ''; h.dataset.k = k || ''; $('[data-p]', r).textContent = p || ''; if (!s) $('[data-l]', r).textContent = ''; };
  /* длинный ввод считаем после паузы, чтобы набор не тормозил */
  var live = function (r, areas, fn) { var T, go = function () { clearTimeout(T); if (areas.reduce(function (s, a) { return s + a.value.length; }, 0) < 100000) fn(); else T = setTimeout(fn, 400); }; r.addEventListener('change', go); r.addEventListener('input', go); fn(); };
  var M = ru ? { ok: 'Верно', warn: 'Проверить', bad: 'Исправить', info: 'К сведению' } : { ok: 'Good', warn: 'Check', bad: 'Fix', info: 'Note' };
  var work = {}, mirror = function () {};

  /* ── страница до и после обновления ── */
  var sg = $('[data-sgx]');
  if (sg) {
    var st = txt(sg), sa = $('#sg-a'), sb = $('#sg-b');
    live(sg, [sa, sb], function () {
      var a = C.isHtml(sa.value), code = +val('sgc'), b = code >= 400 || C.isHtml(sb.value), kind = val('sgs');
      say('sg-e', !a ? st.bada : !b ? st.badb : '', [[sa, !a], [sb, a && !b]]); if (!a || !b) { head(sg, ''); put('sg-out', '', st.wait); return; }
      var r = C.release(sa.value, sb.value, code), url = (r.was.canonical || r.now.canonical).replace(/[?#].*$/, ''), dom = C.host(url) || st.dom, show = function (k, v) { return k === 'schema' ? (v === '' ? '' : v) : typeof v === 'number' ? num(v) : v ? cut(v, 90) : st.no; };
      var line = function (x) { return x.k === 'schema' ? st.was + ': ' + st.yes + ', ' + st.now + ': ' + st.no : st.was + ': ' + show(x.k, x.a) + ', ' + st.now + ': ' + show(x.k, x.b); };
      head(sg, st.v[r.verdict], r.verdict === 'BLOCK' ? 'bad' : r.verdict === 'WARN' ? 'warn' : 'ok', fill(st.code, { n: r.exit }));
      rowsTo($('[data-l]', sg), r.list.length ? r.list.map(function (x) { return [x.lvl, st.k[x.k][0], line(x)]; }) : [['ok', st.same]], M);
      var api = 'https://enterno.io/api/v4/seo-guard', sh = function (ver, pad) { return ['API=' + api, 'KEY="X-API-Key: $ENTERNO_KEY"', 'curl -fsS -H "$KEY" -d domain=' + dom + ' -d version="' + ver + '" "$API?action=deployments"', 'for i in $(seq 40); do', '  sleep 15', '  R=$(curl -fsS -H "$KEY" "$API?action=verdict&domain=' + dom + '")', '  [ "$(echo "$R" | jq .data.pending)" = false ] && break', 'done', 'echo "$R" | jq .data', 'test "$(echo "$R" | jq .data.exit_code)" -lt 3'].map(function (l) { return pad + l; }).join('\n'); };
      put('sg-out', kind === 'gl' ? 'seo-check:\n  stage: .post\n  image: alpine\n  rules:\n    - if: $CI_COMMIT_BRANCH == "main"\n  script:\n    - |\n      apk add --no-cache curl jq\n' + sh('$CI_COMMIT_SHA', '      ')
        : kind === 'gha' ? '# ' + st.gha + '\n  seo-check:\n    needs: deploy\n    runs-on: ubuntu-latest\n    steps:\n      - env:\n          ENTERNO_KEY: ${{ secrets.ENTERNO_KEY }}\n        run: |\n' + sh('$GITHUB_SHA', '          ')
          : kind === 'sh' ? sh('$(git rev-parse HEAD)', '') : (url ? st.page + ': ' + url + '\n' : '') + st.v[r.verdict] + '\n\n' + (r.list.length ? r.list.map(function (x, i) { return i + 1 + '. ' + st.k[x.k][0] + '\n   ' + line(x) + '\n   ' + st.k[x.k][1] + '.'; }).join('\n') : st.nofix));
    });
  }

  /* ── два прайса ── */
  var rd = $('[data-rdx]');
  if (rd) {
    var rt = txt(rd), ra = $('#rd-a'), rb = $('#rd-b'), rn = $('#rd-n');
    live(rd, [ra, rb], function () {
      var r = C.moves(ra.value, rb.value), a = r.was.list.length, b = r.now.list.length, kind = val('rds'), who = rn.value.trim() || rn.defaultValue;
      say('rd-e', !a ? rt.bada : !b ? rt.badb : '', [[ra, !a], [rb, a && !b]]); if (!a || !b) { head(rd, ''); put('rd-out', kind === 'js' ? '// ' + rt.jsh + '\n' + rt.js : '', rt.wait); return; }
      var money = function (x) { var s = { RUB: '₽', RUR: '₽', USD: '$', EUR: '€' }[x.cur] || x.cur || '', n = num(x.price); return s === '$' && !ru ? s + n : n + (s ? '\u00a0' + s : ''); }, cnt = function (k) { return r.list.filter(function (x) { return x.k === k; }).length; }, pc = function (x) { return x.pc === null || x.pc === undefined ? '' : (x.pc > 0 ? '+' : '−') + num(Math.abs(x.pc), Math.abs(x.pc) < 10 ? 1 : 0) + '%'; };
      var rows = r.list.map(function (x) {
        var n = x.n || rt.noname; if (x.k === 'up' || x.k === 'down') return [x.k === 'up' ? 'bad' : 'ok', n + (pc(x) ? ': ' + pc(x) : ''), money(x.a) + ' → ' + money(x.b), '', rt.m[x.k]];
        if (x.k === 'new') return ['info', n, money(x.b), '', rt.m.new]; if (x.k === 'gone') return ['warn', n, money(x.a), '', rt.m.gone];
        if (x.k === 'cur') return ['warn', n + ': ' + rt.cur, money(x.a) + ' → ' + money(x.b), '', rt.m.warn]; if (x.k === 'mix') return ['warn', n + ': ' + rt.mix, fill(rt.mixp, { a: x.c[0], b: x.c[1] }), '', rt.m.warn];
        return ['info', rt[x.k], cut(x.a, 120) + ' → ' + cut(x.b, 120), '', rt.m.text];
      });
      head(rd, r.list.length ? fill(rt.h, { n: num(r.list.length) }) : rt.h0, r.list.length ? 'warn' : 'ok', r.list.length ? fill(rt.p, { u: cnt('up'), d: cnt('down'), n: cnt('new'), g: cnt('gone') }) : fill(rt.h0p, { n: num(r.same) }));
      rowsTo($('[data-l]', rd), rows.length ? rows : [['ok', rt.h0]], rt.m);
      put('rd-out', kind === 'js' ? '// ' + rt.jsh + '\n' + rt.js : kind === 'csv' ? csv([rt.cols].concat(r.list.filter(function (x) { return !/^(title|h1|desc)$/.test(x.k); }).map(function (x) { return [x.n || rt.noname, x.a ? x.a.price : '', x.b ? x.b.price : '', x.pc === null || x.pc === undefined ? '' : Math.round(x.pc * 10) / 10]; })))
        : fill(rt.dig, { c: who }) + '\n\n' + (rows.length ? rows.map(function (x) { return '• ' + x[4] + ': ' + x[1] + (x[2] ? ', ' + x[2] : ''); }).join('\n') + '\n\n' + rt.ask : rt.h0 + '.'));
    });
  }

  /* ── балл сайта и первое письмо ── */
  var al = $('[data-alx]');
  if (al) {
    var lt = txt(al), ad = $('#al-d'), an = $('#al-n');
    live(al, [], function () {
      var d = ad.value.trim(), on = $$('[data-aq]', al).filter(function (x) { return x.checked; }).map(function (x) { return x.dataset.aq; }), w = val('alw'), kind = val('als');
      say('al-e', d ? '' : lt.bad, [[ad, !d]]); if (!d || !on.length) { head(al, d ? lt.wait : ''); $('[data-l]', al).textContent = ''; put('al-out', '', d ? lt.wait : lt.bad); return; }
      var r = C.lead(on, w), it = function (k) { return lt.i[k]; }, up = function (s) { return s.charAt(0).toUpperCase() + s.slice(1); }, f = it(r.top[0]), serv = r.serv.map(function (k) { return lt.serv[k]; }).join(', '), rest = r.top.slice(1, 3).map(function (k) { return it(k)[0]; }).join('; ');
      head(al, fill(lt.h, { s: r.score, l: lt.lv[r.lvl] }), r.lvl === 'hot' ? 'bad' : r.lvl === 'warm' ? 'warn' : 'info', w === 'down' ? lt.down : w === 'stub' ? lt.stub : fill(lt.p, { o: r.opp, v: Math.round(r.v * 100) }));
      rowsTo($('[data-l]', al), r.top.map(function (k, i) { return [i ? 'info' : 'warn', up(it(k)[0]), it(k)[1], i ? '' : lt.first, fill(lt.pts, { n: C.LEAD[k][0] })]; }).concat([['ok', lt.off, serv, '', '→']]), M);
      var v = { d: d, n: an.value.trim() || an.defaultValue, a: f[0], w: f[1], c: f[2], m: rest ? fill(lt.more, { x: rest }) : '' };
      put('al-out', w === 'down' ? '' : kind === 'csv' ? csv([lt.cols, [d, r.score, lt.lv[r.lvl], on.map(function (k) { return it(k)[0]; }).join('; '), serv]]) : fill(kind === 'call' ? lt.call : lt.mail, v), lt.down);
    });
  }

  /* ── похожие имена ── */
  var bp = $('[data-bpx]');
  if (bp) {
    var bt = txt(bp), bv = $('#bp-v');
    /* подсвечиваем то, чем имя отличается: общее начало и общий конец не трогаем */
    var mark = function (x, name) { var c = el('code'), s = x.d, i = 0, j = 0; while (i < s.length && s[i] === name[i]) i++; while (j < s.length - i && j < name.length - i && s[s.length - 1 - j] === name[name.length - 1 - j]) j++; if (s.length - j - i < 1) { if (i) i--; else j--; } c.appendChild(document.createTextNode(s.slice(0, i))); c.appendChild(el('mark', '', s.slice(i, s.length - j))); c.appendChild(document.createTextNode(s.slice(s.length - j))); return c; };
    live(bp, [], function () {
      var r = C.twins(bv.value), kind = val('bps'), only = val('bpk'), ul = $('[data-l]', bp);
      say('bp-e', r.err ? bt[r.err] : '', [[bv, r.err]]); if (r.err) { head(bp, ''); put('bp-out', '', bt.wait); work.brand = { err: bt[r.err] }; mirror(); return; }
      var list = r.list.filter(function (x) { return only === 'all' || x.k === only; }), names = list.map(function (x) { return x.d; }).join('\n');
      head(bp, list.length ? fill(bt.h, { n: num(list.length) }) : bt.none, list.length ? 'info' : '', (r.sub ? bt.sub + ' ' : '') + bt.p); if (!list.length) ul.textContent = '';
      else { rowsTo(ul, list.slice(0, 8).map(function (x) { return ['info', x.d, bt.how[x.how], x.p, bt.kind[x.k]]; }).concat(list.length > 8 ? [['info', fill(bt.more, { n: num(list.length - 8) }), bt.morep, '', '…']] : []), M); $$('li b', ul).slice(0, Math.min(8, list.length)).forEach(function (b, i) { b.textContent = ''; b.appendChild(mark(list[i], r.name)); }); }
      var out = !list.length ? '' : kind === 'list' ? names : kind === 'csv' ? csv([bt.cols].concat(list.map(function (x) { return [x.d, x.p || x.d, bt.how[x.how]]; }))) : kind === 'mail' ? fill(bt.mail, { x: bt.who, d: r.name })
        : bt.cmd + '\nwhile read -r d; do\n  echo "== $d"\n  whois "$d" | grep -iE -m3 "registrar:|creat|no match|not found|no entries"\n  dig +short "$d" A\n  dig +short "$d" MX\n  sleep 2\ndone <<\'LIST\'\n' + list.map(function (x) { return x.p || x.d; }).join('\n') + '\nLIST';
      put('bp-out', out, bt.none);
      var viz = el('ul', 'bp9'); r.list.slice(0, 5).forEach(function (x) { var li = el('li', 'bp9--warn'), p = el('p'); p.appendChild(mark(x, r.name)); p.appendChild(el('small', '', bt.how[x.how])); li.appendChild(p); viz.appendChild(li); });
      var all = r.list.map(function (x) { return x.d; }).join('\n');
      work.brand = { k: 'info', v: fill(bt.h, { n: num(r.all) }), s: bt.own_s, viz: viz, r: ['zone', 'look', 'affix', 'typo'].map(function (k, i) { return [bt.rows[i], num(r.cnt[k])]; }), t: all, in: r.name };
      work.dl = function () { var a = el('a'); a.href = URL.createObjectURL(new Blob([all + '\n'], { type: 'text/plain' })); a.download = 'domains.txt'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000); }; mirror();
    });
  }

  /* ── карточка товара глазами программы ── */
  var am = $('[data-amx]');
  if (am) {
    var mt = txt(am), mv = $('#am-v');
    live(am, [mv], function () {
      var r = C.product(mv.value), kind = val('ams'), LOW = ['gtin', 'condition', 'until', 'rating', 'shipping'];
      say('am-e', r ? '' : mt.bad, [[mv, !r]]); if (!r) { head(am, ''); put('am-out', '', mt.wait); return; }
      var KEYS = ['name', 'price', 'currency', 'availability', 'sku', 'brand', 'image', 'description'], no = function (k) { return r.miss.indexOf(k) >= 0; }, low = LOW.filter(no), rows = [];
      if (r.bad) rows.push(['bad', mt.badj, mt.badjp]); KEYS.filter(no).forEach(function (k) { rows.push([r.hard.indexOf(k) >= 0 ? 'bad' : 'warn', mt.f[k], mt.w[k]]); }); if (r.canon === '') rows.push(['warn', mt.canon, mt.canonp]);
      KEYS.filter(function (k) { return !no(k); }).forEach(function (k) { rows.push(['ok', mt.f[k], cut(k === 'price' && r.amt !== null ? num(r.amt) : r.f[k], 90)]); }); if (r.found && low.length) rows.push(['info', mt.low, low.map(function (k) { return mt.f[k]; }).join(', ')]);
      head(am, r.found ? fill(mt.h, { s: r.score }) : mt.none, r.hard.length ? 'bad' : r.mid.length ? 'warn' : 'ok', r.found ? (r.hard.length ? fill(mt.p, { n: r.hard.length }) : mt.good) + (r.n > 1 ? ' ' + fill(mt.many, { n: r.n }) : '') : mt.nonep); rowsTo($('[data-l]', am), rows, mt.m);
      var ld = C.ld(r, mt.ph), need = r.hard.concat(r.mid);
      put('am-out', kind === 'ld' ? '<!-- ' + mt.stock + ' -->\n' + ld : kind === 'task' ? mt.task + '\n' + (need.length ? need.map(function (k, i) { return i + 1 + '. ' + mt.f[k] + '. ' + mt.w[k]; }).join('\n') : mt.good) + '\n\n' + ld + '\n\n' + mt.stock + '\n' + mt.done
        : fill(mt.ask, { f: KEYS.filter(function (k) { return !no(k); }).map(function (k) { return '- ' + mt.f[k] + ': ' + cut(r.f[k], 300); }).join('\n') || '- ' + mt.miss, m: r.miss.map(function (k) { return mt.f[k].toLowerCase(); }).join(', ') || '-' }));
    });
  }

  /* ── первый экран: ответ встает на место примера. Страница никуда не уходит, ввод в адрес не попадает ── */
  var own = $('form[data-own]'), card = $('[data-mine]');
  if (own) {
    var oi = $('#own-in'), oe = $('#chk-err'), goal = $('#' + own.dataset.to), demo = card.previousElementSibling, asked = false, on = false;
    var clear = function () { oe.textContent = ''; oi.removeAttribute('aria-invalid'); };
    var fail = function (m) { asked = on = false; card.hidden = true; demo.hidden = false; oe.textContent = m || oe.dataset.msg; oi.setAttribute('aria-invalid', 'true'); oi.focus(); };
    mirror = function () {
      if (!asked && !on) return; var w = work[own.dataset.own];
      if (w.err) { if (asked) fail(w.err); else { on = false; card.hidden = true; demo.hidden = false; } return; }
      var vz = $('[data-own-viz]', card), ul = $('[data-rows]', card); on = true; clear();
      $('#own-v').textContent = w.v; card.dataset.k = w.k; $('#own-s').textContent = w.s; $('#own-t').textContent = w.t; $('[data-in]', card).textContent = w.in; vz.textContent = ''; vz.appendChild(w.viz); vz.hidden = false;
      ul.textContent = ''; w.r.forEach(function (x) { var li = el('li'); li.appendChild(el('span', '', x[0])); li.appendChild(el('b', '', x[1])); ul.appendChild(li); }); card.hidden = false; demo.hidden = true;
      if (!asked) return; asked = false; $('#own-h').focus({ preventScroll: true });
      var top = card.getBoundingClientRect().top; if (top < 0 || top > innerHeight * .4) card.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    };
    var give = function () {
      if (!oi.value.trim()) { fail(); return; }
      var land = $('.stw [data-view="landing"]'), keep = oi.value; if (land && document.body.dataset.view !== 'landing') { land.click(); oi.value = keep; }
      asked = true; goal.value = keep.trim(); goal.dispatchEvent(new Event('change', { bubbles: true }));
    };
    own.addEventListener('submit', function (ev) { ev.preventDefault(); give(); }); own.addEventListener('input', clear);
    $$('[data-ex9]', own).forEach(function (b) { b.addEventListener('click', function () { oi.value = b.dataset.ex9; give(); }); });
    $('[data-dl-own]', card).addEventListener('click', function () { work.dl(); });
  }
})();
