/* Браузер: node tests/pack15.js 1440,390 (ONLY_LANG=ru|en). Нужны CHROME и AXE */
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const K = ['status-codes', 'headers', 'ports', 'dns-record', 'how-to', 'status-code', 'header', 'port', 'dns-soa', 'how-to-guide'], N = { 'status-codes': 56, headers: 45, ports: 83, 'dns-record': 10, 'how-to': 110 };
const FIND = { 'status-codes': ['503', 1], headers: ['x-frame-options', 1], ports: ['6379', 1], 'dns-record': ['CNAME', 1], 'how-to': ['DMARC', 1] };
(async () => {
  let ok = 0, bad = 0; const eq = (n, a, b) => { if (String(a) === String(b)) ok++; else { bad++; console.log('НАХОДКА', n, '|', String(a).slice(0, 240), '| ждали', b); } };
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  for (const w of (process.argv[2] || '1440,390').split(',').map(Number)) for (const l of process.env.ONLY_LANG ? [process.env.ONLY_LANG === 'en' ? '-en' : ''] : ['', '-en']) {
    const pg = await b.newPage({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' }), err = []; pg.on('pageerror', e => err.push(e.message)); pg.on('console', m => m.type() === 'error' && err.push(m.text()));
    let std = null;
    for (const k of ['ssl-error', ...K]) {
      await pg.goto('file://' + path.join(__dirname, '..', k + l + '.html')); const id = `${w} ${k}${l}`;
      const m = await pg.evaluate(() => { const c = s => { const e = document.querySelector(s), x = e && getComputedStyle(e); return e ? [x.fontSize, x.fontWeight, x.fontFamily.split(',')[0]].join() : ''; }; return { over: document.documentElement.scrollWidth - innerWidth, h1: c('main h1'), left: Math.round(document.querySelector('main h1').getBoundingClientRect().left), top: Math.round(document.querySelector('main .p10cr').getBoundingClientRect().top) }; });
      eq(id + ' прокрутка вбок', m.over <= 0, true);
      if (!std) { std = m; continue; } /* принятая страница волны 14 служит эталоном */
      eq(id + ' стандарт', [m.h1, m.left].join(), [std.h1, std.left].join()); eq(id + ' верх', m.top, std.top);
      eq(id + ' обрезано', await pg.evaluate(() => [...document.querySelectorAll('main b, main a, main h2, main h3, main td, main th, main button, main label')].filter(e => e.offsetParent && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline' && getComputedStyle(e).overflowX === 'visible').map(e => e.textContent.slice(0, 40)).slice(0, 3).join(' / ')), '');
      if (N[k]) {
        const vis = () => pg.locator('#l14 li:visible').count(); eq(id + ' всего', await vis(), N[k]);
        await pg.fill('#q14', FIND[k][0]); await pg.waitForTimeout(150); eq(id + ' поиск', (await vis()) >= FIND[k][1] && (await vis()) < N[k], true);
        /* слова из подсказки в самом поле обязаны что-то находить */
        for (const x of (await pg.getAttribute('#q14', 'placeholder')).replace(/^(Например|For example), /, '').split(/ или | or /)) { await pg.fill('#q14', x); await pg.waitForTimeout(150); eq(`${id} подсказка «${x}»`, (await vis()) > 0, true); }
        if (k === 'ports') { await pg.fill('#q14', l ? 'port 443' : 'порт 443'); await pg.waitForTimeout(150); eq(id + ' порт словом: точный номер первым', (await pg.locator('#l14 li:visible .kb-num').first().textContent()), '443'); }
        await pg.fill('#q14', 'ъъъ'); await pg.waitForTimeout(150); eq(id + ' пусто', [await vis(), await pg.locator('#e14').isVisible()].join(), '0,true'); await pg.locator('#c14').click(); eq(id + ' сброс', await vis(), N[k]);
        const g = pg.locator('[data-g14]').nth(2); const n = +(await g.locator('small').textContent()); await g.click(); eq(id + ' раздел', await vis(), n);
      } else {
        eq(id + ' вопросы', await pg.locator('.kb-faq details').count() >= 4, true); const tb = pg.locator('.p10m').first();
        if (await tb.count()) { await tb.locator('.seg__b').nth(1).focus(); await pg.keyboard.press('Enter'); eq(id + ' вкладки', [await tb.locator('[data-msgv]').nth(0).isVisible(), await tb.locator('[data-msgv]').nth(1).isVisible()].join(), 'false,true'); }
      }
      await pg.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; })); await pg.addScriptTag({ path: process.env.AXE });
      const r = await pg.evaluate(() => axe.run(document.querySelector('main'), { preload: false, runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })); eq(id + ' axe', r.violations.map(v => v.id + ': ' + v.nodes.slice(0, 2).map(n => n.target).join(' , ')).join('; '), '');
    }
    eq(`${w}${l} консоль`, err.join('; '), ''); await pg.close();
  }
  await b.close(); console.log(`pack15: ${ok} прошло, ${bad} находок`); process.exit(bad ? 1 : 0);
})();
