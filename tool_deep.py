"""Глубина отчетов: план правок (что, почему, код, как проверить) и все проверки с найденными значениями.

Одни и те же данные идут на страницу (tool_build.py, ssl_build.py) и в единый отчет PDF (tool_report.py).
Числа согласованы с примерами в tool_data.py и ssl_build.py; веса заголовков — из src/security-headers.php.
plan: (срок now|week|month, важность h|m|l, что сделать, почему, код, как проверить, что даст)
checks: (группа, статус ok|warn|bad|info, название, что нашли, что это значит)
"""
import re
from html import escape as e

import build
import fixes as fx
from tool_data import P, SUBJ

SEV = dict(h=P('Важно', 'High'), m=P('Средне', 'Medium'), l=P('Желательно', 'Nice to have'))
curl = lambda g: f"curl -sI https://@H | grep -i '{g}'"
pt = lambda n: P(f'+{n} из 120', f'+{n} of 120')
sc = lambda n: P(f'+{n} к оценке', f'+{n} to the score')
sec = lambda a: P(f'−{a} с'.replace('.', ','), f'−{a} s')

DEEP = {}
DEEP['health'] = dict(
    plan=[
        ('now', 'h', P('Добавьте Cache-Control', 'Add Cache-Control'), P('Без него браузер сам решает, сколько хранить страницу, и посетитель может увидеть старую версию.', 'Without it the browser decides how long to keep the page, and visitors may see an old version.'), 'add_header Cache-Control "no-cache" always;', curl('cache-control'), pt(5)),
        ('now', 'm', P('Ограничьте камеру, микрофон и геолокацию', 'Restrict camera, microphone and location'), P('Чужой виджет не сможет запросить доступ от имени вашего сайта. Если на сайте есть видеозвонки или карта, оставьте нужное разрешение.', 'Third-party widgets can no longer ask for access in your site’s name. Keep the permission you need for video calls or maps.'), 'add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;', curl('permissions-policy'), pt(3)),
        ('now', 'm', P('Добавьте SameSite к cookies', 'Add SameSite to cookies'), P('Чужой сайт не сможет отправить запрос от имени вошедшего посетителя.', 'Another site can no longer send a request as your signed-in visitor.'), P('; php.ini\nsession.cookie_samesite = "Lax"', '; php.ini\nsession.cookie_samesite = "Lax"'), curl('set-cookie'), pt(2)),
        ('week', 'h', P('Запустите CSP в режиме отчетов', 'Start CSP in report-only mode'), P('Политика покажет, какие скрипты она заблокировала бы, но ничего не сломает. Баллы придут, когда уберете Report-Only.', 'The policy shows which scripts it would block without breaking anything. Points arrive once you remove Report-Only.'), "add_header Content-Security-Policy-Report-Only \"default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'self'; report-uri /csp-report\" always;", curl('content-security-policy'), pt(16)),
        ('week', 'm', P('Ускорьте ответ с 640 до 500 мс', 'Cut the response from 640 to 500 ms'), P('530 мс из 640 сервер готовит страницу. Начните с OPcache, затем кешируйте страницы для невошедших посетителей.', 'The server spends 530 of the 640 ms building the page. Start with OPcache, then cache pages for signed-out visitors.'), '; php.ini\nopcache.enable = 1\nopcache.memory_consumption = 192\nopcache.max_accelerated_files = 20000', "curl -so /dev/null -w '%{time_total}\\n' https://@H", pt(3)),
        ('month', 'l', P('Изолируйте окно сайта (COOP)', 'Isolate the site window (COOP)'), P('Вкладка, открытая с вашего сайта, потеряет связь с ним. Проверьте вход через соцсети и оплату во всплывающем окне: им может понадобиться same-origin-allow-popups.', 'Tabs opened from your site lose the link to it. Test social sign-in and pop-up payments: they may need same-origin-allow-popups.'), 'add_header Cross-Origin-Opener-Policy "same-origin" always;', curl('cross-origin-opener'), pt(2)),
        ('month', 'l', P('Уберите имя сервера', 'Remove the server name'), P('Версия уже скрыта, поэтому срочности нет. Чтобы убрать заголовок целиком, нужен модуль headers-more.', 'The version is already hidden, so there is no rush. Removing the header entirely needs the headers-more module.'), 'more_clear_headers Server;', curl('^server'), pt(2)),
    ],
    plan_n=P('Вместе это 33 балла: было 85 из 120, станет 118. Еще 2 балла дает X-XSS-Protection, но заголовок устарел, и гнаться за ним не стоит.', 'Together that is 33 points: from 85 of 120 to 118. X-XSS-Protection adds 2 more, but the header is obsolete and not worth chasing.'),
    tables=[(P('На что ушли 640 мс', 'Where the 640 ms went'), [P('Этап', 'Step'), P('Время', 'Time'), P('Что это значит', 'What it means')], [
        (P('Поиск адреса в DNS', 'DNS lookup'), P('18 мс', '18 ms'), P('быстро', 'fast')), (P('Соединение', 'Connection'), P('22 мс', '22 ms'), P('быстро', 'fast')), (P('Защита TLS 1.3', 'TLS 1.3 handshake'), P('41 мс', '41 ms'), P('норма', 'normal')),
        (P('Сервер готовит страницу', 'Server builds the page'), P('530 мс', '530 ms'), P('83% времени, ускорять нужно здесь', '83% of the time, this is what to speed up')), (P('Загрузка HTML', 'HTML download'), P('29 мс', '29 ms'), P('быстро, сжатие работает', 'fast, compression works'))])],
    checks=[])

DEEP['security'] = dict(
    plan=[
        ('now', 'h', P('Включите CSP в режиме отчетов', 'Turn on CSP in report-only mode'), P('На сайте есть форма оплаты, а внедренный скрипт сейчас ничто не остановит. Неделю собирайте нарушения, затем уберите Report-Only.', 'The site has a payment form, and nothing stops an injected script today. Collect violations for a week, then remove Report-Only.'), "add_header Content-Security-Policy-Report-Only \"default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'self'; report-uri /csp-report\" always;", curl('content-security-policy'), sc(8)),
        ('now', 'h', P('Добавьте SameSite к cookie сессии', 'Add SameSite to the session cookie'), P('Без него запрос с чужого сайта может уйти с правами вошедшего посетителя.', 'Without it a request from another site can carry your visitor’s session.'), P('# PHP, php.ini\nsession.cookie_samesite = "Lax"\n\n# nginx перед приложением\nproxy_cookie_flags sid secure httponly samesite=lax;', '# PHP, php.ini\nsession.cookie_samesite = "Lax"\n\n# nginx in front of the app\nproxy_cookie_flags sid secure httponly samesite=lax;'), curl('set-cookie'), sc(2)),
        ('now', 'm', P('Ограничьте камеру, микрофон и геолокацию', 'Restrict camera, microphone and location'), P('Одна строка, и чужой виджет не попросит доступ от имени вашего сайта.', 'One line, and third-party widgets cannot ask for access in your site’s name.'), 'add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;', curl('permissions-policy'), sc(4)),
        ('week', 'm', P('Изолируйте окно сайта (COOP)', 'Isolate the site window (COOP)'), P('Открытая с сайта вкладка не сможет управлять вашим окном. Сначала проверьте вход через соцсети и оплату во всплывающем окне.', 'A tab opened from your site cannot control your window. Test social sign-in and pop-up payments first.'), 'add_header Cross-Origin-Opener-Policy "same-origin" always;', curl('cross-origin-opener'), sc(4)),
        ('week', 'm', P('Запретите чужим сайтам встраивать ваши файлы (CORP)', 'Stop other sites embedding your files (CORP)'), P('Если файлы берут ваши поддомены, поставьте same-site, а для партнеров и соцсетей — cross-origin.', 'If your subdomains load these files, use same-site; for partners and social networks use cross-origin.'), 'add_header Cross-Origin-Resource-Policy "same-origin" always;', curl('cross-origin-resource'), sc(4)),
        ('month', 'l', P('Продлите HSTS на поддомены', 'Extend HSTS to subdomains'), P('Сейчас защищен только основной адрес. Замените прежнюю строку, когда все поддомены открываются по HTTPS: иначе они станут недоступны.', 'Only the main host is covered now. Replace the old line once every subdomain works over HTTPS, or they become unreachable.'), 'add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;', curl('strict-transport'), ''),
        ('month', 'l', P('Выключите предзагрузку DNS', 'Turn off DNS prefetching'), P('Браузер перестанет заранее запрашивать адреса всех ссылок на странице. Полезно для приватности, на защиту почти не влияет.', 'The browser stops looking up every link in advance. Good for privacy, little effect on security.'), 'add_header X-DNS-Prefetch-Control "off" always;', curl('dns-prefetch'), sc(1)),
    ],
    plan_n=P('Прибавки округлены: заголовки дают 60% оценки, 1 балл заголовка равен примерно 0,55 балла оценки. CSP начисляет баллы только без Report-Only.', 'Gains are rounded: headers make up 60% of the score, so one header point is about 0.55 of a score point. CSP earns points only without Report-Only.'),
    tables=[(P('Какие cookies ставит сайт', 'Cookies the site sets'), [P('Cookie', 'Cookie'), 'Secure', 'HttpOnly', 'SameSite', P('Вывод', 'Verdict')], [
        ('sid', P('есть', 'yes'), P('есть', 'yes'), P('нет', 'no'), P('сессия: добавьте SameSite=Lax', 'session: add SameSite=Lax')), ('cart', P('есть', 'yes'), P('есть', 'yes'), 'Lax', P('все в порядке', 'all good')), ('theme', P('есть', 'yes'), P('нет', 'no'), 'Lax', P('личных данных нет, это нормально', 'no personal data, this is fine'))])],
    checks=[
        ('hd', 'warn', 'Strict-Transport-Security', 'max-age=31536000', P('15 из 15 баллов. Поддомены не защищены', '15 of 15 points. Subdomains are not covered')),
        ('hd', 'bad', 'Content-Security-Policy', P('заголовка нет', 'no header'), P('0 из 15. Чужой скрипт выполнится без ограничений', '0 of 15. An injected script runs freely')),
        ('hd', 'ok', 'X-Frame-Options', 'SAMEORIGIN', P('10 из 10. Сайт не покажут в чужом окне', '10 of 10. Other sites cannot frame yours')),
        ('hd', 'ok', 'X-Content-Type-Options', 'nosniff', P('10 из 10. Браузер не угадывает тип файла', '10 of 10. The browser does not guess file types')),
        ('hd', 'ok', 'Referrer-Policy', 'strict-origin-when-cross-origin', P('8 из 8. Полный адрес страницы наружу не уходит', '8 of 8. Full page addresses do not leak')),
        ('hd', 'bad', 'Permissions-Policy', P('заголовка нет', 'no header'), P('0 из 8. Виджеты могут просить камеру', '0 of 8. Widgets may ask for the camera')),
        ('hd', 'bad', 'Cross-Origin-Opener-Policy', P('заголовка нет', 'no header'), P('0 из 7. Вкладки сохраняют связь с окном', '0 of 7. Tabs keep a link to your window')),
        ('hd', 'bad', 'Cross-Origin-Resource-Policy', P('заголовка нет', 'no header'), P('0 из 7. Файлы можно встраивать на чужих сайтах', '0 of 7. Other sites can embed your files')),
        ('hd', 'info', 'Cross-Origin-Embedder-Policy', P('заголовка нет', 'no header'), P('0 из 6. Нужен редко и ломает чужие виджеты', '0 of 6. Rarely needed and breaks third-party widgets')),
        ('hd', 'info', 'X-XSS-Protection', P('заголовка нет', 'no header'), P('0 из 5. Устарел, его заменяет CSP', '0 of 5. Obsolete, CSP replaces it')),
        ('hd', 'info', 'X-DNS-Prefetch-Control', P('заголовка нет', 'no header'), P('2 из 4. Вопрос приватности, не защиты', '2 of 4. A privacy matter, not security')),
        ('hd', 'ok', 'Server', 'nginx', P('15 из 15. Номера версии нет', '15 of 15. No version number')),
        ('tls', 'ok', P('Сайт открывается по HTTPS', 'The site opens over HTTPS'), P('да', 'yes'), P('Данные в пути зашифрованы', 'Data in transit is encrypted')),
        ('tls', 'ok', P('HTTP ведет на HTTPS', 'HTTP redirects to HTTPS'), '301', P('Старые ссылки не оставляют без защиты', 'Old links do not leave visitors exposed')),
        ('ck', 'bad', P('SameSite у cookie сессии', 'SameSite on the session cookie'), P('нет у sid', 'missing on sid'), P('Возможен запрос от чужого имени', 'Cross-site requests are possible')),
        ('ck', 'ok', P('Secure и HttpOnly у cookie сессии', 'Secure and HttpOnly on the session cookie'), P('есть', 'yes'), P('Скрипт страницы ее не прочитает', 'Page scripts cannot read it')),
        ('leak', 'ok', 'X-Powered-By', P('заголовка нет', 'no header'), P('Язык и версия не видны', 'Language and version are hidden')),
    ],
    groups=dict(hd=P('Заголовки', 'Headers'), tls='HTTPS', ck='Cookies', leak=P('Утечки версий', 'Version leaks')))

DEEP['dns'] = dict(
    plan=[
        ('now', 'h', P('Начните получать отчеты DMARC', 'Start receiving DMARC reports'), P('Политика p=none без адреса для отчетов ничего не дает: письма не блокируются, и вы не знаете о подделках. Замените запись целиком: с двумя записями DMARC не работает.', 'p=none without a report address does nothing: mail is not blocked and you never hear about forgeries. Replace the record: two records switch DMARC off.'), '_dmarc.@H. 3600 IN TXT "v=DMARC1; p=none; rua=mailto:dmarc@@H"', 'dig +short TXT _dmarc.@H', P('видно, кто шлет от вас', 'see who sends as you')),
        ('now', 'm', P('Проверьте подпись DKIM', 'Check your DKIM signature'), P('Без нее пересланные письма не пройдут DMARC. Селектор возьмите в панели почты, вместо mail подставьте свой.', 'Without it forwarded mail fails DMARC. Take the selector from your mail panel and use it instead of mail.'), 'dig +short TXT mail._domainkey.@H', P('В ответе есть v=DKIM1 и ключ p=', 'The answer has v=DKIM1 and a p= key'), P('письма доходят', 'mail gets through')),
        ('week', 'm', P('Разнесите NS-серверы по разным сетям', 'Put the name servers on different networks'), P('ns1 и ns2 стоят в одной сети. Если она откажет, пропадут и сайт, и почта. Новый адрес ns2 укажите и в зоне, и у регистратора: иначе зона .ru отдаст старый.', 'ns1 and ns2 share one network. If it fails, both the site and mail go down. Set the new ns2 address in the zone and at the registrar, or the parent zone keeps the old one.'), P('ns1.@H. 86400 IN A 192.0.2.53\nns2.@H. 86400 IN A 198.51.100.53   ; другая сеть', 'ns1.@H. 86400 IN A 192.0.2.53\nns2.@H. 86400 IN A 198.51.100.53   ; another network'), 'dig +short A ns1.@H ns2.@H', P('нет общей точки отказа', 'no single point of failure')),
        ('month', 'h', P('Переведите DMARC в карантин', 'Move DMARC to quarantine'), P('Через две недели отчетов, когда свои письма проходят проверку, подделки начнут уходить в спам. Замените прежнюю запись, вторую не добавляйте. Затем можно поставить reject.', 'After two weeks of reports, once your own mail passes, forgeries start going to spam. Replace the old record, do not add a second one. You can move to reject later.'), '_dmarc.@H. 3600 IN TXT "v=DMARC1; p=quarantine; rua=mailto:dmarc@@H"', 'dig +short TXT _dmarc.@H', P('подделки не доходят', 'forgeries stop')),
        ('month', 'l', P('Узнавайте о чужих попытках выпустить SSL', 'Hear about attempts to issue SSL'), P('CAA уже разрешает выпуск одному центру. Запись iodef попросит центры сообщать об отказах, но делают это не все.', 'CAA already limits issuance to one authority. An iodef record asks authorities to report refusals, though not all do.'), '@H. 3600 IN CAA 0 iodef "mailto:admin@@H"', 'dig +short CAA @H', ''),
        ('month', 'l', P('Требуйте шифрование входящей почты', 'Require encryption for incoming mail'), P('MTA-STS не даст перехватить письма к вам по пути. Нужен еще файл политики на mta-sts.@H, начните с режима testing.', 'MTA-STS stops mail to you being intercepted in transit. It also needs a policy file on mta-sts.@H; start in testing mode.'), '_mta-sts.@H. 3600 IN TXT "v=STSv1; id=20261222"\n_smtp._tls.@H. 3600 IN TXT "v=TLSRPTv1; rua=mailto:tls@@H"', 'curl -s https://mta-sts.@H/.well-known/mta-sts.txt', ''),
    ],
    plan_n=P('Порядок важен: сначала отчеты, потом карантин. Если включить блокировку сразу, могут пропасть ваши же письма из CRM или рассылки.', 'The order matters: reports first, quarantine second. Blocking straight away can lose your own CRM or newsletter mail.'),
    tables=[],
    checks=[
        ('ns', 'ok', P('Число NS-серверов', 'Number of name servers'), '2', P('Нужно не меньше двух', 'At least two are needed')),
        ('ns', 'info', P('Сети NS-серверов', 'Name server networks'), '192.0.2.53, 192.0.2.54', P('Одна сеть на двоих', 'Both share one network')),
        ('ns', 'ok', P('Список NS у зоны и у регистратора', 'NS list at the zone and the registrar'), P('совпадает', 'match'), P('Все резолверы видят одни серверы', 'Every resolver sees the same servers')),
        ('ns', 'ok', P('Адреса NS в родительской зоне (glue)', 'Name server addresses in the parent zone (glue)'), P('есть', 'present'), P('Обязательны: серверы внутри самого домена', 'Required: the servers are inside the domain itself')),
        ('ns', 'ok', P('Передача зоны посторонним (AXFR)', 'Zone transfer to strangers (AXFR)'), P('закрыта', 'closed'), P('Список записей не скачать', 'The record list cannot be downloaded')),
        ('soa', 'ok', P('Номер версии зоны', 'Zone serial'), '2026121501', P('Одинаков на обоих серверах', 'Same on both servers')),
        ('soa', 'ok', P('Срок жизни зоны без главного сервера', 'Zone lifetime without the primary'), P('1 209 600 с, 14 дней', '1,209,600 s, 14 days'), P('Запаса хватит на починку', 'Enough time for a repair')),
        ('soa', 'ok', P('Кеш ответа «записи нет»', '“No such record” cache'), P('3600 с, 1 час', '3600 s, 1 hour'), P('Новая запись появится не позже чем через час', 'A new record shows up within an hour')),
        ('web', 'ok', 'A', '192.0.2.10', P('Сайт доступен по IPv4', 'The site is reachable over IPv4')),
        ('web', 'ok', 'AAAA', '2001:db8::10', P('Сайт доступен по IPv6', 'The site is reachable over IPv6')),
        ('web', 'ok', 'CAA', '0 issue "letsencrypt.org"', P('Другой центр сертификат не выпустит', 'No other authority can issue a certificate')),
        ('mail', 'ok', 'MX', '10 mx1, 20 mx2', P('Есть запасной сервер', 'There is a backup server')),
        ('mail', 'ok', P('MX указывает на имя, не на CNAME', 'MX points to a host, not a CNAME'), P('да', 'yes'), P('Иначе часть писем терялась бы', 'Otherwise some mail would be lost')),
        ('mail', 'ok', 'SPF', 'v=spf1 mx -all', P('Чужие серверы запрещены', 'Other servers are forbidden')),
        ('mail', 'ok', P('Запросов DNS в SPF', 'DNS lookups in SPF'), P('1 из 10', '1 of 10'), P('Больше 10 ломают проверку', 'More than 10 breaks the check')),
        ('mail', 'warn', 'DMARC', 'v=DMARC1; p=none', P('Подделки доходят, отчетов нет', 'Forgeries arrive and there are no reports')),
        ('mail', 'info', 'MTA-STS, TLS-RPT', P('не найдены', 'not found'), P('Шифрование входящей почты не обязательно', 'Incoming mail encryption is not enforced')),
        ('sec', 'ok', 'DNSSEC', P('подпись верна', 'valid signature'), P('Ответ не подменить по дороге', 'Answers cannot be forged in transit')),
        ('sec', 'ok', P('Запись DS в зоне выше', 'DS record in the parent zone'), P('есть', 'present'), P('Цепочка доверия не прервана', 'The chain of trust is complete')),
    ],
    groups=dict(ns=P('Серверы зоны', 'Name servers'), soa=P('Зона', 'Zone'), web=P('Сайт', 'Site'), mail=P('Почта', 'Mail'), sec='DNSSEC'))

DEEP['speed'] = dict(
    plan=[
        ('now', 'h', P('Дайте приоритет главной картинке', 'Prioritise the main image'), P('Она ждет своей очереди 1,7 с. Сообщите браузеру, что она важна, и уберите у нее loading="lazy".', 'It waits 1.7 s for its turn. Tell the browser it matters and remove loading="lazy" from it.'), '<img src="hero.jpg" width="1200" height="640"\n     fetchpriority="high" alt="…">', P('Повторный замер: ожидание LCP меньше 0,8 с', 'Test again: LCP wait under 0.8 s'), sec(0.9)),
        ('now', 'm', P('Включите Brotli для CSS и JS', 'Turn on Brotli for CSS and JS'), P('Скрипты и стили сейчас сжаты gzip. Brotli уменьшит их еще на 15–20%. Нужен модуль ngx_brotli.', 'Scripts and styles use gzip now. Brotli makes them 15–20% smaller. It needs the ngx_brotli module.'), 'brotli on;\nbrotli_comp_level 5;\nbrotli_types text/css application/javascript application/json image/svg+xml;', "curl -sI -H 'Accept-Encoding: br' https://@H/app.css | grep -i content-encoding", sec(0.3)),
        ('now', 'm', P('Подключите шрифт заранее', 'Preload the font'), P('Браузер узнает о шрифте только из CSS. С preload он начнет качать его сразу.', 'The browser learns about the font only from CSS. With preload it starts at once.'), '<link rel="preload" href="/fonts/main.woff2" as="font" type="font/woff2" crossorigin>', "curl -s https://@H | grep 'rel=\"preload\"'", sec(0.2)),
        ('week', 'h', P('Переведите картинки в WebP', 'Convert images to WebP'), P('Картинки весят 1,4 МБ, это 58% страницы. Главную уменьшите с 640 до 150 КБ и поменяйте адрес в img.', 'Images weigh 1.4 MB, 58% of the page. Cut the main one from 640 to 150 KB and update the img address.'), 'cwebp -q 78 -resize 1200 0 hero.jpg -o hero.webp', 'ls -lh hero.webp', sec(0.7)),
        ('week', 'h', P('Загружайте чат и счетчики после страницы', 'Load chat and analytics after the page'), P('Они держат экран 310 мс. После события load посетитель разницы не заметит.', 'They block the screen for 310 ms. After the load event visitors will not notice the difference.'), "addEventListener('load', function () {\n  var s = document.createElement('script');\n  s.src = '/js/chat.js';\n  document.head.append(s);\n});", P('Повторный замер: TBT меньше 200 мс', 'Test again: TBT under 200 ms'), sec(0.4)),
        ('week', 'l', P('Уберите лишний CSS', 'Remove unused CSS'), P('На первом экране нужна четверть app.css. Остальное вынесите в отдельный файл.', 'The first screen needs a quarter of app.css. Move the rest to a separate file.'), 'npx purgecss --css app.css --content "templates/**/*.html" --output dist/', P('Chrome DevTools, вкладка Coverage: лишнего меньше 30%', 'Chrome DevTools, Coverage tab: under 30% unused'), sec(0.2)),
        ('month', 'm', P('Разделите общий файл скриптов', 'Split the script bundle'), P('vendor.js грузится целиком на каждой странице. Тяжелые части подключайте там, где они нужны.', 'vendor.js loads in full on every page. Load heavy parts only where they are needed.'), "document.querySelector('.gallery')?.addEventListener('pointerenter',\n  () => import('/js/gallery.js'), { once: true });", P('vendor.js меньше 200 КБ', 'vendor.js is under 200 KB'), sec(0.5)),
        ('month', 'm', P('Отдавайте страницу из кеша', 'Serve the page from cache'), P('Сервер отвечает за 0,6 с. Для невошедших посетителей готовую страницу можно хранить 10 минут, корзину и кабинет исключите. Проверьте вход и корзину до выкладки.', 'The server answers in 0.6 s. Signed-out visitors can get a stored page for 10 minutes; leave out the cart and account. Test sign-in and the cart before release.'), P('# блок http\nfastcgi_cache_path /var/cache/nginx/pages levels=1:2 keys_zone=pages:20m inactive=30m;\n\n# блок server: подставьте имя своей cookie и адреса\nset $skip 0;\nif ($request_method = POST) { set $skip 1; }\nif ($http_cookie ~* "sess|sid|auth|cart") { set $skip 1; }\nif ($request_uri ~* "^/(cart|order|account|admin)") { set $skip 1; }\n\n# location, где работает PHP\nfastcgi_cache pages;\nfastcgi_cache_key "$scheme$request_method$host$request_uri";\nfastcgi_cache_valid 200 10m;\nfastcgi_cache_bypass $skip;\nfastcgi_no_cache $skip;', '# http block\nfastcgi_cache_path /var/cache/nginx/pages levels=1:2 keys_zone=pages:20m inactive=30m;\n\n# server block: use your own cookie name and addresses\nset $skip 0;\nif ($request_method = POST) { set $skip 1; }\nif ($http_cookie ~* "sess|sid|auth|cart") { set $skip 1; }\nif ($request_uri ~* "^/(cart|order|account|admin)") { set $skip 1; }\n\n# location that runs PHP\nfastcgi_cache pages;\nfastcgi_cache_key "$scheme$request_method$host$request_uri";\nfastcgi_cache_valid 200 10m;\nfastcgi_cache_bypass $skip;\nfastcgi_no_cache $skip;'), "curl -so /dev/null -w '%{time_starttransfer}\\n' https://@H", sec(0.3)),
        ('month', 'l', P('Раздавайте файлы через CDN', 'Serve files from a CDN'), P('Посетители далеко от сервера получат картинки и стили с ближайшего узла.', 'Visitors far from the server get images and styles from a nearby node.'), P('В панели CDN: источник https://@H, срок хранения /img/ и /fonts/ — 1 год', 'In the CDN panel: origin https://@H, keep /img/ and /fonts/ for 1 year'), 'curl -sI https://cdn.@H/img/logo.svg | grep -i age', sec(0.2)),
    ],
    plan_n=P('Экономия — оценка Lighthouse для примера. Складывать цифры нельзя: правки влияют друг на друга.', 'Savings are Lighthouse estimates for the sample. Do not add them up: fixes affect each other.'),
    tables=[(P('Телефон и компьютер рядом', 'Phone and desktop side by side'), [P('Метрика', 'Metric'), P('Телефон', 'Phone'), P('Компьютер', 'Desktop'), P('Хорошо', 'Good')], [
        (P('Балл Lighthouse', 'Lighthouse score'), '77', '94', P('от 90', '90 and up')), (P('LCP, главное содержимое', 'LCP, main content'), P('3,9 с', '3.9 s'), P('1,3 с', '1.3 s'), P('до 2,5 с, на компьютере до 1,2 с', 'under 2.5 s, 1.2 s on desktop')), (P('TBT, блокировка скриптами', 'TBT, script blocking'), P('310 мс', '310 ms'), P('70 мс', '70 ms'), P('до 200 мс, на компьютере до 150 мс', 'under 200 ms, 150 ms on desktop')),
        (P('CLS, сдвиги макета', 'CLS, layout shifts'), P('0,04', '0.04'), P('0,02', '0.02'), P('до 0,1', 'under 0.1')), (P('FCP, первый текст', 'FCP, first text'), P('2,1 с', '2.1 s'), P('0,8 с', '0.8 s'), P('до 1,8 с, на компьютере до 0,9 с', 'under 1.8 s, 0.9 s on desktop')), (P('Speed Index', 'Speed Index'), P('4,3 с', '4.3 s'), P('1,2 с', '1.2 s'), P('до 3,4 с, на компьютере до 1,3 с', 'under 3.4 s, 1.3 s on desktop'))])],
    checks=[
        ('img', 'bad', P('Приоритет главной картинки', 'Main image priority'), P('не задан, стоит lazy', 'not set, lazy is on'), P('Начинает грузиться на 2,3 с', 'Starts loading at 2.3 s')),
        ('img', 'warn', P('Современный формат', 'Modern format'), P('7 из 12 картинок в JPG', '7 of 12 images are JPG'), P('WebP легче примерно на треть', 'WebP is about a third lighter')),
        ('img', 'warn', P('Размер под экран', 'Sized for the screen'), P('hero.jpg 2400 px при показе 1200', 'hero.jpg is 2400 px, shown at 1200'), P('Лишние пиксели качает каждый', 'Everyone downloads extra pixels')),
        ('img', 'ok', P('Ширина и высота указаны', 'Width and height set'), P('у всех 12', 'all 12'), P('Страница не прыгает', 'The page does not jump')),
        ('js', 'warn', P('Файлы, которые держат показ', 'Files that block rendering'), P('5, из них app.css и vendor.js', '5, including app.css and vendor.js'), P('Экран пустой до 2,1 с', 'The screen is blank until 2.1 s')),
        ('js', 'warn', P('Сторонние скрипты', 'Third-party scripts'), P('chat.js, 2 счетчика', 'chat.js, 2 trackers'), P('Держат экран 310 мс', 'They block the screen for 310 ms')),
        ('js', 'warn', P('Неиспользуемый код', 'Unused code'), P('380 из 700 КБ', '380 of 700 KB'), P('Скачан, но не выполнен', 'Downloaded but never run')),
        ('js', 'ok', P('Код минифицирован', 'Code is minified'), P('да', 'yes'), P('Лишних пробелов нет', 'No extra whitespace')),
        ('srv', 'warn', P('Ответ сервера', 'Server response'), P('0,6 с', '0.6 s'), P('Хорошо до 0,6 с, запаса нет', 'Good is under 0.6 s, no headroom')),
        ('srv', 'warn', P('Сжатие', 'Compression'), 'gzip', P('Brotli сожмет сильнее', 'Brotli compresses better')),
        ('srv', 'ok', P('Протокол', 'Protocol'), 'HTTP/2', P('Файлы идут параллельно', 'Files load in parallel')),
        ('srv', 'ok', P('Срок хранения файлов', 'File cache lifetime'), P('30 дней', '30 days'), P('Повторный визит быстрее', 'Repeat visits are faster')),
        ('srv', 'bad', P('Ошибки загрузки', 'Failed requests'), 'icon-old.png, 404', P('Лишний запрос, удалите ссылку', 'A wasted request, remove the link')),
        ('fnt', 'warn', P('Шрифты', 'Fonts'), P('3 файла, 190 КБ, без preload', '3 files, 190 KB, no preload'), P('Текст перерисовывается', 'Text is redrawn')),
        ('fnt', 'ok', 'font-display', 'swap', P('Текст виден до загрузки шрифта', 'Text shows before the font loads')),
        ('dom', 'ok', P('Элементов на странице', 'Elements on the page'), '940', P('Хорошо до 1400', 'Good is under 1,400')),
    ],
    groups=dict(img=P('Картинки', 'Images'), js=P('Скрипты и стили', 'Scripts and CSS'), srv=P('Сервер', 'Server'), fnt=P('Шрифты', 'Fonts'), dom=P('Разметка', 'Markup')))

DEEP['whois'] = dict(
    plan=[
        ('now', 'h', P('Проверьте вход через Госуслуги', 'Confirm the owner’s email'), P('С 1 сентября 2026 года домены .ru, .рф и .su продлевают только с ним. Данные у регистратора и на Госуслугах должны совпадать.', 'The registrar asks you to confirm contact details. If you ignore the message, it can suspend the domain.'), P('Кабинет регистратора → Данные владельца → Идентификация', 'Registrar account → Contact details → Verify email'), P('Статус «Идентифицирован», срок указан', 'The status says “Verified”'), P('домен можно продлить', 'the domain stays active')),
        ('now', 'h', P('Включите двухфакторный вход у регистратора', 'Turn on two-factor sign-in at the registrar'), P('Кто вошел в кабинет, тот управляет доменом, сайтом и почтой.', 'Whoever gets into the account controls the domain, the site and the mail.'), P('Кабинет регистратора → Безопасность → Двухфакторный вход', 'Registrar account → Security → Two-factor sign-in'), P('При входе просят код', 'Sign-in asks for a code'), P('домен не угнать по паролю', 'a stolen password is not enough')),
        ('week', 'm', P('Включите автопродление', 'Turn on auto-renewal'), P('Продление откроется 13.01.2027. Держите деньги на счете: без них автопродление не сработает.', 'Renewal is due by 14 Mar 2027. Keep a valid card on file: auto-renewal fails without it.'), P('Кабинет регистратора → Домены → Автопродление', 'Registrar account → Domains → Auto-renew'), P('У домена стоит «Автопродление»', 'The domain shows “Auto-renew on”'), P('срок не пропустить', 'no missed date')),
        ('week', 'm', P('Попросите запрет на перенос', 'Check the transfer lock'), P('Домен не уведут к другому регистратору без вашего решения.', 'It is on now. After any change at the registrar make sure it came back.'), P('Кабинет регистратора → Домены → Запрет переноса', 'Registrar account → Domains → Transfer lock'), P('В кабинете указано «Перенос запрещен»', 'WHOIS shows clientTransferProhibited'), ''),
        ('month', 'm', P('Разнесите серверы DNS', 'Spread your name servers'), P('ns1 и ns2 находятся внутри самого домена и в одной сети. При сбое пропадут сайт и почта.', 'ns1 and ns2 are inside the domain itself and share one network. A failure takes down the site and mail.'), 'dig +short A ns1.@H ns2.@H', P('Адреса из разных сетей', 'Addresses from different networks'), ''),
        ('month', 'l', P('Укажите общую почту компании', 'Use a shared company mailbox'), P('Сотрудник уволится, а письма о продлении продолжат приходить.', 'People leave, but renewal notices keep arriving.'), P('domains@@H вместо личного адреса', 'domains@@H instead of a personal address'), P('Письмо-подтверждение пришло', 'The confirmation email arrived'), ''),
    ],
    plan_n=P('Названия разделов в кабинете у регистраторов отличаются.', 'Menu names differ between registrars.'),
    tables=[(P('Даты домена', 'Domain dates'), [P('Дата', 'Date'), P('Что произойдет', 'What happens'), P('Что сделать', 'What to do')], [
        (P('13.01.2027', '13 Jan 2027'), P('60 дней до конца, продление открыто', '60 days left'), P('Продлить на год', 'Renew for a year')), (P('12.02.2027', '12 Feb 2027'), P('30 дней до конца', '30 days left'), P('Проверить, что оплата прошла', 'Check that the payment went through')), (P('28.02.2027', '28 Feb 2027'), P('14 дней до конца', '14 days left'), P('Последний спокойный срок', 'Last comfortable date')),
        (P('14.03.2027', '14 Mar 2027'), P('Оплаченный срок закончился', 'The paid term ends'), P('Продлить в тот же день', 'Renew the same day')), (P('13.04.2027', '13 Apr 2027'), P('Последний день для прежнего владельца', 'Grace period may still be open'), P('После этого домен не вернуть', 'Ask the registrar for its exact terms')), (P('15.04.2027', '28 Apr 2027'), P('Домен свободен для всех', 'Grace period ends at the latest'), P('Регистрировать заново, если успеете', 'Next is redemption, which costs more'))])],
    checks=[
        ('term', 'ok', P('До конца срока', 'Time left'), P('82 дня', '82 days'), P('Запас есть, порог внимания 60 дней', 'Fine, watch out below 60 days')),
        ('term', 'ok', P('Возраст домена', 'Domain age'), P('12 лет и 9 месяцев', '12 years and 9 months'), P('Непрерывно с 14.03.2014', 'Continuous since 14 Mar 2014')),
        ('term', 'info', P('Срок оплаты', 'Paid term'), P('1 год', '1 year'), P('В зоне .ru больше нельзя', 'Generic zones allow up to 10 years')),
        ('own', 'ok', P('Данные владельца', 'Owner details'), P('VERIFIED', 'hidden'), P('Регистратор их проверил', 'The registry hides them, which is normal')),
        ('own', 'info', P('Имя владельца', 'Owner name'), P('скрыто, частное лицо', 'not shown'), P('Домен компании лучше записать на компанию', 'Register a company domain to the company')),
        ('own', 'ok', P('Связь с владельцем', 'Contact'), P('форма регистратора', 'abuse@registrar.example'), P('Письмо передаст регистратор', 'Complaints go to the registrar')),
        ('st', 'ok', P('Регистрация', 'Registration'), P('REGISTERED', 'active'), P('Домен занят и действует', 'The domain is taken and active')),
        ('st', 'ok', P('Делегирование', 'Delegation'), P('DELEGATED', 'yes'), P('Сайт и почта могут работать', 'The site and mail can work')),
        ('st', P('info', 'ok'), P('Запрет переноса', 'Transfer lock'), P('реестр .ru не показывает', 'clientTransferProhibited'), P('Проверьте в кабинете регистратора', 'The domain cannot be moved away')),
        ('dns', 'ok', P('Число серверов DNS', 'Number of name servers'), '2', P('Нужно не меньше двух', 'At least two are needed')),
        ('dns', 'info', P('Где стоят серверы DNS', 'Where the name servers are'), P('внутри самого домена', 'inside the domain itself'), P('Зависят от того же домена', 'They depend on the same domain')),
        ('dns', 'ok', P('Серверы DNS отвечают', 'Name servers respond'), P('оба', 'both'), P('Записи домена доступны', 'The records are reachable')),
    ],
    groups=dict(term=P('Срок', 'Term'), own=P('Владелец', 'Owner'), st=P('Статусы', 'Statuses'), dns='DNS'))

DEEP['ping'] = dict(
    plan=[
        ('now', 'm', P('Повторите замер сотней пакетов в час пик', 'Repeat with 100 packets at peak time'), P('Один пакет из десяти задержался до 38 мс. По десяти пакетам не понять, случайность это или перегрузка канала.', 'One packet of ten took 38 ms. Ten packets cannot tell chance from congestion.'), P('ping -c 100 @H        # Linux, macOS\nping -n 100 @H        # Windows', 'ping -c 100 @H        # Linux, macOS\nping -n 100 @H        # Windows'), P('Потерь меньше 1%, разброс меньше 10 мс', 'Loss under 1%, spread under 10 ms'), ''),
        ('week', 'm', P('Посмотрите маршрут по узлам', 'Look at the route hop by hop'), P('Если скачки повторятся, маршрут покажет, где они начинаются: у хостера, у провайдера или между ними.', 'If the spikes repeat, the route shows where they start: at the host, at your provider or in between.'), 'mtr -rwc 100 @H', P('Потери на последнем узле 0%. Потери только в середине не страшны', '0% loss at the last hop. Loss only in the middle is harmless'), ''),
        ('week', 'l', P('Проверьте, отвечает ли сам сайт', 'Check that the site itself answers'), P('Ping говорит о сервере, а не о сайте. Время до первого байта покажет, что видит посетитель.', 'Ping is about the server, not the site. Time to first byte shows what a visitor gets.'), "curl -so /dev/null -w 'dns %{time_namelookup}  tcp %{time_connect}  ttfb %{time_starttransfer}\\n' https://@H", P('tcp минус dns около 0,024 с, ttfb меньше 0,6 с', 'tcp minus dns is about 0.024 s, ttfb under 0.6 s'), ''),
        ('month', 'l', P('Настройте оповещение о потерях', 'Set up a loss alert'), P('19.12.2026 связь терялась 6 минут, разовая проверка такое не поймает.', 'On 19 Dec 2026 packets were lost for 6 minutes; a one-off check misses that.'), P('Порог: потери больше 5% две проверки подряд', 'Threshold: loss above 5% in two checks in a row'), P('Пришло пробное уведомление', 'The test alert arrived'), ''),
    ],
    plan_n=P('Срочных правок нет: связь ровная, потерь не было.', 'Nothing urgent: the connection is steady with no loss.'),
    tables=[(P('Каждый пакет', 'Every packet'), [P('Пакет', 'Packet'), P('Задержка', 'Latency'), P('Скачок от прошлого', 'Change from the last')], [
        (str(k + 1), P(f'{v} мс', f'{v} ms'), '—' if not k else P(f'{abs(v - r[k - 1])} мс', f'{abs(v - r[k - 1])} ms')) for r in [[21, 22, 24, 21, 38, 22, 23, 21, 22, 26]] for k, v in enumerate(r)])],
    checks=[
        ('net', 'ok', P('Потери', 'Loss'), P('0%, вернулись 10 из 10', '0%, 10 of 10 returned'), P('Норма до 1%', 'Up to 1% is normal')),
        ('net', 'ok', P('Средняя задержка', 'Average latency'), P('24 мс', '24 ms'), P('Хорошо до 50 мс', 'Good is under 50 ms')),
        ('net', 'ok', P('Джиттер', 'Jitter'), P('5,2 мс', '5.2 ms'), P('Для звонков нужно до 30 мс', 'Calls need under 30 ms')),
        ('net', 'info', P('Самый медленный пакет', 'Slowest packet'), P('38 мс, пятый', '38 ms, the fifth'), P('В 1,6 раза выше среднего, один раз', '1.6 times the average, once')),
        ('net', 'ok', 'MOS', P('4,39 из 5', '4.39 of 5'), P('Собеседники не заметят проблем', 'Callers will not notice a problem')),
        ('port', 'ok', '443, HTTPS', P('открыт', 'open'), P('Сайт доступен', 'The site is reachable')),
        ('port', 'ok', '80, HTTP', P('открыт', 'open'), P('Нужен для перехода на HTTPS', 'Needed to redirect to HTTPS')),
        ('port', 'ok', '22, SSH', P('закрыт', 'closed'), P('Вход для администратора не виден', 'Admin access is not exposed')),
        ('port', 'ok', '3306, MySQL', P('закрыт', 'closed'), P('База данных снаружи недоступна', 'The database is not reachable from outside')),
    ],
    groups=dict(net=P('Связь', 'Connection'), port=P('Порты', 'Ports')))

DEEP['ssl'] = dict(
    plan=[
        ('now', 'm', P('Увеличьте срок HSTS до года', 'Raise HSTS to one year'), P('Сейчас браузер помнит про HTTPS один день. Если человек зайдет через неделю, первый запрос может уйти без защиты.', 'Browsers remember HTTPS for one day. If someone returns a week later, the first request may go unprotected.'), 'add_header Strict-Transport-Security "max-age=31536000" always;', curl('strict-transport'), P('до A+, 97 из 100', 'to A+, 97 of 100')),
        ('now', 'm', P('Убедитесь, что продление работает само', 'Make sure renewal runs on its own'), P('Сертификат закончится 30.01.2027. Let’s Encrypt обычно продлевает за 30 дней, то есть 31.12.2026.', 'The certificate ends on 30 Jan 2027. Let’s Encrypt clients usually renew 30 days ahead, on 31 Dec 2026.'), 'systemctl list-timers | grep certbot\ncertbot renew --dry-run', P('Пробное продление прошло без ошибок', 'The dry run finishes without errors'), P('сайт не отключится', 'no outage')),
        ('week', 'm', P('Перезагружайте nginx после продления', 'Reload nginx after renewal'), P('Частая причина аварии: новый файл уже на диске, а сервер отдает старый сертификат.', 'A common cause of outages: the new file is on disk while the server still sends the old certificate.'), 'certbot reconfigure --cert-name @H --deploy-hook "systemctl reload nginx"', 'openssl s_client -connect @H:443 -servername @H </dev/null 2>/dev/null | openssl x509 -noout -dates', ''),
        ('month', 'l', P('Продлите HSTS на поддомены', 'Extend HSTS to subdomains'), P('Сначала проверьте, что каждый поддомен открывается по HTTPS. Прежнюю строку замените. Preload — отдельное решение: выйти из списка браузеров можно только через месяцы.', 'First check that every subdomain opens over HTTPS. Replace the old line. Preload is a separate decision: leaving the browser list takes months.'), 'add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;', curl('strict-transport'), ''),
        ('month', 'l', P('Следите за выпуском чужих сертификатов', 'Watch for certificates you did not order'), P('За год в журналах 7 сертификатов от одного издателя. Восьмой от другого центра будет поводом разобраться.', 'The logs show 7 certificates this year from one issuer. One from another authority is a reason to look closer.'), '@H. 3600 IN CAA 0 iodef "mailto:admin@@H"', 'dig +short CAA @H', ''),
    ],
    plan_n=P('Строку HSTS заменяйте, а не добавляйте вторую: браузер учтет только первую. Если в location есть свой add_header, повторите ее там. Шифр AES-128 надежен. Три балла за AES-256 на защиту почти не влияют, поэтому менять шифры не советуем.', 'Replace the HSTS line, do not add a second one: browsers use only the first. If a location has its own add_header, repeat the line there. AES-128 is solid. The 3 points for AES-256 hardly change security, so we do not advise switching ciphers.'),
    tables=[],
    checks=[
        ('crt', 'ok', P('Срок действия', 'Validity'), P('46 дней, до 30.01.2027', '46 days, until 30 Jan 2027'), P('30 из 30. Продлить до 31.12.2026', '30 of 30. Renew by 31 Dec 2026')),
        ('crt', 'ok', P('Имя совпадает', 'Name matches'), P('example.ru, www.example.ru', 'example.com, www.example.com'), P('10 из 10. Оба адреса в сертификате', '10 of 10. Both names are covered')),
        ('crt', 'ok', P('Ключ', 'Key'), P('EC 256 бит', 'EC 256-bit'), P('15 из 15. Равен RSA 3072 бит', '15 of 15. Equal to RSA 3072-bit')),
        ('crt', 'ok', P('Подпись', 'Signature'), 'ECDSA-SHA384', P('Надежная, SHA-1 нет', 'Strong, no SHA-1')),
        ('crt', 'info', P('Тип', 'Type'), 'DV', P('Проверен домен, но не компания', 'The domain is validated, not the company')),
        ('chn', 'ok', P('Цепочка', 'Chain'), P('полная, 3 сертификата', 'complete, 3 certificates'), P('5 из 5. Старые телефоны не ругаются', '5 of 5. Older phones do not complain')),
        ('chn', 'ok', P('Корневой центр', 'Root authority'), 'ISRG Root X2', P('Есть в хранилищах браузеров', 'Present in browser stores')),
        ('chn', 'ok', P('Отзыв', 'Revocation'), P('не отозван, список CRL', 'not revoked, CRL'), P('OCSP нет, для Let’s Encrypt это норма', 'No OCSP, normal for Let’s Encrypt')),
        ('con', 'ok', P('Протоколы', 'Protocols'), 'TLS 1.3, TLS 1.2', P('20 из 20. Старые версии выключены', '20 of 20. Legacy versions are off')),
        ('con', 'info', P('Шифр', 'Cipher'), 'TLS_AES_128_GCM_SHA256', P('7 из 10. Это норма, менять не нужно', '7 of 10. This is fine, no change needed')),
        ('con', 'ok', 'Forward secrecy', P('есть', 'yes'), P('Старый трафик не расшифровать по ключу', 'Past traffic stays private if the key leaks')),
        ('con', 'warn', 'HSTS', 'max-age=86400', P('5 из 10. Срок 1 день, нужен год', '5 of 10. One day, a year is needed')),
        ('iss', 'ok', 'CAA', 'letsencrypt.org', P('Другой центр сертификат не выпустит', 'No other authority can issue')),
        ('iss', 'ok', P('Журналы CT', 'CT logs'), P('7 за год, 1 издатель', '7 this year, 1 issuer'), P('Чужих сертификатов не видно', 'No unexpected certificates')),
    ],
    groups=dict(crt=P('Сертификат', 'Certificate'), chn=P('Доверие', 'Trust'), con=P('Соединение', 'Connection'), iss=P('Выпуск', 'Issuance')))

# подписи блоков
T = dict(
    h=P('План правок: что, зачем и как проверить', 'Fix plan: what, why and how to verify'),
    p=P('Команды и строки готовы к копированию. Начните сверху: там больше пользы за меньшее время.', 'Commands and lines are ready to copy. Start at the top: more benefit for less time.'),
    how=P('Как сделать', 'How to do it'), chk=P('Как проверить', 'How to verify'),
    a_h=P('Все проверки', 'All checks'), a_p=P('Что нашли и что это значит. Строки с замечаниями стоят первыми.', 'What we found and what it means. Rows that need attention come first.'),
    f_l=P('Показать', 'Show'), f_all=P('Все', 'All'), f_iss=P('Замечания', 'Issues'), f_info=P('Советы', 'Tips'), f_ok=P('В порядке', 'Passed'),
    n=P('Показано: {n}', 'Shown: {n}'), all_o=P('Раскрыть все шаги', 'Expand all steps'), all_c=P('Свернуть все шаги', 'Collapse all steps'),
    a_more=P('Показать все проверки: {n}', 'Show all {n} checks'),
    cols=[P('Проверка', 'Check'), P('Нашли', 'Found'), P('Что это значит', 'What it means')],
    st=dict(ok=P('в порядке', 'passed'), warn=P('замечание', 'needs work'), bad=P('ошибка', 'failed'), info=P('совет', 'tip')))


# единый отчет
X = dict(
    btn=P('Выгрузить полный отчет', 'Download full report'), lock=P('Полный отчет в PDF', 'Full PDF report'),
    h=P('Весь отчет одним файлом', 'The whole report in one file'),
    p=P('PDF для руководителя, подрядчика или клиента: все данные этой страницы, план правок с кодом и проверкой, история.', 'A PDF for a manager, contractor or client: everything on this page, the fix plan with code and checks, and the history.'),
    li=[P('Сводка на одной странице: оценка и что делать первым', 'One-page summary: the result and what to do first'), P('План правок с кодом и способом проверки', 'Fix plan with code and a way to verify'), P('Все проверки с найденными значениями', 'All checks with the values found'), P('История и границы проверки. План от ИИ добавим в оплаченный период', 'History and limits of the check. The AI plan is added in a paid period')],
    pdf=P('Скачать PDF', 'Download PDF'), csv=P('Таблица CSV', 'CSV table'), web=P('Открыть в браузере', 'Open in browser'),
    logo=P('С тарифа «Капитан» в отчете будет ваш логотип вместо логотипа Enterno.', 'From the Captain plan your logo replaces the Enterno logo.'),
    no_p=P('Полный отчет входит во все платные тарифы. На бесплатном доступны эта страница и ссылка на нее.', 'The full report is part of every paid plan. The free plan includes this page and a link to it.'),
    ex=P('Посмотреть пример PDF', 'See a sample PDF'), plans=P('Сравнить тарифы', 'Compare plans'))


def loc(x, i, host):
    """P → нужный язык, @H → домен примера, рекурсивно."""
    if isinstance(x, P):
        x = x[i]
    if isinstance(x, str):
        return x.replace('@H', host)
    if isinstance(x, dict):
        return {k: loc(v, i, host) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return type(x)(loc(v, i, host) for v in x)
    return x


sm = lambda n: build.ico(n, 'ico ico--sm')
ICO = dict(ok='circle-check', warn='alert-triangle', bad='x', info='lightbulb')
ORDER = ('bad', 'warn', 'info', 'ok')
ICONS = ['copy', 'chevron-down', 'download', 'file-text', 'lock', 'eye', 'list-checks', *ICO.values(), *fx.ICONS]


def copy(i, s):
    return f'<button class="btn btn--ghost btn--sm" type="button" data-copy="{i}" data-done="{e(s["copied"])}" data-fail="{e(s["copy_fail"])}">{sm("copy")}<span>{e(s["copy"])}</span></button>'


def foot(n, i, task, s):
    """Под шагом: отметка «Сделано» (хранит браузер) и задание текстом для исполнителя."""
    return (f'<div class="fxs__f"><label class="fxs__d"><input type="checkbox" data-tick><span>{e(fx.W["done"][i])}</span></label>'
            f'<pre id="tk-{n}" hidden>{e(task)}</pre>{copy(f"tk-{n}", s | {"copy": fx.W["task"][i]})}</div>')


def plan_html(d, t, phase, s=None, key='', i=0, host=''):
    """Список правок: слева что и зачем, справа код и проверка. s — подписи кнопок; без них (в PDF) кнопок нет."""
    out, n = '', 0
    for ph, title in phase.items():
        rows = [r for r in d['plan'] if r[0] == ph]
        if not rows:
            continue
        li = ''
        for _p, sev, h, why, code, chk, gain in rows:
            n += 1
            g = f'<span class="dpl__g">{e(gain)}</span>' if gain else ''
            steps, meta, task = fx.steps_html(key, n - 1, i, host, h, why, code, chk, f'dp-{n}', (lambda x: copy(x, s)) if s else None)
            if s:  # страница: шаг сворачивается, в строке видно важность, действие и эффект
                li += (f'<li class="dpl__s1" data-step><details{" open" if n == 1 else ""}><summary><span class="dsv dsv--{sev}">{e(t["sev"][sev])}</span><h4>{n}. {e(h)}</h4>{g}{build.ico("chevron-down", "ico ico--sm chev")}</summary>'
                       f'<div class="dpl__b"><div class="dpl__w"><p>{e(why)}</p>{meta}</div><div>{steps}{foot(n, i, task, s)}</div></div></details></li>')
                continue
            li += f'<li class="dpl__i"><div><p class="dpl__m"><span class="dsv dsv--{sev}">{e(t["sev"][sev])}</span>{g}</p><h4>{n}. {e(h)}</h4><p>{e(why)}</p>{meta}</div><div>{steps}</div></li>'
        out += f'<h3 class="dpl__ph">{e(title)}</h3><ol class="dpl">{li}</ol>'
    return out + (f'<p class="dpl__n">{e(d["plan_n"])}</p>' if d.get('plan_n') else '')


def table(cap, cols, rows, cls=''):
    head = ''.join(f'<th scope="col">{e(c)}</th>' for c in cols)
    body = ''.join('<tr><th scope="row">' + e(r[0]) + '</th>' + ''.join(f'<td data-l="{e(cols[k + 1])}">{e(c)}</td>' for k, c in enumerate(r[1:])) + '</tr>' for r in rows)
    return f'<div class="cmp dt {cls}"><table><caption class="sr">{e(cap)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def tables_html(d):
    return ''.join(f'<div class="frame dtf"><h3 class="rp__h">{e(h)}</h3>{table(h, cols, rows)}</div>' for h, cols, rows in d['tables'])


def rows_html(d, t):
    out = ''
    for g, st, n, val, mean in sorted(d['checks'], key=lambda c: ORDER.index(c[1])):
        out += f'<tr data-st="{"iss" if st in ("bad", "warn") else st}"><th scope="row"><span class="dck dck--{st}">{sm(ICO[st])}<span>{e(n)}<small>{e(d["groups"][g])}</small></span></span><span class="dpill dpill--{st}">{e(t["pill"][st])}</span></th><td data-l="{e(t["cols"][1])}"><span class="dv">{e(val)}</span></td><td data-l="{e(t["cols"][2])}">{e(mean)}</td></tr>'
    return f'<div class="cmp dt dt--all"><table><caption class="sr">{e(t["a_h"])}</caption><thead><tr>' + ''.join(f'<th scope="col">{e(c)}</th>' for c in t['cols']) + f'</tr></thead><tbody>{out}</tbody></table></div>'


def checks_html(d, t):
    if not d['checks']:
        return ''
    cnt = lambda k: sum((('iss' if c[1] in ('bad', 'warn') else c[1]) == k) for c in d['checks'])
    seg = ''.join(f'<label class="tseg"><input type="radio" name="dck" value="{k}"{"" if k else " checked"}><span>{e(n)} <small>{cnt(k) if k else len(d["checks"])}</small></span></label>' for k, n in (('', t['f_all']), ('iss', t['f_iss']), ('info', t['f_info']), ('ok', t['f_ok'])) if not k or cnt(k))
    return f'<div class="frame dal" id="all" data-dck><h3 class="rp__h">{e(t["a_h"])}: {len(d["checks"])}</h3><p class="dpl__s">{e(t["a_p"])}</p><fieldset class="segs"><legend class="sr">{e(t["f_l"])}</legend>{seg}</fieldset><p class="sr" role="status" data-n="{e(t["n"])}"></p>{rows_html(d, t)}<p class="dal__m"><button class="btn btn--ghost" type="button" data-dck-more hidden>{e(t["a_more"].replace("{n}", str(len(d["checks"]))))}</button></p></div>'


def words(i):
    return loc(T, i, '') | {'sev': loc(SEV, i, ''), 'pill': loc(fx.PILL, i, '')}


def prog_html(i):
    w = {k: v[i] for k, v in fx.W.items()}
    return (f'<div class="fxp v-res" data-prog data-t="{e(w["prog"])}" hidden><p><b role="status"></b><span>{e(w["keep"])}</span></p><progress max="1" value="0" aria-label="{e(w["done"])}"></progress>'
            f'<p class="fxp__f" hidden>{sm("circle-check")}<span>{e(w["fin"])}</span><a class="btn btn--primary btn--sm" href="#check" data-recheck>{e(w["again"])}</a></p></div>')


def tally(key, i, host):
    d = loc(DEEP[key], i, host)
    return fx.tally_html(i, [c[1] for c in d['checks']], [r[1] for r in d['plan']])


def blocks(key, i, host, phase, s, offer=''):
    """(план, таблицы и все проверки) для страницы."""
    d, t = loc(DEEP[key], i, host), words(i)
    plan = f'<div class="frame dpw" id="plan"><div class="dpl__t"><h3 class="rp__h">{e(t["h"])}</h3><button class="btn btn--ghost btn--sm" type="button" data-dpl-all data-more="{e(t["all_o"])}" data-less="{e(t["all_c"])}" hidden>{e(t["all_o"])}</button></div><p class="dpl__s">{e(t["p"])}</p>{prog_html(i)}{plan_html(d, t, phase, s, key, i, host)}</div>{offer}'
    return plan, tables_html(d) + checks_html(d, t)


def files(key, i, host):
    base = f'reports/{key}-{("ru", "en")[i]}'
    return base, f'enterno-{key}' + ('' if key in SUBJ else f'-{host}')


def head_btn(key, i, host):
    x, (f, name) = loc(X, i, host), files(key, i, host)
    return (f'<li class="a-paid"><a class="btn btn--primary btn--sm" href="{f}.pdf" download="{name}.pdf">{sm("download")}<span>{e(x["btn"])}</span></a></li>'
            f'<li class="a-nopaid"><a class="btn btn--ghost btn--sm" href="#export">{sm("lock")}<span>{e(x["lock"])}</span></a></li>')


def export_html(key, i, host, pricing, reg):
    x, (f, name) = loc(X, i, host), files(key, i, host)
    li = ''.join(f'<li>{sm("circle-check")}<span>{e(v)}</span></li>' for v in x['li'])
    return f'''  <section class="sec v-res dex" id="export" aria-labelledby="ex-h"><div class="frame dex__f"><div><h2 id="ex-h">{e(x['h'])}</h2><p>{e(x['p'])}</p><ul>{li}</ul></div>
    <div class="dex__a"><div class="a-paid"><a class="btn btn--primary btn--lg" href="{f}.pdf" download="{name}.pdf">{sm('download')}<span>{e(x['pdf'])}</span></a><p class="dex__b"><a class="btn btn--ghost" href="{f}.csv" download="{name}.csv">{sm('list-checks')}<span>{e(x['csv'])}</span></a><a class="btn btn--ghost" href="{f}.html" target="_blank" rel="noopener">{sm('eye')}<span>{e(x['web'])}</span></a></p><p class="dex__n">{e(x['logo'])}</p></div>
      <div class="a-nopaid"><p class="dex__l">{sm('lock')}<span>{e(x['no_p'])}</span></p>{fx.unlock_html(i, '' if key in SUBJ else host, reg, pricing)}<p class="dex__b"><a class="btn btn--primary a-free" href="{pricing}">{e(x['plans'])}</a><a class="btn btn--ghost" href="{f}.pdf" target="_blank" rel="noopener">{sm('file-text')}<span>{e(x['ex'])}</span></a></p></div></div></div></section>
'''


def glue(x):
    """Число не отрывается от единицы на переносе строки. Код, скрипты и атрибуты не трогает."""
    parts = re.split(r'(<(?:pre|code|script|style|title|textarea|option)\b.*?</(?:pre|code|script|style|title|textarea|option)>|<[^>]+>)', x, flags=re.S)
    unit = r'(?<=\d) (?=(?:с|мс|КБ|МБ|ГБ|s|ms|KB|MB|GB)(?![\wА-я]))'
    return ''.join(p if k % 2 else re.sub(unit, '&nbsp;', p) for k, p in enumerate(parts))
