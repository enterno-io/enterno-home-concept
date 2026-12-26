/* Выпадающие списки на страницах инструментов: вид, мышь, клавиатура, шторка на телефоне, связь с исходным select.
   node tests/dd-blocks.js <база> [папка для снимков] */
const { chromium } = require('playwright');
const B = process.argv[2], DIR = process.argv[3];
const PAGES = [['smtp-test', 'op-port', 'landing'], ['password-generator', 'own-in', 'landing'], ['cron-tester', 'cr-z', 'landing'], ['robots-checker', 'rt-b', 'landing'], ['seo-audit', 'af-c', 'result'],
  ['broken-links', 'op-mode', 'landing'], ['broken-links', 'fx-0', 'result'], ['redirects', 'op-ua', 'landing'], ['propagation', 'op-type', 'landing'], ['port-scanner', 'op-preset', 'landing']];
let n = 0, bad = 0;
const ok = (c, m) => { n++; if (!c) { bad++; console.log('НЕТ', m); } };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  for (const [w, h] of [[1440, 900], [390, 844]]) for (const lang of ['', '-en']) {
    const p = await b.newPage({ viewport: { width: w, height: h } }), errs = [];
    p.on('pageerror', e => errs.push(e.message));
    for (const [k, id, view] of PAGES) {
      const at = `${k}${lang} #${id} ${w}`;
      await p.goto(`${B}/${k}${lang}.html?acct=guest&view=${view}`);
      ok(await p.locator('main select:not(.uf-src)').count() === 0, at + ': остался системный список');
      const d = p.locator(`#${id} + .uf-s`);
      if (!await d.isVisible()) { ok(false, at + ': поле не видно'); continue; }
      await p.evaluate(s => scrollBy({ top: document.querySelector(`#${s} + .uf-s`).getBoundingClientRect().top - 250, behavior: 'instant' }), id);
      await p.waitForTimeout(120);
      const box = await d.boundingBox();
      ok(box.height >= 44, at + ': поле ниже 44');
      ok(await d.evaluate(e => !!e.firstChild.textContent && !!e.lastChild.textContent), at + ': нет имени или значения');
      await d.click(); await p.waitForTimeout(200);
      const s = await p.evaluate(i => { const e = document.querySelector('.uf-l'); if (!e) return null; const r = e.getBoundingClientRect(), q = document.getElementById(i);
        return { in: r.left >= 0 && r.right <= innerWidth + 1 && r.top >= 0 && r.bottom <= innerHeight + 1, n: e.querySelectorAll('.uf-l__o').length === q.options.length, sel: e.querySelectorAll('[aria-selected="true"]').length === 1, sheet: e.classList.contains('uf-l--sheet'), cut: [...e.querySelectorAll('.uf-l__o')].some(x => x.scrollWidth > x.clientWidth + 1), bg: getComputedStyle(e).backgroundColor }; }, id);
      if (!s) { ok(false, at + ': панель не открылась'); continue; }
      ok(s.in && s.n && s.sel && !s.cut && s.sheet === (w < 560) && !/, 0\)$/.test(s.bg), at + ': панель ' + JSON.stringify(s));
      if (DIR && !lang) await p.screenshot({ path: `${DIR}/dd-${k}-${id}-${w}.png` });
      const last = await p.evaluate(i => { const q = document.getElementById(i); window.chg = 0; q.addEventListener('change', () => window.chg++); return q.options.length - 1; }, id);
      await p.keyboard.press('End'); await p.keyboard.press('Enter');
      ok(await p.evaluate(([i, l]) => { const q = document.getElementById(i); return q.selectedIndex === l && window.chg >= 1 && q.nextSibling.lastChild.textContent === q.options[l].textContent.trim() && document.activeElement === q.nextSibling && !document.querySelector('.uf-l'); }, [id, last]), at + ': выбор с клавиатуры');
      await p.keyboard.press('ArrowDown'); const open = await p.locator('.uf-l').count(); await p.keyboard.press('Escape');
      ok(open === 1 && await p.locator('.uf-l').count() === 0, at + ': Escape');
      await d.click(); await p.locator('.uf-l__o').first().click();
      ok(await p.evaluate(i => document.getElementById(i).selectedIndex === 0, id), at + ': выбор мышью');
      await d.click(); await p.mouse.click(5, 5);
      ok(await p.locator('.uf-l').count() === 0, at + ': нажатие мимо');
      ok(await p.evaluate(([i, l]) => { const q = document.getElementById(i); q.selectedIndex = l; return q.nextSibling.lastChild.textContent === q.options[l].textContent.trim(); }, [id, last]), at + ': значение из скрипта');
    }
    ok(!errs.length, `ошибки на странице ${lang} ${w}: ${errs.join('; ')}`);
    await p.close();
  }
  await b.close();
  console.log(`списки: проверок ${n}, упало ${bad}`); process.exit(bad ? 1 : 0);
})();
