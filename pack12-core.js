/* Двенадцатая волна: проверка адресов каналов, имя топика ntfy, задачи, событие вебхука и его подпись. Без DOM.
   Правила те же, что в продукте. */
(function (root) {
  'use strict';
  var s = function (v) { return String(v || '').trim(); };
  function parse(v) { try { return new URL(v); } catch (e) { return null; } }
  /* общие отказы: пусто, не адрес, не https */
  function base(v) { if (!v) return 'empty'; var u = parse(v); return !u ? 'url' : u.protocol !== 'https:' ? 'https' : u; }

  function discord(v) {
    v = s(v); var u = base(v); if (typeof u === 'string') return u;
    if (!/^(discord|discordapp)\.com$/.test(u.hostname) || u.port || u.username) return 'host';
    return v.length <= 300 && /^https:\/\/(?:discord\.com|discordapp\.com)\/api\/(?:v\d{1,2}\/)?webhooks\/\d{15,22}\/[A-Za-z0-9_-]{30,100}$/.test(v) ? 'ok' : 'path';
  }
  function teams(v) {
    v = s(v); var u = base(v); if (typeof u === 'string') return u; var h = u.hostname;
    if (/^outlook\.office(365)?\.com$/.test(h) || /\.webhook\.office\.com$/.test(h)) return 'old';
    if (/\.logic\.azure\.com$/.test(h)) return 'logic';
    if (!/\.environment\.api\.powerplatform\.com$/.test(h) || u.username || u.port) return 'host';
    if (!/^\/powerautomate\/automations\/direct\/workflows\/[0-9a-f]{32}\/triggers\/manual\/paths\/invoke$/i.test(u.pathname) || v.length > 600) return 'path';
    return (u.searchParams.get('sig') || '').length >= 20 ? 'ok' : 'sig';
  }
  function gchat(v) {
    v = s(v); var u = base(v); if (typeof u === 'string') return u;
    if (u.hostname !== 'chat.googleapis.com' || u.port || u.username) return 'host';
    var m = /^https:\/\/chat\.googleapis\.com(?::443)?\/v1\/spaces\/[\w-]{1,100}\/messages\?([^#\s]+)$/.exec(v); if (!m) return 'path';
    var seen = {}, good = v.length <= 600, extra = false;
    m[1].split('&').forEach(function (p) { var i = p.indexOf('='), k = p.slice(0, i), x = p.slice(i + 1); if (k !== 'key' && k !== 'token') extra = true; else if (seen[k] || !/^[A-Za-z0-9._~%=-]{8,300}$/.test(x)) good = false; else seen[k] = 1; });
    return extra ? 'extra' : good && seen.key && seen.token ? 'ok' : 'path';
  }
  function ntfy(v) {
    v = s(v); var u = base(v); if (typeof u === 'string') return u;
    if (/[?#]/.test(v)) return 'extra';
    v = v.replace(/\/+$/, ''); u = parse(v); if (!u) return 'path'; /* продукт тоже срезает слеш в конце */
    if (u.port || u.username) return 'port';
    var h = u.hostname; if (!/\./.test(h) || /\.(local|internal|localhost)$/.test(h) || /\.\d+$/.test(h)) return 'host';
    return v.length <= 400 && /^\/[\w.-]{1,100}(\/[\w.-]{1,100})*$/.test(u.pathname) && u.pathname.length <= 200 && !/\.\./.test(v) ? 'ok' : 'path';
  }
  function b24(v) {
    v = s(v); var u = base(v); if (typeof u === 'string') return u;
    if (!/^[a-z0-9.-]+\.bitrix24\.[a-z]{2,}$/.test(u.hostname) || u.port || u.username) return 'host';
    return /^https:\/\/[a-z0-9.-]+\.bitrix24\.[a-z]{2,}\/rest\/\d+\/[A-Za-z0-9]+\/?$/i.test(v) ? 'ok' : /^\/rest\/\d+\/[A-Za-z0-9]+\/[\w.]+/.test(u.pathname) ? 'method' : 'path';
  }
  /* адрес Jira: принимаем и без https, и ссылку на доску; возвращаем корень сайта */
  function jiraSite(v) { v = s(v); if (!v) return ''; if (/^http:/i.test(v)) return ''; var u = parse(/^https:/i.test(v) ? v : 'https://' + v); return u && /^[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(u.hostname) && !u.username && !u.port ? 'https://' + u.hostname : ''; }
  function jiraKey(v) { v = s(v).toUpperCase(); return /^[A-Z][A-Z0-9]{1,9}$/.test(v) ? v : ''; }

  /* имя топика: 16 случайных знаков без похожих букв и цифр, около 79 бит */
  var AB = 'abcdefghjkmnpqrstuvwxyz23456789';
  function topic(host, rnd) {
    var p = s(host).toLowerCase().replace(/^www\./, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 24).replace(/-+$/, ''), o = '';
    while (o.length < 16) { var b = rnd(32); for (var i = 0; i < b.length && o.length < 16; i++) if (b[i] < AB.length * 8) o += AB[b[i] % AB.length]; }
    return (p ? p + '-' : 'site-') + o;
  }

  /* событие вебхука: поля и порядок как в продукте */
  function hook(ev, host, ts) {
    var up = ev === 'monitor.up';
    var o = { event: ev, monitor: { id: 4821, url: 'https://' + host, type: 'http', check_regions: ['ru-msk'], port: null }, incident_id: 90317 };
    o[up ? 'recovered_after' : 'error'] = up ? '11m' : 'HTTP 502 Bad Gateway';
    o.regional_results = null; o.timestamp = ts; o.attempt_no = 1; o.reminder_no = 0; return o;
  }
  /* когда уйдет каждая попытка, если сервер отвечает кодом code; вернулся: через сколько минут сервер снова принимает */
  function retries(code, back) {
    var at = [0, 1, 6, 21], again = code === 'timeout' || code === 429 || code >= 500, out = [];
    for (var n = 0; n < at.length; n++) {
      var ok = code === 200 || again && at[n] >= back; out.push({ n: n + 1, at: at[n], ok: ok });
      if (ok || !again) break;
    }
    var last = out[out.length - 1]; return { list: out, got: last.ok, stop: !again && code !== 200 };
  }
  function sign(secret, ts, body) {
    var e = new TextEncoder(), c = root.crypto || globalThis.crypto;
    return c.subtle.importKey('raw', e.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']).then(function (k) { return c.subtle.sign('HMAC', k, e.encode(ts + '.' + body)); })
      .then(function (b) { return 'sha256=' + Array.prototype.map.call(new Uint8Array(b), function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''); });
  }
  function secretOk(v) { var n = new TextEncoder().encode(String(v || '')).length; return n >= 16 && n <= 100; }

  var api = { discord: discord, teams: teams, gchat: gchat, ntfy: ntfy, b24: b24, jiraSite: jiraSite, jiraKey: jiraKey, topic: topic, hook: hook, retries: retries, sign: sign, secretOk: secretOk };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.P12 = api;
})(typeof window !== 'undefined' ? window : globalThis);
