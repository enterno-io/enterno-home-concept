/* Расчеты пятого пакета без браузера: node tests/pack5-core.js
   Сети сверяются с модулем ipaddress из Python, расписания — с systemd-analyze (если он есть). */
const C = require('../pack5-core.js'), { execFileSync } = require('child_process');
let n = 0, bad = 0;
const eq = (a, b, m) => { n++; const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) { bad++; console.log('FAIL', m, '\n  получили', x, '\n  ждали   ', y); } };
const U = ['д', 'ч', 'мин', 'с'];

// доступность: таблица Google SRE
eq(C.dur(C.budget(99.9, 30 * 86400), U), '43 мин 12 с', '99.9 за 30 дней');
eq(C.dur(C.budget(99.9, 365 * 86400), U), '8 ч 45 мин 36 с', '99.9 за год');
eq(C.dur(C.budget(99.99, 365 * 86400), U), '52 мин 34 с', '99.99 за год');
eq(C.dur(C.budget(99, 365 * 86400), U), '3 д 15 ч 36 мин', '99 за год');
eq(C.dur(C.budget(90, 365.25 * 86400), U).includes('60'), false, 'нет «60 с»');
eq([C.dur(C.budget(100, 86400), U), C.dur(0.4, U)], ['0 с', '< 1 с'], 'ноль и доли');
eq(C.chain([99.9, 99.9, 99.9]).toFixed(2), '99.70', 'цепочка');

// сети: ошибки ввода
for (const [s, e] of [['10.0.0.0/255.0.255.0', 'mask'], ['10.0.0.0 0.0.0.255', 'wild'], ['10.0.0.0/8/24', 'bad'], ['10.0.0.0/24abc', 'pref'], ['10.0.0.0/33', 'pref'], ['300.1.1.1', 'bad'], ['010.0.0.1', 'bad'], ['', 'bad'], ['2001:db8::/129', 'pref6'], [':::1', 'bad']]) eq(C.net(s).err, e, 'ввод ' + s);
const cases = [];
for (let k = 0; k < 400; k++) cases.push([0, 0, 0, 0].map(() => Math.random() * 256 | 0).join('.') + '/' + (k % 33));
for (let k = 0; k < 258; k++) cases.push(Array.from({ length: 8 }, () => (Math.random() * 4 | 0 ? Math.random() * 65536 | 0 : 0).toString(16)).join(':') + '/' + (k % 129));
const py = JSON.parse(execFileSync('python3', ['-I', '-c', 'import sys,json,ipaddress as a\nr=[]\nfor s in json.load(sys.stdin):\n  n=a.ip_network(s,strict=False)\n  h=n.num_addresses if n.version==6 or n.prefixlen>30 else n.num_addresses-2\n  r.append([str(int(n[0])),str(int(n[-1])),str(h),str(n.netmask) if n.version==4 else ""])\nprint(json.dumps(r))'], { input: JSON.stringify(cases) }));
const to = s => s.includes(':') ? BigInt('0x' + (() => { const [a, b] = s.split('::'), x = a ? a.split(':') : [], y = b ? b.split(':') : []; if (s.includes('::')) while (x.length + y.length < 8) x.push('0'); return [...x, ...y].map(q => q.padStart(4, '0')).join(''); })()).toString() : String(C.v4(s));
cases.forEach((s, k) => { const r = C.net(s); eq([to(r.net), to(r.last), String(r.v === 4 ? r.hosts : r.total), r.mask || ''], py[k], 'сеть ' + s); });
for (const [s, k] of [['192.168.1.0/24', 'priv'], ['100.64.0.1', 'cgnat'], ['192.0.2.0/24', 'doc'], ['224.0.0.1', 'multi'], ['255.255.255.255', 'bcast'], ['8.8.8.8', 'pub'], ['172.32.0.1', 'pub'], ['172.31.0.1', 'priv'], ['0.0.0.0/0', 'mix'], ['192.0.0.0/8', 'mix'], ['::1', 'loop'], ['fd00::1', 'priv'], ['3fff::1', 'doc'], ['2a00:1450::1', 'pub'], ['fe80::1', 'link']]) eq(C.net(s).kind, k, 'вид ' + s);
eq([C.fit(50), C.fit(2), C.fit(62), C.fit(63), C.fit(254), C.fit(255)], [26, 30, 26, 25, 24, 23], 'подбор сети');
eq([C.net('10.0.0.0/31').hosts, C.net('10.0.0.0/31').bcast, C.net('10.0.0.5').hosts], [2, '', 1], '/31 и /32');

// cron
const T = Date.UTC(2026, 11, 25, 18, 30), run = (e, tz, k = 5, now = T) => C.next(C.cron(e), tz, now, k).map(x => new Date(x.w).toISOString().slice(0, 16).replace('T', ' '));
eq(run('0 * * * *', 'Europe/Moscow', 4), ['2026-12-25 22:00', '2026-12-25 23:00', '2026-12-26 00:00', '2026-12-26 01:00'], 'после полуночи сутки не пропадают');
eq(run('0 0 13 * 5', 'Europe/Moscow', 5), ['2027-01-01 00:00', '2027-01-08 00:00', '2027-01-13 00:00', '2027-01-15 00:00', '2027-01-22 00:00'], '13-е ИЛИ пятница');
eq(run('0 0 */2 * 5', 'UTC', 3), ['2027-01-01 00:00', '2027-01-15 00:00', '2027-01-29 00:00'], 'звездочка в начале — И');
eq(run('0 0 1 * *', 'America/New_York', 3), ['2027-01-01 00:00', '2027-02-01 00:00', '2027-03-01 00:00'], 'Нью-Йорк, первое число');
eq(run('0 9 31 * *', 'America/New_York', 3), ['2026-12-31 09:00', '2027-01-31 09:00', '2027-03-31 09:00'], 'Нью-Йорк, 31-е');
eq(run('30 2 14 3 *', 'America/New_York', 1), ['2028-03-14 02:30'], 'несуществующий час пропущен');
eq(run('0 0 29 2 *', 'UTC', 2), ['2028-02-29 00:00', '2032-02-29 00:00'], '29 февраля');
eq(run('0 0 30 2 *', 'UTC'), [], '30 февраля');
eq(run('0 9 * * 5-7', 'UTC', 3), ['2026-12-26 09:00', '2026-12-27 09:00', '2027-01-01 09:00'], '7 — воскресенье');
eq(run('@daily', 'UTC', 1), ['2026-12-26 00:00'], '@daily');
const t0 = Date.now(); run('0 0 30 2 *', 'America/New_York'); eq(Date.now() - t0 < 300, true, 'невозможная дата быстро');
for (const [s, e] of [['15W * * * *', 'field'], ['0 0 15W * *', 'quartz'], ['0 0 * * 5#2', 'quartz'], ['0 0 * * 5L', 'quartz'], ['0-10abc * * * *', 'field'], ['0 0 12 * * ?', 'quartz'], ['0 0 12 1 1 1', 'six'], ['* * *', 'count'], ['60 * * * *', 'field'], ['*/0 * * * *', 'field'], ['5-1 * * * *', 'field'], ['@reboot', 'reboot'], ['5/10 * * * *', 'field'], ['0 0 * jul fri', undefined]]) eq(C.cron(s).err, e, 'cron ' + s);
eq(C.quartz(C.cron('0 9 * * 5')), ['0 0 9 ? * FRI'], 'Quartz: пятница'); eq(C.quartz(C.cron('0 0 13 * 5')).length, 2, 'Quartz: два расписания'); eq(C.quartz(C.cron('*/5 * * * *')), ['0 */5 * * * ?'], 'Quartz: каждые 5');
eq(C.quartz(C.cron('0 0 */2 * 5')), null, 'Quartz: «и» не умеет');
let sys = 0;
try { execFileSync('systemd-analyze', ['--version']); sys = 1; } catch (e) { console.log('systemd-analyze нет, сверка пропущена'); }
if (sys) for (const e of ['30 2 * * *', '0 9 * * 1-5', '*/15 8-18 * * 1-5', '0 0 13 * 5', '0 0 1 1,7 *', '0 0 */2 * 5', '5 4 * * 0']) {
  const mine = C.next(C.cron(e), 'Europe/Moscow', Date.now(), 3).map(x => x.t / 1000);
  const their = [...new Set(C.systemd(C.cron(e), 'Europe/Moscow').flatMap(s => [...execFileSync('systemd-analyze', ['calendar', '--iterations=3', s], { env: { ...process.env, TZ: 'UTC', LC_ALL: 'C' } }).toString().matchAll(/(?:Next elapse|Iteration #\d+|\(in UTC\)): \w+ ([\d-]+ [\d:]+) UTC/g)].map(m => Date.parse(m[1].replace(' ', 'T') + 'Z') / 1000)))].sort((a, b) => a - b).slice(0, 3);
  eq(mine, their, 'systemd ' + e);
}

// пароли
const rnd = k => require('crypto').randomBytes(k), seen = {}; for (const c of C.pick(310000, C.SETS.hand, rnd)) seen[c] = (seen[c] || 0) + 1;
eq(Object.keys(seen).length, C.SETS.hand.length, 'все знаки встречаются'); eq(Object.values(seen).every(x => Math.abs(x / (310000 / C.SETS.hand.length) - 1) < 0.06), true, 'знаки выпадают поровну');
eq([C.bits(20, 31), C.bits(32, 256), new Set(C.SETS.full).size === C.SETS.full.length], [99, 256, true], 'биты');

// замеры
const cu = C.curl('200 0.010 0.030 0.080 0.470 0.480\n200 0,001 0,020 0,000 0,100 0,110\nмусор\n000 0 0 0 0 0\n');
eq([cu.rows.length, cu.bad, Math.round(cu.rows[0].srv), Math.round(cu.rows[0].tls), Math.round(cu.rows[1].srv)], [2, 2, 390, 50, 80], 'этапы curl');
eq([C.median([3, 1, 2]), C.median([4, 1, 2, 3]), C.quant([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], .9)], [2, 2.5, 9], 'медиана');

// разметка
const S = o => C.schema(JSON.stringify({ '@context': 'https://schema.org', ...o }));
eq(S({ '@type': 'Product', name: 'x', offers: { '@type': 'Offer', price: 0, priceCurrency: 'RUB' } }).items[0].no, [], 'цена 0 — это цена');
eq(S({ '@type': 'Product', name: 'x', offers: { price: '10' } }).items[0].no, ['offers.priceCurrency'], 'нет валюты'); eq(S({ '@type': 'Product', name: 'x' }).items[0].no, ['offers | review | aggregateRating'], 'нет предложения');
eq(S({ '@type': 'BreadcrumbList', itemListElement: [{ position: 1, name: 'a', item: '/' }, { position: 2, name: 'b' }] }).items[0].no, [], 'крошки: последняя без ссылки');
eq([C.schema('{"a":1,}').err, C.schema('').err, C.schema('<div>').err, C.schema('{"@type":"constructor"}').items[0].key], ['json', 'none', 'html', ''], 'ошибки разметки');
eq(C.schema('<script type="application/ld+json">[{"@context":"https://schema.org","@type":"Article"},{"@context":"https://schema.org","@type":["Restaurant"]}]</script>').items.map(x => x.key), ['Article', 'LocalBusiness'], 'массив и подтип');

// HAR: в чистой копии не должно остаться ни одного секрета
const LEAK = 'S3CR3T', E = (url, o = {}) => ({ time: 100, request: { url, headers: [], cookies: [], queryString: [], ...o.q }, response: { status: 200, headers: [], cookies: [], content: { size: 5 }, headersSize: -1, bodySize: -1, ...o.r }, timings: { blocked: 1, dns: 2, connect: 10, ssl: 8, send: 1, wait: 80, receive: 6 }, ...o.e });
const har = { log: { pages: [{ title: `https://a.example.ru/?access_token=${LEAK}` }], entries: [
  E(`https://user:${LEAK}@a.example.ru/?page=2&api_key=${LEAK}&sessionId=${LEAK}`, { q: { headers: [{ name: 'Cookie', value: LEAK }, { name: 'X-Api-Key', value: LEAK }, { name: 'authorization', value: LEAK }, { name: 'Referer', value: `https://a.example.ru/?token=${LEAK}` }, { name: 'Accept', value: 'text/html' }], cookies: [{ name: 'a', value: LEAK }], queryString: [{ name: 'api_key', value: LEAK }, { name: 'page', value: '2' }] }, r: { _transferSize: 1000, redirectURL: `/x?code=${LEAK}` } }),
  E('https://cdn.other.com/a.js', { q: { postData: { mimeType: 'x', text: LEAK, params: [{ name: 'p', value: LEAK }] } }, r: { status: 404, content: { size: 5, text: LEAK, encoding: 'base64' } }, e: { time: 900, _webSocketMessages: [{ data: LEAK }] } }),
  E(`https://a.example.ru/cb#id_token=${LEAK}`, { r: { status: 0 } })] } };
const h = C.har(JSON.stringify(har)), txt = JSON.stringify(h.clean);
eq(txt.includes(LEAK), false, 'секретов в копии нет'); eq([/page=2/.test(txt), /text\/html/.test(txt), h.clean.log.entries.length], [true, true, 3], 'полезное осталось');
eq(JSON.stringify([h.bad, h.slow]).includes(LEAK), false, 'секретов в выводе нет'); eq([h.n, h.size, h.part, h.bad.length, h.ext, h.slow.top, h.slow.ph.net], [3, 1000, true, 2, ['cdn.other.com'], 'srv', 12], 'сводка HAR');
eq(C.har(JSON.stringify(h.clean)).found, { cookie: 0, auth: 0, url: 0, body: 0, resp: 0 }, 'повторный проход');
eq([C.har('{').err, C.har('{}').err, C.har('{"log":{"entries":[]}}').err, C.har('{"log":{"entries":[null]}}').err], ['json', 'har', 'empty', 'har'], 'ошибки HAR');
for (const [k, v] of [['api_key', 1], ['accessToken', 1], ['X-CSRF-Token', 1], ['monkey', 0], ['keyboard', 0], ['page', 0], ['author', 0], ['sid', 1], ['X-Auth-User', 1]]) eq(C.secret(k), !!v, 'имя ' + k);

/* находки ревью 25.12: секреты без говорящего имени, вложенные адреса, Kubernetes и Quartz */
const J = 'eyJhbGciOiJI.eyJzdWIiOiIx.abc', leak = C.har(JSON.stringify({ log: { entries: [{ time: 1, request: { url: 'https://a.ru/r/LEAK0abcdefghijklmnopqrstuv12?PHPSESSID=LEAK1&next=' + encodeURIComponent('https://b.ru/?token=LEAK2') + '&q=LEAK3%40mail.ru&page=2', cookies: [], headers: [['X-CSRFToken', 'LEAK4'], ['X-Authtoken', 'LEAK5'], ['X-Foo', J], ['X-Trace', 'LEAK6abcdefghijklmnopqrst99'], ['Accept', 'text/html']].map(([name, value]) => ({ name, value })), queryString: [['ticket', 'LEAK7'], ['login', 'LEAK8'], ['z', J], ['page', '2']].map(([name, value]) => ({ name, value })) }, response: { status: 500, headers: [] } }, { request: {}, response: {} }] } }));
const lt = JSON.stringify(leak); eq(/LEAK|eyJ/.test(lt), false, 'HAR: утечек нет'); eq([/page=2/.test(lt), /text\/html/.test(lt), leak.slow.url.includes('?')], [true, true, false], 'HAR: полезное осталось, в письме адрес без параметров');
for (const [k, v] of [['PHPSESSID', 1], ['CSRFToken', 1], ['ticket', 1], ['size', 0], ['lang', 0], ['Content-Type', 0]]) eq(C.secret(k), !!v, 'имя ' + k);
eq([C.k8s(C.cron('0 3 * * 7')).src, C.k8s(C.cron('0 3 * * 5-7')).src, C.k8s(C.cron('*/7 7 * * 1')).src], ['0 3 * * 0', '0 3 * * 0,5,6', '*/7 7 * * 1'], 'k8s: воскресенье 0');
eq([C.k8s(C.cron('0 0 */2 * 1')).or, C.cron('0 0 */2 * 1').or, C.k8s(C.cron('0 0 * * 1')).or], [true, false, false], 'k8s: шаг снимает звездочку');
eq([C.quartz(C.cron('0 0 1-31 * 1')), C.quartz(C.cron('0 0 1 * 0-6'))], [['0 0 0 * * ?'], ['0 0 0 * * ?']], 'quartz: полный список — каждый день');

/* слова фразы: из списка и поровну */
{ const W = ['a', 'b', 'c'], c = {}, r = require('crypto'); C.words(30000, W, x => r.randomBytes(x)).forEach(x => c[x] = (c[x] || 0) + 1); eq(W.every(x => c[x] > 9500 && c[x] < 10500), true, 'слова: поровну'); }

/* строка cron словами: подписи берем с собранных страниц */
{ const fs = require('fs'), path = require('path'), un = x => x.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
  const T = ['', '-en'].map(l => JSON.parse(un(/data-crx data-t="([^"]*)"/.exec(fs.readFileSync(path.join(__dirname, '..', `cron-tester${l}.html`), 'utf8'))[1])).say);
  for (const [q, ...w] of [["30 2 * * *", "Каждый день в 02:30", "Every day at 02:30"], ["*/5 * * * *", "Раз в 5 мин", "Every 5 min"], ["* * * * *", "Каждую минуту", "Every minute"], ["0 * * * *", "Каждый час", "Every hour"], ["17 * * * *", "Каждый час, на 17-й минуте", "Every hour, at minute 17"], ["0 */2 * * *", "Раз в 2 ч", "Every 2 h"], ["15 */6 * * *", "Каждый день в 00:15, 06:15, 12:15, 18:15", "Every day at 00:15, 06:15, 12:15, 18:15"], ["0 9 * * 1-5", "По будням в 09:00", "On weekdays at 09:00"], ["0 9-17 * * *", "Каждый час с 09:00 до 17:00", "Every hour from 09:00 to 17:00"], ["0 9-17 * * 1-5", "По будням каждый час с 09:00 до 17:00", "On weekdays every hour from 09:00 to 17:00"], ["* 2 * * *", "Каждую минуту, с 02:00 до 02:59", "Every minute, from 02:00 to 02:59"], ["*/15 9-18 * * 1-5", "По будням раз в 15 мин, с 09:00 до 18:59", "On weekdays every 15 min, from 09:00 to 18:59"], ["0 0 1 * *", "1 числа в 00:00", "On day 1 of the month at 00:00"], ["0 0 1,15 * *", "1, 15 числа в 00:00", "On day 1, 15 of the month at 00:00"], ["0 0 1-7 * *", "1–7 числа в 00:00", "On day 1–7 of the month at 00:00"], ["0 3 * * 7", "По воскресеньям в 03:00", "On Sunday at 03:00"], ["0 3 * * 6,0", "По выходным в 03:00", "At weekends at 03:00"], ["0 0 13 * 5", "13 числа или по пятницам в 00:00", "On day 13 of the month or on Friday at 00:00"], ["0 0 */2 * 1", "1, 3, 5 … 31 числа, но только по понедельникам в 00:00", "On day 1, 3, 5 … 31 of the month, but only on Monday at 00:00"], ["1-59/2 * * * *", "В минуты 1, 3, 5 … 59", "At minutes 1, 3, 5 … 59"], ["0 0 1 1 *", "1 числа в 00:00, месяцы: январь", "On day 1 of the month at 00:00, months: January"], ["0 0 1-31 * 1", "Каждый день в 00:00", "Every day at 00:00"], ["0 1,3,5,7,20 * * *", "Каждый день в минуты 0, в часы 1, 3, 5, 7, 20", "Every day at minutes 0, during hours 1, 3, 5, 7, 20"]]) w.forEach((x, i) => eq(C.say(C.cron(q), T[i]).replace(/\u00a0/g, ' '), x, 'словами ' + q));
  eq(C.say(C.k8s(C.cron('0 0 */2 * 1')), T[0]).replace(/\u00a0/g, ' '), '1, 3, 5 … 31 числа или по понедельникам в 00:00', 'словами k8s'); }

console.log(`${n - bad} из ${n}`); process.exit(bad ? 1 : 0);
