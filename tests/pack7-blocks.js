// Блоки седьмого пакета в браузере: node tests/pack7-blocks.js [база], язык P7_LANG=ru|en
const { chromium } = require('playwright');
const base = process.argv[2] || 'http://127.0.0.1:8831', L = process.env.P7_LANG || 'ru', ru = L === 'ru';
let ok = 0; const bad = []; const t = (n, v) => { v ? ok++ : bad.push(n); };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const open = async (k, w) => {
    const c = await b.newContext({ viewport: { width: w || 1280, height: 900 }, reducedMotion: 'reduce' }), p = await c.newPage(); p.errs = []; p.out = [];
    await c.route('**/*', r => { const u = r.request().url(); if (u.startsWith(base) || u.startsWith('blob:')) return r.continue(); p.out.push(u); return r.abort(); });
    p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => /Content Security|Uncaught/.test(m.text()) && p.errs.push(m.text()));
    await p.goto(`${base}/${k}${ru ? '' : '-en'}.html`); await p.waitForFunction(() => document.readyState === 'complete');
    p.x = s => p.$eval(s, e => (e.value === undefined || e.tagName === 'LI' ? e.textContent : e.value).trim());
    p.n = s => p.$$eval(s, e => e.length);
    p.pick = (n, v) => p.$eval(`input[name="${n}"][value="${v}"]`, e => { e.checked = true; e.dispatchEvent(new Event('change', { bubbles: true })); });
    p.done = async () => { t(k + ': ошибок нет ' + p.errs, !p.errs.length); t(k + ': запросов наружу нет ' + p.out, !p.out.length); await c.close(); };
    return p;
  };
  const run = {
    async 'http-compare'() {
      const p = await open('http-compare'); const O = '#hc-out', H = '[data-hcx] [data-h]';
      t('hc 4', /4/.test(await p.x(H))); t('hc строки', await p.n('[data-hcx] .r6') >= 4); t('hc задача', /noindex/.test(await p.x(O)));
      await p.pick('hco', 'md'); t('hc таблица', (await p.x(O)).split('\n').length > 5);
      await p.pick('hco', 'sh'); t('hc команда', /^for u in 'https:\/\/[^' ]+' 'https:\/\/new\.[^' ]+'; do/.test(await p.x(O)));
      const a = await p.$eval('#hc-a', e => e.value); await p.fill('#hc-b', a); t('hc одинаковые', await p.$eval(H, e => e.dataset.k) === 'ok' && await p.n('[data-hcx] .r6') === 0);
      await p.fill('#hc-b', ''); t('hc пусто', (await p.x('#hc-e')).length > 5 && await p.$eval('#hc-b', e => e.getAttribute('aria-invalid')) === 'true' && await p.$eval('[data-copy="hc-out"]', e => e.disabled));
      await two(p, 'hc', 'op-urlB'); await p.done();
    },
    async 'compare-sites'() {
      const p = await open('compare-sites');
      t('cs итог', /7/.test(await p.x('[data-csx] [data-h]'))); t('cs 12 строк', await p.n('[data-csx] .vs7 tbody tr') === 12); t('cs галочки', await p.n('[data-csx] .is-win .ico') >= 7); t('cs задача', /^[^\n]+\n\n1\. .+/.test(await p.x('#cs-out')));
      await p.pick('cso', 'md'); t('cs таблица', (await p.x('#cs-out')).split('\n').length === 14);
      await p.fill('#cs-a', '<html><head><title>x</title><script>window.__x=1</script></head><body><img src=x onerror="window.__x=1"><h1>a</h1></body>'); t('cs код не исполняется', await p.evaluate(() => window.__x === undefined));
      await p.fill('#cs-a', 'abc'); t('cs не html', (await p.x('#cs-e')).length > 5); await two(p, 'cs', 'op-b'); await p.done();
    },
    async php2shell() {
      const p = await open('php2shell'), H = '[data-phx] [data-h]', set = v => p.fill('#ph-v', v), k = () => p.$eval(H, e => e.dataset.k);
      t('ph уязвим', await k() === 'bad'); t('ph порядок', await p.n('[data-phx] .do6 li') === 5);
      await set('PHP 8.3.36 (cli)'); t('ph закрыто', await k() === 'ok'); await set('PHP 8.3.6 (cli)'); t('ph пакет не объявлен дырявым', await k() === 'warn');
      await set('php8.3-fpm 8.3.6-0ubuntu0.24.04.13'); t('ph пакет исправлен', await k() === 'ok'); await set('php8.3-fpm 8.3.6-0ubuntu0.24.04.9'); t('ph пакет старый', await k() === 'bad');
      for (const [v, r] of [['deb', /apt-get install --only-upgrade php8\.3-common/], ['rpm', /dnf upgrade php-common/], ['doc', /docker compose build --pull/], ['host', /\S/]]) { await p.pick('pho', v); t('ph ' + v, r.test(await p.x('#ph-out')) && !/undefined|\{\w\}/.test(await p.x('#ph-out'))); }
      await set('ghjk'); t('ph ошибка', (await p.x('#ph-e')).length > 5); for (const e of await p.$$('[data-phx] .ex')) { await e.click(); t('ph пример', !(await p.x('#ph-e'))); } await p.done();
    },
    async nginx2root() {
      const p = await open('nginx2root'), H = '[data-ngx] [data-h]', k = () => p.$eval(H, e => e.dataset.k);
      t('ng уязвим', await k() === 'bad'); t('ng 5 дыр и 1 замечание к настройке', await p.n('[data-ngx] .r6') === 6 && (await p.locator('[data-ngx] .r6').allTextContents()).filter(x => /CVE-2026-/.test(x)).length === 5);
      /* вставка нескольких строк не должна склеиваться */ await p.fill('#ng-v', 'nginx\t1.24.0-2ubuntu7.20\nnginx-core\t1.24.0-2ubuntu7.5'); t('ng несколько пакетов', await k() === 'bad' && (await p.x(H)).includes('ubuntu7.5')); await p.fill('#ng-v', 'nginx/1.30.9'); t('ng закрыт', await k() === 'ok'); await p.fill('#ng-v', 'nginx/1.24.0 (Ubuntu)'); t('ng дистрибутив', await k() !== 'bad');
      await p.fill('#ng-v', 'nginx version: openresty/1.27.1.1'); t('ng форк', (await p.x(H)).length > 5); await p.fill('#ng-v', 'nginx/1.28.0'); await p.fill('#ng-c', 'мусор без настройки'); t('ng не настройка', (await p.x('#ng-e')).length > 5); await p.fill('#ng-c', '');
      for (const [v, r] of [['deb', /apt-get install --only-upgrade nginx/], ['rpm', /dnf upgrade nginx/], ['doc', /compose pull/], ['off', /http2/]]) { await p.pick('ngo', v); t('ng ' + v, r.test(await p.x('#ng-out')) && !/undefined|\{\w\}/.test(await p.x('#ng-out'))); }
      await p.done();
    },
    async 'llms-txt'() {
      const p = await open('llms-txt'), H = '[data-lmx] [data-h]'; t('lm ошибки', await p.$eval(H, e => e.dataset.k) === 'bad'); const out = await p.x('#lm-out'); t('lm адреса полные', /\]\(https:\/\//.test(out) && !/\]\(\//.test(out));
      const [d] = await Promise.all([p.waitForEvent('download'), p.click('[data-lmx] [data-dl]')]); t('lm файл', d.suggestedFilename() === 'llms.txt'); await p.click('[data-put="lm-v"]'); t('lm хороший', await p.$eval(H, e => e.dataset.k) === 'ok');
      await p.fill('#lm-v', '<!doctype html><html><body>x</body></html>'); t('lm html', (await p.x('#lm-e')).length > 5); await p.fill('#lm-v', '# A'); await p.fill('#lm-d', 'нет адреса'); t('lm домен', (await p.x('#lm-e')).length > 5 && await p.$eval('[data-lmx] [data-dl]', e => e.disabled)); await p.done();
    },
    async carbon() {
      const p = await open('carbon'), me = () => p.x('[data-cbx] .sc7 .is-me'); t('cb E', await me() === 'E'); for (const [v, g] of [['0,2', 'A+'], ['0.5', 'A'], ['1.4', 'C'], ['9', 'F']]) { await p.fill('#cb-w', v); t('cb ' + v, await me() === g && await p.n('[data-cbx] .sc7 [aria-current]') === 1); }
      const x = await p.x('[data-cbx] [data-h]'); await p.pick('cbg', '1'); t('cb зеленый', x !== await p.x('[data-cbx] [data-h]')); for (const v of ['0', 'abc', '101', '-2', '']) { await p.fill('#cb-w', v); t('cb ошибка ' + v, (await p.x('#cb-e')).length > 5 && !(await p.n('[data-cbx] .sc7 .is-me'))); } await p.done();
    },
    async 'downtime-calc'() {
      const p = await open('downtime-calc'); const d = s => s.replace(/[^\d]/g, ''); t('dc итог', d(await p.x('[data-dcx] [data-big]')) === (ru ? '33658' : '2826'));
      await p.click('#check [type=submit]'); t('dc карточка', await p.isVisible('[data-mine]') && d(await p.x('#own-v')) === (ru ? '33658' : '2826') && !(await p.isVisible('.sx')));
      await p.click('#check .ex >> nth=1'); t('dc час', await p.x('#dc-t') === '60' && d(await p.x('#own-v')) === (ru ? '25438' : '2004')); t('dc адрес чист', !p.url().includes('?'));
      await p.fill('#own-in', ru ? '1,2 млн' : '1.2m'); await p.click('#check [type=submit]'); t('dc млн', !(await p.x('#chk-err')) && await p.isVisible('[data-mine]'));
      await p.pick('dcp', '2.5'); await p.fill('#dc-c', '100000'); await p.fill('#dc-k', '10'); t('dc скидка', await p.n('[data-dcx] .mo7 li') === 3); await p.fill('#dc-s', '0'); t('dc 0% остается нулем', await p.n('[data-dcx] .mo7 li') === 2); await p.fill('#dc-s', '101'); t('dc 101%', (await p.x('#dc-e')).length > 5 && !(await p.isVisible('[data-mine]'))); await p.fill('#dc-s', '100');
      for (const [a, m] of [['', '90'], ['abc', '90'], ['100', '0'], ['100', '99999']]) { await p.fill('#own-in', a); await p.fill('#own-in2', m); await p.click('#check [type=submit]'); t(`dc ошибка ${a}/${m}`, (await p.x('#chk-err')).length > 5 && !(await p.isVisible('[data-mine]'))); } t('dc текст', !/undefined|NaN|\{\w+\}/.test(await p.x('#dc-out'))); await p.done();
    },
    async formatter() {
      const p = await open('formatter'), K = () => p.$eval('[data-mine]', e => e.dataset.k); await p.click('#check .ex'); t('fm пример', await p.isVisible('[data-mine]') && await K() === 'warn'); t('fm верный JSON', await p.$eval('#own-t', e => { try { return JSON.parse(e.textContent).order === 1047; } catch (x) { return false; } }));
      let [d] = await Promise.all([p.waitForEvent('download'), p.click('[data-dl-own]')]); t('fm файл', d.suggestedFilename() === 'data.json'); await p.fill('#own-in', '{"a":[1,2}'); await p.keyboard.press('Control+Enter'); t('fm место', /1.*10/.test(await p.x('#chk-err')) && !(await p.isVisible('[data-mine]')) && await p.isVisible('[data-at]'));
      await p.fill('#own-in', '<!doctype html><p>502'); await p.click('#check [type=submit]'); t('fm html', /HTML/.test(await p.x('#chk-err'))); await p.fill('#own-in', ''); await p.click('#check [type=submit]'); t('fm пусто', (await p.x('#chk-err')).length > 3); await p.fill('#own-in', '{"b":1,"a":12345678901234567890,"a":2}'); await p.click('#check [type=submit]'); t('fm предупреждение в карточке', await K() === 'warn' && await p.n('[data-mine] [data-rows] li') === 5); t('fm повтор и большое', await p.n('[data-fmx] .r6') === 2);
      await p.fill('#own-in', '{"a":1}'); await p.click('#check [type=submit]'); t('fm ок', await K() === 'ok'); await p.fill('#fm-v', '{"b":{"d":[1,{"x":null}]},"a":"\\u0436"}'); await p.pick('fmm', 'min'); t('fm сжать', JSON.stringify(JSON.parse(await p.x('#fm-out'))) === '{"b":{"d":[1,{"x":null}]},"a":"ж"}'); await p.check('[data-sort]', { force: true }); t('fm сортировка', (await p.x('#fm-out')).startsWith('{"a"')); await p.pick('fmm', 'path'); t('fm пути', /x.* = null/.test(await p.x('#fm-out'))); await p.pick('fmm', 'diff'); t('fm поле B', await p.isVisible('#fm-b')); await p.fill('#fm-b', await p.x('#fm-v')); t('fm равны', await p.$eval('[data-fmx] [data-h]', e => e.dataset.k) === 'ok'); await p.fill('#fm-b', '{"b":'); t('fm плохой B', (await p.x('#fm-e')).length > 5); t('fm адрес чист', !p.url().includes('?')); await p.done();
    },
  };
  // второй адрес обязателен, с двумя открывается результат
  const two = async (p, k, id) => { await p.fill('#chk-url', 'example.com'); await p.fill('#' + id, ''); await p.click('#check [type=submit]'); t(k + ' второй адрес', (await p.x('#chk-err')).length > 5 && await p.$eval('#' + id, e => e === document.activeElement)); await p.fill('#' + id, 'example.org'); t(k + ' ошибка ушла', !(await p.x('#chk-err'))); t(k + ' кнопка после полей', await p.evaluate(i => document.getElementById(i).getBoundingClientRect().bottom <= document.querySelector('#check [type=submit]').getBoundingClientRect().top, id)); };
  await Promise.all(Object.entries(run).map(([k, f]) => f().catch(e => bad.push(k + ': ' + e.message.split('\n')[0])))); await b.close();
  bad.forEach(x => console.log('НЕТ', x)); console.log(`${L}: ок ${ok}, нет ${bad.length}`); process.exit(bad.length ? 1 : 0);
})();
