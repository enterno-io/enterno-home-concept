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
            small: all('main button, main a, main summary, main input:not([type=checkbox]):not([type=radio])').filter(e => e.checkVisibility() && e.getBoundingClientRect().height < 24 && !e.closest('.p10cr, p, dd, li > span, .p10l') && !e.matches('.o-tl > a')).map(e => e.textContent.trim().slice(0, 30)),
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
      await p.click(l ? '[data-k=w-ai]' : '[data-k=bank]'); t('сбои раздел', await vis('[data-fl] [data-q]') === (l ? 4 : 5)); await p.click('[data-k=""]');
      const pinId = l ? 'claude' : 'sberbank'; await p.click(`[data-id=${pinId}] [data-pin]`); t('закрепить', await p.locator(`#mine [data-id=${pinId}]`).count() === 1 && await vis('#mine') === 1); t('фокус после закрепления', await p.evaluate(() => document.activeElement.hasAttribute('data-pin')));
      await p.selectOption('#o-sort', 'm'); t('сортировка', await vis('#o-flat .o-tl') === n - 1, await vis('#o-flat .o-tl')); await p.click('[data-view=rows]'); t('вид список', await vis('.is-rows') === 1); t('список вбок', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      await go('outages'); t('помнит выбор', await p.locator(`#mine [data-id=${pinId}]`).count() === 1 && await p.inputValue('#o-sort') === 'm' && await vis('.is-rows') === 1); await p.click(`#mine [data-pin]`); t('открепить', await vis('#mine') === 0 && await vis('[data-fl] [data-q]') === n); await p.evaluate(() => localStorage.clear());
      for (const [s, r] of [['up', 1], ['down', 1], ['block', 1], ['stale', 0]]) { await go('outage-service', '?state=' + s); t('сервис ' + s, await p.locator('#me-n').count() === 1 && await p.locator('.spg[data-s=' + s + ']').count() === 1, r); }
      await go('outage-service'); await p.click('[data-to=q2]'); await p.click('[data-n=q2] [data-to=q3]'); await p.click('[data-n=q3] [data-to=r3]'); t('диагностика', await vis('[data-n=r3]') === 1 && await vis('[data-n]') === 1); await p.click('[data-n=r3] [data-to=q1]'); t('диагностика заново', await vis('[data-n=q1]') === 1); await p.click('[data-me]'); t('жалоба', await p.getAttribute('[data-me]', 'aria-disabled') === 'true');
      await go('ratings'); await p.locator('[name=way][value=price]').check({ force: true }); t('приоритет', await vis('[data-way=price]') === 1 && await vis('[data-way]') === 1); await p.click('[data-way=price] .p10a'); await p.waitForURL(/rating-hosting/); t('приоритет в рейтинг', await p.inputValue('#rf-s') === 'price');
      for (const b of await p.locator('[data-ps]').all()) { await b.click(); const k = await vis('.o-p'); t('подборка', k > 0 && k < 27 && await b.getAttribute('aria-pressed') === 'true', k); }
      await go('rating-hosting', '?w=0-30-0'); t('веса из адреса', await p.inputValue('#w-security') === '30' && await p.inputValue('#w-network') === '0');
      await go('rating-hosting'); for (const s of ['hetzner', 'selectel', 'timeweb']) await p.locator(`[data-cmp][value=${s}]`).check(); t('не больше трех', await p.locator('[data-cmp]:not(:checked):not(:disabled)').count() === 0); await p.click('[data-cg]'); t('сравнение', await vis('#cmp-t thead th') === 3 && await vis('#cmp-t .is-best') > 2 && await vis('#tray') === 0);
      await p.evaluate(axe); const cv = await p.evaluate(() => axe.run('#cmp', { preload: false }).then(r => r.violations.filter(x => x.id !== 'region').map(x => x.id + ' ' + x.nodes[0].target))); t('axe сравнение', !cv.length, cv.join('; ')); await p.locator('#cmp [data-cx]').click(); t('сравнение закрыто', await vis('#cmp') === 0 && await p.locator('[data-cmp]:checked').count() === 0);
      await go('rating-provider'); await p.selectOption('#vs-s', 'hetzner'); t('против', /Hetzner/.test(await p.textContent('#vs-r')) && (await p.getAttribute('#vs-r a', 'href')).endsWith('?cmp=selectel,hetzner')); await p.click('#vs-r a'); await p.waitForURL(/cmp=/); t('сравнение из адреса', await vis('#cmp-t thead th') === 2);
      await go('rating-hosting'); t('рейтинг 27', await vis('.o-p') === 27); if (w < 1101) { t('фильтры свернуты', await vis('[name=f]') === 0); await p.click('#rf-o'); } await p.locator('[name=f][value=sla_comp]').check(); await p.locator('[name=t][value=cloud]').check(); const c1 = await vis('.o-p'); t('рейтинг фильтр', c1 > 0 && c1 < 27, c1); await p.click('[type=reset]'); await p.waitForTimeout(80); t('рейтинг сброс', await vis('.o-p') === 27);
      await p.click('.o-my summary'); await p.fill('#w-network', '0'); const top = await p.locator('.o-p__b b').evaluateAll(x => x.map(e => +e.textContent)); t('свои веса', top.every((x, i) => !i || top[i - 1] >= x), top); await p.fill('#w-network', '15'); t('вес по умолчанию', await p.locator('.o-p__b b').first().textContent() === '81');
      for (const [q, k] of [['502', 'code'], ['ssl', 'tool'], ['ыыд', 'tool'], [l ? 'port 443' : 'порт 443', 'port'], [l ? 'certificate' : 'сертификаты', 'error']]) { await go('search', '?q=' + encodeURIComponent(q)); t('поиск ' + q, await vis('#os-l li') > 0 && await vis('[data-kind=' + k + ']') === 1, await p.textContent('#os-h')); }
      await go('search', '?q=https://shop.example/a'); t('поиск адрес', await vis('.os-dom a') === 5); await go('search', '?q=qqqzzz'); t('поиск пусто', await vis('#os-0') === 1); await go('search', '?q=%3Cimg%20src=x%20onerror=alert(1)%3E'); t('поиск без разметки', await p.locator('#os-r img').count() === 0);
      for (const q of l ? ['is telegram down?', 'how to redirect http to https', 'what is dns?'] : ['как настроить nginx', 'что такое dns?', 'телеграм не работает', 'ютуб']) { await go('search', '?q=' + encodeURIComponent(q)); t('фраза ' + q, await vis('#os-l li') > 0, await p.textContent('#os-h')); if (/tele|теле/.test(q)) t('первый ' + q, /Telegram/.test(await p.locator('#os-b a:visible, #os-l a').first().textContent())); }
      for (const q of ['nginx.conf', '999.999.999.999']) { await go('search', '?q=' + q); t('не адрес ' + q, await vis('.os-dom') === 0); } await go('search', '?q=8.8.8.8'); t('ip', await vis('.os-dom') === 1);
      await go('search', '?q=dns&type=constructor'); t('чужой раздел', await vis('#os-l li') > 0);
      await go('search', '?q=dns'); await p.evaluate(axe); const av = await p.evaluate(() => axe.run('main', { preload: false }).then(r => r.violations.filter(x => x.id !== 'region').map(x => x.id + ' ' + x.nodes[0].target))); t('axe выдача', !av.length, av.join('; '));
      await go('outages'); await p.fill('#of-q', l ? 'telegram' : 'телеграм'); t('сбои синоним', await vis('[data-fl] [data-q]') === 1 && await vis('#of-0') === 0, await p.textContent('#of-n'));
      await go('faq', '?cat=mail'); t('faq раздел', await vis('.of-gr') === 1); await p.fill('#of-q', 'dmarc'); t('faq поиск', await vis('.faq__i') >= 1); await go('faq', '#q-ssl-1'); t('faq по ссылке', await p.locator('#q-ssl-1[open]').count() === 1);
      await p.fill('#ms', 'https://Shop.example/x'); t('свой сайт', (await p.getAttribute('#list a[data-chk]', 'href')).endsWith('?url=shop.example')); await p.fill('#ms', 'a"b'); await p.waitForTimeout(1000); t('свой сайт проверка', await p.getAttribute('#ms', 'aria-invalid') === 'true'); await p.fill('#ms', 'shop.example');
      await go('cheatsheets'); t('сайт перешел в шпаргалки', (await p.textContent('#cs-top')).includes('shop.example')); t('шпаргалки curl', await vis('.o-cm') === 48, await vis('.o-cm')); await p.fill('#of-q', 'gzip'); t('шпаргалки поиск по всем', await vis('.o-cm') > 0 && await vis('.of-gr[data-gr=htaccess]') > 0); await p.locator('.o-cm:visible [data-pin]').first().click(); t('моя команда', await vis('#mine .o-cm') === 1 && (await p.textContent('#o-all')).length > 10); await p.evaluate(() => localStorage.clear());
      await go('cheatsheets'); await p.fill('#ch-h', 'https://Shop.example/x'); t('домен', (await p.textContent('#cs')).includes('shop.example') && !(await p.textContent('#cs')).includes('https://example.com')); t('домен в правиле', (await p.textContent('#cs')).includes('shop\\.example') && !(await p.textContent('#cs')).includes('example\\.com')); await p.fill('#ch-h', 'a"b'); t('домен проверка', await p.getAttribute('#ch-h', 'aria-invalid') === 'true' && (await p.textContent('#cs')).includes('example.com'));
      await go('cheatsheets', '?cat=nginx'); const ng = await p.locator('.o-cm:visible').first().getAttribute('data-id'); await p.locator('.o-cm:visible [data-pin]').first().click(); await go('cheatsheets'); t('моя команда после возврата', await vis('#mine .o-cm') === 1, ng); await p.fill('#ch-h', 'shop.example'); t('моя команда после ввода домена', await vis('#mine .o-cm') === 1); await p.evaluate(() => localStorage.clear());
      await go('rating-hosting', '?cmp=hetzner,selectel&f=http3'); const same = await p.evaluate(() => [...document.querySelectorAll('.o-p[data-s=hetzner] .o-p__d dd span')].map(e => e.textContent).join() === [...document.querySelectorAll('#cmp-t tbody tr')].slice(1, 4).map(r => r.children[1].firstChild.textContent).join()); t('баллы карточки и сравнения', same); await p.evaluate(() => { document.querySelector('.o-p[data-s=hetzner]').hidden = true; }); await p.locator('#cmp [data-cx]').click(); t('фокус после закрытия', await p.evaluate(() => document.activeElement !== document.body));
      await go('yandex-stack'); await p.click('[data-ct="3"]'); t('путь клиента', await vis('[data-cp="3"]') === 1 && await vis('[data-cp]') === 1); t('набор магазина', /^7 /.test(await p.textContent('#set-r'))); await p.fill('#kit-n', '5'); t('тариф на 35', l ? /Pioneer/.test(await p.textContent('#set-r')) : /Пионер/.test(await p.textContent('#set-r')), await p.textContent('#set-r')); await p.selectOption('#kit-i', '1'); t('тариф раз в минуту', /1.?490|\$19/.test(await p.textContent('#set-r')), await p.textContent('#set-r')); await p.fill('#kit-n', '500'); t('больше тарифов', /sales@/.test(await p.textContent('#set-r')));
      await go('search', '?q=dns'); t('лучшее совпадение', await vis('#os-b') === 1); await p.focus('#os-q'); await p.keyboard.press('ArrowDown'); t('стрелка вниз', await p.evaluate(() => !!document.activeElement.closest('#os-b'))); await p.keyboard.press('ArrowUp'); await p.keyboard.press('Enter'); await go('search'); t('недавнее', await vis('#os-rec button.p12re') === 1); await p.click('[data-rx]'); t('недавнее очищено', await vis('#os-rec') === 0);
      await go('state-of-web-security'); await p.click('[data-waf] button:nth-child(3)'); t('из ста', await p.textContent('.o-waf__n b') === '35' && await p.locator('#waf rect.is-on').count() === 35); await p.locator('#you-f input').first().check(); t('сравнение', /58[.,]2/.test(await p.textContent('#you-r li')));
    }
    t('ошибки' + l + w, !err.length, [...new Set(err)].join('; '));
    await c.close();
  }
  await b.close();
  console.log('pack19', PART || 'все', process.env.ONLY_LANG || 'ru,en', widths.join(), ok, 'прошло,', bad, 'находок');
  process.exit(bad ? 1 : 0);
})();
