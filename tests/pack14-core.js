// node tests/pack14-core.js — разбор openssl, код рецепта (запускается), TTL, поиск
const C = require('../pack14-core.js'), { spawn } = require('child_process'), http = require('http'); let ok = 0, bad = 0;
const t = (n, a, b) => { JSON.stringify(a) === JSON.stringify(b) ? ok++ : (bad++, console.log('ПРОВАЛ', n, JSON.stringify(a), JSON.stringify(b))); };
const ch = (...r) => 'Certificate chain\n' + r.map(([s, i, k], n) => ` ${n} s:${s}\n   i:${i}\n${k ? `   a:PKEY: ${k}; sigalg: ecdsa-with-SHA256\n` : ''}`).join('') + '---\n', P2 = 'EC, (prime256v1)', P3 = 'EC, (secp384r1)', RS = 'RSA, 2048 (bit)';
const p = x => C.p256(x).r;
t('лист не в счет', p(ch(['CN=a', 'CN=b', P2], ['CN=b', 'CN=r', P3])), 'ok'); t('промежуточный', C.p256(ch(['CN=a', 'CN=b', RS], ['O=X, CN=b', 'CN=r', P2])).bad, ['b']); t('старый формат EC', p(ch(['CN=a', 'CN=b', RS], ['CN=b', 'CN=r', 'id-ecPublicKey, 256 (bit)'])), 'hit'); t('старый формат RSA', C.certs(ch(['CN=a', 'CN=b', 'rsaEncryption, 4096 (bit)']))[0].k, 'RSA 4096');
t('корень P-256 не прислан', p(ch(['CN=a', 'CN=b', P2], ['CN=b', 'C=US, O=Amazon, CN=Amazon Root CA 3', P3])), 'hit'); t('нет ключей', p(ch(['CN=a', 'CN=b'], ['CN=b', 'CN=r'])), 'old'); t('один', p(ch(['CN=a', 'CN=b', P2])), 'one'); t('пусто', [p(''), p('abc')], ['empty', 'none']);
t('коды', ['18', '10', '19', '0', '62'].map(n => C.trust(ch(['CN=a', 'CN=b', RS], ['CN=b', 'CN=r', RS]) + `Verify return code: ${n} (x)`)), ['self', 'date', 'root', 'ok', 'other']); t('неполная', C.trust(ch(['CN=a', 'CN=b', RS]) + 'verify error:num=20:x\nverify error:num=21:x\nVerify return code: 21 (x)'), 'chain'); t('без итога', C.trust(ch(['CN=a', 'CN=b', RS])), 'part');
const two = (a, b) => ch(['CN=a', a, RS], [b, 'CN=r', RS]);
t('TLS не поднялся', C.trust('CONNECTED(00000003)\nno peer certificate available\nVerification: OK\nVerify return code: 0 (ok)'), 'notls'); t('код 0 без сертификатов', C.trust('Verify return code: 0 (ok)'), 'part');
t('код 20, не тот файл', C.trust(two('CN=b', 'CN=z') + 'Verify return code: 20 (x)'), 'gap'); t('код 20, связная цепочка', C.trust(two('CN=b', 'CN=b') + 'Verify return code: 20 (x)'), 'unsure'); t('код 20, корень прислан', C.trust(ch(['CN=a', 'CN=r', RS], ['CN=r', 'CN=r', RS]) + 'Verify return code: 20 (x)'), 'root');
const H = 36e5, r = C.ttl(100 * H, 86400, 300); t('ttl', [r.lower, r.fast, r.slow, r.need].map(x => x === true || x / H), [76, 100 + 1 / 12, 124, true]); t('ttl короткий', C.ttl(0, 60, 300).need, false);
const q = C.ttl(120 * H, 86400, 300, 100 * H); t('ttl снизить сейчас', [q.late, q.soon / H], [true, 124]); t('ttl с запасом и в прошлом', [C.ttl(120 * H, 86400, 300, 90 * H).late, C.ttl(120 * H, 86400, 300, 130 * H).late], [false, false]);
t('поиск', [C.match('postgresql реплика', 'постгрес'), C.match('сертификат скоро истечет', 'сертификаты истечет'), C.match('redis', 'redis kafka')], [true, true, false]);
const L = [['caa', ['caa']], ['60', ['unable to get local issuer certificate', 'curl: (60)']], ['py', ['certificate_verify_failed']], ['u', ['err_ssl_unrecognized_name']], ['ua', ['err_ssl_unrecognized_name_alert']]];
t('ошибки', [C.find(L, 'NET::ERR_SSL_UNRECOGNIZED_NAME_ALERT'), C.find(L, 'curl: (60) SSL: unable to get  local\nissuer certificate'), C.find(L, 'isolcaat'), C.find(L, '')], ['ua', '60', null, null]);
const E = require('child_process').execFileSync('python3', ['-c', 'import json,pack14_data as D;print(json.dumps([[r[0],r[3],[r[3].lower()]+[p for p in r[6].split(";") if p]] for r in D.ERR]))'], { cwd: __dirname + '/..' }), A = JSON.parse(E), AL = A.map(x => [x[0], x[2]]); A.forEach(x => t('сама себя: ' + x[1], C.find(AL, 'Error: ' + x[1] + ' .'), x[0]));
[['526', 'Cloudflare 526'], ['1016', 'Cloudflare 1016'], ['60', 'unable to get local issuer certificate'], ['listen on port 526 ok', null], ['Code=-12021', null], ['Code=-1202', 'NSURLErrorServerCertificateUntrusted'],
  ["curl: (60) SSL: no alternative certificate subject name matches target host name 'a'", 'ERR_CERT_COMMON_NAME_INVALID'], ['curl: (60) SSL certificate problem: certificate is not yet valid', 'ERR_CERT_DATE_INVALID'], ['curl: (60) SSL certificate problem: self-signed certificate', 'MOZILLA_PKIX_ERROR_SELF_SIGNED_CERT'], ['curl: (60) SSL certificate problem: certificate has expired', 'certificate has expired'],
  ['curl: (6) Could not resolve host: a', 'NXDOMAIN'], ['x509: certificate is valid for a, not b', 'ERR_CERT_COMMON_NAME_INVALID'], ['ERR_CONNECTION_CLOSED', 'ECONNRESET'], ['getaddrinfo EAI_AGAIN', 'SERVFAIL'], ['DEPTH_ZERO_SELF_SIGNED_CERT', 'MOZILLA_PKIX_ERROR_SELF_SIGNED_CERT']].forEach(([x, w]) => { const k = C.find(AL, x), r = A.find(y => y[0] === k); t('текст: ' + x, r ? r[1] : null, w); });
// рецепт: настоящий Python, приемник тревог на localhost
/* правило Chrome: ключ центра и дата, граница 15.03.2027 00:00 UTC */
{ const a = new Date('2027-03-14T23:59:59Z'), b = new Date('2027-03-15T00:00:00Z'), g = (k, d) => { const r = C.gate(k, d); return [r.no, r.bad.join()]; };
  t('gate до срока', g(['P-256', 'P-256', 'P-384'], a), [false, '1']); t('gate в срок', g(['P-256', 'P-256', 'P-384'], b), [true, '1']); t('gate корень', g(['RSA', 'RSA', 'P-256'], b), [true, '2']); t('gate ключ сайта', g(['P-256', 'P-384', 'RSA'], b), [false, '']); }
t('поиск: код с NET::', [C.match('err_cert_authority_invalid', 'NET::ERR_CERT_AUTHORITY_INVALID'), C.match('err_cert_authority_invalid', 'net::err_cert_date_invalid')], [true, false]); t('секунды словами', [3600, 300, 86400, 172800, 5400, 0, 1, 11 * 60, 21 * 3600, 'x', '', '-5', '9999999999'].map(x => C.dur(x)), ['1 час', '5 минут', '1 день', '2 дня', '1 час 30 минут', '0 секунд', '1 секунда', '11 минут', '21 час', null, null, null, null]); t('seconds in words', [3600, 172801].map(x => C.dur(x, 1)), ['1 hour', '2 days 1 second']);
const got = [], srv = http.createServer((q, s) => { let b = ''; q.on('data', x => b += x); q.on('end', () => { got.push(b); s.end('ok'); }); });
const py = (code, env) => new Promise(z => { const c = spawn('python3', ['-I', '-c', code], { env: { ...process.env, ...env } }); let e = ''; c.stderr.on('data', x => e += x); c.on('close', k => z([k, e.trim()])); });
srv.listen(0, '127.0.0.1', async () => {
  const [k, e] = await py(C.recipe('127.0.0.1', 14, 'slack', false).replace('port=443', 'port=1'), { SLACK_WEBHOOK: `http://127.0.0.1:${srv.address().port}/` });
  t('тревога ушла', [k, got.length, JSON.parse(got[0] || '{}').text === e, e.includes('нет соединения')], [1, 1, true, true]);
  for (const to of ['code', 'tg', 'slack']) for (const en of [0, 1]) { const [k2, e2] = await py('import ast,sys\nast.parse(sys.stdin.read())' && `compile(${JSON.stringify(C.recipe('a.ru', 14, to, en))},"r","exec")`); t('разбирается ' + to, [k2, e2], [0, '']); }
/* цикл для нескольких сайтов: код со страницы, подмена только сети */
for (const [f, w] of [['cookbook-recipe', 'осталось дней'], ['cookbook-recipe-en', 'days left']]) {
  const un = x => x.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
  const loop = un(require('fs').readFileSync(__dirname + '/../' + f + '.html', 'utf8').match(/id="r-3"[^>]*><code>([\s\S]*?)<\/code>/)[1]);
  const head = C.recipe('example.com', 14, 'code', 0).split('\ntry:')[0], net = d => `\ndef days_left(h, port=443):\n    v = ${d}[h]\n    if v is None: raise OSError("timed out")\n    return v\n`;
  t(f + ' несколько сайтов: тревога', await py(head + net('{"example.com": 3, "shop.example.com": None}') + loop, {}), [1, `example.com: ${w}: 3\nshop.example.com: timed out`]);
  t(f + ' несколько сайтов: все в порядке', await py(head + net('{"example.com": 57, "shop.example.com": 14}') + loop, {}), [0, '']);
}
  srv.close(); console.log(`pack14-core: ${ok} прошло, ${bad} провалов`); process.exit(bad ? 1 : 0);
});
