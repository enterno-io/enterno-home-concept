/* Служебные страницы: форма обращения, лента изменений, правило для файрвола, шкалы. В сеть ничего не уходит. */
(function () {
  'use strict';
  var en = document.documentElement.lang === 'en', T = function (r, e) { return en ? e : r; };
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var ct = $('#ct');
  if (ct) (function () {
    var msg = $('#ct-msg'), done = $('#ct-done'), sp = new URLSearchParams(location.search), from = sp.get('from'), rid = sp.get('request_id') || '', code = sp.get('status') || '';
    var F = [['ct-name', function (v) { return v ? '' : T('Напишите, как к вам обращаться', 'Tell us your name'); }], ['ct-mail', function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) ? '' : T('Проверьте адрес, например name@example.ru', 'Check the address, for example name@example.com'); }], ['ct-msg', function (v) { return v ? '' : T('Опишите вопрос', 'Describe your question'); }], ['ct-ok', function () { return $('#ct-ok').checked ? '' : T('Без согласия мы не можем ответить', 'We cannot reply without your consent'); }]];
    function pick() { return $('[name=topic]:checked', ct); }
    function topic() { var t = pick(); $('#ct-team').hidden = t.value !== 'sales'; $('#ct-sla').textContent = T('Срок ответа: ', 'Reply time: ') + t.getAttribute('data-sla') + T('. Можно написать и на ', '. You can also write to ') + t.getAttribute('data-mail') + '.'; }
    function check(f) { var el = $('#' + f[0]), m = f[1](el.value.trim()); $('#' + f[0] + '-e').textContent = m; if (m) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid'); return !m; }
    var map = { advertise: 'sales', upgrade: 'sales', security: 'security', feature: 'other', feature_request: 'other', error: 'support' };
    if (Object.prototype.hasOwnProperty.call(map, from)) $('[value=' + map[from] + ']', ct).checked = true;
    if (from === 'error' && /^[\w-]{4,64}$/.test(rid)) { msg.value = T('Номер запроса: ', 'Request ID: ') + rid + (/^\d{3}$/.test(code) ? T('\nКод ошибки: ', '\nError code: ') + code : '') + '\n\n'; $('#ct-n').textContent = msg.value.length; }
    ct.addEventListener('change', function (e) { if (e.target.name === 'topic') topic(); });
    msg.addEventListener('input', function () { $('#ct-n').textContent = msg.value.length; });
    F.forEach(function (f) { var el = $('#' + f[0]); el.addEventListener(f[0] === 'ct-ok' ? 'change' : 'input', function () { if (el.getAttribute('aria-invalid')) check(f); }); });
    ct.addEventListener('submit', function (e) {
      e.preventDefault(); var bad = F.filter(function (f) { return !check(f); });
      if (bad.length) { $('#' + bad[0][0]).focus(); return; }
      $('#ct-done-p').textContent = T('На сайте ответ придет на ', 'On the site the reply goes to ') + $('#ct-mail').value.trim() + T('. Срок: ', '. Reply time: ') + pick().getAttribute('data-sla') + '.';
      ct.hidden = true; done.hidden = false; done.focus();
    });
    $('#ct-again').addEventListener('click', function () { msg.value = ''; $('#ct-n').textContent = '0'; done.hidden = true; ct.hidden = false; msg.focus(); });
    topic();
  })();

  var cl = $('#cl');
  if (cl) (function () {
    var q = $('#cl-q'), gb = $$('#cl-g [data-k]'), li = $$('li[data-k]', cl), g = '', u = new URLSearchParams(location.search);
    function draw(save) {
      var s = q.value.trim().toLowerCase(), n = 0;
      li.forEach(function (x) { x.hidden = !((!g || x.getAttribute('data-k') === g) && x.getAttribute('data-q').indexOf(s) > -1); if (!x.hidden) n++; });
      $$('.sv-m', cl).forEach(function (m) { m.hidden = !$('li:not([hidden])', m); });
      gb.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-k') === g)); });
      $('#cl-0').hidden = n > 0; $('#cl-n').textContent = g || s ? T('Найдено: ', 'Found: ') + n : '';
      if (save) { var p = new URLSearchParams(); if (g) p.set('type', g); if (s) p.set('q', q.value.trim()); try { history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : '')); } catch (e) { /* файл открыт с диска */ } }
    }
    var own = location.hash && li.some(function (x) { return '#' + x.id === location.hash; }); /* ссылка на запись важнее фильтра */
    if (!own && gb.some(function (b) { return b.getAttribute('data-k') === u.get('type'); })) g = u.get('type') || '';
    q.value = own ? '' : (u.get('q') || '').slice(0, 80);
    gb.forEach(function (b) { b.addEventListener('click', function () { g = b.getAttribute('data-k'); draw(true); }); });
    q.addEventListener('input', function () { draw(true); }); $('#cl-f').addEventListener('submit', function (e) { e.preventDefault(); });
    $('#cl-x').addEventListener('click', function () { g = ''; q.value = ''; draw(true); q.focus(); }); draw();
  })();

  var ru = $('#ru');
  if (ru) (function () {
    var o = $('#ru-o code'), n = $('#ru-n'), b = $('[data-copy=ru-o]');
    function draw() {
      var ip = $$('[name=city]:checked', ru).map(function (x) { return x.value; }), f = $('[name=fw]:checked', ru).value, r = { nginx: function () { return ip.map(function (x) { return 'allow ' + x + ';'; }).join('\n'); }, ufw: function () { return ip.map(function (x) { return 'sudo ufw prepend allow from ' + x + ' to any port 80,443 proto tcp'; }).join('\n'); }, nft: function () { return 'sudo nft insert rule inet filter input ip saddr { ' + ip.join(', ') + ' } tcp dport { 80, 443 } accept'; }, cf: function () { return '(ip.src in {' + ip.join(' ') + '})'; } };
      b.disabled = !ip.length; o.textContent = ip.length ? r[f]() : '';
      n.textContent = !ip.length ? T('Выберите хотя бы один город.', 'Pick at least one city.') : { nginx: T('Поставьте строки выше deny all в нужном блоке server или location.', 'Put these lines above deny all in the right server or location block.'), ufw: T('Команда ставит разрешения в начало списка, выше запретов.', 'The command puts the allow rules first, above any deny.'), nft: T('Имена таблицы и цепочки могут отличаться: проверьте командой nft list ruleset. После перезагрузки правило пропадет, сохраните его в настройках.', 'Table and chain names may differ: check with nft list ruleset. The rule is lost on reboot unless you save it.'), cf: T('Вставьте условие в Security rules, выберите действие Skip и отметьте, какие проверки пропускать.', 'Paste the condition into Security rules, choose Skip and tick which checks to skip.') }[f] + (f === 'cf' ? '' : T(' Правило открывает порты 80 и 443. Для ping и других портов нужны отдельные разрешения.', ' The rule opens ports 80 and 443. Ping and other ports need their own rules.'));
    }
    ru.addEventListener('change', draw); draw();
  })();

  var ms = $('#ms-v');
  if (ms) ms.addEventListener('input', function () {
    var v = +ms.value; $('#ms-o').textContent = v;
    $$('[data-b]').forEach(function (d) { var l = 'F'; d.getAttribute('data-b').split(',').some(function (x, k) { if (x !== '' && v >= +x) { l = ['A+', 'A', 'B', 'C', 'D'][k]; return true; } return false; }); d.textContent = l; });
  });
})();
