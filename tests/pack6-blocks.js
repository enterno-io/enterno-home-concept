/* Первый экран и рабочие блоки шестого пакета. P6_LANG=ru|en node tests/pack6-blocks.js <база> */
const { chromium } = require('playwright'), crypto = require('crypto');
const base = process.argv[2] || 'http://127.0.0.1:8831', lang = process.env.P6_LANG || 'ru', ru = lang === 'ru', L = (a, b) => ru ? a : b, host = L('example.ru', 'example.com');
let ok = 0; const bad = []; const t = (n, v, x) => { v ? ok++ : bad.push(n + (x !== undefined ? ' → ' + JSON.stringify(x).slice(0, 160) : '')); };
const b64 = x => Buffer.from(x).toString('base64url');
const jwt = (h, b, key) => { const d = b64(JSON.stringify(h)) + '.' + b64(JSON.stringify(b)); return d + '.' + (key ? crypto.createHmac('sha256', key).update(d).digest('base64url') : ''); };
(async () => {
  const br = await chromium.launch({ executablePath: process.env.CHROME });
  const open = async (k, vp = [1440, 900]) => {
    const c = await br.newContext({ viewport: { width: vp[0], height: vp[1] }, reducedMotion: 'reduce', acceptDownloads: true }), p = await c.newPage(); p.setDefaultTimeout(6000); p.setDefaultNavigationTimeout(20000);
    p.out = []; p.errs = []; /* свои шрифты и логотип браузер догружает сам: это не утечка, если в адресе нет параметров */
    p.on('request', r => { if (!r.url().startsWith('blob:') && !(r.method() === 'GET' && r.url().startsWith(base) && /^[^?#]+\.(svg|woff2)$/.test(r.url()))) p.out.push(r.method() + r.url() + (r.postData() || '')); }); p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => m.type() === 'error' && p.errs.push(m.text()));
    await p.goto(`${base}/${k}${ru ? '' : '-en'}.html`); p.n0 = p.out.length; return p;
  };
  const tx = (p, s) => p.$eval(s, e => e.textContent.trim()), vis = (p, s) => p.$eval(s, e => !!e.getClientRects().length);
  const done = async (p, k) => { t(k + ': ошибок скрипта нет', !p.errs.length, p.errs); t(k + ': в сеть ничего не ушло', p.out.length === p.n0, p.out.slice(p.n0)); await p.context().close(); };
  const jobs = {
    async cookie() {
      const p = await open('cookie'), o = () => tx(p, '#ck-out');
      t('cookie: итог', (await tx(p, '[data-ckx] [data-h]')).includes(L('1 из 3', '1 of 3'))); t('cookie: строки', (await o()).split('\n').length === 3 && /PHPSESSID=[^;]+;.*HttpOnly/.test(await o()), await o());
      await p.check('[name=cks][value=nginx]', { force: true }); t('cookie: nginx', /proxy_cookie_flags PHPSESSID secure httponly samesite=lax;/.test(await o()), await o());
      await p.check('[name=cks][value=php]', { force: true }); t('cookie: PHP', /session.cookie_httponly = 1/.test(await o()) && /setcookie\('cart'/.test(await o()));
      await p.fill('#ck-v', ''); t('cookie: пусто — ошибка', !!(await tx(p, '#ck-e')) && await p.$eval('[data-copy="ck-out"]', e => e.disabled) && !(await tx(p, '[data-ckx] [data-h]')));
      await p.fill('#ck-v', '__Host-s=<img src=x onerror=alert(1)>; Secure; Path=/; HttpOnly; SameSite=Lax'); t('cookie: разметка не исполняется', !(await p.$('[data-ckx] [data-l] img')));
      await done(p, 'cookie');
    },
    async cors() {
      const p = await open('cors'), h = () => tx(p, '[data-cox] [data-h]'), o = () => tx(p, '#co-out');
      t('cors: блокирует', (await h()) === L('Браузер заблокирует запрос', 'The browser will block the request')); t('cors: nginx', /map \$http_origin/.test(await o()) && (await o()).includes('app.' + host));
      await p.fill('#co-v', `HTTP/2 204\naccess-control-allow-origin: https://app.${host}\naccess-control-allow-headers: authorization, content-type\nvary: Origin`); t('cors: пустит', (await p.$eval('[data-cox] [data-h]', e => e.dataset.k)) === 'ok', await h());
      await p.check('[name=com][value=PUT]', { force: true }); t('cors: PUT не разрешен', (await p.$eval('[data-cox] [data-h]', e => e.dataset.k)) === 'bad');
      await p.check('[name=cos][value=php]', { force: true }); t('cors: PHP', /<\?php/.test(await o()));
      await p.fill('#co-o', 'это не адрес'); t('cors: плохой адрес', !!(await tx(p, '#co-e')) && !(await h()) && (await p.getAttribute('#co-o', 'aria-invalid')) === 'true'); await done(p, 'cors');
    },
    async mixed() {
      const p = await open('mixed-content'), o = () => tx(p, '#mx-out');
      t('mixed: итог', /3/.test(await tx(p, '[data-mxx] [data-h]'))); t('mixed: код исправлен, canonical цел', (await o()).includes(`href="https://${host}/css`) && (await o()).includes('canonical" href="http://'));
      await p.check('[name=mxo][value=csp]', { force: true }); t('mixed: CSP', /upgrade-insecure-requests/.test(await o()));
      await p.check('[name=mxo][value=curl]', { force: true }); t('mixed: curl', /curl .*https:\/\//.test(await o()));
      await p.fill('#mx-v', '<img src="https://a.ru/1.png">'); t('mixed: чисто', (await p.$eval('[data-mxx] [data-h]', e => e.dataset.k)) === 'ok'); await p.fill('#mx-v', 'просто текст'); t('mixed: не код', !!(await tx(p, '#mx-e'))); await done(p, 'mixed');
    },
    async mail() {
      for (const vp of [[1440, 900], [390, 844], [360, 740]]) {
        const p = await open('email-header', vp), n = 'письмо ' + vp[0];
        t(n + ': до кнопки пример', !(await vis(p, '#mine'))); await p.click('.chk [type=submit]'); t(n + ': пустое — ошибка', !!(await tx(p, '#chk-err')) && !(await vis(p, '#mine')));
        await p.click('[data-fill]'); t(n + ': карточка', await vis(p, '#mine') && !(await vis(p, '.sx:not(#mine)'))); t(n + ': вывод', (await tx(p, '#own-v')) === L('Отправитель не подтвержден', 'The sender is not confirmed')); t(n + ': путь', (await p.$$('#mine .rt6__i')).length === 3);
        t(n + ': ответ виден', await p.$eval('#own-v', e => { const r = e.getBoundingClientRect(); return r.top > 0 && r.bottom < innerHeight; })); t(n + ': предложение', await vis(p, '#mine a[href*="register"]')); t(n + ': адрес чист', !p.url().includes('?'));
        await p.fill('#own-in', 'привет'); await p.click('.chk [type=submit]'); t(n + ': ошибка убирает прошлый ответ', !(await vis(p, '#mine')) && !!(await tx(p, '#chk-err'))); await done(p, n);
      }
    },
    async smtp() {
      const p = await open('smtp-test'), seen = new Set();
      for (const b of await p.$$('[data-put]')) { await b.click(); seen.add(await tx(p, '[data-smx] [data-h]')); } t('smtp: пять примеров — пять причин', seen.size === 5, [...seen]);
      await p.fill('#sm-v', 'нет кода'); t('smtp: ошибка', !!(await tx(p, '#sm-e')) && !(await tx(p, '[data-smx] [data-h]'))); t('smtp: порт в форме', await vis(p, '#op-port')); await done(p, 'smtp');
    },
    async dkim() {
      for (const vp of [[1440, 900], [390, 844], [360, 740]]) {
        const p = await open('dkim', vp), n = 'dkim ' + vp[0]; await p.fill('#own-in', 'https://shop.example/x'); await p.click('.chk [type=submit]'); await p.waitForSelector('#mine:not([hidden])');
        const rec = await tx(p, '#own-t'); t(n + ': запись 410', /^v=DKIM1; k=rsa; p=MII/.test(rec) && rec.length === 410, rec.length); t(n + ': домен', (await tx(p, '#mine [data-rows]')).includes('mail._domainkey.shop.example')); t(n + ': виден ответ', await p.$eval('#own-v', e => { const r = e.getBoundingClientRect(); return r.top > 0 && r.bottom < innerHeight; }));
        t(n + ': монитор для введенного домена', await p.$$eval('#mine a[href*="register"], #offer a.btn', q => q.length > 1 && q.every(x => new URL(x.href).searchParams.get('m') === 'https://shop.example')));
        const [d] = await Promise.all([p.waitForEvent('download'), p.click('[data-dl-own]')]), pem = require('fs').readFileSync(await d.path(), 'utf8');
        t(n + ': закрытый ключ подходит к записи', crypto.createPublicKey(pem).export({ type: 'spki', format: 'der' }).toString('base64') === rec.split('p=')[1]); t(n + ': закрытого ключа нет на странице', !(await p.content()).includes('PRIVATE KEY'));
        await p.check('[name=dko][value=zone]', { force: true }); const z = await tx(p, '#dk-out'); t(n + ': части по 255', (z.match(/"[^"]*"/g) || []).length === 2 && z.match(/"[^"]*"/g).every(x => x.length <= 257)); await p.check('[name=dko][value=od]', { force: true }); t(n + ': OpenDKIM', /KeyTable/.test(await tx(p, '#dk-out')));
        await p.fill('#dk-c', 'v=DKIM1; k=rsa; p='); t(n + ': отозван', (await p.$$('[data-c] .r6--bad')).length === 1); await p.fill('#own-in', 'не домен'); await p.click('.chk [type=submit]'); t(n + ': ошибка', !(await vis(p, '#mine')) && !!(await tx(p, '#chk-err'))); await done(p, n);
      }
    },
    async og() {
      const p = await open('og-preview'); t('og: теги', /og:image" content="https:/.test(await tx(p, '#og-out')));
      await p.setInputFiles('#og-f', { name: 'a.png', mimeType: 'image/png', buffer: Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64') }); await p.waitForSelector('[data-pv] img:not([hidden])'); t('og: картинка мала', (await p.$eval('[data-ogx] [data-h]', e => e.dataset.k)) === 'bad');
      await p.setInputFiles('#og-f', { name: 'a.png', mimeType: 'image/png', buffer: Buffer.from('не картинка') }); await p.waitForFunction(() => document.querySelector('#og-e').textContent); t('og: не картинка — сказано', true);
      await p.fill('#og-v', '<meta property="og:title" content="Т &amp; &quot;К&quot;">'); t('og: из кода', (await p.inputValue('#og-t')) === 'Т & "К"' && (await tx(p, '#og-out')).includes('&quot;')); await p.check('[name=ogn][value=feed]', { force: true }); t('og: вид соцсети', (await p.$eval('[data-pv]', e => e.dataset.net)) === 'feed'); await done(p, 'og');
    },
    async jwt() {
      const now = Math.floor(Date.now() / 1000), key = 'k'.repeat(32);
      for (const vp of [[1440, 900], [390, 844], [360, 740]]) {
        const p = await open('jwt', vp), n = 'jwt ' + vp[0]; await p.click('[data-fill]'); t(n + ': пример истек', new RegExp(L('^Истек', '^Expired')).test(await tx(p, '#own-v')));
        const tok = jwt({ alg: 'HS256' }, { exp: now + 7200, iat: now, iss: 'a', aud: 'b', sub: 'СЕКРЕТ' }, key); await p.fill('#own-in', 'Bearer ' + tok); await p.click('.chk [type=submit]');
        t(n + ': действует', (await p.getAttribute('#mine', 'data-k')) === 'ok' && await vis(p, '#mine'), await tx(p, '#own-v')); t(n + ': подпись не проверяли', (await tx(p, '#own-s')) === L('Подпись не проверяли: нужен ключ.', 'Signature not checked: a key is needed.'));
        await p.fill('#jw-k', key); await p.waitForFunction(() => document.querySelector('[data-sig]').dataset.k === 'ok'); await p.fill('#jw-k', 'другой'); await p.waitForFunction(() => document.querySelector('[data-sig]').dataset.k === 'bad'); t(n + ': подпись верна и неверна', true);
        await p.fill('#own-in', jwt({ alg: 'none' }, { a: 1 })); await p.click('.chk [type=submit]'); t(n + ': alg none — ошибка', (await p.getAttribute('#mine', 'data-k')) === 'bad'); t(n + ': токена нет в адресе', !p.url().includes('eyJ')); await p.fill('#own-in', 'abc'); await p.click('.chk [type=submit]'); t(n + ': мусор', !(await vis(p, '#mine'))); await done(p, n);
      }
    },
    async first() {
      for (const k of ['cookie', 'cors', 'mixed-content', 'email-header', 'smtp-test', 'dkim', 'og-preview', 'jwt']) for (const vp of [[1440, 900], [390, 844], [360, 740]]) {
        const p = await open(k, vp), n = `${k} ${vp[0]}`;
        t(n + ': кнопка на первом экране', await p.$eval('.chk [type=submit]', e => e.getBoundingClientRect().bottom <= innerHeight)); t(n + ': нет прокрутки вбок', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        t(n + ': плитка и карточки не вылезают', await p.evaluate(() => ![...document.querySelectorAll('.sx *, .rp *, #more *')].some(e => { const f = e.closest('.frame'); return f && e.getClientRects().length && !e.closest('pre,textarea,svg,.sr,table') && e.getBoundingClientRect().right > f.getBoundingClientRect().right + 1; })));
        if (vp[0] === 1440) t(n + ': пример виден целиком', await p.$eval('.sx:not(#mine) .sx__v', e => e.getBoundingClientRect().bottom <= innerHeight)); await p.context().close();
      }
    } };
  await Promise.all(Object.entries(jobs).map(([k, f]) => f().catch(e => bad.push(k + ' упал: ' + e.message.split('\n')[0]))));
  await br.close(); console.log(`${lang}: прошло ${ok}, упало ${bad.length}`); bad.forEach(x => console.log('  ✗ ' + x)); process.exit(bad.length ? 1 : 0);
})();
