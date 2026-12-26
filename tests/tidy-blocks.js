// Ровность страниц: повтор заголовка, пустоты в карточках и счетчиках, тесные плашки, список проверок на телефоне.
// node tests/tidy-blocks.js <база> <страницы через запятую>  (до 9 страниц за раз)
const { chromium } = require('playwright');
(async () => {
  const [base, keys] = process.argv.slice(2), bad = []; let n = 0;
  const br = await chromium.launch({ executablePath: process.env.CHROME, args: ['--renderer-process-limit=1'] });
  for (const w of [1440, 390]) {
    const p = await br.newPage({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' });
    for (const k of keys.split(',')) for (const l of ['', '-en']) {
      await p.goto(`${base}/${k}${l}.html?acct=guest&view=result`);
      const r = await p.evaluate(w => {
        const o = [], vis = e => e.checkVisibility(), box = x => { const g = document.createRange(); g.selectNodeContents(x); return g.getBoundingClientRect(); };
        const st = document.querySelector('.rh .sx__st'), by = document.querySelector('.rh .sx__by');
        if (st && by && by.textContent.trim().startsWith(st.textContent.trim())) o.push('заголовок итога повторен');
        for (const g of document.querySelectorAll('main .gr')) if (vis(g)) for (const s of g.querySelectorAll('.gr__l,.gr__s')) if (s.textContent.trim() && !s.querySelector('.sr')) {
          const b = g.getBoundingClientRect(), c = box(s); if (Math.min(c.left - b.left, b.right - c.right) < 4.5) o.push('тесная плашка «' + s.textContent + '»');
        }
        for (const t of document.querySelectorAll('.tly')) if (vis(t) && t.getBoundingClientRect().right - t.lastElementChild.getBoundingClientRect().right > 30) o.push('дыра в счетчиках');
        if (w < 600) for (const t of document.querySelectorAll('.dt tbody tr')) if (vis(t) && getComputedStyle(t).borderLeftWidth !== '0px') { o.push('карточки в списке проверок'); break; }
        if (w > 960) for (const c of document.querySelectorAll('main .frame')) {
          const b = c.getBoundingClientRect(); if (!vis(c) || b.height < 150 || b.width < 200) continue;
          let m = 0; for (const e of c.querySelectorAll('*')) if (vis(e)) { if (/^(img|svg|canvas|input|textarea|button|pre)$/i.test(e.tagName)) m = Math.max(m, e.getBoundingClientRect().bottom); else for (const x of e.childNodes) if (x.nodeType === 3 && x.data.trim()) m = Math.max(m, box(x).bottom); }
          if (b.bottom - m > 130) o.push(`пусто ${Math.round(b.bottom - m)}px «${c.textContent.trim().slice(0, 30)}»`);
        }
        return [...new Set(o)];
      }, w);
      n++; if (r.length) bad.push(`${w} ${k}${l}: ${r.join(' | ')}`);
    }
    await p.close();
  }
  await br.close(); console.log(`страниц ${n}, находок ${bad.length}`); bad.forEach(b => console.log(b)); process.exit(bad.length ? 1 : 0);
})();
