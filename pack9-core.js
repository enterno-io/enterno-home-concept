/* Девятый пакет инструментов: расчеты без страницы. Проверка в Node: node tests/pack9-core.js. Запросов к серверу нет. */
(function (root) {
  'use strict';
  var C = {}, low = function (s) { return String(s).toLowerCase(); };
  var ENT = { amp: '&', quot: '"', apos: "'", lt: '<', gt: '>', nbsp: ' ', laquo: '«', raquo: '»', mdash: '—', ndash: '–' };
  var dec = C.dec = function (s) {
    return String(s).replace(/&(#x[0-9a-f]{1,6}|#\d{1,7}|[a-z]{2,8});/gi, function (m, k) {
      if (k[0] !== '#') return low(k) in ENT ? ENT[low(k)] : m;
      var n = /^#x/i.test(k) ? parseInt(k.slice(2), 16) : +k.slice(1); return n > 0 && n < 0x110000 && !(n >= 0xD800 && n < 0xE000) ? String.fromCodePoint(n) : m;
    });
  };
  var clean = function (s) { return dec(s).replace(/\s+/g, ' ').trim(); };

  /* ── разбор HTML: теги с атрибутами в любом порядке, JSON-LD, видимый текст. Один проход, без тяжелых выражений ── */
  C.scan = function (html) {
    var s = String(html), l = low(s), i = 0, n = s.length, tags = [], ld = [], text = [], quotes = l.length === s.length;
    if (!quotes) l = s.replace(/[A-Z]/g, function (c) { return c.toLowerCase(); }); quotes = true;
    while (i < n) {
      var a = s.indexOf('<', i); if (a < 0) { text.push(s.slice(i)); break; }
      if (a > i) text.push(s.slice(i, a));
      if (s.substr(a, 4) === '<!--') { var z = s.indexOf('-->', a + 4); i = z < 0 ? n : z + 3; continue; }
      if (!/[a-z\/!?]/.test(l[a + 1] || '')) { text.push('<'); i = a + 1; continue; }
      var j = a + 1, q = '';
      if (quotes) { while (j < n) { var c = s[j]; if (q) { if (c === q) q = ''; } else if ((c === '"' || c === "'") && /[=\s]/.test(s[j - 1])) q = c; else if (c === '>') break; j++; } if (j >= n) quotes = false; }
      if (!quotes) { j = s.indexOf('>', a); if (j < 0) break; }
      var body = s.slice(a + 1, j), m = /^(\/?)([a-z][a-z0-9:-]*)/i.exec(body); i = j + 1; if (!m) continue;
      var name = low(m[2]); if (m[1]) { tags.push({ n: name, end: true, at: a, to: i }); if (/^(p|div|li|h\d|td|br|section|tr)$/.test(name)) text.push(' '); continue; }
      var at = {}, re = /([^\s=\/"'<>]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s"'>]+))?/g, x, rest = body.slice(m[0].length);
      while ((x = re.exec(rest))) { var k = low(x[1]); if (!(k in at)) at[k] = x[2] === undefined ? '' : dec(/^["']/.test(x[2]) ? x[2].slice(1, -1) : x[2]); }
      tags.push({ n: name, a: at, at: a, to: i });
      if (/^(script|style|template|noscript|title|textarea)$/.test(name)) {
        var e = l.indexOf('</' + name, i), inner = s.slice(i, e < 0 ? n : e);
        if (name === 'script' && /^application\/ld\+json/i.test((at.type || '').trim())) ld.push(inner);
        tags[tags.length - 1].t = inner; i = e < 0 ? n : e;
      }
    }
    return { tags: tags, ld: ld, text: clean(text.join(' ')), html: s };
  };
  var inner = function (d, k) { var g = d.tags[k], j, dep = 1; if (g.t !== undefined) return clean(g.t); for (j = k + 1; j < d.tags.length && j < k + 400; j++) { if (d.tags[j].n !== g.n) continue; dep += d.tags[j].end ? -1 : 1; if (!dep) break; } var raw = d.html.slice(g.to, j < d.tags.length ? d.tags[j].at : Math.min(d.html.length, g.to + 2000)); return clean(raw.slice(0, 4000).replace(/<[^<>]*>/g, ' ')); };
  C.isHtml = function (s) { return /<[a-z!][^<>]{0,2000}>/i.test(s); };

  /* ── страница до и после выкладки. Правила и пороги: src/platform/rules/seo_guard.php ── */
  C.page = function (html) {
    var d = C.scan(html), h1s = 0, o = { title: '', desc: '', h1: '', canonical: '', robots: '', hreflang: 0, schema: false, links: 0, text: d.text.length, noindex: false }, bots = [];
    d.tags.forEach(function (g, k) {
      if (g.end) return; var a = g.a, rel = low(a.rel || '').split(/\s+/);
      if (g.n === 'title' && !o.title) o.title = clean(g.t || '').slice(0, 300);
      if (g.n === 'h1' && !o.h1 && h1s++ < 5) o.h1 = inner(d, k).slice(0, 300);
      if (g.n === 'meta') { var nm = low(a.name || a.property || ''); if (nm === 'description' && !o.desc) o.desc = clean(a.content || '').slice(0, 500); if (/^(robots|googlebot|yandex)$/.test(nm)) bots.push([nm, low(a.content || '').replace(/\s+/g, '')]); }
      if (g.n === 'link' && rel.indexOf('canonical') >= 0 && !o.canonical) o.canonical = (a.href || '').trim();
      if (g.n === 'link' && rel.indexOf('alternate') >= 0 && a.hreflang) o.hreflang++;
      if ('itemscope' in a) o.schema = true;
    });
    if (d.ld.length) o.schema = true; o.robots = bots.map(function (b) { return b[0] + ': ' + b[1]; }).join('; '); o.noindex = bots.some(function (b) { return /(^|,)(noindex|none)(,|$)/.test(b[1]); });
    var host = (/^https?:\/\/([^\/?#]+)/i.exec(o.canonical) || [])[1];
    d.tags.forEach(function (g) { if (g.end || g.n !== 'a' || !g.a.href) return; var h = g.a.href.trim(), ab = /^(?:https?:)?\/\/([^\/?#]+)/i.exec(h); if (ab ? host && low(ab[1]) === low(host) : !/^([a-z][a-z0-9+.-]*:|#)/i.test(h)) o.links++; });
    return o;
  };
  C.release = function (was, now, code) {
    var A = C.page(was), B = C.page(now), out = [], add = function (lvl, k, a, b) { out.push({ lvl: lvl, k: k, a: a, b: b }); };
    if (code >= 400) add('bad', 'status', 200, code); else if (code !== 200) add('warn', 'status', 200, code);
    if (code === 200) {
      if (!A.noindex && B.noindex) add('bad', 'noindex', A.robots, B.robots); else if (A.robots !== B.robots) add('warn', 'robots', A.robots, B.robots);
      ['canonical', 'h1'].forEach(function (k) { if (A[k] !== B[k]) add('warn', k, A[k], B[k]); });
      if (A.schema && !B.schema) add('warn', 'schema', '', ''); if (A.hreflang && !B.hreflang) add('warn', 'hreflang', A.hreflang, 0);
      ['links', 'text'].forEach(function (k) { if (!A[k]) return; var d = (A[k] - B[k]) / A[k]; if (d >= .2) add(d >= .5 ? 'warn' : 'info', k, A[k], B[k]); });
      ['title', 'desc'].forEach(function (k) { if (A[k] !== B[k]) add('info', k, A[k], B[k]); });
    }
    var W = { bad: 0, warn: 1, info: 2 }; out.sort(function (a, b) { return W[a.lvl] - W[b.lvl]; });
    var has = function (l) { return out.some(function (x) { return x.lvl === l; }); };
    return { list: out, verdict: has('bad') ? 'BLOCK' : has('warn') ? 'WARN' : 'PASS', exit: has('bad') ? 3 : has('warn') ? 2 : 0, was: A, now: B };
  };

  /* ── цены: crParseAmount из src/platform/rules/competitor_radar.php ── */
  C.amount = function (v) {
    var s = String(v).replace(/[^\d.,-]/g, '').replace(/[.,]+$/, ''); if (!/\d/.test(s) || s[0] === '-') return null; s = s.replace(/-/g, '');
    var m = /[.,](\d{1,2})$/.exec(s), whole = (m ? s.slice(0, -m[0].length) : s).replace(/[.,]/g, ''), n = +(whole || '0') + (m ? +m[1] / Math.pow(10, m[1].length) : 0); return isFinite(n) ? n : null;
  };
  C.json = function (list) { var out = [], bad = 0; list.forEach(function (x) { try { out.push(JSON.parse(x.replace(/^\s*(?:<!--|\/\*<!\[CDATA\[\*\/)|(?:-->|\/\*\]\]>\*\/)\s*$/g, ''))); } catch (e) { bad++; } }); return { ok: out, bad: bad }; };
  var type = function (o) { return [].concat(o['@type'] || []).map(function (x) { return low(x).replace(/^.*[\/#:]/, ''); }); };
  var walk = function (v, fn, up, dep) { if (!v || typeof v !== 'object' || dep > 40) return; if (Array.isArray(v)) { v.forEach(function (x) { walk(x, fn, up, dep + 1); }); return; } if (fn(v, up) === false) return; var nm = typeof v.name === 'string' ? v.name : up; Object.keys(v).forEach(function (k) { walk(v[k], fn, nm, dep + 1); }); };
  var CUR = [[/₽|руб|\bр\.?(?![\p{L}])|\brub\b/iu, 'RUB'], [/\$|\busd\b/i, 'USD'], [/€|\beur\b/i, 'EUR'], [/₸|\bkzt\b/i, 'KZT']];
  C.offers = function (src) {
    var o = { list: [], title: '', h1: '', desc: '', html: C.isHtml(src), bad: 0, code: 200 }, seen = {};
    var add = function (name, price, cur, from) { var n = C.amount(price), nm = clean(name || '').slice(0, 120), key = low(nm) + '|' + n; if (n === null || seen[key]) return; seen[key] = 1; if (o.list.length < 200) o.list.push({ name: nm, price: n, cur: String(cur || '').toUpperCase().slice(0, 3), from: from }); };
    if (!o.html) {
      String(src).split('\n').slice(0, 2000).forEach(function (l) {
        l = l.trim().replace(/\t+| {2,}/g, ' | ').replace(/\s+/g, ' ').slice(0, 300); if (!l) return; var re = /\d[\d .,]*/g, m, hit = null; while ((m = re.exec(l))) { var tail = l.slice(m.index + m[0].trimEnd().length, m.index + m[0].length + 6), head = l.slice(Math.max(0, m.index - 2), m.index); if (/^\s*(₽|руб|р\.|р(?![\p{L}])|\$|€|₸|rub|usd|eur|kzt)/iu.test(tail) || /[$€₽₸]\s?$/.test(head)) { hit = m; break; } if (m.index && m.index + m[0].length === l.length && (/(?:[|;:—–]|\s-)\s?$/.test(l.slice(0, m.index)) && !/\+\d|\bтел|(?:^|\s)тел|phone/i.test(l) || !/%|\+\d|тел\.|телефон|phone/i.test(l) && !/-$/.test(l.slice(0, m.index)) && !/^\d{1,2}\.\d{1,2}(?:\.\d+)?$/.test(m[0].trim()))) hit = m; }
        if (!hit) { o.bad++; return; } var c = CUR.filter(function (x) { return x[0].test(l); })[0]; add(l.slice(0, hit.index).replace(/[\s:;,—–$€₽₸|-]+$/, '') || '', hit[0], c ? c[1] : '', 'text');
      });
      return o;
    }
    var d = C.scan(src), P = C.page(src), J = C.json(d.ld), micro; o.title = P.title; o.h1 = P.h1; o.desc = P.desc; o.bad = J.bad;
    walk(J.ok, function (v, up) { var t = type(v); if (t.indexOf('offer') >= 0 || t.indexOf('aggregateoffer') >= 0) { var sp = [].concat(v.priceSpecification || [])[0] || {}, pr = [v.price, v.lowPrice, sp.price].filter(function (x) { return x !== undefined && x !== null && x !== ''; })[0]; add(typeof v.name === 'string' ? v.name : up, pr === undefined ? '' : pr, v.priceCurrency || sp.priceCurrency, 'jsonld'); } }, '', 0);
    if (!o.list.length) { micro = C.micro(d); micro.forEach(function (x) { if (x.price) add(x.name, x.price, x.priceCurrency, 'microdata'); }); }
    if (!o.list.length) { var mt = {}; d.tags.forEach(function (g) { if (!g.end && g.n === 'meta') mt[low(g.a.property || g.a.name || '')] = g.a.content; }); add(P.h1 || P.title, mt['product:price:amount'] || mt['og:price:amount'] || '', mt['product:price:currency'] || mt['og:price:currency'], 'meta'); }
    return o;
  };
  C.moves = function (was, now) {
    var A = C.offers(was), B = C.offers(now), out = [], used = [], by = function (a) { var m = {}; a.forEach(function (x) { var k = low(x.name) || '(без имени)'; (m[k] = m[k] || []).push(x); }); return m; }, a = by(A.list), b = by(B.list);
    if (A.list.length && B.list.length) Object.keys(a).forEach(function (k) {
      used.push(k); if (!b[k]) { a[k].forEach(function (x) { out.push({ k: 'gone', n: x.name, a: x }); }); return; }
      if (a[k].length > 1 || b[k].length > 1) { var set = function (z) { return z.map(function (x) { return x.price + x.cur; }).sort().join(); }; if (set(a[k]) !== set(b[k])) out.push({ k: 'mix', n: a[k][0].name, a: a[k][0], b: b[k][0], c: [a[k].length, b[k].length] }); return; }
      var x = a[k][0], y = b[k][0], dp = y.price - x.price; if (x.cur && y.cur && x.cur !== y.cur) out.push({ k: 'cur', n: x.name, a: x, b: y }); else if (Math.abs(dp) >= .005) out.push({ k: dp > 0 ? 'up' : 'down', n: x.name, a: x, b: y, pc: x.price ? dp / x.price * 100 : null });
    });
    if (A.list.length && B.list.length) Object.keys(b).forEach(function (k) { if (used.indexOf(k) < 0) b[k].forEach(function (x) { out.push({ k: 'new', n: x.name, b: x }); }); });
    if (A.html && B.html) ['title', 'h1', 'desc'].forEach(function (k) { if (A[k] !== B[k]) out.push({ k: k, n: '', a: A[k], b: B[k] }); });
    return { list: out, was: A, now: B, same: A.list.length && B.list.length ? Object.keys(a).filter(function (k) { return b[k]; }).length : 0 };
  };

  /* ── балл клиента: веса src/platform/rules/agency_leads.php ── */
  C.LEAD = { https: [18, 4, 'sec'], head: [7, 2, 'sec'], title: [10, 3, 'seo'], desc: [7, 2, 'seo'], h1: [6, 2, 'seo'], schema: [5, 1, 'seo'], view: [11, 3, 'dev'], slow: [8, 2, 'fast'], heavy: [4, 1, 'fast'], ssl: [16, 4, 'sec'], mixed: [10, 3, 'sec'], links: [8, 2, 'dev'], policy: [8, 2, 'law'], form: [10, 2, 'law'] };
  C.lead = function (on, alive) {
    var opp = Math.min(100, on.reduce(function (s, k) { return s + C.LEAD[k][0]; }, 0)), t = on.indexOf('title') < 0 ? .1 : 0, v = alive === 'down' ? 0 : alive === 'stub' ? .1 : alive === 'info' ? .7 + t : .9 + t, sc = Math.round(opp * v), sv = {};
    on.forEach(function (k) { var x = C.LEAD[k]; sv[x[2]] = (sv[x[2]] || 0) + x[0]; });
    return { opp: opp, v: v, score: sc, lvl: sc >= 70 ? 'hot' : sc >= 40 ? 'warm' : sc ? 'cold' : 'none', top: on.slice().sort(function (a, b) { var x = C.LEAD[a], y = C.LEAD[b]; return y[1] * y[0] - x[1] * x[0] || y[0] - x[0] || (a < b ? -1 : 1); }).slice(0, 5), serv: Object.keys(sv).sort(function (a, b) { return sv[b] - sv[a]; }) };
  };

  /* ── похожие домены: приемы из bpVariants, порядок свой: по одному из каждой группы ── */
  var ZONES = ['ru', 'com', 'рф', 'net', 'org', 'su', 'online', 'store', 'shop', 'site', 'io', 'co', 'info', 'top', 'xyz', 'biz'];
  var TWO = /^(co|com|org|net|gov|edu|ac|msk|spb)\.[a-z]{2}$/;
  var LOOK = { a: ['а', '4'], b: ['6', 'd'], c: ['с'], e: ['е', '3'], g: ['9', 'q'], h: ['n'], i: ['1', 'l'], l: ['1', 'i'], m: ['rn'], n: ['m', 'h'], o: ['0', 'о'], p: ['р'], q: ['g'], s: ['5'], u: ['v'], v: ['u'], w: ['vv'], x: ['х'], y: ['у', 'v'], z: ['2'] };
  var LOOKRU = { о: ['0', 'o'], з: ['3'], а: ['a'], е: ['e'], с: ['c'], р: ['p'], у: ['y'], х: ['x'], и: ['й'], й: ['и'], ш: ['щ'], щ: ['ш'], ь: ['ъ'], б: ['6'] };
  var NEAR = { q: 'wa', w: 'qes', e: 'wrd', r: 'etf', t: 'ryg', y: 'tuh', u: 'yij', i: 'uok', o: 'ipl', p: 'o', a: 'qsz', s: 'awdx', d: 'sefc', f: 'drgv', g: 'fthb', h: 'gyjn', j: 'hukm', k: 'jil', l: 'kop', z: 'asx', x: 'zsdc', c: 'xdfv', v: 'cfgb', b: 'vghn', n: 'bhjm', m: 'njk' };
  var ADD = ['login', 'pay', 'support', 'account', 'secure', 'shop', 'my', 'www', 'auth'];
  var TR = [['shch', 'щ'], ['sch', 'щ'], ['zh', 'ж'], ['kh', 'х'], ['ts', 'ц'], ['ch', 'ч'], ['sh', 'ш'], ['yu', 'ю'], ['ju', 'ю'], ['ya', 'я'], ['ja', 'я'], ['yo', 'е'], ['a', 'а'], ['b', 'б'], ['v', 'в'], ['w', 'в'], ['g', 'г'], ['d', 'д'], ['e', 'е'], ['z', 'з'], ['i', 'и'], ['y', 'й'], ['j', 'й'], ['k', 'к'], ['c', 'к'], ['q', 'к'], ['l', 'л'], ['m', 'м'], ['n', 'н'], ['o', 'о'], ['p', 'п'], ['r', 'р'], ['s', 'с'], ['t', 'т'], ['u', 'у'], ['f', 'ф'], ['h', 'х'], ['x', 'кс']];
  C.rus = function (s) { var out = '', i = 0; while (i < s.length) { var hit = TR.filter(function (t) { return s.substr(i, t[0].length) === t[0]; })[0]; out += hit ? hit[1] : s[i]; i += hit ? hit[0].length : 1; } return out; };
  /* имя сайта для готового скрипта: только безопасные знаки, иначе пусто. Canonical приходит из чужого кода, в команду он попадать как есть не должен */
  C.host = function (url) { var m = /^https?:\/\/([^\/?#\s]+)/i.exec(String(url)), h = m ? low(C.puny(low(m[1]).replace(/:\d{1,5}$/, ''))) : ''; return h.length < 254 && /^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$/.test(h) ? h : ''; };
  C.puny = function (d) { if (/^[\x00-\x7f]+$/.test(d)) return d; try { return new URL('http://' + d).hostname; } catch (e) { return ''; } };
  C.brand = function (v) {
    var h = low(v).trim().replace(/^[a-z][a-z0-9+.-]*:\/\//, '').replace(/^[^\/@]*@/, '').replace(/[\/:?#\s].*$/, '').replace(/^www\./, '').replace(/\.$/, '').replace(/ё/g, 'е'); if (/^xn--|\.xn--/.test(h)) return { err: 'puny' };
    var p = h.split('.'); if (h.length > 253 || p.length < 2 || p.some(function (x) { return !/^[a-zа-я0-9]([a-zа-я0-9-]{0,61}[a-zа-я0-9])?$/.test(x); }) || /^\d+$/.test(p[p.length - 1]) || p[p.length - 1].length < 2) return { err: 'bad' };
    var suf = p.slice(-2).join('.'), k = p.length > 2 && TWO.test(suf) ? 2 : 1; return { label: p[p.length - k - 1], zone: p.slice(-k).join('.'), sub: p.length > k + 1 };
  };
  C.twins = function (v, max) {
    var b = C.brand(v); if (b.err) return b; var L = b.label, z = b.zone, cyr = /[а-я]/.test(L), g = { zone: [], look: [], affix: [], typo: [] }, seen = {}; seen[L + '.' + z] = 1;
    var add = function (kind, l, zn, how) { l = l.replace(/^-+|-+$/g, ''); zn = zn || z; if (!l || l.length > 63) return; var c = /[а-я]/.test(l), lat = /[a-z]/.test(l); if (zn === 'рф' ? lat || !c : /^(ru|io|co)$/.test(zn) && c) return; var d = l + '.' + zn, pu = C.puny(d); if (!pu || seen[d]) return; seen[d] = 1; g[kind].push({ d: d, k: kind, how: how, p: pu === d ? '' : pu, mix: c && lat }); };
    ZONES.forEach(function (x) { if (x === z) return; add('zone', x === 'рф' && !cyr ? C.rus(L) : L, x, x === 'рф' && !cyr ? 'rus' : 'zone'); });
    ADD.forEach(function (x) { add('affix', L + '-' + x, '', 'affix'); }); ADD.forEach(function (x) { add('affix', x + '-' + L, '', 'affix'); });
    var i, map = cyr ? LOOKRU : LOOK, n = L.length;
    for (i = 0; i < n; i++) (map[L[i]] || []).forEach(function (r) { add('look', L.slice(0, i) + r + L.slice(i + 1), '', /[а-я]/.test(r) !== cyr && /[a-zа-я]/.test(r) && (cyr || /[а-я]/.test(r)) ? 'cyr' : 'look'); });
    for (i = 0; i < n; i++) add('typo', L.slice(0, i) + L.slice(i + 1), '', 'omit');
    for (i = 0; i < n - 1; i++) if (L[i] !== L[i + 1]) add('typo', L.slice(0, i) + L[i + 1] + L[i] + L.slice(i + 2), '', 'swap');
    for (i = 0; i < n; i++) add('typo', L.slice(0, i + 1) + L[i] + L.slice(i + 1), '', 'twice');
    for (i = 0; i < n; i++) (NEAR[L[i]] || '').split('').forEach(function (r) { add('typo', L.slice(0, i) + r + L.slice(i + 1), '', 'near'); });
    for (i = 1; i < n; i++) add('typo', L.slice(0, i) + '-' + L.slice(i), '', 'dash');
    var cnt = { zone: g.zone.length, look: g.look.length, affix: g.affix.length, typo: g.typo.length }, out = [], turn = ['zone', 'zone', 'look', 'affix', 'typo'], t = 0, left = cnt.zone + cnt.look + cnt.affix + cnt.typo, all = left;
    while (left && out.length < 400) { var q = g[turn[t++ % 5]]; if (q.length) { out.push(q.shift()); left--; } }
    return { list: max ? out.slice(0, max) : out, all: Math.min(all, 400), cnt: cnt, label: L, zone: z, sub: b.sub, name: L + '.' + z };
  };

  /* ── карточка товара глазами программы. Поля и веса: src/platform/rules/agent_commerce.php ── */
  C.micro = function (d) {
    var out = [], cur = null;
    d.tags.forEach(function (g, k) {
      if (g.end) return; if (/schema\.org\/Product\b/i.test(g.a.itemtype || '')) { cur = {}; out.push(cur); } if (!cur || !g.a.itemprop) return;
      g.a.itemprop.split(/\s+/).forEach(function (p) { if (p in cur || 'itemscope' in g.a && p !== 'brand') return; cur[p] = ('content' in g.a ? g.a.content : g.n === 'img' ? g.a.src : g.n === 'link' || g.n === 'a' ? g.a.href : inner(d, k)) || ''; });
      if (/shippingDetails/.test(g.a.itemprop)) cur.shippingDetails = '1'; if (/aggregateRating/.test(g.a.itemprop)) cur.aggregateRating = '1';
    });
    return out;
  };
  var str = function (v) { v = Array.isArray(v) ? v[0] : v; if (v && typeof v === 'object') v = v.name || v.url || v['@id'] || v.value || ''; return v === undefined || v === null ? '' : clean(v).slice(0, 5000); };
  var lastSeg = function (v) { return str(v).replace(/[\/#]+$/, '').replace(/^.*[\/#]/, ''); };
  C.product = function (src) {
    var raw = String(src).trim(), d, J, list = [], from = 'jsonld', canon = null;
    if (/^[\[{]/.test(raw)) { J = C.json([raw]); d = null; } else { if (!C.isHtml(raw)) return null; d = C.scan(raw); J = C.json(d.ld); canon = C.page(raw).canonical; }
    walk(J.ok, function (v) { if (type(v).indexOf('product') >= 0) { list.push(v); return false; } }, '', 0);
    var f = {}, p = list[0], of, sp;
    if (p) {
      of = [].concat(p.offers || [])[0] || {}; if (Array.isArray(of.offers) && of.price === undefined && of.lowPrice === undefined) of = of.offers[0] || {}; sp = [].concat(of.priceSpecification || [])[0] || {};
      f = { name: str(p.name), price: str([of.price, of.lowPrice, sp.price].filter(function (x) { return x !== undefined && x !== null && x !== ''; })[0]), currency: str(of.priceCurrency || sp.priceCurrency), availability: lastSeg(of.availability), sku: str(p.sku || p.mpn), brand: str(p.brand), image: str(p.image), description: str(p.description), gtin: str(p.gtin || p.gtin13 || p.gtin12 || p.gtin14 || p.gtin8), condition: lastSeg(of.itemCondition || p.itemCondition), until: str(of.priceValidUntil), rating: p.aggregateRating ? '1' : '', shipping: of.shippingDetails ? '1' : '' };
    } else if (d && (list = C.micro(d)).length) {
      from = 'microdata'; p = list[0]; f = { name: p.name, price: p.price || p.lowPrice, currency: p.priceCurrency, availability: lastSeg(p.availability), sku: p.sku || p.mpn, brand: p.brand, image: p.image, description: p.description, gtin: p.gtin || p.gtin13 || p.gtin12 || p.gtin8, condition: lastSeg(p.itemCondition), until: p.priceValidUntil, rating: p.aggregateRating, shipping: p.shippingDetails }; Object.keys(f).forEach(function (k) { f[k] = f[k] || ''; });
    }
    var amt = p ? C.amount(f.price) : null; if (p && f.price && amt === null) f.price = ''; var miss = Object.keys(p ? f : { name: '', price: '', currency: '', availability: '', sku: '', brand: '', image: '', description: '', gtin: '', condition: '', until: '', rating: '', shipping: '' }).filter(function (k) { return !f[k]; });
    var no = function (k) { return miss.indexOf(k) >= 0; }, HARD = ['name', 'price', 'currency', 'availability'], MID = ['sku', 'brand', 'image', 'description'], low0 = function (x) { return Math.max(0, 100 - x); };
    var cat = {
      data: low0(miss.reduce(function (s, k) { return s + (HARD.indexOf(k) >= 0 ? 25 : MID.indexOf(k) >= 0 ? 10 : 3); }, 0)),
      schema: low0(!p ? 25 : (no('price') && no('currency') ? 25 : 0) + (no('name') || no('image') || no('price') || no('currency') ? 10 : 0)),
      price: !p ? null : low0((f.price && no('currency') ? 25 : 0) + (no('availability') ? 25 : 0)),
      read: d ? low0((canon ? 0 : 10) + (p ? no('sku') && no('gtin') ? 10 : 0 : 25)) : null
    }, W = { data: 25, schema: 20, price: 15, read: 10 }, s = 0, w = 0; Object.keys(cat).forEach(function (k) { if (cat[k] !== null) { s += cat[k] * W[k]; w += W[k]; } });
    return { found: !!p, n: list.length, from: p ? from : '', f: f, amt: amt, miss: miss, cat: cat, score: Math.round(s / w), canon: d ? canon : null, bad: J.bad, hard: miss.filter(function (k) { return HARD.indexOf(k) >= 0; }), mid: miss.filter(function (k) { return MID.indexOf(k) >= 0; }) };
  };
  C.ld = function (r, ph) {
    var f = r.f, o = { '@context': 'https://schema.org', '@type': 'Product', name: f.name || ph.name, image: [f.image || ph.image], description: (f.description || ph.description).slice(0, 500), sku: f.sku || ph.sku, brand: { '@type': 'Brand', name: f.brand || ph.brand } }; if (f.gtin) o.gtin = f.gtin;
    var a = /^[A-Za-z]+$/.test(f.availability || '') ? f.availability : 'InStock', c = /^[A-Za-z]+$/.test(f.condition || '') ? f.condition : 'NewCondition';
    o.offers = { '@type': 'Offer', price: r.amt === null ? ph.price : String(r.amt), priceCurrency: f.currency || ph.currency, availability: 'https://schema.org/' + a, itemCondition: 'https://schema.org/' + c }; if (f.until) o.offers.priceValidUntil = f.until;
    return '<script type="application/ld+json">\n' + JSON.stringify(o, null, 2).replace(/</g, '\\u003c') + '\n</script>';
  };

  if (typeof module === 'object' && module.exports) module.exports = C; else root.P9 = C;
})(typeof window === 'object' ? window : this);
