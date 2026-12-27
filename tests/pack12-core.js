// node tests/pack12-core.js — проверки адресов, имя топика, событие и подпись вебхука
const C = require('../pack12-core.js'), crypto = require('crypto'); let ok = 0, bad = 0;
const eq = (n, a, b) => { JSON.stringify(a) === JSON.stringify(b) ? ok++ : (bad++, console.log('ПРОВАЛ', n, a, '≠', b)); };
const id = '1'.repeat(18), tk = 'a'.repeat(68), hx = 'ab'.repeat(16), sig = 'S'.repeat(43);
for (const f of ['discord', 'teams', 'gchat', 'ntfy', 'b24']) { eq(f + ' пусто', C[f](' '), 'empty'); eq(f + ' не адрес', C[f]('привет'), 'url'); eq(f + ' http', C[f]('http://a.ru/x'), 'https'); eq(f + ' логин в адресе', ['host', 'port'].includes(C[f]('https://discord.com@evil.ru/x')), true); }
const D = `https://discord.com/api/webhooks/${id}/${tk}`;
eq('discord', [D, D.replace('discord.com', 'discordapp.com'), D.replace('/api/', '/api/v10/'), ` ${D} `].map(C.discord), ['ok', 'ok', 'ok', 'ok']);
eq('discord плохие', [D + '/slack', D + '?wait=true', D.replace(tk, 'short'), D.replace('discord.com', 'discord.com.evil.ru'), 'https://discord.gg/abc'].map(C.discord), ['path', 'path', 'path', 'host', 'host']);
const T = `https://default1.b2.environment.api.powerplatform.com:443/powerautomate/automations/direct/workflows/${hx}/triggers/manual/paths/invoke?api-version=1&sp=x&sv=1.0&sig=${sig}`;
eq('teams', [T, T.replace(sig, 'x'), T.replace('/invoke', ''), T.replace('powerplatform.com', 'evil.ru')].map(C.teams), ['ok', 'sig', 'path', 'host']);
eq('teams старые', ['https://acme.webhook.office.com/webhookb2/x', 'https://outlook.office.com/webhook/x', 'https://outlook.office365.com/webhook/x', 'https://prod-1.westeurope.logic.azure.com:443/workflows/x'].map(C.teams), ['old', 'old', 'old', 'logic']);
const G = 'https://chat.googleapis.com/v1/spaces/AAAA_b-1/messages?key=AIzaSyA12345678&token=abcdefgh%3D';
eq('gchat', [G, G + '&threadKey=1', G.replace('&token=abcdefgh%3D', ''), G + '&key=AIzaSyA12345678', G.replace('googleapis', 'evil'), 'https://chat.google.com/room/AAAA'].map(C.gchat), ['ok', 'extra', 'path', 'path', 'host', 'host']);
eq('ntfy', ['https://ntfy.sh/shop-abc', 'https://push.my.ru/a/b', 'https://ntfy.sh/a?x=1', 'https://ntfy.sh/', 'https://10.0.0.1/a', 'https://srv.local/a', 'https://ntfy.sh:8443/a', 'https://ntfy.sh/привет'].map(C.ntfy), ['ok', 'ok', 'extra', 'path', 'host', 'host', 'port', 'path']);
eq('b24', ['https://acme.bitrix24.ru/rest/1/abc123/', 'https://acme.bitrix24.com/rest/12/abc', 'https://acme.bitrix24.ru/rest/1/abc123/tasks.task.add.json', 'https://acme.bitrix24.ru/company/', 'https://portal.acme.ru/rest/1/abc/'].map(C.b24), ['ok', 'ok', 'method', 'path', 'host']);
eq('jira', ['acme.atlassian.net', 'https://acme.atlassian.net/jira/boards/1', 'http://a.net', 'acme', ''].map(C.jiraSite), ['https://acme.atlassian.net', 'https://acme.atlassian.net', '', '', '']);
eq('jira ключ', ['ops', 'OPS2', 'O', '2OPS', 'OPS-12', 'ABCDEFGHIJK'].map(C.jiraKey), ['OPS', 'OPS2', '', '', '', '']);
const rnd = n => crypto.randomBytes(n), t1 = C.topic('www.shop.example', rnd), t2 = C.topic('www.shop.example', rnd);
eq('топик', [/^shop-example-[a-hjkmnp-z2-9]{16}$/.test(t1), t1 !== t2, C.ntfy('https://ntfy.sh/' + t1), /^site-/.test(C.topic('пример.рф', rnd)), C.ntfy('https://ntfy.sh/' + C.topic('x'.repeat(200), rnd))], [true, true, 'ok', true, 'ok']);
const cnt = {}; for (let i = 0; i < 4000; i++) for (const c of C.topic('', rnd).slice(5)) cnt[c] = (cnt[c] || 0) + 1; const v = Object.values(cnt); eq('знаки равновероятны', [v.length, Math.min(...v) > 1800, Math.max(...v) < 2350], [31, true, true]);
eq('событие вниз', Object.keys(C.hook('monitor.down', 'a.ru', 't')), ['event', 'monitor', 'incident_id', 'error', 'regional_results', 'timestamp', 'attempt_no', 'reminder_no']);
eq('событие вверх', Object.keys(C.hook('monitor.up', 'a.ru', 't')), ['event', 'monitor', 'incident_id', 'recovered_after', 'regional_results', 'timestamp', 'attempt_no', 'reminder_no']);
eq('простой в формате продукта', C.hook('monitor.up', 'a.ru', 't').recovered_after, '11m');
eq('ntfy слеш в конце', ['https://ntfy.sh/topic/', 'https://ntfy.sh//', 'https://ntfy.sh'].map(C.ntfy), ['ok', 'path', 'path']);
const R = (c, b) => { const r = C.retries(c, b); return [r.list.length, r.got, r.stop]; };
eq('повторы', [R(200, 0), R(503, 0), R(503, 1), R(503, 5), R(503, 20), R(503, 60), R(404, 0), R('timeout', 6), R(429, 2)], [[1, true, false], [1, true, false], [2, true, false], [3, true, false], [4, true, false], [4, false, false], [1, false, true], [3, true, false], [3, true, false]]);
eq('секрет', ['', 'a'.repeat(15), 'a'.repeat(16), 'я'.repeat(8), 'a'.repeat(101)].map(C.secretOk), [false, false, true, true, false]);
C.sign('0123456789abcdef', '1798369572', '{"a":"я"}').then(x => {
  eq('подпись', x, 'sha256=' + crypto.createHmac('sha256', '0123456789abcdef').update('1798369572.{"a":"я"}').digest('hex'));
  console.log(`pack12-core: ${ok} прошло, ${bad} провалов`); process.exit(bad ? 1 : 0);
});
