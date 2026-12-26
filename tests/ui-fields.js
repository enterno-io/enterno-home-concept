/* Даты, ползунки, флажки, файлы и отсутствие системных элементов. node tests/ui-fields.js <база> [папка для снимков] */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const B = process.argv[2], DIR = process.argv[3];
let n = 0, bad = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log('НЕТ', m); } };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  for (const w of [1440, 390]) for (const l of ['', '-en']) {
    const p = await b.newPage({ viewport: { width: w, height: 900 } }), errs = []; p.on('pageerror', e => errs.push(e.message));
    const open = (k, v = 'result') => p.goto(`${B}/${k}${l}.html?acct=guest&view=${v}`), shot = async (sel, name) => { if (DIR && !l) await p.locator(sel).first().screenshot({ path: `${DIR}/ui-${name}-${w}.png` }).catch(() => {}); };
    const top = async sel => { await p.evaluate(s => scrollBy({ top: document.querySelector(s).getBoundingClientRect().top - 300, behavior: 'instant' }), sel); await p.waitForTimeout(120); };
    for (const [k, id, tm] of [['dns', 'mv-at', 1], ['propagation', 'et-at', 1], ['ttl-calc', 'tt-at', 1], ['whois', 'ics-t', 0]]) {
      const at = `${k}${l} ${w}`; await open(k); const D = `#${id}-d`, src = () => p.$eval('#' + id, e => e.value);
      if (tm) ok(await p.evaluate(d => { const a = document.querySelector(d), t = a.closest('.uf-w').querySelector('.uf-d__tm'); return Math.abs(a.getBoundingClientRect().top - t.getBoundingClientRect().top) < 2 && a.scrollWidth <= a.clientWidth; }, D), at + ': дата и время в одной строке');
      ok(await p.evaluate(([i, d]) => { const x = document.querySelector(d); return x.labels.length === 1 && document.getElementById(i).classList.contains('uf-src') && x.placeholder; }, [id, D]), at + ': подпись поля');
      await top(D); await p.fill(D, ''); await p.locator(D).pressSequentially('05032027'); await p.locator(D).blur();
      ok(await p.inputValue(D) === '05.03.2027' && (await src()).startsWith('2027-03-05'), at + ': ввод даты ' + await src());
      if (tm) { const T = `${D} >> xpath=../../input`; await p.fill(T, ''); await p.locator(T).pressSequentially('0930'); ok(await src() === '2027-03-05T09:30', at + ': время ' + await src()); }
      await p.fill(D, '31.02.2027'); await p.locator(D).blur();
      ok(await src() === '' && await p.getAttribute(D, 'aria-invalid') === 'true' && (await p.textContent(`${D}e`)).length > 5, at + ': неверная дата');
      await p.evaluate(([i, v]) => { const x = document.getElementById(i); x.value = v; x.dispatchEvent(new Event('input', { bubbles: true })); }, [id, tm ? '2027-01-15T10:00' : '2027-01-15']);
      ok((await p.waitForTimeout(30), await p.inputValue(D) === '15.01.2027' && await p.getAttribute(D, 'aria-invalid') === 'false'), at + ': значение из скрипта');
      await p.click(`${D} + button`); await p.waitForTimeout(150);
      const c = await p.evaluate(() => { const e = document.querySelector('.uf-c'); if (!e) return 0; const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight && e.querySelectorAll('[aria-selected]').length === 1 && e.contains(document.activeElement); });
      ok(c, at + ': календарь'); if (DIR && !l) await p.screenshot({ path: `${DIR}/ui-cal-${k}-${w}.png` });
      await p.keyboard.press('ArrowRight'); await p.keyboard.press('PageDown'); await p.keyboard.press('Enter');
      ok(await p.inputValue(D) === '16.02.2027' && (await src()).startsWith('2027-02-16') && !await p.locator('.uf-c').count(), at + ': выбор с клавиатуры ' + await src());
      await p.click(`${D} + button`); await p.keyboard.press('Escape'); ok(!await p.locator('.uf-c').count(), at + ': Escape');
    }
    for (const [k, id] of [['ping', 'sm-lat'], ['password-generator', '']]) {
      await open(k); const s = id ? '#' + id : 'main input[type=range]'; await top(s);
      const a = await p.$eval(s, e => e.style.getPropertyValue('--p')); await p.focus(s); await p.keyboard.press('End'); const z = await p.$eval(s, e => e.style.getPropertyValue('--p'));
      ok(a !== z && z === '100.0%', `${k}${l} ${w}: ползунок ${a} ${z}`); await shot(k === 'ping' ? '[data-bands]' : '.pwl', 'rng-' + k);
    }
    const f = path.join(__dirname, 'ui-fields.js');
    for (const [k, id, v] of [['har', 'own-in', 'landing'], ['og-preview', 'og-f', 'result']]) {
      await open(k, v); await top('#' + id); const nm = `.uf-f:has(#${id}) .uf-f__n`;
      ok(/не выбран|No file/.test(await p.textContent(nm)), `${k}${l} ${w}: пустой файл`); await shot(`.uf-f:has(#${id})`, 'file-' + k);
      await p.setInputFiles('#' + id, { name: 'a.har', mimeType: 'application/json', buffer: Buffer.from('{}') }); ok(await p.textContent(nm) === 'a.har', `${k}${l} ${w}: имя файла`);
      const c = await p.evaluate(i => { const e = document.getElementById(i), r = e.getBoundingClientRect(); return document.elementFromPoint(r.left + 80, r.top + r.height / 2) === e; }, id); ok(c, `${k}${l} ${w}: нажатие попадает в поле`);
    }
    await open('ssl'); const ch = p.locator('main input[type=checkbox]:visible').first(); await ch.scrollIntoViewIfNeeded(); const was = await ch.isChecked(); await ch.click();
    ok(await ch.isChecked() !== was && await ch.evaluate(e => getComputedStyle(e).appearance === 'none'), `ssl${l} ${w}: флажок`); await ch.evaluate(e => e.checked = true); await shot('.fxs, .fxp', 'chk');
    ok(!errs.length, `ошибки ${l} ${w}: ${errs.join('; ')}`); await p.close();
  }
  /* на каждой странице: ни одного видимого элемента с видом браузера */
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } }), dir = path.join(__dirname, '..');
  for (const f of fs.readdirSync(dir).filter(x => x.endsWith('.html') && !x.endsWith('-en.html') && fs.readFileSync(path.join(dir, x), 'utf8').includes('src="ui.js"'))) {
    await p.goto(`${B}/${f}?acct=guest&view=result`, { waitUntil: 'domcontentloaded' });
    const r = await p.evaluate(() => [...document.querySelectorAll('main select, main input')].filter(e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 2 && c.visibility !== 'hidden' && +c.opacity > .05 && (e.tagName === 'SELECT' || /^(date|datetime-local|time|month|week|color)$/.test(e.type) || (/^(checkbox|radio|range|file)$/.test(e.type) && c.appearance !== 'none')); }).map(e => e.id || e.type));
    ok(!r.length, `${f}: системные элементы ${r.join(',')}`);
  }
  await b.close(); console.log(`поля: проверок ${n}, упало ${bad}`); process.exit(bad ? 1 : 0);
})();
