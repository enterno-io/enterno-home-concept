/* Тринадцатая волна: ключи и адреса каналов, приоритет ServiceNow, срок Opsgenie, поля Zapier и Make, сценарий n8n. Без DOM. */
(function (root) {
  'use strict';
  var s = function (v) { return String(v || '').trim(); };
  function parse(v) { try { return new URL(v); } catch (e) { return null; } }

  /* PagerDuty: ключ интеграции Events API v2, ровно 32 буквы и цифры */
  function pdkey(v) {
    v = s(v); if (!v) return 'empty';
    if (/^https?:/i.test(v)) return 'link';
    if (/^[\w+-]{20}$/.test(v)) return 'api'; /* ключ REST API, он для другого */
    if (/[^A-Za-z0-9]/.test(v)) return 'chars';
    return v.length === 32 ? 'ok' : 'len';
  }

  /* Splunk On-Call: адрес REST Generic и его части */
  var VO = '/integrations/generic/20131114/alert/';
  function splunk(v) {
    v = s(v); if (!v) return 'empty'; var u = parse(v); if (!u) return 'url'; if (u.protocol !== 'https:') return 'https';
    if (u.hostname !== 'alert.victorops.com' || u.port || u.username) return 'host';
    if (/\/(\$|%24)routing_key$/.test(v)) return 'key';
    if (/[?#]/.test(v)) return 'extra';
    if (u.pathname.indexOf(VO) !== 0) return 'path';
    var p = u.pathname.slice(VO.length).split('/');
    if (p.length < 2 || !p[1]) return 'noroute';
    /* сверяем введенную строку, а не разобранный адрес: регистр и /../ продукт не исправляет */
    return v.length <= 400 && /^https:\/\/alert\.victorops\.com(?::443)?\/integrations\/generic\/20131114\/alert\/[A-Za-z0-9-]{8,64}\/[A-Za-z0-9][A-Za-z0-9._-]{0,99}$/.test(v) ? 'ok' : 'path';
  }
  /* ключ в ответе закрыт: видны только последние 4 знака */
  function splunkParts(v) { if (splunk(v) !== 'ok') return null; var p = parse(s(v)).pathname.slice(VO.length).split('/'); return { key: '…' + p[0].slice(-4), route: p[1] }; }

  /* ServiceNow: принимаем домен, https:// и слеш в конце, как продукт */
  function snow(v) {
    v = s(v).toLowerCase(); if (!v) return 'empty';
    v = v.replace(/^https:\/\//, '').replace(/\/+$/, ''); if (/^http:\/\//.test(v)) return 'https';
    if (/^[a-z0-9.-]+\.service-now\.com[\/?#:]/.test(v)) return 'path';
    return v.length <= 100 && /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.service-now\.com$/.test(v) ? 'ok' : 'host';
  }
  /* приоритет по стандартной таблице ServiceNow */
  function snowPriority(impact, urgency) { return +impact + +urgency - 1; }

  /* полных дней до отключения Opsgenie 5 апреля 2027 года; после срока 0 */
  function opsDays(now) { var d = new Date(now); return Math.max(0, Math.round((Date.UTC(2027, 3, 5) - Date.UTC(d.getFullYear(), d.getMonth(), d.getDate())) / 864e5)); }

  function zapier(v) {
    v = s(v); if (!v) return 'empty'; var u = parse(v); if (!u) return 'url'; if (u.protocol !== 'https:') return 'https';
    if (u.hostname === 'zapier.com' || u.hostname === 'www.zapier.com') return 'editor';
    if (u.hostname !== 'hooks.zapier.com') return 'host';
    return /^\/hooks\/catch\/\d+\/[A-Za-z0-9]+\/?$/.test(u.pathname) ? 'ok' : 'path';
  }
  function make(v) {
    v = s(v); if (!v) return 'empty'; var u = parse(v); if (!u) return 'url'; if (u.protocol !== 'https:') return 'https';
    if (/^hook\.([a-z0-9-]+\.)*(make\.com|integromat\.com)$/.test(u.hostname)) return /^\/[A-Za-z0-9]{10,}\/?$/.test(u.pathname) ? 'ok' : 'path';
    return /(^|\.)make\.com$/.test(u.hostname) ? 'editor' : 'host';
  }
  /* n8n: свой сервер, поэтому смотрим на путь: рабочий, тестовый, недоступный снаружи */
  function n8n(v) {
    v = s(v); if (!v) return 'empty'; var u = parse(v); if (!u || !/^https?:$/.test(u.protocol)) return 'url';
    var h = u.hostname;
    var v6 = h.charAt(0) === '[';
    if (v6 ? /^\[(::|f[cd]|fe[89ab])/.test(h) : !/\./.test(h) || /\.(local|internal|localhost|lan|home\.arpa)$/.test(h) || (/^\d+(\.\d+){3}$/.test(h) && /^(0|10|127)\.|^192\.168\.|^169\.254\.|^172\.(1[6-9]|2\d|3[01])\.|^100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\./.test(h))) return 'local';
    if (/\/webhook-test\/./.test(u.pathname)) return 'test';
    if (/\/workflow\//.test(u.pathname)) return 'editor';
    if (!/\/webhook\/./.test(u.pathname)) return 'path';
    return u.protocol === 'https:' ? 'ok' : 'http';
  }

  /* вложенные поля одной строкой: в Zapier через два подчеркивания, в Make через точку */
  function flat(o, sep, pre, out) {
    out = out || []; pre = pre || '';
    Object.keys(o).forEach(function (k) { var v = o[k]; if (v === null) return; if (Array.isArray(v)) v = v.join(','); if (typeof v === 'object') flat(v, sep, pre + k + sep, out); else out.push([pre + k, String(v)]); });
    return out;
  }

  /* текст сообщения для Mattermost и Rocket.Chat: одна строка, время и ошибка из вебхука */
  function text(up, host, en, all) {
    var u = 'https://' + host, a = all ? '@channel ' : '';
    return up ? ':white_check_mark: ' + (en ? u + ' recovered after 11m' : u + ' восстановлен через 11m') : ':red_circle: ' + a + (en ? u + ' is down: ' : u + ' недоступен: ') + 'HTTP 502 Bad Gateway';
  }
  /* готовый сценарий n8n: принять вебхук, при желании оставить только сбои, отправить текст */
  function workflow(o) {
    var en = o.en, b = '$json.body', q = function (x) { return "'" + x + "'"; };
    var ex = b + ".event === 'monitor.up' ? " + q(':white_check_mark: ') + ' + ' + b + '.monitor.url + ' + q(en ? ' recovered after ' : ' восстановлен через ') + ' + ' + b + '.recovered_after : ' +
      b + ".event === 'monitor.down' ? " + q(':red_circle: ' + (o.all ? '@channel ' : '')) + ' + ' + b + '.monitor.url + ' + q(en ? ' is down: ' : ' недоступен: ') + ' + ' + b + '.error : ' + q('Enterno.io: ') + ' + ' + b + '.event';
    var N = { hook: 'Enterno.io', only: en ? 'Outages only' : 'Только сбои', send: en ? 'Send message' : 'Отправить сообщение' };
    var nodes = [{ parameters: { httpMethod: 'POST', path: o.path, options: {} }, id: 'hook', name: N.hook, type: 'n8n-nodes-base.webhook', typeVersion: 2, position: [0, 0], webhookId: o.path }];
    if (o.down) nodes.push({ parameters: { conditions: { options: { caseSensitive: true, leftValue: '', typeValidation: 'strict', version: 2 }, conditions: [{ id: 'down', leftValue: '={{ ' + b + '.event }}', rightValue: 'monitor.down', operator: { type: 'string', operation: 'equals' } }], combinator: 'and' }, options: {} }, id: 'only', name: N.only, type: 'n8n-nodes-base.if', typeVersion: 2.2, position: [220, 0] });
    nodes.push({ parameters: { method: 'POST', url: o.to, sendBody: true, specifyBody: 'json', jsonBody: '={{ JSON.stringify({ text: ' + ex + ' }) }}', options: {} }, id: 'send', name: N.send, type: 'n8n-nodes-base.httpRequest', typeVersion: 4.2, position: [o.down ? 440 : 220, 0] });
    var link = function (n) { return { main: [[{ node: n, type: 'main', index: 0 }]] }; }, c = {};
    c[N.hook] = link(o.down ? N.only : N.send); if (o.down) c[N.only] = link(N.send);
    return { name: en ? 'Enterno.io: website alerts' : 'Enterno.io: сбои сайта', nodes: nodes, connections: c, settings: { executionOrder: 'v1' }, pinData: {} };
  }

  /* что скажет браузер о push: нет поддержки, iPhone без установки, запрет, вопрос, разрешено */
  function pushState(o) { return o.ios && !o.app ? 'ios' : !o.api ? 'none' : o.perm === 'denied' ? 'denied' : o.perm === 'granted' ? 'ok' : 'ask'; }

  var api = { pdkey: pdkey, splunk: splunk, splunkParts: splunkParts, snow: snow, snowPriority: snowPriority, opsDays: opsDays, zapier: zapier, make: make, n8n: n8n, flat: flat, text: text, workflow: workflow, pushState: pushState };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.P13 = api;
})(typeof window !== 'undefined' ? window : globalThis);
