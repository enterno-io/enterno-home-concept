/* Одиннадцатая волна: расчеты без DOM. */
(function (root) {
  'use strict';
  /* доход партнера: 30% с оплаты, срок 12 месяцев идет с регистрации клиента */
  function partner(price, clients, delay) {
    var one = Math.floor(price * 30 + 1e-6) / 100, months = Math.max(0, 12 - delay);
    return { one: one, month: Math.round(one * clients * 100) / 100, months: months, total: Math.round(one * clients * months * 100) / 100 };
  }
  /* целое из поля: пусто и мусор = 0 */
  function int(v, max) { var n = parseInt(String(v).replace(/\s/g, ''), 10); return isNaN(n) || n < 0 ? 0 : Math.min(n, max); }
  /* рефералы: не больше 12 наград за 365 дней */
  function referral(n) { var k = Math.min(n, 12); return { count: k, days: k * 30, over: n - k }; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function textW(s) { var w = 0; for (var i = 0; i < s.length; i++) w += /[ilj.,:;'|!]/.test(s[i]) ? 4 : /[mwMWшщжмюШЩЖМЮ@%]/.test(s[i]) ? 10.5 : /[A-ZА-Я]/.test(s[i]) ? 8 : 7; return Math.round(w) + 12; }
  /* бейдж как у api/badge-domain.php: слева подпись, справа значение */
  function badge(label, value, color, square) {
    var a = textW(label), b = textW(value), w = a + b, r = square ? 0 : 3;
    return '<svg xmlns="http://www.w3.org/2000/svg" width="' + w * 1.6 + '" height="32" viewBox="0 0 ' + w + ' 20" aria-hidden="true"><clipPath id="bc' + w + r + '"><rect width="' + w + '" height="20" rx="' + r + '"/></clipPath><g clip-path="url(#bc' + w + r + ')"><rect width="' + a + '" height="20" fill="#555"/><rect x="' + a + '" width="' + b + '" height="20" fill="' + esc(color) + '"/></g><g fill="#fff" text-anchor="middle" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11"><text x="' + a / 2 + '" y="14">' + esc(label) + '</text><text x="' + (a + b / 2) + '" y="14">' + esc(value) + '</text></g></svg>';
  }
  function badgeCode(host, type, style, alt) {
    var img = 'https://enterno.io/api/badge-domain.php?domain=' + encodeURIComponent(host) + '&type=' + type + (style === 'flat' ? '' : '&style=' + style), to = 'https://enterno.io/badges';
    return { url: img, md: '[![' + alt + '](' + img + ')](' + to + ')', html: '<a href="' + to + '" rel="nofollow"><img src="' + esc(img) + '" alt="' + esc(alt) + '" height="20"></a>', bb: '[url=' + to + '][img]' + img + '[/img][/url]' };
  }
  var api = { partner: partner, int: int, referral: referral, badge: badge, badgeCode: badgeCode, esc: esc };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.P11 = api;
})(typeof window !== 'undefined' ? window : this);
