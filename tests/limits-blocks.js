// Лимиты и тарифы на страницах: числа против таблицы продукта, экран «лимит исчерпан», отсутствие противоречий.
// node tests/limits-blocks.js <база> <страницы через запятую>
const { chromium } = require('playwright');
const [base, keys] = process.argv.slice(2);
// уровни из getToolTier() (src/db.php) и числа из enterno.io/pricing, 26.12.2026; записаны отдельно от limits.py намеренно
const LOCAL = 'jwt cron-tester ip-calc uptime-calc downtime-calc password-generator har formatter'.split(' ');
const TIER = {}, OWN = { heartbeat: [10, 30, 75, 150], 'ai-visibility': [10, 25, 50, 250], accessibility: [3, 10, 25, 100], 'attack-surface': [3, 10, 25, 100], 'seo-guard': [3, 10, 25, 100], radar: [3, 10, 25, 100], 'agency-leads': [0, 0, 300, 1500], 'brand-protect': [10, 25, 50, 150], 'agent-commerce': [2, 8, 20, 60] }, FREE = { 'ai-visibility': 5, 'agency-leads': 3 }; // свой счет вместо проверок в день
'ttl-calc http-status robots-checker redirects schema-checker cms asn mixed-content llms-txt'.split(' ').forEach(k => TIER[k] = [50, 150, 300, 0, 0]);
'speed screenshot og-preview tech-detect subdomain-enum malware keywords email-check abuse broken-links seo-audit carbon compare-sites batch compliance compliance-152'.split(' ').forEach(k => TIER[k] = [8, 25, 50, 250, 1500]);
let ok = 0; const bad = [], t = (n, v) => v ? ok++ : bad.push(n), num = s => +String(s).replace(/[^\d]/g, '');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const jobs = keys.split(',').flatMap(k => ['', '-en'].map(l => [k, l]));
  const one = async ([k, l]) => {
    const id = k + l, own = OWN[k], local = LOCAL.includes(k) || !!own, N = TIER[k] || [15, 50, 80, 500, 0], p = await b.newPage({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' });
    const go = (a, v) => p.goto(`${base}/${id}.html?acct=${a}&view=${v}`);
    await go('guest', 'landing');
    const r = await p.evaluate(() => ({ trust: document.querySelector('.trust li:last-child').textContent, row: [...document.querySelectorAll('#plans tbody tr')].map(x => [...x.children].map(y => y.textContent.trim())), menu: /без[\s ]ограничений|no[\s ]limits/i.test([...document.querySelectorAll('header,.mnav,.hdr')].map(x => x.textContent).join(' ')), lim: !!document.querySelector('.v-lim'), sw: !!document.querySelector('[data-view="limit"].stw__b'), shown: !!document.querySelector('.v-lim')?.checkVisibility(), nav: document.querySelectorAll('.tnav a[href="#plans"], .sl a[href="#plans"]').length }));
    t(id + ' меню обещает без ограничений', !r.menu);
    t(id + ' подпись у формы: ' + r.trust, own ? num(r.trust) === (FREE[k] || own[0]) : local ? !/\d/.test(r.trust) : num(r.trust) === N[0]);
    const day = r.row.find(x => /в день|per day|на этой странице|Use of this|под контролем|Jobs and monitors|ИИ-проекте|AI project|под наблюдением|under watch|Сайтов в списках|Sites in lists|Проверок магазина|Store checks/.test(x[0])), want = own ? own : local ? [0, 0, 0, 0] : k === 'ssl' ? [15, 80, 500, 0] : N.slice(0, 4);
    t(id + ' числа в таблице: ' + (day || []).join('|'), day && want.every((n, i) => num(day[i + 1]) === n && (n || own || /Без лимита|No limit/.test(day[i + 1]))));
    const day5 = k === 'ai-visibility'; t(id + ' экран лимита ' + r.lim, r.lim === (!local || day5) && r.sw === (!local || day5) && !r.shown);
    if (day5) for (const a of ['guest', 'free', 'paid']) {
      await go(a, 'limit'); const q = await p.evaluate(() => { const v = s => [...document.querySelectorAll(s)].filter(e => e.checkVisibility()); return { p: v('.lim9__p').map(e => e.textContent).join(' '), li: v('.lim9__o>li').length, pr: v('.lim9 .btn--primary').map(e => e.getAttribute('href')), res: v('.v-res,.v-err,.v-prg,#report,.own').length, to: !!document.querySelector(v('.lim9__o a[href^="#"]')[0].getAttribute('href')), sig: v('#av-v').length }; });
      t(`${id} ${a}: свой лимит ${JSON.stringify(q)}`, /5\D+5/.test(q.p) && /03:00|midnight UTC/.test(q.p) && q.li === 3 && q.pr.length === 1 && q.res === 0 && q.to && q.sig === 1);
    }
    if (!local) for (const [a, n] of [['guest', N[0]], ['free', N[0]], ['paid', N[3]]]) {
      await go(a, 'limit');
      const q = await p.evaluate(() => { const v = s => [...document.querySelectorAll(s)].filter(e => e.checkVisibility()); return { p: v('.lim9__p').map(e => e.textContent).join(' '), li: v('.lim9__o>li').length, pr: v('.lim9 .btn--primary').map(e => e.href), res: v('.v-res,.v-err,.v-prg,#report,.own').length, form: v('#check').length, h: v('.lim9__c h2').length }; });
      t(`${id} ${a}: лимит «${q.p}»`, q.h === 1 && (n ? num(q.p.replace(/[«“].*?[»”]/, '').split(/[,.]/)[0]) === +`${n}${n}` && /через \d|in \d/.test(q.p) : !/\d/.test(q.p)));
      t(`${id} ${a}: действий ${q.li}, кнопок ${q.pr.length}`, n ? q.li === 3 && q.pr.length === 1 && (a === 'guest' ? /register/ : /pricing/).test(q.pr[0]) : q.li === 0);
      t(`${id} ${a}: лишнее на экране ${q.res}, форма ${q.form}`, q.res === 0 && q.form === 1);
    }
    await go('free', 'result');
    const s = await p.evaluate(() => { const e = [...document.querySelectorAll('.sbs.a-free')].find(x => x.checkVisibility()); return e ? [e.textContent, e.querySelector('a').getAttribute('href')] : null; });
    t(id + ' следующий шаг бесплатного: ' + s, s && /299|\$5/.test(s[0]) && s[1] === '#plans' && (local || s[0].includes(String(N[1]))));
    const c = await p.evaluate(() => { const e = [...document.querySelectorAll('.lim9l')].filter(x => x.checkVisibility()); return e.length === 1 ? e[0].querySelector('span').textContent : e.length ? 'видно дважды' : ''; });
    t(`${id} остаток «${c}»`, local ? !c : num(c) === +`${N[0] - 1}${N[0]}`);
    await go('guest', 'error');
    t(id + ' попытка не списана', (local && k !== 'ai-visibility') !== await p.evaluate(() => !!document.querySelector('.lim9k')?.checkVisibility()));
    await p.close();
  };
  await Promise.all([1, 2, 3, 4].map(async () => { while (jobs.length) await one(jobs.shift()); }));
  await b.close(); console.log(`ok ${ok}, провалов ${bad.length}`); bad.slice(0, 25).forEach(x => console.log(x));
})();
