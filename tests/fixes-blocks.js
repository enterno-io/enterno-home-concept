// Проверка общих блоков: счетчики вердикта, шаги плана, отметки «Сделано», задание, предложение регистрации.
// node tests/fixes-blocks.js http://127.0.0.1:8831 [страницы через запятую]
const { chromium } = require('playwright');
const base = process.argv[2] || 'http://127.0.0.1:8831';
const PAGES = (process.env.ONLY || 'ssl health security dns speed whois ping seo-audit rkn malware broken-links redirects propagation port-scanner email-check spam ip subdomain-enum http-status mx-lookup traceroute cms robots-checker ai-check keywords reverse-ip abuse ttl-calc csp asn screenshot tech-detect uptime-calc password-generator protocol-test ip-calc schema-checker api-latency cron-tester har cookie cors mixed-content email-header smtp-test dkim og-preview jwt http-compare compare-sites php2shell nginx2root llms-txt carbon downtime-calc formatter extended batch heartbeat compliance compliance-152 ai-visibility accessibility attack-surface seo-guard radar agency-leads brand-protect agent-commerce availability').split(' ').filter(k => !process.argv[3] || process.argv[3].split(',').includes(k));
let ok = 0; const bad = [];
const t = (n, v) => { v ? ok++ : bad.push(n); };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const run = async (k, lang) => {
    const id = k + lang, c = await b.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' }), p = await c.newPage(), errs = [];
    await c.route('**/*', r => r.request().url().startsWith(base) ? r.continue() : r.abort());
    p.on('pageerror', e => errs.push(e.message));
    p.on('requestfailed', q => { if (q.url().startsWith(base) && !/ERR_ABORTED/.test(q.failure().errorText)) errs.push('сервер не отдал ' + q.url() + ' ' + q.failure().errorText); });
    const url = a => `${base}/${k}${lang}.html?acct=${a}&view=result`;
    await p.goto(url('guest'));
    const r = await p.evaluate(() => {
      const q = (s, r) => [...(r || document).querySelectorAll(s)], vis = e => !!e && e.getClientRects().length > 0;
      const tl = q('.tly a').map(a => [+a.querySelector('b').textContent, a.getAttribute('href'), a.dataset.dckGo || '']);
      const rows = q('#all tbody tr').length, ol = q('ol.fxs');
      return {
        tl, rows, anchors: tl.every(x => document.querySelector(x[1])), steps: ol.length,
        numbered: ol.every(o => o.children.length >= 2 && getComputedStyle(o.firstElementChild).paddingLeft !== '0px' && getComputedStyle(o).gridTemplateColumns.split(' ').length <= 1),
        meta: q('dl.fxs__m').length, offer: vis(document.querySelector('#offer')), reg: q('#offer a.btn').every(a => new URL(a.href).searchParams.get('m') === (document.querySelector('form[data-own]:not([data-own="dkim"]):not([data-own="brand"])') ? null : 'https://' + document.querySelector('.rh__host').textContent.trim().split(/[\/:]/)[0])),
        lock: q('.unl').every(u => /\/register/.test(u.querySelector('a').href)), dup: q('[id]').map(e => e.id).filter((x, i, a) => a.indexOf(x) !== i),
      };
    });
    t(id + ' счетчики есть', r.tl.length >= 2);
    if (r.rows) t(id + ' сумма счетчиков = числу проверок', r.tl.reduce((a, x) => a + x[0], 0) === r.rows);
    t(id + ' ссылки счетчиков живые', r.anchors);
    t(id + ' шаги нумерованы в одну колонку', r.steps > 0 && r.numbered);
    t(id + ' у каждого шага кто и откат', r.meta === r.steps);
    t(id + ' гость видит предложение', r.offer);
    t(id + ' кнопка создает монитор', r.reg);
    if (k === 'dns') t(id + ' кнопка создает монитор DNS-изменений', /DNS-изменения|DNS changes/.test(await p.locator('#offer .ofr__c').innerText()) && !/Добавьте в кабинете|in your account/.test(await p.locator('#offer').innerText()));
    if (k === 'email-check') t(id + ' DKIM и DMARC не обещаны', /DKIM и DMARC он не видит|does not see DKIM and DMARC/.test(await p.locator('#offer').innerText()));
    t(id + ' замки ведут на регистрацию', r.lock);
    t(id + ' id не повторяются: ' + r.dup, !r.dup.length);
    if (r.rows) {
      const a = p.locator('.tly a[data-dck-go="ok"]').first();
      if (await a.count()) { await a.click(); t(id + ' счетчик включает фильтр', await p.evaluate(() => document.querySelector('input[name="dck"]:checked').value === 'ok' && [...document.querySelectorAll('#all tbody tr')].every(x => x.dataset.st === 'ok' || !x.getClientRects().length))); }
    }
    if (await p.locator('[data-prog]').count()) {
      const box = p.locator('[data-tick]'), n = await box.count();
      await box.nth(0).check();
      t(id + ' отметка засчитана', (await p.locator('[data-prog] [role=status]').textContent()).includes('1'));
      if (n > 1) t(id + ' следующий шаг раскрыт', await p.evaluate(() => document.querySelectorAll('[data-step] details')[1].open));
      await p.reload();
      t(id + ' отметка пережила перезагрузку', await box.nth(0).isChecked());
      await p.evaluate(() => document.querySelectorAll('[data-step] details').forEach(d => { d.open = true; }));
      for (let i = 1; i < n; i++) await box.nth(i).check();
      t(id + ' все сделано → проверить заново', await p.locator('.fxp__f').isVisible());
      await box.nth(0).uncheck();
      t(id + ' снятая отметка прячет итог', !(await p.locator('.fxp__f').isVisible()));
    }
    const task = await p.evaluate(() => { const e = document.querySelector('pre[id^="tk-"], pre[id^="seo-c-"][id$="-t"]'); return e ? e.textContent : ''; });
    t(id + ' задание собрано', /1\. .+\n[\s\S]*2\. /.test(task) && !/@H|undefined|None/.test(task));
    // смысл заданий: опасные и неверные советы, которые нашло ревью
    const tasks = await p.evaluate(() => [...document.querySelectorAll('pre[id^="tk-"], pre[id^="seo-c-"][id$="-t"]')].map(e => e.textContent));
    t(id + ' CAA не заменяет прежнюю запись', tasks.every(x => !/CAA 0 iodef/.test(x) || /Прежнюю CAA|existing CAA/.test(x)));
    t(id + ' копия nginx вне sites-enabled', tasks.every(x => !/sites-enabled/.test(x) || /nginx-backup/.test(x)));
    t(id + ' в каждом задании есть действие и проверка', tasks.length > 0 && tasks.every(x => /\n(3|2)\. /.test(x)));
    t(id + ' ИИ не обещан в пробном периоде', !(await p.evaluate(() => /ИИ|\bAI\b/.test(document.querySelector('#offer').textContent + [...document.querySelectorAll('.unl')].map(e => e.textContent).join()))));
    if (await p.locator('.fxp__f a').count()) t(id + ' «Проверить заново» сохраняет домен', await p.evaluate(async () => { const i = document.querySelector('#own-in') || document.querySelector('#check input'); if (i.type === 'file') { const d = new DataTransfer(); d.items.add(new File(['{}'], 'x.har')); i.files = d.files; document.querySelector('.fxp__f a').click(); await new Promise(r => setTimeout(r, 50)); return i.files.length === 1; } const v = i.tagName === 'SELECT' ? i.options[1].value : 'site.test'; i.value = v; document.querySelector('.fxp__f a').click(); await new Promise(r => setTimeout(r, 50)); return i.value === v; }));
    for (const a of ['free', 'paid']) { await p.goto(url(a)); t(`${id} ${a}: предложения нет`, !(await p.locator('#offer').isVisible())); }
    t(id + ' ошибок скриптов нет ' + errs, !errs.length);
    await c.close();
  };
  const q = PAGES.flatMap(k => [[k, ''], [k, '-en']]);
  await Promise.all(Array.from({ length: 4 }, async () => { while (q.length) { const x = q.shift(); try { await run(...x); } catch (e) { bad.push(x.join('') + ' упал: ' + e.message.split('\n')[0]); } } }));
  await b.close();
  console.log(`${ok} из ${ok + bad.length}`); bad.forEach(x => console.log('НЕТ', x)); process.exit(bad.length ? 1 : 0);
})();
