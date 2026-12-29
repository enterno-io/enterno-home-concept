/* Сбои, рейтинги, поиск, FAQ, шпаргалки, отчет: node tests/pack19.js 1440,390 (ONLY_LANG=ru|en, PART=base|act, KEYS=страницы через запятую, SHOTS=каталог) */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const KEYS = process.env.KEYS ? process.env.KEYS.split(',') : ['outages', 'outage-service', 'ratings', 'rating-hosting', 'rating-provider', 'search', 'faq', 'cheatsheets', 'state-of-web-security', 'yandex-stack'];
const langs = process.env.ONLY_LANG ? [process.env.ONLY_LANG === 'en' ? '-en' : ''] : ['', '-en'];
const widths = (process.argv[2] || '1440,390').split(',').map(Number);
const PART = process.env.PART || '';
let ok = 0;
let bad = 0;
const t = (n, v, x = '') => { if (v) { ok++; return; } bad++; console.log('НАХОДКА', n, String(x).slice(0, 260)); };
const std = () => ['.p10cr', 'main h1', '.p10h .lead'].map(s => { const e = document.querySelector(s); const y = getComputedStyle(e); return [y.fontSize, y.fontWeight, y.color, Math.round(e.getBoundingClientRect().left)].join(); }).join('|');

(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const axe = fs.readFileSync(process.env.AXE, 'utf8');
  for (const w of widths) for (const l of langs) {
    const c = await b.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' });
    const p = await c.newPage();
    p.setDefaultTimeout(90000);
    const err = [];
    p.on('pageerror', e => err.push(e.message));
    p.on('console', m => m.type() === 'error' && err.push(m.text()));
    await c.route('**/*', r => /^(file|data):/.test(r.request().url()) ? r.continue() : (err.push('сеть ' + r.request().url()), r.abort()));
    const go = (k, q = '') => p.goto('file://' + path.join(__dirname, '..', k + l + '.html') + q);
    if (PART !== 'act') {
      await go('about');
      const ref = await p.evaluate(std);
      for (const k of KEYS) {
        await go(k);
        if (process.env.SHOTS) await p.screenshot({ path: `${process.env.SHOTS}/${k}${l}-${w}.png`, fullPage: true });
        const s = await p.evaluate(std);
        t(k + ' стандарт', s === ref, s + ' ≠ ' + ref);
        const m = await p.evaluate(() => {
          const all = q => [...document.querySelectorAll(q)];
          const ids = all('[id]').map(e => e.id);
          return { side: document.documentElement.scrollWidth - innerWidth, h1: all('h1').length, dup: ids.filter((e, i) => ids.indexOf(e) !== i), no: all('main a[href^="#"]').map(a => a.getAttribute('href')).filter(h => !document.getElementById(h.slice(1))), 
            small: all('main button, main a, main summary, main input:not([type=checkbox])').filter(e => e.checkVisibility() && e.getBoundingClientRect().height < 24 && !e.closest('.p10cr, p, dd, li > span, .p10l')).map(e => e.textContent.trim().slice(0, 30)),
            ld: all('script[type="application/ld+json"]').map(e => { try { return JSON.parse(e.textContent)['@type']; } catch (x) { return 'БИТО'; } }), hrefs: all('main a[href$=".html"]').map(a => a.getAttribute('href')) };
        });
        t(k + ' прокрутка вбок', m.side <= 0, m.side); t(k + ' один h1', m.h1 === 1); t(k + ' повтор id', !m.dup.length, m.dup); t(k + ' якоря', !m.no.length, m.no); t(k + ' inline style', !/<main[\s\S]*style="[\s\S]*<\/main>/.test(fs.readFileSync(path.join(__dirname, '..', k + l + '.html'), 'utf8'))); t(k + ' мелкие цели', !m.small.length, m.small.slice(0, 6).join(';'));
        t(k + ' разметка', !m.ld.includes('БИТО') && (k === 'search' ? !m.ld.length : m.ld.includes('BreadcrumbList')), m.ld);
        t(k + ' файлы', m.hrefs.every(h => fs.existsSync(path.join(__dirname, '..', h))), m.hrefs.filter(h => !fs.existsSync(path.join(__dirname, '..', h))));
        await p.evaluate(axe);
        const v = await p.evaluate(() => axe.run('main', { preload: false, runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] }).then(r => r.violations.map(x => x.id + ' ' + x.nodes.length + ' ' + x.nodes[0].target)));
        t(k + ' axe', !v.length, v.join('; '));
      }
    }
    if (PART !== 'base') {
      const vis = q => p.locator(q + ':visible').count();
      await go('outages'); const n = await vis('[data-fl] [data-q]'); await p.fill('#of-q', 'mts'); t('сбои поиск', await vis('[data-fl] [data-q]') === 1);
      await p.fill('#of-q', 'ьеы'); t('сбои раскладка', await vis('[data-fl] [data-q]') === 1); await p.fill('#of-q', 'zzzz'); t('сбои пусто', await vis('#of-0') === 1); await p.click('#of-x'); t('сбои сброс', await vis('[data-fl] [data-q]') === n);
      await p.click('[data-k=bank]'); t('сбои раздел', await vis('[data-fl] [data-q]') === 5);
      for (const [s, r] of [['up', 1], ['down', 1], ['block', 1], ['stale', 0]]) { await go('outage-service', '?state=' + s); t('сервис ' + s, await p.locator('#me-n').count() === 1 && await p.locator('.spg[data-s=' + s + ']').count() === 1, r); }
      await go('outage-service'); await p.click('[data-me]'); t('жалоба', await p.getAttribute('[data-me]', 'aria-disabled') === 'true');
      await go('rating-hosting'); t('рейтинг 27', await vis('.o-p') === 27); await p.locator('[name=f][value=sla_comp]').check(); await p.locator('[name=t][value=cloud]').check(); const c1 = await vis('.o-p'); t('рейтинг фильтр', c1 > 0 && c1 < 27, c1); await p.click('[type=reset]'); await p.waitForTimeout(80); t('рейтинг сброс', await vis('.o-p') === 27);
      await p.click('.o-my summary'); await p.fill('#w-network', '0'); const top = await p.locator('.o-p__b b').evaluateAll(x => x.map(e => +e.textContent)); t('свои веса', top.every((x, i) => !i || top[i - 1] >= x), top); await p.fill('#w-network', '15'); t('вес по умолчанию', await p.locator('.o-p__b b').first().textContent() === '81');
      for (const [q, k] of [['502', 'code'], ['ssl', 'tool'], ['ыыд', 'tool'], [l ? 'port 443' : 'порт 443', 'port'], [l ? 'certificate' : 'сертификаты', 'error']]) { await go('search', '?q=' + encodeURIComponent(q)); t('поиск ' + q, await vis('#os-l li') > 0 && await vis('[data-kind=' + k + ']') === 1, await p.textContent('#os-h')); }
      await go('search', '?q=https://shop.example/a'); t('поиск адрес', await vis('.os-dom a') === 5); await go('search', '?q=qqqzzz'); t('поиск пусто', await vis('#os-0') === 1); await go('search', '?q=%3Cimg%20src=x%20onerror=alert(1)%3E'); t('поиск без разметки', await p.locator('#os-r img').count() === 0);
      for (const q of l ? ['is telegram down?', 'how to redirect http to https', 'what is dns?'] : ['как настроить nginx', 'что такое dns?', 'телеграм не работает', 'ютуб']) { await go('search', '?q=' + encodeURIComponent(q)); t('фраза ' + q, await vis('#os-l li') > 0, await p.textContent('#os-h')); if (/tele|теле/.test(q)) t('первый ' + q, /Telegram/.test(await p.locator('#os-l a').first().textContent())); }
      for (const q of ['nginx.conf', '999.999.999.999']) { await go('search', '?q=' + q); t('не адрес ' + q, await vis('.os-dom') === 0); } await go('search', '?q=8.8.8.8'); t('ip', await vis('.os-dom') === 1);
      await go('search', '?q=dns&type=constructor'); t('чужой раздел', await vis('#os-l li') > 0);
      await go('search', '?q=dns'); await p.evaluate(axe); const av = await p.evaluate(() => axe.run('main', { preload: false }).then(r => r.violations.filter(x => x.id !== 'region').map(x => x.id + ' ' + x.nodes[0].target))); t('axe выдача', !av.length, av.join('; '));
      await go('outages'); await p.fill('#of-q', l ? 'telegram' : 'телеграм'); t('сбои синоним', await vis(l ? '#world tbody tr' : '[data-fl] [data-q]') === 1 && await vis('#of-0') === 0, await p.textContent('#of-n'));
      await go('faq', '?cat=mail'); t('faq раздел', await vis('.of-gr') === 1); await p.fill('#of-q', 'dmarc'); t('faq поиск', await vis('.faq__i') >= 1);
      await go('cheatsheets'); await p.fill('#ch-h', 'https://Shop.example/x'); t('домен', (await p.textContent('#cs')).includes('shop.example') && !(await p.textContent('#cs')).includes('https://example.com')); t('домен в правиле', (await p.textContent('#cs')).includes('shop\\.example') && !(await p.textContent('#cs')).includes('example\\.com')); await p.fill('#ch-h', 'a"b'); t('домен проверка', await p.getAttribute('#ch-h', 'aria-invalid') === 'true' && (await p.textContent('#cs')).includes('example.com'));
      await go('state-of-web-security'); await p.locator('#you-f input').first().check(); t('сравнение', /58[.,]2/.test(await p.textContent('#you-r li')));
    }
    t('ошибки' + l + w, !err.length, [...new Set(err)].join('; '));
    await c.close();
  }
  await b.close();
  console.log('pack19', PART || 'все', process.env.ONLY_LANG || 'ru,en', widths.join(), ok, 'прошло,', bad, 'находок');
  process.exit(bad ? 1 : 0);
})();
