// node tests/pack10.js <ширины> [снимки: каталог]. Открывает файлы с локального сервера (сам его поднимает).
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const ROOT = path.join(__dirname, '..'), AXE = fs.readFileSync(process.env.AXE || require.resolve('axe-core/axe.min.js'), 'utf8');
const WS = (process.argv[2] || '1440,390').split(',').map(Number), SHOT = process.argv[3];
const MT = { html: 'text/html', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', woff2: 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MT[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
const A = ['guest', 'free', 'trial', 'paid'].map(x => 'acct=' + x), PG = { pricing: [...A, 'acct=guest&per=y'], monitoring: ['acct=guest', 'acct=paid'], integrations: ['acct=guest'], 'integration-telegram': ['acct=guest'], 'integration-slack': ['acct=guest'], upgrade: ['from=free', 'from=trial', 'from=starter', 'from=pro', 'from=pro&to=starter', 'from=starter&to=business&per=y'], payment: ['paid', 'pending', 'failed', 'none', 'unknown', 'signed_out'].map(x => 'state=' + x) };
const bad = []; let runs = 0, ok = 0;
const eq = (n, a, b) => { if (a === b) ok++; else bad.push(`БЛОК ${n}: «${a}» ≠ «${b}»`); };
srv.listen(0, '127.0.0.1', async () => {
  const B = `http://127.0.0.1:${srv.address().port}/`, br = await chromium.launch({ executablePath: process.env.CHROME });
  for (const w of WS) for (const l of process.env.ONLY_LANG ? [process.env.ONLY_LANG === 'en' ? '-en' : ''] : ['', '-en']) {
    const ctx = await br.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' }), pg = await ctx.newPage(); let cur = '';
    pg.on('console', m => { if (m.type() === 'error') bad.push(cur + ' консоль ' + m.text()); }); pg.on('pageerror', e => bad.push(cur + ' ' + e)); pg.on('response', r => { if (r.status() >= 400) bad.push(cur + ' ' + r.status() + ' ' + r.url()); });
    pg.on('request', r => { if (!r.url().startsWith(B) && !r.url().startsWith('data:')) bad.push(cur + ' внешний запрос ' + r.url()); });
    for (const [k, qs] of Object.entries(PG)) for (const s of qs) {
      cur = `${w} ${k}${l}?${s}`; await pg.goto(`${B}${k}${l}.html?${s}`, { waitUntil: 'load' }); runs++;
      const r = await pg.evaluate(en => {
        const out = [], de = document.documentElement, scr = el => { for (let p = el.parentElement; p; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflowX)) return 1; };
        if (de.scrollWidth > de.clientWidth) out.push('прокрутка вбок ' + de.scrollWidth);
        for (const el of document.querySelectorAll('main *')) {
          if (!el.checkVisibility({ visibilityProperty: true }) || el.closest('svg,.sr')) continue; const b = el.getBoundingClientRect(), t = el.textContent.trim();
          if (b.width && (b.right > de.clientWidth + 1 || b.left < -1) && !scr(el)) out.push('за краем ' + el.className + ' ' + t.slice(0, 30));
          if (!el.children.length && t && b.width > 1) { const g = document.createRange(); g.selectNodeContents(el); const x = g.getBoundingClientRect(); if (x.right > b.right + 2 && !scr(el)) out.push('не влезает ' + el.tagName + '.' + el.className + ' ' + t.slice(0, 40)); if (en && /[А-Яа-я]/.test(t)) out.push('кириллица ' + t.slice(0, 40)); }
        }
        if ([...document.querySelectorAll('h1')].filter(x => x.checkVisibility()).length !== 1) out.push('h1 не один');
        return [...new Set(out)].slice(0, 6);
      }, !!l);
      r.forEach(x => bad.push(cur + ' ' + x));
      if (w === 1440 || w === 390) { await pg.addScriptTag({ content: AXE }); (await pg.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map(v => v.id + ': ' + v.nodes.slice(0, 3).map(n => n.target).join(' , ')))).forEach(x => bad.push('axe ' + cur + ' ' + x)); }
      if (SHOT && !l && (s === qs[0] || k === 'payment' && s === 'state=failed' || s === 'from=starter')) await pg.screenshot({ path: `${SHOT}/${k}-${s.replace(/\W/g, '_')}-${w}.png`, fullPage: true });
    }
    // блоки
    const T = s => pg.locator(s).first().textContent().then(x => x.replace(/\u00a0/g, ' ').trim()), en = !!l; cur = `${w} блоки${l}`;
    const N = en ? ['Scout', 'Explorer', 'Pioneer', 'Navigator', 'Captain', 'Commander'] : ['«Разведчик»', '«Следопыт»', '«Пионер»', '«Штурман»', '«Капитан»', '«Командующий»'];
    await pg.goto(`${B}pricing${l}.html`); eq('подбор 50/1', await T('#pkr-n'), N[3]);
    await pg.evaluate(() => { const f = document.getElementById('pk'); f.elements.intv.value = '5'; f.elements.mon.value = '8'; f.dispatchEvent(new Event('change', { bubbles: true })); }); eq('подбор 8/5', await T('#pkr-n'), N[0]);
    await pg.fill('#pk-mon', '60'); eq('подбор 60/5', await T('#pkr-n'), N[2]); eq('цена', await T('#pkr-p'), en ? '$9' : '490 ₽');
    await pg.locator('.pkr [data-per=y]').click(); eq('цена за год', await T('#pkr-p'), en ? '$91' : '4 116 ₽');
    await pg.fill('#pk-mon', '-5'); eq('минус', await T('#pkr-n'), N[0]); await pg.fill('#pk-mon', ''); eq('пусто', await T('#pkr-n'), N[0]);
    const rows = () => pg.locator('#mx tbody tr:visible').count(), r0 = await rows(); await pg.locator('#mx-diff').check(); eq('только различия', (await rows()) < r0, true);
    if (w < 761) eq('колонок на телефоне', await pg.locator('#mx thead th:visible').count(), 3);
    await pg.goto(`${B}monitoring${l}.html`); eq('время', await T('#spd-o'), en ? '2-3 minutes' : '2-3 минуты'); await pg.fill('#mf-u', 'x'); await pg.locator('#mf button').click(); eq('ошибка адреса', (await T('#mf-e')).length > 10, true); await pg.fill('#mf-u', 'https://My.site/a'); await pg.keyboard.press('Enter'); eq('свой сайт', await T('#ol-host'), 'my.site'); eq('карточка', await pg.locator('#ol-r').isVisible(), true);
    await pg.goto(`${B}integrations${l}.html`); const c = () => pg.locator('.ich:visible').count(); eq('все каналы', await c(), 19); await pg.locator('.p10seg [data-g=duty]').click(); eq('дежурным', await c(), 3); await pg.fill('#iq', en ? 'slack' : 'слак'); eq('поиск', await c(), 1); await pg.fill('#iq', 'zzz'); eq('пусто показано', await pg.locator('#ice').isVisible(), true); await pg.locator('#ic-x').click(); eq('сброс', await c(), 19); await pg.locator('[data-msg=up]').click(); eq('сообщение', await pg.locator('[data-msgv=up]').isVisible(), true);
    await pg.goto(`${B}integration-telegram${l}.html`); eq('копия закрыта', await pg.locator('#tg-b').isDisabled(), true); await pg.fill('#tg-e', 'a@b.ru'); eq('команда', await T('#tg-c'), '/link a@b.ru');
    await pg.goto(`${B}integration-slack${l}.html`); await pg.fill('#sl-u', 'https://hooks.slack.com.evil.ru/services/a/b'); await pg.keyboard.press('Enter'); eq('чужой адрес', await pg.locator('#sl-m.is-bad').count(), 1); await pg.fill('#sl-u', 'https://hooks.slack.com/services/T1/B1/x'); await pg.keyboard.press('Enter'); eq('верный адрес', await pg.locator('#sl-m.is-ok').count(), 1);
    await pg.goto(`${B}upgrade${l}.html?from=starter`); eq('дни сгорят', await pg.locator('#up-days.is-warn').count(), 1); eq('дата и одна точка', /20\d\d( г)?\.( |$)/.test(await T('#up-days')) && !/\.\./.test(await T('#up-days')), true); await pg.locator('input[name=to][value=starter]').check(); eq('дни сохранятся', await pg.locator('#up-days.is-ok').count(), 1); await pg.locator('.stw [data-v=pro]').click(); eq('понижение: к оплате нельзя', await pg.locator('#up-go').isVisible(), false); eq('понижение: поддержка', await pg.locator('#up-ask').isVisible(), true);
    const hdr = () => pg.evaluate(() => { const w = document.createTreeWalker(document.querySelector('header'), 4), a = []; while (w.nextNode()) a.push(w.currentNode.data); return a.filter(x => !/(с тарифа|from) /i.test(x)).join(' '); }), rum = () => pg.evaluate(() => /(с тарифа «Штурман»|from “Navigator”)/i.test(document.querySelector('header').textContent)), PL = en ? ['Pioneer', 'Navigator'] : ['Пионер', 'Штурман'];
    for (const [fr, yes, no, mon] of [['starter', PL[0], PL[1], 75], ['pro', PL[1], PL[0], 150], ['starter', PL[0], PL[1], 75]]) { await pg.locator(`.stw [data-v=${fr}]`).click(); const h = await hdr(); eq('шапка ' + fr, [h.includes(yes), h.includes(no), new RegExp((en ? 'of ' : 'из ') + mon + '(?!\\d)').test(h)].join(), 'true,false,true'); eq('условие RUM в меню ' + fr, await rum(), true); }
    await pg.goto(`${B}upgrade${l}.html?from=trial&to=starter`); eq('пробный: ниже нельзя', [await pg.locator('#up-go').isVisible(), await pg.locator('#up-ask').isVisible()].join(), 'false,true');
    await pg.goto(`${B}pricing${l}.html?acct=trial`); eq('пробный: кнопка Пионера ведет к понижению', await pg.locator('[data-buy=starter]').getAttribute('href').then(x => /from=trial#down$/.test(x)), true);
    await pg.goto(`${B}pricing${l}.html`); await pg.evaluate(() => { const f = document.getElementById('pk'); f.elements.intv.value = '5'; f.elements.mon.value = '1'; }); await pg.fill('#pk-team', '1'); eq('один коллега', await T('#pkr-n'), N[3]);
    await pg.goto(`${B}upgrade${l}.html?to="]x`); eq('чужой параметр', await pg.locator('input[value=pro]').isChecked(), true);
    await pg.goto(`${B}payment${l}.html?state=pending`); eq('ожидание без повтора', await pg.locator('.pmt:visible a[href*=upgrade]').count(), 0);
    await ctx.close();
  }
  await br.close(); srv.close(); const u = {}; bad.forEach(x => { const k = x.replace(/^(axe )?\d+ /, '$1'); (u[k] = u[k] || []).push(x.match(/\d+/)[0]); });
  Object.entries(u).slice(0, 45).forEach(([k, v]) => console.log([...new Set(v)].join('/'), k.slice(0, 260))); console.log(`страниц ${runs}, блоки ${ok}, находок ${bad.length}`); process.exit(bad.length ? 1 : 0);
});
