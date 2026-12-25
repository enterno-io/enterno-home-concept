/* Рабочие блоки четвертого пакета. node tests/pack4-blocks.js <база> [папка, куда сложить готовые тексты] */
const { chromium } = require('playwright'), fs = require('fs');
const [base, dir] = process.argv.slice(2);
let n = 0, bad = 0;
const ok = (c, m, x) => { n++; if (!c) { bad++; console.log('FAIL', m, x === undefined ? '' : String(x).slice(0, 300)); } };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME });
  for (const l of ['', '-en']) {
    const en = !!l, p = await b.newPage({ viewport: { width: 1280, height: 900 } }), errs = [];
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
    const go = (k, q = '') => p.goto(`${base}/${k}${l}.html${q}`);
    const out = id => p.$eval('#' + id, e => e.textContent), set = (s, v) => p.fill(s, v);
    const pick = (name, v) => p.evaluate(([a, c]) => { const i = document.querySelector(`input[name="${a}"][value="${c}"]`); i.checked = true; i.dispatchEvent(new Event('change', { bubbles: true })); }, [name, v]);
    const tick = (a, v, on = true) => p.evaluate(([q, c, o]) => { const i = document.querySelector(`[${q}="${c}"]`); i.checked = o; i.dispatchEvent(new Event('change', { bubbles: true })); }, [a, v, on]);
    const off = id => p.$eval(`[data-copy="${id}"]`, e => e.disabled), H = s => p.$eval(`[data-${s}] [data-h]`, e => e.textContent), L = s => p.$eval(`[data-${s}] [data-l]`, e => e.textContent);
    const save = (f, t) => dir && fs.writeFileSync(`${dir}/${f}${l}`, t);
    const lang = (t, m) => ok(en ? !/[а-я]/i.test(t) : true, m + ' без кириллицы', t);

    await go('keywords');
    ok(/: 3$/.test(await H('kwt')), 'kw: фраза посчитана', await H('kwt'));
    ok(/1\./.test(await out('kw-out')) && (await out('kw-out')).split(/\n\n/).length >= 4, 'kw: правки', await out('kw-out')); lang(await out('kw-out'), 'kw');
    const phrase = await p.$eval('#kw-q', e => e.value);
    await set('#kw-v', phrase + '\n' + phrase + (en ? ' cost ten dollars each' : ' стоят десять рублей')); ok(!/1\. /.test(await out('kw-out')), 'kw: правок нет', await out('kw-out'));
    await set('#kw-v', ''); ok(await off('kw-out'), 'kw: пусто — копия выключена');
    await set('#kw-v', 'constructor toString __proto__ hasOwnProperty valueOf constructor'); ok(/constructor 2/.test(await L('kwt')), 'kw: служебные слова', await L('kwt'));
    await set('#kw-v', '<img src=x onerror=alert(1)> one two three four five six'); ok(!(await p.$('[data-kwt] [data-l] img')), 'kw: разметка не исполняется');
    let t0 = Date.now(); await set('#kw-v', 'слово '.repeat(3300)); ok(Date.now() - t0 < 1500, 'kw: длинный текст быстро', Date.now() - t0);

    await go('reverse-ip');
    ok(/203\.0\.113\.10/.test(await out('nb-out')) && /EOF$/.test(await out('nb-out')), 'nb: команда'); lang(await out('nb-out') + await H('nbr'), 'nb');
    await set('#nb-ip', '104.16.1.1'); ok(/Cloudflare/.test(await H('nbr')), 'nb: Cloudflare'); await set('#nb-ip', '104.32.0.1'); ok(!/Cloudflare/.test(await H('nbr')), 'nb: не Cloudflare');
    await set('#nb-ip', '192.168.1.1'); ok(await off('nb-out'), 'nb: частный адрес отклонен');
    await set('#nb-ip', '8.8.8.8'); await set('#nb-l', 'dns.google\nenterno.io\nno-such-name-zz9.com\n$(touch /tmp/p4)\n"; rm -rf x\ndns.google'); const nbT = await out('nb-out');
    ok(!/touch|rm -rf/.test(nbT) && nbT.match(/dns\.google/g).length === 1, 'nb: лишнее отброшено', nbT); save('nb.sh', nbT);
    await pick('nbo', 'ps'); ok(/Resolve-DnsName/.test(await out('nb-out')) && /'dns\.google',\n'enterno\.io'/.test(await out('nb-out')), 'nb: PowerShell', await out('nb-out')); save('nb.ps1', await out('nb-out'));
    await set('#nb-l', '???'); ok(await off('nb-out'), 'nb: нет доменов');

    await go('abuse');
    const seen = new Set();
    for (const k of ['hack', 'mail', 'scan', 'new', 'err']) { await pick('abc', k); const t = await out('ab-out'); seen.add(t); ok(/203\.0\.113\.10/.test(t) && !/[а-я]/i.test(t) && /\[what you/.test(t), 'ab: ' + k, t); ok((await L('abz')).length > 60, 'ab: шаги ' + k); lang(await L('abz') + await H('abz'), 'ab ' + k); }
    ok(seen.size === 5, 'ab: тексты разные'); await set('#ab-ip', '10.0.0.1'); ok(await off('ab-out'), 'ab: частный');

    await go('ttl-calc');
    const cv = async v => { await set('#cv-s', v); return p.$eval('[data-conv] [data-o]', e => e.textContent); };
    ok(await cv('3600') === (en ? '= 1 h' : '= 1 ч'), 'ttl: час'); ok(await cv('90061') === (en ? '= 1 d 1 h 1 min 1 s' : '= 1 дн. 1 ч 1 мин 1 с'), 'ttl: все части', await cv('90061'));
    ok(!/=/.test(await cv('0')) && (await cv('0')).length > 5, 'ttl: ноль'); ok(!/=/.test(await cv('2147483648')) && !/=/.test(await cv('-5')) && !/=/.test(await cv('abc')), 'ttl: вне границ');
    ok((await out('tt-out')).match(/^\d\. /gm).length === 4, 'ttl: четыре шага', await out('tt-out')); lang(await out('tt-out'), 'ttl');
    await set('#tt-at', '2030-06-15T10:00'); let pl = await out('tt-out'); ok(/14/.test(pl.split('\n')[3]) && /10:05/.test(pl) && /16/.test(pl), 'ttl: даты', pl);
    await pick('ttv', '3600'); ok(/09:00/.test(await out('tt-out')), 'ttl: за час', await out('tt-out'));
    await pick('ttv', 'own'); await set('#tt-s', '300'); ok(!/09:55/.test(await out('tt-out')) && /10:05/.test(await out('tt-out')), 'ttl: уже низкий', await out('tt-out'));
    await set('#tt-s', '5'); ok(await off('tt-out'), 'ttl: мало'); await set('#tt-s', '7200');
    await set('#tt-at', '2020-01-01T10:00'); ok(await off('tt-out'), 'ttl: дата прошла');
    const soon = new Date(Date.now() + 36e5); soon.setSeconds(0, 0); const loc = x => new Date(x - x.getTimezoneOffset() * 6e4).toISOString().slice(0, 16), end = loc(new Date(+soon + 72e5)).slice(11);
    await set('#tt-at', loc(soon)); ok((await p.$eval('#tt-e', e => e.textContent)).length > 20 && (await out('tt-out')).match(/^\d\. /gm).length === 3 && (await out('tt-out')).includes(end), 'ttl: поздно снижать', await out('tt-out'));
    await set('#tt-at', ''); ok(await off('tt-out'), 'ttl: нет даты');

    await go('csp');
    for (const s of ['nginx', 'apache', 'php']) for (const m of ['ro', 'on']) {
      await pick('css', s); await pick('csm', m); const t = await out('cs-out');
      ok(/Report-Only/.test(t) === (m === 'ro'), `csp: режим ${s} ${m}`, t); ok(/nonce/.test(t) === (s === 'php'), `csp: nonce ${s}`); ok(!/script-src[^;]*unsafe-inline/.test(t), 'csp: без unsafe-inline в скриптах'); lang(t, 'csp'); save(`csp-${s}-${m}`, t);
    }
    for (const v of ['ym', 'ga', 'yt', 'rc', 'gf', 'st']) await tick('data-svc', v); await pick('css', 'nginx'); let c = await out('cs-out'); save('csp-all', c);
    ok(['mc.yandex.ru', 'googletagmanager', 'youtube-nocookie', 'recaptcha', 'fonts.gstatic', 'js.stripe', 'metrika.yandex.ru', 'wss://mc.yandex.ru'].every(x => c.includes(x)), 'csp: все сервисы', c); ok(!/undefined|NaN/.test(c), 'csp: мусор');
    for (const v of ['ym', 'ga', 'yt', 'rc', 'gf', 'st']) await tick('data-svc', v, false); c = await out('cs-out'); ok(/script-src 'self';/.test(c) && !/child-src/.test(c), 'csp: пусто', c);

    await go('asn');
    ok(/AS3333/.test(await out('as-out'))); save('as-raw.sh', await out('as-out')); await pick('asf', 'ngx'); save('as-ngx.sh', await out('as-out')); await pick('asf', 'ufw'); save('as-ufw.sh', await out('as-out')); lang(await out('as-out') + await L('asq'), 'asn');
    for (const [v, dis] of [['64500', 1], ['AS64512', 1], ['65534', 1], ['65535', 1], ['23456', 1], ['65540', 1], ['100000', 1], ['4200000000', 1], ['197695', 0], ['as13238', 0], ['3.1087', 0], ['0', 1], ['4294967296', 1], ['1.99999', 1], ['AS1;id', 1], ['', 1]]) { await set('#as-n', v); ok(await off('as-out') === !!dis, 'asn: ' + v, await out('as-out')); }
    await set('#as-n', '3.1087'); ok(await H('asq') === 'AS197695', 'asn: asdot', await H('asq'));
    await p.fill('#chk-url', 'AS3333'); ok(await p.evaluate(() => { let sent = false; const f = document.querySelector('[data-chk]'); f.addEventListener('submit', e => { sent = !e.defaultPrevented; e.preventDefault(); }); f.requestSubmit(); return sent; }), 'asn: форма берет номер');

    await go('screenshot');
    ok(/--viewport-size=1280,800 "https:\/\/example/.test(await out('sh-out')), 'sh: команда', await out('sh-out')); await pick('shd', 'Pixel 7'); await pick('shf', 'full'); await tick('data-op', 'dark'); await tick('data-op', 'wait'); let s = await out('sh-out');
    ok(/--device="Pixel 7" --full-page --color-scheme=dark --wait-for-timeout=3000/.test(s), 'sh: ключи', s); save('sh-phone.sh', s); await tick('data-op', 'auth'); ok(/save-storage=auth/.test(await out('sh-out')) && /load-storage=auth/.test(await out('sh-out')), 'sh: вход'); lang(await out('sh-out') + await H('sht'), 'sh');
    await pick('shf', 'pdf'); ok(/playwright pdf .*page\.pdf/.test(await out('sh-out')), 'sh: pdf');
    for (const u of ['https://a.ru/$(id)', 'https://a.ru/`id`', 'https://a.ru/"; id; "']) { await set('#sh-u', u); const t = await out('sh-out'); ok(!/\$\(|`|"; id/.test(t), 'sh: команда в адресе ' + u, t); }
    for (const u of ['', 'javascript:alert(1)', 'file:///etc/passwd', 'просто текст']) { await set('#sh-u', u); ok(await off('sh-out'), 'sh: отклонен ' + u, await out('sh-out')); }

    await go('tech-detect');
    ok(/server_tokens off;\nfastcgi_hide_header X-Powered-By;/.test(await out('hx-out')) && /expose_php = Off/.test(await out('hx-out')), 'hx: nginx', await out('hx-out')); lang(await out('hx-out') + await L('hdx'), 'hx'); save('hx-nginx', await out('hx-out'));
    await pick('hxs', 'apache'); ok(/ServerTokens Prod/.test(await out('hx-out')), 'hx: apache'); save('hx-apache', await out('hx-out'));
    await set('#hx-v', 'Server: nginx\nContent-Type: text/html'); ok(await off('hx-out') && (await L('hdx')).length > 10, 'hx: чисто', await out('hx-out'));
    await set('#hx-v', 'X-AspNet-Version: 4.0\nX-Powered-CMS: Bitrix Site Manager'); ok(/enableVersionHeader/.test(await out('hx-out')) && /X-Powered-CMS/.test(await out('hx-out')), 'hx: другие', await out('hx-out'));
    await set('#hx-v', 'нет тут ничего'); ok(await off('hx-out'), 'hx: не заголовки');
    t0 = Date.now(); await set('#hx-v', 'x-powered-by: ' + 'a'.repeat(19000)); ok(Date.now() - t0 < 1000, 'hx: длинная строка');
    ok(!errs.length, 'ошибки консоли' + l, errs.join(' | ')); await p.close();
  }
  await b.close(); console.log(`проверок ${n}, провалов ${bad}`); process.exit(bad ? 1 : 0);
})();
