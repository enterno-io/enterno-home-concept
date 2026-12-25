/* Четвертый пакет инструментов: рабочие блоки. Все считается в браузере, запросов к серверу нет. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var val = function (n, r) { return $('input[name="' + n + '"]:checked', r).value; };
  var fill = function (s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return k in o ? o[k] : m; }); };
  var txt = function (el) { return JSON.parse(el.dataset.t); };
  /* готовый текст: если собрать нельзя, показываем подсказку, а кнопку копирования выключаем */
  var put = function (id, text, empty) {
    $('#' + id).textContent = text || empty;
    $('[data-copy="' + id + '"]').disabled = !text;
  };
  var list = function (ul, rows) {
    ul.textContent = '';
    rows.forEach(function (x) { var li = document.createElement('li'); li.textContent = x; ul.appendChild(li); });
  };
  var say = function (id, el, msg) { $('#' + id).textContent = msg || ''; if (el) el.setAttribute('aria-invalid', String(!!msg)); };
  var ip4 = function (s) { var p = s.trim().split('.'); return p.length === 4 && p.every(function (x) { return /^(0|[1-9]\d{0,2})$/.test(x) && +x < 256; }); };
  /* внешний адрес: без частных сетей, служебных диапазонов и адресов из документации */
  var pub = function (s) { return ip4(s) && !/^(0|10|127|169\.254|192\.168|192\.0\.[02]|198\.1[89]|198\.51\.100|203\.0\.113|172\.(1[6-9]|2\d|3[01])|100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])|22[4-9]|2[3-5]\d)\./.test(s.trim()); };
  var asDomain = function (s) {
    var d = '';
    try { d = new URL('https://' + s.trim().replace(/^[a-z]+:\/\//i, '').split(/[\/?#]/)[0].split('@').pop()).hostname.replace(/^www\./, ''); } catch (er) { d = ''; /* не адрес */ }
    return /^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+(xn--[a-z0-9-]+|[a-z]{2,})$/.test(d) ? d : '';
  };
  var qs = new URLSearchParams(location.search), asked = asDomain(qs.get('url') || qs.get('domain') || qs.get('host') || '');
  var live = function (el, fn) { el.addEventListener('change', fn); el.addEventListener('input', fn); fn(); };

  /* TTL: перевод секунд на первом экране */
  $$('[data-conv]').forEach(function (cv) {
    var u = cv.dataset.t.split('|'), inp = $('input', cv), out = $('[data-o]', cv);
    var start = qs.get('s');
    if (start && /^\d{1,10}$/.test(start)) inp.value = start;
    live(cv, function () {
      var v = inp.value.trim(), ok = /^\d{1,10}$/.test(v) && +v <= 2147483647, s = +v, p = [];
      inp.setAttribute('aria-invalid', String(!ok));
      if (!ok) { out.textContent = u[4]; return; }
      [86400, 3600, 60, 1].forEach(function (d, k) { var n = Math.floor(s / d); if (n) { p.push(n + ' ' + u[k]); s -= n * d; } });
      out.textContent = p.length ? '= ' + p.join(' ') : u[5];
    });
  });

  /* Ключевые слова: повторы и место фразы в своем тексте */
  var kw = $('[data-kwt]');
  if (kw) {
    var kt = txt(kw), kq = $('#kw-q'), kv = $('#kw-v'), stop = Object.create(null); /* без прототипа: слово constructor тоже слово */
    kt.stop.split(' ').forEach(function (x) { stop[x] = 1; });
    var toks = function (s) { return s.toLowerCase().replace(/\u0451/g, '\u0435').match(/[\p{L}\d]+(?:-[\p{L}\d]+)*/gu) || []; };
    var hits = function (a, q) {
      var n = 0;
      for (var i = 0; q.length && i <= a.length - q.length; i++) if (q.every(function (w, k) { return a[i + k] === w; })) n++;
      return n;
    };
    live(kw, function () {
      var ps = kv.value.split(/\n+/).map(function (x) { return x.trim(); }).filter(Boolean), q = toks(kq.value), all = ps.map(toks), flat = [].concat.apply([], all);
      if (flat.length < 5) { say('kw-e', kv, kt.none); $('[data-h]', kw).textContent = ''; list($('[data-l]', kw), []); put('kw-out', '', kt.none); return; }
      say('kw-e', kv, '');
      var cnt = {}, total = all.reduce(function (n, a) { return n + hits(a, q); }, 0);
      flat.forEach(function (w) { if (w.length > 2 && !stop[w] && !/^\d+$/.test(w)) cnt[' ' + w] = (cnt[' ' + w] || 0) + 1; });
      var top = Object.keys(cnt).sort(function (a, b) { return cnt[b] - cnt[a]; }).slice(0, 6).map(function (w) { return w.slice(1) + ' ' + cnt[w]; }).join(', ');
      $('[data-h]', kw).textContent = fill(kt.sum, { w: flat.length, n: total });
      var rows = [kt.top + ': ' + top], fix = [];
      if (!q.length) { list($('[data-l]', kw), rows.concat(kt.noq)); put('kw-out', '', kt.noq); return; }
      var inH = hits(all[0], q), inP = all[1] && hits(all[1], q);
      rows.push(inH ? kt.h1ok : kt.h1); if (!inH) fix.push(kt.h1);
      if (all[1]) { rows.push(inP ? kt.p1ok : kt.p1); if (!inP) fix.push(kt.p1); }
      if (!total) fix = [kt.zero];
      ps.forEach(function (p, i) { if (i && hits(all[i], q) > 2) fix.push(fill(kt.dense, { n: 3 }) + ':\n   ' + p); });
      list($('[data-l]', kw), total ? rows : rows.slice(0, 1).concat(kt.zero));
      put('kw-out', fix.length ? kt.head + ': ' + q.join(' ') + '\n\n' + fix.map(function (x, i) { return (i + 1) + '. ' + x; }).join('\n\n') : kt.ok);
    });
  }

  /* Reverse IP: кто из списка еще на этом адресе */
  var nb = $('[data-nbr]');
  if (nb) {
    var nt = txt(nb), ni = $('#nb-ip'), nl = $('#nb-l'), demoIp = ni.defaultValue;
    var CF = [['173.245.48.0', 20], ['103.21.244.0', 22], ['103.22.200.0', 22], ['103.31.4.0', 22], ['141.101.64.0', 18], ['108.162.192.0', 18], ['190.93.240.0', 20], ['188.114.96.0', 20], ['197.234.240.0', 22], ['198.41.128.0', 17], ['162.158.0.0', 15], ['104.16.0.0', 13], ['104.24.0.0', 14], ['172.64.0.0', 13], ['131.0.72.0', 22]];
    var num = function (s) { return s.split('.').reduce(function (a, x) { return a * 256 + +x; }, 0); };
    var isCf = function (ip) { return CF.some(function (c) { var z = Math.pow(2, 32 - c[1]); return Math.floor(num(ip) / z) === Math.floor(num(c[0]) / z); }); };
    if (pub(qs.get('ip') || '')) ni.value = qs.get('ip');
    live(nb, function () {
      var ip = ni.value.trim(), ok = pub(ip) || ip === demoIp, seen = {};
      var ds = nl.value.split(/[\s,;]+/).map(asDomain).filter(function (d) { if (!d || seen[d]) return false; seen[d] = 1; return true; }).slice(0, 200);
      var e1 = ok ? ds.length ? '' : nt.none : nt.ip;
      say('nb-e', null, e1); ni.setAttribute('aria-invalid', String(!ok)); nl.setAttribute('aria-invalid', String(!ds.length));
      $('[data-h]', nb).textContent = e1 ? '' : (isCf(ip) ? nt.cf : fill(nt.n, { n: ds.length }));
      put('nb-out', !e1 && (val('nbo', nb) === 'sh'
        ? "while read -r d; do\n  a=$(dig +short A \"$d\" | grep -E '^[0-9.]+$' | tr '\\n' ' ')\n  case \" $a\" in\n    *\" " + ip + " \"*) s=HERE ;;\n    ' ') s=NONE ;;\n    *) s=MOVED ;;\n  esac\n  printf '%-6s %-30s %s\\n' \"$s\" \"$d\" \"$a\"\ndone <<'EOF'\n" + ds.join('\n') + '\nEOF'
        : "$ip = '" + ip + "'\n'" + ds.join("',\n'") + "' | ForEach-Object {\n  $a = @((Resolve-DnsName $_ -Type A -ErrorAction SilentlyContinue).IPAddress)\n  $s = if ($a -contains $ip) { 'HERE' } elseif ($a -match '\\d') { 'MOVED' } else { 'NONE' }\n  '{0,-6} {1,-30} {2}' -f $s, $_, ($a -join ' ')\n}"), e1);
    });
  }

  /* Репутация IP: причина и обращение */
  var ab = $('[data-abz]');
  if (ab) {
    var bt = txt(ab), bi = $('#ab-ip'), bDemo = bi.defaultValue;
    if (pub(qs.get('ip') || '')) bi.value = qs.get('ip');
    live(ab, function () {
      var k = val('abc', ab), ip = bi.value.trim(), ok = pub(ip) || ip === bDemo;
      say('ab-e', bi, ok ? '' : bt.bad);
      list($('[data-l]', ab), bt.do[k]); $('[data-h]', ab).textContent = bt.bye;
      put('ab-out', ok && fill(bt.hello, { ip: ip }) + '\n\n' + bt.en[k] + '\n\n' + (k === 'new' || k === 'err' ? bt.ev : bt.fixl) + ':\n' + '[' + (k === 'new' || k === 'err' ? 'what you checked and when' : 'what you found and when you fixed it') + ']' + '\n\n' + bt.ask, bt.bad);
    });
  }

  /* TTL: расписание смены адреса */
  var tp = $('[data-ttp]');
  if (tp) {
    var pt = txt(tp), ps1 = $('#tt-s'), pa = $('#tt-at'), pad = function (n) { return (n < 10 ? '0' : '') + n; };
    var d0 = new Date(Date.now() + 3 * 864e5); d0.setHours(10, 0, 0, 0);
    if (!pa.value) pa.value = d0.getFullYear() + '-' + pad(d0.getMonth() + 1) + '-' + pad(d0.getDate()) + 'T10:00';
    var fmt = function (ms) { return new Date(ms).toLocaleString(pt.loc, { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }); };
    live(tp, function () {
      var v = val('ttv', tp), own = v === 'own', raw = own ? ps1.value.trim() : v, t = +raw, okT = /^\d+$/.test(raw) && t >= 60 && t <= 604800, at = new Date(pa.value).getTime(), okA = at > Date.now(); /* пустая дата дает NaN и тоже не проходит */
      $('[data-own]', tp).hidden = !own;
      ps1.setAttribute('aria-invalid', String(!okT)); pa.setAttribute('aria-invalid', String(!okA));
      var low = t <= 300, first = at - t * 1000, late = okT && okA && !low && first < Date.now(), ul = $('[data-l]', tp);
      var er = !okT ? pt.bad : !okA ? pt.when : '';
      say('tt-e', null, er || (late ? fill(pt.past, { t: fmt(first) }) : ''));
      ul.textContent = '';
      if (er) { put('tt-out', '', er); return; }
      var gone = at + (low || late ? t : 300) * 1000, rows = [];
      if (!late) rows.push(low ? [at, pt.low] : [first, pt.s[0]]);
      rows.push([at, pt.s[1]], [gone, pt.s[2]], [gone + 864e5, pt.s[3]]);
      rows.forEach(function (r) {
        var li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('span');
        b.textContent = low && r[1] === pt.low ? pt.now + ' ' + t : fmt(r[0]); s.textContent = r[1]; li.appendChild(b); li.appendChild(s); ul.appendChild(li);
      });
      put('tt-out', pt.head + '\n' + pt.now + ': ' + t + '\n\n' + rows.map(function (r, i) { return (i + 1) + '. ' + (low && r[1] === pt.low ? '' : fmt(r[0]) + '. ') + r[1]; }).join('\n'));
    });
  }

  /* CSP: политика под сервисы сайта. Адреса — из справки Яндекс Метрики, Google и Stripe, 25.12.2026 */
  var cb = $('[data-csb]');
  if (cb) {
    var cx = txt(cb), GTM = 'https://www.googletagmanager.com', GA = 'https://*.google-analytics.com';
    var SV = {
      ym: { script: ['https://mc.yandex.ru', 'https://mc.yandex.com', 'https://yastatic.net'], img: ['https://mc.yandex.ru', 'https://mc.yandex.com', 'https://mc.webvisor.com', 'https://mc.webvisor.org'], connect: ['https://mc.yandex.ru', 'wss://mc.yandex.ru', 'https://mc.yandex.com', 'wss://mc.yandex.com', 'https://mc.webvisor.com', 'wss://mc.webvisor.com', 'https://mc.webvisor.org', 'wss://mc.webvisor.org'], frame: ['blob:', 'https://mc.yandex.ru'], child: ['blob:', 'https://mc.yandex.ru'], anc: ['https://metrika.yandex.ru'] },
      ga: { script: [GTM], img: [GTM, GA], connect: [GTM, GA, 'https://*.google.com'], frame: [GTM] },
      yt: { frame: ['https://www.youtube.com', 'https://www.youtube-nocookie.com'] },
      rc: { script: ['https://www.google.com/recaptcha/', 'https://www.gstatic.com/recaptcha/'], frame: ['https://www.google.com/recaptcha/', 'https://recaptcha.google.com/recaptcha/'], connect: ['https://www.google.com/recaptcha/'] },
      gf: { style: ['https://fonts.googleapis.com'], font: ['https://fonts.gstatic.com'] },
      st: { script: ['https://js.stripe.com', 'https://*.js.stripe.com'], frame: ['https://js.stripe.com', 'https://*.js.stripe.com', 'https://hooks.stripe.com'], connect: ['https://api.stripe.com'] } };
    live(cb, function () {
      var on = $$('[data-svc]:checked', cb).map(function (x) { return SV[x.getAttribute('data-svc')]; }), srv = val('css', cb), ro = val('csm', cb) === 'ro', php = srv === 'php';
      var src = function (base, k) { var a = base.slice(); on.forEach(function (s) { (s[k] || []).forEach(function (u) { if (a.indexOf(u) < 0) a.push(u); }); }); return a.join(' '); };
      var p = ["default-src 'self'", 'script-src ' + src(php ? ["'self'", "'nonce-$nonce'"] : ["'self'"], 'script'), 'style-src ' + src(["'self'", "'unsafe-inline'"], 'style'), 'img-src ' + src(["'self'", 'data:'], 'img'), 'font-src ' + src(["'self'"], 'font'), 'connect-src ' + src(["'self'"], 'connect'), 'frame-src ' + src(["'self'"], 'frame')];
      if (on.indexOf(SV.ym) > -1) p.push('child-src ' + src(["'self'"], 'child'));
      p.push("object-src 'none'", "base-uri 'self'", "form-action 'self'", 'frame-ancestors ' + src(["'self'"], 'anc'));
      var name = 'Content-Security-Policy' + (ro ? '-Report-Only' : ''), pol = p.join('; ');
      $('[data-h]', cb).textContent = (ro ? cx.ro : cx.on) + ' ' + (php ? cx.php : ro ? cx.inlr : cx.inl);
      put('cs-out', srv === 'nginx' ? '# server { }: ' + cx.one + '\nadd_header ' + name + ' "' + pol + '" always;\n\n# nginx -t && systemctl reload nginx'
        : srv === 'apache' ? '# .htaccess\nHeader always set ' + name + ' "' + pol + '"'
        : '<?php\n// ' + cx.top + '\n$nonce = base64_encode(random_bytes(16));\nheader("' + name + ': ' + p.join('; "\n    . "') + '");\n?>\n\n<script nonce="<?= $nonce ?>">\n  // ...\n</script>');
    });
  }

  /* ASN: что за номер и как собрать его блоки */
  var aq = $('[data-asq]');
  if (aq) {
    var qt = txt(aq), qn = $('#as-n'), aQ = (qs.get('q') || '').trim();
    if (/^(as)?\d{1,10}$/i.test(aQ)) qn.value = aQ;
    live(aq, function () {
      var m = qn.value.trim().match(/^(?:as)?\s*(\d{1,10})(?:\.(\d{1,5}))?$/i), n = m ? m[2] ? +m[1] * 65536 + +m[2] : +m[1] : 0, ok = n > 0 && n <= 4294967295 && !(m[2] && (+m[1] > 65535 || +m[2] > 65535)), f = val('asf', aq);
      say('as-e', qn, ok ? '' : qt.bad);
      if (!ok) { $('[data-h]', aq).textContent = ''; list($('[data-l]', aq), []); put('as-out', '', qt.bad); return; }
      var priv = n >= 64512 && n <= 65534 || n >= 4200000000 && n <= 4294967294, doc = n >= 64496 && n <= 64511 || n >= 65536 && n <= 65551, res = n === 23456 || n === 65535 || n > 65551 && n < 131072 || n === 4294967295;
      $('[data-h]', aq).textContent = 'AS' + n;
      list($('[data-l]', aq), [doc ? qt.doc : priv ? qt.priv : res ? qt.res : qt.pub, n < 65536 ? qt.b16 : fill(qt.b32, { d: Math.floor(n / 65536) + '.' + n % 65536 })]);
      if (doc || priv || res) { put('as-out', '', qt.no); return; }
      var get = "curl -s 'https://stat.ripe.net/data/announced-prefixes/data.json?resource=AS" + n + "' \\\n  | grep -oE '\"prefix\": *\"[^\"]+\"' | cut -d'\"' -f4 | sort -u", file = 'as' + n + '.txt';
      put('as-out', f === 'raw' ? get + ' > ' + file + '\nwc -l ' + file
        : f === 'ngx' ? get + ' > ' + file + "\n\n{\n  echo 'geo $slow_net {'\n  echo '    default 0;'\n  sed 's/.*/    & 1;/' " + file + "\n  echo '}'\n  echo 'map $slow_net $slow_key { 0 \"\"; 1 $binary_remote_addr; }'\n  echo 'limit_req_zone $slow_key zone=slow:10m rate=1r/s;'\n} > slow-as" + n + '.conf\n\n# ' + qt.ngx + '\n# limit_req zone=slow burst=10 nodelay;\n# limit_req_status 429;'
        : '# ' + qt.ufw + '\n' + get + ' > ' + file + '\n\nwhile read -r p; do ufw prepend deny from "$p"; done < ' + file + '\n\n# ' + qt.undo + '\n# while read -r p; do ufw delete deny from "$p"; done < ' + file);
    });
  }

  /* Скриншот: команда Playwright */
  var sh = $('[data-sht]');
  if (sh) {
    var ht = txt(sh), hu = $('#sh-u');
    if (asked) hu.value = 'https://' + asked + '/';
    live(sh, function () {
      var url = '', raw = hu.value.trim();
      try { var u = new URL(/^https?:\/\//i.test(raw) ? raw : 'https://' + raw); if (/^https?:$/.test(u.protocol) && /^[a-z0-9.-]+$/i.test(u.hostname) && u.hostname.indexOf('.') > 0 && !/\s/.test(raw)) url = u.href; } catch (er) { url = ''; /* не адрес */ }
      /* адрес стоит в двойных кавычках: убираем то, что оболочка поняла бы как команду */
      url = url.replace(/[$`"!\\]/g, function (c) { return '%' + c.charCodeAt(0).toString(16); });
      var dev = val('shd', sh), ar = val('shf', sh), on = {}, ph = /[a-z]/i.test(dev), pdf = ar === 'pdf';
      $$('[data-op]:checked', sh).forEach(function (x) { on[x.getAttribute('data-op')] = 1; });
      say('sh-e', hu, url ? '' : ht.bad);
      $('[data-h]', sh).textContent = url ? [pdf ? ht.pdf : ph ? ht.phone : '', ar === 'full' ? ht.full : ar === 'one' ? ht.one : '', on.auth ? ht.auth : ''].filter(Boolean).join(' ') : '';
      var o = [ph ? '--device="' + dev + '"' : '--viewport-size=' + dev];
      if (ar === 'full') o.push('--full-page');
      if (on.dark) o.push('--color-scheme=dark');
      if (on.wait) o.push('--wait-for-timeout=3000');
      if (on.auth) o.push('--load-storage=auth.json');
      put('sh-out', url && 'npx playwright install chromium\n' + (on.auth ? '\n# ' + ht.log + '\nnpx playwright open --save-storage=auth.json "' + url + '"\n' : '') + '\nnpx playwright ' + (pdf ? 'pdf ' : 'screenshot ') + o.join(' ') + ' "' + url + '" ' + (pdf ? 'page.pdf' : 'page.png'), ht.bad);
    });
  }

  /* Технологии: что выдают заголовки ответа */
  var hx = $('[data-hdx]');
  if (hx) {
    var xt = txt(hx), xv = $('#hx-v');
    live(hx, function () {
      var bad = [], any = 0, php = false, asp = false, ver = false, hide = [], ng = val('hxs', hx) === 'nginx';
      xv.value.split('\n').forEach(function (ln) {
        var m = ln.trim().match(/^([A-Za-z0-9-]{2,60}):\s*(.{0,300})/); if (!m) return;
        var n = m[1].toLowerCase(), v = m[2].trim(); any++;
        if (n === 'server') { if (/\d/.test(v)) { ver = true; bad.push(m[1] + ': ' + v + ' (' + xt.ver + ')'); } return; }
        if (!/^x-(powered-by|powered-cms|generator|aspnet-version|aspnetmvc-version)$/.test(n)) return;
        bad.push(m[1] + ': ' + v + ' (' + (/\d/.test(v) ? xt.ver : xt.who) + ')');
        if (n === 'x-powered-by' && /php/i.test(v)) php = true;
        if (n === 'x-aspnet-version') asp = true;
        var N = n.replace(/(^|-)([a-z])/g, function (a) { return a.toUpperCase(); }).replace('Php', 'PHP').replace('Cms', 'CMS'); if (hide.indexOf(N) < 0) hide.push(N);
      });
      say('hx-e', xv, any ? '' : xt.none);
      $('[data-h]', hx).textContent = !any ? '' : bad.length ? fill(xt.n, { n: bad.length }) : xt.ok;
      list($('[data-l]', hx), any ? bad.length ? bad : [xt.okp] : []);
      var out = [];
      if (ng && (ver || hide.length)) out.push('# ' + xt.srv + '\n' + (ver ? ['server_tokens off;'] : []).concat(hide.map(function (x) { return 'fastcgi_hide_header ' + x + ';'; })).join('\n') + (hide.length ? '\n# ' + xt.up : ''));
      if (!ng && ver) out.push('# ' + xt.main + '\nServerTokens Prod\nServerSignature Off');
      if (!ng && hide.length) out.push('# ' + xt.mod + '\n' + hide.map(function (x) { return 'Header unset ' + x + '\nHeader always unset ' + x; }).join('\n'));
      if (php) out.push('; ' + xt.ini + '\nexpose_php = Off');
      if (asp) out.push('<!-- ' + xt.asp + ' -->\n<httpRuntime enableVersionHeader="false" />');
      put('hx-out', out.join('\n\n'), any ? xt.ok : xt.none);
    });
  }
})();
