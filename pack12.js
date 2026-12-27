/* Двенадцатая волна: формы каналов. Все считается в браузере, ничего не отправляется. Копирование и вкладки: pack11.js, pack10.js. */
(function () {
  'use strict';
  var C = Object.assign({}, window.P12, window.P13), H = window.P10.host, en = JSON.parse(document.getElementById('p10d').textContent).i === 1, V = JSON.parse(document.getElementById('p12d').textContent);
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var T = function (ru, e) { return en ? e : ru; }, calm = matchMedia('(prefers-reduced-motion:reduce)').matches, RES = $('#res'), shown = false, host = 'shop.example';
  var rnd = function (n) { return crypto.getRandomValues(new Uint8Array(n)); };

  function mine() { var t = $('#res-t'); t.textContent = T('ваш сайт', 'your site'); $('#go').hidden = false; shown = true; }
  /* скринридеру: пример изменился. Неразрывный пробел в конце меняет строку, иначе повтор не прочтут */
  function say() { var s = $('#res-s'), t = T('Пример обновлен: ', 'Preview updated: ') + host; if (s) s.textContent = s.textContent === t ? t + '\u00a0' : t; }
  function toRes() { if (matchMedia('(max-width:960px)').matches) RES.scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' }); }
  function setHost(h) { host = h; $$('[data-h]').forEach(function (x) { x.textContent = h; }); }

  /* форма с адресом сайта: пример справа становится результатом посетителя. draw(true) после кнопки, draw(false) при смене настроек */
  function site(id, draw, check) {
    var f = document.getElementById(id); if (!f) return;
    var u = $('#' + id + '-u'), er = $('#' + id + '-e');
    f.addEventListener('submit', function (e) {
      e.preventDefault(); var h = H(u.value); er.textContent = h ? '' : er.getAttribute('data-msg');
      if (!h) { u.setAttribute('aria-invalid', 'true'); u.focus(); return; }
      u.removeAttribute('aria-invalid'); if (check && !check()) return;
      setHost(h); if (draw) draw(true); mine(); say(); toRes();
    });
    u.addEventListener('input', function () { er.textContent = ''; u.removeAttribute('aria-invalid'); });
    if (draw) { f.addEventListener('change', function (e) { if (e.target !== u) { draw(false); say(); } }); draw(false); }
  }

  /* общие части для pack13.js */
  window.P12UI = { site: site, mine: mine, toRes: toRes, host: function () { return host; }, V: V };

  /* ветка Google Chat, галочки задач */
  var th = $('#g-th'), bt = $('#b-t'), bc = $('#b-c');
  site('f12', th ? function () { $('#gt').setAttribute('data-t', th.checked ? '1' : '0'); } : bt ? function () {
    var on = bt.checked; bc.disabled = !on; $('#b-no').hidden = on; $('.msg', RES).hidden = !on; $('.p10m__s', RES).hidden = !on; closeTask();
  } : null);
  function closeTask() { var c = bc.checked && !bc.disabled; $$('[data-c1]').forEach(function (x) { x.hidden = !c; }); $$('[data-c0]').forEach(function (x) { x.hidden = c; }); }

  var jk = $('#j-k');
  if (jk) {
    var je = $('#j-ke');
    site('fj', function (sent) { var k = C.jiraKey(jk.value) || (jk.value.trim() ? '' : 'OPS'); if (k && (sent || shown)) { $$('[data-k]').forEach(function (x) { x.textContent = k; }); } closeTask(); }, function () {
      var bad = jk.value.trim() && !C.jiraKey(jk.value); je.textContent = bad ? je.getAttribute('data-msg') : '';
      if (bad) { jk.setAttribute('aria-invalid', 'true'); jk.focus(); } else jk.removeAttribute('aria-invalid'); return !bad;
    });
    jk.addEventListener('input', function () { je.textContent = ''; jk.removeAttribute('aria-invalid'); });
  }

  /* ntfy: топик, приоритет, команда для пробы */
  if ($('#fn')) {
    var nt = function (sent) {
      var p = $('#fn-p').value; $('#n-pr').textContent = p;
      if (sent) { $('#n-u').textContent = 'https://ntfy.sh/' + C.topic(host, rnd); $('#n-o').hidden = false; }
      $('#n-c code').textContent = 'curl -H "Title: Test" -H "Priority: ' + p + '" \\\n  -d "Hello from my terminal" \\\n  ' + ($('#n-u').textContent || 'https://ntfy.sh/your-topic');
    };
    site('fn', nt); $('#n-re').addEventListener('click', function () { nt(true); });
  }

  /* вебхук: тело, заголовки, подпись */
  if ($('#fw')) {
    var bodyT = '', ts = '', idem = '', turn = 0;
    var headers = function (sig) { $('#w-h code').textContent = ['Content-Type: application/json', 'X-Enterno-Event: ' + $('#fw-ev').value, 'User-Agent: enterno.io-webhook/1.0', 'X-Enterno-Timestamp: ' + ts, 'X-Enterno-Signature-V2: ' + sig, 'Idempotency-Key: ' + idem, 'X-Enterno-Delivery-Attempt: 1'].join('\n'); };
    var sgn = function () {
      var s = $('#sg-s'), o = $('#sg-o'), n = ++turn, good = C.secretOk(s.value), no = T('Секрет короче 16 или длиннее 100 знаков', 'The secret is shorter than 16 or longer than 100 characters');
      if (good) s.removeAttribute('aria-invalid'); else s.setAttribute('aria-invalid', 'true');
      $('[data-copy=sg-o]').disabled = !good; if (!good) { o.textContent = no; headers('sha256=…'); return; }
      if (!(window.crypto && crypto.subtle)) { o.textContent = T('Браузер считает подпись только на https', 'The browser signs only over https'); headers('sha256=…'); return; }
      C.sign(s.value, ts, bodyT).then(function (x) { if (n === turn) { o.textContent = x; headers(x); } });
    };
    var hk = function () {
      var d = new Date(); idem = 'enterno-wh-' + Array.prototype.map.call(rnd(16), function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''); ts = String(Math.floor(d / 1000));
      /* сервер шлет время в формате ISO с поясом Москвы */
      bodyT = JSON.stringify(C.hook($('#fw-ev').value, host, new Date(+d + 108e5).toISOString().slice(0, 19) + '+03:00')); $('#w-b code').textContent = bodyT; sgn();
    };
    site('fw', hk); $('#sg-s').addEventListener('input', sgn); $('#sg').addEventListener('submit', function (e) { e.preventDefault(); });
    var rr = function () {
      var v = $('#rr-c').value, code = v === 'timeout' ? v : +v, w = $('#rr-b'), r = C.retries(code, +w.value), L = $('#rr-l'); w.disabled = code === 200 || r.stop;
      var when = function (m) { return m === 0 ? T('сразу', 'at once') : T('через ' + m + ' мин', 'after ' + m + ' min'); };
      $('#rr-t').textContent = r.got ? T('Событие дойдет ', 'The event arrives ') + when(r.list[r.list.length - 1].at) : T('Событие не дойдет', 'The event is lost');
      $('#rr-p').textContent = r.stop ? T('Ответ 4xx значит, что запрос неверный, поэтому мы не повторяем. Исправьте адрес и отправьте тест.', 'A 4xx answer means the request is wrong, so we do not retry. Fix the address and send a test.') : !r.got ? T('Четыре попытки закончатся за 21 минуту. Подключите второй канал: почту или Telegram.', 'Four attempts end in 21 minutes. Connect a second channel: email or Telegram.') : code === 200 ? T('Повторы не нужны.', 'No retries needed.') : code === 429 ? T('Если пришлете Retry-After, подождем столько, но не дольше часа.', 'If you send Retry-After, we wait that long, up to an hour.') : T('Ключ Idempotency-Key у всех попыток один, так что повтор легко узнать.', 'Every attempt has the same Idempotency-Key, so repeats are easy to spot.');
      L.replaceChildren.apply(L, r.list.map(function (x) { var li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('span'); li.className = x.ok ? 'is-got' : 'is-miss'; b.textContent = T('Попытка ', 'Attempt ') + x.n + ', ' + when(x.at); s.textContent = x.ok ? T('принято', 'accepted') : code === 'timeout' ? T('нет ответа', 'no answer') : T('ответ ', 'answer ') + code; li.append(b, s); return li; }));
    };
    $('#rr').addEventListener('change', rr); rr();
  }

  /* Teams: ответ о виде адреса на месте результата */
  var ft = $('#ft');
  if (ft) {
    var fu = $('#ft-u'), vd = $('#vd');
    ft.addEventListener('submit', function (e) {
      e.preventDefault(); var r = C.teams(fu.value), a = V.teams[r]; vd.hidden = false; vd.className = 'p12v p12v--' + a[0]; $('b', vd).textContent = a[1]; $('p', vd).textContent = a[2];
      if (r === 'empty') { $('#go').hidden = true; fu.setAttribute('aria-invalid', 'true'); fu.focus(); return; } fu.removeAttribute('aria-invalid'); $('#go').hidden = r === 'host' || r === 'url' || r === 'https'; toRes();
    });
    fu.addEventListener('input', function () { fu.removeAttribute('aria-invalid'); vd.hidden = true; $('#go').hidden = true; });
  }

  /* проверка адреса в шаге настройки */
  $$('[data-chk]').forEach(function (f) {
    var k = f.getAttribute('data-chk'), u = $('input', f), m = $('.chk__hint', f), was = m.textContent;
    f.addEventListener('submit', function (e) { e.preventDefault(); var r = C[k](u.value), a = V[k][r]; m.textContent = a[1] + '. ' + a[2]; m.className = 'chk__hint is-' + a[0]; if (r === 'ok') u.removeAttribute('aria-invalid'); else u.setAttribute('aria-invalid', 'true'); });
    u.addEventListener('input', function () { m.textContent = was; m.className = 'chk__hint'; u.removeAttribute('aria-invalid'); });
  });
})();
