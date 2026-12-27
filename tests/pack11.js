// node tests/pack11.js <ширины> [снимки: каталог]. Общая часть как в tests/pack10.js, блоки свои.
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const ROOT = path.join(__dirname, '..'), AXE = fs.readFileSync(process.env.AXE || require.resolve('axe-core/axe.min.js'), 'utf8');
const WS = (process.argv[2] || '1440,390').split(',').map(Number), SHOT = process.argv[3];
const MT = { html: 'text/html', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', woff2: 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MT[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
const PG = { partners: ['guest', 'new', 'wait', 'ok', 'stop'].map(x => 'pst=' + x), referral: ['guest', 'new', 'some', 'limit'].map(x => 'rst=' + x), advertise: ['acct=guest'], 'api-docs': ['acct=guest', 'acct=paid'], 'mcp-server': ['acct=guest'], 'for-ai-agents': ['acct=guest'], badges: ['acct=guest'], 'chrome-extension': ['acct=guest'] };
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
      if (SHOT && !l && (s === qs[0] || s === 'pst=ok' || s === 'rst=some')) await pg.screenshot({ path: `${SHOT}/${k}-${s.replace(/\W/g, '_')}-${w}.png`, fullPage: true });
    }
    // блоки
    const T = s => pg.locator(s).first().textContent().then(x => x.replace(/\u00a0/g, ' ').trim()), en = !!l, go = k => pg.goto(`${B}${k}${l}.html`), V = s => pg.locator(s).isVisible(); cur = `${w} блоки${l}`;
    const send = async (id, v) => { await pg.fill(`#${id}-u`, v); await pg.locator(`#${id} button[type=submit]`).click(); };
    await go('partners'); eq('доход', await T('#pc-m'), en ? '$57 a month' : '4 470 ₽ в месяц'); await pg.fill('#pc-n', ''); eq('пусто', await T('#pc-m'), en ? '$0 a month' : '0 ₽ в месяц');
    await pg.fill('#pc-n', '10'); await pg.evaluate(() => { const x = document.getElementById('pc-d'); x.value = '6'; x.dispatchEvent(new Event('change', { bubbles: true })); }); eq('полгода', (await T('#pc-y')).includes(en ? '$342' : '26 820 ₽'), true);
    await pg.goto(`${B}partners${l}.html?pst=new`); await pg.locator('#af button').click(); eq('заявка: имя', (await T('#af-e')).length > 5, true); await pg.fill('#af-n', 'Studio'); await pg.fill('#af-m', 'x'); await pg.locator('#af button').click(); eq('заявка: почта', await pg.getAttribute('#af-m', 'aria-invalid'), 'true'); await pg.fill('#af-m', 'a@b.ru'); await pg.locator('#af button').click(); eq('заявка ушла', await V('.afk'), true);
    await pg.goto(`${B}partners${l}.html?pst=ok`); eq('кабинет', [await V('#pl'), await V('#cab')].join(), 'true,false'); await pg.locator('[data-copy=pl]').click(); await pg.waitForTimeout(100); eq('копия', await T('[data-copy=pl] span'), en ? 'Copied' : 'Скопировано');
    await go('referral'); await pg.fill('#rc-n', '20'); eq('предел', (await T('#rc-o')).startsWith('360'), true); eq('гость без ссылки', await V('#rl'), false); await pg.goto(`${B}referral${l}.html?rst=some`); eq('ссылка', await V('#rl'), true);
    await go('advertise'); await pg.fill('#ad-h', '<b>x</b>'); eq('объявление текстом', await T('#adv-h'), '<b>x</b>'); eq('цена', await T('#ad-p'), en ? '$1,320' : '165 871,20 ₽'); await pg.evaluate(() => { const x = document.getElementById('ad-f'); x.value = 'c'; x.dispatchEvent(new Event('change', { bubbles: true })); }); eq('цена ссылки', await T('#ad-p'), en ? '$70' : '8 796,20 ₽'); eq('формат в заявке', await pg.locator('#af-f').inputValue(), 'c');
    await pg.fill('#af-n', 'Имя'); await pg.fill('#af-m', 'a@b.ru'); await pg.locator('#af button[type=submit]').click(); eq('без согласия', await V('.afk'), false); await pg.locator('#af-c').check(); await pg.locator('#af button[type=submit]').click(); eq('с согласием', await V('.afk'), true); await pg.evaluate(() => { const x = document.getElementById('ad-f'); x.value = 'site'; x.dispatchEvent(new Event('change', { bubbles: true })); }); eq('формат после заявки', await T('#ad-p'), en ? '$1,320' : '165 871,20 ₽');
    await go('api-docs'); await send('ap', 'плохо'); eq('плохой адрес', (await T('#ap-e')).length > 5, true); await send('ap', 'https://my.site.ru/a?b=1'); eq('запрос', (await T('#ap-curl code')), 'curl "https://enterno.io/api/open/ssl?q=my.site.ru&format=json"'); eq('живой ответ', await V('#ap-go'), true);
    await pg.fill('#tq', 'webhook'); eq('поиск метода', await pg.locator('#tls li:visible').count(), 1); await pg.fill('#tq', 'щщщ'); eq('пусто в поиске', await V('#te'), true);
    await go('mcp-server'); eq('первые', await pg.locator('#tls li:visible').count(), 24); eq('имя в одну строку', await pg.locator('#tls code').evaluateAll(a => a.filter(x => x.offsetHeight > 30).length), 0); await pg.locator('#tm').click(); eq('инструментов', await pg.locator('#tls li:visible').count(), 67); await pg.locator('[data-tg=mon]').click(); eq('мониторы', await pg.locator('#tls li:visible').count(), 7);
    await go('for-ai-agents'); await send('ag', 'my.site.ru'); eq('задание', [(await T('#ag-p')).includes('open/ssl?q=my.site.ru'), await V('#ag-s')].join(), 'true,false'); await pg.evaluate(() => { const x = document.getElementById('ag-w'); x.value = 'watch'; x.dispatchEvent(new Event('change', { bubbles: true })); }); eq('монитор', (await T('#ag-p')).includes('monitor_create'), true);
    await go('badges'); await send('bg', 'my.site.ru'); eq('код', (await T('#bg-md code')).includes('domain=my.site.ru&type=ssl-days'), true); await pg.locator('[data-bs="2"]').click(); eq('плохой бейдж', await pg.getAttribute('#bg-p', 'aria-label'), 'SSL cert: expired'); await pg.fill('#bm-l', '<i>'); eq('подпись', await pg.getAttribute('#bm-p', 'aria-label'), '<i>: 99.95%');
    await go('chrome-extension'); await send('cx', 'my.site.ru'); eq('окно', [await T('#cx-n'), await V('#cx-o')].join(), 'my.site.ru,true');
    await ctx.close();
  }
  await br.close(); srv.close(); const u = {}; bad.forEach(x => { const k = x.replace(/^(axe )?\d+ /, '$1'); (u[k] = u[k] || []).push(x.match(/\d+/)[0]); });
  Object.entries(u).slice(0, 45).forEach(([k, v]) => console.log([...new Set(v)].join('/'), k.slice(0, 260))); console.log(`страниц ${runs}, блоки ${ok}, находок ${bad.length}`); process.exit(bad.length ? 1 : 0);
});
