#!/usr/bin/env python3
"""Сборка концепта главной enterno.io (RU и EN) поверх шапки из концепта шапки.

Запуск: python3 build.py
Берет index.html / en.html из ../header-redesign-20261215 (шапка, меню, поиск),
заменяет <main> на главную, добавляет футер, home.css и home.js.
Тарифы — enterno.io/pricing и /en/pricing (15.12.2026), цены конкурентов — страницы
enterno.io/compare/<slug> (28.10.2026), цифры — исследования блога enterno.io 2026.
"""
import json
import re
from html import escape
from pathlib import Path

D = Path(__file__).resolve().parent
HDR = D.parent / 'header-redesign-20261215'
SPRITE = json.loads((D / 'icons.json').read_text(encoding='utf-8'))
_td = (D / 'tools-data.js').read_text(encoding='utf-8').replace('ё', 'е').replace('Ё', 'Е')
TOOLS = json.loads(_td[_td.index('{'):_td.rindex('}') + 1])
EXTRA = {  # lucide, нет в наборе шапки
    'arrow-right': '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    'briefcase': '<path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/><rect width="20" height="14" x="2" y="6" rx="2"/>',
    'store': '<path d="m2 7 4.41-4.41A2 2 0 0 1 7.83 2h8.34a2 2 0 0 1 1.42.59L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M15 22v-4a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4"/><path d="M2 7h20"/>',
    'server': '<rect width="20" height="8" x="2" y="2" rx="2"/><rect width="20" height="8" x="2" y="14" rx="2"/><path d="M6 6h.01"/><path d="M6 18h.01"/>',
    'minus': '<path d="M5 12h14"/>',
}
ICONS = ['bell', 'gift', 'timer', 'map-pin', 'lock', 'activity', 'globe', 'code', 'users', 'briefcase', 'store', 'search',
         'trending-up', 'copy', 'check', 'x', 'alert-triangle', 'circle-check', 'zap', 'send', 'file-text', 'bar-chart-2',
         'plug', 'book-open', 'shield-check', 'arrow-right', 'chevron-down', 'layout-dashboard', 'credit-card', 'server',
         'heart-pulse', 'sparkles', 'calculator', 'download', 'minus', 'mail', 'settings', 'gauge', 'list-checks']
ICONS += sorted({it['i'] for g in TOOLS['ru']['groups'] for it in g['items']})

e = escape


def ico(name, cls='ico'):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"></use></svg>'


# Мониторы в примере панели: имя, состояние, аптайм, деталь, рисунок полосы за 30 дней (o — норма, w — замедление, d — простой)
BOARD = [
    ('shop.example.ru', 'up', '99,98%', '99.98%', 'HTTP 200, 184 мс', 'HTTP 200, 184 ms', 'o' * 17 + 'w' + 'o' * 12),
    ('api.example.ru', 'up', '100%', '100%', 'HTTP 200, 96 мс', 'HTTP 200, 96 ms', 'o' * 30),
    ('example.ru', 'warn', '99,91%', '99.91%', 'SSL истекает через 12 дней', 'SSL expires in 12 days', 'o' * 9 + 'd' + 'o' * 20),
    ('old.example.ru', 'down', '98,70%', '98.70%', 'HTTP 502, 4 мин', 'HTTP 502, 4 min', 'o' * 22 + 'w' + 'o' * 6 + 'd'),
]

T = {
    'ru': dict(
        lang='ru', file='index.html', base='https://enterno.io', title='enterno.io: проверка сайта онлайн и мониторинг 24/7, концепт главной',
        proto='Прототип главной enterno.io', proto_r='Тарифы с enterno.io/pricing на 15.12.2026, цифры из исследований Enterno.io',
        offer='14 дней тарифа «Штурман» бесплатно после подтверждения почты',
        h1='Проверка сайта онлайн и мониторинг 24/7',
        lead='Проверим доступность, SSL, DNS, заголовки безопасности и скорость за несколько секунд. Найденные проблемы AI оформит в задачу для разработчика, а монитор напишет в Telegram, если сайт перестанет отвечать.',
        f_l='Адрес сайта', f_ph='example.ru', f_btn='Проверить сайт', f_err='Введите адрес сайта, например example.ru',
        f_hint='Без регистрации. В отчете оценка и список исправлений.',
        trust=[('credit-card', 'Без карты'), ('server', 'Серверы и данные в России'), ('shield-check', 'Оплата в рублях, возврат 7 дней')],
        or_mon='Сразу добавить монитор',
        board_aria='Пример панели мониторинга', board_h='Мониторы', board_tag='Пример', days='30 дней',
        st={'up': 'Работает', 'warn': 'Внимание', 'down': 'Не отвечает'},
        toast_h='Telegram, @enterno_io_bot', toast='old.example.ru не отвечает: HTTP 502 во всех 3 точках проверки. Начало в 14:02.',
        proof_h='Enterno.io в цифрах',
        proof=[('7,3 млн', 'проверок мониторов за 9 месяцев 2026 года', '/articles/state-of-website-uptime-2026'),
               ('7 448', 'инцидентов зафиксировали мониторы за то же время', '/articles/state-of-website-uptime-2026'),
               ('99,48%', 'медианный аптайм сайтов под наблюдением', '/articles/state-of-website-uptime-2026'),
               ('1 из 18', 'крупных сайтов в шаге от просрочки SSL', '/articles/ssl-expiry-near-miss-study')],
        proof_src='Источник: исследования Enterno.io 2026, ссылка у каждой цифры.',
        how_h='Проверка, задача для разработчика, мониторинг',
        how_p='Обычно это три разных сервиса. Здесь один аккаунт.',
        steps=[('Проверьте сайт', '69 проверок: HTTP-ответ, редиректы, DNS, SSL, заголовки безопасности, Core Web Vitals. Регистрация не нужна.'),
               ('Получите готовую задачу', 'AI объясняет, что не так, и пишет инструкцию для разработчика: что поменять и в каком файле.'),
               ('Включите мониторинг', 'Монитор повторяет проверку раз в 1–5 минут и пишет в Telegram, на почту или в Slack, если сайт сломался.')],
        rep_score='78 из 100', rep=[('ok', 'HTTPS и редирект с HTTP'), ('warn', 'SSL: 12 дней до окончания'), ('bad', 'Content-Security-Policy не задан'),
                                     ('warn', 'HSTS без includeSubDomains'), ('warn', 'TTFB 420 мс, норма до 200 мс'), ('ok', 'DNS и MX-записи')],
        rep_more='Еще 63 проверки',
        ai_h='Content-Security-Policy не задан',
        ai_p='Без этого заголовка браузер выполнит любой внедренный на страницу скрипт. Добавьте в конфигурацию сервера nginx:',
        ai_note='Сначала проверьте на тестовой копии: строгая политика может заблокировать сторонние скрипты, например счетчики.',
        copy='Скопировать', copied='Скопировано',
        mon_h='Монитор example.ru', mon=[('timer', 'Интервал', 'раз в 1 минуту'), ('map-pin', 'Точки проверки', '3 из 12'), ('bell', 'Оповещения', 'Telegram и почта')],
        mon_msg='example.ru снова отвечает. Простой длился 4 мин 12 с.', mon_time='14:06',
        ex_note='Пример отчета',
        mon2_h='Узнайте о сбое раньше клиентов',
        mon2_p='Мониторинг есть на любом тарифе, включая бесплатный: 10 сайтов с проверкой раз в 5 минут.',
        sp_title='Статус example.ru', sp_ok='Все системы работают', sp_rows=[('Сайт', '99,98%'), ('API', '100%'), ('Оплата', '99,91%')], sp_days='90 дней',
        sp_h='Статус-страница на любом тарифе',
        sp_p='Покажите клиентам, что все работает, или сообщите о сбое раньше, чем они начнут звонить. С тарифа «Штурман» без подписи Enterno, с «Капитана» на вашем домене.',
        feats=[('map-pin', 'До 12 точек проверки', 'Видно, лежит сайт у всех или только в одном регионе. С тарифа «Штурман».'),
               ('lock', 'SSL и срок домена', 'Предупредим заранее, пока сертификат или домен не истекли.'),
               ('timer', 'Cron и фоновые задачи', 'Heartbeat-монитор ждет сигнал от задачи и поднимет тревогу, если она не отчиталась вовремя.'),
               ('activity', 'HTTP, DNS, ping и UDP', 'Код и время ответа сайта, DNS-записи, доступность сервера.')],
        ch_h='Оповещения там, где вы работаете', ch_p='Все каналы доступны и на бесплатном тарифе.',
        ch=['Почта', 'Telegram', 'Slack', 'Google Chat', 'PagerDuty', 'Jira', 'Splunk On-Call', 'Вебхук'],
        mon_cta='Добавить монитор бесплатно', mon_cta2='Подробнее о мониторинге',
        who_h='Кому подходит Enterno.io',
        who=[('store', 'Владельцам сайтов и магазинов', 'Сайт упал ночью — вы узнаете раньше клиентов, а утром получите отчет о доступности за неделю.',
              [('Мониторинг', '/monitoring'), ('Health Score', '/health'), ('Статус-страница', '/status-settings')]),
             ('code', 'Разработчикам и DevOps', 'Проверки после каждого релиза через REST API и вебхуки. MCP-сервер дает AI-ассистенту проверять сайт самому.',
              [('API', '/api-docs'), ('MCP-сервер', '/mcp-server'), ('Массовая проверка', '/batch')]),
             ('briefcase', 'Агентствам и студиям', 'Все сайты клиентов в одном кабинете: до 750 мониторов, команда до 30 человек с ролями, отчеты под вашим брендом.',
              [('Тарифы для команд', '/pricing'), ('Партнерская программа, 30%', '/partners')]),
             ('trending-up', 'SEO-специалистам', 'Контроль SEO-регрессий после релиза, видимость сайта в ответах AI и радар цен конкурентов.',
              [('Контроль SEO-регрессий', '/seo-guard'), ('AI-видимость', '/ai-visibility'), ('Радар конкурентов', '/radar')])],
        tools_h='Бесплатные инструменты диагностики', tools_p='{n} проверок в {g} разделах. Без регистрации, с дневными лимитами.', tools_all='Все инструменты',
        cmp_h='Чем Enterno.io отличается от аналогов',
        cmp_p='Цены с сайтов сервисов на 28.10.2026. Где другой сервис сильнее, так и пишем.',
        cmp_cols=['', 'Enterno.io', 'UptimeRobot', 'Better Uptime', 'Pingdom'],
        cmp_rows=[('Бесплатный тариф', ['10 мониторов, раз в 5 мин', '50 мониторов', '10 мониторов', 'нет']),
                  ('Платные тарифы', ['от 299 ₽ в месяц', 'от $7 в месяц', 'от $34 в месяц за место', 'от $10 в месяц']),
                  ('Оплата в рублях', ['y', 'n', 'n', 'n']),
                  ('Интерфейс на русском', ['y', 'n', 'n', 'n']),
                  ('Статус-страница бесплатно', ['y', 'y', 'y', 'n']),
                  ('Диагностика: DNS, SSL, заголовки, скорость', ['69 инструментов', 'n', 'n', 'только скорость'])],
        yes='есть', no='нет',
        cmp_fair='UptimeRobot дает 50 бесплатных мониторов, это больше, чем у нас. Better Uptime сильнее в дежурствах и звонках дежурному.',
        cmp_cta='Все 25 сравнений', cmp_cta2='Переезд с UptimeRobot: импорт CSV', cmp_mig='/compare/uptimerobot',
        pr_h='Тарифы', pr_p='Начните бесплатно. Платите, когда сайтов станет больше.',
        bill=('Помесячно', 'За год, −30%'), bill_aria='Период оплаты',
        calc_l='Сколько сайтов и сервисов проверять?',
        calc_fit='Для {n} мониторов подойдет «{p}»', calc_big='Больше 750 мониторов: корпоративный тариф, напишите нам',
        per_m='в месяц', per_y='в год', per_y_eq='≈ {v} в месяц', free_word='бесплатно навсегда', popular='Популярный',
        plans=[('Разведчик', 10, '0 ₽', '0 ₽', 0, '10 мониторов, раз в 5 мин', 'Статус-страница, все инструменты, история 14 дней', 'Начать бесплатно'),
               ('Следопыт', 30, '299 ₽', '2 511 ₽', 209, '30 мониторов, раз в 3 мин', 'PDF-отчеты, 500 API-запросов в день, история 30 дней', 'Выбрать'),
               ('Пионер', 75, '490 ₽', '4 116 ₽', 343, '75 мониторов, раз в 3 мин', 'PDF и CSV, командный доступ, история 60 дней', 'Выбрать'),
               ('Штурман', 150, '1 490 ₽', '12 516 ₽', '1 043', '150 мониторов, раз в 1 мин', '12 точек проверки, вебхуки, команда до 5 человек', 'Попробовать 14 дней'),
               ('Капитан', 750, '3 990 ₽', '33 516 ₽', '2 793', '750 мониторов, раз в 1 мин', 'Команда до 30 с ролями, отчеты под вашим брендом, статус-страница на своем домене', 'Выбрать')],
        cur=' ₽', pop_idx=3,
        pr_note=[('gift', '14 дней «Штурмана» после подтверждения почты, карта не нужна'), ('rotate', 'Возврат в течение 7 дней без вопросов')],
        pr_all='Сравнить все тарифы',
        res_h='Исследования на собственных данных', res_p='Публикуем то, что видим по миллионам проверок.',
        res=[('Состояние аптайма сайтов в 2026 году: разбор 7,3 млн проверок', 'Медианный аптайм 99,48%, причины сбоев, сколько длится простой.', '/articles/state-of-website-uptime-2026'),
             ('Каждый 18-й сайт в шаге от просрочки SSL: замер 7 220 доменов', 'Почему длинные сертификаты просрочивают чаще и как не попасть в их число.', '/articles/ssl-expiry-near-miss-study'),
             ('HTTP/3 в 2026: 30,4% запросов, 40,3% сайтов, 7,1% в .ru', 'Замер 600 хостов: почему в Рунете HTTP/3 включают реже.', '/s/research-http3-quic-adoption-2026')],
        res_all='Все исследования', res_blog='Блог',
        faq_h='Вопросы о сервисе', faq_ask='Не нашли ответ? Напишите нам:',
        faq=[('Проверка сайта действительно бесплатная?', 'Да. Проверки без регистрации доступны всем с дневными лимитами. После регистрации — 10 мониторов бесплатно навсегда и история проверок.'),
             ('Чем проверка отличается от мониторинга?', 'Проверка показывает состояние сайта в момент запуска. Монитор повторяет ее каждые 1–5 минут и сообщает о сбое, а также о скором окончании SSL или домена.'),
             ('Куда приходят оповещения?', 'На почту, в Telegram через бота @enterno_io_bot, в Slack, Google Chat, PagerDuty, Jira, Splunk On-Call и на вебхук. Каналы доступны на любом тарифе.'),
             ('Нужна ли карта для пробного периода?', 'Нет. После подтверждения почты аккаунт получает 14 дней тарифа «Штурман». Бесплатный «Разведчик» остается с вами бессрочно.'),
             ('Как перенести мониторы из UptimeRobot?', 'Выгрузите CSV и загрузите его в разделе «Мониторы → Импорт». Сначала покажем, что будет создано, и только после подтверждения создадим мониторы.'),
             ('Есть ли API и подключение AI-ассистентов?', 'Да: REST API (200 запросов в день на бесплатном тарифе), вебхуки и MCP-сервер, через который AI-ассистент проверяет сайт сам.'),
             ('Где хранятся данные?', 'Серверы и данные находятся в России, обработка по 152-ФЗ. Оплата в рублях.')],
        fin_h='Первый монитор за минуту',
        fin_p='10 сайтов бесплатно навсегда и 14 дней «Штурмана» после подтверждения почты. Карта не нужна.',
        fin_cta='Создать аккаунт', fin_cta2='Проверить сайт без регистрации',
        foot=[('Продукт', [('Мониторинг', '/monitoring'), ('Статус-страницы', '/status-settings'), ('Cron и фоновые задачи', '/heartbeat'), ('API', '/api-docs'), ('MCP-сервер', '/mcp-server'), ('Тарифы', '/pricing')]),
              ('Проверки', [('Health Score', '/health'), ('SSL', '/ssl'), ('DNS', '/dns'), ('WHOIS', '/whois'), ('Скорость', '/speed'), ('Все инструменты', '/tools')]),
              ('Ресурсы', [('Блог', '/articles'), ('Исследования', '/research'), ('Глоссарий', '/glossary'), ('Справка', '/help'), ('Сравнения', '/compare')]),
              ('Компания', [('О сервисе', '/about'), ('Партнерская программа', '/partners'), ('Реферальная программа', '/referral'), ('support@enterno.io', 'mailto:support@enterno.io')])],
        legal=[('Политика конфиденциальности', '/privacy'), ('Оферта', '/offer')], copy_r='© 2026 Enterno.io',
        foot_note='Концепт для согласования. Ссылки ведут на текущие страницы enterno.io, примеры панелей вымышлены.',
    ),
    'en': dict(
        lang='en', file='en.html', base='https://enterno.io/en', title='enterno.io: website checker and 24/7 uptime monitoring, homepage concept',
        proto='Prototype of the enterno.io homepage', proto_r='Plans from enterno.io/en/pricing as of 15.12.2026, figures from Enterno.io research',
        offer='14-day Navigator trial after you confirm your email',
        h1='Website checker and 24/7 uptime monitoring',
        lead='We check availability, SSL, DNS, security headers and speed in seconds. AI turns what we find into a task for your developer, and a monitor messages you on Telegram the moment the site stops responding.',
        f_l='Website address', f_ph='example.com', f_btn='Check website', f_err='Enter a website address, for example example.com',
        f_hint='No sign-up. The report has a score and a list of fixes.',
        trust=[('credit-card', 'No card required'), ('layout-dashboard', 'Status page on every plan'), ('shield-check', '7-day refund')],
        or_mon='Add a monitor right away',
        board_aria='Example monitoring dashboard', board_h='Monitors', board_tag='Example', days='30 days',
        st={'up': 'Up', 'warn': 'Attention', 'down': 'Down'},
        toast_h='Telegram, @enterno_io_bot', toast='old.example.ru is down: HTTP 502 from all 3 check locations. Started at 14:02.',
        proof_h='Enterno.io in numbers',
        proof=[('7.3M', 'monitor checks in the first 9 months of 2026', '/articles/state-of-website-uptime-2026'),
               ('7,448', 'incidents caught by monitors over the same period', '/articles/state-of-website-uptime-2026'),
               ('99.48%', 'median uptime of monitored sites', '/articles/state-of-website-uptime-2026'),
               ('1 in 18', 'top sites close to SSL expiry', '/articles/ssl-expiry-near-miss-study')],
        proof_src='Source: Enterno.io research 2026, linked from every figure.',
        how_h='A check, a task for your developer, monitoring',
        how_p='Usually that takes three services. Here it is one account.',
        steps=[('Check your site', '69 checks: HTTP response, redirects, DNS, SSL, security headers, Core Web Vitals. No sign-up.'),
               ('Get a ready-made task', 'AI explains what is wrong and writes instructions for your developer: what to change and in which file.'),
               ('Turn on monitoring', 'A monitor repeats the check every 1–5 minutes and messages you on Telegram, email or Slack when something breaks.')],
        rep_score='78 of 100', rep=[('ok', 'HTTPS and HTTP redirect'), ('warn', 'SSL: 12 days to expiry'), ('bad', 'Content-Security-Policy missing'),
                                    ('warn', 'HSTS without includeSubDomains'), ('warn', 'TTFB 420 ms, target under 200 ms'), ('ok', 'DNS and MX records')],
        rep_more='63 more checks',
        ai_h='Content-Security-Policy missing',
        ai_p='Without this header the browser runs any script injected into the page. Add this to your nginx config:',
        ai_note='Try it on a staging copy first: a strict policy can block third-party scripts such as analytics.',
        copy='Copy', copied='Copied',
        mon_h='Monitor example.ru', mon=[('timer', 'Interval', 'every minute'), ('map-pin', 'Check locations', '3 of 12'), ('bell', 'Alerts', 'Telegram and email')],
        mon_msg='example.ru is back up. Downtime lasted 4 min 12 s.', mon_time='14:06',
        ex_note='Example report',
        mon2_h='Know about downtime before your customers do',
        mon2_p='Monitoring comes with every plan, including the free one: 10 sites checked every 5 minutes.',
        sp_title='example.ru status', sp_ok='All systems operational', sp_rows=[('Website', '99.98%'), ('API', '100%'), ('Payments', '99.91%')], sp_days='90 days',
        sp_h='A status page on every plan',
        sp_p='Show customers that everything works, or tell them about an outage before they start calling. No Enterno branding from Navigator, your own domain from Captain.',
        feats=[('map-pin', 'Up to 12 check locations', 'See whether the site is down for everyone or in one region only. From the Navigator plan.'),
               ('lock', 'SSL and domain expiry', 'We warn you well before the certificate or domain expires.'),
               ('timer', 'Cron and background jobs', 'A heartbeat monitor waits for a ping from your job and alerts you if it does not report on time.'),
               ('activity', 'HTTP, DNS, ping and UDP', 'Status code and response time, DNS records, server availability.')],
        ch_h='Alerts where you already work', ch_p='Every channel is available on the free plan too.',
        ch=['Email', 'Telegram', 'Slack', 'Google Chat', 'PagerDuty', 'Jira', 'Splunk On-Call', 'Webhook'],
        mon_cta='Add a monitor for free', mon_cta2='More about monitoring',
        who_h='Who uses Enterno.io',
        who=[('store', 'Site and shop owners', 'The site goes down at night and you know before your customers do. In the morning you get a weekly availability report.',
              [('Monitoring', '/monitoring'), ('Health Score', '/health'), ('Status page', '/status-settings')]),
             ('code', 'Developers and DevOps', 'Checks after every release through the REST API and webhooks. The MCP server lets an AI assistant check the site on its own.',
              [('API', '/api-docs'), ('MCP server', '/mcp-server'), ('Bulk check', '/batch')]),
             ('briefcase', 'Agencies and studios', 'All client sites in one account: up to 750 monitors, a team of up to 30 with roles, reports under your brand.',
              [('Plans for teams', '/pricing'), ('Partner program, 30%', '/partners')]),
             ('trending-up', 'SEO specialists', 'SEO regression control after releases, your visibility in AI answers and a competitor price radar.',
              [('SEO regression control', '/seo-guard'), ('AI visibility', '/ai-visibility'), ('Competitor radar', '/radar')])],
        tools_h='Free diagnostic tools', tools_p='{n} checks in {g} sections. No sign-up, with daily limits.', tools_all='All tools',
        cmp_h='How Enterno.io compares',
        cmp_p='Prices from each service’s website as of 28.10.2026. Where another service is stronger, we say so.',
        cmp_cols=['', 'Enterno.io', 'UptimeRobot', 'Better Uptime', 'Pingdom'],
        cmp_rows=[('Free plan', ['10 monitors, every 5 min', '50 monitors', '10 monitors', 'no']),
                  ('Paid plans', ['from $5 a month', 'from $7 a month', 'from $34 a month per seat', 'from $10 a month']),
                  ('Status page for free', ['y', 'y', 'y', 'n']),
                  ('Diagnostics: DNS, SSL, headers, speed', ['69 tools', 'n', 'n', 'speed only']),
                  ('AI-written fix instructions', ['y', 'n', 'n', 'n'])],
        yes='yes', no='no',
        cmp_fair='UptimeRobot gives 50 free monitors, more than we do. Better Uptime is stronger at on-call schedules and phone alerts.',
        cmp_cta='All 25 comparisons', cmp_cta2='Switching from UptimeRobot: CSV import', cmp_mig='/compare/uptimerobot',
        pr_h='Pricing', pr_p='Start free. Pay when you have more sites to watch.',
        bill=('Monthly', 'Yearly, −15%'), bill_aria='Billing period',
        calc_l='How many sites and services do you need to watch?',
        calc_fit='For {n} monitors, {p} fits', calc_big='More than 750 monitors: custom plan, contact us',
        per_m='a month', per_y='a year', per_y_eq='≈ {v} a month', free_word='free forever', popular='Most popular',
        plans=[('Scout', 10, '$0', '$0', 0, '10 monitors, every 5 min', 'Status page, all tools, 14-day history', 'Start free'),
               ('Pathfinder', 30, '$5', '$51', '4.25', '30 monitors, every 3 min', 'PDF reports, 500 API requests a day, 30-day history', 'Choose'),
               ('Pioneer', 75, '$9', '$91', '7.58', '75 monitors, every 3 min', 'PDF and CSV, team access, 60-day history', 'Choose'),
               ('Navigator', 150, '$19', '$193', '16.08', '150 monitors, every minute', '12 check locations, webhooks, team of up to 5', 'Try for 14 days'),
               ('Captain', 750, '$49', '$499', '41.58', '750 monitors, every minute', 'Team of up to 30 with roles, branded reports, status page on your domain', 'Choose')],
        cur='', pop_idx=3,
        pr_note=[('gift', '14-day Navigator trial after email confirmation, no card'), ('rotate', 'Full refund within 7 days')],
        pr_all='Compare all plans',
        res_h='Research on our own data', res_p='We publish what we see across millions of checks.',
        res=[('State of Website Uptime 2026: 7.3M Checks Analyzed', 'Median uptime of 99.48%, what causes outages, how long downtime lasts.', '/articles/state-of-website-uptime-2026'),
             ('1 in 18 Top Sites Is Near SSL Expiry: 7,220-Domain Study', 'Why long-lived certificates lapse more often and how to stay out of that group.', '/articles/ssl-expiry-near-miss-study'),
             ('HTTP/3 in 2026: 30.4% of requests, 40.3% of sites, 7.1% in .ru', 'A 600-host measurement and why HTTP/3 lags behind in the .ru zone.', '/s/research-http3-quic-adoption-2026')],
        res_all='All research', res_blog='Blog',
        faq_h='Questions about the service', faq_ask='Did not find an answer? Write to us:',
        faq=[('Is the website check really free?', 'Yes. Checks without sign-up are open to everyone with daily limits. After sign-up you get 10 monitors free forever and your check history.'),
             ('What is the difference between a check and monitoring?', 'A check shows the state of the site at the moment you run it. A monitor repeats it every 1–5 minutes and tells you about downtime and about SSL or domain expiry.'),
             ('Where do alerts go?', 'Email, Telegram via @enterno_io_bot, Slack, Google Chat, PagerDuty, Jira, Splunk On-Call and webhooks. All channels are available on every plan.'),
             ('Do I need a card for the trial?', 'No. After you confirm your email the account gets a 14-day Navigator trial. The free Scout plan stays with you after that.'),
             ('How do I move monitors from UptimeRobot?', 'Export a CSV and upload it in Monitors → Import. We show what will be created first and create the monitors only after you confirm.'),
             ('Is there an API and AI assistant support?', 'Yes: a REST API (200 requests a day on the free plan), webhooks and an MCP server that lets an AI assistant check the site on its own.'),
             ('How do I pay?', 'English pages show prices in USD for reference; you pay the ruble amount and your bank converts it. Cards from some countries, including the US, Canada and Turkey, are not accepted yet.')],
        fin_h='Your first monitor in a minute',
        fin_p='10 sites free forever and a 14-day Navigator trial after you confirm your email. No card required.',
        fin_cta='Create account', fin_cta2='Check a site without sign-up',
        foot=[('Product', [('Monitoring', '/monitoring'), ('Status pages', '/status-settings'), ('Cron and background jobs', '/heartbeat'), ('API', '/api-docs'), ('MCP server', '/mcp-server'), ('Pricing', '/pricing')]),
              ('Checks', [('Health Score', '/health'), ('SSL', '/ssl'), ('DNS', '/dns'), ('WHOIS', '/whois'), ('Speed', '/speed'), ('All tools', '/tools')]),
              ('Resources', [('Blog', '/articles'), ('Research', '/research'), ('Glossary', '/glossary'), ('Help', '/help'), ('Comparisons', '/compare')]),
              ('Company', [('About', '/about'), ('Partner program', '/partners'), ('Referral program', '/referral'), ('support@enterno.io', 'mailto:support@enterno.io')])],
        legal=[('Privacy policy', '/privacy'), ('Terms of service', '/offer')], copy_r='© 2026 Enterno.io',
        foot_note='A concept for review. Links go to current enterno.io pages; the dashboards shown are made-up examples.',
    ),
}

CSP = '''add_header Content-Security-Policy "
  default-src 'self';
  script-src 'self';
  style-src 'self';
  img-src 'self' data:;
  object-src 'none';
  base-uri 'self';
  frame-ancestors 'none';
" always;'''


def href(t, path):
    return path if path.startswith(('mailto:', 'http', '#')) else t['base'] + path


def strip(pattern, label):
    cells = ''.join(f'<i class="cell cell--{c}"></i>' for c in pattern)
    return f'<span class="strip" role="img" aria-label="{e(label)}">{cells}</span>'


def main_html(t):
    ru = t['lang'] == 'ru'
    L = lambda p: e(href(t, p))
    # первый экран: панель мониторов
    rows = ''
    for name, st, up_ru, up_en, d_ru, d_en, pat in BOARD:
        up = up_ru if ru else up_en
        rows += (f'<li class="mrow mrow--{st}"><span class="dot dot--{st}" aria-hidden="true"></span>'
                 f'<span class="mrow__n">{e(name)}</span><span class="mrow__s"><span class="sr">{e(t["st"][st])}. </span>{e(d_ru if ru else d_en)}</span>'
                 f'{strip(pat, f"{t["days"]}: {up}")}<span class="mrow__u">{e(up)}</span></li>')
    trust = ''.join(f'<li>{ico(i, "ico ico--sm")}{e(s)}</li>' for i, s in t['trust'])
    proof = ''.join(f'<li class="pf"><a href="{L(u)}"><span class="pf__v">{e(v)}</span><span class="pf__l">{e(l)}</span></a></li>' for v, l, u in t['proof'])

    # как это работает: вкладки
    tabs = ''
    for k, (h, p) in enumerate(t['steps']):
        sel = 'true' if k == 0 else 'false'
        tabs += (f'<button class="step" type="button" role="tab" id="tab-{k}" aria-controls="pan-{k}" aria-selected="{sel}" tabindex="{0 if k == 0 else -1}">'
                 f'<span class="step__n" aria-hidden="true">{k + 1}</span><span class="step__b"><span class="step__h">{e(h)}</span><span class="step__p">{e(p)}</span></span></button>')
    rep = ''.join(f'<li class="ck ck--{s}">{ico({"ok": "circle-check", "warn": "alert-triangle", "bad": "x"}[s], "ico ico--sm")}<span>{e(x)}</span></li>' for s, x in t['rep'])
    mon = ''.join(f'<li>{ico(i, "ico ico--sm")}<span class="kv__k">{e(k)}</span><span class="kv__v">{e(v)}</span></li>' for i, k, v in t['mon'])
    panels = f'''<div class="pan" role="tabpanel" id="pan-0" aria-labelledby="tab-0" tabindex="0">
        <div class="frame__bar"><span class="url">example.ru</span><span class="tag">{e(t['ex_note'])}</span></div>
        <div class="rep"><div class="grade"><span class="grade__l">B</span><span class="grade__s">{e(t['rep_score'])}</span></div><ul class="cks">{rep}</ul></div>
        <p class="pan__more">{e(t['rep_more'])}</p>
      </div>
      <div class="pan" role="tabpanel" id="pan-1" aria-labelledby="tab-1" tabindex="0" hidden>
        <div class="frame__bar"><span class="ai">{ico('sparkles', 'ico ico--sm')}AI</span><span class="tag">{e(t['ex_note'])}</span></div>
        <h3 class="pan__h">{e(t['ai_h'])}</h3><p class="pan__p">{e(t['ai_p'])}</p>
        <div class="code"><pre id="csp-code"><code>{e(CSP)}</code></pre><button class="btn btn--soft btn--sm code__copy" type="button" data-copy="csp-code" data-done="{e(t['copied'])}">{ico('copy', 'ico ico--sm')}<span aria-live="polite">{e(t['copy'])}</span></button></div>
        <p class="pan__note">{ico('alert-triangle', 'ico ico--sm')}{e(t['ai_note'])}</p>
      </div>
      <div class="pan" role="tabpanel" id="pan-2" aria-labelledby="tab-2" tabindex="0" hidden>
        <div class="frame__bar"><span class="url">{e(t['mon_h'])}</span><span class="tag">{e(t['ex_note'])}</span></div>
        <ul class="kv">{mon}</ul>
        <div class="msg"><span class="msg__ic">{ico('send', 'ico ico--sm')}</span><div><p class="msg__h">{e(t['toast_h'])}</p><p>{e(t['mon_msg'])}</p></div><span class="msg__t">{e(t['mon_time'])}</span></div>
      </div>'''

    # мониторинг
    sp_rows = ''
    for k, (n, u) in enumerate(t['sp_rows']):
        pat = 'o' * 90 if k == 1 else ('o' * 61 + 'w' + 'o' * 28 if k == 0 else 'o' * 40 + 'd' + 'o' * 34 + 'w' + 'o' * 14)
        sp_rows += f'<li><span class="sp__n">{e(n)}</span><span class="sp__u">{e(u)}</span>{strip(pat, f"{t["sp_days"]}: {u}")}</li>'
    dots = ''.join('<i class="rg' + (' rg--d' if k == 7 else '') + '"></i>' for k in range(12))
    feats = ''
    for k, (i, h, p) in enumerate(t['feats']):
        extra = f'<span class="rgs" aria-hidden="true">{dots}</span>' if k == 0 else ''
        feats += f'<li class="ft"><span class="ft__ic">{ico(i)}</span><div><h3>{e(h)}</h3><p>{e(p)}</p>{extra}</div></li>'
    chans = ''.join(f'<li>{e(c)}</li>' for c in t['ch'])

    who = ''
    for i, h, p, links in t['who']:
        ls = ''.join(f'<li><a href="{L(u)}">{e(n)}{ico("arrow-right", "ico ico--sm")}</a></li>' for n, u in links)
        who += f'<li class="who__i"><span class="ft__ic">{ico(i)}</span><h3>{e(h)}</h3><p>{e(p)}</p><ul class="who__l">{ls}</ul></li>'

    groups = TOOLS[t['lang']]['groups']
    n_tools = sum(len(g['items']) for g in groups)
    tg = ''
    for g in groups:
        items = ''.join(f'<li><a href="{L(it["h"])}" title="{e(it["d"])}">{ico(it["i"], "ico ico--sm")}{e(it["t"])}</a></li>' for it in g['items'])
        tg += f'<details class="tg" open><summary><span class="tg__h">{e(g["name"])}</span><span class="tg__n">{len(g["items"])}</span>{ico("chevron-down", "ico ico--sm chev")}</summary><ul>{items}</ul></details>'

    def cell(v):
        if v == 'y':
            return f'<td class="y">{ico("check", "ico ico--sm")}<span class="sr">{e(t["yes"])}</span></td>'
        if v == 'n':
            return f'<td class="n">{ico("minus", "ico ico--sm")}<span class="sr">{e(t["no"])}</span></td>'
        return f'<td>{e(v)}</td>'
    chead = ''.join(f'<th scope="col"{" class=\"me\"" if k == 1 else ""}>{e(c)}</th>' if c else '<td></td>' for k, c in enumerate(t['cmp_cols']))
    cbody = ''
    for name, vals in t['cmp_rows']:
        cells = ''
        for k, v in enumerate(vals):
            c = cell(v)
            if k == 0:
                c = c.replace('<td', '<td class="me"', 1).replace('class="me" class="', 'class="me ', 1)
            cells += c.replace('<td', f'<td data-l="{e(t["cmp_cols"][k + 1])}"', 1)
        cbody += f'<tr><th scope="row">{e(name)}</th>{cells}</tr>'

    plans = ''
    for k, (n, mx, pm, py, eq, lim, feat, cta) in enumerate(t['plans']):
        pop = k == t['pop_idx']
        per_y = e(t['per_y']) + (f'<span class="plan__eq">{e(t["per_y_eq"].format(v=(f"{eq}{t["cur"]}" if ru else f"${eq}")))}</span>' if eq else '')
        sub_m = e(t['per_m']) if k else e(t['free_word'])
        sub_y = per_y if k else e(t['free_word'])
        url = '/register' if k in (0, 3) else '/pricing'
        plans += (f'<li class="plan{" plan--pop" if pop else ""}" data-max="{mx}" data-name="{e(n)}">'
                  f'<div class="plan__top"><h3>{e(n)}</h3>{f"<span class=\"plan__badge\">{e(t['popular'])}</span>" if pop else ""}</div>'
                  f'<p class="plan__p"><span class="pm">{e(pm)}</span><span class="py">{e(py)}</span></p>'
                  f'<p class="plan__per"><span class="pm">{sub_m}</span><span class="py">{sub_y}</span></p>'
                  f'<p class="plan__lim">{e(lim)}</p><p class="plan__f">{e(feat)}</p>'
                  f'<a class="btn {"btn--primary" if pop else "btn--soft"} btn--block" href="{L(url)}" aria-label="{e(cta)}: {e(n)}">{e(cta)}</a></li>')
    prn = ''.join(f'<li>{ico("gift" if i == "gift" else "shield-check", "ico ico--sm")}{e(s)}</li>' for i, s in t['pr_note'])
    res = ''.join(f'<li class="rs"><a href="{L(u)}"><span class="rs__h">{e(h)}</span><span class="rs__p">{e(p)}</span></a></li>' for h, p, u in t['res'])
    faq = ''.join(f'<details class="faq__i"><summary>{e(q)}{ico("chevron-down", "ico ico--sm chev")}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]}, ensure_ascii=False)

    return f'''<main id="main" class="hm" tabindex="-1">
  <div class="proto" role="note"><span class="proto__l">{e(t['proto'])}</span><span>{e(t['proto_r'])}</span></div>

  <section class="hero" aria-labelledby="h1">
    <div class="hero__txt">
      <a class="offer" href="{L('/register')}">{ico('gift', 'ico ico--sm')}<span>{e(t['offer'])}</span>{ico('arrow-right', 'ico ico--sm')}</a>
      <h1 id="h1">{e(t['h1'])}</h1>
      <p class="lead">{e(t['lead'])}</p>
      <form class="chk" id="check" action="{L('/health')}" method="get" novalidate data-chk>
        <label class="chk__l" for="chk-url">{e(t['f_l'])}</label>
        <div class="chk__row">
          <div class="chk__f">{ico('globe', 'ico chk__ic')}<input class="chk__in" id="chk-url" name="url" type="text" inputmode="url" autocomplete="url" autocapitalize="off" spellcheck="false" placeholder="{e(t['f_ph'])}" aria-describedby="chk-hint chk-err" required></div>
          <button class="btn btn--primary btn--lg" type="submit">{e(t['f_btn'])}</button>
        </div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(t['f_err'])}"></p>
        <p class="chk__hint" id="chk-hint">{e(t['f_hint'])} <a href="{L('/register')}">{e(t['or_mon'])}</a></p>
      </form>
      <ul class="trust">{trust}</ul>
    </div>
    <div class="board" role="group" aria-label="{e(t['board_aria'])}">
      <div class="board__bar"><span class="board__h">{ico('activity', 'ico ico--sm')}{e(t['board_h'])}</span><span class="tag">{e(t['board_tag'])}</span><span class="board__d">{e(t['days'])}</span></div>
      <ul class="mrows">{rows}</ul>
      <div class="toast"><span class="toast__ic">{ico('bell', 'ico ico--sm')}</span><div><p class="toast__h">{e(t['toast_h'])}</p><p>{e(t['toast'])}</p></div></div>
    </div>
  </section>

  <section class="proof" aria-labelledby="proof-h"><h2 class="sr" id="proof-h">{e(t['proof_h'])}</h2><ul class="pfs">{proof}</ul><p class="src">{e(t['proof_src'])}</p></section>

  <section class="sec" id="how" aria-labelledby="how-h">
    <div class="sec__head"><h2 id="how-h">{e(t['how_h'])}</h2><p class="sec__p">{e(t['how_p'])}</p></div>
    <div class="how"><div class="steps" role="tablist" aria-orientation="vertical" aria-labelledby="how-h">{tabs}</div><div class="frame">{panels}</div></div>
  </section>

  <section class="sec" id="monitoring" aria-labelledby="mon-h">
    <div class="sec__head"><h2 id="mon-h">{e(t['mon2_h'])}</h2><p class="sec__p">{e(t['mon2_p'])}</p></div>
    <div class="mon">
      <div class="spw">
        <div class="sp" role="group" aria-label="{e(t['sp_title'])}"><p class="sp__t">{e(t['sp_title'])}</p><p class="sp__ok"><span class="dot dot--up" aria-hidden="true"></span>{e(t['sp_ok'])}</p><ul class="sp__rows">{sp_rows}</ul></div>
        <h3>{e(t['sp_h'])}</h3><p>{e(t['sp_p'])}</p>
      </div>
      <ul class="fts">{feats}</ul>
    </div>
    <div class="chans"><div><h3>{e(t['ch_h'])}</h3><p>{e(t['ch_p'])}</p></div><ul class="chans__l">{chans}</ul></div>
    <div class="ctas"><a class="btn btn--primary btn--lg" href="{L('/register')}">{e(t['mon_cta'])}</a><a class="btn btn--ghost btn--lg" href="{L('/monitoring')}">{e(t['mon_cta2'])}</a></div>
  </section>

  <section class="sec" id="compare" aria-labelledby="cmp-h">
    <div class="sec__head"><h2 id="cmp-h">{e(t['cmp_h'])}</h2><p class="sec__p">{e(t['cmp_p'])}</p></div>
    <div class="cmp"><table><thead><tr>{chead}</tr></thead><tbody>{cbody}</tbody></table></div>
    <p class="fair">{ico('alert-triangle', 'ico ico--sm')}{e(t['cmp_fair'])}</p>
    <div class="ctas"><a class="btn btn--ghost" href="{L('/compare')}">{e(t['cmp_cta'])}{ico('arrow-right', 'ico ico--sm')}</a><a class="btn btn--ghost" href="{L(t['cmp_mig'])}">{ico('download', 'ico ico--sm')}{e(t['cmp_cta2'])}</a></div>
  </section>

  <section class="sec pricing" id="pricing" aria-labelledby="pr-h" data-bill="m">
    <div class="sec__head sec__head--row"><div><h2 id="pr-h">{e(t['pr_h'])}</h2><p class="sec__p">{e(t['pr_p'])}</p></div>
      <div class="seg" role="group" aria-label="{e(t['bill_aria'])}"><button type="button" class="seg__b" data-bill-set="m" aria-pressed="true">{e(t['bill'][0])}</button><button type="button" class="seg__b" data-bill-set="y" aria-pressed="false">{e(t['bill'][1])}</button></div></div>
    <div class="calc"><label for="calc-n">{ico('calculator', 'ico ico--sm')}{e(t['calc_l'])}</label><div class="calc__row"><input type="range" id="calc-n" min="0" max="11" value="2" data-steps="5,10,20,30,50,75,100,150,300,500,750,1000" aria-describedby="calc-out"><output id="calc-out" for="calc-n" aria-live="polite" data-fit="{e(t['calc_fit'])}" data-big="{e(t['calc_big'])}"></output></div></div>
    <ol class="plans">{plans}</ol>
    <ul class="prn">{prn}<li><a href="{L('/pricing')}">{e(t['pr_all'])}{ico('arrow-right', 'ico ico--sm')}</a></li></ul>
  </section>

  <section class="sec" id="who" aria-labelledby="who-h"><div class="sec__head"><h2 id="who-h">{e(t['who_h'])}</h2></div><ul class="aud">{who}</ul></section>

  <section class="sec" id="tools" aria-labelledby="tools-h">
    <div class="sec__head sec__head--row"><div><h2 id="tools-h">{e(t['tools_h'])}</h2><p class="sec__p">{e(t['tools_p'].format(n=n_tools, g=len(groups)))}</p></div><a class="btn btn--ghost" href="{L('/tools')}">{e(t['tools_all'])}{ico('arrow-right', 'ico ico--sm')}</a></div>
    <div class="tgs">{tg}</div>
  </section>

  <section class="sec" id="research" aria-labelledby="res-h">
    <div class="sec__head sec__head--row"><div><h2 id="res-h">{e(t['res_h'])}</h2><p class="sec__p">{e(t['res_p'])}</p></div><div class="ctas ctas--tight"><a class="btn btn--ghost" href="{L('/research')}">{e(t['res_all'])}</a><a class="btn btn--ghost" href="{L('/articles')}">{e(t['res_blog'])}</a></div></div>
    <ul class="rss">{res}</ul>
  </section>

  <section class="sec faq" id="faq" aria-labelledby="faq-h"><div><h2 id="faq-h">{e(t['faq_h'])}</h2><p class="faq__ask">{e(t['faq_ask'])} <a href="mailto:support@enterno.io">support@enterno.io</a></p></div><div class="faq__l">{faq}</div></section>
  <script type="application/ld+json">{ld}</script>

  <section class="fin" aria-labelledby="fin-h">
    <h2 id="fin-h">{e(t['fin_h'])}</h2><p>{e(t['fin_p'])}</p>
    <div class="ctas ctas--c"><a class="btn btn--primary btn--lg" href="{L('/register')}">{e(t['fin_cta'])}</a><a class="btn btn--ghost btn--lg" href="#check" data-focus-check>{e(t['fin_cta2'])}</a></div>
  </section>
</main>'''


def footer_html(t):
    cols = ''
    for h, links in t['foot']:
        ls = ''.join(f'<li><a href="{e(href(t, u))}">{e(n)}</a></li>' for n, u in links)
        cols += f'<div class="fcol"><h2>{e(h)}</h2><ul>{ls}</ul></div>'
    legal = ''.join(f'<a href="{e(href(t, u))}">{e(n)}</a>' for n, u in t['legal'])
    return (f'<footer class="foot"><div class="foot__in"><div class="foot__brand"><a class="foot__logo" href="{e(t["base"])}/"><img src="logo.svg" alt="" width="28" height="28">Enterno.io</a>'
            f'<p>{e(t["foot_note"])}</p></div>{cols}</div><div class="foot__bot"><span>{e(t["copy_r"])}</span>{legal}</div></footer>\n')


def shell(lang, main):
    t = T[lang]
    src = (HDR / t['file']).read_text(encoding='utf-8')
    head, rest = src.split('<main id="main">', 1)
    tail = rest.split('</main>', 1)[1]
    head = re.sub(r'<title>.*?</title>', f'<title>{escape(t["title"])}</title>', head)
    head = head.replace('<link rel="stylesheet" href="header.css">', '<link rel="stylesheet" href="header.css">\n<link rel="stylesheet" href="home.css">')
    have = lambda k: f'id="i-{k}"' in head
    syms = ''.join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{EXTRA.get(k) or SPRITE[k]}</symbol>' for k in dict.fromkeys(ICONS) if not have(k))
    sprite = f'<svg width="0" height="0" class="sprite-x" aria-hidden="true"><defs>{syms}</defs></svg>\n'
    tail = tail.replace('<script src="header.js"></script>', '<script src="header.js"></script>\n<script src="home.js"></script>')
    out = head + sprite + main + '\n' + footer_html(t) + tail
    out = out.replace('30% с оплат клиентов 12 месяцев', '30% с оплат клиентов').replace('30% of client payments for 12 months', '30% of client payments')
    assert 'ё' not in out and 'Ё' not in out
    return out


if __name__ == '__main__':
    for lang in T:
        (D / T[lang]['file']).write_text(shell(lang, main_html(T[lang])), encoding='utf-8')
        print('ok', T[lang]['file'])
