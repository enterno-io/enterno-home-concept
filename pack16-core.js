/* Шестнадцатый пакет: причина по картине ответов из 8 городов. Без страницы и запросов к серверу. Проверка: node tests/pack16-core.js */
(function (root) {
  'use strict';
  var C = {}, CITY = C.CITY = ['msk', 'fra', 'dxb', 'nyc', 'tyo', 'syd', 'sao', 'sin'];
  /* при равном числе ошибок вперед идет та, по которой причина яснее */
  var ORDER = ['dns', 'tls', 's5', 's403', 'time'];
  var ALL = { dns: 'dnsall', tls: 'tlsall', s5: 'app', s403: 'bots', time: 'down' }, PART = { dns: 'dnspart', tls: 'tlspart', s5: 'edge', s403: 'geo', time: 'route' };

  /* states: { msk: 'ok' | 's403' | 's5' | 'time' | 'dns' | 'tls', … } → { id, also, groups } */
  C.cause = function (states) {
    var by = {}, bad = CITY.filter(function (c) { return states[c] !== 'ok'; });
    CITY.forEach(function (c) { (by[states[c]] = by[states[c]] || []).push(c); });
    var kinds = ORDER.filter(function (k) { return by[k]; }).sort(function (a, b) { return by[b].length - by[a].length || ORDER.indexOf(a) - ORDER.indexOf(b); });
    var k = kinds[0], id, one = kinds.length === 1;
    if (!bad.length) id = 'mine';
    else if (bad.length === CITY.length) id = one ? ALL[k] : 'mixed';
    else if (bad.length === 1 && bad[0] === 'msk' && k === 's403') id = 'ru403';
    else if (bad.length === 1 && bad[0] === 'msk' && k === 'time') id = 'runet';
    else if (bad.length === 1 && bad[0] === 'msk' && (k === 'dns' || k === 'tls')) id = 'ruodd';
    else if (one && by.ok.length === 1 && by.ok[0] === 'msk' && k === 's403') id = 'abroad403';
    else if (one && by.ok.length === 1 && by.ok[0] === 'msk' && k === 'time') id = 'abroad';
    else if (bad.length === 1 && k === 'time') id = 'single';
    else id = PART[k];
    return { id: id, also: kinds.length > 1, groups: (by.ok ? ['ok'] : []).concat(kinds).map(function (x) { return [x, by[x]]; }) };
  };

  /* готовые картины для кнопок над списком */
  C.PRESET = { geo: { sao: 's403', sin: 's403' }, ru: { msk: 'time' }, all: CITY.reduce(function (o, c) { o[c] = 'time'; return o; }, {}), me: {} };

  /* имя сайта для команд: только буквы, цифры, точка и дефис, кириллица уходит в punycode */
  C.host = function (v) {
    v = String(v || '').trim().replace(/^[a-z]+:\/\//i, '').split(/[\/?#]/)[0];
    if (!/^[^\s@:]+\.[^\s@:]{2,}(:\d+)?$/.test(v)) return '';
    try { v = new URL('https://' + v).hostname.replace(/\.$/, ''); } catch (er) { return ''; /* не адрес */ }
    return v.length <= 253 && /^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+(xn--[a-z0-9-]+|[a-z]{2,})$/.test(v) ? v : '';
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = C; else root.P16 = C;
})(this);
