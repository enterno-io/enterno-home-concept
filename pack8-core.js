/* Восьмой пакет инструментов: расчеты без страницы. Проверка в Node: node tests/pack8-core.js. Запросов к серверу нет. */
(function (root) {
  'use strict';
  var C = {};
  var low = function (s) { return String(s).toLowerCase(); };
  var uniq = function (a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); };

  /* ── curl: разбор строки по правилам sh ── */
  C.shell = function (s) {
    s = String(s).replace(/\r\n?/g, '\n').trim().replace(/^[$#]\s+/, '');
    var out = [], cur = '', on = false, i = 0, c, ESC = { n: '\n', t: '\t', r: '\r', '\\': '\\', "'": "'", '"': '"', a: '\x07', b: '\b', f: '\f', v: '\v', e: '\x1b' };
    while (i < s.length) {
      c = s[i];
      if (c === '\\') { if (s[i + 1] === '\n') { i += 2; continue; } if (i + 1 < s.length) { cur += s[i + 1]; on = true; } i += 2; continue; }
      if (c === '$' && s[i + 1] === "'") {
        i += 2; on = true;
        while (i < s.length && s[i] !== "'") {
          if (s[i] !== '\\') { cur += s[i++]; continue; }
          var m = /^\\(?:u([0-9a-fA-F]{1,4})|x([0-9a-fA-F]{1,2}))/.exec(s.slice(i, i + 6));
          if (m) { cur += String.fromCharCode(parseInt(m[1] || m[2], 16)); i += m[0].length; } else { cur += s[i + 1] in ESC ? ESC[s[i + 1]] : '\\' + (s[i + 1] || ''); i += 2; }
        }
        if (i >= s.length) return null; i++; continue;
      }
      if (c === "'") { var z = s.indexOf("'", i + 1); if (z < 0) return null; cur += s.slice(i + 1, z); on = true; i = z + 1; continue; }
      if (c === '"') {
        i++; on = true;
        while (i < s.length && s[i] !== '"') { if (s[i] === '\\' && /["\\$`\n]/.test(s[i + 1] || '')) { if (s[i + 1] !== '\n') cur += s[i + 1]; i += 2; } else cur += s[i++]; }
        if (i >= s.length) return null; i++; continue;
      }
      if (/\s/.test(c)) { if (on) out.push(cur); cur = ''; on = false; i++; continue; }
      if (/[|;&<>]/.test(c)) break; /* дальше уже другая команда */
      cur += c; on = true; i++;
    }
    if (on) out.push(cur);
    return out;
  };

  var LONG = { '--request': 'X', '--header': 'H', '--data': 'd', '--data-raw': 'raw', '--data-ascii': 'd', '--data-binary': 'bin', '--data-urlencode': 'enc', '--json': 'json', '--form': 'F', '--form-string': 'F', '--user': 'u', '--cookie': 'b', '--user-agent': 'A', '--referer': 'e', '--url': 'url', '--insecure': 'k', '--location': 'L', '--head': 'I', '--get': 'G', '--upload-file': 'T', '--oauth2-bearer': 'bearer', '--compressed': 'z', '--max-time': 'm' };
  var SKIP1 = /^--(output|connect-timeout|retry|retry-delay|retry-max-time|proxy|proxy-user|proxy-header|proxy-cacert|url-query|cacert|cert|key|resolve|interface|cookie-jar|write-out|dump-header|limit-rate|max-redirs|config|ciphers|range|connect-to|noproxy|tls-max|aws-sigv4|cert-type|key-type|pass|unix-socket|socks5|socks5-hostname|preproxy|max-filesize|keepalive-time|trace|trace-ascii|stderr|expect100-timeout|speed-limit|speed-time|doh-url|dns-servers)$/;
  var FLAG = 'kLIGsSvifgNOJ0146#', ARG = 'XHdFubAemowxcDTrECKyYzPtQU';
  C.curl = function (s) {
    if (/\^\s*\n/.test(s) || /\^"/.test(s)) return { err: 'cmd' };
    var a = C.shell(s); if (!a) return { err: 'quote' };
    if (!a.length) return { err: 'empty' };
    if (!/(^|\/)curl(\.exe)?$/.test(a[0])) return { err: 'notcurl' };
    var r = { url: '', method: '', headers: [], data: null, form: [], insecure: false, follow: false, file: false, json: false }, parts = [], get = false, head = false, put = function (n, v) { r.headers.push([n, v]); };
    var has = function (n) { return r.headers.some(function (h) { return low(h[0]) === low(n); }); };
    var set = function (k, v) {
      if (k === 'X') r.method = v.toUpperCase();
      else if (k === 'H') { var p = v.indexOf(':'); if (p > 0 && v.slice(p + 1).trim()) put(v.slice(0, p).trim(), v.slice(p + 1).trim()); else if (/;$/.test(v)) put(v.slice(0, -1), ''); }
      else if (k === 'd' || k === 'bin' || k === 'json') { if (v[0] === '@') r.file = true; if (k === 'json') r.json = true; parts.push(k === 'd' && v[0] !== '@' ? v.replace(/[\r\n]/g, '') : v); }
      else if (k === 'raw') parts.push(v); else if (k === 'bearer') put('Authorization', 'Bearer ' + v);
      else if (k === 'T') { r.file = r.put = true; parts.push('@' + v); }
      else if (k === 'enc') { var q = v.indexOf('='); if (/^[^=]*@/.test(v)) { r.file = true; parts.push(v); } else parts.push(q > 0 ? v.slice(0, q + 1) + encodeURIComponent(v.slice(q + 1)) : encodeURIComponent(q === 0 ? v.slice(1) : v)); }
      else if (k === 'F') { var f = v.indexOf('='); if (/^[@<]/.test(v.slice(f + 1))) r.file = true; r.form.push([v.slice(0, f), v.slice(f + 1)]); }
      else if (k === 'u') r.user = v; else if (k === 'b') { if (v.indexOf('=') > 0) put('Cookie', v); else r.file = true; }
      else if (k === 'A') put('User-Agent', v); else if (k === 'e') put('Referer', v); else if (k === 'url') r.url = r.url || v; else if (k === 'm') r.time = v;
      else if (k === 'k') r.insecure = true; else if (k === 'L') r.follow = true; else if (k === 'I') head = true; else if (k === 'G') get = true;
    };
    for (var i = 1; i < a.length; i++) {
      var t = a[i];
      if (/^--./.test(t)) { var eq = /^(--[a-z0-9-]+)=([\s\S]*)$/.exec(t); if (eq && LONG[eq[1]]) { set(LONG[eq[1]], eq[2]); continue; } var l = LONG[t]; if (l) set(l, /^[kLIGz]$/.test(l) ? '' : a[++i] || ''); else if (SKIP1.test(t)) i++; continue; }
      if (/^-./.test(t)) {
        for (var j = 1; j < t.length; j++) { var c = t[j]; if (FLAG.indexOf(c) >= 0) { set(c, ''); continue; } if (ARG.indexOf(c) >= 0) { var v = t.slice(j + 1) || a[++i] || ''; if ('XHdFubAemT'.indexOf(c) >= 0) set(c, v); } break; }
        continue;
      }
      if (!r.url) r.url = t;
    }
    if (!r.url) return { err: 'nourl' };
    if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(r.url)) r.url = 'http://' + r.url;
    if (!/^https?:\/\//i.test(r.url)) return { err: 'proto' };
    try { r.host = new URL(r.url).hostname; } catch (e) { return { err: 'url' }; }
    /* логин в адресе равен ключу -u: переносим, чтобы скрыть пароль и чтобы fetch не отказал */
    var ui = /^(https?:\/\/)([^\/?#]*)@/i.exec(r.url); if (ui) { r.url = ui[1] + r.url.slice(ui[0].length); if (!r.user) try { r.user = decodeURIComponent(ui[2]); } catch (e) { r.user = ui[2]; } }
    if (parts.length) { var body = r.json ? parts.join('') : parts.join('&'); if (get) r.url += (r.url.indexOf('?') < 0 ? '?' : '&') + body; else r.data = body; }
    r.auto = !r.method; r.method = r.method || (head ? 'HEAD' : r.put ? 'PUT' : r.data !== null || r.form.length ? 'POST' : 'GET');
    if (r.json) { if (!has('Content-Type')) put('Content-Type', 'application/json'); if (!has('Accept')) put('Accept', 'application/json'); }
    r.type = (r.headers.filter(function (h) { return low(h[0]) === 'content-type'; })[0] || [])[1] || '';
    if (r.put && !r.type) put('Content-Type', r.type = 'application/octet-stream');
    if (r.data !== null && !r.type) { r.type = 'application/x-www-form-urlencoded'; r.typeAuto = true; put('Content-Type', r.type); }
    r.issues = C.reqIssues(r);
    return r;
  };
  /* имя говорит, что внутри секрет: password, client_secret, X-Auth-Key, sessionId */
  /* «key: color» и «tokens: 512» секретом не бывают: у таких имен смотрим и на значение */
  var tame = function (n, v) { n = low(n); return v !== undefined && (n === 'key' && /^(colou?r|size|name|title|label|type|status|state|date|price|brand|model|weight|height|width|material|country|city|lang|language|locale|theme|id|value|email|phone|sort|order|page|limit|category|tag)$/i.test(v) || n === 'cache_key' && /^[a-z]+([:_-][a-z]+)*$/i.test(v) && v.length < 24 || /^((prompt|completion|input|output|total|cached|reasoning)_)?tokens$/.test(n) && /^\d{1,7}$/.test(v)); };
  var sec = function (n, val) { if (tame(n, val)) return false; n = low(String(n).replace(/([a-z0-9])([A-Z])/g, '$1_$2')); return !/idempotency|author(?!iz)|public|tokeni[sz]|(max|min|total|num|count)_?tokens?|tokens?_?(count|limit|type|num)|(sort|primary|foreign|partition|order|group)[_-]?key/.test(n) && /passw|passphrase|(^|[^a-z])(pass|pwd|key|sig|sid|pin|otp|cvv|cvc|jwt|hash)([^a-z]|$)|secret|token|api_?key|auth|signature|session|credential|cookie/.test(n); };
  var dec = function (s) { try { return decodeURIComponent(s.replace(/\+/g, ' ')); } catch (e) { return s; } };
  /* значение поля: внутри может лежать JSON или адрес, обычным видом или закодированный */
  var maskV = function (v) { var d = dec(v), x = maskS(d); if (x === d) return v; return d === v ? x : encodeURIComponent(x).replace(/%2A/gi, '*'); };
  var maskQ = function (s, url) { return s.replace(url ? /([?&#]|^)([^=&?#\s]+)=([^&#]+)/g : /(&|^)([^=&\s]+)=([^&]+)/g, function (m, a, k, v) { return a + k + '=' + (/^key$/i.test(dec(k)) || sec(dec(k), dec(v)) || dec(k) === 'code' && (url ? v.length > 15 : /(^|&)grant_type=/.test(s)) ? '***' : maskV(v)); }); };
  /* ключ бывает и в самом пути: Telegram, Slack, Discord */
  C.maskUrl = function (u) {
    u = u.replace(/^(https?:\/\/)[^\/?#@]*@/i, '$1***@'); var i = u.search(/[?#]/), p = i < 0 ? u : u.slice(0, i);
    p = p.replace(/(\/bot)\d+:[^\/]+/i, '$1***').replace(/(hooks\.slack\.com\/(?:services|workflows)\/).+/i, '$1***').replace(/(discord(?:app)?\.com\/api\/webhooks\/\d+\/)[^\/]+/i, '$1***');
    return known(p) + (i < 0 ? '' : maskQ(known(u.slice(i)), true));
  };
  /* ключи, которые узнаются по виду */
  var known = function (s) { return s.replace(/(?<![\w-])eyJ[\w-]{8,}\.[\w-]+(\.[\w-]*)?|\b(sk|pk|rk)[-_](live|test|proj|ant)?[-_]?[\w-]{16,}|\bgh[pousr]_\w{20,}|\bgithub_pat_\w{20,}|\bglpat-[\w-]{16,}|\bxox[abprs]-[\w-]{10,}|\bAKIA[0-9A-Z]{16}\b/g, '***'); };
  /* JSON правим по частям, а не собираем заново: длинные числа и пробелы остаются как были */
  var maskJ = function (s) {
    var st = [], key = null; return s.replace(/"(?:[^"\\]|\\.)*"|[{}\[\],:]|[^\s{}\[\],:"]+/g, function (t, at) {
      var top = st[st.length - 1], on = top && (top.on || !top.arr && key !== null && sec(key));
      if (t === '{' || t === '[') { st.push({ arr: t === '[', on: !!on }); key = null; return t; }
      if (t === '}' || t === ']') { st.pop(); key = null; return t; } if (t === ',') { key = null; return t; } if (t === ':') return t;
      if (top && !top.arr && key === null && t[0] === '"' && /^\s*:/.test(s.slice(at + t.length, at + t.length + 20))) { key = JSON.parse(t); return t; }
      if (on && !(top && !top.arr && !top.on && tame(key, t[0] === '"' ? JSON.parse(t) : t))) return /^(""|null|true|false)$/.test(t) ? t : '"***"'; if (t[0] !== '"') return t;
      var v = JSON.parse(t), x = maskS(v); return x === v ? t : JSON.stringify(x);
    });
  };
  /* любой текст: JSON, адреса и пары «имя: "значение"», как в GraphQL */
  var maskS = function (s) {
    if (/^\s*[[{]/.test(s) && isJson(s)) return maskJ(s);
    return known(s.replace(/https?:\/\/[^\s"'<>\\]+/gi, C.maskUrl).replace(/(["']?)(?<![\w.-])([\w.-]+)\1(\s*[:=]\s*)("(?:[^"\\]|\\.)+"|'[^']+')/g, function (m, q, k, c, v) { return sec(k, v.slice(1, -1)) ? q + k + q + c + v[0] + '***' + v[0] : m; }).replace(/((["'])([\w.-]{1,80})\2\s*:\s*["'])(?:[^"'\\]|\\.)+\\?$/, function (m, h, q, k) { return sec(k) ? h + '***' : m; }));
  };
  C.maskBody = function (s) {
    if (s[0] === '@') return s;
    if (isJson(s)) return maskJ(s);
    /* multipart, как его копирует браузер */
    if (/^--/.test(s) && /content-disposition:/i.test(s)) return s.replace(/(content-disposition:[^\r\n]*?;\s*name="([^"]*)"[^\r\n]*(?:\r?\n[^\r\n]+)*\r?\n\r?\n)([\s\S]*?)(?=\r?\n--|$)/gi, function (m, h, k, v) { return h + (sec(k) && v ? '***' : maskS(v)); });
    if (/^\s*[[{<]/.test(s)) return maskS(s).replace(/(["']?)(?<![\w.-])([\w.-]+)\1(\s*:\s*)([^\s,}\]"'<]+)/g, function (m, q, k, c, v) { return sec(k, v) ? q + k + q + c + '"***"' : m; }).replace(/<([\w:.-]+)([^<>]*)>([^<]+)(?=<\/)/g, function (m, k, x) { return sec(k) ? '<' + k + x + '>***' : m; });
    return /^[^=&\s]+=/.test(s) ? maskQ(s) : maskS(s);
  };
  var isJson = function (s) { try { return typeof JSON.parse(s) === 'object'; } catch (e) { return false; } };
  C.reqIssues = function (r) {
    var o = [], looks = r.data !== null && /^\s*[[{]/.test(r.data), body = r.data !== null || r.form.length;
    if (r.typeAuto && looks && isJson(r.data)) o.push('jsontype');
    if (/json/i.test(r.type) && r.data !== null && !r.file && !isJson(r.data) && !/^\s*("|-?\d|true|false|null)/.test(r.data)) o.push('badjson');
    if (body && /^(GET|HEAD)$/.test(r.method)) o.push('getbody');
    if (!body && /^(POST|PUT|PATCH)$/.test(r.method)) o.push('nobody');
    if (/^http:/i.test(r.url) && !/^(localhost|127\.|\[?::1)/.test(r.host)) o.push('http');
    if (r.insecure) o.push('insecure');
    var mk = C.mask(r); if (['url', 'user', 'headers', 'data', 'form'].some(function (k) { return JSON.stringify(mk[k]) !== JSON.stringify(r[k]); })) o.push('secret');
    if (C.priv(r.host)) o.push('private');
    if (r.file) o.push('file');
    return o;
  };
  /* ключи заменяем понятной заглушкой: такой запрос можно показать другим */
  C.mask = function (r) {
    var x = Object.assign({}, r); x.url = C.maskUrl(r.url); if (r.user) x.user = /^[^:]+:./.test(r.user) ? r.user.split(':')[0] + ':***' : '***';
    if (r.data !== null) x.data = C.maskBody(r.data); x.form = r.form.map(function (f) { return /^[@<]/.test(f[1]) ? f : [f[0], sec(f[0]) ? '***' : maskS(f[1])]; });
    x.headers = r.headers.map(function (h) { if (!sec(h[0])) return [h[0], maskS(h[1])]; if (/cookie/i.test(h[0])) return [h[0], h[1].replace(/=[^;]*/g, '=***')]; var m = /^(\S+)\s+\S/.exec(h[1]); return [h[0], (/authorization/i.test(h[0]) && m ? m[1] + ' ' : '') + '***']; });
    return x;
  };
  var sq = function (s) { return "'" + String(s).replace(/'/g, "'\\''") + "'"; }, js = function (s) { return JSON.stringify(String(s)).replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029').replace(/<\//g, '<\\/'); }, php = function (s) { return "'" + String(s).replace(/\\/g, '\\\\').replace(/'/g, "\\'") + "'"; };
  var py = function (s) { return JSON.stringify(String(s)); };
  C.b64 = function (s) { return typeof btoa === 'function' ? btoa(unescape(encodeURIComponent(s))) : Buffer.from(s, 'utf8').toString('base64'); };
  C.code = function (r, lang) {
    var form = r.form.length, H = r.headers.filter(function (h) { return !(form && /^content-type$/i.test(h[0])); }), o = [];
    if (lang === 'curl') {
      o.push('curl -sS -i' + (r.follow ? ' -L' : '') + (r.insecure ? ' -k' : '') + (r.method === 'HEAD' ? ' -I' : r.method !== (r.data !== null || form ? 'POST' : 'GET') ? ' -X ' + r.method : '') + ' ' + sq(r.url));
      if (r.user) o.push('-u ' + sq(r.user)); H.forEach(function (h) { o.push('-H ' + sq(h[1] === '' ? h[0] + ';' : h[0] + ': ' + h[1])); });
      if (r.data !== null) o.push((r.file ? '--data-binary ' : '--data-raw ') + sq(r.data)); r.form.forEach(function (f) { o.push('-F ' + sq(f[0] + '=' + f[1])); });
      return o.join(' \\\n  ');
    }
    if (lang === 'js') {
      var hs = r.user ? H.concat([['Authorization', 'Basic ' + (/\*\*\*/.test(r.user) ? '***' : C.b64(r.user))]]) : H;
      if (form) { o.push('const form = new FormData();'); r.form.forEach(function (f) { o.push('form.append(' + js(f[0]) + ', ' + (/^[@<]/.test(f[1]) ? 'fileInput.files[0]' : js(f[1])) + ');'); }); o.push(''); }
      o.push('const res = await fetch(' + js(r.url) + ', {', '  method: ' + js(r.method) + ',');
      if (hs.length) { o.push('  headers: {'); hs.forEach(function (h) { o.push('    ' + js(h[0]) + ': ' + js(h[1]) + ','); }); o.push('  },'); }
      if (form) o.push('  body: form,'); else if (r.data !== null) o.push('  body: ' + (r.file && r.data[0] === '@' ? 'fileInput.files[0]' : js(r.data)) + ',');
      if (!r.follow) o.push("  redirect: 'manual',");
      o.push('});', 'console.log(res.status, await res.text());'); return o.join('\n');
    }
    if (lang === 'py') {
      o.push('import requests', '', 'res = requests.request(', '    ' + py(r.method) + ', ' + py(r.url) + ',');
      if (H.length) { o.push('    headers={'); H.forEach(function (h) { o.push('        ' + py(h[0]) + ': ' + py(h[1]) + ','); }); o.push('    },'); }
      if (r.user) { var u = r.user.indexOf(':'); o.push('    auth=(' + py(u < 0 ? r.user : r.user.slice(0, u)) + ', ' + py(u < 0 ? '' : r.user.slice(u + 1)) + '),'); }
      if (form) { o.push('    files={'); r.form.forEach(function (f) { o.push('        ' + py(f[0]) + ': ' + (/^[@<]/.test(f[1]) ? 'open(' + py(f[1].slice(1).split(';')[0]) + ', "rb")' : '(None, ' + py(f[1]) + ')') + ','); }); o.push('    },'); }
      else if (r.data !== null) o.push('    data=' + (r.file && r.data[0] === '@' ? 'open(' + py(r.data.slice(1)) + ', "rb")' : py(r.data) + '.encode("utf-8")') + ',');
      o.push('    timeout=30,', '    allow_redirects=' + (r.follow ? 'True' : 'False') + ',' + (r.insecure ? '\n    verify=False,' : ''), ')', 'print(res.status_code, res.text)'); return o.join('\n');
    }
    o.push('<?php', '$ch = curl_init(' + php(r.url) + ');', 'curl_setopt_array($ch, [', '    CURLOPT_RETURNTRANSFER => true,', '    CURLOPT_TIMEOUT => 30,', r.method === 'HEAD' ? '    CURLOPT_NOBODY => true,' : '    CURLOPT_CUSTOMREQUEST => ' + php(r.method) + ',');
    if (r.follow) o.push('    CURLOPT_FOLLOWLOCATION => true,'); if (r.insecure) o.push('    CURLOPT_SSL_VERIFYPEER => false,'); if (r.user) o.push('    CURLOPT_USERPWD => ' + php(r.user) + ',');
    if (H.length) { o.push('    CURLOPT_HTTPHEADER => ['); H.forEach(function (h) { o.push('        ' + php(h[1] === '' ? h[0] + ';' : h[0] + ': ' + h[1]) + ','); }); o.push('    ],'); }
    if (form) { o.push('    CURLOPT_POSTFIELDS => ['); r.form.forEach(function (f) { o.push('        ' + php(f[0]) + ' => ' + (/^[@<]/.test(f[1]) ? 'new CURLFile(' + php(f[1].slice(1).split(';')[0]) + ')' : php(f[1])) + ','); }); o.push('    ],'); }
    else if (r.data !== null) o.push('    CURLOPT_POSTFIELDS => ' + (r.file && r.data[0] === '@' ? 'file_get_contents(' + php(r.data.slice(1)) + ')' : php(r.data)) + ',');
    o.push(']);', '$body = curl_exec($ch);', 'echo $body === false ? curl_error($ch) : curl_getinfo($ch, CURLINFO_RESPONSE_CODE) . "\\n" . $body;'); return o.join('\n');
  };

  /* ── внутренние адреса ── */
  C.priv = function (h) {
    h = low(h).replace(/^\[|\]$/g, '');
    if (/^(localhost|.*\.(local|localhost|internal|lan|home\.arpa))$/.test(h)) return true;
    var v4 = /^::ffff:(?:([0-9a-f]{1,4}):([0-9a-f]{1,4})|([\d.]+))$/.exec(h); if (v4) { var x = parseInt(v4[1], 16), y = parseInt(v4[2], 16); return C.priv(v4[3] || [x >> 8, x & 255, y >> 8, y & 255].join('.')); }
    if (h.indexOf(':') >= 0) return /^(::1?$|f[cd]|fe[89ab])/.test(h);
    var m = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/.exec(h); if (!m) return false; var a = +m[1], b = +m[2];
    return a === 10 || a === 127 || a === 0 || a === 172 && b >= 16 && b <= 31 || a === 192 && b === 168 || a === 169 && b === 254 || a === 100 && b >= 64 && b <= 127;
  };

  /* ── список адресов ── */
  /* запятая и точка с запятой бывают частью адреса, поэтому режем только там, где дальше начинается новый адрес */
  var HEAD = /^\s*["']?(url|адрес|address|link|ссылка|domain|домен|loc)["']?\s*[,;\t]/i, DOM = /^["'<(]*[^\s,;\/:?#=]+\.[a-z\u0400-\u04ff][a-z0-9\u0400-\u04ff-]+(?=[\/:?#"'>)]|$)/i;
  /* после пути запятая обычно часть адреса (name,file.html), кроме явного домена в известной зоне */
  var ZONE = /^[a-z0-9\u0400-\u04ff-]+(\.[a-z0-9\u0400-\u04ff-]+)*\.(ru|su|com|net|org|io|info|biz|by|kz|ua|uk|de|eu|online|shop|store|site|dev|app|\u0440\u0444)([\/:?#]|$)/i;
  C.cells = function (s) {
    var out = [], csv = HEAD.test(s), n = function (x, c) { return x.split(c).length; }, trim = function (x) { x = x.replace(/^["'<(]+/, ''); var k = n(x, ')') - n(x, '('), z = x.length; while (z && '>"\'),;'.indexOf(x[z - 1]) >= 0) { if (x[z - 1] === ')' && k-- <= 0) break; z--; } return x.slice(0, z); };
    s.split(/\r?\n/).forEach(function (l, i) {
      if (csv && !i) return;
      if (csv || /^\s*"[^"]*"\s*[,;\t]/.test(l)) {
        var c = (l.match(/"(?:[^"]|"")*"|[^,;\t"]+/g) || []).map(function (x) { return x.trim().replace(/^"|"$/g, '').replace(/""/g, '"'); }).filter(Boolean), u = c.filter(function (x) { return /^https?:\/\//i.test(x) || DOM.test(x) && !/\s/.test(x); });
        if (u.length) out.push(u[0]); else if (c.length) out.push(c[0]); return;
      }
      l.split(/\s+/).forEach(function (w) {
        var cur = ''; w.split(/([,;])/).forEach(function (p, k, all) {
          if (k % 2) return; var sep = k ? all[k - 1] : '', bare = cur.replace(/^["'<(]*(https?:\/\/)?/i, ''), path = /^[^\/?#]+[\/?#]./.test(bare) && !(bare.indexOf('?') < 0 && ZONE.test(p));
          if (!cur) { cur = p; return; }
          if (/^["'<(]*https?:\/\//i.test(p) || !path && DOM.test(p)) { out.push(cur); cur = p; return; }
          if (!path && !/^https?:\/\//i.test(cur) && !DOM.test(cur)) { out.push(cur); cur = p; return; }
          if (k === all.length - 1 && cur.indexOf('?') < 0 && /^([1-5]\d\d)?$/.test(p)) return;
          cur += sep + p;
        }); if (cur) out.push(cur);
      });
    });
    return out.map(trim).filter(Boolean);
  };
  C.urls = function (s, size) {
    s = String(s); var xml = /<loc>/i.test(s), raw = [], m, re = /<loc>\s*(?:<!\[CDATA\[)?([\s\S]*?)(?:\]\]>)?\s*<\/loc>/gi;
    if (xml) while ((m = re.exec(s))) raw.push(m[1].trim().replace(/&amp;/g, '&')); else raw = C.cells(s);
    var seen = Object.create(null), near = Object.create(null), o = { ok: [], dup: 0, bad: [], priv: [], near: 0, hash: 0, total: 0, sitemap: xml && /<sitemapindex/i.test(s) };
    raw.forEach(function (x) {
      if (!/^https?:\/\//i.test(x) && !/^[^\s\/:]+\.[^\s\/:]{2,}(:\d+)?([\/?#]|$)/.test(x) && !/^[a-z][a-z0-9+.-]*:/i.test(x)) { if (/^(url|адрес|address|link|ссылка|domain|домен|loc)$/i.test(x) || /^\d{1,6}$/.test(x)) return; o.total++; o.bad.push(x); return; }
      o.total++; var u; try { u = new URL(/^[a-z][a-z0-9+.-]*:\/\//i.test(x) ? x : 'https://' + x); } catch (e) { o.bad.push(x); return; }
      if (!/^https?:$/.test(u.protocol) || !/[.:]/.test(u.hostname) && u.hostname !== 'localhost') { o.bad.push(x); return; }
      if (u.username || u.password) { o.bad.push(x.replace(/\/\/[^@\/]*@/, '//***@')); return; }
      if (C.priv(u.hostname)) { o.priv.push(x); return; }
      if (u.hash) { u.hash = ''; o.hash++; }
      var k = u.href; if (seen[k]) { o.dup++; return; } seen[k] = 1;
      var q = u.hostname.replace(/^www\./, '') + u.pathname.replace(/\/$/, '') + u.search; if (near[q]) o.near++; near[q] = 1; o.ok.push(k);
    });
    o.hosts = uniq(o.ok.map(function (x) { return new URL(x).hostname; })).length; o.parts = [];
    for (var i = 0; i < o.ok.length; i += size) o.parts.push(o.ok.slice(i, i + size));
    return o;
  };

  /* ── расписание: самый длинный промежуток между запусками ── */
  var MON = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], DAY = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'], AT = { '@hourly': '0 * * * *', '@daily': '0 0 * * *', '@midnight': '0 0 * * *', '@weekly': '0 0 * * 0', '@monthly': '0 0 1 * *', '@yearly': '0 0 1 1 *', '@annually': '0 0 1 1 *' };
  var fieldOf = function (s, a, b, names, base) {
    var set = Object.create(null), n = 0, ok = low(s).split(',').every(function (p) {
      var m = /^(\*|[a-z0-9]+)(?:-([a-z0-9]+))?(?:\/(\d+))?$/.exec(p); if (!m) return false;
      var v = function (x) { var k = names ? names.indexOf(x) : -1; return k >= 0 ? k + base : /^\d+$/.test(x) ? +x : NaN; }, st = m[3] === undefined ? 1 : +m[3];
      if (m[1] === '*' && m[2]) return false; var f = m[1] === '*' ? a : v(m[1]), t = m[1] === '*' ? b : m[2] ? v(m[2]) : m[3] ? b : f;
      if (!(f >= a && t <= b && f <= t && st > 0)) return false; for (var i = f; i <= t; i += st) { set[i] = 1; n++; } return true;
    }); return ok && n ? set : null;
  };
  C.cron = function (s) {
    var line = String(s).trim().replace(/\s+/g, ' '), q = line.split(' '), cmd = '';
    if (/^@reboot\b/i.test(line)) return { err: 'reboot' };
    if (q[0] && q[0][0] === '@') { if (!AT[low(q[0])]) return null; cmd = q.slice(1).join(' '); q = AT[low(q[0])].split(' '); } else { cmd = q.slice(5).join(' '); q = q.slice(0, 5); }
    if (q.length < 5) return null;
    var mi = fieldOf(q[0], 0, 59), h = fieldOf(q[1], 0, 23), d = fieldOf(q[2], 1, 31), mo = fieldOf(q[3], 1, 12, MON, 1), w = fieldOf(q[4], 0, 7, DAY, 0);
    if (!mi || !h || !d || !mo || !w) return null; if (w[7]) w[0] = 1;
    var any = q[2][0] === '*' || q[4][0] === '*', times = [], prev = null, gap = 0, min = Infinity, n = 0;
    Object.keys(h).forEach(function (x) { Object.keys(mi).forEach(function (y) { times.push(+x * 60 + +y); }); }); times.sort(function (x, y) { return x - y; });
    for (var i = 0; i < 366 * 8 + 2; i++) { /* восемь лет: захватываем 29 февраля */
      var t = new Date(Date.UTC(2027, 0, 1 + i)), D = d[t.getUTCDate()], W = w[t.getUTCDay()]; if (!mo[t.getUTCMonth() + 1] || !(any ? D && W : D || W)) continue;
      var first = i * 1440 + times[0], last = i * 1440 + times[times.length - 1]; if (prev !== null) { gap = Math.max(gap, first - prev); min = Math.min(min, first - prev); } prev = last; n++;
      if (n === 1) for (var k = 1; k < times.length; k++) { gap = Math.max(gap, times[k] - times[k - 1]); min = Math.min(min, times[k] - times[k - 1]); }
    }
    if (!n || !gap) return { err: 'never' };
    return { gap: gap, min: min, cmd: cmd, expr: q.join(' '), at: times[0] };
  };
  /* расписание словами: «раз в 15 минут», every 2 hours, 30. Непонятное слово — отказ, а не догадка */
  var UNIT = [[/^(м|мин|минут[аыу]?|m|min|mins|minutes?)$/, 1], [/^(ч|час|часа|часов|h|hours?)$/, 60], [/^(д|день|дня|дней|сутки|суток|d|days?)$/, 1440], [/^(недел[яюьи]|weeks?|w)$/, 10080], [/^(hourly|ежечасно)$/, 60], [/^(daily|ежедневно)$/, 1440], [/^(weekly|еженедельно)$/, 10080]];
  C.every = function (s) {
    var line = low(String(s).trim()).replace(/ё/g, 'е').replace(/(\d)([a-zа-я])/g, '$1 $2'), n = null, u = 0, ok = !!line;
    line.split(/\s+/).forEach(function (w) {
      if (/^(раз|один|в|кажд(ый|ую|ые|ое|ая)|every|once|per|a|an|each)$/.test(w)) return;
      if (/^\d{1,6}$/.test(w)) { if (n !== null || u) ok = false; n = +w; return; }
      var x = UNIT.filter(function (q) { return q[0].test(w); })[0]; if (!x || u) ok = false; else u = x[1];
    });
    if (!ok || n === null && !u || n === 0) return null;
    var g = (n === null ? 1 : n) * (u || 1); if (g > 1440) return { err: 'long' };
    return { gap: g, min: g, cmd: '', expr: g === 1440 ? '0 3 * * *' : g === 1 ? '* * * * *' : g < 60 && 60 % g === 0 ? '*/' + g + ' * * * *' : g === 60 ? '0 * * * *' : g % 60 === 0 && 24 % (g / 60) === 0 ? '0 */' + g / 60 + ' * * *' : '', period: true };
  };
  C.plan = function (s) { return C.cron(s) || C.every(s); };
  /* команда с сигналом. В crontab знак % означает конец строки, поэтому там он с косой чертой */
  C.beat = function (o, kind, url) {
    var cmd = String(o.cmd).trim().replace(/\s+#[^'"]*$/, '').replace(/[\s;&]+$/, ''), sh = cmd.replace(/\\%/g, '%'), one = 'curl -fsS -m 10 -o /dev/null', cu = 'curl -fsS -m 10 --retry 3 --retry-max-time 20 -o /dev/null';
    if (kind === 'cron') return (o.expr ? o.expr + ' ' : '') + cmd.replace(/\\?%/g, '\\%') + '; ' + cu + ' "' + url + '?exit_code=$?"';
    if (kind === 'sh') return ['#!/bin/sh', "URL='" + url + "'", 'ID=$(date +%s)-$$', 'OUT=$(mktemp)', one + ' "$URL?state=start&run_id=$ID"', '{', '  ' + sh, '} > "$OUT" 2>&1', 'CODE=$?', 'cat "$OUT"', 'tail -c 4000 "$OUT" | ' + cu + ' --data-urlencode output@- "$URL?run_id=$ID&exit_code=$CODE"', 'rm -f "$OUT"', 'exit $CODE'].join('\n');
    if (kind === 'bx') return ['// /local/php_interface/init.php', 'function enternoSignalAgent()', '{', "    $http = new \\Bitrix\\Main\\Web\\HttpClient(['socketTimeout' => 5, 'streamTimeout' => 5]);", "    $http->get('" + url + "');", "    return 'enternoSignalAgent();';", '}', '', '// ' + o.once, "CAgent::AddAgent('enternoSignalAgent();', '', 'N', " + Math.min(o.gap, 1440) * 60 + ');'].join('\n');
    if (kind === 'lv') return !o.expr ? '' : ["// routes/console.php", 'use Illuminate\\Support\\Facades\\Schedule;', '', "Schedule::command('" + o.art + "')", "    ->cron('" + o.expr + "')", "    ->pingBefore('" + url + "?state=start')", "    ->pingOnSuccess('" + url + "')", "    ->pingOnFailure('" + url + "?state=fail');"].join('\n');
    return ["$u = '" + url + "'", "& 'C:\\scripts\\backup.bat'", 'Invoke-RestMethod -TimeoutSec 10 "${u}?exit_code=$LASTEXITCODE"'].join('\r\n').replace(/\r/g, '');
  };
  /* допуск: сколько ждать сверх расписания, в минутах */
  C.grace = function (gap, run) { var g = Math.max(5, Math.ceil(run * 1.5), Math.min(60, Math.ceil(gap * .1))); return g <= 10 ? g : Math.ceil(g / 5) * 5; };

  /* ── разметка: теги по порядку, без комментариев ── */
  C.tags = function (s) {
    /* проход посимвольный: на испорченной разметке общий шаблон перебирал варианты и вешал вкладку */
    s = String(s); var o = [], i = 0, wild = false, head = /^<(\/?)([a-z][a-z0-9:-]*)/i;
    while ((i = s.indexOf('<', i)) >= 0) {
      if (s.substr(i, 4) === '<!--') { var c = s.indexOf('-->', i + 4); if (c < 0) break; i = c + 3; continue; }
      var m = head.exec(s.substr(i, 40)); if (!m) { i++; continue; }
      var j = i + m[0].length, q = '', x; if (!wild) { for (; j < s.length; j++) { x = s[j]; if (q) { if (x === q) q = ''; } else if (x === '"' || x === "'") q = x; else if (x === '>') break; } if (j >= s.length) wild = true; }
      if (wild) { j = s.indexOf('>', i); if (j < 0) break; }
      var name = low(m[2]), t = { n: name, end: !!m[1], a: Object.create(null), at: i, to: j + 1, raw: s.slice(i, j + 1), text: '' }, a, at = /([^\s=\/"'>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+)))?/g, body = s.slice(i + m[0].length, j).replace(/data:[^"'\s>]{500,}/g, 'data:').slice(0, 20000);
      while ((a = at.exec(body))) if (!(low(a[1]) in t.a)) t.a[low(a[1])] = (a[2] !== undefined ? a[2] : a[3] !== undefined ? a[3] : a[4] || '').replace(/&amp;/g, '&');
      i = j + 1;
      if (!t.end && /^(script|style|textarea|title)$/.test(name)) { var z = new RegExp('</' + name + '\\s*>', 'gi'); z.lastIndex = i; var e = z.exec(s); t.text = s.slice(i, e ? e.index : s.length); t.close = i = e ? z.lastIndex : s.length; }
      o.push(t);
    } return o;
  };

  /* ── кто грузится до согласия ── */
  var TR = [['ga', 'Google Analytics', 'an', /googletagmanager\.com\/gtag\/js|google-analytics\.com|\bgtag\s*\(\s*['"]config/], ['gtm', 'Google Tag Manager', 'tm', /googletagmanager\.com\/(gtm\.js|ns\.html)/], ['ym', 'Яндекс Метрика|Yandex Metrica', 'an', /mc\.(webvisor\.org|yandex\.(ru|com))\/(metrika|watch)/], ['fb', 'Meta Pixel', 'ad', /connect\.facebook\.net|facebook\.com\/tr\b/], ['vk', 'VK Реклама|VK Ads', 'ad', /top-fwz1\.mail\.ru|vk\.(com|ru)\/(rtrg|js\/api\/openapi)|privacy-cs\.mail\.ru/], ['ads', 'Google Ads', 'ad', /googleadservices\.com|googlesyndication\.com|doubleclick\.net/], ['tt', 'TikTok Pixel', 'ad', /analytics\.tiktok\.com/], ['li', 'LinkedIn Insight', 'ad', /snap\.licdn\.com|px\.ads\.linkedin\.com/], ['bing', 'Microsoft Ads', 'ad', /bat\.bing\.com/], ['clarity', 'Microsoft Clarity', 'an', /clarity\.ms/], ['hj', 'Hotjar', 'an', /static\.hotjar\.com/], ['jivo', 'Jivo', 'fn', /code\.jivo(site)?\.(com|ru)/], ['intercom', 'Intercom', 'fn', /widget\.intercom\.io/], ['yt', 'YouTube', 'md', /(www\.)?youtube\.com\/(embed|iframe_api)/], ['gmap', 'Google Maps', 'md', /google\.[a-z.]+\/maps|maps\.googleapis\.com/], ['font', 'Google Fonts', 'ft', /fonts\.(googleapis|gstatic)\.com/], ['rc', 'reCAPTCHA', 'fn', /google\.com\/recaptcha|gstatic\.com\/recaptcha/], ['mail', 'Рейтинг Mail.ru|Mail.ru Top', 'an', /top-fwz1\.mail\.ru\/js\/code\.js/],
    ['roistat', 'Roistat', 'an', /cloud\.roistat\.com|roistat\.com\/(api|dist)/], ['ct', 'Calltouch', 'an', /mod\.calltouch\.ru/], ['cm', 'CoMagic|UIS', 'an', /app\.(comagic|uiscom)\.ru/], ['cb', 'Callibri', 'an', /cdn\.callibri\.ru/], ['mix', 'Mixpanel', 'an', /cdn\.mxpnl\.com|cdn\.mixpanel\.com|\bmixpanel\.init\(/], ['amp', 'Amplitude', 'an', /cdn\.amplitude\.com/], ['seg', 'Segment', 'tm', /cdn\.segment\.com/], ['ph', 'PostHog', 'an', /posthog\.com\/static|\bposthog\.init\(/], ['mt', 'Matomo', 'an', /matomo\.js|piwik\.js/], ['hs', 'HubSpot', 'an', /js[a-z0-9-]*\.(hs-scripts|hs-analytics)\.(com|net)/], ['cq', 'Carrot quest', 'fn', /cdn\.carrotquest\.(io|app)/], ['b24', 'Битрикс24|Bitrix24', 'fn', /cdn[a-z0-9-]*\.bitrix24\.[a-z]+/], ['tw', 'X Ads', 'ad', /static\.ads-twitter\.com/], ['pin', 'Pinterest Tag', 'ad', /s\.pinimg\.com\/ct/], ['criteo', 'Criteo', 'ad', /static\.criteo\.net|dynamic\.criteo\.com/]];
  var idle = function (t) { return !!t.a.type && !/^(text\/javascript|application\/javascript|module|text\/ecmascript)$/i.test(t.a.type.trim()); };
  var noCom = function (s) { return s.replace(/("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|`(?:[^`\\]|\\.)*`)|\/\*[\s\S]*?\*\/|\/\/[^\n]*|(?<=(?:^|[(,=:\[!&|?{};\n]|\breturn)\s{0,9})\/(?:[^\/\\\n\[]|\\.|\[(?:[^\]\\\n]|\\.){0,200}\]){1,400}\/[a-z]*/g, function (m, q) { return q ? m : m[1] === '/' || m[1] === '*' ? ' ' : '0'; }); };
  /* код выполнится позже или по условию? Сразу выполняются верхний уровень, try и функция, которую тут же вызвали */
  var bare = [], memo = {};
  /* вызов стоит после условия или в стрелке без тела: if (c) ok(), c && ok(), () => ok(). Проверка самой функции (window.gtag && gtag()) условием не считается */
  var cond = function (s, at, name) {
    var L = /[^;{}]*$/.exec(s.slice(Math.max(0, at - 400), at))[0].split('\n'), seg = L.pop(), p;
    while (L.length && (!(p = L[L.length - 1]).trim() || /(=>|&&|\|\||[?:,(=]|\belse)\s*$/.test(p) || /^\s*(else\s+)?(if|while|for)\s*\(.*\)\s*$/.test(p) || /^\s*(&&|\|\||[?:])/.test(seg))) seg = L.pop() + ' ' + seg;
    seg = seg.replace(new RegExp('(?:window\\.)?' + name.replace(/\$/g, '\\$') + '\\s*&&\\s*$'), '');
    return /=>|&&|\|\||\?/.test(seg) || /^\s*(else\b|(if|while|for)\s*\()/.test(seg);
  };
  var later = function (s, at, deep) {
    if (!deep && s !== bare[0]) { memo = {}; bare = [s, s.replace(/"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'/g, function (m) { return m.replace(/[{}();=&|?]/g, ' '); })]; } s = deep ? s : bare[1]; if (!deep && cond(s, at, 'gtag')) return true; var st = [], i;
    for (i = 0; i < at; i++) { if (s[i] === '{') st.push(i); else if (s[i] === '}') st.pop(); }
    return st.some(function (b) {
      var pre = s.slice(Math.max(0, b - 200), b), d = 0, e = b; if (/(^|[;{}\s])try\s*$|(^|[;{}])\s*$/.test(pre)) return false;
      if (!/function[^(){}]*\([^()]*\)\s*$|=>\s*$/.test(pre)) return true;
      for (; e < s.length; e++) { if (s[e] === '{') d++; else if (s[e] === '}' && !--d) break; }
      if (/^\s*\)?\s*(\(|\.\s*(call|apply)\s*\()/.test(s.slice(e + 1, e + 60))) return false;
      var nm = /function\s+([\w$]+)\s*\([^()]*\)\s*$/.exec(pre) || /([\w$]+)\s*=\s*(?:async\s*)?(?:function\s*)?\([^()]*\)\s*(?:=>\s*)?$/.exec(pre), m, n = 0, id = b + ':' + (deep || 0); if (!nm || (deep || 0) > 2) return true; if (id in memo) return memo[id];
      var call = new RegExp('(?<![\\w$.])' + nm[1].replace(/\$/g, '\\$') + '\\s*\\(', 'g');
      while ((m = call.exec(s)) && n++ < 20) if ((m.index < b - 200 || m.index > e || m.index > b) && !(m.index > b && m.index < e) && !/function\s+$/.test(s.slice(Math.max(0, m.index - 20), m.index)) && !cond(s, m.index, nm[1]) && !later(s, m.index, (deep || 0) + 1)) return (memo[id] = false);
      return (memo[id] = true);
    });
  };
  C.trackers = function (html) {
    if (!/<[a-z!][^>]*>/i.test(html)) return null; html = String(html);
    var tags = C.tags(html), o = [], other = [], region = false, part = false, def = -1, denied = false, banner = /cookiebot|cookieyes|onetrust|cookie-?consent|usercentrics|iubenda|didomi|klaro|osano|consentmanager|termly/i.test(html);
    /* считается только запрет для всех стран: default с region действует не на каждого. Из общих запретов верен последний. update, который выполняется сразу, снимает запрет */
    tags.forEach(function (t) {
      if (t.n !== 'script' || t.end) return; if (idle(t)) return; var js = noCom(t.text), m, re = /gtag\s*\(\s*['"]consent['"]\s*,\s*['"](default|update)['"]\s*,\s*\{([^}]*)\}/g, ad = /ad_storage['"]?\s*:\s*['"](\w+)/, an = /analytics_storage['"]?\s*:\s*['"](\w+)/;
      while ((m = re.exec(js))) {
        var x = (ad.exec(m[2]) || [])[1], y = (an.exec(m[2]) || [])[1], deep = later(js, m.index);
        if (m[1] === 'default') { if (/\bregion\b/.test(m[2])) { region = true; if (x === 'granted' || y === 'granted') part = true; continue; } if (def < 0) { def = t.at; denied = x === 'denied' && y === 'denied'; } else if (x === 'granted' || y === 'granted') denied = false; } else if (!deep && (x === 'granted' || y === 'granted')) denied = false;
      }
    });
    tags.forEach(function (t) {
      if (t.end || !/^(script|iframe|img|link)$/.test(t.n)) return; if (t.n === 'link' && !/stylesheet|preload/i.test(t.a.rel || '')) return;
      var src = (t.a.src || t.a.href || '') + ' ' + (t.a['data-src'] || t.a['data-cookieblock-src'] || ''), hay = src + ' ' + t.text, hit = false;
      TR.forEach(function (x) {
        if (!x[3].test(hay)) return; hit = true; if (x[0] === 'mail' && o.some(function (q) { return q.at === t.at; })) return;
        var held = t.n === 'script' ? idle(t) : t.n === 'iframe' || t.n === 'img' ? !t.a.src || /^(about:blank|data:)/.test(t.a.src) : false;
        var mode = !held && /^(ga|gtm|ads)$/.test(x[0]) && def >= 0 && def <= t.at && denied, old = o.filter(function (q) { return q.id === x[0]; })[0];
        if (old) { if (!held && old.held) { old.held = false; old.mode = mode; old.at = t.at; old.raw = t.raw; old.tag = t.n; } return; }
        o.push({ id: x[0], name: x[1], cat: x[2], held: held, mode: mode, at: t.at, to: t.to, raw: t.raw, tag: t.n, line: html.slice(0, t.at).split('\n').length });
      });
      var h = !hit && t.n === 'script' && !(t.a.type && !/javascript|module/i.test(t.a.type)) && /^\s*(?:https?:)?\/\/([^\/?#\s]+)/i.exec(t.a.src || ''); if (h && other.indexOf(low(h[1])) < 0) other.push(low(h[1]));
    });
    var links = low(html.replace(/<script[\s\S]*?<\/script>/gi, ''));
    return { list: o, other: other, region: region && def < 0, part: part && denied && o.some(function (x) { return x.mode; }), tm: o.some(function (x) { return x.id === 'gtm' && x.mode; }), early: o.filter(function (x) { return !x.held && !x.mode && x.cat !== 'ft'; }), banner: banner, def: def >= 0, denied: denied, late: def >= 0 && o.some(function (x) { return /^(ga|gtm|ads)$/.test(x.id) && x.at < def; }), policy: /href=["'][^"']*(privacy|policy|cookie|politika|confiden|personal|datenschutz)/.test(links), reject: /(отклонить|только необходимые|отказаться|reject|decline|only necessary|necessary only|ablehnen)/.test(links) };
  };
  var CAT = { an: 'analytics', ad: 'marketing', md: 'media', fn: 'functional', tm: 'analytics', ft: 'media' };
  C.hold = function (html) {
    var r = C.trackers(html); if (!r) return ''; var out = String(html);
    C.tags(out).filter(function (t) { return !t.end && /^(script|iframe|img)$/.test(t.n); }).reverse().forEach(function (t) {
      var hay = (t.a.src || '') + ' ' + t.text, x = TR.filter(function (q) { return q[2] !== 'ft' && q[3].test(hay); })[0]; if (!x) return; if (t.n === 'script' && t.a.type && !/javascript|module/i.test(t.a.type)) return; if (t.n !== 'script' && !t.a.src) return;
      var tag = t.raw, cat = ' data-category="' + CAT[x[2]] + '"';
      if (t.n === 'script') tag = tag.replace(/\s+type\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/i, '').replace(/^<script/i, '<script type="text/plain"' + cat); else tag = tag.replace(/\ssrc\s*=/i, ' data-src=').replace(/^<(iframe|img)/i, '<$1' + cat);
      out = out.slice(0, t.at) + tag + out.slice(t.to);
    }); return out;
  };

  /* ── упоминания в ответах ИИ ── */
  var esc = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); };
  /* русское название склоняется: «Ромашка», «Ромашки», «Ромашку» */
  /* сравниваем без «ё». У прилагательных отрезаем окончание целиком: «Теплый» и «Теплом»; у «угол» гласная выпадает: «углу» */
  var noYo = function (s) { return String(s).replace(/\u0451/g, '\u0435').replace(/\u0401/g, '\u0415'); };
  /* только падежные окончания: «Дома» и «Домов», но не «домики» */
  var END = '(?:[аяуюеиыоьй]|[оеаяы][йюмхв]|[аяь]ми|и[яюиейхм]|и[ея]м|и[ея]й|иями|иях|ь[еюяи]|ь[ея][мхв]|ьями)?';
  C.nameRe = function (n) {
    n = noYo(n).trim().replace(/\s+/g, ' '); var L = '(?<![\\p{L}\\p{N}])', R = '(?![\\p{L}\\p{N}])', many = n.indexOf(' ') > 0, w = n.split(' ').map(function (x) {
      if (!/^[а-я]{4,}$/i.test(x) && !(many && /^[а-я]{2}[бвгджзклмнпрстфхцчшщ]$/i.test(x))) return esc(x); var a = /^(.{3,})(ый|ий|ой|ая|яя|ое|ее|ые|ие)$/i.exec(x); if (a) return a[1] + '[а-я]{1,3}';
      var f = (many ? /^(.{2,})[ое]([бвгджзклмнпрстфхцчшщ])$/i : /^(.{2,})[ое]([лкц])$/i).exec(x); return f ? f[1] + '[ое]?' + f[2] + END : x.replace(/[аеиоуыэюяйь]$/i, '').replace(/([бвгджзкмнпрстфхцчшщ])([кнлц])$/i, /[ао]$/i.test(x) ? '$1[ое]?$2' : '$1$2') + END;
    }).join('[\\s\\u00a0-]+');
    return new RegExp(L + w + R, 'giu');
  };
  C.answers = function (text, brand, rivals, site) {
    var a = noYo(text).split(/^[ \t]*===[ \t]*$/m).map(function (x) { return x.trim(); }).filter(Boolean), names = uniq([brand].concat(rivals).map(function (x) { return x.trim(); }).filter(Boolean));
    if (!a.length || !brand.trim()) return null; var dom = low(site || '').replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/\/.*$/, '');
    var domRe = dom && new RegExp('(?<![\\p{L}\\p{N}-])(?:[\\p{L}\\p{N}-]+\\.)*' + esc(dom) + '(?![\\p{L}\\p{N}-]|\\.[\\p{L}\\p{N}])', 'iu');
    var rows = names.map(function (n) { return { n: n, me: n === brand.trim(), hit: 0, all: 0, first: 0, pos: [] }; }), per = a.map(function (t) {
      var clean = dom ? t.replace(new RegExp('https?:\\/\\/\\S+', 'gi'), ' ') : t, f = rows.map(function (r, i) { var re = C.nameRe(r.n), m = re.exec(clean), k = 0, at = m ? m.index : -1; while (m) { k++; m = re.exec(clean); } if (k) { r.hit++; r.all += k; } return [i, at]; }).filter(function (x) { return x[1] >= 0; }).sort(function (x, y) { return x[1] - y[1]; });
      f.forEach(function (x, p) { rows[x[0]].pos.push(p + 1); if (!p) rows[x[0]].first++; }); return { pos: f.map(function (x) { return x[0]; }).indexOf(0) + 1, of: f.length, cited: !!domRe && domRe.test(t) };
    });
    var sum = rows.reduce(function (s, r) { return s + r.hit; }, 0); rows.forEach(function (r) { r.share = sum ? r.hit / sum : 0; r.avg = r.pos.length ? r.pos.reduce(function (s, x) { return s + x; }, 0) / r.pos.length : 0; });
    return { n: a.length, rows: rows, me: rows[0], per: per, cited: per.filter(function (x) { return x.cited; }).length, order: rows.slice().sort(function (x, y) { return y.hit - x.hit || y.all - x.all; }) };
  };

  /* ── 152-ФЗ: что обязательно при таких ответах. Нормы прочитаны 27.12.2026 в редакции от 26.07.2026 ── */
  C.duty = function (o) {
    var r = [], add = function (k, id) { r.push([k, id]); }; if (!(o.form || o.order || o.mail || o.count || o.pub || o.health)) return r;
    if (o.out) add('bad', 'out'); add('warn', 'notify'); add('warn', 'policy'); if (o.form) add('warn', 'consent'); if (o.mail) add('warn', 'mail'); if (o.pub) add('warn', 'pub'); if (o.health) add('warn', 'health'); if (o.abroad) add('warn', 'abroad'); if (o.org) add('warn', 'resp');
    if (o.count) add('info', 'count'); if (o.order) add('info', 'order'); add('info', 'leak'); return r;
  };

  /* ── контраст ── */
  C.color = function (s) {
    s = low(s).trim(); var m = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/.exec(s); if (m) { var h = m[1].length === 3 ? m[1].replace(/./g, '$&$&') : m[1]; return [0, 2, 4].map(function (i) { return parseInt(h.slice(i, i + 2), 16); }); }
    m = /^rgb\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})\s*\)$/.exec(s); if (m) { var c = [+m[1], +m[2], +m[3]]; return c.every(function (x) { return x < 256; }) ? c : null; }
    return { white: [255, 255, 255], black: [0, 0, 0] }[s] || null;
  };
  C.hex = function (c) { return '#' + c.map(function (x) { return ('0' + Math.round(x).toString(16)).slice(-2); }).join(''); };
  C.lum = function (c) { var v = c.map(function (x) { x /= 255; return x <= .04045 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  C.ratio = function (a, b) { var x = C.lum(a), y = C.lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  /* ближайший цвет того же тона, который проходит порог */
  C.fix = function (f, b, need) {
    if (C.ratio(f, b) >= need) return f; var best = null, go = function (to) { for (var i = 1; i <= 100; i++) { var c = f.map(function (x, k) { return Math.round(x + (to[k] - x) * i / 100); }); if (C.ratio(c, b) >= need) { if (!best || i < best[1]) best = [c, i]; return; } } };
    go([0, 0, 0]); go([255, 255, 255]); return best && best[0];
  };
  C.a11y = function (html) {
    if (!/<[a-z!][^>]*>/i.test(html)) return null; html = String(html); var T = C.tags(html), o = [], add = function (k, t) { o.push({ k: k, line: html.slice(0, t.at).split('\n').length, raw: t.raw.replace(/\s+/g, ' ') }); };
    var full = T.some(function (t) { return t.n === 'html' || t.n === 'body'; }), fors = Object.create(null), ids = Object.create(null), lab = 0, prev = 0, h1 = 0; T.forEach(function (t) { if (!t.end && t.a.id) ids[t.a.id] = 1; if (t.n === 'label' && !t.end && t.a.for) fors[t.a.for] = 1; });
    var named = function (t) { return !!((t.a['aria-label'] || '').trim() || (t.a.title || '').trim() || (t.a['aria-labelledby'] || '').split(/\s+/).some(function (i) { return ids[i]; })); };
    var inner = function (i) { var t = T[i], d = 1, j = i + 1, txt = html.slice(t.to), alt = ''; for (; j < T.length; j++) { if (T[j].n === t.n) d += T[j].end ? -1 : 1; if (!d) { txt = html.slice(t.to, T[j].at); break; } if (!T[j].end) alt += (T[j].n === 'img' ? T[j].a.alt || '' : '') + (T[j].a['aria-label'] || '') + (T[j].n === 'title' ? T[j].text : ''); } return (txt.replace(/<(script|style)[\s\S]*?<\/\1>/gi, '').replace(/<!--[\s\S]*?-->|<[^>]*>/g, '').replace(/&nbsp;|&#160;/g, ' ') + alt).trim(); };
    T.forEach(function (t, i) {
      if (t.n === 'label') { lab += t.end ? -1 : 1; return; } if (t.end) return; if (t.a['aria-hidden'] === 'true' || 'hidden' in t.a) { if (t.n !== 'html' && t.n !== 'body') return; }
      if (t.n === 'html' && !(t.a.lang || '').trim()) add('lang', t);
      if (t.n === 'img' && !('alt' in t.a) && !named(t) && !/^(presentation|none)$/.test(t.a.role || '')) add('alt', t);
      if (/^(input|select|textarea)$/.test(t.n) && !/^(hidden|submit|reset|button|image)$/i.test(t.a.type || '') && !(t.a.id && fors[t.a.id]) && lab <= 0 && !named(t)) add('label', t);
      if (t.n === 'input' && /^image$/i.test(t.a.type || '') && !(t.a.alt || '').trim() && !named(t)) add('alt', t);
      if (t.n === 'button' && !named(t) && !inner(i)) add('button', t); if (t.n === 'a' && 'href' in t.a && !named(t) && !inner(i)) add('link', t);
      if (t.n === 'iframe' && !named(t)) add('frame', t);
      if (t.n === 'meta' && /^viewport$/i.test(t.a.name || '') && /user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*(1(\.\d+)?|0[.\d]*)\s*(,|$)/i.test(t.a.content || '')) add('zoom', t);
      if (+t.a.tabindex > 0) add('tab', t);
      if (/^(div|span)$/.test(t.n) && 'onclick' in t.a && !(t.a.role && 'tabindex' in t.a)) add('click', t);
      var h = /^h([1-6])$/.exec(t.n); if (h) { if (h[1] === '1') h1++; if (prev && +h[1] > prev + 1) add('jump', t); prev = +h[1]; }
      if (t.n === 'title' && !t.text.trim()) add('title', t);
    });
    if (full && !T.some(function (t) { return t.n === 'title'; })) o.push({ k: 'title', line: 1, raw: '<head>' }); if (full && !h1) o.push({ k: 'h1', line: 1, raw: '<body>' }); return o;
  };

  /* ── имена и записи домена ── */
  var CL = [['db', /(^|[.-])(db|database|dbadmin|sql|mysql|mariadb|mssql|sqlserver|postgres|postgresql|postgre|pgsql|pg|pgadmin|redis|mongo|mongodb|elastic|elasticsearch|opensearch|kibana|clickhouse|oracle|cassandra|memcached|rabbitmq|influxdb|phpmyadmin|pma|adminer)\d*(?=[.-]|$)/], ['ci', /(^|[.-])(jenkins|gitlab|git|ci|sonar|nexus|registry|argocd|grafana|prometheus|zabbix|portainer)\d*(?=[.-]|$)/], ['adm', /(^|[.-])(admin|adm|panel|cpanel|plesk|manage|backoffice|crm|erp|bitrix)\d*(?=[.-]|$)/], ['test', /(^|[.-])(dev|develop|test|testing|stage|staging|stg|qa|uat|demo|beta|sandbox|preprod)\d*(?=[.-]|$)/], ['old', /(^|[.-])(old|backup|bak|archive|legacy|tmp|temp|v1)\d*(?=[.-]|$)/], ['vpn', /(^|[.-])(vpn|rdp|remote|ssh|ftp|sftp|citrix|owa)\d*(?=[.-]|$)/]];
  var TO = [['GitHub Pages', /\.github\.io$/], ['Heroku', /\.(herokuapp|herokudns)\.com$/], ['Amazon S3', /\.s3[.-][a-z0-9.-]*amazonaws\.com$|\.s3\.amazonaws\.com$/], ['Azure', /\.(azurewebsites|cloudapp|trafficmanager|azureedge)\.net$|\.(cloudapp|blob\.core\.windows)\.(azure\.com|net)$/], ['Netlify', /\.netlify\.(app|com)$/], ['Vercel', /\.vercel(-dns)?\.(app|com)$/], ['Shopify', /\.myshopify\.com$/], ['Tilda', /\.tilda\.(ws|cc)$/], ['Fastly', /\.fastly\.net$/], ['Zendesk', /\.zendesk\.com$/], ['Pantheon', /\.pantheonsite\.io$/], ['Surge', /\.surge\.sh$/], ['Read the Docs', /\.readthedocs\.io$/]];
  C.surface = function (s, dom) {
    dom = low(dom).trim(); var seen = Object.create(null), o = { all: 0, bad: 0, out: 0, rows: [] }, base = new RegExp('(^|\\.)' + esc(dom) + '$');
    String(s).split('\n').forEach(function (l) {
      l = low(l).replace(/[;#].*$/, '').trim(); if (!l) return; var q = l.split(/[\s,|]+/), h = q[0].replace(/^https?:\/\//, '').replace(/[\/:].*$/, '').replace(/\.$/, ''), star = h.indexOf('*.') === 0; if (star) h = h.slice(2);
      if (!/^[\p{L}\p{N}_-]+(\.[\p{L}\p{N}_-]+)+$/u.test(h)) { o.bad++; return; } if (!base.test(h)) { o.out++; return; }
      var ty = q.findIndex(function (x) { return /^(a|aaaa|cname)$/.test(x); }), v = ty > 0 ? (q[ty + 1] || '').replace(/\.$/, '') : (q[1] || '').replace(/\.$/, ''), row = seen[h + star]; if (!row) { row = seen[h + star] = { h: (star ? '*.' : '') + h, f: [] }; o.rows.push(row); o.all++; }
      var f = function (k, x) { if (!row.f.some(function (y) { return y[0] === k; })) row.f.push([k, x || '']); }, sub = h.slice(0, -dom.length); CL.some(function (c) { if (c[1].test(sub)) { f(c[0]); return true; } return false; });
      if (star) f('star'); if (v && (/^[\d.]+$/.test(v) || v.indexOf(':') >= 0) && C.priv(v)) f('priv', v); if (v) TO.some(function (t) { if (t[1].test(v)) { f('take', t[0] + ': ' + v); return true; } return false; });
    });
    var W = { take: 5, db: 5, priv: 3, ci: 4, adm: 4, test: 3, old: 3, vpn: 2, star: 2 }; o.rows.forEach(function (r) { r.w = r.f.reduce(function (m, f) { return Math.max(m, W[f[0]]); }, 0); r.lvl = r.w >= 4 ? 'bad' : r.w ? 'warn' : 'ok'; }); o.rows.sort(function (a, b) { return b.w - a.w || (a.h < b.h ? -1 : 1); }); o.risk = o.rows.filter(function (r) { return r.w; }).length; return o;
  };

  if (typeof module === 'object' && module.exports) module.exports = C; else root.P8 = C;
})(typeof window === 'object' ? window : this);
