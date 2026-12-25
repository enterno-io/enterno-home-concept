/* Рабочие блоки пятого пакета. node tests/pack5-blocks.js <база> [папка, куда сложить готовые тексты] */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), os = require('os');
const base = process.argv[2], dir = process.argv[3];
let n = 0, bad = 0;
const ok = (c, m, x) => { n++; if (!c) { bad++; console.log('НЕТ', m, x === undefined ? '' : JSON.stringify(x).slice(0, 300)); } };
const save = (f, t) => dir && fs.writeFileSync(path.join(dir, f), t);
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--no-sandbox'] });
  for (const l of process.env.P5_LANG ? [process.env.P5_LANG === 'en' ? '-en' : ''] : ['', '-en']) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true }), errs = [], out = [];
    const p = await ctx.newPage();
    p.on('pageerror', e => errs.push(e.message)); p.on('request', r => { if (!r.url().startsWith(base) && !/^(blob|data):/.test(r.url())) out.push(r.url()); });
    const go = k => p.goto(`${base}/${k}${l}.html`), T = s => p.textContent('#more ' + s), rows = () => p.$$eval('#more [data-l] li', x => x.map(y => y.textContent).join('\n'));
    const off = s => p.$eval(`[data-copy="${s}"]`, x => x.disabled), pick = (name, v) => p.check(`input[name="${name}"][value="${v}"]`, { force: true });

    await go('uptime-calc');
    ok(/43 (мин|min) 12/.test(await T('[data-big]')), 'sla: 43:12 сразу', await T('[data-big]')); await p.fill('#up-l', '38\n14'); ok(/8 (мин|min) 48/.test(await T('[data-h]')), 'sla: нарушение на 8:48', await T('[data-h]'));
    await p.fill('#own-in', '99.5'); await p.press('#own-in', 'Enter');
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
    /* первый экран: до кнопки пример, после кнопки свой ответ на экране, без прокрутки руками */
    const har = path.join(os.tmpdir(), `p5-own${l}.har`), press = '#check button[type="submit"]';
    fs.writeFileSync(har, JSON.stringify({ log: { entries: [{ time: 5, request: { url: 'https://a.example/?token=SEKRET1', headers: [{ name: 'Cookie', value: 'SEKRET2' }] }, response: { status: 200, headers: [], content: {} }, timings: {} }] } }));
    const IN = [['uptime-calc', '99.95', /21 (мин|min) 36/], ['password-generator', 'wifi', /^.{23}$/], ['ip-calc', '10.0.0.0/8', /16[\s ,]777[\s ,]214/], ['cron-tester', '0 9 * * 1-5', /По будням|On weekdays/], ['har', har, /./]];
    for (const [w, h] of [[1440, 900], [390, 844], [360, 740]]) for (const [k, v, re] of IN) {
      await p.setViewportSize({ width: w, height: h }); await go(k);
      ok(await p.isVisible('.sl__hero .sx:not(#mine)') && !(await p.isVisible('#mine')), `${k} ${w}: до кнопки пример`);
      const b0 = await p.$eval(press, x => Math.round(x.getBoundingClientRect().bottom)); ok(b0 <= h, `${k} ${w}: кнопка на первом экране`, b0);
      if (k === 'har') await p.setInputFiles('#own-in', v); else if (k === 'password-generator') await p.selectOption('#own-in', v); else await p.fill('#own-in', v);
      await p.click(press); await p.waitForSelector('#mine', { state: 'visible' });
      await p.waitForFunction(() => { const y = document.querySelector('#own-v').getBoundingClientRect().top; const was = window.__y; window.__y = y; return was === y; }, null, { polling: 120 });
      const r = await p.evaluate(() => { const q = s => document.querySelector('#mine ' + s), a = q('.own__b .btn').getBoundingClientRect(), hd = document.querySelector('header').getBoundingClientRect(); return { v: q('#own-v').textContent, top: Math.round(q('#own-v').getBoundingClientRect().top), act: Math.round(a.bottom), rows: q('[data-rows]').children.length, f: document.activeElement.id, reg: !!q('.a-guest a[href*="/register"]') }; });
      ok(re.test(r.v), `${k} ${w}: ответ`, r); ok(r.top >= 60 && r.act <= h, `${k} ${w}: ответ и кнопка действия видны`, r); ok(r.rows > 0 && r.f === 'own-h' && r.reg, `${k} ${w}: подробности, фокус, регистрация`, r);
      ok(!(await p.isVisible('.sl__hero .sx:not(#mine)')), `${k} ${w}: примера больше нет`);
    }
    await p.setViewportSize({ width: 1280, height: 900 });
    const [dw] = await Promise.all([p.waitForEvent('download'), p.click('[data-dl-own]')]); ok(!/SEKRET/.test(fs.readFileSync(await dw.path(), 'utf8')), 'har: чистая копия из карточки'); fs.unlinkSync(har);
    await go('password-generator'); await p.click(press); const w1 = await p.textContent('#own-v'); await p.click('[data-again-own]'); await p.waitForFunction(x => document.querySelector('#own-v').textContent !== x, w1); ok(await p.textContent('#own-v') === await T('#pw-out'), 'пароль: карточка и блок ниже совпадают');
    await p.click(press); ok(await p.textContent('#own-v') !== w1, 'пароль: повторное нажатие дает новый');
    for (const v of ['phr', 'hand', 'srv', 'site', 'mgr']) { await p.selectOption('#own-in', v); await p.click(press); await p.waitForTimeout(30); ok(await p.textContent('#own-v') === await T('#pw-out'), 'пароль: первый экран ' + v); }
    await p.selectOption('#own-in', 'site'); await p.click(press); await p.waitForTimeout(30); ok(/Правила|rules/.test(await p.textContent('#own-h')) && !(await p.isVisible('[data-again-own]')), 'пароль: правила сайта без «создать другой»');
    for (const [k, v] of [['uptime-calc', '120'], ['ip-calc', '1.2.3.4/33'], ['cron-tester', '0 0 * * * *'], ['cron-tester', '']]) { await go(k); await p.fill('#own-in', v); await p.click(press); await p.waitForTimeout(30); ok(await p.textContent('#chk-err') && !(await p.isVisible('#mine')) && await p.getAttribute('#own-in', 'aria-invalid') === 'true', `${k}: ошибка у поля «${v}»`); }
    await go('har'); await p.click(press); ok(await p.textContent('#chk-err') && !(await p.isVisible('#mine')), 'har: без файла'); await p.setInputFiles('#own-in', { name: 'b.har', mimeType: 'application/json', buffer: Buffer.from('{') }); await p.click(press); await p.waitForFunction(() => document.querySelector('#chk-err').textContent); ok(!(await p.isVisible('#mine')), 'har: битый файл у поля');
    await go('ip-calc'); await p.click('[data-ex="10.0.0.0/8"]'); await p.waitForTimeout(30); ok(/10\.0\.0\.0\/8/.test(await p.textContent('[data-in]')), 'сеть: пример сразу дает ответ');
    await p.goto(`${base}/ip-calc${l}.html?q=10.0.0.0/8`); await p.waitForTimeout(60); ok(await p.isVisible('#mine'), 'сеть: ссылка открывает ответ');
    await p.goto(`${base}/cron-tester${l}.html?view=result`); await p.fill('#own-in', '*/5 * * * *'); await p.click(press); await p.waitForTimeout(60); ok(await p.isVisible('#mine') && await p.inputValue('#own-in') === '*/5 * * * *', 'cron: ответ с экрана «после проверки»');
    /* успех, затем ошибка: прошлый ответ не остается */
    const seen = () => p.isVisible('#mine'), wait = () => p.waitForTimeout(40);
    for (const [k, good, wrong] of [['ip-calc', '10.0.0.0/8', '1.2.3.4/33'], ['uptime-calc', '99', ''], ['cron-tester', '0 3 * * *', '61 * * * *']]) {
      await go(k); await p.fill('#own-in', good); await p.click(press); await wait(); ok(await seen(), k + ': ответ');
      await p.fill('#own-in', wrong); await p.click(press); await wait(); ok(!(await seen()) && await p.isVisible('.sl__hero .sx:not(#mine)') && await p.textContent('#chk-err'), k + ': после ошибки старого ответа нет');
      await p.fill('#own-in', good); await p.click(press); await wait();
      const f0 = { 'ip-calc': '#ip-q', 'uptime-calc': '#up-p', 'cron-tester': '#cr-e' }[k];
      await p.fill(f0, 'x'); await wait(); ok(!(await seen()), k + ': ошибка в блоке ниже убирает ответ');
      await p.fill(f0, good); await wait(); ok(await seen() && await p.inputValue('#own-in') === good, k + ': исправили, ответ вернулся');
      for (const v of ['progress', 'error']) { await p.click(`.stw [data-view="${v}"]`); ok(!(await seen()), `${k} ${v}: без готового ответа`); }
    }
    await go('cron-tester'); await p.fill('#cr-c', 'x;y'); await p.fill('#own-in', '0 3 * * *'); await p.click(press); await wait(); ok(await seen() && !(await p.textContent('#chk-err')), 'cron: путь ниже не мешает расписанию');
    await go('ip-calc'); await pick('ipo', 'nginx'); await p.fill('#own-in', '0.0.0.0/0'); await p.click(press); await wait(); ok(await seen(), 'сеть: /0 считается и при выбранном nginx');
    const one = { name: 'my.har', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify({ log: { entries: [{ time: 5, request: { url: 'https://a.example/', headers: [] }, response: { status: 500, headers: [], content: {} }, timings: {} }] } })) };
    await go('har'); await p.setInputFiles('#own-in', one); await p.click(press); await p.waitForSelector('#mine', { state: 'visible' }); await p.click('[data-sample]'); await wait(); ok(!(await seen()), 'har: пример не выдаем за файл пользователя');
    await p.setInputFiles('#own-in', one); await p.click(press); await p.waitForSelector('#mine', { state: 'visible' }); await p.setInputFiles('#own-in', { name: 'b.har', mimeType: 'application/json', buffer: Buffer.from('{') }); await p.click(press); await p.waitForFunction(() => document.querySelector('#chk-err').textContent); ok(!(await seen()), 'har: битый второй файл убирает прошлый отчет');
    await p.goto(`${base}/ip-calc${l}.html?q=10.0.0.0/8`); await p.waitForTimeout(80); ok(await seen() && await p.evaluate(() => document.activeElement.id !== 'own-h' && scrollY === 0), 'сеть: ссылка не уводит фокус');
    await go('password-generator'); await p.fill('#pw-n', '40'); await p.click(press); await wait(); ok((await p.textContent('#own-v')).length === 40, 'пароль: своя длина сохраняется');
    await pick('pwp', 'wifi'); await wait(); ok(await p.inputValue('#own-in') === 'wifi', 'пароль: место совпадает с блоком ниже'); ok(await p.getAttribute('#own-h', 'aria-describedby') === 'own-s', 'пароль: вслух не зачитываем');
    for (const [a, re] of [['free', /pricing/], ['guest', /register/]]) { await p.goto(`${base}/dns${l}.html?view=result&acct=${a}`); ok(re.test(await p.$eval(`.rh .sbs.a-${a} a`, x => x.offsetParent ? x.href : '')), 'предложение в карточке: ' + a); }
    await p.goto(`${base}/dns${l}.html?view=result&acct=paid`); ok(await p.$$eval('.rh .sbs', x => x.every(y => !y.offsetParent)), 'предложение: платному не показываем');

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
