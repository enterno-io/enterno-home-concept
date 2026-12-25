/* Рабочие блоки пятого пакета. node tests/pack5-blocks.js <база> [папка, куда сложить готовые тексты] */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), os = require('os');
const base = process.argv[2], dir = process.argv[3];
let n = 0, bad = 0;
const ok = (c, m, x) => { n++; if (!c) { bad++; console.log('НЕТ', m, x === undefined ? '' : JSON.stringify(x).slice(0, 300)); } };
const save = (f, t) => dir && fs.writeFileSync(path.join(dir, f), t);
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--no-sandbox'] });
  for (const l of ['', '-en']) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true }), errs = [], out = [];
    const p = await ctx.newPage();
    p.on('pageerror', e => errs.push(e.message)); p.on('request', r => { if (!r.url().startsWith(base) && !/^(blob|data):/.test(r.url())) out.push(r.url()); });
    const go = k => p.goto(`${base}/${k}${l}.html`), T = s => p.textContent('#more ' + s), rows = () => p.$$eval('#more [data-l] li', x => x.map(y => y.textContent).join('\n'));
    const off = s => p.$eval(`[data-copy="${s}"]`, x => x.disabled), pick = (name, v) => p.check(`input[name="${name}"][value="${v}"]`, { force: true });

    await go('uptime-calc');
    ok(/43 (мин|min) 12/.test(await T('[data-big]')), 'sla: 43:12 сразу', await T('[data-big]')); await p.fill('#up-l', '38\n14'); ok(/8 (мин|min) 48/.test(await T('[data-h]')), 'sla: нарушение на 8:48', await T('[data-h]'));
    await p.fill('#up-p', '99.5'); await p.press('#up-p', 'Enter');
    ok(await p.inputValue('#up-p') === '99.5' && /2 (ч|h) 44/.test(await T('[data-h]')), 'sla: форма передала 99.5, запас 2:44', await T('[data-h]'));
    ok(p.url().endsWith(`uptime-calc${l}.html`), 'sla: страница не ушла', p.url());
    await p.fill('#up-p', '120');
    ok(await T('#up-e') && await off('up-out'), 'sla: 120% не принято'); await p.fill('#up-p', '99.9');
    await p.fill('#up-l', 'abc'); ok(await T('#up-e') && await off('up-out'), 'sla: плохой простой закрывает копирование');
    await p.fill('#up-l', '1:05'); ok(/1 (ч|h) 5/.test(await rows()), 'sla: 1:05 это час пять', await rows());
    await p.goto(`${base}/uptime-calc${l}.html?q=99.99`); ok(await p.inputValue('#up-p') === '99.99', 'sla: ?q= подставлен');

    await go('password-generator');
    const a = await T('#pw-out'); await p.click('[data-new]'); const c = await T('#pw-out');
    ok(a.length === 24 && c.length === 24 && a !== c, 'пароль: 24 знака, новый другой', [a.length, c.length]);
    for (const [v, re] of [['hand', /^[^l1o0OI]{5}(-[^l1o0OI]{5}){3}$/], ['wifi', /^.{23}$/], ['srv', /^[A-Za-z0-9+/]{43}=$/], ['phr', /^[a-z]+(-[a-z]+){5}$/]]) { await pick('pwp', v); ok(re.test(await T('#pw-out')), 'пароль: ' + v, await T('#pw-out')); }
    await pick('pwp', 'wifi'); await p.fill('#pw-n', '53'); ok(await off('pw-out'), 'пароль: Wi-Fi не длиннее 63');
    await pick('pwp', 'site'); ok(/800-63B/.test(await T('[data-h]')) && !(await p.isVisible('#pw-n')), 'пароль: правила сайта');

    await pick('pwp', 'mgr'); await p.uncheck('[data-sym]', { force: true }); ok(/^[A-Za-z0-9]{24}$/.test(await T('#pw-out')), 'пароль: без знаков');
    await p.$eval('[data-r]', x => { x.value = 40; x.dispatchEvent(new Event('input', { bubbles: true })); }); ok((await T('#pw-out')).length === 40 && await p.inputValue('#pw-n') === '40', 'пароль: ползунок');
    /* первый экран: ответ виден без прокрутки и нажатий */
    for (const [w, h] of [[1440, 900], [390, 844], [360, 740]]) for (const [k, sel] of [['uptime-calc', '[data-big]'], ['password-generator', '[data-copy="pw-out"]'], ['ip-calc', '[data-big]'], ['cron-tester', '[data-big]'], ['har', '#hr-f'], ['schema-checker', '#check button']]) {
      await p.setViewportSize({ width: w, height: h }); await go(k); const r = await p.$eval(sel, x => ({ b: Math.round(x.getBoundingClientRect().bottom), t: x.textContent })); ok(r.b <= h && (k === 'har' || r.t), `первый экран ${k} ${w}`, r);
    }
    await p.setViewportSize({ width: 1280, height: 900 });

    for (const k of ['password-generator', 'cron-tester']) for (const v of ['progress', 'error']) { await p.goto(`${base}/${k}${l}.html?view=${v}`); ok(!(await p.isVisible('#more')) && await p.isVisible(v === 'error' ? '.v-err' : '.v-prg'), `${k} ${v}: без готового ответа`); }

    await go('protocol-test');
    for (const s of ['new', 'old', 'apache']) { await pick('prs', s); save(`pr-${s}${l}.conf`, await T('#pr-out')); ok(/http2|h2/.test(await T('#pr-out')), 'протокол: ' + s); }
    ok(await p.$eval('[data-h3]', x => x.disabled), 'протокол: HTTP/3 закрыт для Apache');
    await p.fill('#pr-d', 'a b;rm'); ok(await T('#pr-e') && await off('pr-out'), 'протокол: мусор не принят');

    await go('ip-calc');
    for (const [q, re] of [['198.51.100.8/30', /198\.51\.100\.9 – 198\.51\.100\.10/], ['10.0.0.0/31', /RFC|служебных|reserved/], ['2001:db8::/48', /65[\s ,]?536/]]) { await p.fill('#ip-q', q); ok(re.test(await rows()), 'сеть: ' + q, await rows()); }
    for (const q of ['0.0.0.255/24/1', '10.0.0.0 255.0.255.0', '10.0.0.0 0.0.0.255', '1.2.3.4/33']) { await p.fill('#ip-q', q); ok(await T('#ip-e') && await off('ip-out'), 'сеть: отказ ' + q); }
    await p.fill('#ip-q', '192.168.1.77/24'); await pick('ipo', 'nginx'); ok(/\^~ \/admin\/[\s\S]*allow 192\.168\.1\.0\/24;/.test(await T('#ip-out')), 'сеть: nginx'); save(`ip-nginx${l}.conf`, await T('#ip-out'));
    await p.fill('#ip-q', '0.0.0.0/0'); ok(await off('ip-out'), 'сеть: /0 не открываем всему интернету');

    await go('schema-checker');
    ok(/priceCurrency/.test(await T('#sc-out')), 'разметка: нет валюты');
    await p.fill('#sc-v', '{"@context":"https://schema.org","@type":"Product","name":"x","offers":{"@type":"Offer","price":"1","priceCurrency":"RUB"}}'); ok(!/priceCurrency/.test(await rows()), 'разметка: полная');
    await p.fill('#sc-v', '{"@type":'); ok(await T('#sc-e') && await off('sc-out'), 'разметка: битый JSON');
    await p.fill('#sc-v', '<b>x</b>'); ok(await T('#sc-e'), 'разметка: HTML без блока');

    await go('api-latency');
    save(`al${l}.sh`, await T('#al-out')); ok(/330/.test(await T('[data-h]')), 'api: 330 мс на сервере');
    await p.check('[data-tok]', { force: true }); ok(/read -rs TOKEN/.test(await T('#al-out')), 'api: токен спрашивает команда'); save(`al-tok${l}.sh`, await T('#al-out'));
    await p.fill('#al-u', 'https://x.example/"$(id)'); const u = await T('#al-out'); ok(!/\$\(id\)/.test(u), 'api: подстановки нет', u);
    await p.fill('#al-u', 'a;b{}.ru'); ok(await off('al-out'), 'api: имя со знаками не принято');
    await p.fill('#al-v', 'мусор'); ok(await T('#al-e2'), 'api: мусор в замерах');

    await go('cron-tester');
    for (const s of ['cron', 'systemd', 'k8s', 'quartz']) { await pick('crw', s); save(`cr-${s}${l}.txt`, await T('#cr-out')); ok((await T('#cr-out')).length > 10, 'cron: ' + s); }
    await pick('crw', 'k8s'); await p.fill('#cr-e', '0 3 * * 7'); ok(/schedule: "0 3 \* \* 0"/.test(await T('#cr-out')), 'cron: k8s воскресенье 0');
    await p.fill('#cr-e', '0 0 13 * 5'); ok(/13 числа или по пятницам|day 13 .* or on Friday/.test(await T('[data-big]')), 'cron: словами', await T('[data-big]')); ok(/любого|either/.test(await T('[data-h]')), 'cron: число или день недели');
    for (const q of ['0 0 * * * *', '@reboot', '0 0 L * *', '61 * * * *']) { await p.fill('#cr-e', q); ok(await T('#cr-e2') && await off('cr-out'), 'cron: отказ ' + q); }
    await p.fill('#cr-e', '0 0 30 2 *'); ok(/никогда|never/.test(await T('[data-h]')), 'cron: 30 февраля');
    await p.fill('#cr-e', '0 * * * *'); await pick('crw', 'cron'); await p.fill('#cr-c', '/a;rm -rf /'); ok(await off('cr-out'), 'cron: путь с командой не принят');

    await go('har');
    const f = path.join(os.tmpdir(), 'p5-test.har'), bk = path.join(os.tmpdir(), 'p5-bad.har'); fs.writeFileSync(bk, '{');
    fs.writeFileSync(f, JSON.stringify({ log: { entries: [{ time: 5, request: { url: 'https://a.example/?token=SEKRET1', headers: [{ name: 'Cookie', value: 'SEKRET2' }], cookies: [], queryString: [{ name: 'token', value: 'SEKRET1' }], postData: { text: 'SEKRET3' } }, response: { status: 200, headers: [], cookies: [], content: { text: 'SEKRET4' } }, timings: {} }] } }));
    ok(await p.evaluate(() => { const d = new DataTransfer(); d.items.add(new File(['{}'], 'x.har')); const e = new DragEvent('drop', { dataTransfer: d, bubbles: true, cancelable: true }); document.querySelector('#h1').dispatchEvent(e); return e.defaultPrevented; }), 'har: промах мимо рамки'); await p.setInputFiles('#hr-f', f); await p.waitForFunction(() => /p5-test/.test(document.querySelector('[data-name]').textContent));
    const [d] = await Promise.all([p.waitForEvent('download'), p.click('[data-dl]')]), clean = fs.readFileSync(await d.path(), 'utf8');
    ok(!/SEKRET/.test(clean) && JSON.parse(clean).log.entries.length === 1 && d.suggestedFilename() === 'p5-test-clean.har', 'har: копия чистая', clean.slice(0, 200));
    ok(!/SEKRET/.test(await T('#hr-out')), 'har: в письме секретов нет');
    await p.setInputFiles('#hr-f', bk); await p.waitForFunction(() => document.querySelector('#hr-e').textContent); ok(await p.$eval('[data-dl]', x => x.disabled), 'har: битый файл');
    await p.click('[data-sample]'); ok(!(await T('#hr-e')) && /5|Cookie/.test(await rows()), 'har: пример вернулся');
    fs.unlinkSync(f); fs.unlinkSync(bk);

    ok(!errs.length, 'ошибок страницы нет', errs); ok(!out.length, 'наружу запросов нет', out);
    await ctx.close();
  }
  await b.close(); console.log(`${n - bad} из ${n}`); process.exit(bad ? 1 : 0);
})();
