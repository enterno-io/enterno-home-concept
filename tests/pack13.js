// node tests/pack13.js <ширины> [снимки: каталог]. Общая часть как в tests/pack10.js, блоки свои.
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const ROOT = path.join(__dirname, '..'), AXE = fs.readFileSync(process.env.AXE || require.resolve('axe-core/axe.min.js'), 'utf8');
const WS = (process.argv[2] || '1440,390').split(',').map(Number), SHOT = process.argv[3];
const MT = { html: 'text/html', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', woff2: 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MT[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
const PG = Object.fromEntries(['pagerduty', 'splunk', 'opsgenie', 'servicenow', 'push', 'zapier', 'make', 'n8n', 'mattermost'].map(k => ['integration-' + k, ['acct=guest', 'acct=paid']]));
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
    const T = s => pg.locator(s).first().textContent().then(x => x.replace(/\u00a0/g, ' ').trim()), en = !!l, go = k => pg.goto(`${B}${k}${l}.html`), V = s => pg.locator(s).isVisible(); cur = `${w} блоки${l}`;
    const C = require('../pack13-core.js'), go2 = k => go('integration-' + k), set = (id, v) => pg.evaluate(([i, x]) => { const e = document.getElementById(i); e.value = x; e.dispatchEvent(new Event('change', { bubbles: true })); }, [id, v]);
    const send = async (id, v) => { await pg.fill(`#${id}-u`, v); await pg.locator(`#${id} button[type=submit]`).click(); }, tag = en ? 'your site' : 'ваш сайт';
    const after = async (n, id) => { await send(id, 'плохо'); eq(n + ': плохой адрес', [(await T(`#${id}-e`)).length > 5, await V('#go')].join(), 'true,false'); await send(id, 'https://My.site.ru/a?b=1'); eq(n + ': свой сайт', [await pg.locator('#res').textContent().then(x => x.includes('my.site.ru')), await T('#res-t'), await V('#go')].join(), `true,${tag},true`); eq(n + ': нигде не осталось образца', await pg.locator('#res').innerText().then(x => x.includes('shop.example')), false); if (w <= 960) eq(n + ': результат на экране', await pg.locator('#res').evaluate(x => { const b = x.getBoundingClientRect(); return b.top >= 0 && b.top < 200; }), true); };
    const chk = async (fn, no, yes) => { await pg.fill(`#ck-${fn}`, no); await pg.keyboard.press('Enter'); eq(fn + ' чужой', await pg.locator(`#ckm-${fn}.is-bad`).count(), 1); await pg.fill(`#ck-${fn}`, yes); eq(fn + ' сброс', await pg.locator(`#ckm-${fn}.is-bad`).count(), 0); await pg.keyboard.press('Enter'); eq(fn + ' верный', await pg.locator(`#ckm-${fn}.is-ok`).count(), 1); };
    /* поля сегмента: каждая вкладка блока открывает свой вид */
    const views = async (n, box, ks) => { for (const k of ks) { await pg.locator(`${box} [data-msg=${k}]`).click(); eq(`${n}: вид ${k}`, [await V(`${box} [data-msgv=${k}]`), await pg.locator(`${box} [data-msgv]:visible`).count()].join(), 'true,1'); } };
    const HK = 'https://alert.victorops.com/integrations/generic/20131114/alert/1234abcd-0000-1111-2222-abcdef123456';
    await go2('pagerduty'); await after('pagerduty', 'f13'); await views('pagerduty', '#res', ['up', 'js', 'down']); const pj = JSON.parse(await pg.locator('#pd-j code').textContent());
    eq('событие', [pj.event_action, pj.dedup_key, pj.payload.source, pj.payload.severity, pj.payload.class, pj.payload.custom_details.monitor_url].join(), 'trigger,enterno-monitor-4821-incident-90317,my.site.ru,critical,monitor_down,https://my.site.ru');
    eq('текст события', pj.payload.summary, en ? '[HTTP] my.site.ru is DOWN — HTTP 502 Bad Gateway' : '[HTTP] my.site.ru недоступен — HTTP 502 Bad Gateway'); await chk('pdkey', 'a'.repeat(20), 'a1'.repeat(16));
    for (const k of ['lost', 'flap', 'one']) { await pg.locator(`main [data-msg=${k}]`).click(); eq('склейка ' + k, await V(`main [data-msgv=${k}]`), true); }

    eq('скринридеру', (await T('#res-s')).includes('my.site.ru'), true);
    await go2('splunk'); const sv = async v => { await pg.fill('#fs-u', v); await pg.keyboard.press('Enter'); return pg.getAttribute('#vd', 'class'); };
    eq('splunk верный', [await sv(HK + '/web'), await T('[data-sk]'), await T('[data-sr]'), await V('#go'), await pg.getAttribute('#fs-u', 'aria-invalid')].join(), 'p12v p12v--ok,…3456,web,true,'); if (w <= 960) eq('splunk: ответ на экране', await pg.locator('#vd').evaluate(x => { const b = x.getBoundingClientRect(); return b.top >= 0 && b.top < innerHeight; }), true);
    eq('splunk ключ не в тексте', await pg.locator('main').innerText().then(x => x.includes('abcdef123456')), false);
    eq('splunk заглушка', [await sv(HK + '/$routing_key') !== 'p12v p12v--ok', await V('#vd dl'), await V('#go'), await pg.getAttribute('#fs-u', 'aria-invalid')].join(), 'true,false,true,true'); await pg.fill('#fs-u', 'x'); eq('splunk ответ ушел', [await V('#vd'), await V('#go')].join(), 'false,false');
    eq('splunk чужой', [await sv('https://a.ru/x'), await V('#go')].join(), 'p12v p12v--bad,false'); eq('splunk пусто', [await sv(''), await pg.evaluate(() => document.activeElement.id)].join(), 'p12v p12v--bad,fs-u'); await views('splunk', '#res', ['up', 'down']);

    await go2('opsgenie'); eq('дни', (await T('#og-t')).includes(String(C.opsDays(Date.now()))), true); await after('opsgenie', 'f13'); await set('og-p', 'P1'); eq('приоритет', [...new Set(await pg.locator('[data-pr]').allTextContents())].join(), 'P1'); await views('opsgenie', '#res', ['up', 'down']);

    await go2('servicenow'); await after('servicenow', 'f13'); for (const [a, b, p] of [['1', '1', '1'], ['3', '3', '5'], ['1', '3', '3']]) { await set('sn-i', a); await set('sn-r', b); eq(`приоритет ${a}-${b}`, [await pg.locator('[data-mx].is-on').count(), await pg.getAttribute('[data-mx].is-on', 'data-mx'), await T('[data-im]'), await T('[data-ur]'), (await T('[data-pri]')).slice(0, 1), await pg.locator('[data-mx][aria-current]').count()].join(), `1,${a}-${b},${a},${b},${p},1`); }
    await views('servicenow', '#res', ['up', 'down']); await chk('snow', 'https://acme.service-now.com/nav_to.do', 'acme.service-now.com');

    await go2('zapier'); await after('zapier', 'f13'); const zt = {}; for (const r of ['sheets', 'trello', 'asana']) { await set('zp-r', r); zt[r] = [await T('#zp-a'), await pg.locator('#zp-f').innerText()]; } eq('сценарии', [zt.sheets[0], zt.trello[0], zt.asana[0]].map(x => x.split(',')[0]).join(), 'Google Sheets,Trello,Asana'); eq('сценарий: сайт и фильтр', Object.values(zt).every(x => x[1].includes('https://my.site.ru') && x[1].includes('monitor.down')), true);
    await views('zapier', '#res', ['d', 'z']); await pg.locator('#res [data-msg=d]').click(); eq('поля zapier', (await T('#fl')).includes('monitor__url'), true); await chk('zapier', 'https://zapier.com/editor/1', 'https://hooks.zapier.com/hooks/catch/123456/abc12d/');

    await go2('make'); await after('make', 'f13'); const mt = {}; for (const r of ['down', 'up', 'one']) { await set('mk-r', r); mt[r] = [await pg.locator('#mk dl').count(), await T('#mk'), await T('#fl')]; }
    eq('make правила', [mt.down[0], mt.down[1].includes('monitor.down'), mt.up[1].includes('monitor.up'), mt.up[2].includes('recovered_after'), mt.one[0], mt.one[1].includes('Contains') && mt.one[1].includes('//my.site.ru')].join(), '1,true,true,true,2,true'); await views('make', '#res', ['d', 'z']); await chk('make', 'https://eu1.make.com/1/scenarios/2/edit', 'https://hook.eu1.make.com/abcdefghij123');

    const wf = async () => JSON.parse(await pg.locator('#wf code').textContent());
    await go2('n8n'); await after('n8n', 'f13'); const n1 = await wf(); await set('wf-to', 'rocket'); await pg.locator('label:has(#wf-d)').click(); const n2 = await wf();
    eq('сценарий n8n', [n1.nodes.length, n2.nodes.length, n1.nodes.at(-1).parameters.url.endsWith('/your-key'), n2.nodes.at(-1).parameters.url.endsWith('/your-id/your-token'), n1.nodes[0].parameters.path === n2.nodes[0].parameters.path, /^enterno-[0-9a-f]{20}$/.test(n1.nodes[0].parameters.path)].join(), '2,3,true,true,true,true');
    await pg.locator('#res [data-msg=m]').click(); eq('без восстановления', await pg.locator('#res [data-upm]:visible').count(), 0); await pg.locator('label:has(#wf-d)').click(); eq('с восстановлением', await pg.locator('#res [data-upm]:visible').count() > 0, true); await pg.locator('#res [data-msg=j]').click(); await pg.locator('[data-copy=wf]').click(); await pg.waitForTimeout(100); eq('копия n8n', (await T('[data-copy=wf]')).includes(en ? 'Copied' : 'Скопировано'), true);
    await chk('n8n', 'https://n.my.ru/webhook-test/abc', 'https://n.my.ru/webhook/abc');

    await go2('mattermost'); await after('mattermost', 'f13'); await pg.locator('label:has(#wf-a)').click(); eq('@channel', [await pg.locator('#res [data-at]:visible').count() > 0, (await wf()).nodes.at(-1).parameters.jsonBody.includes('@channel ')].join(), 'true,true'); await pg.locator('label:has(#wf-a)').click(); eq('без @channel', [await pg.locator('#res [data-at]:visible').count(), (await wf()).nodes.at(-1).parameters.jsonBody.includes('@channel')].join(), '0,false'); await views('mattermost', '#res', ['j', 'm']);

    /* push: каждое состояние браузера подставлено до загрузки страницы */
    const push = async (init, up) => { const p = await ctx.newPage(); p.on('pageerror', e => bad.push(`${cur} push ${e}`)); await p.addInitScript(init); await p.goto(`${B}integration-push${l}.html`); if (up) await p.locator('#res [data-msg=up]').click(); await p.locator('#pu-b').click(); await p.waitForTimeout(80); const o = [await p.locator('#pu-s').textContent(), await p.evaluate(() => (window.__n || []).join('|'))]; await p.close(); return o; };
    const fake = (perm, after, thr) => `window.__n=[];window.Notification=function(t,o){${thr ? 'throw new TypeError("x")' : "__n.push(t+'/'+o.body)"}};Notification.permission='${perm}';Notification.requestPermission=function(){Notification.permission='${after || perm}';return Promise.resolve(Notification.permission)};`;
    eq('push разрешен', (await push(fake('granted')))[1], '⚠ shop.example/HTTP 502 Bad Gateway'); eq('push восстановлен', (await push(fake('granted'), true))[1], '✅ shop.example/' + (en ? 'Recovered after 11m' : 'Восстановлен через 11m')); eq('push после вопроса', (await push(fake('default', 'granted')))[1].length > 0, true);
    const say = [await push(fake('denied')), await push(fake('default', 'denied')), await push(fake('default')), await push(fake('granted', '', true)), await push('delete window.Notification;'), await push(fake('granted') + "Object.defineProperty(navigator,'userAgent',{get:function(){return 'iPhone'}});")]; eq('push ответы', [say.every(x => x[0].length > 20 && !x[1]), new Set(say.map(x => x[0])).size].join(), 'true,5');
    await go2('push'); await after('push', 'f13'); await views('push', '#res', ['up', 'down']);
    await ctx.close();
  }
  await br.close(); srv.close(); const u = {}; bad.forEach(x => { const k = x.replace(/^(axe )?\d+ /, '$1'); (u[k] = u[k] || []).push(x.match(/\d+/)[0]); });
  Object.entries(u).slice(0, 45).forEach(([k, v]) => console.log([...new Set(v)].join('/'), k.slice(0, 260))); console.log(`страниц ${runs}, блоки ${ok}, находок ${bad.length}`); process.exit(bad.length ? 1 : 0);
});
