// Рабочие блоки третьего пакета: ввод → ожидаемый вывод. node tests/pack3-blocks.js <база>
const { chromium } = require('playwright');
const base = process.argv[2]; let ok = 0; const bad = [];
const t = (n, c, got) => c ? ok++ : bad.push(n + ' → ' + String(JSON.stringify(got)).slice(0, 300));
(async () => {
  const br = await chromium.launch({ executablePath: process.env.CHROME || '/root/.cache/ms-playwright/chromium-1140/chrome-linux/chrome' });
  const open = async k => { const p = await br.newPage(); p.on('pageerror', e => bad.push(k + ' ' + e)); await p.goto(`${base}/${k}.html?view=result&acct=guest`); return p; };
  const pick = (p, n, v) => p.evaluate(([n, v]) => { const r = document.querySelector(`input[name="${n}"][value="${v}"]`); r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); }, [n, v]);
  const tx = (p, s) => p.textContent(s), off = (p, i) => p.$eval(`[data-copy="${i}"]`, b => b.disabled);
  const has = (n, s, x) => t(n, x.every(y => s.includes(y)), s), no = (n, s, x) => t(n, x.every(y => !s.includes(y)), s);
  let p = await open('ip'), o;
  has('ip из отчета', await tx(p, '#ac-out'), ['deny 203.0.113.24;']); await p.fill('#ac-ip', ''); t('ip пусто', await off(p, 'ac-out')); await p.fill('#ac-ip', '10.0.0.1'); t('ip частный', await off(p, 'ac-out'));
  await p.fill('#ac-ip', '8.8.4.4'); has('ip nginx', await tx(p, '#ac-out'), ['deny 8.8.4.4;']);
  await pick(p, 'acn', '24'); await pick(p, 'aca', 'allow'); has('ip /24', await tx(p, '#ac-out'), ['allow 8.8.4.0/24;', 'deny all;']);
  await pick(p, 'acs', 'ufw'); o = await tx(p, '#ac-out'); t('ufw: разрешение ставится после запрета и оказывается выше', o.indexOf('prepend deny') < o.indexOf('prepend allow'), o);
  await pick(p, 'acs', 'Apache'); has('apache', await tx(p, '#ac-out'), ['Require ip 8.8.4.0/24']);
  p = await open('subdomain-enum'); await p.fill('#iv-l', 'admin.a.ru\ntest-shop.a.ru\nmail.a.ru\nadmin.a.ru\n<b>\nshop.a.ru\nadmin.dev.a.ru');
  o = await tx(p, '#iv-out'); has('поддомены', o, [': 5']); t('5 групп без повторов', (await p.$$('[data-inv] .p3g li')).length === 4, o);
  await p.fill('#iv-l', ''); t('поддомены пусто', await off(p, 'iv-out'));
  p = await open('http-status'); for (const [k, c] of [['gone', '410'], ['moved', '301'], ['maint', '503'], ['login', '401'], ['deny', '403'], ['limit', '429'], ['empty', '204']]) { await pick(p, 'scw', k); await pick(p, 'scs', 'nginx'); has('код ' + k, await tx(p, '[data-sel] [data-h]'), [c]); await pick(p, 'scs', 'php'); has('php ' + k, await tx(p, '#sc-out'), [c]); }
  p = await open('mx-lookup'); await p.fill('#mb-d', 'https://www.Firma.ru/x'); has('mx ya', await tx(p, '#mb-out'), ['firma.ru.  MX  10 mx.yandex.net.', '_spf.yandex.net']);
  await pick(p, 'mbs', 'ms'); has('mx ms', await tx(p, '#mb-out'), ['0 firma-ru.mail.protection.outlook.com.']);
  await pick(p, 'mbs', 'own'); t('mx свой без ip', await off(p, 'mb-out')); await p.fill('#mb-ip', '8.8.8.8'); has('mx свой', await tx(p, '#mb-out'), ['mail.firma.ru.  A   8.8.8.8', 'v=spf1 mx ~all']);
  await pick(p, 'mbs', 'no'); has('mx нет', await tx(p, '#mb-out'), ['MX   0 .', '"v=spf1 -all"']); await p.fill('#mb-d', '--'); t('mx плохой домен', await off(p, 'mb-out'));
  p = await open('traceroute'); const L = () => tx(p, '[data-trc] .p3o');
  has('трасса рост', await L(), ['Узел 5: задержка выросла на 39 мс', 'Узел 6: пик 120 мс', 'Узел 3 молчит', 'до узла 7']); no('ложные потери', await L(), ['Потери']);
  await pick(p, 'trx', 'stop'); has('трасса обрыв', await L(), ['После узла 4']); await pick(p, 'trx', 'ok'); has('трасса ок', await L(), ['Больших скачков']); t('письма нет', await off(p, 'tr-out'));
  await p.fill('#tr-v', '  1    <1 мс    <1 мс    <1 мс  192.168.0.1\n  2     5 ms     4 ms     5 ms  10.0.0.1\n  3     *        *        *     Превышен интервал ожидания для запроса.\n  4    60 ms    61 ms    60 ms  8.8.8.8'); has('tracert', await L(), ['до узла 4', 'Узел 4: задержка выросла на 56', 'Узел 3 молчит']);
  await p.fill('#tr-v', 'HOST: pc   Loss%   Snt   Last   Avg  Best  Wrst StDev\n  1.|-- 10.0.0.1   0.0%   100    0.5   0.6   0.4   1.2   0.1\n  2.|-- 5.5.5.5   12.0%   100    9.5   9.6   9.4   10.2   0.1\n  3.|-- 8.8.8.8   11.0%   100    9.9   10.1   9.4   12.2   0.1'); has('mtr', await L(), ['Потери начинаются на узле 2', 'до узла 3']);
  p = await open('cms'); for (const c of ['wp', 'bx', 'jm', 'dr', 'oc']) { await pick(p, 'hcm', c); for (const a of ['hide', 'upd', 'lock']) { await pick(p, 'hca', a); if (a === 'lock') { await p.fill('#hc-ip', ''); t(c + ' без ip', await off(p, 'hc-out')); await p.fill('#hc-ip', '8.8.8.8'); has(c + ' lock', await tx(p, '#hc-out'), ['8.8.8.8 1;', c === 'dr' ? '"~*^0:' : '"~^0:']); } t(c + a, !(await off(p, 'hc-out')) && !/\{ip\}|@H/.test(await tx(p, '#hc-out'))); } }
  p = await open('robots-checker'); const V = async (b, path) => { await p.selectOption('#rt-b', b); await p.fill('#rt-p', path); return [await tx(p, '[data-rbt] [data-h]'), await tx(p, '[data-rbt] .p3o'), await tx(p, '[data-rbt] [data-c]')].join(' | '); };
  has('assets', await V('Googlebot', '/assets/main.css'), ['Закрыто', 'строка 4', 'Disallow: /assets/']); has('assets img', await V('Googlebot', 'https://example.ru/assets/img/a.png'), ['Можно', 'Allow: /assets/img/']);
  has('gptbot своя группа', await V('GPTBot', '/cart/'), ['Можно', 'своя группа']); has('claude', await V('ClaudeBot', '/x'), ['Закрыто']); has('robots.txt', await V('ClaudeBot', '/robots.txt'), ['Можно']);
  await p.fill('#rt-v', 'User-agent: Yandex\nDisallow: /*.pdf$\nAllow: /p\nDisallow: /p\n\nUser-Agent: *\nDisallow: /я/'); has('yandex pdf', await V('YandexBot', '/a/b.pdf'), ['Закрыто']); has('pdf?x', await V('YandexBot', '/a/b.pdf?x'), ['Можно']); has('ничья', await V('YandexBot', '/p'), ['Можно', 'Allow: /p']); has('кириллица', await V('Googlebot', '/%D1%8F/1'), ['Закрыто']);
  await p.fill('#rt-v', 'Disallow: /\nUser-agent: a\nUser-agent: Googlebot\nDisallow: /z'); has('без группы', await V('Googlebot', '/z'), ['Закрыто', 'Строка 1 не относится']); await p.fill('#rt-v', ''); has('пусто', await V('Googlebot', '/z'), ['Можно', 'пустой']);
  /* список адресов и CSV */
  p = await open('robots-checker'); const M = () => tx(p, '[data-rbm]'), rowsM = () => p.$$eval('[data-rbm] tbody tr', a => a.map(r => [...r.children].map(c => c.textContent)));
  has('список итог', await tx(p, '[data-rbm] [data-s]'), ['Googlebot: открыто 3, закрыто 3']); o = await rowsM(); t('список строки', o.length === 6 && o[4][1] === 'Закрыто' && o[4][2].includes('строка 4: Disallow: /assets/') && o[5][2].includes('Allow: /assets/img/') && o[0][2] === 'правила нет', o);
  await p.selectOption('#rt-b', 'ClaudeBot'); has('список следует за роботом', await tx(p, '[data-rbm] [data-s]'), ['ClaudeBot: открыто 0, закрыто 6']);
  await p.selectOption('#rt-b', ''); has('список без имени', await tx(p, '[data-rbm] [data-s]'), ['Сначала введите имя']); t('CSV закрыт', await p.$eval('[data-csv]', b => b.disabled)); await p.selectOption('#rt-b', 'Googlebot');
  await p.fill('#rt-m', '/robots.txt\n\nhttps://example.ru/cart/?a=1#x\n=cmd()\n/q"w;e\n<img src=x onerror=alert(1)>'); o = await rowsM(); t('список: ссылка, пустые строки, разметка', o.length === 5 && o[0][2] === 'всегда открыт' && o[1][1] === 'Закрыто' && o[4][0].startsWith('<img') && !(await p.$('[data-rbm] img')), o);
  const [dl] = await Promise.all([p.waitForEvent('download'), p.click('[data-csv]')]), csv = require('fs').readFileSync(await dl.path(), 'utf8'); t('CSV', csv.startsWith('\ufeff"Адрес";"Решение"') && csv.includes('"\'=cmd() → /=cmd()"') && csv.includes('"/q""w;e"') && csv.trim().split('\r\n').length === 6, csv);
  await p.fill('#rt-m', Array(250).fill('/cart/1').join('\n')); has('список обрезан', await M(), ['первые 200', 'закрыто 200']); await p.fill('#rt-m', ''); has('список пуст', await M(), ['хотя бы один адрес']); t('таблица скрыта', await p.$eval('[data-rbm] [data-w]', x => x.hidden));
  await p.fill('#rt-m', 'example.ru/cart/\nwww.example.ru/assets/a.css\npage.html\nexample.ru\nсайт.рф/cart/\nexample.ru:443/cart/\ncart/'); o = await rowsM(); t('адрес без https', o.map(r => r[1][0]).join('') === 'ЗЗММЗЗЗ' && o[0][0].endsWith('→ /cart/') && o[2][0].endsWith('→ /page.html') && o[3][0].endsWith('→ /'), o);
  has('одиночный без https', await V('Googlebot', 'example.ru/cart/'), ['Закрыто', 'строка 2', 'Проверяем путь /cart/']); no('с https без пометки', await V('Googlebot', 'https://example.ru/cart/'), ['Проверяем путь']);
  p = await open('traceroute'); await p.goto(`${base}/traceroute.html`); await p.route('**/*', r => r.abort()); const send = async v => p.evaluate(v => { const f = document.querySelector('[data-chk]'), i = f.querySelector('.chk__in'); i.value = v; let sent = true; const h = e => { sent = !e.defaultPrevented; e.preventDefault(); }; window.addEventListener('submit', h, { once: true }); f.requestSubmit(); return sent ? i.value : 'нет'; }, v);
  for (const v of ['10.0.0.1:80', '0.0.0.0', '100.64.0.1', '::1', '2001:db8::1', '192.168.0.1']) t('не уходит ' + v, await send(v) === 'нет', await send(v)); for (const [v, w] of [['https://example.ru:443/x', 'example.ru'], ['info@example.ru', 'example.ru'], ['8.8.8.8', '8.8.8.8'], ['100.128.0.1', '100.128.0.1']]) t('уходит ' + v, await send(v) === w, await send(v));
  p = await open('robots-checker');
  await p.fill('#rt-p', ''); has('пустой путь', await tx(p, '#rt-e'), ['Введите путь']);
  p = await open('ai-check'); o = await tx(p, '#po-out'); has('ии обучение', o, ['User-agent: GPTBot', 'Disallow: /', 'search=yes, ai-input=yes, ai-train=no']); no('ии поиск открыт', o, ['OAI-SearchBot']);
  await p.click('.tk:has([data-pol=train])'); no('все открыто', await tx(p, '#po-out'), ['Disallow']); await p.click('.tk:has([data-pol=search])'); has('поиск закрыт', await tx(p, '#po-out'), ['OAI-SearchBot', 'search=yes, ai-input=no']);
  /* случаи из независимого ревью 25.12.2026 */
  const dump = process.env.DUMP, fs = require('fs'), save = (n, s) => dump && fs.writeFileSync(`${dump}/${n}`, s);
  p = await open('ip'); await p.fill('#ac-ip', '8.8.8.8'); has('команда не ломает конфиг', await tx(p, '#ac-out'), ['# nginx -t']); await pick(p, 'aca', 'allow'); await pick(p, 'acs', 'ufw'); has('ufw udp', await tx(p, '#ac-out'), ['deny proto udp from any', 'allow proto udp from 8.8.8.8']);
  p = await open('http-status'); for (const k of ['gone', 'moved', 'maint', 'login', 'deny', 'limit', 'empty']) for (const s of ['nginx', 'php']) { await pick(p, 'scw', k); await pick(p, 'scs', s); save(`st-${k}.${s === 'php' ? 'php' : 'conf'}`, (s === 'php' ? '<?php\n' : '') + await tx(p, '#sc-out')); }
  p = await open('cms'); for (const c of ['wp', 'dr', 'jm', 'bx', 'oc']) { await pick(p, 'hcm', c); await pick(p, 'hca', 'hide'); o = await tx(p, '#hc-out'); if (/^\/\//.test(o)) save(`cms-${c}.php`, '<?php\n' + o.replace(/THEME/g, 'mytheme')); await pick(p, 'hca', 'lock'); await p.fill('#hc-ip', '8.8.8.8'); save(`lock-${c}.conf`, await tx(p, '#hc-out')); }
  p = await open('traceroute'); const T = async s => { await p.fill('#tr-v', s); return tx(p, '[data-trc] .p3o'); };
  has('mtr 100.0 без знака %', await T('  1.|-- 10.0.0.1   0.0%   100    0.5   0.6   0.4   1.2   0.1\n  2.|-- ???  100.0   100    0.0   0.0   0.0   0.0   0.0'), ['После узла 1']);
  o = await T(Array.from({ length: 30 }, (_, i) => `${i + 1}  10.0.0.${1 + i % 2}  5.0 ms  5.1 ms  5.2 ms`).join('\n')); has('петля', o, ['по кругу: 10.0.0.1, 10.0.0.2']); no('петля', o, ['доходит', 'Больших скачков']); t('письмо о петле', !(await off(p, 'tr-out')));
  o = await T('1  10.0.0.9  1.0 ms\n2  10.0.0.1  3000 ms !H'); has('!H', o, ['Узел 2 сообщает']); no('!H', o, ['доходит']);
  has('Windows недоступен', await T('  1    <1 ms    <1 ms    <1 ms  192.168.0.1\n  2  192.168.0.5  reports: Destination host unreachable.'), ['Узел 2 сообщает']);
  o = await T('1  10.0.0.9  1.0 ms 1.0 ms 1.0 ms\n2  8.8.8.8  9.0 ms * 9.1 ms'); has('одна потеря', o, ['слишком мало']); t('одна потеря: без письма', await off(p, 'tr-out'));
  p = await open('robots-checker'); const own = async (b, src, path) => { await p.selectOption('#rt-b', ''); await p.fill('#rt-o', b); await p.fill('#rt-v', src); await p.fill('#rt-p', path); return [await tx(p, '[data-rbt] [data-h]'), await tx(p, '[data-rbt] .p3o')].join(' | '); };
  const t0 = Date.now(); await own('Googlebot', 'User-agent: *\nDisallow: /' + '*a'.repeat(30) + '*b', '/' + 'a'.repeat(200)); t('звездочки не вешают вкладку', Date.now() - t0 < 1500, Date.now() - t0);
  has('кириллица длиннее', await own('Googlebot', 'User-agent: *\nDisallow: /акции\nAllow: /*.html', '/акции/a.html'), ['Закрыто']);
  has('YandexImages', await own('YandexImages', 'User-agent: Yandex\nDisallow: /img/\n\nUser-agent: *\nAllow: /', '/img/a.png'), ['Закрыто']);
  has('AdsBot', await own('AdsBot-Google', 'User-agent: *\nDisallow: /', '/a'), ['Можно', 'не читает группу *']);
  has('версия в имени', await own('Googlebot', 'User-agent: Googlebot/2.1\nDisallow: /z', '/z'), ['Закрыто']); has('ничья', await own('Googlebot', 'User-agent: *\nDisallow: /p\nAllow: /p', '/p'), ['Можно', 'такой же длины']);
  for (const [r, u, e] of [['/a*b$', '/axxb', 'Закрыто'], ['/a*b$', '/axxbc', 'Можно'], ['/a$', '/a', 'Закрыто'], ['/a$', '/ab', 'Можно'], ['/*ab*ab$', '/xab', 'Можно'], ['*.pdf', '/x.pdf', 'Закрыто'], ['/a*', '/abc', 'Закрыто'], ['/*?', '/x?y=1', 'Закрыто']]) has('маска ' + r + ' ' + u, await own('Googlebot', 'User-agent: *\nDisallow: ' + r, u), [e]);
  await br.close(); console.log('пройдено', ok, 'провалено', bad.length); bad.forEach(x => console.log(x));
})();
