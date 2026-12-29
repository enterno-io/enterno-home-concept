"""Сбои, рейтинги, поиск, FAQ, шпаргалки, отчет, бизнес в России: python3 pack19.py [ключ ...]. Содержимое в out_a.py и out_b.py."""
import json
import re
import sys

import build
import out_a as A
import out_b as B
import pack10 as P
import pack14 as W
import pack15 as R
import pack17 as S
from pack10 import _

SITE = W.SITE
FILES = {
    'outages': (A.outages, 'Не работает сайт? Детектор сбоев: Сбербанк, ВК, Телеграм, Ozon и еще 48 сервисов', 'Is it down? Live status: 55 global and 43 Russian services', 'Не открывается сайт или приложение? Узнайте, сбой у сервиса или проблема у вас: 52 сервиса, проверка каждые 5 минут из Москвы.', 'Is it down right now? 55 global services checked every 5 minutes from the US and EU, and Russian services from Moscow.', '/outages'),
    'outage-service': (A.outage_service, 'HeadHunter не работает? Сбой или нет, статус сейчас · Enterno.io', 'Is HeadHunter down? Live status and outage history · Enterno.io', 'Работает ли HeadHunter прямо сейчас: проверка из Москвы каждые 5 минут, время ответа, история сбоев и что делать, если не открывается только у вас.', 'Is HeadHunter down right now? Checks from Moscow every 5 minutes, response time, outage history and what to do if it fails only for you.', '/outages/hh'),
    'ratings': (A.ratings, 'Рейтинги Enterno.io: свои замеры и открытая формула', 'Enterno.io Ratings: Our Own Measurements, Open Formula', 'Рейтинги сервисов по собственным замерам: сначала публикуем формулу, потом балл. Данные открыты, место купить нельзя.', 'Service ratings based on our own measurements: the formula comes first, then the score. Open data, places are not for sale.', '/ratings'),
    'rating-hosting': (A.rating_hosting, 'Рейтинг хостинг-провайдеров России 2026 · Enterno.io', 'Russian Hosting Providers Rating 2026 · Enterno.io', 'Рейтинг хостингов России по замерам: 27 провайдеров с баллом, фильтры по цене, типу, IPv6, HTTP/3 и SLA. Открытая формула и CSV.', 'Russian hosting rating by measurements: 27 scored providers, filters by price, type, IPv6, HTTP/3 and SLA. Open formula and CSV.', '/ratings/hosting-russia'),
    'rating-provider': (A.rating_provider, 'Selectel в рейтинге хостинг-провайдеров России · Enterno.io', 'Selectel in the Russian Hosting Rating · Enterno.io', 'Selectel в рейтинге хостингов: 71 балл из 100, 12 проверок с датами, цены на облако и выделенные серверы.', 'Selectel in the hosting rating: 71 of 100, 12 dated checks, prices for cloud and dedicated servers.', '/ratings/hosting-russia/selectel'),
    'search': (B.search, 'Поиск · Enterno.io', 'Search · Enterno.io', 'Поиск по инструментам, статьям, кодам ответа, портам, заголовкам, записям DNS, рецептам и вопросам.', 'Search across tools, articles, status codes, ports, headers, DNS records, recipes and questions.', '/search'),
    'faq': (B.faq, 'Вопросы и ответы о сайтах, SSL, DNS и мониторинге · Enterno.io', 'FAQ: Websites, SSL, DNS and Monitoring · Enterno.io', 'Короткие ответы на частые вопросы: сайт не открывается, сертификат, DNS, письма в спаме, robots.txt, мониторинг и 152-ФЗ.', 'Short answers to common questions: site will not open, certificates, DNS, emails in spam, robots.txt and monitoring.', '/faq'),
    'cheatsheets': (B.cheatsheets, 'Шпаргалки curl, nginx и .htaccess: 121 команда · Enterno.io', 'curl, nginx and .htaccess Cheat Sheets: 121 Commands', 'Готовые команды curl и настройки nginx и .htaccess: редиректы, SSL, кеш, заголовки. Подставьте домен и скопируйте.', 'Ready curl commands and nginx and .htaccess snippets: redirects, SSL, cache, headers. Put in your domain and copy.', '/cheatsheets'),
    'state-of-web-security': (B.web_security, 'Безопасность популярных сайтов, ноябрь 2026: HSTS, CSP, TLS', 'State of Web Security, November 2026: HSTS, CSP, TLS', 'Сколько популярных сайтов ставят HSTS и CSP, принимают TLS 1.0 и закрывают ИИ-роботов. Замер 10 000 доменов, CSV, CC BY 4.0.', 'How many popular sites set HSTS and CSP, accept TLS 1.0 and block AI crawlers. 10,000 domains measured, CSV, CC BY 4.0.', '/state-of-web-security'),
    'yandex-stack': (B.yandex_stack, 'Мониторинг сайтов для российского бизнеса · Enterno.io', 'Website Monitoring for Business in Russia · Enterno.io', 'Мониторинг сайта из Москвы: доступность, сертификат, домен, реестр РКН, 152-ФЗ. Оплата в рублях, уведомления в Telegram и Битрикс24.', 'Website monitoring from Moscow: uptime, certificate, domain, RKN registry, 152-FZ. Payment in rubles, Telegram and Bitrix24 alerts.', '/yandex-stack'),
}
KEYS = tuple(FILES)
P.FILES.update(FILES)
NAME = {'outages': ('Сбои', 'Outages'), 'ratings': ('Рейтинги', 'Ratings'), 'rating-hosting': ('Хостинг-провайдеры', 'Hosting providers'), 'outage-service': ('HeadHunter', 'HeadHunter'), 'rating-provider': ('Selectel', 'Selectel'), 'faq': ('Вопросы и ответы', 'FAQ'), 'cheatsheets': ('Шпаргалки', 'Cheat sheets'), 'state-of-web-security': ('Безопасность сайтов', 'Web security'), 'yandex-stack': ('Для бизнеса в России', 'For business in Russia')}
UP = {'outage-service': ['outages'], 'rating-hosting': ['ratings'], 'rating-provider': ['ratings', 'rating-hosting']}
TYPE = {'outages': 'CollectionPage', 'ratings': 'CollectionPage', 'rating-hosting': 'CollectionPage', 'faq': 'CollectionPage', 'cheatsheets': 'TechArticle'}


def ld(key, title, desc, path):
    if key == 'search':
        return ''  # выдача закрыта от поиска, WebSite и SearchAction остаются на главной
    en = W.en()
    base = build.T['en' if en else 'ru']['base']
    org = {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Enterno.io', 'url': SITE}
    pg = {'@context': 'https://schema.org', '@type': TYPE.get(key, 'WebPage'), '@id': base + path + '#page', 'name': title, 'description': desc, 'url': base + path, 'inLanguage': 'en' if en else 'ru', 'publisher': org}
    out = [pg]
    if key in ('outages', 'rating-hosting'):
        rows = [(P._(r[1], r[2]), '/outages/' + r[0]) for r in A.svcs()] if key == 'outages' else [(p['n'], '/ratings/hosting-russia/' + p['s']) for p in A.RANK]
        pg['mainEntity'] = {'@type': 'ItemList', 'numberOfItems': len(rows), 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': n, 'url': base + u} for k, (n, u) in enumerate(rows)]}
    if key == 'cheatsheets':
        pg['headline'] = title
        pg['author'] = org
    if key in ('rating-hosting', 'state-of-web-security'):
        f = '/ratings/hosting-russia/scores.csv' if key == 'rating-hosting' else '/state-of-web-security.csv'
        out.append({'@context': 'https://schema.org', '@type': 'Dataset', 'name': title, 'description': desc, 'url': base + path, 'creator': org, 'license': 'https://creativecommons.org/licenses/by/4.0/', 'isAccessibleForFree': True, 'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': SITE + f}]})
    way = [(_('Главная', 'Home'), '/')] + ([(_('Мониторинг', 'Monitoring'), '/monitoring')] if key == 'yandex-stack' else [(_('Исследования', 'Research'), '/research')] if key == 'state-of-web-security' else []) + [(_(*NAME[k]), FILES[k][5]) for k in UP.get(key, []) + [key]]
    out.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': n, 'item': base + u} for k, (n, u) in enumerate(way)]})
    return ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in out)


if __name__ == '__main__':
    for lang in ('ru', 'en'):
        for key in sys.argv[1:] or FILES:
            f = key + ('' if lang == 'ru' else '-en') + '.html'
            out = P.page(key, lang, FILES, 'pack14', ld)
            out = out.replace('<link rel="stylesheet" href="pack14.css">', ''.join(f'<link rel="stylesheet" href="{c}.css">\n' for c in ('pack11', 'pack12', 'pack14', 'kb', 'svc', 'pack19')).rstrip(), 1)
            out = out.replace('<script src="pack14.js">', '<script src="pack11-core.js"></script>\n<script type="application/json" id="p11d">{}</script>\n<script src="pack11.js"></script>\n<script src="pack14-core.js"></script>\n<script src="pack14.js">', 1).replace('<script src="ui.js">', '<script src="svc.js"></script>\n<script src="pack19.js"></script>\n<script src="ui.js">', 1)
            out = out.replace('</head>', '<noscript><link rel="stylesheet" href="nojs.css"></noscript>\n</head>', 1)
            for k in KEYS + S.KEYS + R.KEYS + W.KEYS:
                out = re.sub(r'href="(?:https://enterno\.io)?(?:/en)?/' + k + '"', f'href="{k}{"-en" if lang == "en" else ""}.html"', out)
            (build.D / f).write_text(out, encoding='utf-8')
            print('ok', f, len(out) // 1024)
