/* Десятая волна: расчеты без DOM. Подбор тарифа, время до тревоги, смена тарифа, проверка адреса вебхука Slack. */
(function (root) {
  'use strict';
  var INF = 1e9;
  function lim(v) { return v === '∞' ? INF : v === true ? INF : v === false ? 0 : v; }

  /* plans: [{k, mon, intv, reg, team, hist, has:{...}}] по возрастанию. need: {mon, intv, team, flags:[...]} */
  function pickPlan(plans, need) {
    for (var i = 0; i < plans.length; i++) {
      var miss = misses(plans[i], need);
      if (!miss.length) return { i: i, why: i ? misses(plans[i - 1], need) : [] };
    }
    return { i: plans.length - 1, why: misses(plans[plans.length - 2], need) };
  }
  function misses(p, need) {
    var m = [];
    if (lim(p.mon) < need.mon) m.push('mon');
    if (p.intv > need.intv) m.push('intv');
    /* владелец тоже занимает место в команде */
    if (need.team > 0 && lim(p.team) < need.team + 1) m.push('team');
    (need.flags || []).forEach(function (f) { if (!p.has[f]) m.push(f); });
    return m;
  }

  /* Сбой открывается после n неудачных проверок подряд. Лучший случай: сбой прямо перед проверкой, худший: сразу после нее. */
  function alertTime(intv, n) { return { min: (n - 1) * intv, max: n * intv }; }

  function addMonths(d, n) {
    var r = new Date(d.getTime()), day = r.getDate();
    r.setDate(1); r.setMonth(r.getMonth() + n);
    r.setDate(Math.min(day, new Date(r.getFullYear(), r.getMonth() + 1, 0).getDate()));
    return r;
  }
  /* o: {from, to, rankFrom, rankTo, left, trial, bonus, months, now}. Правила: upgrade.php (27.12.2026) */
  function change(o) {
    var end = addMonths(o.now, o.months), left = Math.max(0, o.left || 0);
    if (o.rankTo < o.rankFrom) return { kind: 'down' };
    var keep = left > 0 && (o.trial ? o.to === o.bonus : o.to === o.from);
    if (keep) { end = new Date(end.getTime()); end.setDate(end.getDate() + left); }
    return { kind: o.trial ? 'trial' : o.to === o.from ? 'renew' : left ? 'up' : 'new', end: end, keep: keep ? left : 0, lost: keep ? 0 : left };
  }

  function slackUrl(v) {
    v = String(v || '').trim();
    if (!v) return 'empty';
    var u; try { u = new URL(v); } catch (e) { return 'url'; }
    if (u.protocol !== 'https:') return 'https';
    /* сверяем саму строку, а не разобранный адрес: разбор прячет порт :443, пустой логин и большие буквы */
    if (!/^https:\/\/hooks\.slack\.com\//.test(v)) return u.hostname === 'hooks.slack.com' && !u.port && !u.username && /^https:\/\/hooks\.slack\.com$/.test(v) ? 'path' : 'host';
    return /^https:\/\/hooks\.slack\.com\/(services|workflows|triggers)\/[\w-]+(\/[\w-]+)*$/.test(v) ? 'ok' : 'path';
  }
  function email(v) { v = String(v || '').trim(); return /^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$/.test(v) ? v : ''; }
  function host(v) {
    v = String(v || '').trim().replace(/^https?:\/\//i, '').split(/[/?#]/)[0].toLowerCase();
    return /^[a-zа-яё0-9-]+(\.[a-zа-яё0-9-]+)+$/i.test(v) && v.length < 254 ? v : '';
  }
  var api = { pickPlan: pickPlan, misses: misses, alertTime: alertTime, addMonths: addMonths, change: change, slackUrl: slackUrl, email: email, host: host };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.P10 = api;
})(typeof window !== 'undefined' ? window : this);
