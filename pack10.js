/* Десятая волна: интерактив страниц тарифов, мониторинга, интеграций и оплаты. Ничего не отправляет. */
(function () {
  'use strict';
  var C = window.P10, D = JSON.parse(document.getElementById('p10d').textContent), P = D.plans, en = D.i === 1, body = document.body;
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var T = function (ru, e) { return en ? e : ru; }, q = new URLSearchParams(location.search);
  var fmt = function (n) { return typeof n === 'number' ? n.toLocaleString(en ? 'en-US' : 'ru-RU') : n; };
  var money = function (p, y) { var v = (en ? p.usd : p.rub)[y ? 1 : 0]; return v === null ? T('По запросу', 'Custom') : en ? '$' + fmt(v) : fmt(v) + '\u00a0₽'; };
  var name = function (p) { return p.n[D.i]; };
  var date = function (d) { return d.toLocaleDateString(en ? 'en-GB' : 'ru-RU', { day: 'numeric', month: 'long', year: 'numeric' }); };
  var plur = function (n, a, b, c) { if (en) return n === 1 ? a : b; var m = n % 100, k = n % 10; return m > 10 && m < 20 ? c : k === 1 ? a : k > 1 && k < 5 ? b : c; };
  var idx = function (k) { for (var j = 0; j < P.length; j++) if (P[j].k === k) return j; return 0; };
  var year = q.get('per') === 'y', state = {};
  function url() { try { var s = q.toString(); history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash); } catch (e) { /* file:// */ } }
  var subs = [];
  function redraw() { subs.forEach(function (f) { f(); }); }

  /* период оплаты: один на всю страницу */
  function setPer(y) {
    year = y; body.setAttribute('data-per10', y ? 'y' : 'm');
    $$('[data-per]').forEach(function (b) { b.setAttribute('aria-pressed', String((b.getAttribute('data-per') === 'y') === y)); });
    redraw();
  }
  $$('[data-per]').forEach(function (b) { b.addEventListener('click', function () { var y = b.getAttribute('data-per') === 'y'; if (y) q.set('per', 'y'); else q.delete('per'); url(); setPer(y); }); });

  /* шапка сама перезаписывает свой текст при смене тарифа, поэтому узлы ищем каждый раз заново */
  var shown = 'pro';
  function hname(k) {
    var h = $('header'); if (!h) return;
    var B = P[idx(k)], w = document.createTreeWalker(h, NodeFilter.SHOW_TEXT), n, t;
    var fix = function (s) { ['pro', shown].forEach(function (z) { var Z = P[idx(z)]; s = s.replace(name(Z), name(B)).replace(new RegExp('(из|of) ' + Z.mon + '(?!\\d)'), '$1 ' + B.mon); }); return s; };
    while ((n = w.nextNode())) { if (/(с тарифа|from) /i.test(n.data)) continue; /* условие доступа в меню, а не тариф посетителя */ t = fix(n.data); if (t !== n.data) n.data = t; }
    $$('[aria-label]', h).forEach(function (x) { var o = x.getAttribute('aria-label'), a = fix(o); if (a !== o) x.setAttribute('aria-label', a); });
    shown = k;
  }

  /* плашка концепта: acct, from, state */
  $$('.stw__g').forEach(function (g) {
    var bs = $$('[data-p10]', g); if (!bs.length) return;
    var a = bs[0].getAttribute('data-p10'), vals = bs.map(function (b) { return b.getAttribute('data-v'); });
    var set = function (v) {
      state[a] = v; bs.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v') === v)); });
      body.setAttribute('data-auth', v === 'guest' || v === 'signed_out' ? 'out' : 'in');
      /* тариф меняем кнопкой шапки, чтобы она пересчитала счетчики; имя тарифа поправляем сами */
      var paid = ['paid', 'pro', 'starter', 'trial'].indexOf(v) > -1, pb = $('[data-st="plan"]', g.parentNode);
      if ((body.getAttribute('data-plan') === 'paid') !== paid) pb.click();
      hname(v === 'starter' ? 'starter' : 'pro');
      if (a !== 'acct') $$('[data-when]').forEach(function (x) { x.hidden = x.getAttribute('data-when').split(' ').indexOf(v) < 0; });
    };
    var v0 = q.get(a); set(vals.indexOf(v0) < 0 ? vals[0] : v0);
    bs.forEach(function (b) { b.addEventListener('click', function () { set(b.getAttribute('data-v')); q.set(a, b.getAttribute('data-v')); url(); redraw(); }); });
  });

  /* кнопки регистрации: вошедшему регистрироваться не нужно */
  subs.push(function () {
    if (!state.acct) return;
    var inn = state.acct !== 'guest';
    $$('main a[href$="/register"],main a[data-was]').forEach(function (b) {
      if (!b.hasAttribute('data-was')) { b.setAttribute('data-was', b.textContent); b.setAttribute('data-href', b.getAttribute('href')); }
      if (b.id === 'pkr-go' || b.hasAttribute('data-buy')) return;
      b.textContent = inn ? T('Открыть кабинет', 'Open dashboard') : b.getAttribute('data-was');
      b.setAttribute('href', inn ? (en ? 'dashboard-en.html' : 'dashboard.html') : b.getAttribute('data-href'));
    });
  });
  function buy(a, k) {
    var cur = state.acct === 'paid' || state.acct === 'trial' ? 'pro' : state.acct === 'free' ? 'scout' : '', j = idx(k), c = cur ? idx(cur) : -1;
    var up = D.up + '?to=' + k + (year ? '&per=y' : '') + (state.acct === 'trial' ? '&from=trial' : state.acct === 'paid' ? '&from=pro' : '');
    if (k === 'enterprise') { a.textContent = T('Написать нам', 'Contact us'); a.href = 'mailto:sales@enterno.io'; return; }
    if (k === 'scout') { a.textContent = state.acct === 'guest' ? T('Начать бесплатно', 'Start free') : T('Открыть кабинет', 'Open dashboard'); a.href = state.acct === 'guest' ? D.reg : en ? 'dashboard-en.html' : 'dashboard.html'; return; }
    if (state.acct === 'guest') { a.textContent = T('Попробовать 14 дней', 'Try for 14 days'); a.href = D.reg; if (k !== 'pro') a.textContent = T('Выбрать', 'Choose'); return; }
    a.textContent = j === c ? state.acct === 'trial' ? T('Оплатить', 'Pay for') + (en ? ' ' + name(P[j]) : ' «' + name(P[j]) + '»') : T('Продлить', 'Renew') : j < c ? T('Как понизить', 'How to downgrade') : T('Перейти на', 'Switch to') + (en ? ' ' + name(P[j]) : ' «' + name(P[j]) + '»');
    a.href = j < c ? D.up + '?from=' + (state.acct === 'trial' ? 'trial' : 'pro') + '#down' : up;
  }

  /* тарифы: подбор */
  var pk = $('#pk');
  if (pk) {
    var why = { mon: T('число мониторов', 'the number of monitors'), intv: T('частота проверок', 'the check frequency'), team: T('число коллег', 'the number of teammates'), reg: T('проверки из разных стран', 'checks from several countries'), weekly: T('еженедельный отчет', 'the weekly report'), csv: T('выгрузка в CSV', 'CSV export'), domain: T('свой домен статус-страницы', 'the custom status page domain'), brand: T('отчеты под вашим брендом', 'white-label reports'), sso: T('вход через SSO', 'SSO sign-in') };
    var int0 = function (el, lo, hi) { var n = Math.floor(Number(el.value)); return isFinite(n) ? Math.min(hi, Math.max(lo, n)) : lo; };
    var draw = function () {
      var need = { mon: int0(pk.elements.mon, 1, 1e6), intv: +pk.elements.intv.value, team: int0(pk.elements.team, 0, 1e5), flags: $$('.pk__f input:checked', pk).map(function (x) { return x.name; }) };
      var r = C.pickPlan(P, need), p = P[r.i], free = r.i === 0, ask = p.k === 'enterprise';
      $('#pkr-n').textContent = en ? name(p) : '«' + name(p) + '»';
      $('#pkr-p').textContent = money(p, year);
      $('#pkr-per').textContent = ask || free ? '' : year ? T('в год', 'a year') : T('в месяц', 'a month');
      var v = en ? p.usd : p.rub;
      $('#pkr-eq').textContent = free ? T('Без срока и без карты', 'No time limit, no card') : ask ? T('Посчитаем под ваши условия', 'We will quote for your needs') : year ? T('Это ', 'That is ') + (en ? '$' + (v[1] / 12).toFixed(2) : fmt(Math.round(v[1] / 12)) + '\u00a0₽') + T(' в месяц', ' a month') : T('За год ', 'Yearly: ') + money(p, true) + (need.mon <= 1e6 && p.mon !== '∞' && !en ? ', дешевле на 30%' : '');
      $('#pkr-w').textContent = r.why.length ? T('Тарифа ниже не хватит: ', 'A lower plan is not enough: ') + r.why.map(function (k) { return why[k]; }).join(', ') + '.' : T('Самый дешевый вариант, которого хватит.', 'The cheapest plan that is enough.');
      var L = [p.mon === '∞' ? T('Мониторы без ограничений', 'Unlimited monitors') : T('До ' + fmt(p.mon) + ' ' + plur(p.mon, 'монитора', 'мониторов', 'мониторов'), 'Up to ' + fmt(p.mon) + ' monitors'), T('Проверка раз в ' + p.intv + ' мин', 'A check every ' + p.intv + ' min'), T('Тревога через ' + C.alertTime(p.intv, 3).min + '-' + C.alertTime(p.intv, 3).max + ' мин после сбоя', 'An alert ' + C.alertTime(p.intv, 3).min + '-' + C.alertTime(p.intv, 3).max + ' min after an outage starts'), T('История ' + p.hist + ' дней', p.hist + '-day history')];
      $('#pkr-l').replaceChildren.apply($('#pkr-l'), L.map(function (t) { var li = document.createElement('li'); li.textContent = t; return li; }));
      buy($('#pkr-go'), p.k);
      $('#pkr-s').textContent = ask ? '' : state.acct === 'guest' ? free ? T('Нужна только почта', 'Only an email is needed') : T('Сначала 14 дней «Штурмана» бесплатно, карта не нужна', 'First 14 days of Navigator free, no card') : T('Полный возврат в течение 7 дней', 'Full refund within 7 days');
      $$('.plan[data-plan-k]').forEach(function (x) { x.classList.toggle('plan--fit', x.getAttribute('data-plan-k') === p.k); });
    };
    pk.addEventListener('input', draw); pk.addEventListener('change', draw); pk.addEventListener('submit', function (e) { e.preventDefault(); draw(); });
    subs.push(draw, function () {
      $$('[data-buy]').forEach(function (a) { buy(a, a.getAttribute('data-buy')); });
      $$('[data-now]').forEach(function (x) { var k = x.closest('.plan').getAttribute('data-plan-k'), on = state.acct === 'paid' && k === 'pro' || state.acct === 'free' && k === 'scout' || state.acct === 'trial' && k === 'pro'; x.hidden = !on; x.textContent = state.acct === 'trial' ? T('Пробный', 'Trial') : T('Ваш тариф', 'Your plan'); var pop = $('[data-pop]', x.closest('.plan')); if (pop) pop.hidden = on; });
    });
    var mx = $('#mx'), sel = $('#mx-sel');
    $('#mx-diff').addEventListener('change', function (e) { mx.classList.toggle('mx--diff', e.target.checked); });
    var col = function () { $$('[data-c]', mx).forEach(function (c) { var k = c.getAttribute('data-c'); c.classList.toggle('on', k === 'scout' || k === sel.value); }); };
    sel.addEventListener('change', col); col();
  }

  /* мониторинг */
  var mf = $('#mf');
  if (mf) {
    var u = $('#mf-u'), er = $('#mf-e');
    mf.addEventListener('submit', function (e) {
      e.preventDefault(); var h = C.host(u.value);
      er.textContent = h ? '' : er.getAttribute('data-msg'); if (h) u.removeAttribute('aria-invalid'); else { u.setAttribute('aria-invalid', 'true'); u.focus(); return; }
      $('#ol-host').textContent = h; $('#ol-r').hidden = false;
      if (matchMedia('(max-width:960px)').matches) $('.olf').scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
    });
    u.addEventListener('input', function () { er.textContent = ''; u.removeAttribute('aria-invalid'); });
    var sp = function () {
      var p = P[+$('#spd-p').value], n = +$('#spd-n').value, t = C.alertTime(p.intv, n);
      $('#spd-o').textContent = t.min + '-' + t.max + ' ' + plur(t.max, T('минуту', 'minute'), T('минуты', 'minutes'), 'минут');
      $('#spd-t').textContent = (n === 1 ? T('Быстро, но любая разовая помеха разбудит вас.', 'Fast, but any one-off glitch will wake you.') : n < 4 ? T('Одна помеха тревогу не вызовет.', 'One glitch will not trigger an alert.') : T('Ложных тревог почти не будет, но о сбое узнаете позже.', 'Almost no false alarms, but you learn about an outage later.')) + ' ' + T('Проверка раз в ' + p.intv + ' мин.', 'A check every ' + p.intv + ' min.');
    };
    $('#spd').addEventListener('change', sp); sp();
  }

  /* пример сообщения */
  $$('.p10m').forEach(function (m) { var bs = $$('[data-msg]', m); bs.forEach(function (b) { b.addEventListener('click', function () { bs.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); $$('[data-msgv]', m).forEach(function (x) { x.hidden = x.getAttribute('data-msgv') !== b.getAttribute('data-msg'); }); }); }); });

  /* каталог каналов */
  var ics = $('#ics');
  if (ics) {
    var iq = $('#iq'), g = 'all', gs = $$('.p10seg [data-g]');
    var flt = function (say) {
      var s = iq.value.trim().toLowerCase(), al = { 'телеграм': 'telegram', 'телега': 'telegram', 'слак': 'slack', 'почта': 'email', 'письмо': 'email', 'дискорд': 'discord', 'тимс': 'teams', 'вебхук': 'webhook', 'webhooks': 'webhook', 'джира': 'jira', 'пуш': 'push', 'гугл': 'google', 'victorops': 'splunk', 'битрикс24': 'bitrix24', 'б24': 'bitrix24' };
      Object.keys(al).forEach(function (k) { if (s.length > 2 && k.indexOf(s) === 0) s = al[k]; });
      var n = 0; $$('.ich', ics).forEach(function (c) { var ok = (g === 'all' || c.getAttribute('data-g') === g) && c.getAttribute('data-q').indexOf(s) > -1; c.hidden = !ok; if (ok) n++; });
      $('#ice').hidden = n > 0; if (say) $('#ic-n').textContent = $('#ic-n').getAttribute('data-t') + ' ' + n;
    };
    var setG = function (v) { g = v; gs.forEach(function (x) { x.setAttribute('aria-pressed', String(x.getAttribute('data-g') === v)); }); };
    gs.forEach(function (b) { b.addEventListener('click', function () { setG(b.getAttribute('data-g')); flt(true); }); });
    iq.addEventListener('input', function () { if (iq.value) setG('all'); flt(true); });
    iq.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); $('#cat').scrollIntoView({ block: 'start' }); } });
    $('#ic-x').addEventListener('click', function () { iq.value = ''; setG('all'); flt(true); iq.focus(); });
  }

  /* команда для бота */
  var tg = $('#tg');
  if (tg) {
    var te = $('#tg-e'), tb = $('#tg-b'), tm = $('#tg-m'), hint = tm.textContent;
    te.addEventListener('input', function () { var v = C.email(te.value); tb.disabled = !v; $('#tg-c').textContent = '/link ' + (v || 'you@shop.example'); tm.textContent = v ? tm.getAttribute('data-ok') : hint; te.removeAttribute('aria-invalid'); });
    te.addEventListener('blur', function () { if (te.value && !C.email(te.value)) { tm.textContent = tm.getAttribute('data-err'); te.setAttribute('aria-invalid', 'true'); } });
    tg.addEventListener('submit', function (e) { e.preventDefault(); if (!tb.disabled) tb.click(); });
    tb.addEventListener('click', function () { var t = $('#tg-c').textContent, ok = function () { tm.textContent = tm.getAttribute('data-done'); }; var sel = function () { var r = document.createRange(); r.selectNodeContents($('#tg-c')); var s = getSelection(); s.removeAllRanges(); s.addRange(r); try { if (document.execCommand('copy')) ok(); } catch (e) { /* останется выделенным */ } }; if (navigator.clipboard) navigator.clipboard.writeText(t).then(ok, sel); else sel(); });
  }
  var sl = $('#sl');
  if (sl) sl.addEventListener('submit', function (e) { e.preventDefault(); var r = C.slackUrl($('#sl-u').value), m = $('#sl-m'); m.textContent = m.getAttribute('data-' + r); m.className = 'chk__hint ' + (r === 'ok' ? 'is-ok' : 'is-bad'); });

  /* смена тарифа */
  var up = $('#up');
  if (up) {
    var to0 = q.get('to'), r0 = to0 && $('input[name=to][value="' + (/^[a-z]+$/.test(to0) ? to0 : 'pro') + '"]', up); if (r0) r0.checked = true;
    $$('[data-lim]', up).forEach(function (x) { var p = P[idx(x.getAttribute('data-lim'))]; x.textContent = T(fmt(p.mon) + ' мониторов, раз в ' + p.intv + ' мин', fmt(p.mon) + ' monitors, every ' + p.intv + ' min'); });
    var FROM = { free: ['scout', 0, false], trial: ['pro', 6, true], starter: ['starter', 18, false], pro: ['pro', 10, false] };
    var rowsD = [['mon', T('Мониторы', 'Monitors')], ['intv', T('Проверка раз в, мин', 'Check every, min')], ['regs', T('Регионы', 'Regions')], ['hist', T('История, дней', 'History, days')], ['team', T('Команда, включая вас', 'Team, including you')], ['api', T('Запросы к API в день', 'API requests a day')]];
    var cell = function (t, tag, cls) { var x = document.createElement(tag || 'td'); x.textContent = t; if (cls) x.className = cls; if (tag === 'th') x.scope = 'row'; return x; };
    var calc = function () {
      var f = FROM[state.from], a = P[idx(f[0])], b = P[idx($('input[name=to]:checked', up).value)], now = new Date(), lava = ($('input[name=pay]:checked', up) || {}).value === 'lava';
      var r = C.change({ from: a.k, to: b.k, rankFrom: idx(a.k), rankTo: idx(b.k), left: f[1], trial: f[2], bonus: 'pro', months: year ? 12 : 1, now: now }), down = r.kind === 'down';
      $('#up-now').textContent = name(a) + (f[2] ? T(', пробный', ', trial') : ''); $('#up-new').textContent = name(b);
      $('#up-rows').replaceChildren.apply($('#up-rows'), rowsD.map(function (d) { var tr = document.createElement('tr'), v = function (x) { return x === false ? T('нет', 'none') : fmt(x); }, ch = a[d[0]] !== b[d[0]]; tr.append(cell(d[1], 'th'), cell(v(a[d[0]])), cell(v(b[d[0]]), 'td', ch ? down ? 'dn10' : 'nw10' : '')); return tr; }));
      var dn = T(r.lost + ' ' + plur(r.lost, 'день', 'дня', 'дней'), r.lost + ' ' + plur(r.lost, 'day', 'days')), kp = T(r.keep + ' ' + plur(r.keep, 'день', 'дня', 'дней'), r.keep + ' ' + plur(r.keep, 'day', 'days'));
      var until = date(new Date(now.getFullYear(), now.getMonth(), now.getDate() + f[1]));
      var t = down && f[2] ? T('Во время пробного периода тариф ниже «Штурмана» выбрать нельзя. Дождитесь его конца: аккаунт сам перейдет на «Разведчик», и вы выберете любой тариф. Или напишите нам.', 'During the trial you cannot choose a plan below Navigator. Wait until it ends: the account moves to Scout by itself and you can pick any plan. Or write to us.') : down ? T('Понизить тариф самому пока нельзя. Напишите нам или дождитесь конца срока.', 'You cannot downgrade by yourself yet. Write to us or wait until the term ends.') : r.keep ? T('Оставшиеся ' + kp + ' сохранятся: они добавлены к новому сроку.', 'The remaining ' + kp + ' are kept and added to the new term.') : r.lost && f[2] ? T('Пробный период закончится сегодня: оставшиеся ' + dn + ' переносятся только на «Штурман».', 'The trial ends today: the remaining ' + dn + ' carry over only to Navigator.') : r.lost ? T('Оплаченные ' + dn + ' тарифа «' + name(a) + '» не перенесутся. Срок начнется с сегодняшнего дня. Выгоднее перейти ближе к ' + until, 'The ' + dn + ' left on ' + name(a) + ' will not carry over. The term starts today. It is cheaper to switch closer to ' + until + '.') : '';
      var box = $('#up-days'); box.textContent = t; box.hidden = !t; box.className = 'upd10 ' + (r.keep ? 'is-ok' : 'is-warn');
      $('.ups10', up.parentNode).hidden = down; $('#up-go').hidden = down; $('#up-ask').hidden = !down; $('.upo__n').hidden = down;
      $('#up-sum').textContent = down ? '' : money(b, year) + (lava ? ' + provider fee' : ''); $('#up-end').textContent = r.end ? date(r.end) : '';
      $('#up-next').textContent = down ? '' : lava ? date(r.end) : T('Не будет, это разовый платеж', 'None, this is a one-off payment');
      $('#up-go').textContent = r.kind === 'renew' ? T('Продлить за ', 'Renew for ') + money(b, year) : T('Оплатить ', 'Pay ') + money(b, year);
    };
    up.addEventListener('change', calc); subs.push(calc);
    var kp = $('#kp'), kn = $('#kp-n'), kc = function () { kn.textContent = kn.getAttribute('data-t') + ' ' + $$('input:checked', kp).length + T(' из ', ' of ') + $$('input', kp).length; }; kp.addEventListener('change', kc); kc();
  }
  setPer(year);
})();
