/* Концепты инструментов: калькуляторы, готовые тексты, календарь, выбор случая, каталог. Запросов к серверу нет. */
(function () {
  'use strict';
  var ru = document.documentElement.lang === 'ru';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var fill = function (s, k, v) { return s.split('{' + k + '}').join(v); };
  var dec = function (n) { n = String(Math.round(n * 10) / 10); return ru ? n.replace('.', ',') : n; };
  /* ввод → имя домена (кириллица уходит в punycode) или пустая строка */
  var domain = function (v) {
    v = String(v || '').trim().replace(/^[a-z]+:\/\//i, '').split(/[\/?#]/)[0];
    if (!/^[^\s@:]+\.[^\s@:]{2,}$/.test(v)) return null;
    try {
      var h = new URL('https://' + v).hostname.replace(/\.$/, '');
      return h.length <= 253 && /^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+(xn--[a-z0-9-]+|[a-z]{2,})$/.test(h) ? { host: h, text: v.toLowerCase().replace(/\.$/, '') } : null;
    } catch (er) { return null; /* не адрес */ }
  };
  /* справочник, возможности и границы на телефоне свернуты; переход по ссылке раздел раскрывает */
  if (matchMedia('(max-width:600px)').matches) {
    var folds = ['guide', 'caps', 'limits'].map(function (id) { return document.getElementById(id); }).filter(Boolean);
    var flip = function (sec, on) { sec.classList.toggle('fold--shut', !on); sec.querySelector('.fold__b').setAttribute('aria-expanded', String(on)); };
    folds.forEach(function (sec) {
      var h = sec.querySelector('h2'), b = document.createElement('button');
      b.type = 'button'; b.className = 'fold__b';
      while (h.firstChild) b.appendChild(h.firstChild);
      h.appendChild(b);
      b.addEventListener('click', function () { flip(sec, sec.classList.contains('fold--shut')); });
      flip(sec, false);
    });
    var reveal = function (hash) {
      var el = hash.length > 1 && document.getElementById(hash.slice(1));
      folds.forEach(function (sec) { if (el && sec.contains(el)) flip(sec, true); });
    };
    document.addEventListener('click', function (ev) { var a = ev.target.closest('a[href^="#"]'); if (a) reveal(a.getAttribute('href')); }, true);
    window.addEventListener('hashchange', function () { reveal(location.hash); });
    reveal(location.hash);
  }

  var qs = new URLSearchParams(location.search);
  var param = domain(qs.get('url') || qs.get('domain') || qs.get('q') || qs.get('host'));
  /* готовый текст: пока ничего не выбрано, вместо него подсказка, а кнопка копирования выключена */
  var put = function (id, text, empty) {
    $('#' + id).textContent = text || empty;
    $('[data-copy="' + id + '"]').disabled = !text;
  };

  var plural = function (n, f) {
    if (!ru) return n + ' ' + f + (n === 1 ? '' : 's');
    var d = n % 10, h = n % 100;
    return n + ' ' + f[d === 1 && h !== 11 ? 0 : d > 1 && d < 5 && (h < 12 || h > 14) ? 1 : 2];
  };

  /* домен в ссылке на инструмент: страницы продукта читают разные параметры, часть домен не принимает */
  var ARG = { 'uptime-calc': '', 'password-generator': '', 'cron-tester': '', 'ip-calc': '', traceroute: 'host', propagation: 'domain', 'email-check': 'domain', 'broken-links': '', 'ai-visibility': 'domain', malware: 'q', 'subdomain-enum': 'q', carbon: 'q', batch: '', heartbeat: '', 'compliance-152': '', accessibility: '', 'attack-surface': '', dkim: '', har: '', 'seo-guard': '', 'brand-protect': '', 'reverse-ip': 'ip', asn: 'q', abuse: 'domain', 'ttl-calc': 'domain', 'compare-sites': 'a', 'http-compare': 'urlA', php2shell: '', nginx2root: '', 'llms-txt': '', 'downtime-calc': '', formatter: '' };
  var take = function (a, h) {
    var u = new URL(a.href), k = u.pathname.replace(/\.html$/, '').replace(/-en$/, '').split('/').pop();
    k = k in ARG ? ARG[k] : 'url';
    if (!k) return;
    if (h) u.searchParams.set(k, h); else u.searchParams.delete(k);
    a.href = u.toString();
  };

  /* экран результата: тексты о проверенном сайте, ссылки «что дальше» несут домен */
  var host = ru ? 'example.ru' : 'example.com', swaps = $$('[data-res]'), next = $$('#related a');
  if (swaps.length) {
    swaps.forEach(function (el) { el.dataset.was = el.textContent; });
    var view = function () {
      var on = document.body.getAttribute('data-view') === 'result';
      swaps.forEach(function (el) { el.textContent = on ? el.dataset.res : el.dataset.was; });
      next.forEach(function (a) { take(a, on && host); });
    };
    new MutationObserver(view).observe(document.body, { attributes: true, attributeFilter: ['data-view'] });
    view();
  }

  /* домен из каталога: /dns.html?url=example.ru */
  var chk = $('#chk-url');
  if (chk && param && document.body.getAttribute('data-view') === 'landing') {
    chk.value = chk.form.hasAttribute('data-raw') ? (qs.get('url') || param.text) : param.text;
    chk.dispatchEvent(new Event('input', { bubbles: true }));
  }

  /* Health Score: сырой балл из 120 → 0–100 → буква (src/health-score.php) */
  var c = $('[data-calc]');
  if (c) {
    var boxes = $$('input[type="checkbox"]', c), tile = $('[data-tile]', c);
    var br = $('[data-brief]');
    var score = function (p) { return Math.round(p / +c.getAttribute('data-max') * 100); };
    var task = function (n) {
      var on = boxes.filter(function (b) { return b.checked; }), part = function (w) {
        var ls = on.filter(function (b) { return b.dataset.w === w; }).map(function (b, i) { return (i + 1) + '. ' + b.dataset.n + ' (+' + b.value + ')'; });
        return ls.length ? '\n\n' + br.getAttribute('data-' + w) + ':\n' + ls.join('\n') : '';
      };
      put('hs-task', on.length && fill(fill(br.dataset.top, 'a', score(+c.getAttribute('data-base'))), 'b', n) + part('a') + part('d'), br.dataset.empty);
    };
    var calc = function () {
      var p = +c.getAttribute('data-base');
      boxes.forEach(function (b) { if (b.checked) p += +b.value; });
      var n = score(p), STEP = [[95, 'A+'], [85, 'A'], [70, 'B'], [50, 'C'], [30, 'D'], [0, 'F']];
      var at = STEP.filter(function (x) { return n >= x[0]; })[0], up = STEP[STEP.indexOf(at) - 1], g = at[1], gap = 0;
      /* сколько сырых баллов до следующей буквы */
      while (up && score(p + gap) < up[0]) gap++;
      $('.gr__l', tile).textContent = g;
      $('.gr__s', tile).textContent = c.getAttribute('data-of').replace('{n}', n);
      tile.className = 'gr gr--' + (n >= 85 ? 'ok' : 'mid');
      var unit = c.dataset.unit.split('|');
      $('.tcalc__p', c).textContent = c.getAttribute('data-pts').replace('{n}', p) + (up ? '. ' + fill(fill(c.dataset.gap, 'g', up[1]), 'n', plural(gap, ru ? unit : unit[0])) : '');
      $('[data-bar]', c).textContent = n === 71 ? (ru ? 'Сейчас B 71' : 'Now B 71') : 'B 71 → ' + g + ' ' + n;
      $$('[data-g]', c).forEach(function (li) { var on = li.getAttribute('data-g') === g; li.classList.toggle('is-on', on); if (on) li.setAttribute('aria-current', 'true'); else li.removeAttribute('aria-current'); });
      task(n);
    };
    boxes.forEach(function (b) { b.addEventListener('change', calc); });
    $('[data-reset]', c).addEventListener('click', function () { boxes.forEach(function (b) { b.checked = false; }); calc(); });
    calc();
  }

  /* DNS: шаги переезда под выбранный или свой TTL и дату */
  var tt = $('[data-ttl]');
  if (tt) {
    var own = $('#mv-ttl'), at = $('#mv-at'), stp = $('.stp', tt), late = $('.mv__late', tt);
    var UNIT = [[86400, ru ? ['день', 'дня', 'дней'] : 'day'], [3600, ru ? ['час', 'часа', 'часов'] : 'hour'], [60, ru ? ['минуту', 'минуты', 'минут'] : 'minute'], [1, ru ? ['секунду', 'секунды', 'секунд'] : 'second']];
    /* две старшие части: 5400 → «1 час 30 минут» */
    var human = function (s) {
      var out = [];
      UNIT.forEach(function (u) { var n = Math.floor(s / u[0]); if (n && out.length < 2) { out.push(plural(n, u[1])); s -= n * u[0]; } });
      return out.join(' ');
    };
    var when = function (d) { return d.toLocaleString(ru ? 'ru-RU' : 'en-GB', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }); };
    var pad = function (n) { return (n < 10 ? '0' : '') + n; };
    var ttl = function () {
      var s = Math.floor(+own.value), ok = s >= +own.min && s <= +own.max;
      own.setAttribute('aria-invalid', String(!ok));
      if (!ok) s = 3600;
      $('#mv-e').textContent = ok ? '' : own.dataset.err;
      $$('input[name="ttl"]', tt).forEach(function (r) { r.checked = ok && +r.value === s; });
      $$('[data-tpl]', tt).forEach(function (el) { el.textContent = fill(el.getAttribute('data-tpl'), 't', human(s)); });
      var mv = at.value ? new Date(at.value) : null, ds = $$('.stp__d', tt);
      if (mv && isNaN(mv)) mv = null;
      ds.forEach(function (p, i) {
        p.hidden = !mv;
        if (!mv) return;
        var d = when(new Date(mv.getTime() + [-s, 0, 300, 86400][i] * 1000));
        p.textContent = i ? d : fill(stp.dataset.by, 'd', d);
      });
      late.hidden = !mv || mv.getTime() - s * 1000 >= Date.now();
    };
    $$('input[name="ttl"]', tt).forEach(function (r) { r.addEventListener('change', function () { own.value = r.value; ttl(); }); });
    own.addEventListener('input', ttl); at.addEventListener('input', ttl);
    /* для примера: через три дня в 10:00 */
    var d3 = new Date(Date.now() + 3 * 864e5);
    at.value = d3.getFullYear() + '-' + pad(d3.getMonth() + 1) + '-' + pad(d3.getDate()) + 'T10:00';
    ttl();
  }

  /* PageSpeed: задание, часы и выигрыш по отмеченным правкам */
  var spd = $('[data-spd]');
  if (spd) {
    var sp = function () {
      var on = $$('[data-h]:checked', spd), hrs = 0, gain = 0, hd = $('[data-hrs]', spd), gd = $('[data-gain]', spd);
      on.forEach(function (b) { hrs += +b.dataset.h; gain += +b.dataset.g; });
      hd.textContent = on.length ? fill(hd.dataset.hrs, 'n', hrs) : '0';
      gd.textContent = on.length ? fill(gd.dataset.gain, 'n', dec(gain)) : '0';
      put('sp-task', on.length && spd.dataset.top + '\n\n' + on.map(function (b, i) {
        return (i + 1) + '. ' + b.dataset.n + ' (' + fill(hd.dataset.hrs, 'n', b.dataset.h) + ', ' + fill(gd.dataset.gain, 'n', dec(+b.dataset.g)) + ')';
      }).join('\n') + '\n\n' + spd.dataset.end, $('[data-brief]', spd).dataset.empty);
    };
    spd.addEventListener('change', sp); sp();
  }

  /* WHOIS: событие в календарь, файл собирается в браузере */
  var ics = $('[data-ics]');
  if (ics) {
    ics.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var di = $('#ics-d'), ti = $('#ics-t'), msg = $('.ics__m', ics), h = domain(di.value), d = /^\d{4}-\d\d-\d\d$/.test(ti.value) ? new Date(ti.value + 'T00:00:00') : null;
      var okD = !!d && !isNaN(d) && d > new Date();
      di.setAttribute('aria-invalid', String(!h)); ti.setAttribute('aria-invalid', String(!okD));
      msg.classList.toggle('is-err', !h || !okD);
      if (!h || !okD) { msg.textContent = ics.dataset.err; (h ? ti : di).focus(); return; }
      var esc = function (s) { return s.replace(/[\\;,]/g, '\\$&').replace(/\r?\n/g, '\\n'); };
      var day = function (x) { return x.getFullYear() + ('0' + (x.getMonth() + 1)).slice(-2) + ('0' + x.getDate()).slice(-2); };
      /* RFC 5545: строка не длиннее 75 байт, продолжение с пробела */
      var fold = function (s) {
        var out = '', n = 0;
        Array.from(s).forEach(function (ch) { var b = new Blob([ch]).size; if (n + b > 73) { out += '\r\n '; n = 1; } out += ch; n += b; });
        return out;
      };
      var next = new Date(d); next.setDate(next.getDate() + 1);
      var sum = esc(fill(ics.dataset.sum, 'd', h.text));
      var ls = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//enterno.io//domain reminder//EN', 'BEGIN:VEVENT', 'UID:' + h.host + '-' + day(d) + '@enterno.io',
        'DTSTAMP:' + new Date().toISOString().replace(/[-:]|\.\d{3}/g, ''), 'DTSTART;VALUE=DATE:' + day(d), 'DTEND;VALUE=DATE:' + day(next), 'SUMMARY:' + sum, 'DESCRIPTION:' + esc(ics.dataset.desc)];
      [60, 30, 14, 7].forEach(function (n) { ls.push('BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + sum, 'TRIGGER:-P' + n + 'D', 'END:VALARM'); });
      ls.push('END:VEVENT', 'END:VCALENDAR');
      var a = document.createElement('a'), u = URL.createObjectURL(new Blob([ls.map(fold).join('\r\n') + '\r\n'], { type: 'text/calendar;charset=utf-8' }));
      a.href = u; a.download = h.host + '.ics'; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(u); }, 1000);
      msg.textContent = ics.dataset.ok;
    });
  }

  /* DNSSEC, статусы домена, где сломалось: показываем выбранный случай */
  var pk = $('[data-pick]');
  if (pk) {
    var ps = $$('.pk__p', pk), show = function () { var v = +$('input:checked', pk).value; ps.forEach(function (p, i) { p.hidden = i !== v; }); };
    pk.addEventListener('change', show); show();
  }

  /* Безопасность: проверка открытых файлов, четыре возможных ответа */
  var xf = $('[data-expo]');
  if (xf) {
    var xb = $('[data-xf]', xf), xr = $('#xf-r'), xp = $$('.xf__p', xf);
    xb.addEventListener('click', function () { xr.hidden = false; xb.setAttribute('aria-expanded', 'true'); });
    xf.addEventListener('change', function () { var v = +$('input:checked', xf).value; xp.forEach(function (p, i) { p.hidden = i !== v; }); });
  }

  /* SEO: строки robots.txt для отмеченных роботов */
  var bots = $('[data-bots]');
  if (bots) {
    var rob = function () {
      var ls = $$('[data-b]:checked', bots).map(function (b) { return b.dataset.b.split(' ').map(function (n) { return 'User-agent: ' + n; }).join('\n') + '\nDisallow: /'; });
      put('bots-t', ls.join('\n\n'), bots.dataset.empty);
      var bn = $('[data-bn]', bots);
      bn.textContent = fill(bn.dataset.bn, 'n', $$('[data-b]:checked', bots).reduce(function (k, b) { return k + b.dataset.b.split(' ').length; }, 0));
    };
    bots.addEventListener('change', rob); rob();
  }

  /* Ping: та же формула MOS и те же пороги, что в src/ping-quality.php */
  var sim = $('[data-sim]');
  if (sim) {
    var rs = $$('input[type="range"]', sim), bands = JSON.parse(sim.getAttribute('data-bands'));
    var run = function () {
      var x = {};
      rs.forEach(function (r) { x[r.dataset.k] = +r.value; var t = r.value + ' ' + r.dataset.u; $('#so-' + r.dataset.k).textContent = t; r.setAttribute('aria-valuetext', t); });
      var R = Math.max(0, Math.min(100, 93.2 - x.lat / 40 - x.jit / 10 - x.loss * 2.5));
      var m = Math.max(1, Math.min(4.4, 1 + 0.035 * R + 0.000007 * R * (R - 60) * (100 - R)));
      $('[data-mos]', sim).textContent = m.toFixed(2).replace('.', ru ? ',' : '.');
      $('[data-band]', sim).textContent = bands.filter(function (b) { return m >= +b[0]; })[0][1];
      var ok = { voip: m >= 4, video: m >= 3.8 && x.jit < 30, game: x.lat < 50 && x.jit < 10, web: true, trade: x.lat < 20 && x.jit < 5 };
      $('[data-far]', sim).hidden = !(x.lat > 150 && ok.voip);
      $$('[data-use]', sim).forEach(function (li) { var o = ok[li.dataset.use]; li.classList.toggle('us--ok', o); li.classList.toggle('us--no', !o); });
    };
    rs.forEach(function (r) { r.addEventListener('input', run); });
    $$('[data-pre]', sim).forEach(function (b) { b.addEventListener('click', function () { b.dataset.pre.split(',').forEach(function (v, i) { rs[i].value = v; }); run(); }); });
    run();
  }

  /* SEO: критичное для выбранного поисковика — наверх */
  var mx = $('[data-mx]');
  if (mx) {
    var body = $('tbody', mx), sort = function () {
      var k = +$('input:checked', mx).value + 1;
      var rank = function (tr) { return 'cwin'.indexOf($('.sv', tr.children[k]).className.slice(-1)); };
      $$('tr', body).sort(function (a, b) { return rank(a) - rank(b); }).forEach(function (tr) { body.appendChild(tr); });
      $$('tr', mx).forEach(function (tr) { Array.prototype.forEach.call(tr.children, function (td, i) { td.classList.toggle('is-on', i === k); }); });
    };
    mx.addEventListener('change', sort); sort();
  }

  /* Безопасность: блок настройки для выбранного сервера */
  var gen = $('[data-gen]');
  if (gen) {
    var out = $('#gen-code'), copy = $('[data-copy="gen-code"]', gen), build = function () {
      var srv = $('input[name="srv"]:checked', gen).value;
      var ls = $$('[data-h]:checked', gen).map(function (i) {
        var h = i.dataset.h, v = '"' + i.dataset.v.replace(/"/g, '\\"') + '"';
        return srv === 'nginx' ? 'add_header ' + h + ' ' + v + ' always;' : srv === 'Apache' ? 'Header always set ' + h + ' ' + v : '\t' + h + ' ' + v;
      });
      copy.disabled = !ls.length;
      /* src/security-grade: заголовки 60% оценки; HTTPS, cookies и утечки в примере дают 33,6. Есть 60 баллов из 110 */
      var pts = 60, grade = function (p) { return Math.round(Math.round(p / 110 * 100) * 0.6 + 33.6); };
      $$('[data-p]:checked', gen).forEach(function (i) { pts += +i.dataset.p; });
      $('[data-score]', gen).textContent = grade(pts);
      $('[data-bar]', gen).textContent = '67 → ' + grade(pts);
      var cn = $('[data-csp]', gen), cs = $('[data-h^="Content-Security-Policy"]', gen).checked;
      cn.hidden = !cs;
      cn.textContent = cs ? fill(cn.dataset.csp, 'n', grade(pts + 15)) : '';
      out.textContent = !ls.length ? gen.dataset.empty : srv === 'Caddy' ? 'header {\n' + ls.join('\n') + '\n}' : ls.join('\n');
    };
    gen.addEventListener('change', build); build();
  }

  /* каталог: поиск, разделы, домен для всех ссылок, недавние */
  var cat = $('[data-cat]');
  if (cat) {
    var q = $('#t-q'), n = $('.tcs__n', cat), none = $('.tcs__none', cat), tasks = $('[data-tasks]', cat), go = $('[data-tgo]'), rec = $('[data-rec]');
    var norm = function (s) { return s.toLowerCase().replace(/\u0451/g, '\u0435').trim(); };
    var carry = $$('.tgo a, .tsk a');
    var find = function () {
      var d = domain(q.value), w = d ? [] : norm(q.value).split(/\s+/).filter(Boolean), sec = $('input[name="sec"]:checked', cat).value, all = 0;
      go.hidden = !d;
      $('[role="status"]', go).textContent = d ? fill(go.dataset.tgo, 'd', d.text) : '';
      carry.forEach(function (a) { take(a, d && d.host); });
      $$('.tcs', cat).forEach(function (s) {
        var k = 0;
        $$('[data-q]', s).forEach(function (li) {
          var hit = (!sec || sec === s.id) && w.every(function (x) { return norm(li.dataset.q).indexOf(x) >= 0; });
          li.hidden = !hit; if (hit) k++;
        });
        s.hidden = !k; all += k;
      });
      tasks.hidden = !!(w.length || sec);
      none.hidden = !!all;
      n.textContent = w.length || sec ? fill(cat.dataset.found, 'n', all) : '';
    };
    q.addEventListener('input', find);
    cat.addEventListener('change', find);
    $('[data-reset]', cat).addEventListener('click', function () { q.value = ''; $('input[name="sec"]', cat).checked = true; find(); q.focus(); });

    /* недавние хранятся только в этом браузере; берем лишь адреса, которые есть в каталоге */
    var KEY = 'ent-tools-recent', bare = function (a) { return a.getAttribute('href').split('?')[0]; }, cards = {};
    $$('.tc', cat).forEach(function (a) { cards[bare(a)] = a; });
    var load = function () {
      try { var v = JSON.parse(localStorage.getItem(KEY)); return Array.isArray(v) ? v.filter(function (h) { return typeof h === 'string' && Object.prototype.hasOwnProperty.call(cards, h); }).slice(0, 6) : []; } catch (er) { return []; /* хранилище закрыто или испорчено */ }
    };
    var draw = function () {
      var ul = $('ul', rec), hs = load();
      ul.textContent = '';
      hs.forEach(function (h) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = h; a.className = 'ex'; a.textContent = $('b', cards[h]).textContent;
        li.appendChild(a); ul.appendChild(li);
      });
      rec.hidden = !hs.length;
    };
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest && ev.target.closest('.tc, .tsk a, .tgo a, .trec a');
      if (!a) return;
      var key = Object.keys(cards).filter(function (h) { return cards[h].href.split('?')[0] === a.href.split('?')[0]; })[0];
      if (!key) return;
      try { localStorage.setItem(KEY, JSON.stringify([key].concat(load().filter(function (h) { return h !== key; })).slice(0, 6))); } catch (er) { /* без хранилища просто не запоминаем */ }
    });
    window.addEventListener('pageshow', draw);
    if (window.matchMedia('(max-width:600px)').matches) $$('.tsk details', cat).forEach(function (x) { x.open = false; });
    draw(); find();
  }
})();
