// node tests/pack14.js <ширины> [снимки: каталог]. Общая часть как в tests/pack10.js, блоки свои.
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const ROOT = path.join(__dirname, '..'), AXE = fs.readFileSync(process.env.AXE || require.resolve('axe-core/axe.min.js'), 'utf8');
const WS = (process.argv[2] || '1440,390').split(',').map(Number), SHOT = process.argv[3];
const MT = { html: 'text/html', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', woff2: 'font/woff2', webp: 'image/webp' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MT[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
const PG = Object.fromEntries(['articles','article','cookbook','cookbook-recipe','glossary','glossary-term','ssl-errors','ssl-error'].map(k => [k, /^articles?$/.test(k) ? [''] : ['acct=guest', 'acct=paid']]));
const bad = []; let runs = 0, ok = 0, W = 0;
const eq = (n, a, b) => { if (a === b) ok++; else bad.push(`${W} БЛОК ${n}: «${a}» ≠ «${b}»`); };
srv.listen(0, '127.0.0.1', async () => {
  const B = `http://127.0.0.1:${srv.address().port}/`, br = await chromium.launch({ executablePath: process.env.CHROME });
  for (const w of WS) for (const l of process.env.ONLY_LANG ? [process.env.ONLY_LANG === 'en' ? '-en' : ''] : ['', '-en']) {
    W = w;
    const ctx = await br.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' }), pg = await ctx.newPage(); let cur = '';
    pg.on('console', m => { if (m.type() === 'error') bad.push(cur + ' консоль ' + m.text()); }); pg.on('pageerror', e => bad.push(cur + ' ' + e)); pg.on('response', r => { if (r.status() >= 400) bad.push(cur + ' ' + r.status() + ' ' + r.url()); });
    pg.on('request', r => { if (!r.url().startsWith(B) && !r.url().startsWith('data:')) bad.push(cur + ' внешний запрос ' + r.url()); });
    for (const [k, qs] of Object.entries(process.env.ONLY_BLOCKS ? {} : PG)) for (const s of qs) {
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
      if (SHOT && !l && s === qs[0]) await pg.screenshot({ path: `${SHOT}/${k}-${s.replace(/\W/g, '_')}-${w}.png`, fullPage: true });
    }
    // блоки
    const T = s => pg.locator(s).first().textContent().then(x => x.replace(/\u00a0/g, ' ').trim()), en = !!l, go = (k, q = '') => pg.goto(`${B}${k}${l}.html${q}`), V = s => pg.locator(s).first().isVisible(), N = s => pg.locator(s + ':visible').count(); cur = `${w} блоки${l}`;
    const C = require('../pack14-core.js'), dot = async s => pg.locator(s).evaluate(x => { const b = x.getBoundingClientRect(); return b.top >= -1 && b.top < innerHeight; });
    for (const [k, word, one] of [['articles', 'nginx', 14], ['cookbook', 'postgres', 100], ['glossary', 'ttl', 134], ['ssl-errors', 'cert', 95]]) {
      await go(k); eq(k + ': в начале', await N('#l14 li'), one); await pg.fill('#q14', word); const n = await N('#l14 li'); eq(k + ': поиск', n > 0 && n < one, true); eq(k + ': счетчик', (await T('#n14')).endsWith(' ' + n), true); eq(k + ': адрес', pg.url().includes('q=' + word), true);
      await pg.fill('#q14', 'zzzz'); eq(k + ': пусто', [await N('#l14 li'), await V('#e14')].join(), '0,true'); await pg.locator('#c14').click(); eq(k + ': сброс', [await N('#l14 li') >= one, await V('#e14')].join(), 'true,false');
      const g = pg.locator('[data-g14]').nth(1), v = await g.getAttribute('data-g14'); await g.click(); eq(k + ': раздел', await pg.locator('#l14 li:visible').evaluateAll((x, y) => x.length > 0 && x.every(i => i.dataset.g === y), v), true); await go(k, '?q=' + word); eq(k + ': ссылка с запросом', await N('#l14 li'), n);
    }
    await go('articles'); await pg.locator('#m14').click(); eq('статьи: все', [await N('#l14 li') >= 49, await V('#m14')].join(), 'true,false');
    await go('glossary'); await pg.locator('[data-o14=a]').click(); eq('алфавит', [await N('#l14 li'), await T('#l14 h3')].join(), '134,0–9'); await pg.locator('[data-o14=g]').click(); eq('темы', [await N('#l14 li'), await N('#l14 .g14')].join(), '134,13');

    await go('article'); eq('пример затронут', [await N('#px-l li'), await N('#px-l .is-bad'), await N('#px-v .p12v--bad')].join(), '3,1,1');
    const px = async t => { await pg.fill('#px-t', t); await pg.locator('#px button[type=submit]').click(); return `${await N('#px-v .p12v--ok')},${await N('#px-l li')}`; }, good = 'Certificate chain\n 0 s:CN=a.ru\n   i:C=US, CN=YE1\n   a:PKEY: EC, (prime256v1); sigalg: x\n 1 s:C=US, CN=YE1\n   i:CN=Root YE\n   a:PKEY: EC, (secp384r1); sigalg: x\n---';
    eq('чистая цепочка', await px(good), '1,2'); if (w <= 960) eq('ответ на экране', await dot('.p14s'), true); eq('один сертификат', await px(good.split('\n').slice(0, 4).join('\n')), '0,1'); eq('чужой текст', [await px('привет'), await pg.getAttribute('#px-t', 'aria-invalid')].join(), '0,0,true'); eq('разметка в тексте', [await px(good.replace('CN=YE1', 'CN=<img src=x onerror=alert(1)>')), await pg.locator('#px-l img').count()].join(), '1,2,0');
    await pg.locator('#px-x').click(); eq('очистка', await pg.inputValue('#px-t'), ''); if (w <= 1100) eq('содержание свернуто', await V('.kb-toc ol'), false); eq('якорь', await pg.locator('.kb-toc a').evaluateAll(x => x.every(a => document.getElementById(a.hash.slice(1)))), true);

    /* общий стандарт: крошки, H1, лид и H2 как на принятой странице */
    { const std = async k => { await go(k); return pg.evaluate(() => { const g = (s, p) => { const e = document.querySelector(s), c = getComputedStyle(e), r = e.getBoundingClientRect(); return [c.fontSize, c.lineHeight, c.fontWeight, c.color, c.fontFamily, p ? Math.round(r.left) : ''].join(' '); }; return ['.cpt', '.p10h .p10cr', '.p10h h1', '.p10h .lead'].map(s => g(s, 1)).concat(g('main .sec .sec__head h2'), g('.p10fin h2'), getComputedStyle(document.body).backgroundColor); }); }, ref = JSON.stringify(await std('for-ai-agents')); for (const k of ['articles', 'article']) { eq(k + ': стандарт', JSON.stringify(await std(k)), ref); if (k === 'article') eq('статья: H2 в тексте', await pg.evaluate(() => { const f = s => { const c = getComputedStyle(document.querySelector(s)); return c.fontSize + c.fontWeight; }; return f('.kb-text>h2') === f('.sec__head h2'); }), true); } }
    /* содержание открывается мышью на любой ширине */
    { await go('article'); const o = await V('.kb-toc ol'); await pg.locator('.kb-toc summary').click(); eq('содержание: клик', await V('.kb-toc ol'), !o); }
    /* схема: ключи и дата */
    await go('article'); const pick = (n, v) => pg.locator(`.kb-key[data-key="${n}"] label:has([value="${v}"])`).click(), day = v => pg.locator('#lab-d').evaluate((x, y) => { x.value = y; x.dispatchEvent(new Event('input', { bubbles: true })); }, v), no = () => pg.locator('#lab').evaluate(x => x.classList.contains('is-bad') + ',' + x.querySelectorAll('.kb-key.is-bad').length);
    await day(76); eq('схема: 14 марта', await no(), 'false,0'); await day(77); eq('схема: 15 марта', [await no(), /15/.test(await T('#lab-o'))].join(), 'true,1,true'); eq('схема: красный только виновный', await pg.locator('.kb-key legend').evaluateAll(x => new Set(x.map(i => getComputedStyle(i).color)).size + ',' + (getComputedStyle(x[0]).color === getComputedStyle(document.querySelector('.kb-text h2')).color)), '1,true'); await pick(2, 'P-256'); eq('схема: оба центра', await no(), 'true,2'); await pick(1, 'P-384'); await pick(2, 'RSA'); eq('схема: ключ сайта не влияет', await no(), 'false,0'); await pick(0, 'P-256'); eq('схема: ответ', await T('#lab-h'), en ? 'The site opens' : 'Сайт открывается');
    { const [m, r2] = await pg.evaluate(() => { const d = document.querySelector('#lab-d'); const a = d.getBoundingClientRect(), b = document.querySelector('.kb-date__m').getBoundingClientRect(); return [a.left + 11 + (a.width - 22) * 77 / 120, b.left + b.width / 2]; }); eq('схема: метка даты на месте', Math.abs(m - r2) < 8, true); }
    { const top = async id => { await pg.evaluate(i => { const e = document.getElementById(i); scrollTo(0, e.getBoundingClientRect().top + scrollY - 200); }, id); await pg.waitForTimeout(80); return pg.locator('.kb-toc [aria-current]').getAttribute('href'); }, ids = await pg.locator('.kb-toc a').evaluateAll(x => x.map(a => a.hash)); eq('содержание вниз', await top(ids[4].slice(1)), ids[4]); eq('содержание вверх', await top('chk'), '#chk'); }
    await pg.locator('#lab-d').focus(); await day(76); await pg.keyboard.press('ArrowRight'); eq('схема: клавиатура', await pg.inputValue('#lab-d'), '77');

    await go('cookbook-recipe'); eq('код по умолчанию', await T('#r-c code'), C.recipe('example.com', 14, 'code', en)); await pg.fill('#r-h', 'https://My.site.ru/a'); await pg.fill('#r-d', '21'); await pg.selectOption('#r-t', 'tg'); eq('свой код', await T('#r-c code'), C.recipe('my.site.ru', 21, 'tg', en)); eq('cron', [(await T('#r-2 code')).startsWith('TG_TOKEN='), await V('#r-env')].join(), 'true,true');
    await pg.fill('#r-d', '0'); eq('плохой порог', [(await T('#r-e')).length > 5, await pg.getAttribute('#r-d', 'aria-invalid'), (await T('#r-c code')).includes('= 21')].join(), 'true,true,true'); await pg.fill('#r-d', '7'); await pg.fill('#r-h', 'a"b'); await pg.keyboard.press('Enter'); eq('кавычка не попала в код', [(await T('#r-c code')).includes('a"b'), (await T('#r-e')).length > 5].join(), 'false,true');

    await go('glossary-term'); const at = d => pg.fill('#tt-d', d); await at('2030-05-10T10:00'); await pg.selectOption('#tt-s', '86400'); const f1 = await T('#tt-n'); eq('ttl заранее', [await N('.ol li'), /10:05/.test(f1), /10:00/.test(await T('#tt-ct'))].join(), '3,true,false'); await pg.selectOption('#tt-s', '300'); eq('ttl короткий', [await N('.ol li'), /10:05/.test(await T('#tt-n'))].join(), '2,true');
    await at('2020-05-10T10:00'); await pg.selectOption('#tt-s', '3600'); eq('ttl в прошлом', [await N('.ol li'), /11:00/.test(await T('#tt-n'))].join(), '2,true'); await at(''); eq('ttl без даты', (await T('#tt-e')).length > 5, true);

    const D = h => { const x = new Date(Date.now() + h * 36e5), z = n => String(n).padStart(2, '0'); return `${x.getFullYear()}-${z(x.getMonth() + 1)}-${z(x.getDate())}T${z(x.getHours())}:${z(x.getMinutes())}`; };
    await go('glossary-term'); await pg.selectOption('#tt-s', '86400'); await at(D(20)); eq('ttl снизить сейчас', [await N('.ol li'), await T('#tt-at'), (await T('#tt-m')).includes(en ? 'right now' : 'прямо сейчас')].join(), `3,${en ? 'Now' : 'Сейчас'},true`); await at('2020-05-10T10:00'); eq('ttl давно вышел', (await T('#tt-m')).includes(en ? 'is over' : 'уже вышел'), true);
    await go('cookbook-recipe'); await pg.fill('#r-h', 'my.site.ru'); await pg.selectOption('#r-t', 'tg'); await go('articles'); await pg.goBack(); await pg.waitForLoadState('load'); eq('возврат: рецепт', await T('#r-c code'), C.recipe(await pg.inputValue('#r-h') || 'example.com', 14, await pg.inputValue('#r-t'), en)); await pg.fill('#r-d', '0'); eq('старый код не копируется', await pg.locator('#r-c').evaluate(x => x.closest('.cb').querySelector('[data-copy]').disabled), true);
    await go('ssl-error'); await pg.locator('label:has([value=gov])').click(); await pg.locator('[data-w14=o]').click(); await pg.fill('#ow-u', 'пример.рф'); eq('punycode', (await T('#ow-c')).includes('xn--e1afmkfd.xn--p1ai:443'), true); await go('articles'); await pg.goBack(); await pg.waitForLoadState('load'); { const [v, h, u, c] = await pg.evaluate(() => [document.querySelector('[name=v14]:checked').value, document.querySelector('#v-h').textContent, document.querySelector('#ow-u').value, document.querySelector('#ow-c code').textContent]), X = await pg.evaluate(() => JSON.parse(document.querySelector('#p14d').textContent)); eq('возврат: ошибка', [h === X[v][0], c.includes('example.com') === !u].join(), 'true,true'); }
    await go('ssl-errors'); for (const b of await pg.locator('[data-er]').all()) { await b.click(); eq('пример ' + await b.textContent(), await N('#er-b .btn--primary'), 1); } if (w <= 960) eq('находка на экране', await dot('#er-v'), true);
    await pg.fill('#er-t', '526'); await pg.locator('#er button[type=submit]').click(); eq('номер', await T('#er-b .p14er__c'), 'Cloudflare 526'); await pg.fill('#er-t', 'что-то сломалось'); await pg.locator('#er button[type=submit]').click(); eq('нет ошибки', [await N('#er-b .btn--primary'), await N('#er-b .btn--ghost')].join(), '0,1'); await pg.fill('#er-t', ''); await pg.locator('#er button[type=submit]').click(); eq('пустое поле', await pg.evaluate(() => document.activeElement.id), 'er-t');

    await go('ssl-error'); const vs = new Set(); for (const r of ['all', 'work', 'gov', 'one']) { await pg.locator(`label:has([value=${r}])`).click(); vs.add(await T('#v-p')); } eq('посетитель', vs.size, 4); await pg.locator('[data-w14=o]').click(); eq('владелец', [await V('#ow'), await V('.p14rad')].join(), 'true,false');
    await pg.fill('#ow-u', 'my.site.ru'); eq('команда', (await T('#ow-c')).split('my.site.ru').length, 3); const ow = async (t, h) => { await pg.fill('#ow-t', t); /* .btn:hover сдвигает кнопку на 1px: курсор на самом краю дает дрожание */ await pg.mouse.move(0, 0); await pg.locator('#ow button[type=submit]').click(); return pg.locator('#ow-v a').count().then(n => n ? pg.getAttribute('#ow-v a', 'href') : ''); };
    eq('причины', [await ow(' 0 s:CN=a.ru\n   i:CN=R\nVerify return code: 21 (x)'), await ow('verify error:num=18:self-signed\nVerify return code: 18 (x)'), await ow(' 0 s:CN=a\n 1 s:CN=b\nVerify return code: 19 (x)'), await ow('no peer certificate available\nVerify return code: 0 (ok)'), await ow('')].join(), '#fix,#new,#corp,#fix,'); await go('ssl-error', '?who=owner'); eq('ссылка владельцу', await V('#ow'), true);
    for (const k of ['ap', 'ha', 'nd', 'pn', 'ng']) { await pg.locator(`.p14fx [data-msg=${k}]`).click(); eq('сервер ' + k, [await V(`.p14fx [data-msgv=${k}]`), await N('.p14fx [data-msgv]')].join(), 'true,1'); }
    await ctx.close();
  }
  await br.close(); srv.close(); const u = {}; bad.forEach(x => { const k = x.replace(/^(axe )?\d+ /, '$1'); (u[k] = u[k] || []).push(x.match(/\d+/)[0]); });
  Object.entries(u).slice(0, 45).forEach(([k, v]) => console.log([...new Set(v)].join('/'), k.slice(0, 260))); console.log(`страниц ${runs}, блоки ${ok}, находок ${bad.length}`); process.exit(bad.length ? 1 : 0);
});
