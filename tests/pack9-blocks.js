// Блоки девятого пакета в браузере: node tests/pack9-blocks.js [база], язык P9_LANG=ru|en
const { chromium } = require('playwright');
const base = process.argv[2] || 'http://127.0.0.1:8831', L = process.env.P9_LANG || 'ru', ru = L === 'ru', d = ru ? 'example.ru' : 'example.com';
let ok = 0; const bad = []; const t = (n, v) => { v ? ok++ : bad.push(n); };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const open = async (k, w) => {
    const c = await b.newContext({ viewport: { width: w || 1280, height: 900 }, reducedMotion: 'reduce', acceptDownloads: true }), p = await c.newPage(); p.errs = []; p.out = [];
    await c.route('**/*', r => { const u = r.request().url(); if (u.startsWith(base) || u.startsWith('blob:')) return r.continue(); p.out.push(u); return r.abort(); });
    p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => /Content Security|Uncaught/.test(m.text()) && p.errs.push(m.text()));
    await p.goto(`${base}/${k}${ru ? '' : '-en'}.html`); await p.waitForFunction(() => document.readyState === 'complete');
    p.x = s => p.$eval(s, e => (e.value === undefined || e.tagName === 'LI' ? e.textContent : e.value).trim());
    p.n = s => p.$$eval(s, e => e.length);
    p.all = s => p.$$eval(s, e => e.map(x => x.textContent.trim()).join(' | '));
    p.pick = (n, v) => p.$eval(`input[name="${n}"][value="${v}"]`, e => { e.checked = true; e.dispatchEvent(new Event('change', { bubbles: true })); });
    p.done = async () => { t(k + ': ошибок нет ' + p.errs, !p.errs.length); t(k + ': запросов наружу нет ' + p.out, !p.out.length); t(k + ': подстановок не осталось', !/\{[a-z]\}|undefined|NaN|\[object/.test(await p.evaluate(() => document.querySelector('main').innerText))); await c.close(); };
    return p;
  };
  const run = {
    async 'seo-guard'() {
      const p = await open('seo-guard'), O = '#sg-out', H = '[data-sgx] [data-h]', LI = '[data-sgx] [data-l] li';
      t('sg решение ' + await p.x(H), await p.$eval(H, e => e.dataset.k) === 'bad' && /noindex/.test(await p.all(LI))); t('sg задание', /^\S/.test(await p.x(O)) && /1\. /.test(await p.x(O)));
      for (const [k, re] of [['gl', /^seo-check:[\s\S]*\$CI_COMMIT_SHA/], ['gha', /seo-check:\n    needs: deploy[\s\S]*secrets\.ENTERNO_KEY/], ['sh', /^API=https:\/\/enterno\.io\/api\/v4\/seo-guard/]]) { await p.pick('sgs', k); const v = await p.x(O); t('sg ' + k, re.test(v) && v.includes('domain=' + d) && /-lt 3/.test(v)); }
      await p.pick('sgs', 'task'); await p.fill('#sg-b', await p.$eval('#sg-a', e => e.value)); t('sg без изменений ' + await p.x(H), await p.$eval(H, e => e.dataset.k) === 'ok' && await p.n(LI) === 1);
      await p.pick('sgc', '404'); t('sg 404', await p.$eval(H, e => e.dataset.k) === 'bad'); await p.pick('sgc', '200');
      await p.pick('sgs', 'sh'); for (const x of ['x$(id)', 'a;id', 'a&#10;id&#10;', 'a`id`', "a'b.ru"]) { await p.fill('#sg-a', `<html><link rel="canonical" href="https://${x}/"><h1>a</h1></html>`); const v = await p.x(O); t('sg чужой canonical ' + x, v.includes('domain=' + d + ' ') && !/\$\(id|;id|`id|^id/m.test(v)); } await p.pick('sgs', 'task'); await p.fill('#sg-b', 'просто текст'); t('sg не html', (await p.x('#sg-e')).length > 5 && await p.getAttribute('#sg-b', 'aria-invalid') === 'true' && await p.isDisabled('[data-copy="sg-out"]') && await p.n(LI) === 0);
      await p.fill('#sg-b', '<html><title><img src=x onerror=window.z=1></title><h1><img src=x onerror=window.z=1></h1></html>'); t('sg чужой код не выполнен', !await p.evaluate(() => window.z)); await p.done();
    },
    async radar() {
      const p = await open('radar'), O = '#rd-out', LI = '[data-rdx] [data-l] li';
      t('rd строк ' + await p.n(LI), await p.n(LI) === 4); t('rd рост ' + await p.all(LI), ru ? /\+20%/.test(await p.all(LI)) : /\+21%/.test(await p.all(LI))); t('rd сводка', (await p.x(O)).split('•').length === 5);
      await p.pick('rds', 'csv'); t('rd csv', (await p.x(O)).split('\n').length === 5); await p.pick('rds', 'js'); t('rd код', /querySelectorAll/.test(await p.x(O))); await p.pick('rds', 'msg');
      await p.fill('#rd-b', await p.$eval('#rd-a', e => e.value)); t('rd без изменений', await p.$eval('[data-rdx] [data-h]', e => e.dataset.k) === 'ok');
      await p.fill('#rd-b', 'нет цен'); t('rd ошибка', (await p.x('#rd-e')).length > 5 && await p.isDisabled('[data-copy="rd-out"]') && await p.n(LI) === 0);
      await p.fill('#rd-b', '=cmd() | 5 ₽'); await p.pick('rds', 'csv'); t('rd формула в csv обезврежена', /"'=cmd/.test(await p.x(O))); await p.done();
    },
    async 'agency-leads'() {
      const p = await open('agency-leads'), O = '#al-out', H = '[data-alx] [data-h]', s = async () => +((await p.x(H)).match(/\d+/) || [-1])[0];
      t('al балл ' + await s(), await s() === 46); t('al письмо', (await p.x(O)).includes(d)); await p.pick('als', 'call'); t('al звонок', /^1\. /.test(await p.x(O))); await p.pick('als', 'csv'); t('al csv', (await p.x(O)).split('\n').length === 2); await p.pick('als', 'mail');
      await p.pick('alw', 'stub'); t('al заглушка ' + await s(), await s() === 5); await p.pick('alw', 'down'); t('al не открылся', await s() === 0 && await p.isDisabled('[data-copy="al-out"]')); await p.pick('alw', 'biz');
      await p.$$eval('[data-alx] [data-aq]', x => x.forEach(e => { e.checked = true; })); await p.pick('alw', 'biz'); t('al все отмечено ' + await s(), await s() > 80 && await s() <= 100);
      await p.$$eval('[data-alx] [data-aq]', x => x.forEach(e => { e.checked = false; })); await p.pick('alw', 'biz'); t('al ничего не отмечено', await p.n('[data-alx] [data-l] li') === 0 && await p.isDisabled('[data-copy="al-out"]'));
      await p.fill('#al-d', ''); t('al пусто', (await p.x('#al-e')).length > 5); await p.done();
    },
    async 'brand-protect'() {
      const p = await open('brand-protect'), O = '#bp-out';
      t('bp пример виден', !await p.isVisible('[data-mine]')); await p.fill('#own-in', ru ? 'romashka.ru' : 'contoso.com'); await p.click('#check button[type=submit]');
      t('bp карточка ' + await p.x('#own-v'), await p.isVisible('[data-mine]') && /\d/.test(await p.x('#own-v')) && await p.n('#mine .bp9>li') === 5); t('bp отметки', await p.n('#mine .bp9 mark') === 5); t('bp фокус', await p.evaluate(() => document.activeElement.id === 'own-h'));
      t('bp адрес чист', !(await p.evaluate(() => location.href)).match(/romashka|contoso/)); t('bp блок обновился', await p.x('#bp-v') === (ru ? 'romashka.ru' : 'contoso.com'));
      const dl = p.waitForEvent('download'); await p.click('[data-dl-own]'); t('bp файл', (await (await dl).suggestedFilename()) === 'domains.txt');
      for (const [k, re] of [['cmd', /done <<'LIST'\n[a-z0-9.\n-]+\nLIST$/], ['csv', /Punycode/], ['mail', ru ? /^Кому/ : /^To/], ['list', /^\S+\.\S+\n/]]) { await p.pick('bps', k); t('bp ' + k, re.test(await p.x(O))); }
      for (const k of ['zone', 'look', 'affix', 'typo']) { await p.pick('bpk', k); t('bp ' + k + ' строки', await p.n('[data-bpx] [data-l] li') > 0 && await p.n('[data-bpx] [data-l] mark') > 0); }
      await p.fill('#own-in', 'не домен'); await p.click('#check button[type=submit]'); t('bp ошибка', !await p.isVisible('[data-mine]') && (await p.x('#chk-err')).length > 5); await p.fill('#own-in', ''); await p.click('#check button[type=submit]'); t('bp пусто', (await p.x('#chk-err')).length > 5);
      await p.click('#check .ex'); t('bp пример из списка', await p.isVisible('[data-mine]')); await p.done();
    },
    async 'agent-commerce'() {
      const p = await open('agent-commerce'), O = '#am-out', H = '[data-amx] [data-h]', ld = async () => JSON.parse((await p.x(O)).match(/<script[^>]*>([\s\S]*)<\/script>/)[1]);
      t('am балл ' + await p.x(H), /\d/.test(await p.x(H)) && await p.$eval(H, e => e.dataset.k) === 'bad'); const j = await ld(); t('am разметка ' + JSON.stringify(j.offers), j['@type'] === 'Product' && j.offers.priceCurrency === (ru ? 'RUB' : 'USD') && String(j.offers.price) === (ru ? '18900' : '249'));
      await p.pick('ams', 'task'); t('am задание', /1\. /.test(await p.x(O))); await p.pick('ams', 'ask'); t('am вопрос', /18900|249/.test(await p.x(O))); await p.pick('ams', 'ld');
      const out = await p.x(O); await p.fill('#am-v', out); t('am своя разметка принимается ' + await p.x(H), !/bad/.test(await p.$eval(H, e => e.dataset.k)));
      await p.fill('#am-v', '<h1>Кресло</h1>'); t('am нет товара', await p.$eval(H, e => e.dataset.k) === 'bad'); await p.fill('#am-v', '<script type="application/ld+json">{"@type":"Product","name":"</scr' + 'ipt><img src=x onerror=window.z=1>"}</script>'); t('am чужой код', !await p.evaluate(() => window.z)); await p.fill('#am-v', ''); t('am пусто', (await p.x('#am-e')).length > 5 && await p.isDisabled('[data-copy="am-out"]')); await p.done();
    },
  };
  for (const k of Object.keys(run)) { try { await run[k](); } catch (e) { bad.push(k + ': ' + e.message.split('\n')[0]); } }
  await b.close(); console.log(`${L} ok ${ok}, провалов ${bad.length}`); bad.forEach(x => console.log(x));
  process.exitCode = bad.length ? 1 : 0;
})();
