/* Четырнадцатая волна: поиск по каталогам, разбор вывода openssl, рецепт, TTL. Все считается в браузере, ничего не отправляется. */
(function () {
  'use strict';
  var C = window.P14, H = window.P10.host, en = JSON.parse(document.getElementById('p10d').textContent).i === 1, X = document.getElementById('p14d');
  X = X && JSON.parse(X.textContent);
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var T = function (ru, e) { return en ? e : ru; }, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  var mk = function (t, c, x) { var n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; };
  var narrow = function (el) { if (matchMedia('(max-width:960px)').matches) el.scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' }); };
  var press = function (bs, on) { bs.forEach(function (b) { b.setAttribute('aria-pressed', String(b === on)); }); };

  /* поиск по списку на странице */
  var box = $('#l14');
  if (box) (function () {
    var f = $('#f14'), q = $('#q14'), gb = $$('[data-g14]'), li = $$('li[data-q]', box), n = $('#n14'), none = $('#e14'), more = $('#m14'), arc = $('#a14'), grp = $$('.g14', box), g = '', max = +box.getAttribute('data-max') || 0, full = !max, per = +box.getAttribute('data-page') || 0, pg = 1, nav = $('#p14p'), lead = $('#lead');
    var arcU = arc && arc.getAttribute('href'), arcT = arc && arc.textContent;
    function draw() {
      var k = 0, s = q.value.trim(), free = !s && !g;
      if (per) return pages(s, free);
      li.forEach(function (x) { var ok = (!g || x.getAttribute('data-g') === g) && C.match(x.getAttribute('data-q'), s); if (ok) k++; x.hidden = !ok || free && !full && k > max; });
      $$('.g14', box).forEach(function (x) { x.hidden = !$('li:not([hidden])', x); });
      $$('.kb-az a').forEach(function (x) { x.hidden = $(x.getAttribute('href')).hidden; });
      none.hidden = k > 0; n.textContent = free ? '' : n.getAttribute('data-t') + ' ' + k; if (more) more.hidden = full || !free;
      if (arc) { arc.href = g ? arc.getAttribute('data-u') + encodeURIComponent(g) : arcU; arc.textContent = g ? T('Вся тема на сайте', 'Whole topic on the website') : arcT; }
    }
    /* лента блога: по per карточек, главная запись только на первой странице без поиска и рубрики */
    function pages(s, free) {
      var m = li.filter(function (x) { return (!g || x.getAttribute('data-g') === g) && C.match(x.getAttribute('data-q'), s) && !(free && x.hasAttribute('data-lead')); }), all = Math.max(1, Math.ceil(m.length / per));
      pg = Math.min(Math.max(1, pg), all); li.forEach(function (x) { x.hidden = true; }); m.slice((pg - 1) * per, pg * per).forEach(function (x) { x.hidden = false; });
      lead.hidden = !free || pg > 1; none.hidden = m.length > 0; n.textContent = free ? '' : n.getAttribute('data-t') + ' ' + m.length; nav.hidden = all < 2;
      var a = []; for (var i = 1; i <= all; i++) a.push(i); if (pg < all) a.push(0);
      nav.replaceChildren.apply(nav, a.map(function (i) { var x = mk('a', '', i || T('Дальше', 'Next')); x.href = '?' + query(i || pg + 1); x.setAttribute('data-p', i || pg + 1); if (i) x.setAttribute('aria-label', T('Страница ', 'Page ') + i); if (i === pg) x.setAttribute('aria-current', 'page'); return x; }));
      arc.href = g ? arc.getAttribute('data-u') + encodeURIComponent(g) : arcU;
    }
    function query(p) { var u = new URLSearchParams(), s = q.value.trim(); if (s) u.set('q', s); if (g) u.set('tag', g); if (p > 1) u.set('page', p); return u.toString(); }
    function read() { var u = new URLSearchParams(location.search), t = u.get('tag') || ''; q.value = (u.get('q') || '').slice(0, 80); group(gb.some(function (b) { return b.getAttribute('data-g14') === t; }) ? t : ''); pg = parseInt(u.get('page'), 10) || 1; }
    f.hidden = false; gb[0].parentNode.hidden = false; /* без скрипта поиск и фильтры не работают и скрыты */
    if (per) {
      nav.addEventListener('click', function (e) {
        var a = e.target.closest('a'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); pg = +a.getAttribute('data-p');
        try { history.pushState(null, '', location.pathname + (query(pg) ? '?' + query(pg) : '')); } catch (x) { /* file:// */ }
        draw(); var f = $('a', lead.hidden ? $('li:not([hidden])', box) : lead.parentNode); (lead.hidden ? f : lead).focus({ preventScroll: true }); $('#all').scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' });
      });
      addEventListener('popstate', function () { read(); draw(); });
    }
    function group(v) { g = v; press(gb, gb.filter(function (b) { return b.getAttribute('data-g14') === v; })[0]); }
    function url(add) { if (per) { try { history[add ? 'pushState' : 'replaceState'](null, '', location.pathname + (query(1) ? '?' + query(1) : '')); } catch (e) { /* file:// */ } return; } var u = new URL(location.href), s = q.value.trim(); if (s) u.searchParams.set('q', s); else u.searchParams.delete('q'); try { history.replaceState(null, '', u); } catch (e) { /* file:// */ } }
    function show() { box.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' }); }
    q.addEventListener('input', function () { group(''); pg = 1; draw(); url(); });
    f.addEventListener('submit', function (e) { e.preventDefault(); draw(); (none.hidden ? $('#list,#all') : none).scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' }); });
    $$('[data-q14]').forEach(function (b) { b.addEventListener('click', function () { q.value = b.getAttribute('data-q14'); group(''); draw(); url(); $('#list,#all').scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' }); }); });
    gb.forEach(function (b) { b.addEventListener('click', function () { q.value = ''; group(b.getAttribute('data-g14')); pg = 1; draw(); url(true); }); });
    $('#c14').addEventListener('click', function () { q.value = ''; group(''); full = true; pg = 1; draw(); url(); (gb[0] || q).focus({ preventScroll: true }); show(); });
    if (more) more.addEventListener('click', function () { var first = li[max]; full = true; draw(); if (first) $('a', first).focus(); });
    /* по темам или по алфавиту: те же строки, другие заголовки */
    var ob = $$('[data-o14]'), az = null;
    ob.forEach(function (b) { b.addEventListener('click', function () {
      press(ob, b);
      if (b.getAttribute('data-o14') === 'a') {
        if (!az) {
          az = {}; var s = li.slice().sort(function (a, c) { return a.getAttribute('data-n').localeCompare(c.getAttribute('data-n'), en ? 'en' : 'ru'); });
          s.forEach(function (x) { var l = x.getAttribute('data-n')[0].toUpperCase(); l = /\d/.test(l) ? '0–9' : l; (az[l] = az[l] || []).push(x); });
        }
        box.replaceChildren.apply(box, Object.keys(az).map(function (l) { var d = mk('div', 'g14'), u = mk('ul', 'p14d'); d.append(mk('h3', '', l), u); u.append.apply(u, az[l]); return d; }));
      } else {
        grp.forEach(function (d) { var u = $('ul', d), k = d.getAttribute('data-g'); li.forEach(function (x) { if (x.getAttribute('data-g') === k) u.append(x); }); });
        box.replaceChildren.apply(box, grp);
      }
      draw();
    }); });
    var s0 = new URLSearchParams(location.search).get('q'); if (per) read(); else if (s0) { q.value = s0.slice(0, 80); }
    draw();
  })();

  var ans = function (el, tone, h, p, link) {
    var d = mk('div', 'p12v p12v--' + tone); d.append(mk('b', '', h)); if (p) d.append(mk('p', '', p));
    if (link) { var a = mk('a', 'p12lk', link[1]); a.href = link[0]; var w = mk('p'); w.append(a); d.append(w); }
    el.replaceChildren(d);
  };

  /* статья: ключи удостоверяющих центров в цепочке */
  var px = $('#px');
  if (px) (function () {
    var t = $('#px-t'), v = $('#px-v'), l = $('#px-l'), tag = $('#px-g'), fix = T('#chto-delat-esli-v-cepochke-nashelsya-p-256', '#fixing-a-chain-with-a-p-256-ca');
    function go() {
      var r = C.p256(t.value), bad = r.bad || [], own = r.r === 'empty' || r.r === 'none';
      if (r.r === 'hit') ans(v, 'bad', T('Затронут: Chrome отклонит этот сайт', 'Affected: Chrome will reject this site'), T('Ключ P-256 у центра: ', 'P-256 key at: ') + bad.join(', ') + '.', [fix, T('Что делать', 'What to do')]);
      else if (r.r === 'ok') ans(v, 'ok', T('Не затронут', 'Not affected'), T('Среди присланных центров нет ключа P-256. После продления сертификата проверьте еще раз.', 'No certificate authority in this chain has a P-256 key. Check again after the next renewal.'));
      else if (r.r === 'one') ans(v, 'bad', T('Цепочка неполная', 'The chain is incomplete'), T('Сервер прислал только сертификат сайта. Ключ центра так не узнать, и часть посетителей может увидеть ошибку.', 'The server sent only the site certificate. The authority key is unknown, and some visitors may see an error.'), [T('ssl-error.html#fix', 'ssl-error-en.html#fix'), T('Как подключить полную цепочку', 'How to install the full chain')]);
      else if (r.r === 'old') ans(v, 'bad', T('В ответе нет строк a:PKEY', 'There are no a:PKEY lines'), T('Старая версия OpenSSL не показывает ключи. Обновите ее или возьмите скрипт из статьи.', 'Older OpenSSL versions do not show keys. Update it or use the script from the article.'));
      else ans(v, 'bad', r.r === 'empty' ? T('Вставьте ответ команды', 'Paste the command output') : T('Цепочки в тексте нет', 'There is no chain in the text'), T('Нужен весь ответ, начиная со строки Certificate chain.', 'The whole output is needed, starting with the Certificate chain line.'));
      l.replaceChildren.apply(l, r.c.map(function (c) {
        var hit = c.n > 0 && c.k === 'P-256', x = mk('li', hit ? 'is-bad' : c.n ? 'is-ok' : ''); x.append(mk('b', '', c.s), mk('span', 'tag', c.k || '?'), mk('small', '', c.n ? hit ? T('Удостоверяющий центр, ключ P-256', 'Certificate authority, P-256 key') : T('Удостоверяющий центр', 'Certificate authority') : T('Ваш сертификат, его ключ не в счет', 'Site certificate, its key does not count'))); return x;
      }));
      t.setAttribute('aria-invalid', String(own)); return own;
    }
    go(); t.removeAttribute('aria-invalid');
    window.addEventListener('pageshow', function () { if (t.value !== t.defaultValue) { go(); t.removeAttribute('aria-invalid'); tag.textContent = T('ваш текст', 'your text'); } });
    px.addEventListener('submit', function (e) { e.preventDefault(); var bad = go(); tag.textContent = T('ваш текст', 'your text'); if (bad) t.focus(); else narrow($('.p14s')); });
    $('#px-x').addEventListener('click', function () { t.value = ''; t.removeAttribute('aria-invalid'); v.replaceChildren(); l.replaceChildren(); tag.textContent = T('ждем ваш ответ', 'waiting for your output'); t.focus(); });
  })();

  /* рецепт */
  var rc = $('#rc14');
  if (rc) (function () {
    var h = $('#r-h'), d = $('#r-d'), to = $('#r-t'), er = $('#r-e'), code = $('#r-c code'), cron = $('#r-2 code'), base = cron.textContent, env = $('#r-env'), say = $('#r-s'), tm;
    function draw() {
      var host = h.value.trim() ? H(h.value) : 'example.com', n = C.days(d.value, 0), bad = !host ? h : !n ? d : null;
      [h, d].forEach(function (x) { if (x === bad) x.setAttribute('aria-invalid', 'true'); else x.removeAttribute('aria-invalid'); });
      code.closest('.cb').classList.toggle('is-old', !!bad); $('[data-copy]', code.closest('.cb')).disabled = !!bad;
      er.textContent = bad ? er.getAttribute(bad === h ? 'data-h' : 'data-d') : ''; if (bad) return;
      code.textContent = C.recipe(host, n, to.value, en);
      cron.textContent = (to.value === 'tg' ? T('TG_TOKEN=токен_бота\nTG_CHAT=номер_чата\n', 'TG_TOKEN=your_bot_token\nTG_CHAT=your_chat_id\n') : to.value === 'slack' ? 'SLACK_WEBHOOK=https://hooks.slack.com/services/…\n' : '') + base; env.hidden = to.value === 'code';
      clearTimeout(tm); tm = setTimeout(function () { say.textContent = T('Код обновлен: ', 'Code updated: ') + host + ', ' + n; }, 700);
    }
    window.addEventListener('pageshow', function () { draw(); clearTimeout(tm); });
    rc.addEventListener('submit', function (e) { e.preventDefault(); draw(); }); rc.addEventListener('change', draw);
    rc.addEventListener('input', function (e) { if (e.target === h && h.value.trim() && !H(h.value)) return; draw(); });
  })();

  /* TTL */
  var tt = $('#tt');
  if (tt) (function () {
    var s = $('#tt-s'), d = $('#tt-d'), er = $('#tt-e'), two = function (n) { return (n < 10 ? '0' : '') + n; };
    var loc = function (x) { return x.getFullYear() + '-' + two(x.getMonth() + 1) + '-' + two(x.getDate()) + 'T' + two(x.getHours()) + ':' + two(x.getMinutes()); };
    var st = new Date(); st.setDate(st.getDate() + 3); st.setHours(10, 0, 0, 0); d.value = loc(st); window.addEventListener('pageshow', function () { draw(); });
    var fmt = function (ms) { return new Date(ms).toLocaleString(en ? 'en-US' : 'ru-RU', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); };
    var put = function (k, t, b, p) { $('#tt-' + k + 't').textContent = t; $('#tt-' + k + 'b').textContent = b; $('#tt-' + k + 'p').textContent = p; };
    function draw() {
      var at = new Date(d.value).getTime(); er.textContent = at ? '' : er.getAttribute('data-m'); if (!at) { d.setAttribute('aria-invalid', 'true'); return; } d.removeAttribute('aria-invalid');
      var r = C.ttl(at, +s.value, 300, Date.now()), late = r.late, past = at < Date.now(), done = r.slow < Date.now(), end = past || !r.need ? r.slow : late ? r.soon : r.fast;
      $('#tt-n').textContent = fmt(end);
      $('#tt-m').textContent = done ? T('Срок уже вышел, все видят новую запись', 'The time is over, everyone sees the new record') : past ? T('Запись уже изменена, остается ждать прежний TTL', 'The record has already changed, wait out the old TTL') : !r.need ? T('TTL уже короткий, готовиться не нужно', 'The TTL is already short, no preparation needed') : late ? T('Если снизить TTL прямо сейчас. Без этого: ', 'If you lower the TTL right now. Without it: ') + fmt(r.slow) : T('Если снизить TTL заранее. Без подготовки: ', 'If you lower the TTL in advance. Without it: ') + fmt(r.slow);
      $('#tt-at').closest('li').hidden = !r.need || past;
      put('a', late ? T('Сейчас', 'Now') : fmt(r.lower), T('Снизьте TTL до 300', 'Lower the TTL to 300'), late ? T('Полного запаса уже нет, но это ускорит переход', 'There is no full margin left, but it still speeds things up') : T('Не позже этого времени', 'No later than this'));
      put('b', fmt(r.change), past ? T('Запись изменена', 'The record changed') : T('Меняйте запись', 'Change the record'), T('Старый сервер не выключайте', 'Keep the old server running'));
      put('c', fmt(end), T('Все видят новую', 'Everyone sees the new one'), r.need && !past ? T('Верните прежний TTL', 'Restore the previous TTL') : T('Кроме резолверов, которые держат запись дольше', 'Except resolvers that keep records longer'));
    }
    tt.addEventListener('input', draw); tt.addEventListener('change', draw); tt.addEventListener('submit', function (e) { e.preventDefault(); draw(); }); draw();
  })();

  /* справочник ошибок: текст -> страница */
  var er = $('#er');
  if (er) (function () {
    var t = $('#er-t'), b = $('#er-b'), h = $('#er-h'), L = X.map(function (x, i) { return [i, x[5]]; });
    function go() {
      var i = C.find(L, t.value), x = i === null ? null : X[i], c60 = x && /curl: \(60\)|^\s*60\s*$/i.test(t.value) && C.find(L, t.value.replace(/curl: \(60\)|^\s*60\s*$/i, '')) === null; b.replaceChildren(); t.setAttribute('aria-invalid', String(!t.value.trim()));
      if (!t.value.trim()) { h.textContent = T('Вставьте текст ошибки', 'Paste an error message'); b.append(mk('p', 'p14p', T('Поле пустое. Скопируйте сообщение из браузера или терминала.', 'The field is empty. Copy the message from the browser or terminal.'))); t.focus(); return; }
      h.textContent = x ? T('Нашли', 'Found') : T('Такой ошибки нет в справочнике', 'This error is not in the reference');
      if (x) {
        var a = mk('a', 'btn btn--primary', x[4] ? T('Как исправить (на английском)', 'How to fix it') : T('Как исправить', 'How to fix it')); a.href = x[3]; if (x[4]) a.hreflang = 'en';
        b.append(mk('p', 'p14er__c', c60 ? 'curl: (60)' : x[0]), mk('p', 'p14er__w', c60 ? T('curl не принял сертификат, чаще всего неизвестен издатель', 'curl rejected the certificate, most often the issuer is unknown') : x[1]), mk('p', 'p14p', T('Где встречается: ', 'Where it appears: ') + x[2]), a);
      } else {
        var c = mk('a', 'btn btn--ghost', T('Проверить сайт целиком', 'Check the whole site')); c.href = T('ssl.html', 'ssl-en.html');
        b.append(mk('p', 'p14p', T('Найдите в сообщении код заглавными буквами или номер, например CERT_HAS_EXPIRED или 526, и вставьте его.', 'Look for a code in capital letters or a number, such as CERT_HAS_EXPIRED or 526, and paste it.')), c);
      }
      narrow($('#er-v'));
    }
    er.addEventListener('submit', function (e) { e.preventDefault(); go(); });
    t.addEventListener('paste', function () { setTimeout(go, 0); });
    $$('[data-er]').forEach(function (z) { z.addEventListener('click', function () { t.value = z.getAttribute('data-er'); go(); }); });
  })();

  /* ошибка: посетитель или владелец */
  var wb = $$('[data-w14]');
  if (wb.length) (function () {
    var who = function (v) { press(wb, wb.filter(function (b) { return b.getAttribute('data-w14') === v; })[0]); $$('[data-p14]').forEach(function (p) { p.hidden = p.getAttribute('data-p14') !== v; }); };
    wb.forEach(function (b) { b.addEventListener('click', function () { who(b.getAttribute('data-w14')); }); });
    if (new URLSearchParams(location.search).get('who') === 'owner') who('o');
    $$('[name=v14]').forEach(function (r) { r.addEventListener('change', function () { $('#v-h').textContent = X[r.value][0]; $('#v-p').textContent = X[r.value][1]; $('#v-l').hidden = en || r.value !== 'gov'; }); });
    var u = $('#ow-u'), c = $('#ow-c code'), t = $('#ow-t'), v = $('#ow-v');
    /* openssl не переводит кириллические домены, поэтому подставляем punycode */
    var cmd = function () { var h = H(u.value) || 'example.com'; try { h = new URL('http://' + h).hostname; } catch (e) { /* оставляем как есть */ } c.textContent = 'openssl s_client -connect ' + h + ':443 -servername ' + h + ' -showcerts </dev/null'; };
    u.addEventListener('input', cmd); window.addEventListener('pageshow', function () { cmd(); var r = $('[name=v14]:checked'); if (r && !r.defaultChecked) r.dispatchEvent(new Event('change')); });
    var A = {
      empty: ['bad', T('Вставьте ответ команды', 'Paste the command output'), ''], none: ['bad', T('Это не похоже на ответ openssl', 'This does not look like openssl output'), T('Скопируйте весь вывод, вместе со строками verify error и Verify return code.', 'Copy everything, including the verify error and Verify return code lines.')],
      part: ['bad', T('Не хватает строки с итогом', 'The result line is missing'), T('Скопируйте вывод до конца: нужна строка Verify return code.', 'Copy the output to the end: the Verify return code line is needed.')],
      self: ['bad', T('Сертификат подписан сам собой', 'The certificate is self-signed'), T('Его создал сам сервер. Нужен сертификат удостоверяющего центра, есть бесплатные.', 'The server made it itself. You need one from a certificate authority, free ones exist.'), ['#new', T('Как выпустить', 'How to get one')]],
      chain: ['bad', T('Сервер не прислал промежуточный сертификат', 'The intermediate certificate is missing'), T('В цепочке только сертификат сайта. Подключите fullchain.pem.', 'The chain holds only the site certificate. Install fullchain.pem.'), ['#fix', T('Как исправить', 'How to fix it')]],
      issuer: ['bad', T('Издатель не найден', 'The issuer was not found'), T('Чаще всего сервер не прислал промежуточный сертификат. Чтобы сказать точно, нужен вывод с -showcerts.', 'Most often the intermediate certificate is missing. Run the command with -showcerts to be sure.'), ['#fix', T('Как исправить', 'How to fix it')]],
      notls: ['bad', T('Сервер не прислал сертификат', 'The server sent no certificate'), T('TLS-соединение не установилось. Проверьте, что на порту 443 включен HTTPS. Код 0 (ok) в таком ответе ничего не значит.', 'The TLS connection was not established. Check that HTTPS is enabled on port 443. Code 0 (ok) means nothing in this output.'), ['#fix', T('Как настроить', 'How to set it up')]],
      gap: ['bad', T('Сертификаты в цепочке не связаны', 'The certificates in the chain do not match up'), T('Издатель одного сертификата не совпадает со следующим: подключен не тот файл или не хватает промежуточного. Подключите fullchain.pem.', 'The issuer of one certificate is not the next one: a wrong file is installed or an intermediate is missing. Install fullchain.pem.'), ['#fix', T('Как исправить', 'How to fix it')]],
      unsure: ['bad', T('Цепочка не доходит до доверенного центра', 'The chain does not reach a trusted authority'), T('Причин две: не хватает еще одного промежуточного сертификата или корень браузеру неизвестен. Сначала подключите fullchain.pem от вашего центра. Если не помогло, центр не входит в список доверенных.', 'There are two causes: one more intermediate is missing or the root is not trusted. Install fullchain.pem from your authority first. If that does not help, the authority is not trusted.'), ['#fix', T('Как исправить', 'How to fix it')]],
      root: ['bad', T('Корневой центр не входит в список доверенных', 'The root authority is not trusted'), T('Цепочка прислана, но ее корень браузеру неизвестен: это внутренний центр, центр Минцифры или программа, которая проверяет трафик.', 'The chain was sent but its root is unknown to browsers: an internal authority or software that inspects traffic.'), ['#corp', T('Что делать', 'What to do')]],
      date: ['bad', T('Срок сертификата вышел', 'The certificate has expired'), T('Это другая ошибка, браузер покажет ERR_CERT_DATE_INVALID. Продлите сертификат.', 'This is another error, browsers show ERR_CERT_DATE_INVALID. Renew the certificate.')],
      ok: ['ok', T('Цепочка в порядке', 'The chain is fine'), T('OpenSSL доверяет сайту. Если ошибка видна только у части посетителей, причина у них: антивирус, прокси или старая система.', 'OpenSSL trusts the site. If only some visitors see the error, the cause is on their side: antivirus, proxy or an old system.')],
      other: ['bad', T('Другая ошибка проверки', 'Another verification error'), T('Посмотрите текст после Verify return code и найдите его в справочнике.', 'Read the text after Verify return code and look it up in the reference.'), [T('ssl-errors.html', 'ssl-errors-en.html'), T('Открыть справочник', 'Open the reference')]]
    };
    $('#ow').addEventListener('submit', function (e) { e.preventDefault(); var k = C.trust(t.value), a = A[k]; ans(v, a[0], a[1], a[2], a[3]); var no = k === 'empty' || k === 'none'; t.setAttribute('aria-invalid', String(no)); if (no) t.focus(); else v.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' }); });
  })();
})();
