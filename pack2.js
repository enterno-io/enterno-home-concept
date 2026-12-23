/* Второй пакет инструментов: рабочие блоки. Все считается в браузере, запросов к серверу нет. */
(function () {
  'use strict';
  var ru = document.documentElement.lang === 'ru';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var val = function (n, r) { return $('input[name="' + n + '"]:checked', r).value; };
  var fill = function (s, k, v) { return s.split('{' + k + '}').join(v); };
  var txt = function (el) { return JSON.parse(el.dataset.t); };
  /* готовый текст: если собрать нельзя, показываем подсказку, а кнопку копирования выключаем */
  var put = function (id, text, empty) {
    $('#' + id).textContent = text || empty;
    $('[data-copy="' + id + '"]').disabled = !text;
  };
  var list = function (ul, rows) {
    ul.textContent = '';
    rows.forEach(function (x) { var li = document.createElement('li'); li.textContent = x; ul.appendChild(li); });
  };
  /* внешний адрес: без частных сетей, служебных диапазонов и адресов из документации */
  var pub = function (s) { return ip4(s) && !/^(0|10|127|169\.254|192\.168|192\.0\.[02]|198\.1[89]|198\.51\.100|203\.0\.113|172\.(1[6-9]|2\d|3[01])|100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])|22[4-9]|2[3-5]\d)\./.test(s.trim()); };
  var asDomain = function (s) {
    var d = '';
    try { d = new URL('https://' + s.trim().replace(/^[a-z]+:\/\//i, '').split(/[\/?#]/)[0].split('@').pop()).hostname.replace(/^www\./, ''); } catch (er) { d = ''; /* не адрес */ }
    return /^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+(xn--[a-z0-9-]+|[a-z]{2,})$/.test(d) ? d : '';
  };
  var qs = new URLSearchParams(location.search), asked = asDomain(qs.get('url') || qs.get('domain') || '');
  var ip4 = function (s) { var p = s.trim().split('.'); return p.length === 4 && p.every(function (x) { return /^(0|[1-9]\d{0,2})$/.test(x) && +x < 256; }); };
  var say = function (id, el, msg) {
    $('#' + id).textContent = msg || '';
    if (el) el.setAttribute('aria-invalid', String(!!msg));
  };
  var show = function (box, r) { $('[data-h]', box).textContent = r[0]; $('[data-p]', box).textContent = r[1]; list($('[data-l]', box), r[2]); };

  /* РКН: четыре ответа → вероятная причина */
  var dx = $('[data-dx]');
  if (dx) {
    var dxa = JSON.parse(dx.dataset.dx), dxr = function () {
      var q = [0, 1, 2, 3].map(function (k) { return val('dx' + k, dx) === '1'; });
      /* «Открывается из России» при нет = сайт не виден; ниоткуда не открывается = дело в сайте */
      show(dx, dxa[q[0] ? 'listed' : !q[1] && !q[2] ? 'down' : q[1] ? 'ok' : q[3] ? 'subnet' : 'net']);
    };
    $('input[name="dx0"][value="0"]', dx).checked = true;
    $('input[name="dx1"][value="0"]', dx).checked = true;
    dx.addEventListener('change', dxr); dxr();
  }

  /* Вирусы: вес признаков → что это похоже */
  var tr = $('[data-tri]');
  if (tr) {
    var bands = JSON.parse(tr.dataset.tri), trr = function () {
      var n = $$('[data-w]:checked', tr).reduce(function (a, b) { return a + (+b.dataset.w); }, 0);
      show(tr, bands.filter(function (b) { return n >= b[0]; }).pop().slice(1));
    };
    tr.addEventListener('change', trr); trr();
  }

  /* Битые ссылки: правила 301 и задание редактору */
  var fx = $('[data-fix]');
  if (fx) {
    var ft = txt(fx), host = ru ? 'example.ru' : 'example.com';
    var clean = function (s) { return /^(https?:\/\/[^\s"'<>{};\\$]+|\/(?!\/)[^\s"'<>{};\\$]*)$/.test(s) ? s : ''; };
    var bare = function (x) { return x.replace(/^https?:\/\/(www\.)?/i, '').replace(/^\//, host + '/').replace(/[?#].*$/, '').replace(/\/$/, '').toLowerCase(); };
    var fxr = function () {
      var conf = [], task = [], wrong = 0, srv = val('fxs', fx);
      $$('li[data-u]', fx).forEach(function (li) {
        var u = li.dataset.u, a = $('select', li).value, inp = $('input', li), to = clean(inp.value.trim()), self = !!to && bare(to) === bare(u), ext = /^https?:/.test(u);
        if (self) to = '';
        if (a !== 'drop' && !to) wrong++;
        $('[data-to]', li).hidden = a === 'drop';
        inp.setAttribute('aria-invalid', String(a !== 'drop' && !to));
        var line = '“' + li.dataset.from + '”, ' + u + ': ';
        if (ru) line = '«' + li.dataset.from + '», ' + u + ': ';
        if (a === 'r301' && ext) { task.push(line + ft.ext + (to ? ' ' + to : '')); return; }
        if (a === 'r301' && to) conf.push(srv === 'nginx' ? 'location = ' + u + ' { return 301 ' + to + '; }' : 'RedirectMatch 301 "^' + u.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '$" "' + to + '"');
        task.push(line + (a === 'drop' ? ft.drop : to ? ft[a] + ' ' + to : ft.need));
      });
      say('fx-e', null, wrong ? ft.err : '');
      put('fx-conf', conf.join('\n'), ft.none);
      put('fx-task', ft.head + ' (https://' + host + '/)\n\n' + task.map(function (x, i) { return (i + 1) + '. ' + x; }).join('\n'), '');
    };
    fx.addEventListener('change', fxr); fx.addEventListener('input', fxr); fxr();
  }

  /* Редиректы: одно правило на все варианты адреса */
  var rl = $('[data-rule]');
  if (rl) {
    var rt = txt(rl), rd = $('#rl-d');
    if (asked) rd.value = asked;
    var rlr = function () {
      var d = asDomain(rd.value), ok = !!d;
      say('rl-e', rd, ok ? '' : rt.bad);
      var www = val('rlw', rl) === '1', sl = val('rls', rl), srv = val('rlv', rl), m = $('[data-m]', rl);
      m.textContent = '';
      if (!ok) { put('rl-code', '', rt.bad); return; }
      var main = (www ? 'www.' : '') + d, alt = (www ? '' : 'www.') + d, end = sl === '1' ? '/' : '';
      [['http://' + d], ['http://www.' + d], ['https://' + alt], ['https://' + main, 1]].forEach(function (x) {
        var li = document.createElement('li'), c = document.createElement('code'), b = document.createElement('b');
        c.textContent = x[0] + '/page' + (sl && x[1] ? end : sl === '1' ? '' : sl === '0' ? '/' : '');
        b.textContent = x[1] ? rt.here : rt.hop; if (x[1]) li.className = 'is-main';
        li.appendChild(c); li.appendChild(b); m.appendChild(li);
      });
      var out;
      if (srv === 'nginx') {
        /* $request_uri, а не $uri: $uri декодирован, и через %0a в ответ можно вписать чужой заголовок. map меняет слеш до редиректа, поэтому переход один */
        var uri = sl ? '$redir_uri' : '$request_uri';
        out = (sl ? '# ' + rt.slashn + (sl === '1' ? ', ' + rt.files : '') + (sl === '0' ? ', ' + rt.dirs : '') + '\nmap $request_uri $redir_uri {\n    default $request_uri;\n    # ' + rt.api + '\n    "~^/(\\.well-known|api)/" $request_uri;\n    ' + (sl === '1' ? '"~^(?<p>[^?]*/[^./?]+)(?<q>\\?.*)?$" $p/$q;' : '"~^(?<p>/[^?]*[^/?])/+(?<q>\\?.*)?$" $p$q;') + '\n}\n\n' : '')
          + 'server {\n    listen 80;\n    server_name ' + d + ' www.' + d + ';\n    return 301 https://' + main + uri + ';\n}\n\n'
          + 'server {\n    listen 443 ssl;\n    server_name ' + alt + ';\n    # ssl_certificate, ssl_certificate_key\n    return 301 https://' + main + uri + ';\n}\n\n'
          + 'server {\n    listen 443 ssl;\n    server_name ' + main + ';\n' + (sl ? '    if ($redir_uri != $request_uri) { return 301 https://' + main + uri + '; }\n' : '') + '    # ' + rt.main + '\n}';
      } else if (srv === 'Apache') {
        out = 'RewriteEngine On\n'
          + (sl === '1' ? '# ' + rt.slashn + ', ' + rt.files + '\nRewriteCond %{REQUEST_URI} !^/(\\.well-known|api)/\nRewriteCond %{REQUEST_FILENAME} !-f\nRewriteRule ^/?((?:.*/)?[^./]+)$ https://' + main + '/$1/ [R=301,L]\n' : sl === '0' ? '# ' + rt.slashn + '\nRewriteCond %{REQUEST_URI} !^/(\\.well-known|api)/\nRewriteCond %{REQUEST_FILENAME} !-d\nRewriteRule ^/?(.+)/$ https://' + main + '/$1 [R=301,L]\n' : '')
          + 'RewriteCond %{HTTPS} !=on [OR]\nRewriteCond %{HTTP_HOST} !^' + main.replace(/\./g, '\\.') + '$ [NC]\nRewriteRule ^/?(.*)$ https://' + main + '/$1 [R=301,L]';
      } else {
        var cm = function (x) { return '    @s {\n        path_regexp s ' + x + '\n        not path /.well-known/* /api/*\n    }\n'; }, add = cm('^(.*/[^./]+)$'), cut = '    # ' + rt.dirs + '\n' + cm('^(/.+)/$'), one = sl ? (sl === '1' ? add : cut) + '    redir @s https://' + main + '{re.s.1}' + end + '{http.request.uri.prefixed_query} permanent\n' : '';
        out = 'http://' + d + ', http://www.' + d + ', https://' + alt + ' {\n' + one + '    redir https://' + main + '{uri} permanent\n}\n\nhttps://' + main + ' {\n' + one + '    # ' + rt.main + '\n}';
      }
      put('rl-code', out);
    };
    rl.addEventListener('change', rlr); rd.addEventListener('input', rlr); rlr();
  }

  /* DNS: когда исчезнет старая запись */
  var et = $('[data-eta]');
  if (et) {
    var tt = txt(et), own = $('#et-own'), at = $('#et-at'), pad = function (n) { return (n < 10 ? '0' : '') + n; };
    var local = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + 'T' + pad(d.getHours()) + ':' + pad(d.getMinutes()); };
    var when = function (d) { return d.toLocaleString(ru ? 'ru-RU' : 'en-GB', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }); };
    var span = function (s) {
      var m = Math.ceil(s / 60), d = Math.floor(m / 1440), h = Math.floor(m % 1440 / 60);
      return [d && d + ' ' + tt.d, h && h + ' ' + tt.h, m % 60 && m % 60 + ' ' + tt.m].filter(Boolean).slice(0, 2).join(' ');
    };
    var etr = function () {
      var s = Math.floor(+own.value), ok = s >= 30 && s <= 604800, t = at.value ? new Date(at.value) : null;
      if (t && isNaN(t)) t = null;
      $$('input[name="ett"]', et).forEach(function (r) { r.checked = ok && +r.value === s; });
      say('et-e', own, ok ? t ? '' : tt.nod : tt.bad);
      own.setAttribute('aria-invalid', String(!ok)); at.setAttribute('aria-invalid', String(!t));
      if (!ok || !t) { $('[data-h]', et).textContent = '—'; $('[data-p]', et).textContent = ''; $('[data-f]', et).setAttribute('width', 0); $('[data-a]', et).textContent = ''; $('[data-b]', et).textContent = ''; return; }
      var end = new Date(t.getTime() + s * 1000), left = (end - Date.now()) / 1000;
      $('[data-h]', et).textContent = when(end);
      $('[data-p]', et).textContent = left > 0 ? fill(tt.left, 't', span(left)) : tt.done;
      $('[data-f]', et).setAttribute('width', Math.max(0, Math.min(300, 300 * (1 - left / s))).toFixed(1));
      $('[data-a]', et).textContent = tt.a + ': ' + when(t); $('[data-b]', et).textContent = tt.b + ': ' + when(end);
    };
    $$('input[name="ett"]', et).forEach(function (r) { r.addEventListener('change', function () { own.value = r.value; etr(); }); });
    own.addEventListener('input', etr); at.addEventListener('input', etr);
    at.value = local(new Date(Date.now() - 11 * 60e3));
    etr(); setInterval(etr, 60e3);
  }

  /* Порты: правила файрвола */
  var fw = $('[data-fw]');
  if (fw) {
    var wt = txt(fw), ipf = $('#fw-ip'), svc = { 22: 'ssh', 3306: 'mysql', 3389: 'rdp', 5432: 'postgresql', 6379: 'redis', 9200: 'elasticsearch', 27017: 'mongodb' };
    /* откат по таймеру: если вход по SSH пропал, через 2 минуты он откроется сам */
    var undo = function (cmd) { return '# ' + wt.undo + '\nsystemd-run --collect --on-active=120 --unit=ports-undo ' + cmd + ' && {\n'; }, end = function (on) { return on ? '\n}' : ''; };
    var fwr = function () {
      var ps = $$('[data-port]:checked', fw).map(function (b) { return b.dataset.port; }), raw = ipf.value.trim(), ip = pub(raw) ? raw : wt.me, srv = val('fws', fw), out = '';
      var ssh = ps.indexOf('22') > -1, sure = $('[data-ok]', fw).checked;
      $('[data-own]', fw).hidden = !ssh; $('[data-undo]', fw).hidden = !ssh;
      var err = !raw ? wt.bad : ip === wt.me ? (ip4(raw) ? wt.prv : wt.bad) : ssh && !sure ? wt.sshq : '';
      say('fw-e', ipf, ps.length ? err : '');
      ipf.setAttribute('aria-invalid', String(!!raw && ip === wt.me));
      if (!ps.length) { put('fw-code', '', wt.none); return; }
      if (srv === 'ufw') {
        /* prepend ставит правило первым: сначала запрет, потом разрешение, и разрешение оказывается выше */
        out = 'ufw status\n# ' + wt.st + '\n\n' + (ssh ? undo('ufw delete deny 22/tcp') : '') + ps.map(function (p) { return 'ufw prepend deny ' + p + '/tcp\nufw prepend allow from ' + ip + ' to any port ' + p + ' proto tcp'; }).join('\n') + end(ssh) + '\n\n# ' + wt.chk + '\nufw status numbered';
      } else if (srv === 'firewalld') {
        out = '# ' + wt.zone + ': firewall-cmd --get-active-zones\n' + (ssh ? undo("sh -c 'firewall-cmd --permanent --add-service=ssh && firewall-cmd --reload'") : '') + ps.map(function (p) { return 'firewall-cmd --permanent --remove-port=' + p + '/tcp\nfirewall-cmd --permanent --remove-service=' + svc[p] + '\nfirewall-cmd --permanent --add-rich-rule=\'rule family="ipv4" source address="' + ip + '" port port="' + p + '" protocol="tcp" accept\''; }).join('\n') + '\nfirewall-cmd --reload' + end(ssh) + '\n\n# ' + wt.chk + '\nfirewall-cmd --list-all';
      } else {
        /* add + delete: файл можно загружать повторно, старые правила не копятся; чужие таблицы не трогаем */
        out = "cat > /etc/close-ports.nft <<'EOF'\nadd table inet close_ports\ndelete table inet close_ports\ntable inet close_ports {\n    chain input {\n        type filter hook input priority -10; policy accept;\n        ct state established,related accept\n        iif \"lo\" accept\n        ip saddr " + ip + ' tcp dport { ' + ps.join(', ') + ' } accept\n        tcp dport { ' + ps.join(', ') + ' } drop\n    }\n}\nEOF\n' + (ssh ? undo('nft delete table inet close_ports') : '') + 'nft -f /etc/close-ports.nft' + end(ssh) + '\n\n# ' + wt.chk + '\nnft list table inet close_ports\n\n# ' + wt.keep + '\n# include "/etc/close-ports.nft"';
      }
      put('fw-code', out);
      $('[data-copy="fw-code"]').disabled = !!err;
    };
    fw.addEventListener('change', fwr); ipf.addEventListener('input', function () { $('[data-ok]', fw).checked = false; fwr(); }); fwr();
  }

  /* Почта: записи SPF, DMARC, TLS-RPT и балл по правилам src/email-check.php */
  var bl = $('[data-bld]');
  if (bl) {
    var bt = txt(bl), bi = $('#bl-ip'), br = $('#bl-r'), bd = $('#bl-d'), auto = br.value;
    if (asked) bd.value = asked;
    var blr = function () {
      var dom = asDomain(bd.value);
      /* адрес для отчетов идет за доменом, пока его не поменяли руками */
      if (dom && br.value === auto) { auto = 'dmarc@' + dom; br.value = auto; }
      var inc = $$('[data-inc]:checked', bl).map(function (b) { return b.dataset.inc === 'mx' ? 'mx' : 'include:' + b.dataset.inc; }), ip = bi.value.trim(), rua = br.value.trim();
      var okI = !ip || pub(ip), okR = /^[^\s@;,"!]+@([a-z0-9-]+\.)+[a-z0-9-]{2,}$/i.test(rua);
      bi.setAttribute('aria-invalid', String(!okI)); br.setAttribute('aria-invalid', String(!okR));
      if (ip && okI) inc.push('ip4:' + ip);
      bd.setAttribute('aria-invalid', String(!dom));
      var err = !dom ? bt.dom : !okI ? bt.ip : !okR ? bt.mail : !inc.length ? bt.none : '';
      $('#bl-e').textContent = err;
      var all = val('bla', bl), pol = val('blp', bl), rd = okR ? rua.split('@')[1].toLowerCase() : '';
      var n = err ? 0 : (all === '-all' ? 25 : 20) + { none: 5, quarantine: 20, reject: 25 }[pol] + 20 + 10 + 3;
      $('[data-sc]', bl).textContent = err ? '—' : n;
      $('[data-gr]', bl).textContent = err ? '' : (ru ? 'из 100, уровень ' : 'of 100, grade ') + (n >= 90 ? 'A' : n >= 75 ? 'B' : n >= 60 ? 'C' : n >= 40 ? 'D' : 'F');
      var ext = rd && rd !== dom && rd.slice(-dom.length - 1) !== '.' + dom;
      put('bl-out', !err && dom + '.  TXT\n"v=spf1 ' + inc.join(' ') + ' ' + all + '"\n\n_dmarc.' + dom + '.  TXT\n"v=DMARC1; p=' + pol + '; rua=mailto:' + rua + '"\n\n_smtp._tls.' + dom + '.  TXT\n"v=TLSRPTv1; rua=mailto:' + rua + '"' + (ext ? '\n\n# ' + bt.ext + '\n' + dom + '._report._dmarc.' + rd + '.  TXT\n"v=DMARC1"' : ''), err);
    };
    bl.addEventListener('change', blr); bl.addEventListener('input', blr); blr();
  }

  /* Спам: упрощенная оценка черновика, веса из src/spam-score-preview.php */
  var dr = $('[data-drf]');
  if (dr) {
    var dt = txt(dr), ds = $('#dr-s'), db = $('#dr-b'), drr = function () {
      var s = ds.value, b = db.value, a = s + '\n' + b, hit = [], add = function (on, k, w) { if (on) hit.push([dt[k], w]); };
      var L = (s.match(/[A-Za-zА-Яа-я]/g) || []).length, U = (s.match(/[A-ZА-Я]/g) || []).length, ex = (a.match(/!/g) || []).length;
      var has = function (re, x) { return re.test(x.toLowerCase()); };
      add(L > 3 && U / L > 0.5 || /(^|[^A-ZА-Я])[A-ZА-Я]{5,}/.test(s), 'caps', 1.5);
      add(ex > 1, 'exc', Math.min(3, ex * 0.8));
      add(has(/бесплатн|выигра|приз|казино|заработ|срочно|только сегодня|\bfree\b|\bwinner\b|\bprize\b|casino|\burgent\b|today only|act now/, s), 'word', 1.2);
      add(b.trim().length < 50, 'short', 1);
      add((b.match(/https?:\/\//g) || []).length >= 5, 'links', 1.5);
      add(has(/нажмите здесь|жмите сюда|кликните|click here/, b), 'click', 1);
      add(has(/парол|номер карты|cvv|реквизит|password|card number|bank details/, a), 'pass_', 2.5);
      add(has(/сгора|поспеш|последний шанс|только сегодня|через час|hurry|expires|last chance|today only/, a), 'urg', 1.2);
      add((a.match(/[$€₽]/g) || []).length > 2, 'cur', 1);
      add(!has(/отписа|unsubscribe/, b), 'uns', 1);
      hit.sort(function (x, y) { return y[1] - x[1]; });
      var n = Math.round(hit.reduce(function (x, y) { return x + y[1]; }, 0) * 10) / 10, f = function (x) { x = (Math.round(x * 10) / 10).toString(); return ru ? x.replace('.', ',') : x; }, ul = $('[data-l]', dr);
      $('[data-sc]', dr).textContent = f(n);
      $('[data-v]', dr).textContent = dt.v[n < 2 ? 0 : n < 4 ? 1 : n < 6 ? 2 : 3];
      ul.textContent = '';
      (hit.length ? hit : [[dt.ok, 0]]).forEach(function (h) {
        var li = document.createElement('li'), t = document.createElement('span'); t.textContent = h[0]; li.appendChild(t);
        if (h[1]) { var c = document.createElement('b'); c.textContent = '+' + f(h[1]); li.appendChild(c); }
        ul.appendChild(li);
      });
    };
    ds.addEventListener('input', drr); db.addEventListener('input', drr);
    $('[data-good]', dr).addEventListener('click', function () { var g = JSON.parse(this.dataset.good); ds.value = g.s; db.value = g.b; drr(); });
    drr();
  }
})();
