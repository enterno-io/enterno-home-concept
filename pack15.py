#!/usr/bin/env python3
"""Пятнадцатая волна: коды ответа, заголовки, порты, DNS-записи и инструкции. Каталог и подробная страница каждого вида (RU и EN).

Страницы в kb_code.py, списки в pack15_data.py. Поиск, фильтры и стили общие с четырнадцатой волной.
"""
import json
import re

import build
import pack10 as P
import pack14 as W
import pack15_data as D
import kb_code as C
from pack10 import _

SITE = W.SITE
FILES = {  # ключ: (функция, title RU, title EN, описание RU, описание EN, адрес на сайте)
    'status-codes': (C.codes, 'Справочник HTTP-кодов состояния: коды ответа сервера', 'HTTP Status Codes Reference: All Server Response Codes', 'Справочник HTTP-кодов состояния: 1xx, 2xx успех, 3xx перенаправление, 4xx ошибки клиента, 5xx ошибки сервера. Что значит каждый код и что делать.', 'Reference of HTTP status codes: 1xx informational, 2xx success, 3xx redirection, 4xx client errors, 5xx server errors. What each code means and what to do.', '/status-codes'),
    'status-code': (C.code409, 'Код 409 Conflict: что означает, причины, как исправить', 'HTTP 409 Conflict Status Code: Meaning, Causes, How to Fix', 'Статус код 409 Conflict: что значит ошибка, частые причины и как исправить. Чем 409 отличается от 412, 422 и 423, примеры ответа и кода.', 'HTTP 409 Conflict means the request conflicts with the current state of the server. Common causes, fixes in code and how it differs from 412, 422 and 423.', '/status-codes/409-conflict'),
    'headers': (C.headers, 'Проверка HTTP-заголовков страницы онлайн: справочник', 'HTTP Headers Checker & Reference: Security, Cache, CORS', 'Справочник HTTP-заголовков: безопасность, кеширование, CORS, запрос и ответ. Что делает каждый заголовок, какое значение поставить и как проверить.', 'Reference of HTTP headers: security, caching, CORS, request and response. What each header does, which value to set and how to check it on your page.', '/headers'),
    'header': (C.xfo, 'X-Frame-Options: что это, SAMEORIGIN и DENY, настройка', 'X-Frame-Options: SAMEORIGIN, DENY and How to Set It', 'X-Frame-Options запрещает показывать страницу во фрейме и защищает от clickjacking. Значения DENY и SAMEORIGIN, настройка nginx и Apache, проверка.', 'X-Frame-Options controls whether a page can be displayed in a frame or iframe and stops clickjacking. DENY, SAMEORIGIN, nginx and Apache setup.', '/headers/x-frame-options'),
    'ports': (C.ports, 'Список портов TCP и UDP: популярные порты с объяснением', 'Common TCP/UDP Ports List: Port Numbers and What They Do', 'Список популярных TCP и UDP портов: HTTPS 443, SSH 22, DNS 53, RDP 3389, MySQL 3306 и другие. Стандартные и свободные порты, что можно открывать.', 'Common TCP and UDP port numbers in one list: SSH 22, DNS 53, HTTPS 443, SMB 445, MySQL 3306, RDP 3389, Redis 6379 and more, with security notes.', '/ports'),
    'port': (C.port443, 'Порт 443 (HTTPS): что это, для чего и как проверить', 'Port 443: HTTPS over TCP and UDP, and How to Check It', 'Порт 443 это стандартный порт HTTPS. Для чего он нужен, что значит ошибка 443, как проверить, открыт ли порт, и что делать, если он занят.', 'Port 443 is the standard HTTPS port: TCP carries HTTPS over TLS, UDP carries HTTP/3. What error 443 means and how to check that the port is open.', '/s/port-443'),
    'dns-record': (C.dns, 'Типы DNS-записей: A, AAAA, CNAME, MX, TXT, NS, SOA', 'DNS Record Types: A, AAAA, CNAME, MX, TXT, NS, SOA, CAA', 'Справочник по 10 типам DNS-записей: A, AAAA, CNAME, MX, TXT, NS, SOA, CAA, SRV, PTR. Что делает каждая, пример и какая запись нужна для вашей задачи.', 'Reference for 10 DNS record types: A, AAAA, CNAME, MX, TXT, NS, SOA, CAA, SRV and PTR. What each one does, an example and which one your task needs.', '/dns-record'),
    'dns-soa': (C.soa, 'SOA-запись DNS (Start of Authority): что это и как читать', 'SOA Record (Start of Authority): DNS Fields Explained', 'SOA-запись описывает зону DNS: serial, refresh, retry, expire, minimum TTL. Что значит каждое поле, как посмотреть SOA домена и когда менять serial.', 'The SOA record describes a DNS zone: serial, refresh, retry, expire and minimum TTL. What each field means, how to look it up and when to raise the serial.', '/dns-record/soa'),
    'how-to': (C.howto, 'Пошаговые инструкции: SSL, DNS, порты, мониторинг', 'How-to: Step-by-Step Guides for SSL, DNS and Monitoring', '110 пошаговых инструкций для сайта и сервера: SSL, DNS, почта, порты, мониторинг, скорость, защита и 152-ФЗ. С командами и примерами настроек.', '110 step-by-step guides for websites and servers: SSL, DNS, email, ports, monitoring, speed and protection. With commands and configuration examples.', '/how-to'),
    'how-to-guide': (C.guide, 'Как проверить доступность сайта и IP из России', 'How to Check Website and IP Availability from Russia', 'Как проверить доступность сайта или IP из России: узлы в Москве, DNS, реестр Роскомнадзора. Как отличить блокировку от проблем хостинга и CDN.', 'How to check website or IP availability from Russian nodes in Moscow. How to tell a Roskomnadzor block from hosting, routing and firewall problems.', '/s/how-to-check-site-availability-from-russia'),
}
UP = {'status-code': 'status-codes', 'header': 'headers', 'port': 'ports', 'dns-soa': 'dns-record', 'how-to-guide': 'how-to'}
KEYS = tuple(k for k in FILES if k not in UP)
P.FILES.update(FILES)


def ld(key, title, desc, path):
    en = W.en()
    n = {'status-codes': _('Коды ответа', 'Status codes'), 'headers': _('HTTP-заголовки', 'HTTP headers'), 'ports': _('Порты', 'Ports'), 'dns-record': _('DNS-записи', 'DNS records'), 'how-to': _('Инструкции', 'How-to guides'), 'status-code': '409 Conflict', 'header': 'X-Frame-Options', 'port': _('Порт 443', 'Port 443'), 'dns-soa': 'SOA', 'how-to-guide': _('Доступность из России', 'Availability from Russia')}
    base = build.T['en' if en else 'ru']['base']
    lang, url = 'en' if en else 'ru', base + path
    way = [(_('Главная', 'Home'), base + '/')] + ([(n[UP[key]], base + '/' + UP[key])] if key in UP else []) + [(n[key], url)]
    out = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': a, 'item': u} for k, (a, u) in enumerate(way)]}]
    org = {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Enterno.io', 'url': SITE}
    if key in UP:
        who, typ, made, img = org, 'TechArticle', None, 'og-default.png'
        if key in ('port', 'how-to-guide'):
            who, typ = {'@type': 'Person', '@id': SITE + '/about#author', 'name': _('Игорь Веренцов', 'Igor Verentsov'), 'url': SITE + '/about'}, 'Article'
            made, img = ('2026-04-17', 'seo/port-443.webp') if key == 'port' else ('2026-06-26', 'og-default.png')
        a = {'@context': 'https://schema.org', '@type': typ, '@id': url + '#article', 'headline': title, 'description': desc, 'url': url, 'inLanguage': lang, 'author': who, 'publisher': org, 'dateModified': '2026-12-28', 'mainEntityOfPage': url, 'image': SITE + '/assets/images/' + img}
        if made:  # у справочников сайт дату публикации не сообщает, поэтому не выдумываем
            a['datePublished'] = made
        out.append(a)
    else:
        i = 2 if en else 1
        rows = {'status-codes': [('/status-codes/' + r[0], ' '.join(D.code_name(r[0]))) for r in D.CODES], 'headers': [('/headers/' + r[0], D.head_name(r[0])) for r in D.HEAD],
                'ports': [(('/ports/' if r[0] in D.PREF else '/s/port-') + r[0], f'{r[0]} {r[2].split("/")[-1 if en else 0]}') for r in D.PORTS if r[0] in D.PPAGE | D.PREF], 'dns-record': [('/dns-record/' + r[0].lower(), r[0]) for r in D.DNS], 'how-to': [('/s/how-to-' + r[0], r[i + 1]) for r in D.HOW]}[key]
        out.append({'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': url + '#collection', 'name': title, 'description': desc, 'url': url, 'inLanguage': lang, 'publisher': org, 'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(rows), 'itemListElement': [{'@type': 'ListItem', 'position': p + 1, 'url': base + u, 'name': t} for p, (u, t) in enumerate(rows)]}})
        terms = {'status-codes': [(p, *D.code_name(r[0]), r[i]) for p, r in zip([u for u, _t in rows], D.CODES)], 'headers': [('/headers/' + r[0], '', D.head_name(r[0]), r[i + 1]) for r in D.HEAD],
                 'dns-record': [('/dns-record/' + r[0].lower(), r[0], r[0], r[i]) for r in D.DNS]}.get(key)
        if terms:  # на сайте справочник размечен терминами: сохраняем
            out.append({'@context': 'https://schema.org', '@type': 'DefinedTermSet', '@id': url + '#terms', 'name': title, 'url': url, 'inLanguage': lang, 'hasDefinedTerm': [{'@type': 'DefinedTerm', **({'termCode': c} if c else {}), 'name': n_, 'description': d, 'url': base + u} for u, c, n_, d in terms]})
    return ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in out)


if __name__ == '__main__':
    for lang in ('ru', 'en'):
        for key in FILES:
            f = key + ('' if lang == 'ru' else '-en') + '.html'
            out = P.page(key, lang, FILES, 'pack14', ld)
            out = out.replace('<link rel="stylesheet" href="pack14.css">', ''.join(f'<link rel="stylesheet" href="{c}.css">\n' for c in ('pack11', 'pack12', 'pack14', 'kb')).rstrip(), 1)
            out = out.replace('<script src="pack14.js">', '<script src="pack11-core.js"></script>\n<script type="application/json" id="p11d">{}</script>\n<script src="pack11.js"></script>\n<script src="pack14-core.js"></script>\n<script src="pack14.js"></script>\n<script src="kb.js">', 1)
            if key in UP:
                out = out.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1)
            out = out.replace('</head>', '<noscript><link rel="stylesheet" href="nojs.css"></noscript>\n</head>', 1)
            for k in KEYS + W.KEYS:  # меню и подвал ведут в разделы концепта
                out = re.sub(r'href="(?:https://enterno\.io)?(?:/en)?/' + k + '"', f'href="{k}{"-en" if lang == "en" else ""}.html"', out)
            (build.D / f).write_text(out, encoding='utf-8')
            print('ok', f)
