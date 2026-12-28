"""Служебные страницы: python3 pack17.py [ключ ...]. Содержимое в svc_a.py."""
import json
import re
import sys

import build
import pack10 as P
import pack14 as W
import pack15 as R
import svc_a as A
from pack10 import _

SITE = W.SITE
FILES = {
    'about': (A.about, 'О Enterno.io: сервис проверки и мониторинга сайтов', 'About Enterno.io: Website Checking and Monitoring', 'Кто делает Enterno.io, что умеет сервис, на чем зарабатывает и чего проверка не покажет. 69 инструментов, свои узлы в 8 городах.', 'Who makes Enterno.io, what it does, how it earns and what a check cannot show. 69 tools and our own nodes in 8 cities.', '/about'),
    'contact': (A.contact, 'Контакты Enterno.io: поддержка, продажи, безопасность', 'Contact Enterno.io: Support, Sales and Security', 'Свяжитесь с Enterno.io: поддержка, тарифы и партнерство, безопасность, документы. Адреса почты, Telegram и сроки ответа.', 'Contact Enterno.io: support, sales and partnership, security, legal. Email addresses, Telegram and reply times.', '/contact'),
    'help': (A.help_, 'Справка Enterno.io: проверки, мониторинг, тарифы, API', 'Enterno.io Help: Checks, Monitoring, Plans and API', 'Справка Enterno.io: как проверить сайт, настроить мониторинг и уведомления, выбрать тариф, подключить API. Поиск по вопросам.', 'Enterno.io help: how to check a site, set up monitoring and alerts, choose a plan and connect the API. Search by question.', '/help'),
    'changelog': (A.changelog, 'Changelog: что нового в Enterno.io', 'Changelog: What Is New in Enterno.io', 'История изменений Enterno.io: новые возможности, исправления и безопасность по месяцам. Фильтр, поиск и подписка по RSS.', 'Enterno.io changelog: new features, fixes and security changes by month. Filter, search and RSS feeds.', '/changelog'),
    'monitoring-ips': (A.ips, 'IP-адреса мониторинга Enterno.io для белого списка', 'Enterno.io Monitoring IP Addresses for Allow Lists', 'IP-адреса, с которых приходят проверки Enterno.io: 8 городов, выгрузка TXT и JSON, готовые правила nginx, UFW, nftables и Cloudflare.', 'IP addresses our checks come from: 8 cities, TXT and JSON files, ready rules for nginx, UFW, nftables and Cloudflare.', '/monitoring-ips'),
    'methodology': (A.methodology, 'Методология Enterno.io: как считаются оценки сайта', 'Enterno.io Methodology: How Website Scores Work', 'Открытые формулы оценок Enterno.io: веса и шкалы Health Score, Security Grade, SSL/TLS Grade и AI-Readiness. Почему балл меняется.', 'Open formulas behind Enterno.io scores: weights and scales of Health Score, Security Grade, SSL/TLS Grade and AI-Readiness.', '/methodology'),
}
KEYS = tuple(FILES)
P.FILES.update(FILES)
TYPE = {'about': 'AboutPage', 'contact': 'ContactPage', 'help': 'CollectionPage', 'changelog': 'WebPage', 'monitoring-ips': 'WebPage', 'methodology': 'CollectionPage'}


def ld(key, title, desc, path):
    en = W.en()
    base = build.T['en' if en else 'ru']['base']
    url = base + path
    n = {'about': _('О проекте', 'About'), 'contact': _('Контакты', 'Contact'), 'help': _('Справка', 'Help'), 'changelog': _('История изменений', 'Changelog'), 'monitoring-ips': _('IP-адреса', 'IP addresses'), 'methodology': _('Методология', 'Methodology')}[key]
    way = [(_('Главная', 'Home'), base + '/')] + ([(_('Мониторинг', 'Monitoring'), base + '/monitoring')] if key == 'monitoring-ips' else []) + [(n, url)]
    org = {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Enterno.io', 'url': SITE}
    pg = {'@context': 'https://schema.org', '@type': TYPE[key], '@id': url + '#page', 'name': title, 'description': desc, 'url': url, 'inLanguage': 'en' if en else 'ru', 'publisher': org}
    if key in ('about', 'contact'):
        pg['mainEntity'] = dict(org, foundingDate='2025') if key == 'about' else dict(org, contactPoint=[{'@type': 'ContactPoint', 'contactType': c, 'email': m, 'availableLanguage': ['ru', 'en']} for c, m in [('customer support', 'support@enterno.io'), ('sales', 'sales@enterno.io'), ('security', 'security@enterno.io'), ('legal', 'legal@enterno.io')]])
    if key == 'changelog':
        pg['dateModified'] = A.LOG[0][0]
    if key == 'methodology':
        pg['speakable'] = {'@type': 'SpeakableSpecification', 'cssSelector': ['h1', '.tldr', '.compare-table']}
        pg['license'] = 'https://creativecommons.org/licenses/by/4.0/'
    more = [{'@context': 'https://schema.org', '@type': 'Dataset', '@id': url + '#data', 'name': _('Веса и шкалы оценок Enterno.io', 'Enterno.io score weights and scales'), 'description': desc, 'url': url, 'inLanguage': 'en' if en else 'ru', 'creator': org, 'license': 'https://creativecommons.org/licenses/by/4.0/', 'isAccessibleForFree': True}] if key == 'methodology' else []
    return ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in more + [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': a, 'item': u} for k, (a, u) in enumerate(way)]}, pg])


if __name__ == '__main__':
    for lang in ('ru', 'en'):
        for key in sys.argv[1:] or FILES:
            f = key + ('' if lang == 'ru' else '-en') + '.html'
            out = P.page(key, lang, FILES, 'pack14', ld)
            out = out.replace('<link rel="stylesheet" href="pack14.css">', ''.join(f'<link rel="stylesheet" href="{c}.css">\n' for c in ('pack11', 'pack12', 'pack14', 'kb', 'svc')).rstrip(), 1)
            out = out.replace('<script src="pack14.js">', '<script src="pack11-core.js"></script>\n<script type="application/json" id="p11d">{}</script>\n<script src="pack11.js"></script>\n<script src="pack14-core.js"></script>\n<script src="pack14.js"></script>\n<script src="svc.js">', 1)
            out = out.replace('</head>', '<noscript><link rel="stylesheet" href="nojs.css"></noscript>\n</head>', 1)
            for k in KEYS + R.KEYS + W.KEYS:
                out = re.sub(r'href="(?:https://enterno\.io)?(?:/en)?/' + k + '"', f'href="{k}{"-en" if lang == "en" else ""}.html"', out)
            (build.D / f).write_text(out, encoding='utf-8')
            print('ok', f)
