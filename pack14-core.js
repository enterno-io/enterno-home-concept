/* Четырнадцатая волна: разбор вывода openssl, код рецепта, расчет TTL, поиск по каталогам и по тексту ошибки. Без DOM. */
(function (root) {
  'use strict';
  /* корни Chrome Root Store 45 с ключом P-256: сервер обычно не присылает корень, поэтому сверяем издателя последнего сертификата */
  var ROOTS = ['Amazon Root CA 3', 'GlobalSign ECC Root CA - R4', 'e-Szigno Root CA 2017'];
  function cn(s) { var m = /CN\s*=\s*("[^"]+"|[^,\/]+)/.exec(s) || /O\s*=\s*("[^"]+"|[^,\/]+)/.exec(s); return m ? m[1].replace(/"/g, '').trim() : s.trim(); }
  function key(s) {
    var k = /P-256|prime256v1|secp256r1/i.test(s) ? 'P-256' : /P-384|secp384r1/i.test(s) ? 'P-384' : /P-521|secp521r1/i.test(s) ? 'P-521' : '';
    if (k) return k;
    /* старый openssl пишет длину без имени кривой */
    var b = /(\d{3,5})\s*\(?bit/.exec(s) || /RSA\D+(\d{4,5})/i.exec(s), n = b ? b[1] : '';
    if (/ec/i.test(s.split(';')[0]) && !/rsa/i.test(s.split(';')[0])) return n === '256' ? 'P-256' : n === '384' ? 'P-384' : n === '521' ? 'P-521' : 'EC';
    return /rsa/i.test(s) ? 'RSA' + (n ? ' ' + n : '') : s.split(/[;,]/)[0].trim();
  }
  /* список сертификатов из вывода openssl s_client */
  function certs(t) {
    var out = [], c = null;
    String(t || '').split(/\r?\n/).forEach(function (l) {
      var m = /^\s*(\d+)\s+s:(.*)$/.exec(l);
      if (m) { c = { n: +m[1], s: cn(m[2]), i: '', k: '' }; out.push(c); return; }
      if (!c) return;
      if ((m = /^\s*i:(.*)$/.exec(l)) && !c.i) c.i = cn(m[1]);
      else if ((m = /^\s*a:PKEY:\s*(.*)$/.exec(l)) && !c.k) c.k = key(m[1]);
      else if (/^(---|Server certificate)/.test(l)) c = null;
    });
    return out;
  }
  /* правило Chrome: ключ сайта (сертификат 0) не в счет */
  function p256(t) {
    if (!String(t || '').trim()) return { r: 'empty', c: [] };
    var c = certs(t), last = c[c.length - 1];
    if (!c.length) return { r: 'none', c: c };
    var bad = c.filter(function (x) { return x.n > 0 && x.k === 'P-256'; }), rt = ROOTS.indexOf(last.i) > -1 && last.s !== last.i ? last.i : '';
    if (bad.length || rt) return { r: 'hit', c: c, bad: bad.map(function (x) { return x.s; }).concat(rt ? [rt] : []) };
    if (c.some(function (x) { return !x.k; })) return { r: 'old', c: c };
    return { r: c.length === 1 && last.s !== last.i ? 'one' : 'ok', c: c };
  }
  /* почему браузер не доверяет: код проверки из того же вывода */
  function trust(t) {
    t = String(t || ''); if (!t.trim()) return 'empty';
    var c = certs(t), nums = (t.match(/verify error:num=(\d+)/g) || []).map(function (x) { return +x.split('=')[1]; }), m = /Verify return code:\s*(\d+)/i.exec(t) || /Verification error:\s*(.+)/i.exec(t);
    if (m && /^\d+$/.test(m[1])) nums.push(+m[1]);
    else if (m) nums.push(/self.signed certificate in/i.test(m[1]) ? 19 : /self.signed/i.test(m[1]) ? 18 : /local issuer/i.test(m[1]) ? 20 : /first certificate/i.test(m[1]) ? 21 : /expired/i.test(m[1]) ? 10 : -1);
    /* рукопожатия не было: openssl все равно пишет «0 (ok)» */
    if (!c.length && /no peer certificate available/i.test(t)) return 'notls';
    var has = function (n) { return nums.indexOf(n) > -1; };
    if (!nums.length && !/Verification: OK/i.test(t)) return c.length ? 'part' : 'none';
    if (has(18)) return 'self';
    if (has(10)) return 'date';
    if (has(19)) return 'root';
    if (has(21) || has(20)) {
      if (c.length < 2) return c.length ? 'chain' : 'issuer';
      /* издатель каждого сертификата должен идти следующим; если нет, подключен не тот файл */
      var gap = c.some(function (x, i) { return i < c.length - 1 && x.i !== c[i + 1].s; }), last = c[c.length - 1];
      return gap ? 'gap' : last.s === last.i ? 'root' : 'unsure';
    }
    return !nums.every(function (n) { return n === 0; }) ? 'other' : c.length ? 'ok' : 'part';
  }

  /* адрес сайта для подстановки в код: только имя, без схемы и пути */
  function days(v, d) { var n = parseInt(v, 10); return n >= 1 && n <= 90 ? n : d; }
  function recipe(host, warn, to, en) {
    var T = function (r, e) { return en ? e : r; }, send = to !== 'code';
    var a = ['import ' + (send ? 'json, os, ' : '') + 'socket, ssl, sys, time' + (send ? ', urllib.request' : ''), '', 'HOST = "' + host + '"', 'WARN_DAYS = ' + warn, '',
      'def days_left(host, port=443):', '    ctx = ssl.create_default_context()', '    with socket.create_connection((host, port), timeout=10) as sock:', '        with ctx.wrap_socket(sock, server_hostname=host) as tls:',
      '            end = tls.getpeercert()["notAfter"]', '    return int((ssl.cert_time_to_seconds(end) - time.time()) // 86400)', '', 'def alert(text):', '    print(text, file=sys.stderr)'];
    if (to === 'tg') a.push('    body = {"chat_id": os.environ["TG_CHAT"], "text": text}', '    url = f"https://api.telegram.org/bot{os.environ[\'TG_TOKEN\']}/sendMessage"');
    if (to === 'slack') a.push('    body = {"text": text}', '    url = os.environ["SLACK_WEBHOOK"]');
    if (send) a.push('    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})', '    urllib.request.urlopen(req, timeout=10).close()');
    a.push('    sys.exit(1)', '', 'try:', '    left = days_left(HOST)', 'except ssl.SSLCertVerificationError as e:', '    alert(f"{HOST}: ' + T('сертификат не принят', 'certificate rejected') + ': {e.verify_message}")', 'except OSError as e:', '    alert(f"{HOST}: ' + T('нет соединения', 'no connection') + ': {e}")', '',
      'if left < WARN_DAYS:', '    alert(f"{HOST}: ' + T('сертификат истекает, осталось дней', 'certificate expires, days left') + ': {left}")', 'print(f"{HOST}: ' + T('осталось дней', 'days left') + ': {left}")');
    return a.join('\n');
  }

  /* смена DNS-записи: at и ttl в мс и секундах, low — временный TTL */
  function ttl(at, sec, low, now) {
    var l = Math.min(sec, low || 300);
    /* снизить заранее не успели: старые копии уйдут через прежний TTL от этой минуты */
    var late = sec > l && now > at - sec * 1000 && now < at;
    return { late: late, soon: Math.max((now || 0) + sec * 1000, at + l * 1000), lower: at - sec * 1000, change: at, fast: at + l * 1000, slow: at + sec * 1000, low: l, need: sec > l };
  }

  var AL = { 'постгрес': 'postgresql', 'postgres': 'postgresql', 'докер': 'docker', 'кубернетес': 'kubernetes', 'кубер': 'kubernetes', 'k8s': 'kubernetes', 'сертификаты': 'сертификат', 'телеграм': 'telegram', 'днс': 'dns', 'бэкап': 'копи', 'бекап': 'копи', 'энжинкс': 'nginx', 'редис': 'redis', 'кафка': 'kafka', 'крон': 'cron', 'слак': 'slack', 'вебхуки': 'вебхук', 'куки': 'cookie', 'корс': 'cors' };
  /* все слова запроса должны найтись; у длинных русских слов отбрасываем окончание */
  function match(hay, q) {
    return String(q || '').toLowerCase().replace(/ё/g, 'е').replace(/\bnet::/g, '').split(/[\s,:;]+/).filter(Boolean).every(function (w) {
      if (hay.indexOf(w) > -1 || AL[w] && hay.indexOf(AL[w]) > -1) return true;
      return /^[а-я]{6,}$/.test(w) && hay.indexOf(w.slice(0, -2)) > -1;
    });
  }
  /* L: [[ключ, [образцы]]]. Выигрывает самый длинный образец, который есть в тексте */
  function find(L, text) {
    var t = String(text || '').toLowerCase().replace(/ё/g, 'е').replace(/[’‘]/g, "'").replace(/\s+/g, ' ').trim(), best = null, len = 0;
    if (!t) return null;
    if (/^\d{3,4}$/.test(t)) t = 'error ' + t; else if (/^\d\d$/.test(t)) t = 'curl: (' + t + ')';
    L.forEach(function (x) { x[1].forEach(function (p) {
      var i = t.indexOf(p), a = i > 0 ? t[i - 1] : ' ', b = t[i + p.length] || ' ';
      /* короткое имя должно стоять отдельно, иначе CAA найдется внутри другого слова */
      if (i < 0 || p.length <= len || /^[a-z0-9_]+$/.test(p) && (/[a-z0-9]/.test(a) || /[a-z0-9_]/.test(b)) || /^\d/.test(p) && /\d/.test(a) || /\d$/.test(p) && /\d/.test(b)) return;
      best = x[0]; len = p.length;
    }); });
    return best;
  }
  /* правило Chrome: k = ключи [сайт, промежуточный, корень], at = дата */
  function gate(k, at) {
    var bad = [1, 2].filter(function (n) { return k[n] === 'P-256'; }), on = at >= Date.UTC(2027, 2, 15);
    return { on: on, bad: bad, no: on && bad.length > 0 };
  }
  /* секунды словами: 3600 -> 1 час, 5400 -> 1 час 30 минут */
  function dur(v, en) {
    var s = String(v).trim(), n = Number(s); if (!/^\d{1,10}$/.test(s) || n > 2147483647) return null;
    if (!n) return en ? '0 seconds' : '0 секунд';
    var W = en ? [['day', 'days'], ['hour', 'hours'], ['minute', 'minutes'], ['second', 'seconds']] : [['день', 'дня', 'дней'], ['час', 'часа', 'часов'], ['минута', 'минуты', 'минут'], ['секунда', 'секунды', 'секунд']];
    return [86400, 3600, 60, 1].map(function (d, i) {
      var k = Math.floor(n / d); n -= k * d; if (!k) return '';
      return k + ' ' + (en ? W[i][k === 1 ? 0 : 1] : W[i][k % 10 === 1 && k % 100 !== 11 ? 0 : k % 10 > 1 && k % 10 < 5 && (k % 100 < 12 || k % 100 > 14) ? 1 : 2]);
    }).filter(Boolean).join(' ');
  }
  var A = { dur: dur, gate: gate, certs: certs, p256: p256, trust: trust, days: days, recipe: recipe, ttl: ttl, match: match, find: find };
  if (typeof module !== 'undefined') module.exports = A; else root.P14 = A;
})(this);
