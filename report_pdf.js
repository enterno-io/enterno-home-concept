// PDF из reports/*.html. NODE_PATH=<playwright> CHROME=<путь> node report_pdf.js [имя...]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), dir = path.join(__dirname, 'reports');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  const names = process.argv.slice(2).length ? process.argv.slice(2) : fs.readdirSync(dir).filter((f) => f.endsWith('.html')).map((f) => f.slice(0, -5));
  for (let k = 0; k < names.length; k += 4) await Promise.all(names.slice(k, k + 4).map(async (n) => {
    const p = await b.newPage();
    await p.goto('file://' + path.join(dir, n + '.html'));
    await p.evaluate(() => document.fonts.ready);
    const title = await p.title();
    // в подвале своих стилей страницы нет, поэтому оформление задано здесь
    const foot = `<div style="width:100%;padding:0 14mm;display:flex;justify-content:space-between;font:8px Arial;color:#5b6472"><span>${title}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`;
    await p.pdf({ path: path.join(dir, n + '.pdf'), format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: foot, margin: { top: '14mm', right: '14mm', bottom: '16mm', left: '14mm' }, tagged: true, outline: true });
    await p.close();
  }));
  await b.close();
})();
