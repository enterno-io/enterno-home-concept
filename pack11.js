/* Одиннадцатая волна: интерактив. Ничего не отправляет, внешних запросов нет. */
(function () {
  'use strict';
  var C = window.P11, H = window.P10.host, D = JSON.parse(document.getElementById('p10d').textContent), X = JSON.parse(document.getElementById('p11d').textContent), en = D.i === 1;
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var T = function (ru, e) { return en ? e : ru; };
  var money = function (v) { var f = v % 1 ? 2 : 0, s = v.toLocaleString(en ? 'en-US' : 'ru-RU', { minimumFractionDigits: f, maximumFractionDigits: 2 }); return en ? '$' + s : s + '\u00a0₽'; };
  var plur = function (n, a, b, c) { var m = n % 100, k = n % 10; return m > 10 && m < 20 ? c : k === 1 ? a : k > 1 && k < 5 ? b : c; };
  var calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* скопировать: текст элемента по id */
  var say = document.createElement('p'); say.className = 'sr'; say.setAttribute('role', 'status'); document.body.appendChild(say);
  $$('[data-copy]').forEach(function (b) {
    var s = $('span', b), was = s.textContent, t;
    b.addEventListener('click', function () {
      var el = document.getElementById(b.getAttribute('data-copy')), done = function (ok) { s.textContent = ok ? T('Скопировано', 'Copied') : T('Выделено, нажмите Ctrl+C', 'Selected, press Ctrl+C'); say.textContent = s.textContent; clearTimeout(t); t = setTimeout(function () { s.textContent = was; say.textContent = ''; }, 2500); };
      var hand = function () { var r = document.createRange(), g = getSelection(), ok = false; r.selectNodeContents(el); g.removeAllRanges(); g.addRange(r); try { ok = document.execCommand('copy'); } catch (e) { ok = false; } done(ok); };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(el.textContent).then(function () { done(true); }, hand); else hand();
    });
  });

  /* форма с адресом сайта: результат появляется на месте примера */
  function hostForm(id, show) {
    var f = document.getElementById(id); if (!f) return;
    var u = $('.chk__in', f), er = $('.chk__err', f), cur = '';
    f.addEventListener('submit', function (e) {
      e.preventDefault(); var h = H(u.value);
      er.textContent = h ? '' : er.getAttribute('data-msg');
      if (!h) { u.setAttribute('aria-invalid', 'true'); u.focus(); return; }
      u.removeAttribute('aria-invalid'); cur = h; show(h);
      if (matchMedia('(max-width:960px)').matches) $('.res').scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' });
    });
    u.addEventListener('input', function () { er.textContent = ''; u.removeAttribute('aria-invalid'); });
    f.addEventListener('change', function (e) { if (e.target !== u) show(cur); });
  }
  var tagOff = function () { var t = $('.res .frame__bar .tag'); if (t) t.textContent = T('ваш сайт', 'your site'); };

  /* партнеры */
  var pc = $('#pc');
  if (pc) {
    var pcalc = function () {
      var p = D.plans[+$('#pc-p').value], n = C.int($('#pc-n').value, 9999), d = +$('#pc-d').value, r = C.partner((en ? p.usd : p.rub)[0], n, d);
      $('#pc-m').textContent = money(r.month) + T(' в месяц', ' a month');
      $('#pc-y').textContent = T('Всего ', 'Total ') + money(r.total) + T(' за ' + r.months + ' ' + plur(r.months, 'месяц', 'месяца', 'месяцев') + ' оплат', ' over ' + r.months + ' months of payments');
      $('#pc-1').textContent = T('С одного клиента ', 'Per client ') + money(r.one) + T(' в месяц', ' a month');
      $('#pc-2').textContent = d ? T('Срок 12 месяцев идет с регистрации, поэтому платят ' + r.months, 'The 12 months start at sign-up, so ' + r.months + ' are paid') : T('Платим 12 месяцев с регистрации клиента', 'Paid for 12 months from the client’s sign-up');
    };
    pc.addEventListener('input', pcalc); pc.addEventListener('change', pcalc); pc.addEventListener('submit', function (e) { e.preventDefault(); }); pcalc();
  }
  /* рефералы */
  var rc = $('#rc');
  if (rc) {
    var rcalc = function () {
      var n = C.int($('#rc-n').value, 999), r = C.referral(n), P = D.plans[3], cost = (en ? P.usd : P.rub)[0];
      $('#rc-o').textContent = r.days + ' ' + T(plur(r.days, 'день', 'дня', 'дней'), 'days') + T(' «Штурмана»', ' of Navigator');
      $('#rc-t').textContent = !n ? T('Впишите хотя бы одного коллегу.', 'Enter at least one colleague.') : r.over ? T('Засчитаем 12 из ' + n + ': это предел на год.', '12 of ' + n + ' count: that is the yearly limit.') : T('Столько же стоит ' + money(cost * r.count) + ' при оплате помесячно.', 'The same time costs ' + money(cost * r.count) + ' when paid monthly.');
    };
    rc.addEventListener('input', rcalc); rc.addEventListener('submit', function (e) { e.preventDefault(); }); rcalc();
  }
  /* реклама */
  var ad = $('#ad');
  if (ad) {
    var note = { site: T('На всех открытых страницах, кроме тарифов, оплаты и кабинета', 'On public pages, except pricing, payment and the dashboard'), tools: T('На всех страницах проверок', 'On all check pages'), article: T('Отдельная статья с пометкой «Реклама»', 'A separate article marked Sponsored') }, ln = T('Ссылка внутри статьи с атрибутом sponsored', 'A link inside an article with the sponsored attribute');
    var adraw = function () {
      var k = $('#ad-f').value, a = X.ads.filter(function (x) { return x[0] === k; })[0];
      $('#adv-h').textContent = $('#ad-h').value.trim() || T('Ваш заголовок', 'Your headline'); $('#adv-t').textContent = $('#ad-t').value.trim() || T('Ваш текст', 'Your text');
      $('#mk').setAttribute('data-f', k.length === 1 ? 'link' : k);
      $('#ad-p').textContent = a[2]; $('#ad-u').textContent = (k.length === 1 ? T('за ', 'for ') : k === 'article' ? '' : T('за ', '')) + a[3] + T(', с налогами', ''); $('#ad-w').textContent = note[k] || ln;
    };
    ad.addEventListener('input', adraw); ad.addEventListener('submit', function (e) { e.preventDefault(); }); adraw();
    ad.addEventListener('change', function (e) { adraw(); if (e.target.id === 'ad-f') { var o = $('#af-f'); if (o) { o.value = e.target.value; o.dispatchEvent(new Event('change', { bubbles: true })); } } });
    $$('[data-w].seg__b').forEach(function (b) { b.addEventListener('click', function () { $('#mk').setAttribute('data-w', b.getAttribute('data-w')); $$('[data-w].seg__b').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); }); });
  }
  /* заявки партнера и рекламодателя: только проверка полей */
  var af = $('#af');
  if (af) af.addEventListener('submit', function (e) {
    e.preventDefault(); var n = $('#af-n'), m = $('#af-m'), c = $('#af-c'), er = $('#af-e');
    var bad = n.value.trim().length < 2 ? [n, 'n'] : !window.P10.email(m.value) ? [m, 'm'] : c && !c.checked ? [c, 'c'] : null;
    [n, m].forEach(function (x) { x.removeAttribute('aria-invalid'); });
    er.textContent = bad ? er.getAttribute('data-' + bad[1]) : '';
    if (bad) { if (bad[0] !== c) bad[0].setAttribute('aria-invalid', 'true'); bad[0].focus(); return; }
    var ok = document.createElement('div'), h = document.createElement('h3'), p = document.createElement('p'); ok.className = 'frame afk'; ok.tabIndex = -1;
    h.textContent = T('Так выглядит отправленная заявка', 'This is how a sent request looks'); p.textContent = T('Ответ придет на ', 'The reply will come to ') + m.value.trim() + T('. В концепте мы ничего не отправили.', '. Nothing was sent from this concept.');
    ok.append(h, p); af.replaceWith(ok); ok.focus();
  });
  /* API */
  hostForm('ap', function (h) {
    var t = $('#ap-t').value, s = h || 'shop.example', u = 'https://enterno.io/api/open/' + t + '?q=' + encodeURIComponent(s) + '&format=json';
    ['curl', 'php', 'py', 'js'].forEach(function (k) { var c = $('#ap-' + k + ' code'); c.textContent = c.textContent.replace(/https:\/\/enterno\.io\/api\/open\/[^"]+/, function () { return u; }); });
    $('#ap-r code').textContent = JSON.stringify(X.ans[t], null, 2);
    var g = $('#ap-go'); g.href = u; if (h) g.hidden = false;
  });
  /* задание агенту */
  hostForm('ag', function (h) {
    if (!h) return; var w = $('#ag-w').value === 'watch', o = 'https://enterno.io/api/open/', q = '?q=' + h + '&format=json';
    var a = [T('Проверь сайт ' + h + '. Открой эти адреса и прочитай ответы:', 'Check the website ' + h + '. Open these addresses and read the answers:'), '1. ' + o + 'http-status' + q, '2. ' + o + 'ssl' + q, '3. ' + o + 'headers' + q, '4. ' + o + 'dns' + q, '',
      T('Потом напиши простыми словами:', 'Then tell me in plain words:'), T('- открывается ли сайт и за сколько;', '- whether the site opens and how fast;'), T('- когда закончится сертификат;', '- when the certificate expires;'), T('- каких заголовков безопасности не хватает;', '- which security headers are missing;'), T('- что исправить в первую очередь и как.', '- what to fix first and how.'), T('Если адрес не ответил, так и скажи, не додумывай.', 'If an address does not answer, say so and do not guess.')];
    if (w) a.push('', T('После этого предложи монитор через MCP-сервер enterno (monitor_create): адрес https://' + h + ', проверка раз в 5 минут. Создавай только после моего «да».', 'After that, suggest a monitor through the enterno MCP server (monitor_create): address https://' + h + ', a check every 5 minutes. Create it only after I say yes.'));
    $('#ag-p code').textContent = a.join('\n'); $('#ag-s').hidden = true; $('#ag-o').hidden = false; $('#ag-t').textContent = $('#ag-t').getAttribute('data-r'); tagOff();
    $('#ag-n').textContent = w ? T('Для второй части нужны аккаунт и подключенный MCP.', 'The second part needs an account and MCP connected.') : T('Работает без ключа и регистрации.', 'Works with no key and no sign-up.');
  });
  /* бейджи */
  if ($('#bg')) {
    var COL = ['#2c8a00', '#b26a00', '#c0392b'], bs = 0, bh = '';
    var bdraw = function () {
      var t = $('#bg-t').value, st = $('#bg-s').value, b = X.bg.filter(function (x) { return x[0] === t; })[0], h = bh || 'shop.example', c = C.badgeCode(h, t, st, b[1] + ' ' + h), p = $('#bg-p');
      p.innerHTML = C.badge(b[1], b[2][bs], COL[bs], st !== 'flat'); p.setAttribute('aria-label', b[1] + ': ' + b[2][bs]);
      $('#bg-n').textContent = h; ['md', 'html', 'bb'].forEach(function (k) { $('#bg-' + k + ' code').textContent = c[k]; }); var g = $('#bg-go'); g.href = c.url; g.hidden = !bh;
    };
    hostForm('bg', function (h) { if (h) bh = h; bdraw(); });
    $$('[data-bs]').forEach(function (b) { b.addEventListener('click', function () { bs = +b.getAttribute('data-bs'); $$('[data-bs]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); bdraw(); }); });
    bdraw();
    var mdraw = function () { var l = $('#bm-l').value.trim() || T('доступность', 'uptime'), p = $('#bm-p'); p.innerHTML = C.badge(l, '99.95%', $('[data-sw][aria-pressed=true]').getAttribute('data-sw')); p.setAttribute('aria-label', l + ': 99.95%'); };
    $('#bm').addEventListener('submit', function (e) { e.preventDefault(); }); $('#bm-l').addEventListener('input', mdraw);
    $$('[data-sw]').forEach(function (b) { b.addEventListener('click', function () { $$('[data-sw]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); mdraw(); }); }); mdraw();
  }
  /* расширение */
  hostForm('cx', function (h) { if (!h) return; $('#cx-n').textContent = h; $('#cx-m').textContent = T('Так расширение покажет ' + h + '. Числа условные: сайт мы сейчас не проверяли.', 'This is how the extension shows ' + h + '. Sample numbers: we have not checked the site now.'); $('#cx-o').hidden = false; });
  /* поиск по списку методов и инструментов */
  var tq = $('#tq');
  if (tq) {
    var tg = 'all', tm = $('#tm'), full = !tm, al = { 'сертификат': 'ssl', 'днс': 'dns', 'вебхук': 'webhook', 'пинг': 'ping' }, tn = $('#tn');
    var flt = function () {
      var s = tq.value.trim().toLowerCase(), z = al[s], n = 0;
      $$('#tls li').forEach(function (li) { var q = li.getAttribute('data-q'), ok = (tg === 'all' || li.getAttribute('data-g') === tg) && (q.indexOf(s) > -1 || !!z && q.indexOf(z) > -1); if (ok) n++; li.hidden = !ok || !full && !s && tg === 'all' && n > 24; });
      if (tm) tm.hidden = full || !!s || tg !== 'all';
      $$('.tls__g').forEach(function (g) { g.hidden = !$('li:not([hidden])', g); }); $('#te').hidden = n > 0; tn.textContent = tn.getAttribute('data-t') + ' ' + n;
    };
    var setG = function (v) { tg = v; $$('[data-tg]').forEach(function (x) { x.setAttribute('aria-pressed', String(x.getAttribute('data-tg') === v)); }); };
    if (tm) { tm.addEventListener('click', function () { full = true; flt(); tq.focus({ preventScroll: true }); }); flt(); tn.textContent = ''; }
    tq.addEventListener('input', function () { if (tq.value) setG('all'); flt(); });
    $$('[data-tg]').forEach(function (b) { b.addEventListener('click', function () { tq.value = ''; setG(b.getAttribute('data-tg')); flt(); }); });
  }
})();
