/* Расчеты шестого пакета без браузера: node tests/pack6-core.js
   Ключи DKIM сверяются с openssl, подписи JWT — с crypto из Node. */
const C = require('../pack6-core.js'), crypto = require('crypto'), { execFileSync } = require('child_process');
let n = 0, bad = 0;
const eq = (a, b, m) => { n++; const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) { bad++; console.log('FAIL', m, '\n  получили', x, '\n  ждали   ', y); } };
const NOW = Date.parse('2026-12-25T12:00:00Z');
(async () => {
  // cookie
  const ck = (s, f) => { const c = C.cookie(s, NOW); return c && [c.kind, c.bad, c.warn, f && f(c)].slice(0, f ? 4 : 3); };
  const SPF = 'From: a@shop.ru\nAuthentication-Results: spf=pass (sender IP is 1.2.3.4) smtp.mailfrom=shop.ru; dkim=none (message not signed) header.d=none;dmarc=bestguesspass action=none header.from=shop.ru;compauth=pass reason=109', M1 = C.mail(SPF), M2 = C.mail(SPF.replace('spf=pass', 'spf=fail'));
  eq([M1.verdict, M1.res.spf, M1.res.dmarc, M2.res.spf, M2.verdict === 'ok'], ['ok', 'pass', 'none', 'fail', false], 'письмо Outlook: SPF на месте');
  eq(['220 mx ESMTP\n250 2.1.0 Ok\n550 5.1.1 User unknown', '550 5.7.1 Unfortunately, messages from [1.2.3.4] weren\'t sent. part of their network is on our block list (S3140)', '550 5.7.515 Access denied, sending domain X does not meet the required authentication level', '553 5.7.1 <a@b.ru>: Sender address rejected: not owned by user c@b.ru', '550 5.7.1 <localhost>: Helo command rejected: Host not found', '554 5.7.1 Message rejected as spam', '250 2.0.0 Ok: queued'].map(x => C.smtp(x).why), ['user', 'list', 'auth', 'from', 'helo', 'spam', 'ok'], 'SMTP: настоящие отказы');
  eq([C.headers('* TLS\n> OPTIONS / HTTP/2\n< HTTP/2 200\n< access-control-allow-origin: https://a.ru').h['access-control-allow-origin'], C.headers('access-control-allow-origin\nhttps://a.ru\nvary\nOrigin').h.vary, C.headers('HTTP/1.1 301 M\nAccess-Control-Allow-Origin: *\n\nHTTP/2 200\nAccess-Control-Allow-Origin: *').h['access-control-allow-origin'], C.cookies('< Set-Cookie: PHPSESSID=abc; path=/').ok.length], ['https://a.ru', 'Origin', '*', 1], 'ответ сервера: curl -v, пары строк, цепочка');
  { const h = '<img src="http://cdn.ru/a.jpg?x=1&amp;y=2"><input type="image" src="http://cdn.ru/b.png">', f = C.mixed(h); eq([f.length, /http:/.test(C.mixedFix(h, f))], [2, false], 'mixed: &amp; и input image'); }
  { const J = b => C.jwt(['{"alg":"HS256"}', JSON.stringify(b), 'x'].map(x => Buffer.from(x).toString('base64url')).join('.')).leak; eq([J({ discarded: 1, secret_question: true, cardId: 5 }), J({ userPassword: 'x', card_number: 1 })], [[], ['userPassword', 'card_number']], 'JWT: лишние данные по целым словам'); }
  eq([C.selector('mail_2026'), C.selector('a b')], ['mail_2026', ''], 'DKIM: селектор с подчеркиванием');
  eq(/og:type" content="article"[\s\S]*og:site_name/.test(C.ogTags({ title: 'a', type: 'article', more: { 'og:site_name': 'S' } })), true, 'OG: тип и остальные теги сохранены');
  { /* второе ревью */
    const S = x => { const r = C.smtp(x); return r && [r.why, r.ext, r.cls].join(' '); }, HB = '<mx.a.ru said: 550 5.1.1 User unknown (in reply to RCPT TO)>\n\nReturn-Path: <a@b.ru>\nDKIM-Signature: v=1; d=b.ru\nAuthentication-Results: x; dmarc=pass';
    eq([S(HB), S('250-mx.a.ru\n250-STARTTLS\n250 2.1.0 Ok\n550 5.1.1 User unknown'), S('550 5.7.708 Service unavailable. Access denied, traffic not accepted from this IP'), S('connect to mx.a.ru[1.2.3.4]:25: Connection timed out'), S('550 5.2.1 The email account that you tried to reach is disabled'), S('450 4.1.8 <a@b.ru>: Sender address rejected: Domain not found'), S('554 5.7.1 Service unavailable; Client host [1.2.3.4] blocked using cbl.abuseat.org'), S('550-5.7.26 This mail has been blocked because the sender is\n550-5.7.26 unauthenticated. Gmail requires all senders\n550 5.7.26 to authenticate with SPF or DKIM.'), S('421 4.7.0 Try again later')], ['user 5.1.1 no', 'user 5.1.1 no', 'any 5.7.708 no', 'conn  later', 'off 5.2.1 no', 'nodom 4.1.8 later', 'list 5.7.1 no', 'auth 5.7.26 no', 'busy 4.7.0 later'], 'SMTP: причина по строке отказа');
    const A = 'Authentication-Results: mail.ex.ru; spf=pass smtp.mailfrom=b.esp.com\n', D = 'Authentication-Results: mail.ex.ru; dkim=pass header.d=a.ru\n', R = 'Received: from x by mail.ex.ru; Fri, 25 Dec 2026 10:00:00 +0300\n', F = 'From: x@a.ru\n';
    eq([A + D + R + F, A + R + D + F, A + D.replace('mail.ex', 'evil') + R + F].map(x => C.mail(x).res.dkim), ['pass', null, null], 'письмо: раздельные Authentication-Results до Received, чужие нет');
    eq([C.cookies('* TLS\n< HTTP/2 200\n< set-cookie: PHPSESSID=a; path=/\n<\n<html lang="ru">\nwindow.x = 1; dataLayer=[];'), C.cookies('HTTP/2 200\nset-cookie: PHPSESSID=a; path=/\n\nwindow.x = 1;')].map(x => [x.ok.length, x.miss.length]), [[1, 0], [1, 0]], 'cookie: тело ответа не разбираем');
    const h = '<div style="background:url(&quot;http://a.ru/q.png&quot;)"></div><button formaction="http://a.ru/go">x</button>', f = C.mixed(h); eq([f.length, /http:/.test(C.mixedFix(h, f))], [2, false], 'mixed: &quot; в style и formaction');
    const T = b => { const o = C.jwt(['{"alg":"HS256"}', JSON.stringify(b), 'x'].map(x => Buffer.from(x).toString('base64url')).join('.')); return [o.state, o.warn.includes('noexp')]; };
    eq([T({ exp: 1797913800000 }), T({ exp: '1500000000' }), T({}), T({ exp: 1 })], [['wrong', false], ['wrong', false], ['forever', true], ['dead', false]], 'JWT: неверно записанный срок');
    const g = C.ogTags({ title: 'A', img: 'https://a.ru/1.png', more: { 'twitter:card': 'summary', 'og:image:alt': 'Синее окно' } }); eq([/card" content="summary"/.test(g), /alt" content="Синее окно"/.test(g), (g.match(/twitter:card/g) || []).length], [true, true, 1], 'OG: свои alt и card сохранены');
  }
  eq(['*', 'null', 'a b', 'http://localhost:3000', 'http://[::1]:80', 'app.x.ru', 'пример.рф'].map(C.origin), [null, null, null, 'http://localhost:3000', 'http://[::1]', 'https://app.x.ru', 'https://xn--e1afmkfd.xn--p1ai'], 'источник: только настоящие адреса');
eq(ck('Set-Cookie: PHPSESSID=abc; path=/'), ['sess', [], ['sec', 'http', 'same']], 'cookie: голая сессия');
  eq(ck('sid=1; Secure; HttpOnly; SameSite=Lax'), ['sess', [], []], 'cookie: хорошая');
  eq(ck('id=1; SameSite=None'), ['other', ['none'], []], 'cookie: None без Secure');
  eq(ck('id=1; SameSite=Foo; Secure'), ['other', [], ['same']], 'cookie: незнакомый SameSite');
  eq(ck('__Host-sid=1; Secure; Path=/; HttpOnly; SameSite=Strict'), ['sess', [], []], 'cookie: __Host- верно');
  for (const s of ['__Host-sid=1; Secure; HttpOnly; SameSite=Lax', '__Host-sid=1; Secure; Path=/; Domain=a.ru; HttpOnly; SameSite=Lax', '__Host-sid=1; Path=/; HttpOnly; SameSite=Lax']) eq(C.cookie(s).bad, ['phost'], 'cookie: __Host- нарушен');
  eq(C.cookie('__Secure-a=1').bad, ['psec'], 'cookie: __Secure-'); eq(C.cookie('a=1; Partitioned').bad, ['part'], 'cookie: Partitioned');
  eq(C.cookie('a=' + 'x'.repeat(4096) + '; Secure').bad, ['size'], 'cookie: больше 4096'); eq(C.cookie('a=' + 'x'.repeat(4095) + '; Secure').bad, [], 'cookie: ровно 4096');
  eq(C.cookie('_ym_uid=1; Max-Age=31536000; Expires=Wed, 21 Oct 2015 07:28:00 GMT', NOW).days, 365, 'cookie: Max-Age главнее'); eq(C.cookie('a=1; Expires=Fri, 01 Jan 2027 12:00:00 GMT', NOW).days, 7, 'cookie: Expires');
  eq(C.cookie('a=1; Max-Age=0', NOW).gone, true, 'cookie: удаление'); eq(C.cookie('a=1; Max-Age=0', NOW).warn, [], 'cookie: к удаляемой не придираемся');
  eq(C.cookie('a=1; Secure; SameSite=Lax; Max-Age=63072000', NOW).warn, ['long'], 'cookie: дольше 400 дней'); eq(C.cookie('csrftoken=1; Secure; SameSite=Lax').warn, [], 'cookie: csrf читается скриптом');
  eq([C.cookie('=1'), C.cookie('просто текст'), C.cookie('a b=1'), C.cookie('')], [null, null, null, null], 'cookie: мусор');
  eq(C.cookie('constructor=1; Secure; SameSite=Lax').kind, 'other', 'cookie: constructor');
  const cs = C.cookies('HTTP/2 200\r\nserver: nginx\r\nset-cookie: a=1; Secure\r\nSet-Cookie: b=2\r\nмусор', NOW); eq([cs.ok.length, cs.miss], [2, ['мусор']], 'cookie: из ответа сервера');
  for (const s of ['PHPSESSID=abc; path=/', '__Host-x=1; Path=/a; Domain=a.ru', 'id=1; SameSite=None', 'a=1; Partitioned', 'sid=2; Max-Age=99999999']) { const c = C.cookie(C.cookieFix(C.cookie(s, NOW)), NOW); eq([c.bad, c.warn], [[], []], 'cookie: исправленная чиста: ' + s); }

  // cors
  const Q = o => Object.assign({ origin: 'https://app.example.ru', method: 'GET', custom: [] }, o), cr = (q, h) => { const r = C.cors(Q(q), C.headers(h)); return [r.pre, r.fail, r.warn]; };
  const AO = 'Access-Control-Allow-Origin: ', V = '\nVary: Origin';
  eq(cr({}, AO + '*'), [false, null, []], 'cors: звездочка'); eq(cr({}, 'Server: nginx'), [false, 'noao', []], 'cors: нет заголовка');
  eq(cr({ cred: 1 }, AO + '*\nAccess-Control-Allow-Credentials: true'), [false, 'star', []], 'cors: звездочка и cookie');
  eq(cr({}, AO + 'https://app.example.ru/' + V), [false, 'slash', []], 'cors: слеш'); eq(cr({}, AO + 'https://a.ru, https://b.ru' + V), [false, 'many', []], 'cors: два адреса'); eq(cr({}, AO + '*\n' + AO + '*'), [false, 'many', []], 'cors: заголовок дважды');
  eq(cr({}, AO + 'http://app.example.ru' + V), [false, 'other', []], 'cors: другая схема'); eq(cr({}, AO + 'https://app.example.ru'), [false, null, ['vary']], 'cors: нет Vary');
  eq(cr({ cred: 1 }, AO + 'https://app.example.ru\nAccess-Control-Allow-Credentials: True' + V), [false, 'cred', []], 'cors: True с большой буквы');
  eq(cr({ method: 'POST' }, AO + '*'), [false, null, []], 'cors: простой POST'); eq(cr({ method: 'POST', json: 1 }, AO + '*'), [true, 'headers', []], 'cors: JSON требует preflight');
  eq(cr({ method: 'PUT' }, AO + '*\nAccess-Control-Allow-Methods: *'), [true, null, []], 'cors: * в методах'); eq(cr({ method: 'PUT', cred: 1 }, AO + 'https://app.example.ru\nAccess-Control-Allow-Credentials: true\nAccess-Control-Allow-Methods: *' + V), [true, 'method', []], 'cors: * в методах с cookie');
  eq(cr({ auth: 1 }, AO + '*\nAccess-Control-Allow-Headers: *'), [true, 'headers', []], 'cors: Authorization не покрыт *'); eq(cr({ custom: ['X-Req'] }, AO + '*\nAccess-Control-Allow-Headers: *'), [true, null, []], 'cors: свой заголовок покрыт *');
  eq(cr({ method: 'patch' }, AO + '*\nAccess-Control-Allow-Methods: PATCH'), [true, 'method', []], 'cors: patch строчными'); eq(cr({ method: 'put' }, AO + '*\nAccess-Control-Allow-Methods: PUT'), [true, null, []], 'cors: put приводится');
  eq(cr({ method: 'PUT' }, 'HTTP/1.1 405 Not Allowed\n' + AO + '*'), [true, 'status', []], 'cors: 405 на OPTIONS'); eq(cr({ method: 'PUT' }, 'HTTP/2 301\nLocation: /x'), [true, 'redir', []], 'cors: редирект'); eq(cr({}, 'HTTP/2 500\n' + AO + '*'), [false, null, []], 'cors: без preflight код не важен');
  eq([C.origin('app.example.ru/a?b'), C.origin('https://A.ru:443'), C.origin('http://a.ru:8080/'), C.origin('ftp://a'), C.origin('')], ['https://app.example.ru', 'https://a.ru', 'http://a.ru:8080', null, null], 'cors: origin');

  // mixed content
  const mx = h => C.mixed(h).map(x => [x.tag, x.how]);
  eq(mx('<img src="http://a.ru/1.png"><script src=http://a.ru/1.js></script><link rel="stylesheet" href="http://a.ru/1.css"><iframe src=\'http://a.ru/\'></iframe>'), [['img', 'up'], ['script', 'block'], ['link stylesheet', 'block'], ['iframe', 'block']], 'mixed: основные');
  eq(mx('<img src="https://a.ru/1.png" srcset="http://a.ru/1.png 1x, http://a.ru/2.png 2x"><picture><source srcset="http://a.ru/3.webp"></picture>'), [['img srcset', 'block'], ['img srcset', 'block'], ['source srcset', 'block']], 'mixed: srcset не повышается');
  eq(mx('<video src="http://a.ru/1.mp4" poster="http://a.ru/p.jpg"><source src="http://a.ru/2.mp4"><track src="http://a.ru/s.vtt"></video>'), [['video', 'up'], ['video poster', 'up'], ['source', 'up'], ['track', 'block']], 'mixed: видео');
  eq(mx('<a href="http://a.ru">x</a><link rel="canonical" href="http://a.ru/"><meta property="og:image" content="http://a.ru/1.png"><!-- <script src="http://a.ru/x.js"></script> --><img src="http://localhost/1.png"><img src="//a.ru/1.png">'), [], 'mixed: ссылки, комментарии, localhost не считаются');
  eq(mx('<img src="http://192.0.2.1/1.png">'), [['img', 'block']], 'mixed: IP не повышается'); eq(mx('<form action="http://a.ru/send"></form>'), [['form', 'form']], 'mixed: форма');
  eq(mx('<style>@import url("http://a.ru/a.css");@font-face{src:url(http://a.ru/f.woff2)}body{background:url(http://a.ru/b.png)}</style><p style="background:url(\'http://a.ru/c.png\')">'), [['css @import', 'block'], ['css font', 'block'], ['css url()', 'up'], ['css url()', 'up']], 'mixed: css');
  eq(mx('<script>fetch("http://api.a.ru/v1"); new WebSocket("ws://a.ru/s"); var u="http://a.ru/ссылка";</script>'), [['fetch', 'block'], ['WebSocket', 'block']], 'mixed: скрипт');
  eq(C.mixed('<img src="http://a.ru/1.png"><img src="http://a.ru/1.png">')[0].n, 2, 'mixed: повторы');
  const mh = '<a href="http://b.ru">x</a><img src="http://a.ru/1.png"><img src="http://a.ru/1.png2">'; eq(C.mixedFix(mh, C.mixed(mh)), mh.replace(/http:\/\/a/g, 'https://a'), 'mixed: правка не трогает ссылки');
  let t0 = Date.now(); C.mixed('<img '.repeat(40000)); C.mixed('<a "'.repeat(20000)); C.meta('<meta '.repeat(40000)); eq(Date.now() - t0 < 4000, true, 'mixed: битая разметка не вешает вкладку, мс ' + (Date.now() - t0));

  // письмо
  eq(C.words('=?utf-8?B?0J/RgNC40LLQtdGC?= =?UTF-8?Q?,_=D0=BC=D0=B8=D1=80?='), 'Привет, мир', 'письмо: тема'); eq(C.words('=?koi8-r?B?8NLJ18XU?='), 'Привет', 'письмо: koi8-r'); eq(C.words('=?windows-1251?Q?=CF=F0=E8=E2=E5=F2?='), 'Привет', 'письмо: 1251');
  const mail = (ar, from = 'Shop <info@shop.example>') => `Return-Path: <bounce@send.mailer.example>\nReceived: from mx.shop.example (mx.shop.example [198.51.100.7])\n by mx.mail.example with ESMTPS id 1;\n Fri, 25 Dec 2026 12:00:40 +0000 (UTC)\nReceived: from app (unknown [10.0.0.5]) by mx.shop.example with ESMTP; Fri, 25 Dec 2026 15:00:10 +0300\n${ar ? 'Authentication-Results: mx.mail.example; ' + ar + '\n' : ''}Authentication-Results: fake.example; dmarc=pass header.from=shop.example\nFrom: ${from}\nReply-To: help@other.example\nSubject: =?utf-8?B?0J/RgNC40LLQtdGC?=\nList-Unsubscribe: <https://shop.example/u>\n\nReceived: в теле`;
  let m = C.mail(mail('spf=pass smtp.mailfrom=send.mailer.example; dkim=pass header.d=shop.example; dmarc=pass (p=NONE) header.from=shop.example'));
  eq([m.hops.length, m.hops[0].by, m.hops[1].wait, m.total, m.hops.map(h => h.tls)], [2, 'mx.shop.example', 30, 30, [false, true]], 'письмо: путь'); eq([m.verdict, m.alS, m.alD, m.subject, m.replyOther, m.unsub], ['ok', false, true, 'Привет', true, true], 'письмо: вердикт');
  eq(C.mail(mail('spf=pass smtp.mailfrom=send.mailer.example; dkim=none; dmarc=fail header.from=shop.example')).verdict, 'bad', 'письмо: верим верхней записи, а не приписанной ниже');
  eq(C.mail(mail('spf=pass smtp.mailfrom=send.mailer.example; dkim=pass header.d=mailer.example')).verdict, 'other', 'письмо: подпись чужого домена');
  eq(C.mail(mail('dkim=pass header.d=mailer.example; dkim=pass header.i=@mail.shop.example')).alD, true, 'письмо: вторая подпись своя'); eq(C.mail(mail('spf=softfail smtp.mailfrom=a@b.example; dkim=fail header.d=shop.example')).verdict, 'none', 'письмо: ничего не прошло');
  eq([C.mail('привет'), C.mail(''), C.mail('Subject: x')], [null, null, null], 'письмо: не заголовки'); eq(C.mail('From: a@b.ru').verdict, 'unknown', 'письмо: без проверок');
  eq([C.orgDomain('a.b.shop.ru'), C.orgDomain('mail.shop.co.uk'), C.orgDomain('shop.com.ru')], ['shop.ru', 'shop.co.uk', 'shop.com.ru'], 'письмо: домен организации');

  // SMTP
  for (const [s, w] of [['550 5.7.1 Relaying denied', 'relay'], ['554 5.7.1 <a@b.ru>: Relay access denied', 'relay'], ['450 4.2.0 <a@b.ru>: Recipient address rejected: Greylisted, see postgrey', 'grey'], ['554 5.7.1 Service unavailable; Client host [198.51.100.7] blocked using zen.spamhaus.org', 'list'], ['550 5.7.25 The IP address sending this message does not have a PTR record setup', 'ptr'], ['550-5.7.26 This mail has been blocked because the sender is unauthenticated.', 'auth'], ['550 5.7.1 rejected due to DMARC policy', 'dmarc'], ['535 5.7.8 Error: authentication failed', 'login'], ['530 5.7.0 Must issue a STARTTLS command first', 'tls'], ['552 5.2.2 Mailbox full', 'full'], ['550 5.1.1 User unknown', 'user'], ['552 5.3.4 Message size exceeds fixed limit', 'size'], ['421 4.7.28 Our system has detected an unusual rate of mail', 'rate'], ['554 5.7.1 Message rejected as spam', 'spam'], ['451 4.3.0 Temporary lookup failure', 'busy'], ['250 2.1.5 Ok', 'ok'], ['550 Requested action not taken', 'any']]) eq((C.smtp(s) || {}).why, w, 'smtp: ' + s);
  eq([C.smtp('привет'), C.smtp(''), C.smtp('порт 25')], [null, null, null], 'smtp: не ответ'); eq([C.smtp('450 4.2.0 x').cls, C.smtp('550-5.7.26 x').ext, C.smtp('from 198.51.100.7 said: 550 5.1.1 no').code], ['later', '5.7.26', 550], 'smtp: код');

  // DKIM
  for (const bits of [1024, 2048, 4096]) { const k = await C.dkimKey(bits), r = C.dkimRead(k.rec); eq([r.bits, r.bad], [bits, []], 'dkim: длина ' + bits);
    const pub = execFileSync('openssl', ['pkey', '-pubout', '-outform', 'DER'], { input: k.priv }).toString('base64'); eq(k.rec.split('p=')[1], pub, 'dkim: openssl согласен, ' + bits);
    const z = C.zone('mail._domainkey.a.ru', k.rec), q = z.match(/"[^"]*"/g); eq([q.every(x => x.length <= 257), C.dkimRead(z.slice(z.indexOf('"'))).bits], [true, bits], 'dkim: деление на части'); }
  const D = s => { const r = C.dkimRead(s); return r && [r.bad, r.warn]; };
  eq([D('v=DKIM1; p='), D('v=DKIM1; k=rsa'), D('v=DKIM1; k=rsa; p=abc!'), D('v=dkim1; p=')], [[['revoked'], []], null, [['key'], []], [['v', 'revoked'], []]], 'dkim: плохие записи');
  const raw1 = crypto.generateKeyPairSync('rsa', { modulusLength: 1024 }).publicKey.export({ type: 'pkcs1', format: 'der' }).toString('base64'); eq(D('p=' + raw1 + '; t=y:s'), [[], ['b1024', 'test']], 'dkim: RSAPublicKey и t=y');
  const ed = crypto.generateKeyPairSync('ed25519').publicKey.export({ type: 'spki', format: 'der' }).subarray(-32).toString('base64'); eq(D('v=DKIM1; k=ed25519; p=' + ed), [[], ['ed']], 'dkim: ed25519');
  eq([C.domain('https://Shop.example.ru/a'), C.domain('info@shop.ru'), C.domain('shop'), C.domain('a b.ru'), C.domain('пример.рф'), C.selector('Mail2026'), C.selector('a_b'), C.selector('-a')], ['shop.example.ru', 'shop.ru', '', '', 'xn--e1afmkfd.xn--p1ai', 'mail2026', 'a_b', ''], 'dkim: домен и селектор');

  // Open Graph
  const o = C.meta('<title> Магазин &amp; Ко </title><meta property="og:title" content="A &quot;B&quot;"><meta content=\'https://a.ru/1.png\' property=og:image><meta property="og:image" content="второй"><!--<meta property="og:url" content="x">--><link rel="canonical" href="https://a.ru/">');
  eq([o.title, o['og:title'], o['og:image'], o['og:url'], o.canonical], ['Магазин & Ко', 'A "B"', 'https://a.ru/1.png', undefined, 'https://a.ru/'], 'og: разбор');
  const G = q => { const r = C.og(Object.assign({ title: 'a', desc: 'b', url: 'https://a.ru/', img: 'https://a.ru/1.png' }, q)); return [r.bad, r.warn]; };
  eq([G({}), G({ img: '/1.png' }), G({ img: '' }), G({ img: 'https://a.ru/1.svg' }), G({ w: 1200, h: 630 }), G({ w: 1200, h: 1200 }), G({ w: 100, h: 52 }), G({ kb: 700 })], [[[], []], [['irel'], []], [['img'], []], [['svg'], []], [[], []], [[], ['ratio']], [['small'], []], [[], ['heavy']]], 'og: замечания');
  const tg = C.ogTags({ title: '"><script>', desc: 'b', url: 'https://a.ru/?a=1&b=2', img: 'https://a.ru/1.png', w: 1200, h: 630 }), back = C.meta(tg); eq([back['og:title'], back['og:url'], /<script/.test(tg), back['twitter:card']], ['"><script>', 'https://a.ru/?a=1&b=2', false, 'summary_large_image'], 'og: теги туда и обратно');

  // JWT
  const T = 1766664000, e64 = x => Buffer.from(typeof x === 'string' ? x : JSON.stringify(x)).toString('base64url'), tok = (h, b, sig = 'AA') => e64(h) + '.' + e64(b) + '.' + sig, J = (h, b, sig) => { const r = C.jwt(tok(h, b, sig), T); return [r.state, r.bad, r.warn]; };
  const full = { iss: 'a', aud: 'b', iat: T - 60, exp: T + 900, name: 'Анна' };
  eq(J({ alg: 'HS256' }, full), ['live', [], []], 'jwt: живой'); eq(C.jwt(tok({ alg: 'HS256' }, full), T).b.name, 'Анна', 'jwt: utf-8'); eq(J({ alg: 'HS256' }, { ...full, exp: T })[0], 'dead', 'jwt: в момент exp уже недействителен'); eq(J({ alg: 'HS256' }, { ...full, nbf: T + 5 })[0], 'early', 'jwt: еще рано');
  eq(J({ alg: 'none' }, full, ''), ['live', ['none'], []], 'jwt: none'); eq(J({ alg: 'HS256' }, full, ''), ['live', ['nosig'], []], 'jwt: подпись вырезана'); eq(J({ alg: 'HS256' }, { sub: 1 }), ['forever', [], ['noexp', 'aud', 'iss']], 'jwt: без срока');
  eq(J({ alg: 'HS256' }, { ...full, exp: (T + 9) * 1000 })[1], ['ms'], 'jwt: миллисекунды'); eq(J({ alg: 'HS256' }, { ...full, exp: 'завтра' })[1], ['num'], 'jwt: срок строкой'); eq(J({ alg: 'HS256', jku: 'x' }, { ...full, password: 1 }), ['live', ['leak'], ['jku']], 'jwt: пароль внутри');
  eq(['', 'a.b', 'a.b.c.d.e', '!!.e30.', 'e30.!!.', 'e30.W10.'].map(x => C.jwt(x, T).err), ['empty', 'parts', 'jwe', 'head', 'body', 'body'], 'jwt: ошибки'); eq(C.jwt('Authorization: Bearer ' + tok({ alg: 'HS256' }, full), T).state, 'live', 'jwt: с Bearer');
  const sign = (alg, key, opt = {}) => { const d = e64({ alg }) + '.' + e64(full), h = 'sha' + alg.slice(2); return d + '.' + (alg.startsWith('HS') ? crypto.createHmac(h, key).update(d).digest('base64url') : crypto.sign(alg === 'EdDSA' ? null : h, d, { key, ...opt }).toString('base64url')); }, V6 = (tk, key, b) => C.jwtVerify(C.jwt(tk, T), key, b);
  for (const a of ['HS256', 'HS384', 'HS512']) eq([await V6(sign(a, 'секрет'), 'секрет'), await V6(sign(a, 'секрет'), 'другой')], ['ok', 'no'], 'jwt: ' + a); eq(await V6(sign('HS256', Buffer.from('ключ')), Buffer.from('ключ').toString('base64'), true), 'ok', 'jwt: секрет в base64');
  const rsa = crypto.generateKeyPairSync('rsa', { modulusLength: 2048 }), pem = k => k.export({ type: 'spki', format: 'pem' });
  for (const a of ['RS256', 'RS512', 'PS256', 'PS384']) { const x = a[0] === 'P' ? { padding: crypto.constants.RSA_PKCS1_PSS_PADDING, saltLength: +a.slice(2) / 8 } : {}; eq(await V6(sign(a, rsa.privateKey, x), pem(rsa.publicKey)), 'ok', 'jwt: ' + a); } eq(await V6(sign('RS256', rsa.privateKey), JSON.stringify(rsa.publicKey.export({ format: 'jwk' }))), 'ok', 'jwt: JWK');
  for (const [a, c] of [['ES256', 'P-256'], ['ES384', 'P-384'], ['ES512', 'P-521']]) { const k = crypto.generateKeyPairSync('ec', { namedCurve: c }); eq(await V6(sign(a, k.privateKey, { dsaEncoding: 'ieee-p1363' }), pem(k.publicKey)), 'ok', 'jwt: ' + a); }
  const edk = crypto.generateKeyPairSync('ed25519'); eq(await V6(sign('EdDSA', edk.privateKey), pem(edk.publicKey)), 'ok', 'jwt: EdDSA');
  eq([await V6(sign('HS256', pem(rsa.publicKey)), pem(rsa.publicKey)), await V6(sign('RS256', rsa.privateKey), rsa.privateKey.export({ type: 'pkcs8', format: 'pem' })), await V6(sign('RS256', rsa.privateKey), 'abc'), await V6(tok({ alg: 'none' }, full, ''), 'x'), await V6(tok({ alg: 'constructor' }, full), 'x'), await V6(sign('HS256', 'a'), '')], ['mix', 'priv', 'pem', 'none', 'alg', 'nokey'], 'jwt: отказы');
  console.log(`${n - bad} из ${n}`); process.exit(bad ? 1 : 0);
})();
