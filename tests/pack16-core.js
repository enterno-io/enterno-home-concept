/* Причина по картине ответов. node tests/pack16-core.js */
const C = require('../pack16-core.js'); let ok = 0; const bad = [];
const t = (n, a, b = true) => { JSON.stringify(a) === JSON.stringify(b) ? ok++ : bad.push(`${n}: ${JSON.stringify(a)} вместо ${JSON.stringify(b)}`); };
const st = (o, d = 'ok') => Object.fromEntries(C.CITY.map(c => [c, o[c] || d])), id = (o, d) => C.cause(st(o, d)).id;
for (const [k, v] of [['ok', 'mine'], ['s403', 'bots'], ['dns', 'dnsall'], ['tls', 'tlsall'], ['s5', 'app'], ['time', 'down']]) t('все ' + k, id({}, k), v);
for (const [k, v] of [['s403', 'ru403'], ['time', 'runet'], ['s5', 'edge'], ['dns', 'ruodd'], ['tls', 'ruodd']]) t('только Москва ' + k, id({ msk: k }), v);
for (const [k, v] of [['s403', 'abroad403'], ['time', 'abroad'], ['s5', 'edge'], ['dns', 'dnspart']]) t('все кроме Москвы ' + k, id({ msk: 'ok' }, k), v);
for (const [k, v] of [['time', 'single'], ['s403', 'geo'], ['s5', 'edge'], ['dns', 'dnspart'], ['tls', 'tlspart']]) t('один город ' + k, id({ sin: k }), v);
t('два без ответа', id({ sin: 'time', tyo: 'time' }), 'route'); t('Москва и еще один', id({ msk: 'time', fra: 'time' }), 'route');
t('смесь: большинство', [id({ sin: 's403', tyo: 's403', syd: 'time' }), C.cause(st({ sin: 's403', tyo: 's403', syd: 'time' })).also], ['geo', true]); t('поровну: DNS яснее', id({ sin: 'time', tyo: 'dns' }), 'dnspart');
t('все лежат, ошибки разные', [id({ msk: 's403' }, 'time'), id({ msk: 'time' }, 's403'), id({ msk: 'time' }, 's5'), id({ msk: 's5', fra: 's5', dxb: 's5', nyc: 's5' }, 'time')], ['mixed', 'mixed', 'mixed', 'mixed']);
t('без Москвы смесь не «только Россия»', id({ msk: 'ok', fra: 'time' }, 's403'), 'geo');
for (const [k, v] of [['geo', 'geo'], ['ru', 'runet'], ['all', 'down'], ['me', 'mine']]) t('готовый случай ' + k, id(C.PRESET[k]), v);
// полный перебор: причина есть всегда, города не теряются
const K = ['ok', 's403', 's5', 'time', 'dns', 'tls']; let n = 0, miss = 0; const seen = new Set();
for (let x = 0; x < 6 ** 8; x += 1) { let y = x; const s = {}; for (const c of C.CITY) { s[c] = K[y % 6]; y = y / 6 | 0; } const r = C.cause(s); seen.add(r.id); if (!r.id || r.groups.reduce((a, g) => a + g[1].length, 0) !== 8) miss++; n++; }
t(`перебор ${n}`, miss, 0); t('причин всего', seen.size, 18);
for (const [a, b] of [['https://Shop.Example.ru:8443/x?a=1', 'shop.example.ru'], ['окна.рф', 'xn--80atjc.xn--p1ai'], ['', ''], ['слово', ''], ['a;id.ru', ''], ['a$(id).ru', ''], ["a'b.ru", ''], ['a`id`.ru', ''], ['-a.ru', ''], ['a b.ru', ''], ['1.2.3.4', '']]) t('адрес ' + a, C.host(a), b);
console.log('pack16-core', ok, 'из', ok + bad.length); bad.forEach(x => console.log(' ✗', x)); process.exit(bad.length ? 1 : 0);
