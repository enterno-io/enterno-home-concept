/* Тринадцатая волна: дежурства, push и автоматизация. Все считается в браузере, ничего не отправляется. Общие части: pack12.js. */
(function () {
  'use strict';
  var C = window.P13, K = window.P12, S = window.P12UI, en = JSON.parse(document.getElementById('p10d').textContent).i === 1;
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var T = function (ru, e) { return en ? e : ru; }, put = function (s, t) { $$(s).forEach(function (x) { x.textContent = t; }); };
  /* время сервера: пояс Москвы */
  var now = function () { return new Date(Date.now() + 108e5).toISOString().slice(0, 19) + '+03:00'; };
  function dl(el, rows) { el.replaceChildren.apply(el, rows.map(function (r) { var d = document.createElement('div'), a = document.createElement('dt'), b = document.createElement('dd'); a.textContent = r[0]; b.textContent = r[1]; d.append(a, b); return d; })); }

  /* PagerDuty: тело события trigger */
  if ($('#pd-j')) S.site('f13', function () {
    var h = S.host(), t = '[HTTP] ' + h + T(' недоступен', ' is DOWN') + ' — HTTP 502 Bad Gateway';
    $('#pd-j code').textContent = JSON.stringify({ routing_key: T('ваш ключ', 'your key'), event_action: 'trigger', dedup_key: 'enterno-monitor-4821-incident-90317', payload: { summary: t, source: h, severity: 'critical', timestamp: '2026-12-27T14:06:12+03:00', component: h, group: 'http', 'class': 'monitor_down', custom_details: { monitor_id: 4821, monitor_url: 'https://' + h, check_type: 'http', incident_id: 90317, error: 'HTTP 502 Bad Gateway', test: false } } }, null, 2);
  });

  /* Splunk On-Call: ответ о виде адреса на месте результата */
  var fs = $('#fs');
  if (fs) {
    var su = $('#fs-u'), vd = $('#vd'), pt = $('dl', vd);
    fs.addEventListener('submit', function (e) {
      e.preventDefault(); var r = C.splunk(su.value), a = S.V.splunk[r], p = C.splunkParts(su.value);
      vd.hidden = false; vd.className = 'p12v p12v--' + a[0]; $('b', vd).textContent = a[1]; $('p', vd).textContent = a[2]; pt.hidden = !p;
      if (p) { $('[data-sk]').textContent = p.key; $('[data-sr]').textContent = p.route; }
      $('#go').hidden = r !== 'ok' && r !== 'key' && r !== 'noroute';
      if (r === 'ok') su.removeAttribute('aria-invalid'); else su.setAttribute('aria-invalid', 'true');
      if (r === 'empty') { su.focus(); return; }
      S.toRes();
    });
    su.addEventListener('input', function () { su.removeAttribute('aria-invalid'); vd.hidden = true; $('#go').hidden = true; });
  }

  /* Opsgenie: дни до отключения и приоритет */
  if ($('#og-p')) {
    var d = C.opsDays(Date.now()), one = d % 10 === 1 && d % 100 !== 11, few = d % 10 > 1 && d % 10 < 5 && (d % 100 < 10 || d % 100 > 20);
    if (d) $('#og-t').textContent = T((one ? 'Остался ' : 'Осталось ') + d + (one ? ' день. ' : few ? ' дня. ' : ' дней. '), d + (d === 1 ? ' day left. ' : ' days left. '));
    S.site('f13', function () { put('[data-pr]', $('#og-p').value); });
  }

  /* ServiceNow: приоритет из Impact и Urgency, та же клетка подсвечена в таблице */
  if ($('#sn-i')) S.site('f13', function () {
    var a = $('#sn-i').value, b = $('#sn-r').value; put('[data-im]', a); put('[data-ur]', b);
    $$('[data-mx]').forEach(function (x) {
      var on = x.getAttribute('data-mx') === a + '-' + b; x.classList.toggle('is-on', on);
      if (on) { x.setAttribute('aria-current', 'true'); put('[data-pri]', x.textContent); } else x.removeAttribute('aria-current');
    });
  });

  /* Push: проба в браузере посетителя */
  if ($('#pu-b')) {
    var ps = $('#pu-s'), up = function () { return !!$('#res [data-msgv=up]:not([hidden])'); };
    var SAY = {
      ios: T('На iPhone и iPad push работает только у сайта с экрана «Домой»: Поделиться, «На экран Домой».', 'On iPhone and iPad push works only for a site on the Home Screen: Share, Add to Home Screen.'),
      none: T('Этот браузер не умеет показывать уведомления. Возьмите Chrome, Firefox, Edge или Safari.', 'This browser cannot show notifications. Use Chrome, Firefox, Edge or Safari.'),
      denied: T('Уведомления запрещены. Нажмите значок слева от адреса сайта и разрешите их.', 'Notifications are blocked. Press the icon left of the address and allow them.'),
      sent: T('Отправили. Не видите? Проверьте «Не беспокоить» и разрешение для браузера в системе.', 'Sent. Not visible? Check Do Not Disturb and the system permission for your browser.'),
      phone: T('На телефоне пробу можно отправить только из кабинета. Разрешение вы уже дали.', 'On a phone the test can only be sent from the dashboard. You have already given permission.'),
      ask: T('Вы не ответили на запрос браузера. Нажмите кнопку еще раз.', 'You did not answer the browser prompt. Press the button again.')
    };
    var state = function () { return C.pushState({ ios: /iPhone|iPad/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1), app: navigator.standalone === true, api: 'Notification' in window, perm: window.Notification && Notification.permission }); };
    var show = function () {
      var u = up();
      try { new Notification((u ? '✅ ' : '⚠ ') + S.host(), { body: u ? T('Восстановлен через 11m', 'Recovered after 11m') : 'HTTP 502 Bad Gateway', tag: 'enterno-test' }); ps.textContent = SAY.sent; } catch (e) { ps.textContent = SAY.phone; }
    };
    $('#pu-b').addEventListener('click', function () {
      var s = state(); if (s === 'ok') { show(); return; }
      if (s !== 'ask') { ps.textContent = SAY[s]; return; }
      Promise.resolve(Notification.requestPermission()).then(function () { var n = state(); if (n === 'ok') show(); else ps.textContent = SAY[n]; });
    });
    S.site('f13', function () {});
  }

  /* Zapier и Make: поля события */
  function fields(sep, ev) { dl($('#fl'), C.flat(K.hook(ev, S.host(), now()), sep)); }
  if ($('#zp')) S.site('f13', function () {
    var h = 'https://' + S.host(), t = now(), er = 'HTTP 502 Bad Gateway', F = function (n, x) { return '{{' + n + '}} → ' + x; };
    var name = ['Name', T('Сайт упал: ', 'Site is down: ') + F('monitor__url', h)];
    var R = {
      sheets: ['Google Sheets, Create Spreadsheet Row', [[T('Дата', 'Date'), F('timestamp', t)], [T('Сайт', 'Site'), F('monitor__url', h)], [T('Ошибка', 'Error'), F('error', er)]]],
      trello: ['Trello, Create Card', [name, ['Description', F('error', er)], ['Due Date', F('timestamp', t)]]],
      asana: ['Asana, Create Task', [name, ['Notes', F('error', er)], ['Due On', F('timestamp', t)]]]
    }[$('#zp-r').value];
    $('#zp-a').textContent = R[0]; dl($('#zp-f'), [['Filter', 'event (Text) Exactly matches monitor.down']].concat(R[1])); fields('__', 'monitor.down');
  });
  if ($('#mk')) S.site('f13', function () {
    var r = $('#mk-r').value, ev = r === 'up' ? 'monitor.up' : 'monitor.down', out = [];
    var rule = function (a, v, eq) { return [['Condition', a], ['Operator', 'Text operators: ' + (eq ? 'Equal to' : 'Contains')], [T('Значение', 'Value'), v]]; }, list = [rule('event', ev, 1)];
    if (r === 'one') list.push(rule('monitor.url', '//' + S.host())) /* в мониторе может быть http, путь или слеш в конце */;
    list.forEach(function (x, n) {
      if (n) { var p = document.createElement('p'); p.className = 'p13and'; p.textContent = T('И еще условие: Add AND rule', 'And one more: Add AND rule'); out.push(p); }
      var d = document.createElement('dl'); d.className = 'p12m p13kv'; dl(d, x); out.push(d);
    });
    $('#mk').replaceChildren.apply($('#mk'), out); fields('.', ev);
  });

  /* n8n и Mattermost: сообщение и сценарий для вставки */
  if ($('#wf')) {
    var path = '';
    S.site('f13', function (sent) {
      var a = $('#wf-a'), all = !!(a && a.checked), down = $('#wf-d').checked, to = $('#wf-to');
      if (sent || !path) path = 'enterno-' + Array.prototype.map.call(crypto.getRandomValues(new Uint8Array(10)), function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
      $$('[data-at]').forEach(function (x) { x.hidden = !all; }); $$('[data-upm]').forEach(function (x) { x.hidden = down; });
      $('#wf code').textContent = JSON.stringify(C.workflow({ en: en, all: all, down: down, path: path, to: 'https://chat.example.com/hooks/' + (to && to.value === 'rocket' ? 'your-id/your-token' : 'your-key') }), null, 2);
    });
  }
})();
