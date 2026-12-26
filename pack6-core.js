/* Шестой пакет: расчеты без страницы. Наружу отдает коды, тексты лежат в p6_*.py. Проверка: node tests/pack6-core.js */
(function (root) {
  'use strict';
  var C = {};
  var lines = function (s) { return String(s).replace(/\r\n?/g, '\n').split('\n'); };
  var has = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };

  /* ── cookie: RFC 6265bis, браузеры на основе Chromium ── */
  var SESS = /sess|(^|[_.-])sid($|[_.-])|auth|token|login|remember|jwt|passport/i, CSRF = /csrf|xsrf/i;
  var STAT = /^(_ym_|_ga|_gid|_gat|_gcl_|_fbp|_fbc|_hj|_clck|_clsk|tmr_|_tt_|top100_id|mtm_|_pk_|ajs_|amp_|_uetsid|_uetvid|__utm)/i;
  C.cookie = function (line, now) {
    var s = String(line).trim().replace(/^set-cookie\s*:\s*/i, ''), p = s.split(';'), eq = p[0].indexOf('=');
    if (!s || eq < 1 || /[\s,"\\()<>@:/[\]?{}\u0000-\u001f]/.test(p[0].slice(0, eq).trim())) return null;
    var c = { name: p[0].slice(0, eq).trim(), value: p[0].slice(eq + 1).trim(), a: Object.create(null), days: null, bad: [], warn: [] };
    p.slice(1).forEach(function (x) { var i = x.indexOf('='), k = (i < 0 ? x : x.slice(0, i)).trim().toLowerCase(); if (k) c.a[k] = i < 0 ? '' : x.slice(i + 1).trim(); });
    var a = c.a, on = function (k) { return k in a; };
    c.kind = STAT.test(c.name) ? 'stat' : CSRF.test(c.name) ? 'csrf' : SESS.test(c.name) ? 'sess' : 'other';
    c.same = /^(strict|lax|none)$/i.test(a.samesite || '') ? a.samesite.toLowerCase() : '';
    /* Max-Age главнее Expires; Chrome режет срок до 400 дней */
    if (on('max-age') && /^-?\d+$/.test(a['max-age'])) c.days = +a['max-age'] / 86400;
    else if (on('expires') && !isNaN(Date.parse(a.expires))) c.days = (Date.parse(a.expires) - (now || Date.now())) / 864e5;
    if (c.days !== null && c.days <= 0) c.gone = true;
    /* отказ браузера: такую cookie он не сохранит */
    if (c.same === 'none' && !on('secure')) c.bad.push('none');
    if (on('partitioned') && !on('secure')) c.bad.push('part');
    if (/^__secure-/i.test(c.name) && !on('secure')) c.bad.push('psec');
    if (/^__host-/i.test(c.name) && (!on('secure') || a.path !== '/' || a.domain)) c.bad.push('phost');
    if (new TextEncoder().encode(c.name + c.value).length > 4096) c.bad.push('size');
    if (!c.gone) {
      if (!on('secure') && !c.bad.length) c.warn.push('sec');
      if (!on('httponly') && c.kind === 'sess') c.warn.push('http');
      if (!c.same) c.warn.push('same');
      if (c.kind === 'sess' && a.domain) c.warn.push('dom');
      if (c.days > 400) c.warn.push('long');
    }
    return c;
  };
  /* ответ сервера как его копируют: curl -v ставит «< » перед строкой, браузер переносит значение на новую строку */
  var resp = function (text) {
    var o = [], a = lines(text), v = a.some(function (l) { return /^< /.test(l); });
    var raw = !v && a.some(function (l) { return /^HTTP\/[\d.]+\s+\d{3}/.test(l); }), body = false;
    a.forEach(function (l) {
      if (v) { if (!/^<( |$)/.test(l)) return; l = l.replace(/^< ?/, ''); }   /* curl -v: заголовки ответа только в строках «< » */
      if (raw) { if (/^HTTP\/[\d.]+\s+\d{3}/.test(l)) body = false; else if (!l.trim()) body = true; if (body) return; }   /* после пустой строки идет тело */
      if (o.length && /^\s*(access-control-[a-z-]+|vary|set-cookie)\s*:?\s*$/i.test(o[o.length - 1]) && l.trim() && !/^\s*[\w-]+\s*:(?!\/\/)/.test(l)) o[o.length - 1] = o[o.length - 1].trim().replace(/\s*:?$/, ': ') + l.trim(); else o.push(l);
    });
    return o;
  };
  C.cookies = function (text, now) {
    var ok = [], miss = [];
    resp(text).forEach(function (l) {
      if (!l.trim() || (/^[\w-]+\s*:/.test(l) && !/^set-cookie\s*:/i.test(l)) || /^HTTP\//.test(l)) return;  /* остальные заголовки ответа пропускаем */
      var c = C.cookie(l, now); if (c) ok.push(c); else miss.push(l.trim().slice(0, 60));
    });
    return { ok: ok, miss: miss };
  };
  /* исправленная строка: только то, что безопасно дописать */
  C.cookieFix = function (c) {
    var a = c.a, o = [c.name + '=' + c.value], host = /^__host-/i.test(c.name);
    o.push('Path=' + (host ? '/' : a.path || '/'));
    if (a.domain && !host) o.push('Domain=' + a.domain);
    if ('max-age' in a) o.push('Max-Age=' + (c.days > 400 ? 34560000 : a['max-age'])); else if ('expires' in a) o.push(c.days > 400 ? 'Max-Age=34560000' : 'Expires=' + a.expires);
    o.push('Secure');
    if ('httponly' in a || c.kind === 'sess') o.push('HttpOnly');
    o.push('SameSite=' + (c.same ? c.same.charAt(0).toUpperCase() + c.same.slice(1) : 'Lax'));
    if ('partitioned' in a) o.push('Partitioned');
    return 'Set-Cookie: ' + o.join('; ');
  };

  /* ── CORS: Fetch Standard ── */
  C.headers = function (text) {
    var h = Object.create(null), st = 0;
    resp(text).forEach(function (l) {
      var m = /^HTTP\/[\d.]+\s+(\d{3})/.exec(l.trim()); if (m) { st = +m[1]; h = Object.create(null); return; }  /* цепочка ответов: важен последний */
      m = /^\s*([\w-]+)\s*:\s*(.*?)\s*$/.exec(l); if (!m) return;
      var k = m[1].toLowerCase(); h[k] = k in h ? h[k] + ', ' + m[2] : m[2];
    });
    return { h: h, status: st };
  };
  C.origin = function (s) {
    s = String(s).trim(); if (!s) return null;
    try { var u = new URL(/^[a-z][a-z0-9+.-]*:\/\//i.test(s) ? s : 'https://' + s); return /^https?:$/.test(u.protocol) && /^(localhost|\[[0-9a-f:.]+\]|[a-z0-9_-]+(\.[a-z0-9_-]+)+)$/i.test(u.hostname) ? u.origin : null; } catch (e) { return null; /* не адрес */ }
  };
  var SIMPLE_CT = ['application/x-www-form-urlencoded', 'multipart/form-data', 'text/plain'];
  var SAFE_M = ['GET', 'HEAD', 'POST'], NORM = ['DELETE', 'GET', 'HEAD', 'OPTIONS', 'POST', 'PUT'];
  var toks = function (s) { return String(s || '').split(',').map(function (x) { return x.trim(); }).filter(Boolean); };
  /* q: {origin, method, json, auth, custom:[имена], cred}; r: ответ сервера из C.headers. Шаги: pre, origin, cred, method, headers */
  C.cors = function (q, r) {
    var h = r.h, m = NORM.indexOf(q.method.toUpperCase()) > -1 ? q.method.toUpperCase() : q.method, need = [];
    if (q.json) need.push('content-type');
    if (q.auth) need.push('authorization');
    (q.custom || []).forEach(function (x) { x = x.toLowerCase(); if (['accept', 'accept-language', 'content-language'].indexOf(x) < 0 && need.indexOf(x) < 0) need.push(x); });
    need.sort();
    var pre = SAFE_M.indexOf(m) < 0 || need.length > 0, ao = h['access-control-allow-origin'], out = { pre: pre, need: need, method: m, steps: [], fail: null, warn: [] };
    var step = function (k, ok, code) { out.steps.push({ k: k, ok: ok, code: code || '' }); if (!ok && !out.fail) out.fail = code; return ok; };
    if (pre && r.status && (r.status < 200 || r.status > 299)) step('pre', false, r.status >= 300 && r.status < 400 ? 'redir' : 'status');
    else if (pre) step('pre', true);
    var code = ao === undefined ? 'noao' : ao === '*' ? (q.cred ? 'star' : '') : ao.indexOf(',') > -1 ? 'many' : ao === q.origin ? '' : ao.replace(/\/$/, '') === q.origin ? 'slash' : ao === 'null' ? 'null' : 'other';
    step('origin', !code, code);
    if (q.cred) step('cred', h['access-control-allow-credentials'] === 'true', 'cred');
    if (pre) {
      var am = toks(h['access-control-allow-methods']), ah = toks(h['access-control-allow-headers']).map(function (x) { return x.toLowerCase(); });
      step('method', SAFE_M.indexOf(m) > -1 || am.indexOf(m) > -1 || (!q.cred && am.indexOf('*') > -1), 'method');
      out.miss = need.filter(function (x) { return ah.indexOf(x) < 0 && !(x !== 'authorization' && !q.cred && ah.indexOf('*') > -1); });
      step('headers', !out.miss.length, 'headers');
    }
    if (ao && ao !== '*' && !code && toks(h.vary).map(function (x) { return x.toLowerCase(); }).indexOf('origin') < 0 && String(h.vary || '').trim() !== '*') out.warn.push('vary');
    if (ao === 'null') out.warn.push('null');
    return out;
  };
  C.SIMPLE_CT = SIMPLE_CT;
  C.corsConf = function (q, srv) {
    var hs = q.need && q.need.length ? q.need.map(function (x) { return x.replace(/(^|-)([a-z])/g, function (m) { return m.toUpperCase(); }); }).join(', ') : 'Content-Type';
    var ms = ['GET', 'POST', 'OPTIONS']; if (ms.indexOf(q.method) < 0 && q.method !== 'HEAD') ms.splice(2, 0, q.method);
    ms = ms.join(', ');
    if (srv === 'nginx') return ['map $http_origin $cors_origin {', '    default "";', '    "' + q.origin + '" $http_origin;', '}', '', 'location /api/ {', '    add_header Access-Control-Allow-Origin $cors_origin always;', '    add_header Vary Origin always;'].concat(q.cred ? ['    add_header Access-Control-Allow-Credentials true always;'] : [], ['    add_header Access-Control-Allow-Methods "' + ms + '" always;', '    add_header Access-Control-Allow-Headers "' + hs + '" always;', '    add_header Access-Control-Max-Age 7200 always;', '    if ($request_method = OPTIONS) { return 204; }', '', '    {rest}', '}']).join('\n');
    return ['<?php', "$allowed = ['" + q.origin + "'];", "$origin = $_SERVER['HTTP_ORIGIN'] ?? '';", "header('Vary: Origin');", 'if (in_array($origin, $allowed, true)) {', "    header('Access-Control-Allow-Origin: ' . $origin);"].concat(q.cred ? ["    header('Access-Control-Allow-Credentials: true');"] : [], ["    header('Access-Control-Allow-Methods: " + ms + "');", "    header('Access-Control-Allow-Headers: " + hs + "');", "    header('Access-Control-Max-Age: 7200');", '}', "if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {", '    http_response_code(204);', '    exit;', '}']).join('\n');
  };

  /* ── разметка: теги по порядку за один проход. Регулярка на битой разметке вешала вкладку ── */
  var tagAt = function (s, from) {
    for (var i = s.indexOf('<', from); i > -1; i = s.indexOf('<', i + 1)) {
      var j = i + 1, close = s.charAt(j) === '/'; if (close) j++;
      if (!/[a-z]/i.test(s.charAt(j))) continue;
      var k = j; while (/[a-z0-9-]/i.test(s.charAt(k))) k++;
      var e = k, q = ''; for (; e < s.length; e++) { var c = s.charAt(e); if (q) { if (c === q) q = ''; } else if (c === '"' || c === "'") q = c; else if (c === '>') break; }
      return e < s.length ? { name: s.slice(j, k).toLowerCase(), close: close, attrs: s.slice(k, e), end: e + 1 } : null;
    }
    return null;
  };
  var attrs = function (x) {
    var at = Object.create(null), i = 0, n = x.length;
    while (i < n) {
      while (i < n && /[\s/"']/.test(x.charAt(i))) i++;
      var a = i; while (i < n && !/[\s=/"']/.test(x.charAt(i))) i++;
      var k = x.slice(a, i).toLowerCase(), v = '';
      while (i < n && /\s/.test(x.charAt(i))) i++;
      if (x.charAt(i) === '=') { i++; while (i < n && /\s/.test(x.charAt(i))) i++; var q = x.charAt(i); if (q === '"' || q === "'") { var z = x.indexOf(q, i + 1); if (z < 0) z = n; v = x.slice(i + 1, z); i = z + 1; } else { a = i; while (i < n && !/\s/.test(x.charAt(i))) i++; v = x.slice(a, i); } }
      if (k && !(k in at)) at[k] = v;
    }
    return at;
  };
  var bare = function (s) { var o = '', i = 0; for (;;) { var a = s.indexOf('<!--', i); if (a < 0) return o + s.slice(i); o += s.slice(i, a); var b = s.indexOf('-->', a + 4); if (b < 0) return o; i = b + 3; } };

  /* ── mixed content: W3C Mixed Content (Level 2) ── */
  var isIP = function (h) { return /^\d+(\.\d+){3}$/.test(h) || h.charAt(0) === '['; };
  var local = function (h) { return /^(localhost|.*\.localhost|127(\.\d+){3}|\[::1\])$/i.test(h); };
  var hostOf = function (u) { try { return new URL(u).hostname; } catch (e) { return ''; /* битый адрес */ } };
  C.mixed = function (html) {
    var out = [], src = String(html), seen = Object.create(null), media = 0, form = [];
    var add = function (tag, url, how) {
      url = url.trim(); if (!/^http:\/\//i.test(url)) return;
      var h = hostOf(url); if (!h || local(h)) return;
      if (how === 'up' && isIP(h)) how = 'block';
      var k = tag + ' ' + url; if (seen[k]) { seen[k].n++; return; }
      out.push(seen[k] = { tag: tag, url: url, how: how, host: h, n: 1 });
    };
    var clean = bare(src);
    var css = function (s) { s.replace(/@import\s+(?:url\()?\s*["']?(http:\/\/[^"')\s;]+)/gi, function (m, u) { add('css @import', u, 'block'); return m; }).replace(/@font-face\s*{[^}]*}/gi, function (b) { b.replace(/url\(\s*["']?(http:\/\/[^"')\s]+)/gi, function (m, u) { add('css font', u, 'block'); }); return ''; }).replace(/(@import[^;]*;)|url\(\s*["']?(http:\/\/[^"')\s]+)/gi, function (m, i, u) { if (u) add('css url()', u, 'up'); }); };
    var pos = 0, m, raw;
    while ((m = tagAt(clean, pos))) {
      pos = m.end;
      var t = m.name, at;
      if (m.close) { if (t === 'video' || t === 'audio') media = Math.max(0, media - 1); continue; }
      at = attrs(m.attrs); Object.keys(at).forEach(function (k) { at[k] = ent(at[k]); });
      var set = function (v) { (v || '').split(/,\s+|,(?=http)/).forEach(function (x) { add(t + ' srcset', x.trim().split(/\s+/)[0], 'block'); }); };
      if (t === 'img') { add('img', at.src || '', 'up'); set(at.srcset); }
      else if (t === 'input') { if ((at.type || '').toLowerCase() === 'image') add('input image', at.src || '', 'up'); }
      else if (t === 'video' || t === 'audio') { media++; add(t, at.src || '', 'up'); if (at.poster) add('video poster', at.poster, 'up'); }
      else if (t === 'source') { if (media && at.src) add('source', at.src, 'up'); set(at.srcset); }
      else if (t === 'track') add('track', at.src || '', 'block');
      else if (t === 'script' || t === 'iframe' || t === 'embed' || t === 'frame') add(t, at.src || '', 'block');
      else if (t === 'object') add('object', at.data || '', 'block');
      else if (t === 'link') { var rel = ' ' + (at.rel || '').toLowerCase() + ' '; if (/ (stylesheet|preload|modulepreload|manifest) /.test(rel)) add('link ' + rel.trim().split(/\s+/)[0], at.href || '', 'block'); else if (/ (icon|apple-touch-icon) /.test(rel)) add('link icon', at.href || '', 'up'); }
      else if (t === 'form') { if (/^http:\/\//i.test((at.action || '').trim()) && !local(hostOf(at.action.trim()))) add('form', at.action, 'form'); }
      if (at.formaction) add('form', at.formaction, 'form');
      if (at.style) css(at.style);
      if (t === 'style' || t === 'script') {
        var rest = clean.slice(pos), end = rest.search(t === 'style' ? /<\/style/i : /<\/script/i); raw = end < 0 ? rest : rest.slice(0, end); pos += raw.length;
        if (t === 'style') css(raw); else raw.replace(/(?:fetch\(|\.open\(\s*["'][A-Z]+["']\s*,|importScripts\(|import\()\s*["'`](http:\/\/[^"'`]+)/g, function (_, u) { add('fetch', u, 'block'); return _; }).replace(/new\s+(?:WebSocket)\(\s*["'`](ws:\/\/[^"'`]+)/g, function (_, u) { var h = hostOf(u); if (h && !local(h)) out.push({ tag: 'WebSocket', url: u, how: 'block', host: h, n: 1 }); });
      }
    }
    return out;
  };
  C.mixedFix = function (html, found) {
    var s = String(html);
    found.slice().sort(function (a, b) { return b.url.length - a.url.length; }).forEach(function (f) { [f.url, f.url.replace(/&/g, '&amp;')].forEach(function (u) { s = s.split(u).join(u.replace(/^http:/i, 'https:').replace(/^ws:/i, 'wss:')); }); });
    return s;
  };

  /* ── заголовки письма: RFC 5322, 8601, 7489 ── */
  C.words = function (s) {
    return String(s).replace(/(=\?[^?]+\?[bq]\?[^?]*\?=)\s+(?==\?)/gi, '$1').replace(/=\?([^?*]+)(?:\*[^?]*)?\?([bq])\?([^?]*)\?=/gi, function (all, cs, enc, t) {
      try {
        var b = enc.toLowerCase() === 'b' ? atob(t.replace(/\s/g, '')) : t.replace(/_/g, ' ').replace(/=([0-9a-f]{2})/gi, function (m, h) { return String.fromCharCode(parseInt(h, 16)); });
        return new TextDecoder(cs).decode(Uint8Array.from(b, function (c) { return c.charCodeAt(0) & 255; }));
      } catch (e) { return all; /* незнакомая кодировка: оставляем как было */ }
    });
  };
  var L2 = /^(com|co|org|net|gov|edu|ac|msk|spb|mil)\.[a-z]{2}$/;
  C.orgDomain = function (d) { d = String(d || '').toLowerCase().replace(/\.$/, '').split('.'); var n = L2.test(d.slice(-2).join('.')) ? 3 : 2; return d.slice(-n).join('.'); };
  C.address = function (s) { var m = /<([^<>]*)>\s*$/.exec(s) || /([^\s<>,;"]+@[^\s<>,;"]+)/.exec(s); m = m ? m[1].trim() : ''; return { mail: m, domain: m.indexOf('@') > -1 ? m.split('@').pop().toLowerCase().replace(/[>.\s]+$/, '') : '' }; };
  C.mail = function (text) {
    var hs = [], cur = null;
    lines(String(text).replace(/^\s*\n/, '')).some(function (l) {
      if (!l.trim()) return hs.length > 0 || cur;                  /* пустая строка: дальше тело письма */
      if (/^[ \t]/.test(l) && cur) { cur.v += ' ' + l.trim(); return false; }
      var m = /^([!-9;-~]+)\s*:\s*(.*)$/.exec(l); if (m) { cur = { k: m[1].toLowerCase(), v: m[2].trim() }; hs.push(cur); } else if (!/^From /.test(l)) cur = null;
      return false;
    });
    var all = function (k) { return hs.filter(function (h) { return h.k === k; }).map(function (h) { return h.v; }); }, one = function (k) { return all(k)[0] || ''; };
    if (!hs.length || !(one('from') || one('received'))) return null;
    var hops = all('received').map(function (v) {
      var i = v.lastIndexOf(';'), d = i < 0 ? NaN : Date.parse(v.slice(i + 1).replace(/\([^)]*\)/g, '').trim());
      var f = /\bfrom\s+(\S+)/i.exec(v), b = /\bby\s+(\S+)/i.exec(v), ip = /\[(?:IPv6:)?([0-9a-f.:]+)\]/i.exec(v), w = /\bwith\s+(\S+)/i.exec(v);
      return { from: f ? f[1].replace(/[;,()]+$/, '') : '', by: b ? b[1].replace(/[;,()]+$/, '') : '', ip: ip ? ip[1] : '', at: isNaN(d) ? null : d, tls: w ? /^(e?smtps|esmtpsa|lmtps|utf8smtpsa?|https)$/i.test(w[1]) || /\bTLS/i.test(v) : /\bTLS/i.test(v), wait: null };
    }).reverse();
    var prev = null; hops.forEach(function (h) { if (h.at !== null) { if (prev !== null) h.wait = Math.round((h.at - prev) / 1000); prev = h.at; } });
    var times = hops.filter(function (h) { return h.at !== null; }), total = times.length > 1 ? Math.round((times[times.length - 1].at - times[0].at) / 1000) : null;
    var from = C.address(C.words(one('from'))), ret = C.address(one('return-path')), rep = C.address(C.words(one('reply-to')));
    /* верим только верхней записи: ее поставил сервер получателя, нижние мог вписать отправитель */
    /* SPF, OpenDKIM и OpenDMARC пишут отдельные записи с одним именем сервера: берем их до следующего Received */
    var arh = [], arn = '', arE = false; hs.forEach(function (h) {
      if (arE) return;
      if (h.k === 'received' && arh.length) { arE = true; return; }
      if (h.k !== 'authentication-results') return;
      var nm = /^\s*([^\s;=]+)\s*(?:\d+\s*)?;/.exec(h.v.replace(/\([^)]*\)/g, ' ')); nm = nm ? nm[1].toLowerCase() : '';
      if (!arh.length) { arn = nm; arh.push(h.v); } else if (nm && nm === arn) arh.push(h.v.slice(h.v.indexOf(';') + 1));
    });
    var ar = arh.join(';') || one('arc-authentication-results'), res = { spf: null, dkim: null, dmarc: null }, prop = {};
    if (ar) {
      var body = ar.replace(/\([^)]*\)/g, ' ').split(';').filter(function (x, i) { return i || /^\s*(spf|dkim|dmarc)\s*=/i.test(x); }), dk = [];  /* Microsoft не пишет имя сервера первым */
      body.forEach(function (x) {
        var m = /^\s*(spf|dkim|dmarc)\s*=\s*([a-z]+)/i.exec(x); if (!m) return;
        var k = m[1].toLowerCase(), v = m[2].toLowerCase().replace(/^bestguesspass$/, 'none'), d = (/(?:header\.d|header\.i|smtp\.mailfrom|header\.from)\s*=\s*"?([^\s;"]+)/i.exec(x) || [])[1] || ''; d = d.split('@').pop().toLowerCase();
        if (k === 'dkim') dk.push({ v: v, d: d }); else if (!res[k]) { res[k] = v; prop[k] = d; }
      });
      if (dk.length) { var good = dk.filter(function (x) { return x.v === 'pass'; }), al = good.filter(function (x) { return C.orgDomain(x.d) === C.orgDomain(from.domain); }), pick = al[0] || good[0] || dk[0]; res.dkim = pick.v; prop.dkim = pick.d; }
    }
    var org = C.orgDomain(from.domain), aS = res.spf === 'pass' && C.orgDomain(prop.spf || ret.domain) === org, aD = res.dkim === 'pass' && C.orgDomain(prop.dkim) === org;
    var verdict = !ar || !from.domain ? 'unknown' : res.dmarc === 'pass' || (!res.dmarc && (aS || aD)) ? 'ok' : res.dmarc === 'fail' ? 'bad' : aS || aD ? 'ok' : res.spf === 'pass' || res.dkim === 'pass' ? 'other' : res.spf || res.dkim ? 'none' : 'unknown';
    return { subject: C.words(one('subject')), from: from, ret: ret, reply: rep, date: one('date'), id: one('message-id'), hops: hops, total: total, res: res, prop: prop, alS: aS, alD: aD, verdict: verdict, ar: !!ar, unsub: !!one('list-unsubscribe'), one: /one-click/i.test(one('list-unsubscribe-post')), replyOther: !!rep.domain && !!from.domain && C.orgDomain(rep.domain) !== org, count: hs.length };
  };

  /* ── ответы SMTP: RFC 5321, 3463 ── */
  var SM = [
    ['relay', /relay(ing)?\s*(access\s*)?(is\s*)?(denied|not\s+(allowed|permitted)|prohibited)|not\s+permitted\s+to\s+relay|unable\s+to\s+relay|5\.7\.54/i],
    ['grey', /gr[ea]y\s*-?list|try\s+again\s+later.*(gr[ea]y|minutes)|postgrey/i],
    ['nodom', /[45]\.1\.8|sender\s+address\s+rejected:\s*domain\s+not\s+found/i],
    ['off', /[45]\.2\.1\b|(account|mailbox)\b.*\b(disabled|inactive|suspended)/i],
    ['list', /blocked\s+using|spamhaus|spamcop|barracuda|block\s*list|blacklist|black\s*list|\brbl\b|dnsbl|listed\s+(in|by|at)|sorbs/i],
    ['ptr', /reverse\s+(dns|hostname)|\bptr\b|cannot\s+find\s+your\s+(reverse\s+)?hostname|4\.7\.25|5\.7\.25/i],
    ['dmarc', /dmarc/i],
    ['auth', /5\.7\.26|5\.7\.515|authentication\s+level|unauthenticated|not\s+authenticated|\bspf\b|\bdkim\b|sender\s+policy/i],
    ['from', /not\s+owned\s+by|sender\s+address\s+rejected|send\s*as\s*denied|not\s+allowed\s+to\s+send\s+as|5\.7\.60/i],
    ['helo', /\b(helo|ehlo)\b.*(reject|invalid|not\s+found|denied)|(reject|invalid).*\b(helo|ehlo)\b/i],
    ['login', /authentication\s+(required|failed|unsuccessful|credentials)|5\.7\.8|5\.7\.0\s+.*auth|username\s+and\s+password|must\s+be\s+authenticated|\b535\b|\b530\b(?!.*tls)/i],
    ['tls', /starttls|must\s+issue|tls\s+(required|connection)|encryption\s+(is\s+)?required/i],
    ['full', /quota|mailbox\s+(is\s+)?full|over\s*quota|[45]\.2\.2/i],
    ['user', /user\s+(is\s+)?unknown|unknown\s+user|no\s+such\s+(user|recipient|mailbox)|does\s+not\s+exist|recipient\s+(address\s+)?rejected|invalid\s+(recipient|mailbox)|mailbox\s+(unavailable|not\s+found)|5\.1\.1|5\.1\.10/i],
    ['size', /5\.3\.4|message\s+(size|too\s+(big|large))|exceeds.*size|\b552\b.*size/i],
    ['rate', /rate\s*limit|too\s+many|4\.7\.28|throttl|limit\s+exceeded/i],
    ['spam', /\bspam\b|content\s+rejected|message\s+rejected|5\.7\.1.*policy|\b554\b/i],
    ['busy', /\b421\b|\b451\b|\b450\b|service\s+(not\s+available|unavailable)|temporar/i]
  ];
  C.smtp = function (text) {
    var ls = lines(text).map(function (x) { return x.trim(); }), CODE = /(?:^|[^\d.])([245]\d\d)(?=[\s-]|$)/g;
    var codes = function (l) { var o = [], m; CODE.lastIndex = 0; while ((m = CODE.exec(l))) o.push(m[1]); return o; }, isBad = function (c) { return c.charAt(0) !== '2'; };
    /* в отчете о недоставке ниже отказа лежит исходное письмо: его заголовки к отказу не относятся */
    var cut = -1, seen = false; ls.some(function (l, i) { if (seen && /^(received|return-path|dkim-signature|authentication-results|message-id|from|subject|mime-version)\s*:/i.test(l)) { cut = i; return true; } if (codes(l).some(isBad)) seen = true; return false; });
    if (cut > 0) ls = ls.slice(0, cut);
    var at = -1, code = ''; ls.forEach(function (l, i) { var b = codes(l).filter(isBad); if (b.length) { at = i; code = b[b.length - 1]; } });
    if (at < 0) ls.forEach(function (l, i) { var b = codes(l); if (b.length) { at = i; code = b[b.length - 1]; } });
    var s = ls.filter(Boolean).join(' '), blk = s;
    if (at > -1) {   /* сам отказ: строка с кодом, ее продолжения и такие же строки выше */
      var a = at, z = at; while (a > 0 && codes(ls[a - 1]).indexOf(code) > -1) a--;
      while (z + 1 < ls.length && ls[z + 1] && !codes(ls[z + 1]).length && !/^[a-z][\w-]*:\s/i.test(ls[z + 1])) z++;
      blk = ls.slice(a, z + 1).join(' ');
    }
    if (!s) return null;
    var cls0 = code.charAt(0), x = null, EXT = /(?:^|[^\d.])([245]\.\d{1,3}\.\d{1,3})(?![\d.])/g, m; [blk, s].some(function (t) { EXT.lastIndex = 0; while ((m = EXT.exec(t))) if (!cls0 || m[1].charAt(0) === cls0) { x = m[1]; return true; } return false; });
    if (!code && !x) return /connection\s+(timed\s+out|refused|reset)|no\s+route\s+to\s+host|network\s+is\s+unreachable|(could|can)\s?not\s+connect|lost\s+connection|operation\s+timed\s+out/i.test(s) ? { code: 0, ext: '', cls: 'later', why: 'conn' } : null;
    var cls = cls0 || x.charAt(0), why = '';
    if (cls !== '2') SM.some(function (r) { if ((r[0] !== 'busy' || cls === '4') && r[1].test(blk)) { why = r[0]; return true; } return false; });
    return { code: +code || 0, ext: x || '', cls: cls === '2' ? 'ok' : cls === '4' ? 'later' : 'no', why: cls === '2' ? 'ok' : why || (cls === '4' ? 'busy' : 'any') };
  };

  /* ── DKIM: RFC 6376, 8301 ── */
  var b64 = function (buf) { var s = '', a = new Uint8Array(buf); for (var i = 0; i < a.length; i++) s += String.fromCharCode(a[i]); return btoa(s); };
  C.b64 = b64;
  C.pem = function (buf, name) { return '-----BEGIN ' + name + '-----\n' + b64(buf).replace(/(.{64})(?=.)/g, '$1\n') + '\n-----END ' + name + '-----\n'; };
  C.domain = function (s) {
    s = String(s).trim().toLowerCase(); if (!s) return '';
    if (/^[^\s/@]+@[^\s/@]+$/.test(s)) s = s.split('@')[1];
    try { var h = new URL(/^[a-z][a-z0-9+.-]*:\/\//.test(s) ? s : 'https://' + s).hostname.replace(/\.$/, ''); return /^([a-z0-9_]([a-z0-9-]{0,61}[a-z0-9])?\.)+([a-z]{2,63}|xn--[a-z0-9-]+)$/.test(h) && h.length < 254 ? h : ''; } catch (e) { return ''; /* не домен */ }
  };
  C.selector = function (s) { s = String(s).trim().toLowerCase(); return /^[a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?(\.[a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?)*$/.test(s) ? s : ''; };
  C.chunks = function (s) { return s.match(/[\s\S]{1,255}/g) || []; };
  C.zone = function (name, rec) { return name + '. 3600 IN TXT ( ' + C.chunks(rec).map(function (x) { return '"' + x + '"'; }).join('\n    ') + ' )'; };
  C.dkimKey = function (bits) {
    return crypto.subtle.generateKey({ name: 'RSASSA-PKCS1-v1_5', modulusLength: bits, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, true, ['sign', 'verify']).then(function (k) {
      return Promise.all([crypto.subtle.exportKey('spki', k.publicKey), crypto.subtle.exportKey('pkcs8', k.privateKey)]);
    }).then(function (r) { return { rec: 'v=DKIM1; k=rsa; p=' + b64(r[0]), priv: C.pem(r[1], 'PRIVATE KEY') }; });
  };
  /* длина модуля RSA из SubjectPublicKeyInfo или голого RSAPublicKey */
  C.rsaBits = function (p) {
    var d; try { d = Uint8Array.from(atob(p), function (c) { return c.charCodeAt(0); }); } catch (e) { return 0; /* не base64 */ }
    var i = 0, tl = function () { var t = d[i++], l = d[i++]; if (l & 128) { var n = l & 127; l = 0; while (n--) l = l * 256 + d[i++]; } return { t: t, l: l }; };
    var x = tl(); if (x.t !== 48) return 0; x = tl();
    if (x.t === 48) { i += x.l; x = tl(); if (x.t !== 3) return 0; i++; x = tl(); if (x.t !== 48) return 0; x = tl(); }
    if (x.t !== 2 || i + x.l > d.length) return 0;
    while (x.l && d[i] === 0) { i++; x.l--; }
    return x.l ? (x.l - 1) * 8 + (32 - Math.clz32(d[i])) : 0;
  };
  C.dkimRead = function (text) {
    var s = String(text).trim(), q = s.match(/"[^"]*"/g); if (q) s = q.map(function (x) { return x.slice(1, -1); }).join('');
    var t = Object.create(null), dup = false; s.split(';').forEach(function (x) { var i = x.indexOf('='); if (i > 0) { var k = x.slice(0, i).trim().toLowerCase(); if (k in t) dup = true; t[k] = x.slice(i + 1).trim(); } });
    if (!('p' in t)) return null;
    var p = t.p.replace(/\s+/g, ''), o = { k: (t.k || 'rsa').toLowerCase(), bits: 0, bad: [], warn: [], rec: '' };
    if ('v' in t && t.v !== 'DKIM1') o.bad.push('v');
    if (dup) o.bad.push('dup');
    if (!p) o.bad.push('revoked');
    else if (o.k === 'rsa') { o.bits = C.rsaBits(p); if (!o.bits) o.bad.push('key'); else if (o.bits < 1024) o.bad.push('short'); else if (o.bits < 2048) o.warn.push('b1024'); }
    else if (o.k === 'ed25519') { try { if (atob(p).length !== 32) o.bad.push('key'); else o.bits = 256; } catch (e) { o.bad.push('key'); } o.warn.push('ed'); }
    else o.bad.push('alg');
    if (/(^|:)y(:|$)/.test((t.t || '').replace(/\s/g, ''))) o.warn.push('test');
    return o;
  };

  /* ── Open Graph ── */
  var ent = function (s) { return s.replace(/&(#x?[0-9a-f]+|amp|lt|gt|quot|apos|nbsp|laquo|raquo|mdash|ndash);/gi, function (m, k) { var n = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', laquo: '«', raquo: '»', mdash: '—', ndash: '–' }; if (k.charAt(0) !== '#') return n[k.toLowerCase()] || m; k = /x/i.test(k) ? parseInt(k.slice(2), 16) : +k.slice(1); return k > 0 && k < 1114112 ? String.fromCodePoint(k) : m; }); };
  C.esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  C.meta = function (html) {
    var o = Object.create(null), s = bare(String(html)), m, pos = 0;
    while ((m = tagAt(s, pos))) {
      pos = m.end;
      var t = m.name; if (m.close) continue;
      if (t === 'script' || t === 'style') { var x = s.slice(pos).search(t === 'style' ? /<\/style/i : /<\/script/i); if (x < 0) break; pos += x; continue; }
      if (t !== 'meta' && t !== 'title' && t !== 'link') continue;
      var at = attrs(m.attrs); Object.keys(at).forEach(function (k) { at[k] = ent(at[k]); });
      if (t === 'title') { if (!('title' in o)) o.title = ent(s.slice(pos, pos + 2000).split(/<\/title/i)[0]).replace(/\s+/g, ' ').trim(); }
      else if (t === 'link') { if (/\bcanonical\b/i.test(at.rel || '') && at.href) o.canonical = at.href; }
      else { var k = (at.property || at.name || '').toLowerCase(); if (/^(og:|twitter:|description$|vk:)/.test(k) && !(k in o)) o[k] = (at.content || '').trim(); }
    }
    return o;
  };
  /* q: {title, desc, url, img, w, h, kb} → коды замечаний */
  C.og = function (q) {
    var bad = [], warn = [], abs = function (u) { return /^https?:\/\/[^\s/]+\.[^\s]+$/i.test(u); };
    if (!q.title) bad.push('title'); else if (q.title.length > 70) warn.push('tlong');
    if (!q.desc) warn.push('desc'); else if (q.desc.length > 200) warn.push('dlong');
    if (!q.img) bad.push('img'); else if (!abs(q.img)) bad.push('irel'); else { if (/^http:/i.test(q.img)) warn.push('ihttp'); if (/\.svg($|\?)/i.test(q.img)) bad.push('svg'); }
    if (!q.url) warn.push('url'); else if (!abs(q.url)) bad.push('urel');
    if (q.w && q.h) { if (q.w < 200 || q.h < 200) bad.push('small'); else if (q.w < 600 || q.h < 315) warn.push('mid'); if (Math.abs(q.w / q.h - 1.91) > .12) warn.push('ratio'); }
    if (q.kb > 8192) bad.push('huge'); else if (q.kb > 600) warn.push('heavy');
    return { bad: bad, warn: warn };
  };
  C.ogTags = function (q) {
    var o = [], p = function (k, v, n) { if (v) o.push('<meta ' + (n || 'property') + '="' + k + '" content="' + C.esc(v) + '">'); };
    p('og:type', q.type || 'website'); p('og:title', q.title); p('og:description', q.desc); p('og:url', q.url); p('og:image', q.img);
    if (q.w && q.h) { p('og:image:width', String(q.w)); p('og:image:height', String(q.h)); }
    var mr = q.more || {}; p('og:image:alt', q.img && (mr['og:image:alt'] || q.title)); Object.keys(mr).forEach(function (k) { if (k === 'og:image:alt' || k === 'twitter:card' || (/^og:image:(width|height)$/.test(k) && q.w && q.h)) return; p(k, mr[k], /^twitter:/.test(k) ? 'name' : ''); }); p('twitter:card', mr['twitter:card'] || (q.w && q.h && q.w < 1.3 * q.h ? 'summary' : 'summary_large_image'), 'name');
    return o.join('\n');
  };

  /* ── JWT: RFC 7519, 7515, 8725 ── */
  var un64 = function (s) { if (!/^[A-Za-z0-9_-]*$/.test(s) || s.length % 4 === 1) throw new Error('b64'); return Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), function (c) { return c.charCodeAt(0); }); };
  var ALG = { HS: 'HMAC', RS: 'RSASSA-PKCS1-v1_5', PS: 'RSA-PSS', ES: 'ECDSA' };
  var SECRET = /(^|_)(pass|passwd|password|passport|secret|card|cvv|cvc|snils|inn|iban|private_key)$|(^|_)(card_(number|no|num)|client_secret|passport_(no|number))$/;
  var snake = function (k) { return k.replace(/([a-z0-9])([A-Z])/g, '$1_$2').replace(/[-\s]+/g, '_').toLowerCase(); };
  C.jwt = function (text, now) {
    var s = String(text).trim().replace(/^authorization\s*:\s*/i, '').replace(/^bearer\s+/i, '').replace(/^["']|["']$/g, '').replace(/\s+/g, ''), p = s.split('.');
    if (!s) return { err: 'empty' };
    if (p.length === 5) return { err: 'jwe' };
    if (p.length !== 3) return { err: 'parts' };
    var dec = function (x) { return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(un64(x))); }, h, b;
    try { h = dec(p[0]); } catch (e) { return { err: 'head' }; }
    try { b = dec(p[1]); } catch (e) { return { err: 'body' }; }
    if (!h || typeof h !== 'object' || Array.isArray(h) || !b || typeof b !== 'object' || Array.isArray(b)) return { err: 'body' };
    try { un64(p[2]); } catch (e) { return { err: 'sig' }; }
    now = now || Math.floor(Date.now() / 1000);
    var o = { h: h, b: b, parts: p, alg: String(h.alg || ''), bad: [], warn: [], state: 'live', left: null };
    var n = function (k) { return has(b, k) && typeof b[k] === 'number' && isFinite(b[k]) ? b[k] : null; };
    o.exp = n('exp'); o.iat = n('iat'); o.nbf = n('nbf');
    if (['exp', 'iat', 'nbf'].some(function (k) { return has(b, k) && n(k) === null; })) o.bad.push('num');
    if ([o.exp, o.iat, o.nbf].some(function (x) { return x !== null && x > 1e11; })) o.bad.push('ms');
    if (has(b, 'exp') && (o.exp === null || o.exp > 1e11)) o.state = 'wrong'; else if (o.exp !== null) { o.left = Math.round(o.exp - now); if (o.left <= 0) o.state = 'dead'; } else o.state = 'forever';
    if (o.nbf !== null && o.nbf > now && o.nbf < 1e11 && o.state !== 'dead' && o.state !== 'wrong') o.state = 'early';
    if (/^none$/i.test(o.alg)) o.bad.push('none'); else if (!o.alg) o.bad.push('noalg'); else if (!p[2]) o.bad.push('nosig');
    if (!has(b, 'exp')) o.warn.push('noexp'); else if (o.state !== 'wrong' && o.exp - (o.iat !== null ? o.iat : now) > 86400 * 30) o.warn.push('long');
    if (!has(b, 'aud')) o.warn.push('aud'); if (!has(b, 'iss')) o.warn.push('iss');
    if (has(h, 'jku') || has(h, 'x5u') || has(h, 'jwk')) o.warn.push('jku');
    o.leak = Object.keys(b).filter(function (k) { return SECRET.test(snake(k)) && typeof b[k] !== 'boolean'; }); if (o.leak.length) o.bad.push('leak');
    return o;
  };
  /* ключ: секрет, PEM (BEGIN PUBLIC KEY) или JWK. Ответ: ok | no | код причины */
  C.jwtVerify = function (o, key, isB64) {
    var f = o.alg.slice(0, 2), bits = o.alg.slice(2), raw = String(key).trim();
    if (/^none$/i.test(o.alg)) return Promise.resolve('none');
    if (!raw) return Promise.resolve('nokey');
    if (o.alg !== 'EdDSA' && (!has(ALG, f) || !/^(256|384|512)$/.test(bits))) return Promise.resolve('alg');
    var hash = 'SHA-' + bits, a = o.alg === 'EdDSA' ? { name: 'Ed25519' } : { name: ALG[f] };
    if (f === 'HS' || f === 'RS' || f === 'PS') a.hash = hash;
    if (f === 'ES') a.namedCurve = { 256: 'P-256', 384: 'P-384', 512: 'P-521' }[bits];
    var va = f === 'PS' ? { name: a.name, saltLength: +bits / 8 } : f === 'ES' ? { name: a.name, hash: hash } : { name: a.name };
    var data = new TextEncoder().encode(o.parts[0] + '.' + o.parts[1]), imp;
    try {
      if (f === 'HS') {
        if (/^-----BEGIN/.test(raw)) return Promise.resolve('mix');   /* открытый ключ вместо секрета: подмена алгоритма */
        imp = crypto.subtle.importKey('raw', isB64 ? un64(raw.replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')) : new TextEncoder().encode(String(key).replace(/[\r\n]+$/, '')), a, false, ['verify']);
      } else if (raw.charAt(0) === '{') { var j = JSON.parse(raw); if (Array.isArray(j.keys)) j = j.keys.filter(function (x) { return x.kid === o.h.kid; })[0] || (j.keys.length === 1 ? j.keys[0] : null); if (!j) return Promise.resolve('kid'); if (j.d) return Promise.resolve('priv'); imp = crypto.subtle.importKey('jwk', { kty: j.kty, n: j.n, e: j.e, crv: j.crv, x: j.x, y: j.y }, a, false, ['verify']); }
      else {
        if (/PRIVATE KEY/.test(raw)) return Promise.resolve('priv');
        var m = /-----BEGIN PUBLIC KEY-----([\s\S]+?)-----END PUBLIC KEY-----/.exec(raw); if (!m) return Promise.resolve('pem');
        imp = crypto.subtle.importKey('spki', Uint8Array.from(atob(m[1].replace(/\s+/g, '')), function (c) { return c.charCodeAt(0); }), a, false, ['verify']);
      }
    } catch (e) { return Promise.resolve('key'); }
    return imp.then(function (k) { return crypto.subtle.verify(va, k, un64(o.parts[2]), data); }).then(function (ok) { return ok ? 'ok' : 'no'; }, function () { return 'key'; });
  };

  root.P6 = C;
  if (typeof module !== 'undefined') module.exports = C;
})(typeof window !== 'undefined' ? window : globalThis);
