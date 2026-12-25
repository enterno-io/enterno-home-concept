/* Пятый пакет инструментов: рабочие блоки. Расчеты — в pack5-core.js. Все остается в браузере, запросов к серверу нет. */
(function () {
  'use strict';
  var P = window.P5;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var ru = document.documentElement.lang === 'ru';
  var val = function (n, r) { return $('input[name="' + n + '"]:checked', r).value; };
  var fill = function (s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return k in o ? o[k] : m; }); };
  var txt = function (el) { return JSON.parse(el.dataset.t); };
  var put = function (id, text, empty) { $('#' + id).textContent = text || empty; $('[data-copy="' + id + '"]').disabled = !text; Promise.resolve().then(function () { mirror(!!text); }); };
  var mirror = function () {}, unshow = function () {};  /* карточка результата на первом экране, см. ниже */
  var list = function (r, rows) {
    var ul = $('[data-l]', r); ul.textContent = '';
    rows.forEach(function (x) { var li = document.createElement('li'); li.textContent = x; ul.appendChild(li); });
  };
  var head = function (r, s) { $('[data-h]', r).textContent = s || ''; };
  var say = function (id, el, msg) { $('#' + id).textContent = msg || ''; if (el) el.setAttribute('aria-invalid', String(!!msg)); };
  var live = function (el, fn) { el.addEventListener('change', fn); el.addEventListener('input', fn); fn(); };
  var num = function (n, d) { return new Intl.NumberFormat(ru ? 'ru-RU' : 'en-GB', { maximumFractionDigits: d || 0 }).format(n); };
  var real = function (s) { s = String(s).trim().replace(',', '.').replace(/\s*%$/, ''); return /^\d+(\.\d+)?$/.test(s) ? +s : NaN; };
  var qs = new URLSearchParams(location.search);
  /* адрес для команды в кавычках: только http(s), разбирает браузер, поэтому кавычек и пробелов внутри не бывает */
  var link = function (s) {
    s = String(s).trim();
    try { var u = new URL(/^[a-z][a-z0-9+.-]*:\/\//i.test(s) ? s : 'https://' + s); return /^https?:$/.test(u.protocol) && /^[a-z0-9-]+(\.[a-z0-9-]+)+$/i.test(u.hostname) && !u.username && !/["'`$\\]/.test(u.href) ? u : null; } catch (er) { return null; /* не адрес */ }
  };

  /* первый экран: кнопка отдает ввод рабочему блоку, а ответ встает на место примера справа. Страница никуда не уходит */
  var own = $('form[data-own]'), card = $('[data-mine]');
  if (own) {
    var oi = $('#own-in'), oe = $('#chk-err'), kind = own.dataset.own, goal = $('#' + own.dataset.to), work = $('#more'), demo0 = card.previousElementSibling;
    var asked = false, quietly = false, on = false;  /* on: карточка с ответом пользователя открыта */
    var T0 = function (q) { var x = $(q, work); return x ? x.textContent : ''; };
    var lis = function () { return $$('[data-l] li', work).map(function (x) { return x.textContent; }); };
    var hide = function () { card.hidden = true; demo0.hidden = false; };
    unshow = function () { on = asked = false; hide(); };
    var fail = function (msg) { unshow(); oe.textContent = msg || oe.dataset.msg; oi.setAttribute('aria-invalid', 'true'); if (!quietly) oi.focus(); quietly = false; };
    var doc = function () { var x = txt($('[data-upx]')), p = real(goal.value); return fill(x.doc, { p: num(p, 5), d: 30, t: P.dur(P.budget(p, 2592000), x.u) }); };
    /* ответ карточки по видам: главное, пояснение, строки */
    var view = {
      place: function () { return { v: $('#pw-out'), s: [T0('[data-h]'), T0('[data-crack]')], r: lis() }; },
      pct: function () { return { v: P.dur(P.budget(real(goal.value), 2592000), txt($('[data-upx]')).u), s: [], r: $$('[data-tab] div', work).map(function (d) { return [d.firstChild.textContent, d.lastChild.textContent]; }), t: doc() }; },
      net: function () { var r = lis(); if (+$('#ip-n').value > 0) r.pop(); /* подбор маски под число устройств спрашивают ниже, здесь его не вводили */ return { v: T0('[data-big]'), s: [T0('[data-h]'), T0('[data-bt]')], r: r, t: goal.value.trim() + '\n' + T0('[data-h]') + '\n' + r.join('\n') }; },
      cron: function () { var r = lis(), z = $('#cr-z'), tz = z.options[z.selectedIndex].text; return { v: T0('[data-big]'), s: [T0('[data-h]'), tz], r: r, t: goal.value.trim() + '\n' + T0('[data-big]') + '\n' + tz + '\n' + r.join('\n') }; },
      file: function () { return { v: T0('[data-h]'), s: [], r: lis() }; }
    }[kind];
    mirror = function (good) {
      if (kind === 'place' && !asked) oi.value = val('pwp', work);
      if (!asked && !on) return;
      /* ответ есть, даже если ниже не сложилась выгрузка (путь к скрипту, правило для /0) */
      if (kind !== 'place' && kind !== 'file') good = !!T0('[data-big]');
      if (!good) { hide(); if (asked) fail($$('.chk__err', work).map(function (x) { return x.textContent; }).filter(Boolean)[0]); return; }
      if (!asked && kind !== 'place' && kind !== 'file') { oi.value = goal.value; }
      on = true;
      var o = view(), v = $('#own-v'), ul = $('[data-rows]', card);
      oe.textContent = ''; oi.removeAttribute('aria-invalid');
      v.textContent = '';
      if (o.v.nodeType) $$('*', o.v).length ? $$('*', o.v).forEach(function (x) { v.appendChild(x.cloneNode(true)); }) : v.textContent = o.v.textContent; else v.textContent = o.v;
      v.classList.toggle('is-text', v.textContent.length > 140); if (v.classList.contains('is-text')) v.tabIndex = 0; else v.removeAttribute('tabindex');  /* длинный текст прокручивают и с клавиатуры */
      $('#own-s').textContent = o.s.filter(Boolean).join('. ');
      ul.textContent = '';
      o.r.slice(0, kind === 'file' ? 10 : 6).forEach(function (x) {
        var li = document.createElement('li'), k = kind === 'net' ? x.split(/: (.*)/) : x;
        if (Array.isArray(k) && k.length > 1) { var a = document.createElement('span'), b = document.createElement('b'); a.textContent = k[0]; b.textContent = k[1]; li.appendChild(a); li.appendChild(b); } else li.textContent = x;
        ul.appendChild(li);
      });
      $('#own-t').textContent = o.t || '';
      $('[data-in]', card).textContent = kind === 'place' ? $('option[value="' + val('pwp', work) + '"]', oi).textContent : kind === 'file' ? T0('[data-name]') : kind === 'pct' ? 'SLA ' + goal.value.trim().replace(/\s*%$/, '') + '%' : goal.value.trim();
      if (kind === 'place') { var rules = val('pwp', work) === 'site', hh = $('#own-h'); hh.textContent = rules ? hh.dataset.rules : hh.dataset.pw; again.hidden = rules; }
      card.hidden = false; demo0.hidden = true;
      if (!asked) return;
      asked = false;
      if (quietly) { quietly = false; return; }
      $('#own-h').focus({ preventScroll: true });
      var top = card.getBoundingClientRect().top;
      if (top < 0 || top > innerHeight * .4) card.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    };
    var give = function () {
      if (kind === 'file' ? !oi.files.length : !oi.value.trim()) { fail(); return; }
      var land = $('.stw [data-view="landing"]');
      if (land && document.body.dataset.view !== 'landing') { var keep = oi.value; land.click(); if (kind !== 'file') oi.value = keep; }
      asked = true;
      if (kind === 'file') { goal.dispatchEvent(new CustomEvent('p5file', { detail: oi.files[0] })); return; }
      if (kind === 'place') { var r = $('input[name="pwp"][value="' + oi.value + '"]'); if (r.checked) $('[data-new]', work).click(); else { r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); } return; }
      goal.value = oi.value.trim(); goal.dispatchEvent(new Event('input', { bubbles: true }));
    };
    own.addEventListener('submit', function (ev) { ev.preventDefault(); quietly = false; give(); });
    oi.addEventListener('input', function () { oi.removeAttribute('aria-invalid'); oe.textContent = ''; });
    /* пример из подсказки сразу дает ответ */
    $$('[data-ex]', own).forEach(function (b) { b.addEventListener('click', function () { oi.value = b.dataset.ex; quietly = false; give(); }); });
    var again = $('[data-again-own]', card), dlo = $('[data-dl-own]', card);
    if (again) again.addEventListener('click', function () { $('[data-new]', work).click(); });
    if (dlo) dlo.addEventListener('click', function () { $('[data-dl]', work).click(); });
    /* ссылка на готовый расчет: ?q= */
    if (qs.get('q') && kind !== 'file' && kind !== 'place') { oi.value = qs.get('q').slice(0, 200); setTimeout(function () { quietly = true; give(); }, 0); }
  }
  var big = function (r, v, sub) { $('[data-big]', r).textContent = v || ''; var x = $('[data-sub]', r); if (x) x.textContent = sub || ''; };

  /* Доступность: уложились ли в обещание */
  var up = $('[data-upx]');
  if (up) {
    var ut = txt(up), ui = $('#up-p'), ul = $('#up-l'), uc = $('#up-c');
    /* «12», «1:05» (часы:минуты) → минуты */
    var mins = function (s) { var m = /^(\d{1,4}):([0-5]\d)$/.exec(s); return m ? +m[1] * 60 + +m[2] : real(s); };
    live(up, function () {
      var p = real(ui.value), okP = p >= 0 && p <= 100, d = +val('upd', up), D = ut.u;
      var ls = ul.value.split(/\n/).map(function (x) { return x.trim(); }).filter(Boolean).map(mins), okL = ls.every(function (x) { return x >= 0; });
      var ch = uc.value.trim().split(/[\s;]+/).filter(Boolean).map(real), okC = ch.every(function (x) { return x >= 0 && x <= 100; });
      say('up-e', null, !okP ? ut.badp : !okL ? ut.badl : !okC ? ut.badc : '');
      ui.setAttribute('aria-invalid', String(!okP)); ul.setAttribute('aria-invalid', String(!okL)); uc.setAttribute('aria-invalid', String(!okC));
      var tab = $('[data-tab]', up); tab.textContent = '';
      if (okP) ut.per.forEach(function (n, i) { var w = document.createElement('div'), a = document.createElement('dt'), b = document.createElement('dd'); a.textContent = n; b.textContent = P.dur(P.budget(p, [1, 7, 30, 90, 365][i] * 86400), D); w.appendChild(a); w.appendChild(b); tab.appendChild(w); });
      big(up, okP ? P.dur(P.budget(p, d * 86400), D) : '', okP ? fill(ut.big, { d: d }) : '');
      if (!okP || !okL || !okC) { head(up); list(up, []); put('up-out', '', ut.fix); return; }
      var all = d * 86400, lim = P.budget(p, all), used = ls.reduce(function (a, x) { return a + x * 60; }, 0), left = lim - used, fact = Math.max(0, 100 - used / all * 100);
      if (used > all) { say('up-e', ul, ut.much); head(up); list(up, []); put('up-out', '', ut.fix); return; }
      head(up, !ls.length ? ut.none : left >= 0 ? fill(ut.ok, { t: P.dur(left, D) }) : fill(ut.no, { t: P.dur(-left, D) }));
      var f = Math.floor(fact * 1000 + 1e-6) / 1000;  /* вниз: 99,8996 не должно выглядеть как 99,9 */
      var rows = ls.length ? [fill(ut.lim, { t: P.dur(lim, D) }), fill(ut.used, { t: P.dur(used, D), f: num(f, 3) })] : [];
      if (ch.length > 1) { var c = Math.floor(P.chain(ch) * 1000 + 1e-6) / 1000; rows.push(fill(ut.chain, { p: num(c, 3), t: P.dur(P.budget(P.chain(ch), all), D) })); if (P.chain(ch) < p) rows.push(ut.weak); }
      list(up, rows);
      put('up-out', fill(ut.doc, { p: num(p, 5), d: d, t: P.dur(lim, D) }));
    });
  }

  /* Пароли */
  var pw = $('[data-pwx]');
  if (pw) {
    var pt = txt(pw), pn = $('#pw-n'), pr0 = $('[data-r]', pw), sym = $('[data-sym]', pw), out0 = $('#pw-out');
    var rnd = function (n) { return crypto.getRandomValues(new Uint8Array(n)); };
    var grp = function (s) { return s.match(/.{1,5}/g).join('-'); };
    /* вид: длина сразу, от, до, подпись, ошибка */
    var K = { mgr: [24, 15, 128, 'len', 'bad'], phr: [6, 6, 12, 'lenw', 'badp'], hand: [20, 15, 128, 'len', 'bad'], wifi: [20, 15, 52, 'len', 'badw'], srv: [32, 16, 64, 'lenb', 'bads'] };
    var quiet = 0, plural = new Intl.PluralRules(ru ? 'ru' : 'en');
    /* цифры и знаки другим цветом: так пароль легче прочитать и сверить */
    var paint = function (s) {
      out0.textContent = '';
      (s.match(/[A-Za-z]+|\d+|[^A-Za-z\d]+/g) || []).forEach(function (x) { var i = document.createElement('span'); i.textContent = x; if (/\d/.test(x)) i.className = 'pwo--d'; else if (!/[A-Za-z]/.test(x)) i.className = 'pwo--s'; out0.appendChild(i); });
    };
    /* среднее время подбора при 10^12 попыток в секунду, лет */
    var crack = function (b) { var y = Math.pow(2, b - 1) / 1e12 / 31557600; return fill(pt.crack, { t: y > 1.38e10 ? pt.ever : fill(pt.yr, { n: y < 1e6 ? num(Math.round(y / 100) * 100) : new Intl.NumberFormat(ru ? 'ru-RU' : 'en-GB', { notation: 'compact', compactDisplay: 'long', maximumFractionDigits: 0 }).format(y) }) }); };
    var make = function () {
      var k = val('pwp', pw), site = k === 'site', c = K[k], n = +pn.value;
      $('.pwl', pw).hidden = site; $('[data-new]', pw).hidden = site; sym.closest('.tk').hidden = k !== 'mgr'; out0.classList.toggle('is-text', site);
      list(pw, pt.tip[k]);
      if (site) { say('pw-e', pn, ''); head(pw, pt.siteh); $('[data-crack]', pw).textContent = ''; $('.pwm', pw).hidden = true; put('pw-out', pt.site); return; }
      $('.pwm', pw).hidden = false;
      if (!/^\d{1,3}$/.test(pn.value.trim()) || n < c[1] || n > c[2]) { say('pw-e', pn, pt[c[4]]); head(pw); $('[data-crack]', pw).textContent = ''; $('.pwm', pw).dataset.lvl = 0; put('pw-out', '', pt.fix); return; }
      say('pw-e', pn, '');
      var b, s, W = window.P5W;
      if (k === 'srv') { s = btoa(String.fromCharCode.apply(null, rnd(n))); b = n * 8; }
      else if (k === 'phr') { s = P.words(n, W, rnd).join('-'); b = P.bits(n, W.length); }
      else if (k === 'mgr') { var set0 = sym.checked ? P.SETS.full : P.SETS.full.slice(0, 62); s = P.pick(n, set0, rnd); b = P.bits(n, set0.length); }
      else { s = grp(P.pick(n, P.SETS.hand, rnd)); b = P.bits(n, P.SETS.hand.length); }
      var lv = b < 80 ? 2 : b < 112 ? 3 : 4;
      $('.pwm', pw).dataset.lvl = lv;
      head(pw, pt.lvl[lv - 2] + ': ' + num(b) + ' ' + pt.bit[plural.select(b)]); $('[data-crack]', pw).textContent = crack(b);
      put('pw-out', s); if (k !== 'srv') paint(s);
      clearTimeout(quiet); quiet = setTimeout(function () { $('[data-say]', pw).textContent = pt.made + '. ' + $('[data-h]', pw).textContent; }, 700);
    };
    var kind0 = function () {
      var c = K[val('pwp', pw)]; if (!c) return;
      pn.value = c[0]; pr0.min = c[1]; pr0.max = c[2]; pr0.value = c[0];
      $('label[for="pw-n"]').textContent = pt[c[3]]; $('#pw-nl').textContent = pt[c[3]];
    };
    pw.addEventListener('input', function (ev) {
      if (ev.target === pn) { pr0.value = pn.value; make(); } else if (ev.target === pr0) { pn.value = pr0.value; make(); }
    });
    pw.addEventListener('change', function (ev) { if (ev.target.name === 'pwp') { kind0(); make(); } else if (ev.target === sym) make(); });
    $('[data-new]', pw).addEventListener('click', make);
    kind0(); make();
  }

  /* HTTP/2 и HTTP/3: настройка под свою версию */
  var pr = $('[data-prx]');
  if (pr) {
    var rt = txt(pr), rd = $('#pr-d');
    live(pr, function () {
      var u = link(rd.value), s = val('prs', pr), h3 = $('[data-h3]', pr), d = u && u.hostname;
      h3.disabled = s !== 'new'; h3.closest('.tk').classList.toggle('is-off', h3.disabled);
      say('pr-e', rd, u ? '' : rt.bad);
      list(pr, rt.next[s].concat(s === 'new' && h3.checked ? rt.next.h3 : [])); head(pr, rt.why[s]);
      if (!u) { put('pr-out', '', rt.bad); return; }
      var cert = '    ssl_certificate     /etc/letsencrypt/live/' + d + '/fullchain.pem;\n    ssl_certificate_key /etc/letsencrypt/live/' + d + '/privkey.pem;\n', o;
      if (s === 'new') o = 'server {\n    listen 443 ssl;\n    listen [::]:443 ssl;\n    http2 on;\n' + (h3.checked ? '\n    # ' + rt.quic + '\n    listen 443 quic reuseport;\n    listen [::]:443 quic reuseport;\n    add_header Alt-Svc \'h3=":443"; ma=86400\' always;\n' : '') + '\n    server_name ' + d + ';\n' + cert + '    ssl_protocols TLSv1.2 TLSv1.3;\n\n    # ' + rt.rest + '\n}';
      else if (s === 'old') o = 'server {\n    listen 443 ssl http2;\n    listen [::]:443 ssl http2;\n\n    server_name ' + d + ';\n' + cert + '    ssl_protocols TLSv1.2 TLSv1.3;\n\n    # ' + rt.rest + '\n}';
      else o = '# ' + rt.mods + '\na2enmod http2\n\n# ' + rt.vh + '\nProtocols h2 http/1.1\n\n# ' + rt.app + '\napachectl configtest && systemctl reload apache2';
      put('pr-out', o);
    });
  }

  /* Сети */
  var ip = $('[data-ipx]');
  if (ip) {
    var it = txt(ip), iq = $('#ip-q'), id = $('#ip-n');
    live(ip, function () {
      var r = P.net(iq.value), n = id.value.trim(), okN = !n || /^\d{1,8}$/.test(n) && +n > 0;
      say('ip-e', iq, r.err ? it.err[r.err] : ''); id.setAttribute('aria-invalid', String(!okN));
      if (!r.err && !okN) $('#ip-e').textContent = it.badn;
      var bi = $('[data-bits]', ip), bt = $('[data-bt]', ip); bi.hidden = !!r.err || r.v !== 4; bt.textContent = '';
      if (r.err) { big(ip); head(ip); list(ip, []); put('ip-out', '', it.err[r.err]); return; }
      var net = r.net + '/' + r.p, sz = function (x) { return x > BigInt(1e9) ? '2^' + (x.toString(2).length - 1) : num(Number(x)); }, rows = [it.net + ': ' + net];
      if (r.v === 4) {
        $$('i', bi).forEach(function (x, i) { x.className = i < r.p ? 'is-net' : ''; });
        bt.textContent = fill(it.bits, { n: r.p, h: 32 - r.p });
        big(ip, num(r.hosts) + ' ' + it.dev);
        rows.push(it.mask + ': ' + r.mask + ', ' + it.wild + ': ' + r.wild, it.range + ': ' + (r.first === r.end ? r.first : r.first + ' – ' + r.end), it.hosts + ': ' + num(r.hosts), r.p === 32 ? it.one : r.p === 31 ? it.p2p : it.bc + ': ' + r.bcast);
      } else {
        big(ip, r.subs === null ? net : sz(r.subs) + ' ' + it.sub);
        rows.push(it.range + ': ' + r.net + ' – ' + r.last, r.subs === null ? it.sub64 : it.subs + ': ' + sz(r.subs));
        if (r.p === 127) rows.push(it.p127);
      }
      if (n && okN) { var f = P.fit(+n); rows.push(f < 0 ? it.nofit : fill(it.fit, { n: num(+n), p: f, h: num(Math.pow(2, 32 - f) - 2) })); }
      head(ip, it.kind[r.kind]); list(ip, rows);
      var o = val('ipo', ip);
      if (o !== 'txt' && r.p === 0) { put('ip-out', '', it.all); return; }
      put('ip-out', o === 'nginx' ? '# ' + it.ng + '\nlocation ^~ /admin/ {\n    allow ' + net + ';\n    deny all;\n\n    # ' + it.ngr + '\n    location ~ \\.php$ {\n        include fastcgi_params;\n        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;\n        fastcgi_pass unix:/run/php/php8.3-fpm.sock;\n    }\n}' : o === 'ufw' ? '# ' + it.uf + '\nufw allow from ' + net + ' to any port 5432 proto tcp\nufw status numbered' : it.kind[r.kind] + '\n' + rows.join('\n'));
    });
  }

  /* Микроразметка */
  var sc = $('[data-scx]');
  if (sc) {
    var st = txt(sc), sv = $('#sc-v');
    live(sc, function () {
      var r = P.schema(sv.value);
      say('sc-e', sv, r.err ? st.err[r.err] + (r.msg ? ' ' + r.msg.slice(0, 160) : '') : '');
      if (r.err) { head(sc); list(sc, []); put('sc-out', '', st.err[r.err]); return; }
      var rows = [], fix = [];
      if (!r.ctx) { rows.push(st.ctx); fix.push(st.ctx); }
      r.items.forEach(function (x) {
        var n = x.type || st.notype;
        if (!x.type) { rows.push(st.notype); fix.push(st.notype); return; }
        rows.push(n + ': ' + (!x.key ? st.unk : x.no.length ? st.miss + ' ' + x.no.join(', ') : st.fine) + '. ' + (x.key ? st.show[x.key] : ''));
        if (x.no.length) fix.push(n + ': ' + st.add + ' ' + x.no.join(', '));
      });
      head(sc, fix.length ? fill(st.bad, { n: fix.length }) : st.good); list(sc, rows);
      put('sc-out', fix.length ? st.task + '\n\n' + fix.map(function (x, i) { return (i + 1) + '. ' + x; }).join('\n') + '\n\n' + st.honest + '\n' + st.verify : st.none);
    });
  }

  /* Задержка API: команда и разбор замеров */
  var al = $('[data-alx]');
  if (al) {
    var at = txt(al), au = $('#al-u'), an = $('#al-n'), av = $('#al-v');
    live(al, function () {
      var u = link(au.value), n = an.value.trim(), okN = /^\d{1,3}$/.test(n) && +n >= 5 && +n <= 100, tok = $('[data-tok]', al).checked;
      say('al-e', au, u ? '' : at.bad); an.setAttribute('aria-invalid', String(!okN)); if (u && !okN) $('#al-e').textContent = at.badn;
      put('al-out', u && okN && (tok ? '# ' + at.tok + '\nread -rs TOKEN\n\n' : '') + 'for i in $(seq 1 ' + (+n) + '); do\n  curl -sS --globoff -o /dev/null --max-time 15 \\\n' + (tok ? '    -H "Authorization: Bearer $TOKEN" \\\n' : '') + "    -w '%{http_code} %{time_namelookup} %{time_connect} %{time_appconnect} %{time_starttransfer} %{time_total}\\n' \\\n    \"" + u.href + '"\n  sleep 1\ndone', at.bad);
      var r = P.curl(av.value), k = r.rows;
      say('al-e2', av, r.bad ? fill(at.skip, { n: r.bad }) : '');
      if (k.length < 3) { head(al, at.few); list(al, []); return; }
      var ms = function (f) { return Math.round(P.median(k.map(function (x) { return x[f]; }))); }, ph = ['dns', 'tcp', 'tls', 'srv', 'body'], m = {}, tot = k.map(function (x) { return x.total; });
      ph.forEach(function (f) { m[f] = ms(f); });
      var top = ph.slice().sort(function (a, b) { return m[b] - m[a]; })[0], sum = Math.round(P.median(tot)), worst = Math.round(Math.max.apply(null, tot)), er = k.filter(function (x) { return x.code >= 400; }).length;
      head(al, fill(at.top[top], { a: m[top], b: sum }));
      list(al, [fill(at.med, { n: k.length, m: sum, w: worst }), ph.map(function (f) { return at.ph[f] + ' ' + m[f]; }).join(', ') + ' ' + at.ms].concat(worst > sum * 2 ? at.tail : [], er ? fill(at.code, { n: er }) : [], k.length < 20 ? at.p95 : fill(at.q95, { v: Math.round(P.quant(tot, .95)) })));
    });
  }

  /* Cron */
  var cr = $('[data-crx]');
  if (cr) {
    var ct = txt(cr), ce = $('#cr-e'), cz = $('#cr-z'), cc = $('#cr-c');
    var day = new Intl.DateTimeFormat(ru ? 'ru-RU' : 'en-GB', { timeZone: 'UTC', weekday: 'short', day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' });
    live(cr, function () {
      var o = P.cron(ce.value), tz = cz.value, w = val('crw', cr), cmd = cc.value.trim(), okC = /^\/[\w.\/-]+$/.test(cmd);
      cc.closest('.tin').hidden = w === 'quartz';
      var msg = o.err ? o.err === 'field' ? fill(ct.err.field, { f: ct.f[o.at] }) : ct.err[o.err] : w !== 'quartz' && !okC ? ct.badc : '';
      say('cr-e2', o.err ? ce : null, msg); ce.setAttribute('aria-invalid', String(!!o.err)); cc.setAttribute('aria-invalid', String(!okC));
      if (!o.err && w === 'k8s') o = P.k8s(o);
      $$('#cr-fs li').forEach(function (x, i) { x.classList.toggle('is-bad', o.err === 'field' && o.at === i); });
      if (o.err) { big(cr); head(cr); list(cr, []); put('cr-out', '', msg); return; }
      /* systemd всегда требует оба условия, остальные — по правилу cron; в выдаче Quartz и systemd «или» уже разложено на два расписания */
      var runs = P.next(o, tz, Date.now(), 5);
      list(cr, runs.length ? runs.map(function (x) { return day.format(x.w); }) : [ct.never]);
      big(cr, P.say(o, ct.say));
      head(cr, !runs.length ? ct.never : o.or ? ct.or : o.both ? ct.and : ct.ok);
      if (msg) { put('cr-out', '', msg); return; }
      var name = cmd.split('/').pop().replace(/\.[a-z]+$/, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'job', out;
      if (w === 'cron') out = '# ' + ct.tz + ' ' + tz + '\n' + o.src + ' flock -n /tmp/' + name + '.lock ' + cmd + ' >> /var/log/' + name + '.log 2>&1';
      else if (w === 'systemd') out = '# /etc/systemd/system/' + name + '.service\n[Service]\nType=oneshot\nExecStart=' + cmd + '\n\n# /etc/systemd/system/' + name + '.timer\n[Timer]\n' + P.systemd(o, tz).map(function (x) { return 'OnCalendar=' + x; }).join('\n') + '\nPersistent=true\n\n[Install]\nWantedBy=timers.target\n\n# ' + ct.on + '\nsystemctl daemon-reload && systemctl enable --now ' + name + '.timer';
      else if (w === 'k8s') out = 'apiVersion: batch/v1\nkind: CronJob\nmetadata:\n  name: ' + name + '\nspec:\n  schedule: "' + o.src + '"\n  timeZone: "' + (tz === 'UTC' ? 'Etc/UTC' : tz) + '"\n  concurrencyPolicy: Forbid\n  startingDeadlineSeconds: 300\n  jobTemplate:\n    spec:\n      template:\n        spec:\n          restartPolicy: Never\n          containers:\n            - name: ' + name + '\n              image: registry.example.com/' + name + ':1.0\n              command: ["' + cmd + '"]';
      else { var q = P.quartz(o); out = q ? '# ' + ct.tz + ' ' + tz + '\n' + q.join('\n') : ''; }
      put('cr-out', out, ct.noq);
    });
  }

  /* HAR */
  var hr = $('[data-hrx]');
  if (hr) {
    var ht = txt(hr), hf = $('#hr-f'), hd = $('[data-dl]', hr), hs = $('[data-sample]', hr), clean = null, fname = '', turn = 0;
    var kb = function (n) { return n < 1048576 ? num(n / 1024) + ' ' + ht.kb : num(n / 1048576, 1) + ' ' + ht.mb; };
    var show = function (text, name) {
      var r;
      try { r = P.har(text); } catch (er) { r = { err: 'har' }; /* запись не по правилам HAR */ }
      clean = r.err ? null : r.clean; fname = name; hd.disabled = !clean;
      say('hr-e', hf, r.err ? ht.err[r.err] : ''); $('[data-name]', hr).textContent = name;
      if (r.err) { head(hr); list(hr, []); put('hr-out', '', ht.err[r.err]); return; }
      var f = r.found, got = Object.keys(f).filter(function (k) { return f[k]; }).map(function (k) { return ht.found[k] + ': ' + num(f[k]); });
      head(hr, got.length ? ht.danger : ht.safe);
      var rows = [fill(ht.sum, { n: num(r.n), h: r.host || '—', s: r.size < 0 ? ht.nosize : kb(r.size) }) + (r.part && r.size >= 0 ? ' ' + ht.part : ''), fill(ht.slow, { u: r.slow.url, t: num(r.slow.ms) }) + ' ' + ht.top[r.slow.top]];
      if (r.bad.length) rows.push(fill(ht.bad, { n: r.bad.length }) + ' ' + r.bad.slice(0, 3).map(function (x) { return (x.status || ht.stop) + ' ' + x.url; }).join('; '));
      if (r.ext.length) rows.push(fill(ht.ext, { n: num(r.extN), h: r.ext.slice(0, 3).join(', ') }));
      list(hr, got.concat(rows));
      put('hr-out', ht.mail + '\n\n' + rows.map(function (x) { return '- ' + x; }).join('\n') + '\n\n' + ht.att);
    };
    var read = function (file) {
      if (!file) return;
      var me = ++turn;
      if (file.size > 52428800) { say('hr-e', hf, ht.err.big); clean = null; hd.disabled = true; $('[data-name]', hr).textContent = file.name; head(hr); list(hr, []); put('hr-out', '', ht.err.big); return; }
      file.text().then(function (t) { if (me === turn) show(t, file.name); }, function () { if (me === turn) { clean = null; hd.disabled = true; say('hr-e', hf, ht.err.read); put('hr-out', '', ht.err.read); } });
    };
    hf.addEventListener('click', function () { hf.value = ''; });  /* тот же файл можно выбрать повторно */
    hf.addEventListener('change', function () { read(hf.files[0]); });
    hf.addEventListener('p5file', function (ev) { read(ev.detail); });
    var dz = $('[data-drop]', hr);
    /* файл принимаем в любом месте страницы: промах мимо рамки не должен уводить на другую страницу */
    var files = function (ev) { return ev.dataTransfer && Array.prototype.indexOf.call(ev.dataTransfer.types, 'Files') >= 0; };
    document.addEventListener('dragover', function (ev) { if (files(ev)) { ev.preventDefault(); dz.classList.add('is-over'); } });
    document.addEventListener('dragleave', function (ev) { if (!ev.relatedTarget) dz.classList.remove('is-over'); });
    document.addEventListener('drop', function (ev) { if (!files(ev)) return; ev.preventDefault(); dz.classList.remove('is-over'); hf.value = ''; read(ev.dataTransfer.files[0]); });
    var demo = function () { turn++; unshow(); hf.value = ''; show(JSON.stringify(ht.sample), ht.sname); };
    hs.addEventListener('click', demo);
    hd.addEventListener('click', function () {
      if (!clean) return;
      var a = document.createElement('a'), u = URL.createObjectURL(new Blob([JSON.stringify(clean, null, 2)], { type: 'application/json' }));
      a.href = u; a.download = fname.replace(/\.har$/i, '') + '-clean.har'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 1000);
    });
    demo();
  }
})();
