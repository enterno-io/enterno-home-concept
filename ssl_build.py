#!/usr/bin/env python3
"""Концепт страницы «Проверка SSL» enterno.io: ssl.html (RU) и ssl-en.html (EN).

Шапка, подвал и финальный блок те же, что у главной (build.shell, .fin копируется из главной как есть).
Форма отправляет домен на настоящую страницу enterno.io/ssl?url=. Отчет, браузеры и уведомления — вымышленный
пример для example.ru; поля и баллы взяты из ответа /api/ssl.php (calculateSslGrade, src/ssl.php:613).
Скрипт свой не нужен: форму, примеры адресов, копирование и подсветку карточек делает home.js.
"""
import json
import re
from html import escape as e

import build
import limits
import ssl_states
import tool_deep
from tool_seo_report import PHASE

LIFE = [(398, 'w398'), (200, 'w200'), (100, 'w100'), (47, 'w47')]

T = {
    'ru': dict(
        file='ssl.html', other='ssl-en.html',
        title='Проверка SSL-сертификата сайта онлайн: срок, цепочка, оценка A+…F — концепт enterno.io',
        desc='Проверка SSL-сертификата онлайн: срок действия, цепочка доверия, TLS, HSTS и оценка от A+ до F. Бесплатный мониторинг срока действия с уведомлениями в Telegram и на почту.',
        proto='Концепт страницы «Проверка SSL» enterno.io',
        proto_r='Отчет, браузеры и уведомления — вымышленный пример для example.ru. Поля и баллы как в ответе /api/ssl.php, тарифы с enterno.io на 15.12.2026.',
        crumbs=[('Главная', '/'), ('Инструменты', '/tools')], crumb='Проверка SSL', crumbs_aria='Навигационная цепочка',
        h1='Проверка SSL-сертификата сайта',
        lead='Покажем срок действия, цепочку доверия, протоколы TLS и HSTS и поставим оценку от A+ до F по открытой методологии. А когда сертификат начнет подходить к концу, мониторинг напишет в Telegram, Битрикс24 или на почту.',
        f_l='Домен или адрес сайта', f_ph='ваш-сайт.ru', f_btn='Проверить SSL', f_err='Введите домен, например example.ru',
        ex_l='Попробуйте:', ex=['enterno.io', 'ya.ru', 'gosuslugi.ru'], ex_aria='Подставить адрес {d}',
        f_hint='Без регистрации, проверка занимает несколько секунд.', or_mon='Сразу следить за сертификатом',
        trust=[('shield-check', 'Оценка A+…F по открытой методологии'), ('link-2', 'Отчет по ссылке'), ('code', 'JSON и бейдж для сайта')],
        sx_aria='Пример отчета для example.ru', tag='Пример',
        sx_st='Сертификат действителен', sx_by='Выдал Let’s Encrypt (E7), действует до 30.01.2027',
        score='{n} из 100',
        life_h='Срок жизни: 90 дней', life_left='46 дней до окончания',
        life_a='01.11.2026', life_b='30.01.2027', life_now='сегодня', life_renew='пора продлить, 31.12',
        life_sr='Выдан 1 ноября 2026, истекает 30 января 2027. Прошло 44 дня из 90. Продлить стоит после двух третей срока, 31 декабря: в этот же день придет первое напоминание, за 30 дней.',
        sx_ck=[('ok', 'Цепочка полная, 3 сертификата'), ('ok', 'TLS 1.3 и 1.2, старые версии выключены'),
               ('warn', 'HSTS на 1 день: минус 5 баллов'), ('ok', 'Имя совпадает: example.ru, www.example.ru')],
        sx_more='Весь отчет',

        rep_h='Что покажет проверка',
        rep_p='Так выглядит отчет. Каждый балл объяснен, а у каждой проблемы есть готовая настройка.',
        pts_h='Оценка', pts=[('Сертификат действителен', 30, 30), ('Имя совпадает с доменом', 10, 10), ('Ключ EC 256 бит', 15, 15),
                             ('TLS 1.3, старых версий нет', 20, 20), ('Шифр AES-128, это норма', 7, 10), ('Цепочка полная', 5, 5), ('HSTS: max-age 1 день', 5, 10)],
        fix_h='До A+ не хватает 3 баллов',
        fix_p='Включите HSTS хотя бы на год. После правки: 97 баллов и A+.',
        fix_code='add_header Strict-Transport-Security "max-age=31536000" always;',
        fix_note='nginx, блок server с listen 443. Замените прежнюю строку. includeSubDomains добавьте позже, когда все поддомены будут на HTTPS.',
        copy='Скопировать', copied='Скопировано', copy_fail='Выделено, нажмите Ctrl+C',
        meth='Как считаются баллы',
        chain_h='Цепочка доверия',
        chain=[('ISRG Root X2', 'Корневой, есть в хранилищах браузеров', ''),
               ('E7', 'Промежуточный, выдан Let’s Encrypt', ''),
               ('example.ru', 'Конечный, 01.11.2026 → 30.01.2027', 'leaf')],
        prot_h='Протоколы', prot=[('TLS 1.0', 0), ('TLS 1.1', 0), ('TLS 1.2', 1), ('TLS 1.3', 1)], on='включен', off='выключен',
        conn='Соединение: TLS 1.3, шифр TLS_AES_128_GCM_SHA256, forward secrecy есть.',
        facts_h='Детали',
        facts=[('Домены в сертификате', 'example.ru, www.example.ru'), ('Тип', 'DV, проверен только домен'), ('Ключ', 'EC 256 бит, подпись ECDSA-SHA384'),
               ('HSTS', 'max-age=86400, без includeSubDomains'), ('CAA', 'выпускать может только letsencrypt.org'),
               ('Журналы CT', '7 сертификатов на домен за год, 1 издатель'),
               ('Отзыв', 'по списку CRL. OCSP нет, для Let’s Encrypt это норма с мая 2025')],
        acts_h='С отчетом можно', acts=[('link-2', 'Отправить ссылкой'), ('braces', 'Скачать JSON'), ('shield-check', 'Поставить бейдж на сайт'), ('bell', 'Следить за изменениями')],

        bw_h='Откроется ли сайт в любом браузере',
        bw_p='Браузеры доверяют разным удостоверяющим центрам. С лета 2026 года часть российских сайтов работает только на сертификатах Минцифры, а их признают не все браузеры. Проверка покажет, кто из посетителей увидит ошибку.',
        bw_new='Новое в концепте',
        bt_h='Откроется в браузерах', bt_more='Браузеры и сертификат Минцифры',
        bw_cols=['Сайт и издатель', 'Chrome', 'Safari', 'Firefox', 'Яндекс Браузер'],
        bw_rows=[('example.ru', 'Let’s Encrypt', ['y', 'y', 'y', 'y']),
                 ('bank.example', 'НУЦ Минцифры', ['n', 'n', 'n', 'y'])],
        yes='откроется', no='ошибка «Подключение не защищено»',
        bw_note_h='Что изменилось в 2026 году',
        bw_note=[('Летом GlobalSign начал отзывать сертификаты российских компаний. В августе сайты Сбербанка, ВТБ, Альфа-Банка и ПСБ перестали открываться в зарубежных браузерах.',
                  'Inc. Russia', 'https://incrussia.ru/learn/pochemu-saity-s-rossiyskim-ssl-sertificatom-ne-rabotayit-i-chto-delat/'),
                 ('Chrome перестал доверять новым сертификатам Entrust с ноября 2024 года, Chunghwa и Netlock — с августа 2025-го.',
                  'Google', 'https://security.googleblog.com/2025/05/sustaining-digital-certificate-security-chrome-root-store-changes.html')],
        bw_link=('Как установить сертификат Минцифры', '/articles/russian-trusted-root-ca'),
        src='Источник:',

        lf_h='Сертификаты живут все меньше',
        lf_p='Предельный срок публичного сертификата сокращает CA/Browser Forum. Продлевать придется чаще, и если автопродление тихо сломается, сайт ляжет быстрее.',
        lf_cap='Максимальный срок действия публичного TLS-сертификата, дней',
        lf_rows=['до 15.03.2026', 'с 15.03.2026', 'с 15.03.2027', 'с 15.03.2029'], lf_now='сейчас', lf_days='дней',
        lf_src=('CA/Browser Forum, SC-081', 'https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/'),
        lf_facts=[('calendar', 'Let’s Encrypt переходит на 64 дня 10.02.2027 и на 45 дней 16.02.2028.', 'https://letsencrypt.org/2025/12/02/from-90-to-45/'),
                  ('mail-x', 'Let’s Encrypt с 4 июня 2025 года не присылает писем об истечении и советует сторонний мониторинг.', 'https://letsencrypt.org/2025/06/26/expiration-notification-service-has-ended/'),
                  ('shield', 'OCSP из сертификатов Let’s Encrypt убран в мае 2025-го, отзыв проверяется по CRL.', 'https://letsencrypt.org/2025/08/06/ocsp-service-has-reached-end-of-life/')],
        lf_src_l='Подробнее',
        lf_cta='Напоминать мне о сертификате',

        mon_h='Узнайте об истечении раньше посетителей',
        mon_p='Монитор проверяет сайт раз в 1–5 минут и следит за сертификатом. Предупреждения идут по лестнице, каждое приходит один раз.',
        lad=[('30', 'дней', 'Первое напоминание'), ('14', 'дней', 'Второе'), ('7', 'дней', 'Неделя до конца'),
             ('3', 'дня', 'Срочно'), ('1', 'день', 'Последний день'), ('0', '', 'Истек, сайт показывает ошибку')],
        lad_aria='Когда приходят предупреждения: за сколько дней до окончания',
        lad_x=[('route', 'Цепочка изменилась', 'Сообщим сразу, даже если срок в порядке.'),
               ('refresh-cw', 'Сертификат продлили', 'Инцидент закроется сам, тревога снимется.'),
               ('braces', 'Вебхуки', 'События ssl.expiring, ssl.expired и ssl.chain_changed для ваших систем.')],
        toast_h='Telegram, @enterno_monitor_bot',
        toast='example.ru: SSL-сертификат истекает через 7 дней, 30.01.2027. Выдал Let’s Encrypt. Новый сертификат пока не появился.',
        ch_p='Каналы подключаются на любом тарифе, включая бесплатный.',
        mon_cta='Следить за сертификатом бесплатно', mon_cta2='Как работает мониторинг',

        pl_h='SSL-мониторинг бесплатный. Что дают платные тарифы',
        pl_p='Срок, цепочку и смену сертификата мы проверяем на любом тарифе, включая «Разведчик». Платные — про остальное: AI-разбор проверок, проверки чаще и из 12 точек, отчеты для клиентов и статус-страница под вашим брендом.',
        pl_rows=['Цена в месяц', 'Мониторов', 'Частота проверки', 'Точки проверки', 'История', 'AI-разбор проверок', 'Наблюдений за результатами проверок', 'Статус-страница', 'Отчеты', 'Команда'],
        pl_vals=[['1', '1', 'до 12', 'до 12'], ['—', 'Есть', 'Есть', 'Есть'], ['3', '25', '100', '500'],
                 ['Есть', 'Есть', 'Без подписи Enterno', 'На своем домене'], ['—', 'PDF-экспорт', 'PDF-экспорт', 'PDF и White-label'], ['—', 'Доступ и журнал', 'До 5 человек', 'До 30, с ролями']],
        pl_every='раз в {m} мин', pl_hist='{d} дней', pl_pop='Популярный',
        pl_ctas=['Начать бесплатно', 'Выбрать', 'Попробовать 14 дней', 'Выбрать'],
        pl_all='Все тарифы и сравнение',
        pl_note='AI-разбор работает в оплаченный период, в пробные 14 дней не входит. Суточные лимиты AI и вебхуки через API — на странице тарифов.',

        er_h='Ошибки сертификата в браузере',
        er_p='Проверка покажет причину, а справочник подскажет, как ее устранить.',
        er=[('NET::ERR_CERT_DATE_INVALID', 'Сертификат истек или на устройстве неверное время.', '/s/ssl-error-err-cert-date-invalid'),
            ('NET::ERR_CERT_AUTHORITY_INVALID', 'Браузер не доверяет издателю или не хватает промежуточного сертификата.', '/s/ssl-error-err-cert-authority-invalid'),
            ('NET::ERR_CERT_COMMON_NAME_INVALID', 'Домена, который открыли, нет в сертификате.', '/s/ssl-error-err-cert-common-name-invalid'),
            ('NET::ERR_CERT_REVOKED', 'Издатель отозвал сертификат.', '/s/ssl-error-err-cert-revoked'),
            ('SEC_ERROR_UNKNOWN_ISSUER', 'Firefox не может построить цепочку до корня.', '/s/ssl-error-sec-error-unknown-issuer'),
            ('ERR_SSL_PROTOCOL_ERROR', 'Сервер и браузер не договорились о версии TLS.', '/s/ssl-error-err-ssl-protocol-error')],
        er_all='Все SSL-ошибки',

        cost_h='Чем оборачивается истекший сертификат',
        cost_p='Сертификаты истекают и у крупных компаний. Вот несколько публичных случаев.',
        cost=[('2018', 'O2 и Ericsson', 'Истек сертификат в оборудовании Ericsson. Около 32 млн абонентов O2 и операторов на ее сети остались без мобильного интернета.', 'Ofcom', 'https://www.ofcom.org.uk/siteassets/resources/documents/about-ofcom/bulletins/enforcement-bulletin/all-cases/cw_01235/decision-to-conclude-investigation---o2-network-outage'),
              ('2020', 'Microsoft Teams', 'Истек сертификат аутентификации, сервис был недоступен несколько часов.', 'The Register', 'https://www.theregister.com/2020/02/03/teams_down/'),
              ('2020', 'Spotify', 'Около 90 минут сбоя из-за истекшего wildcard-сертификата.', 'ThousandEyes', 'https://www.thousandeyes.com/blog/impacts-expired-tls-certificate'),
              ('2023', 'Starlink', 'Глобальный сбой на несколько часов: истекли сертификаты наземных станций.', 'DCD', 'https://www.datacenterdynamics.com/en/news/spacex-starlink-outage-caused-by-expired-ground-station-certificates')],

        cmp_h='Чем проверка enterno.io отличается',
        cmp_cols=['', 'Enterno.io', 'SSL Labs', 'SSL Shopper', 'crt.sh'],
        cmp_rows=[('Оценка сертификата и настройки', ['A+…F, 100 баллов', 'A+…F', 'n', 'n']),
                  ('Цепочка и пропущенный промежуточный', ['y', 'y', 'y', 'n']),
                  ('Сертификаты домена из журналов CT', ['y', 'n', 'n', 'y']),
                  ('Предупреждения об истечении', ['Telegram, Битрикс24 и еще 10 каналов', 'n', 'на почту', 'n']),
                  ('Перебор всех шифров и известных уязвимостей', ['n', 'y', 'n', 'n']),
                  ('Интерфейс на русском', ['y', 'n', 'n', 'n'])],
        cyes='есть', cno='нет',
        cmp_fair='SSL Labs проверяет глубже: перебирает все шифры и ищет известные уязвимости. Для аудита безопасности сверяйтесь с ним, а для ежедневного контроля и предупреждений подойдет enterno.io.',
        cmp_more=('Альтернативы SSL Labs', '/s/alternatives-ssllabs'),

        faq_h='Вопросы о проверке SSL', faq_ask='Не нашли ответ? Напишите нам:',
        faq=[('Как проверить SSL-сертификат сайта?', 'Введите домен в поле вверху страницы и нажмите «Проверить SSL». Через несколько секунд появятся оценка, срок действия, цепочка доверия, протоколы TLS и HSTS.'),
             ('Как считается оценка от A+ до F?', 'Из 100 баллов: действующий сертификат 30, совпадение имени 10, ключ 15, протоколы 20, шифр 10, полная цепочка 5, HSTS 10. A+ ставится от 95 баллов, A от 85, B от 70. Истекший сертификат всегда получает F.'),
             ('Почему в отчете нет OCSP?', 'Let’s Encrypt с мая 2025 года не указывает OCSP в сертификатах, отзыв проверяется по списку CRL. Для таких сертификатов отсутствие OCSP — норма, а не ошибка.'),
             ('За сколько дней придет предупреждение об истечении?', 'За 30, 14, 7, 3 и 1 день до окончания и в день истечения, каждое по одному разу. Если цепочка сертификатов изменилась, сообщим сразу.'),
             ('Откроется ли сайт с сертификатом Минцифры?', 'В Яндекс Браузере и Атоме — да. Chrome, Safari и Firefox без ручной установки корневого сертификата покажут ошибку. Если среди посетителей есть пользователи этих браузеров, нужен и международный сертификат.'),
             ('Как часто теперь продлевать сертификат?', 'С 15 марта 2026 года публичный сертификат живет не дольше 200 дней, с 15 марта 2027-го — 100 дней, с 15 марта 2029-го — 47. Let’s Encrypt сейчас выдает сертификаты на 90 дней и советует продлевать после двух третей срока.'),
             ('Проверка бесплатная?', 'Да, без регистрации. После регистрации можно бесплатно следить за 10 сайтами: монитор проверяет их раз в 5 минут и предупреждает об окончании сертификата.')],

        rel_h='Что еще проверить', rel=['/security', '/mixed-content', '/dns', '/subdomain-enum', '/redirects'],
        app_name='Проверка SSL-сертификата enterno.io',
        app_feats=['Срок действия сертификата', 'Цепочка доверия', 'Протоколы TLS', 'HSTS', 'CAA', 'Журналы Certificate Transparency', 'Оценка A+…F'],
    ),
    'en': dict(
        file='ssl-en.html', other='ssl.html',
        title='SSL Certificate Checker: expiry, chain and A+…F grade — enterno.io concept',
        desc='Check an SSL certificate online: expiry, chain of trust, TLS, HSTS and an A+ to F grade. Free expiry monitoring with alerts in Telegram, Slack or by email.',
        proto='Concept of the enterno.io SSL checker page',
        proto_r='The report, browsers and alerts are a made-up example for example.com. Fields and points match /api/ssl.php; plans as on enterno.io on 15.12.2026.',
        crumbs=[('Home', '/'), ('Tools', '/tools')], crumb='SSL check', crumbs_aria='Breadcrumb',
        h1='SSL certificate checker',
        lead='See the expiry date, chain of trust, TLS protocols and HSTS, with an A+ to F grade based on an open methodology. When the certificate gets close to expiry, monitoring alerts you in Telegram, Slack or by email.',
        f_l='Domain or website address', f_ph='your-site.com', f_btn='Check SSL', f_err='Enter a domain, for example example.com',
        ex_l='Try:', ex=['enterno.io', 'github.com', 'wikipedia.org'], ex_aria='Use {d}',
        f_hint='No sign-up, the check takes a few seconds.', or_mon='Watch the certificate right away',
        trust=[('shield-check', 'A+…F grade, open methodology'), ('link-2', 'Shareable report'), ('code', 'JSON and a site badge')],
        sx_aria='Example report for example.com', tag='Example',
        sx_st='Certificate is valid', sx_by='Issued by Let’s Encrypt (E7), valid until 30 Jan 2027',
        score='{n} of 100',
        life_h='Lifetime: 90 days', life_left='46 days left',
        life_a='1 Nov 2026', life_b='30 Jan 2027', life_now='today', life_renew='renew now, 31 Dec',
        life_sr='Issued on 1 November 2026, expires on 30 January 2027. 44 of 90 days have passed. Renew after two thirds of the lifetime, on 31 December: the first alert, 30 days ahead, arrives the same day.',
        sx_ck=[('ok', 'Chain complete, 3 certificates'), ('ok', 'TLS 1.3 and 1.2, legacy versions off'),
               ('warn', 'HSTS for 1 day: minus 5 points'), ('ok', 'Name matches: example.com, www.example.com')],
        sx_more='Full report',

        rep_h='What the check shows',
        rep_p='This is the report. Every point is explained, and every problem comes with a ready fix.',
        pts_h='Grade', pts=[('Certificate valid', 30, 30), ('Hostname matches', 10, 10), ('EC 256-bit key', 15, 15),
                            ('TLS 1.3, no legacy versions', 20, 20), ('AES-128 cipher, which is fine', 7, 10), ('Chain complete', 5, 5), ('HSTS: max-age 1 day', 5, 10)],
        fix_h='3 points short of A+',
        fix_p='Enable HSTS for at least a year. After the fix: 97 points and A+.',
        fix_code='add_header Strict-Transport-Security "max-age=31536000" always;',
        fix_note='nginx, the server block with listen 443. Replace the old line. Add includeSubDomains later, once every subdomain is on HTTPS.',
        copy='Copy', copied='Copied', copy_fail='Selected, press Ctrl+C',
        meth='How points are counted',
        chain_h='Chain of trust',
        chain=[('ISRG Root X2', 'Root, in browser trust stores', ''),
               ('E7', 'Intermediate, issued by Let’s Encrypt', ''),
               ('example.com', 'Leaf, 1 Nov 2026 → 30 Jan 2027', 'leaf')],
        prot_h='Protocols', prot=[('TLS 1.0', 0), ('TLS 1.1', 0), ('TLS 1.2', 1), ('TLS 1.3', 1)], on='on', off='off',
        conn='Connection: TLS 1.3, cipher TLS_AES_128_GCM_SHA256, forward secrecy on.',
        facts_h='Details',
        facts=[('Names in the certificate', 'example.com, www.example.com'), ('Type', 'DV, only the domain is validated'), ('Key', 'EC 256-bit, ECDSA-SHA384 signature'),
               ('HSTS', 'max-age=86400, no includeSubDomains'), ('CAA', 'only letsencrypt.org may issue'),
               ('CT logs', '7 certificates for the domain this year, 1 issuer'),
               ('Revocation', 'via CRL. No OCSP, which is normal for Let’s Encrypt since May 2025')],
        acts_h='With the report you can', acts=[('link-2', 'Share a link'), ('braces', 'Download JSON'), ('shield-check', 'Add a badge to your site'), ('bell', 'Watch for changes')],

        bw_h='Will every browser open the site',
        bw_p='Browsers trust different certificate authorities, and browsers drop authorities they stop trusting. The check shows which visitors will see an error.',
        bw_new='New in this concept',
        bt_h='Opens in browsers', bt_more='Why browsers differ',
        bw_cols=['Site and issuer', 'Chrome', 'Safari', 'Firefox', 'Yandex Browser'],
        bw_rows=[('example.com', 'Let’s Encrypt', ['y', 'y', 'y', 'y']),
                 ('bank.example', 'Russian Ministry of Digital Development CA', ['n', 'n', 'n', 'y'])],
        yes='opens', no='“Your connection is not private” error',
        bw_note_h='What changed recently',
        bw_note=[('Chrome stopped trusting new Entrust certificates in November 2024, and Chunghwa and Netlock in August 2025.',
                  'Google', 'https://security.googleblog.com/2025/05/sustaining-digital-certificate-security-chrome-root-store-changes.html'),
                 ('In summer 2026 GlobalSign began revoking certificates of Russian companies. In August several large Russian banks stopped opening in Chrome, Safari and Firefox.',
                  'Inc. Russia', 'https://incrussia.ru/learn/pochemu-saity-s-rossiyskim-ssl-sertificatom-ne-rabotayit-i-chto-delat/')],
        bw_link=('How to install the Russian root certificate', '/articles/russian-trusted-root-ca'),
        src='Source:',

        lf_h='Certificates live shorter and shorter',
        lf_p='The CA/Browser Forum keeps cutting the maximum lifetime of public certificates. You will renew more often, and a silently broken auto-renewal takes the site down sooner.',
        lf_cap='Maximum lifetime of a public TLS certificate, days',
        lf_rows=['before 15 Mar 2026', 'from 15 Mar 2026', 'from 15 Mar 2027', 'from 15 Mar 2029'], lf_now='now', lf_days='days',
        lf_src=('CA/Browser Forum, SC-081', 'https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/'),
        lf_facts=[('calendar', 'Let’s Encrypt moves to 64 days on 10 Feb 2027 and to 45 days on 16 Feb 2028.', 'https://letsencrypt.org/2025/12/02/from-90-to-45/'),
                  ('mail-x', 'Since 4 June 2025 Let’s Encrypt no longer emails expiry notices and suggests a third-party monitor.', 'https://letsencrypt.org/2025/06/26/expiration-notification-service-has-ended/'),
                  ('shield', 'Let’s Encrypt removed OCSP from its certificates in May 2025; revocation is checked via CRL.', 'https://letsencrypt.org/2025/08/06/ocsp-service-has-reached-end-of-life/')],
        lf_src_l='Read more',
        lf_cta='Remind me about my certificate',

        mon_h='Know about expiry before your visitors do',
        mon_p='The monitor checks the site every 1–5 minutes and watches the certificate. Alerts follow a ladder, and each one arrives once.',
        lad=[('30', 'days', 'First reminder'), ('14', 'days', 'Second'), ('7', 'days', 'One week left'),
             ('3', 'days', 'Urgent'), ('1', 'day', 'Last day'), ('0', '', 'Expired, the site shows an error')],
        lad_aria='When alerts arrive: days before expiry',
        lad_x=[('route', 'Chain changed', 'We tell you right away, even if the expiry date is fine.'),
               ('refresh-cw', 'Certificate renewed', 'The incident closes by itself.'),
               ('braces', 'Webhooks', 'ssl.expiring, ssl.expired and ssl.chain_changed events for your own systems.')],
        toast_h='Telegram, @enterno_monitor_bot',
        toast='example.com: the SSL certificate expires in 7 days, on 30 Jan 2027. Issued by Let’s Encrypt. No new certificate yet.',
        ch_p='Channels work on every plan, the free one included.',
        mon_cta='Watch the certificate for free', mon_cta2='How monitoring works',

        pl_h='SSL monitoring is free. What paid plans add',
        pl_p='Expiry, chain and certificate changes are watched on every plan, including Scout. Paid plans add the rest: AI reviews of checks, faster checks from 12 locations, client reports and a status page under your brand.',
        pl_rows=['Price per month', 'Monitors', 'Check interval', 'Check locations', 'History', 'AI review of checks', 'Watched check results', 'Status page', 'Reports', 'Team'],
        pl_vals=[['1', '1', 'up to 12', 'up to 12'], ['—', 'Yes', 'Yes', 'Yes'], ['3', '25', '100', '500'],
                 ['Yes', 'Yes', 'No Enterno badge', 'On your own domain'], ['—', 'PDF export', 'PDF export', 'PDF and white-label'], ['—', 'Access and audit log', 'Up to 5 people', 'Up to 30, with roles']],
        pl_every='every {m} min', pl_hist='{d} days', pl_pop='Popular',
        pl_ctas=['Start free', 'Choose', 'Try 14 days free', 'Choose'],
        pl_all='All plans and comparison',
        pl_note='AI reviews work in a paid period and are not part of the 14-day trial. Daily AI limits and API webhooks are on the pricing page.',

        er_h='Certificate errors in the browser',
        er_p='The check shows the cause, and the guide shows how to fix it.',
        er=[('NET::ERR_CERT_DATE_INVALID', 'The certificate has expired or the device clock is wrong.', '/s/ssl-error-err-cert-date-invalid'),
            ('NET::ERR_CERT_AUTHORITY_INVALID', 'The browser does not trust the issuer, or an intermediate certificate is missing.', '/s/ssl-error-err-cert-authority-invalid'),
            ('NET::ERR_CERT_COMMON_NAME_INVALID', 'The domain you opened is not in the certificate.', '/s/ssl-error-err-cert-common-name-invalid'),
            ('NET::ERR_CERT_REVOKED', 'The issuer has revoked the certificate.', '/s/ssl-error-err-cert-revoked'),
            ('SEC_ERROR_UNKNOWN_ISSUER', 'Firefox cannot build the chain up to a root.', '/s/ssl-error-sec-error-unknown-issuer'),
            ('ERR_SSL_PROTOCOL_ERROR', 'The server and the browser could not agree on a TLS version.', '/s/ssl-error-err-ssl-protocol-error')],
        er_all='All SSL errors',

        cost_h='What an expired certificate costs',
        cost_p='Certificates expire at large companies too. A few public cases.',
        cost=[('2018', 'O2 and Ericsson', 'An expired certificate in Ericsson equipment left about 32 million O2 and partner-network subscribers without mobile data.', 'Ofcom', 'https://www.ofcom.org.uk/siteassets/resources/documents/about-ofcom/bulletins/enforcement-bulletin/all-cases/cw_01235/decision-to-conclude-investigation---o2-network-outage'),
              ('2020', 'Microsoft Teams', 'An authentication certificate expired, and the service was down for hours.', 'The Register', 'https://www.theregister.com/2020/02/03/teams_down/'),
              ('2020', 'Spotify', 'About 90 minutes of outage caused by an expired wildcard certificate.', 'ThousandEyes', 'https://www.thousandeyes.com/blog/impacts-expired-tls-certificate'),
              ('2023', 'Starlink', 'A global outage of several hours: ground station certificates expired.', 'DCD', 'https://www.datacenterdynamics.com/en/news/spacex-starlink-outage-caused-by-expired-ground-station-certificates')],

        cmp_h='How the enterno.io check differs',
        cmp_cols=['', 'Enterno.io', 'SSL Labs', 'SSL Shopper', 'crt.sh'],
        cmp_rows=[('Certificate and setup grade', ['A+…F, 100 points', 'A+…F', 'n', 'n']),
                  ('Chain and missing intermediates', ['y', 'y', 'y', 'n']),
                  ('Domain certificates from CT logs', ['y', 'n', 'n', 'y']),
                  ('Expiry alerts', ['Telegram, Slack and 10 more channels', 'n', 'by email', 'n']),
                  ('Full cipher and known-vulnerability scan', ['n', 'y', 'n', 'n'])],
        cyes='yes', cno='no',
        cmp_fair='SSL Labs goes deeper: it tries every cipher and looks for known vulnerabilities. Use it for a security audit, and enterno.io for daily checks and alerts.',
        cmp_more=('SSL Labs alternatives', '/s/alternatives-ssllabs'),

        faq_h='SSL check questions', faq_ask='Didn’t find an answer? Write to us:',
        faq=[('How do I check a website’s SSL certificate?', 'Enter the domain in the field at the top and press “Check SSL”. In a few seconds you get the grade, expiry date, chain of trust, TLS protocols and HSTS.'),
             ('How is the A+ to F grade counted?', 'Out of 100 points: a valid certificate 30, hostname match 10, key 15, protocols 20, cipher 10, complete chain 5, HSTS 10. A+ starts at 95 points, A at 85, B at 70. An expired certificate always gets F.'),
             ('Why is there no OCSP in the report?', 'Since May 2025 Let’s Encrypt no longer puts OCSP in its certificates; revocation is checked via CRL. For these certificates, no OCSP is normal, not an error.'),
             ('How many days ahead do expiry alerts arrive?', '30, 14, 7, 3 and 1 day before expiry and on the expiry day, each one once. If the certificate chain changes, we tell you right away.'),
             ('Will a site with a Russian state CA certificate open everywhere?', 'Only in Yandex Browser and Atom. Chrome, Safari and Firefox show an error unless the root certificate is installed by hand. If your visitors use those browsers, you also need a certificate from an internationally trusted authority.'),
             ('How often will I have to renew?', 'Since 15 March 2026 a public certificate lives at most 200 days, from 15 March 2027 — 100 days, from 15 March 2029 — 47. Let’s Encrypt issues 90-day certificates now and suggests renewing after two thirds of the lifetime.'),
             ('Is the check free?', 'Yes, no sign-up needed. After sign-up you can watch 10 sites for free: the monitor checks them every 5 minutes and warns you before the certificate expires.')],

        rel_h='What else to check', rel=['/security', '/mixed-content', '/dns', '/subdomain-enum', '/redirects'],
        app_name='enterno.io SSL certificate checker',
        app_feats=['Certificate expiry', 'Chain of trust', 'TLS protocols', 'HSTS', 'CAA', 'Certificate Transparency logs', 'A+…F grade'],
    ),
}

ico = build.ico


def fin_block(lang):
    """Финальный блок главной без изменений: вырезаем его из собранной главной."""
    html = build.main_html(build.T[lang])
    m = re.search(r'  <section class="fin".*?</section>\n', html, re.S)
    assert m, 'нет финального блока главной'
    return m.group(0)


def chans_html(lang):
    ru = lang == 'ru'
    chans = ''
    for key, n_ru, n_en in build.CHANNELS:
        m = f'<span class="ch__sp">{ico(key[7:], "ico")}</span>' if key.startswith('sprite:') else build.logo(key)
        chans += f'<li class="ch">{m}<span>{e(n_ru if ru else n_en)}</span></li>'
    return chans


def plan_rows(lang, t, extra=None):
    """Строки таблицы тарифов: (шапка, тело, кнопки). extra = (название, [4 значения]) — лимит самого инструмента."""
    H = build.T[lang]
    L = lambda p: e(H['base'] + p)
    plans = H['plans']
    pl_head = '<td></td>' + ''.join(f'<th scope="col"{" class=\"me\"" if k == 2 else ""}>{e(p[0])}' + (f'<span class="sr">, </span><span class="plan__badge">{e(t["pl_pop"])}</span>' if k == 2 else '') + (f'<span class="sr">, </span><span class="plan__mine a-{"free" if k == 0 else "paid"}">{e(ssl_states.S[lang]["mine"])}</span>' if k in (0, 2) else '') + '</th>' for k, p in enumerate(plans))
    every = [5, 3, 1, 1]
    hist = [14, 60, 90, 730]
    rows = [[p[2] for p in plans], [str(p[1]) for p in plans], [t['pl_every'].format(m=m) for m in every],
            t['pl_vals'][0], [t['pl_hist'].format(d=f'{d:,}'.replace(',', ' ')) for d in hist]] + t['pl_vals'][1:]
    names = list(t['pl_rows'])
    if extra:  # строка про сам инструмент — сразу после цены
        rows.insert(1, extra[1])
        names.insert(1, extra[0])
    pl_body = ''
    for name, vals in zip(names, rows):
        pl_body += f'<tr><th scope="row">{e(name)}</th>' + ''.join(f'<td{" class=\"me\"" if k == 2 else ""} data-l="{e(plans[k][0])}">{e(v)}</td>' for k, v in enumerate(vals)) + '</tr>'
    pl_cta = '<tr class="plt__cta"><td></td>' + ''.join(
        f'<td{" class=\"me\"" if k == 2 else ""} data-l="{e(plans[k][0])}"><a class="btn {"btn--primary" if k == 2 else "btn--ghost"}" href="{L("/register" if k in (0, 2) else "/pricing")}">{e(c)}<span class="sr"> {e(plans[k][0])}</span></a></td>'
        for k, c in enumerate(t['pl_ctas'])) + '</tr>'
    return pl_head, pl_body, pl_cta


def faq_html(t):
    return ''.join(f'<details class="faq__i"><summary>{e(q)}{ico("chevron-down", "ico ico--sm chev")}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])


NAV = [('report', 'Отчет', 'Report'), ('plan', 'План правок', 'Fix plan'), ('all', 'Все проверки', 'All checks'), ('browsers', 'Браузеры', 'Browsers'), ('life', 'Сроки', 'Lifetimes'),
       ('mon', 'Предупреждения', 'Alerts'), ('plans', 'Тарифы', 'Plans'), ('errors', 'Ошибки', 'Errors'), ('compare', 'Сравнение', 'Comparison'), ('faq', 'Вопросы', 'FAQ')]


def concept(lang, a, b, extra=''):
    """Служебная плашка концепта: переключатель состояний всегда на виду, пояснение раскрывается."""
    act = 'Подробнее' if lang == 'ru' else 'Details'
    return f'<div class="cpt">{extra}<details><summary><span>{e(a)}</span><b>{act}</b>{ico("chevron-down", "ico ico--sm chev")}</summary><p>{e(b)}</p></details></div>'


def rel_html(lang, t, link=None):
    """link(путь) — куда ведет карточка; по умолчанию на enterno.io."""
    link = link or (lambda p: build.T[lang]['base'] + p)
    tools = {it['h']: it for g in build.TOOLS[lang]['groups'] for it in g['items']}
    return ''.join(f'<li><a class="cap spot" href="{e(link(h))}"><span class="cap__ic">{ico(tools[h]["i"], "ico ico--sm")}</span><span class="cap__h">{e(tools[h]["t"])}</span><span class="cap__p">{e(tools[h]["d"])}</span></a></li>' for h in t['rel'])


def main_html(lang):
    t, H = T[lang], build.T[lang]
    ru = lang == 'ru'
    base = H['base']
    L = lambda p: e(base + p)

    crumbs = ''.join(f'<li><a href="{L(u)}">{e(n)}</a></li>' for n, u in t['crumbs']) + f'<li aria-current="page">{e(t["crumb"])}</li>'
    exs = ''.join(f'<li><button type="button" class="ex" data-ex="{e(d)}" aria-label="{e(t["ex_aria"].format(d=d))}">{e(d)}</button></li>' for d in t['ex'])
    bt_li = ''.join(f'<li class="bt__{"ok" if v == "y" else "bad"}">{ico("circle-check" if v == "y" else "octagon-x", "ico ico--sm")}{e(n)}<span class="sr"> — {e(t["yes"] if v == "y" else t["no"])}</span></li>'
                    for n, v in zip(t['bw_cols'][1:], t['bw_rows'][0][2]))
    bt = (f'<div class="bt"><p class="bt__h"><span>{e(t["bt_h"])}</span><span class="tag tag--prop">{e(t["bw_new"])}</span></p>'
          f'<ul class="bt__l">{bt_li}</ul><a class="sx__more" href="#browsers">{e(t["bt_more"])}{ico("arrow-right", "ico ico--sm")}</a></div>')
    trust = ''.join(f'<li>{ico(i, "ico ico--sm")}{e(s)}</li>' for i, s in [*t['trust'], limits.trust('ssl', 0 if lang == 'ru' else 1)])
    ckico = {'ok': 'circle-check', 'warn': 'alert-triangle', 'bad': 'x'}
    sx_ck = ''.join(f'<li class="ck ck--{s}">{ico(ckico[s], "ico ico--sm")}<span>{e(x)}</span></li>' for s, x in t['sx_ck'])
    total = sum(p for _, p, _ in t['pts'])

    pts = ''
    for name, got, mx in t['pts']:
        cls = 'full' if got == mx else ('p70' if got * 10 == mx * 7 else 'p50')
        assert got == mx or got * 10 in (mx * 7, mx * 5), (name, got, mx)  # ширины полосок есть только для 70% и 50%
        st = 'ok' if got == mx else ('note' if cls == 'p70' else 'warn')
        pts += (f'<li class="pt pt--{st}"><span class="pt__n">{e(name)}</span><span class="pt__v">{got}/{mx}</span>'
                f'<span class="pt__bar" aria-hidden="true"><i class="pt__f pt__f--{cls}"></i></span></li>')
    chain = ''.join(f'<li class="cn{" cn--leaf" if k else ""}"><span class="cn__n">{e(n)}</span><span class="cn__d">{e(d)}</span></li>' for n, d, k in t['chain'])
    prot = ''.join(f'<li class="pl pl--{"on" if v else "off"}">{ico("check" if v else "x", "ico ico--sm")}{e(n)}<span class="sr">: {e(t["on"] if v else t["off"])}</span></li>' for n, v in t['prot'])
    facts = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in t['facts'])
    acts = ''.join(f'<li>{ico(i, "ico ico--sm")}{e(s)}</li>' for i, s in t['acts'])

    def mark(v, yes, no):
        if v == 'y':
            return f'<td class="y">{ico("check", "ico ico--sm")}<span class="sr">{e(yes)}</span></td>'
        if v == 'n':
            return f'<td class="n">{ico("minus", "ico ico--sm")}<span class="sr">{e(no)}</span></td>'
        return f'<td>{e(v)}</td>'

    bw_head = ''.join(f'<th scope="col">{e(c)}</th>' for c in t['bw_cols'])
    bw_body = ''
    for site, iss, vals in t['bw_rows']:
        cells = ''
        for k, v in enumerate(vals):
            c = (f'<td class="bw__ok">{ico("circle-check", "ico ico--sm")}<span class="sr">{e(t["yes"])}</span></td>' if v == 'y'
                 else f'<td class="bw__bad">{ico("octagon-x", "ico ico--sm")}<span class="sr">{e(t["no"])}</span></td>')
            cells += c.replace('<td', f'<td data-l="{e(t["bw_cols"][k + 1])}"', 1)
        bw_body += f'<tr><th scope="row"><span class="url">{e(site)}</span><span class="bw__iss">{e(iss)}</span></th>{cells}</tr>'
    bw_note = ''.join(f'<li><p>{e(x)}</p><a class="srcl" href="{e(u)}" target="_blank" rel="noopener">{e(t["src"])} {e(s)}</a></li>' for x, s, u in t['bw_note'])

    lf = ''
    for k, (d, cls) in enumerate(LIFE):
        now = k == 1
        lab = f'{e(t["lf_rows"][k])}' + (f' <span class="tag tag--now">{e(t["lf_now"])}</span>' if now else '')
        lf += (f'<li class="lf__r{" lf__r--now" if now else ""}"><span class="lf__l">{lab}</span>'
               f'<span class="lf__t"><span class="lf__b lf__b--{cls}"></span><span class="lf__v">{d}<span class="sr"> {e(t["lf_days"])}</span></span></span></li>')
    lf_facts = ''.join(f'<li>{ico(i, "ico ico--sm")}<p>{e(x)} <a href="{e(u)}" target="_blank" rel="noopener">{e(t["lf_src_l"])}</a></p></li>' for i, x, u in t['lf_facts'])

    lad = ''.join(f'<li class="ld{" ld--crit" if int(n) <= 3 else ""}{" ld--end" if n == "0" else ""}"><span class="ld__n">{n}<span class="ld__u">{e(u)}</span></span><span class="ld__dot" aria-hidden="true"></span><span class="ld__t">{e(x)}</span></li>' for n, u, x in t['lad'])
    lad_x = ''.join(f'<li class="ft"><span class="ft__ic">{ico(i)}</span><div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>' for i, h, p in t['lad_x'])
    chans = chans_html(lang)
    pl_head, pl_body, pl_cta = plan_rows(lang, t, (('Проверок SSL в день', 'SSL checks per day')[0 if ru else 1], [limits.cell(n, 0 if ru else 1) for n in limits.N['medium'] if n not in (50,)]))

    er = ''.join(f'<li><a class="cap er spot" href="{L(u)}"><span class="er__c">{e(c)}</span><span class="cap__p">{e(d)}</span></a></li>' for c, d, u in t['er'])
    cost = ''.join(f'<li class="cs"><span class="cs__y">{e(y)}</span><div><h3>{e(h)}</h3><p>{e(d)}</p><a class="srcl" href="{e(u)}" target="_blank" rel="noopener">{e(t["src"])} {e(s)}</a></div></li>' for y, h, d, s, u in t['cost'])

    chead = ''.join(f'<th scope="col"{" class=\"me\"" if k == 1 else ""}>{e(c)}</th>' if c else '<td></td>' for k, c in enumerate(t['cmp_cols']))
    cbody = ''
    for name, vals in t['cmp_rows']:
        cells = ''
        for k, v in enumerate(vals):
            c = mark(v, t['cyes'], t['cno'])
            if k == 0:
                c = c.replace('<td class="', '<td class="me ', 1) if '<td class="' in c[:12] else c.replace('<td', '<td class="me"', 1)
            cells += c.replace('<td', f'<td data-l="{e(t["cmp_cols"][k + 1])}"', 1)
        cbody += f'<tr><th scope="row">{e(name)}</th>{cells}</tr>'

    faq = faq_html(t)
    rel = rel_html(lang, t)

    nav = f'<nav class="tnav" aria-label="{"Разделы страницы" if ru else "On this page"}"><ul>' + ''.join(f'<li><a href="#{a}">{e(r if ru else n)}</a></li>' for a, r, n in NAV) + '</ul></nav>'
    url = base + '/ssl'
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebApplication', '@id': url + '#software', 'name': t['app_name'], 'url': url, 'applicationCategory': 'SecurityApplication',
         'operatingSystem': 'Any', 'inLanguage': lang, 'featureList': t['app_feats'],
         'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'RUB' if ru else 'USD'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': n, 'item': base + u} for k, (n, u) in enumerate(t['crumbs'] + [(t['crumb'], '/ssl')])]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]},
    ]}, ensure_ascii=False)

    return f'''<main id="main" class="hm sl" tabindex="-1">
  {concept(lang, t['proto'], t['proto_r'], ssl_states.switcher(lang))}
  <nav class="crumbs" aria-label="{e(t['crumbs_aria'])}"><ol>{crumbs}</ol></nav>

  <section class="hero sl__hero" aria-labelledby="h1">
    <div class="hero__txt">
      <h1 id="h1">{e(t['h1'])}</h1>
      <p class="lead">{e(t['lead'])}</p>
      <form class="chk" id="check" action="{L('/ssl')}" method="get" novalidate data-chk>
          <input type="hidden" name="autorun" value="1">
        <label class="chk__l" for="chk-url">{e(t['f_l'])}</label>
        <div class="chk__row">
          <div class="chk__f">{ico('lock', 'ico chk__ic')}<input class="chk__in" id="chk-url" name="url" type="text" inputmode="url" autocomplete="url" autocapitalize="off" spellcheck="false" placeholder="{e(t['f_ph'])}" aria-describedby="chk-hint chk-err" required></div>
          <button class="btn btn--primary btn--lg" type="submit">{ico('shield-check', 'ico ico--sm')}<span>{e(t['f_btn'])}</span></button>
        </div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(t['f_err'])}"></p>
        <div class="chips"><span>{e(t['ex_l'])}</span><ul>{exs}</ul></div>
        <p class="chk__hint" id="chk-hint">{e(t['f_hint'])} <a href="{L('/register')}">{e(t['or_mon'])}</a></p>
      </form>
      <ul class="trust">{trust}</ul>
    </div>

    <div class="frame sx" role="group" aria-label="{e(t['sx_aria'])}">
      <div class="frame__bar"><span class="url sx__host">{ico('lock', 'ico ico--sm')}example.{'ru' if ru else 'com'}:443</span><span class="tag">{e(t['tag'])}</span></div>
      <div class="sx__top">
        <p class="gr gr--a"><span class="gr__l"><span class="sr">{e(t['pts_h'])}: </span>A</span><span class="gr__s">{e(t['score'].format(n=total))}</span></p>
        <div><p class="sx__st"><span class="dot dot--up" aria-hidden="true"></span>{e(t['sx_st'])}</p><p class="sx__by">{e(t['sx_by'])}</p></div>
      </div>
      <div class="life">
        <p class="life__h"><span>{e(t['life_h'])}</span><span class="life__left">{e(t['life_left'])}</span></p>
        <div class="life__track" aria-hidden="true"><span class="life__done"></span><span class="life__tick life__tick--30"></span><span class="life__tick life__tick--14"></span><span class="life__tick life__tick--7"></span><span class="life__now"><span>{e(t['life_now'])}</span></span><span class="life__renew"><span>{e(t['life_renew'])}</span></span></div>
        <p class="life__ends" aria-hidden="true"><span>{e(t['life_a'])}</span><span>{e(t['life_b'])}</span></p>
        <p class="sr">{e(t['life_sr'])}</p>
      </div>
      {bt}
      <ul class="cks">{sx_ck}</ul>
      <a class="sx__more" href="#report">{e(t['sx_more'])}{ico('arrow-right', 'ico ico--sm')}</a>
    </div>
  </section>
{ssl_states.error_block(lang, L, None, limits.kept('ssl', 0 if ru else 1))}{limits.limit_html('ssl', 0 if ru else 1, 'SSL', L, lambda n: ico(n, 'ico ico--sm'), t['bw_new'])}{ssl_states.progress_block(lang)}{ssl_states.result_head(lang, L, t['score'].format(n=total), bt, strip=tool_deep.fx.strip_html('ssl', 0 if ru else 1, 'example.ru' if ru else 'example.com', t['mon_h'], t['mon_p'], L('/register'), '#plans'))}
  {nav}
  <section class="sec" id="report" aria-labelledby="rep-h">
    <div class="sec__head"><h2 id="rep-h">{e(t['rep_h'])}</h2><p class="sec__p">{e(t['rep_p'])}</p></div>
    <div class="rp">
      <div class="frame rp__grade">
        <div class="frame__bar"><h3>{e(t['pts_h'])}</h3><span class="tag">{e(t['tag'])}</span></div>
        <p class="rp__sum"><span class="gr gr--a gr--sm"><span class="gr__l"><span class="sr">{e(t['pts_h'])}: </span>A</span></span><span>{e(t['score'].format(n=total))}</span></p>
        <ul class="pts">{pts}</ul>
        <div class="fx">
          <h4>{ico('lightbulb', 'ico ico--sm')}{e(t['fix_h'])}</h4>
          <p>{e(t['fix_p'])}</p>
          <div class="code"><pre id="fix-code">{e(t['fix_code'])}</pre><button class="btn btn--ghost btn--sm code__copy" type="button" data-copy="fix-code" data-done="{e(t['copied'])}" data-fail="{e(t['copy_fail'])}">{ico('copy', 'ico ico--sm')}<span>{e(t['copy'])}</span></button></div>
          <p class="fx__note">{e(t['fix_note'])}</p>
        </div>
        <a class="sx__more" href="{L('/methodology/ssl-grade')}">{e(t['meth'])}{ico('arrow-right', 'ico ico--sm')}</a>
      </div>
      <div class="rp__side">
        <div class="frame"><h3 class="rp__h">{e(t['chain_h'])}</h3><ol class="cns">{chain}</ol></div>
        <div class="frame"><h3 class="rp__h">{e(t['prot_h'])}</h3><ul class="pls">{prot}</ul><p class="rp__conn">{e(t['conn'])}</p></div>
        <div class="frame"><h3 class="rp__h">{e(t['facts_h'])}</h3><dl class="fcts">{facts}</dl></div>
      </div>
    </div>
    <div class="rp__w">{''.join(tool_deep.blocks('ssl', 0 if ru else 1, 'example.ru' if ru else 'example.com', tool_deep.loc(PHASE, 0 if ru else 1, ''), t, tool_deep.fx.offer_html('ssl', 0 if ru else 1, 'example.ru' if ru else 'example.com', t['mon_h'], t['mon_p'], '', L('/register'), t['bw_new'])))}</div>
    <div class="acts"><span>{e(t['acts_h'])}</span><ul>{acts}</ul></div>
  </section>
{ssl_states.result_more(lang, L)}
{tool_deep.export_html('ssl', 0 if ru else 1, 'example.ru' if ru else 'example.com', '#plans', L('/register'))}
  <section class="sec" id="browsers" aria-labelledby="bw-h">
    <div class="sec__head"><p class="tag tag--new">{e(t['bw_new'])}</p><h2 id="bw-h">{e(t['bw_h'])}</h2><p class="sec__p">{e(t['bw_p'])}</p></div>
    <div class="bw">
      <div class="cmp bw__t"><table><caption class="sr">{e(t['bw_h'])}</caption><thead><tr>{bw_head}</tr></thead><tbody>{bw_body}</tbody></table></div>
      <aside class="bw__n" aria-labelledby="bw-n-h"><h3 id="bw-n-h">{e(t['bw_note_h'])}</h3><ul>{bw_note}</ul>
        <a class="sx__more" href="{L(t['bw_link'][1])}">{e(t['bw_link'][0])}{ico('arrow-right', 'ico ico--sm')}</a></aside>
    </div>
  </section>

  <section class="sec band" id="life" aria-labelledby="lf-h">
    <div class="sec__head"><h2 id="lf-h">{e(t['lf_h'])}</h2><p class="sec__p">{e(t['lf_p'])}</p></div>
    <div class="lfw">
      <figure class="lf">
        <figcaption>{e(t['lf_cap'])}</figcaption>
        <ol class="lf__rs">{lf}</ol>
        <a class="srcl" href="{e(t['lf_src'][1])}" target="_blank" rel="noopener">{e(t['src'])} {e(t['lf_src'][0])}</a>
      </figure>
      <div class="lf__side">
        <ul class="lff">{lf_facts}</ul>
        <a class="btn btn--primary btn--lg" href="{L('/register')}">{ico('bell', 'ico ico--sm')}{e(t['lf_cta'])}</a>
      </div>
    </div>
  </section>

  <section class="sec" id="mon" aria-labelledby="mon-h">
    <div class="sec__head"><h2 id="mon-h">{e(t['mon_h'])}</h2><p class="sec__p">{e(t['mon_p'])}</p></div>
    <div class="mw">
      <div class="frame mw__lad">
        <ol class="lad" aria-label="{e(t['lad_aria'])}">{lad}</ol>
        <div class="toast sl__toast"><span class="toast__ic">{ico('bell', 'ico ico--sm')}</span><div><p class="toast__h">{e(t['toast_h'])}</p><p>{e(t['toast'])}</p></div></div>
      </div>
      <ul class="fts mw__x">{lad_x}</ul>
    </div>
    <div class="chans sl__chans"><div class="chans__head"><p>{e(t['ch_p'])}</p></div><ul class="chs">{chans}</ul></div>
    <div class="ctas"><a class="btn btn--primary btn--lg" href="{L('/register')}">{e(t['mon_cta'])}</a><a class="btn btn--ghost btn--lg" href="{L('/monitoring')}">{e(t['mon_cta2'])}</a></div>
  </section>

  <section class="sec" id="plans" aria-labelledby="pl-h">
    <div class="sec__head"><h2 id="pl-h">{e(t['pl_h'])}</h2><p class="sec__p">{e(t['pl_p'])}</p></div>
    <div class="cmp plt"><table><caption class="sr">{e(t['pl_h'])}</caption><thead><tr>{pl_head}</tr></thead><tbody>{pl_body}{pl_cta}</tbody></table></div>
    <p class="pl__note">{e(t['pl_note'])}</p>
    <p class="cmpl"><a href="{L('/pricing')}">{e(t['pl_all'])}</a></p>
  </section>

  <section class="sec" id="errors" aria-labelledby="er-h">
    <div class="sec__head sec__head--row"><div><h2 id="er-h">{e(t['er_h'])}</h2><p class="sec__p">{e(t['er_p'])}</p></div><a class="sx__more" href="{L('/ssl-errors')}">{e(t['er_all'])}{ico('arrow-right', 'ico ico--sm')}</a></div>
    <ul class="ers">{er}</ul>
  </section>

  <section class="sec" id="cost" aria-labelledby="cs-h">
    <div class="sec__head"><h2 id="cs-h">{e(t['cost_h'])}</h2><p class="sec__p">{e(t['cost_p'])}</p></div>
    <ol class="css">{cost}</ol>
  </section>

  <section class="sec" id="compare" aria-labelledby="cmp-h">
    <div class="sec__head"><h2 id="cmp-h">{e(t['cmp_h'])}</h2></div>
    <div class="cmp"><table><caption class="sr">{e(t['cmp_h'])}</caption><thead><tr>{chead}</tr></thead><tbody>{cbody}</tbody></table></div>
    <p class="fair">{ico('alert-circle', 'ico ico--sm')}<span>{e(t['cmp_fair'])}</span></p>
    <p class="cmpl"><a href="{L(t['cmp_more'][1])}">{e(t['cmp_more'][0])}</a></p>
  </section>

  <section class="sec faq" id="faq" aria-labelledby="faq-h"><div><h2 id="faq-h">{e(t['faq_h'])}</h2><p class="faq__ask">{e(t['faq_ask'])} <a href="mailto:support@enterno.io">support@enterno.io</a></p></div><div class="faq__l">{faq}</div></section>

  <section class="sec" id="related" aria-labelledby="rel-h">
    <div class="sec__head"><h2 id="rel-h">{e(t['rel_h'])}</h2></div>
    <ul class="caps">{rel}</ul>
  </section>
  <script type="application/ld+json">{ld}</script>

{fin_block(lang)}</main>'''


def page(lang):
    t = T[lang]
    build.ICONS = list(dict.fromkeys(build.ICONS + ssl_states.ICONS + tool_deep.ICONS + ['gauge', 'clock', 'zap', 'lock', 'shield-check', 'link-2', 'code', 'circle-check', 'alert-triangle', 'x', 'check', 'minus',
                                                    'arrow-right', 'lightbulb', 'copy', 'braces', 'bell', 'octagon-x', 'calendar', 'mail-x', 'shield',
                                                    'route', 'refresh-cw', 'alert-circle', 'chevron-down', 'activity']
                                     + [it['i'] for g in build.TOOLS[lang]['groups'] for it in g['items'] if it['h'] in t['rel']]))
    build.T[lang] = dict(build.T[lang], title=t['title'])
    out = build.shell(lang, main_html(lang))
    out = out.replace('<link rel="stylesheet" href="home.css">', '<link rel="stylesheet" href="home.css">\n<link rel="stylesheet" href="sslx.css">\n<link rel="stylesheet" href="shell.css">\n<link rel="stylesheet" href="deep.css">\n<link rel="stylesheet" href="fixes.css">\n<link rel="stylesheet" href="limits.css">')
    assert '<meta name="description"' not in out
    out = out.replace('</title>', '</title>\n<meta name="description" content="' + e(t['desc']) + '">', 1)
    assert out.count('<script src="home.js"></script>') == 1 and out.count('<body ') == 1
    out = out.replace('<script src="home.js"></script>', '<script src="home.js"></script>\n<script src="sslstate.js"></script>\n<script src="deep.js"></script>\n<script src="fixes.js"></script>\n<script src="ui.js"></script>').replace('</head>', '<link rel="stylesheet" href="ui.css">\n</head>')
    out = out.replace('<body ', '<body data-acct="guest" data-view="landing" ')
    out = out.replace('href="index.html" hreflang', 'href="ssl.html" hreflang').replace('href="en.html" hreflang', 'href="ssl-en.html" hreflang')
    assert 'ё' not in out and 'Ё' not in out
    assert lang != 'ru' or 'ChatGPT' not in out
    assert 'noindex' in out and 'style="' not in out
    return out


if __name__ == '__main__':
    for lang in T:
        (build.D / T[lang]['file']).write_text(tool_deep.glue(page(lang)), encoding='utf-8')
        print('ok', T[lang]['file'])
