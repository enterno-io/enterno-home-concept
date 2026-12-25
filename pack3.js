/* Третий пакет инструментов: рабочие блоки. Все считается в браузере, запросов к серверу нет. */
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

  /* IP: правило «закрыть» или «пускать только его» */
  var ac = $('[data-acl]');
  if (ac) {
    var at = txt(ac), ai = $('#ac-ip'), demo = ai.defaultValue; /* адрес из примера отчета: он из диапазона для документации */
    live(ac, function () {
      var raw = ai.value.trim(), ok = pub(raw) || raw === demo, deny = val('aca', ac) === 'deny', c24 = val('acn', ac) === '24', srv = val('acs', ac), p = raw.split('.').slice(0, 3).join('.');
      say('ac-e', ai, ok ? '' : at.bad);
      $('[data-r]', ac).textContent = ok ? at.rng + ': ' + (c24 ? p + '.0 – ' + p + '.255' : raw) : '';
      if (!ok) { put('ac-out', '', at.bad); return; }
      var net = c24 ? p + '.0/24' : raw, out;
      if (srv === 'nginx') out = '# ' + at.place + '\n' + (deny ? 'deny ' + net + ';' : 'allow ' + net + ';\ndeny all;') + '\n\n# ' + at.chk + '\n# nginx -t && systemctl reload nginx';
      else if (srv === 'Apache') out = '# .htaccess\n' + (deny ? '<RequireAll>\n    Require all granted\n    Require not ip ' + net + '\n</RequireAll>' : 'Require ip ' + net);
      else out = '# ' + at.dock + '\n' + (deny ? 'ufw prepend deny from ' + net + '\nufw status numbered'
        : '# ' + at.lock + '\nufw prepend deny proto tcp from any to any port 80,443\nufw prepend deny proto udp from any to any port 443\nufw prepend allow proto tcp from ' + net + ' to any port 80,443\nufw prepend allow proto udp from ' + net + ' to any port 443\nufw status numbered');
      put('ac-out', out);
    });
  }

  /* Поддомены: группы по названию */
  var iv = $('[data-inv]');
  if (iv) {
    var it = txt(iv), il = $('#iv-l');
    var KIND = [
      /^(admin|adm|panel|cp|cpanel|login|sso|auth|crm|vpn|jira|git|gitlab|jenkins|ci|grafana|kibana|phpmyadmin|pma|portal|intranet)\d*$/,
      /^(test|tests|testing|dev|develop|stage|staging|beta|demo|uat|qa|sandbox|preprod|preview)\d*$/,
      /^(db|database|mysql|pg|postgres|mongo|redis|elastic|sql|backup|backups|bak|dump|files|ftp)\d*$/,
      /^(old|legacy|archive|prev|v\d+|19\d\d|20\d\d)$/,
      /^(mail|smtp|imap|pop|pop3|mx|webmail|autodiscover|autoconfig|email|relay)\d*$/];
    live(iv, function () {
      var seen = {}, names = il.value.toLowerCase().split(/[\s,;]+/).map(function (x) { return x.replace(/^https?:\/\//, '').replace(/[\/:].*$/, '').replace(/\.$/, ''); })
        .filter(function (x) { if (!/^(\*\.)?([a-z0-9_]([a-z0-9_-]*[a-z0-9])?\.)+[a-z0-9-]{2,}$/.test(x) || seen[x]) return false; seen[x] = 1; return true; });
      var by = it.g.map(function () { return []; });
      names.forEach(function (n) {
        /* имя может быть составным: test-shop, admin.dev; самый опасный признак побеждает */
        var parts = n.split('.').slice(0, -2).join('-').split(/[-_]/), k = KIND.findIndex(function (re) { return parts.some(function (p) { return re.test(p); }); });
        by[k < 0 ? 5 : k].push(n);
      });
      var ul = $('[data-l]', iv), out = []; ul.textContent = '';
      by.forEach(function (a, k) {
        if (!a.length) return;
        var li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('small'), c = document.createElement('code');
        b.textContent = it.g[k][0] + ' (' + a.length + ')'; s.textContent = it.g[k][1]; c.textContent = a.join(', ');
        li.appendChild(b); li.appendChild(s); li.appendChild(c); ul.appendChild(li);
        out.push((out.length + 1) + '. ' + it.g[k][0] + ': ' + it.g[k][1] + '\n   ' + a.join('\n   '));
      });
      say('iv-e', il, names.length ? '' : it.none);
      put('iv-out', names.length && it.head + '\n' + it.n + ': ' + names.length + '\n\n' + out.join('\n\n'), it.none);
    });
  }

  /* Код ответа: ситуация → код и настройка */
  var sc = $('[data-sel]');
  if (sc) {
    var ct = txt(sc), CONF = {
      gone: ['location = /old-page {\n    return 410;\n}', 'http_response_code(410);\nexit;'],
      moved: ['location = /old-page {\n    return 301 /new-page;\n}', "header('Location: /new-page', true, 301);\nexit;"],
      maint: ['# server { }\nif (-f /var/www/work.flag) { return 503; }\nerror_page 503 @work;\nlocation @work {\n    add_header Retry-After 3600 always;\n    root /var/www/errors;\n    rewrite ^ /503.html break;\n}\n\n# touch /var/www/work.flag\n# rm /var/www/work.flag', "http_response_code(503);\nheader('Retry-After: 3600');\nreadfile(__DIR__ . '/503.html');\nexit;"],
      login: ['location ^~ /private/ {\n    auth_basic "Private";\n    auth_basic_user_file /etc/nginx/.htpasswd;\n\n    location ~ \\.php$ {\n        include fastcgi_params;\n        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;\n        fastcgi_pass unix:/run/php-fpm/www.sock;\n    }\n}', "// password_hash()\n$hash = (string) getenv('PRIVATE_HASH');\n$user = $_SERVER['PHP_AUTH_USER'] ?? '';\n$pass = $_SERVER['PHP_AUTH_PW'] ?? '';\nif ($user !== 'admin' || !password_verify($pass, $hash)) {\n    header('WWW-Authenticate: Basic realm=\"Private\"');\n    http_response_code(401);\n    exit;\n}"],
      deny: ['location ^~ /private/ {\n    return 403;\n}', 'http_response_code(403);\nexit;'],
      limit: ['# http { }\nlimit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;\n\n# location /api/ { }\nlimit_req zone=api burst=20 nodelay;\nlimit_req_status 429;', "// APCu\n$key = 'rl:' . $_SERVER['REMOTE_ADDR'];\nif (apcu_inc($key, 1, $ok, 60) > 60) {\n    http_response_code(429);\n    header('Retry-After: 60');\n    exit;\n}"],
      empty: ['location = /api/ping {\n    return 204;\n}', 'http_response_code(204);\nexit;'] };
    live(sc, function () {
      var k = val('scw', sc);
      $('[data-h]', sc).textContent = ct[k][0]; $('[data-p]', sc).textContent = ct[k][1];
      put('sc-out', CONF[k][val('scs', sc) === 'php' ? 1 : 0]);
    });
  }

  /* MX: записи почтовой службы */
  var mb = $('[data-mxb]');
  if (mb) {
    var mt = txt(mb), md = $('#mb-d'), mi = $('#mb-ip');
    var SVC = { ya: ['10 mx.yandex.net.', 'include:_spf.yandex.net'], vk: ['10 emx.mail.ru.', 'include:_spf.mail.ru'], gg: ['1 smtp.google.com.', 'include:_spf.google.com'] };
    if (asked) md.value = asked;
    live(mb, function () {
      var d = asDomain(md.value), s = val('mbs', mb), own = s === 'own', ip = mi.value.trim(), okI = pub(ip);
      $('[data-ip]', mb).hidden = !own;
      md.setAttribute('aria-invalid', String(!d)); mi.setAttribute('aria-invalid', String(!!ip && !okI));
      var err = !d ? mt.dom : own && !okI ? mt.ip : '', out = '';
      $('#mb-e').textContent = err;
      if (!err) {
        var spf = function (x) { return '\n\n# ' + mt.one + '\n' + d + '.  TXT  "v=spf1 ' + x + ' ~all"'; };
        if (s === 'no') out = '# ' + mt.no + '\n' + d + '.  MX   0 .\n' + d + '.  TXT  "v=spf1 -all"\n_dmarc.' + d + '.  TXT  "v=DMARC1; p=reject"';
        else if (own) out = 'mail.' + d + '.  A   ' + ip + '\n' + d + '.  MX  10 mail.' + d + '.' + spf('mx') + '\n\n# ' + mt.ptr + '\n' + ip + '  PTR  mail.' + d + '.';
        else if (s === 'ms') out = '# ' + mt.ms + '\n' + d + '.  MX  0 ' + d.replace(/\./g, '-') + '.mail.protection.outlook.com.' + spf('include:spf.protection.outlook.com');
        else out = d + '.  MX  ' + SVC[s][0] + spf(SVC[s][1]);
      }
      put('mb-out', out, err);
    });
  }

  /* Трасса: что держится до конца маршрута, а что просто шум */
  var tr = $('[data-trc]');
  if (tr) {
    var tt = txt(tr), tv = $('#tr-v'), at0 = new Date();
    var parse = function (s) {
      var hops = [];
      s.split('\n').forEach(function (l) {
        var m = l.match(/^\s*(\d{1,2})(?:\.\|--|\.|\s)\s*(.+)$/); if (!m) return;
        var mtr = m[2].match(/^(\S+)\s+([\d.]+)%?\s+(\d+)\s+([\d.]+)\s+([\d.]+)/), h = { n: +m[1], ms: null, loss: 0, few: !mtr, ip: (m[2].match(/\d+\.\d+\.\d+\.\d+|[0-9a-f]*:[0-9a-f:]+/i) || [''])[0], dead: /\s![HNXPSFV<\d]|unreachable|недоступ|недостижим/i.test(m[2]) };
        if (mtr) { h.loss = +mtr[2]; if (h.loss < 100) h.ms = +mtr[5]; }
        else {
          var ts = (m[2].match(/<?\d+(?:[.,]\d+)?\s*(?:ms|мс)(?![а-яa-z])/gi) || []).map(function (x) { return parseFloat(x.replace('<', '').replace(',', '.')); }), stars = (m[2].match(/(^|\s)\*(?=\s|$)/g) || []).length;
          if (!ts.length && !stars && !h.dead) return;
          h.loss = ts.length + stars ? 100 * stars / (stars + ts.length) : 100;
          if (ts.length) { h.ms = Math.min.apply(null, ts); h.max = Math.max.apply(null, ts); }
        }
        hops.push(h);
      });
      return hops;
    };
    var read = function () {
      var hs = parse(tv.value), li = [], bad = false, r1 = function (x) { return Math.round(x); };
      say('tr-e', tv, hs.length ? '' : tt.none);
      if (!hs.length) { list($('[data-l]', tr), []); put('tr-out', '', tt.none); return; }
      var ans = hs.filter(function (h) { return h.ms !== null; }), last = ans[ans.length - 1], tail = last ? hs.length - 1 - hs.indexOf(last) : hs.length;
      var dead = hs.filter(function (h) { return h.dead; })[0], ring = [];
      /* петля: один адрес встречается три раза и больше, а между повторами стоит другой */
      hs.forEach(function (h, i) {
        if (!h.ip || ring.indexOf(h.ip) > -1) return;
        var at = []; hs.forEach(function (x, j) { if (x.ip === h.ip && (!j || hs[j - 1].ip !== h.ip)) at.push(j); });
        if (at.length > 2) ring.push(h.ip);
      });
      if (ring.length) { li.push(fill(tt.loop, { a: ring.slice(0, 3).join(', ') })); bad = true; }
      else if (dead) { li.push(fill(tt.dead, { n: dead.n })); bad = true; }
      else if (!last || tail) { li.push(fill(tt.cut, { n: last ? last.n : 0 })); bad = true; } else li.push(fill(tt.end, { n: last.n, m: r1(last.ms) }));
      /* низший ответ от узла до конца маршрута: растет только там, где задержка настоящая */
      var fl = ans.map(function (h, i) { return Math.min.apply(null, ans.slice(i).map(function (x) { return x.ms; })); }), top = 0, k = -1;
      fl.forEach(function (x, i) { if (i && x - fl[i - 1] > top) { top = x - fl[i - 1]; k = i; } });
      var fine = !tail && !bad, few = false;
      if (top >= 30) { li.push(fill(tt.jump, { n: ans[k].n, d: r1(top) })); bad = true; fine = false; }
      var sp = ans.filter(function (h, i) { return (h.max || h.ms) - fl[i] > 20 && h !== last; }).slice(0, 2);
      sp.forEach(function (h) { li.push(fill(tt.spike, { n: h.n, m: r1(h.max || h.ms) })); });
      hs.filter(function (h) { return h.ms === null && last && h.n < last.n; }).slice(0, 2).forEach(function (h) { li.push(fill(tt.quiet, { n: h.n })); });
      if (last && !tail && last.loss > 0) {
        var j = ans.length - 1; while (j > 0 && ans[j - 1].loss > 0) j--;
        fine = false; few = j === ans.length - 1 && last.few;
        if (few) li.push(tt.few); else { li.push(fill(tt.loss, { n: ans[j].n })); bad = true; }
      }
      if (fine && !sp.length) li.push(tt.fine);
      list($('[data-l]', tr), li);
      put('tr-out', bad && tt.mail + '\n' + tt.when + ': ' + at0.toLocaleString(document.documentElement.lang === 'ru' ? 'ru-RU' : 'en-GB', { dateStyle: 'short', timeStyle: 'short' }) + '\n\n' + li.join('\n') + '\n\n' + tt.out + ':\n' + tv.value.replace(/\s+$/, ''), few ? tt.few : tt.nomail);
    };
    $$('input[name="trx"]', tr).forEach(function (r) { r.addEventListener('change', function () { tv.value = tt.s[r.value]; read(); }); });
    tv.addEventListener('input', read); read();
  }

  /* CMS: скрыть версию, закрыть вход, проверить обновления */
  var hc = $('[data-hrd]');
  if (hc) {
    var ht = txt(hc), hi = $('#hc-ip');
    live(hc, function () {
      var a = val('hca', hc), r = ht.c[val('hcm', hc)][a], lock = a === 'lock', ip = hi.value.trim(), ok = !lock || pub(ip);
      $('[data-ip]', hc).hidden = !lock;
      hi.setAttribute('aria-invalid', String(!!ip && !ok));
      $('#hc-e').textContent = ok ? '' : ht.ip;
      $('[data-p]', hc).textContent = r[1] + (lock ? ' ' + ht.cdn : '');
      put('hc-out', ok && r[0].replace('{ip}', ip), ht.ip);
    });
  }

  /* robots.txt: одна самая точная группа, самое длинное правило, при равной длине разрешение (RFC 9309) */
  var rb = $('[data-rbt]');
  if (rb) {
    var bt = txt(rb), bv = $('#rt-v'), bb = $('#rt-b'), bo = $('#rt-o'), bp = $('#rt-p');
    var dec = function (s) { try { return decodeURI(s); } catch (er) { return s; /* битая кодировка: сравниваем как есть */ } };
    /* длина правила считается в байтах закодированного адреса: русская буква это 6 знаков */
    var octets = function (s) { return s.replace(/[^\x21-\x7e]+/g, function (x) { return '%00'.repeat(new TextEncoder().encode(x).length); }).length; };
    var rules = function (src) {
      var g = [], cur = null, open = false, odd = 0;
      src.replace(/^\ufeff/, '').split(/\r\n|\r|\n/).forEach(function (l, i) {
        var m = l.replace(/#.*$/, '').match(/^\s*([a-z-]+)\s*:\s*(.*?)\s*$/i); if (!m) return;
        var k = m[1].toLowerCase();
        if (k === 'user-agent') { if (!open) { cur = { ua: [], r: [] }; g.push(cur); open = true; } cur.ua.push(m[2].toLowerCase().replace(/\/.*$/, '').trim()); return; }
        if (k !== 'allow' && k !== 'disallow') return;
        open = false;
        if (!cur) { odd = odd || i + 1; return; }
        if (m[2]) cur.r.push({ ok: k === 'allow', p: dec(m[2]), w: octets(dec(m[2])), n: i + 1, l: l.trim() });
      });
      return { g: g, odd: odd };
    };
    var hit = function (p, path) {
      /* без регулярных выражений: правило с десятком звездочек их подвешивает */
      var end = /\$$/.test(p), part = p.replace(/\$$/, '').split('*'), head = part.shift(), tail = part.pop(), pos = head.length;
      if (path.slice(0, pos) !== head) return false;
      if (tail === undefined) return !end || path === head;
      for (var i = 0; i < part.length; i++) { var at = path.indexOf(part[i], pos); if (at < 0) return false; pos = at + part[i].length; }
      return end ? path.length - tail.length >= pos && path.slice(path.length - tail.length) === tail : path.indexOf(tail, pos) > -1;
    };
    /* example.ru/cart/ копируют без https: первую часть с точкой и зоной считаем сайтом, page.html оставляем страницей */
    var FILE = /\.(html?|php|aspx?|jsp|pdf|css|js|json|xml|txt|jpe?g|png|gif|svg|webp|ico|docx?|xlsx?|zip|csv|md)$/i;
    var norm = function (raw) {
      var x = raw.trim(), h = /^[a-z]+:\/\//i.test(x) ? null : x.match(/^((?:[\p{L}\d-]+\.)+\p{L}{2,}|(?:[a-z\d-]+\.)+xn--[a-z\d-]+)(?::\d+)?(?=[\/?#]|$)/iu);
      if (h && x[h[0].length] !== '/' && FILE.test(h[1])) h = null;
      x = (h ? x.slice(h[0].length) : x.replace(/^[a-z]+:\/\/[^\/?#]+/i, '')).replace(/#.*$/, '') || '/';
      return x[0] === '/' ? x : '/' + x; /* catalog и /catalog это один адрес */
    };
    /* путь, который проверяли на деле, показываем, если он отличается от введенного без схемы */
    var guess = function (raw, path) { return !/^([a-z]+:\/)?\//i.test(raw.trim()) && dec(raw.trim()) !== path; };
    var botName = function () { var b = (bb.value || bo.value.trim()).toLowerCase(); return /^[a-z][a-z0-9_-]*$/.test(b) ? b : ''; };
    /* какая группа действует на робота: своя, запасная или общая */
    var group = function (f, bot) {
      var names = [bot], pick = [], own = '';
      if (/^yandex./.test(bot)) names.push('yandex');
      if (/^googlebot-/.test(bot)) names.push('googlebot');
      /* рекламные роботы Google общую группу не читают */
      var ads = /^(adsbot-google|mediapartners-google)/.test(bot);
      if (!ads) names.push('*');
      names.some(function (n) { pick = f.g.filter(function (x) { return x.ua.indexOf(n) > -1; }); own = n; return pick.length; });
      return { pick: pick, own: own, ads: ads, r: pick.reduce(function (a, x) { return a.concat(x.r); }, []) };
    };
    /* подошедшие правила, первое решает: длиннее, при равенстве разрешение */
    var match = function (rs, path) { return rs.filter(function (r) { return hit(r.p, path); }).sort(function (a, b) { return b.w - a.w || b.ok - a.ok; }); };
    live(rb, function () {
      $('[data-own]', rb).hidden = bb.value !== '';
      var bot = botName(), okP = !!bp.value.trim(), h = $('[data-h]', rb), c = $('[data-c]', rb), li = [];
      bo.setAttribute('aria-invalid', String(!bot)); bp.setAttribute('aria-invalid', String(!okP));
      $('#rt-e').textContent = !bot ? bt.bad : !okP ? bt.path : '';
      c.textContent = '';
      if (!bot || !okP) { h.textContent = '—'; h.dataset.k = ''; list($('[data-l]', rb), []); return; }
      var path = dec(norm(bp.value)), f = rules(bv.value), g = group(f, bot), got = match(g.r, path), ok = !got.length || got[0].ok;
      if (guess(bp.value, path)) li.push(fill(bt.as, { p: path }));
      if (path === '/robots.txt') { ok = true; li.push(bt.self); }
      else if (!bv.value.trim()) li.push(bt.empty);
      else {
        li.push(g.pick.length ? bt.grp + ': ' + g.own : g.ads ? bt.ads : bt.nogrp);
        if (got.length) { c.textContent = got[0].l; li.push(fill(bt.rule, { n: got[0].n })); if (got.length > 1) li.push(got[1].w === got[0].w && got[1].ok !== got[0].ok ? bt.tie : bt.lose); } else if (g.pick.length) li.push(bt.none);
        if (g.pick.length && g.own !== '*' && f.g.some(function (x) { return x.ua.indexOf('*') > -1; })) li.push(bt.own);
      }
      if (f.odd) li.push(fill(bt.odd, { n: f.odd }));
      h.textContent = ok ? bt.yes : bt.no; h.dataset.k = ok ? 'yes' : 'no';
      list($('[data-l]', rb), li);
    });

    /* список адресов: те же правила и тот же робот, что выше */
    var rm = $('[data-rbm]'), mt2 = txt(rm), cols = JSON.parse(rm.dataset.cols), ml = $('#rt-m'), body = $('tbody', rm), MAX = 200, csv = [];
    var many = function () {
      var bot = botName(), all = ml.value.split(/\r\n|\r|\n/).map(function (x) { return x.trim(); }).filter(Boolean), rs = bot ? group(rules(bv.value), bot).r : [], no = 0;
      body.textContent = ''; csv = [];
      if (bot) all.slice(0, MAX).forEach(function (raw) {
        var path = dec(norm(raw)), self = path === '/robots.txt', got = self ? [] : match(rs, path), ok = !got.length || got[0].ok;
        var why = self ? mt2.self : got.length ? fill(mt2.line, { n: got[0].n }) + ': ' + got[0].l : mt2.none;
        var tr = document.createElement('tr'), th = document.createElement('th'), code = document.createElement('code'), d = document.createElement('td'), w = document.createElement('td'), b = document.createElement('b');
        if (!ok) no++;
        th.scope = 'row'; code.textContent = guess(raw, path) ? raw + ' → ' + path : raw; th.appendChild(code);
        b.className = 'p3d'; b.dataset.k = ok ? 'yes' : 'no'; b.textContent = ok ? bt.yes : bt.no; d.dataset.l = cols[1]; d.appendChild(b);
        w.dataset.l = cols[2]; w.textContent = why;
        tr.appendChild(th); tr.appendChild(d); tr.appendChild(w); body.appendChild(tr);
        csv.push([code.textContent, b.textContent, why]);
      });
      var n = csv.length;
      $('[data-s]', rm).textContent = !bot ? mt2.bot : !n ? mt2.empty : fill(mt2.sum, { b: bb.value || bo.value.trim(), y: n - no, n: no }) + (all.length > MAX ? '. ' + fill(mt2.cut, { n: MAX }) : '');
      $('[data-w]', rm).hidden = $('[data-csv]', rm).disabled = !n;
    };
    live(rm, many); rb.addEventListener('input', many); rb.addEventListener('change', many);
    $('[data-csv]', rm).addEventListener('click', function () {
      /* ячейка, похожая на формулу, получает апостроф: иначе таблица ее выполнит */
      var cell = function (x) { return '"' + x.replace(/^[=+\-@\t\r]/, "'$&").replace(/"/g, '""') + '"'; };
      var u = URL.createObjectURL(new Blob(['\ufeff' + [cols].concat(csv).map(function (r) { return r.map(cell).join(mt2.sep); }).join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8' })), a = document.createElement('a');
      a.href = u; a.download = 'robots-check.csv'; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(u); }, 1000);
    });
  }

  /* ИИ: поиск, запрос человека и обучение по отдельности */
  var po = $('[data-pol]');
  if (po) {
    var pt = txt(po), BOTS = { search: ['OAI-SearchBot', 'Claude-SearchBot', 'PerplexityBot', 'YandexAdditional'], user: ['Claude-User'], train: ['GPTBot', 'ClaudeBot', 'Google-Extended', 'CCBot', 'Applebot-Extended', 'Meta-ExternalAgent'] };
    live(po, function () {
      var on = {}, out = [], why = [];
      $$('input[data-pol]', po).forEach(function (b) { on[b.dataset.pol] = b.checked; });
      ['search', 'user', 'train'].forEach(function (k, i) {
        if (on[k]) return;
        why.push(pt.w[i]);
        out.push('# ' + pt[k] + '\n' + BOTS[k].map(function (b) { return 'User-agent: ' + b; }).join('\n') + '\nDisallow: /');
      });
      if (!out.length) out.push('# ' + pt.all);
      /* search=yes всегда: этот сигнал касается и обычных поисковиков */
      out.push('User-agent: *\nContent-Signal: search=yes, ai-input=' + (on.search ? 'yes' : 'no') + ', ai-train=' + (on.train ? 'yes' : 'no'));
      list($('[data-l]', po), why.length ? why : [pt.ok]);
      put('po-out', out.join('\n\n'));
    });
  }
})();
