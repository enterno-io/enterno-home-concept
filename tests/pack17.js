/* Служебные страницы в браузере: node tests/pack17.js 1440,390 (ONLY_LANG=ru|en, SHOTS=каталог). Нужны CHROME и AXE */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const K = ['about', 'contact', 'help', 'changelog', 'monitoring-ips', 'methodology'];
const langs = process.env.ONLY_LANG ? [process.env.ONLY_LANG === 'en' ? '-en' : ''] : ['', '-en'];
const widths = (process.argv[2] || '1440,390').split(',').map(Number);
let ok = 0;
let bad = 0;
const t = (n, v, x = '') => {
  if (v) { ok++; return; }
  bad++;
  console.log('НАХОДКА', n, String(x).slice(0, 400));
};

function standard() {
  return ['.p10cr', 'main h1', '.p10h .lead', 'main .sec .sec__head h2'].map(s => {
    const e = document.querySelector(s);
    const y = getComputedStyle(e);
    const left = s.endsWith('h2') ? '' : Math.round(e.getBoundingClientRect().left);
    return [y.fontSize, y.fontWeight, y.color, y.fontFamily, left].join();
  }).join('|');
}

function measure() {
  const all = s => [...document.querySelectorAll(s)];
  const ids = all('[id]').map(e => e.id);
  return {
    side: document.documentElement.scrollWidth <= innerWidth,
    h1: all('h1').length,
    dup: ids.filter((e, i) => ids.indexOf(e) !== i),
    no: all('main a[href^="#"]').map(a => a.getAttribute('href')).filter(h => !document.getElementById(h.slice(1))),
    rob: document.querySelector('meta[name=robots]')?.content,
    txt: document.querySelector('main').innerText,
    st: all('main [style]:not(input[type=range])').length, // закраску ползунка ставит общий ui.js
    small: all('main button, main .btn, main .sv-top label').filter(e => e.checkVisibility() && e.getBoundingClientRect().height < 24).length,
  };
}

async function common(p, id, ru, ref, axe) {
  const s = await p.evaluate(standard);
  t(id + ' стандарт', s === ref, s + ' // ' + ref);
  const m = await p.evaluate(measure);
  t(id + ' вбок', m.side);
  t(id + ' один H1', m.h1 === 1);
  t(id + ' повтор id', !m.dup.length, m.dup);
  t(id + ' якоря', !m.no.length, m.no);
  t(id + ' noindex', /noindex/.test(m.rob));
  t(id + ' style', !m.st);
  t(id + ' мелкие цели', !m.small, m.small);
  t(id + ' язык', ru ? !/ё/i.test(m.txt) : !/[а-яё]/i.test(m.txt), (m.txt.match(/.{0,20}[а-яё]+.{0,20}/i) || [])[0]);
  await p.addScriptTag({ content: axe });
  const a = await p.evaluate(() => axe.run('main', { preload: false, runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] })
    .then(r => r.violations.map(v => v.id + ': ' + v.nodes.slice(0, 2).map(q => q.target).join(' ; '))));
  t(id + ' axe', !a.length, a.join(' | '));
}

async function behaviour(p, go, id) {
  const x = s => p.$eval(s, e => e.textContent.trim());
  const n = s => p.$$eval(s, e => e.filter(i => i.checkVisibility()).length);
  const focus = () => p.evaluate(() => document.activeElement.id);
  const force = { force: true };

  await go('contact', '?from=advertise');
  t(id + ' тема из ссылки', await p.isChecked('[value=sales]') && await p.isVisible('#ct-size'));
  for (const [f, v] of [['security', 'security'], ['upgrade', 'sales'], ['feature', 'other'], ['constructor', 'support']]) {
    await go('contact', '?from=' + f);
    t(`${id} from ${f}`, await p.isChecked(`[value=${v}]`));
  }
  await go('contact', '?from=error&request_id=ab12-cd34&status=500');
  t(id + ' номер запроса', /ab12-cd34[^]*500/.test(await p.inputValue('#ct-msg')));
  await go('contact');
  t(id + ' размер скрыт', !(await p.isVisible('#ct-size')));
  await p.click('#ct [type=submit]');
  t(id + ' ошибки', await n('#ct .chk__err:not(:empty)') === 4 && await focus() === 'ct-name');
  await p.fill('#ct-name', 'Test');
  await p.fill('#ct-mail', 'bad');
  await p.fill('#ct-msg', 'Hello');
  await p.check('#ct-ok');
  await p.click('#ct [type=submit]');
  t(id + ' почта', await n('#ct .chk__err:not(:empty)') === 1 && await focus() === 'ct-mail');
  await p.check('[value=security]', force);
  t(id + ' срок', /24/.test(await x('#ct-sla')));
  await p.fill('#ct-mail', 'a@example.com');
  await p.click('#ct [type=submit]');
  t(id + ' готово', await p.isVisible('#ct-done') && !(await p.isVisible('#ct')) && /24/.test(await x('#ct-done-p')));
  await p.click('#ct-again');
  t(id + ' еще раз', await p.isVisible('#ct') && await x('#ct-n') === '0');

  await go('help');
  const all = await n('#l14 li');
  await p.fill('#q14', 'Telegram');
  await p.waitForTimeout(400);
  const f = await n('#l14 li');
  t(id + ' поиск справки', all === 27 && f > 0 && f < 5, all + '/' + f);
  await p.fill('#q14', 'zzzz');
  await p.waitForTimeout(400);
  t(id + ' справка пусто', await p.isVisible('#e14'));

  await go('changelog');
  t(id + ' лента', await n('#cl li') === 14);
  await p.click('#cl-g [data-k=sec]');
  t(id + ' фильтр', await n('#cl li') === 3);
  await p.fill('#cl-q', 'zzz');
  t(id + ' лента пусто', await p.isVisible('#cl-0') && await n('.sv-m') === 0);
  await p.click('#cl-x');
  t(id + ' сброс', await n('#cl li') === 14);
  await go('changelog', '?type=fix&q=heartbeat');
  t(id + ' адрес', await n('#cl li') === 1);
  await go('changelog', '?type=fix#a8d348b'); // короткий хеш, как в RSS
  t(id + ' ссылка на запись', await p.isVisible('[id="a8d348b"]') && await p.$$eval('#cl li', e => e.every(i => /^[0-9a-f]{7}$/.test(i.id))));

  await go('monitoring-ips');
  const R = [['nginx', /^allow 81\.163\.20\.249;/], ['ufw', /^sudo ufw prepend allow from/], ['nft', /^sudo nft insert rule/], ['cf', /^\(ip\.src in \{81/]];
  for (const [v, r] of R) {
    await p.check(`[value=${v}]`, force);
    const o = await x('#ru-o');
    t(`${id} правило ${v}`, r.test(o) && (o.match(/\d+\.\d+\.\d+\.\d+/g) || []).length === 8, o);
  }
  for (const e of await p.$$('[name=city]')) await e.uncheck(force);
  t(id + ' без городов', await p.isDisabled('[data-copy=ru-o]') && await x('#ru-o') === '');

  await go('methodology');
  for (const [v, r] of [[95, 'A+ A+ A+ A'], [82, 'B A B B'], [54, 'C D D C'], [40, 'D D D D'], [29, 'F F F F']]) {
    await p.$eval('#ms-v', (e, val) => { e.value = val; e.dispatchEvent(new Event('input')); }, v);
    const o = (await p.$$eval('[data-b]', e => e.map(i => i.textContent))).join(' ');
    t(`${id} буквы ${v}`, o === r, o);
  }
  await p.click('[data-msg=ssl]');
  const sum = await p.$$eval('[data-msgv=ssl] .sv-w b', e => e.reduce((a, i) => a + +i.textContent, 0));
  t(id + ' вкладка', await n('.sv-mt') === 1 && sum === 100, sum);
}

(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  const axe = fs.readFileSync(process.env.AXE, 'utf8');
  for (const w of widths) {
    for (const l of langs) {
      const c = await b.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' });
      const p = await c.newPage();
      const err = [];
      const net = [];
      p.on('pageerror', e => err.push(e.message));
      p.on('console', m => m.type() === 'error' && err.push(m.text()));
      await c.route('**/*', r => {
        const u = r.request().url();
        if (/^(file|data):/.test(u)) return r.continue();
        net.push(u);
        return r.abort();
      });
      const go = (k, q = '') => p.goto('file://' + path.join(__dirname, '..', k + l + '.html') + q);
      await go('for-ai-agents');
      const ref = await p.evaluate(standard);
      for (const k of K) {
        await go(k);
        await common(p, `${w} ${k}${l}`, !l, ref, axe);
        if (process.env.SHOTS) await p.screenshot({ path: `${process.env.SHOTS}/${k}${l}-${w}.png`, fullPage: true });
      }
      await behaviour(p, go, w + l);
      t(w + l + ' ошибки скриптов', !err.length, err.join(' | '));
      t(w + l + ' сеть', !net.length, net.join(' '));
      await c.close();
    }
  }
  await b.close();
  console.log('pack17', process.env.ONLY_LANG || '', process.argv[2], ok, 'прошло,', bad, 'находок');
  process.exit(bad ? 1 : 0);
})();
