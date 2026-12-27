"""Десятая волна: тарифы и каналы. Источник: enterno.io/pricing и /en/pricing (27.12.2026)."""

INF = '∞'
PLANS = [  # ключ, RU, EN, руб. мес, руб. год, $ мес, $ год
    ('scout', 'Разведчик', 'Scout', 0, 0, 0, 0),
    ('explorer', 'Следопыт', 'Explorer', 299, 2511, 5, 51),
    ('starter', 'Пионер', 'Pioneer', 490, 4116, 9, 91),
    ('pro', 'Штурман', 'Navigator', 1490, 12516, 19, 193),
    ('business', 'Капитан', 'Captain', 3990, 33516, 49, 499),
    ('enterprise', 'Командующий', 'Commander', None, None, None, None),
]
Y, N = True, False
FROM = lambda k: tuple(i >= k for i in range(6))  # есть, начиная с тарифа k
ALL = FROM(0)
# группа: (ключ, RU, EN, [(RU, EN, значения по тарифам)])
MATRIX = [
    ('mon', 'Мониторинг', 'Monitoring', [
        ('Мониторы', 'Monitors', (10, 30, 75, 150, 750, INF)),
        ('Проверка раз в, минут', 'Check every, minutes', (5, 3, 3, 1, 1, 1)),
        ('Регионы проверки', 'Check regions', (1, 1, 1, 12, 12, 12)),
        ('История, дней', 'History, days', (14, 30, 60, 90, 730, 730)),
        ('UDP-мониторы', 'UDP monitors', FROM(1)),
        ('Журнал инцидентов', 'Incident log', ALL),
        ('Скорость у реальных посетителей (RUM)', 'Real user monitoring (RUM)', FROM(3))]),
    ('alerts', 'Оповещения', 'Alerts', [
        ('Почта и Telegram', 'Email and Telegram', ALL),
        ('Slack, Discord, Teams, Google Chat, ntfy', 'Slack, Discord, Teams, Google Chat, ntfy', ALL),
        ('PagerDuty, Jira, Splunk On-Call', 'PagerDuty, Jira, Splunk On-Call', ALL),
        ('Вебхуки', 'Webhooks', ALL),
        ('Push в браузере', 'Browser push', FROM(2)),
        ('Opsgenie', 'Opsgenie', FROM(3)),
        ('ServiceNow', 'ServiceNow', FROM(4)),
        ('Журнал доставки вебхуков', 'Webhook delivery log', FROM(3))]),
    ('status', 'Статус-страница', 'Status page', [
        ('Публичная страница, темы и логотип', 'Public page, themes and logo', ALL),
        ('Подписчики', 'Subscribers', (20, 20, 100, 500, 2500, INF)),
        ('Без подписи «Powered by»', 'No “Powered by” label', FROM(3)),
        ('Свой домен и свой CSS', 'Custom domain and CSS', FROM(4))]),
    ('reports', 'Отчеты', 'Reports', [
        ('PDF по монитору и SLA', 'Monitor and SLA PDF', ALL),
        ('PDF результатов инструментов', 'Tool results as PDF', FROM(1)),
        ('CSV результатов инструментов', 'Tool results as CSV', FROM(2)),
        ('Еженедельные отчеты', 'Weekly reports', FROM(3)),
        ('Ежемесячные отчеты', 'Monthly reports', FROM(4)),
        ('Отчеты под вашим брендом', 'White-label reports', FROM(4))]),
    ('tools', 'Инструменты и ИИ', 'Tools and AI', [
        ('Легкие проверки в день', 'Light checks a day', (50, 150, 300, INF, INF, INF)),
        ('Средние проверки в день', 'Medium checks a day', (15, 50, 80, 500, INF, INF)),
        ('Тяжелые проверки в день', 'Heavy checks a day', (8, 25, 50, 250, 1500, 1500)),
        ('ИИ-резюме в день', 'AI summaries a day', (50, 150, 300, 1000, 5000, INF)),
        ('Адресов в пакетной проверке', 'URLs in a batch check', (10, 20, 25, 50, 100, 100)),
        ('Плановые проверки', 'Scheduled checks', FROM(3)),
        ('Контроль SEO после обновления, страниц', 'SEO release guard, pages', (3, 10, 25, 100, 300, 1000)),
        ('Цены конкурентов, страниц', 'Competitor prices, pages', (3, 10, 25, 100, 300, 1000)),
        ('Поиск клиентов для веб-студии, сайтов в месяц', 'Agency lead finder, sites a month', (N, N, 300, 1500, 6000, 25000))]),
    ('api', 'API', 'API', [
        ('Запросов в день', 'Requests a day', (200, 500, 1500, 10000, 100000, 500000)),
        ('Запросов в минуту', 'Requests a minute', (60, 120, 200, 2000, 10000, 50000)),
        ('Подписок на вебхуки', 'Webhook subscriptions', (1, 1, 5, 20, 50, 50)),
        ('MCP-сервер для ИИ-агентов', 'MCP server for AI agents', ALL)]),
    ('team', 'Команда и безопасность', 'Team and security', [
        ('Команда, включая вас', 'Team, including you', (N, N, 1, 5, 30, INF)),
        ('Журнал действий', 'Activity log', FROM(2)),
        ('Вход через SAML SSO', 'SAML SSO', FROM(4))]),
]
# ключ, имя, вид (direct | hook), с какого тарифа, где задается адрес (all | each | -), что приходит RU / EN
CHANNELS = [
    ('email', 'Email', 'direct', 0, '-', 'Письмо на почту аккаунта', 'A message to your account email'),
    ('telegram', 'Telegram', 'direct', 0, '-', 'Сообщение от бота. Команды /monitors, /status, /check', 'A bot message. Commands /monitors, /status, /check'),
    ('slack', 'Slack', 'direct', 0, 'all', 'Падения и восстановления. Новые поддомены с «Капитана»', 'Down and recovery. New subdomains from Captain'),
    ('discord', 'Discord', 'direct', 0, 'each', 'Сообщение в канал', 'A channel message'),
    ('teams', 'Microsoft Teams', 'direct', 0, 'each', 'Карточка в канал через Workflows', 'A channel card via Workflows'),
    ('google-chat', 'Google Chat', 'direct', 0, 'all', 'Сообщение в пространство, можно одной веткой на инцидент', 'A space message, optionally one thread per incident'),
    ('ntfy', 'ntfy', 'direct', 0, 'all', 'Push на телефон, подходит и свой сервер ntfy', 'Phone push, your own ntfy server works too'),
    ('pagerduty', 'PagerDuty', 'direct', 0, 'all', 'Инцидент открывается и закрывается сам', 'The incident opens and closes by itself'),
    ('splunk', 'Splunk On-Call', 'direct', 0, 'all', 'Инцидент открывается и закрывается сам', 'The incident opens and closes by itself'),
    ('jira', 'Jira', 'direct', 0, 'all', 'Задача при падении, комментарий при восстановлении', 'An issue when down, a comment on recovery'),
    ('bitrix24', 'Bitrix24', 'direct', 0, 'all', 'Задача при падении, может закрыться сама после восстановления', 'A task when down, it can close by itself on recovery'),
    ('push', 'Push', 'direct', 2, '-', 'Уведомление в браузере', 'A browser notification'),
    ('opsgenie', 'Opsgenie', 'direct', 3, 'all', 'Тревога открывается и закрывается сама', 'The alert opens and closes by itself'),
    ('servicenow', 'ServiceNow', 'direct', 4, 'all', 'Инцидент в вашей системе', 'An incident in your instance'),
    ('webhooks', 'Webhook', 'direct', 0, '-', 'JSON на ваш адрес, с подписью HMAC', 'JSON to your URL, HMAC-signed'),
    ('zapier', 'Zapier', 'hook', 0, '-', 'Вебхук запускает ваш сценарий', 'A webhook starts your scenario'),
    ('make', 'Make', 'hook', 0, '-', 'Вебхук запускает ваш сценарий', 'A webhook starts your scenario'),
    ('n8n', 'n8n', 'hook', 0, '-', 'Вебхук запускает ваш сценарий', 'A webhook starts your scenario'),
    ('mattermost', 'Mattermost', 'hook', 0, '-', 'Через Zapier, Make или n8n', 'Through Zapier, Make or n8n'),
]
assert all(len(v) == 6 for g in MATRIX for _, _, v in g[3])
