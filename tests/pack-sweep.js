// Проход по страницам инструментов: ширины × состояния, переполнение, консоль, axe, кириллица в EN.
// NODE_PATH=/root/oknarosta-project/tools/pw/node_modules node tests/pack-sweep.js <база> <страницы через запятую> [ширины] [axe:0|1]
const { chromium } = require('playwright');
const fs = require('fs');
const [base, keys, ws = '1440,1024,768,390,360', withAxe = '1'] = process.argv.slice(2);
const AXE = fs.readFileSync('/root/mba-site-audits-project/tools/node_modules/axe-core/axe.min.js', 'utf8');
const ST = [['guest', 'landing'], ['guest', 'progress'], ['guest', 'result'], ['free', 'result'], ['paid', 'result'], ['guest', 'error'], ['guest', 'limit'], ['free', 'limit'], ['paid', 'limit']];
(async () => {
  const br = await chromium.launch({ executablePath: process.env.CHROME || '/root/.cache/ms-playwright/chromium-1140/chrome-linux/chrome' });
  const bad = []; let runs = 0, ax = 0;
  const jobs = []; for (const w of ws.split(',').map(Number)) for (const key of keys.split(',')) for (const lang of ['', '-en']) jobs.push([w, key, lang]);
  const one = async ([w, key, lang]) => {
    const ctx = await br.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' }), pg = await ctx.newPage(), errs = [];
    pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    pg.on('pageerror', e => errs.push(String(e)));
    pg.on('requestfailed', r => { if (!/ERR_ABORTED/.test(r.failure().errorText)) errs.push('запрос ' + r.url()); });
    pg.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
    for (const [a, v] of ST) {
      await pg.goto(`${base}/${key}${lang}.html?acct=${a}&view=${v}`, { waitUntil: 'load' }); runs++;
      const r = await pg.evaluate(en => {
        const strip = el => { for (let p = el.parentElement; p; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflowX)) return true; return false; };
        const wide = el => { const g = document.createRange(); g.selectNodeContents(el); const t = g.getBoundingClientRect(), b = el.getBoundingClientRect(); return b.width > 1 && t.right > b.right + 2; };
        const out = [], de = document.documentElement, vis = el => el.checkVisibility && el.checkVisibility({ visibilityProperty: true });
        if (de.scrollWidth > de.clientWidth) out.push('прокрутка вбок ' + de.scrollWidth);
        for (const el of document.querySelectorAll('main *')) {
          if (!vis(el) || el.closest('pre,textarea,svg,.sr,.prs')) continue;
          const b = el.getBoundingClientRect();
          if (b.width && (b.right > de.clientWidth + 1 || b.left < -1) && !strip(el)) out.push('за краем: ' + el.className + ' «' + el.textContent.trim().slice(0, 30) + '»');
          if (!el.children.length && el.textContent.trim() && wide(el)) out.push('не влезает: ' + el.tagName + '.' + el.className + ' «' + el.textContent.trim().slice(0, 40) + '»');
          if (en && !el.children.length && /[А-Яа-я]/.test(el.textContent) && el.textContent.trim() !== 'Русский') out.push('кириллица «' + el.textContent.trim().slice(0, 40) + '»');
        }
        if (en) for (const el of document.querySelectorAll('main [data-t],main [aria-label],main [placeholder]')) for (const k of ['data-t', 'aria-label', 'placeholder']) { const m = /[А-Яа-я]{2,}/.exec(el.getAttribute(k) || ''); if (m) out.push('кириллица в ' + k + ': ' + m[0]); }
        return [...new Set(out)].slice(0, 6);
      }, lang === '-en');
      if (r.length) bad.push(`${w} ${key}${lang} ${a}/${v}: ${r.join(' | ')}`);
      if (withAxe === '1' && (w === 1440 || w === 390) && !(a === 'paid')) {
        await pg.addScriptTag({ content: AXE }); ax++;
        const x = await pg.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map(q => q.id + ':' + q.nodes.map(n => n.target.join(' ')).slice(0, 2).join(' , ')));
        if (x.length) bad.push(`axe ${w} ${key}${lang} ${a}/${v}: ${x.join(' ; ')}`);
      }
    }
    if (errs.length) bad.push(`консоль ${w} ${key}${lang}: ${[...new Set(errs)].slice(0, 4).join(' | ')}`);
    await ctx.close();
  };
  await Promise.all(Array.from({ length: 5 }, async () => { while (jobs.length) await one(jobs.shift()); }));
  await br.close();
  console.log(`прогонов ${runs}, axe ${ax}, находок ${bad.length}`);
  bad.slice(0, 80).forEach(b => console.log(b));
})();
