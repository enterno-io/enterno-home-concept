// node tests/pack13-core.js: ключи, адреса, приоритет, поля и сценарий n8n
const C = require('../pack13-core.js'), H = require('../pack12-core.js'); let ok = 0, bad = 0;
const eq = (n, a, b) => { JSON.stringify(a) === JSON.stringify(b) ? ok++ : (bad++, console.log('ПРОВАЛ', n, JSON.stringify(a), '≠', JSON.stringify(b))); };
eq('pagerduty', ['', 'a'.repeat(32), ` ${'A1'.repeat(16)} `, 'a'.repeat(31), 'a'.repeat(20), 'a'.repeat(31) + '-', 'https://acme.pagerduty.com'].map(C.pdkey), ['empty', 'ok', 'ok', 'len', 'api', 'chars', 'link']);
const S = 'https://alert.victorops.com/integrations/generic/20131114/alert/', K = '1234abcd-0000-1111-2222-abcdef123456';
eq('splunk', [S + K + '/web', S + K + '/$routing_key', S + K + '/%24routing_key', S + K, S + K + '/', S + K + '/web?x=1', S + K + '/web#a', S + 'short/web', S + K + '/a/b', 'https://portal.victorops.com/x', 'http://alert.victorops.com/x', 'abc', '', 'https://alert.victorops.com/other'].map(C.splunk), ['ok', 'key', 'key', 'noroute', 'noroute', 'extra', 'extra', 'path', 'path', 'host', 'https', 'url', 'empty', 'path']);
eq('splunk части', [C.splunkParts(S + K + '/web'), C.splunkParts('x')], [{ key: '…3456', route: 'web' }, null]);
eq('splunk чужой адрес', C.splunk('https://alert.victorops.com@evil.ru/integrations'), 'host');
eq('splunk сырая строка', [(S + K + '/web').replace('https://alert', 'HTTPS://Alert'), S + K + '/x/../web', (S + K + '/web').replace('.com/', '.com:443/')].map(C.splunk), ['path', 'path', 'ok']);
eq('n8n внутренние', ['http://169.254.1.1', 'http://100.64.0.1', 'http://0.0.0.0', 'https://n8n.lan', 'https://n8n.home.arpa', 'https://[::1]', 'https://[fd00::1]', 'https://[2001:db8::1]', 'https://100.128.0.1', 'https://10.example.com'].map(x => C.n8n(x + '/webhook/a')), [...Array(7).fill('local'), 'ok', 'ok', 'ok']);
eq('servicenow', ['acme.service-now.com', 'https://ACME.service-now.com/', 'https://acme.service-now.com/nav_to.do', 'http://acme.service-now.com', 'acme.com', 'a.b.service-now.com', 'service-now.com', 'acme.service-now.com.evil.ru', '-a.service-now.com', ''].map(C.snow), ['ok', 'ok', 'path', 'https', 'host', 'host', 'host', 'host', 'host', 'empty']);
eq('приоритет', [1, 2, 3].flatMap(a => [1, 2, 3].map(b => C.snowPriority(a, b))), [1, 2, 3, 2, 3, 4, 3, 4, 5]);
eq('opsgenie дни', [new Date(2026, 11, 27, 23, 59), new Date(2027, 3, 4, 1), new Date(2027, 3, 5), new Date(2028, 0, 1)].map(C.opsDays), [99, 1, 0, 0]);
eq('zapier', ['https://hooks.zapier.com/hooks/catch/123456/abc12d/', 'https://hooks.zapier.com/hooks/catch/123456/abc12d', 'https://zapier.com/editor/1', 'https://hooks.zapier.com/hooks/catch/123456/', 'https://a.ru', 'http://hooks.zapier.com/x', 'x', ''].map(C.zapier), ['ok', 'ok', 'editor', 'path', 'host', 'https', 'url', 'empty']);
eq('make', ['https://hook.eu1.make.com/abcdefghij123', 'https://hook.integromat.com/abcdefghij123', 'https://eu1.make.com/1/scenarios/2/edit', 'https://hook.eu1.make.com/', 'https://hook.make.com.evil.ru/abcdefghij123', ''].map(C.make), ['ok', 'ok', 'editor', 'path', 'host', 'empty']);
eq('n8n', ['https://n.my.ru/webhook/abc', 'https://n.my.ru/webhook-test/abc', 'http://localhost:5678/webhook/abc', 'https://192.168.1.5/webhook/a', 'https://n.my.ru/workflow/12', 'https://n.my.ru/webhook/', 'http://n.my.ru/webhook/abc', 'https://n.my.ru:8443/base/webhook/abc', 'https://172.20.0.1/webhook/a', 'ftp://a.ru/webhook/a', ''].map(C.n8n), ['ok', 'test', 'local', 'local', 'editor', 'path', 'http', 'ok', 'local', 'url', 'empty']);
const d = H.hook('monitor.down', 'a.ru', 't'), u = H.hook('monitor.up', 'a.ru', 't');
eq('поля zapier', C.flat(d, '__').map(x => x[0]), ['event', 'monitor__id', 'monitor__url', 'monitor__type', 'monitor__check_regions', 'incident_id', 'error', 'timestamp', 'attempt_no', 'reminder_no']);
eq('поля make', C.flat(d, '.').find(x => x[0] === 'monitor.url'), ['monitor.url', 'https://a.ru']);
/* выражение сценария считаем так же, как n8n: $json.body = тело вебхука */
const run = (o, body) => { const w = C.workflow(o), js = w.nodes.at(-1).parameters.jsonBody; return JSON.parse(new Function('$json', 'return ' + js.replace(/^=\{\{|\}\}$/g, ''))({ body })).text; };
for (const en of [false, true]) for (const all of [false, true]) { const o = { en, all, path: 'p', to: 'https://m.ru/hooks/x' };
  eq('текст сбоя', run(o, d), C.text(false, 'a.ru', en, all)); eq('текст восстановления', run(o, u), C.text(true, 'a.ru', en, all)); eq('тест', run(o, { event: 'test' }), 'Enterno.io: test'); }
const w = C.workflow({ down: true, path: 'p', to: 'https://m.ru/x' }); eq('ветка сбоев', [w.nodes.length, Object.keys(w.connections), w.connections['Только сбои'].main[0][0].node], [3, ['Enterno.io', 'Только сбои'], 'Отправить сообщение']);
eq('связи указывают на узлы', Object.values(w.connections).every(c => w.nodes.some(n => n.name === c.main[0][0].node)), true);
eq('push', [{ ios: true, api: true }, { ios: true, app: true, api: true, perm: 'default' }, { api: false }, { api: true, perm: 'denied' }, { api: true, perm: 'granted' }, { api: true, perm: 'default' }].map(C.pushState), ['ios', 'ask', 'none', 'denied', 'ok', 'ask']);
console.log(`pack13-core: ${ok} прошло, ${bad} провалов`); process.exit(bad ? 1 : 0);
