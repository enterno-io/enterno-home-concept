// Проход по всем экранам и вкладкам кабинета: переполнение, наложение текста, ошибки консоли, axe, кириллица в EN.
// NODE_PATH=/root/oknarosta-project/tools/pw/node_modules node tests/sweep.js <база> <страница> [ширины] [аккаунты] [axe:0|1]
// пример: node tests/sweep.js http://127.0.0.1:8814 dashboard-en.html 1440,390,360 free,trial,business,new,overdue 1
const { chromium } = require('playwright');
const fs = require('fs');
const [base, pageName, ws = '1440,390', accts = 'free,trial,business,new,overdue', withAxe = '0'] = process.argv.slice(2);
const VIEWS = ['overview', 'monitors', 'monitor', 'add', 'incidents', 'alerts', 'watch', 'status', 'reports', 'ai', 'team', 'billing', 'api', 'settings', 'referral', 'products', 'map', 'kit', 'logs', 'ips', 'cancel', 'twofa', 'onboarding', 'invite', 'inbox', 'support'];
const AXE = fs.readFileSync('/root/mba-site-audits-project/tools/node_modules/axe-core/axe.min.js', 'utf8');
const EN = /-en\.html/.test(pageName);

(async () => {
  const br = await chromium.launch({ executablePath: '/root/.cache/ms-playwright/chromium-1140/chrome-linux/chrome' });
  const bad = []; let runs = 0, axeRuns = 0;
  for (const w of ws.split(',').map(Number)) {
    const ctx = await br.newContext({ viewport: { width: w, height: 900 } });
    const pg = await ctx.newPage();
    const errs = [];
    pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    pg.on('pageerror', e => errs.push(String(e)));
    for (const a of accts.split(',')) {
      for (const v of VIEWS) {
        await pg.goto(`${base}/${pageName}?acct=${a}&view=${v}`, { waitUntil: 'load' });
        await pg.evaluate(() => localStorage.setItem('cab-tour', 'done'));
        const tabs = await pg.$$eval('.view:not([hidden]) [role=tab]', b => b.map(x => x.id));
        for (const t of [null, ...tabs.slice(1)]) {
          if (t) { await pg.click('#' + t).catch(() => {}); }
          runs++;
          const r = await pg.evaluate((EN) => {
            const out = [];
            const de = document.documentElement;
            if (de.scrollWidth > de.clientWidth + 1) out.push('горизонтальная прокрутка ' + de.scrollWidth);
            const vis = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden'; };
            for (const el of document.querySelectorAll('.view:not([hidden]) *')) {
              if (!vis(el) || el.closest('pre,.code,[data-scroll],.tbl-w,.tw,table')) continue;
              const cs = getComputedStyle(el);
              if (el.scrollWidth > el.clientWidth + 2 && cs.overflowX === 'visible' && el.children.length === 0 && el.textContent.trim().length > 2 && el.clientWidth > 0) {
                out.push('текст шире блока: ' + el.tagName.toLowerCase() + '.' + el.className + ' «' + el.textContent.trim().slice(0, 40) + '»');
              }
            }
            if (EN) {
              const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
              let n; while ((n = walker.nextNode())) {
                if (/[А-Яа-яЁё]/.test(n.nodeValue) && n.nodeValue.trim() !== 'Русский' && n.parentElement && vis(n.parentElement)) out.push('кириллица: «' + n.nodeValue.trim().slice(0, 50) + '»');
              }
              for (const el of document.querySelectorAll('[aria-label],[placeholder],[title],[data-tip]')) {
                for (const at of ['aria-label', 'placeholder', 'title', 'data-tip']) {
                  const val = el.getAttribute(at); if (val && /[А-Яа-яЁё]/.test(val)) out.push('кириллица в ' + at + ': «' + val.slice(0, 50) + '»');
                }
              }
            }
            return [...new Set(out)].slice(0, 8);
          }, EN);
          if (r.length) bad.push(`${w} ${a} ${v}${t ? '#' + t : ''}: ${r.join(' | ')}`);
          if (withAxe === '1' && w !== 360 && (a === 'business' || a === 'new')) {
            await pg.addScriptTag({ content: AXE });
            const res = await pg.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map(x => x.id + ':' + x.nodes.length));
            axeRuns++;
            if (res.length) bad.push(`axe ${w} ${a} ${v}${t ? '#' + t : ''}: ${res.join(', ')}`);
          }
        }
      }
    }
    if (errs.length) bad.push(`консоль ${w}: ${[...new Set(errs)].slice(0, 5).join(' | ')}`);
    await ctx.close();
  }
  await br.close();
  console.log(`прогонов ${runs}, axe ${axeRuns}, находок ${bad.length}`);
  for (const b of bad.slice(0, 80)) console.log(b);
})();
