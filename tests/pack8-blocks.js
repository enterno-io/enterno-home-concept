// Блоки восьмого пакета в браузере: node tests/pack8-blocks.js [база], язык P8_LANG=ru|en
const { chromium } = require('playwright');
const base = process.argv[2] || 'http://127.0.0.1:8831', L = process.env.P8_LANG || 'ru', ru = L === 'ru';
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
    async extended() {
      const p = await open('extended'), O = '#ex-out', E = '#ex-e';
      const code = await p.x(O); t('ex код', /^curl /.test(code)); t('ex ключ скрыт', code.includes('Bearer ***') && !/eyJ/.test(code)); t('ex замечаний ' + await p.n('[data-exx] [data-l] li'), await p.n('[data-exx] [data-l] li') === 3);
      for (const [k, re] of [['js', /await fetch/], ['py', /import requests/], ['php', /curl_init/]]) { await p.pick('exs', k); t('ex ' + k, re.test(await p.x(O)) && !/eyJ/.test(await p.x(O))); }
      await p.check('[data-keep]'); t('ex с ключом', /eyJ/.test(await p.x(O)));
      await p.uncheck('[data-keep]'); await p.fill('#ex-v', `curl https://api.telegram.org/bot12:SECRET/x -H 'Referer: https://a.ru/?token=SECRET' -F 'data={"password":"SECRET"}'`); t('ex ключ в пути и внутри поля', /\*\*\*/.test(await p.x(O)) && !/SECRET/.test(await p.x(O)));
      for (const b of await p.$$('[data-exx] [data-put]')) { await b.click(); t('ex пример', !(await p.x(E)) && (await p.x(O)).length > 40); }
      t('ex поля свернуты', !await p.isVisible('#rq8-b')); await p.$eval('#op-method', e => { e.value = 'POST'; e.dispatchEvent(new Event('change', { bubbles: true })); }); t('ex поля для POST', await p.isVisible('#rq8-b') && !await p.getAttribute('#rq8-b', 'name'));
      await p.fill('#ex-v', 'wget a.ru'); t('ex не curl', (await p.x(E)).length > 5 && await p.getAttribute('#ex-v', 'aria-invalid') === 'true' && await p.isDisabled('[data-copy="ex-out"]'));
      await p.done();
    },
    async batch() {
      const p = await open('batch'), d = ru ? 'example.ru' : 'example.com';
      await p.click('#check button[type=submit]'); t('ba пусто', (await p.x('#chk-err')).length > 5 && !await p.isVisible('[data-mine]'));
      await p.click('#check .ex'); t('ba карточка', await p.isVisible('[data-mine]') && /8/.test(await p.x('#own-v'))); t('ba фокус', await p.evaluate(() => document.activeElement.id === 'own-h'));
      t('ba цифры ' + await p.$$eval('#mine [data-rows] b', x => x.map(y => y.textContent)), (await p.$$eval('#mine [data-rows] b', x => x.map(y => y.textContent).join())) === '3,1,2');
      t('ba адрес страницы чист', !(await p.evaluate(() => location.search)).includes('example'));
      await p.pick('bas', 'sh'); t('ba команда', /^while IFS=/.test(await p.x('#ba-out'))); await p.pick('bas', 'csv'); t('ba csv', (await p.x('#ba-out')).split('\n').length === 9); await p.pick('bas', 'txt'); t('ba части', ((await p.x('#ba-out')).match(/^# /gm) || []).length === 2);
      await p.pick('baz', '10'); t('ba одна часть', !/^#/m.test(await p.x('#ba-out')));
      await p.fill('#own-in', Array.from({ length: 30 }, (_, i) => `${d}/p${i}`).join('\n')); await p.press('#own-in', 'Control+Enter'); t('ba тариф', (await p.x('#own-s')).includes(ru ? 'Штурман' : 'Navigator'));
      await p.fill('#own-in', 'http://10.0.0.1/'); await p.click('#check button[type=submit]'); t('ba внутренний', !await p.isVisible('[data-mine]') && (await p.x('#chk-err')).length > 5);
      await p.done();
    },
    async heartbeat() {
      const p = await open('heartbeat'), O = '#hb-out', T = ru ? 'ТОКЕН' : 'TOKEN', go = () => p.click('#check button[type=submit]');
      t('hb команда', (await p.x(O)) === `0 3 * * * /opt/backup.sh; curl -fsS -m 10 --retry 3 --retry-max-time 20 -o /dev/null "https://enterno.io/api/heartbeat/${T}?exit_code=$?"`);
      t('hb срок', /04:00/.test(await p.x('[data-hbx] [data-h]')) && await p.n('[data-hbx] [data-tl] li') === 3);
      for (const [k, re] of [['sh', /^#!\/bin\/sh[\s\S]*exit \$CODE$/], ['bx', /CAgent::AddAgent\('enternoSignalAgent\(\);', '', 'N', 86400\)/], ['lv', /->cron\('0 3 \* \* \*'\)/], ['win', /\$\{u\}\?exit_code=\$LASTEXITCODE/], ['cron', /^0 3/]]) { await p.pick('hbs', k); t('hb ' + k, re.test(await p.x(O))); }
      await go(); t('hb карточка', await p.isVisible('[data-mine]') && /04:00/.test(await p.x('#own-v')) && await p.evaluate(() => document.activeElement.id === 'own-h')); t('hb команда в карточке', /^0 3 \* \* \* .*exit_code=\$\?"$/.test(await p.x('#own-t')));
      await p.click('#check [data-ex1]:nth-of-type(1) >> nth=1'); t('hb слова: ' + await p.x('#own-v'), /20/.test(await p.x('#own-v')) && await p.getAttribute('[data-mine]', 'data-k') === 'ok');
      await p.fill('#own-in', '*/5 * * * * /usr/bin/php /srv/cron.php'); await p.fill('#own-in2', '7'); await go(); t('hb наложение', await p.getAttribute('[data-mine]', 'data-k') === 'bad' && (await p.x('#own-t')).includes('/srv/cron.php;'));
      await p.fill('#own-in', 'когда-нибудь'); await go(); t('hb непонятно', !await p.isVisible('[data-mine]') && await p.getAttribute('#own-in', 'aria-invalid') === 'true');
      await p.fill('#own-in', '0 3 * * *'); await p.fill('#own-in2', 'час'); await go(); t('hb второе поле', await p.getAttribute('#own-in2', 'aria-invalid') === 'true' && !await p.getAttribute('#own-in', 'aria-invalid') && await p.evaluate(() => document.activeElement.id === 'own-in2'));
      for (const x of ['@reboot x', '0 0 31 2 *', ru ? 'раз в неделю' : 'every week']) { await p.fill('#hb-v', x); t('hb отказ ' + x, (await p.x('#hb-e')).length > 10 && await p.isDisabled('[data-copy="hb-out"]')); }
      t('hb адрес чист', !(await p.evaluate(() => location.search)).includes('cron')); await p.done();
    },
    async compliance() {
      const p = await open('compliance'), O = '#cp-out', H = '[data-cpx] [data-h]';
      t('cp нашли ' + await p.x(H), /3/.test(await p.x(H))); const fixed = await p.x(O); t('cp правка', (fixed.match(/data-category=/g) || []).length === 4 && !/<iframe[^>]* src=/.test(fixed));
      await p.pick('cps', 'js'); const js = await p.x(O); t('cp код кнопки', /allow\('analytics'\);/.test(js) && /allow\('media'\);/.test(js)); await p.pick('cps', 'gtag'); t('cp consent', /analytics_storage: "denied"/.test(await p.x(O)) && /<\/script>$/.test(await p.x(O)));
      await p.pick('cps', 'html'); await p.fill('#cp-v', fixed); t('cp после правки чисто', !/\d/.test(await p.x(H))); await p.fill('#cp-v', 'просто текст'); t('cp не код', (await p.x('#cp-e')).length > 5);
      const DN = (v, x = '') => `gtag('consent','default',{'ad_storage':'${v}','analytics_storage':'${v}'${x}});`, G = '<script src="https://www.googletagmanager.com/gtag/js?id=G-1"></script>';
      await p.fill('#cp-v', `<script>${DN('denied')}${DN('granted', ",'region':['US']")}</script>` + G); t('cp часть стран', await p.getAttribute(H, 'data-k') === 'warn' && /region/.test(await p.x('[data-cpx] [data-l]')));
      await p.fill('#cp-v', `<script>// ${DN('denied')}\n</script>` + G); t('cp запрет в комментарии', await p.getAttribute(H, 'data-k') === 'bad');
      // правка живьем: до allow() счетчики не запрашиваются, после — запрашиваются
      const c = await b.newContext(), q = await c.newPage(), out = []; await c.route('**/*', r => { const u = r.request().url(); if (u === 'http://site.test/') return r.fulfill({ contentType: 'text/html', body: '<!doctype html><title>x</title><body>' + fixed + '<script>' + js.replace(/^allow\(.*\);$/gm, '') + '</script>' }); out.push(u); return r.fulfill({ contentType: 'text/javascript', body: '' }); });
      await q.goto('http://site.test/'); await q.waitForTimeout(300); const far = () => out.filter(u => !u.includes('site.test')).length; t('cp до согласия запросов ' + far(), far() === 0 && await q.evaluate(() => typeof dataLayer === 'undefined'));
      await q.evaluate(() => { ['analytics', 'marketing', 'media'].forEach(allow); }); await q.waitForTimeout(500); t('cp после согласия запросов ' + far(), far() === 3 && await q.evaluate(() => dataLayer.length === 2)); await c.close(); await p.done();
    },
    async 'compliance-152'() {
      const p = await open('compliance-152'), O = '#fz-out', H = '[data-fzx] [data-h]', set = (k, v) => p.$eval(`[data-fq="${k}"]`, (e, v) => { e.checked = v; e.dispatchEvent(new Event('change', { bubbles: true })); }, v);
      t('fz обязательных ' + await p.x(H), /5$/.test(await p.x(H)) && await p.n('[data-fzx] [data-l] li') === 7); const d = await p.x(O); t('fz согласие', d.includes('privacy@example') && !/[{}]|\[\[/.test(d));
      await p.fill('#fz-n', '<b>ООО</b>'); t('fz имя текстом', (await p.x(O)).includes('<b>ООО</b>') && await p.n(O + ' b') === 0); await p.fill('#fz-n', ''); t('fz пустое имя', /\[(название|name)/.test(await p.x(O)));
      await set('abroad', true); t('fz граница', /\[(сервис|service)/.test(await p.x(O)) && !/\[\[/.test(await p.x(O))); await set('out', true); t('fz база', await p.getAttribute(H, 'data-k') === 'bad' && await p.n('[data-fzx] .r6--bad') === 1);
      await p.pick('fzw', 'ip'); t('fz ИП без ответственного', !/22\.1/.test(await p.x('[data-fzx] [data-l]')));
      await p.pick('fzs', 'html'); t('fz код', (await p.x(O)).match(/type="checkbox"/g).length === 2 && !/checked/.test(await p.x(O)) && (await p.x(O)).match(/ required/g).length === 1); await p.pick('fzs', 'plan'); t('fz дела', /^1\. [\s\S]*\n8\. /.test(await p.x(O)));
      await p.pick('fzs', 'ad'); t('fz рассылка', /privacy@/.test(await p.x(O))); await set('mail', false); t('fz рассылка не нужна', await p.isDisabled('[data-copy="fz-out"]')); for (const k of ['form', 'count', 'abroad']) await set(k, false); t('fz только база за границей', await p.getAttribute(H, 'data-k') === 'warn' && await p.n('[data-fzx] [data-l] li') === 0 && await p.isDisabled('[data-copy="fz-out"]')); await set('out', false); t('fz ничего', await p.getAttribute(H, 'data-k') === 'info' && await p.n('[data-fzx] [data-l] li') === 0); await p.done();
    },
    async 'ai-visibility'() {
      const p = await open('ai-visibility'), O = '#av-out', H = '[data-avx] [data-h]', B = '[data-avx] [data-bars] li';
      t('av доля ' + await p.x(H), /2\D+4$/.test(await p.x(H))); t('av места', await p.$$eval('[data-avx] [data-l] li', x => x.map(e => e.className.slice(-4).replace(/\W/g, '')).join()) === 'warn,6bad,6bad,r6ok' || (await p.n('[data-avx] .r6--bad')) === 2); t('av полосы', await p.n(B) === 4 && /3\D+4/.test(await p.x(B)));
      t('av ссылка', await p.n('[data-avx] [data-l] small, [data-avx] [data-l] div span') >= 1); t('av вопросы', (await p.x(O)).split('\n').length === 6); await p.pick('avs', 'csv'); t('av csv', (await p.x(O)).split('\n').length === 5); await p.fill('#av-r', '=1+1, B|C'); t('av формула', (await p.x(O)).includes(`"'=1+1"`)); await p.pick('avs', 'md'); t('av черта', (await p.x(O)).includes('B\\|C'));
      await p.fill('#av-b', ''); t('av без имени', (await p.x('#av-e')).length > 5 && await p.getAttribute('#av-b', 'aria-invalid') === 'true' && !await p.isVisible(B)); await p.fill('#av-b', 'X'); await p.fill('#av-v', ''); t('av пусто', await p.getAttribute('#av-v', 'aria-invalid') === 'true'); await p.done();
    },
    async accessibility() {
      const p = await open('accessibility'), O = '#ac-out', H = '[data-acx] [data-h]', C = '[data-acx] [data-c]';
      t('ac контраст ' + await p.x(C), /3[.,]0:1$/.test(await p.x(C)) && await p.getAttribute(C, 'data-k') === 'bad'); t('ac замен ' + await p.x('[data-cp]'), /#6e7685/.test(await p.x('[data-cp]'))); t('ac мест ' + await p.x(H), /5$/.test(await p.x(H)) && await p.n('[data-acx] [data-l] li') === 5); t('ac задание', (await p.x(O)).match(/^\d\. /gm).length === 5);
      t('ac пример цвета', await p.$$eval('[data-pv] b', x => x.map(e => getComputedStyle(e).color).join('|')) === 'rgb(138, 148, 166)|rgb(110, 118, 133)');
      await p.pick('acs', 'css'); t('ac css', /color: #6e7685;/.test(await p.x(O))); await p.pick('acz', 'l'); t('ac крупный хватает', await p.getAttribute(C, 'data-k') === 'ok' && !await p.isVisible('[data-pv] p:last-child'));
      await p.$eval('#ac-fp', e => { e.value = '#ff0000'; e.dispatchEvent(new Event('input', { bubbles: true })); }); t('ac палитра', await p.x('#ac-f') === '#ff0000'); await p.fill('#ac-f', 'rgb(0,0,0)'); t('ac rgb', await p.x('#ac-fp') === '#000000' && /21/.test(await p.x(C)));
      await p.fill('#ac-f', 'серый'); t('ac плохой цвет', (await p.x('#ac-ce')).length > 5 && await p.getAttribute('#ac-f', 'aria-invalid') === 'true' && !await p.isVisible('[data-pv]') && await p.n('[data-acx] [data-l] li') === 5);
      await p.pick('acs', 'hand'); t('ac руками', (await p.x(O)).match(/\[ \]/g).length === 8); await p.pick('acs', 'task'); await p.fill('#ac-v', '<p>ok</p>'); t('ac чисто не значит доступно', await p.getAttribute(H, 'data-k') === 'info' && await p.isDisabled('[data-copy="ac-out"]'));
      await p.fill('#ac-v', '<img src="a" onerror="alert(1)">'.repeat(12)); t('ac много', await p.n('[data-acx] [data-l] li') === 9 && (await p.x(O)).match(/^\d+\. /gm).length === 12 && await p.n('[data-acx] img') === 0); await p.fill('#ac-v', 'текст'); t('ac не код', await p.getAttribute('#ac-v', 'aria-invalid') === 'true'); await p.done();
    },
    async 'attack-surface'() {
      const p = await open('attack-surface'), O = '#as-out', H = '[data-asx] [data-h]', L1 = '[data-asx] [data-l] li';
      t('as счет ' + await p.x(H), /6\D+8$/.test(await p.x(H)) && await p.n(L1) === 6); t('as первые ' + await p.$$eval(L1 + ' b', x => x.map(e => e.textContent).join()), /^(db|promo)\./.test(await p.x(L1 + ' b'))); t('as внешний', /GitHub Pages/.test(await p.x(O))); t('as обычные отдельно', /: 2$/.test(await p.x(O)));
      await p.pick('ass', 'cmd'); const c = await p.x(O); t('as команды', /nc -zvw3 db\./.test(c) && !/\*/.test(c) && !/nc -zvw3 (admin|www)/.test(c)); await p.pick('ass', 'csv'); t('as csv', (await p.x(O)).split('\n').length === 9);
      const d = await p.x('#as-d'); await p.fill('#as-v', `db;reboot.${d}\nadmin.${d}\nb.other.org`); await p.pick('ass', 'cmd'); t('as чужая команда не проходит', !/reboot/.test(await p.x(O))); t('as чужой домен', /1$/.test(await p.x(L1 + ':nth-last-child(2) b')) || /1$/.test(await p.x(L1 + ':last-child b')));
      await p.fill('#as-v', `www.${d}`); await p.pick('ass', 'plan'); t('as тихо', await p.getAttribute(H, 'data-k') === 'info' && await p.isDisabled('[data-copy="as-out"]')); await p.fill('#as-d', 'нет'); t('as домен', await p.getAttribute('#as-d', 'aria-invalid') === 'true'); await p.fill('#as-d', 'https://www.' + d + '/x'); t('as адрес вместо домена', await p.getAttribute('#as-d', 'aria-invalid') === 'false'); await p.done();
    },
  };


  await Promise.all(Object.entries(run).filter(([k]) => !process.env.P8_ONLY || process.env.P8_ONLY.split(',').includes(k)).map(([k, f]) => f().catch(e => bad.push(k + ': ' + e.message.split('\n')[0])))); await b.close();
  bad.forEach(x => console.log('НЕТ', x)); console.log(`${L}: ок ${ok}, нет ${bad.length}`); process.exit(bad.length ? 1 : 0);
})();
