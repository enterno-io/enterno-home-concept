/* Седьмой пакет: расчеты без страницы. Наружу отдает коды, тексты лежат в p7_*.py. Проверка: node tests/pack7-core.js */
(function (root) {
  'use strict';
  var C = {};
  var lines = function (s) { return String(s).replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n').split('\n'); };
  var has = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
  /* 1.30.7 против 1.31.9: сравниваем числами, а не строкой */
  var cmp = function (a, b) { var x = a.split('.').map(Number), y = b.split('.').map(Number); for (var i = 0; i < 3; i++) { var d = (x[i] || 0) - (y[i] || 0); if (d) return d < 0 ? -1 : 1; } return 0; };
  C.cmp = cmp;

  /* ── ответ сервера: curl -I, curl -v, вкладка «Сеть». Берем последний ответ цепочки ── */
  C.resp = function (text) {
    var a = lines(text), v = a.some(function (l) { return /^< /.test(l); }), r = { status: 0, h: Object.create(null), n: 0 }, body = false;
    a.forEach(function (l) {
      if (v) { if (!/^<( |$)/.test(l)) return; l = l.replace(/^< ?/, ''); }
      var m = /^HTTP\/[\d.]+\s+(\d{3})/.exec(l);
      if (m) { r = { status: +m[1], h: Object.create(null), n: 0 }; body = false; return; }
      if (!l.trim()) { if (r.status) body = true; return; }
      if (body) return;
      var i = l.indexOf(':', l.charAt(0) === ':' ? 1 : 0), k = i > 0 ? l.slice(0, i).trim().toLowerCase() : '';
      if (k === ':status') { r.status = +l.slice(i + 1) || 0; return; }
      if (!/^[!#$%&'*+.^_`|~0-9a-z-]+$/.test(k)) return;
      (r.h[k] = r.h[k] || []).push(l.slice(i + 1).trim()); r.n++;
    });
    return r;
  };
  /* меняются на каждом ответе и ничего не значат */
  var NOISE = /^(date|age|expires|last-modified|etag|content-length|connection|keep-alive|transfer-encoding|x-request-id|request-id|x-correlation-id|x-trace-id|traceparent|x-runtime|x-response-time|server-timing|cf-ray|x-amz-cf-id|x-amz-cf-pop|x-amz-request-id|x-amz-id-2|x-served-by|x-timer|x-cache|x-cache-hits|x-cache-status|cf-cache-status|via|report-to|nel|alt-svc|x-varnish|x-vercel-id)$/;
  var SEC = /^(strict-transport-security|content-security-policy|x-frame-options|x-content-type-options|referrer-policy|permissions-policy|cross-origin-(opener|embedder|resource)-policy)$/;
  var CACHE = /^(cache-control|vary|pragma|surrogate-control|cdn-cache-control)$/;
  var dirs = function (s) { var o = Object.create(null); s.split(';').forEach(function (x) { var p = x.trim().split(/\s+/); if (p[0] && !(p[0].toLowerCase() in o)) o[p[0].toLowerCase()] = p.slice(1); }); return o; };
  var age = function (s) { var m = /max-age\s*=\s*"?(\d+)/i.exec(s || ''); return m ? +m[1] : null; };
  var ck = function (list) { var o = Object.create(null); (list || []).forEach(function (l) { var p = l.split(';'), n = p[0].split('=')[0].trim(); if (n) { o[n] = p.slice(1).map(function (x) { return x.trim().split('=')[0].toLowerCase(); }); o[n].ss = (/;\s*samesite=(\w+)/i.exec(l) || [])[1] || ''; } }); return o; };
  /* A — как должно быть, B — что проверяем. Строка: {k, a, b, how: add|drop|change, sev: bad|warn|info, why} */
  var soft = function (x, y) { var r = function (l) { return { strict: 3, lax: 2, none: 1 }[l.ss.toLowerCase()] || 0; }; return r(x) > r(y) && r(y) > 0; };
  C.diff = function (A, B) {
    var rows = [], noise = [], same = 0, keys = Object.keys(A.h).concat(Object.keys(B.h).filter(function (k) { return !(k in A.h); }));
    var add = function (k, a, b, sev, why) { rows.push({ k: k, a: a, b: b, how: a === null ? 'add' : b === null ? 'drop' : 'change', sev: sev, why: why }); };
    if (A.status && B.status) { if (A.status !== B.status) add('status', String(A.status), String(B.status), B.status >= 400 || (B.status >= 300) !== (A.status >= 300) ? 'bad' : 'warn', 'status'); else same++; }
    keys.forEach(function (k) {
      var a = k in A.h ? A.h[k].join(', ') : null, b = k in B.h ? B.h[k].join(', ') : null;
      if (k === 'set-cookie') {
        var x = ck(A.h[k]), y = ck(B.h[k]), d = 0;
        Object.keys(x).forEach(function (n) { if (!(n in y)) { d++; add('set-cookie: ' + n, x[n].join('; ') || '—', null, 'info', 'ckgone'); return; } var lost = ['secure', 'httponly', 'samesite'].filter(function (f) { return x[n].indexOf(f) >= 0 && y[n].indexOf(f) < 0; }); if (soft(x[n], y[n])) { lost.push('samesite'); [x[n], y[n]].forEach(function (l) { l[l.indexOf('samesite')] = 'samesite=' + l.ss.toLowerCase(); }); } if (lost.length) { d++; add('set-cookie: ' + n, x[n].join('; '), y[n].join('; ') || '—', 'bad', 'ckflag'); } });
        Object.keys(y).forEach(function (n) { if (!(n in x)) { d++; add('set-cookie: ' + n, null, y[n].join('; ') || '—', 'info', 'cknew'); } });
        if (!d) same++; return;
      }
      if (a === b) { same++; return; }
      if (NOISE.test(k)) { noise.push(k); return; }
      if (k === 'x-robots-tag') { var ni = closed(b) && !closed(a); add(k, a, b, ni ? 'bad' : 'warn', ni ? 'noindex' : 'robots'); return; }
      if (SEC.test(k)) {
        if (b === null) { add(k, a, b, 'bad', 'secgone'); return; }
        if (a === null) { add(k, a, b, 'info', 'secnew'); return; }
        if (k === 'strict-transport-security') { add(k, a, b, (age(b) || 0) < (age(a) || 0) || /includesubdomains/i.test(a) && !/includesubdomains/i.test(b) ? 'warn' : 'info', (age(b) || 0) < (age(a) || 0) ? 'hsts' : 'other'); return; }
        if (k === 'content-security-policy') { var p = dirs(a), q = dirs(b), weak = Object.keys(p).some(function (n) { return !(n in q); }) || Object.keys(q).some(function (n) { return n in p && q[n].some(function (s) { return /^('unsafe-inline'|'unsafe-eval'|\*|https?:|data:)$/i.test(s) && p[n].indexOf(s) < 0; }); }); add(k, a, b, weak ? 'bad' : 'warn', weak ? 'cspweak' : 'csp'); return; }
        add(k, a, b, 'warn', 'other'); return;
      }
      if (k === 'cache-control') { var no = /no-store|no-cache|private/i, na = no.test(a || ''), nb = no.test(b || ''); add(k, a, b, na && !nb ? 'bad' : 'warn', na && !nb ? 'cachepub' : !na && nb ? 'cacheoff' : 'cache'); return; }
      if (CACHE.test(k)) { add(k, a, b, 'warn', k === 'vary' ? 'vary' : 'cache'); return; }
      if (k === 'content-encoding') { add(k, a, b, b === null ? 'warn' : 'info', b === null ? 'zip' : 'other'); return; }
      if (k === 'location') { add(k, a, b, 'warn', 'loc'); return; }
      if (k === 'content-type') { add(k, a, b, 'warn', 'type'); return; }
      if (/^access-control-/.test(k)) { add(k, a, b, 'warn', 'cors'); return; }
      add(k, a, b, 'info', 'other');
    });
    var w = { bad: 0, warn: 1, info: 2 };
    rows = rows.map(function (r, i) { return [r, i]; }).sort(function (x, y) { return w[x[0].sev] - w[y[0].sev] || x[1] - y[1]; }).map(function (x) { return x[0]; });
    var n = function (s) { return rows.filter(function (r) { return r.sev === s; }).length; };
    return { rows: rows, noise: noise, same: same, bad: n('bad'), warn: n('warn'), info: n('info') };
  };

  /* ── страница по исходному коду: что видит поиск до запуска скриптов ── */
  var ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', laquo: '«', raquo: '»', mdash: '—', ndash: '–' };
  var ent = function (s) { return s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, function (m, e) { if (e.charAt(0) === '#') { var n = /^#x/i.test(e) ? parseInt(e.slice(2), 16) : +e.slice(1); return n > 0 && n < 0x110000 ? String.fromCodePoint(n) : m; } return has(ENT, e.toLowerCase()) ? ENT[e.toLowerCase()] : m; }); };
  /* хвост после последней «>» не трогаем: тегов в нем нет, а поиск по нему квадратичный */
  var clean = function (s) { var z = s.lastIndexOf('>') + 1; return ent(s.slice(0, z).replace(/<[^>]*>/g, ' ') + s.slice(z)).replace(/\s+/g, ' ').trim(); };
  var attrs = function (t) { var o = Object.create(null), re = /([^\s"'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g, m; t = t.replace(/^<\S+/, ''); while ((m = re.exec(t))) { var k = m[1].toLowerCase(); if (!(k in o)) o[k] = ent(m[2] !== undefined ? m[2] : m[3] !== undefined ? m[3] : m[4] || ''); } return o; };
  /* запрет индексации — отдельное слово, а не часть max-image-preview:none */
  var closed = function (s) { return String(s || '').split(',').some(function (x) { return /^(?:(?!max-)[\w-]+:\s*)?(noindex|none)$/i.test(x.trim()); }); };
  var uncomment = function (s) { var o = '', i = 0, a, z; while ((a = s.indexOf('<!--', i)) >= 0) { o += s.slice(i, a) + ' '; z = s.indexOf('-->', a + 4); if (z < 0) return o; i = z + 3; } return o + s.slice(i); };
  C.page = function (html) {
    var s = uncomment(String(html)).replace(/data:[^"'\s)>]{200,}/g, 'data:');
    if (!/<(html|head|title|meta|body|h1)\b/i.test(s)) return null;
    var ld = [], lm, lr = /<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi, broken = 0;
    while ((lm = lr.exec(s))) { if (!/application\/ld\+json/i.test(lm[1])) continue; try { var walk = function (x) { if (Array.isArray(x)) x.forEach(walk); else if (x && typeof x === 'object') { if (x['@type']) ld = ld.concat(x['@type']); if (x['@graph']) walk(x['@graph']); } }; walk(JSON.parse(lm[2])); } catch (e) { broken++; } }
    s = s.replace(/<(script|style|noscript|template|svg)\b[\s\S]*?<\/\1\s*>/gi, ' ');
    /* теги ищем проходом по тексту, а не выражением: на оборванных кавычках выражение зависало на секунды */
    var tags = function (n) {
      var out = [], re = new RegExp('<' + n + '\\b', 'gi'), stopAt = /["'>]/g, m;
      while ((m = re.exec(s))) {
        var a = m.index + m[0].length, plain = s.indexOf('>', a), k = a, q, c, stop = Math.min(s.length, a + 8000);
        if (plain < 0) break;
        if (plain >= stop) continue;
        while (k < stop) {
          stopAt.lastIndex = k; q = stopAt.exec(s);
          if (!q || q.index >= stop) { k = stop; break; }
          if (q[0] === '>') { k = q.index; break; }
          c = s.indexOf(q[0], q.index + 1); k = c < 0 ? stop : c + 1;
        }
        if (k >= stop) k = plain;
        out.push(attrs(s.slice(m.index, k + 1))); re.lastIndex = k + 1;
      }
      return out;
    };
    var meta = tags('meta'), get = function (k, v) { var x = meta.filter(function (m) { return (m[k] || '').toLowerCase() === v; })[0]; return x ? (x.content || '').replace(/\s+/g, ' ').trim() : ''; };
    var t = /<title\b[^>]*>([\s\S]*?)<\/title\s*>/i.exec(s), h1 = (s.match(/<h1\b[^>]*>[\s\S]*?<\/h1\s*>/gi) || []).map(clean), can = tags('link').filter(function (l) { return /(^|\s)canonical(\s|$)/i.test(l.rel || ''); })[0], img = tags('img');
    var body = clean(s.replace(/<head\b[\s\S]*?<\/head\s*>/i, ' ').replace(/<title\b[\s\S]*?<\/title\s*>/i, ' '));
    return { title: t ? clean(t[1]) : '', desc: get('name', 'description'), h1: h1, canonical: can ? can.href || '' : '', viewport: !!get('name', 'viewport'), noindex: closed(get('name', 'robots')), lang: (tags('html')[0] || {}).lang || '', og: meta.filter(function (m) { return /^og:/i.test(m.property || ''); }).length, ogimg: !!get('property', 'og:image'), ld: ld.filter(function (x, i) { return ld.indexOf(x) === i; }), broken: broken, h2: (s.match(/<h2\b/gi) || []).length, img: img.length, noalt: img.filter(function (m) { return !('alt' in m); }).length, words: (body.match(/[\p{L}\p{N}]+/gu) || []).length };
  };
  /* строки сравнения: win a|b|'' — у кого этот пункт в порядке, а у другого нет */
  C.versus = function (a, b) {
    var L = function (s, lo, hi) { return s.length >= lo && s.length <= hi; }, r = [], put = function (k, x, y, ox, oy) { r.push({ k: k, a: x, b: y, oka: ox, okb: oy, win: ox && !oy ? 'a' : oy && !ox ? 'b' : '' }); };
    put('index', a.noindex, b.noindex, !a.noindex, !b.noindex);
    put('title', a.title, b.title, L(a.title, 20, 70), L(b.title, 20, 70)); put('desc', a.desc, b.desc, L(a.desc, 70, 200), L(b.desc, 70, 200));
    put('h1', a.h1, b.h1, a.h1.length === 1 && !!a.h1[0], b.h1.length === 1 && !!b.h1[0]); put('canonical', a.canonical, b.canonical, !!a.canonical, !!b.canonical);
    put('viewport', a.viewport, b.viewport, a.viewport, b.viewport); put('lang', a.lang, b.lang, !!a.lang, !!b.lang); put('og', a.og, b.og, a.ogimg, b.ogimg);
    put('ld', a.ld, b.ld, a.ld.length > 0 && !a.broken, b.ld.length > 0 && !b.broken); put('alt', [a.noalt, a.img], [b.noalt, b.img], !a.noalt, !b.noalt); put('words', a.words, b.words, true, true); put('h2', a.h2, b.h2, true, true);
    return r;
  };

  /* номера пакетов, в которых исправление уже есть, хотя основной номер версии старый: ubuntu.com/security, security-tracker.debian.org (26.12.2026) */
  C.PKG = {
    php: [['8.1.2-1ubuntu2.', 28, 'Ubuntu 22.04'], ['8.3.6-0ubuntu0.24.04.', 13, 'Ubuntu 24.04'], ['8.5.4-0ubuntu1.', 5, 'Ubuntu 26.04']],
    nginx: [['1.18.0-6ubuntu14.', 23, 'Ubuntu 22.04'], ['1.24.0-2ubuntu7.', 20, 'Ubuntu 24.04'], ['1.28.3-2ubuntu1.', 13, 'Ubuntu 26.04'], ['1.22.1-9+deb12u', 12, 'Debian 12']]
  };
  /* tail — номер пакета целиком. Ubuntu и nginx в Debian сверяем по таблице; RHEL 9 — по номеру сборки */
  var pkg = function (kind, tail) {
    var hit = null; C.PKG[kind].forEach(function (x) { var m = tail.indexOf(x[0]) === 0 ? /^\d+/.exec(tail.slice(x[0].length)) : null; if (m) hit = { full: x[0] + m[0], need: x[0] + x[1], os: x[2], ok: +m[0] >= x[1] }; });
    var r = kind === 'nginx' && /^1\.20\.1-(\d+)\.el9(?:_(\d+))?(?:\.(\d+))?/.exec(tail);
    /* у веток с продленной поддержкой (el9_2, el9_4) своя нумерация: по ней судить нельзя */
    if (r && !(+r[1] < 32 && r[2])) hit = { full: r[0], need: '1.20.1-32.el9_9.2', os: 'RHEL 9', ok: +r[1] > 32 || +r[1] === 32 && (+(r[2] || 0) > 9 || +(r[2] || 0) === 9 && +(r[3] || 0) >= 2) };
    /* Debian и sury ставят новый выпуск PHP целиком, без переноса правок в старый номер */
    var d = kind === 'php' && /^(8\.[2-5]\.\d+)-[^\s]*(?:deb(\d+)|sury|remi)[^\s]*/.exec(tail);
    if (d && !hit) { var f = C.PHP[d[1].split('.').slice(0, 2).join('.')]; hit = { full: d[0], need: f, os: d[2] ? 'Debian ' + d[2] : /remi/.test(d[0]) ? 'Remi' : 'Sury', ok: cmp(d[1], f) >= 0 }; }
    return hit;
  };
  /* в выводе бывает несколько пакетов: отвечаем по худшему. Номер без пакета уступает пакету той же версии */
  var worst = function (list, rank) {
    var known = list.filter(function (o) { return o.pkg; }).map(function (o) { return o.ver; });
    return list.filter(function (o) { return o.state !== 'maybe' || known.indexOf(o.ver) < 0; }).map(function (o, i) { return [rank.indexOf(o.state), i, o]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; })[0][2];
  };
  var each = function (re, s) { var m, a = []; re.lastIndex = 0; while ((m = re.exec(s)) && a.length < 500) a.push(m); return a; };

  /* ── PHP: CVE-2026-109618 и CVE-2026-109619. PHP — первая версия с исправлением, LAST — последняя на 26.12.2026 ── */
  /* пустые строки и пробелы по краям не нужны, а разбор на них тормозит */
  var tidy = function (t) { return String(t).split(/\r?\n/).map(function (l) { return l.trim(); }).filter(Boolean).join('\n'); };
  C.PHP = { '8.2': '8.2.35', '8.3': '8.3.36', '8.4': '8.4.27', '8.5': '8.5.12' };
  C.PHPLAST = { '8.2': '8.2.37', '8.3': '8.3.38', '8.4': '8.4.29', '8.5': '8.5.14', '8.6': '8.6.1' };
  /* с этими номерами PHP и nginx приходят из дистрибутивов: по номеру без пакета судить нельзя */
  var PHPOS = /^(5\.3\.3|5\.4\.16|7\.2\.24|7\.4\.3|7\.4\.33|8\.0\.30|8\.1\.2|8\.3\.6|8\.3\.19|8\.5\.4|8\.5\.9)$/, NGXOS = /^(1\.14\.[012]|1\.18\.0|1\.20\.1|1\.22\.1|1\.24\.0|1\.26\.3|1\.28\.3|1\.30\.4)$/;
  C.php = function (text) {
    var s = tidy(text), a = each(/\bPHP[\/ ]v?(\d+\.\d+(?:\.\d+)?)([^\s,;)]*)/gi, s).concat(each(/php[\d.]*(?:-(?:php-)?(?:fpm|cli|common|cgi|embedded|dbg|process|opcache))?(?::[a-z0-9]+|\/[a-z][\w,-]{0,60})?[\s-]+(?:\d+:)?(\d+\.\d+\.\d+)([^\s,;)]*)/gi, s));
    if (!a.length) { var m = /^\s*(?:\d+:)?v?(\d+\.\d+(?:\.\d+)?)([^\s,;)]*)\s*$/m.exec(s) || /\bphp[\d.]{0,6}(?:-[a-z]{1,30}){0,4}[\s-]{1,40}(?:\d+:)?(\d+\.\d+\.\d+)([^\s,;)]*)/i.exec(s); if (m) a = [m]; }
    if (!a.length) return /x-powered-by:\s*php\s*$/im.test(s) || /PHPSESSID/i.test(s) ? { state: 'hidden' } : null;
    var sys = /ubuntu|debian|\.el\d|red ?hat|almalinux|rocky/i.test(s);
    return worst(a.map(function (m) {
      var v = m[1], br = v.split('.').slice(0, 2).join('.'), pk = pkg('php', v + m[2]), pre = /^[-~]?(rc|alpha|beta|dev)/i.test(m[2]), dist = !!pk || sys || pre || PHPOS.test(v) || /ubuntu|deb|\.el\d|\.fc\d|remi|sury/i.test(m[2]);
      var o = { ver: v, branch: br, dist: dist, pre: pre, pkg: pk, fix: C.PHP[br] || null, last: C.PHPLAST[br] || null };
      if (pk) o.state = pk.ok ? 'pkgok' : 'pkgbad';
      else if (v.split('.').length < 3) o.state = 'branch';
      else if (o.fix) o.state = cmp(v, o.fix) >= (pre ? 1 : 0) ? 'ok' : dist ? 'maybe' : 'bad';
      else if (cmp(v, '8.2.0') < 0) o.state = dist ? 'maybe' : 'old';
      else o.state = pre ? 'maybe' : 'new';
      o.stale = !!o.last && (o.state === 'ok' || o.state === 'new') && cmp(v, o.last) < 0;
      return o;
    }), ['bad', 'pkgbad', 'old', 'maybe', 'branch', 'ok', 'pkgok', 'new']);
  };

  /* ── nginx: пять уязвимостей выпуска 18.11.2026. from — с какой версии ошибка есть, need — что должно быть включено ── */
  C.NGX = [['CVE-2026-123007', '1.9.5', 'h2'], ['CVE-2026-123633', '1.19.7', 'h2up'], ['CVE-2026-121810', '1.25.0', 'h3'], ['CVE-2026-123634', '0.6.18', 'res'], ['CVE-2026-113425', '0.5.33', 'mail']];
  C.nginxLast = function (v) { return cmp(v, '1.31.0') >= 0 ? '1.31.11' : '1.30.9'; };
  C.nginxFix = function (v) { return cmp(v, '1.31.0') >= 0 ? '1.31.9' : '1.30.7'; };
  C.nginxConf = function (text) {
    /* комментарии убираем с учетом кавычек: решетка бывает внутри строки */
    var s = lines(text).map(function (l) { var q = ''; for (var i = 0; i < l.length; i++) { var c = l.charAt(i); if (c === '\\') { i++; continue; } if (q) { if (c === q) q = ''; } else if (c === '"' || c === "'") q = c; else if (c === '#' && (i === 0 || /[\s;{}]/.test(l.charAt(i - 1)))) return l.slice(0, i); } return l; }).join('\n');
    if (!/[;{]/.test(s)) return null;
    var on = function (re) { return re.test(s); }, up = on(/(^|[\s;{])(proxy_pass|fastcgi_pass|uwsgi_pass|scgi_pass|grpc_pass|memcached_pass)\s/), h2 = on(/(^|[\s;{])listen\s[^;{}]{0,300}\shttp2\b/) || on(/(^|[\s;{])http2\s+on\s*;/), h3 = on(/(^|[\s;{])listen\s[^;{}]{0,300}\squic\b/);
    return { h2: h2, up: up, h2up: h2 && up, h3: h3, res: on(/(^|[\s;{])resolver\s/) && (on(/(^|[\s;{])ssi\s+on\s*;/) || on(/(^|[\s;{])mirror\s+(?!off)/)), mail: on(/(^|[\s;}])mail\s*\{/), grpc: on(/(^|[\s;{])grpc_pass\s/) };
  };
  /* Настройка подключает файл, а его в тексте нет: молчание о нем ничего не доказывает.
     Безобидны только стандартные файлы самого nginx. В выводе nginx -T у каждого файла есть строка с его путем. */
  /* Остальная настройка nginx: только то, что видно в самом тексте и не зависит от включенных файлов.
     Возвращает [{k, line, a, b}]: правило, строка, что нашли, что должно быть. */
  C.nginxLint = function (text) {
    var s = String(text), re = /"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|#[^\n]*|[{};\n]|(?:\$\{\w+\}|[^\s{};"'\\]|\\[\s\S])+/g, m, line = 1, at = 0, w = [], out = [], root = { n: '', a: [], h: {}, up: null }, cur = root, tokens = 0, http = 0;
    var bare = function (x) { return /^["']/.test(x) ? x.slice(1, -1) : x; }, add = function (k, l, a, b) { out.push({ k: k, line: l, a: a, b: b || '' }); };
    while ((m = re.exec(s))) {
      var x = m[0]; if (x === '\n') { line++; continue; } if (x.charAt(0) === '#') continue;
      if (x === '{') { cur = { n: (w[0] || '').toLowerCase(), a: w.slice(1).map(bare), h: {}, up: cur, line: at || line }; if (cur.n === 'http') http = cur.line; w = []; at = 0; continue; }
      if (x === '}') { if (cur.up) cur = cur.up; w = []; at = 0; continue; }
      if (x !== ';') { if (!w.length) at = line; w.push(x); line += (x.match(/\n/g) || []).length; continue; }
      var d = (w[0] || '').toLowerCase(), a = w.slice(1).map(bare), all = a.join(' ');
      if (d === 'server_tokens') { tokens = 1; if (/^on$/i.test(a[0])) add('tokens', at, 'server_tokens on', 'server_tokens off;'); }
      if (d === 'autoindex' && /^on$/i.test(a[0])) add('index', at, 'autoindex on', 'autoindex off;');
      if (d === 'ssl_protocols') { var old = a.filter(function (p) { return /^(SSLv[23]|TLSv1|TLSv1\.1)$/i.test(p); }); if (old.length) add('tls', at, old.join(' '), 'ssl_protocols TLSv1.2 TLSv1.3;'); }
      if (d === 'alias' && cur.n === 'location' && (cur.a.length === 1 || cur.a[0] === '^~')) { var p = cur.a[cur.a.length - 1]; if (/^\/./.test(p) && !/\/$/.test(p) && /\/$/.test(a[0] || '')) add('alias', cur.line, 'location ' + cur.a.join(' ') + ' + alias ' + a[0], 'location ' + cur.a.join(' ') + '/ {'); }
      if (((d === 'return' && /^30[12378]$/.test(a[0])) || d === 'add_header' || (d === 'rewrite' && /^https?:|^\$scheme/i.test(a[1] || ''))) && /\$(\{(document_)?uri\}|(document_)?uri(?!\w))/.test(all)) add('split', at, w.join(' ').slice(0, 90), d === 'return' ? 'return ' + a[0] + ' ' + all.slice(a[0].length + 1).replace(/\$(\{(document_)?uri\}|(document_)?uri(?!\w))/g, '$request_uri').replace(/(\$request_uri)(\$is_args|\?)(\$args|\$query_string)/g, '$1') + ';' : '');
      if (d === 'add_header_inherit' && /^merge$/i.test(a[0])) cur.merge = 1;
      if (d === 'add_header' && a[0]) { cur.h['$' + a[0].toLowerCase()] = a[0]; if (!cur.seen) { cur.seen = at; (root.all = root.all || []).push(cur); } }
      w = []; at = 0;
    }
    (root.all || []).forEach(function (b) { for (var g = b; g; g = g.up) if (g.merge) return; for (var u = b.up; u; u = u.up) if (u.seen) { var lost = Object.keys(u.h).filter(function (k) { return !b.h[k]; }).map(function (k) { return u.h[k]; }); if (lost.length) add('lost', b.seen, (b.n + ' ' + b.a.join(' ')).trim() + ': ' + lost.slice(0, 4).join(', '), ''); break; } });
    if (http && !tokens) add('tokens', http, 'http', 'server_tokens off;');
    var rank = { alias: 0, split: 1, tls: 2, index: 3, lost: 4, tokens: 5 };
    return out.sort(function (a, b) { return rank[a.k] - rank[b.k] || a.line - b.line; });
  };
  /* Похоже на пароль или ключ: по имени поля или по виду значения. Возвращает имена полей */
  C.secrets = function (tree) {
    var out = [], go = function (x, name) {
      if (x.t === 'o') x.v.forEach(function (y) { go(y[1], y[0]); }); else if (x.t === 'a') x.v.forEach(function (y) { go(Array.isArray(y) ? y[1] : y, name); });
      else if (x.t === 's' || x.t === 'n') {
        var v = String(x.v).trim(), k = name.replace(/([a-z])([A-Z])/g, '$1_$2').toLowerCase();
        var look = /^(AKIA|ASIA)[0-9A-Z]{16}$|^gh[pousr]_\w{30,}$|^eyJ[\w-]+\.eyJ[\w-]+\.|^-----BEGIN [A-Z ]*PRIVATE KEY|^(sk|rk)_live_\w+$|^sk-[\w-]{16,}$|^xox[baprs]-|^Bearer\s+[\w.~+\/=-]{8,}$|^[a-z][a-z0-9+.-]*:\/\/[^\s\/:@]*:[^\s\/@]+@/i.test(v);
        /* слова с пробелами — это подпись в файле перевода; номера страниц и защита форм — не доступ */
        var named = v.length > 3 && !/\s/.test(v) && !/^([*x.•]+|<.*>|\$?\{.*\}|string|null|none|true|false)$/i.test(v) && /(^|[_.-])(password|passwd|pass|pwd|secret|token|api_?key|access_?key|private_?key)$/.test(k) && !/(^|[_.-])(page|next|prev|previous|csrf|xsrf|sync|continuation|cancel)_?token$/.test(k);
        if ((look || named) && out.indexOf(name) < 0) out.push(name);
      }
    };
    go(tree, ''); return out;
  };
  C.nginxPart = function (text) {
    var have = [], t = lines(String(text)).map(function (l) { var m = /^# configuration file (\S.*?):?\s*$/.exec(l); if (m) have.push(m[1]); return l.replace(/(^|[\s;{}])#.*$/, '$1'); }).join('\n'), re = /(?:^|[\s;{}])include\s+(?:"([^"]*)"|'([^']*)'|([^\s;]+))\s*;/g, m, n = 0;
    while ((m = re.exec(t)) && n++ < 2000) {
      var p = m[1] || m[2] || m[3] || ''; re.lastIndex--;
      if (/(^|\/)(mime\.types|(fastcgi|uwsgi|scgi|proxy)_params|fastcgi\.conf|koi-utf|koi-win|win-utf|modules-enabled\/\*\.conf|modules\/\*\.conf|options-ssl-nginx\.conf)$/.test(p)) continue;
      var g = new RegExp((p.charAt(0) === '/' ? '^' : '(^|/)') + p.replace(/^\.\//, '').replace(/[.+^${}()|\\]/g, '\\$&').replace(/\[[^\]]*\]|\?/g, '[^/]').replace(/\*+/g, '[^/]*') + '$');
      if (!have.some(function (f) { return g.test(f); })) return true;
    }
    return n > 2000;
  };
  C.nginx = function (text, conf) {
    var s = tidy(text), fork = /\b(openresty|tengine|angie|freenginx|nginx-plus)\b/i.exec(s);
    if (fork) return { state: 'fork', name: fork[1].toLowerCase() };
    var a = each(/(?:^|[^\w-])nginx(?:-(?:core|common|full|light|extras|filesystem|all-modules|mod-(?:stream|mail)))?(?:\/|(?::[a-z0-9]+|\/[a-z][\w,-]{0,60})?[\s-]+(?:\d+:)?)v?(\d+\.\d+(?:\.\d+)?)([^\s,;]*)(\s*\([^)]{0,80}\))?/gi, s);
    if (!a.length) { var b = /^\s*(?:\d+:)?v?(\d+\.\d+(?:\.\d+)?)(-\S+)?()\s*$/m.exec(s); if (b) a = [b]; }
    if (!a.length) return /^\s*(server:\s*)?nginx\s*$/im.test(s) ? { state: 'hidden' } : null;
    var c = conf && String(conf).trim() ? C.nginxConf(conf) : null, part = !!c && C.nginxPart(conf);
    return worst(a.map(function (m) {
      var v = m[1], t = m[2] || '', pk = pkg('nginx', v + t), own = /\.ngx\b|-\d+~(focal|jammy|noble|bookworm|trixie|bullseye)\b/.test(t), o = { ver: v, pkg: pk, dist: !own && (!!pk || NGXOS.test(v) || /ubuntu|debian|deb\d|\.el\d|\.fc\d|red ?hat|alma|rocky/i.test(t + (m[3] || ''))), cves: [], part: part };
      if (v.split('.').length < 3) { o.state = 'branch'; return o; }
      o.fix = C.nginxFix(v); o.last = C.nginxLast(v); o.conf = c;
      var fixed = pk ? pk.ok : cmp(v, o.fix) >= 0;
      C.NGX.forEach(function (x) { o.cves.push({ id: x[0], need: x[2], st: fixed ? 'fixed' : cmp(v, x[1]) < 0 ? 'before' : !c ? 'ask' : c[x[2]] ? 'open' : part ? 'ask' : 'off' }); });
      var n = function (k) { return o.cves.filter(function (x) { return x.st === k; }).length; };
      o.open = n('open'); o.stale = !pk && fixed && cmp(v, o.last) < 0; o.state = pk ? (pk.ok ? 'pkgok' : 'pkgbad') : fixed ? 'ok' : o.dist ? 'maybe' : !c ? 'ask' : o.open ? 'bad' : part ? 'ask' : 'quiet';
      return o;
    }), ['bad', 'pkgbad', 'ask', 'maybe', 'branch', 'quiet', 'ok', 'pkgok']);
  };

  /* ── llms.txt: llmstxt.org. Обязателен только заголовок H1 ── */
  /* www.a.ru/x и a.com — адреса без https, а page.html — файл */
  var SITE = /^(www\.[a-z0-9-]+\.|([a-z0-9-]+\.)+(ru|com|net|org|io|su|by|kz|dev|app|info|biz|me|ai|co|uk|de|eu|pro|online|site|shop|store|tech|cloud|xn--p1ai)(?![\w.-]))/i;
  C.llms = function (text, host) {
    var a = lines(text), o = { links: 0, h2: [], bad: [], warn: [], info: [], noted: 0, size: new TextEncoder().encode(String(text)).length }, seen = Object.create(null), out = [], first = '', h1 = 0, quote = false, fence = false, sec = '', free = 0, dup = 0, rel = 0, plain = 0, empty = [], cnt = 0;
    if (!String(text).trim()) return null;
    if (/^\s*(<!doctype|<html|<head|<body)/i.test(text)) return { html: true };
    var close = function () { if (sec && !cnt) empty.push(sec); };
    a.forEach(function (l) {
      if (/^\s*(```|~~~)/.test(l)) { fence = !fence; out.push(l); return; }
      if (fence) { out.push(l); return; }
      var t = l.trim(); if (t && !first) first = t;
      var m = /^(#{1,6})\s+(.*\S)/.exec(t);
      if (m) { if (m[1].length === 1) { h1++; if (h1 > 1) { close(); sec = m[2]; cnt = 0; o.h2.push(m[2]); out.push('## ' + m[2]); return; } } if (m[1].length === 2) { close(); sec = m[2]; cnt = 0; o.h2.push(m[2]); } out.push(l); return; }
      if (/^#{1,6}[^#\s]/.test(t)) plain++;
      if (/^>\s*\S/.test(t)) quote = true;
      var k = /^([-*+]\s+)\[([^\]]*)\]\(\s*([^)\s]*)\s*\)\s*(?::\s*(.*))?$/.exec(t);
      if (!k) { if (/^[-*+]\s+https?:\/\/\S+$/.test(t)) free++; if (t && sec) cnt++; out.push(l); return; }
      o.links++; cnt++; var u = k[3], abs = u;
      if (!/^[a-z][a-z0-9+.-]*:/i.test(u)) { rel++; if (host) abs = /^\/\//.test(u) ? 'https:' + u : 'https://' + host + '/' + u.replace(/^(\.?\/)+/, ''); if (host && SITE.test(u)) abs = 'https://' + u; }
      if (abs in seen) { dup++; return; } seen[abs] = 1;
      if (k[4] && k[4].trim().length > 9) o.noted++;
      out.push('- [' + (k[2].trim() || abs) + '](' + abs + ')' + (k[4] ? ': ' + k[4].trim() : ''));
    });
    close();
    if (!h1) o.bad.push('h1'); else if (!/^#\s/.test(first)) o.warn.push('h1late'); if (h1 > 1) o.warn.push('h1many');
    if (rel) o.bad.push('rel'); if (!o.links) o.bad.push('nolinks'); if (free) o.warn.push('free'); if (plain) o.warn.push('hash');
    if (!quote) o.warn.push('quote'); if (dup) o.warn.push('dup'); if (o.links && o.noted / o.links < .7) o.warn.push('notes'); if (empty.length) o.warn.push('empty');
    if (!o.h2.length) o.warn.push('h2'); if (o.links > 100) o.info.push('many'); if (o.h2.some(function (h) { return /^optional$/i.test(h); })) o.info.push('opt');
    o.n = { rel: rel, dup: dup, free: free, hash: plain, h1many: h1, notes: o.links - o.noted, empty: empty.length, many: o.links }; o.title = h1 ? (/^\s*#\s+(.*\S)/m.exec(lines(text).join('\n')) || [])[1] : '';
    var txt = out.join('\n').replace(/\n{3,}/g, '\n\n').trim(); if (!h1) txt = '# ' + (host || 'example.com') + '\n\n' + txt;
    o.fixed = txt + '\n'; return o;
  };

  /* ── углеродный след: Sustainable Web Design v4 ── */
  C.SWD = { use: [.055, .059, .080], make: [.012, .013, .081], grid: 494, marks: [['A+', .040], ['A', .079], ['B', .145], ['C', .209], ['D', .278], ['E', .359]] };
  C.grade = function (g) { for (var i = 0; i < C.SWD.marks.length; i++) if (g <= C.SWD.marks[i][1]) return C.SWD.marks[i][0]; return 'F'; };
  C.perGb = function (green) { var S = C.SWD; return S.use.concat(S.make).reduce(function (s, x, i) { return s + (green && i === 0 ? 0 : x); }, 0) * S.grid; };
  /* mb — десятичные мегабайты, visits — просмотров в месяц */
  C.carbon = function (mb, visits, green) {
    var per = C.perGb(green), g = mb / 1000 * per, gr = C.grade(g), M = C.SWD.marks, i = gr === 'F' ? M.length : M.map(function (x) { return x[0]; }).indexOf(gr), next = i > 0 ? M[i - 1] : null;
    return { g: g, grade: gr, year: g * visits * 12 / 1000, gb: mb * visits / 1000, next: next ? next[0] : null, need: next ? Math.floor(next[1] / per * 1000 * 100) / 100 : null };
  };

  /* ── цена простоя: только то, что можно проверить по своим цифрам ── */
  /* «1,2 млн», «1 200 000», «350k» → число */
  C.money = function (s) {
    var t = String(s).toLowerCase().replace(/[\s\u00a0\u202f_]/g, '').replace(/[₽$€]|руб\.?|rub|usd|eur|р\.?$/g, ''), m = /^(\d+(?:[.,]\d+)*)(тыс\.?|т\.?|k|к|млн\.?|м|m|mln|млрд\.?|b|bn)?$/.exec(t);
    if (!m) return null; var n = m[1], mult = !m[2] ? 1 : /^(тыс|т|k|к)/.test(m[2]) ? 1e3 : /^(млрд|b)/.test(m[2]) ? 1e9 : 1e6;
    if (/^\d{1,3}(,\d{3})+\.\d+$/.test(n)) n = n.replace(/,/g, ''); else if (/^\d{1,3}(\.\d{3})+,\d+$/.test(n)) n = n.replace(/\./g, '').replace(',', '.'); else if (/^[1-9]\d{0,2}([.,]\d{3})+$/.test(n) && !(mult > 1 && /^\d{1,3}[.,]\d{3}$/.test(n))) n = n.replace(/[.,]/g, ''); else { if ((n.match(/[.,]/g) || []).length > 1) return null; n = n.replace(',', '.'); }
    n = parseFloat(n) * mult; return isFinite(n) && n <= 1e13 ? n : null;
  };
  C.cost = function (q) {
    var hour = q.month / 730 * q.peak, lost = hour * q.min / 60 * q.share / 100, back = lost * q.back / 100, team = q.people * q.rate * q.hours, sla = q.contracts * q.credit / 100;
    var total = lost - back + team + sla, blind = Math.min(q.seen, q.min), soon = Math.min(q.watch, blind);
    return { hour: hour, lost: lost, back: back, team: team, sla: sla, total: total, minute: (lost - back) / (q.min || 1), blind: (lost - back) * (q.min ? blind / q.min : 0), save: (lost - back) * (q.min ? (blind - soon) / q.min : 0), year: total * q.times };
  };

  /* ── JSON: свой разбор, чтобы не терять большие числа и повторы ключей ── */
  var Err = function (code, at) { this.code = code; this.at = at; };
  C.at = function (s, i) { var b = s.slice(0, i).split('\n'); return { line: b.length, col: b[b.length - 1].length + 1 }; };
  /* loose=true чинит: комментарии, запятые, кавычки, ключи без кавычек, слова Python и JavaScript */
  C.parse = function (src, loose) {
    var s = String(src), i = 0, fix = Object.create(null), dup = [], big = 0, depth = 0, mark = function (k) { fix[k] = (fix[k] || 0) + 1; };
    if (s.charAt(0) === '\uFEFF') { if (loose) mark('bom'); s = s.slice(1); }
    var fail = function (c, at) { throw new Err(c, at === undefined ? i : at); };
    var ws = function () {
      for (;;) {
        var c = s.charAt(i);
        if (c === ' ' || c === '\n' || c === '\r' || c === '\t') { i++; continue; }
        if (loose && c && /[\u00a0\u2000-\u200b\u202f\ufeff]/.test(c)) { mark('space'); i++; continue; }
        if (c === '/' && (s.charAt(i + 1) === '/' || s.charAt(i + 1) === '*')) { if (!loose) fail('comment'); var e = s.charAt(i + 1) === '/' ? s.indexOf('\n', i) : s.indexOf('*/', i + 2); if (e < 0) { if (s.charAt(i + 1) === '*') fail('end', s.length); e = s.length; } else if (s.charAt(i + 1) === '*') e += 2; i = e; mark('comment'); continue; }
        if (loose && c === '#') { var h = s.indexOf('\n', i); i = h < 0 ? s.length : h; mark('comment'); continue; }
        return;
      }
    };
    var Q = { '“': '”', '”': '”', '„': '“', '«': '»', '‘': '’', '’': '’' };
    var str = function () {
      var q = s.charAt(i), b = i, o = '', end = q === '"' || q === "'" ? q : Q[q];
      if (q !== '"') { if (!loose) fail('quote'); mark('quote'); }
      i++;
      /* путь C:\new\Users: часть знаков читается как перенос строки, угадывать нельзя */
      var odd = null, vague = function () { if (odd === null) { var z = s.indexOf(end, i); odd = /\\[nrtbfux0v]/.test(s.slice(b, z < 0 ? s.length : z).replace(/\\\\/g, '')); } return odd; };
      if (loose && /^[a-z]:\\[^\\]/i.test(s.slice(i, i + 4)) && vague()) fail('esc');
      for (;;) {
        if (i >= s.length) fail('str', b);
        var c = s.charAt(i);
        if (c === end || (end === '”' && c === '“' && q === '”')) { i++; return o; }
        if (c === '\\') {
          var n = s.charAt(i + 1);
          if (n === 'u') { var x = s.slice(i + 2, i + 6); if (!/^[0-9a-f]{4}$/i.test(x)) fail('esc'); o += String.fromCharCode(parseInt(x, 16)); i += 6; continue; }
          if (n && '"\\/bfnrt'.indexOf(n) >= 0) { o += { b: '\b', f: '\f', n: '\n', r: '\r', t: '\t' }[n] || n; i += 2; continue; }
          if (loose && n === "'") { o += "'"; i += 2; continue; }
          if (loose && n === 'x' && q !== '"' && /^[0-9a-f]{2}$/i.test(s.slice(i + 2, i + 4))) { mark('esc'); o += String.fromCharCode(parseInt(s.slice(i + 2, i + 4), 16)); i += 4; continue; }
          if (loose && (n === '\n' || n === '\r')) { mark('esc'); i += n === '\r' && s.charAt(i + 2) === '\n' ? 3 : 2; continue; }
          if (loose && n) { if (vague()) fail('esc'); mark('esc'); o += '\\' + n; i += 2; continue; }
          fail('esc');
        }
        if (c < ' ') { if (!loose || c === '\n' && s.indexOf(end, i) < 0) fail(c === '\n' ? 'str' : 'ctrl', c === '\n' ? b : i); mark('ctrl'); }
        o += c; i++;
      }
    };
    var word = function () { var m = /^[\p{L}_$][\p{L}\p{N}_$-]*/u.exec(s.slice(i, i + 200)); return m ? m[0] : ''; };
    var val = function () {
      ws(); if (i >= s.length) fail('end');
      var c = s.charAt(i), b = i;
      if (c === '{' || c === '[') {
        if (++depth > 400) fail('deep');
        var arr = c === '[', close = arr ? ']' : '}', kids = [], seen = Object.create(null), last = 0; i++;
        for (;;) {
          ws(); if (i >= s.length) fail('open', b);
          c = s.charAt(i);
          if (c === close) { i++; break; }
          if (c === ',') { if (!loose) fail(kids.length ? 'comma2' : 'value'); mark('comma'); i++; continue; }
          if (kids.length && !kids.sep) { if (!loose || /[}\]:]/.test(c) || !/\n/.test(s.slice(last, i)) && !(/[{[]/.test(c) && /[}\]]/.test(s.charAt(last - 1))) && !(!arr && /^"[^"\\\n]{0,200}"\s*:/.test(s.slice(i, i + 300)))) fail(/[}\]]/.test(c) ? 'pair' : 'nocomma'); mark('nocomma'); }
          kids.sep = false; var key = null;
          if (!arr) {
            var kb = i, w = word();
            if (c === '"' || c === "'" || has(Q, c)) key = str(); else if (w && loose) { key = w; i += w.length; mark('key'); } else if (loose && /\d/.test(c)) { key = /^\d+/.exec(s.slice(i))[0]; i += key.length; mark('key'); } else fail(w ? 'key' : /[}\]]/.test(c) ? 'pair' : 'key');
            if (key in seen) dup.push({ key: key, at: kb }); seen[key] = 1;
            ws(); if (s.charAt(i) !== ':') { if (loose && s.charAt(i) === '=') { mark('colon'); if (s.charAt(i + 1) === '>') i++; } else fail('colon'); } i++;
          }
          kids.push([key, val()]); last = i; ws(); c = s.charAt(i);
          if (c === ',') { i++; ws(); kids.sep = true; if (s.charAt(i) === close) { if (!loose) fail('trail'); mark('comma'); } }
        }
        depth--; return { t: arr ? 'a' : 'o', v: kids };
      }
      if (c === '"' || c === "'" || has(Q, c)) return { t: 's', v: str() };
      var n = /^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/.exec(s.slice(i, i + 400));
      if (n && !/[\p{L}\p{N}_.]/u.test(s.charAt(i + n[0].length) || ' ')) { i += n[0].length; if (/^-?\d+$/.test(n[0]) && !Number.isSafeInteger(Number(n[0]))) big++; return { t: 'n', v: n[0] }; }
      if (/[-+.\d]/.test(c)) {
        if (loose) { var l = /^[+-]?(?:0x[0-9a-f]+|\.\d+|\d+\.(?!\d)|\+?\d+(?:\.\d+)?)(?![\p{L}\p{N}_.])/iu.exec(s.slice(i, i + 400)); if (l && !/^[+-]?0\d/.test(l[0])) { i += l[0].length; mark('num'); var f = l[0].replace(/^\+/, ''); return { t: 'n', v: /0x/i.test(f) ? (f.charAt(0) === '-' ? '-' : '') + BigInt(f.replace('-', '')) : f.replace(/^(-?)\./, '$10.').replace(/\.$/, '') }; } }
        fail('num');
      }
      var k = word(), lit = { 'true': 1, 'false': 1, 'null': 1 };
      if (has(lit, k)) { i += k.length; return { t: 'l', v: k }; }
      var py = { True: 'true', False: 'false', None: 'null', undefined: 'null', NaN: 'null', TRUE: 'true', FALSE: 'false', NULL: 'null', nil: 'null' };
      if (loose && has(py, k)) { i += k.length; mark('word'); return { t: 'l', v: py[k] }; }
      fail(k ? 'word' : 'value', b);
    };
    try { ws(); if (i >= s.length) fail('empty'); var tree = val(); ws(); if (i < s.length) fail(/[}\]]/.test(s.charAt(i)) ? 'extra' : 'tail'); return { tree: tree, fix: fix, dup: dup, big: big }; }
    catch (e) { if (!(e instanceof Err)) throw e; var p = C.at(s, e.at), row = s.split('\n')[p.line - 1] || ''; return { err: e.code, line: p.line, col: p.col, row: row.slice(Math.max(0, p.col - 31), p.col + 29), off: Math.min(p.col - 1, 30) }; }
  };
  var esc = function (x) { return JSON.stringify(x); };
  /* step 0 — без пробелов; sort — ключи по алфавиту */
  C.print = function (n, step, sort) {
    var go = function (x, d) {
      if (x.t === 's') return esc(x.v); if (x.t === 'n' || x.t === 'l') return x.v;
      if (!x.v.length) return x.t === 'a' ? '[]' : '{}';
      var k = x.v.slice(); if (sort && x.t === 'o') k = k.map(function (y, i) { return [y, i]; }).sort(function (p, q) { return p[0][0] < q[0][0] ? -1 : p[0][0] > q[0][0] ? 1 : p[1] - q[1]; }).map(function (y) { return y[0]; });
      var nl = step ? '\n' + ' '.repeat(step * (d + 1)) : '', end = step ? '\n' + ' '.repeat(step * d) : '';
      return (x.t === 'a' ? '[' : '{') + k.map(function (y) { return nl + (y[0] === null ? '' : esc(y[0]) + (step ? ': ' : ':')) + go(y[1], d + 1); }).join(',') + end + (x.t === 'a' ? ']' : '}');
    }; return go(n, 0);
  };
  C.stat = function (n) { var o = { keys: 0, items: 0, depth: 0 }, go = function (x, d) { if (x.t !== 'a' && x.t !== 'o') return; o.depth = Math.max(o.depth, d); x.v.forEach(function (y) { if (y[0] === null) o.items++; else o.keys++; go(y[1], d + 1); }); }; go(n, 1); return o; };
  var step = function (p, k) { return typeof k === 'number' ? p + '[' + k + ']' : /^[A-Za-z_$][\w$]*$/.test(k) ? p + '.' + k : p + '[' + esc(k) + ']'; };
  C.paths = function (n, max) { var o = [], go = function (x, p) { if (o.length >= max) return; if ((x.t === 'a' || x.t === 'o') && x.v.length) x.v.forEach(function (y, i) { go(y[1], step(p, y[0] === null ? i : y[0])); }); else o.push([p, C.print(x, 0)]); }; go(n, '$'); return o; };
  /* числа 1.0 и 1 равны, порядок ключей не важен, порядок в списке важен */
  C.jdiff = function (a, b) {
    var o = [], one = function (x) { return x.t === 'n' ? (/^-?\d+$/.test(x.v) ? x.v.replace(/^-0$/, '0') : String(Number(x.v))) : C.print(x, 0, true); };
    var go = function (x, y, p) {
      if (x.t !== y.t || (x.t !== 'a' && x.t !== 'o')) { if (x.t !== y.t || one(x) !== one(y)) o.push({ how: 'change', p: p, a: C.print(x, 0), b: C.print(y, 0) }); return; }
      if (x.t === 'a') { for (var i = 0; i < Math.max(x.v.length, y.v.length); i++) { if (i >= x.v.length) o.push({ how: 'add', p: step(p, i), b: C.print(y.v[i][1], 0) }); else if (i >= y.v.length) o.push({ how: 'drop', p: step(p, i), a: C.print(x.v[i][1], 0) }); else go(x.v[i][1], y.v[i][1], step(p, i)); } return; }
      var m = Object.create(null), n = Object.create(null); x.v.forEach(function (k) { m[k[0]] = k[1]; }); y.v.forEach(function (k) { n[k[0]] = k[1]; });
      Object.keys(m).forEach(function (k) { if (k in n) go(m[k], n[k], step(p, k)); else o.push({ how: 'drop', p: step(p, k), a: C.print(m[k], 0) }); });
      Object.keys(n).forEach(function (k) { if (!(k in m)) o.push({ how: 'add', p: step(p, k), b: C.print(n[k], 0) }); });
    }; go(a, b, '$'); return o;
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = C; else root.P7 = C;
})(typeof window !== 'undefined' ? window : this);
