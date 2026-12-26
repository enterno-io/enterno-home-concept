/* Шестой пакет инструментов: рабочие блоки и карточка результата. Расчеты — в pack6-core.js. Все остается в браузере, запросов к серверу нет. */
(function () {
  'use strict';
  var P = window.P6;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var ru = document.documentElement.lang === 'ru';
  var val = function (n) { return $('input[name="' + n + '"]:checked').value; };
  var fill = function (s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return k in o ? o[k] : m; }); };
  var txt = function (el) { return JSON.parse(el.dataset.t); };
  var el = function (tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text !== undefined) x.textContent = text; return x; };
  var put = function (id, text, empty) { $('#' + id).textContent = text || empty || ''; $('[data-copy="' + id + '"]').disabled = !text; };
  var say = function (id, box, msg) { $('#' + id).textContent = msg || ''; if (box) box.setAttribute('aria-invalid', String(!!msg)); };
  var live = function (r, fn) { r.addEventListener('change', fn); r.addEventListener('input', fn); fn(); };
  var date = function (ms) { return new Date(ms).toLocaleString(ru ? 'ru-RU' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZoneName: 'short' }); };
  var U = ru ? ['д', 'ч', 'мин', 'с'] : ['d', 'h', 'min', 's'];
  /* 3725 → «1 ч 2 мин»: две старшие части */
  var span = function (s) { s = Math.abs(Math.round(s)); var p = [Math.floor(s / 86400), Math.floor(s / 3600) % 24, Math.floor(s / 60) % 60, s % 60], o = []; p.forEach(function (n, i) { if (n && o.length < 2) o.push(n + ' ' + U[i]); }); return o.join(' ') || '0 ' + U[3]; };
  var save = function (name, text) { var a = el('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' })); a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000); };
  /* строка списка: вид (ok|warn|bad|info), название, пояснение, что сделать */
  var rowsTo = function (ul, rows) {
    ul.textContent = '';
    rows.forEach(function (r) { var li = el('li', 'r6 r6--' + r[0]); li.appendChild(el('span', 'r6__m', T6[r[0]])); var d = el('div'); d.appendChild(el('b', '', r[1])); if (r[2]) d.appendChild(el('span', '', r[2])); if (r[3]) d.appendChild(el('small', '', r[3])); li.appendChild(d); ul.appendChild(li); });
  };
  var T6 = ru ? { ok: 'Верно', warn: 'Поправить', bad: 'Ошибка', info: 'К сведению' } : { ok: 'Good', warn: 'Improve', bad: 'Error', info: 'Note' };
  var head = function (r, s, k) { var h = $('[data-h]', r); h.textContent = s || ''; h.dataset.k = k || ''; };
  var work = {};  /* ответ рабочего блока для карточки: {err} или {k, v, s, r, t, viz} */
  var mirror = function () {};

  /* ── cookie ── */
  var ck = $('[data-ckx]');
  if (ck) {
    var ct = txt(ck), cv = $('#ck-v');
    live(ck, function () {
      var r = P.cookies(cv.value), good = r.ok.length > 0, srv = val('cks');
      say('ck-e', cv, !cv.value.trim() || !good ? ct.empty : r.miss.length ? fill(ct.miss, { s: r.miss[0] }) : '');
      var bad = r.ok.filter(function (c) { return c.bad.length; }).length, warn = r.ok.filter(function (c) { return !c.bad.length && c.warn.length; }).length;
      head(ck, good ? fill(bad ? ct.hbad : warn ? ct.hwarn : ct.hok, { n: bad || warn, a: r.ok.length }) : '', bad ? 'bad' : warn ? 'warn' : 'ok');
      rowsTo($('[data-l]', ck), r.ok.map(function (c) {
        var why = c.bad.map(function (x) { return ct.bad[x]; }).concat(c.warn.map(function (x) { return ct.warn[x]; }));
        return [c.bad.length ? 'bad' : c.warn.length ? 'warn' : 'ok', c.name, ct.kind[c.kind] + (c.gone ? '. ' + ct.gone : c.days === null ? '. ' + ct.ses : '. ' + fill(ct.days, { d: c.days < 1 ? span(c.days * 86400) : Math.round(c.days) + ' ' + U[0] })), why.join(' ')];
      }));
      var q = function (s) { return "'" + s.replace(/\\/g, '\\\\').replace(/'/g, "\\'") + "'"; };
      var fx = r.ok.map(function (c) { return [c, P.cookie(P.cookieFix(c))]; }), o = '';
      if (srv === 'line') o = fx.map(function (x) { return P.cookieFix(x[0]); }).join('\n');
      if (srv === 'nginx') o = fx.map(function (x) { return 'proxy_cookie_flags ' + x[0].name + ' secure' + ('httponly' in x[1].a ? ' httponly' : '') + ' samesite=' + x[1].same + ';'; }).join('\n');
      if (srv === 'php') {
        var ses = fx.filter(function (x) { return x[0].name === 'PHPSESSID'; })[0], rest = fx.filter(function (x) { return x !== ses; });
        o = (ses ? ['; php.ini', 'session.cookie_secure = 1', 'session.cookie_httponly = 1', 'session.cookie_samesite = "' + (ses[1].same === 'none' ? 'None' : ses[1].same === 'strict' ? 'Strict' : 'Lax') + '"', 'session.use_strict_mode = 1', ''] : []).concat(rest.length ? ['<?php'] : []).concat(rest.map(function (x) {
          var a = x[1].a, c = x[0];
          return 'setcookie(' + q(c.name) + ', $value, [\n' + (c.days !== null ? "    'expires' => time() + " + Math.max(0, Math.round(Math.min(c.days, 400) * 86400)) + ',\n' : '') + "    'path' => " + q(a.path || '/') + ',\n' + (a.domain ? "    'domain' => " + q(a.domain) + ',\n' : '') + "    'secure' => true,\n    'httponly' => " + ('httponly' in a) + ",\n    'samesite' => " + q(x[1].same.charAt(0).toUpperCase() + x[1].same.slice(1)) + ',\n]);';
        })).join('\n');
      }
      put('ck-out', good ? o : '', ct.wait);
    });
  }

  /* ── CORS ── */
  var co = $('[data-cox]');
  if (co) {
    var cot = txt(co), oo = $('#co-o'), oh = $('#co-h');
    live(co, function () {
      var org = P.origin(oo.value), names = oh.value.split(/[\s,;]+/).filter(Boolean), okh = names.every(function (x) { return /^[!#$%&'*+.^_`|~0-9a-z-]+$/i.test(x); });
      var ans = P.headers($('#co-v').value), okv = ans.status > 0 || Object.keys(ans.h).length > 0; $('#co-v').setAttribute('aria-invalid', String(!okv));
      say('co-e', null, !org ? cot.badO : !okh ? cot.badH : !okv ? cot.badV : ''); oo.setAttribute('aria-invalid', String(!org)); oh.setAttribute('aria-invalid', String(!okh));
      var ul = $('[data-l]', co), on = function (k) { return $('[data-co="' + k + '"]', co).checked; };
      if (!org || !okh || !okv) { head(co, ''); ul.textContent = ''; put('co-out', '', cot.wait); return; }
      var q = { origin: org, method: val('com'), json: on('json'), auth: on('auth'), cred: on('cred'), custom: names }, r = P.cors(q, ans);
      head(co, r.fail ? cot.no : cot.yes, r.fail ? 'bad' : 'ok');
      var rows = [], cut = false;
      if (!r.pre) rows.push(['info', cot.k.nopre, cot.nopre]);
      r.steps.forEach(function (s) { if (cut) return; rows.push([s.ok ? 'ok' : 'bad', cot.k[s.k], s.ok ? fill(cot.ok[s.k], { o: org, m: r.method, h: r.need.join(', ') || cot.nohdr }) : fill(cot.fail[s.code], { o: org, m: r.method, h: (r.miss || []).join(', ') })]); if (!s.ok) cut = true; });
      r.warn.forEach(function (w) { rows.push(['warn', cot.k[w], cot.warn[w]]); });
      rowsTo(ul, rows); ul.classList.toggle('is-cut', cut);
      q.need = r.need; q.method = r.method;
      put('co-out', P.corsConf(q, val('cos')).replace('{rest}', '# ' + cot.rest));
    });
  }

  /* ── mixed content ── */
  var mx = $('[data-mxx]');
  if (mx) {
    var mt = txt(mx), mv = $('#mx-v');
    live(mx, function () {
      var s = mv.value, tag = /<[a-z]/i.test(s); say('mx-e', mv, tag ? '' : mt.empty);
      var f = tag ? P.mixed(s) : [], by = function (k) { return f.filter(function (x) { return x.how === k; }); }, b = by('block').length;
      head(mx, !tag ? '' : !f.length ? mt.none : b ? fill(mt.hbad, { n: b }) : mt.hup, b || by('form').length ? 'bad' : f.length ? 'warn' : 'ok');
      rowsTo($('[data-l]', mx), by('block').concat(by('form'), by('up')).slice(0, 30).map(function (x) { return [x.how === 'up' ? 'warn' : 'bad', x.tag + (x.n > 1 ? ' × ' + x.n : ''), x.url, mt.how[x.how]]; }));
      var hosts = {}; f.forEach(function (x) { hosts[x.host] = 1; }); hosts = Object.keys(hosts);
      var test = hosts.filter(function (h) { return /^[a-z0-9.-]+$/i.test(h); }).slice(0, 10).map(function (h) { return 'curl -sS -o /dev/null -w "%{http_code} ' + h + '\\n" https://' + h + '/'; });
      put('mx-out', !f.length ? '' : val('mxo') === 'html' ? P.mixedFix(s, f) : val('mxo') === 'csp' ? 'add_header Content-Security-Policy "upgrade-insecure-requests" always;' : test.join('\n'), tag ? mt.clean : mt.wait);
    });
  }

  /* ── письмо ── */
  var ml = $('[data-mlx]');
  if (ml) {
    var lt = txt(ml), lv = $('#ml-v');
    var route = function (m) {
      var ol = el('ol', 'rt6'), top = Math.max.apply(null, m.hops.map(function (h) { return h.wait || 0; }).concat(1));
      m.hops.slice(0, 12).forEach(function (h) {
        var li = el('li', 'rt6__i' + (h.wait > 60 ? ' is-slow' : '')); li.appendChild(el('b', '', h.by || h.from || lt.hid));
        li.appendChild(el('span', '', h.wait === null ? (h.at === null ? lt.notime : lt.start) : h.wait < -5 ? fill(lt.back, { t: span(h.wait) }) : '+' + span(Math.max(0, h.wait))));
        var m6 = el('meter', 'rt6__b'); m6.min = 0; m6.max = top; m6.value = Math.max(0, h.wait || 0); m6.setAttribute('aria-hidden', 'true'); li.appendChild(m6); ol.appendChild(li);
      });
      return ol;
    };
    live(ml, function () {
      var m = P.mail(lv.value); say('ml-e', lv, m ? '' : lt.empty);
      var ul = $('[data-l]', ml), rt = $('[data-route]', ml); rt.textContent = '';
      if (!m) { head(ml, ''); ul.textContent = ''; put('ml-out', '', lt.wait); work.mail = { err: lt.empty }; mirror(); return; }
      var pr = function (k) { var v = m.res[k], al = k === 'spf' ? m.alS : k === 'dkim' ? m.alD : v === 'pass'; return [!v ? 'info' : v === 'pass' ? (al ? 'ok' : 'warn') : 'bad', k.toUpperCase(), !v ? lt.no : v === 'pass' ? (k === 'dmarc' ? lt.pass : fill(al ? lt.own : lt.alien, { d: m.prop[k] || (k === 'spf' ? m.ret.domain : '') || '—' })) : fill(lt.res[v] || lt.res.any, { v: v })]; };
      var rows = [pr('spf'), pr('dkim'), pr('dmarc')], k = { ok: 'ok', bad: 'bad', other: 'warn', none: 'bad', unknown: 'info' }[m.verdict];
      rows.push([m.total === null ? 'info' : m.total > 300 ? 'warn' : 'ok', lt.way, m.total === null ? lt.notime : m.total < 0 ? lt.clock : fill(lt.took, { t: span(m.total), n: m.hops.length })]);
      if (m.replyOther) rows.push(['warn', 'Reply-To', fill(lt.reply, { d: m.reply.domain })]);
      if (m.hops.some(function (h) { return h.wait !== null && h.wait < -5; })) rows.push(['info', lt.clk, lt.clock]);
      head(ml, lt.v[m.verdict], k); rowsTo(ul, rows); if (m.hops.length) rt.appendChild(route(m));
      var rep = [lt.v[m.verdict], '', lt.f + ': ' + (m.from.mail || '—'), lt.sub + ': ' + (m.subject || '—'), 'Message-ID: ' + (m.id || '—'), ''].concat(rows.map(function (r) { return r[1] + ': ' + r[2]; }), ['', lt.way + ':'], m.hops.map(function (h, i) { return (i + 1) + '. ' + (h.by || h.from || lt.hid) + (h.at ? ', ' + new Date(h.at).toISOString().replace('.000Z', 'Z') : '') + (h.wait !== null ? ', ' + (h.wait < 0 ? '−' : '+') + span(h.wait) : ''); })).join('\n');
      put('ml-out', rep);
      work.mail = { k: k, v: lt.v[m.verdict], s: lt.vs[m.verdict], r: [[lt.f, m.from.mail || '—']].concat(rows.slice(0, 4).map(function (r) { return [r[1], r[2]]; }), m.replyOther ? [['Reply-To', m.reply.mail]] : []), t: rep, viz: m.hops.length > 1 ? route(m) : null, in: m.from.domain || lt.mail };
      mirror();
    });
  }

  /* ── ответ почтового сервера ── */
  var sm6 = $('[data-smx]');
  if (sm6) {
    var st = txt(sm6), sv = $('#sm-v');
    $$('[data-put]', sm6).forEach(function (b) { b.addEventListener('click', function () { sv.value = b.dataset.text; sv.dispatchEvent(new Event('input', { bubbles: true })); }); });
    live(sm6, function () {
      var r = P.smtp(sv.value); say('sm-e', sv, r ? '' : st.empty);
      var ul = $('[data-l]', sm6); ul.textContent = '';
      if (!r) { head(sm6, ''); $('[data-who]', sm6).textContent = ''; put('sm-out', '', st.wait); return; }
      var w = st.why[r.why];
      head(sm6, w.h, r.cls === 'ok' ? 'ok' : r.cls === 'later' ? 'warn' : 'bad');
      $('[data-who]', sm6).textContent = [[r.code || '', r.ext].filter(Boolean).join(' '), st.cls[r.cls], w.who].filter(Boolean).join('. ') + '.';
      w.do.forEach(function (x) { ul.appendChild(el('li', '', x)); });
      put('sm-out', w.out, st.nothing);
    });
  }

  /* ── DKIM ── */
  var dk = $('[data-dkx]');
  if (dk) {
    var dt = txt(dk), dd = $('#dk-d'), ds = $('#dk-s'), key = null, turn = 0;
    var names = function () { return { d: P.domain(dd.value), s: P.selector(ds.value) }; };
    var show = function () {
      var n = names(), f = val('dko'), full = n.s + '._domainkey.' + n.d, o = '';
      say('dk-e', null, !n.d ? dt.badD : !n.s ? dt.badS : ''); dd.setAttribute('aria-invalid', String(!n.d)); ds.setAttribute('aria-invalid', String(!n.s));
      var ready = key && n.d && n.s; $$('[data-dl]', dk).forEach(function (b) { b.disabled = !ready; });
      if (ready) o = f === 'zone' ? P.zone(full, key.rec) : f === 'od' ? ['# /etc/opendkim.conf', 'Mode sv', 'KeyTable /etc/opendkim/key.table', 'SigningTable refile:/etc/opendkim/signing.table', '', '# /etc/opendkim/key.table', full + ' ' + n.d + ':' + n.s + ':/etc/opendkim/keys/' + n.d + '/' + n.s + '.private', '', '# /etc/opendkim/signing.table', '*@' + n.d + ' ' + full].join('\n') : key.rec;
      put('dk-out', o, dt.wait);
      $('[data-name]', dk).textContent = ready ? full : '';
      head(dk, ready ? fill(dt.ready, { b: key.bits }) : '', 'ok');
      work.dkim = !n.d ? { err: dt.badD } : !n.s ? { err: dt.badS } : !key ? null : { k: 'ok', v: dt.h, s: dt.s, r: [[dt.type, 'TXT'], [dt.name, full], [dt.val, key.rec]], t: key.rec, in: n.d };
      mirror();
    };
    var make = function () {
      var my = ++turn, bits = +val('dkb'); key = null; show(); $('[data-name]', dk).textContent = dt.busy;
      return P.dkimKey(bits).then(function (k) { if (my !== turn) return; key = k; key.bits = bits; show(); }, function () { if (my === turn) { say('dk-e', null, dt.nocrypto); work.dkim = { err: dt.nocrypto }; mirror(); } });
    };
    dk.addEventListener('input', function (ev) { if (ev.target === dd || ev.target === ds || ev.target.name === 'dko') show(); });
    dk.addEventListener('change', function (ev) { if (ev.target.name === 'dkb') make(); });
    $('[data-new]', dk).addEventListener('click', make);
    var dl = function () { var n = names(); if (key && n.d && n.s) save(n.s + '.private', key.priv); };
    $('[data-dl]', dk).addEventListener('click', dl);
    work.newKey = make; work.dl = dl;
    var dc = $('#dk-c');
    live(dc, function () {
      var s = dc.value.trim(), r = s ? P.dkimRead(s) : null, ul = $('[data-c]', dk); ul.textContent = '';
      say('dk-e2', dc, s && !r ? dt.badR : ''); if (!r) return;
      rowsTo(ul, [[r.bad.length ? 'bad' : r.warn.length ? 'warn' : 'ok', r.bits ? r.k.toUpperCase() + ', ' + r.bits + ' ' + dt.bit : r.k.toUpperCase(), r.bad.concat(r.warn).map(function (x) { return dt.chk[x]; }).join(' ') || dt.fine]]);
    });
    make();
  }

  /* ── Open Graph ── */
  var og = $('[data-ogx]');
  if (og) {
    var gt = txt(og), F = { title: $('#og-t'), desc: $('#og-d'), url: $('#og-u'), img: $('#og-i') }, pic = null, more = {}, type = '', imgWas = '', pv = $('[data-pv]', og), im = $('img', pv);
    var draw = function () {
      var q = { title: F.title.value.trim(), desc: F.desc.value.trim(), url: F.url.value.trim(), img: F.img.value.trim(), type: type, more: F.img.value.trim() === imgWas ? more : Object.keys(more).reduce(function (o, k) { if (!/^(og|twitter):image:/.test(k)) o[k] = more[k]; return o; }, {}) }; if (pic) { q.w = pic.w; q.h = pic.h; q.kb = pic.kb; }
      var r = P.og(q), net = val('ogn'), host = ''; try { host = new URL(q.url).hostname; } catch (e) { host = ''; /* адрес еще не дописан */ }
      pv.dataset.net = net; pv.dataset.shape = pic && pic.w < 1.3 * pic.h ? 'sq' : 'wide';
      $('[data-pt]', pv).textContent = q.title || gt.nt; $('[data-pd]', pv).textContent = q.desc; $('[data-ph]', pv).textContent = host || gt.nh;
      im.hidden = !pic; if (pic && im.src !== pic.src) im.src = pic.src; $('[data-np]', pv).hidden = !!pic;
      rowsTo($('[data-l]', og), r.bad.map(function (x) { return ['bad', gt.n[x], gt.c[x]]; }).concat(r.warn.map(function (x) { return ['warn', gt.n[x], gt.c[x]]; })).concat(r.bad.length || r.warn.length ? [] : [['ok', gt.okh, gt.okp]]));
      head(og, r.bad.length ? gt.hbad : r.warn.length ? gt.hwarn : gt.hok, r.bad.length ? 'bad' : r.warn.length ? 'warn' : 'ok');
      put('og-out', q.title ? P.ogTags(q) : '', gt.wait);
    };
    var file = $('#og-f'), paste = $('#og-v');
    og.addEventListener('input', function (ev) {
      if (ev.target === file) return;
      if (ev.target === paste) {
        var m = P.meta(paste.value), any = Object.keys(m).length > 0; say('og-e2', paste, paste.value.trim() && !any ? gt.badv : ''); if (!any) return;
        type = m['og:type'] || ''; more = {}; Object.keys(m).forEach(function (k) { if (/^(og|article|product|profile|book):|^twitter:(site|creator|card|image:alt)$/.test(k) && !/^og:(type|title|description|url|image(:(url|secure_url))?)$/.test(k)) more[k] = m[k]; });
        F.title.value = m['og:title'] || m.title || ''; F.desc.value = m['og:description'] || m.description || ''; F.url.value = m['og:url'] || m.canonical || ''; F.img.value = imgWas = m['og:image'] || '';
      }
      draw();
    });
    file.addEventListener('change', function () {
      var f = file.files[0]; say('og-e', file, ''); if (!f) { pic = null; draw(); return; }
      var u = URL.createObjectURL(f), i = new Image();
      i.onload = function () { if (pic) URL.revokeObjectURL(pic.src); pic = { src: u, w: i.naturalWidth, h: i.naturalHeight, kb: f.size / 1024 }; draw(); };
      i.onerror = function () { URL.revokeObjectURL(u); pic = null; say('og-e', file, gt.badf); draw(); };
      i.src = u;
    });
    draw();
  }

  /* ── JWT ── */
  var jw = $('[data-jwx]');
  if (jw) {
    var jt = txt(jw), jv = $('#jw-t'), jk = $('#jw-k'), run = 0;
    var bar = function (o) {
      var d = el('div', 'jb6'), a = o.iat !== null ? o.iat : o.nbf; if (o.state === 'wrong' || a === null || o.exp === null || o.exp <= a) return null;
      var m = el('meter'); m.min = 0; m.max = 100; m.value = Math.max(0, Math.min(100, (Date.now() / 1000 - a) / (o.exp - a) * 100)); m.setAttribute('aria-hidden', 'true');
      d.appendChild(m); var p = el('p'); p.appendChild(el('span', '', date(a * 1000))); p.appendChild(el('span', '', date(o.exp * 1000))); d.appendChild(p); return d;
    };
    var short = function (v) { var s = typeof v === 'string' ? v : JSON.stringify(v); return s.length > 80 ? s.slice(0, 77) + '…' : s; };
    var term = function (o, viz) { var h = fill(jt.state[o.state], { t: o.left === null ? '' : span(o.left) }), k = o.bad.length || o.state === 'dead' ? 'bad' : o.state === 'live' ? 'ok' : 'warn', b = bar(o); head(jw, h, k); viz.textContent = ''; if (b) viz.appendChild(b); return [h, k]; };
    var step = function () {
      var o = P.jwt(jv.value), my = ++run, ul = $('[data-l]', jw), viz = $('[data-viz]', jw), seg = $('[data-seg]', jw); viz.textContent = ''; seg.textContent = '';
      say('jw-e', jv, o.err ? jt.err[o.err] : '');
      if (o.err) { head(jw, ''); ul.textContent = ''; $('[data-sig]', jw).textContent = ''; put('jw-out', '', jt.wait); work.jwt = { err: jt.err[o.err] }; mirror(); return; }
      o.parts.forEach(function (x, i) { if (i) seg.appendChild(document.createTextNode('.')); seg.appendChild(el('span', 'jp6--' + i, x)); });
      var hk = term(o, viz), h = hk[0], k = hk[1], hard = o.bad.length > 0;
      rowsTo(ul, o.bad.map(function (x) { return ['bad', jt.n[x], fill(jt.c[x], { k: o.leak.join(', ') })]; }).concat(o.warn.map(function (x) { return ['warn', jt.n[x], jt.c[x]]; })).concat(o.bad.length || o.warn.length ? [] : [['ok', jt.okh, jt.okp]]));
      var js = JSON.stringify(o.h, null, 2) + '\n\n' + JSON.stringify(o.b, null, 2); put('jw-out', js);
      var claims = Object.keys(o.b).map(function (c) { var v = o.b[c]; return [c, /^(exp|iat|nbf|auth_time)$/.test(c) && typeof v === 'number' && Math.abs(v) < 1e11 ? date(v * 1000) : short(v)]; });
      work.jwt = { k: k, v: h, s: hard ? o.bad.map(function (x) { return jt.n[x]; }).join('. ') + '.' : jt.sigq, r: [[jt.alg, o.alg || '—']].concat(claims.slice(0, 7)), t: js, viz: bar(o), in: 'JWT' };
      mirror();
      P.jwtVerify(o, jk.value, $('[data-b64]', jw).checked).then(function (c) { if (my !== run) return; var s = $('[data-sig]', jw); s.textContent = jt.sig[c]; s.dataset.k = c === 'ok' ? 'ok' : c === 'nokey' ? '' : 'bad'; });
    };
    live(jw, step); setInterval(function () { if (!document.hidden && document.activeElement !== jv && document.activeElement !== jk) { var lv = $$('[aria-live],[role="status"]', jw); lv.forEach(function (x) { x.dataset.was = x.getAttribute('aria-live') || ''; x.setAttribute('aria-live', 'off'); }); var o = P.jwt(jv.value); if (!o.err) term(o, $('[data-viz]', jw)); setTimeout(function () { lv.forEach(function (x) { if (x.dataset.was) x.setAttribute('aria-live', x.dataset.was); else x.removeAttribute('aria-live'); }); }, 1000); } }, 30000);
  }

  /* ── первый экран: ответ встает на место примера. Страница никуда не уходит, ввод в адрес не попадает ── */
  var own = $('form[data-own]'), card = $('[data-mine]');
  if (own) {
    var kind = own.dataset.own, oi = $('#own-in'), oe = $('#chk-err'), goal = $('#' + own.dataset.to), demo = card.previousElementSibling, asked = false, on = false;
    var fail = function (m) { asked = on = false; card.hidden = true; demo.hidden = false; oe.textContent = m || oe.dataset.msg; oi.setAttribute('aria-invalid', 'true'); oi.focus(); };
    mirror = function () {
      if (!asked && !on) return;
      var w = work[kind]; if (!w) return;                      /* ключ еще создается */
      if (w.err) { if (asked) fail(w.err); else { on = false; card.hidden = true; demo.hidden = false; } return; }
      var ul = $('[data-rows]', card), vz = $('[data-own-viz]', card);
      on = true; oe.textContent = ''; oi.removeAttribute('aria-invalid');
      $('#own-v').textContent = w.v; card.dataset.k = w.k; $('#own-s').textContent = w.s || ''; $('#own-t').textContent = w.t; $('[data-in]', card).textContent = w.in;
      vz.textContent = ''; if (w.viz) vz.appendChild(w.viz); vz.hidden = !w.viz;
      ul.textContent = ''; w.r.forEach(function (x) { var li = el('li'); li.appendChild(el('span', '', x[0])); li.appendChild(el('b', '', x[1])); ul.appendChild(li); });
      card.hidden = false; demo.hidden = true;
      if (!asked) return;
      asked = false; $('#own-h').focus({ preventScroll: true });
      var top = card.getBoundingClientRect().top;
      if (top < 0 || top > innerHeight * .4) card.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    };
    var give = function () {
      if (!oi.value.trim()) { fail(); return; }
      var land = $('.stw [data-view="landing"]'), keep = oi.value; if (land && document.body.dataset.view !== 'landing') { land.click(); oi.value = keep; }
      asked = true; goal.value = keep.trim(); goal.dispatchEvent(new Event('input', { bubbles: true }));
      if (kind === 'dkim' && asked) mirror();
    };
    own.addEventListener('submit', function (ev) { ev.preventDefault(); give(); });
    oi.addEventListener('input', function () { oi.removeAttribute('aria-invalid'); oe.textContent = ''; });
    if (oi.tagName === 'TEXTAREA') oi.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); give(); } });
    $$('[data-fill]', own).forEach(function (b) { b.addEventListener('click', function () { oi.value = $('#' + b.dataset.fill).textContent; give(); }); });
    $$('[data-ex]', own).forEach(function (b) { b.addEventListener('click', function () { oi.value = b.dataset.ex; give(); }); });
    var dlo = $('[data-dl-own]', card); if (dlo) dlo.addEventListener('click', function () { work.dl(); });
  }
})();
