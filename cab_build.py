#!/usr/bin/env python3
"""Концепт клиентского кабинета enterno.io: dashboard.html.

Кабинет — отдельный интерфейс: своя шапка (рабочее пространство, поиск и команды, добавление,
уведомления, аккаунт), боковое меню разделов и короткий подвал. Маркетинговая шапка и большой
подвал остаются на сайте. Состояния тарифов и экраны переключаются панелью «Показать кабинет как»
(?acct=&view=), данные вымышленные и подписаны как пример. Сетевых запросов страница не делает.
Основа фактов о продукте — repos/main (маршруты .htaccess, src/header-v2.php, src/billing.php,
src/plan-features.php, src/ai/quota.php, integrations.php, src/monitor-types.php), см. README.
"""
import json
import re
from html import escape as e

import build
import cab_sheets

D = build.D
ico = build.ico
OUT = 'dashboard.html'
SITE = 'https://enterno.io'

X = {  # lucide, нет в наборе
    'info': '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    'plus': '<path d="M5 12h14"/><path d="M12 5v14"/>',
    'chevron-right': '<path d="m9 18 6-6-6-6"/>',
    'chevron-left': '<path d="m15 18-6-6 6-6"/>',
    'menu': '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
    'pause': '<rect x="14" y="4" width="4" height="16" rx="1"/><rect x="6" y="4" width="4" height="16" rx="1"/>',
    'play': '<path d="M6 3v18l14-9Z"/>',
    'more-horizontal': '<circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/><circle cx="5" cy="12" r="1"/>',
    'external-link': '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    'user-plus': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6"/><path d="M22 11h-6"/>',
    'inbox': '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    'pencil': '<path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/>',
    'layers': '<path d="m12 2 10 5-10 5L2 7Z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
    'grid': '<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>',
    'map': '<path d="M14.1 4.6 9.9 2.4a2 2 0 0 0-1.8 0L3.6 4.7A1 1 0 0 0 3 5.6v14.2a1 1 0 0 0 1.4.9l3.7-1.9a2 2 0 0 1 1.8 0l4.2 2.1a2 2 0 0 0 1.8 0l4.5-2.2a1 1 0 0 0 .6-.9V3.6a1 1 0 0 0-1.4-.9l-3.7 1.9a2 2 0 0 1-1.8 0Z"/><path d="M15 5.8v15"/><path d="M9 3.2v15"/>',
    'help': '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
    'arrow-up-right': '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
    'keyboard': '<path d="M10 8h.01"/><path d="M12 12h.01"/><path d="M14 8h.01"/><path d="M16 12h.01"/><path d="M18 8h.01"/><path d="M6 8h.01"/><path d="M7 16h10"/><path d="M8 12h.01"/><rect width="20" height="16" x="2" y="4" rx="2"/>',
    'trash-2': '<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><path d="M10 11v6"/><path d="M14 11v6"/>',
    'compass': '<circle cx="12" cy="12" r="10"/><path d="m16.24 7.76-1.8 5.4a2 2 0 0 1-1.27 1.27l-5.4 1.8 1.8-5.4a2 2 0 0 1 1.27-1.27z"/>',
    'image': '<rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.09-3.09a2 2 0 0 0-2.82 0L6 21"/>',
    'scale': '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    'badge-check': '<path d="M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76Z"/><path d="m9 12 2 2 4-4"/>',
    'eye-off': '<path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/><path d="M6.61 6.61A13.53 13.53 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/><path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/><path d="m2 2 20 20"/>',
    'arrow-up': '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
    'arrow-down': '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
    'maximize-2': '<path d="M15 3h6v6"/><path d="M9 21H3v-6"/><path d="M21 3l-7 7"/><path d="M3 21l7-7"/>',
    'rotate-ccw': '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
    'sliders-horizontal': '<path d="M21 4h-7"/><path d="M10 4H3"/><path d="M21 12h-9"/><path d="M8 12H3"/><path d="M21 20h-5"/><path d="M12 20H3"/><path d="M14 2v4"/><path d="M8 10v4"/><path d="M16 18v4"/>',
    'bell-off': '<path d="M8.7 3A6 6 0 0 1 18 8a21.3 21.3 0 0 0 .6 5"/><path d="M17 17H3s3-2 3-9a4.67 4.67 0 0 1 .3-1.7"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/><path d="m2 2 20 20"/>',
    'check-check': '<path d="M18 6 7 17l-5-5"/><path d="m22 10-7.5 7.5L13 16"/>',
    'history': '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/>',
    'archive': '<rect width="20" height="5" x="2" y="3" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/><path d="M10 12h4"/>',
    'phone': '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
    'life-buoy': '<circle cx="12" cy="12" r="10"/><path d="m4.93 4.93 4.24 4.24"/><path d="m14.83 9.17 4.24-4.24"/><path d="m14.83 14.83 4.24 4.24"/><path d="m9.17 14.83-4.24 4.24"/><circle cx="12" cy="12" r="4"/>',
    'upload': '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
    'filter': '<path d="M22 3H2l8 9.46V19l4 2v-8.54Z"/>',
    'circle-x': '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    'git-branch': '<line x1="6" x2="6" y1="3" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
    'pause-circle': '<circle cx="12" cy="12" r="10"/><line x1="10" x2="10" y1="15" y2="9"/><line x1="14" x2="14" y1="15" y2="9"/>',
    'bell-ring': '<path d="M10.27 21a2 2 0 0 0 3.46 0"/><path d="M22 8c0-2.3-.8-4.3-2-6"/><path d="M3.26 15.33A1 1 0 0 0 4 17h16a1 1 0 0 0 .74-1.67C19.41 13.96 18 12.5 18 8A6 6 0 0 0 6 8c0 4.5-1.41 5.96-2.74 7.33"/><path d="M4 2C2.8 3.7 2 5.7 2 8"/>',
    'percent': '<line x1="19" x2="5" y1="5" y2="19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
}
SPRITE = dict(build.SPRITE)
SPRITE.update(build.EXTRA)
SPRITE.update(X)

# ── состояния кабинета: тариф и цифры (лимиты — по src/billing.php, src/ai/quota.php, src/plan-features.php) ──
STATES = {
    'new':      dict(l='Новый аккаунт', plan='Разведчик', rank=0, mon=0, monL=10, intv='5 минут', hist=14, ai=0, aiL=25, w=0, wL=3, dns=0, team=0, teamL=0, api=200, wh=1, inc=0, asQ=3, bpQ=10, a11yQ=3, acQ=2),
    'free':     dict(l='Разведчик', plan='Разведчик', rank=0, mon=8, monL=10, intv='5 минут', hist=14, ai=4, aiL=25, w=2, wL=3, dns=0, team=0, teamL=0, api=200, wh=1, inc=1, asQ=3, bpQ=10, a11yQ=3, acQ=2),
    'trial':    dict(l='Пробный Штурман', plan='Штурман, пробный период', rank=3, mon=12, monL=150, intv='1 минута', hist=90, ai=31, aiL=500, w=6, wL=100, dns=25, team=3, teamL=5, api=10000, wh=20, inc=1, asQ=100, bpQ=150, a11yQ=100, acQ=60),
    'starter':  dict(l='Пионер', plan='Пионер', rank=2, mon=23, monL=75, intv='3 минуты', hist=60, ai=12, aiL=150, w=9, wL=25, dns=5, team=1, teamL=1, api=1500, wh=5, inc=1, asQ=25, bpQ=50, a11yQ=25, acQ=20),
    'pro':      dict(l='Штурман', plan='Штурман', rank=3, mon=42, monL=150, intv='1 минута', hist=90, ai=87, aiL=500, w=31, wL=100, dns=25, team=3, teamL=5, api=10000, wh=20, inc=1, asQ=100, bpQ=150, a11yQ=100, acQ=60),
    'business': dict(l='Капитан', plan='Капитан', rank=4, mon=318, monL=750, intv='1 минута', hist=730, ai=412, aiL=2000, w=140, wL=500, dns=100, team=5, teamL=30, api=100000, wh=50, inc=1, asQ=300, bpQ=400, a11yQ=300, acQ=200),
    'overdue':  dict(l='Оплата не прошла', plan='Разведчик (Штурман не продлен)', rank=0, mon=10, monL=10, intv='5 минут', hist=14, ai=3, aiL=25, w=3, wL=3, dns=0, team=0, teamL=0, api=200, wh=1, inc=1, asQ=3, bpQ=10, a11yQ=3, acQ=2),
}
RANK = {'starter': 2, 'pro': 3, 'business': 4}
PLAN_OF = {'starter': 'Пионер', 'pro': 'Штурман', 'business': 'Капитан'}

VIEWS = [  # ключ, заголовок в переключателе
    ('overview', 'Обзор'), ('monitors', 'Мониторы'), ('monitor', 'Монитор'), ('add', 'Добавить'), ('incidents', 'Инцидент'),
    ('alerts', 'Уведомления'), ('watch', 'Сроки и наблюдения'), ('status', 'Статус-страницы'), ('reports', 'Отчеты'),
    ('ai', 'AI-помощник'), ('team', 'Команда'), ('billing', 'Тариф'), ('api', 'API'), ('settings', 'Настройки'),
    ('referral', 'Рефералы'), ('products', 'Все разделы и тарифы'), ('map', 'Карта разделов'), ('kit', 'Элементы и состояния'),
    ('logs', 'Журналы'), ('ips', 'IP-адреса мониторинга'), ('cancel', 'Отмена продления'), ('twofa', 'Двухфакторная защита'), ('onboarding', 'Первые шаги'), ('invite', 'Приглашение в команду'), ('inbox', 'Все события кабинета'),
    ('support', 'Поддержка: карточка в Chatwoot'),
]

# Продукты платформы без отдельного экрана в концепте: открываются карточкой и ссылкой на текущую страницу.
PRODUCTS = [
    # ключ, иконка, название, путь, описание, группа, где было в текущем меню
    ('heartbeat', 'clock', 'Cron-задачи', '/heartbeat', 'Задание по расписанию отправляет сигнал. Не пришел вовремя — тревога.', 'obs', 'меню'),
    ('synthetics', 'route', 'Синтетические проверки', '/synthetics', 'Сценарии в браузере: вход, поиск, корзина. Шаги, скриншоты и окружения.', 'obs', 'меню'),
    ('signals', 'activity', 'Лента сигналов', '/signals', 'Что произошло со всеми активами за сутки одной лентой.', 'obs', 'нигде: только ссылка внутри карточки реестра'),
    ('registry', 'layers', 'Реестр активов', '/registry', 'Все сайты, поддомены и сервисы компании в одном списке.', 'assets', 'меню'),
    ('domains', 'globe', 'Мои домены', '/domains', 'Домены аккаунта, их проверки и сроки.', 'assets', 'меню'),
    ('crawls', 'scan-line', 'Обходы сайта', '/crawls', 'Обход страниц сайта: битые ссылки, ответы, изменения.', 'assets', 'нигде: только из реестра и синтетики'),
    ('ct-watch', 'shield-check', 'CT Watch (бета)', '/ct-watch', 'Новые сертификаты на ваши домены в публичных журналах CT.', 'assets', 'меню, не у всех'),
    ('attack-surface', 'shield', 'Поверхность атаки', '/attack-surface', 'Что видно снаружи: поддомены, порты, сервисы.', 'assets', 'нигде в кабинете'),
    ('brand-protect', 'fingerprint', 'Похожие домены', '/brand-protect', 'Похожие домены и подделки бренда.', 'assets', 'нигде в кабинете'),
    ('performance', 'gauge', 'Производительность', '/performance', 'Скорость страниц и Web Vitals по расписанию.', 'data', 'меню'),
    ('rum', 'users', 'RUM', '/rum', 'Web Vitals реальных посетителей сайта.', 'data', 'меню, с тарифа «Штурман»'),
    ('history', 'list', 'История проверок', '/history', 'Все разовые проверки инструментами.', 'data', 'меню'),
    ('ai-visibility', 'sparkles', 'Бренд в ответах нейросетей', '/ai-visibility/projects', 'Упоминают ли ваш бренд ответы нейросетей.', 'data', 'меню'),
    ('ai-search-auditor', 'search', 'AI Search Auditor', '/ai-search-auditor', 'Аудит сайта для поиска нейросетями.', 'data', 'нигде, страница-сирота'),
    ('seo-guard', 'trending-down', 'Контроль SEO после обновления', '/seo-guard', 'Сравнивает title, meta, canonical и robots после каждого релиза.', 'data', 'меню'),
    ('radar', 'signal', 'Радар конкурентов', '/radar', 'Изменения на сайтах конкурентов.', 'data', 'меню'),
    ('accessibility', 'eye', 'Цифровая доступность', '/accessibility', 'Проверка страниц на доступность для людей с ограничениями.', 'data', 'нигде в кабинете'),
    ('agent-commerce', 'shopping-cart', 'Магазин для ИИ-покупателей', '/agent-commerce', 'Сможет ли ИИ-агент покупателя найти и купить товар в вашем магазине.', 'data', 'нигде в кабинете'),
    ('revenue-guard', 'trending-up', 'Revenue Guard', '/revenue-guard', 'Следит за путями, которые приносят выручку.', 'data', 'нигде, страница-сирота'),
    ('leads', 'briefcase', 'Клиенты для веб-студии', '/leads', 'Для агентств: балл каждого сайта из вашего списка и отчет для письма.', 'data', 'карточка на главной кабинета'),
    ('visual', 'image', 'Визуальные изменения', '/visual', 'Скриншот страницы по расписанию: сообщим, если вид изменился сильнее порога.', 'obs', 'нигде в кабинете: только публичная страница'),
    ('compliance', 'scale', 'Согласие на cookie', '/compliance', 'Какие счетчики срабатывают до согласия, есть ли политика и галочки в формах.', 'assets', 'нигде в кабинете: только публичная проверка'),
    ('batch', 'list-checks', 'Пакетная проверка', '/batch', 'До 100 адресов за раз: доступность, SSL, редиректы, итог в CSV.', 'data', 'только в меню инструментов сайта'),
    ('snapshot', 'camera', 'Снимок сайта', '/agency-snapshot', 'Для агентств: 152-ФЗ, скорость и безопасность сайта клиента одним отчетом.', 'data', 'нигде: только по ссылке после покупки дополнения'),
]
PROD = {p[0]: p for p in PRODUCTS}

# Реестр разделов: боковое меню, матрица «что на каком тарифе» и карта разделов строятся отсюда.
# (цель, иконка, подпись, адрес в продукте, метка, доступность Разведчик/Пионер/Штурман/Капитан, как было, итог)
# цель: ключ экрана, «p:продукт» или «экран#вкладка»; метка: mon/inc — счетчик, starter/pro/business — замок, addon, beta
Y = ('есть', 'есть', 'есть', 'есть')
QA = ('3 в мес.', '25 в мес.', '100 в мес.', '300 в мес.')
ADD = ('доп.', 'доп.', 'доп.', 'доп.')
SECTIONS = [
    (None, False, [('overview', 'layout-dashboard', 'Обзор', '/dashboard', '', Y, 'меню', 'ok')]),
    ('Мониторинг', True, [
        ('monitors', 'monitor-check', 'Мониторы', '/monitors', 'mon', ('10', '75', '150', '750'), 'меню', 'ok'),
        ('incidents', 'alert-triangle', 'Инциденты', '/incidents', 'inc', Y, 'меню', 'ok'),
        ('p:signals', 'activity', 'Лента сигналов', '/signals', '', Y, 'нигде: ссылка внутри карточки реестра', 'lost'),
        ('p:heartbeat', 'clock', 'Cron-задачи', '/heartbeat', '', Y, 'меню', 'ok'),
        ('p:synthetics', 'route', 'Синтетические проверки', '/synthetics', '', Y, 'меню', 'ok'),
        ('p:performance', 'gauge', 'Скорость страниц', '/performance', '', Y, 'меню', 'ok'),
        ('p:rum', 'users', 'RUM: реальные посетители', '/rum', 'pro', ('—', '—', 'есть', 'есть'), 'меню', 'ok'),
        ('p:visual', 'image', 'Визуальные изменения', '/visual', '', Y, 'нигде в кабинете: только публичная страница', 'lost'),
        ('p:revenue-guard', 'trending-up', 'Revenue Guard', '/revenue-guard', 'business', ('—', '—', '—', 'есть'), 'нигде: страница-сирота', 'lost')]),
    ('Сроки и активы', True, [
        ('watch', 'calendar', 'Сроки и наблюдения', '/domains', '', ('3', '25', '100', '500'), 'своей страницы не было', 'new'),
        ('p:domains', 'globe', 'Мои домены', '/domains', '', Y, 'меню', 'ok'),
        ('p:registry', 'layers', 'Реестр активов', '/registry', '', Y, 'меню', 'ok'),
        ('p:crawls', 'scan-line', 'Обходы сайта', '/crawls', '', Y, 'нигде: только из реестра и синтетики', 'lost'),
        ('p:ct-watch', 'shield-check', 'Сертификаты в журналах CT', '/ct-watch', 'beta', Y, 'меню, не у всех', 'moved')]),
    ('Безопасность', False, [
        ('p:attack-surface', 'shield', 'Поверхность атаки', '/attack-surface', '', QA, 'нигде в кабинете: только меню «Инструменты»', 'lost'),
        ('p:brand-protect', 'fingerprint', 'Похожие домены', '/brand-protect', '', ('10 в мес.', '50 в мес.', '150 в мес.', '400 в мес.'), 'нигде в кабинете: только меню «Инструменты»', 'lost'),
        ('p:compliance', 'scale', 'Согласие на cookie', '/compliance', '', Y, 'нигде в кабинете: только публичная проверка', 'lost')]),
    ('SEO и AI-поиск', False, [
        ('p:seo-guard', 'trending-down', 'Контроль SEO после обновления', '/seo-guard', '', Y, 'меню', 'ok'),
        ('p:radar', 'signal', 'Радар конкурентов', '/radar', '', Y, 'меню', 'ok'),
        ('p:ai-visibility', 'sparkles', 'Бренд в ответах нейросетей', '/ai-visibility/projects', '', Y, 'меню', 'ok'),
        ('p:ai-search-auditor', 'search', 'AI Search Auditor', '/ai-search-auditor', 'addon', ADD, 'нигде: страница-сирота', 'lost'),
        ('p:accessibility', 'eye', 'Цифровая доступность', '/accessibility', '', QA, 'нигде в кабинете: только меню «Инструменты»', 'lost'),
        ('p:agent-commerce', 'shopping-cart', 'Магазин для ИИ-покупателей', '/agent-commerce', '', ('2 в мес.', '20 в мес.', '60 в мес.', '200 в мес.'), 'нигде в кабинете: только меню «Инструменты»', 'lost')]),
    ('Отчеты и анализ', True, [
        ('reports', 'bar-chart-2', 'Отчеты и SLA', '/sla-report', '', Y, 'меню', 'ok'),
        ('ai', 'sparkles', 'AI-помощник', '/dashboard', '', ('25 в сутки', '150 в сутки', '500 в сутки', '2000 в сутки'), 'карточка на главной', 'moved'),
        ('p:history', 'list', 'История проверок', '/history', '', Y, 'меню', 'ok'),
        ('p:batch', 'list-checks', 'Пакетная проверка', '/batch', '', Y, 'только в меню инструментов сайта', 'lost')]),
    ('Оповещения и статус', True, [
        ('alerts', 'bell', 'Уведомления', '/integrations', '', Y, '14 вкладок в «Интеграциях»', 'moved'),
        ('alerts#ru', 'git-branch', 'Правила оповещений', '/rules', '', Y, 'нигде: ссылка внутри карточки реестра', 'lost'),
        ('inbox', 'inbox', 'Все события кабинета', '—', '', Y, 'своей страницы не было', 'new'),
        ('status', 'monitor', 'Статус-страницы', '/status-settings', '', Y, 'меню', 'ok'),
        ('status#badge', 'badge-check', 'Бейджи статуса', '/badges', '', Y, 'только публичная страница /badges', 'lost')]),
    ('Разработчикам', False, [
        ('api', 'code', 'API-ключи', '/integrations#api-keys', '', ('200 в сутки', '1 500 в сутки', '10 000 в сутки', '100 000 в сутки'), 'вкладка «Интеграций», ссылка с неверным якорем', 'moved'),
        ('api#h', 'send', 'Вебхуки', '/integrations/webhooks', '', ('1', '5', '20', '50'), 'вкладка «Интеграций»', 'moved'),
        ('api#m', 'plug', 'MCP-сервер', '/mcp-server', '', Y, 'только документация в меню сайта', 'moved'),
        ('logs', 'file-text', 'Журналы', '/monitor-logs', '', Y, 'меню; журнал вебхуков /webhook-logs — только поиском', 'moved'),
        ('ips', 'server', 'IP-адреса мониторинга', '/monitoring-ips', '', Y, 'меню', 'ok')]),
    ('Агентствам', False, [
        ('p:leads', 'briefcase', 'Клиенты для веб-студии', '/leads', 'starter', ('—', '300 в месяц', '1 500 в месяц', '6 000 в месяц'), 'карточка на главной, в меню нет', 'moved'),
        ('p:snapshot', 'camera', 'Снимок сайта', '/agency-snapshot', 'addon', ADD, 'нигде: только по ссылке после покупки', 'lost')]),
    ('Аккаунт', True, [
        ('team', 'users', 'Команда', '/team', 'starter', ('—', '1 коллега', '5 коллег', '30 коллег'), 'меню', 'ok'),
        ('billing', 'credit-card', 'Тариф и оплата', '/upgrade', '', Y, 'меню', 'ok'),
        ('settings#sec', 'key-round', 'Вход и сеансы', '/sessions', '', Y, 'меню «Сеансы»', 'moved'),
        ('referral', 'gift', 'Рефералы', '/referral', '', Y, 'меню', 'ok'),
        ('settings', 'settings', 'Настройки', '/settings', '', Y, 'меню', 'ok')]),
]
TABID = {'alerts': 'al', 'status': 'st', 'api': 'api', 'settings': 'set'}


def sec_target(key):
    """Цель пункта: href и data-атрибуты перехода (экран, продукт или вкладка экрана)."""
    if key.startswith('p:'):
        q = key[2:]
        return f'?view=prod&amp;p={q}', f'data-go="prod" data-p="{q}"'
    if '#' in key:
        v, t = key.split('#')
        return f'?view={v}&amp;tab={t}', f'data-go="{v}" data-open="tb-{TABID[v]}-{t}"'
    return f'?view={key}', f'data-go="{key}"'


def lock(minp, tag='button', text=''):
    """Замок. Кнопка, чтобы окно тарифа открывалось и с клавиатуры; внутри <label> с полем — span (фокус на поле)."""
    attr = ' type="button"' if tag == 'button' else ''
    return f'<{tag}{attr} class="pill pill--lock lock-b">{ico("lock", "ico ico--sm")}{text or f"с тарифа «{PLAN_OF[minp]}»"}</{tag}>'


def new():
    return '<span class="pill pill--new">Новое</span>'


def qi(label, text):
    """Значок «?» рядом с термином: подсказка по наведению, фокусу и касанию (cab.js, [data-tip])."""
    return f'<button type="button" class="qi" aria-label="Что такое «{e(label)}»" data-tip="{e(text)}">{ico("help", "ico ico--sm")}</button>'


def term(word, text):
    """Термин в тексте с пунктирным подчеркиванием и подсказкой."""
    return f'<button type="button" class="term" data-tip="{e(text)}">{word}</button>'


def hint(key, title, text, icon='lightbulb'):
    """Совет по месту, закрывается крестиком и больше не показывается (localStorage)."""
    return (f'<div class="hint" data-hint="{key}" role="note">{ico(icon)}<div class="hint__t"><b>{title}</b> {text}</div>'
            f'<button type="button" class="ibtn ibtn--sm" data-hint-x aria-label="Скрыть совет «{e(title)}»">{ico("x", "ico ico--sm")}</button></div>')


def ubar(pat, cls='ubar'):
    m = {'o': '', 'w': ' class="w"', 'd': ' class="d"', 'n': ' class="n"'}
    w, d, n = pat.count('w'), pat.count('d'), pat.count('n')
    if n == len(pat):
        tip = 'На паузе: проверок не было'
    else:
        tip = f'{len(pat)} дней: {len(pat) - w - d} без сбоев' + (f', {w} с замедлением' if w else '') + (f', {d} со сбоем' if d else '')
    return f'<span class="{cls}" aria-hidden="true" data-tip="{tip}">' + ''.join(f'<i{m[c]}></i>' for c in pat) + '</span>'


def spark(vals):
    mx, mn = max(vals), min(vals)
    pts = ' '.join(f'{i * 100 / (len(vals) - 1):.1f},{26 - (v - mn) * 24 / max(1, mx - mn):.1f}' for i, v in enumerate(vals))
    return f'<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points="{pts}"/></svg>'


def k(key, default=''):
    return f'<span data-k="{key}">{e(str(default))}</span>'


def show(states, html, tag='div', cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-show="{states}">{html}</{tag}>'


def ph(title, p='', actions='', crumb=''):
    cr = f'<p class="crumb">{crumb}</p>' if crumb else ''
    pp = f'<p class="ph__p">{p}</p>' if p else ''
    a = f'<div class="ph__a">{actions}</div>' if actions else ''
    return f'<div class="ph"><div>{cr}<h1 tabindex="-1">{title}</h1>{pp}</div>{a}</div><!--/ph-->'


DEMO_BTN = {  # что показывает кнопка концепта, у которой нет своего экрана: результат действия словами
    'Включить пробный период': 'пробный «Штурман» на 14 дней включен, карта не нужна',
    'Годовая оплата': 'откроется расчет оплаты за год и счет',
    'Сменить карту': 'откроется форма банка для новой карты, старая отвяжется после проверки',
    'CSV': 'файл CSV скачается', 'Выгрузить CSV': 'файл CSV скачается', 'Скачать PDF': 'PDF-отчет скачается',
    'Импорт CSV': 'откроется загрузка CSV: адрес, тип проверки, группа',
    'Закрыть': 'инцидент закрыт, черновик разбора сохранен',
    'Эскалировать': 'инцидент передан следующему дежурному, Борису',
    'Изменить': 'откроется редактирование', 'Отмена': 'изменения не сохранены',
    'Добавить': 'браузер попросит подтвердить вход отпечатком или ключом',
    'Сменить': 'откроется форма: текущий пароль и новый',
    'Привязать': 'откроется вход через Яндекс ID',
    'Загрузить': 'откроется выбор файла', 'Загрузить PNG или SVG': 'откроется выбор файла',
    'Добавить конкурента': 'откроется форма: адрес сайта конкурента', 'Добавить сайт': 'откроется форма: адрес сайта',
    'Сбросить фильтр': 'фильтр сброшен',
}
HANDLED = re.compile(r'data-(focus|load|toast|go|tab|undo|confirm|create|menu|wg-|cx-|ibx-|pop|cmdk|close|read|tour|keys|hint|sel-|cf-|burger|scrim)|type="submit"')


def btn(label, cls='btn--sec', icon='', attrs=''):
    i = ico(icon, 'ico ico--sm') if icon else ''
    if not HANDLED.search(attrs):  # у каждой кнопки концепта есть видимый результат
        attrs = (attrs + ' ' + demo_t(DEMO_BTN.get(label, label.lower()))).strip()
    return f'<button type="button" class="btn {cls}" {attrs}>{i}{label}</button>'


def go(view, label, cls='lnk'):
    return f'<a class="{cls}" href="?view={view}" data-go="{view}">{label}</a>'


# ── мониторы (пример) ──
U1 = 'o' * 30
MON = [  # группа, имя, тип, статус(up/dn/wr/pz), строка статуса, uptime, отклик, шаблон полосы, искра
    ('Магазин', 'shop-romashka.ru', 'HTTP', 'up', 'Работает 41 день', '99,98%', '412 мс', 'o' * 17 + 'w' + 'o' * 12, [420, 410, 430, 405, 415, 398, 412, 440, 412]),
    ('Магазин', 'api.shop-romashka.ru', 'API', 'dn', 'Не отвечает 12 мин: 502 Bad Gateway', '99,71%', '—', 'o' * 22 + 'w' + 'o' * 6 + 'd', [180, 175, 190, 185, 210, 240, 380, 900, 1200]),
    ('Магазин', 'shop-romashka.ru', 'SSL', 'wr', 'Сертификат истекает через 23 дня', '100%', '—', U1, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ('Магазин', 'shop-romashka.ru', 'Домен', 'up', 'Оплачен до 01.03.2027', '100%', '—', U1, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ('Магазин', 'shop-romashka.ru', 'DNS-изменения', 'up', 'Записи без изменений 9 дней', '100%', '—', U1, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ('Блог', 'romashka-blog.ru', 'HTTP', 'wr', 'Медленно: 2,1 с из Москвы', '99,93%', '2,1 с', 'o' * 25 + 'wwoww', [800, 820, 900, 1100, 1500, 1900, 2050, 2100, 2100]),
    ('Инфраструктура', 'cdn.shop-romashka.ru', 'Ping', 'up', 'Работает 63 дня', '100%', '18 мс', U1, [18, 19, 18, 17, 18, 20, 18, 18, 18]),
    ('Инфраструктура', 'mail.shop-romashka.ru:587', 'Порт', 'up', 'Порт открыт', '99,99%', '34 мс', U1, [30, 34, 33, 35, 34, 32, 34, 36, 34]),
    ('Инфраструктура', 'Ночная выгрузка 1С', 'Cron', 'up', 'Сигнал получен сегодня в 03:02', '100%', '—', U1, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ('Инфраструктура', 'old.romashka.ru', 'HTTP', 'pz', 'На паузе с 02.12', '—', '—', 'n' * 30, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
]
# аккаунт с мониторами меньше 10 (Разведчик: 8): эти строки примера уходят первыми, в этом порядке
PG_CUR = ' aria-current="page"'
TRIM = {4: 1, 3: 2, 8: 3, 7: 4, 6: 5}


def trim_attr(i, box):
    return f' data-trim="{TRIM[i]}"' if box and i in TRIM else ''


# теги мониторов: (название, цвет, где действует); общий тег — для всех сайтов, тег сайта — только для его мониторов
TAGS = [('критично', 'dn', 'Все сайты'), ('ночь', 'ac', 'Все сайты'), ('магазин', 'pr', 'shop-romashka.ru'), ('оплата', 'wr', 'shop-romashka.ru')]
TAG_C = {t: c for t, c, _ in TAGS}
MON_TAGS = {0: ('магазин', 'критично'), 1: ('магазин', 'оплата', 'критично'), 2: ('магазин',), 7: ('ночь',), 8: ('ночь', 'критично')}


def tag_chip(t):
    return f'<span class="tagc tagc--{TAG_C.get(t, "pr")}" data-tag="{e(t)}">{e(t)}</span>'


ST = {'up': ('dot--up', 'up-t'), 'dn': ('dot--dn', 'dn-t'), 'wr': ('dot--wr', 'wr-t'), 'pz': ('', 'mut')}


TAG_COLOR = {'dn': 'Красный', 'ac': 'Синий', 'pr': 'Фиолетовый', 'wr': 'Желтый', 'up': 'Зеленый'}
TAG_ROUTE = {'критично': 'Звонок дежурному (новое)', 'ночь': 'Только почта, без звонков', 'магазин': 'Telegram команды', 'оплата': 'Telegram команды'}


def tag_preset(t, c, sc):
    """Форма «Изменить тег» открывается заполненной: имя, цвет, область, канал."""
    scope = 'scope=Для всех сайтов' if sc == 'Все сайты' else f'scope=Для одного сайта;site={sc}'
    return f'name={t};color={TAG_COLOR[c]};{scope};route={TAG_ROUTE[t]}'


CONFIRMS = [  # ключ, заголовок, текст, кнопка, иконка, безопасное, итог, отмена в тосте, скрыть строку, показать блок; {n} — имя из кнопки
    ('clone', 'Копировать монитор {n}?', 'Копия получит те же настройки, каналы уведомлений и теги и займет еще один монитор по тарифу. Заголовки и тело запроса тоже скопируются: если поменяете адрес копии, уберите из них ключи этого сервиса.',
     'Копировать', 'copy', True, 'Копия {n} создана и появилась в списке мониторов', '', False, ''),
    ('tagdel', 'Удалить тег «{n}»?', 'Тег снимется со всех мониторов. Мониторы, их проверки и история останутся, а правила уведомлений по этому тегу перестанут срабатывать.',
     'Удалить тег', 'trash-2', False, 'Тег «{n}» удален', 'Тег «{n}» восстановлен', True, ''),
    ('team-leave', 'Выйти из команды «Ромашка»?', 'Вы владелец, поэтому сначала владение перейдет Борису: он администратор с включенной 2FA. Когда он согласится, вы выйдете. Мониторы команды пропадут из вашего кабинета, личные останутся.',
     'Передать и выйти', 'arrow-left-right', True, 'Запрос отправлен Борису. Вы выйдете из команды, когда он примет владение', '', False, ''),
    ('team-del', 'Удалить команду «Ромашка»?', 'Участники и приглашения удалятся, коллеги потеряют доступ к общим мониторам и инцидентам. Вернуть команду нельзя, только создать заново и пригласить всех снова.',
     'Удалить команду', 'trash-2', False, 'Команда «Ромашка» удалена', '', False, ''),
    ('acct', 'Удалить аккаунт?', 'Проверки остановятся сразу, данные удалим через 30 дней. До этого удаление можно отменить на вкладке «Удаление» или по ссылке из письма.',
     'Удалить аккаунт', 'trash-2', False, 'Удаление запланировано на 15.01.2027', 'Удаление отменено, аккаунт остается', False, 'del-grace'),
]


def cf_variants():
    """Тексты окна подтверждения для разных действий: cab.js подставляет их по data-confirm."""
    out = ''
    for key, h, p, b, ic, safe, done, undo, hide, show_ in CONFIRMS:
        a = (' data-cf-safe' if safe else '') + (' data-cf-hide' if hide else '') + (f' data-cf-show="{show_}"' if show_ else '')
        u = f'<span data-u>{undo}</span>' if undo else ''
        out += f'<div data-cf-v="{key}"{a} hidden><span data-h>{h}</span><span data-p>{p}</span><span data-i>{ico(ic, "ico ico--sm")}</span><span data-b>{b}</span><span data-d>{done}</span>{u}</div>'
    return out


def mon_row(i, m, sel=False, box=True):
    g, name, typ, st, line, up, rt, pat, sp = m
    dot, tc = ST[st]
    href = '?view=monitor'
    cb = (f'<span role="cell"><input class="chk" type="checkbox" aria-label="Выбрать {e(name)}, {e(typ)}" data-sel{" checked" if sel else ""}></span>'
          if box else '')
    tg = MON_TAGS.get(i, ()) if box else ()
    return (f'<div class="mr{" mr--paused" if st == "pz" else ""}{"" if box else " mr--o"}" role="row" data-st="{st}"{trim_attr(i, box)} data-tags="{e(",".join(tg))}" data-mon="{e(name)} — {e(typ)}">'
            f'{cb}'
            f'<span class="mr__n" role="cell"><a href="{href}" data-go="monitor">{e(name)}</a><span>{e(typ)} · {e(g)}<span class="tags" data-tags-of>{"".join(tag_chip(t) for t in tg)}</span></span></span>'
            f'<span class="mr__s" role="cell"><span class="st {tc}"><span class="dot {dot}"></span>{e(line.split(":")[0])}</span>'
            f'<small>{e(line.split(": ", 1)[1]) if ": " in line else "&nbsp;"}</small></span>'
            f'<span class="mr__u" role="cell">{ubar(pat)}</span>'
            f'<span class="mr__rt num" role="cell"><span class="sr-only">Доступность за 30 дней: </span>{e(up)}</span>'
            f'<span class="mr__sp num" role="cell"><span class="sr-only">Время ответа: </span>{e(rt)}</span>'
            f'<span class="mr__m" role="cell"><button type="button" class="ibtn" aria-label="Действия: {e(name)}, {e(typ)}" aria-haspopup="menu" aria-expanded="false" data-menu="{e(name)}" data-tip="Действия">{ico("more-horizontal")}</button></span></div>')


def mr_head(box=True):
    c = '<span></span>' if box else ''
    return (f'<div class="mr mr--head{"" if box else " mr--o"}" aria-hidden="true">{c}<span>Монитор</span><span>Состояние</span>'
            '<span class="mr__u">30 дней</span><span class="mr__rt">Доступность</span><span class="mr__sp">Ответ</span><span></span></div>')


def groups_html():
    out, by = '', {}
    for i, m in enumerate(MON):
        by.setdefault(m[0], []).append((i, m))
    for gi, (g, rows) in enumerate(by.items()):
        up = sum(1 for _, m in rows if m[3] in ('up', 'wr'))
        dn = sum(1 for _, m in rows if m[3] == 'dn')
        pz = sum(1 for _, m in rows if m[3] == 'pz')
        dot = 'dot--dn' if dn else 'dot--up'
        cnt = f'<span data-gc="up">{up} {"работает" if up % 10 == 1 and up % 100 != 11 else "работают"}</span>' + (f'<span class="dn-t">{dn} не отвечает</span>' if dn else '') + (f'<span>{pz} на паузе</span>' if pz else '')
        body = ''.join(mon_row(i, m) for i, m in rows)
        out += (f'<div class="mg"><button type="button" class="mg__h" aria-expanded="true" aria-controls="mg{gi}">{ico("chevron-down")}'
                f'<span class="dot {dot}"></span>{e(g)}<span class="mg__cnt">{cnt}</span></button>'
                f'<div id="mg{gi}" role="table" aria-label="Мониторы группы {e(g)}">{body}</div></div>')
    return out


# ── экраны ──
def v_overview():
    first = f'''<section class="first" data-show="new" aria-labelledby="first-h">
  <div>
    <h2 id="first-h">Начните с адреса сайта: за минуту включим проверки, которые нужны всем</h2>
    <form class="first__f" data-demo-add><label class="sr-only" for="first-url">Адрес сайта</label>
      <input class="inp" id="first-url" name="url" inputmode="url" autocomplete="url" placeholder="Например, shop-romashka.ru" required>
      <button class="btn btn--primary" type="submit">{ico("plus", "ico ico--sm")}Включить мониторинг</button></form>
    <ul class="pack" aria-label="Что включится">
      <li>{ico("circle-check")}Доступность сайта раз в 5 минут из Москвы</li>
      <li>{ico("circle-check")}Срок SSL-сертификата: напомним за 30, 14, 7 и 1 день</li>
      <li>{ico("circle-check")}Срок домена и изменения DNS-записей</li>
      <li>{ico("circle-check")}Уведомление на почту, Telegram подключите на следующем шаге</li>
    </ul>
  </div>
  <div class="card card--flat">
    <div class="card__h"><h3>Первые шаги</h3><span class="mut num">0 из {len(ONB)}</span></div>
    <ul class="ob">{onb_li(0)}</ul>
    <p class="note">Подсказки на главной кабинета исчезнут, когда все шаги будут пройдены. {go("onboarding", "Все шаги подробно")}</p>
  </div>
</section>'''
    kpis = f'''<div class="grid g4" data-show="free trial starter pro business overdue">
  <div class="kpi"><p class="kpi__l">Мониторы</p><p class="kpi__v">{k("monUp", 7)} <span class="mut" style="font-size:1rem">работают</span></p><p class="kpi__s"><span class="dn-t">1 не отвечает</span> · {k("monOf", "8 из 10")}</p></div>
  <div class="kpi"><p class="kpi__l">Доступность за 30 дней {qi("Доступность", "Доля успешных проверок всех мониторов. 99,9% за 30 дней — это 43 минуты простоя.")}</p><p class="kpi__v">99,94%</p><p class="kpi__s">26 минут простоя</p></div>
  <div class="kpi"><p class="kpi__l">Сроки</p><p class="kpi__v wr-t">23 дня</p><p class="kpi__s">до конца SSL shop-romashka.ru</p></div>
  <div class="kpi"><p class="kpi__l">AI-разборы сегодня {qi("AI-разбор", "Разбор причины сбоя или результата проверки. Лимит в сутки зависит от тарифа и обновляется в 00:00 по Москве.")}</p><p class="kpi__v">{k("ai", 4)} <span class="mut" style="font-size:1rem">из {k("aiL", 25)}</span></p><p class="kpi__s">лимит обновится в 00:00</p></div>
</div>'''
    att = f'''<div class="card"><div class="card__h"><h2>Требует внимания</h2><span class="mut num">4</span></div>
  <ul class="att">
    <li><span class="att__ic att__ic--dn">{ico("alert-triangle")}</span><span class="att__t"><b>api.shop-romashka.ru не отвечает 12 минут</b><span>502 Bad Gateway из Москвы и Германии. Анна подтвердила инцидент</span></span>{go("incidents", "Открыть", "btn btn--sec btn--sm")}</li>
    <li><span class="att__ic att__ic--wr">{ico("lock")}</span><span class="att__t"><b>SSL shop-romashka.ru истекает через 23 дня</b><span>Let’s Encrypt, автопродление не срабатывало 2 раза</span></span>{go("watch", "Сроки", "btn btn--sec btn--sm")}</li>
    <li><span class="att__ic att__ic--wr">{ico("gauge")}</span><span class="att__t"><b>romashka-blog.ru стал медленнее в 2,5 раза</b><span>Было 0,8 с, сейчас 2,1 с. Началось вчера в 18:40</span></span>{go("monitor", "График", "btn btn--sec btn--sm")}</li>
    <li><span class="att__ic att__ic--ai">{ico("sparkles")}</span><span class="att__t"><b>AI: у 3 мониторов нет второго канала уведомлений</b><span>Если Telegram недоступен, о сбое вы не узнаете. Добавьте почту или push в браузере</span></span>{go("alerts", "Настроить", "btn btn--sec btn--sm")}</li>
  </ul></div>'''
    mons = ''.join(mon_row(i, m, box=False) for i, m in enumerate(MON[:6]))
    mon_card = f'''<div class="card card--tbl"><div class="card__h"><h2>Мониторы</h2>{go("monitors", "Все мониторы")}</div>
  <div class="mrs">{mr_head(False)}<div role="table" aria-label="Мониторы, первые 6">{mons}</div></div></div>'''
    onb = f'''<div class="card" data-show="free overdue"><div class="card__h"><h2>Первые шаги</h2>{go("onboarding", f"3 из {len(ONB)}")}</div>
    <ul class="ob">{''.join(f'<li class="{"done" if n < 3 else ""}"><span class="ob__c">{ico("check", "ico ico--sm") if n < 3 else ""}</span><span class="ob__t">{t}</span></li>' for n, (v, t, d, dd) in enumerate(ONB))}</ul></div>'''
    todo = f'''<div class="card"><div class="card__h"><h2>Что сделать сейчас</h2>{new()}</div><p class="card__p">Самое полезное на сегодня по данным ваших мониторов:</p>
    <ul class="ob u-mt8"><li><span class="ob__c"></span><span class="ob__t">Проверить автопродление сертификата на shop-romashka.ru: certbot не запускался с 22.11</span></li>
      <li><span class="ob__c"></span><span class="ob__t">Включить проверку ключевой страницы /checkout: магазин может отвечать 200, а оплата не работать</span></li></ul>
    <p class="note">AI только читает данные. Изменения в мониторах предлагает черновиком, применяете вы.</p></div>'''
    sig_d = [("14:05", "dn", "Синтетика «Оформление заказа» упала", "шаг 4 из 6"), ("11:40", "wr", "Пропал заголовок HSTS", "shop-romashka.ru"), ("09:12", "", "Новый сертификат *.romashka.ru", "журнал CT")]
    sig_w = [("15.12", "wr", "Изменилась MX-запись", "romashka-blog.ru"), ("13.12", "ok", "Сертификат blog продлен", "до 19.02.2027")]
    sig = (f'<div class="card"><div class="card__h"><h2>Лента сигналов <span data-sig-per>за сутки</span></h2><a class="lnk" href="?view=prod&amp;p=signals" data-go="prod" data-p="signals">Вся лента</a></div>'
           f'<div data-sig="0">{tlx(sig_d)}</div><div data-sig="1" hidden>{tlx([("16.12 " + t, c, h, s_) for t, c, h, s_ in sig_d] + sig_w)}</div></div>')
    ips = f'''<div class="card"><div class="card__h"><h2>Белый список для файрвола</h2>{go("ips", "Все адреса")}</div><p class="card__p">Если защита от ботов режет проверки, добавьте наши адреса в исключения.</p><div class="copyrow"><input class="inp mono grow" readonly value="192.0.2.11, 192.0.2.12, 198.51.100.34" aria-label="IP-адреса проверок">{btn("Скопировать", "btn--sec btn--sm", "copy", 'data-toast="Адреса скопированы"')}</div></div>'''
    lim = f'''<div class="card"><div class="card__h"><h2>Лимиты тарифа</h2>{go("billing", "Тариф")}</div><ul class="lim">
      <li><span class="lim__r">Мониторы<b>{k("monOf", "8 из 10")}</b></span><span class="meter" data-meter="mon"><i></i></span></li>
      <li><span class="lim__r">AI-разборы сегодня<b><span data-k="ai">4</span> из <span data-k="aiL">25</span></b></span><span class="meter" data-meter="ai"><i></i></span></li>
      <li><span class="lim__r">Наблюдения за проверками<b><span data-k="w">2</span> из <span data-k="wL">3</span></b></span><span class="meter" data-meter="w"><i></i></span></li></ul></div>'''
    news = f'''<div class="card"><div class="card__h"><h2>Что нового</h2>{new()}</div><ul class="att">
      <li><span class="att__t"><b>Главная из виджетов</b><span>Нажмите «Настроить обзор»: включайте, переставляйте и меняйте ширину карточек</span></span></li>
      <li><span class="att__t"><b>Поиск и команды по Ctrl+K</b><span>Перейти к монитору, поставить на паузу, пригласить коллегу</span></span></li></ul></div>'''
    dl = card("Ближайшие сроки", '<ul class="lim lim--rows">' + ''.join(f'<li><span class="lim__r">{n}<b class="{c}">{v}</b></span></li>' for n, v, c in [("SSL shop-romashka.ru", "через 23 дня", "wr-t"), ("SSL romashka-blog.ru", "через 65 дней", ""), ("Домен romashka-blog.ru", "через 61 день", ""), ("Домен shop-romashka.ru", "01.03.2027", "")]) + '</ul>', go("watch", "Все сроки"))
    resp = card("Время ответа за сутки", '<ul class="lim">' + ''.join(f'<li><span class="lim__r">{n}<b>{v}</b></span>{spark(sp)}</li>' for n, v, sp in [("shop-romashka.ru", "412 мс", MON[0][8]), ("api.shop-romashka.ru", "не отвечает", MON[1][8]), ("romashka-blog.ru", "2,1 с", MON[5][8])]) + '</ul>', go("monitor", "Подробно"))
    onc = card("Кто дежурит", '<ul class="att"><li><span class="av">А</span><span class="att__t"><b>Анна</b><span>до 20:00, Telegram и звонок</span></span></li><li><span class="av av--b">Б</span><span class="att__t"><b>Борис</b><span>ночью, с 20:00 до 08:00</span></span></li></ul>', go("team", "Расписание"))
    stp = card("Статус-страница", '<dl class="dl"><dt>Сейчас</dt><dd>' + pl("Частичный сбой", "wr") + '</dd><dt>Подписчики</dt><dd>214</dd><dt>Просмотров сегодня</dt><dd>380</dd></dl>', go("status", "Открыть"))
    aiv = card("Бренд в ответах нейросетей", '<p class="kpi__v">34%</p><p class="kpi__s">ответов нейросетей упоминают Ромашку, неделю назад 29%</p>', '<a class="lnk" href="?view=prod&amp;p=ai-visibility" data-go="prod" data-p="ai-visibility">Проект</a>')
    grp = card("Доступность по группам", '<ul class="lim">' + ''.join(f'<li><span class="lim__r">{n}<b>{v}</b></span><span class="meter{c}"><i class="u-w{w}"></i></span></li>' for n, v, c, w in [("Магазин", "99,71%", " is-hi", 97), ("Блог", "99,93%", "", 99), ("Инфраструктура", "100%", "", 100)]) + '</ul>', go("reports", "Отчет SLA"))
    quick = card("Быстрые действия", '<div class="qa">' + go("add", ico("plus", "ico ico--sm") + "Добавить монитор", "btn btn--sec btn--sm")
                 + btn("Плановые работы", "btn--sec btn--sm", "calendar", 'data-toast="Демо: плановые работы для группы «Магазин» на 1 час, тревоги не придут"')
                 + btn("Тестовое уведомление", "btn--sec btn--sm", "send", 'data-load="Тестовое уведомление отправлено в почту и Telegram"')
                 + go("team", ico("user-plus", "ico ico--sm") + "Пригласить коллегу", "btn btn--sec btn--sm") + go("reports", ico("bar-chart-2", "ico ico--sm") + "Отчет за месяц", "btn btn--sec btn--sm") + '</div>')
    cron = card("Cron-задачи", '<ul class="lim lim--rows">' + ''.join(f'<li><span class="lim__r"><span class="st {c}"><span class="dot {d}"></span>{n}</span><b class="mut">{v}</b></span></li>' for n, v, c, d in [("Ночная выгрузка 1С", "сигнал в 03:02", "up-t", "dot--up"), ("Бэкап базы", "сигнал в 04:11", "up-t", "dot--up"), ("Рассылка писем", "опоздала на 12 мин", "wr-t", "dot--wr")]) + '</ul>', '<a class="lnk" href="?view=prod&amp;p=heartbeat" data-go="prod" data-p="heartbeat">Все задачи</a>')
    synt = card("Сценарии", '<ul class="lim lim--rows">' + ''.join(f'<li><span class="lim__r"><span class="st {c}"><span class="dot {d}"></span>{n}</span><b class="{c if c != "up-t" else "mut"}">{v}</b></span></li>' for n, v, c, d in [("Оформление заказа", "упал на шаге 4 из 6", "dn-t", "dot--dn"), ("Вход в кабинет", "3,2 с", "up-t", "dot--up"), ("Поиск по каталогу", "1,1 с", "up-t", "dot--up")]) + '</ul>', '<a class="lnk" href="?view=prod&amp;p=synthetics" data-go="prod" data-p="synthetics">Все сценарии</a>')
    dlv = card("Доставка уведомлений", '<ul class="lim lim--rows">' + ''.join(f'<li><span class="lim__r"><span>{n}</span><b class="{c}">{v}</b></span></li>' for n, v, c in [("14:05 · Telegram, чат «Дежурные»", "доставлено", "up-t"), ("14:05 · Почта, 2 адреса", "доставлено", "up-t"), ("14:05 · Push, Chrome", "доставлено", "up-t"), ("11:40 · Slack", "не подключен", "mut")]) + '</ul>', go("logs", "Журнал"))
    # реестр виджетов: ключ, заголовок, категория, иконка, описание, ширина по умолчанию, разметка, тариф, настройки
    WG = [('kpis', 'Ключевые цифры', 'Состояние', 'gauge', 'Мониторы, доступность за 30 дней, ближайший срок и AI-разборы', 3, kpis, '', ''),
          ('onb', 'Первые шаги', 'Аккаунт', 'compass', 'Что осталось настроить. Пропадет, когда все шаги пройдены', 1, onb, '', ''),
          ('att', 'Требует внимания', 'Состояние', 'alert-triangle', 'Сбои, сроки и замедления, по которым нужно решение', 2, att, '', ''),
          ('todo', 'Что сделать сейчас', 'AI-помощник', 'sparkles', 'AI предлагает шаги по данным ваших мониторов', 1, todo, '', ''),
          ('mons', 'Мониторы', 'Состояние', 'monitor-check', 'Первые мониторы списка с полосой доступности за 30 дней', 2, mon_card, '', 'mons'),
          ('sig', 'Лента сигналов', 'Состояние', 'activity', 'Изменения DNS, заголовков, сертификатов и сценариев', 1, sig, '', 'sig'),
          ('dl', 'Ближайшие сроки', 'Сроки и активы', 'calendar', 'SSL-сертификаты и домены, которые скоро истекают', 1, dl, '', ''),
          ('resp', 'Время ответа за сутки', 'Состояние', 'activity', 'Мини-графики по самым важным адресам', 1, resp, '', ''),
          ('lim', 'Лимиты тарифа', 'Аккаунт', 'credit-card', 'Сколько занято мониторов, AI-разборов и наблюдений', 1, lim, '', ''),
          ('quick', 'Быстрые действия', 'Аккаунт', 'zap', 'Добавить монитор, плановые работы, тест уведомлений', 3, quick, '', ''),
          ('grp', 'Доступность по группам', 'Состояние', 'bar-chart-2', 'Магазин, блог, инфраструктура: доля успешных проверок', 1, grp, '', ''),
          ('synt', 'Сценарии', 'Продукты', 'route', 'Синтетические проверки: оформление заказа, вход, поиск', 1, synt, '', ''),
          ('cron', 'Cron-задачи', 'Продукты', 'clock', 'Пришел ли сигнал от фоновых задач вовремя', 1, cron, '', ''),
          ('onc', 'Кто дежурит', 'Команда и уведомления', 'users', 'Дежурный сейчас и ночью, по расписанию команды', 1, onc, 'pro', ''),
          ('dlv', 'Доставка уведомлений', 'Команда и уведомления', 'send', 'Куда ушли последние тревоги и дошли ли они', 1, dlv, '', ''),
          ('stp', 'Статус-страница', 'Команда и уведомления', 'monitor', 'Что видят клиенты, подписчики и просмотры', 1, stp, '', ''),
          ('aiv', 'Бренд в ответах нейросетей', 'Продукты', 'sparkles', 'Как часто нейросети упоминают вашу компанию', 1, aiv, '', ''),
          ('ips', 'Белый список для файрвола', 'Сроки и активы', 'server', 'IP-адреса проверок, чтобы защита от ботов их не резала', 1, ips, '', ''),
          ('news', 'Что нового', 'Аккаунт', 'gift', 'Новые возможности кабинета', 1, news, '', '')]
    assert {i for p in WG_PRESETS.values() for i, _ in p[2]} <= {w[0] for w in WG}, 'в шаблоне виджет, которого нет в реестре'
    base = dict(WG_PRESETS['base'][2])
    order = [i for i, _ in WG_PRESETS['base'][2]] + [w[0] for w in WG if w[0] not in base]
    WGD = {w[0]: w for w in WG}
    CFG = {  # настройки внутри виджета: подпись, варианты; первое значение — по умолчанию
        'mons': [('show', 'Что показывать', ['Все', 'Только с проблемами']), ('rows', 'Строк', ['6', '3'])],
        'sig': [('per', 'Период', ['Сутки', 'Неделя'])]}
    def wg(i_):
        _, t, cat, ic, desc, sz0, h, mn, cf = WGD[i_]
        on, sz = (1, base[i_]) if i_ in base else (0, sz0)
        seg = ''.join(f'<button type="button" aria-pressed="{str(n == sz).lower()}" data-wg-sz="{n}" aria-label="Ширина «{t}»: {lab}">{short}</button>' for n, short, lab in [(1, '⅓', 'треть строки'), (2, '⅔', 'две трети'), (3, 'Вся', 'вся строка')])
        cfb = f'<button type="button" class="ibtn ibtn--sm" data-wg-cfg aria-expanded="false" aria-label="Настройки «{t}»" data-tip="Что показывать">{ico("sliders-horizontal", "ico ico--sm")}</button>' if cf else ''
        ed = (f'<div class="wg__ed" role="group" aria-label="Виджет «{t}»"><button type="button" class="ibtn ibtn--sm wg__grip" data-wg-grip aria-label="Перетащить «{t}»" data-tip="Перетащите мышью">{ico("grip-vertical", "ico ico--sm")}</button>'
              f'<span class="wg__n">{t}</span><button type="button" class="ibtn ibtn--sm" data-wg-mv="-1" aria-label="«{t}» выше">{ico("arrow-up", "ico ico--sm")}</button>'
              f'<button type="button" class="ibtn ibtn--sm" data-wg-mv="1" aria-label="«{t}» ниже">{ico("arrow-down", "ico ico--sm")}</button>'
              f'<span class="seg seg--xs wg__sz" role="group" aria-label="Ширина «{t}»">{seg}</span>{cfb}'
              f'<button type="button" class="ibtn ibtn--sm" data-wg-hide aria-label="Убрать «{t}» с обзора" data-tip="Убрать с обзора">{ico("eye-off", "ico ico--sm")}</button></div>')
        cfg = ''
        if cf:
            cfg = (f'<div class="wg__cfg" data-wg-cfgp hidden><p class="wg__cfh">Настройки виджета «{t}»</p>'
                   + ''.join(f'<div class="wg__cfr"><span id="cf-{i_}-{k_}">{lab}</span><span class="seg seg--xs" role="group" aria-labelledby="cf-{i_}-{k_}" data-wg-opt="{k_}">'
                             + ''.join(f'<button type="button" aria-pressed="{str(j == 0).lower()}" data-v="{j}">{o}</button>' for j, o in enumerate(opts)) + '</span></div>' for k_, lab, opts in CFG[cf]) + '</div>')
        mm = f' data-min="{mn}"' if mn else ''
        return f'<section class="wg" data-wg="{i_}" data-size="{sz}" data-span="{sz}" data-def="{on}{sz}" data-cat="{cat}" data-ic="{ic}" data-desc="{e(desc)}"{mm} aria-label="{t}"{"" if on else " hidden"}>{ed}{cfg}{h}</section>'
    wgs = ''.join(wg(i) for i in order)
    pres = ''.join(f'<button type="button" class="chip" data-wg-preset="{k_}" aria-describedby="wgp-{k_}">{t}<span class="sr-only" id="wgp-{k_}">: {d}</span></button>' for k_, (t, d, _) in WG_PRESETS.items())
    edbar = (f'<div class="wgbar" data-wg-bar hidden><div class="wgbar__t"><p><b>Настройка обзора.</b> Тащите виджет за значок или двигайте стрелками, ширину выбирайте кнопками ⅓, ⅔ и «Вся». Пустые места в строке займет соседний виджет.</p>'
             f'<div class="wgbar__p" role="group" aria-label="Начать с шаблона"><span class="mut">Шаблон:</span>{pres}</div></div>'
             f'<div class="wgbar__a">{btn("Добавить виджет", "btn--sec btn--sm", "plus", "data-wg-gal")}{btn("Сбросить", "btn--ghost btn--sm", "rotate-ccw", "data-wg-reset")}{btn("Готово", "btn--primary btn--sm", "check", "data-wg-done")}</div></div>')
    return f'''{ph('Обзор', 'Ромашка, интернет-магазин. Данные на экране — пример.', btn("Настроить обзор", "btn--sec", "sliders-horizontal", 'data-wg-edit aria-pressed="false" data-show="' + USED + '"') + btn("Добавить монитор", "btn--primary", "plus", 'data-go="add"'))}
{first}
<div data-show="{USED}">{edbar}<div class="wgs" data-wgs>{wgs}</div>
<div class="empty" data-wg-none hidden><h2>{ico("eye-off")} Все виджеты убраны</h2><p>Обзор пуст, потому что вы убрали все виджеты. Добавьте нужные из галереи или начните с базового обзора.</p><div class="empty__a">{btn("Добавить виджет", "btn--sec", "plus", "data-wg-gal")}{btn("Вернуть базовый обзор", "btn--primary", "rotate-ccw", "data-wg-reset")}</div></div></div>'''


# шаблоны обзора: название, для кого, виджеты и их ширина по порядку. «Базовый» — вид по умолчанию
WG_PRESETS = {
    'base': ('Базовый', 'главное о сайтах на одном экране', [('kpis', 3), ('onb', 1), ('att', 2), ('todo', 1), ('mons', 2), ('sig', 1), ('dl', 1), ('resp', 1), ('lim', 1), ('quick', 3)]),
    'duty': ('Дежурный', 'сбои, кто дежурит и дошли ли тревоги', [('att', 2), ('onc', 1), ('mons', 3), ('sig', 1), ('synt', 1), ('dlv', 1), ('quick', 3)]),
    'lead': ('Руководитель', 'доступность, клиенты и расходы', [('kpis', 3), ('grp', 1), ('stp', 1), ('lim', 1), ('dl', 1), ('aiv', 1), ('resp', 1)]),
    'seo': ('Маркетинг и SEO', 'видимость, скорость и изменения', [('aiv', 1), ('resp', 2), ('sig', 2), ('dl', 1), ('synt', 1), ('cron', 2)]),
}

def tabs_open(key, label, items):
    """Вкладки с настоящими панелями: role=tablist/tab/tabpanel; первая панель остается открытой для разметки экрана."""
    b = ''.join(f'<button type="button" role="tab" id="tb-{key}-{i}" aria-controls="tp-{key}-{i}" aria-selected="{"true" if n == 0 else "false"}" tabindex="{0 if n == 0 else -1}">{t}</button>' for n, (i, t, _) in enumerate(items))
    return f'<div class="tabs" role="tablist" aria-label="{label}">{b}</div><div class="tp" role="tabpanel" id="tp-{key}-{items[0][0]}" aria-labelledby="tb-{key}-{items[0][0]}">'


def tabs_close(key, items):
    return '</div>' + ''.join(f'<div class="tp" role="tabpanel" id="tp-{key}-{i}" aria-labelledby="tb-{key}-{i}" hidden>{h}</div>' for i, t, h in items[1:])


def tbl(head, rows, right=()):
    th = ''.join(f'<th{" class=" + chr(34) + "r" + chr(34) if n in right else ""}>{h}</th>' for n, h in enumerate(head))
    tr = ''.join('<tr>' + ''.join(f'<td{" class=" + chr(34) + "r" + chr(34) if n in right else ""}>{c}</td>' for n, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="tbl-w"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def sw(label, on=False):
    return f'<button type="button" class="sw" role="switch" aria-checked="{"true" if on else "false"}" aria-label="{label}"></button>'


def sel(opts, label, cur=0):
    return f'<select class="sel" aria-label="{label}">' + ''.join(f'<option{" selected" if n == cur else ""}>{o}</option>' for n, o in enumerate(opts)) + '</select>'


def setrow(title, desc, ctl):
    return f'<li class="srow"><span class="srow__t"><b>{title}</b><span>{desc}</span></span>{ctl}</li>'


def mon_tabs():
    ok, dn = '<span class="pill pill--up">200 OK</span>', '<span class="pill pill--dn">502</span>'
    checks = [('14:13:02', 'Москва', dn, '0,2 с'), ('14:13:01', 'Германия', dn, '0,2 с'), ('14:12:02', 'Москва', dn, '0,2 с'), ('14:12:01', 'США', dn, '0,3 с'),
              ('14:02:04', 'Германия', dn, '0,2 с'), ('14:01:03', 'Москва', ok, '1,3 с'), ('14:00:02', 'Германия', ok, '1,5 с'), ('13:59:02', 'Москва', ok, '0,9 с'),
              ('13:52:01', 'США', ok, '1,6 с'), ('13:51:02', 'Москва', ok, '0,4 с')]
    t_checks = f'''<div class="card card--tbl"><div class="card__h"><h2>Проверки за 2 часа</h2><div class="card__a">{sel(["Все точки", "Москва", "Германия", "США", "Сингапур", "Нидерланды"], "Точка проверки")}{sel(["Все результаты", "Только ошибки", "Только медленные"], "Результат")}{btn("CSV", "btn--sec btn--sm", "download", 'data-toast="Выгрузка за 2 часа скачана"')}</div></div>
{tbl(["Время", "Точка", "Результат", "Ответ"], checks, (3,))}<p class="note">Показаны последние 10 из 240. Каждая строка раскрывается: заголовки ответа, фазы, тело ошибки.</p></div>'''
    inc = [('16.12, 14:02', '<span class="pill pill--dn">Идет</span>', '502 Bad Gateway, POST /v2/cart', '12 мин', go("incidents", "Открыть")),
           ('03.12, 02:14', '<span class="pill pill--up">Решен</span>', '504 Gateway Timeout после выкладки', '7 мин', postmortem('03.12, 02:14', '504 Gateway Timeout после выкладки: новая версия не прошла прогрев кэша', '7 мин', 'Откатили выкладку, кэш прогрели вручную', 'Прогрев кэша — обязательный шаг перед переключением трафика')),
           ('21.11, 19:40', '<span class="pill pill--up">Решен</span>', 'TLS: сертификат промежуточного центра не отдан', '3 мин', postmortem('21.11, 19:40', 'При продлении сертификата сервер перестал отдавать промежуточный сертификат', '3 мин', 'Добавили полную цепочку в конфигурацию nginx', 'Проверять цепочку после каждого продления: монитор SSL уже следит'))]
    t_inc = f'<div class="card card--tbl"><div class="card__h"><h2>Инциденты монитора</h2><span class="mut">за 90 дней: 3, всего 22 минуты</span></div>{tbl(["Начало", "Статус", "Причина", "Длительность", ""], inc, (3,))}</div>'
    t_nt = f'''<div class="grid g2"><div class="card"><div class="card__h"><h2>Кому и когда</h2>{go("alerts", "Все правила")}</div><ul class="slist">
{setrow("Telegram, чат «Дежурные»", "сразу после подтверждения сбоя", sw("Telegram для этого монитора", True))}
{setrow("Почта anna@example.ru", "через 5 минут, если никто не подтвердил", sw("Почта для этого монитора", True))}
{setrow("Звонок Борису " + new(), "через 10 минут без подтверждения", sw("Звонок для этого монитора", True))}
{setrow("Сообщить о восстановлении", "в те же каналы, с длительностью сбоя", sw("Сообщать о восстановлении", True))}</ul></div>
<div class="card"><div class="card__h"><h2>Когда не беспокоить</h2></div><ul class="slist">
{setrow("Тихие часы аккаунта", "23:00–08:00: только почта, кроме полного падения", sw("Тихие часы для этого монитора", True))}
{setrow("Частичный сбой", "сбой из одной точки — без звонка и Telegram", sw("Не будить при частичном сбое", True))}
{setrow("Медленный ответ", "дольше 2 с три проверки подряд — в Telegram", sw("Уведомлять о медленном ответе"))}</ul></div></div>'''
    mw = [('Каждое воскресенье, 03:00–04:00', 'Обновление магазина', '<span class="pill pill--up">Действует</span>'),
          ('20.12.2026, 01:00–02:00', 'Переезд базы данных', '<span class="pill">Запланировано</span>'),
          ('29.11.2026, 02:00–02:40', 'Замена сертификата', '<span class="pill">Прошло</span>')]
    t_mw = f'''<div class="card card--tbl"><div class="card__h"><h2>Плановые работы</h2>{btn("Запланировать", "btn--primary btn--sm", "plus", 'data-sheet="mw"')}</div>
{tbl(["Когда", "Что", "Статус"], mw)}<p class="note">Во время работ тревоги не приходят, время не идет в расчет SLA, на статус-странице висит заметка «Плановые работы».</p></div>'''
    h3 = '<h3 style="font-size:1rem;margin:20px 0 12px">'
    t_tags = ''.join(f'<label><input type="checkbox"{" checked" if t in MON_TAGS[1] else ""}> {tag_chip(t)}</label>' for t, _, _ in TAGS)
    t_set = f'''<form class="card" data-demo-save id="mon-set"><h3 style="font-size:1rem;margin:0 0 12px">Запрос</h3><div class="grid g2 fgrid">
<label class="fld"><span>Адрес</span><input class="inp" value="https://api.shop-romashka.ru/v2/cart"></label>
<label class="fld"><span>Название</span><input class="inp" value="API корзины"></label>
<label class="fld"><span>Метод</span>{sel(["GET", "POST", "HEAD", "PUT"], "Метод", 1)}</label>
<label class="fld"><span>Ожидаемый код ответа</span><input class="inp" value="200–299"><small>Один код или диапазон: 200, 200–299</small></label>
<label class="fld"><span>Таймаут</span>{sel(["10 секунд", "30 секунд", "60 секунд"], "Таймаут", 1)}</label>
<label class="fld"><span>Группа</span>{sel(["Магазин", "Блог", "Без группы"], "Группа")}</label></div>
<label class="fld"><span>Тело запроса</span><textarea class="inp mono" rows="3">{{"items":[{{"id":1042,"qty":1}}]}}</textarea><small>Для POST и PUT. Ключи и пароли в теле копируются вместе с монитором</small></label>
<label class="fld"><span>Заголовки запроса</span><textarea class="inp mono" rows="3">Authorization: Bearer ••••••
Content-Type: application/json</textarea></label>
<fieldset class="pick"><legend>Как отправлять</legend><div class="pick__g">{chk("Следовать редиректам", True)}{chk("Сбрасывать кэш: случайный параметр в адресе")}</div></fieldset>
{h3}Проверка ответа</h3><div class="grid g2 fgrid">
<label class="fld"><span>Ключевое слово</span><input class="inp mono" value="&quot;ok&quot;:true"><small>Проверяем в тексте ответа, даже при коде 200</small></label>
<fieldset class="pick"><legend>Ответ должен</legend><div class="pick__g"><label><input type="radio" name="mset-kw" checked> содержать это слово</label><label><input type="radio" name="mset-kw"> не содержать это слово</label></div></fieldset></div>
{h3}Расписание</h3><fieldset class="pick"><legend>Как задать</legend><div class="pick__g"><label><input type="radio" name="mset-sch" checked> Интервал</label><label><input type="radio" name="mset-sch"> Выражение cron</label></div></fieldset>
<div class="grid g2 fgrid"><label class="fld"><span>Интервал {qi("Интервал", "Как часто проверять. 1 минута — с тарифа «Штурман».")}</span>{sel(["1 минута", "3 минуты", "5 минут"], "Интервал")}</label>
<label class="fld"><span>Выражение cron</span><input class="inp mono" placeholder="*/5 9-18 * * 1-5"><small>Для выбора «Выражение cron»: например, только в рабочие часы</small></label></div>
<fieldset class="pick"><legend>Точки проверки</legend><div class="pick__g">
<label><input type="checkbox" checked> Москва</label><label data-min="pro" data-why="Проверки из нескольких стран"><input type="checkbox" checked> Германия {lock("pro", "span")}</label><label data-min="pro" data-why="Проверки из нескольких стран"><input type="checkbox" checked> США {lock("pro", "span")}</label><label data-min="pro" data-why="Проверки из нескольких стран"><input type="checkbox"> Сингапур {lock("pro", "span")}</label><label data-min="pro" data-why="Проверки из нескольких стран"><input type="checkbox"> Нидерланды {lock("pro", "span")}</label></div>
<small>До «Штурмана» проверка идет только из Москвы. Сбой подтверждается, когда его видят 2 точки из 3</small></fieldset>
{h3}Тревоги</h3><div class="grid g2 fgrid">
<label class="fld"><span>Зависит от монитора {qi("Зависимость", "Если упал монитор, от которого зависит этот, тревога придет одна — о главном сбое.")}</span>{sel(["Не зависит", "shop-romashka.ru — HTTP", "cdn.shop-romashka.ru — Ping"], "Зависит от монитора", 1)}</label>
<label class="fld"><span>Поиск аномалий {qi("Поиск аномалий", "Сообщим, если время ответа необычно выросло, даже когда сайт отвечает без ошибок.")}</span>{sel(["Выключен", "Низкая чувствительность", "Средняя чувствительность", "Высокая чувствительность"], "Поиск аномалий", 2)}</label>
{fld("Свой вебхук Discord", inp("", "https://discord.com/api/webhooks/…", cls="mono"), "Тревоги этого монитора уйдут и в этот канал")}
{fld("Свой вебхук Microsoft Teams", inp("", "https://…webhook.office.com/…", cls="mono"))}</div>
{h3}Теги и заметка</h3><fieldset class="pick"><legend>Теги</legend><div class="pick__g">{t_tags}</div></fieldset>
<label class="fld"><span>Заметка для команды</span><textarea class="inp" rows="2">При 502 сначала смотреть очередь заказов</textarea><small>Видна в карточке монитора</small></label>
<label class="opt" data-min="pro" data-why="Мониторы конкурентов"><input type="checkbox"><span><b>Это монитор конкурента</b><span>не влияет на вашу доступность, попадает в отдельный блок недельной сводки</span></span>{lock("pro", "span")}</label>
<div class="card__f">{btn("Отмена", "btn--ghost btn--sm")}<button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>
<div class="card card--bad"><div class="card__h"><h2>Удалить монитор</h2></div><p class="card__p">История проверок и инциденты удалятся. Если проверки нужны позже, поставьте на паузу.</p><div class="card__f">{btn("Удалить монитор", "btn--danger btn--sm", "trash-2", 'data-confirm="one"')}</div></div>'''
    return [('over', 'Обзор', ''), ('checks', 'Проверки', t_checks), ('inc', 'Инциденты <span class="cnt">3</span>', t_inc), ('nt', 'Уведомления', t_nt), ('mw', 'Плановые работы', t_mw), ('set', 'Настройки', t_set)]


def set_tabs():
    prof = f'''<form class="card" data-demo-save><div class="grid g2 fgrid"><label class="fld"><span>Имя</span><input class="inp" value="Анна"></label>
<label class="fld"><span>Почта</span><input class="inp" value="anna@example.ru" type="email"><small>Подтверждена 02.03.2026</small></label>
<label class="fld"><span>Телефон для звонков о сбоях</span><input class="inp" value="+7 ••• ••• 12 34"><small>Только для эскалации, в рассылки не попадает</small></label>
<label class="fld"><span>Telegram</span><input class="inp" value="@anna_romashka" readonly></label>
<div class="fld fld--wide">{up("ava", "Аватар", "JPG или PNG до 2 МБ. Без своего аватара — картинка Gravatar по почте", "jpg,jpeg,png", "JPG или PNG", 2048, "ava")}</div></div>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    sec = f'''<div class="grid g2"><div class="card"><div class="card__h"><h2>Вход</h2></div><ul class="slist">
{setrow("Пароль", "изменен 14.09.2026", btn("Сменить", "btn--sec btn--sm"))}
{setrow("Ключ доступа (passkey)", "вход по отпечатку или Face ID", btn("Добавить", "btn--sec btn--sm"))}
{setrow("Почта для входа", "anna@example.ru, смена — с подтверждением паролем", btn("Изменить", "btn--sec btn--sm", "", 'data-sheet="email"'))}
{setrow("Двухфакторная защита", "приложение-аутентификатор, 8 резервных кодов", go("twofa", "Настроить", "btn btn--sec btn--sm"))}
{setrow("Вход через Яндекс ID", "не привязан", btn("Привязать", "btn--sec btn--sm"))}
{setrow("Вход через Google", "не привязан", btn("Привязать", "btn--sec btn--sm", "", demo_t("откроется вход через Google")))}
{setrow("Вход через GitHub", "не привязан", btn("Привязать", "btn--sec btn--sm", "", demo_t("откроется вход через GitHub")))}
{setrow("Нет пароля?", "если входили только через Яндекс, Google или GitHub, пришлем ссылку, чтобы задать пароль", btn("Задать пароль", "btn--sec btn--sm", "", 'data-load="Ссылку отправили на anna@example.ru. Она действует 1 час"'))}</ul></div>
<div class="card card--tbl"><div class="card__h"><h2>Активные сеансы</h2>{btn("Завершить остальные", "btn--sec btn--sm", "", 'data-toast="Демо: остальные сеансы завершены" data-tip="Выйти на всех устройствах, кроме этого"')}</div>
{tbl(["Устройство", "Где", "Когда", ""], [("Chrome, Windows <span class=" + chr(34) + "pill pill--up" + chr(34) + ">Этот</span>", "Москва", "сейчас", ""), ("Chrome, macOS " + pl("Новое устройство", "wr"), "Казань", "вчера, 22:41", btn("Это не я", "btn--danger btn--sm", "", 'data-toast="Демо: сеанс Chrome, Казань завершен. Смените пароль, если он мог утечь"')), ("Safari, iPhone", "Москва", "вчера, 22:10", btn("Завершить", "btn--ghost btn--sm", "", 'data-toast="Демо: сеанс Safari, iPhone завершен"')), ("Telegram-бот", "—", "16.12, 14:09", "")])}</div></div>'''
    lang = f'''<form class="card" data-demo-save><div class="grid g2 fgrid">
<label class="fld"><span>Язык кабинета и писем</span>{sel(["Русский", "English"], "Язык")}</label>
<label class="fld"><span>Часовой пояс</span>{sel(["Москва, UTC+3", "Екатеринбург, UTC+5", "Новосибирск, UTC+7", "Владивосток, UTC+10"], "Часовой пояс")}<small>В нем приходят уведомления и строятся отчеты</small></label>
<label class="fld"><span>Формат даты</span>{sel(["16.12.2026", "2026-12-16"], "Формат даты")}</label>
<label class="fld"><span>Начало недели</span>{sel(["Понедельник", "Воскресенье"], "Начало недели")}</label>
<label class="fld"><span>Формат чисел</span>{sel(["1 234,56", "1.234,56", "1,234.56"], "Формат чисел")}</label></div>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    mail = f'''<div class="card"><ul class="slist">
{setrow("Отчет о доступности", "1-го числа: SLA, инциденты, медленные страницы", sw("Отчет о доступности", True))}
{setrow("Недельный отчет", "по понедельникам: доступность и инциденты за неделю, с тарифа «Штурман»", sw("Недельный отчет на почту", True))}
{setrow("Сроки SSL и доменов", "за 30, 14, 7 и 1 день до окончания", sw("Письма о сроках", True))}
{setrow("Счета и оплата", "чеки, напоминание за 3 дня до списания", '<span class="pill">Всегда</span>')}
{setrow("Новое в продукте", "раз в месяц, без рекламы партнеров", sw("Новости продукта"))}
{setrow("Советы по настройке", "первые две недели после регистрации", sw("Советы по настройке"))}</ul></div>'''
    dele = f'''<div class="grid g2"><div class="card"><div class="card__h"><h2>Выгрузить данные</h2></div><p class="card__p">Мониторы, история проверок, инциденты и отчеты одним архивом JSON и CSV. Ссылка придет на почту.</p><div class="card__f">{btn("Запросить архив", "btn--sec btn--sm", "download", 'data-load="Архив готовится, ссылка придет на anna@example.ru"')}</div></div>
<div class="card card--bad"><div class="card__h"><h2>Удалить аккаунт</h2></div><div class="bn bn--warn" id="del-grace" hidden>{ico("alert-triangle")}<div class="bn__t"><b>Аккаунт будет удален 15.01.2027, через 30 дней</b>До этой даты удаление можно отменить здесь или по ссылке из письма.</div><div class="bn__a">{btn("Отменить удаление", "btn--sec btn--sm", "", 'data-grace-x data-toast="Удаление отменено, аккаунт остается"')}</div></div><p class="card__p">Проверки остановятся сразу, данные удалятся через 30 дней. Все это время удаление можно отменить на этой вкладке. Оплаченный период не возвращается, остаток можно перенести на коллегу через поддержку.</p><div class="card__f">{btn("Удалить аккаунт", "btn--danger btn--sm", "trash-2", 'data-confirm="acct"')}</div></div></div>'''
    sec += f'''<div class="sec">{tcard("Журнал входов", ["Когда", "Устройство", "IP", "Итог"], [("16.12, 09:02", "Chrome, Windows", '<span class="mono">94.25.••.18</span>', pl("Вход", "up")), ("15.12, 22:41", "Chrome, macOS", '<span class="mono">176.59.••.40</span>', pl("Новое устройство", "wr")), ("15.12, 22:10", "Safari, iPhone", '<span class="mono">94.25.••.18</span>', pl("Вход", "up")), ("15.12, 03:41", "Firefox, Linux", '<span class="mono">45.140.••.7</span>', pl("Неверный пароль", "dn"))], note="Входы за 30 дней. О входе с нового устройства пишем на почту.")}</div>'''
    nt = f'''<form class="card" data-demo-save><div class="grid g2 fgrid">{fld("Минимальная важность " + qi("Важность", "Ниже этого уровня уведомления не приходят, но видны в ленте сигналов."), sel(["Информация", "Предупреждение", "Критично"], "Минимальная важность", 1))}{fld("Часовой пояс уведомлений", sel(["Москва, UTC+3", "Екатеринбург, UTC+5"], "Часовой пояс уведомлений"))}</div>
<ul class="slist">{setrow("Тихие часы", "23:00–08:00, критичные приходят всегда", go("alerts", "Настроить", "btn btn--sec btn--sm"))}{setrow("Недельный отчет", "по понедельникам, с тарифа «Штурман»", sw("Недельный отчет", True))}{setrow("Месячный отчет", "1-го числа, с тарифа «Капитан»", sw("Месячный отчет"))}</ul>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    brand = f'''<form class="card" data-demo-save data-min="business" data-why="Брендинг отчетов"><div class="bn bn--info">{ico("lock")}<div class="bn__t"><b>Отчеты со своим логотипом — на «Капитане»</b>Для агентств: клиент видит ваш бренд, а не наш.</div><div class="bn__a">{lock("business")}</div></div>
<div class="grid g2 fgrid">{fld("Название компании", inp("Агентство «Север»"))}{fld("Подпись внизу отчета", '<textarea class="inp" rows="2">Отчет подготовлен агентством «Север», support@sever.example</textarea>')}{cpick("rep-acc", "Цвет акцента", "#1565c0", "Отчет о доступности · ноябрь", "Открыть отчет")}<div class="fld--wide">{up("rep-logo", "Логотип в шапке отчета", "PNG или SVG до 200 КБ, лучше на прозрачном фоне", "png,svg", "PNG или SVG", 200)}</div></div>
<div class="card__f">{btn("Пример отчета", "btn--sec btn--sm", "file-text", demo_t("откроется PDF с вашим логотипом"))}<button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    return [('prof', 'Профиль', prof), ('sec', 'Безопасность', sec), ('nt', 'Уведомления', nt), ('brand', 'Брендинг отчетов', brand), ('lang', 'Язык и время', lang), ('mail', 'Рассылки', mail), ('del', 'Удаление', dele)]

def v_monitors():
    trows = [(tag_chip(t), ('<span class="pill">Все сайты</span>' if sc == 'Все сайты' else f'<span class="mono">{sc}</span>'), str(sum(1 for v in MON_TAGS.values() if t in v)),
              {'критично': 'Звонок дежурному ' + new(), 'ночь': 'Только почта, без звонков', 'магазин': 'Telegram команды магазина', 'оплата': 'Telegram и SMS ' + new()}[t],
              btn("Изменить", "btn--ghost btn--sm", "", f'data-sheet="tagedit" data-sheet-set="{tag_preset(t, c, sc)}"')
              + f'<button type="button" class="ibtn" aria-label="Удалить тег «{t}»" data-tip="Удалить тег" data-confirm="tagdel" data-cf-name="{t}">{ico("trash-2")}</button>') for t, c, sc in TAGS]
    tags_card = f'''<div class="card card--tbl sec" id="tags-card" tabindex="-1"><div class="card__h"><h2>Теги</h2>{btn("Создать тег", "btn--sec btn--sm", "plus", 'data-sheet="tag"')}</div>
<p class="note pad">Тег — ярлык для мониторов. <b>Общий тег</b> доступен для мониторов любого сайта проекта: «критично», «ночь». <b>Тег сайта</b> виден только у мониторов этого сайта, так у каждого сайта свой набор. По тегу фильтруют список, направляют уведомления в нужный канал и собирают отчеты.</p>
{tbl(["Тег", "Где действует", "Мониторов", "Куда уведомлять", ""], trows, (2,))}</div>'''
    filt = ''.join(f'<button type="button" data-f="{f}" aria-pressed="{str(i == 0).lower()}">{t}</button>' for i, (f, t) in enumerate(
        [('', f'Все {k("mon", "10")}'), ('dn', 'Не работают 1'), ('wr', 'Внимание 2'), ('pz', 'На паузе 1')]))
    pages = ''.join(f'<button type="button" class="pgr__n"{PG_CUR if n == 1 else ""} data-toast="Демо: страница {n} списка">{n}</button>' for n in (1, 2, 3))
    pager = (f'<nav class="pgr" data-mpager aria-label="Страницы списка мониторов" hidden><p class="pgr__t">Показаны 1–10 из {k("mon", "318")}</p><div class="pgr__b">'
             f'<button type="button" class="pgr__n" disabled aria-label="Предыдущая страница">{ico("chevron-left")}</button>{pages}<span class="pgr__gap" aria-hidden="true">…</span>'
             f'<button type="button" class="pgr__n" data-toast="Демо: последняя страница списка">{k("pages", "32")}</button>'
             f'<button type="button" class="pgr__n" aria-label="Следующая страница" data-toast="Демо: страница 2 списка">{ico("chevron-right")}</button></div></nav>')
    return f'''{ph('Мониторы', f'Занято {k("monOf", "8 из 10")} мониторов по тарифу «{k("plan", "Разведчик")}». Проверка раз в {k("intv", "5 минут")}.',
                btn("Импорт CSV", "btn--sec", "upload", 'data-sheet="import"') + btn("Добавить монитор", "btn--primary", "plus", 'data-go="add"'))}
<div class="bn bn--warn" data-show="free">{ico("alert-triangle")}<div class="bn__t"><b>Осталось 2 монитора из 10</b>На «Пионере» 75 мониторов и проверка раз в 3 минуты, на «Штурмане» 150 и раз в минуту.</div><div class="bn__a">{go("billing", "Сравнить тарифы", "btn btn--sec btn--sm")}</div></div>
<div class="tb"><label class="selall"><input class="chk" type="checkbox" data-sel-master aria-label="Выбрать все мониторы в списке"><span aria-hidden="true">Все</span></label><label class="inp inp--s grow">{ico("search")}<span class="sr-only">Найти монитор</span><input type="search" placeholder="Адрес, название или тег" data-filter></label>
  <div class="seg" role="group" aria-label="Фильтр по состоянию" data-st-filter>{filt}</div>
  {sel(["Все типы", "HTTP", "API", "SSL", "Домен", "DNS", "Ping", "Порт", "Cron"], "Тип монитора")}<select class="sel" aria-label="Тег" data-tag-filter><option value="" selected>Все теги</option><optgroup label="Общие, для всех сайтов"><option>критично</option><option>ночь</option></optgroup><optgroup label="Сайт shop-romashka.ru"><option>магазин</option><option>оплата</option></optgroup></select>{btn("Теги", "btn--sec", "tag", 'data-focus="tags-card"')}
  <div class="seg" role="group" aria-label="Вид списка" data-mview><button type="button" data-m="groups" aria-pressed="true">Группы</button><button type="button" data-m="list" aria-pressed="false">Список</button></div></div>
<div class="bulk" data-bulk hidden><b><span data-bulk-n>0</span> выбрано</b><button type="button" class="lnk" data-sel-none>Снять выбор</button>{btn("Проверить сейчас", "btn--sec btn--sm", "refresh-cw")}{btn("Пауза", "btn--sec btn--sm", "pause")}{btn("Плановые работы", "btn--sec btn--sm", "calendar")}{btn("Каналы уведомлений", "btn--sec btn--sm", "bell")}{btn("Назначить тег", "btn--sec btn--sm", "tag", 'data-sheet="tagset"')}{btn("Удалить", "btn--danger btn--sm", "x", 'data-confirm="bulk"')}</div>
{hint("mon-bulk", "Несколько мониторов сразу.", "Отметьте строки, чтобы поставить на паузу, включить плановые работы или сменить каналы. Shift+клик отмечает подряд. Меню «…» в строке — действия с одним монитором.")}
<div class="mrs">{mr_head()}{groups_html()}</div>
{pager}
{tags_card}
<p class="note">В примере показаны первые 10 мониторов. Группа показывает худшее состояние своих мониторов. Порядок групп меняется перетаскиванием, свернутые группы запоминаются. Плановые работы и статус-страницу можно включить на всю группу.</p>'''


def v_monitor():
    xs = list(range(0, 25))
    msk = [410, 405, 420, 415, 398, 402, 430, 440, 420, 410, 415, 470, 900, 1300, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    fra = [520, 515, 530, 525, 510, 512, 540, 545, 530, 520, 525, 580, 1100, 1500, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    nyc = [610, 600, 620, 615, 605, 600, 630, 640, 625, 612, 618, 650, 1250, 1600, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]

    def line(vals, cls):
        pts = ' '.join(f'{40 + i * 26:.0f},{160 - min(v, 1600) * 0.09:.0f}' for i, v in enumerate(vals) if v)
        return f'<polyline class="ln {cls}" points="{pts}"/>'
    grid = ''.join(f'<line class="gl" x1="40" x2="664" y1="{160 - v * 0.09:.0f}" y2="{160 - v * 0.09:.0f}"/><text class="ax" x="0" y="{164 - v * 0.09:.0f}">{"0" if not v else (str(v) + " мс" if v < 1000 else (str(v // 1000) if v % 1000 == 0 else f"{v / 1000:.1f}".replace(".", ",")) + " с")}</text>' for v in (0, 500, 1000, 1500))
    times = ''.join(f'<text class="ax" x="{40 + i * 26 - 12}" y="178">{t}</text>' for i, t in [(0, '13:00'), (6, '13:30'), (12, '14:00'), (18, '14:30'), (24, '15:00')])
    chart = (f'<svg viewBox="0 0 680 182" role="img" aria-labelledby="ch-t"><title id="ch-t">Время ответа api.shop-romashka.ru за 2 часа: около 0,4–0,6 с, рост до 1,6 с в 13:52, с 14:02 сервер не отвечает</title>'
             f'{grid}<rect class="inc" x="404" y="0" width="260" height="160"/>{line(msk, "ln--a")}<g data-min-svg="pro">{line(fra, "ln--b")}{line(nyc, "ln--c")}</g>{times}</svg>')
    return f'''{ph('api.shop-romashka.ru', '', btn("Проверить сейчас", "btn--sec", "refresh-cw", 'data-load="Проверено из Москвы: 502 Bad Gateway за 0,2 с"') + btn("Пауза", "btn--sec", "pause", 'data-undo="api.shop-romashka.ru на паузе"') + btn("Копировать", "btn--sec", "copy", 'data-confirm="clone" data-cf-name="api.shop-romashka.ru"') + btn("Изменить", "btn--sec", "pencil", 'data-tab="tb-mon-set"'), crumb=go("monitors", "Мониторы", "") + " / Магазин")}
<div class="mh"><div class="mh__t"><span class="dot dot--dn"></span><div><p class="st dn-t" style="font-size:1rem">Не отвечает 12 минут</p><p class="mh__m">502 Bad Gateway · {term("подтверждено из 2 точек", "Сбой засчитывается, когда его видит вторая точка проверки. Так сбой сети у одной точки не будит вас ночью.")} · API-монитор, POST /v2/cart, проверка раз в {k("intv", "5 минут")}</p></div></div>
  <div class="bn__a">{go("incidents", "Открыть инцидент", "btn btn--primary btn--sm")}{btn("Разобрать причину", "btn--sec btn--sm", "sparkles", 'data-go="incidents"')}</div></div>
{tabs_open("mon", "Разделы монитора", mon_tabs())}
<div class="grid g-main"><div class="stack">
  <div class="card"><div class="card__h"><h2>Время ответа</h2><div class="seg" role="group" aria-label="Период"><button type="button" aria-pressed="true">2 часа</button><button type="button" aria-pressed="false">24 часа</button><button type="button" aria-pressed="false">7 дней</button><button type="button" aria-pressed="false">30 дней</button></div></div>
    <div class="chart">{chart}</div>
    <div class="lg"><span><i class="a"></i>Москва</span><span data-show="trial pro business"><i class="b"></i>Германия</span><span data-show="trial pro business"><i class="c"></i>США</span><span><i style="background:var(--danger);height:8px;opacity:.5"></i>Инцидент</span></div>
    <p class="note" data-show="new free starter overdue">{ico("lock", "ico ico--sm")} До тарифа «Штурман» проверка идет только из Москвы. Со «Штурмана» — еще из Германии, США, Сингапура и Нидерландов, и сбой из одной страны считается частичным и не будит ночью.</p>
  </div>
  <div class="card"><div class="card__h"><h2>Доступность</h2><span class="mut">последние 30 дней</span></div>
    {ubar('o' * 22 + 'w' + 'o' * 6 + 'd', 'ubar ubar--lg')}
    <div class="grid g4" style="margin-top:16px;gap:8px">{''.join(f'<div><p class="kpi__l">{a}</p><p style="font-weight:700;margin-top:2px" class="num">{b}</p></div>' for a, b in [('24 часа', '99,17%'), ('7 дней', '99,88%'), ('30 дней', '99,71%'), ('90 дней', '99,9%')])}</div>
    <p class="note" data-show="new free overdue">История хранится {k("hist", 14)} дней. Данные за 90 дней — с тарифа «Штурман», за 2 года — на «Капитане».</p></div>
</div><div class="stack">
  <div class="card"><div class="card__h"><h2>Последняя удачная проверка {qi("Фазы ответа", "DNS — поиск адреса, соединение — TCP, TLS — шифрование, ответ сервера — работа приложения до первого байта.")}</h2></div>
    <p class="card__p">14:01, Москва, 1,3 с. Из чего сложилось время:</p>
    <div class="phase" role="img" aria-label="DNS 40 мс, соединение 60 мс, TLS 110 мс, ответ сервера 1090 мс"><i class="p1" style="width:3%"></i><i class="p2" style="width:5%"></i><i class="p3" style="width:8%"></i><i class="p4" style="width:84%"></i></div>
    <dl class="dl"><dt>DNS</dt><dd>40 мс</dd><dt>Соединение</dt><dd>60 мс</dd><dt>TLS</dt><dd>110 мс</dd><dt>Ответ сервера</dt><dd class="wr-t">1 090 мс</dd></dl>
    <p class="note">Медленный ответ сервера, а не сеть: растет время работы приложения.</p></div>
  <div class="card"><div class="card__h"><h2>Связанные проверки</h2></div>
    <dl class="dl"><dt>SSL</dt><dd class="wr-t">23 дня</dd><dt>Домен</dt><dd>до 01.03.2027</dd><dt>DNS</dt><dd>без изменений</dd><dt>Уведомления</dt><dd>Telegram, почта</dd><dt>Статус-страница</dt><dd>компонент «API»</dd><dt>Теги</dt><dd>{" ".join(tag_chip(t) for t in MON_TAGS[1])}</dd></dl></div>
  <div class="card"><div class="card__h"><h2>Бейдж для сайта</h2></div><p class="card__p">Покажите доступность на сайте или в README.</p>
    <div class="badge-r"><span class="pill pill--up"><span class="dot dot--up"></span>uptime 99,71%</span>{btn("Скопировать код", "btn--sec btn--sm", "copy", 'data-toast="Код бейджа скопирован"')}</div></div>
</div></div>{tabs_close("mon", mon_tabs())}'''


def v_add():
    types = [('HTTP(S)', 'Сайт или страница отвечает и содержит нужный текст', 'globe', ''), ('SSL', 'Срок и цепочка сертификата', 'lock', ''),
             ('Домен', 'Срок регистрации по WHOIS/RDAP', 'calendar', ''), ('DNS-изменения', 'Записи A, MX, NS, TXT не изменились', 'route', ''),
             ('API', 'Метод, заголовки, тело и проверка ответа', 'braces', ''), ('Ping', 'Сервер отвечает на ICMP', 'activity', ''),
             ('Порт TCP', 'Почта, база, SSH', 'plug', ''), ('UDP', 'DNS-сервер, игровые и VoIP-сервисы', 'signal', 'starter'),
             ('Cron-задача', 'Ваше задание присылает сигнал по расписанию', 'clock', ''), ('DNS', 'Ответ DNS-сервера', 'server', '')]
    tiles = ''.join(f'<label class="opt"{f" data-min={chr(34)}{m}{chr(34)}" if m else ""}><input type="radio" name="t"{" checked" if i == 0 else ""}><span><b>{ico(ic, "ico ico--sm")} {t}</b><span>{d}</span></span>{lock(m, text="на любом платном тарифе" if t == "UDP" else "") if m else ""}</label>' for i, (t, d, ic, m) in enumerate(types))
    iv = [('5 минут', ''), ('3 минуты', 'starter'), ('1 минута', 'pro')]
    ivs = ''.join(f'<button type="button" aria-pressed="{str(i == 0).lower()}"{f" data-min={chr(34)}{m}{chr(34)}" if m else ""}>{t}{" " + ico("lock", "ico ico--sm lock-b") if m else ""}</button>' for i, (t, m) in enumerate(iv))
    checks = ['Сайт shop-romashka.ru — HTTP', 'Страница /checkout — HTTP, текст «Оформить заказ»', 'SSL-сертификат', 'Срок домена', 'Изменения DNS', 'Почта mail.shop-romashka.ru:587 — порт']
    return f'''{ph('Добавить монитор', 'Введите адрес: мы определим, что можно проверять, и предложим набор. Его можно поправить перед созданием.')}
<div class="grid g-main" data-addf><div class="stack">
  <div class="card"><div class="fld"><label for="add-url">Адрес сайта или страницы</label>
    <div class="inp-w"><input class="inp" id="add-url" value="shop-romashka.ru" inputmode="url" autocomplete="url" aria-describedby="add-url-h add-url-e" data-url></div>
    <small id="add-url-h">Можно без https://. Для страницы укажите путь: shop-romashka.ru/checkout</small>
    <p class="fld__err" id="add-url-e" hidden>{ico("alert-triangle", "ico ico--sm")}<span></span></p></div>
    <div class="bn bn--ai" style="margin:16px 0 0">{ico("sparkles")}<div class="bn__t"><b>Нашли на shop-romashka.ru {new()}</b>Сайт, SSL до 08.01.2027, домен до 01.03.2027, почта на mail.shop-romashka.ru, страницы /cart и /checkout.</div></div>
    <fieldset class="pick"><legend>Что проверять</legend>{''.join(f'<label class="pick__i"><input type="checkbox" checked data-pick> {t}</label>' for t in checks)}</fieldset>
  </div>
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Или выберите тип вручную</h2><div class="grid g2" role="radiogroup" aria-label="Тип монитора">{tiles}</div></div>
</div><div class="stack">
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Как часто проверять {qi("Интервал", "Чем чаще проверка, тем быстрее вы узнаете о сбое. Тревога — после 3 неудач подряд, то есть через 3 интервала.")}</h2><div class="seg" role="group" aria-label="Интервал">{ivs}</div>
    <p class="note">Тревога после 3 неудачных проверок подряд, подтверждение из второй точки — с тарифа «Штурман».</p></div>
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Откуда</h2>
    <label class="opt"><input type="checkbox" checked disabled><span><b>Москва</b><span>на всех тарифах</span></span></label>
    <label class="opt" data-min="pro" style="margin-top:8px"><input type="checkbox"><span><b>Германия, США, Сингапур и Нидерланды</b><span>сбой из одной страны — частичный</span></span>{lock("pro", "span")}</label></div>
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Куда сообщать</h2>
    <ul class="grid chs1" style="gap:8px"><li class="ch"><span class="ch__ic">{ico("mail")}</span><span class="ch__t"><b>Почта</b><span>anna@example.ru</span></span><span class="pill pill--up">Включено</span></li>
    <li class="ch"><span class="ch__ic">{build.logo("telegram", 20)}</span><span class="ch__t"><b>Telegram</b><span>придет тестовое сообщение</span></span>{btn("Подключить", "btn--sec btn--sm", "", 'data-load="Telegram подключен, тестовое сообщение отправлено"')}</li></ul></div>
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Тег и группа</h2><div class="seg"><button type="button" aria-pressed="true">Магазин</button><button type="button" aria-pressed="false">Блог</button><button type="button" aria-pressed="false">+ Новая</button></div></div>
</div>
<div class="actbar"><p class="actbar__t" aria-live="polite"><b data-pick-n>6 проверок</b> · займет <span data-pick-n2>6</span> из <span data-k="monL">10</span> мониторов</p>
  {go("monitors", "Отмена", "btn btn--ghost")}<button type="button" class="btn btn--primary" data-create>Создать <span data-pick-n3>6 мониторов</span></button></div></div>'''


def inc_tabs():
    rows = [('<b>API корзины не отвечает</b><br><span class="mut">api.shop-romashka.ru · HTTP</span>', pl('Разбираюсь', 'dn'), pl('Критично', 'dn'), '16.12, 14:02', '12 мин', '2 из 3'),
            ('<b>Блог медленный</b><br><span class="mut">romashka-blog.ru · HTTP</span>', pl('Решен', 'up'), pl('Предупреждение', 'wr'), '11.12, 18:40', '7 мин', '3 из 3'),
            ('<b>Сайт недоступен</b><br><span class="mut">shop-romashka.ru · HTTP</span>', pl('Решен', 'up'), pl('Критично', 'dn'), '03.12, 02:14', '2 мин', '3 из 3'),
            ('<b>TLS: нет промежуточного сертификата</b><br><span class="mut">shop-romashka.ru · SSL</span>', pl('Решен', 'up'), pl('Критично', 'dn'), '21.11, 19:40', '3 мин', '1 из 3')]
    lst = f'''<div class="grid g3">{kp("Открыто сейчас", "1", "API корзины, 12 мин", "dn-t")}{kp("Решено за 30 дней", "3", "медиана 3 мин до решения")}{kp("Общий простой за 30 дней", "24 мин", "99,94% доступности")}</div>
<div class="tb sec">{sel(["Любой статус", "Открытые", "Решенные"], "Статус")}{sel(["Все мониторы", "api.shop-romashka.ru", "shop-romashka.ru", "romashka-blog.ru"], "Монитор")}{sel(["30 дней", "7 дней", "90 дней"], "Период")}{btn("CSV", "btn--sec btn--sm", "download", 'data-min="starter" data-why="Выгрузка инцидентов"')}</div>
{tcard("Инциденты", ["Инцидент", "Статус", "Важность", "Начало", "Длительность", "Точек видели"], rows, r=(4,))}'''
    return [('cur', 'Текущий: API корзины', ''), ('all', 'Все инциденты <span class="cnt">4</span>', lst)]


def v_incidents():
    tl = [
        ('14:02', 'dn', 'Первая неудачная проверка: 502 Bad Gateway', 'Москва, POST /v2/cart, ответ за 0,2 с'),
        ('14:03', 'dn', 'Подтверждено из Германии, открыт инцидент', 'Тревога после 3 неудач подряд'),
        ('14:03', '', 'Уведомления отправлены', 'Telegram: Анна. Почта: anna@example.ru, ops@example.ru'),
        ('14:04', 'ai', 'AI-разбор причины', ''),
        ('14:09', 'ok', 'Анна подтвердила: «Смотрю, упал бэкенд корзины»', 'Эскалация Борису отменена'),
        ('14:11', 'wr', 'Опубликовано на статус-странице: «Корзина работает с перебоями»', 'Подписчики получили письмо'),
    ]
    items = ''
    for t, c, h, s in tl:
        extra = ''
        if c == 'ai':
            extra = f'''<div class="ai-box"><b>Вероятная причина: не отвечает приложение за nginx</b>
<ul><li>502 отдает nginx за 0,2 с: сам сервер жив, не отвечает upstream</li><li>За 10 минут до сбоя время ответа выросло с 0,4 до 1,3 с, а DNS и TLS не менялись</li><li>Другие мониторы магазина работают: проблема в сервисе корзины, а не в сети</li></ul>
<p style="margin-top:8px"><b>Что проверить:</b> процессы PHP-FPM и лог ошибок приложения, последнюю выкладку.</p>
<div class="ai-src"><a href="?view=monitor" data-go="monitor">Проверка 14:02, заголовки</a><a href="?view=monitor" data-go="monitor">График времени ответа</a><a href="?view=prod&amp;p=history" data-go="prod" data-p="history">Проверки DNS и TLS</a></div>
<p class="note">Пример разбора. AI читает только данные проверок и ничего не меняет. Потрачен 1 разбор из <span data-k="aiL">25</span>.</p></div>'''
        items += f'<li><span class="tl__tm">{t}</span><div class="tl__b {c}"><b>{h}</b>{f"<small>{s}</small>" if s else ""}{extra}</div></li>'
    return f'''{ph('API корзины не отвечает', 'Инцидент открыт 12 минут назад · api.shop-romashka.ru · ' + term('подтвержден Анной', 'Подтверждение говорит команде «я разбираюсь» и останавливает эскалацию: дежурному не позвонят.'),
                btn("Комментарий", "btn--sec", "message-circle", 'data-focus="cm"') + btn("Эскалировать", "btn--sec", "users", 'data-min="pro" data-why="Эскалация по цепочке: Telegram, через 10 минут почта и звонок дежурному"') + btn("Закрыть", "btn--primary", "check"), crumb=go("incidents", "Инциденты", "") + " / открытые 1")}
{tabs_open("inc", "Инциденты", inc_tabs())}<div class="istat"><span class="mut">Статус для команды и статус-страницы:</span><div class="seg" role="group" aria-label="Статус инцидента">{''.join(f'<button type="button" aria-pressed="{str(i == 1).lower()}">{t}</button>' for i, t in enumerate(["Принял", "Разбираюсь", "Причина ясна", "Наблюдаю"]))}</div></div>
<div class="grid g-main"><div class="card"><div class="card__h"><h2>Хронология</h2>{new()}</div><ol class="tl">{items}</ol>
  <form class="fld cm" data-demo-comment novalidate><label class="sr-only" for="cm">Комментарий к инциденту</label><textarea class="inp" id="cm" rows="2" aria-describedby="cm-e cm-k" placeholder="Комментарий для команды, появится в хронологии"></textarea><p class="fld__e" id="cm-e" aria-live="polite"><span></span></p><div class="cm__f"><button type="submit" class="btn btn--sec btn--sm">{ico("send")}Добавить в хронологию</button><span class="cm__k" id="cm-k"><kbd>Ctrl</kbd> + <kbd>Enter</kbd> — отправить</span></div></form></div>
<div class="stack">
  <div class="card"><div class="card__h"><h2>Кто реагирует</h2>{new()}</div>
    <ul class="att"><li><span class="av">А</span><span class="att__t"><b>Анна</b><span>подтвердила в 14:09, в Telegram</span></span></li>
    <li data-show="pro business trial"><span class="av av--b">Б</span><span class="att__t"><b>Борис, дежурный</b><span>получил бы звонок в 14:13, если бы никто не подтвердил</span></span></li></ul>
    <p class="note" data-show="new free starter overdue">Подтверждение видно всей команде. Цепочка эскалации — с тарифа «Штурман».</p></div>
  <form class="card" data-demo-save="Демо: причина сохранена в инциденте"><div class="card__h"><h2>Корневая причина</h2></div><label class="sr-only" for="rc">Заметки о корневой причине</label><textarea class="inp" id="rc" rows="3" placeholder="Что сломалось и почему. Видно в разборе и отчете"></textarea><div class="card__f"><button type="submit" class="btn btn--sec btn--sm">Сохранить</button></div></form>
  <div class="card"><div class="card__h"><h2>Разбор после инцидента</h2></div><p class="card__p">Шаблон соберется из хронологии: что случилось, сколько длилось, кого задело, что сделали, что изменим.</p>
    <div class="card__f">{btn("Скопировать Markdown", "btn--sec btn--sm", "copy", 'data-toast="Шаблон разбора скопирован"')}{btn("Скачать .md", "btn--sec btn--sm", "download", demo_t("файл razbor-2026-12-16.md скачан"))}{btn("Статус-страница", "btn--sec btn--sm", "monitor", 'data-go="status"')}</div></div>
  <div class="card"><div class="card__h"><h2>Недавние инциденты</h2></div><dl class="dl"><dt>11.12, romashka-blog.ru</dt><dd>7 мин</dd><dt>03.12, shop-romashka.ru</dt><dd>2 мин</dd><dt>Среднее время до решения</dt><dd>18 мин</dd></dl></div>
</div></div>{tabs_close("inc", inc_tabs())}'''


CHANNELS = [('mail', 'Почта', 'anna@example.ru, ops@example.ru', 'on', '', ''), ('telegram', 'Telegram', '@anna_romashka, чат «Дежурные»', 'on', '', 'logo'),
            ('message-circle', 'MAX', 'Запасной канал, если Telegram недоступен', 'off', '', 'new'),
            ('slack', 'Slack', 'Не подключен', 'off', '', 'logo'), ('teams', 'Microsoft Teams', 'Не подключен', 'off', '', 'logo'),
            ('bitrix24', 'Битрикс24', 'Не подключен', 'off', '', 'logo'), ('pagerduty', 'PagerDuty', 'Не подключен', 'off', '', 'logo'),
            ('code', 'Вебхуки', 'POST на ваш адрес с подписью HMAC', 'off', 'pro', ''), ('discord', 'Discord', 'Не подключен', 'off', '', 'logo')]


def v_watch():
    rows = [('shop-romashka.ru', 'SSL, Let’s Encrypt', '08.01.2027', 23, 'wr'), ('romashka-blog.ru', 'SSL, Let’s Encrypt', '19.02.2027', 65, 'up'),
            ('shop-romashka.ru', 'Домен, RU-CENTER', '01.03.2027', 75, 'up'), ('romashka.ru', 'Домен, REG.RU', '13.01.2027', 28, 'wr'),
            ('api.shop-romashka.ru', 'SSL, GlobalSign', '01.10.2027', 289, 'up')]
    t = ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td class="num">{c}</td><td class="r num"><span class="st {ST[s][1]}"><span class="dot {ST[s][0]}"></span>{d} дн.</span></td></tr>' for a, b, c, d, s in rows)
    w = [('shop-romashka.ru', 'Заголовки безопасности', 'Изменились 2 дня назад: пропал HSTS', 'wr'), ('shop-romashka.ru', 'SSL-конфигурация', 'Без изменений', 'up'),
         ('romashka-blog.ru', 'Cookie', 'Без изменений', 'up')]
    wt = ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td><span class="st {ST[s][1]}"><span class="dot {ST[s][0]}"></span>{c}</span></td><td class="r"><button type="button" class="ibtn" aria-label="Удалить наблюдение: {a}, {b}" data-toast="Наблюдение удалено">{ico("x")}</button></td></tr>' for a, b, c, s in w)
    return f'''{ph('Сроки и наблюдения', 'Все SSL и домены по дням до окончания, а также подписки «Следить за изменениями» со страниц инструментов.')}
<div class="grid g2"><div class="kpi"><p class="kpi__l">Истекает в ближайшие 30 дней</p><p class="kpi__v wr-t">2</p><p class="kpi__s">напомним за 30, 14, 7 и 1 день</p></div>
<div class="kpi"><p class="kpi__l">Наблюдения за проверками</p><p class="kpi__v"><span data-k="w">2</span> <span class="mut" style="font-size:1rem">из <span data-k="wL">3</span></span></p><p class="kpi__s">SSL, заголовки, cookie, CSP</p></div></div>
<section class="sec"><div class="sec__h"><h2>Сроки</h2>{btn("Выгрузить CSV", "btn--sec btn--sm", "download", 'data-min="starter" data-why="Выгрузка в CSV"')}</div>
<div class="tbl-w"><table class="tbl"><thead><tr><th>Адрес</th><th>Что</th><th>До</th><th class="r">Осталось</th></tr></thead><tbody>{t}</tbody></table></div></section>
<section class="sec"><div class="sec__h"><h2>Наблюдения за проверками {new()}</h2></div>
<div class="tbl-w"><table class="tbl"><thead><tr><th>Адрес</th><th>Проверка</th><th>Состояние</th><th class="r"><span class="sr-only">Действия</span></th></tr></thead><tbody>{wt}</tbody></table></div>
<p class="note">Раньше подписку можно было увидеть и удалить только на странице самого инструмента. Наблюдения за DNS: <span data-k="dns">0</span> на вашем тарифе.</p></section>'''


def v_reports():
    return f'''{ph('Отчеты и SLA', 'Доступность за период по выбранным мониторам: для себя, руководителя или клиента.', btn("Скачать PDF", "btn--sec", "download", 'data-min="starter" data-why="PDF-отчеты"') + btn("CSV", "btn--sec", "download", 'data-min="starter" data-why="Выгрузка в CSV"'))}
<div class="tb"><div class="seg" role="group" aria-label="Период"><button type="button" aria-pressed="false">7 дней</button><button type="button" aria-pressed="true">30 дней</button><button type="button" aria-pressed="false">Квартал</button><button type="button" aria-pressed="false">Год</button><button type="button" aria-pressed="false" data-period-own aria-controls="rep-own">Свой период</button></div>{new()}<span class="mut">Мониторы: группа «Магазин», 5</span></div>
<div class="tb rep-own" id="rep-own" data-period-box hidden><span class="dp"><label class="sr-only" for="rep-from">Начало периода</label><input class="inp mono" id="rep-from" aria-describedby="rep-own-e" data-dp inputmode="numeric" maxlength="10" placeholder="дд.мм.гггг" value="01.11.2026" autocomplete="off" spellcheck="false"><button type="button" class="dp__b" data-dp-open aria-haspopup="dialog" aria-expanded="false" aria-label="Выбрать начало периода в календаре">{ico("calendar", "ico ico--sm")}</button></span><span class="mut" aria-hidden="true">—</span><span class="dp"><label class="sr-only" for="rep-till">Конец периода</label><input class="inp mono" id="rep-till" aria-describedby="rep-own-e" data-dp data-dp-min="rep-from" inputmode="numeric" maxlength="10" placeholder="дд.мм.гггг" value="30.11.2026" autocomplete="off" spellcheck="false"><button type="button" class="dp__b" data-dp-open aria-haspopup="dialog" aria-expanded="false" aria-label="Выбрать конец периода в календаре">{ico("calendar", "ico ico--sm")}</button></span>{btn("Показать", "btn--sec btn--sm", "", demo_t("отчет за выбранные дни пересчитан") + " data-period-go")}<p class="fld__err rep-own__e" id="rep-own-e" data-period-err role="alert" hidden></p></div>
<div class="grid g4"><div class="kpi"><p class="kpi__l">Общая доступность</p><p class="kpi__v">99,82%</p><p class="kpi__s up-t">+0,05 к прошлому месяцу</p></div>
<div class="kpi"><p class="kpi__l">Простой</p><p class="kpi__v">1 ч 18 мин</p><p class="kpi__s">4 инцидента</p></div>
<div class="kpi"><p class="kpi__l">Время до подтверждения {qi("Время до подтверждения", "Сколько прошло от тревоги до нажатия «Подтвердить». Показывает, как быстро команда замечает сбой.")}</p><p class="kpi__v">4 мин</p><p class="kpi__s">медиана {new()}</p></div>
<div class="kpi"><p class="kpi__l">Время до решения {qi("Время до решения", "От начала сбоя до восстановления. Медиана по закрытым инцидентам периода.")}</p><p class="kpi__v">18 мин</p><p class="kpi__s dn-t">+6 мин к прошлому месяцу</p></div></div>
<section class="sec"><div class="sec__h"><h2>Рассылка отчетов</h2></div><ul class="grid g3">
  <li class="ch" data-min="business"><span class="ch__t"><b>Раз в месяц</b><span>1-го числа, руководителю</span></span>{lock("business")}<span class="pill pill--up unlock-only">Включено</span></li>
  <li class="ch" data-min="pro"><span class="ch__t"><b>Раз в неделю</b><span>по понедельникам, команде</span></span>{lock("pro")}<span class="pill pill--up unlock-only">Включено</span></li>
  <li class="ch" data-min="business"><span class="ch__t"><b>С вашим логотипом</b><span>для клиентов агентства</span></span>{lock("business")}<span class="pill pill--up unlock-only">Есть</span></li></ul>
<p class="note">Месячный отчет в продукте сейчас открывается с «Капитана», недельный — со «Штурмана» (флаги monthly_reports и weekly_reports).</p></section>'''


def v_ai():
    return f'''{ph('AI-помощник', 'Разбирает сбои и проверки по вашим данным. Только читает: все изменения возвращает черновиком.')}
<div class="grid g4"><div class="kpi"><p class="kpi__l">Разборы сегодня</p><p class="kpi__v"><span data-k="ai">4</span> <span class="mut" style="font-size:1rem">из <span data-k="aiL">25</span></span></p><p class="kpi__s">обновится в 00:00</p></div>
<div class="kpi"><p class="kpi__l">Разобрано сбоев за месяц</p><p class="kpi__v">6</p><p class="kpi__s">причина найдена в 5</p></div>
<div class="kpi"><p class="kpi__l">Рекомендаций выполнено</p><p class="kpi__v">9 из 14</p><p class="kpi__s">{go("overview", "Что сделать сейчас")}</p></div>
<div class="kpi"><p class="kpi__l">ТЗ для разработчика</p><p class="kpi__v">3</p><p class="kpi__s">по проверкам SSL и заголовков</p></div></div>
<div class="bn bn--info sec" data-show="trial">{ico("lock")}<div class="bn__t"><b>AI-разбор результатов инструментов не входит в пробный период</b>Он откроется после первой оплаты. Разбор сбоев и рекомендации работают уже сейчас.</div></div>
<div class="grid g-main sec"><div class="card"><div class="card__h"><h2>Спросить по данным кабинета</h2>{new()}</div>
  <form class="first__f" style="margin-top:0" data-demo-ask><label class="sr-only" for="ask">Вопрос</label><input class="inp" id="ask" placeholder="Почему вчера тормозил блог?"><button class="btn btn--primary" type="submit">{ico("send", "ico ico--sm")}Спросить</button></form>
  <div class="ai-box"><b>Блог замедлился после 18:40 из всех точек</b><ul><li>DNS, соединение и TLS не изменились, вырос ответ сервера: 0,7 → 1,9 с</li><li>В это же время изменился заголовок Server: nginx/1.24 → nginx/1.26 — похоже на обновление сервера</li></ul>
  <div class="ai-src"><a href="?view=monitor" data-go="monitor">Проверки 14.12, 18:35–19:00</a><a href="?view=prod&amp;p=history" data-go="prod" data-p="history">Заголовки ответа</a></div><p class="note">Пример ответа. Каждый вывод ссылается на проверку, из которой он сделан.</p></div></div>
<div class="card"><div class="card__h"><h2>Где AI помогает</h2></div><ul class="att">
  <li><span class="att__ic att__ic--ai">{ico("alert-triangle")}</span><span class="att__t"><b>Разбор сбоя</b><span>в каждом инциденте, кнопкой или сам</span></span></li>
  <li><span class="att__ic att__ic--ai">{ico("list-checks")}</span><span class="att__t"><b>Что сделать сейчас</b><span>2–3 действия на главной кабинета</span></span></li>
  <li><span class="att__ic att__ic--ai">{ico("file-code")}</span><span class="att__t"><b>ТЗ на исправление</b><span>по результату проверки SSL, заголовков, скорости</span></span></li>
  <li><span class="att__ic att__ic--ai">{ico("monitor-check")}</span><span class="att__t"><b>Черновики мониторов</b><span>что еще стоит проверять на сайте</span></span></li></ul></div></div>'''


PLANS = [('Разведчик', '0 ₽', '10', '5 мин', '14 дн', '—', 'free'), ('Следопыт', '299 ₽', '30', '3 мин', '30 дн', '—', 'explorer'),
         ('Пионер', '490 ₽', '75', '3 мин', '60 дн', '1', 'starter'), ('Штурман', '1 490 ₽', '150', '1 мин', '90 дн', '5', 'pro'),
         ('Капитан', '3 990 ₽', '750', '1 мин', '2 года', '30', 'business')]


def v_billing():
    head = ''.join(f'<th data-plan-col="{s}">{n}</th>' for n, *_, s in PLANS)
    rows = ''
    for i, lab in enumerate(['Цена в месяц', 'Мониторы', 'Частота', 'История', 'Команда']):
        rows += f'<tr><td>{lab}</td>' + ''.join(f'<td data-plan-col="{p[-1]}" class="num">{p[i + 1]}</td>' for p in PLANS) + '</tr>'
    rows += '<tr><td>AI-разборы в сутки</td>' + ''.join(f'<td data-plan-col="{s}" class="num">{v}</td>' for s, v in [('free', 25), ('explorer', 75), ('starter', 150), ('pro', 500), ('business', 2000)]) + '</tr>'
    return f'''{ph('Тариф и оплата', f'Сейчас: «{k("plan", "Разведчик")}».')}
<div class="bn bn--warn" data-show="trial">{ico("clock")}<div class="bn__t"><b>Пробный «Штурман» закончится через 3 дня, 19 декабря</b>После этого останутся 10 мониторов, проверка раз в 5 минут и история 14 дней. Остальные мониторы встанут на паузу, данные сохранятся.</div><div class="bn__a">{btn("Оплатить «Штурман»", "btn--primary btn--sm")}</div></div>
<div class="bn bn--bad" data-show="overdue">{ico("credit-card")}<div class="bn__t"><b>Платеж 1 490 ₽ не прошел 12 декабря</b>Карта •• 4242 отклонена банком. Мы повторяли 3 дня, 15 декабря тариф перешел на «Разведчик».</div><div class="bn__a">{btn("Оплатить другой картой", "btn--primary btn--sm")}</div></div>
<div class="grid g-main"><div class="stack">
  <div class="card"><div class="card__h"><h2>Использование</h2></div><ul class="lim">
    <li><span class="lim__r">Мониторы<b>{k("monOf", "8 из 10")}</b></span><span class="meter" data-meter="mon"><i></i></span></li>
    <li><span class="lim__r">AI-разборы сегодня<b><span data-k="ai">4</span> из <span data-k="aiL">25</span></b></span><span class="meter" data-meter="ai"><i></i></span></li>
    <li><span class="lim__r">Наблюдения за проверками<b><span data-k="w">2</span> из <span data-k="wL">3</span></b></span><span class="meter" data-meter="w"><i></i></span></li>
    <li><span class="lim__r">Запросы API в сутки<b>до <span data-k="api">200</span></b></span></li></ul></div>
  <div class="card" style="padding:0"><div class="card__h" style="padding:16px 16px 0"><h2>Сравнить тарифы</h2><div class="card__a"><div class="seg" role="group" aria-label="Период оплаты"><button type="button" aria-pressed="true">Месяц</button><button type="button" aria-pressed="false">Год, −30%</button></div><a class="lnk" href="{SITE}/pricing">Все возможности</a></div></div>
    <div class="tbl-w" style="border:0;margin-top:8px"><table class="tbl tbl--plans"><thead><tr><th><span class="sr-only">Параметр</span></th>{head}</tr></thead><tbody>{rows}</tbody></table></div>
    <p class="note" style="padding:0 16px 16px">Цены и лимиты — из кода продукта на 15.12.2026, перед запуском сверить с таблицей тарифов. «Командующий» — по запросу.</p></div>
</div><div class="stack">
  <div class="card" data-show="new free"><div class="card__h"><h2>Попробуйте «Штурман» 14 дней</h2></div><p class="card__p">Проверка раз в минуту, вебхуки, недельные отчеты и до 5 коллег. Без привязки карты, после подтверждения почты.</p><div class="card__f">{btn("Включить пробный период", "btn--primary btn--sm")}</div></div>
  <div class="card" data-show="starter pro business"><div class="card__h"><h2>Следующий платеж</h2></div><dl class="dl"><dt>Сумма</dt><dd data-k="price">1 490 ₽</dd><dt>Дата</dt><dd>15 января 2027</dd><dt>Карта</dt><dd>•• 4242</dd><dt>Продление</dt><dd>автоматически</dd></dl>
    <p class="note">Напомним письмом и здесь за 3 дня до списания.</p><div class="card__f">{btn("Сменить карту", "btn--sec btn--sm")}{btn("Годовая оплата", "btn--sec btn--sm")}</div></div>
  <form class="card" data-demo-save="Демо: промокод применен"><div class="card__h"><h2>Промокод</h2></div><div class="first__f"><label class="sr-only" for="promo">Промокод</label><input class="inp mono" id="promo" placeholder="Например, SPRING30"><button class="btn btn--sec" type="submit">Применить</button></div></form>
  <div class="card" data-show="starter pro business overdue"><div class="card__h"><h2>Способ оплаты</h2></div><ul class="slist">{setrow("Карта •• 4242", "Robokassa, автопродление", btn("Сменить", "btn--sec btn--sm", "", demo_t("откроется страница Robokassa")))}{setrow("Счет для юрлица", "оплата по счету, закрывающие документы в ЭДО", btn("Реквизиты", "btn--sec btn--sm", "", 'data-sheet="req"'))}{setrow("Криптовалюта", "CryptoCloud, без автопродления", btn("Оплатить", "btn--ghost btn--sm", "", demo_t("откроется CryptoCloud")))}</ul></div>
  <div class="card card--flat" data-show="starter pro business"><p class="card__p">Отменить продление можно в любой момент: тариф доработает до конца оплаченного месяца.</p><p class="u-mt8">{go("cancel", "Отменить продление")}</p></div>
</div></div>
<div class="sec" data-show="starter pro business overdue">{tcard("История платежей", ["Дата", "Тариф", "Период", "Сумма", "Статус", ""], [("15.12.2026", "Штурман", "месяц", "1 490 ₽", pl("Оплачен", "up"), receipt("15.12.2026", "Штурман", "месяц", "1 490 ₽")), ("15.11.2026", "Штурман", "месяц", "1 490 ₽", pl("Оплачен", "up"), receipt("15.11.2026", "Штурман", "месяц", "1 490 ₽")), ("12.10.2026", "Штурман", "месяц", "1 490 ₽", pl("Отклонен банком", "dn"), ""), ("15.09.2026", "Пионер", "месяц", "490 ₽", pl("Оплачен", "up"), receipt("15.09.2026", "Пионер", "месяц", "490 ₽"))], r=(3,))}</div>'''


def v_settings():
    t = set_tabs()
    return ph('Настройки', 'Профиль, вход и безопасность, язык и время, письма.') + tabs_open('set', 'Разделы настроек', t) + t[0][2] + tabs_close('set', t)


def plan_matrix():
    head = ''.join(f'<th data-plan-col="{s_}" class="r">{n}</th>' for n, s_ in [('Разведчик', 'free'), ('Пионер', 'starter'), ('Штурман', 'pro'), ('Капитан', 'business')])
    rows = ''
    for g, _, items in SECTIONS[1:]:
        rows += f'<tr class="tbl__g"><th colspan="5" scope="colgroup">{g}</th></tr>'
        for key, ic, label, path, mark, av, was, st in items:
            href, data = sec_target(key)
            cells = ''.join(f'<td data-plan-col="{pc}" class="r">' + (f'{ico("check", "ico ico--sm")}<span class="sr-only">есть</span>' if v == 'есть' else
                            (f'<span class="mut">нет</span>' if v == '—' else (pl("доп.") if v == 'доп.' else f'<span class="num">{v}</span>'))) + '</td>'
                            for pc, v in zip(['free', 'starter', 'pro', 'business'], av))
            rows += f'<tr><th scope="row"><a class="lnk" href="{href}" {data}>{label}</a></th>{cells}</tr>'
    return (f'<div class="card card--tbl"><div class="card__h"><h2>Что на каком тарифе</h2>{go("billing", "Сменить тариф")}</div>'
            f'<div class="tbl-w"><table class="tbl tbl--plans tbl--mx"><thead><tr><th><span class="sr-only">Раздел</span></th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
            '<p class="note pad">Квоты 4 продуктов безопасности и SEO — из плановых флагов продукта (миграции 200–203), лимиты мониторов, AI, API и команды — из таблицы тарифов. «Следопыт» (299 ₽) — между «Разведчиком» и «Пионером». «Доп.» — дополнение с отдельной оплатой. Ваш тариф выделен.</p></div>')


def v_products():
    out = ''
    for g, _, items in SECTIONS[1:]:
        cards = ''
        for key, ic, label, path, mark, av, was, st in items:
            href, data = sec_target(key)
            d = PROD[key[2:]][4] if key.startswith('p:') else dict(VIEWS).get(key.split('#')[0], '')
            tag = (lock(mark, "span") if mark in RANK else '') + (pl('Дополнение') if mark == 'addon' else '') + (pl('Бета') if mark == 'beta' else '') + (pl('Было потеряно', 'wr') if st == 'lost' else '')
            mn = f' data-min="{mark}"' if mark in RANK else ''
            cards += f'<a class="prod" href="{href}" {data}{mn}><span class="prod__h">{ico(ic)}{e(label)}</span><p>{e(d) if key.startswith("p:") else e(SDESC.get(key, ""))}</p><span class="prod__f">{tag}</span></a>'
        out += f'<section class="sec"><div class="sec__h"><h2>{g}</h2><span class="mut num">{len(items)}</span></div><div class="grid g3">{cards}</div></section>'
    n = sum(len(x[2]) for x in SECTIONS)
    t = [('cat', 'По задачам', out), ('mx', 'Что на каком тарифе', plan_matrix())]
    return ph('Все разделы и тарифы', f'{n} разделов кабинета, сгруппированных по задачам. Недоступные на вашем тарифе видны с замком: по клику — что даст тариф выше.') + tabs_open('all', 'Все разделы', t) + out + tabs_close('all', t)


SDESC = {  # короткое описание разделов без своего продукта
    'overview': 'Главная кабинета: виджеты, которые вы выбрали сами.', 'monitors': 'Сайты, API, SSL, домены, порты, ping и cron: состояние и история.',
    'incidents': 'Сбои с хронологией, AI-разбором, подтверждением и разбором после.', 'watch': 'Все сроки SSL и доменов и наблюдения за проверками в одной таблице.',
    'reports': 'Доступность, простой и время до решения: SLA за месяц, PDF и CSV.', 'ai': 'Разбор сбоев и результатов проверок, черновики мониторов.',
    'alerts': 'Каналы, правила, тихие часы, повторы и эскалация.', 'alerts#ru': 'Какие события куда отправлять: по важности, группе и времени.',
    'inbox': 'Все события кабинета: сбои, сроки, оплата, команда, безопасность.', 'status': 'Публичная страница статуса, компоненты и сообщения о сбоях.',
    'status#badge': 'Значок доступности для сайта, README и писем.', 'api': 'Ключи с правами, лимиты запросов, примеры.', 'api#h': 'События в ваш сервис с подписью HMAC и повторами.',
    'api#m': 'Подключите кабинет к Claude, Cursor и другим AI-агентам.', 'logs': 'Каждая проверка и каждая доставка вебхука.', 'ips': 'Адреса проверок для белого списка файрвола.',
    'team': 'Коллеги, роли, приглашения и дежурства.', 'billing': 'Тариф, лимиты, оплата, счета и промокод.', 'settings#sec': 'Пароль, 2FA, passkey, активные сеансы и журнал входов.',
    'referral': 'Дни «Штурмана» за каждого приглашенного друга.', 'settings': 'Профиль, язык и время, рассылки, брендинг отчетов.',
}


def v_map():
    lab = {'lost': ('pill--wr', 'Было потеряно'), 'moved': ('', 'Собрано в одно место'), 'new': ('pill--new', 'Новое'), 'ok': ('pill--up', 'Как было')}
    rows, cnt = '', {'lost': 0, 'moved': 0, 'new': 0, 'ok': 0}
    for g, _, items in SECTIONS:
        for key, ic, label, path, mark, av, was, st in items:
            href, data = sec_target(key)
            cnt[st] += 1
            rows += f'<tr data-st="{st}"><td><a class="lnk" href="{href}" {data}><b>{label}</b></a><br><span class="mut mono">{path}</span></td><td class="mut">{was}</td><td>{g or "Вверху меню"}</td><td><span class="pill {lab[st][0]}">{lab[st][1]}</span></td></tr>'
    extra = [('Мастер нового сайта', '«Добавить монитор» вел на ?action=new, параметр не читается', 'Добавить: адрес → набор проверок', 'new'),
             ('Главная из виджетов', 'Набор карточек не менялся', 'Обзор → «Настроить обзор»', 'new'),
             ('Удержание при отмене', 'Отмена одной кнопкой без вариантов', 'Тариф и оплата → Отменить продление', 'new'),
             ('Сценарий уведомлений', 'Нигде не описано, что и когда придет', 'Уведомления → Что и когда придет', 'new')]
    rows += ''.join(f'<tr data-st="{st}"><td><b>{a}</b></td><td class="mut">{b}</td><td>{c}</td><td><span class="pill {lab[st][0]}">{lab[st][1]}</span></td></tr>' for a, b, c, st in extra)
    cnt['new'] += len(extra)
    kpis = f'<div class="grid g4">{kp("Разделов в меню", str(sum(len(x[2]) for x in SECTIONS)))}{kp("Было потеряно", str(cnt["lost"]), "теперь в меню", "wr-t")}{kp("Собрано в одно место", str(cnt["moved"]))}{kp("Новое", str(cnt["new"]))}</div>'
    return f'''{ph('Карта разделов', 'Для согласования: каждый раздел текущего кабинета, где он был и где он в концепте. Таблица строится из того же списка, что и боковое меню, поэтому не расходится с ним.')}
{kpis}<div class="sec"><div class="tbl-w"><table class="tbl"><thead><tr><th>Раздел и адрес в продукте</th><th>Как было</th><th>Группа в меню</th><th>Итог</th></tr></thead><tbody>{rows}</tbody></table></div></div>
<section class="sec grid g2"><div class="card"><div class="card__h"><h2>Шапка кабинета</h2></div><p class="card__p">Вместо маркетинговой шапки сайта: рабочее пространство, поиск и команды по Ctrl+K, «Добавить», уведомления, справка и аккаунт. Логотип ведет на сайт.</p></div>
<div class="card"><div class="card__h"><h2>Подвал кабинета</h2></div><p class="card__p">Одна строка: состояние самого enterno.io, документация, поддержка, что нового, IP мониторинга. Большой подвал с SEO-ссылками остается на сайте.</p></div></section>'''


def v_kit():
    def row(label, items):
        return f'<div class="kit"><p class="kit__l">{label}</p><div class="kit__r">{items}</div></div>'
    b = lambda cls, st, lab='Сохранить', extra='': f'<button type="button" class="btn {cls} {st}" {extra} data-toast="Образец из набора: так выглядит кнопка в этом состоянии">{lab}</button>'
    states = [('', 'обычная'), ('is-hover', 'наведение'), ('is-focus', 'фокус с клавиатуры'), ('is-active', 'нажатие'), ('is-loading', 'загрузка'), ('', 'недоступна')]
    def brow(cls, lab):
        return ''.join(f'<span class="kit__c">{b(cls, st, lab, "disabled" if n == "недоступна" else ("aria-busy=" + chr(34) + "true" + chr(34) if st == "is-loading" else ""))}<small>{n}</small></span>' for st, n in states)
    return f'''{ph('Элементы и состояния', 'Из чего собран кабинет: одна система кнопок, полей, меток и подсказок. Каждое состояние нарисовано, чтобы разработчик не придумывал его сам.')}
<section class="card">{row('Основная кнопка: одна на экран, главное действие', brow('btn--primary', 'Создать монитор'))}
{row('Второстепенная: остальные действия', brow('btn--sec', 'Проверить сейчас'))}
{row('Тихая и опасная', f'<span class="kit__c">{b("btn--ghost", "", "Отмена")}<small>тихая</small></span><span class="kit__c">{b("btn--danger", "", "Удалить")}<small>опасная, всегда с подтверждением</small></span><span class="kit__c">{b("btn--sec btn--sm", "", "Тест")}<small>малая, в строках и карточках</small></span><span class="kit__c"><button type="button" class="ibtn" aria-label="Действия" data-toast="Образец: кнопка-иконка открывает меню действий" data-tip="Иконка без подписи всегда с подсказкой">{ico("more-horizontal")}</button><small>иконка + подсказка</small></span>')}</section>
<section class="card sec"><div class="grid g2"><div>
{row('Поле: обычное, с подсказкой, с ошибкой, недоступное', f'<div class="kit__f"><label class="fld"><span>Адрес</span><input class="inp" placeholder="shop-romashka.ru"><small>Можно без https://</small></label><label class="fld"><span>Адрес</span><input class="inp" value="shop romashka" aria-invalid="true" aria-describedby="kit-e"><span class="fld__err" id="kit-e">{ico("alert-triangle", "ico ico--sm")}В адресе пробел. Пример: shop-romashka.ru</span></label><label class="fld"><span>Тариф</span><input class="inp" value="Штурман" disabled></label></div>')}
</div><div>
{row('Флажок, переключатель, выбор', f'<label class="kit__c"><input type="checkbox" checked> включено</label><label class="kit__c"><input type="checkbox"> выключено</label><label class="kit__c"><input type="checkbox" disabled> недоступно</label><label class="kit__c"><input type="radio" name="kr" checked> один</label><label class="kit__c"><input type="radio" name="kr"> из</label><span class="kit__c"><button type="button" class="sw" role="switch" aria-checked="true" aria-label="Пример переключателя"></button></span>')}
{row('Метки состояния: цвет + точка + слово, не только цвет', f'<span class="pill pill--up"><span class="dot dot--up"></span>Работает</span><span class="pill pill--wr"><span class="dot dot--wr"></span>Медленно</span><span class="pill pill--dn"><span class="dot dot--dn"></span>Не отвечает</span><span class="pill">На паузе</span>{new()}{lock("pro", "span")}')}
</div></div></section>
<section class="sec"><div class="sec__h"><h2>Подсказки: от легкой к заметной</h2></div><div class="grid g2">
<div class="card"><p class="kit__l">1. Подсказка у термина и иконки — по наведению, фокусу и касанию</p><p class="card__p" style="margin-top:8px">Доступность {qi("Доступность", "Доля успешных проверок. 99,9% за 30 дней — это 43 минуты простоя.")} и {term("частичный сбой", "Сайт не отвечает из одной страны, а из других работает. Ночью о нем не будим.")} в тексте.</p>
<p class="kit__l" style="margin-top:16px">2. Пояснение под полем — всегда видно, читается с полем</p><p class="kit__l" style="margin-top:16px">3. Совет по месту — закрывается и больше не появляется</p>{hint("kit-demo", "Совет.", "Появляется там, где помогает прямо сейчас, и не возвращается после закрытия.")}</div>
<div class="card"><p class="kit__l">4. Уведомление после действия, с отменой</p><div class="toast toast--demo is-on">{ico("circle-check")}<span>old.romashka.ru на паузе</span><button type="button" class="toast__a" data-toast="Образец: «Отменить» возвращает действие, пока уведомление на экране">Отменить</button></div>
<p class="kit__l" style="margin-top:16px">5. Окно тарифа — только по клику на замок, не всплывает само</p><p class="kit__l" style="margin-top:16px">6. Тур — один раз для нового аккаунта, повтор из меню «Справка»</p><div class="card__f">{btn("Показать тур", "btn--sec btn--sm", "compass", "data-tour-start")}{btn("Горячие клавиши", "btn--sec btn--sm", "keyboard", "data-keys")}</div></div></div></section>
<section class="sec"><div class="sec__h"><h2>Загрузка, пусто, ошибка</h2></div><div class="grid g3">
<div class="card" aria-busy="true" aria-label="Загрузка, пример"><span class="sk sk--h"></span><span class="sk"></span><span class="sk sk--s"></span><span class="sk"></span><p class="note">Скелет повторяет форму данных, без крутилки посреди экрана</p></div>
<div class="empty"><h3>{ico("search")} Ничего не нашлось</h3><p>По запросу «blgo» мониторов нет. Проверьте адрес или сбросьте фильтр.</p>{btn("Сбросить фильтр", "btn--sec btn--sm")}</div>
<div class="empty empty--bad"><h3>{ico("alert-triangle")} Не удалось загрузить график</h3><p>Сервер не ответил за 10 секунд. Данные проверок не потеряны.</p>{btn("Повторить", "btn--sec btn--sm", "refresh-cw", 'data-load="График загружен"')}</div></div></section>'''



# ── третий проход: общие кирпичи ──
def pl(text, cls=''):
    return f'<span class="pill{" pill--" + cls if cls else ""}">{text}</span>'


def stx(s, text):
    """Состояние с точкой: up / dn / wr / pz."""
    return f'<span class="st {ST[s][1]}"><span class="dot {ST[s][0]}"></span>{text}</span>'


def kp(label, value, sub='', vcls=''):
    s = f'<p class="kpi__s">{sub}</p>' if sub else ''
    return f'<div class="kpi"><p class="kpi__l">{label}</p><p class="kpi__v{" " + vcls if vcls else ""}">{value}</p>{s}</div>'


def card(title, body, right='', cls='', h='h2'):
    c = f'card {cls}'.strip()
    return f'<div class="{c}"><div class="card__h"><{h}>{title}</{h}>{right}</div>{body}</div>'


def tcard(title, head, rows, right='', r=(), note=''):
    n = f'<p class="note pad">{note}</p>' if note else ''
    return f'<div class="card card--tbl"><div class="card__h"><h2>{title}</h2>{right}</div>{tbl(head, rows, r)}{n}</div>'


def fld(label, ctl, small=''):
    sm = f'<small>{small}</small>' if small else ''
    return f'<label class="fld"><span>{label}</span>{ctl}{sm}</label>'


def inp(val='', ph='', typ='text', cls=''):
    v = f' value="{val}"' if val else ''
    p = f' placeholder="{ph}"' if ph else ''
    return f'<input class="inp{" " + cls if cls else ""}" type="{typ}"{v}{p}>'


# палитра акцента: у каждого цвета контраст с белым текстом не ниже 4,5:1 (проверено формулой WCAG)
PAL = [('Синий', '#1565c0'), ('Индиго', '#3949ab'), ('Фиолетовый', '#6a1b9a'), ('Малиновый', '#ad1457'), ('Красный', '#c62828'),
       ('Терракота', '#bf360c'), ('Коричневый', '#6d4c41'), ('Зеленый', '#2e7d32'), ('Бирюзовый', '#00796b'), ('Графит', '#37474f')]


def cpick(uid, label, cur, bar, act):
    """Выбор цвета акцента: образцы-радио, свой HEX и системная палитра, живое превью и строка контраста."""
    ops = ''.join(f'<label class="cpick__o"><input type="radio" name="{uid}-p" value="{h}"{" checked" if h == cur else ""}><span class="cpick__s pal-{j}" aria-hidden="true"></span><span class="cpick__n">{n}</span></label>' for j, (n, h) in enumerate(PAL))
    return (f'<fieldset class="cpick fld--wide" data-cpick><legend class="fld__l">{label}</legend><div class="cpick__g">{ops}</div>'
            f'<div class="cpick__own"><span class="cpick__ol" id="{uid}-ol">Свой</span><label class="cpick__nat"><span class="sr-only">Свой цвет на палитре</span><input type="color" value="{cur}" data-cpick-nat></label>'
            f'<label class="sr-only" for="{uid}-hex">Свой цвет, HEX</label><input class="inp mono cpick__hex" id="{uid}-hex" name="{uid}" value="{cur}" maxlength="7" autocomplete="off" spellcheck="false" aria-describedby="{uid}-ol {uid}-e" data-cpick-hex>'
            f'<p class="fld__err" id="{uid}-e" data-cpick-err hidden></p></div>'
            f'<div class="cpick__pv" aria-hidden="true"><span class="cpick__bar">{bar}</span><span class="cpick__btn">{act}</span></div>'
            f'<p class="cpick__c" data-cpick-c aria-live="polite"></p></fieldset>')


def up(uid, label, hint, ext, human, max_kb, kind='logo'):
    """Загрузчик картинки: зона перетаскивания, превью локально (URL.createObjectURL), в сеть ничего не уходит."""
    acc = ','.join('.' + x for x in ext.split(','))
    return (f'<div class="up up--{kind}" data-up="{kind}" data-ext="{ext}" data-max="{max_kb}" data-human="{human}">'
            f'<span class="fld__l" id="up-{uid}-l">{label}</span>'
            f'<div class="up__z" data-up-zone><span class="up__ic" aria-hidden="true">{ico("download", "ico")}</span>'
            f'<p class="up__t"><b>Перетащите файл сюда</b> или выберите на компьютере</p><p class="up__h" id="up-{uid}-h">{hint}</p>'
            f'<button type="button" class="btn btn--sec btn--sm" data-up-pick aria-describedby="up-{uid}-l up-{uid}-h">Выбрать файл</button>'
            f'<input type="file" class="sr-only" id="up-{uid}" accept="{acc}" tabindex="-1" aria-labelledby="up-{uid}-l"></div>'
            f'<div class="up__f" data-up-file hidden></div><p class="fld__err up__e" data-up-err role="alert" hidden></p></div>')


def chk(label, on=False, dis=False):
    return f'<label><input type="checkbox"{" checked" if on else ""}{" disabled" if dis else ""}> {label}</label>'


def code(txt, lang=''):
    return f'<pre class="code" tabindex="0" aria-label="Пример кода{", " + lang if lang else ""}"><code>{e(txt)}</code></pre>'


def tlx(items):
    """Хронология: (время, класс, заголовок, подпись)."""
    wide = any(len(t) > 5 for t, *_ in items)
    return f'<ul class="tl{" tl--wide" if wide else ""}">' + ''.join(f'<li><span class="tl__tm">{t}</span><div class="tl__b {c}"><b>{h}</b>{f"<small>{s}</small>" if s else ""}</div></li>' for t, c, h, s in items) + '</ul>'


def demo_t(text):
    return f'data-toast="Демо: {text}"'


def lnk_t(label, text):
    return f'<button type="button" class="lnk" {demo_t(text)}>{label}</button>'


def doc_btn(label, title, rows, foot='', aria=''):
    """Кнопка, открывающая окно с документом (чек, разбор прошлого инцидента): заголовок, строки «название=значение», сноска."""
    ar = f' aria-label="{e(aria)}"' if aria else ''
    return (f'<button type="button" class="lnk" data-doc="{e(";".join(k_ + "=" + v_ for k_, v_ in rows))}" data-doc-t="{e(title)}"'
            f' data-doc-f="{e(foot)}"{ar}>{label}</button>')


def receipt(date, plan, per, total):
    return doc_btn('Чек', f'Чек от {date}', [('Продавец', 'Enterno.io'), ('Услуга', f'Тариф «{plan}», {per}'), ('Сумма', total), ('Способ оплаты', 'карта •• 4242'),
                                              ('Дата и время', f'{date}, 10:02'), ('Отправлен', 'anna@example.ru')],
                   'Чек сформирован онлайн-кассой и отправлен на почту. Данные вымышленные.', f'Чек за {date}')


def postmortem(date, cause, dur, fix, nxt):
    return doc_btn('Разбор', f'Разбор инцидента {date}', [('Начало', date), ('Длительность', dur), ('Причина', cause), ('Что сделали', fix), ('Что изменить', nxt)],
                   'Разбор сохраняется в истории инцидентов и виден всей команде. Данные вымышленные.', f'Разбор инцидента {date}')


# ── продукты: свои экраны вместо заглушки ──
def p_heartbeat():
    rows = [('<b>Ночная выгрузка 1С</b><br><span class="mut">каждый день в 03:00</span>', '0 3 * * *', 'сегодня, 03:02', '15 мин', stx('up', 'Отчиталась')),
            ('<b>Бэкап базы магазина</b><br><span class="mut">каждые 6 часов</span>', '0 */6 * * *', '15.12, 12:00', '30 мин', stx('dn', 'Тишина 26 ч')),
            ('<b>Очистка корзин</b><br><span class="mut">каждый час</span>', '0 * * * *', '14:00', '10 мин', stx('up', 'Отчиталась')),
            ('<b>Отчет для бухгалтерии</b><br><span class="mut">по понедельникам</span>', '0 9 * * 1', '14.12, 09:01', '1 ч', stx('pz', 'На паузе'))]
    url = 'https://hb.enterno.io/p/7f3a9c'
    ex = [('crontab', 'Crontab', f'0 3 * * * /opt/1c/export.sh && curl -fsS -m 10 --retry 3 {url}'),
          ('bash', 'Bash', f'#!/bin/sh\nset -e\n/opt/backup/db.sh\ncurl -fsS -m 10 --retry 3 {url}'),
          ('php', 'PHP', f"// в конце задачи\nfile_get_contents('{url}');"),
          ('py', 'Python', f"import urllib.request\nurllib.request.urlopen('{url}', timeout=10)"),
          ('ci', 'Docker и CI', f'- name: Сигнал enterno\n  run: curl -fsS -m 10 {url}')]
    tabs = [(k_, t_, code(c_, t_)) for k_, t_, c_ in ex]
    how = (f'<ol class="steps"><li><b>Создайте задачу</b><span>Укажите расписание и допуск: сколько ждать сигнал после срока.</span></li>'
           f'<li><b>Добавьте вызов адреса в конец скрипта</b><span>Если скрипт упал раньше, сигнала не будет — это и есть тревога.</span></li>'
           f'<li><b>Проверьте</b><span>Запустите скрипт вручную: строка станет зеленой.</span></li></ol>')
    return f'''{ph('Cron-задачи', 'Задание по расписанию шлет сигнал на ваш адрес. Сигнал не пришел вовремя — приходит тревога.', btn("Новая задача", "btn--primary", "plus", 'data-sheet="cron"'), crumb=go("products", "Все продукты", ""))}
<div class="grid g3">{kp("Задач", "4", "3 активны, 1 на паузе")}{kp("Отчитываются вовремя", "2 из 3", "за последние сутки")}{kp("Молчит", "1", "Бэкап базы: тишина 26 ч", "dn-t")}</div>
<div class="sec">{tcard("Задачи", ["Задача", "Расписание", "Последний сигнал", "Допуск", "Состояние"], rows, btn("CSV", "btn--sec btn--sm", "download", demo_t("список задач скачан")))}</div>
<div class="grid g-main sec"><div class="card"><div class="card__h"><h2>Как подключить</h2><span class="mut">адрес задачи «Ночная выгрузка 1С»</span></div>
<div class="copyrow"><input class="inp mono grow" readonly value="{url}" aria-label="Адрес для сигнала">{btn("Скопировать", "btn--sec btn--sm", "copy", 'data-toast="Адрес скопирован"')}</div>
{tabs_open("hb", "Примеры вызова", tabs)}{tabs[0][2]}{tabs_close("hb", tabs)}</div>
{card("Три шага", how)}</div>'''


def p_synthetics():
    rows = [('<b>Оформление заказа</b><br><span class="mut">браузер, 6 шагов</span>', stx('dn', 'Упала на шаге 4'), '14:05, Москва', '15 мин', sw("Проверка «Оформление заказа»", True)),
            ('<b>Вход в личный кабинет</b><br><span class="mut">браузер, 3 шага</span>', stx('up', 'Прошла за 4,2 с'), '14:10, Москва', '15 мин', sw("Проверка «Вход»", True)),
            ('<b>API: статус заказа</b><br><span class="mut">GET /v2/orders/test</span>', stx('up', '200, $.status = ok'), '14:12, Германия', '1 мин', sw("Проверка «API статус заказа»", True)),
            ('<b>Поиск по каталогу</b><br><span class="mut">браузер, 2 шага</span>', stx('pz', 'Не проверялась'), '—', '1 ч', sw("Проверка «Поиск»"))]
    steps = [('ok', 'Открыть shop-romashka.ru', '0,9 с'), ('ok', 'Найти «ромашка 50 мл» и открыть товар', '1,4 с'), ('ok', 'Нажать «В корзину»', '0,6 с'),
             ('dn', 'Перейти в корзину: ждали кнопку «Оформить заказ», ее нет 10 с', 'таймаут'), ('pz', 'Заполнить контакты', 'не выполнялся'), ('pz', 'Дойти до оплаты', 'не выполнялся')]
    st = ''.join(f'<li class="is-{c}"><span class="steps__n" aria-hidden="true"></span><span><b>{t}</b><span>{d}</span></span></li>' for c, t, d in steps)
    run = f'''<div class="card card--bad"><div class="card__h"><h2>Прогон в 14:05: сценарий «Оформление заказа» упал</h2><div class="card__a">{btn("Повторить сейчас", "btn--sec btn--sm", "refresh-cw", 'data-load="Повторный прогон: снова шаг 4, кнопки нет"')}{btn("Принять", "btn--sec btn--sm", "check", demo_t("сбой принят, тревога не повторится до следующего прогона"))}</div></div>
<ol class="steps steps--run">{st}</ol><p class="note">На шаге 4 сохранены снимок экрана, HTML страницы и журнал консоли: «POST /v2/cart 502». Тот же сбой видит монитор API корзины.</p></div>'''
    env = tbl(["Окружение", "Переменные", "Секреты", "Где используется"], [('<b>Боевое</b>', 'BASE_URL, TEST_SKU', 'TEST_LOGIN, TEST_PASSWORD ••••', '3 проверки'), ('<b>Тестовый стенд</b>', 'BASE_URL', 'TEST_PASSWORD ••••', '1 проверка')])
    form = f'''<form class="card" data-demo-save="Демо: проверка создана, первый прогон через минуту"><div class="card__h"><h2>Новая проверка</h2></div>
<fieldset class="pick"><legend>Вид</legend><div class="pick__g"><label><input type="radio" name="sv" checked> API-запрос</label><label><input type="radio" name="sv"> Сценарий в браузере</label></div></fieldset>
<div class="grid g2 fgrid">{fld("Название", inp("API: статус заказа"))}{fld("Адрес", inp("https://api.shop-romashka.ru/v2/orders/test"))}
{fld("Метод", sel(["GET", "POST", "PUT", "DELETE"], "Метод"))}{fld("Ожидаемый код", inp("200"))}
{fld("Поле JSON " + qi("Поле JSON", "Путь до значения в ответе, например $.status. Проверка пройдет, если значение совпадет."), inp("$.status", cls="mono"))}{fld("Значение", inp("ok"))}
{fld("Как сочетать условия", sel(["Должны выполниться все", "Достаточно любого"], "Сочетание условий"))}{fld("Интервал", sel(["1 минута", "5 минут", "15 минут", "1 час", "1 день"], "Интервал", 1))}
{fld("Окружение", sel(["Боевое", "Тестовый стенд"], "Окружение"), "Подставит BASE_URL и секреты")}{fld("Текст в ответе", inp("", "Необязательно"))}</div>
<div class="card__f">{btn("Запустить один раз", "btn--sec btn--sm", "play", 'data-load="Прогон прошел: 200, $.status = ok, 0,3 с"')}<button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    t = [('list', 'Проверки', ''), ('run', 'Последний сбой', run), ('env', 'Окружения и секреты', f'<div class="card card--tbl"><div class="card__h"><h2>Окружения</h2>{btn("Новое окружение", "btn--sec btn--sm", "plus", 'data-sheet="env"')}</div>{env}<p class="note pad">Секреты хранятся зашифрованными и не показываются после сохранения. В отчетах и снимках экрана поля с секретами закрашены.</p></div>'), ('new', 'Новая проверка', form)]
    return f'''{ph('Синтетические проверки', 'Робот проходит ваш сайт как покупатель: вход, поиск, корзина. Ломается шаг — вы узнаете раньше клиентов.', btn("Новая проверка", "btn--primary", "plus", 'data-tab="tb-syn-new"'), crumb=go("products", "Все продукты", ""))}
<div class="grid g3">{kp("Падают", "1", "Оформление заказа, с 14:05", "dn-t")}{kp("Проходят", "2", "медиана 4,2 с")}{kp("Не проверялись", "1", "Поиск на паузе")}</div>
<div class="sec">{tabs_open("syn", "Разделы синтетики", t)}{tcard("Проверки", ["Проверка", "Последний вердикт", "Последний прогон", "Каждые", "Вкл."], rows)}{tabs_close("syn", t)}</div>'''


def p_signals():
    day = lambda d, items: f'<section class="sec"><h2 class="day">{d}</h2>{tlx(items)}</section>'
    today = [('14:05', 'dn', 'Синтетика «Оформление заказа» упала на шаге 4', 'shop-romashka.ru · кнопки «Оформить заказ» нет 10 с'),
             ('14:02', 'dn', 'api.shop-romashka.ru не отвечает: 502', 'Монитор API · открыт инцидент'),
             ('11:40', 'wr', 'Пропал заголовок HSTS', 'shop-romashka.ru · наблюдение за заголовками'),
             ('09:12', '', 'Новый сертификат в журнале CT: *.romashka.ru', 'Выпустил Let’s Encrypt · если это не вы, проверьте'),
             ('03:02', 'ok', 'Ночная выгрузка 1С отчиталась', 'Cron-задача, вовремя')]
    yday = [('18:40', 'wr', 'romashka-blog.ru стал медленнее: 0,8 → 2,1 с', 'Совпало с обновлением nginx/1.26'),
            ('12:00', 'dn', 'Бэкап базы магазина не прислал сигнал', 'Cron-задача молчит с 12:00'),
            ('10:15', '', 'Изменилась запись MX у romashka.ru', 'mx1.mail.ru → mx.yandex.net · DNS-изменения')]
    f = ''.join(f'<button type="button" aria-pressed="{str(i == 0).lower()}">{t}</button>' for i, t in enumerate(['Все 8', 'Сбои 3', 'Изменения 3', 'Сроки и сертификаты 1']))
    return f'''{ph('Лента сигналов', 'Все, что произошло с сайтами и сервисами компании, одной лентой: сбои, изменения, сроки.', btn("Обновить", "btn--sec", "refresh-cw", 'data-load="Новых сигналов нет"') + go("alerts", "Правила оповещений", "btn btn--sec"), crumb=go("products", "Все продукты", ""))}
<div class="tb"><div class="seg" role="group" aria-label="Тип сигнала">{f}</div>{sel(["За сутки", "За 7 дней", "За 30 дней"], "Период")}<span class="mut">Обновляется сама раз в минуту</span></div>
{day("Сегодня, 16 декабря", today)}{day("Вчера, 15 декабря", yday)}
<p class="note">Раньше лента открывалась только ссылкой из карточки реестра на главной. Правила, по которым сигнал превращается в уведомление, — в разделе {go("alerts", "Уведомления")}.</p>'''


def p_registry():
    rows = [('<button type="button" class="lnk" data-tab="tb-reg-card">shop-romashka.ru</button>', 'Сайт', pl('Высокая', 'dn'), '<span class="wr-t">SSL 23 дня</span>', '6', '2', 'HSTS пропал, сегодня'),
            ('api.shop-romashka.ru', 'API', pl('Высокая', 'dn'), 'SSL 289 дн.', '3', '0', '—'),
            ('romashka-blog.ru', 'Сайт', pl('Средняя', 'wr'), 'SSL 65 дн.', '3', '1', 'Server: nginx/1.26, вчера'),
            ('romashka.ru', 'Домен', pl('Средняя', 'wr'), '<span class="wr-t">домен 28 дн.</span>', '2', '1', 'MX сменился, вчера'),
            ('cdn.shop-romashka.ru', 'Сервис', pl('Низкая'), '—', '1', '0', '—'),
            ('mail.shop-romashka.ru', 'Сервис', pl('Средняя', 'wr'), '—', '1', '0', '—')]
    know = '<dl class="dl"><dt>IP</dt><dd class="mono">185.12.••.40, Москва</dd><dt>Сервер</dt><dd>nginx/1.26</dd><dt>SSL</dt><dd class="wr-t">Let’s Encrypt, до 08.01.2027</dd><dt>Домен</dt><dd>RU-CENTER, до 01.03.2027</dd><dt>DNS</dt><dd>NS Яндекса, MX Яндекса</dd><dt>Владелец</dt><dd>Борис, ответственный за сайт</dd></dl>'
    chron = tlx([('16.12', 'wr', 'Пропал заголовок HSTS', 'после выкладки в 11:32'), ('14.12', '', 'Обновлен сертификат промежуточного центра', 'цепочка в порядке'),
                 ('02.12', 'ok', 'Добавлен монитор /checkout', 'Анна'), ('21.11', 'dn', 'Сбой TLS 3 минуты', 'промежуточный сертификат не отдавался')])
    rel = '<ul class="att">' + ''.join(f'<li><span class="att__ic">{ico(i)}</span><span class="att__t"><b>{a}</b><span>{b}</span></span></li>' for i, a, b in [
        ('code', 'api.shop-romashka.ru', 'API корзины, зависит от сайта'), ('globe', 'romashka.ru', 'основной домен'), ('server', 'cdn.shop-romashka.ru', 'картинки и скрипты')]) + '</ul>'
    cardv = f'''<div class="ph ph--sub"><div><h2>shop-romashka.ru</h2><p class="ph__p">Сайт · критичность высокая · 6 проверок · ответственный Борис</p></div><div class="ph__a">{btn("Изменить", "btn--sec btn--sm", "pencil", 'data-sheet="assetedit" data-sheet-set="addr=shop-romashka.ru;type=Сайт;crit=Высокая;owner=Анна (вы);note=Оплату домена продлевает бухгалтерия"')}{go("monitor", "Мониторы актива", "btn btn--sec btn--sm")}</div></div>
<div class="grid g3">{card("Что мы знаем сейчас", know)}{card("Хроника", chron)}{card("Связанные активы", rel)}</div>'''
    t = [('all', 'Все активы <span class="cnt">6</span>', ''), ('card', 'Карточка: shop-romashka.ru', cardv)]
    return f'''{ph('Реестр активов', 'Все сайты, поддомены и сервисы компании в одном списке: что проверяется, у кого истекает срок, что менялось.', btn("Добавить актив", "btn--primary", "plus", 'data-sheet="asset"'), crumb=go("products", "Все продукты", ""))}
<div class="tb"><label class="inp inp--s grow">{ico("search")}<span class="sr-only">Найти актив</span><input type="search" placeholder="Адрес или ответственный"></label>{sel(["Любая критичность", "Высокая", "Средняя", "Низкая"], "Критичность")}{sel(["Все типы", "Сайты", "API", "Домены", "Сервисы"], "Тип")}{sel(["Любой срок", "Истекает за 30 дней", "Истекает за 7 дней"], "Срок")}</div>
{tabs_open("reg", "Реестр", t)}{tcard("Активы", ["Актив", "Тип", "Критичность", "Ближайший срок", "Проверок", "Изменений за неделю", "Последнее изменение"], rows, r=(4, 5))}{tabs_close("reg", t)}'''


def p_domains():
    rows = [('<b>romashka.ru</b>', 'REG.RU', '13.01.2027', stx('wr', '28 дн.'), 'NS Яндекса', '3'),
            ('<b>shop-romashka.ru</b>', 'RU-CENTER', '01.03.2027', stx('up', '75 дн.'), 'NS Яндекса', '6'),
            ('<b>romashka-blog.ru</b>', 'REG.RU', '04.06.2027', stx('up', '171 дн.'), 'Cloudflare', '3')]
    seen = '<ul class="att">' + ''.join(f'<li><span class="att__t"><b>{d}</b><span>{w}</span></span>{btn("В мои домены", "btn--sec btn--sm", "plus", demo_t(d + " добавлен, проверки срока и DNS включены"))}</li>' for d, w in [
        ('romashka-shop.ru', 'проверяли 12.12 в инструменте WHOIS'), ('romashka.store', 'проверяли 02.12 в проверке SSL')]) + '</ul>'
    return f'''{ph('Мои домены', 'Домены аккаунта: когда платить, где зарегистрированы, кто держит DNS.', '', crumb=go("products", "Все продукты", ""))}
<form class="first__f card" data-demo-save="Демо: домен добавлен"><label class="sr-only" for="dom-add">Домен</label><input class="inp" id="dom-add" placeholder="Например, romashka.ru"><button class="btn btn--primary" type="submit">{ico("plus", "ico ico--sm")}Добавить домен</button></form>
<div class="sec">{tcard("Домены", ["Домен", "Регистратор", "Оплачен до", "Осталось", "DNS", "Мониторов"], rows, r=(5,), note="Напомним за 60, 30, 14, 7 и 1 день. Продлевать нужно у регистратора, мы только следим за сроком.")}</div>
<div class="grid g2 sec">{card("Домены, которые вы проверяли", seen)}{card("Похожие домены", f'<p class="card__p">Кто-то зарегистрировал домен, похожий на ваш? Сравним с вашими и пришлем новые.</p><div class="card__f"><a class="btn btn--sec btn--sm" href="?view=prod&amp;p=brand-protect" data-go="prod" data-p="brand-protect">Защита бренда</a></div>')}</div>'''


def p_crawls():
    rows = [('<b>shop-romashka.ru</b>', stx('up', 'Готов'), '1 240 страниц', '<span class="dn-t">7 битых ссылок</span>', '16.12, 04:00', lnk_t('Отчет', 'отчет обхода ниже')),
            ('<b>romashka-blog.ru</b>', stx('wr', 'Идет: 62%'), '310 из 500', '—', '16.12, 14:01', btn("Остановить", "btn--sec btn--sm", "", 'data-undo="Обход остановлен"')),
            ('<b>shop-romashka.ru/catalog</b>', stx('up', 'Готов'), '420 страниц', '2 медленные', '09.12, 04:00', lnk_t('Отчет', 'отчет обхода 09.12'))]
    pages = [('/catalog/romashka-50ml', '2', pl('404', 'dn'), '0,2 с', 'ссылка с /blog/uhod'), ('/akcii/zima-2025', '1', pl('404', 'dn'), '0,2 с', 'меню, все страницы'),
             ('/catalog?page=48', '3', pl('200'), '<span class="wr-t">3,9 с</span>', 'медленно'), ('/old/delivery', '2', pl('301', 'wr'), '0,1 с', '→ /delivery')]
    form = f'''<form class="card" data-demo-save="Демо: обход запущен"><div class="card__h"><h2>Новый обход</h2></div><div class="grid g2 fgrid">
{fld("Адрес", inp("https://shop-romashka.ru"))}{fld("Область", sel(["Только этот хост", "С поддоменами"], "Область"))}
{fld("Сколько страниц", sel(["500", "1 000", "5 000", "20 000"], "Сколько страниц", 1), "На вашем тарифе до 5 000")}{fld("Глубина " + qi("Глубина", "Сколько переходов по ссылкам от стартовой страницы. 0 — только она."), sel([str(i) for i in range(0, 11)], "Глубина", 4))}
{fld("Повторять", sel(["Один раз", "Каждый день", "Каждую неделю", "Каждый месяц"], "Повторять", 2))}</div>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">{ico("play", "ico ico--sm")}Запустить обход</button></div></form>'''
    rep = f'''<div class="grid g4">{kp("Страниц", "1 240", "глубина до 4")}{kp("Битые ссылки", "7", "на 19 страницах", "dn-t")}{kp("Перенаправления", "31", "2 цепочки длиннее 3")}{kp("Медленные", "12", "дольше 3 с")}</div>
<div class="sec">{tcard("Что нашли", ["Адрес", "Глубина", "HTTP", "Время", "Откуда"], pages, r=(1, 3), right=btn("CSV", "btn--sec btn--sm", "download", demo_t("находки скачаны")))}</div>'''
    t = [('list', 'Обходы', ''), ('rep', 'Отчет: shop-romashka.ru, 16.12', rep), ('new', 'Новый обход', form)]
    return f'''{ph('Обходы сайта', 'Робот проходит по ссылкам сайта и находит битые страницы, лишние перенаправления и медленные адреса.', btn("Новый обход", "btn--primary", "plus", 'data-tab="tb-crawl-new"'), crumb=go("products", "Все продукты", ""))}
{tabs_open("crawl", "Разделы обходов", t)}{tcard("Обходы", ["Сайт", "Состояние", "Охват", "Находки", "Начат", ""], rows)}
<p class="note">Повторяются: shop-romashka.ru каждую неделю, в воскресенье в 04:00. {lnk_t("Остановить повтор", "повтор остановлен")}</p>{tabs_close("crawl", t)}'''


def p_performance():
    rows = [('/', '<b class="wr-t">62</b>', '<b class="up-t">91</b>', '3,1 с', '<span class="dn-t">−8 за неделю</span>'),
            ('/catalog', '<b class="dn-t">41</b>', '<b class="wr-t">78</b>', '4,6 с', '<span class="dn-t">−3</span>'),
            ('/checkout', '<b class="wr-t">70</b>', '<b class="up-t">95</b>', '2,4 с', '<span class="up-t">+5</span>'),
            ('/blog', '<b class="up-t">88</b>', '<b class="up-t">97</b>', '1,9 с', 'без изменений')]
    rec = '<ol class="ob ob--num">' + ''.join(f'<li><span class="ob__t"><b>{a}</b><br><span class="mut">{b}</span></span></li>' for a, b in [
        ('Сжать главную картинку каталога', 'hero-winter.jpg 1,8 МБ → около 200 КБ в WebP, LCP −1,2 с'),
        ('Отложить скрипт чата', 'блокирует отрисовку 640 мс на мобильных'),
        ('Задать размеры баннерам', 'сдвиг макета 0,18 на /catalog')]) + '</ol>'
    return f'''{ph('Производительность', 'Скорость ключевых страниц по расписанию: телефон и компьютер, оценка и Web Vitals.', btn("Проверить сейчас", "btn--sec", "refresh-cw", 'data-load="Главная, телефон: 63 из 100, LCP 3,0 с"') + btn("Добавить страницу", "btn--primary", "plus", 'data-sheet="perf"'), crumb=go("products", "Все продукты", ""))}
<div class="tb">{sel(["shop-romashka.ru", "romashka-blog.ru"], "Сайт")}<div class="seg" role="group" aria-label="Устройство"><button type="button" aria-pressed="true">Телефон</button><button type="button" aria-pressed="false">Компьютер</button></div><span class="mut">Проверка каждые 6 часов из Москвы</span></div>
<div class="grid g4">{kp("Оценка главной " + qi("Оценка", "Lighthouse от 0 до 100. 90 и выше — хорошо, 50–89 — нужно улучшать, ниже 50 — плохо."), '62 <span class="mut kpi__of">из 100</span>', '<span class="dn-t">−8 за неделю</span>', "wr-t")}
{kp("LCP " + qi("LCP", "Время, за которое показывается самый крупный элемент страницы. Хорошо — до 2,5 с."), "3,1 с", "хорошо до 2,5 с", "wr-t")}{kp("INP " + qi("INP", "Задержка реакции на действие посетителя. Хорошо — до 200 мс."), "240 мс", "хорошо до 200 мс", "wr-t")}{kp("CLS " + qi("CLS", "Насколько сдвигается макет при загрузке. Хорошо — до 0,1."), "0,04", "хорошо до 0,1", "up-t")}</div>
<div class="grid g-main sec">{tcard("Страницы", ["Страница", "Телефон", "Компьютер", "LCP", "За неделю"], rows, r=(1, 2, 3))}{card("Что ускорит главную", rec + '<p class="note">Из отчета Lighthouse 16.12, 12:00. ' + lnk_t("Полный&nbsp;отчет", "откроется полный отчет Lighthouse") + '</p>')}</div>'''


def p_rum():
    snip = '<script src="https://rum.enterno.io/r.js" data-site="r_5b21" defer></script>'
    bars = lambda rows: '<ul class="lim">' + ''.join(f'<li><span class="lim__r">{a}<b>{b}%</b></span><span class="meter"><i style="width:{b}%"></i></span></li>' for a, b in rows) + '</ul>'
    pages = [('/catalog', '18 420', '<span class="wr-t">3,4 с</span>', '0,12'), ('/', '15 960', '2,3 с', '0,03'), ('/checkout', '2 210', '2,1 с', '0,01'), ('/blog/uhod', '1 870', '<span class="dn-t">4,8 с</span>', '0,21')]
    return f'''{ph('RUM: реальные посетители', 'Web Vitals тех, кто на самом деле открывает сайт: по устройствам, браузерам, городам и страницам.', sel(["shop-romashka.ru", "romashka-blog.ru"], "Сайт") + sel(["24 часа", "7 дней", "30 дней"], "Период", 1), crumb=go("products", "Все продукты", ""))}
<div class="bn bn--info" data-min="pro" data-why="RUM">{ico("lock")}<div class="bn__t"><b>RUM входит в тариф «Штурман» и выше</b>Ниже пример с данными магазина. Подключение — одна строка кода на сайте.</div><div class="bn__a">{lock("pro")}</div></div>
<div class="grid g4">{kp("LCP, p75 " + qi("p75", "Значение, лучше которого 75% визитов. Так считает Google при оценке сайта."), "2,7 с", "68% визитов хорошо", "wr-t")}{kp("INP, p75", "180 мс", "81% визитов хорошо", "up-t")}{kp("CLS, p75", "0,08", "77% визитов хорошо", "up-t")}{kp("Визитов", "48 300", "за 7 дней")}</div>
<div class="grid g3 sec">{card("Устройства", bars([("Телефон", 71), ("Компьютер", 26), ("Планшет", 3)]))}{card("Браузеры", bars([("Яндекс Браузер", 38), ("Chrome", 34), ("Safari", 21), ("Другие", 7)]))}{card("Города, медленнее всех", bars([("Владивосток, LCP 4,1 с", 9), ("Новосибирск, 3,3 с", 14), ("Москва, 2,2 с", 46)]))}</div>
<div class="grid g-main sec">{tcard("Популярные страницы", ["Страница", "Просмотры", "LCP p75", "CLS p75"], pages, r=(1, 2, 3))}
{card("Подключение", '<p class="card__p">Вставьте строку перед &lt;/head&gt;. Скрипт весит 2 КБ, не ставит cookie и не собирает личные данные.</p>' + code(snip, "HTML") + f'<div class="card__f">{btn("Скопировать", "btn--sec btn--sm", "copy", 'data-toast="Код скопирован"')}</div>')}</div>'''


def p_history():
    rows = [(f'<input class="chk" type="checkbox" aria-label="Выбрать проверку {n}">', d, t, f'<span class="mono">{u}</span>', c, tm, a) for n, (d, t, u, c, tm, a) in enumerate([
        ('16.12, 13:40', 'SSL', 'shop-romashka.ru', pl('A', 'up'), '1,1 с', lnk_t('Открыть', 'результат проверки SSL')),
        ('16.12, 11:52', 'Заголовки', 'shop-romashka.ru', pl('C', 'wr'), '0,6 с', lnk_t('Открыть', 'результат проверки заголовков')),
        ('15.12, 19:02', 'Скорость', 'romashka-blog.ru', pl('54', 'wr'), '14 с', lnk_t('Открыть', 'отчет скорости')),
        ('15.12, 10:15', 'DNS', 'romashka.ru', pl('OK', 'up'), '0,3 с', lnk_t('Открыть', 'записи DNS')),
        ('14.12, 09:30', 'HTTP', 'api.shop-romashka.ru', pl('200', 'up'), '0,4 с', lnk_t('Открыть', 'ответ сервера'))], 1)]
    pres = ''.join(f'<button type="button" class="chip" {demo_t("фильтр " + p_)}>{p_}</button>' for p_ in ['Только SSL', 'С ошибками за неделю', 'Магазин'])
    return f'''{ph('История проверок', 'Все разовые проверки инструментами: найти, сравнить два результата, выгрузить.', btn("Сравнить выбранные", "btn--sec", "columns-2", demo_t("сравнение двух проверок заголовков: пропал HSTS")) + btn("CSV", "btn--sec", "download", 'data-min="starter" data-why="Выгрузка истории в CSV"'), crumb=go("products", "Все продукты", ""))}
<div class="tb"><label class="inp inp--s grow">{ico("search")}<span class="sr-only">Найти проверку</span><input type="search" placeholder="Адрес или инструмент"></label>{sel(["Все инструменты", "SSL", "Заголовки", "DNS", "Скорость", "HTTP"], "Инструмент")}{sel(["Сначала новые", "Сначала старые", "Сначала медленные", "Сначала быстрые"], "Сортировка")}</div>
<div class="chips" aria-label="Сохраненные фильтры">{pres}{btn("Сохранить фильтр", "btn--ghost btn--sm", "plus", demo_t("фильтр сохранен"))}</div>
<div class="bulk" data-tbulk="hist" hidden><b><span data-tbulk-n>0</span> выбрано</b>{btn("Сравнить", "btn--sec btn--sm", "columns-2", 'data-tbulk-cmp')}{btn("Скачать отчеты", "btn--sec btn--sm", "download", 'data-tbulk-dl')}<button type="button" class="lnk" data-tbulk-none>Снять выбор</button></div>
{tcard("Проверки", ['<input class="chk" type="checkbox" data-tsel-all="hist" aria-label="Выбрать все проверки">', "Дата", "Инструмент", "Адрес", "Итог", "Время", ""], rows, r=(5,), note="Хранится " + k("hist", 14) + " дней по тарифу. Отметьте две проверки одного адреса, чтобы увидеть, что изменилось.")}'''


def p_aivis():
    rows = [('<b>«где купить косметику ромашка»</b>', '3 из 4', '<span class="up-t">+1</span>', 'YandexGPT, GigaChat, DeepSeek'),
            ('<b>«натуральный крем для рук отзывы»</b>', '1 из 4', 'без изменений', 'GigaChat'),
            ('<b>«интернет-магазин косметики доставка»</b>', '0 из 4', '<span class="dn-t">−1</span>', '—')]
    return f'''{ph('Бренд в ответах нейросетей', 'Упоминают ли ваш бренд ответы нейросетей на вопросы покупателей.', btn("Новый проект", "btn--primary", "plus", 'data-sheet="ai"'), crumb=go("products", "Все продукты", ""))}
<div class="tb">{sel(["Проект: Ромашка", "Проект: Блог"], "Проект")}<span class="mut">Опрос раз в неделю, 4 нейросети, 12 вопросов</span></div>
<div class="grid g3">{kp("Доля упоминаний", "33%", '<span class="up-t">+8 п. за месяц</span>')}{kp("Вопросов с упоминанием", "4 из 12")}{kp("Чаще всего рядом", "natura-shop.ru", "конкурент в 7 ответах")}</div>
<div class="sec">{tcard("Вопросы", ["Вопрос", "Упоминаний", "За неделю", "Где упомянули"], rows, note="Пример. Ответы нейросетей меняются, поэтому считаем долю за несколько опросов, а не один ответ.")}</div>'''


def p_seoguard():
    dep = tlx([('16.12, 11:32', 'wr', 'Выкладка: изменилось 3 страницы', 'title главной стал длиннее 70 символов · пропал canonical у /catalog?page=2'),
               ('09.12, 15:10', 'ok', 'Выкладка: без SEO-изменений', '28 страниц проверено'),
               ('02.12, 18:45', 'dn', 'Выкладка: robots закрыл /blog', 'Disallow: /blog — исправлено через 40 минут'),
               ('25.11, 12:20', 'wr', 'Выкладка: новый шаблон карточки товара', 'у 140 карточек одинаковый description — поправлено 26.11'),
               ('18.11, 16:05', 'ok', 'Выкладка: без SEO-изменений', '27 страниц проверено')])
    pins = tbl(["Страница", "title", "canonical", "robots"], [('/', '<span class="wr-t">изменен</span>', 'на месте', 'index'), ('/catalog', 'на месте', '<span class="dn-t">пропал</span>', 'index'), ('/checkout', 'на месте', 'на месте', 'noindex')])
    upd = '<ul class="att">' + ''.join(f'<li><span class="att__t"><b>{a}</b><span>{b}</span></span></li>' for a, b in [('Яндекс: обновление поисковой базы', '13.12'), ('Google: базовое обновление', '04.12 — 18.12')]) + '</ul>'
    return f'''{ph('Контроль SEO после обновления', 'После каждой выкладки сравниваем title, description, canonical и robots ключевых страниц.', btn("Добавить сайт", "btn--primary", "plus", 'data-min="pro" data-why="Контроль SEO после обновления" data-sheet="seo"'), crumb=go("products", "Все продукты", ""))}
<div class="bn bn--info" data-min="pro" data-why="Контроль SEO после обновления">{ico("lock")}<div class="bn__t"><b>Входит в тариф «Штурман» и выше</b>Ниже пример по магазину.</div><div class="bn__a">{lock("pro")}</div></div>
<div class="grid g-main">{card("Выкладки", dep, sel(["shop-romashka.ru"], "Сайт"))}<div class="stack">{card("Закрепленные страницы", pins, btn("Добавить", "btn--sec btn--sm", "plus", 'data-sheet="pin"'), "card--tbl")}{card("Обновления поисковиков за 30 дней", upd)}</div></div>'''


def p_radar():
    feed = tlx([('15.12', 'wr', 'natura-shop.ru снизил цены в каталоге', '42 товара, в среднем −12%'),
                ('13.12', '', 'natura-shop.ru: новая страница «Доставка за 2 часа»', '/express'),
                ('10.12', '', 'eco-romashka.ru сменил title главной', '«Натуральная косметика» → «Органическая косметика с доставкой»')])
    rows = [('<b>natura-shop.ru</b>', '14', '15.12', sw("Следить за natura-shop.ru", True)), ('<b>eco-romashka.ru</b>', '3', '10.12', sw("Следить за eco-romashka.ru", True))]
    return f'''{ph('Радар конкурентов', 'Что меняют конкуренты: цены, страницы, тексты, скорость.', btn("Добавить конкурента", "btn--primary", "plus", 'data-min="business" data-why="Радар конкурентов" data-sheet="rival"'), crumb=go("products", "Все продукты", ""))}
<div class="bn bn--info" data-min="business" data-why="Радар конкурентов">{ico("lock")}<div class="bn__t"><b>Радар входит в тариф «Капитан»</b>Ниже пример с двумя конкурентами магазина.</div><div class="bn__a">{lock("business")}</div></div>
<div class="grid g-main">{card("Что изменилось", feed)}{tcard("Конкуренты", ["Сайт", "Изменений", "Последнее", "Следить"], rows, r=(1,))}</div>'''


def p_ct():
    rows = [('*.romashka.ru', 'Let’s Encrypt R11', '16.12, 09:12', pl('Неизвестный', 'wr'), btn("Это мы", "btn--sec btn--sm", "", demo_t("сертификат отмечен как свой"))),
            ('shop-romashka.ru', 'Let’s Encrypt R10', '08.12, 03:00', pl('Автопродление', 'up'), ''),
            ('api.shop-romashka.ru', 'GlobalSign', '30.09, 12:40', pl('Свой', 'up'), '')]
    return f'''{ph('Слежение за сертификатами ' + pl('бета', 'new'), 'Новые сертификаты на ваши домены в публичных журналах Certificate Transparency. Чужой сертификат — повод проверить, кто его выпустил.', btn("Добавить домен", "btn--primary", "plus", 'data-sheet="ct"'), crumb=go("products", "Все продукты", ""))}
{tcard("Новые сертификаты", ["Домен", "Кто выпустил", "Когда", "Чей", ""], rows, note="Проверяем журналы каждые 15 минут. Свои центры сертификации можно отметить, чтобы не получать о них уведомления.")}'''


# Что видит новый аккаунт на экране продукта: иконка, заголовок, текст, действие
# пустое состояние нового аккаунта: какая форма открывается первым действием (платные разделы — без формы, там замок)
PSHEET = {'synthetics': 'synt', 'batch': 'batch', 'seo-guard': 'seo', 'radar': 'rival', 'heartbeat': 'cron', 'registry': 'asset', 'domains': 'dom', 'performance': 'perf', 'ai-visibility': 'ai', 'ct-watch': 'ct', 'visual': 'vis'}

PEMPTY = {
    'heartbeat': ('Cron-задач пока нет', 'Создайте задачу и добавьте вызов адреса в конец скрипта. Если скрипт не отработает, придет тревога.', 'Создать задачу'),
    'synthetics': ('Проверок пока нет', 'Опишите путь покупателя: открыть сайт, найти товар, положить в корзину. Робот будет проходить его по расписанию.', 'Создать проверку'),
    'signals': ('Сигналов пока нет', 'Лента наполнится после первого монитора: сбои, изменения DNS и заголовков, сроки сертификатов.', ''),
    'registry': ('Реестр пуст', 'Активы появятся сами из мониторов. Или добавьте сайт, поддомен или сервис вручную.', 'Добавить актив'),
    'domains': ('Доменов пока нет', 'Добавьте домен, и мы напомним об оплате за 60, 30, 14, 7 и 1 день.', 'Добавить домен'),
    'crawls': ('Обходов еще не было', 'Укажите адрес: робот пройдет по ссылкам и найдет битые страницы и лишние перенаправления.', 'Запустить обход'),
    'performance': ('Страниц пока нет', 'Добавьте ключевые страницы: главную, каталог, корзину. Скорость будем проверять каждые 6 часов.', 'Добавить страницу'),
    'history': ('Проверок пока не было', 'Здесь сохраняются результаты инструментов: SSL, DNS, заголовки, скорость. Начните с проверки своего сайта.', ''),
    'ai-visibility': ('Проектов пока нет', 'Укажите бренд и вопросы покупателей. Раз в неделю спросим нейросети и посчитаем, как часто вас упоминают.', 'Создать проект'),
    'ct-watch': ('Доменов пока нет', 'Добавьте домен: сообщим о каждом новом сертификате на него.', 'Добавить домен'),
    'seo-guard': ('Страниц под контролем пока нет', 'Добавьте ключевые страницы: после каждого релиза сравним title, meta, canonical и robots с прошлой версией.', 'Добавить страницу'),
    'attack-surface': ('Поверхность еще не искали', 'Укажите домен: найдем поддомены, открытые порты и сервисы, которые видно из интернета.', 'Найти поддомены'),
    'brand-protect': ('Похожих доменов пока не искали', 'Укажите свой домен: проверим 150 вариантов опечаток и других зон.', 'Найти похожие'),
    'accessibility': ('Страниц под проверкой нет', 'Добавьте главную и форму заказа: проверим по WCAG 2.2.', 'Проверить страницу'),
    'agent-commerce': ('Магазин еще не проверяли', 'Проверим как ИИ-агент покупателя: найдет ли он цену, доставку и путь до оплаты.', 'Проверить магазин'),
    'visual': ('Страниц под наблюдением нет', 'Добавьте страницу: первый снимок станет эталоном, дальше сравним каждый новый.', 'Добавить страницу'),
    'compliance': ('Сайт еще не проверяли', 'Проверим согласие на cookie, счетчики до согласия, политику и формы.', 'Проверить сайт'),
    'batch': ('Пакетных проверок не было', 'Вставьте до 100 адресов: проверим ответ, SSL, редиректы и скорость.', 'Новая проверка'),
    'radar': ('Конкурентов пока нет', 'Добавьте сайты конкурентов: сообщим, когда у них меняются страницы, цены или появляются сбои.', 'Добавить конкурента'),
}


def prod_view(key, html):
    """Экран продукта: у нового аккаунта вместо примера — пустое состояние с первым действием."""
    head, rest = html.split('<!--/ph-->', 1)
    if key not in PEMPTY:
        return head + rest
    t, d, a = PEMPTY[key]
    sh = PSHEET.get(key)
    act = btn(a, 'btn--primary btn--sm', 'plus', f'data-sheet="{sh}"' if sh else demo_t(a.lower())) if a else go('overview', 'К первым шагам', 'btn btn--primary btn--sm')
    return f'{head}<div class="empty" data-show="new"><h2>{ico(PROD[key][1])} {t}</h2><p>{d}</p>{act}</div><div data-show="{USED}">{rest}</div>'


# ── третий проход: страницы, которых не было в концепте ──
def v_logs():
    ok, dn, wr = pl('200', 'up'), pl('502', 'dn'), pl('200, медленно', 'wr')
    rows = [('14:13:02', 'api.shop-romashka.ru', 'Москва', dn, '0,2 с', '<span class="dn-t">Bad Gateway</span>'), ('14:13:01', 'api.shop-romashka.ru', 'Германия', dn, '0,2 с', '<span class="dn-t">Bad Gateway</span>'),
            ('14:12:40', 'romashka-blog.ru', 'Москва', wr, '2,1 с', 'дольше 2 с'), ('14:12:10', 'shop-romashka.ru', 'Москва', ok, '0,4 с', '—'),
            ('14:11:58', 'cdn.shop-romashka.ru', 'Москва', pl('ping', 'up'), '18 мс', '—'), ('14:11:30', 'mail.shop-romashka.ru:587', 'Германия', pl('порт открыт', 'up'), '34 мс', '—')]
    wh = [('14:09:12', 'incident.acknowledged', 'https://hooks.example.ru/enterno', pl('200', 'up'), '1', '0,2 с', ''),
          ('14:03:05', 'monitor.down', 'https://hooks.example.ru/enterno', pl('200', 'up'), '1', '0,3 с', ''),
          ('11:40:20', 'visual.changed', 'https://crm.example.ru/hook', pl('500', 'dn'), '3', '1,1 с', btn("Повторить", "btn--sec btn--sm", "refresh-cw", 'data-load="Доставлено со второй попытки: 200"')),
          ('09:12:44', 'ct.certificate_issued', 'https://hooks.example.ru/enterno', pl('200', 'up'), '1', '0,2 с', '')]
    filt = f'<div class="tb"><label class="inp inp--s grow">{ico("search")}<span class="sr-only">Найти в журнале</span><input type="search" placeholder="Адрес или текст ошибки"></label>{sel(["Все мониторы", "api.shop-romashka.ru", "shop-romashka.ru", "romashka-blog.ru"], "Монитор")}{sel(["Любой итог", "Только ошибки", "Только медленные"], "Итог")}{sel(["Последний час", "Сутки", "7 дней"], "Период")}{btn("CSV", "btn--sec btn--sm", "download", demo_t("журнал скачан"))}</div>'
    t1 = filt + tcard("Проверки", ["Время", "Монитор", "Точка", "Итог", "Ответ", "Ошибка"], rows, r=(4,), note="Показаны 6 из 2 880 за час. Хранится " + k("hist", 14) + " дней по тарифу.")
    t2 = f'<div data-min="pro" data-why="Журнал доставки вебхуков"><div class="bn bn--info">{ico("lock")}<div class="bn__t"><b>Вебхуки — с тарифа «Штурман»</b>Ниже пример журнала.</div><div class="bn__a">{lock("pro")}</div></div>' + tcard("Доставка вебхуков", ["Время", "Событие", "Адрес", "Ответ", "Попыток", "Длительность", ""], wh, r=(4, 5), note="Неудачную доставку повторяем 3 раза: через 1, 5 и 30 минут. Подпись HMAC в заголовке X-Enterno-Signature.") + '</div>'
    t = [('chk', 'Проверки', t1), ('wh', 'Доставка вебхуков', t2)]
    return ph('Журналы', 'Каждая проверка и каждая доставка вебхука: когда, откуда, с каким ответом. Для разбора спорных случаев.') + tabs_open('logs', 'Журналы', t) + t1 + tabs_close('logs', t)


def v_ips():
    ips = [('Москва', '192.0.2.11', '2001:db8:11::1'), ('Москва', '192.0.2.12', '2001:db8:12::1'), ('Нидерланды', '192.0.2.27', '—'),
           ('Германия', '198.51.100.34', '2001:db8:34::1'), ('США', '198.51.100.19', '—'), ('Сингапур', '203.0.113.8', '—')]
    lst = '\n'.join(a for _, a, _ in ips)
    return f'''{ph('IP-адреса мониторинга', 'Откуда приходят проверки. Добавьте адреса в белый список файрвола или защиты от ботов, чтобы проверки не блокировались. Адреса в концепте условные.', btn("Скопировать все IPv4", "btn--primary", "copy", 'data-toast="6 адресов скопированы"') + f'{btn("Список в .txt", "btn--sec", "download", demo_t("скачается файл со всеми адресами"))}')}
{hint("ips-why", "Почему проверки иногда видят 403.", "Защита от ботов может принять робота за атаку. Если монитор показывает 403 или капчу, а сайт работает, добавьте эти адреса в исключения.")}
<div class="grid g-main">{tcard("Адреса", ["Точка", "IPv4", "IPv6"], [(a, f'<span class="mono">{b}</span>', f'<span class="mono">{c}</span>') for a, b, c in ips], note="Адреса в концепте вымышленные. Список меняется редко, о новых адресах напишем за 14 дней.")}
<div class="stack">{card("Как отличить наши запросы", '<dl class="dl"><dt>User-Agent</dt><dd class="mono">EnternoBot/2.0 (+https://enterno.io/bot)</dd><dt>Заголовок</dt><dd class="mono">X-Enterno-Check: 1</dd><dt>Проверки</dt><dd>HTTP, SSL, порт, ping, DNS</dd></dl>')}
{card("Для nginx", code("# enterno.io\n" + "\n".join(f"allow {a};" for _, a, _ in ips), "nginx"))}</div></div>'''


def v_cancel():
    head, rest = v_cancel_paid().split('<!--/ph-->', 1)
    head = head.replace('<p class="ph__p">', '<p class="ph__p" data-show="trial starter pro business overdue">', 1)
    free = f'<div class="empty" data-show="new free"><h2>{ico("credit-card")} Продлевать нечего</h2><p>На бесплатном тарифе нет автопродления и списаний. Отменять ничего не нужно.</p>{go("billing", "Тариф и оплата", "btn btn--primary btn--sm")}</div>'
    return f'{head}<!--/ph-->{free}<div data-show="trial starter pro business overdue">{rest}</div>'

def v_twofa():
    codes = ''.join(f'<li class="mono">{c}</li>' for c in ['4F7K-29QD', 'M8XT-61LA', 'Z2RC-07PN', 'H5WB-93EV', 'T1JY-48SG', 'K6NU-15FD', 'Q9VA-72MH', 'B3LE-80CR'])
    return f'''{ph('Двухфакторная защита', 'Кроме пароля при входе нужен код из приложения. Даже если пароль утечет, в кабинет не войдут.', '', crumb=go("settings", "Настройки", "") + " / Безопасность")}
<div class="steps-h" role="group" aria-label="Шаг 2 из 3"><span>1. Приложение</span><span class="is-on" aria-current="step">2. Код</span><span>3. Резервные коды</span></div>
<div class="grid g3"><div class="card"><div class="card__h"><h2>1. Отсканируйте код</h2></div><p class="card__p">В Яндекс Ключе, Google Authenticator или любом приложении TOTP.</p><div class="qr" role="img" aria-label="QR-код для приложения, пример"></div><p class="note">Не сканируется? Введите ключ: <span class="mono">JBSW Y3DP EHPK 3PXP</span></p></div>
<form class="card" data-demo-save="Демо: двухфакторная защита включена"><div class="card__h"><h2>2. Введите код из приложения</h2></div>{fld("Код из 6 цифр", '<input class="inp mono" inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="000000">', "Код меняется каждые 30 секунд")}<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Включить защиту</button></div></form>
<div class="card"><div class="card__h"><h2>3. Сохраните резервные коды</h2></div><p class="card__p">Каждый код срабатывает один раз, если телефон потерян.</p><ul class="codes">{codes}</ul><div class="card__f">{btn("Скачать", "btn--sec btn--sm", "download", demo_t("коды скачаны в .txt"))}{btn("Скопировать", "btn--sec btn--sm", "copy", 'data-toast="Коды скопированы"')}</div></div></div>'''


ONB = [  # общий список первых шагов: обзор и страница «Первые шаги»
    ('tour', 'Пройти тур по кабинету', '1 минута: меню, поиск, уведомления, тариф', 'меню, поиск и уведомления показаны'),
    ('add', 'Добавить сайт', 'доступность, SSL, срок домена и DNS', 'shop-romashka.ru: доступность, SSL, домен и DNS'),
    ('alerts', 'Подключить Telegram', 'и получить тестовое уведомление', 'тестовое сообщение пришло в 14:20'),
    ('monitor', 'Проверить сайт в Health Score', 'общая оценка сайта и что исправить первым', ''),
    ('status', 'Открыть статус-страницу', 'клиенты увидят сбой раньше, чем напишут в поддержку', ''),
    ('team', 'Позвать коллегу', 'кто будет чинить сайт ночью', ''),
]
ONB_ACT = {'tour': ('Начать тур', ''), 'add': ('Добавить', ''), 'alerts': ('Подключить', ''), 'monitor': ('Открыть', ''), 'status': ('Открыть', ''), 'team': ('Пригласить', '')}


def onb_li(done_n):
    out = ''
    for n, (v, t, d, dd) in enumerate(ONB):
        done = n < done_n
        if done:
            act = ''
        elif v == 'tour':
            act = '<button type="button" class="btn btn--sec btn--sm" data-tour-start>Начать тур</button>'
        else:
            act = go(v, ONB_ACT[v][0], 'btn btn--sec btn--sm')
        skip = '' if done or v == 'tour' else btn('Уже сделал', 'btn--ghost btn--sm', '', demo_t('шаг отмечен'))
        out += f'<li class="{"done" if done else ""}"><span class="ob__c">{ico("check", "ico ico--sm") if done else ""}</span><span class="ob__t"><b>{t}</b><br><span class="mut">{dd if done else d}</span></span>{act}{skip}</li>'
    return out


def v_onboarding():
    k = len(ONB)

    def block(done_n, show):
        return f'<div class="card" data-show="{show}"><div class="card__h"><h2>Пройдено {done_n} из {k}</h2><span class="meter meter--w"><i style="width:{round(done_n * 100 / k)}%"></i></span></div><ul class="ob">{onb_li(done_n)}</ul></div>'
    return f'''{ph('Первые шаги', f'{k} шагов, после которых кабинет начнет приносить пользу. Займет 10 минут.', go("overview", "Пропустить", "btn btn--ghost"))}
<div class="grid g-main"><div>{block(0, "new")}{block(3, USED)}</div>
<div class="stack">{card("Тур по кабинету", '<p class="card__p">За минуту покажем меню, поиск по Ctrl+K, уведомления и где менять тариф.</p><div class="card__f"><button type="button" class="btn btn--sec btn--sm" data-tour-start>Начать тур</button></div>')}
{card("Нужна помощь?", '<p class="card__p">Напишите в поддержку: поможем настроить мониторы под ваш сайт.</p><div class="card__f"><a class="btn btn--sec btn--sm" href="https://t.me/enterno_io">' + ico("message-circle", "ico ico--sm") + 'Telegram</a></div>')}</div></div>'''


def v_invite():
    return f'''{ph('Приглашение в команду', '')}
<div class="invite card"><span class="ws__av ws__av--lg" aria-hidden="true">Р</span><h2>Анна приглашает вас в «Ромашка, интернет-магазин»</h2>
<p class="card__p">Роль: <b>Участник</b> — видит мониторы и инциденты, подтверждает сбои, создает мониторы. Тариф и оплату не видит.</p>
<dl class="dl"><dt>Почта</dt><dd>boris@example.ru</dd><dt>В команде</dt><dd>5 участников, 42 монитора</dd><dt>Действует до</dt><dd>23.12.2026</dd></dl>
<div class="card__f">{btn("Принять и войти", "btn--primary", "check", demo_t("вы в команде, откроется обзор"))}{btn("Отклонить", "btn--ghost", "", demo_t("приглашение отклонено, Анна получит письмо"))}</div>
<p class="note">Нет аккаунта? После «Принять» попросим только пароль, почта уже подтверждена приглашением.</p></div>'''


# ── четвертый проход: свои экраны у всех продуктов, которые были потеряны ──
def gate_bn(key, gate):
    p = PROD[key]
    if gate in RANK:
        return f'<div class="bn bn--info" data-min="{gate}" data-why="{e(p[2])}">{ico("lock")}<div class="bn__t"><b>Входит в тариф «{PLAN_OF[gate]}» и выше</b>Ниже пример с данными магазина Ромашка. Проверить один адрес можно и сейчас.</div><div class="bn__a">{lock(gate)}</div></div>'
    return ''


def quota_li(label, used, qkey, unit):
    return f'<li><span class="lim__r">{label}<b>{used} из <span data-k="{qkey}">3</span> {unit}</b></span><span class="meter" data-meter="{qkey}" data-used="{used}"><i></i></span></li>'


def gp(key, sub, kpis, table, side, act, quota=None, gate='', tabs=None):
    """Экран продукта: шапка с действием, замок тарифа, цифры, таблица находок, боковые карточки, квота."""
    p = PROD[key]
    a = btn(act[0], 'btn--primary', act[2] if len(act) > 2 else 'plus', act[3] if len(act) > 3 else demo_t(act[1]))
    q = ''
    if quota:
        q = card('Квота тарифа', f'<ul class="lim">{quota_li(*quota)}</ul><p class="note">Квота обновится 1 января. Нужно больше — {go("products", "сравните тарифы")}.</p>')
    head = ph(e(p[2]), sub, a + f'<a class="btn btn--sec" href="{SITE}{p[3]}">{ico("external-link", "ico ico--sm")}Справка</a>', crumb=go("products", "Все разделы", ""))
    k4 = f'<div class="grid g4">{"".join(kp(*x) for x in kpis)}</div>'
    main = f'<div class="grid g-main sec"><div class="stack">{table}</div><div class="stack">{q}{"".join(card(t, b) for t, b in side)}</div></div>'
    if tabs:
        t = [('ov', 'Обзор', k4 + main)] + tabs
        return head + gate_bn(key, gate) + tabs_open(key[:3], 'Разделы: ' + p[2], t) + k4 + main + tabs_close(key[:3], t)
    return head + gate_bn(key, gate) + k4 + main


def setform(rows, msg):
    return f'<form class="card" data-demo-save="Демо: {msg}"><ul class="slist">{"".join(setrow(*r) for r in rows)}</ul><div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'


def p_attack():
    rows = [('<b>shop-romashka.ru</b>', 'сайт', '443', 'nginx 1.26', pl('Норма', 'up'), '—'),
            ('<b>dev.shop-romashka.ru</b>', 'поддомен', '443, 22', 'nginx 1.18, OpenSSH 8.2', pl('Открыт SSH', 'dn'), 'новый, 3 дня'),
            ('<b>old.romashka.ru</b>', 'поддомен', '80', 'Apache 2.4.29', pl('Старая версия', 'wr'), '—'),
            ('<b>mail.shop-romashka.ru</b>', 'почта', '25, 587', 'Postfix', pl('Норма', 'up'), '—'),
            ('<b>1c.shop-romashka.ru</b>', 'поддомен', '443, 8080', 'IIS 10', pl('Панель видна снаружи', 'dn'), 'новый, вчера')]
    return gp('attack-surface', 'Что о вашей компании видно из интернета: поддомены, открытые порты, сервисы и их версии. Ищем раз в неделю и сразу после новых сертификатов.',
              [('Адресов найдено', '14'), ('Открытых портов', '23'), ('Требуют внимания', '2', 'SSH и панель 1С снаружи', 'dn-t'), ('Новое за неделю', '2', 'dev и 1c')],
              tcard('Что видно снаружи', ['Адрес', 'Тип', 'Порты', 'Сервисы', 'Оценка', 'Появился'], rows, right=btn('CSV', 'btn--sec btn--sm', 'download', demo_t('таблица скачана'))),
              [('Что сделать первым', '<ul class="att"><li><span class="att__ic att__ic--dn">' + ico('alert-triangle') + '</span><span class="att__t"><b>Закрыть SSH на dev.shop-romashka.ru</b><span>Разрешите вход только с адресов офиса или через VPN</span></span></li><li><span class="att__ic att__ic--dn">' + ico('alert-triangle') + '</span><span class="att__t"><b>Убрать панель 1С из интернета</b><span>Порт 8080 открыт всем: доступ только из сети компании</span></span></li></ul>'),
               ('Источники', '<p class="card__p">Журналы сертификатов CT, DNS, обратные записи и сканирование портов из Москвы. Сканируем бережно: не чаще раза в неделю, без попыток входа.</p>')],
              ('Найти поддомены', 'поиск запущен, результат через 2–3 минуты', 'search'), quota=('Адресов проверено в этом месяце', 2, 'asQ', ''))


def p_brand():
    rows = [('<b>shop-romashka.com</b>', 'другая зона', pl('Есть сайт', 'dn'), 'копия главной', '12.12.2026', btn('Жалоба', 'btn--sec btn--sm', '', demo_t('черновик жалобы регистратору готов'))),
            ('<b>shop-romashkа.ru</b>', 'кириллическая «а»', pl('Почта настроена', 'wr'), 'MX есть, сайта нет', '08.12.2026', btn('Следить', 'btn--sec btn--sm', '', demo_t('домен под наблюдением'))),
            ('<b>shoproma-shka.ru</b>', 'дефис', pl('Припаркован', ''), 'реклама регистратора', '02.11.2026', btn('Следить', 'btn--sec btn--sm', '', demo_t('домен под наблюдением'))),
            ('<b>romashka-shop.ru</b>', 'перестановка', pl('Не занят', 'up'), '—', '—', btn('Купить первым', 'btn--sec btn--sm', '', demo_t('откроется регистратор')))]
    return gp('brand-protect', 'Похожие на ваш домены: опечатки, другие зоны, подмена букв. Каждый день смотрим новые регистрации и есть ли на них сайт, почта и сертификат.',
              [('Вариантов проверено', '148'), ('Занято', '11'), ('Опасных', '2', 'сайт-копия и почта', 'dn-t'), ('Новых за неделю', '1')],
              tcard('Похожие домены', ['Домен', 'Как похож', 'Состояние', 'Что там', 'Зарегистрирован', ''], rows),
              [('Почему опасно', '<p class="card__p">С похожего домена рассылают письма от вашего имени и принимают оплату за товары. Домен с настроенной почтой — повод предупредить клиентов.</p>')],
              ('Найти похожие', 'поиск запущен по 150 вариантам', 'search'), quota=('Вариантов в этом месяце', 9, 'bpQ', ''))


def p_a11y():
    rows = [('<b>/</b>', '94', pl('2 ошибки', 'wr'), 'нет подписи у поиска', '16.12, 09:00'), ('<b>/catalog</b>', '81', pl('7 ошибок', 'dn'), 'контраст цен 2,9:1', '16.12, 09:00'),
            ('<b>/checkout</b>', '72', pl('11 ошибок', 'dn'), 'поля без подписей, капча без звука', '16.12, 09:00'), ('<b>/contacts</b>', '100', pl('Без ошибок', 'up'), '—', '16.12, 09:00')]
    return gp('accessibility', 'Можно ли пользоваться сайтом без мыши, со скринридером и при слабом зрении. Проверяем по WCAG 2.2 и после каждой выкладки.',
              [('Средняя оценка', '87', 'из 100'), ('Страниц под проверкой', '4'), ('Ошибок', '20', 'из них критичных 6', 'dn-t'), ('Было неделю назад', '83', '+4 после выкладки')],
              tcard('Страницы', ['Страница', 'Оценка', 'Итог', 'Главное', 'Проверено'], rows, r=(1,)),
              [('Самая частая ошибка', '<p class="card__p"><b>Поле без подписи.</b> Скринридер читает «поле ввода» и не говорит, что вводить. Найдено на 3 страницах, 9 полей.</p><div class="card__f">' + btn('Показать поля', 'btn--sec btn--sm', '', demo_t('список полей с селекторами')) + '</div>')],
              ('Проверить страницу', 'проверка запущена, около минуты'), quota=('Страниц в этом месяце', 3, 'a11yQ', ''))


def p_agent():
    rows = [('Цена и наличие в разметке', pl('Есть', 'up'), 'schema.org Offer на 98% товаров'), ('Каталог открыт для ИИ-агентов', pl('Частично', 'wr'), 'robots.txt закрывает /catalog/?sort'),
            ('Доставка и сроки', pl('Нет', 'dn'), 'агент не находит стоимость доставки'), ('Оформление без капчи', pl('Нет', 'dn'), 'капча на шаге оплаты останавливает агента'),
            ('llms.txt', pl('Есть', 'up'), 'описание магазина и разделов')]
    return gp('agent-commerce', 'Сможет ли ИИ-агент покупателя найти товар, понять цену и доставку и дойти до оплаты. Проверяем как агент, без реальных заказов.',
              [('Готовность', '58%', 'средне', 'wr-t'), ('Проверок пройдено', '3 из 5'), ('Блокирует покупку', '2', 'доставка и капча', 'dn-t'), ('Последняя проверка', '14.12')],
              tcard('Что видит агент', ['Проверка', 'Итог', 'Подробно'], rows),
              [('Что дает исправление', '<p class="card__p">Агенты ищут товар по цене, наличию и сроку доставки. Без стоимости доставки магазин не попадет в сравнение.</p>')],
              ('Проверить магазин', 'проверка запущена, 3–5 минут'), quota=('Проверок в этом месяце', 1, 'acQ', ''))


def p_revenue():
    rows = [('Корзина', pl('Работает', 'up'), '0,8 с', '42 заказа/час', '—'), ('Оплата картой', pl('Сбой', 'dn'), '—', '0 за 12 мин', '≈ 31 000 ₽ под угрозой'),
            ('Форма заявки', pl('Работает', 'up'), '1,2 с', '6 заявок/час', '—'), ('Промокод', pl('Медленно', 'wr'), '3,4 с', '—', 'конверсия ниже на 9%')]
    return gp('revenue-guard', 'Следит за путями, которые приносят деньги: корзина, оплата, формы. Считает, сколько выручки под угрозой, пока путь не работает.',
              [('Под угрозой сейчас', '31 000 ₽', 'за 12 минут сбоя оплаты', 'dn-t'), ('Путей под охраной', '4'), ('Сбоев за месяц', '2'), ('Средний чек', '2 600 ₽', 'из настроек')],
              tcard('Пути выручки', ['Путь', 'Состояние', 'Ответ', 'Поток', 'Потери'], rows),
              [('Как считаем потери', '<p class="card__p">Средний чек × обычное число заказов в этот час × минуты сбоя. Средний чек и поток можно задать вручную или взять из Метрики.</p>' + '<div class="card__f">' + btn('Настроить расчет', 'btn--sec btn--sm', 'settings', demo_t('откроются средний чек и источник данных')) + '</div>')],
              ('Добавить путь', '', 'plus', 'data-sheet="path"'), gate='business')


def p_asa():
    tiers = [('Базовый', '490 ₽', '1 сайт, аудит раз в месяц'), ('Расширенный', '1 990 ₽', '5 сайтов, раз в неделю, история'), ('Агентский', '6 990 ₽', '30 сайтов, отчеты с вашим логотипом')]
    tt = ''.join(f'<li class="srow"><span class="srow__t"><b>{a} · {b} в месяц</b><span>{c}</span></span>{btn("Подключить", "btn--sec btn--sm", "", demo_t("откроется оплата дополнения «" + a + "»"))}</li>' for a, b, c in tiers)
    rows = [('robots.txt пускает GPTBot, ClaudeBot, YandexGPT', pl('Да', 'up')), ('llms.txt', pl('Нет', 'dn')), ('Разметка Organization и Product', pl('Частично', 'wr')), ('Ответы на частые вопросы на страницах', pl('Мало', 'wr'))]
    return gp('ai-search-auditor', 'Аудит сайта для поиска нейросетями: читают ли вас Алиса, YandexGPT и другие ассистенты и что исправить, чтобы вас цитировали.',
              [('Оценка для AI-поиска', '61', 'из 100', 'wr-t'), ('Страниц прочитано', '120'), ('Что исправить', '5'), ('Аудит', '01.12')],
              tcard('Итоги последнего аудита', ['Проверка', 'Итог'], rows),
              [('Дополнение к тарифу', f'<p class="card__p">AI Search Auditor оплачивается отдельно от тарифа, на любом из них. Цены — из продукта.</p><ul class="slist">{tt}</ul>')],
              ('Начать аудит', 'аудит запущен, отчет через 10 минут', 'search'))


def p_leads():
    rep = lambda: btn('Отчет', 'btn--sec btn--sm', 'file-text', demo_t('PDF-отчет для первого письма готов'))
    rows = [('<b>okna-sever.example</b>', pl('Горячий', 'dn'), 'Сертификат истек, нет версии для телефона', '78', rep()),
            ('<b>stom-ulybka.example</b>', pl('Теплый', 'wr'), 'Форма без ссылки на политику, нет описания', '46', rep()),
            ('<b>pekarnya-hleb.example</b>', pl('Холодный', 'off'), 'Долго отвечает', '8', rep())]
    return gp('leads', 'Загрузите список сайтов: покажем, у кого есть заметные проблемы, и поставим таких наверх. Для каждого готов отчет и черновик первого письма.',
              [('Проверено в списке', '48', 'из 48'), ('Горячих', '5', '', 'dn-t'), ('Теплых', '7'), ('Осталось в месяце', '252', 'из 300 на «Пионере»')],
              tcard('Очередь на письмо', ['Сайт', 'Группа', 'Главные проблемы', 'Балл', ''], rows, r=(3,)),
              [('Новый список', '<p class="card__p">CSV или TXT, до 500 строк и 2 МБ. Повторы уберем сами. Компании и контакты не ищем: список сайтов даете вы.</p><div class="card__f">' + btn('Выбрать файл', 'btn--sec btn--sm', 'file-text', demo_t('откроется выбор файла')) + '</div>')],
              ('Проверить список', 'список добавлен в очередь', 'search'), gate='starter')


def p_visual():
    rows = [('<b>/</b>', '1440 и 390', pl('Без изменений', 'up'), '0,4%', '16.12, 12:00'), ('<b>/catalog</b>', '1440', pl('Изменилась', 'wr'), '6,2%', '16.12, 12:00'),
            ('<b>/checkout</b>', '1440 и 390', pl('Сломалась верстка', 'dn'), '38%', '16.12, 12:00'), ('<b>/cart</b>', '1440 и 390', pl('Без изменений', 'up'), '1,1%', '16.12, 12:00'),
            ('<b>/delivery</b>', '1440', pl('Без изменений', 'up'), '0,2%', '16.12, 12:00')]
    return gp('visual', 'Скриншот страницы по расписанию сравниваем с эталоном. Если разница больше порога — пришлем оба снимка и отметим, где изменилось.',
              [('Страниц', '5'), ('Изменились', '2', 'за сутки', 'wr-t'), ('Порог', '5%', 'по умолчанию'), ('Снимков в день', '4', 'каждые 6 часов')],
              tcard('Страницы', ['Страница', 'Ширина', 'Итог', 'Разница', 'Снимок'], rows, r=(3,), right=btn('Обновить эталон', 'btn--sec btn--sm', 'refresh-cw', demo_t('эталон обновлен по последним снимкам'))),
              [('/checkout: что изменилось', '<div class="vdiff" role="img" aria-label="Пример: эталон и новый снимок, изменившаяся область выделена"><span>Эталон</span><span class="is-bad">Сейчас</span></div><p class="note">Кнопка «Оплатить» уехала под футер. Скорее всего, после выкладки в 11:40.</p>'),
               ('Настройки', fld('Порог разницы', sel(['2%', '5%', '10%'], 'Порог разницы', 1)) + fld('Не учитывать', inp('.banner, .price-timer', cls='mono'), 'Меняющиеся блоки: баннеры, таймеры'))],
              ('Добавить страницу', '', 'plus', 'data-sheet="vis"'))


def p_compliance():
    rows = [('Баннер согласия на cookie', pl('Есть', 'up'), '—'), ('Счетчики до согласия', pl('Нарушение', 'dn'), 'Метрика грузится до нажатия «Принять»'),
            ('Политика обработки ПДн', pl('Устарела', 'wr'), 'нет ссылки на 152-ФЗ в редакции 2025'), ('Формы с согласием', pl('2 из 3', 'wr'), 'форма «Перезвоните» без галочки согласия'),
            ('Данные хранятся в РФ', pl('Проверьте', ''), 'формы отправляют в сервис за рубежом')]
    return gp('compliance', 'Проверка сайта на требования закона о персональных данных: согласие на cookie, счетчики до согласия, политика и формы. Не юридическая консультация.',
              [('Нарушений', '1', 'счетчики до согласия', 'dn-t'), ('Предупреждений', '2'), ('Страниц проверено', '24'), ('Проверка', 'раз в неделю')],
              tcard('Что нашли', ['Требование', 'Итог', 'Где и что'], rows, right=btn('PDF для юриста', 'btn--sec btn--sm', 'download', demo_t('отчет со скриншотами скачан'))),
              [('Почему важно', '<p class="card__p">Штрафы за нарушения при обработке персональных данных выросли в 2025 году. Счетчик, который грузится до согласия, — самое частое нарушение.</p>'),
               ('Черновик политики', '<p class="card__p">Соберем черновик политики обработки ПДн по найденным формам и счетчикам. Проверьте с юристом.</p><div class="card__f">' + btn('Собрать черновик', 'btn--sec btn--sm', 'file-text', demo_t('черновик политики готов')) + '</div>')],
              ('Проверить сайт', 'проверка запущена, около 3 минут', 'search'))


def p_batch():
    rows = [('shop-romashka.ru', pl('200', 'up'), '24 дня', '1 редирект', '0,4 с'), ('romashka-blog.ru', pl('200', 'up'), '61 день', '—', '2,1 с'),
            ('old.romashka.ru', pl('301', 'wr'), 'нет', '3 редиректа', '1,4 с'), ('promo.romashka.ru', pl('Не отвечает', 'dn'), '—', '—', '—')]
    form = f'<form class="card" data-demo-save="Демо: проверка 4 адресов запущена"><div class="card__h"><h2>Новая проверка</h2></div>{fld("Адреса, по одному в строке", "<textarea class=" + chr(34) + "inp mono" + chr(34) + " rows=" + chr(34) + "5" + chr(34) + ">shop-romashka.ru" + chr(10) + "romashka-blog.ru" + chr(10) + "old.romashka.ru" + chr(10) + "promo.romashka.ru</textarea>", "До 100 адресов, можно вставить из Excel")}<fieldset class="pick"><legend>Что проверить</legend><div class="pick__g">{chk("Ответ", True)}{chk("SSL", True)}{chk("Редиректы", True)}{chk("Скорость", True)}{chk("DNS")}</div></fieldset><div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Проверить 4 адреса</button></div></form>'
    return gp('batch', 'Разовая проверка многих адресов: доступность, SSL, редиректы и скорость. Удобно перед переездом или для аудита клиента.',
              [('Адресов в последней', '4'), ('С ошибками', '2', '', 'dn-t'), ('Проверок за месяц', '6'), ('Хранится', k('hist', 14) + ' дней')],
              tcard('Последняя проверка, 16.12 в 10:20', ['Адрес', 'Ответ', 'SSL до конца', 'Редиректы', 'Скорость'], rows, right=btn('CSV', 'btn--sec btn--sm', 'download', demo_t('таблица скачана'))),
              [('Новая проверка', form.replace('<form class="card"', '<form').replace('<div class="card__h"><h2>Новая проверка</h2></div>', ''))],
              ('Новая проверка', 'форма справа', 'plus'))


def p_snapshot():
    tiers = [('Старт', 'для фрилансера'), ('Агентский', 'для агентства'), ('Сеть', 'для сети агентств')]
    tt = ''.join(f'<li class="srow"><span class="srow__t"><b>{a}</b><span>{b}</span></span>{btn("Подробнее", "btn--sec btn--sm", "", demo_t("откроется страница дополнения «" + a + "»"))}</li>' for a, b in tiers)
    rows = [('<b>stom-ulybka.ru</b>', pl('2 нарушения', 'dn'), '3,9 с', 'C', '15.12', btn('PDF', 'btn--sec btn--sm', 'download', demo_t('снимок сайта в PDF скачан'))),
            ('<b>okna-sever.ru</b>', pl('Норма', 'up'), '2,1 с', 'A', '12.12', btn('PDF', 'btn--sec btn--sm', 'download', demo_t('снимок сайта в PDF скачан')))]
    return gp('snapshot', 'Снимок сайта клиента одним отчетом: 152-ФЗ, скорость и безопасность. Для первой встречи или ежемесячного отчета клиенту.',
              [('Снимков за месяц', '7'), ('Клиентов', '5'), ('С нарушениями 152-ФЗ', '3', '', 'dn-t'), ('Средняя скорость', '2,8 с')],
              tcard('Снимки', ['Сайт', '152-ФЗ', 'Скорость', 'Безопасность', 'Дата', ''], rows),
              [('Дополнение для агентств', f'<p class="card__p">Оплачивается отдельно от тарифа. Три уровня, цены на странице дополнения.</p><ul class="slist">{tt}</ul>')],
              ('Новый снимок', 'снимок сайта запущен, около 5 минут', 'camera'))


def v_prod():  # запасной экран первого входа для продукта без своего экрана
    return f'''{ph('<span data-prod-t>Продукт</span>', '<span data-prod-d></span>', f'<a class="btn btn--sec" data-prod-a href="{SITE}">{ico("external-link", "ico ico--sm")}Справка о продукте</a>', crumb=go("products", "Все разделы", ""))}
<div class="empty"><h2>Экран готовится</h2><p>Продукт работает на сайте, в кабинете его экран появится позже.</p></div>'''


PUSH_EV = [('fail', 'Сбои и восстановления', True), ('term', 'Сроки SSL и доменов', True), ('pay', 'Оплата и лимиты', False), ('team', 'Действия команды', False)]


def push_card():
    """Push в браузере: все состояния разрешения — не спрашивали, разрешено, запрещено, не поддерживается."""
    evs = ''.join(chk(t, on) for _, t, on in PUSH_EV)
    return f'''<div class="card push-c" data-min="starter" data-push-card><div class="push-c__h"><span class="ch__ic">{ico("bell-ring")}</span><div class="push-c__t"><h2>Push в браузере {new()}</h2>
<p class="card__p">Всплывает на компьютере, даже когда вкладка кабинета закрыта. Удобно как второй канал к Telegram.</p></div>{lock("starter")}</div>
<div class="unlock-only">
<div data-push-when="default"><div class="push-c__a">{btn("Включить в этом браузере", "btn--primary btn--sm", "bell", "data-push-open")}<span class="note">Браузер один раз спросит разрешение</span></div></div>
<div data-push-when="granted" hidden><p class="push-c__s"><span class="pill pill--up">Включены</span> в этом браузере · <span data-push-ua>Chrome</span></p>
<fieldset class="pick"><legend>Что присылать</legend><div class="pick__g">{evs}</div></fieldset>
<div class="push-c__a">{btn("Отправить тестовое", "btn--sec btn--sm", "send", "data-push-test")}{btn("Выключить", "btn--ghost btn--sm", "bell-off", "data-push-off")}</div></div>
<div data-push-when="denied" hidden><div class="bn bn--warn">{ico("alert-triangle")}<div class="bn__t"><b>Браузер запретил уведомления для enterno.io</b>Нажмите на значок слева от адреса сайта, в пункте «Уведомления» выберите «Разрешить» и вернитесь сюда.</div></div>
<div class="push-c__a">{btn("Я разрешил, проверить", "btn--sec btn--sm", "refresh-cw", "data-push-recheck")}</div></div>
<div data-push-when="unsupported" hidden><div class="bn bn--info">{ico("smartphone")}<div class="bn__t"><b>Этот браузер не показывает push</b>На iPhone и iPad: «Поделиться» → «На экран Домой», откройте кабинет с иконки и включите здесь. Или подключите Telegram и MAX: они работают везде.</div></div></div>
</div></div>'''


def v_alerts():
    rows = ''
    for key, n, d, on, m, kind in CHANNELS:
        ic = build.logo(key, 20) if kind == 'logo' else ico(key)
        mm = f' data-min="{m}"' if m else ''
        right = (f'<span class="pill pill--up">Подключен</span>{btn("Тест", "btn--sec btn--sm", "", f"data-load=\"Тестовое уведомление отправлено в {n}\"")}' if on == 'on'
                 else f'{lock(m) if m else ""}{new() if kind == "new" else ""}<span class="unlock-only">{btn("Подключить", "btn--sec btn--sm", "", f'data-sheet="ch-{cab_sheets.ch_id(n)}"')}</span>')
        rows += f'<li class="ch"{mm}><span class="ch__ic">{ic}</span><span class="ch__t"><b>{n}</b><span>{d}</span></span>{right}</li>'
    t_ch = f'''<div class="bn bn--warn">{ico("alert-triangle")}<div class="bn__t"><b>Telegram — единственный мессенджер</b>Если он будет недоступен, тревоги придут только на почту. Включите push в браузере или подключите Slack.</div></div>
{push_card()}
<ul class="grid g2 chs">{rows}</ul><p class="note">Еще: Jira, Google Chat, Splunk On-Call, Битрикс24-задачи — {lnk_t("все 14 интеграций", "откроется список интеграций")}.</p>'''
    rules = [('<b>Магазин: все сбои</b><br><span class="mut">мониторы группы «Магазин»</span>', 'Сбой, восстановление', 'Критично', 'Telegram сразу, почта через 5 мин', sw("Правило «Магазин: все сбои»", True)),
             ('<b>Сроки SSL и доменов</b><br><span class="mut">все активы</span>', 'SSL и домен истекают', 'Предупреждение', 'Почта за 30, 14, 7, 1 день', sw("Правило «Сроки»", True)),
             ('<b>Изменения DNS и заголовков</b><br><span class="mut">критичность высокая</span>', 'Изменение DNS, заголовков, новый сертификат', 'Предупреждение', 'Telegram, раз в час сводкой', sw("Правило «Изменения»", True))]
    ev = ['Сбой монитора', 'Восстановление', 'Замедление', 'SSL истекает', 'Домен истекает', 'Изменение DNS', 'Изменение заголовков', 'Новый сертификат CT', 'Cron-задача молчит', 'Синтетика упала']
    form = f'''<form class="card" data-demo-save="Демо: правило сохранено"><div class="card__h"><h2>Новое правило</h2></div>
<div class="grid g2 fgrid">{fld("Название", inp("", "Например, Блог: только полный сбой"))}{fld("Для чего", sel(["Все мониторы", "Группа «Магазин»", "Группа «Блог»", "Выбрать мониторы"], "Область правила"))}</div>
<fieldset class="pick"><legend>События</legend><div class="pick__g">{"".join(chk(x, i < 2) for i, x in enumerate(ev))}</div></fieldset>
<div class="grid g3 fgrid">{fld("Минимальная важность " + qi("Важность", "Информация — изменения и сводки. Предупреждение — сроки и замедления. Критично — сайт не отвечает."), sel(["Информация", "Предупреждение", "Критично"], "Минимальная важность", 2))}
{fld("Сообщать", sel(["Сразу", "Через 5 минут", "Через 15 минут", "Через 1 час", "Через 2 часа"], "Когда сообщать"), "Если за это время все наладится, не побеспокоим")}
{fld("Не чаще", sel(["Без паузы", "Раз в 5 минут", "Раз в 15 минут", "Раз в час", "Раз в 6 часов"], "Пауза между сообщениями", 2))}</div>
<fieldset class="pick"><legend>Каналы</legend><div class="pick__g">{chk("Почта", True)}{chk("Telegram", True)}{chk("Slack")}{chk("Битрикс24")}<label data-min="pro"><input type="checkbox" disabled> Вебхук {lock("pro", "span")}</label></div></fieldset>
<ul class="slist">{setrow("Повторять, пока не подтвердят", "каждые 15 минут, до 4 раз", sw("Повторять уведомление", True))}
{setrow("Открывать инцидент", "с важностью «Критично», видно команде и на статус-странице", sw("Открывать инцидент", True))}
{setrow("Склеивать сигналы", "одно сообщение на актив, а не на каждую проверку", sel(["По активу", "По правилу"], "Как склеивать"))}</ul>
<div class="card__f">{btn("Отправить тест", "btn--sec btn--sm", "send", 'data-load="Тест по правилу отправлен в почту и Telegram"')}<button type="submit" class="btn btn--primary btn--sm">Сохранить правило</button></div></form>'''
    t_ru = tcard("Правила", ["Правило", "События", "От важности", "Куда и когда", "Вкл."], rules) + f'<div class="sec">{form}</div>'
    t_q = f'''<div class="grid g2"><div class="card"><div class="card__h"><h2>Тихие часы {qi("Тихие часы", "Ночью приходят только тревоги о полном сбое сайта. Остальное — утром одной сводкой.")}</h2>{sw("Тихие часы", True)}</div>
<div class="grid g2 fgrid">{fld("С", sel(["22:00", "23:00", "00:00"], "Начало тихих часов", 1))}{fld("До", sel(["07:00", "08:00", "09:00"], "Конец тихих часов", 1))}</div>
<ul class="slist">{setrow("Пропускать критичные", "полный сбой сайта будит в любое время", sw("Критичные в тихие часы", True))}{setrow("Выходные", "суббота и воскресенье целиком как тихие часы", sw("Тихие выходные"))}</ul></div>
<div class="card"><div class="card__h"><h2>Повторы и эскалация</h2></div><ul class="slist">
{setrow("Повтор, пока не подтвердят", "каждые 15 минут", sw("Повтор уведомлений"))}
<li class="srow" data-min="pro"><span class="srow__t"><b>Цепочка дежурных</b><span>Анна → через 10 минут Борис → через 20 минут звонок</span></span>{lock("pro")}</li>
{setrow("Сводка утром", "в 09:00 все, что было ночью, одним письмом", sw("Утренняя сводка", True))}</ul></div></div>'''
    t = [('ch', 'Каналы <span class="cnt">2</span>', t_ch), ('ru', 'Правила <span class="cnt">3</span>', t_ru), ('q', 'Тихие часы и повторы', t_q), ('when', 'Что и когда придет', t_life())]
    return f'''{ph('Уведомления', 'Куда и когда сообщать о сбоях: каналы, правила по событиям, тихие часы.')}
{hint("alerts-test", "Проверьте канал до сбоя.", "Кнопка «Тест» отправит пробное сообщение: если оно не пришло, вы узнаете об этом сейчас, а не ночью во время аварии.")}
{tabs_open("al", "Разделы уведомлений", t)}{t_ch}{tabs_close("al", t)}'''


def v_status():
    comp = [('Сайт', 'up', [('Главная', 'shop-romashka.ru'), ('Каталог', 'shop-romashka.ru/catalog')]),
            ('Корзина и оплата', 'dn', [('Корзина', 'api.shop-romashka.ru'), ('Оплата', 'синтетика «Оформление заказа»')]),
            ('Почта', 'up', [('Отправка писем', 'mail.shop-romashka.ru:587')])]
    stt = {'up': ('up', 'Работает'), 'dn': ('wr', 'Частичный сбой')}
    tree = '<ul class="tree">' + ''.join(f'<li><div class="tree__r"><span class="grip" aria-hidden="true">{ico("grip-vertical", "ico ico--sm")}</span><b>{g}</b>{pl(stt[s][1], stt[s][0])}</div><ul>' + ''.join(f'<li><div class="tree__r"><span>{a}</span><span class="mut">{b}</span></div></li>' for a, b in ch) + '</ul></li>' for g, s, ch in comp) + '</ul>'
    msgs = tlx([('14:11', 'wr', 'Корзина работает с перебоями', 'Исследуем · компонент «Корзина» · 214 подписчиков получили письмо'),
                ('03.12', 'ok', 'Сайт недоступен 2 минуты', 'Решено · после выкладки'), ('20.12, 01:00', '', 'Плановые работы: переезд базы', 'Запланировано · час, сайт может открываться медленно')])
    new_m = f'''<form class="card" data-demo-save="Демо: сообщение опубликовано"><div class="card__h"><h2>Новое сообщение</h2></div><div class="grid g2 fgrid"><label class="fld fld--wide"><span>Заголовок</span>{inp("Корзина работает с перебоями")}</label>{fld("Состояние", sel(["Исследуем", "Нашли причину", "Наблюдаем", "Решено"], "Состояние сообщения"))}</div>
{fld("Текст для клиентов", '<textarea class="inp" rows="3">Часть заказов не оформляется. Уже чиним, следующее обновление в 14:40.</textarea>')}
<fieldset class="pick"><legend>Компоненты</legend><div class="pick__g">{chk("Корзина", True)}{chk("Оплата")}{chk("Сайт")}</div></fieldset>
<div class="card__f">{chk("Отправить подписчикам", True)}<button type="submit" class="btn btn--primary btn--sm">Опубликовать</button></div></form>'''
    page = f'''<div class="grid g-main"><div class="card"><div class="card__h"><h2>status.shop-romashka.ru</h2>{pl("Частичный сбой", "wr")}</div>
<dl class="dl"><dt>Компоненты</dt><dd>Сайт, Корзина и оплата, Почта</dd><dt>Подписчики</dt><dd>180, по почте</dd><dt>Сейчас показано</dt><dd>«Корзина работает с перебоями»</dd><dt>Просмотров за 30 дней</dt><dd>3 120</dd></dl>
<div class="card__f"><a class="btn btn--sec btn--sm" href="status-client.html">{ico("external-link", "ico ico--sm")}Открыть страницу</a>{btn("Сообщить о сбое", "btn--primary btn--sm", "megaphone", 'data-tab="tb-st-msg"')}</div></div>
{card("Подписчики", '<p class="card__p">Клиенты подписываются по почте и узнают о сбое и восстановлении сами.</p><ul class="lim"><li><span class="lim__r">Почта<b>180</b></span><span class="meter"><i style="width:100%"></i></span></li></ul><p class="note">Подписка через Telegram ' + new() + '</p>', btn("CSV", "btn--sec btn--sm", "download", 'data-min="pro" data-why="Выгрузка подписчиков"'))}</div>'''
    look = f'''<div class="grid g2"><form class="card" data-demo-save><div class="card__h"><h2>Страница</h2></div><div class="grid g2 fgrid"><label class="fld fld--wide"><span>Заголовок</span>{inp("Ромашка: статус сервисов")}</label><label class="fld fld--wide"><span>Адрес на enterno.io</span>{inp("romashka", cls="mono")}<small>enterno.io/status/romashka</small></label>
{fld("Язык", sel(["Русский", "English"], "Язык страницы"))}{cpick("st-acc", "Цвет акцента", "#2e7d32", "Ромашка: статус сервисов", "Подписаться")}</div>{fld("Описание", '<textarea class="inp" rows="2">Работа сайта, корзины и почты магазина Ромашка.</textarea>')}
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>
<div class="card"><div class="card__h"><h2>Брендинг и домен</h2></div><ul class="slist">
<li class="srow srow--up">{up("st-logo", "Логотип", "PNG или SVG до 200 КБ. Страница бывает светлой и темной: проверьте оба превью", "png,svg", "PNG или SVG", 200)}{up("st-fav", "Фавикон", "PNG, ICO или SVG, квадрат от 32×32 до 512×512, до 100 КБ", "png,ico,svg", "PNG, ICO или SVG", 100, "fav")}</li>
<li class="srow" data-min="pro"><span class="srow__t"><b>Без подписи Enterno</b><span>убрать «Работает на Enterno.io»</span></span>{lock("pro")}<span class="unlock-only">{sw("Без подписи Enterno", True)}</span></li>
<li class="srow" data-min="business"><span class="srow__t"><b>Свой домен</b><span>status.shop-romashka.ru: CNAME на status.enterno.io</span></span>{lock("business")}<span class="unlock-only">{pl("Подключен", "up")}</span></li>
<li class="srow" data-min="business"><span class="srow__t"><b>Свой CSS</b><span>полностью в стиле сайта</span></span>{lock("business")}</li>
{setrow("Ссылка «Сделано на Enterno»", "приводит к вам новых клиентов по реферальной программе", sw("Ссылка на Enterno", True))}</ul></div></div>'''
    t = [('page', 'Страница', page), ('comp', 'Компоненты', card("Компоненты", tree + '<p class="note">Порядок меняется перетаскиванием. Компонент берет состояние из своих мониторов; худший определяет группу.</p>', btn("Добавить компонент", "btn--sec btn--sm", "plus", 'data-sheet="comp"'))),
         ('msg', 'Сообщения о сбоях', f'<div class="grid g-main">{card("История", msgs)}{new_m}</div>'), ('look', 'Оформление и домен', look), ('badge', 'Бейджи', t_badge())]
    return f'''{ph('Статус-страницы', 'Публичная страница, где клиенты видят, работает ли сервис, и подписываются на новости о сбоях.', btn("Новая страница", "btn--sec", "plus", 'data-sheet="stp"') + new())}
{tabs_open("st", "Разделы статус-страницы", t)}{page}{tabs_close("st", t)}'''


SC_NAME = {'monitors:read': 'Чтение мониторов', 'monitors': 'Управление мониторами', 'check': 'Разовые проверки',
           'ssl': 'Проверка SSL', 'dns': 'Проверка DNS', 'ping': 'Пинг', 'ip': 'Данные об IP', 'webhook': 'Вебхуки'}
EV_NAME = {'monitor.down': 'Сбой', 'monitor.up': 'Восстановление', 'monitor.degraded': 'Работает с ошибками', 'monitor.paused': 'Пауза',
           'ssl.expiring': 'SSL скоро истекает', 'ssl.expired': 'SSL истек', 'ssl.chain_changed': 'Сменился сертификат',
           'domain.expiring': 'Домен скоро истекает', 'domain.expired': 'Домен истек', 'visual.changed': 'Страница изменилась',
           'ct.certificate_issued': 'Выпущен новый сертификат'}


def codes(cs, names, desc):
    """Права ключа или события вебхука в таблице: понятное название с подсказкой, под ним код из API."""
    return '<ul class="codes">' + ''.join(f'<li>{term(names[c], desc[c])}<span class="mono mut">{c}</span></li>' for c in cs) + '</ul>'


def v_api():
    keys = [('<b>Сайт, бейдж статуса</b>', '<span class="mono">ent_••••3f2a</span>', 'monitors:read', 'любой', '38', '5 минут назад'),
            ('<b>CI, создание мониторов</b>', '<span class="mono">ent_••••91c0</span>', 'monitors, check', '<span class="mono">203.0.113.0/24</span>', '4', 'вчера')]
    keys = [r + (f'<button type="button" class="ibtn" aria-label="Действия с ключом {r[0][3:-4]}" data-tip="Ротация, выключить, удалить" {demo_t("меню: ротация, выключить, права и IP, удалить")}>{ico("more-horizontal")}</button>',) for r in keys]
    sc = [('monitors:read', 'Читать мониторы, их состояние и историю, выгружать данные'), ('monitors', 'Создавать, менять, ставить на паузу и удалять мониторы'),
          ('check', 'Запускать разовую проверку сайта'), ('ssl', 'Проверять SSL-сертификат'), ('dns', 'Проверять DNS-записи'),
          ('ping', 'Пинговать узел'), ('ip', 'Узнавать данные об IP-адресе'), ('webhook', 'Управлять вебхуками')]
    keys = [r[:2] + (codes(r[2].split(', '), SC_NAME, dict(sc)),) + r[3:] for r in keys]
    dchk = lambda code, d, on: f'<label class="pick__d"><input type="checkbox"{" checked" if on else ""}><span><span class="mono">{code}</span><small>{d}</small></span></label>'
    kform = f'''<form class="card" data-demo-save="Демо: ключ создан, он показывается один раз"><div class="card__h"><h2>Новый ключ</h2><span class="mut">2 из 5 на тарифе</span></div><div class="grid g2 fgrid">{fld("Название", inp("", "Для чего ключ"))}{fld("Разрешенные IP", inp("", "Любые, или 203.0.113.0/24"), "Через запятую, можно подсети")}</div>
<fieldset class="pick"><legend>Права {qi("Права", "Выдайте ключу только то, что ему нужно. Ключ для бейджа на сайте должен только читать.")}</legend><div class="pick__g pick__g--d">{"".join(dchk(c_, d_, i == 0) for i, (c_, d_) in enumerate(sc))}</div></fieldset>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Создать ключ</button></div></form>'''
    ev = [('monitor.down', 'Монитор перестал отвечать: сбой подтвержден из двух точек'), ('monitor.up', 'Монитор снова работает, в событии длительность сбоя'),
          ('monitor.degraded', 'Работает, но медленно или с ошибками на части проверок'), ('monitor.paused', 'Монитор поставили на паузу или сняли с нее'),
          ('ssl.expiring', 'Сертификат истекает: за 30, 14, 7, 3 и 1 день'), ('ssl.expired', 'Сертификат истек, браузеры показывают предупреждение'),
          ('ssl.chain_changed', 'Сменился сертификат или цепочка: перевыпуск, другой центр сертификации'), ('domain.expiring', 'Срок регистрации домена подходит к концу'),
          ('domain.expired', 'Регистрация домена закончилась'), ('visual.changed', 'Страница изменилась сильнее порога, к событию приложены оба снимка'),
          ('ct.certificate_issued', 'На ваш домен выпущен новый сертификат: видно в журналах CT')]
    hooks = [('<b>Основной</b><br><span class="mono mut">https://hooks.example.ru/••••</span>', pl('Активен', 'up'), '{EVH1}', btn("Тест", "btn--sec btn--sm", "", 'data-load="Тестовое событие доставлено: 200 за 0,2 с"')),
             ('<b>CRM</b><br><span class="mono mut">https://crm.example.ru/••••</span>', pl('Ошибки: 3', 'dn'), '{EVH2}', btn("Журнал", "btn--sec btn--sm", "", 'data-go="logs"'))]
    evd = dict(ev)
    hooks = [tuple(c.replace('{EVH1}', codes(['monitor.down', 'monitor.up', 'ssl.expiring', 'domain.expiring', 'ct.certificate_issued'], EV_NAME, evd))
                    .replace('{EVH2}', codes(['visual.changed'], EV_NAME, evd)) if isinstance(c, str) else c for c in h) for h in hooks]
    hform = f'''<form class="card" data-demo-save="Демо: вебхук добавлен, отправили тестовое событие"><div class="card__h"><h2>Новый вебхук</h2><span class="mut">лимит <span data-k="wh">20</span></span></div><div class="grid g2 fgrid">{fld("Название", inp("", "Например, CRM"))}{fld("Адрес", inp("", "https://"))}
{fld("Секрет для подписи", inp("", "Не короче 16 символов", "password"), "Подпись HMAC-SHA256 в X-Enterno-Signature")}</div>
<fieldset class="pick"><legend>События {qi("События", "Вебхук получит POST с JSON на каждое отмеченное событие. Поле event — код события, data — подробности.")}</legend><div class="pick__g pick__g--d">{"".join(dchk(c_, d_, i < 2) for i, (c_, d_) in enumerate(ev))}</div></fieldset>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Создать вебхук</button></div></form>'''
    t_k = f'''<div class="grid g3">{kp("Запросов сегодня", '38 <span class="mut kpi__of">из <span data-k="api">200</span></span>')}{kp("Ключей", "2 из 5")}{kp("Ошибок 4xx за сутки", "0")}</div>
<div class="sec">{tcard("Ключи", ["Название", "Ключ", "Права", "IP", "Сегодня", "Последний запрос", ""], keys, r=(4,), note="Полный ключ показываем один раз при создании. Ротация выдает новый ключ, старый работает еще 24 часа.")}</div><div class="sec">{kform}</div>'''
    t_h = f'<div data-min="pro" data-why="Вебхуки"><div class="bn bn--info">{ico("lock")}<div class="bn__t"><b>Вебхуки — с тарифа «Штурман»</b>На «Разведчике» один вебхук на события сбоя и восстановления.</div><div class="bn__a">{lock("pro")}</div></div>{tcard("Вебхуки", ["Вебхук", "Состояние", "События", ""], hooks)}<div class="sec">{hform}</div></div>'
    t_m = f'''<div class="grid g2">{card("MCP-сервер", '<p class="card__p">Подключите кабинет к ИИ-агенту в редакторе кода: агент запустит проверки (SSL, DNS, скорость, редиректы и другие) и будет вести мониторы: смотреть, создавать, менять, ставить на паузу. Что ему можно, решают права ключа.</p>' + code('{"mcpServers":{"enterno":{"url":"https://enterno.io/mcp","headers":{"Authorization":"Bearer ent_••••"}}}}', "JSON"))}
{card("IP-адреса мониторинга", '<p class="card__p">Добавьте в белый список файрвола, чтобы проверки не блокировались.</p><div class="card__f">' + go("ips", "Список адресов", "btn btn--sec btn--sm") + '</div>')}</div>'''
    t = [('k', 'Ключи', t_k), ('h', 'Вебхуки', t_h), ('m', 'MCP и адреса', t_m)]
    return f'''{ph('API и вебхуки', 'Ключи для API v4, подписки на события и журнал доставки.', go("logs", "Журнал доставки", "btn btn--sec") + f'<a class="btn btn--sec" href="{SITE}/api-docs">{ico("book-open", "ico ico--sm")}Документация</a>')}
{tabs_open("api", "Разделы API", t)}{t_k}{tabs_close("api", t)}'''


def v_team():
    # ── участники (данные вымышленные) ──
    shield_on = f'<span class="pill pill--up">{ico("shield-check", "ico ico--sm")}Включена</span>'
    ALL, PRO, BIZ = 'trial starter pro business', 'trial pro business', 'business'
    M = [  # буква, класс, имя, почта, подпись, роль, доступ, 2FA, был, фильтр, набор для формы доступа, на каких аккаунтах
        ('А', '', 'Анна', 'anna@example.ru', 'вы', 'Владелец', 'Все мониторы', True, 'сейчас', 'edit', '', ALL),
        ('Б', 'av--b', 'Борис', 'boris@example.ru', 'дежурит ночью', 'Администратор', 'Все мониторы', True, '2 часа назад', 'edit', 'who=Борис;scope=Все мониторы', ALL),
        ('В', 'av--c', 'Вера', 'vera@example.ru', '', 'Участник', 'Группы «Магазин», «Блог»', False, 'вчера', 'edit no2fa', 'who=Вера;scope=Выбранные группы;grp=Магазин|Блог', PRO),
        ('Г', 'av--b', 'Глеб', 'gleb@studio-les.example', 'подрядчик, студия «Лес»', 'Участник', 'Тег «оплата»', True, '3 дня назад', 'edit', 'who=Глеб;scope=Выбранные теги;tags=оплата', BIZ),
        ('Д', 'av--c', 'Дарья', 'buh@example.ru', '', 'Бухгалтерия', 'Только оплата', False, '12 дней назад', 'view no2fa', '', PRO),
        ('И', '', 'Илья', 'ilya@sever-audit.example', 'внешний аудит', 'Аудитор', 'Только выгрузки отчетов', True, 'выгрузка 12.12', 'view', '', BIZ),
    ]
    roles = ['Администратор', 'Участник', 'Наблюдатель', 'Аудитор', 'Бухгалтерия']
    mrows = ''
    for a, c, n, em, sub, r, acc, tfa, seen, flt, pre, shw in M:
        who = f'<span class="who"><span class="av {c}">{a}</span><span><b>{n}{'<span class="who__s">, ' + sub + '</span>' if sub else ""}</b><span class="mut">{em}</span></span></span>'
        role = r if r == 'Владелец' else sel(roles, f"Роль: {n}", roles.index(r))
        tf = shield_on if tfa else f'<span class="pill pill--wr">{ico("shield-x", "ico ico--sm")}Нет</span> <button type="button" class="lnk" data-toast="{n} получит письмо: как включить 2FA за 2 минуты">Напомнить</button>'
        acts = ''
        if pre:
            acts += f'<button type="button" class="ibtn" aria-label="Изменить доступ: {n}" data-tip="Изменить доступ" data-sheet="access" data-sheet-set="{pre}" data-min="pro" data-why="Доступ по группам и тегам">{ico("key-round")}</button>'
        if r != 'Владелец':
            acts += f'<button type="button" class="ibtn" aria-label="Убрать {n} из команды" data-tip="Убрать из команды" data-confirm="member">{ico("x")}</button>'
        mrows += f'<tr data-tm="{flt}" data-show="{shw}"><td>{who}</td><td>{role}</td><td class="tm-acc">{acc}</td><td>{tf}</td><td><span class="mut">{seen}</span></td><td class="r"><span class="tm-a">{acts}</span></td></tr>'
    mf = (f'<div class="seg seg--wrap" role="group" aria-label="Показать участников" data-tm-f>'
          f'<button type="button" aria-pressed="true" data-v="">Все</button>'
          f'<button type="button" aria-pressed="false" data-v="edit">Правят</button>'
          f'<button type="button" aria-pressed="false" data-v="view">Только смотрят</button>'
          f'<button type="button" aria-pressed="false" data-v="no2fa">Без 2FA</button></div>')
    t_m = (f'<div class="grid g4 tm-k">{kp("Участники", "<span data-k=" + chr(34) + "team" + chr(34) + ">3</span> из <span data-k=" + chr(34) + "teamL" + chr(34) + ">5</span>", "коллег, владелец не в счет")}'
           f'<div data-show="trial pro business">{kp("Без 2FA", "2", "Вера и Дарья", "dn-t")}</div><div data-show="starter">{kp("Без 2FA", "0", "у всех включена")}</div>{kp("Оповещения без входа", "4", "места не занимают")}{kp("Ждут ответа", "1", "приглашение, еще одно истекло")}</div>'
           f'<div class="card card--tbl"><div class="card__h"><h2>Участники</h2>{mf}</div>'
           f'<div class="tbl-w"><table class="tbl tbl--tm"><thead><tr><th>Участник</th><th>Роль</th><th>Доступ</th><th>2FA</th><th>Был в кабинете</th><th><span class="sr-only">Действия</span></th></tr></thead><tbody>{mrows}</tbody></table></div>'
           f'<p class="note pad" data-tm-none hidden>Никого по этому фильтру.</p><p class="sr-only" aria-live="polite" data-tm-live></p>'
           f'<p class="note pad">Доступ «Группы» и «Тег» — участник видит и правит только эти мониторы, их инциденты и отчеты (с тарифа «Штурман», новое). Аудитор в кабинет не входит, только выгружает отчеты, но место занимает. Данные вымышленные.</p></div>')

    # ── оповещения без входа ──
    rc = [('Олег, директор', 'Почта', 'oleg@example.ru', 'Только критичные сбои, утренняя сводка', 'Все мониторы', True),
          ('Чат «Ромашка: разработка»', 'Telegram', '@romashka_dev', 'Сбои и восстановления', 'Группа «Магазин»', True),
          ('Охрана офиса', 'Звонок и SMS ' + new(), '+7 ••• •••-••-12', 'Только критичные сбои', 'Тег «ночь»', True),
          ('Поддержка хостинга', 'Почта', 'support@hoster.example', 'Сбои и восстановления', 'Тег «сервер»', False)]
    rrows = [(f'<b>{n}</b>', f'{ch}<br><span class="mut">{ad}</span>', f'{w}<br><span class="mut">{sc}</span>',
              (f'<span class="pill pill--up">Подтвержден</span>' if ok else f'<span class="pill pill--wr">Ждет подтверждения</span> <button type="button" class="lnk" data-toast="Ссылку для подтверждения отправили снова">Отправить снова</button>'),
              f'<button type="button" class="ibtn" aria-label="Удалить получателя: {n}" data-tip="Удалить получателя" data-undo="Получатель «{n}» удален">{ico("x")}</button>') for n, ch, ad, w, sc, ok in rc]
    t_r = (f'<div class="bn bn--info">{ico("bell-ring")}<div class="bn__t"><b>Тревоги без кабинета {new()}</b>Директору, охране или подрядчику не нужен вход: они получают только выбранные тревоги по почте, в Telegram или звонком и места в команде не занимают. Почту и телефон подтверждаем, в каждом сообщении есть ссылка «Отписаться».</div></div>'
           + tcard("Оповещения без входа", ["Получатель", "Канал", "Что получает", "Статус", ""], rrows,
                   btn("Добавить получателя", "btn--sec btn--sm", "plus", 'data-sheet="recip"'), r=(4,)))

    # ── приглашения ──
    inv = [('dmitry@example.ru', 'Участник<br><span class="mut">группа «Магазин»</span>', '14.12', '<span class="mut">через 5 дней</span>',
            btn("Отправить снова", "btn--sec btn--sm", "", demo_t("приглашение отправлено снова, срок — 7 дней")) + btn("Отозвать", "btn--ghost btn--sm", "", 'data-undo="Приглашение отозвано"')),
           ('ivan@studio-les.example', 'Наблюдатель<br><span class="mut">тег «оплата»</span>', '05.12', '<span class="pill pill--dn">Истекло</span>',
            btn("Отправить снова", "btn--sec btn--sm", "", demo_t("новое приглашение отправлено, срок — 7 дней")) + btn("Удалить", "btn--ghost btn--sm", "", 'data-undo="Приглашение удалено"'))]
    accs = ['Все мониторы', 'Группа «Магазин»', 'Группа «Блог»', 'Тег «оплата»', 'Тег «ночь»']
    iform = f'''<form class="card" data-demo-save="Демо: приглашения отправлены"><div class="card__h"><h2>Пригласить</h2></div><div class="tm-if">{fld("Почта", '<textarea class="inp inp--ta" rows="2" placeholder="colleague@company.ru, second@company.ru" aria-describedby="tm-if-h"></textarea>', '<span id="tm-if-h">Можно несколько адресов через запятую</span>')}{fld("Роль", sel(roles, "Роль приглашенного", 1))}<div data-show="trial pro business">{fld("Доступ", sel(accs, "Доступ приглашенного"))}</div><div data-show="starter">{fld("Доступ", sel(accs[:1], "Доступ приглашенного"), "Группы и теги — с тарифа «Штурман»")}</div></div>
<div class="card__f"><button type="submit" class="btn btn--primary">{ico("user-plus", "ico ico--sm")}Пригласить</button><span class="note">Ссылка в письме одноразовая и действует 7 дней. {go("invite", "Как выглядит приглашение")}</span></div></form>'''
    ilink = card("Ссылка-приглашение " + new(), f'<p class="card__p">Для чата команды: по ссылке регистрируются с ролью «Наблюдатель», каждый один раз. Ссылка живет 24 часа, ее можно отозвать.</p><div class="copyrow">{fld("Ссылка", chr(60) + "input class=" + chr(34) + "inp mono" + chr(34) + " readonly value=" + chr(34) + "https://enterno.io/join/7Kq2-mW9x" + chr(34) + ">")}</div>'
                 f'<div class="card__f">{btn("Скопировать", "btn--sec btn--sm", "copy", 'data-toast="Ссылка скопирована"')}{btn("Отозвать ссылку", "btn--ghost btn--sm", "link-2-off", 'data-undo="Ссылка отозвана, по ней больше не войти"')}</div>')
    idom = card("Вход по домену почты " + new(), f'<ul class="slist">{setrow("Пускать коллег с почтой @romashka.ru", "Сначала подтвердите домен записью в DNS. Дальше зарегистрировавшийся с рабочей почтой попадает в команду наблюдателем, каждого нового подтверждает администратор.", sw("Пускать коллег с почтой @romashka.ru"))}</ul>')
    t_inv = (tcard("Ожидают ответа", ["Почта", "Роль и доступ", "Отправлено", "Истекает", ""], inv)
             + f'<div class="grid g-main sec"><div class="stack">{iform}</div><div class="stack">{ilink}{idom}</div></div>')

    # ── дежурства ──
    days = [('Пн', '14.12', 'Анна', 'Борис'), ('Вт', '15.12', 'Вера', 'Борис'), ('Ср', '16.12', 'Анна', 'Борис'), ('Чт', '17.12', 'Вера', 'Глеб'),
            ('Пт', '18.12', 'Анна', 'Глеб'), ('Сб', '19.12', 'Вера, вместо Глеба', 'Борис'), ('Вс', '20.12', 'Анна', 'Борис')]
    drows = ''.join(f'<tr{" class=" + chr(34) + "is-today" + chr(34) if dd == "16.12" else ""}><th scope="row">{dw}, {dd}{" " + pl("сегодня") if dd == "16.12" else ""}</th><td>{a}</td><td>{b}</td></tr>' for dw, dd, a, b in days)
    week = (f'<div class="card card--tbl"><div class="card__h"><h2>Неделя 14–20 декабря</h2>{btn("Поменяться сменой", "btn--sec btn--sm", "arrow-left-right", 'data-sheet="swap"')}</div>'
            f'<div class="tbl-w"><table class="tbl tbl--oc"><thead><tr><th>День</th><th>{ico("clock", "ico ico--sm")} 08:00–20:00</th><th>{ico("moon", "ico ico--sm")} 20:00–08:00</th></tr></thead><tbody>{drows}</tbody></table></div>'
            f'<p class="note pad">Дежурный получает тревоги первым, звонок — только ему. Смены по московскому времени.</p></div>')
    now = card("Сейчас дежурит", '<ul class="att"><li><span class="av">А</span><span class="att__t"><b>Анна</b><span>до 20:00, Telegram и звонок</span></span></li><li><span class="av av--b">Б</span><span class="att__t"><b>Борис</b><span>следующий, с 20:00 до 08:00</span></span></li></ul>',
               btn("Отпуск", "btn--ghost btn--sm", "calendar", 'data-sheet="away"'))
    esc_ = ('<ol class="steps"><li><b>Сразу</b><span>дежурному: Telegram и push</span></li><li><b>Через 10 минут без подтверждения</b><span>второму дежурному: Telegram и звонок</span></li>'
            '<li><b>Через 20 минут</b><span>владельцу: звонок</span></li></ol>')
    swaps = tcard("Замены и отпуска", ["Что", "Кто", "Статус"], [('Сб 19.12, день', 'Глеб → Вера', '<span class="pill pill--up">Принята</span>'),
                                                                ('Отпуск 28.12–08.01', 'Борис, смены у Глеба', '<span class="pill pill--up">Запланирован</span>')])
    t_oc = (f'<div data-min="pro" data-why="Дежурства и эскалация"><div class="bn bn--info">{ico("lock")}<div class="bn__t"><b>Дежурства и эскалация — с тарифа «Штурман»</b>Кто получает тревогу первым, кто подхватывает, если первый не ответил за 10 минут. Расписание и эскалация — новое, в продукте пока нет.</div><div class="bn__a">{lock("pro")}</div></div>'
            f'<div class="grid g-main"><div class="stack">{week}{swaps}</div><div class="stack">{now}{card("Если никто не ответил " + new(), esc_, go("alerts#ru", "Правила оповещений"))}</div></div></div>')

    # ── роли и права: сверка ──
    R = ['Владелец', 'Администратор', 'Участник', 'Наблюдатель', 'Аудитор', 'Бухгалтерия']
    P = [('Мониторы', [('Смотреть мониторы', 'ffffnn'), ('Создавать, менять, удалять', 'fffnnn'), ('Ставить на паузу', 'fffnnn')]),
         ('Инциденты', [('Смотреть инциденты', 'ffffnn'), ('Подтверждать и закрывать', 'fffnnn'), ('Писать разбор сбоя', 'ffvvnn')]),
         ('Отчеты', [('Смотреть отчеты', 'ffffnn'), ('Выгружать отчеты', 'fffvfn'), ('Настраивать рассылку', 'ffnnnn')]),
         ('Команда', [('Видеть участников', 'ffffnn'), ('Приглашать и убирать', 'ffnnnn'), ('Менять роли', 'fnnnnn')]),
         ('Оплата', [('Счета и акты', 'fvnnnf'), ('Карта для оплаты', 'fvnnnf'), ('Сменить тариф', 'fvnnnn')]),
         ('Настройки', [('Уведомления и статус-страницы', 'ffnnnn'), ('Ключи API и вебхуки', 'ffnnnn')]),
         ('Безопасность', [('Журнал действий', 'ffnnnn'), ('SSO и обязательная 2FA', 'fnnnnn'), ('Передать владение ★, удалить пространство', 'fnnnnn')])]
    G_ = {'f': f'<span class="up-t">{ico("check", "ico ico--sm")}<span class="sr-only">можно</span></span>',
          'v': f'<span class="mut" title="только смотреть">{ico("eye", "ico ico--sm")}<span class="sr-only">только смотреть</span></span>',
          'n': '<span class="mut"><span aria-hidden="true">—</span><span class="sr-only">нельзя</span></span>'}
    th = ''.join(f'<th class="r" scope="col" data-c="{i}">{r}{" " + new() if r == "Бухгалтерия" else ""}</th>' for i, r in enumerate(R))
    body = ''
    for g, items in P:
        body += f'<tr class="tbl__g" data-rg><th colspan="7" scope="rowgroup">{g}</th></tr>'
        for p, s in items:
            body += f'<tr data-rr><th scope="row">{p.replace(" ★", " " + new())}</th>' + ''.join(f'<td class="r" data-c="{i}" data-v="{v}">{G_[v]}</td>' for i, v in enumerate(s)) + '</tr>'
    pick = ''.join(f'<label><input type="checkbox" value="{i}" checked><span>{r}</span></label>' for i, r in enumerate(R))
    cmp_ = (f'<div class="rbx" data-rbac-ctl><fieldset class="rbx__r"><legend>Сравнить роли</legend><div class="chks">{pick}</div></fieldset>'
            f'<label class="rbx__d"><input type="checkbox" data-rbac-diff><span>Только различия</span></label><p class="note" data-rbac-n aria-live="polite">Показаны все 20 действий</p></div>')
    rbac = (f'<div class="card card--tbl"><div class="card__h"><h2>Что может каждая роль</h2></div>{cmp_}'
            f'<div class="tbl-w"><table class="tbl tbl--mx tbl--rb" data-rbac><thead><tr><th><span class="sr-only">Действие</span></th>{th}</tr></thead><tbody>{body}</tbody></table></div>'
            f'<p class="note pad">{G_["f"]} можно · {G_["v"]} только смотреть · — нельзя. Роли и права — как в продукте (src/team-rbac.php, аудитор — src/team-access.php); «Новое» — предложение.</p></div>')
    who_ = ('<ul class="rl"><li><b>Администратор</b><span>тимлид: все, кроме ролей, оплаты, SSO и 2FA команды</span></li><li><b>Участник</b><span>разработчик: мониторы и инциденты</span></li>'
            '<li><b>Наблюдатель</b><span>менеджер: смотрит, ничего не меняет</span></li><li><b>Аудитор</b><span>проверяющий, клиент агентства: в кабинет не входит, только выгружает отчеты</span></li>'
            '<li><b>Бухгалтерия ' + new() + '</b><span>счета, акты и карта, без мониторов</span></li></ul>')
    pc = [('Участники со входом', ['—', '1', '5', '30', 'по договору']), ('Роли и права', 'nffff'), ('Журнал действий', 'nffff'),
          ('Дежурства и эскалация ★', 'nnfff'), ('Оповещения без входа ★', 'nffff'),
          ('Доступ по группам и тегам ★', 'nnfff'), ('Обязательная 2FA для команды ★', 'nnfff'), ('Вход через SAML SSO', 'nnnnf')]
    pnames = ['Разведчик', 'Пионер', 'Штурман', 'Капитан', 'Командующий']
    prow = ''
    for lab, vals in pc:
        cells = ''.join(f'<td class="r">{(G_[v] if v in "fn" else "") if isinstance(vals, str) else ("<span class=" + chr(34) + "mut" + chr(34) + ">—</span>" if v == "—" else "<span class=" + chr(34) + "num" + chr(34) + ">" + v + "</span>")}</td>' for v in vals)
        prow += f'<tr><th scope="row">{lab.replace(" ★", " " + new()) if "★" in lab else lab}</th>{cells}</tr>'
    plans = (f'<div class="card card--tbl"><div class="card__h"><h2>Команда на тарифах</h2>{go("billing", "Сменить тариф")}</div>'
             f'<div class="tbl-w"><table class="tbl tbl--mx"><thead><tr><th><span class="sr-only">Возможность</span></th>{"".join(chr(60) + "th class=" + chr(34) + "r" + chr(34) + ">" + n + "</th>" for n in pnames)}</tr></thead><tbody>{prow}</tbody></table></div>'
             f'<p class="note pad">Места, журнал и SAML — из тарифов продукта (src/billing.php, src/pricing-features.php). Строки «Новое» — предложение, тарифы для них не утверждены.</p></div>')
    t_roles = f'{card("Кому какую роль", who_)}<div class="sec">{rbac}</div><div class="sec">{plans}</div>'

    # ── журнал ──
    L = [('16.12, 14:09', 'Анна', 'inc', 'подтвердила инцидент «API корзины не отвечает»', 'Москва, Chrome'),
         ('16.12, 11:20', 'Борис', 'mon', 'поставил old.romashka.ru на паузу', 'Telegram-бот'),
         ('16.12, 09:41', 'Вера', 'sec', 'вошла с нового устройства', 'Казань, Safari'),
         ('15.12, 18:02', 'Борис', 'mon', 'изменил правило «Магазин: все сбои»: добавил почту ops@', 'Москва, Firefox'),
         ('15.12, 12:30', 'Глеб', 'mon', 'создал монитор api.shop-romashka.ru/pay', 'ключ API «CI студии»'),
         ('14.12, 10:00', 'Анна', 'team', 'пригласила dmitry@example.ru с ролью «Участник»', 'Москва, Chrome'),
         ('13.12, 16:15', 'Дарья', 'pay', 'скачала акт за ноябрь (роль «Бухгалтерия»)', 'Москва, Edge'),
         ('12.12, 08:05', 'Анна', 'team', 'сменила роль Дарьи: «Наблюдатель» → «Бухгалтерия»', 'Москва, Chrome')]
    lrows = ''.join(f'<tr data-lw="{w}" data-lk="{k_}"><td class="mut">{t_}</td><td>{w}</td><td>{x}</td><td class="mut">{fr}</td></tr>' for t_, w, k_, x, fr in L)
    lf = (f'<div class="tm-lf">{fld("Кто", "<select class=" + chr(34) + "sel" + chr(34) + " data-log-f=" + chr(34) + "w" + chr(34) + "><option value=" + chr(34) + chr(34) + ">Все</option>" + "".join("<option>" + n + "</option>" for n in ["Анна", "Борис", "Вера", "Глеб", "Дарья"]) + "</select>")}'
          f'{fld("Раздел", "<select class=" + chr(34) + "sel" + chr(34) + " data-log-f=" + chr(34) + "k" + chr(34) + ">" + "".join("<option value=" + chr(34) + v + chr(34) + ">" + n + "</option>" for v, n in [("", "Все"), ("mon", "Мониторы"), ("inc", "Инциденты"), ("team", "Команда"), ("pay", "Оплата"), ("sec", "Безопасность")]) + "</select>")}</div>')
    t_log = (f'<div class="card card--tbl"><div class="card__h"><h2>Журнал действий</h2><span class="card__a">{new()}{btn("Выгрузить за период", "btn--sec btn--sm", "download", 'data-sheet="logx"')}</span></div>{lf}'
             f'<div class="tbl-w"><table class="tbl"><thead><tr><th>Когда</th><th>Кто</th><th>Что</th><th>Откуда</th></tr></thead><tbody>{lrows}</tbody></table></div>'
             f'<p class="note pad" data-log-none hidden>Нет действий по этому фильтру.</p><p class="sr-only" aria-live="polite" data-log-live></p><p class="note pad">Журнал есть на всех тарифах с командой.</p></div>')

    # ── безопасность и владение ──
    s2 = card("Двухфакторный вход " + new(), '<ul class="slist">' + setrow("Требовать 2FA у всех участников", "Сейчас без 2FA двое: Вера и Дарья. После включения у них будет 7 дней, потом вход только с кодом или ключом доступа.", sw("Требовать 2FA у всех участников")) + '</ul>'
              + f'<div class="card__f">{btn("Напомнить Вере и Дарье", "btn--sec btn--sm", "mail", demo_t("письма с инструкцией отправлены"))}</div>')
    sso = card("Вход через SAML SSO", f'<p class="card__p">Сотрудники входят через корпоративный каталог, а уволенный теряет доступ вместе с рабочей учетной записью. Домены почты закрепляются за командой.</p><p class="note">{ico("lock", "ico ico--sm")} На тарифе «Командующий»</p>', go("billing", "Узнать условия"))
    own = card("Владелец пространства " + new(), '<div class="who"><span class="av">А</span><span><b>Анна</b> · вы<br><span class="mut">платит за тариф, меняет роли, может удалить пространство</span></span></div>'
               + '<p class="card__p">Если владелец уходит из компании или проекта, передайте владение заранее — администратору с включенной 2FA. Вы останетесь в команде администратором.</p>'
               + f'<div class="card__f">{btn("Передать владение", "btn--sec btn--sm", "arrow-left-right", 'data-sheet="owner"')}</div>')
    s2 = f'<div data-min="pro" data-why="Обязательная 2FA для команды"><div class="bn bn--info">{ico("lock")}<div class="bn__t"><b>Обязательная 2FA — с тарифа «Штурман»</b>Включите, чтобы никто в команде не входил по одному паролю.</div><div class="bn__a">{lock("pro")}</div></div>{s2}</div>'
    tdz = card("Выйти или удалить команду", '<ul class="slist">'
               + setrow("Выйти из команды", "мониторы команды пропадут из вашего кабинета, ваши личные останутся. Владелец сначала передает владение", btn("Выйти", "btn--sec btn--sm", "arrow-left-right", 'data-confirm="team-leave"'))
               + setrow("Удалить команду", "только владелец: участники и приглашения удалятся, коллеги потеряют доступ к общим мониторам", btn("Удалить команду", "btn--danger btn--sm", "trash-2", 'data-confirm="team-del"'))
               + '</ul>', cls='card--bad')
    t_sec = f'<div class="grid g-main"><div class="stack">{s2}{sso}</div><div class="stack">{own}{tdz}</div></div>'

    t = [('m', 'Участники', t_m), ('rc', 'Оповещения без входа <span class="cnt">4</span>', t_r), ('inv', 'Приглашения <span class="cnt">1</span>', t_inv),
         ('oc', 'Дежурства', t_oc), ('roles', 'Роли и права', t_roles), ('log', 'Журнал', t_log), ('sec', 'Безопасность', t_sec)]
    return f'''{ph('Команда', 'Участников: <span data-k="team">3</span> из <span data-k="teamL">5</span>. Пригласите тех, кто чинит сайт; кому нужны только тревоги — добавьте получателем без входа.', btn("Пригласить", "btn--primary", "user-plus", 'data-min="starter" data-why="Команда и роли" data-tab="tb-team-inv"'))}
<div class="empty" data-show="new free overdue"><h2>{ico("users")} Работайте над сайтами вместе</h2><p>Коллеги видят мониторы и инциденты, подтверждают сбои и получают уведомления. На «Пионере» — 1 коллега, на «Штурмане» — до 5, на «Капитане» — до 30. Роли и журнал действий — на всех платных тарифах.</p><div class="ph__a">{btn("Создать команду", "btn--primary btn--sm", "plus", 'data-sheet="team-new"')}{go("billing", "Сравнить тарифы", "btn btn--sec btn--sm")}</div></div>
<div data-show="trial starter pro business">{tabs_open("team", "Разделы команды", t)}{t_m}{tabs_close("team", t)}</div>'''


def v_referral():
    msgs = [('Коллеге', 'Мы следим за сайтом через enterno.io: сбой приходит в Telegram за минуту, плюс сроки SSL и домена. По моей ссылке 14 дней «Штурмана» бесплатно: https://enterno.io/r/anna7'),
            ('Клиенту агентства', 'Подключили мониторинг вашего сайта. Если хотите видеть доступность сами, зарегистрируйтесь по ссылке — первые 14 дней на расширенном тарифе: https://enterno.io/r/anna7')]
    mm = ''.join(f'<div class="msg"><b>{a}</b><p>{b}</p>{btn("Скопировать", "btn--sec btn--sm", "copy", 'data-toast="Текст скопирован"')}</div>' for a, b in msgs)
    top = tbl(["Место", "Участник", "Пригласил", "Получил дней"], [('1', 'Агентство «Север»', '38', '360'), ('2', 'Игорь К.', '21', '240'), ('3', 'Студия «Лес»', '17', '210'), ('…', '', '', ''), ('48', '<b>Вы</b>', '9', '60')], right=(2, 3))
    faq = ''.join(f'<details class="faq"><summary>{q}</summary><p>{a}</p></details>' for q, a in [
        ('Когда начислят дни?', 'Когда приглашенный оплатит любой платный тариф. Дни добавятся к вашему текущему периоду.'),
        ('Что если у меня бесплатный тариф?', 'Дни «Штурмана» включатся сразу, после них кабинет вернется на ваш тариф.'),
        ('Сколько можно пригласить?', 'Без ограничений. Дни суммируются.')])
    steps = '<ol class="steps"><li><b>Поделитесь ссылкой</b><span>в чате, письме или на сайте агентства</span></li><li><b>Коллега регистрируется</b><span>и получает 14 дней «Штурмана»</span></li><li><b>После его оплаты</b><span>вам 30 дней «Штурмана»</span></li></ol>'
    return f'''{ph('Рефералы', 'Приглашайте коллег и клиентов: когда приглашенный оплатит тариф, вам 30 дней «Штурмана», ему — 14 дней.')}
<div class="grid g-main"><div class="stack"><div class="card"><div class="copyrow">{fld("Ваша ссылка", '<input class="inp mono" readonly value="https://enterno.io/r/anna7">')}</div><div class="card__f">{btn("Скопировать", "btn--primary btn--sm", "copy", 'data-toast="Ссылка скопирована"')}{btn("Отправить в Telegram", "btn--sec btn--sm", "send", demo_t("откроется Telegram с текстом"))}</div></div>
<div class="grid g3">{kp("Перешли", "41")}{kp("Зарегистрировались", "9")}{kp("Получено дней «Штурмана»", "60")}</div>
{card("Готовые сообщения", mm)}</div>
<div class="stack">{card("Как это работает", steps)}{card("Бонус мониторами " + new(), '<p class="card__p">За каждого приглашенного, кто пользуется кабинетом, +2 монитора вам и +3 ему. Подходит тем, кто пока на бесплатном тарифе.</p><p class="note">Предложение для обсуждения, цифры не утверждены. Сроки 30 и 14 дней сверить с referral.php.</p>')}</div></div>
<div class="grid g-main sec">{card("Лучшие участники", top, '<span class="mut">за все время, пример</span>', "card--tbl")}{card("Вопросы", faq)}</div>'''


# ── четвертый проход: сценарии уведомлений, события, бейджи, удержание при отмене ──
LIFE = [  # ключ, название вкладки, иконка, где настроить, шаги (когда, класс, что происходит, куда и что сделать)
    ('down', 'Сайт не отвечает', 'alert-triangle', ('alerts#ru', 'Правила оповещений'), [
        ('14:02:00', '', 'Проверка из Москвы не получила ответ', 'Никому не пишем: одна ошибка часто бывает случайной'),
        ('14:02:10', '', 'Перепроверка из Германии и Нидерландов', 'Если хотя бы одна точка получила ответ, сбой не засчитываем'),
        ('14:04', 'dn', 'Три проверки подряд без ответа: сбой подтвержден', 'Telegram и почта сразу · открыт инцидент · в сообщении кнопки «Подтвердить» и «Открыть»'),
        ('14:06', '', 'AI-разбор причины готов', 'Приходит отдельным сообщением в тот же канал'),
        ('14:14', 'wr', 'Никто не подтвердил за 10 минут: эскалация', 'Сообщение второму дежурному, через 20 минут звонок · с тарифа «Штурман»'),
        ('14:19', '', 'Повтор, пока не подтвердят', 'Каждые 15 минут, не больше 4 раз · после подтверждения повторы прекращаются'),
        ('14:22', 'ok', 'Сайт снова отвечает', 'Сообщение «Работает, простой 18 минут» · инцидент закрыт · готов черновик разбора'),
        ('09:00', '', 'Утренняя сводка', 'Если сбой был в тихие часы: все за ночь одним письмом')]),
    ('ssl', 'Истекает SSL', 'lock', ('watch', 'Сроки и изменения'), [
        ('за 30 дней', '', 'Первое напоминание', 'Почта · в письме срок, издатель и способ продления'),
        ('за 14 дней', '', 'Второе напоминание', 'Почта'),
        ('за 7 дней', 'wr', 'Предупреждение', 'Почта и Telegram · сигнал в ленте, отметка в меню'),
        ('за 3 и за 1 день', 'dn', 'Критично', 'Все подключенные каналы · баннер в кабинете'),
        ('в день истечения', 'dn', 'Сертификат истек', 'Открывается инцидент, как при сбое сайта'),
        ('после продления', 'ok', 'Новый сертификат найден', 'Сообщение с новым сроком · напоминания по старому прекращаются')]),
    ('domain', 'Истекает домен', 'globe', ('p:domains', 'Мои домены'), [
        ('за 60 и за 30 дней', '', 'Напоминание об оплате', 'Почта · регистратор и дата'),
        ('за 14 и за 7 дней', 'wr', 'Предупреждение', 'Почта и Telegram'),
        ('за 1 день', 'dn', 'Критично', 'Все каналы'),
        ('после оплаты', 'ok', 'Срок продлен', 'Сообщение с новой датой из WHOIS')]),
    ('trial', 'Пробный период', 'gift', ('billing', 'Тариф и оплата'), [
        ('день 1', '', 'Что включено на 14 дней', 'Письмо и первые шаги в кабинете'),
        ('день 7', '', 'Что нашли за неделю', 'Письмо: сколько проверок, сбоев и сроков поймали'),
        ('за 3 дня', 'wr', 'Пробный период скоро закончится', 'Письмо и баннер в кабинете · кнопки «Выбрать тариф» и «Остаться на бесплатном»'),
        ('последний день', 'wr', 'Сегодня последний день', 'Баннер в кабинете · карта не нужна, сами ничего не спишем'),
        ('после окончания', '', 'Переход на «Разведчик»', 'Письмо: 10 мониторов работают, остальные на паузе, настройки сохранены')]),
    ('pay', 'Оплата и продление', 'credit-card', ('billing', 'Тариф и оплата'), [
        ('за 3 дня', '', 'Скоро списание', 'Письмо: сумма, дата и последние цифры карты · кнопка «Отменить продление»'),
        ('в день списания', 'ok', 'Оплата прошла', 'Чек на почту и в разделе «Счета»'),
        ('если не прошла', 'dn', 'Не удалось списать', 'Письмо сразу и баннер «Обновите карту» · мониторы работают'),
        ('через 1, 3 и 7 дней', 'wr', 'Повторные попытки', 'Письмо перед каждой попыткой'),
        ('на 7 день', 'dn', 'Тариф понижен до «Разведчика»', 'Лишние мониторы на паузе, история хранится 90 дней')]),
    ('limit', 'Лимиты тарифа', 'gauge', ('billing', 'Тариф и оплата'), [
        ('80%', 'wr', 'Лимит почти исчерпан', 'Баннер в кабинете и одно письмо в месяц'),
        ('100%', 'dn', 'Лимит исчерпан', 'Новые мониторы не создаются, текущие работают · кнопка «Сменить тариф»'),
        ('API: 100% за сутки', 'dn', 'Запросы отклоняются с кодом 429', 'Письмо владельцу ключа · лимит обнулится в 00:00 МСК')]),
    ('team', 'Команда', 'users', ('team', 'Команда'), [
        ('сразу', '', 'Приглашение отправлено', 'Письмо коллеге · ссылка действует 7 дней'),
        ('через 3 дня', '', 'Напоминание коллеге', 'Если еще не принял приглашение'),
        ('после принятия', 'ok', 'Коллега в команде', 'Сообщение в кабинете владельцу')]),
    ('sec', 'Безопасность', 'shield', ('settings#sec', 'Вход и сеансы'), [
        ('сразу', 'wr', 'Вход с нового устройства', 'Письмо с городом и браузером · кнопка «Это не я» завершит сеанс'),
        ('сразу', '', 'Сменили пароль или 2FA', 'Письмо на основную почту'),
        ('сразу', '', 'Создан ключ API', 'Письмо: имя ключа и права'),
        ('через 90 дней', '', 'Ключ давно не используется', 'Предложим отозвать')]),
]


def t_life():
    items = []
    for key, name, ic, (tgt, tname), steps in LIFE:
        href, data = sec_target(tgt)
        body = (f'<div class="card"><div class="card__h"><h2>{ico(ic)} {name}</h2><a class="lnk" href="{href}" {data}>Настроить: {tname}</a></div>'
                f'{tlx(steps).replace(chr(60) + "ul class=\"tl\"", chr(60) + "ul class=\"tl tl--wide\"", 1)}</div>')
        items.append((key, name, body))
    return (f'<p class="note">Что увидит команда на каждом этапе. Сроки и каналы — по умолчанию для тарифа «Штурман»; все меняется в правилах.</p>'
            f'{tabs_open("lc", "Сценарии уведомлений", items)}{items[0][2]}{tabs_close("lc", items)}')


INBOX = [  # день, категория, класс иконки, иконка, заголовок, подпись, время, непрочитано, нужно действие, (вид, кнопка)
    ('Сегодня', 'fail', 'dn-t', 'alert-triangle', 'api.shop-romashka.ru не отвечает', 'Инцидент открыт · Анна подтвердила и разбирается', '14:04', True, True, ('incidents', 'Открыть инцидент')),
    ('Сегодня', 'fail', '', 'sparkles', 'AI-разбор сбоя готов', 'api.shop-romashka.ru: скорее всего, не отвечает приложение за nginx', '14:06', True, False, ('incidents', 'Прочитать разбор')),
    ('Сегодня', 'term', 'wr-t', 'lock', 'Сертификат shop-romashka.ru истекает через 23 дня', 'Автопродление не сработало дважды · следующее напоминание за 14 дней', '09:00', True, True, ('watch', 'Открыть сроки')),
    ('Сегодня', 'team', '', 'user-plus', 'Борис принял приглашение', 'Роль «Инженер» · дежурит по вторникам', '11:20', False, False, ('team', 'Открыть команду')),
    ('Вчера', 'sec', 'wr-t', 'shield', 'Вход с нового устройства', 'Chrome, Казань. Если это были не вы, завершите сеанс', '22:41', True, True, ('settings#sec', 'Это не я')),
    ('Вчера', 'pay', '', 'credit-card', 'Оплата 1 490 ₽ прошла', '«Штурман» продлен до 15 января · чек в почте и в «Счетах»', '10:02', False, False, ('billing', 'Открыть счета')),
    ('Вчера', 'lim', 'wr-t', 'gauge', 'Ключ API «CI, создание мониторов»: 82% суточного лимита', 'Счетчик обнулится в 00:00 МСК. На 100% запросы получат код 429', '18:30', False, False, ('api', 'Открыть ключи')),
    ('Ранее', 'fail', 'up-t', 'circle-check', 'blog.shop-romashka.ru снова работает', 'Простой 4 минуты · инцидент закрыт, разбор готов', '03.12', False, False, ('incidents', 'Открыть разбор')),
    ('Ранее', 'term', 'up-t', 'globe', 'Домен romashka-shop.ru продлен', 'Новый срок по WHOIS: 12.11.2027 · напоминания по старому сроку отключены', '28.11', False, False, ('p:domains', 'Открыть домены')),
    ('Ранее', 'new', '', 'gift', 'Новое: поиск и команды по Ctrl+K', 'Мониторы, разделы и действия — с клавиатуры, без мыши', '25.11', False, False, ('', '')),
]
INBOX_NID = {'api.shop-romashka.ru не отвечает': 'down', 'AI-разбор сбоя готов': 'ai', 'Сертификат shop-romashka.ru истекает через 23 дня': 'ssl', 'Вход с нового устройства': 'login', 'Оплата 1 490 ₽ прошла': 'pay', 'Новое: поиск и команды по Ctrl+K': 'cmdk'}  # то же событие в колокольчике: прочитано в одном месте — гаснет и в другом
INBOX_SHOW = {'Оплата 1 490 ₽ прошла': 'pro'}  # событие верно не для всех тарифов: только «Штурман» платит 1 490 ₽ и оплатил вовремя
INBOX_F = [('', 'Все'), ('act', 'Нужно действие'), ('fail', 'Сбои'), ('term', 'Сроки'), ('pay', 'Оплата и лимиты'), ('team', 'Команда'), ('sec', 'Безопасность'), ('new', 'Новое')]


def v_inbox():
    rows, day = '', ''
    for d, cat, c, ic, t, s, tm, un, act, (tgt, lab) in INBOX:
        if d != day:
            if day:
                rows += '</ul></div>'
            rows += f'<div class="ibx__d" data-ibx-d><h2 class="ibx__h">{d}</h2><ul class="ibx">'
            day = d
        cats = ('pay' if cat == 'lim' else cat) + (' act' if act else '')
        a = ''
        if tgt:
            href, data = sec_target(tgt)
            a = f'<a class="btn btn--sec btn--sm" href="{href}" {data}>{lab}</a>'
        rows += (f'<li class="ibx__i{" un" if un else ""}" data-ibx="{cats}"{f' data-nid="{INBOX_NID[t]}"' if t in INBOX_NID else ''}{f' data-show="{INBOX_SHOW[t]}"' if t in INBOX_SHOW else ''}><span class="ibx__ic {c}">{ico(ic)}</span>'
                 f'<span class="ibx__t"><b>{t}</b><small>{s}</small></span><time class="ibx__tm mut">{tm}</time>{a}'
                 f'<button type="button" class="btn btn--ghost btn--sm btn--icon" data-ibx-read aria-label="Отметить прочитанным: {t}"{"" if un else " hidden"}>{ico("check", "ico ico--sm")}</button></li>')
    rows += '</ul></div>'
    flt = ''.join(f'<button type="button" aria-pressed="{"true" if not i else "false"}" data-f="{f}">{n}</button>' for i, (f, n) in enumerate(INBOX_F))
    over = (f'<div class="bn bn--bad" data-show="overdue">{ico("credit-card")}<div class="bn__t"><b>Оплата не прошла</b>Попробуем снова 17 декабря. Мониторы работают.</div>'
            f'{go("billing", "Обновить карту", "btn btn--primary btn--sm")}</div>')
    return f'''{ph('Все события кабинета', 'Сбои, сроки, оплата, команда и безопасность в одной ленте. Здесь то же, что приходит в почту и мессенджеры.', btn("Прочитать все", "btn--sec", "check-check", "data-ibx-all") + go("alerts", "Настроить уведомления", "btn btn--sec"))}
<!--/ph-->{over}<div class="ibx-bar"><div class="seg seg--wrap" role="group" aria-label="Показать события" data-ibx-f>{flt}</div><span class="mut" data-ibx-n aria-live="polite"></span></div>
{rows}<div class="empty" data-ibx-e hidden><h2>{ico("inbox")} Здесь пусто</h2><p>В этой категории событий нет. Выберите «Все».</p></div>
<p class="note">События хранятся 90 дней. Что из этого приходит в почту и мессенджеры, настраивается в {go("alerts", "уведомлениях")}.</p>'''


EMPTY_INBOX = ('inbox', 'Событий пока нет', 'Здесь появятся сбои, сроки сертификатов и доменов, оплата и действия команды. Сначала добавьте монитор.', 'add', 'Добавить монитор')


def t_badge():
    styles = [('Плоский', 'работает | 99,98%'), ('С иконкой', '● Работает'), ('Время ответа', 'ответ 182 мс')]
    prev = ''.join(f'<li><span class="bdg"><span class="bdg__l">{a}</span><span class="bdg__v">{b}</span></span></li>' for a, b in styles)
    snip = code('<a href="https://enterno.io/status/romashka">\n  <img src="https://enterno.io/badge/romashka.svg?style=flat" alt="Статус: работает">\n</a>', 'html')
    md = code('[![Статус](https://enterno.io/badge/romashka.svg)](https://enterno.io/status/romashka)', 'markdown')
    return f'''<div class="grid g-main"><form class="card" data-demo-save="Демо: код бейджа обновлен"><div class="card__h"><h2>Бейдж для сайта и README</h2></div>
<div class="grid g2 fgrid">{fld("Что показывать", sel(["Состояние", "Доступность за 30 дней", "Время ответа"], "Содержимое бейджа"))}{fld("Монитор или страница", sel(["Статус-страница целиком", "shop-romashka.ru", "api.shop-romashka.ru"], "Источник бейджа"))}
{fld("Стиль", sel(["Плоский", "С иконкой", "Крупный"], "Стиль бейджа"))}{fld("Тема", sel(["Темная", "Светлая", "Как у системы"], "Тема бейджа"))}</div>
<h3 class="h3">HTML</h3>{snip}<h3 class="h3">Markdown</h3>{md}
<div class="card__f">{btn("Скопировать HTML", "btn--sec btn--sm", "copy", demo_t("код бейджа скопирован"))}<button type="submit" class="btn btn--primary btn--sm">Обновить код</button></div></form>
{card("Как выглядит", cls="card--stick", body='<ul class="bdgs">' + prev + '</ul><p class="note">Бейдж обновляется раз в минуту и не раскрывает адреса проверок.</p>')}</div>'''


CX_REASONS = [('price', 'Дорого'), ('rare', 'Мало пользуюсь'), ('temp', 'Нужно было на время'), ('features', 'Не хватает функций'),
              ('switch', 'Перехожу на другой сервис'), ('tech', 'Технические проблемы'), ('other', 'Другое')]


PIONEER_PRICE = dict((pl[-1], pl[1]) for pl in PLANS)['starter']  # цена «Пионера» из таблицы тарифов, не строкой


def v_cancel_paid():
    skip = '<button type="button" class="btn btn--ghost btn--sm" data-cx-skip>Отменить без вопросов</button>'
    nxt = lambda t='Дальше': f'<button type="button" class="btn btn--sec btn--sm" data-cx-next>{t}</button>'
    back = '<button type="button" class="btn btn--ghost btn--sm" data-cx-back>Назад</button>'
    keep = go("billing", "Оставить тариф", "btn btn--primary btn--sm")
    steps = '<ol class="steps-h" data-cx-bar aria-label="Шаги отмены">' + ''.join(f'<li data-cx-s="{i}"{" aria-current=\"step\" class=\"is-on\"" if i == 1 else ""}>{i}. {t}</li>' for i, t in enumerate(['Что изменится', 'Причина', 'Варианты', 'Подтверждение'], 1)) + '</ol>'
    lost = [('Проверка раз в 5 минут', 'сейчас ' + k("intv", "1 минута") + ': сбой заметите позже'), ('10 мониторов', 'из ' + k("mon", "42") + ': остальные встанут на паузу'),
            ('14 дней истории', 'сейчас ' + k("hist", "90") + ' дней: старые данные скроются, удалятся через 90 дней'), ('Без эскалации', 'второй дежурный и звонок отключатся'),
            ('Подпись Enterno', 'вернется на статус-страницу'), ('Без своего домена', 'бейдж и статус-страница уйдут на enterno.io')]
    s1 = f'''<section class="card cx" data-cx-step="1" aria-labelledby="cx1"><div class="card__h"><h2 id="cx1" tabindex="-1">Что изменится 15 января 2027</h2></div>
<p class="card__p">За 30 дней Enterno сделал для вас <b>129 600 проверок</b>, поймал <b>2 сбоя</b> в первую минуту и предупредил о сертификате за 23 дня до срока. Пример: в продукте здесь ваши цифры.</p>
<ul class="cx__lost">{"".join(f"<li>{ico('circle-x', 'ico dn-t')}<span><b>{a}</b><small>{b}</small></span></li>" for a, b in lost)}</ul>
<p class="note">Мониторы, правила и статус-страница сохранятся. Вернуть тариф можно в один клик до 15 января и после.</p>
<div class="card__f">{skip}<span class="sp"></span>{keep}{nxt()}</div></section>'''
    r = ''.join(f'<label><input type="radio" name="why" value="{v}"> {t}</label>' for v, t in CX_REASONS)
    s2 = f'''<section class="card cx" data-cx-step="2" aria-labelledby="cx2" hidden><div class="card__h"><h2 id="cx2" tabindex="-1">Почему отменяете?</h2><span class="mut">необязательно</span></div>
<fieldset class="pick"><legend class="sr-only">Причина отмены</legend><div class="pick__g pick__g--col">{r}</div></fieldset>
{fld("Что могли бы сделать лучше", '<textarea class="inp" rows="3" placeholder="Например, нужен отчет для клиентов с логотипом"></textarea>', "Ответ читает команда продукта, а не робот")}
<div class="card__f">{back}{skip}<span class="sp"></span>{nxt()}</div></section>'''
    pause = f'''<li><span class="att__ic">{ico("pause-circle")}</span><span class="att__t"><b>Пауза на 1–3 месяца</b><span>Проверки встанут, оплата не спишется, настройки сохранятся. Включится сама.</span></span>
<span class="seg" role="group" aria-label="Срок паузы" data-cx-pause><button type="button" aria-pressed="true">1 мес.</button><button type="button" aria-pressed="false">2 мес.</button><button type="button" aria-pressed="false">3 мес.</button></span>
<button type="button" class="btn btn--primary btn--sm" data-cx-accept="Тариф на паузе. Проверки возобновятся сами, напомним за 3 дня">Поставить на паузу</button></li>'''
    down = f'''<li data-show="trial pro business"><span class="att__ic">{ico("trending-down")}</span><span class="att__t"><b>Перейти на «Пионер» за {PIONEER_PRICE}</b><span>75 мониторов, проверка раз в 3 минуты, 60 дней истории.</span></span>
<button type="button" class="btn btn--sec btn--sm" data-cx-accept="Со следующего платежа тариф «Пионер», {PIONEER_PRICE} в месяц">Перейти</button></li>'''
    free = f'''<li><span class="att__ic">{ico("gift")}</span><span class="att__t"><b>Остаться на бесплатном «Разведчике»</b><span>10 мониторов раз в 5 минут, бессрочно и без карты.</span></span>
<button type="button" class="btn btn--sec btn--sm" data-cx-done>Перейти на бесплатный</button></li>'''
    offers = {
        'price': ('Можем сделать дешевле', f'''<li><span class="att__ic">{ico("percent")}</span><span class="att__t"><b>Скидка 30% на 3 месяца</b><span>{k("price70", "1 043 ₽")} вместо {k("price", "1 490 ₽")}, тариф и лимиты те же. Скидку можно взять один раз.</span></span>
<button type="button" class="btn btn--primary btn--sm" data-cx-accept="Скидка 30% применится к трем следующим платежам">Взять скидку</button></li>{down}'''),
        'rare': ('Не платите, пока не нужно', pause + free),
        'temp': ('Не платите, пока не нужно', pause + free),
        'features': ('Расскажите, чего не хватает', f'''<li class="cx__wide">{fld("Какой функции не хватает", '<textarea class="inp" rows="2" placeholder="Например, проверка из Казахстана"></textarea>')}
<div class="cx__acts"><button type="button" class="btn btn--primary btn--sm" data-cx-note="Запрос передан команде. Если сделаем, напишем первыми.">Отправить запрос</button>
<button type="button" class="btn btn--sec btn--sm" data-cx-note="Предложим время созвона письмом в течение рабочего дня.">{ico("phone")}Созвон 15 минут</button></div></li>'''),
        'switch': ('Поможем с переездом', f'''<li><span class="att__ic">{ico("download")}</span><span class="att__t"><b>Выгрузка всех данных</b><span>Мониторы, история проверок и инциденты в CSV, плюс API без ограничений до 15 января.</span></span>
<button type="button" class="btn btn--sec btn--sm" data-toast="Демо: архив готовится, ссылка придет на почту">Выгрузить</button></li>
<li><span class="att__ic">{ico("phone")}</span><span class="att__t"><b>Чего не хватило у нас?</b><span>15 минут с командой продукта. Иногда нужная функция уже есть, но ее сложно найти.</span></span>
<button type="button" class="btn btn--sec btn--sm" data-cx-note="Предложим время созвона письмом в течение рабочего дня.">Созвониться</button></li>'''),
        'tech': ('Давайте починим', f'''<li class="cx__wide"><span class="att__t"><b>Инженер разберет проблему в течение рабочего дня</b><span>Опишите, что не работает. Если ошибка наша, продлим тариф на месяц бесплатно.</span></span>
{fld("Что случилось", '<textarea class="inp" rows="2" placeholder="Например, ложные тревоги по ночам"></textarea>')}
<div class="cx__acts"><button type="button" class="btn btn--primary btn--sm" data-cx-note="Заявка инженеру создана, ответ придет на почту.">{ico("life-buoy")}Написать инженеру</button></div></li>'''),
        'other': ('Может, подойдет это', pause + down),
    }
    s3 = ''.join(f'<div data-cx-offer="{key}"{"" if key == "other" else " hidden"}><h2 class="cx__h" tabindex="-1">{t}</h2><ul class="att">{h}</ul></div>' for key, (t, h) in offers.items())
    s3 = f'''<section class="card cx" data-cx-step="3" aria-labelledby="cx3" hidden><span id="cx3" class="sr-only">Варианты вместо отмены</span>{s3}
<p class="bn bn--info" data-cx-ok tabindex="-1" hidden></p>
<div class="card__f">{back}<span class="sp"></span><button type="button" class="btn btn--ghost btn--sm" data-cx-next>Нет, отменить продление</button></div></section>'''
    s4 = f'''<section class="card cx" data-cx-step="4" aria-labelledby="cx4" hidden><div class="card__h"><h2 id="cx4" tabindex="-1">Отменить продление тарифа?</h2></div>
<ul class="pack"><li>{ico("circle-check")}Списаний больше не будет. Тариф работает до 15 января 2027</li><li>{ico("circle-check")}Потом аккаунт перейдет на «Разведчик», 10 мониторов продолжат работать</li><li>{ico("circle-check")}Остальное встанет на паузу и хранится 90 дней</li><li>{ico("circle-check")}Подтверждение придет на почту</li></ul>
<div class="card__f">{back}<span class="sp"></span>{keep}<button type="button" class="btn btn--danger btn--sm" data-cx-done>Отменить продление</button></div></section>'''
    done = f'''<section class="card cx" data-cx-step="done" aria-labelledby="cx5" hidden><div class="card__h"><h2 id="cx5" tabindex="-1">{ico("circle-check", "ico up-t")} Продление отменено</h2></div>
<p class="card__p">Тариф «{k("plan", "Штурман")}» работает до 15 января 2027. Письмо с подтверждением отправлено на почту.</p>
<ul class="slist">{setrow("Напомнить за 3 дня до окончания", "чтобы успеть выгрузить данные или вернуть тариф", sw("Напомнить за 3 дня", True))}</ul>
<div class="card__f">{btn("Выгрузить данные", "btn--sec btn--sm", "download", demo_t("архив готовится, ссылка придет на почту"))}<span class="sp"></span><button type="button" class="btn btn--primary btn--sm" data-cx-undo>Вернуть продление</button></div></section>'''
    kept = f'''<section class="card cx" data-cx-step="kept" aria-labelledby="cx6" hidden><div class="card__h"><h2 id="cx6" tabindex="-1">{ico("circle-check", "ico up-t")} Готово, тариф остается</h2></div>
<p class="card__p" data-cx-msg></p><div class="card__f">{go("billing", "К тарифу и оплате", "btn btn--sec btn--sm")}{go("overview", "На обзор", "btn btn--primary btn--sm")}</div></section>'''
    side = card("Как устроена отмена", '<ul class="pack"><li>' + ico("circle-check") + 'Отменить можно на любом шаге: «Отменить без вопросов» и «Нет, отменить продление» ведут сразу к подтверждению</li><li>' + ico("circle-check") + 'Предложение зависит от причины. Отзыв и обращение в поддержку не меняют тариф и не останавливают отмену</li><li>' + ico("circle-check") + 'После отмены продление возвращается одной кнопкой</li></ul>')
    return f'''{ph('Отменить продление', 'Тариф «' + k("plan", "Штурман") + '» доработает до 15 января 2027. Мониторы и история сохранятся.', '', crumb=go("billing", "Тариф и оплата", ""))}
{steps}<div class="grid g-main"><div class="stack" data-cx>{s1}{s2}{s3}{s4}{done}{kept}</div><div class="stack">{side}</div></div>'''



PROD_FN = {'heartbeat': p_heartbeat, 'synthetics': p_synthetics, 'signals': p_signals, 'registry': p_registry, 'domains': p_domains,
           'crawls': p_crawls, 'performance': p_performance, 'rum': p_rum, 'history': p_history, 'ai-visibility': p_aivis,
           'seo-guard': p_seoguard, 'radar': p_radar, 'ct-watch': p_ct,
           'attack-surface': p_attack, 'brand-protect': p_brand, 'accessibility': p_a11y, 'agent-commerce': p_agent, 'revenue-guard': p_revenue,
           'ai-search-auditor': p_asa, 'leads': p_leads, 'visual': p_visual, 'compliance': p_compliance, 'batch': p_batch, 'snapshot': p_snapshot}

# ── поддержка: вкладка enterno.io в окне разговора Chatwoot (Dashboard App), только чтение ──
SUP = [  # id, имя, почта, тема, время, непрочитано, сообщения (кто, время, текст), карточка или None
    ('a', 'Анна', 'anna@shop-romashka.ru', 'Не приходят уведомления в Telegram', '10:41', 2,
     [('c', '10:38', 'Здравствуйте! Со вчера не приходят уведомления в Telegram, хотя сайт падал.'),
      ('c', '10:41', 'Монитор api.shop-romashka.ru, в кабинете инцидент есть.')],
     dict(id='18342', st=('up', 'Активен'), plan='Штурман', price='1 490 ₽ в месяц', plan_s='оплачен до 01.01.2027, автопродление включено',
          mons=(12, 150), mons_s='1 сейчас с ошибкой', reg='03.03.2025', reg_s='1 год 9 месяцев с нами', last='сегодня, 10:12', last_s='2FA включена, в команде 3 человека',
          pays=[('01.12.2026', '1 490 ₽', 'up', 'Оплачено'), ('01.11.2026', '1 490 ₽', 'up', 'Оплачено'), ('01.10.2026', '1 490 ₽', 'up', 'Оплачено')])),
    ('b', 'Петр', 'petr@natura-shop.ru', 'Почему не прошла оплата?', '09:15', 1,
     [('c', '09:15', 'Добрый день. Пришло письмо, что оплата не прошла. Карта рабочая, в чем дело?')],
     dict(id='9127', st=('wr', 'Не оплачен'), plan='Пионер', price='490 ₽ в месяц', plan_s='не оплачен с 01.12.2026, ограничения через 3 дня',
          mons=(41, 75), mons_s='все работают', reg='12.08.2024', reg_s='2 года 4 месяца с нами', last='вчера, 18:30', last_s='2FA выключена, в команде 1 человек',
          pays=[('02.12.2026', '490 ₽', 'dn', 'Отклонено банком'), ('01.12.2026', '490 ₽', 'dn', 'Отклонено банком'), ('01.11.2026', '490 ₽', 'up', 'Оплачено')])),
    ('c', 'ivan.k', 'ivan.k@example.ru', 'Как добавить второй сайт?', 'вчера', 0,
     [('c', 'вчера, 17:02', 'Подскажите, как добавить второй сайт в мониторинг?'), ('me', 'вчера, 17:10', 'Здравствуйте! Нажмите «Добавить» вверху кабинета и введите адрес сайта.')],
     None),
]


def sup_app(cid, name, mail, k):
    head = f'<p class="sapp__t" role="status" data-sup-time>{"обновлено в 10:42" if k else ""}</p>'
    load = '<div data-s="load" aria-label="Загружаем данные клиента"><span class="sk sk--h"></span><span class="sk"></span><span class="sk sk--s"></span><span class="sk"></span><span class="sk sk--s"></span></div>'
    err = (f'<div data-s="err" class="sapp__msg"><p><b>admin-API не ответил за 5 секунд.</b> Данные клиента не загрузились. '
           f'Повторите или откройте клиента в админке.</p><div class="sapp__a"><button type="button" class="btn btn--sec btn--sm" data-sup-reload>{ico("refresh-cw", "ico ico--sm")}Повторить</button>'
           f'<button type="button" class="btn btn--ghost btn--sm" {demo_t("откроется /admin/users.php с поиском по " + mail)}>Найти в админке</button></div></div>')
    if not k:
        none = (f'<div data-s="none" class="sapp__msg"><p><b>Клиента с почтой {e(mail)} в enterno.io нет.</b> Возможно, он пишет с другой почты '
                f'или еще не зарегистрировался.</p><div class="sapp__a"><button type="button" class="btn btn--sec btn--sm" data-sup-ask>{ico("message-circle", "ico ico--sm")}Спросить почту от кабинета</button>'
                f'<button type="button" class="btn btn--ghost btn--sm" {demo_t("откроется /admin/users.php: поиск по имени, домену или телефону")}>Найти в админке</button></div></div>')
        return (f'<div class="sapp" data-state="none" data-nf><div class="sapp__h"><b>enterno.io</b><span class="pill">Не найден</span>{head}</div>{load}{err}{none}</div>')
    used, lim = k['mons']
    pct = round(used * 100 / lim)
    pays = tbl(['Дата', 'Сумма', 'Итог'], [(p[0], p[1], stx(p[2], p[3])) for p in k['pays']], (1,))
    ok = (f'<div data-s="ok" class="sapp__g"><dl class="sapp__d">'
          f'<div><dt>Тариф</dt><dd>{k["plan"]}, {k["price"]}<small>{k["plan_s"]}</small></dd></div>'
          f'<div><dt>Мониторы</dt><dd>{used} из {lim}<span class="meter" role="img" aria-label="Занято {pct}% лимита"><i style="width:{pct}%"></i></span><small>{k["mons_s"]}</small></dd></div>'
          f'<div><dt>Зарегистрирован</dt><dd>{k["reg"]}<small>{k["reg_s"]}</small></dd></div>'
          f'<div><dt>Последний вход</dt><dd>{k["last"]}<small>{k["last_s"]}</small></dd></div></dl>'
          f'<div class="sapp__pay"><h2>Последние оплаты</h2>{pays}</div></div>')
    foot = (f'<div class="sapp__f" data-s="ok"><p class="note">Только чтение. Сменить тариф, продлить или вернуть деньги — в админке.</p>'
            f'<button type="button" class="btn btn--ghost btn--sm" {demo_t("ID клиента " + k["id"] + " скопирован")}>{ico("copy", "ico ico--sm")}Скопировать ID</button>'
            f'<button type="button" class="btn btn--sec btn--sm" {demo_t("откроется /admin/users.php?id=" + k["id"] + " в новой вкладке")}>Открыть в админке</button></div>')
    pill = f'<span class="pill pill--{"up" if k["st"][0] == "up" else "wr"}">{k["st"][1]}</span>'
    return (f'<div class="sapp" data-state="ok"><div class="sapp__h"><b>enterno.io · клиент {k["id"]}</b>{pill}'
            f'<button type="button" class="ibtn ibtn--sm" data-sup-reload aria-label="Обновить данные клиента">{ico("refresh-cw", "ico ico--sm")}</button>{head}</div>'
            f'{load}{err}{ok}{foot}</div>')


def v_support():
    items, convs = '', ''
    for i, (cid, name, mail, subj, tm, un, msgs, k) in enumerate(SUP):
        cur = str(i == 0).lower()
        badge = f'<span class="cw__n" aria-label="непрочитанных: {un}">{un}</span>' if un else ''
        items += (f'<li><button type="button" class="cw__c" data-sup-c="{cid}" aria-current="{cur}"><span class="av">{e(name[0].upper())}</span>'
                  f'<b>{e(name)}</b><time>{tm}</time><small>{e(subj)}</small>{badge}</button></li>')
        ms = ''.join(f'<li class="cw__m{" cw__m--me" if who == "me" else ""}">{e(t)}<small>{"Вы" if who == "me" else e(name)}, {w}</small></li>' for who, w, t in msgs)
        tabs = (f'<div class="cw__tabs" role="tablist" aria-label="Разговор: {e(name)}">'
                f'<button type="button" role="tab" id="sup-{cid}-mt" aria-controls="sup-{cid}-m" aria-selected="false" tabindex="-1" data-sup-tab>Сообщения</button>'
                f'<button type="button" role="tab" id="sup-{cid}-at" aria-controls="sup-{cid}-a" aria-selected="true" data-sup-tab>enterno.io</button></div>')
        send = (f'<form class="cw__send" data-sup-send novalidate><label class="sr-only" for="sup-{cid}-ta">Ответ клиенту</label>'
                f'<textarea class="inp" id="sup-{cid}-ta" rows="1" placeholder="Ответ клиенту"></textarea>'
                f'<button type="submit" class="btn btn--primary btn--sm">{ico("send", "ico ico--sm")}Отправить</button></form>')
        convs += (f'<section class="cw__conv" data-sup-conv="{cid}"{"" if i == 0 else " hidden"} aria-label="Разговор с {e(name)}">'
                  f'<div class="cw__h"><span class="av">{e(name[0].upper())}</span><div><b>{e(name)}</b><small>{e(mail)}</small></div></div>{tabs}'
                  f'<div class="cw__p" role="tabpanel" id="sup-{cid}-m" aria-labelledby="sup-{cid}-mt" hidden><ol class="cw__msgs">{ms}</ol>{send}</div>'
                  f'<div class="cw__p" role="tabpanel" id="sup-{cid}-a" aria-labelledby="sup-{cid}-at">{sup_app(cid, name, mail, k)}</div></section>')
    demo = ('<div class="sup-demo"><span class="mut">Показать карточку:</span><div class="seg" role="group" aria-label="Состояние карточки">'
            + ''.join(f'<button type="button" aria-pressed="{str(i == 0).lower()}" data-sup-st="{v}">{t}</button>' for i, (v, t) in enumerate([('ok', 'С данными'), ('load', 'Загрузка'), ('err', 'admin-API не ответил')]))
            + '</div></div>')
    how = ('<ol class="steps-n">'
           '<li><b>Подключение.</b> В Chatwoot: Настройки → Интеграции → Dashboard Apps, имя «enterno.io» и адрес страницы приложения на enterno.io. '
           'Вкладка с этим именем появится в окне каждого разговора.</li>'
           '<li><b>Почта собеседника.</b> Chatwoot передает странице событие appContext: разговор, контакт с почтой и текущего оператора. '
           'Если данные нужны заново, страница запрашивает их сообщением chatwoot-dashboard-app:fetch-info.</li>'
           '<li><b>Запрос к enterno.io.</b> Страница спрашивает свой сервер, ключ admin-API хранится только на сервере. '
           'Оператора сервер проверяет сам, по входу сотрудника enterno.io: данным из appContext одним не верит.</li>'
           '<li><b>Ответ — только чтение и только нужные поля:</b> тариф, мониторы, три последние оплаты, дата регистрации, последний вход. '
           'Каждый просмотр пишется в журнал: кто из операторов, по какой почте и когда.</li></ol>'
           '<p class="note">Если нужна именно правая панель контакта: те же поля можно записывать в атрибуты контакта через API Chatwoot. '
           'Они видны без вкладки, но обновляются по расписанию, а не при открытии разговора.</p>')
    return f'''{ph('Поддержка: карточка клиента в Chatwoot', 'Экран сотрудника поддержки enterno.io, клиенты его не видят. В окне разговора Chatwoot вкладка «enterno.io» по почте собеседника показывает тариф, мониторы, оплаты и дату регистрации — без захода в /admin/users.php. Данные вымышленные.')}
{demo}<div class="cw"><div class="cw__top"><b>Chatwoot</b><span class="mut">Входящие · упрощенная схема окна</span></div><div class="cw__b">
<nav class="cw__list" aria-label="Разговоры"><ul>{items}</ul></nav>{convs}</div></div>
<div class="grid g2 sec">{card('Как это устроено', how)}{card('Что видит оператор', '<ul class="ul">'
 '<li>Тариф и до какой даты оплачен, включено ли автопродление.</li><li>Сколько мониторов из лимита и есть ли сейчас ошибки.</li>'
 '<li>Три последние оплаты с итогом: оплачено или отклонено банком.</li><li>Дату регистрации и последний вход, 2FA, размер команды.</li>'
 '<li>Клиента нет — подсказку спросить почту от кабинета и ссылку на поиск в админке.</li></ul>'
 '<p class="note">Карточка не меняет данные клиента. Деньги, тариф и доступ — только через админку, где действия записываются в журнал.</p>')}</div>'''


VIEW_FN = dict(overview=v_overview, monitors=v_monitors, monitor=v_monitor, add=v_add, incidents=v_incidents, alerts=v_alerts,
               watch=v_watch, status=v_status, reports=v_reports, ai=v_ai, team=v_team, billing=v_billing, api=v_api,
               settings=v_settings, referral=v_referral, products=v_products, prod=v_prod, map=v_map, kit=v_kit,
               logs=v_logs, ips=v_ips, inbox=v_inbox, cancel=v_cancel, twofa=v_twofa, onboarding=v_onboarding, invite=v_invite, support=v_support)


USED = 'free trial starter pro business overdue'
# события в меню: пункт → (число, важность bad|warn|new, что случилось, у каких аккаунтов). Новое и «внимание» гаснут, когда раздел открыт; сбой — пока не решен
NAV_EV = {'p:signals': (3, 'new', 'новых сигнала', USED), 'p:synthetics': (1, 'bad', 'сценарий упал', USED), 'watch': (1, 'warn', 'срок SSL подходит', USED),
          'p:ct-watch': (1, 'new', 'новый сертификат', USED), 'p:seo-guard': (3, 'warn', 'страницы изменились', USED), 'p:attack-surface': (1, 'new', 'новый поддомен', USED),
          'settings#sec': (1, 'warn', 'вход с нового устройства', USED), 'inbox': (4, 'new', 'непрочитанных', USED),
          'billing': (1, 'bad', 'оплата не прошла', 'overdue')}
EV_SEV = {'bad': 'сбой', 'warn': 'требует внимания', 'new': 'новое'}


def nav_html():
    """Боковое меню из реестра разделов: поиск, группы с числом пунктов, замки тарифа, метки дополнений и беты."""
    out = (f'<div class="nv__q"><label class="inp inp--s">{ico("search")}<span class="sr-only">Найти раздел</span>'
           f'<input type="search" data-nav-q placeholder="Найти раздел" autocomplete="off"></label></div>'
           '<p class="nv__e" data-nav-e hidden>Такого раздела нет. Попробуйте Ctrl+K: он ищет и мониторы.</p>')
    for gi, (g, opened, items) in enumerate(SECTIONS):
        lis = ''
        for key, ic, label, path, mark, av, was, st in items:
            href, data = sec_target(key)
            mn = f' data-min="{mark}" data-tip="С тарифа «{PLAN_OF[mark]}»"' if mark in RANK else ''
            cnt = ''
            if mark == 'mon':
                cnt = '<span class="nv__c" data-k="mon">8</span>'
            elif mark == 'inc':
                cnt = '<span class="nv__c nv__c--bad" data-k="inc">1</span>'
            elif mark == 'addon':
                cnt = '<span class="nv__m" data-tip="Платное дополнение, подключается отдельно от тарифа">доп.</span>'
            elif mark == 'beta':
                cnt = '<span class="nv__m">бета</span>'
            if key in NAV_EV:
                n, sv, what, who = NAV_EV[key]
                cnt = (f'<span class="nv__ev nv__ev--{sv}" data-ev="{sv}" data-ev-n="{n}" data-show="{who}"><span aria-hidden="true">{n}</span>'
                       f'<span class="sr-only">, {EV_SEV[sv]}: {n} {what}</span></span>') + cnt
            lis += f'<li><a href="{href}" {data} data-nk="{key}"{mn}>{ico(ic)}<span class="nv__t">{label}</span>{cnt}<span class="nv__lk">{ico("lock", "ico ico--sm")}</span></a></li>'
        if g:
            out += (f'<div class="nv__g" data-nv-g="{gi}"><button type="button" class="nv__h" aria-expanded="{str(opened).lower()}" aria-controls="nv{gi}" data-nv-def="{str(opened).lower()}">'
                    f'<span>{g} <span class="nv__n">{len(items)}</span></span><span class="nv__agg" data-nv-agg hidden></span>{ico("chevron-down", "ico ico--sm")}</button><ul id="nv{gi}"{"" if opened else " hidden"}>{lis}</ul></div>')
        else:
            out += f'<ul>{lis}</ul>'
    out += (f'<div class="nv__ft"><a href="?view=products" data-go="products">{ico("grid")}<span class="nv__t">Все разделы и тарифы</span></a>'
            f'<p class="nv__lg">{ico("lock", "ico ico--sm")} нужен тариф выше · «доп.» — платное дополнение</p>'
            '<p class="nv__lg nv__lg--ev"><span class="nv__dot nv__dot--bad"></span>сбой <span class="nv__dot nv__dot--warn"></span>внимание <span class="nv__dot nv__dot--new"></span>новое</p></div>')
    return out


EMPTY = {  # экран: иконка, заголовок, текст, действие — что видит новый аккаунт вместо примера
    'logs': ('file-text', 'Журнал пока пуст', 'Здесь появится каждая проверка и каждая доставка вебхука: когда, откуда, с каким ответом. Начните с первого монитора.', 'add', 'Добавить монитор'),
    'monitors': ('monitor-check', 'Мониторов пока нет', 'Введите адрес сайта, и мы предложим набор проверок: доступность, SSL, срок домена, DNS.', 'add', 'Добавить первый монитор'),
    'monitor': ('monitor-check', 'Карточка появится после первого монитора', 'Здесь будут время ответа по фазам, история сбоев и уведомления по одному адресу.', 'add', 'Добавить монитор'),
    'incidents': ('alert-triangle', 'Инцидентов не было', 'Когда монитор не ответит 3 раза подряд, здесь появятся хронология, AI-разбор и черновик разбора. Проверьте, куда придет тревога.', 'alerts', 'Настроить уведомления'),
    'reports': ('bar-chart-2', 'Отчет появится после первых проверок', 'Доступность, простой и время до решения считаются по истории мониторов. Через сутки после первого монитора здесь будут цифры.', 'add', 'Добавить монитор'),
    'status': ('monitor', 'Статус-страниц пока нет', 'Покажите клиентам, что сервис работает, и сообщайте о сбоях раньше, чем они напишут в поддержку. Сначала нужен хотя бы один монитор.', 'add', 'Добавить монитор'),
    'inbox': EMPTY_INBOX,
    'watch': ('calendar', 'Сроков пока нет', 'Добавьте сайт, и мы сами найдем даты окончания SSL и домена. Напомним за 30, 14, 7 и 1 день.', 'add', 'Добавить сайт'),
    'api': ('code', 'Ключей API пока нет', 'Ключ нужен, чтобы создавать мониторы из CI, ставить бейдж статуса на сайт или получать события вебхуками.', '', 'Создать ключ'),
}


def with_empty(key, html):
    """Новый аккаунт: вместо примера с чужими данными — пустое состояние с одним действием."""
    if key not in EMPTY:
        return html.replace('<!--/ph-->', '')
    i, t, d, v, lab = EMPTY[key]
    act = go(v, lab, 'btn btn--primary btn--sm') if v else btn(lab, 'btn--primary btn--sm', 'plus', 'data-toast="Демо: ключ создан, он показывается один раз"')
    empty = f'<div class="empty" data-show="new"><h2>{ico(i)} {t}</h2><p>{d}</p>{act}</div>'
    if key == 'monitor':  # у нового аккаунта нет монитора, заголовок с адресом тоже прячем
        return f'<div class="ph" data-show="new"><div><h1 tabindex="-1">Монитор</h1></div></div>{empty}<div data-show="{USED}">{html.replace("<!--/ph-->", "")}</div>'
    head, rest = html.split('<!--/ph-->', 1)
    if key in OWN_HEAD:  # шапка — это сам пример (открытый инцидент): новому аккаунту — нейтральный заголовок раздела
        return f'<div class="ph" data-show="new"><div><h1 tabindex="-1">{OWN_HEAD[key]}</h1></div></div>{empty}<div data-show="{USED}">{head}{rest}</div>'
    return f'{head}{empty}<div data-show="{USED}">{rest}</div>'


OWN_HEAD = {'incidents': 'Инциденты'}


# демо-события: ключ, важность, иконка, заголовок, текст, куда ведет, пункт меню, вторая кнопка (подпись, что произойдет)
EVENTS = [('down', 'bad', 'alert-triangle', 'romashka-blog.ru не отвечает', '3 проверки подряд: таймаут из Москвы и Германии', 'incidents', 'incidents', ('Подтвердить', 'Инцидент подтвержден: вы дежурный, повторных тревог не будет')),
          ('up', 'ok', 'circle-check', 'api.shop-romashka.ru снова работает', 'Простой 14 минут · AI-разбор готов', 'incidents', '', ('Разбор', 'Демо: откроется AI-разбор инцидента')),
          ('ssl', 'warn', 'lock', 'Сертификат romashka-blog.ru истекает через 14 дней', 'Автопродление ни разу не срабатывало', 'watch', 'watch', ('Напомнить завтра', 'Напомним завтра в 10:00')),
          ('synt', 'bad', 'route', 'Сценарий «Вход в кабинет» упал', 'Шаг 2 из 5: кнопка «Войти» не нажимается', 'prod:synthetics', 'p:synthetics', ('Скриншот', 'Демо: откроется скриншот шага 2')),
          ('ct', 'new', 'shield-check', 'Новый сертификат для pay.romashka.ru', 'Выпустил Let’s Encrypt. Не ваш выпуск? Проверьте DNS и доступы', 'prod:ct-watch', 'p:ct-watch', ('Это мы', 'Отмечено как ожидаемое')),
          ('pay', 'warn', 'credit-card', 'Мониторы почти закончились', 'Занято 90% лимита тарифа: скоро новые не добавить', 'billing', 'billing', ('Тарифы', 'Демо: откроется сравнение тарифов'))]
EV_LABEL = {'down': 'Сбой сайта', 'up': 'Сайт восстановлен', 'ssl': 'Подходит срок SSL', 'synt': 'Упал сценарий', 'ct': 'Новый сертификат', 'pay': 'Лимит почти исчерпан'}


def page():
    sw_who = ''.join(f'<option value="{key}"{" selected" if key == "free" else ""}>{e(s["l"])}</option>' for key, s in STATES.items())
    sw_view = ''.join(f'<option value="{key}"{" selected" if key == "overview" else ""}>{e(t)}</option>' for key, t in VIEWS)
    views = ''.join(f'<section class="view" data-v="{key}" aria-label="{e(dict(VIEWS).get(key, "Продукт"))}"{"" if key == "overview" else " hidden"}>{with_empty(key, fn())}</section>\n' for key, fn in VIEW_FN.items())
    views += ''.join(f'<section class="view" data-v="prod" data-p="{key}" aria-label="{e(PROD[key][2])}" hidden>{prod_view(key, fn())}</section>\n' for key, fn in PROD_FN.items())
    syms = ''.join(f'<symbol id="i-{key}" viewBox="0 0 24 24">{v}</symbol>' for key, v in SPRITE.items())
    data = json.dumps(dict(states=STATES, rank=RANK, plans=PLAN_OF, products={p[0]: dict(t=p[2], d=p[4], u=SITE + p[3]) for p in PRODUCTS},
                           views=dict(VIEWS), price={pl[-1]: pl[1] for pl in PLANS},
                           mons=[[m[1], f'{m[2]} · {m[4].split(":")[0].lower()} · {m[0]}'] for m in MON],
                           events={k_: dict(sev=sv, ic=ic, t=t, d=d, go=g, nk=nk, a2=a2) for k_, sv, ic, t, d, g, nk, a2 in EVENTS},
                           presets={k_: dict(t=t, w=[list(x) for x in w]) for k_, (t, _, w) in WG_PRESETS.items()}), ensure_ascii=False).replace('</', '<\\/')
    # тексты колокольчика: в заголовке объект и что случилось, в подписи когда, кто и что дальше; заголовки совпадают с лентой
    notes = [('down', 'alert-triangle', 'dn-t', 'api.shop-romashka.ru не отвечает', '12 мин назад · Анна подтвердила и разбирается', 'incidents', True),
             ('ai', 'sparkles', '', 'AI-разбор сбоя готов', '10 мин назад · скорее всего, не отвечает приложение за nginx', 'incidents', True),
             ('ssl', 'lock', 'wr-t', 'Сертификат shop-romashka.ru истекает через 23 дня', 'Сегодня, 09:00 · автопродление не сработало дважды', 'watch', True),
             ('login', 'shield', 'wr-t', 'Вход с нового устройства', 'Вчера, 22:41 · Chrome, Казань. Не вы? Завершите сеанс', 'settings#sec', True),
             ('pay', 'credit-card', '', 'Оплата 1 490 ₽ прошла', 'Вчера · «Штурман» продлен до 15 января', 'billing', False),
             ('cmdk', 'gift', '', 'Новое: поиск и команды по Ctrl+K', '25 ноября · мониторы, разделы и действия с клавиатуры', 'overview', False)]
    # непрочитанные здесь и в ленте «Все события» совпадают (INBOX_NID): счетчик колокольчика равен числу новых в ленте
    assert set(INBOX_NID) <= {r[4] for r in INBOX} and {n for n, *_ in notes} == set(INBOX_NID.values())
    assert {n for n, *_, un in notes if un} == {INBOX_NID[r[4]] for r in INBOX if r[7] and r[4] in INBOX_NID}
    nt = ''
    for n, i, c, t, s, v, un in notes:
        n_href, n_data = sec_target(v)  # не data: так названы данные кабинета для window.CAB
        show = next((INBOX_SHOW[k_] for k_, nid in INBOX_NID.items() if nid == n and k_ in INBOX_SHOW), USED)
        nt += f'<li class="{"un" if un else ""}" data-nid="{n}" data-show="{show}"><a href="{n_href}" {n_data}><span class="{c}">{ico(i)}</span><span class="nt__t"><b>{t}</b><small>{s}</small></span></a></li>'
    nt = ('<li class="un" data-show="new"><a href="?view=add" data-go="add"><span>' + ico('compass') + '</span><span class="nt__t"><b>Добавьте первый сайт</b><small>Нужен только адрес: проверки включатся за минуту</small></span></a></li>') + nt
    return f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Кабинет, enterno.io — концепт</title>
<meta name="robots" content="noindex">
<meta name="description" content="Концепт клиентского кабинета enterno.io: мониторы, инциденты, уведомления, тарифы. Данные вымышленные.">
<meta name="theme-color" content="#0c0e16">
<link rel="icon" href="logo.svg">
<link rel="stylesheet" href="header.css">
<link rel="stylesheet" href="cab.css">
</head>
<body class="cab" data-acct="free" data-rank="0">
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{syms}</defs></svg>
<a class="skip" href="#main">К содержимому</a>
<div class="app">
<header class="top">
  <button type="button" class="ibtn burger" aria-label="Открыть меню разделов" aria-expanded="false" aria-controls="side" data-burger>{ico("menu")}</button>
  <a class="logo" href="{SITE}/" aria-label="Enterno.io, на сайт"><img src="logo.svg" alt="" width="26" height="26"><span>Enterno.io</span></a>
  <button type="button" class="ws" aria-expanded="false" aria-controls="pop-ws" data-pop="pop-ws"><span class="ws__av" aria-hidden="true">Р</span><span class="ws__n">Ромашка, интернет-магазин<span class="sr-only">, сменить пространство</span></span>{ico("chevron-down", "ico ico--sm")}</button>
  <button type="button" class="cmdk-t" data-cmdk>{ico("search")}<span>Монитор, раздел или действие<span class="sr-only">: поиск и команды</span></span><kbd>Ctrl K</kbd></button>
  <div class="top__r">
    <a class="sys sys--bad" href="?view=incidents" data-go="incidents" data-sys><span class="dot dot--dn"></span><span class="sys__t">1 инцидент<span class="sr-only"> открыт</span></span></a>
    <button type="button" class="btn btn--sec" data-go="add" data-tip="Добавить монитор · клавиша N">{ico("plus", "ico ico--sm")}<span class="top__bt">Добавить</span></button>
    <button type="button" class="ibtn top__help" aria-label="Справка" aria-expanded="false" aria-controls="pop-help" data-pop="pop-help" data-tip="Справка, тур и горячие клавиши">{ico("help")}</button>
    <button type="button" class="ibtn" aria-label="Уведомления, 4 новых" aria-expanded="false" aria-controls="pop-nt" data-pop="pop-nt" data-tip="Уведомления">{ico("bell")}<span class="ibtn__n" data-nt-n>4</span></button>
    <button type="button" class="me" aria-label="Аккаунт: Анна" aria-expanded="false" aria-controls="pop-me" data-pop="pop-me" data-tip="Аккаунт и тариф"><span class="av">А</span>{ico("chevron-down", "ico ico--sm")}</button>
  </div>
</header>
<nav class="side" id="side" aria-label="Разделы кабинета">
  <div class="nv">{nav_html()}</div>
  <div class="side__foot">
    <div class="usage-c"><div class="usage-c__top"><span>Тариф «<b data-k="plan">Разведчик</b>»</span></div>
      <p class="lim__r" style="font-size:.8125rem">Мониторы<b data-k="monOf">8 из 10</b></p><span class="meter" data-meter="mon" style="display:block;margin-top:6px"><i></i></span>
      <p class="usage-c__p" data-show="new free overdue">На «Пионере» 75 мониторов и проверка раз в 3 минуты</p>
      <p class="usage-c__p" data-show="trial">Пробный период: осталось 3 дня</p>
      <p class="usage-c__p" data-show="starter pro business">Следующий платеж 15 января</p>
      <a class="btn btn--primary" href="?view=billing" data-go="billing" data-show="new free overdue trial">{ico("rocket", "ico ico--sm")}Повысить тариф</a></div>
    <a class="new-l" href="?view=map" data-go="map">{ico("map")}Карта разделов</a>
  </div>
</nav>
<main id="main" class="main" tabindex="-1"><div class="wrap">
  <div class="demo" role="region" aria-label="Демо-режим концепта"><p class="demo__t"><b>Концепт кабинета.</b> Данные вымышленные, кнопки ничего не отправляют. «Новое» — чего в продукте нет.</p>
    <label>Аккаунт <select class="sel" data-demo-acct>{sw_who}</select></label><label>Экран <select class="sel" data-demo-view>{sw_view}<option value="prod" hidden>Продукт</option></select></label>
    <div class="demo__ev" data-show="{USED}"><label>Событие <select class="sel" data-demo-ev>{''.join(f'<option value="{k_}">{t}</option>' for k_, t in EV_LABEL.items())}</select></label>{btn("Прислать", "btn--sec btn--sm", "bell-ring", "data-ev-fire")}</div></div>
  <div data-banners>
    <div class="bn bn--warn gbn" data-show="trial">{ico("clock")}<div class="bn__t"><b>Пробный «Штурман»: осталось 3 дня</b>19 декабря кабинет вернется на «Разведчик»: 10 мониторов, проверка раз в 5 минут.</div><div class="bn__a">{go("billing", "Оплатить", "btn btn--primary btn--sm")}</div></div>
    <div class="bn bn--bad gbn" data-show="overdue">{ico("credit-card")}<div class="bn__t"><b>Оплата «Штурмана» не прошла, 32 монитора на паузе</b>Оплатите, и мониторы включатся сами. История и настройки сохранены.</div><div class="bn__a">{go("billing", "Оплатить", "btn btn--primary btn--sm")}</div></div>
  </div>
  {views}
</div></main>
<footer class="cft">
  <span class="cft__s"><span class="dot dot--up"></span>Enterno.io работает штатно</span>
  <a href="{SITE}/api-docs">API</a><a href="{SITE}/help">Справка</a><a href="https://t.me/enterno_io">Поддержка в Telegram</a><a href="{SITE}/monitoring-ips">IP мониторинга</a><a href="{SITE}/changelog">Что нового</a>
  <span class="cft__r">© 2026 Enterno.io · <a href="dashboard.html" lang="ru" aria-current="page">RU</a> <a href="dashboard-en.html" lang="en" hreflang="en" data-lang-sw>EN</a></span>
</footer>
<nav class="tabbar" aria-label="Быстрые разделы">
  <a href="?view=overview" data-go="overview">{ico("layout-dashboard")}<span>Обзор</span></a>
  <a href="?view=monitors" data-go="monitors">{ico("monitor-check")}<span>Мониторы</span></a>
  <a href="?view=add" data-go="add" class="tabbar__add"><span>{ico("plus")}</span><span>Добавить</span></a>
  <a href="?view=incidents" data-go="incidents">{ico("alert-triangle")}<span>Инциденты</span><b class="tabbar__n" data-k="inc" aria-hidden="true">1</b></a>
  <button type="button" data-burger aria-expanded="false" aria-controls="side">{ico("menu")}<span>Еще<span class="sr-only">: все разделы</span><span class="sr-only" data-ev-more-t></span></span><i class="tabbar__dot" data-ev-more hidden></i></button>
</nav>
</div>

<div class="pop" id="pop-nt" role="dialog" aria-label="Уведомления" hidden><div class="pop__h"><h2>Уведомления</h2><button type="button" class="lnk" data-read>Прочитать все</button></div>
<div class="pop__push" data-push-ask data-show="{USED}" hidden>{ico("bell-ring")}<p><b>Узнавайте о сбое, даже когда кабинет закрыт</b>Push в браузере — второй канал к Telegram и почте</p><div class="pop__pa"><button type="button" class="btn btn--primary btn--sm" data-push-open>Включить</button><button type="button" class="btn btn--ghost btn--sm" data-push-later>Позже</button></div></div><ul class="pop__b nt">{nt}</ul><div class="pop__f pop__f--a">{go("inbox", "Все события")}{go("alerts", "Настроить уведомления")}</div></div>
<div class="pop pop--ws" id="pop-ws" role="dialog" aria-label="Рабочие пространства" hidden><div class="pop__h"><h2>Рабочее пространство</h2></div><ul class="pop__b wsl">
  <li><button type="button" aria-current="true"><span class="ws__av">Р</span><span>Ромашка, интернет-магазин<small>5 участников · 42 монитора</small></span></button></li>
  <li><button type="button"><span class="ws__av" style="background:var(--warn)">Л</span><span>Личное<small>Только вы · 3 монитора</small></span></button></li>
  <li><button type="button"><span class="ws__av" style="background:var(--accent)">С</span><span>Агентство «Север»<small>3 участника · 128 мониторов</small></span></button></li></ul>
  <div class="pop__f">Пространства для агентств: у каждого клиента свои мониторы, тариф и команда.</div></div>
<div class="pop" id="pop-help" role="dialog" aria-label="Справка" hidden><div class="pop__h"><h2>Справка</h2></div><ul class="pop__b mm__l" style="border:0;margin:0">
  <li><a href="{SITE}/help">{ico("book-open")}Справочный центр</a></li><li><a href="{SITE}/api-docs">{ico("code")}Документация API</a></li>
  <li><button type="button" data-tour-start>{ico("compass")}Тур по кабинету</button></li>
  <li><button type="button" data-cmdk>{ico("search")}Поиск и команды <kbd style="margin-left:auto">Ctrl K</kbd></button></li>
  <li><button type="button" data-keys>{ico("keyboard")}Горячие клавиши <kbd style="margin-left:auto">?</kbd></button></li>
  <li><a href="https://t.me/enterno_io">{ico("message-circle")}Написать в поддержку</a></li></ul></div>
<div class="pop mm" id="pop-me" role="dialog" aria-label="Аккаунт" hidden>
  <div class="mm__u"><span class="av">А</span><div><b>Анна</b><span>anna@example.ru</span></div></div>
  <div class="mm__plan"><span>Тариф «<b data-k="plan">Разведчик</b>»</span><span class="lim__r">Мониторы <b data-k="monOf">8 из 10</b></span><span class="meter" data-meter="mon"><i></i></span><a class="lnk" href="?view=billing" data-go="billing">Тариф и оплата</a></div>
  <ul class="mm__l"><li><a href="?view=settings" data-go="settings">{ico("settings")}Настройки</a></li><li><a href="?view=team" data-go="team">{ico("users")}Команда</a></li><li><a href="?view=referral" data-go="referral">{ico("gift")}Пригласить и получить бонус</a></li><li class="mm__help"><a href="{SITE}/help">{ico("book-open")}Справочный центр</a></li><li class="mm__help"><button type="button" data-tour-start>{ico("compass")}Тур по кабинету</button></li><li class="mm__help"><a href="https://t.me/enterno_io">{ico("message-circle")}Поддержка в Telegram</a></li><li><a href="{SITE}/">{ico("home")}На сайт</a></li><li><a href="{SITE}/logout">{ico("log-out")}Выйти</a></li></ul></div>

<div class="scrim" data-scrim hidden></div>
<div class="dlg" id="cmdk" role="dialog" aria-modal="true" aria-label="Поиск и команды" hidden>
  <div class="cmdk__in">{ico("search")}<input type="text" role="combobox" aria-expanded="true" aria-controls="cmdk-l" aria-autocomplete="list" placeholder="Монитор, раздел или действие" data-cmdk-in aria-label="Поиск и команды"></div>
  <ul class="cmdk__l" id="cmdk-l" role="listbox" aria-label="Результаты"></ul>
  <div class="cmdk__ft"><span><kbd>↑</kbd> <kbd>↓</kbd> выбрать</span><span><kbd>Enter</kbd> открыть</span><span><kbd>Esc</kbd> закрыть</span></div>
</div>
<div class="dlg" id="paywall" role="dialog" aria-modal="true" aria-labelledby="pw-h" hidden><div class="dlg__b">
  <h2 id="pw-h">Доступно с тарифа «<span data-pw-plan>Штурман</span>»</h2><p class="card__p"><span data-pw-why>Эта функция</span> входит в тариф «<span data-pw-plan>Штурман</span>» и выше. Ваши мониторы и настройки сохранятся.</p>
  <ul class="pack"><li data-show="new free">{ico("circle-check")}Попробовать «Штурман» 14 дней бесплатно, если еще не пробовали</li><li>{ico("circle-check")}Сменить тариф можно в любой момент</li></ul>
  <div class="dlg__f">{go("billing", "Сравнить тарифы", "btn btn--primary")}<button type="button" class="btn btn--ghost" data-close>Не сейчас</button></div></div></div>
<div class="dlg" id="confirm" role="alertdialog" aria-modal="true" aria-labelledby="cf-h" aria-describedby="cf-p" hidden><div class="dlg__b">
  <h2 id="cf-h">Удалить <span data-cf-n>монитор</span>?</h2><p class="card__p" id="cf-p">История проверок и инциденты удалятся без возможности восстановления. Если нужно временно отключить проверки, поставьте монитор на паузу.</p>
  <div class="dlg__f"><button type="button" class="btn btn--danger" data-cf-ok>{ico("trash-2", "ico ico--sm")}Удалить</button><button type="button" class="btn btn--sec" data-close>Отмена</button></div>{cf_variants()}</div></div>
<div class="dlg" id="doc" role="dialog" aria-modal="true" aria-labelledby="doc-h" hidden><div class="dlg__b">
  <div class="dlg__hd"><h2 id="doc-h">Документ</h2><button type="button" class="ibtn" data-close aria-label="Закрыть">{ico("x")}</button></div><dl class="dl dl--doc" data-doc-dl></dl><p class="note" data-doc-foot></p>
  <div class="dlg__f"><button type="button" class="btn btn--sec" data-toast="PDF скачан">{ico("download", "ico ico--sm")}Скачать PDF</button><button type="button" class="btn btn--primary" data-close>Готово</button></div></div></div>
<div class="dlg" id="keys" role="dialog" aria-modal="true" aria-labelledby="keys-h" hidden><div class="dlg__b">
  <h2 id="keys-h">Горячие клавиши</h2><dl class="keys">{''.join(f'<dt>{k}</dt><dd>{d}</dd>' for k, d in [('<kbd>Ctrl</kbd> <kbd>K</kbd>', 'Поиск и команды'), ('<kbd>N</kbd>', 'Добавить монитор'), ('<kbd>G</kbd> затем <kbd>O</kbd>', 'Обзор'), ('<kbd>G</kbd> затем <kbd>M</kbd>', 'Мониторы'), ('<kbd>G</kbd> затем <kbd>I</kbd>', 'Инциденты'), ('<kbd>?</kbd>', 'Эта подсказка'), ('<kbd>Esc</kbd>', 'Закрыть окно или меню')])}</dl>
  <div class="dlg__f"><button type="button" class="btn btn--sec" data-close>Закрыть</button></div></div></div>
<div class="menu" id="rowmenu" role="menu" aria-label="Действия с монитором" hidden>
  <button type="button" role="menuitem" data-load="Проверено: 200 OK за 0,4 с">{ico("refresh-cw", "ico ico--sm")}Проверить сейчас</button>
  <button type="button" role="menuitem" data-undo="Монитор на паузе">{ico("pause", "ico ico--sm")}Поставить на паузу</button>
  <button type="button" role="menuitem" data-toast="Демо: плановые работы на 1 час, тревоги не придут">{ico("calendar", "ico ico--sm")}Плановые работы</button>
  <button type="button" role="menuitem" data-confirm="clone">{ico("copy", "ico ico--sm")}Копировать монитор</button>
  <hr><button type="button" role="menuitem" class="is-danger" data-confirm="row">{ico("trash-2", "ico ico--sm")}Удалить</button></div>
<div class="tour-bk" data-tour-bk hidden></div><div class="tour-hole" data-tour-hole hidden></div>
<div class="tour" role="dialog" aria-modal="true" aria-labelledby="tour-h" aria-describedby="tour-p" data-tour hidden>
  <p class="tour__s" data-tour-s></p><h2 id="tour-h" data-tour-h></h2><p class="tour__p" id="tour-p" data-tour-p></p>
  <div class="tour__f"><span class="tour__d" data-tour-d aria-hidden="true"></span><button type="button" class="btn btn--ghost btn--sm" data-tour-skip>Пропустить</button><button type="button" class="btn btn--sec btn--sm" data-tour-prev>Назад</button><button type="button" class="btn btn--primary btn--sm" data-tour-next>Далее</button></div></div>
<div class="dlg" id="push" role="dialog" aria-modal="true" aria-labelledby="push-h" aria-describedby="push-p" hidden><div class="dlg__b">
  <h2 id="push-h">Включить push в этом браузере?</h2><p class="card__p" id="push-p">Пришлем коротко и только о важном. Тихие часы из настроек уведомлений действуют и здесь.</p>
  <fieldset class="pick"><legend>Что присылать</legend><div class="pick__g">{''.join(chk(t, on) for _, t, on in PUSH_EV)}</div></fieldset>
  <p class="note">После кнопки «Разрешить» браузер покажет свой запрос. Выключить можно в любой момент здесь или в настройках браузера.</p>
  <div class="dlg__f"><button type="button" class="btn btn--primary" data-push-allow>{ico("bell", "ico ico--sm")}Разрешить</button><button type="button" class="btn btn--ghost" data-close>Не сейчас</button></div></div></div>
<div class="wgal dlg" id="wgal" role="dialog" aria-modal="true" aria-labelledby="wgal-h" hidden><div class="dlg__b">
  <div class="wgal__h"><h2 id="wgal-h">Виджеты обзора</h2><button type="button" class="ibtn" data-close aria-label="Закрыть">{ico("x")}</button></div>
  <label class="inp inp--s wgal__q">{ico("search")}<span class="sr-only">Найти виджет</span><input type="search" data-wgal-q placeholder="Найти виджет" autocomplete="off"></label>
  <div class="wgal__b" data-wgal-b></div><p class="nv__e" data-wgal-e hidden>Такого виджета нет. Напишите нам, какой нужен: добавим в список.</p><p class="sr-only" aria-live="polite" data-wgal-live></p></div></div>
{cab_sheets.all_sheets(ico)}
<div class="pushs" data-pushs role="region" aria-label="Всплывающие уведомления"><div class="sr-only" aria-live="polite" data-push-live></div><div class="sr-only" role="alert" data-push-alert></div></div>
<div class="tip" role="tooltip" id="tip" data-tip-el></div>
<div class="toast" role="status" aria-live="polite" data-toast-el><span data-toast-t></span><button type="button" class="toast__a" data-toast-undo hidden>Отменить</button></div>
<script>window.CAB = {data};</script>
<script src="cab.js"></script>
</body>
</html>
'''


def destyle(html):
    """Инлайн-стили разметки → служебные классы u-N; правила дописываются в cab.css между метками."""
    import re
    css, names = {}, {}

    def tag(m):
        t = m.group(0)
        st = re.search(r'\sstyle="([^"]*)"', t).group(1)
        n = names.setdefault(st, f'u{len(names) + 1}')
        css[n] = st
        t = re.sub(r'\sstyle="[^"]*"', '', t)
        if re.search(r'\sclass="', t):
            return re.sub(r'\sclass="([^"]*)"', lambda c: f' class="{c.group(1)} {n}"', t, count=1)
        return re.sub(r'^<([a-zA-Z0-9]+)', lambda c: f'<{c.group(1)} class="{n}"', t)
    html = re.sub(r'<[a-zA-Z][^>]*\sstyle="[^"]*"[^>]*>', tag, html)
    path = D / 'cab.css'
    src = path.read_text(encoding='utf-8')
    a, b = '/* служебные классы: собраны из разметки cab_build.py */', '/* конец служебных классов */'
    tail = ''
    if a in src:  # правила после блока служебных классов сохраняем, перезаписываем только сам блок
        tail = src[src.index(b) + len(b):].lstrip('\n') if b in src else ''
        src = src[:src.index(a)].rstrip() + '\n'
    block = ''.join(f'.cab .{n}{{{v}}}\n' for n, v in css.items())  # вес как у бывшего inline-стиля
    path.write_text(src + f'\n{a}\n{block}{b}\n' + (f'\n{tail}' if tail else ''), encoding='utf-8')
    return html


if __name__ == '__main__':
    out = destyle(page().replace('<div class="tbl-w', '<div tabindex="0" role="region" aria-label="Таблица, прокручивается" class="tbl-w'))
    out = out.replace(' class=""', '')
    assert 'style="' not in out
    assert 'ё' not in out and 'Ё' not in out, 'буква ё'
    assert 'ChatGPT' not in out and 'OpenAI' not in out
    out = out.replace('href="https://enterno.io/upgrade"', 'href="upgrade.html"').replace('href="https://enterno.io/pricing"', 'href="pricing.html"')
    (D / OUT).write_text(out, encoding='utf-8')
    print('ok', OUT, len(out))
