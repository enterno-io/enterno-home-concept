#!/usr/bin/env python3
"""Сборка концепта главной enterno.io (RU и EN) поверх шапки из концепта шапки.

Запуск: python3 build.py
Берет index.html / en.html из ../header-redesign-20261215 (шапка, меню, поиск),
заменяет <main> на главную, добавляет футер, home.css и home.js.
Тарифы — enterno.io/pricing и /en/pricing (15.12.2026), цены конкурентов — compareHubCatalogMeta()
в src/compare-hub.php (тот же источник, что у /compare), счетчики — значения с живой главной 15.12.2026
(там они из базы, кэш 5 минут), статьи и справочники — блок «Статьи и руководства» живой главной.
Каналы оповещений — integrations.php и src/platform/notify.php. Логотипы сервисов — brand/ (icons-credits.json).
"""
import json
from urllib.parse import quote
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
    'star': '<path d="M12 2.5l2.94 5.95 6.56.96-4.75 4.63 1.12 6.54L12 17.49l-5.87 3.09 1.12-6.54L2.5 9.41l6.56-.96z"/>',
    'newspaper': '<path d="M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-2 2Zm0 0a2 2 0 0 1-2-2v-9c0-1.1.9-2 2-2h2"/><path d="M18 14h-8"/><path d="M15 18h-5"/><path d="M10 6h8v4h-8V6Z"/>',
}
ICONS = ['bell', 'gift', 'timer', 'map-pin', 'lock', 'activity', 'globe', 'code', 'users', 'briefcase', 'store', 'search',
         'trending-up', 'copy', 'check', 'x', 'alert-triangle', 'circle-check', 'zap', 'send', 'file-text', 'bar-chart-2',
         'plug', 'book-open', 'shield-check', 'arrow-right', 'chevron-down', 'layout-dashboard', 'credit-card', 'server',
         'heart-pulse', 'sparkles', 'calculator', 'download', 'minus', 'mail', 'settings', 'gauge', 'list-checks', 'bot',
         'file-code', 'lightbulb', 'scan-line', 'smartphone', 'newspaper', 'rocket', 'clock', 'megaphone', 'list']
ICONS += sorted({it['i'] for g in TOOLS['ru']['groups'] for it in g['items']})

e = escape


def ico(name, cls='ico'):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"></use></svg>'


def logo(name, size=28):
    """Логотип сервиса из brand/ (настоящий знак владельца, файл рядом со страницей)."""
    return f'<img class="lg" src="brand/{name}.svg" alt="" width="{size}" height="{size}" loading="lazy" decoding="async">'


def tool_desc(lang, path):
    for g in TOOLS[lang]['groups']:
        for it in g['items']:
            if it['h'] == path:
                return it['d']
    raise KeyError(path)


# Мониторы в примере панели: имя, состояние, аптайм, деталь, рисунок полосы за 30 дней (o — норма, w — замедление, d — простой)
BOARD = [
    ('shop.example.ru', 'up', '99,98%', '99.98%', 'HTTP 200, 184 мс', 'HTTP 200, 184 ms', 'o' * 17 + 'w' + 'o' * 12),
    ('api.example.ru', 'up', '100%', '100%', 'HTTP 200, 96 мс', 'HTTP 200, 96 ms', 'o' * 30),
    ('example.ru', 'warn', '99,91%', '99.91%', 'SSL истекает через 12 дней', 'SSL expires in 12 days', 'o' * 9 + 'd' + 'o' * 20),
    ('old.example.ru', 'down', '98,70%', '98.70%', 'HTTP 502, 4 мин', 'HTTP 502, 4 min', 'o' * 22 + 'w' + 'o' * 6 + 'd'),
]

# Каналы оповещений: значок (brand/<файл> или sprite:<имя>), подписи RU/EN. Источник — вкладки integrations.php.
CHANNELS = [
    ('sprite:mail', 'Почта', 'Email'), ('telegram', 'Telegram', 'Telegram'), ('bitrix24', 'Битрикс24', 'Bitrix24'),
    ('slack', 'Slack', 'Slack'), ('discord', 'Discord', 'Discord'), ('teams', 'Microsoft Teams', 'Microsoft Teams'),
    ('google-chat', 'Google Chat', 'Google Chat'), ('pagerduty', 'PagerDuty', 'PagerDuty'), ('jira', 'Jira', 'Jira'),
    ('splunk', 'Splunk On-Call', 'Splunk On-Call'), ('sprite:smartphone', 'Push-уведомления', 'Push notifications'),
    ('sprite:plug', 'Вебхук с HMAC', 'Webhook with HMAC'),
]
VIA = [('zapier', 'Zapier'), ('make', 'Make'), ('n8n', 'n8n'), ('mattermost-icon', 'Mattermost')]
SOCIAL = [('telegram', 'Telegram', '@enterno_io', 'https://t.me/enterno_io'),
          ('vk', 'ВКонтакте', 'vk.ru/enterno_io', 'https://vk.ru/enterno_io'),
          ('dzen', 'Дзен', 'dzen.ru/enterno_io', 'https://dzen.ru/enterno_io')]

FOOT_RU = [
    ('Мониторинг', [('Мониторинг сайтов', '/monitoring'), ('Мониторинг cron-задач', '/heartbeat'), ('Статус-страницы', '/status-settings'),
                    ('Интеграции и оповещения', '/integrations'), ('Инциденты', '/incidents'), ('Бренд в ответах нейросетей', '/ai-visibility'),
                    ('Контроль SEO после обновления', '/seo-guard'), ('Радар конкурентов', '/radar')]),
    ('Аудит сайта', [('HTTP заголовки', '/headers'), ('HTTP-запрос', '/extended'), ('Проверка сайта: общая оценка', '/health'), ('Скорость сайта', '/speed'),
                     ('Безопасность', '/security'), ('SEO-аудит', '/seo-audit'), ('Цепочки редиректов', '/redirects'), ('Битые ссылки', '/broken-links'),
                     ('HTTP/2 и HTTP/3', '/protocol-test'), ('HAR Analyzer', '/har'), ('Коды ответа HTTP', '/http-status'), ('HTTP-сравнение', '/http-compare')]),
    ('DNS и домен', [('DNS Lookup', '/dns'), ('Обновление DNS', '/propagation'), ('Проверка MX-записей', '/mx-lookup'), ('WHOIS', '/whois'),
                     ('Поддомены', '/subdomain-enum'), ('Сайты на одном IP', '/reverse-ip'), ('Определитель CMS', '/cms'), ('Технологии сайта', '/tech-detect'),
                     ('Скриншот сайта', '/screenshot')]),
    ('Безопасность', [('SSL проверка', '/ssl'), ('CSP', '/csp'), ('CORS', '/cors'), ('Cookie', '/cookie'), ('Генератор паролей', '/password-generator'),
                      ('Смешанный контент', '/mixed-content'), ('Проверка на вирусы', '/malware'), ('PHP2Shell', '/php2shell'), ('nginx2root', '/nginx2root'),
                      ('Черные списки спама', '/spam'), ('Проверка IP (AbuseIPDB)', '/abuse'), ('Проверка РКН', '/rkn'), ('Согласие на cookie', '/compliance')]),
    ('О сервисе', [('О нас', '/about'), ('Все инструменты', '/tools'), ('Тарифы', '/pricing'), ('API документация', '/api-docs'),
                   ('MCP-сервер (Claude Desktop)', '/mcp-server'), ('Статьи', '/articles'), ('Справка', '/help'), ('Сравнения', '/compare'),
                   ('Проверено Enterno', '/verified'), ('Партнерская программа', '/partners'), ('Реферальная программа', '/referral'),
                   ('Реклама на сайте', '/advertise'), ('IP-адреса мониторинга', '/monitoring-ips'), ('Контакты', '/contact')]),
]
FOOT_EN = [
    ('Monitoring', [('Website monitoring', '/monitoring'), ('Cron job monitoring', '/heartbeat'), ('Status pages', '/status-settings'),
                    ('Integrations and alerts', '/integrations'), ('Incidents', '/incidents'), ('AI visibility', '/ai-visibility'),
                    ('SEO release check', '/seo-guard'), ('Competitor radar', '/radar')]),
    ('Site audit', [('HTTP Headers', '/headers'), ('HTTP request', '/extended'), ('Website health score', '/health'), ('Website speed', '/speed'),
                    ('Security', '/security'), ('SEO Audit', '/seo-audit'), ('Redirect Chain', '/redirects'), ('Broken Links', '/broken-links'),
                    ('HTTP/2 and HTTP/3', '/protocol-test'), ('HAR Analyzer', '/har'), ('HTTP status codes', '/http-status'), ('HTTP Compare', '/http-compare')]),
    ('DNS and domain', [('DNS Lookup', '/dns'), ('DNS propagation', '/propagation'), ('MX Lookup', '/mx-lookup'), ('WHOIS', '/whois'),
                        ('Subdomains', '/subdomain-enum'), ('Reverse IP lookup', '/reverse-ip'), ('CMS Detector', '/cms'), ('Site technologies', '/tech-detect'),
                        ('Screenshot', '/screenshot')]),
    ('Security', [('SSL Check', '/ssl'), ('CSP', '/csp'), ('CORS', '/cors'), ('Cookie', '/cookie'), ('Password Generator', '/password-generator'),
                  ('Mixed content', '/mixed-content'), ('Malware check', '/malware'), ('PHP2Shell', '/php2shell'), ('nginx2root', '/nginx2root'),
                  ('Spam blacklists', '/spam'), ('IP Abuse Check', '/abuse'), ('RKN Check', '/rkn'), ('Cookie consent', '/compliance')]),
    ('About', [('About us', '/about'), ('All Tools', '/tools'), ('Pricing', '/pricing'), ('API Documentation', '/api-docs'),
               ('MCP Server (Claude Desktop)', '/mcp-server'), ('Articles', '/articles'), ('Help', '/help'), ('Comparisons', '/compare'),
               ('Verified by Enterno', '/verified'), ('Partner program', '/partners'), ('Referral Program', '/referral'),
               ('Advertise', '/advertise'), ('Monitoring IP addresses', '/monitoring-ips'), ('Contact', '/contact')]),
]

T = {
    'ru': dict(
        lang='ru', file='index.html', base='https://enterno.io', title='enterno.io: проверка сайта онлайн с AI-диагнозом и мониторинг 24/7, концепт главной',
        proto='Прототип главной enterno.io', proto_r='Тарифы, цены конкурентов, счетчики и статьи — с enterno.io на 15.12.2026',
        offer='14 дней тарифа «Штурман» бесплатно после подтверждения почты',
        h1='Проверка сайта онлайн с AI-диагнозом и мониторинг 24/7',
        lead='Проверим доступность, SSL, DNS, заголовки безопасности и скорость за несколько секунд. AI объяснит, что не так, и напишет готовое ТЗ для разработчика, а монитор сообщит в Telegram или Битрикс24, если сайт перестанет отвечать.',
        f_l='Адрес сайта', f_ph='example.ru', f_btn='Проверить сайт', f_err='Введите адрес сайта, например example.ru',
        tabs_aria='Что проверить', tabs=[('Сайт целиком', '/health', 'Проверить сайт'), ('SSL', '/ssl', 'Проверить SSL'), ('DNS', '/dns', 'Проверить DNS'), ('Скорость', '/speed', 'Проверить скорость')],
        ex_l='Попробуйте:', ex=['enterno.io', 'ya.ru', 'gosuslugi.ru'], ex_aria='Подставить адрес {d}',
        f_hint='Без регистрации. В отчете оценка, AI-диагноз и список исправлений.',
        trust=[('bell', 'Тревога только после 3 неудачных проверок подряд'), ('credit-card', 'Без карты'), ('server', 'Серверы и данные в России')],
        or_mon='Сразу добавить монитор',
        board_aria='Пример панели мониторинга', board_h='Мониторы', board_tag='Пример', days='30 дней',
        st={'up': 'Работает', 'warn': 'Внимание', 'down': 'Не отвечает'},
        toast_h='Telegram, @enterno_monitor_bot', toast='old.example.ru не отвечает: HTTP 502 во всех 3 точках проверки. Начало в 14:02.',
        why_h='Почему Enterno.io', live_l='Счетчики обновляются автоматически',
        live=[('279', 0, ' тыс.', 'проверок мониторов за последние сутки, со всех точек'),
              ('196', 0, '', 'сбоев зафиксировали за сутки'),
              ('1.6', 1, ' млн', 'проверок инструментами за последние 90 дней'),
              ('69', 0, '', 'бесплатных инструментов диагностики')],
        live_src='На сайте цифры за сутки считаются по проверкам мониторов и инцидентам в базе, обновление раз в 5 минут. В концепте — значения с сервиса на 15.12.2026, 17:02 МСК.',
        why=[('gift', '10 мониторов бесплатно', 'Проверки без регистрации и 10 мониторов раз в 5 минут навсегда. Карта не нужна.'),
             ('shield-check', 'Тревога только по подтвержденному сбою', 'Пишем после трех неудачных проверок подряд, а не после одной. На «Штурмане» сайт проверяют 12 точек: если он не открывается только из одной страны, это частичный сбой, и он не будит вас ночью.'),
             ('sparkles', 'AI-диагноз и готовое ТЗ', 'YandexGPT объясняет причину каждой проблемы и пишет задачу для разработчика с готовым кодом.'),
             ('code', 'API, вебхуки и MCP', 'REST API для автоматизации, вебхуки с HMAC-подписью, MCP-сервер для AI-ассистентов.'),
             ('bell', 'Мониторинг 24/7', 'Проверка до раза в минуту. Сбой, конец SSL или домена: сообщим в Telegram, Битрикс24 и еще 10 каналов.'),
             ('layout-dashboard', 'Статус-страницы', 'Публичная страница доступности для ваших клиентов на любом тарифе.')],
        ai_h='AI находит проблему и сразу пишет ТЗ', ai_model='YandexGPT',
        ai_models=[('shield-check', 'Русские отчеты: YandexGPT', 'Модель работает в Яндекс Облаке. Данные сайта не покидают Россию, обработка по 152-ФЗ.'),
                   ('gift', 'Бесплатно и без регистрации', 'AI-диагноз входит в бесплатную проверку сайта: вставьте адрес и получите отчет с готовым ТЗ.')],
        ai_p='Пример отчета: слева проверка сайта, справа задача, которую AI написал по найденной проблеме. Можно скопировать и отправить разработчику.',
        rep_h='Проверка example.ru', rep_score='78 из 100', rep=[('ok', 'HTTPS и редирект с HTTP'), ('warn', 'SSL: 12 дней до окончания'), ('bad', 'Content-Security-Policy не задан'),
                                                               ('warn', 'HSTS без includeSubDomains'), ('warn', 'TTFB 420 мс, норма до 200 мс'), ('ok', 'DNS и MX-записи')],
        rep_more='Еще 42 проверки',
        ai_flag='Проблема найдена', ai_t='Content-Security-Policy не задан',
        ai_why='Без этого заголовка браузер выполнит любой внедренный на страницу скрипт. Это открывает дорогу XSS-атакам.',
        ai_spec='Готовое ТЗ для разработчика: добавьте в конфигурацию nginx',
        ai_note='Сначала проверьте на тестовой копии: строгая политика может заблокировать сторонние скрипты, например счетчики.',
        copy='Скопировать', copied='Скопировано', copy_fail='Выделено, нажмите Ctrl+C', ex_note='Пример отчета',
        caps_h='Где еще работает AI',
        caps=[('lightbulb', 'AI-рекомендации', 'Советы AI по сайтам под наблюдением в кабинете. С тарифа «Штурман».', '/pricing'),
              ('bot', 'MCP-сервер', 'AI-ассистент (Claude, Cursor и другие) сам проверяет сайт через Enterno.io.', '/mcp-server'),
              ('scan-line', 'AI Readiness', 'Пускает ли сайт AI-краулеры: YandexAdditional, Google-Extended, PerplexityBot и другие.', '/ai-check'),
              ('trending-up', 'Бренд в ответах нейросетей', 'Упоминают ли ваш бренд YandexGPT, Perplexity и Google AI Overviews. Первая проверка бесплатно.', '/ai-visibility'),
              ('file-text', 'llms.txt', None, '/llms-txt')],
        how_h='Как это работает',
        steps=[('Проверьте сайт', '48 проверок: HTTP-ответ, редиректы, DNS, SSL, заголовки безопасности, Core Web Vitals.'),
               ('Получите AI-диагноз', 'AI объясняет, что не так, и пишет ТЗ: что поменять и в каком файле.'),
               ('Включите мониторинг', 'Монитор повторяет проверку раз в 1–5 минут и сообщает, если сайт сломался.')],
        mon2_h='Узнайте о сбое раньше клиентов',
        mon2_p='Мониторинг есть на любом тарифе, включая бесплатный: 10 сайтов с проверкой раз в 5 минут.',
        sp_title='Статус example.ru', sp_ok='Все системы работают', sp_rows=[('Сайт', '99,98%'), ('API', '100%'), ('Оплата', '99,91%')], sp_days='90 дней',
        sp_h='Статус-страница на любом тарифе',
        sp_p='Покажите клиентам, что все работает, или сообщите о сбое раньше, чем они начнут звонить. С тарифа «Штурман» без подписи Enterno, с «Капитана» на вашем домене.',
        feats=[('map-pin', 'До 12 точек проверки', 'Видно, лежит сайт у всех или только в одном регионе. С тарифа «Штурман».'),
               ('lock', 'SSL и срок домена', 'Предупредим заранее, пока сертификат или домен не истекли.'),
               ('timer', 'Мониторинг cron-задач', 'Heartbeat-монитор ждет сигнал от задачи и поднимет тревогу, если она не отчиталась вовремя.'),
               ('activity', 'HTTP, DNS, ping и UDP', 'Код и время ответа сайта, DNS-записи, доступность сервера.')],
        ch_h='Оповещения там, где вы работаете', ch_p='Каналы подключаются на любом тарифе, включая бесплатный.',
        ch_via='Через вебхук также подключаются',
        mon_cta='Добавить монитор бесплатно', mon_cta2='Все интеграции',
        who_h='Кому подходит Enterno.io',
        who=[('store', 'Владельцам сайтов и магазинов', 'Сайт упал ночью — вы узнаете раньше клиентов, а утром получите отчет о доступности за неделю.',
              [('Мониторинг', '/monitoring'), ('Проверка сайта', '/health'), ('Статус-страница', '/status-settings')]),
             ('code', 'Разработчикам и DevOps', 'Проверки после каждого релиза через REST API и вебхуки. MCP-сервер дает AI-ассистенту проверять сайт самому.',
              [('API', '/api-docs'), ('MCP-сервер', '/mcp-server'), ('Массовая проверка', '/batch')]),
             ('briefcase', 'Агентствам и студиям', 'Все сайты клиентов в одном кабинете: до 750 мониторов, команда до 30 человек с ролями, отчеты под вашим брендом.',
              [('Тарифы для команд', '/pricing'), ('Партнерская программа, 30%', '/partners')]),
             ('trending-up', 'SEO-специалистам', 'Контроль SEO после обновления сайта, бренд в ответах нейросетей и радар цен конкурентов.',
              [('Контроль SEO после обновления', '/seo-guard'), ('Бренд в ответах нейросетей', '/ai-visibility'), ('Радар конкурентов', '/radar')])],
        tools_h='Бесплатные инструменты диагностики', tools_p='{n} проверок в {g} разделах. Без регистрации, с дневными лимитами.', tools_all='Все инструменты',
        cmp_h='Чем Enterno.io отличается от аналогов',
        cmp_p='Цены те же, что на страницах сравнения enterno.io/compare. Где другой сервис сильнее, так и пишем.',
        cmp_cols=['', 'Enterno.io', 'UptimeRobot', 'Better Stack', 'Pingdom', 'StatusCake'],
        cmp_rows=[('Бесплатный тариф', ['10 мониторов, раз в 5 мин', '50 мониторов', '10 мониторов', 'нет', '10 мониторов']),
                  ('Платные тарифы', ['75 мониторов за 490 ₽ в месяц', 'Pro от $7 в месяц', 'от $34 в месяц за место', 'от $10 в месяц', 'от £20,41 в месяц']),
                  ('AI-диагноз и готовое ТЗ', ['y', 'n', 'n', 'n', 'n']),
                  ('Оплата в рублях', ['y', 'n', 'n', 'n', 'n']),
                  ('Интерфейс на русском', ['y', 'n', 'n', 'n', 'n']),
                  ('Диагностика: DNS, SSL, заголовки, скорость', ['69 инструментов', 'n', 'n', 'только скорость', 'скорость, SSL, домены'])],
        yes='есть', no='нет',
        cmp_fair='UptimeRobot дает 50 бесплатных мониторов, это больше, чем у нас. Better Stack сильнее в дежурствах и звонках дежурному.',
        cmp_more='Сравнить подробно:', cmp_links=[('с UptimeRobot', '/compare/uptimerobot'), ('с Pingdom', '/compare/pingdom'),
                                                   ('с HetrixTools', '/compare/hetrixtools'), ('со StatusCake', '/compare/statuscake')],
        cmp_cta='Все 25 сравнений', cmp_cta2='Переезд с UptimeRobot: импорт CSV', cmp_mig='/compare/uptimerobot',
        pr_h='Тарифы', pr_p='Начните бесплатно. Для растущих проектов, команд и агентств — мультирегион, роли и отчеты под вашим брендом.',
        bill=('Помесячно', 'За год, −30%'), bill_aria='Период оплаты',
        calc_l='Сколько сайтов и сервисов проверять?',
        calc_fit='Для {n} мониторов подойдет «{p}»', calc_big='Больше 750 мониторов: корпоративный тариф, напишите нам',
        per_m='в месяц', per_y='в год', per_y_eq='≈ {v} в месяц', free_word='бесплатно навсегда', popular='Популярный', top='Максимум',
        plans=[('Разведчик', 10, '0 ₽', '0 ₽', 0, '10 мониторов, раз в 5 мин', ['Все каналы оповещений', 'Все 69 инструментов', 'Статус-страница', 'История 14 дней'], 'Начать бесплатно'),
               ('Пионер', 75, '490 ₽', '4 116 ₽', 343, '75 мониторов, раз в 3 мин', ['1 500 API-запросов в день', 'PDF-экспорт результатов', 'Командный доступ и журнал действий', 'История 60 дней'], 'Выбрать «Пионер»'),
               ('Штурман', 150, '1 490 ₽', '12 516 ₽', '1 043', '150 мониторов, раз в 1 мин', ['До 12 точек проверки', 'AI-рекомендации и RUM (Web Vitals)', 'Статус-страница без подписи Enterno', 'Команда до 5, история 90 дней'], 'Попробовать 14 дней бесплатно'),
               ('Капитан', 750, '3 990 ₽', '33 516 ₽', '2 793', '750 мониторов, раз в 1 мин', ['Команда до 30 с ролями', 'White-label отчеты', 'Статус-страница на своем домене', 'Приоритетная поддержка, история 730 дней'], 'Выбрать «Капитан»')],
        cur=' ₽', pop_idx=2, top_idx=3,
        pr_note=[('gift', '14 дней «Штурмана» после подтверждения почты, карта не нужна'), ('shield-check', 'Возврат в течение 7 дней без вопросов')],
        pr_all='Сравнить все тарифы',
        inc_h='Как выглядит один сбой', inc_p='Пример на «Штурмане», проверка раз в минуту. Время московское.',
        inc=[('14:02', 'down', 'Первая проверка не прошла', 'HTTP 502. Пока молчим: одна ошибка бывает и случайной.'),
             ('14:04', 'down', 'Сбой подтвержден', 'Третья проверка подряд снова 502, и не из одной точки, а из всех.'),
             ('14:04', 'warn', 'Сообщение в Telegram и Битрикс24', '«shop.example.ru не отвечает: HTTP 502». Дежурный видит его в рабочем чате.'),
             ('14:04', 'warn', 'Статус-страница', 'Клиенты видят «Не работает» без вашего участия.'),
             ('14:31', 'up', 'Сайт снова отвечает', 'Приходит «Восстановлен», статус-страница снова зеленая.')],
        inc_sum='Простой 29 минут: причина и длительность остаются в истории инцидентов.',
        dc_h='Сколько стоит ваш простой', dc_p='Посчитайте прямые потери выручки и сравните их с ценой мониторинга.',
        dc_rev='Выручка сайта в месяц, ₽', dc_rev_v=1000000, dc_min='Сколько длился простой, минут', dc_min_v=60,
        dc_price=490, dc_plan='«Пионер»', dc_cur='₽',
        dc_big='Такой простой стоит около {loss}: в {x} раза больше, чем месяц тарифа {plan} ({price}).',
        dc_small='Такой простой стоит около {loss}. Месяц тарифа {plan} — {price}, а сбой за месяц редко бывает один.',
        dc_empty='Введите выручку и длительность простоя — посчитаем потери.', dc_lt='меньше 1 ₽',
        dc_note='Только прямая выручка. Зарплата инженеров, штрафы по SLA и репутация — в полном калькуляторе.', dc_more='Полный калькулятор простоя',
        rv_h='Все, что мы пишем, можно проверить', rv_p='Не просим верить на слово: вот что открыто каждому.',
        proof=[('list', 'Открытый журнал изменений', '190 записей за полгода, у каждой дата. Последняя — 3 декабря 2026.', '/changelog', 'Открыть журнал'),
               ('shield-check', 'Открытые правила оценки', 'Пороги каждой оценки опубликованы. Отметку «Проверено Enterno» сейчас держат 52 домена, и она снимается сама, если сайт перестал проходить проверки.', '/verified', 'Посмотреть каталог'),
               ('bar-chart-2', 'Сравнение с конкурентами', 'UptimeRobot, Better Stack, Pingdom и StatusCake: цены, лимиты и где мы слабее.', '/compare', 'Сравнить')],
        badges=[('lock', 'SSL-шифрование'), ('server', 'Хостинг в России'), ('shield-check', 'Соответствие 152-ФЗ'), ('activity', 'Целевая доступность 99,5%')],
        mat_h='Статьи, исследования и справочники', mat_p='Пишем о мониторинге, безопасности и скорости сайтов. Новые материалы появляются здесь сами.',
        res=[('7,3 млн', 'проверок мониторов разобрали: медианный аптайм 99,48%', 'Состояние аптайма сайтов в 2026 году', '/articles/state-of-website-uptime-2026'),
             ('30,4%', 'запросов уже идут по HTTP/3, а в зоне .ru — 7,1% сайтов', 'HTTP/3 в 2026 году', '/s/research-http3-quic-adoption-2026'),
             ('в 8 раз', 'расходятся источники о доле IPv6 в России', 'IPv6 в России 2026', '/s/research-ipv6-adoption-runet-2026')],
        fresh_h='Свежие статьи', fresh_all='Все статьи',
        fresh=[('Мониторинг', 'Uptime Kuma или SaaS-мониторинг: честный расчет TCO в 2026', '14.12.2026', '3 мин', '/articles/uptime-kuma-vs-saas'),
               ('SSL/TLS', 'Каждый 18-й сайт в шаге от просрочки SSL: замер 7 220 доменов', '14.12.2026', '2 мин', '/articles/ssl-expiry-near-miss-study'),
               ('Сети', 'Белые списки мобильного интернета: как проверить, открывается ли сайт', '13.12.2026', '4 мин', '/articles/mobile-whitelist-site-check')],
        hubs_h='Справочники', hubs_all='все',
        hubs=[('book-open', 'Глоссарий', '/glossary', [('Edge Runtime', '/s/glossary-edge-runtime'), ('MX-запись DNS', '/s/glossary-mx-record')]),
              ('list-checks', 'Как сделать', '/how-to', [('Настроить DMARC', '/s/how-to-setup-dmarc-record'), ('Настроить CORS', '/s/how-to-configure-cors')]),
              ('plug', 'Порты', '/ports', [('Порт 2181, Zookeeper', '/s/port-2181'), ('Порт 7000, Cassandra', '/s/port-7000')]),
              ('lock', 'SSL-ошибки', '/ssl-errors', [('ERR_DNS_NO_MATCHING_SUPPORTED_ALPN', '/s/ssl-error-err-dns-no-matching-supported-alpn'), ('SEC_ERROR_UNKNOWN_ISSUER', '/s/ssl-error-sec-error-unknown-issuer')]),
              ('search', 'Альтернативы', '/alternatives', [('Альтернативы SSL Labs', '/s/alternatives-ssllabs'), ('Альтернативы MXToolbox', '/s/alternatives-mxtoolbox')]),
              ('code', 'HTTP', '/headers', [('HTTP-заголовки', '/headers'), ('HTTP-коды ответа', '/status-codes')])],
        faq_h='Вопросы о сервисе', faq_ask='Не нашли ответ? Напишите нам:',
        faq=[('Проверка сайта действительно бесплатная?', 'Да. Проверки без регистрации доступны всем с дневными лимитами. После регистрации — 10 мониторов бесплатно навсегда и история проверок.'),
             ('Что делает AI в отчете?', 'После проверки AI разбирает результаты: объясняет простым языком, что не так и чем это грозит, и пишет задачу для разработчика с примером настройки сервера. Русские отчеты разбирает YandexGPT в Яндекс Облаке, данные остаются в России. Это бесплатно.'),
             ('Чем проверка отличается от мониторинга?', 'Проверка показывает состояние сайта в момент запуска. Монитор повторяет ее каждые 1–5 минут и сообщает о сбое, а также о скором окончании SSL или домена.'),
             ('Куда приходят оповещения?', 'На почту, в Telegram через бота @enterno_monitor_bot, в Битрикс24, Slack, Discord, Microsoft Teams, Google Chat, PagerDuty, Jira, Splunk On-Call, push-уведомлением и на вебхук с HMAC-подписью. Через вебхук подключаются Zapier, Make, n8n, и Mattermost. Каналы доступны на любом тарифе.'),
             ('Нужна ли карта для пробного периода?', 'Нет. После подтверждения почты аккаунт получает 14 дней тарифа «Штурман». Бесплатный «Разведчик» остается с вами бессрочно.'),
             ('Как перенести мониторы из UptimeRobot?', 'Выгрузите CSV и загрузите его в разделе «Мониторы → Импорт». Сначала покажем, что будет создано, и только после подтверждения создадим мониторы.'),
             ('Есть ли API и подключение AI-ассистентов?', 'Да: REST API (200 запросов в день на бесплатном тарифе), вебхуки и MCP-сервер, через который AI-ассистент проверяет сайт сам.'),
             ('Где хранятся данные?', 'Серверы и данные находятся в России, обработка по 152-ФЗ. Оплата в рублях.')],
        news_h='Разборы сбоев и новости для владельцев сайтов', news_p='В Telegram разбираем новости: что они значат для вашего сайта и что проверить у себя. ВКонтакте и в Дзене — наши статьи и исследования.',
        soc_d=['Разборы новостей и что проверить на своем сайте', 'Статьи и исследования о сайтах', 'Длинные статьи и исследования'], soc_go='Подписаться',
        nl_h='Дайджест на почту', nl_p='Раз в неделю, по вторникам в 10:00: новые статьи и справочники за неделю. Отписаться можно одной ссылкой в письме.', nl_l='Email', nl_ph='Ваш email', nl_btn='Подписаться',
        upd_h='Что изменилось в сервисе', upd_all='Весь журнал', upd_rss='RSS журнала', upd_idea='Предложить функцию',
        upd=[('2026-12-03', '3 декабря', 'Heartbeat-мониторы присылают «Недоступен» и «Восстановлен» и для сбоев, о которых сообщает сама задача.'),
             ('2026-11-30', '30 ноября', 'Проверка блокировок РКН честнее: при чистом результате предупреждает, что блокировки через ТСПУ без записи в реестре она не видит.'),
             ('2026-11-30', '30 ноября', 'Проверка блокировок РКН снова показывает доступность сайта с узлов в России.')],
        stat_h='Статус самого Enterno.io', stat_p='Сбои и плановые работы сервиса — на открытой статус-странице. Подпишитесь, и узнаете о них раньше, чем заметите сами.', stat_btn='Открыть статус', stat_ok='Все системы работают',
        nl_err='Введите email, например name@example.ru', nl_demo='В концепте форма ничего не отправляет. На сайте здесь будет подписка.',
        fin_h='Первый монитор за минуту',
        fin_p='Вставьте адрес, выберите, куда писать, и монитор начнет проверять сайт. Карта не нужна.',
        fin_pts=['10 сайтов бесплатно навсегда', '14 дней «Штурмана» после подтверждения почты', 'Оповещения в Telegram, Битрикс24 и еще 10 каналов'],
        fin_cta='Создать аккаунт', fin_cta2='Проверить сайт без регистрации',
        fin_card='Новый монитор', fin_steps=[('0:00', 'Адрес сайта', 'shop.example.ru'), ('0:20', 'Куда писать', 'Telegram и Битрикс24'), ('0:40', 'Монитор работает', 'проверка раз в 5 минут')],
        fin_ok='Сайт отвечает: HTTP 200, 184 мс',
        foot=FOOT_RU, tagline='Инструменты мониторинга и анализа сайтов',
        hubs_foot=[('HTTP-заголовки', '/headers'), ('HTTP-коды', '/status-codes'), ('SSL ошибки', '/ssl-errors'), ('TCP/UDP порты', '/ports'),
                   ('Глоссарий', '/glossary'), ('How-to гайды', '/how-to'), ('Исследования', '/research'), ('Альтернативы', '/alternatives')],
        copy_r='© 2025–2026 Enterno.io. Все права защищены.',
        consent='Как мы обрабатываем персональные данные — в {privacy}. Согласие на обработку дается отдельно: при регистрации и в формах ({consent}), аналитические cookies можно отключить в баннере. Условия сервиса — в {offer}, подробнее о законе — {law}.',
        consent_l=[('privacy', 'Политике конфиденциальности', '/privacy'), ('consent', 'текст согласия', '/consent'), ('offer', 'Оферте', '/offer'), ('law', '152-ФЗ', '/152-fz')],
        meta=['Хостинг: Selectel', 'Разработка и дизайн'], dev='enterno.ru',
        foot_note='Концепт для согласования. Ссылки ведут на текущие страницы enterno.io, примеры панелей вымышлены.',
        soc_names=['Telegram', 'ВКонтакте', 'Дзен'],
    ),
    'en': dict(
        lang='en', file='en.html', base='https://enterno.io/en', title='enterno.io: website checker with AI diagnosis and 24/7 uptime monitoring, homepage concept',
        proto='Prototype of the enterno.io homepage', proto_r='Plans, competitor prices, counters and articles from enterno.io as of 15.12.2026',
        offer='14-day Navigator trial after you confirm your email',
        h1='Website checker with AI diagnosis and 24/7 uptime monitoring',
        lead='We check availability, SSL, DNS, security headers and speed in seconds. AI explains what is wrong and writes a ready-made task for your developer, and a monitor messages you on Telegram or Slack the moment the site stops responding.',
        f_l='Website address', f_ph='example.com', f_btn='Check website', f_err='Enter a website address, for example example.com',
        tabs_aria='What to check', tabs=[('Whole site', '/health', 'Check website'), ('SSL', '/ssl', 'Check SSL'), ('DNS', '/dns', 'Check DNS'), ('Speed', '/speed', 'Check speed')],
        ex_l='Try:', ex=['enterno.io', 'wikipedia.org', 'github.com'], ex_aria='Use {d}',
        f_hint='No sign-up. The report has a score, an AI diagnosis and a list of fixes.',
        trust=[('bell', 'Alerts only after 3 failed checks in a row'), ('credit-card', 'No card required'), ('layout-dashboard', 'Status page on every plan')],
        or_mon='Add a monitor right away',
        board_aria='Example monitoring dashboard', board_h='Monitors', board_tag='Example', days='30 days',
        st={'up': 'Up', 'warn': 'Attention', 'down': 'Down'},
        toast_h='Telegram, @enterno_monitor_bot', toast='old.example.ru is down: HTTP 502 from all 3 check locations. Started at 14:02.',
        why_h='Why Enterno.io', live_l='Counters update automatically',
        live=[('279', 0, 'K', 'monitor checks in the last 24 hours, from every location'),
              ('196', 0, '', 'outages recorded in 24 hours'),
              ('1.6', 1, 'M', 'tool checks over the last 90 days'),
              ('69', 0, '', 'free diagnostic tools')],
        live_src='On the site the 24-hour figures are counted from monitor checks and incidents in the database every 5 minutes. The concept shows the service values as of 15.12.2026, 17:02 Moscow time.',
        why=[('gift', '10 free monitors', 'Checks without sign-up and 10 monitors every 5 minutes, free forever. No card needed.'),
             ('shield-check', 'Alerts only for confirmed outages', 'We message you after three failed checks in a row, not after one. On Navigator 12 locations check the site: if it fails from just one country, that is a partial outage and it does not wake you up at night.'),
             ('sparkles', 'AI diagnosis and a ready task', 'ChatGPT explains the cause of every problem and writes a task for your developer with ready-to-paste code.'),
             ('code', 'API, webhooks and MCP', 'A REST API for automation, HMAC-signed webhooks and an MCP server for AI assistants.'),
             ('bell', '24/7 monitoring', 'Checks up to every minute. Downtime, SSL or domain expiry: we tell you on Telegram, Slack and 10 more channels.'),
             ('layout-dashboard', 'Status pages', 'A public uptime page for your customers on every plan.')],
        ai_h='AI finds the problem and writes the fix', ai_model='ChatGPT',
        ai_models=[('globe', 'English reports: ChatGPT', 'OpenAI\'s ChatGPT models analyse the report. We ask for your consent before any data is sent abroad.'),
                   ('shield-check', 'Russian reports: YandexGPT', 'Runs in Yandex Cloud, so the data stays in Russia under Federal Law 152-FZ.')],
        ai_p='Example report: the site check on the left, the task AI wrote for the problem it found on the right. Copy it and send it to your developer.',
        rep_h='Check of example.ru', rep_score='78 of 100', rep=[('ok', 'HTTPS and HTTP redirect'), ('warn', 'SSL: 12 days to expiry'), ('bad', 'Content-Security-Policy missing'),
                                                              ('warn', 'HSTS without includeSubDomains'), ('warn', 'TTFB 420 ms, target under 200 ms'), ('ok', 'DNS and MX records')],
        rep_more='42 more checks',
        ai_flag='Problem found', ai_t='Content-Security-Policy missing',
        ai_why='Without this header the browser runs any script injected into the page. That opens the door to XSS attacks.',
        ai_spec='A ready task for your developer: add this to the nginx config',
        ai_note='Try it on a staging copy first: a strict policy can block third-party scripts such as analytics.',
        copy='Copy', copied='Copied', copy_fail='Selected, press Ctrl+C', ex_note='Example report',
        caps_h='Where else AI helps',
        caps=[('lightbulb', 'AI recommendations', 'AI advice on the sites you monitor, in your account. From the Navigator plan.', '/pricing'),
              ('bot', 'MCP server', 'Your AI assistant (Claude, Cursor and others) checks the site through Enterno.io on its own.', '/mcp-server'),
              ('scan-line', 'AI Readiness', 'Whether your site lets AI crawlers in: GPTBot, ClaudeBot, PerplexityBot, YandexAdditional.', '/ai-check'),
              ('trending-up', 'AI Visibility', 'Whether ChatGPT, Perplexity, Google AI Overviews and YandexGPT mention your brand. First scan free.', '/ai-visibility'),
              ('file-text', 'llms.txt', None, '/llms-txt')],
        how_h='How it works',
        steps=[('Check your site', '48 checks: HTTP response, redirects, DNS, SSL, security headers, Core Web Vitals.'),
               ('Get an AI diagnosis', 'AI explains what is wrong and writes the task: what to change and in which file.'),
               ('Turn on monitoring', 'A monitor repeats the check every 1–5 minutes and tells you when something breaks.')],
        mon2_h='Know about downtime before your customers do',
        mon2_p='Monitoring comes with every plan, including the free one: 10 sites checked every 5 minutes.',
        sp_title='example.ru status', sp_ok='All systems operational', sp_rows=[('Website', '99.98%'), ('API', '100%'), ('Payments', '99.91%')], sp_days='90 days',
        sp_h='A status page on every plan',
        sp_p='Show customers that everything works, or tell them about an outage before they start calling. No Enterno branding from Navigator, your own domain from Captain.',
        feats=[('map-pin', 'Up to 12 check locations', 'See whether the site is down for everyone or in one region only. From the Navigator plan.'),
               ('lock', 'SSL and domain expiry', 'We warn you well before the certificate or domain expires.'),
               ('timer', 'Cron and background jobs', 'A heartbeat monitor waits for a ping from your job and alerts you if it does not report on time.'),
               ('activity', 'HTTP, DNS, ping and UDP', 'Status code and response time, DNS records, server availability.')],
        ch_h='Alerts where you already work', ch_p='Every channel connects on any plan, including the free one.',
        ch_via='Also through a webhook',
        mon_cta='Add a monitor for free', mon_cta2='All integrations',
        who_h='Who uses Enterno.io',
        who=[('store', 'Site and shop owners', 'The site goes down at night and you know before your customers do. In the morning you get a weekly availability report.',
              [('Monitoring', '/monitoring'), ('Website health score', '/health'), ('Status page', '/status-settings')]),
             ('code', 'Developers and DevOps', 'Checks after every release through the REST API and webhooks. The MCP server lets an AI assistant check the site on its own.',
              [('API', '/api-docs'), ('MCP server', '/mcp-server'), ('Bulk check', '/batch')]),
             ('briefcase', 'Agencies and studios', 'All client sites in one account: up to 750 monitors, a team of up to 30 with roles, reports under your brand.',
              [('Plans for teams', '/pricing'), ('Partner program, 30%', '/partners')]),
             ('trending-up', 'SEO specialists', 'SEO regression control after releases, your visibility in AI answers and a competitor price radar.',
              [('SEO release check', '/seo-guard'), ('AI visibility', '/ai-visibility'), ('Competitor radar', '/radar')])],
        tools_h='Free diagnostic tools', tools_p='{n} checks in {g} sections. No sign-up, with daily limits.', tools_all='All tools',
        cmp_h='How Enterno.io compares',
        cmp_p='Prices match the comparison pages at enterno.io/en/compare. Where another service is stronger, we say so.',
        cmp_cols=['', 'Enterno.io', 'UptimeRobot', 'Better Stack', 'Pingdom', 'StatusCake'],
        cmp_rows=[('Free plan', ['10 monitors, every 5 min', '50 monitors', '10 monitors', 'no', '10 monitors']),
                  ('Paid plans', ['75 monitors for $9 a month', 'Pro from $7 a month', 'from $34 a month per seat', 'from $10 a month', 'from £20.41 a month']),
                  ('AI diagnosis and fix instructions', ['y', 'n', 'n', 'n', 'n']),
                  ('Diagnostics: DNS, SSL, headers, speed', ['69 tools', 'n', 'n', 'speed only', 'speed, SSL, domains'])],
        yes='yes', no='no',
        cmp_fair='UptimeRobot gives 50 free monitors, more than we do. Better Stack is stronger at on-call schedules and phone alerts.',
        cmp_more='Detailed comparisons:', cmp_links=[('vs UptimeRobot', '/compare/uptimerobot'), ('vs Pingdom', '/compare/pingdom'),
                                                     ('vs HetrixTools', '/compare/hetrixtools'), ('vs StatusCake', '/compare/statuscake')],
        cmp_cta='All 25 comparisons', cmp_cta2='Switching from UptimeRobot: CSV import', cmp_mig='/compare/uptimerobot',
        pr_h='Pricing', pr_p='Start free. For growing projects, teams and agencies: multi-region checks, roles and branded reports.',
        bill=('Monthly', 'Yearly, −15%'), bill_aria='Billing period',
        calc_l='How many sites and services do you need to watch?',
        calc_fit='For {n} monitors, {p} fits', calc_big='More than 750 monitors: custom plan, contact us',
        per_m='a month', per_y='a year', per_y_eq='≈ {v} a month', free_word='free forever', popular='Most popular', top='Maximum',
        plans=[('Scout', 10, '$0', '$0', 0, '10 monitors, every 5 min', ['All alert channels', 'All 69 tools', 'Status page', '14-day history'], 'Start free'),
               ('Pioneer', 75, '$9', '$91', '7.58', '75 monitors, every 3 min', ['1,500 API requests a day', 'PDF export of results', 'Team access and activity log', '60-day history'], 'Choose Pioneer'),
               ('Navigator', 150, '$19', '$193', '16.08', '150 monitors, every minute', ['Up to 12 check locations', 'AI recommendations and RUM (Web Vitals)', 'Status page without Enterno branding', 'Team of up to 5, 90-day history'], 'Try free for 14 days'),
               ('Captain', 750, '$49', '$499', '41.58', '750 monitors, every minute', ['Team of up to 30 with roles', 'White-label reports', 'Status page on your domain', 'Priority support, 730-day history'], 'Choose Captain')],
        cur='', pop_idx=2, top_idx=3,
        pr_note=[('gift', '14-day Navigator trial after email confirmation, no card'), ('shield-check', 'Full refund within 7 days')],
        pr_all='Compare all plans',
        inc_h='What one outage looks like', inc_p='An example on Navigator, checking every minute. Moscow time.',
        inc=[('14:02', 'down', 'The first check fails', 'HTTP 502. We stay quiet: a single error can be random.'),
             ('14:04', 'down', 'Outage confirmed', 'The third check in a row returns 502 again, and from every location, not just one.'),
             ('14:04', 'warn', 'Message on Telegram and Slack', '“shop.example.com is down: HTTP 502”. The person on call sees it in the team chat.'),
             ('14:04', 'warn', 'Status page', 'Your customers see “Down” without you lifting a finger.'),
             ('14:31', 'up', 'The site is back', 'A “Recovered” message arrives and the status page turns green again.')],
        inc_sum='29 minutes of downtime: the cause and duration stay in the incident history.',
        dc_h='What your downtime costs', dc_p='Work out the direct revenue loss and compare it with the price of monitoring.',
        dc_rev='Site revenue per month, $', dc_rev_v=20000, dc_min='How long the outage lasted, minutes', dc_min_v=60,
        dc_price=9, dc_plan='Pioneer', dc_cur='$',
        dc_big='This outage costs about {loss}: {x} times a month of {plan} ({price}).',
        dc_small='This outage costs about {loss}. A month of {plan} is {price}, and a month rarely has just one outage.',
        dc_empty='Enter revenue and outage length to see the loss.', dc_lt='under $1',
        dc_note='Direct revenue only. Engineer time, SLA credits and reputation are in the full calculator.', dc_more='Full downtime calculator',
        rv_h='Everything we say can be checked', rv_p='No need to take our word for it: here is what anyone can open.',
        proof=[('list', 'Public changelog', '190 entries over six months, each dated. The latest is from 3 December 2026.', '/changelog', 'Open the changelog'),
               ('shield-check', 'Published scoring rules', 'The threshold for every score is public. 52 domains hold the Verified by Enterno mark right now, and it is removed automatically once a site stops passing.', '/verified', 'See the catalog'),
               ('bar-chart-2', 'Comparison with competitors', 'UptimeRobot, Better Stack, Pingdom and StatusCake: prices, limits and where we are weaker.', '/compare', 'Compare')],
        badges=[('lock', 'SSL encrypted'), ('server', 'Hosted in Russia'), ('shield-check', '152-FZ compliant'), ('activity', '99.5% target availability')],
        mat_h='Articles, research and reference', mat_p='We write about monitoring, security and site speed. New pieces show up here on their own.',
        res=[('7.3M', 'monitor checks analyzed: median uptime 99.48%', 'State of Website Uptime 2026', '/articles/state-of-website-uptime-2026'),
             ('30.4%', 'of requests already use HTTP/3, while only 7.1% of .ru sites do', 'HTTP/3 in 2026', '/s/research-http3-quic-adoption-2026'),
             ('14–44%', 'is nginx’s market share, depending on whose survey you read', 'Nginx Market Share 2026', '/s/research-web-server-market-share-2026')],
        fresh_h='Latest articles', fresh_all='All articles',
        fresh=[('SEO', 'Programmatic SEO Audit: Weed Out Useless Pages Before Launch', 'Dec 15, 2026', '15 min', '/articles/programmatic-seo-prelaunch-audit'),
               ('Monitoring', 'Uptime Kuma vs SaaS Monitoring: Real 12-Month TCO in 2026', 'Dec 14, 2026', '13 min', '/articles/uptime-kuma-vs-saas'),
               ('SSL/TLS', '1 in 18 Top Sites Is Near SSL Expiry: 7,220-Domain Study', 'Dec 14, 2026', '11 min', '/articles/ssl-expiry-near-miss-study')],
        hubs_h='Reference', hubs_all='all',
        hubs=[('book-open', 'Glossary', '/glossary', [('CDN service', '/s/glossary-cdn'), ('Edge Runtime', '/s/glossary-edge-runtime')]),
              ('list-checks', 'How-to', '/how-to', [('Set up DMARC', '/s/how-to-setup-dmarc-record'), ('Configure CORS', '/s/how-to-configure-cors')]),
              ('plug', 'Ports', '/ports', [('Port 995, POP3S', '/s/port-995'), ('Port 5060, SIP', '/s/port-5060')]),
              ('lock', 'SSL errors', '/ssl-errors', [('ERR_DNS_NO_MATCHING_SUPPORTED_ALPN', '/s/ssl-error-err-dns-no-matching-supported-alpn'), ('ERR_CERT_AUTHORITY_INVALID', '/s/ssl-error-err-cert-authority-invalid')]),
              ('search', 'Alternatives', '/alternatives', [('SSL Labs alternatives', '/s/alternatives-ssllabs'), ('New Relic Synthetics alternative', '/s/alternatives-newrelic-synthetics')]),
              ('code', 'HTTP', '/headers', [('HTTP headers', '/headers'), ('HTTP status codes', '/status-codes')])],
        faq_h='Questions about the service', faq_ask='Did not find an answer? Write to us:',
        faq=[('Is the website check really free?', 'Yes. Checks without sign-up are open to everyone with daily limits. After sign-up you get 10 monitors free forever and your check history.'),
             ('What does AI do in the report?', 'After the check AI goes through the results: it explains in plain words what is wrong and why it matters, and writes a task for your developer with an example server config. English reports are analysed by OpenAI ChatGPT models, only after you agree to send data abroad. Russian reports run on YandexGPT in Yandex Cloud and stay in Russia. It is free.'),
             ('What is the difference between a check and monitoring?', 'A check shows the state of the site at the moment you run it. A monitor repeats it every 1–5 minutes and tells you about downtime and about SSL or domain expiry.'),
             ('Where do alerts go?', 'Email, Telegram via @enterno_monitor_bot, Bitrix24, Slack, Discord, Microsoft Teams, Google Chat, PagerDuty, Jira, Splunk On-Call, push notifications and HMAC-signed webhooks. Zapier, Make, n8n, and Mattermost connect through a webhook. Every channel is available on every plan.'),
             ('Do I need a card for the trial?', 'No. After you confirm your email the account gets a 14-day Navigator trial. The free Scout plan stays with you after that.'),
             ('How do I move monitors from UptimeRobot?', 'Export a CSV and upload it in Monitors → Import. We show what will be created first and create the monitors only after you confirm.'),
             ('Is there an API and AI assistant support?', 'Yes: a REST API (200 requests a day on the free plan), webhooks and an MCP server that lets an AI assistant check the site on its own.'),
             ('How do I pay?', 'English pages show prices in USD for reference; you pay the ruble amount and your bank converts it. Cards from some countries, including the US, Canada and Turkey, are not accepted yet.')],
        news_h='Outage breakdowns and news for site owners', news_p='On Telegram we break down the news: what it means for your site and what to check. VK and Dzen carry our articles and research.',
        soc_d=['News breakdowns and what to check on your site', 'Articles and research on websites', 'Long reads and research'], soc_go='Follow',
        nl_h='Email digest', nl_p='Once a week, on Tuesdays at 10:00 Moscow time: new articles and reference pages from the week. Unsubscribe with one link in the email.', nl_l='Email', nl_ph='Your email', nl_btn='Subscribe',
        upd_h='What changed in the service', upd_all='Full changelog', upd_rss='Changelog RSS', upd_idea='Suggest a feature',
        upd=[('2026-12-03', '3 December', 'Heartbeat monitors now send “Down” and “Recovered” for failures the job reports itself.'),
             ('2026-11-30', '30 November', 'The Russian block check is more honest: on a clean result it warns that it cannot see blocks made through TSPU without a registry entry.'),
             ('2026-11-30', '30 November', 'The Russian block check again shows whether the site is reachable from nodes in Russia.')],
        stat_h='Status of Enterno.io itself', stat_p='Service outages and maintenance are on a public status page. Subscribe and hear about them before you notice.', stat_btn='Open status', stat_ok='All systems operational',
        nl_err='Enter an email, for example name@example.com', nl_demo='In the concept the form sends nothing. On the site this is the newsletter sign-up.',
        fin_h='Your first monitor in a minute',
        fin_p='Paste the address, choose where to get alerts, and the monitor starts checking. No card required.',
        fin_pts=['10 sites free forever', '14-day Navigator trial after email confirmation', 'Alerts on Telegram, Slack and 10 more channels'],
        fin_cta='Create account', fin_cta2='Check a site without sign-up',
        fin_card='New monitor', fin_steps=[('0:00', 'Site address', 'shop.example.com'), ('0:20', 'Alerts to', 'Telegram and Slack'), ('0:40', 'Monitor is on', 'checks every 5 minutes')],
        fin_ok='Site responds: HTTP 200, 184 ms',
        foot=FOOT_EN, tagline='Website monitoring and analysis tools',
        hubs_foot=[('HTTP Headers', '/headers'), ('Status Codes', '/status-codes'), ('SSL Errors', '/ssl-errors'), ('TCP/UDP Ports', '/ports'),
                   ('Glossary', '/glossary'), ('How-to Guides', '/how-to'), ('Research', '/research'), ('Alternatives', '/alternatives')],
        copy_r='© 2025–2026 Enterno.io. All rights reserved.',
        consent='How we process personal data is described in the {privacy}. Consent to processing is given separately, at sign-up and in forms ({consent}); analytics cookies can be turned off in the cookie banner. The service is provided under its {offer}.',
        consent_l=[('privacy', 'Privacy Policy', '/privacy'), ('consent', 'consent text', '/consent'), ('offer', 'Terms', '/offer')],
        meta=['Hosted on Selectel', 'Development and design by'], dev='enterno.ru',
        foot_note='A concept for review. Links go to current enterno.io pages; the dashboards shown are made-up examples.',
        soc_names=['Telegram', 'VK', 'Dzen'],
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


def fmt_live(t, v, dec):
    return v.replace('.', ',') if t['lang'] == 'ru' else v


def main_html(t):
    ru = t['lang'] == 'ru'
    L = lambda p: e(href(t, p))
    groups = TOOLS[t['lang']]['groups']
    n_tools = sum(len(g['items']) for g in groups)

    # первый экран
    rows = ''
    for name, st, up_ru, up_en, d_ru, d_en, pat in BOARD:
        up = up_ru if ru else up_en
        rows += (f'<li class="mrow mrow--{st}"><span class="dot dot--{st}" aria-hidden="true"></span>'
                 f'<span class="mrow__n">{e(name)}</span><span class="mrow__s"><span class="sr">{e(t["st"][st])}. </span>{e(d_ru if ru else d_en)}</span>'
                 f'{strip(pat, f"{t["days"]}: {up}")}<span class="mrow__u">{e(up)}</span></li>')
    trust = ''.join(f'<li>{ico(i, "ico ico--sm")}{e(s)}</li>' for i, s in t['trust'])
    tabs = ''.join(f'<button type="button" class="tab" role="radio" aria-checked="{"true" if k == 0 else "false"}" tabindex="{0 if k == 0 else -1}" data-act="{L(u)}" data-btn="{e(b)}">{e(n)}</button>'
                   for k, (n, u, b) in enumerate(t['tabs']))
    exs = ''.join(f'<li><button type="button" class="ex" data-ex="{e(d)}" aria-label="{e(t["ex_aria"].format(d=d))}">{e(d)}</button></li>' for d in t['ex'])

    # почему: живые счетчики и шесть преимуществ
    live = ''.join(f'<li class="lv"><span class="lv__v"><span class="lv__n" data-to="{v}" data-dec="{dec}">{e(fmt_live(t, v, dec))}</span>{e(u)}</span><span class="lv__l">{e(lab)}</span></li>'
                   for v, dec, u, lab in t['live'])
    why = ''.join(f'<li class="wy spot"><span class="ft__ic">{ico(i)}</span><h3>{e(h)}</h3><p>{e(p)}</p></li>' for i, h, p in t['why'])

    # AI
    rep = ''.join(f'<li class="ck ck--{s}">{ico({"ok": "circle-check", "warn": "alert-triangle", "bad": "x"}[s], "ico ico--sm")}<span>{e(x)}</span></li>' for s, x in t['rep'])
    caps = ''
    for i, h, p, u in t['caps']:
        p = p or tool_desc(t['lang'], u)
        caps += f'<li><a class="cap spot" href="{L(u)}"><span class="cap__ic">{ico(i, "ico ico--sm")}</span><span class="cap__h">{e(h)}</span><span class="cap__p">{e(p)}</span></a></li>'
    steps = ''.join(f'<li class="hs"><span class="hs__n" aria-hidden="true">{k + 1}</span><div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>' for k, (h, p) in enumerate(t['steps']))

    # мониторинг
    inc = ''.join(f'<li class="ev ev--{st}"><time class="ev__t">{e(tm)}</time><span class="ev__d" aria-hidden="true"></span><div><h4>{e(h)}</h4><p>{e(d)}</p></div></li>' for tm, st, h, d in t['inc'])
    sp_rows = ''
    for k, (n, u) in enumerate(t['sp_rows']):
        pat = 'o' * 90 if k == 1 else ('o' * 61 + 'w' + 'o' * 28 if k == 0 else 'o' * 40 + 'd' + 'o' * 34 + 'w' + 'o' * 14)
        sp_rows += f'<li><span class="sp__n">{e(n)}</span><span class="sp__u">{e(u)}</span>{strip(pat, f"{t["sp_days"]}: {u}")}</li>'
    dots = ''.join('<i class="rg' + (' rg--d' if k == 7 else '') + '"></i>' for k in range(12))
    feats = ''
    for k, (i, h, p) in enumerate(t['feats']):
        extra = f'<span class="rgs" aria-hidden="true">{dots}</span>' if k == 0 else ''
        feats += f'<li class="ft"><span class="ft__ic">{ico(i)}</span><div><h3>{e(h)}</h3><p>{e(p)}</p>{extra}</div></li>'
    chans = ''
    for key, n_ru, n_en in CHANNELS:
        mark = f'<span class="ch__sp">{ico(key[7:], "ico")}</span>' if key.startswith('sprite:') else logo(key)
        chans += f'<li class="ch">{mark}<span>{e(n_ru if ru else n_en)}</span></li>'
    via = ''.join(f'<li>{logo(k, 18)}{e(n)}</li>' for k, n in VIA)

    who = ''
    for i, h, p, links in t['who']:
        ls = ''.join(f'<li><a href="{L(u)}">{e(n)}{ico("arrow-right", "ico ico--sm")}</a></li>' for n, u in links)
        who += f'<li class="who__i"><span class="ft__ic">{ico(i)}</span><h3>{e(h)}</h3><p>{e(p)}</p><ul class="who__l">{ls}</ul></li>'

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
    cmp_links = ''.join(f'<li><a href="{L(u)}">{e(n)}</a></li>' for n, u in t['cmp_links'])

    plans = ''
    for k, (n, mx, pm, py, eq, lim, feat, cta) in enumerate(t['plans']):
        pop, top = k == t['pop_idx'], k == t['top_idx']
        per_y = e(t['per_y']) + (f'<span class="plan__eq">{e(t["per_y_eq"].format(v=(f"{eq}{t["cur"]}" if ru else f"${eq}")))}</span>' if eq else '')
        sub_m = e(t['per_m']) if k else e(t['free_word'])
        sub_y = per_y if k else e(t['free_word'])
        url = '/register' if k in (0, t['pop_idx']) else '/pricing'
        badge = f'<span class="plan__badge">{e(t["popular"])}</span>' if pop else (f'<span class="plan__badge plan__badge--alt">{e(t["top"])}</span>' if top else '')
        fl = ''.join(f'<li>{ico("check", "ico ico--sm")}{e(f)}</li>' for f in feat)
        plans += (f'<li class="plan{" plan--pop" if pop else ""}{" plan--free" if k == 0 else ""}" data-max="{mx}" data-name="{e(n)}">'
                  f'<div class="plan__top"><h3>{e(n)}</h3>{badge}</div>'
                  f'<p class="plan__p"><span class="pm">{e(pm)}</span><span class="py">{e(py)}</span></p>'
                  f'<p class="plan__per"><span class="pm">{sub_m}</span><span class="py">{sub_y}</span></p>'
                  f'<p class="plan__lim">{e(lim).replace(" мин", "\u00a0мин").replace(" min", "\u00a0min")}</p><ul class="plan__f">{fl}</ul>'
                  f'<a class="btn {"btn--primary" if pop else "btn--soft"} btn--block" href="{L(url)}"{"" if n in cta else f' aria-label="{e(cta)}: {e(n)}"'}>{e(cta)}</a></li>')
    prn = ''.join(f'<li>{ico(i, "ico ico--sm")}{e(s)}</li>' for i, s in t['pr_note'])

    proof = ''.join(f'<li><a class="pf spot" href="{L(u)}"><span class="ft__ic">{ico(i)}</span><h3>{e(h)}</h3><p>{e(d)}</p><span class="pf__go">{e(c)}{ico("arrow-right", "ico ico--sm")}</span></a></li>'
                    for i, h, d, u, c in t['proof'])
    upd = ''.join(f'<li class="up"><time datetime="{dt}">{e(dl)}</time><p>{e(x)}</p></li>' for dt, dl, x in t['upd'])
    idea = 'mailto:support@enterno.io?subject=' + quote('Идея для Enterno.io' if ru else 'Feature idea for Enterno.io')
    badges = ''.join(f'<li>{ico(i, "ico ico--sm")}{e(s)}</li>' for i, s in t['badges'])

    res = ''.join(f'<li><a class="rs spot" href="{L(u)}"><span class="rs__v">{e(v)}</span><span class="rs__l">{e(l)}</span><span class="rs__h">{e(h)}{ico("arrow-right", "ico ico--sm")}</span></a></li>'
                  for v, l, h, u in t['res'])
    fresh = ''.join(f'<li><a class="fr" href="{L(u)}"><span class="fr__c">{e(c)}</span><span class="fr__h">{e(h)}</span><span class="fr__m">{e(d)}, {e(m)}</span></a></li>'
                    for c, h, d, m, u in t['fresh'])
    hubs = ''
    for i, h, u, links in t['hubs']:
        ls = ''.join(f'<li><a href="{L(lu)}">{e(ln)}</a></li>' for ln, lu in links)
        hubs += f'<li class="hub"><a class="hub__h" href="{L(u)}">{ico(i, "ico ico--sm")}{e(h)}<span class="hub__all">{e(t["hubs_all"])}</span></a><ul>{ls}</ul></li>'

    faq = ''.join(f'<details class="faq__i"><summary>{e(q)}{ico("chevron-down", "ico ico--sm chev")}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]}, ensure_ascii=False)

    soc = ''
    for k, (key, _, handle, url) in enumerate(SOCIAL):
        name = t['soc_names'][k]
        soc += (f'<li><a class="so so--{key} spot" href="{e(url)}" target="_blank" rel="noopener">{logo(key, 40)}'
                f'<span class="so__b"><span class="so__n">{e(name)}</span><span class="so__h">{e(handle)}</span><span class="so__d">{e(t["soc_d"][k])}</span></span>'
                f'<span class="so__go">{e(t["soc_go"])}{ico("arrow-right", "ico ico--sm")}</span></a></li>')

    fin_pts = ''.join(f'<li>{ico("circle-check", "ico ico--sm")}{e(p)}</li>' for p in t['fin_pts'])
    fin_steps = ''.join(f'<li class="fs"><span class="fs__t">{e(tm)}</span><span class="fs__k">{e(k)}</span><span class="fs__v">{e(v)}</span></li>' for tm, k, v in t['fin_steps'])

    return f'''<main id="main" class="hm" tabindex="-1">
  <div class="proto" role="note"><span class="proto__l">{e(t['proto'])}</span><span>{e(t['proto_r'])}</span></div>

  <section class="hero" aria-labelledby="h1">
    <div class="hero__txt">
      <a class="offer" href="{L('/register')}">{ico('gift', 'ico ico--sm')}<span>{e(t['offer'])}</span>{ico('arrow-right', 'ico ico--sm')}</a>
      <h1 id="h1">{e(t['h1'])}</h1>
      <p class="lead">{e(t['lead'])}</p>
      <form class="chk" id="check" action="{L('/health')}" method="get" novalidate data-chk>
        <div class="tabs" role="radiogroup" aria-label="{e(t['tabs_aria'])}">{tabs}</div>
        <label class="chk__l" for="chk-url">{e(t['f_l'])}</label>
        <div class="chk__row">
          <div class="chk__f">{ico('globe', 'ico chk__ic')}<input class="chk__in" id="chk-url" name="url" type="text" inputmode="url" autocomplete="url" autocapitalize="off" spellcheck="false" placeholder="{e(t['f_ph'])}" aria-describedby="chk-hint chk-err" required></div>
          <button class="btn btn--primary btn--lg" type="submit">{ico('sparkles', 'ico ico--sm')}<span data-btn-l>{e(t['f_btn'])}</span></button>
        </div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(t['f_err'])}"></p>
        <div class="chips"><span>{e(t['ex_l'])}</span><ul>{exs}</ul></div>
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

  <section class="sec band" id="why" aria-labelledby="why-h">
    <div class="sec__head sec__head--row"><h2 id="why-h">{e(t['why_h'])}</h2><p class="live-l"><span class="live-dot" aria-hidden="true"></span>{e(t['live_l'])}</p></div>
    <ul class="lvs" data-lang="{t['lang']}">{live}</ul>
    <p class="src">{e(t['live_src'])}</p>
    <ul class="wys">{why}</ul>
  </section>

  <section class="sec" id="ai" aria-labelledby="ai-h">
    <div class="sec__head"><h2 id="ai-h">{e(t['ai_h'])}</h2><p class="sec__p">{e(t['ai_p'])}</p></div>
    <div class="aiw">
      <div class="frame">
        <div class="frame__bar"><span class="url">{e(t['rep_h'])}</span><span class="tag">{e(t['ex_note'])}</span></div>
        <div class="rep"><div class="grade"><span class="grade__l">B</span><span class="grade__s">{e(t['rep_score'])}</span></div><ul class="cks">{rep}</ul></div>
        <p class="pan__more">{e(t['rep_more'])}</p>
      </div>
      <div class="aiw__link" aria-hidden="true">{ico('sparkles')}</div>
      <div class="frame frame--ai">
        <div class="frame__bar"><span class="ai">{ico('sparkles', 'ico ico--sm')}AI: {e(t['ai_model'])}</span><span class="flag">{e(t['ai_flag'])}</span></div>
        <h3 class="pan__h">{e(t['ai_t'])}</h3><p class="pan__p">{e(t['ai_why'])}</p>
        <p class="pan__spec">{e(t['ai_spec'])}</p>
        <div class="code"><pre id="csp-code" tabindex="0" aria-label="{e(t['ai_spec'])}"><code>{e(CSP)}</code></pre><button class="btn btn--soft btn--sm code__copy" type="button" data-copy="csp-code" data-done="{e(t['copied'])}" data-fail="{e(t['copy_fail'])}">{ico('copy', 'ico ico--sm')}<span aria-live="polite">{e(t['copy'])}</span></button></div>
        <p class="pan__note">{ico('alert-triangle', 'ico ico--sm')}{e(t['ai_note'])}</p>
      </div>
    </div>
    <ul class="aim">{''.join(f'<li>{ico(i, "ico")}<div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>' for i, h, p in t['ai_models'])}</ul>
    <h3 class="sub-h">{e(t['caps_h'])}</h3>
    <ul class="caps">{caps}</ul>
    <h3 class="sub-h">{e(t['how_h'])}</h3>
    <ol class="hss">{steps}</ol>
  </section>

  <section class="sec band" id="monitoring" aria-labelledby="mon-h">
    <div class="sec__head"><h2 id="mon-h">{e(t['mon2_h'])}</h2><p class="sec__p">{e(t['mon2_p'])}</p></div>
    <div class="mon">
      <div class="spw">
        <div class="sp" role="group" aria-label="{e(t['sp_title'])}"><p class="sp__t">{e(t['sp_title'])}</p><p class="sp__ok"><span class="dot dot--up" aria-hidden="true"></span>{e(t['sp_ok'])}</p><ul class="sp__rows">{sp_rows}</ul></div>
        <h3>{e(t['sp_h'])}</h3><p>{e(t['sp_p'])}</p>
      </div>
      <ul class="fts">{feats}</ul>
    </div>
    <div class="inc">
      <div class="inc__head"><h3>{e(t['inc_h'])}</h3><p>{e(t['inc_p'])}</p></div>
      <ol class="evs">{inc}</ol>
      <p class="inc__sum">{ico('clock', 'ico ico--sm')}{e(t['inc_sum'])}</p>
    </div>
    <div class="chans">
      <div class="chans__head"><h3>{e(t['ch_h'])}</h3><p>{e(t['ch_p'])}</p></div>
      <ul class="chs">{chans}</ul>
      <div class="via"><span>{e(t['ch_via'])}</span><ul>{via}</ul></div>
    </div>
    <div class="ctas"><a class="btn btn--primary btn--lg" href="{L('/register')}">{e(t['mon_cta'])}</a><a class="btn btn--ghost btn--lg" href="{L('/integrations')}">{e(t['mon_cta2'])}</a></div>
  </section>

  <section class="sec" id="compare" aria-labelledby="cmp-h">
    <div class="sec__head"><h2 id="cmp-h">{e(t['cmp_h'])}</h2><p class="sec__p">{e(t['cmp_p'])}</p></div>
    <div class="cmp"><table><caption class="sr">{e(t['cmp_h'])}</caption><thead><tr>{chead}</tr></thead><tbody>{cbody}</tbody></table></div>
    <p class="fair">{ico('alert-triangle', 'ico ico--sm')}{e(t['cmp_fair'])}</p>
    <div class="cmpl"><span>{e(t['cmp_more'])}</span><ul>{cmp_links}</ul></div>
    <div class="ctas"><a class="btn btn--ghost" href="{L('/compare')}">{e(t['cmp_cta'])}{ico('arrow-right', 'ico ico--sm')}</a><a class="btn btn--ghost" href="{L(t['cmp_mig'])}">{ico('download', 'ico ico--sm')}{e(t['cmp_cta2'])}</a></div>
  </section>

  <section class="sec band pricing" id="pricing" aria-labelledby="pr-h" data-bill="m">
    <div class="sec__head sec__head--row"><div><h2 id="pr-h">{e(t['pr_h'])}</h2><p class="sec__p">{e(t['pr_p'])}</p></div>
      <div class="seg" role="group" aria-label="{e(t['bill_aria'])}"><button type="button" class="seg__b" data-bill-set="m" aria-pressed="true">{e(t['bill'][0])}</button><button type="button" class="seg__b" data-bill-set="y" aria-pressed="false">{e(t['bill'][1])}</button></div></div>
    <div class="calc"><label for="calc-n">{ico('calculator', 'ico ico--sm')}{e(t['calc_l'])}</label><div class="calc__row"><input type="range" id="calc-n" min="0" max="11" value="7" data-steps="5,10,20,30,50,75,100,150,300,500,750,1000" aria-describedby="calc-out"><output id="calc-out" for="calc-n" aria-live="polite" data-fit="{e(t['calc_fit'])}" data-big="{e(t['calc_big'])}"></output></div></div>
    <ol class="plans">{plans}</ol>
    <div class="dc" data-dc data-price="{t['dc_price']}" data-plan="{e(t['dc_plan'])}" data-cur="{e(t['dc_cur'])}" data-lang="{t['lang']}" data-big="{e(t['dc_big'])}" data-small="{e(t['dc_small'])}" data-empty="{e(t['dc_empty'])}" data-lt="{e(t['dc_lt'])}">
      <div class="dc__txt"><h3>{ico('calculator', 'ico ico--sm')}{e(t['dc_h'])}</h3><p>{e(t['dc_p'])}</p></div>
      <div class="dc__f"><label for="dc-rev">{e(t['dc_rev'])}</label><input class="chk__in dc__in" id="dc-rev" type="number" inputmode="numeric" min="0" step="1000" value="{t['dc_rev_v']}"></div>
      <div class="dc__f"><label for="dc-min">{e(t['dc_min'])}</label><input class="chk__in dc__in" id="dc-min" type="number" inputmode="numeric" min="1" step="5" value="{t['dc_min_v']}"></div>
      <output class="dc__out" for="dc-rev dc-min" aria-live="polite"></output>
      <p class="dc__note">{e(t['dc_note'])} <a href="{L('/downtime-calc')}">{e(t['dc_more'])}</a></p>
    </div>
    <ul class="prn">{prn}<li><a href="{L('/pricing')}">{e(t['pr_all'])}{ico('arrow-right', 'ico ico--sm')}</a></li></ul>
  </section>

  <section class="sec" id="reviews" aria-labelledby="rv-h">
    <div class="sec__head"><h2 id="rv-h">{e(t['rv_h'])}</h2><p class="sec__p">{e(t['rv_p'])}</p></div>
    <ul class="pfs">{proof}</ul>
    <ul class="bdg">{badges}</ul>
  </section>

  <section class="sec" id="who" aria-labelledby="who-h"><div class="sec__head"><h2 id="who-h">{e(t['who_h'])}</h2></div><ul class="aud">{who}</ul></section>

  <section class="sec band" id="tools" aria-labelledby="tools-h">
    <div class="sec__head sec__head--row"><div><h2 id="tools-h">{e(t['tools_h'])}</h2><p class="sec__p">{e(t['tools_p'].format(n=n_tools, g=len(groups)))}</p></div><a class="btn btn--ghost" href="{L('/tools')}">{e(t['tools_all'])}{ico('arrow-right', 'ico ico--sm')}</a></div>
    <div class="tgs">{tg}</div>
  </section>

  <section class="sec" id="articles" aria-labelledby="mat-h">
    <div class="sec__head"><h2 id="mat-h">{e(t['mat_h'])}</h2><p class="sec__p">{e(t['mat_p'])}</p></div>
    <ul class="rss">{res}</ul>
    <div class="mat">
      <div><div class="mat__h"><h3>{e(t['fresh_h'])}</h3><a href="{L('/articles')}">{e(t['fresh_all'])}{ico('arrow-right', 'ico ico--sm')}</a></div><ul class="frs">{fresh}</ul></div>
      <div><div class="mat__h"><h3>{e(t['hubs_h'])}</h3></div><ul class="hubs">{hubs}</ul></div>
    </div>
  </section>

  <section class="sec faq" id="faq" aria-labelledby="faq-h"><div><h2 id="faq-h">{e(t['faq_h'])}</h2><p class="faq__ask">{e(t['faq_ask'])} <a href="mailto:support@enterno.io">support@enterno.io</a></p></div><div class="faq__l">{faq}</div></section>
  <script type="application/ld+json">{ld}</script>

  <section class="sec" id="news" aria-labelledby="news-h">
    <div class="sec__head"><h2 id="news-h">{e(t['news_h'])}</h2><p class="sec__p">{e(t['news_p'])}</p></div>
    <div class="news">
      <ul class="sos">{soc}</ul>
      <form class="nl" novalidate data-nl>
        <span class="nl__ic">{ico('newspaper')}</span>
        <h3>{e(t['nl_h'])}</h3><p>{e(t['nl_p'])}</p>
        <label class="sr" for="nl-email">{e(t['nl_l'])}</label>
        <div class="nl__row"><input class="chk__in nl__in" id="nl-email" type="email" autocomplete="email" placeholder="{e(t['nl_ph'])}" aria-describedby="nl-msg"><button class="btn btn--primary" type="submit">{e(t['nl_btn'])}</button></div>
        <p class="nl__msg" id="nl-msg" aria-live="polite" data-err="{e(t['nl_err'])}" data-demo="{e(t['nl_demo'])}"></p>
      </form>
    </div>
    <div class="upw">
      <div class="upd"><div class="mat__h"><h3>{e(t['upd_h'])}</h3><a href="{L('/changelog')}">{e(t['upd_all'])}{ico('arrow-right', 'ico ico--sm')}</a></div>
        <ul class="ups">{upd}</ul>
        <p class="upd__more"><a href="{L('/changelog.rss')}">{e(t['upd_rss'])}</a><a href="{e(idea)}">{ico('lightbulb', 'ico ico--sm')}{e(t['upd_idea'])}</a></p></div>
      <a class="stc spot" href="{'status.html' if t['lang'] == 'ru' else 'status-en.html'}"><span class="stc__ok"><span class="dot dot--up" aria-hidden="true"></span>{e(t['stat_ok'])}</span><h3>{e(t['stat_h'])}</h3><p>{e(t['stat_p'])}</p><span class="pf__go">{e(t['stat_btn'])}{ico('arrow-right', 'ico ico--sm')}</span></a>
    </div>
  </section>

  <section class="fin" aria-labelledby="fin-h">
    <div class="fin__txt">
      <h2 id="fin-h">{e(t['fin_h'])}</h2><p>{e(t['fin_p'])}</p>
      <ul class="fin__pts">{fin_pts}</ul>
      <div class="ctas"><a class="btn btn--primary btn--lg" href="{L('/register')}">{e(t['fin_cta'])}</a><a class="btn btn--ghost btn--lg" href="#check" data-focus-check>{e(t['fin_cta2'])}</a></div>
    </div>
    <div class="fin__card" aria-hidden="true">
      <p class="fin__card-h">{ico('activity', 'ico ico--sm')}{e(t['fin_card'])}<span class="tag">{e(t['board_tag'])}</span></p>
      <ol class="fss">{fin_steps}</ol>
      <p class="fin__ok"><span class="dot dot--up"></span>{e(t['fin_ok'])}</p>
    </div>
  </section>
</main>'''


def footer_html(t):
    L = lambda p: e(href(t, p))
    cols = ''
    for h, links in t['foot']:
        ls = ''.join(f'<li><a href="{L(u)}">{e(n)}</a></li>' for n, u in links)
        cols += f'<div class="fcol"><h2>{e(h)}</h2><ul>{ls}</ul></div>'
    soc = ''.join(f'<li><a class="fsoc" href="{e(url)}" target="_blank" rel="noopener">{logo(key, 20)}<span>{e(t["soc_names"][k])}</span></a></li>'
                  for k, (key, _, _h, url) in enumerate(SOCIAL))
    hubs = ''.join(f'<li><a href="{L(u)}">{e(n)}</a></li>' for n, u in t['hubs_foot'])
    consent = e(t['consent'])
    for key, label, u in t['consent_l']:
        consent = consent.replace('{' + key + '}', f'<a href="{L(u)}">{e(label)}</a>')
    return (f'<footer class="foot"><div class="foot__in">'
            f'<div class="foot__brand"><a class="foot__logo" href="{e(t["base"])}/"><img src="logo.svg" alt="" width="28" height="28">Enterno.io</a>'
            f'<p>{e(t["tagline"])}</p><ul class="fsocs">{soc}</ul><p class="foot__note">{e(t["foot_note"])}</p></div>'
            f'<div class="fcols">{cols}</div></div>'
            f'<ul class="fhubs">{hubs}</ul>'
            f'<div class="foot__bot"><div><p>{e(t["copy_r"])}</p><p class="foot__consent">{consent}</p></div>'
            f'<p class="foot__meta">{e(t["meta"][0])} · {e(t["meta"][1])} <a href="https://enterno.ru" target="_blank" rel="noopener">{e(t["dev"])}</a></p></div></footer>\n')


MENU = {
    'ru': [('Cron и фоновые задачи', 'Мониторинг cron-задач'), ('AI-видимость', 'Бренд в ответах нейросетей'), ('Контроль SEO-регрессий', 'Контроль SEO после обновления')],
    'en': [('Cron & background jobs', 'Cron job monitoring'), ('SEO & Release Guard', 'SEO release check'), ('Competitor Radar', 'Competitor radar')],
}


def shell(lang, main):
    t = T[lang]
    src = (HDR / t['file']).read_text(encoding='utf-8')
    # у инструментов есть дневные лимиты (limits.py): «без ограничений» в меню неверно
    src, n = re.subn(r'69(\s|&nbsp;)(?:инструментов\s+без\s+ограничений|tools,\s+no\s+limits)', lambda m: '69' + m[1] + ('инструментов' if 'инстр' in m[0] else 'tools') + (' бесплатно' if 'инстр' in m[0] else ' for free'), src)
    assert n, 'строка меню про 69 инструментов изменилась'
    # имена продуктов в меню те же, что на самих страницах
    for a, b in MENU[lang]:
        assert a in src, a
        src = src.replace(a, b)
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
    # страницы десятой волны открываются внутри концепта
    for k in ('pricing', 'monitoring', 'integrations', 'upgrade'):
        out = out.replace(f'href="{t["base"]}/{k}"', f'href="{k}{"" if lang == "ru" else "-en"}.html"')
    assert 'ё' not in out and 'Ё' not in out
    assert lang != 'ru' or 'ChatGPT' not in out, 'на русской версии ChatGPT не показываем'
    return out


if __name__ == '__main__':
    for lang in T:
        (D / T[lang]['file']).write_text(shell(lang, main_html(T[lang])), encoding='utf-8')
        print('ok', T[lang]['file'])
