/* Служебные страницы: форма обращения, лента изменений, правило для файрвола, шкалы, документы, экраны одного действия. В сеть ничего не уходит. */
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

  /* документы: печать и реестр cookie. В макете cookie не меняются, кнопка только показывает состояние */
  if ($('.sd') && window.matchMedia('(max-width:1100px)').matches) $('.kb-toc details').open = false; /* на узком экране длинное содержание свернуто */
  $$('[data-print]').forEach(function (b) { b.addEventListener('click', function () { window.print(); }); });
  $$('[data-ck]').forEach(function (b) {
    b.addEventListener('click', function () {
      var off = b.getAttribute('data-ck') !== 'off', n = b.getAttribute('aria-label').replace(/^\S+ /, '');
      b.setAttribute('data-ck', off ? 'off' : ''); b.textContent = off ? T('Включить', 'Enable') : T('Отключить', 'Disable');
      b.setAttribute('aria-label', b.textContent + ' ' + n); $('#ck-n').textContent = n + ': ' + (off ? T('отключено', 'disabled') : T('включено', 'enabled'));
    });
  });

  /* экраны одного действия: состояние из ?state=, переключатель и кнопка действия */
  var sp = $('#sp');
  if (sp) (function () {
    var st = $$('[data-st]'), name = document.title;
    function show(k, move) {
      var t = $$('[data-t]').filter(function (x) { return x.getAttribute('data-t') === k; })[0];
      if (!t) return;
      sp.replaceChildren(t.content.cloneNode(true));
      st.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-st') === k)); });
      try { history.replaceState(null, '', location.pathname + (st.length && k !== st[0].getAttribute('data-st') ? '?state=' + k : '')); } catch (e) { /* файл открыт с диска */ }
      document.title = st.length && k === st[0].getAttribute('data-st') ? name : $('#h1').textContent + ' · Enterno.io';
      if (move) $('#h1').focus();
    }
    st.forEach(function (b) { b.addEventListener('click', function () { show(b.getAttribute('data-st')); }); });
    sp.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-go')) show(b.getAttribute('data-go'), true);
      if (b.hasAttribute('data-re')) location.reload();
      if (b.hasAttribute('data-rq')) {
        var x = $$('.sp-i .p10d > div').map(function (d) { return $('dt', d).textContent + ': ' + $('dd', d).textContent; }).join('\n');
        var say = function (m) { $('span', b).textContent = m; $('#rq-n').textContent = m; };
        if (!navigator.clipboard) { say(T('Выделите номер запроса и скопируйте', 'Select the request ID and copy it')); return; }
        navigator.clipboard.writeText(x).then(function () { say(T('Скопировано', 'Copied')); }, function () { say(T('Выделите номер запроса и скопируйте', 'Select the request ID and copy it')); });
      }
    });
    sp.addEventListener('submit', function (e) {
      e.preventDefault(); var bad = null;
      ['wc-t', 'wc-p'].forEach(function (id) {
        var c = $('#' + id); $('#' + id + '-e').textContent = c.checked ? '' : T('Отметьте, чтобы продолжить', 'Tick this box to continue');
        if (c.checked) c.removeAttribute('aria-invalid'); else { c.setAttribute('aria-invalid', 'true'); bad = bad || c; }
      });
      if (bad) bad.focus(); else show('made', true);
    });
    sp.addEventListener('change', function (e) { if (e.target.checked && $('#' + e.target.id + '-e')) { $('#' + e.target.id + '-e').textContent = ''; e.target.removeAttribute('aria-invalid'); } });
    var k = new URLSearchParams(location.search).get('state'); if (k) show(k);
  })();
})();
