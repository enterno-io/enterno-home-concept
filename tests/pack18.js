/* Документы, экраны одного действия и страницы ошибок: node tests/pack18.js 1440,390 (ONLY_LANG=ru|en, PART=docs|act1|act2|alone, SHOTS=каталог) */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

if (!process.env.OWNER) { console.error('Задайте OWNER: фамилия владельца на двух языках через |'); process.exit(2); }
const OWNER = new RegExp(process.env.OWNER + '|\\b\\d{12}\\b', 'i');
const DOCS = ['privacy', 'offer', 'consent', 'marketing-consent', 'reviews-rules'];
const ACT = { unsubscribe: 5, 'email-change': 8, 'watch-confirm': 9, 'reviews-complaint-confirm': 5, 'successful-payment': 6, 'failed-payment': 1, 403: 3 };
const PART = process.env.PART || '';
const on = k => !PART || PART === k;
const ALONE = ['500', 'error-503', 'offline'];
const langs = process.env.ONLY_LANG ? [process.env.ONLY_LANG === 'en' ? '-en' : ''] : ['', '-en'];
const widths = (process.argv[2] || '1440,390').split(',').map(Number);
const src = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'svc_docs.json'), 'utf8'));
let ok = 0;
let bad = 0;
const t = (n, v, x = '') => { if (v) { ok++; return; } bad++; console.log('НАХОДКА', n, String(x).slice(0, 400)); };

function standard() {
  return ['.p10cr', 'main h1', '.p10h .lead'].map(s => {
    const e = document.querySelector(s);
    const y = getComputedStyle(e);
    return [y.fontSize, y.fontWeight, y.color, y.fontFamily, Math.round(e.getBoundingClientRect().left)].join();
  }).join('|');
}

function measure() {
  const all = s => [...document.querySelectorAll(s)];
  const ids = all('[id]').map(e => e.id);
  const m = document.querySelector('main').cloneNode(true);
  m.querySelectorAll('.sd-x, [lang=ru], template, .sr').forEach(e => { if (e.matches('.sd-x') && document.documentElement.lang === 'ru') e.remove(); else if (!e.matches('.sd-x')) e.remove(); });
  return {
    side: document.documentElement.scrollWidth - innerWidth,
    h1: all('h1').length,
    dup: ids.filter((e, i) => ids.indexOf(e) !== i),
    no: all('main a[href^="#"]').map(a => a.getAttribute('href')).filter(h => !document.getElementById(h.slice(1))),
    rob: document.querySelector('meta[name=robots]')?.content,
    txt: m.textContent,
    st: all('main [style]').length,
    small: all('main button, main .btn, .kb-toc a, .sd-l a, .sd-t a').filter(e => e.checkVisibility() && e.getBoundingClientRect().height < 24).length,
    cut: all('main .btn, main h1, main button, .sd-x table').filter(e => e.checkVisibility() && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline').map(e => e.textContent.slice(0, 40)),
  };
}

(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const axe = fs.readFileSync(process.env.AXE, 'utf8');
  for (const w of widths) for (const l of langs) {
    const c = await b.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' });
    const p = await c.newPage();
    const err = [];
    const net = [];
    p.on('pageerror', e => err.push(e.message));
    p.on('console', m => m.type() === 'error' && err.push(m.text()));
    await c.route('**/*', r => { const u = r.request().url(); if (/^(file|data):/.test(u)) return r.continue(); net.push(u); return r.abort(); });
    const go = (k, q = '') => p.goto('file://' + path.join(__dirname, '..', k + l + '.html') + q);
    const shot = n => process.env.SHOTS && p.screenshot({ path: `${process.env.SHOTS}/${n}${l}-${w}.png`, fullPage: !DOCS.includes(n) });
    const base = async (id, ref) => {
      if (ref) { const s = await p.evaluate(standard); t(id + ' стандарт', s === ref, s.split(',').map((x, i) => x === ref.split(',')[i] ? '' : i + ':' + x + '≠' + ref.split(',')[i]).filter(Boolean).join(' ')); }
      const m = await p.evaluate(measure);
      t(id + ' вбок', m.side <= 0, m.side);
      t(id + ' один H1', m.h1 === 1, m.h1);
      t(id + ' повтор id', !m.dup.length, m.dup);
      t(id + ' якоря', !m.no.length, m.no);
      t(id + ' noindex', /noindex/.test(m.rob));
      t(id + ' style', !m.st);
      t(id + ' мелкие цели', !m.small, m.small);
      t(id + ' обрезано', !m.cut.length, m.cut);
      t(id + ' личные данные', !OWNER.test(await p.content()));
      t(id + ' язык', l ? !/[а-яё]/i.test(m.txt) : !/ё/i.test(m.txt), (m.txt.match(l ? /.{0,20}[а-яё]+.{0,20}/i : /.{0,20}ё.{0,20}/i) || [])[0]);
      await p.addScriptTag({ content: axe });
      const a = await p.evaluate(() => axe.run('body main', { preload: false, runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] }).then(r => r.violations.map(v => v.id + ': ' + v.nodes.slice(0, 2).map(q => q.target).join(' ; '))));
      t(id + ' axe', !a.length, a.join(' | '));
    };
    await go('for-ai-agents');
    const ref = await p.evaluate(standard);
    if (on('docs')) for (const k of DOCS) {
      await go(k); await base(`${w} ${k}${l}`, ref); await shot(k);
      const d = src[k][l ? 'en' : 'ru'];
      const want = [d.pre, ...d.s.map(s => s[1] + s[2])].join('').replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/\s+/g, '');
      const got = await p.$eval('.sd-x', e => { const q = e.cloneNode(true); q.querySelectorAll('caption').forEach(x => x.remove()); return q.textContent.replace(/\s+/g, ''); });
      t(`${w} ${k}${l} текст дословно`, want === got, want.length + '/' + got.length);
    }
    if (on('docs')) {
    await go('privacy', '#privInventoryTitle');
    t('реестр', await p.$$eval('.sd-ck tbody tr', e => e.length) === 10 && await p.$$eval('[data-ck]', e => e.length) === 8);
    await p.click('[data-ck]');
    t('cookie отключена', /^(Включить|Enable) lang/.test(await p.getAttribute('[data-ck]', 'aria-label')) && (await p.textContent('#ck-n')).length > 5);
    if (!l) { await go('offer'); t('ссылка на пункт', await p.$$eval('.sd-x a[href="#p10-6"]', e => e.length) > 0); }
    }
    for (const [i, [k, n]] of Object.entries(ACT).entries()) {
      if (!on(i % 2 ? 'act1' : 'act2')) continue;
      await go(k);
      const st = await p.$$eval('template[data-t]', e => e.map(x => x.getAttribute('data-t')));
      t(`${k} состояний`, st.length === n, st.length);
      for (const s of st) {
        await go(k, '?state=' + s);
        t(`${k} ${s} показано`, await p.getAttribute('.spg', 'data-s') === s);
        await base(`${w} ${k}${l} ${s}`, ref);
        await shot(k + '.' + s);
      }
    }
    if (on('alone')) {
    const S = () => p.getAttribute('.spg', 'data-s');
    const H = () => p.evaluate(() => document.activeElement.id);
    for (const [k, q, to] of [['unsubscribe', '', 'done'], ['email-change', '', 'done'], ['email-change', '?state=cancel', 'kept'], ['reviews-complaint-confirm', '', 'hidden']]) {
      await go(k, q); await p.click('[data-go]');
      t(`${k}${q} действие`, await S() === to && await H() === 'h1', await S());
    }
    await go('watch-confirm'); await p.click('#wc [type=submit]');
    t('без согласий нельзя', await S() === 'ask' && await H() === 'wc-t' && await p.$$eval('#wc .chk__err:not(:empty)', e => e.length) === 2);
    await p.check('#wc-t'); await p.check('#wc-p');
    t('реклама не отмечена', !(await p.isChecked('#wc-m')) && await p.$$eval('#wc .chk__err:not(:empty)', e => e.length) === 0);
    await p.click('#wc [type=submit]'); t('мониторинг включен', await S() === 'made');
    await go('403'); await p.click('[data-rq]'); await p.waitForTimeout(100);
    t('403 копирование', (await p.textContent('#rq-n')).length > 5);
    const u = new URL(await p.$eval('a[href*="request_id"]', a => a.href));
    await p.goto(u.href); t('номер в обращении', (await p.inputValue('#ct-msg')).includes(u.searchParams.get('request_id')));
    for (const k of ALONE) { await go(k); await base(`${w} ${k}${l}`); await shot(k); t(k + ' автономность', !(await p.$$('link,img,script[src]')).length); }
    for (const k of ['500', 'error-503', 'unsubscribe', 'privacy']) {
      const q = await b.newContext({ viewport: { width: w, height: 900 }, javaScriptEnabled: false });
      const n = await q.newPage();
      await n.goto('file://' + path.join(__dirname, '..', k + l + '.html'));
      const dead = await n.locator('main button:visible').count();
      t(k + ' без JS нет мертвых кнопок', dead === 0, dead);
      await q.close();
    }
    await go('email-change', '?state=late'); t('заголовок вкладки', (await p.title()).startsWith(await p.textContent('#h1')), await p.title());
    await go('500'); await Promise.all([p.waitForNavigation(), p.click('#r')]); t('500 повтор', /500/.test(p.url()));
    await p.clock.install(); await go('error-503'); await p.clock.runFor(301000);
    t('503 конец отсчета', (await p.textContent('#say')).length > 5, await p.textContent('#say'));
    await p.clock.resume();
    await go('error-503'); await p.waitForTimeout(1300);
    t('503 отсчет', /4:5\d/.test(await p.textContent('#n')) && /\d\d:\d\d/.test(await p.textContent('#at')));
    }
    t(w + l + ' ошибки скриптов', !err.length, err.join(' | '));
    t(w + l + ' сеть', !net.length, net.join(' '));
    await c.close();
  }
  await b.close();
  console.log('pack18', PART, process.env.ONLY_LANG || '', process.argv[2], ok, 'прошло,', bad, 'находок');
  process.exit(bad ? 1 : 0);
})();
