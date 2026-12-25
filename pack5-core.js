/* Пятый пакет инструментов: расчеты без страницы. Нужны pack5.js в браузере и tests/pack5-core.js в Node. Запросов к серверу нет. */
(function (root) {
  'use strict';
  var C = {};

  /* ── доступность ── */
  /* сколько секунд простоя допускает процент за срок */
  C.budget = function (pct, sec) { return Math.max(0, (100 - pct) / 100 * sec); };
  C.chain = function (list) { return list.reduce(function (a, p) { return a * p / 100; }, 100); };
  /* 2592.4 → [0, 0, 43, 12]: дни, часы, минуты, секунды; округляем до секунды сразу, иначе выходит «60 с» */
  C.parts = function (sec) {
    var s = Math.round(sec);
    return [86400, 3600, 60, 1].map(function (d) { var n = Math.floor(s / d); s -= n * d; return n; });
  };
  C.dur = function (sec, u) {
    if (sec > 0 && sec < 1) return '< 1 ' + u[3];
    var p = C.parts(sec), out = p.map(function (n, k) { return n ? n + ' ' + u[k] : ''; }).filter(Boolean);
    return out.join(' ') || '0 ' + u[3];
  };

  /* ── IPv4 и IPv6 ── */
  var OCT = /^(0|[1-9]\d{0,2})$/;
  var v4 = function (s) {
    var p = s.split('.');
    if (p.length !== 4 || !p.every(function (x) { return OCT.test(x) && +x < 256; })) return null;
    return p.reduce(function (a, x) { return a * 256 + +x; }, 0);
  };
  C.v4 = v4;
  C.str4 = function (n) { return [24, 16, 8, 0].map(function (k) { return Math.floor(n / Math.pow(2, k)) % 256; }).join('.'); };
  var maskOf = function (p) { return Math.pow(2, 32) - Math.pow(2, 32 - p); };
  /* маска → префикс; -1 — обратная маска, -2 — единицы не подряд */
  var prefOf = function (m) {
    for (var p = 0; p <= 32; p++) if (maskOf(p) === m) return p;
    for (p = 0; p <= 32; p++) if (Math.pow(2, 32 - p) - 1 === m) return -1;
    return -2;
  };
  var K4 = [['255.255.255.255', 32, 'bcast'], ['0.0.0.0', 8, 'self'], ['10.0.0.0', 8, 'priv'], ['172.16.0.0', 12, 'priv'], ['192.168.0.0', 16, 'priv'], ['100.64.0.0', 10, 'cgnat'], ['127.0.0.0', 8, 'loop'],
    ['169.254.0.0', 16, 'link'], ['192.0.0.0', 24, 'res'], ['192.0.2.0', 24, 'doc'], ['198.51.100.0', 24, 'doc'], ['203.0.113.0', 24, 'doc'], ['198.18.0.0', 15, 'bench'], ['224.0.0.0', 4, 'multi'], ['240.0.0.0', 4, 'res']];
  var in4 = function (n, net, p) { var z = Math.pow(2, 32 - p); return Math.floor(n / z) === Math.floor(v4(net) / z); };
  /* сеть шире служебного диапазона целиком к нему не относится: mix */
  var kind4 = function (net, p) {
    var hit = K4.filter(function (k) { return k[1] <= p && in4(net, k[0], k[1]); })[0];
    if (hit) return hit[2];
    var last = net + Math.pow(2, 32 - p) - 1;
    return K4.some(function (k) { var a = v4(k[0]); return a >= net && a <= last; }) ? 'mix' : 'pub';
  };
  var B = function (x) { return BigInt(x); };
  var v6 = function (s) {
    var h;
    if (!/^[0-9a-f:.]+$/i.test(s) || s.indexOf(':') < 0) return null;
    try { h = new URL('http://[' + s + ']/').hostname.slice(1, -1); } catch (er) { return null; /* не адрес */ }
    var two = h.split('::'), a = two[0] ? two[0].split(':') : [], b = two[1] ? two[1].split(':') : [];
    while (a.length + b.length < 8) a.push('0');
    return a.concat(b).reduce(function (n, x) { return n * B(65536) + B(parseInt(x, 16)); }, B(0));
  };
  C.str6 = function (n) {
    var g = [];
    for (var i = 0; i < 8; i++) { g.unshift((n % B(65536)).toString(16)); n = n / B(65536); }
    return new URL('http://[' + g.join(':') + ']/').hostname.slice(1, -1);
  };
  var K6 = [['::1', 128, 'loop'], ['::', 128, 'self'], ['fe80::', 10, 'link'], ['fc00::', 7, 'priv'], ['2001:db8::', 32, 'doc'], ['3fff::', 20, 'doc'], ['ff00::', 8, 'multi'], ['2000::', 3, 'pub']];
  var pow2 = function (k) { return B(1) << B(k); };
  /* строка → {v, ip, p, net, last, first, end, hosts, total, mask, wild, kind} или {err} */
  C.net = function (s) {
    s = String(s || '').trim().replace(/\s*\/\s*/, '/').replace(/\s+/, '/');
    var cut = s.split('/');
    if (cut.length > 2 || !cut[0]) return { err: 'bad' };
    if (cut[0].indexOf(':') > -1) {
      var a = v6(cut[0]), q = cut.length < 2 ? 128 : /^(0|[1-9]\d{0,2})$/.test(cut[1]) ? +cut[1] : 999;
      if (a === null) return { err: 'bad' };
      if (q > 128) return { err: 'pref6' };
      var z = pow2(128 - q), n6 = a / z * z;
      var hit = K6.filter(function (k) { var w = pow2(128 - k[1]); return k[1] <= q && a / w === v6(k[0]) / w; })[0];
      return { v: 6, ip: C.str6(a), p: q, net: C.str6(n6), last: C.str6(n6 + z - B(1)), total: z, subs: q <= 64 ? pow2(64 - q) : null, kind: hit ? hit[2] : 'res' };
    }
    var ip = v4(cut[0]), p = 32;
    if (ip === null) return { err: 'bad' };
    if (cut.length > 1) {
      if (/^(0|[1-9]\d?)$/.test(cut[1])) p = +cut[1];
      else {
        var m = v4(cut[1]);
        if (m === null) return { err: 'pref' };
        p = prefOf(m);
        if (p === -1) return { err: 'wild' };
        if (p === -2) return { err: 'mask' };
      }
      if (p > 32) return { err: 'pref' };
    }
    var size = Math.pow(2, 32 - p), net = Math.floor(ip / size) * size, last = net + size - 1, small = p > 30;
    return { v: 4, ip: C.str4(ip), p: p, net: C.str4(net), last: C.str4(last), bcast: small ? '' : C.str4(last), first: C.str4(small ? net : net + 1), end: C.str4(small ? last : last - 1),
      hosts: small ? size : size - 2, total: size, mask: C.str4(maskOf(p)), wild: C.str4(size - 1), kind: kind4(net, p) };
  };
  /* наименьшая сеть, где хватит адресов: два уходят на адрес сети и широковещательный */
  C.fit = function (n) { for (var p = 30; p >= 0; p--) if (Math.pow(2, 32 - p) - 2 >= n) return p; return -1; };

  /* ── cron ── */
  var MON = 'jan feb mar apr may jun jul aug sep oct nov dec'.split(' '), DOW = 'sun mon tue wed thu fri sat'.split(' ');
  var F = [['min', 0, 59], ['hour', 0, 23], ['dom', 1, 31], ['mon', 1, 12, MON, 1], ['dow', 0, 7, DOW, 0]];
  C.DOW = DOW;
  var fieldOf = function (s, f) {
    var set = {}, num = function (x) {
      if (/^\d{1,2}$/.test(x)) return +x;
      var k = f[3] ? f[3].indexOf(x.toLowerCase()) : -1;
      return k < 0 ? NaN : k + f[4];
    };
    var ok = s.split(',').every(function (part) {
      var m = /^(\*|[a-z0-9]+(?:-[a-z0-9]+)?)(?:\/(\d{1,2}))?$/i.exec(part);
      if (!m) return false;
      var step = m[2] === undefined ? 1 : +m[2], r = m[1] === '*' ? [f[1], f[0] === 'dow' ? 6 : f[2]] : m[1].split('-').map(num);
      if (r.length === 1) { if (m[2] !== undefined) return false; r.push(r[0]); }  /* «5/10» разные программы понимают по-разному */
      if (!step || r.some(isNaN) || r[0] < f[1] || r[1] > f[2] || r[0] > r[1]) return false;
      for (var i = r[0]; i <= r[1]; i += step) set[f[0] === 'dow' ? i % 7 : i] = 1;
      return true;
    });
    return ok ? { on: set, list: Object.keys(set).map(Number).sort(function (a, b) { return a - b; }), star: s[0] === '*', all: s === '*', src: s } : null;
  };
  var ALIAS = { '@hourly': '0 * * * *', '@daily': '0 0 * * *', '@midnight': '0 0 * * *', '@weekly': '0 0 * * 0', '@monthly': '0 0 1 * *', '@yearly': '0 0 1 1 *', '@annually': '0 0 1 1 *' };
  C.cron = function (s) {
    s = String(s || '').trim().replace(/\s+/g, ' ');
    if (/^@/.test(s)) { if (/^@reboot$/i.test(s)) return { err: 'reboot' }; s = ALIAS[s.toLowerCase()] || s; }
    var p = s.split(' ');
    if (/[?#LW]/.test(p.slice(2).join(' ').replace(/[A-Z]{3}/gi, ''))) return { err: 'quartz' };
    if (p.length === 6 || p.length === 7) return { err: 'six' };
    if (p.length !== 5) return { err: 'count' };
    var o = { src: s };
    for (var i = 0; i < 5; i++) { o[F[i][0]] = fieldOf(p[i], F[i]); if (!o[F[i][0]]) return { err: 'field', at: i }; }
    /* оба поля дня ограничены и ни одно не начинается со звездочки — cron запускает по любому из них */
    o.or = !o.dom.star && !o.dow.star;
    o.both = !o.dom.all && !o.dow.all;
    return o;
  };
  C.day = function (o, y, m, d) {
    if (!o.mon.on[m]) return false;
    var a = !!o.dom.on[d], b = !!o.dow.on[new Date(Date.UTC(y, m - 1, d)).getUTCDay()];
    return o.or ? a || b : a && b;
  };
  var FMT = {};
  C.wall = function (t, tz) {
    var f = FMT[tz] || (FMT[tz] = new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' }));
    var o = {};
    f.formatToParts(new Date(t)).forEach(function (x) { o[x.type] = +x.value; });
    return Date.UTC(o.year, o.month - 1, o.day, o.hour % 24, o.minute, o.second);
  };
  /* местное время → момент; null — такого времени нет, часы перевели вперед */
  C.at = function (w, tz) {
    var t = w - (C.wall(w, tz) - w), u = w - (C.wall(t, tz) - t), c = [t, u].filter(function (x) { return C.wall(x, tz) === w; });
    return c.length ? Math.min.apply(null, c) : null;
  };
  C.next = function (o, tz, now, n) {
    var out = [], st = new Date(C.wall(now, tz)), base = Date.UTC(st.getUTCFullYear(), st.getUTCMonth(), st.getUTCDate());
    for (var k = 0; k < 3300 && out.length < n; k++) {  /* 29 февраля ждем не дольше восьми лет */
      var d = new Date(base + k * 864e5);
      if (!C.day(o, d.getUTCFullYear(), d.getUTCMonth() + 1, d.getUTCDate())) continue;
      for (var h = 0; h < o.hour.list.length && out.length < n; h++) for (var m = 0; m < o.min.list.length && out.length < n; m++) {
        var w = d.getTime() + o.hour.list[h] * 36e5 + o.min.list[m] * 6e4;
        if (w <= st.getTime()) continue;
        var t = C.at(w, tz);
        if (t !== null && t > now) out.push({ t: t, w: w });
      }
    }
    return out;
  };
  var two = function (x) { return (x < 10 ? '0' : '') + x; };
  var cap = function (x) { return x[0].toUpperCase() + x.slice(1); };
  /* systemd всегда требует оба условия дня, поэтому «или» — это две строки OnCalendar */
  C.systemd = function (o, tz) {
    var time = (o.hour.all ? '*' : o.hour.list.map(two).join(',')) + ':' + (o.min.all ? '*' : o.min.list.map(two).join(',')) + ':00' + (tz ? ' ' + tz : '');
    var mon = o.mon.all ? '*' : o.mon.list.map(two).join(','), dom = o.dom.all ? '*' : o.dom.list.map(two).join(','), dow = o.dow.list.length === 7 ? '' : o.dow.list.map(function (k) { return cap(DOW[k]); }).join(',') + ' ';
    return o.or ? ['*-' + mon + '-' + dom + ' ' + time, dow + '*-' + mon + '-* ' + time] : [dow + '*-' + mon + '-' + dom + ' ' + time];
  };
  /* Kubernetes: воскресенье только 0, а звездочкой считается лишь «*» без шага */
  C.k8s = function (o) {
    var star = function (f) { return /(^|,)\*(\/1)?(,|$)/.test(f.src); }, p = o.src.split(' ');
    if (/7/.test(o.dow.src.replace(/\/\d+/g, ''))) p[4] = o.dow.list.join(',');
    return Object.assign({}, o, { src: p.join(' '), or: !star(o.dom) && !star(o.dow) });
  };
  /* в Quartz воскресенье — 1, поэтому дни пишем именами; одно из полей дня обязано быть «?» */
  C.quartz = function (o) {
    var dow = o.dow.list.map(function (k) { return DOW[k].toUpperCase(); }).join(','), mon = o.mon.all ? '*' : o.mon.list.join(','), t = '0 ' + o.min.src + ' ' + o.hour.src + ' ';
    var byDom = t + (o.dom.all ? '*' : o.dom.list.join(',')) + ' ' + mon + ' ?', byDow = t + '? ' + mon + ' ' + dow;
    if (o.or && (o.dow.list.length === 7 || o.dom.list.length === 31)) return [t + '* ' + mon + ' ?'];  /* «или» с полным списком — каждый день */
    if (o.dow.list.length === 7) return [byDom];
    if (o.dom.list.length === 31) return [byDow];
    return o.or ? [byDom, byDow] : null;  /* «и» по двум полям Quartz не умеет */
  };

  /* строка cron словами; T — подписи на языке страницы */
  C.say = function (o, T) {
    var put = function (s, v) { return s.replace(/\{\w+\}/, v); };
    var row = function (a) { var d = a[1] - a[0]; return a.every(function (x, k) { return !k || x - a[k - 1] === d; }) ? d : 0; };
    /* 1, 2, 3 → 1–3; длинный ряд с равным шагом → 1, 3, 5 … 31 */
    var pack = function (a) { if (a.length > 4 && row(a) > 1) return a.slice(0, 3).join(', ') + ' … ' + a[a.length - 1]; var r = []; for (var i = 0; i < a.length; i++) { var j = i; while (a[j + 1] === a[j] + 1) j++; if (j - i > 1) { r.push(a[i] + '–' + a[j]); i = j; } else r.push(a[i]); } return r.join(', '); };
    var span = function (a, b) { return T.span.replace('{a}', a).replace('{b}', b); };
    var names = function (a, n, k) { return a.map(function (x) { return n[x - k]; }).join(', '); };
    var even = function (f, full) { var l = f.list, s = l[1] - l[0]; return l.length > 1 && l[0] === 0 && full % s === 0 && l.length === full / s ? s : 0; };
    var mi = o.min.list, ho = o.hour.list, ms = even(o.min, 60), hs = even(o.hour, 24), free = ho.length === 24, time, often = false;
    if (mi.length === 1 && ho.length <= 4) time = T.in_ + ' ' + ho.map(function (h) { return two(h) + ':' + two(mi[0]); }).join(', ');
    else {
      often = free || mi.length === 60 || ms > 1 || mi.length === 1 && (hs > 1 || row(ho) === 1);
      time = mi.length === 60 ? T.mins : ms > 1 ? put(T.step, ms) : mi.length === 1 && hs > 1 ? put(T.hstep, hs) + (mi[0] ? ', ' + put(T.at1, mi[0]) : '') : mi.length === 1 && free ? T.hour + (mi[0] ? ', ' + put(T.at1, mi[0]) : '') : put(T.atm, pack(mi));
      if (!free && !(mi.length === 1 && hs > 1)) {
        var line = ho.length === 1 || row(ho) === 1, h1 = two(ho[0]), h2 = two(ho[ho.length - 1]);
        if (mi.length === 1 && line) time = T.hour + ' ' + span(h1 + ':' + two(mi[0]), h2 + ':' + two(mi[0]));
        else time += ', ' + (line ? span(h1 + ':00', h2 + ':59') : put(T.hrs, pack(ho)));
      }
    }
    var dl = o.dow.list, ad = dl.length === 7, am = o.dom.list.length === 31, w = dl.join('') === '12345' ? T.wd : dl.join('') === '06' ? T.we : put(T.on, names(dl, T.d, 0)), n = put(T.dom, pack(o.dom.list));
    var low = function (x) { return /^On (?=[A-Z])/.test(x) ? 'on ' + x.slice(3) : x[0].toLowerCase() + x.slice(1); };
    var any = o.or ? ad || am : ad && am, day = any ? T.every : o.or ? n + T.or_ + low(w) : ad ? n : am ? w : n + T.and_ + low(w);
    var s = any && often ? cap(time) : day + ' ' + time;
    return s + (o.mon.list.length < 12 ? ', ' + put(T.mon, names(o.mon.list, T.m, 1)) : '');
  };

  /* ── пароли ── */
  C.SETS = { full: 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()-_=+[]{};:,.?', hand: 'abcdefghjkmnpqrstuvwxyz23456789' };
  C.bits = function (len, size) { return Math.floor(len * Math.log(size) / Math.LN2 + 1e-9); };
  /* rnd(n) отдает n случайных байт; лишний хвост отбрасываем, чтобы знаки выпадали поровну */
  C.pick = function (len, set, rnd) {
    var out = '', top = 256 - 256 % set.length;
    while (out.length < len) { var b = rnd(64); for (var i = 0; i < b.length && out.length < len; i++) if (b[i] < top) out += set[b[i] % set.length]; }
    return out;
  };

  /* слова: 16 случайных бит, лишний хвост отбрасываем */
  C.words = function (n, list, rnd) {
    var out = [], top = 65536 - 65536 % list.length;
    while (out.length < n) { var b = rnd(2), v = b[0] * 256 + b[1]; if (v < top) out.push(list[v % list.length]); }
    return out;
  };

  /* ── замеры curl ── */
  C.quant = function (a, q) { var s = a.slice().sort(function (x, y) { return x - y; }); return s[Math.max(0, Math.ceil(q * s.length) - 1)]; };
  C.median = function (a) { var s = a.slice().sort(function (x, y) { return x - y; }), h = s.length >> 1; return s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2; };
  /* строка: код dns connect appconnect starttransfer total, секунды от начала запроса → длительности этапов в мс */
  C.curl = function (text) {
    var bad = 0, rows = [];
    String(text).split(/\n/).forEach(function (l) {
      l = l.trim();
      if (!l) return;
      var p = l.replace(/,/g, '.').split(/\s+/);
      if (p.length !== 6 || !/^\d{3}$/.test(p[0]) || !p.slice(1).every(function (x) { return /^\d+(\.\d+)?$/.test(x); })) { bad++; return; }
      var v = p.slice(1).map(function (x) { return +x * 1000; }), pre = v[2] || v[1];  /* без TLS appconnect = 0 */
      if (p[0] === '000' || v[1] < v[0] || pre < v[1] || v[3] < pre || v[4] < v[3]) { bad++; return; }
      rows.push({ code: +p[0], dns: v[0], tcp: v[1] - v[0], tls: pre - v[1], srv: v[3] - pre, body: v[4] - v[3], total: v[4] });
    });
    return { rows: rows, bad: bad };
  };

  /* ── микроразметка ── */
  var arr = function (x) { return x === undefined || x === null ? [] : Array.isArray(x) ? x : [x]; };
  var has = function (o, k) { var v = o && o[k]; return !(v === undefined || v === null || v === '' || Array.isArray(v) && !v.length); };
  var bare = function (t) { return String(t).replace(/^https?:\/\/schema\.org\//, '').replace(/^schema:/, ''); };
  var LOCAL = 'LocalBusiness Restaurant Store Dentist Hotel AutoRepair BeautySalon CafeOrCoffeeShop MedicalClinic'.split(' ');
  var need = {
    Product: function (o) {
      var no = has(o, 'name') ? [] : ['name'];
      if (!has(o, 'offers') && !has(o, 'review') && !has(o, 'aggregateRating')) no.push('offers | review | aggregateRating');
      arr(o.offers).forEach(function (f) {
        var agg = arr(f['@type']).map(bare).indexOf('AggregateOffer') > -1, sp = arr(f.priceSpecification)[0];
        if (agg) { if (!has(f, 'lowPrice')) no.push('offers.lowPrice'); if (!has(f, 'priceCurrency')) no.push('offers.priceCurrency'); return; }
        if (!has(f, 'price') && !has(sp, 'price')) no.push('offers.price');
        if (!has(f, 'priceCurrency') && !has(sp, 'priceCurrency')) no.push('offers.priceCurrency');
      });
      return no;
    },
    Recipe: ['name', 'image'], Event: ['name', 'startDate', 'location'], VideoObject: ['name', 'thumbnailUrl', 'uploadDate'], LocalBusiness: ['name', 'address'],
    BreadcrumbList: function (o) {
      var li = arr(o.itemListElement), no = li.length < 2 ? ['itemListElement'] : [];
      li.forEach(function (x, i) {
        var it = x && x.item;
        if (!has(x, 'position')) no.push('itemListElement[' + i + '].position');
        if (!has(x, 'name') && !has(it, 'name')) no.push('itemListElement[' + i + '].name');
        if (!it && i < li.length - 1) no.push('itemListElement[' + i + '].item');
      });
      return no;
    },
    Article: [], Organization: [], FAQPage: ['mainEntity'], HowTo: ['name', 'step']
  };
  C.TYPES = Object.keys(need);
  /* текст → {items: [{type, no}]} или {err, msg} */
  C.schema = function (text) {
    var s = String(text || '').trim(), blocks = [], m, re = /<script\b[^>]*application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi;
    while ((m = re.exec(s))) blocks.push(m[1]);
    if (!blocks.length) { if (!s) return { err: 'none' }; if (s[0] === '<') return { err: 'html' }; blocks = [s]; }
    var items = [], fail = null, ctx = true;
    blocks.forEach(function (b) {
      var j;
      try { j = JSON.parse(b); } catch (er) { fail = fail || er.message; return; }
      arr(j).forEach(function (o) {
        if (!o || typeof o !== 'object') return;
        if (!/schema\.org/.test(JSON.stringify(o['@context'] || ''))) ctx = false;
        (has(o, '@graph') ? arr(o['@graph']) : [o]).forEach(function (x) {
          if (!x || typeof x !== 'object') return;
          var ts = arr(x['@type']).map(bare), t = ts[0] || '';
          var key = ts.some(function (q) { return LOCAL.indexOf(q) > -1; }) ? 'LocalBusiness' : /^(NewsArticle|BlogPosting)$/.test(t) ? 'Article' : t;
          var r = Object.prototype.hasOwnProperty.call(need, key) ? need[key] : null;
          items.push({ type: t, key: r ? key : '', no: !r ? [] : typeof r === 'function' ? r(x) : r.filter(function (k) { return !has(x, k); }) });
        });
      });
    });
    if (fail) return { err: 'json', msg: fail };
    return items.length ? { items: items, ctx: ctx } : { err: 'none' };
  };

  /* ── HAR ── */
  var SECRET = /(^|[-_.])(auth|authorization|key|pwd|pass|session|sid|jwt|signature|sig|code|otp|csrf|xsrf|credentials?|cookie|email|phone|tel|ticket|login|user|username|state|hash|nonce)([-_.]|$)|token|sess(ion)?_?id|passw|secret|api_?key/i;
  var secret = function (n) { return SECRET.test(String(n).replace(/([a-z0-9])([A-Z])/g, '$1-$2').replace(/([A-Z]+)([A-Z][a-z])/g, '$1-$2')); };
  C.secret = secret;
  var CUT = 'REDACTED';
  /* длинная случайная строка: похожа на ключ, даже если имя ничего не говорит */
  var random = function (v) { return /^[\w+\/=~-]{24,}$/.test(v) && /\d/.test(v) && /[a-z]/i.test(v); };
  var open = function (v) { try { return decodeURIComponent(v); } catch (er) { return v; /* битая кодировка: берем как есть */ } };
  /* адрес внутри любой строки: прячем логин, ключи JWT, случайные куски пути и значения подозрительных параметров */
  var cleanUrl = function (s, hit) {
    return s.replace(/\beyJ[\w-]{5,}\.[\w-]{5,}(\.[\w-]*)?/g, function () { hit('auth'); return CUT; })
      .replace(/\b((?:https?|wss?):\/\/)[^\/\s?#@"']+@/gi, function (m, a) { hit('url'); return a; })
      .replace(/\b(?:https?|wss?):\/\/[^\s?#"']+/gi, function (m) { return m.replace(/\/([\w-]{24,})(?=\/|$)/g, function (x, v) { if (!random(v)) return x; hit('url'); return '/' + CUT; }); })
      .replace(/([?&#;])([^=&#;\s"'?]+)=([^&#;\s"']+)/g, function (m, a, k, v) {
        if (v === CUT) return m;
        var p = open(v);
        if (secret(open(k)) || random(p) || /[^\s@]@[^\s@]+\.[^\s@]/.test(p)) { hit('url'); return a + k + '=' + CUT; }
        if (p === v || !/[=\/]/.test(p)) return m;
        var q = cleanUrl(p, hit);  /* адрес, спрятанный внутри параметра */
        return q === p ? m : a + k + '=' + encodeURIComponent(q);
      });
  };
  /* для письма: без параметров совсем */
  var brief = function (u) { return cleanUrl(String(u).split(/[?#]/)[0], function () {}).slice(0, 160); };
  C.cleanUrl = cleanUrl;
  C.har = function (text) {
    var j;
    try { j = JSON.parse(String(text).replace(/^\uFEFF/, '')); } catch (er) { return { err: 'json' }; }
    if (!j || !j.log || !Array.isArray(j.log.entries)) return { err: 'har' };
    if (!j.log.entries.length) return { err: 'empty' };
    var found = { cookie: 0, auth: 0, url: 0, body: 0, resp: 0 }, bump = function (k) { found[k]++; };
    var walk = function (o) {
      if (typeof o === 'string') return cleanUrl(o, bump);
      if (Array.isArray(o)) return o.map(walk);
      if (!o || typeof o !== 'object') return o;
      var r = {};
      Object.keys(o).forEach(function (k) {
        var v = o[k];
        if (k === 'cookies' && Array.isArray(v)) { found.cookie += v.length; r[k] = []; return; }
        if ((k === 'headers' || k === 'queryString') && Array.isArray(v)) {
          r[k] = v.map(function (h) {
            if (!h || typeof h !== 'object' || !h.value || h.value === CUT) return walk(h);
            var odd = random(open(h.value)) && (k === 'queryString' || /^x-/i.test(h.name));
            var ck = /^(set-)?cookie$/i.test(h.name);
            if (!ck && !odd && !secret(h.name)) return walk(h);
            if (k === 'headers' && !ck) bump('auth');
            /* те же cookie обычно лежат и в соседнем списке: считаем один раз */
            if (k === 'headers' && ck && !(Array.isArray(o.cookies) && o.cookies.length)) bump('cookie');
            return Object.assign({}, h, { value: CUT });
          });
          return;
        }
        if (k === 'postData' && v) { if (v.text || v.params && v.params.length) bump('body'); r[k] = { mimeType: v.mimeType || '', text: '' }; return; }
        if (k === 'content' && v && typeof v === 'object') { if (v.text) bump('resp'); r[k] = Object.assign({}, v); delete r[k].text; delete r[k].encoding; return; }
        if (k === '_webSocketMessages') { if (v && v.length) bump('body'); return; }
        Object.defineProperty(r, k, { value: walk(v), enumerable: true, writable: true, configurable: true });
      });
      return r;
    };
    var clean = walk(j), es = j.log.entries.filter(function (e) { return e && e.request && e.response && typeof e.request.url === 'string'; });
    if (!es.length) return { err: 'har' };
    var host = function (u) { try { return new URL(u).hostname; } catch (er) { return ''; /* data: и пустые */ } };
    var site = function (h) { return h.split('.').slice(-2).join('.'); };
    var doc = es[0], own = site(host(doc.request.url)), size = 0, known = 0, bad = [], ext = {}, slow = null;
    es.forEach(function (e) {
      var s = e.response, n = typeof s._transferSize === 'number' && s._transferSize >= 0 ? s._transferSize : s.bodySize >= 0 && s.headersSize >= 0 ? s.bodySize + s.headersSize : -1, h = host(e.request.url);
      if (n >= 0) { size += n; known++; }
      if (!s.status || s.status >= 400) bad.push({ url: brief(e.request.url), status: s.status || 0 });
      if (h && site(h) !== own) ext[h] = (ext[h] || 0) + 1;
      if (!slow || e.time > slow.time) slow = e;
    });
    var t = slow.timings || {}, pos = function (x) { return x > 0 ? x : 0; };
    /* ssl входит в connect: второй раз не прибавляем */
    var ph = { queue: pos(t.blocked), net: pos(t.dns) + pos(t.connect), srv: pos(t.send) + pos(t.wait), body: pos(t.receive) };
    return { n: es.length, host: host(doc.request.url), size: known ? size : -1, part: known < es.length, bad: bad, ext: Object.keys(ext).sort(function (a, b) { return ext[b] - ext[a]; }), extN: Object.keys(ext).reduce(function (a, k) { return a + ext[k]; }, 0),
      slow: { url: brief(slow.request.url), ms: Math.round(slow.time) || 0, ph: ph, top: Object.keys(ph).sort(function (a, b) { return ph[b] - ph[a]; })[0] }, found: found, clean: clean };
  };

  if (typeof module === 'object' && module.exports) module.exports = C; else root.P5 = C;
})(typeof window === 'object' ? window : this);
