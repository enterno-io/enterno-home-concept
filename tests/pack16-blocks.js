// Доступность из 8 городов в браузере: node tests/pack16-blocks.js [база], язык P16_LANG=ru|en
const { chromium } = require('playwright');
const base = process.argv[2] || 'http://127.0.0.1:8831', ru = (process.env.P16_LANG || 'ru') === 'ru', d = ru ? 'example.ru' : 'example.com';
let ok = 0; const bad = []; const t = (n, v) => { v ? ok++ : bad.push(n); };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME }), url = `${base}/availability${ru ? '' : '-en'}.html`;
  for (const w of [1440, 768, 390, 360]) {
    const c = await b.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' }), p = await c.newPage(), errs = [], out = [];
    await c.route('**/*', r => { const u = r.request().url(); if (u.startsWith(base)) return r.continue(); out.push(u); return r.abort(); });
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    await p.goto(url);
    const x = s => p.$eval(s, e => e.textContent.trim()), H = '[data-avx] [data-h]', O = '#av-out', k = () => p.$eval(H, e => e.dataset.k);
    const pick = (n, v) => p.$eval(`input[name="${n}"][value="${v}"]`, e => { e.checked = true; e.dispatchEvent(new Event('change', { bubbles: true })); });
    const city = (c, v) => p.$eval(`[data-city="${c}"]`, (e, v) => { e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }, v);
    t(w + ' городов 8', await p.$$eval('.sx .ct16 li', e => e.length) === 8 && await p.$$eval('.mp16 g', e => e.length) === 8);
    t(w + ' пример', await k() === 'warn' && (await x(O)).includes(d));
    // подписи карты не налезают друг на друга и не выходят за край
    t(w + ' карта', await p.$eval('.mp16 svg', s => { const B = [...s.querySelectorAll('text')].map(e => e.getBoundingClientRect()).filter(r => r.width), f = s.getBoundingClientRect(); return B.every((a, i) => a.left >= f.left - 1 && a.right <= f.right + 1 && B.every((q, j) => i === j || a.right <= q.left || q.right <= a.left || a.bottom - 3 <= q.top || q.bottom - 3 <= a.top)); }));
    t(w + ' строки городов', await p.$$eval('.sx .ct16 li', l => l.every(e => { const n = e.querySelector('b').getBoundingClientRect(), s = e.querySelector('svg:not(.ico)').getBoundingClientRect(); return n.right <= s.left && s.width > 40; })));
    await pick('avp', 'ru'); t(w + ' Россия', await k() === 'bad' && await p.$eval('[data-city="msk"]', e => e.value) === 'time');
    await pick('avp', 'me'); t(w + ' у меня', await k() === 'ok'); await pick('avp', 'all'); t(w + ' нигде', await k() === 'bad');
    await pick('avp', 'me'); await city('sin', 'time'); t(w + ' один город', await k() === 'warn' && await p.$$eval('input[name="avp"]:checked', e => e.length) === 0);
    await pick('avs', 'mail'); t(w + ' письмо', new RegExp(ru ? '^Здравствуйте[^]*Сингапур[^]*1\\. ' : '^Hello[^]*Singapore[^]*1\\. ').test(await x(O)));
    await pick('avs', 'cmd'); t(w + ' команды', /mtr -rwc 20 /.test(await x(O)) && !/\{h\}/.test(await x(O)));
    // при разных ошибках страница не утверждает лишнего, письмо не пересказывает шаги владельца
    const P = '[data-avx] [data-p]', no = ru ? /выключен|всем|в порядке/ : /is off|everyone|are fine/;
    for (const s of [{ msk: 's403', o: 'time' }, { msk: 'time', o: 's403' }, { msk: 'ok', sin: 'time', o: 's403' }]) { for (const c of ['msk', 'fra', 'dxb', 'nyc', 'tyo', 'syd', 'sao', 'sin']) await city(c, s[c] || s.o); t(w + ' смесь ' + JSON.stringify(s), !no.test(await x(P))); }
    for (const v of ['geo', 'ru', 'all']) { await pick('avp', v); await pick('avs', 'mail'); t(w + ' просьба хостингу ' + v, !(ru ? /Спросите хостинг|хостингу|Роскомнадзор/ : /Ask the host|the host|Roskomnadzor/).test((await x(O)).split(ru ? 'разобраться:' : 'sort it out:')[1])); }
    await pick('avp', 'me'); t(w + ' без письма', await p.isDisabled('[data-copy="av-out"]')); await pick('avp', 'ru'); await city('msk', 'tls'); t(w + ' SSL в Москве', (ru ? /фильтрац/ : /[Ff]iltering/).test(await x(P))); await pick('avs', 'cmd');
    for (const v of ['a;id.ru', '$(id).ru', '']) { await p.fill('#av-h', v); t(w + ' плохой адрес ' + v, (await x('#av-e')).length > 5 && await p.isDisabled('[data-copy="av-out"]') && !/id/.test(await x(O))); }
    await p.goto(url + '?acct=guest&view=progress'); await p.waitForFunction(() => document.querySelectorAll('.pg16.is-ok,.pg16.is-bad').length === 8, null, { timeout: 9000 });
    t(w + ' ход', await p.$$eval('.pg16.is-bad', e => e.length) === 2);
    await p.goto(`${url}?url=shop.${d}`); t(w + ' адрес из ссылки', await p.$eval('#av-h', e => e.value) === 'shop.' + d);
    t(w + ' нет вбок', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); t(w + ' ошибок нет ' + errs, !errs.length); t(w + ' наружу нет ' + out, !out.length);
    await c.close();
  }
  await b.close(); console.log('pack16-blocks', ru ? 'ru' : 'en', ok, 'из', ok + bad.length); bad.forEach(v => console.log(' ✗', v)); process.exit(bad.length ? 1 : 0);
})();
