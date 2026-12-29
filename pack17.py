"""Служебные страницы: python3 pack17.py [ключ ...]. Содержимое в svc_a.py, документы в svc_b.py, экраны одного действия в svc_c.py.
500, 503 и «нет сети» собирает svc_err.py: им нельзя зависеть от общих файлов."""
import json
import re
import sys

import build
import pack10 as P
import pack14 as W
import pack15 as R
import svc_a as A
import svc_b as B
import svc_c as C
from pack10 import _

SITE = W.SITE
FILES = {
    'about': (A.about, 'О Enterno.io: сервис проверки и мониторинга сайтов', 'About Enterno.io: Website Checking and Monitoring', 'Кто делает Enterno.io, что умеет сервис, на чем зарабатывает и чего проверка не покажет. 69 инструментов, свои узлы в 8 городах.', 'Who makes Enterno.io, what it does, how it earns and what a check cannot show. 69 tools and our own nodes in 8 cities.', '/about'),
    'contact': (A.contact, 'Контакты Enterno.io: поддержка, продажи, безопасность', 'Contact Enterno.io: Support, Sales and Security', 'Свяжитесь с Enterno.io: поддержка, тарифы и партнерство, безопасность, документы. Адреса почты, Telegram и сроки ответа.', 'Contact Enterno.io: support, sales and partnership, security, legal. Email addresses, Telegram and reply times.', '/contact'),
    'help': (A.help_, 'Справка Enterno.io: проверки, мониторинг, тарифы, API', 'Enterno.io Help: Checks, Monitoring, Plans and API', 'Справка Enterno.io: как проверить сайт, настроить мониторинг и уведомления, выбрать тариф, подключить API. Поиск по вопросам.', 'Enterno.io help: how to check a site, set up monitoring and alerts, choose a plan and connect the API. Search by question.', '/help'),
    'changelog': (A.changelog, 'Changelog: что нового в Enterno.io', 'Changelog: What Is New in Enterno.io', 'История изменений Enterno.io: новые возможности, исправления и безопасность по месяцам. Фильтр, поиск и подписка по RSS.', 'Enterno.io changelog: new features, fixes and security changes by month. Filter, search and RSS feeds.', '/changelog'),
    'monitoring-ips': (A.ips, 'IP-адреса мониторинга Enterno.io для белого списка', 'Enterno.io Monitoring IP Addresses for Allow Lists', 'IP-адреса, с которых приходят проверки Enterno.io: 8 городов, выгрузка TXT и JSON, готовые правила nginx, UFW, nftables и Cloudflare.', 'IP addresses our checks come from: 8 cities, TXT and JSON files, ready rules for nginx, UFW, nftables and Cloudflare.', '/monitoring-ips'),
    'methodology': (A.methodology, 'Методология Enterno.io: как считаются оценки сайта', 'Enterno.io Methodology: How Website Scores Work', 'Открытые формулы оценок Enterno.io: веса и шкалы Health Score, Security Grade, SSL/TLS Grade и AI-Readiness. Почему балл меняется.', 'Open formulas behind Enterno.io scores: weights and scales of Health Score, Security Grade, SSL/TLS Grade and AI-Readiness.', '/methodology'),
    'privacy': (B.make('privacy'), 'Политика конфиденциальности Enterno.io', 'Enterno.io Privacy Policy', 'Какие данные собирает Enterno.io, где и сколько они хранятся, кому передаются. Реестр cookie, копия ваших данных и отзыв согласия.', 'What data Enterno.io collects, where it is stored and who receives it. Cookie inventory, a copy of your data and your rights.', '/privacy'),
    'offer': (B.make('offer'), 'Публичная оферта Enterno.io: тарифы, оплата, возврат', 'Enterno.io Terms of Service: Plans, Payment, Refunds', 'Условия договора с Enterno.io: состав тарифов и лимиты, порядок оплаты, возврат денег за 7 дней, ответственность сторон.', 'Terms of the agreement with Enterno.io: plans and limits, payment, refunds within 7 days, rights and liability of the parties.', '/offer'),
    'consent': (B.make('consent'), 'Согласие на обработку персональных данных · Enterno.io', 'Personal Data Processing Consent · Enterno.io', 'Текст согласия на обработку персональных данных по 152-ФЗ: какие данные, для каких целей, сколько действует и как его отозвать.', 'Consent to personal data processing under Russian law 152-FZ: which data, for what purposes, how long it lasts and how to withdraw it.', '/consent'),
    'marketing-consent': (B.make('marketing-consent'), 'Согласие на получение рекламы · Enterno.io', 'Consent to Advertising Emails · Enterno.io', 'Необязательное согласие на рекламные письма Enterno.io: какие письма приходят, какие данные нужны и как отписаться.', 'The optional consent to advertising emails from Enterno.io: what we send, what data is used and how to unsubscribe.', '/marketing-consent'),
    'reviews-rules': (B.make('reviews-rules'), 'Правила отзывов · Enterno.io', 'Review Rules · Enterno.io', 'Кто может оставить отзыв на Enterno.io, что в нем запрещено, как проходит модерация и как пожаловаться на отзыв.', 'Who can post a review on Enterno.io, what is not allowed, how moderation works and how to report a review.', '/reviews-rules'),
    'unsubscribe': (C.unsubscribe, 'Отписка от рассылки · Enterno.io', 'Unsubscribe · Enterno.io', 'Отписка от рекламных писем Enterno.io одной кнопкой. Уведомления мониторинга продолжат приходить.', 'Unsubscribe from Enterno.io marketing emails with one button. Monitoring alerts keep coming.', '/unsubscribe'),
    'email-change': (C.email_change, 'Смена почты · Enterno.io', 'Email Change · Enterno.io', 'Подтверждение или отмена смены почты аккаунта Enterno.io.', 'Confirm or cancel an email change for your Enterno.io account.', '/email-change'),
    'watch-confirm': (C.watch_confirm, 'Подтверждение мониторинга · Enterno.io', 'Confirm Monitoring · Enterno.io', 'Подтвердите почту, чтобы Enterno.io начал следить за сайтом и присылать уведомления.', 'Confirm your email so that Enterno.io starts watching the site and sending alerts.', '/watch-confirm'),
    'reviews-complaint-confirm': (C.complaint, 'Подтверждение жалобы · Enterno.io', 'Confirm the Report · Enterno.io', 'Подтверждение жалобы на отзыв, отправленной с вашей почты.', 'Confirm the review report sent with your email address.', '/reviews-complaint-confirm'),
    'successful-payment': (C.paid, 'Статус оплаты · Enterno.io', 'Payment Status · Enterno.io', 'Состояние последнего платежа и что делать дальше.', 'The state of your latest payment and what to do next.', '/successful-payment'),
    'failed-payment': (C.unpaid, 'Оплата не завершена · Enterno.io', 'Payment Not Completed · Enterno.io', 'Платеж отменен или не прошел. Возможные причины и как попробовать снова.', 'The payment was cancelled or failed. Possible reasons and how to try again.', '/failed-payment'),
    '403': (C.forbidden, '403: нет доступа · Enterno.io', '403: Access Denied · Enterno.io', 'Страница закрыта: войдите, смените аккаунт или напишите в поддержку с номером запроса.', 'This page is closed: sign in, switch accounts or contact support with the request ID.', '/403'),
}
KEYS = tuple(FILES)
P.FILES.update(FILES)
TYPE = {'about': 'AboutPage', 'contact': 'ContactPage', 'help': 'CollectionPage', 'changelog': 'WebPage', 'monitoring-ips': 'WebPage', 'methodology': 'CollectionPage'}
CALM = ('unsubscribe', 'email-change', 'watch-confirm', 'reviews-complaint-confirm', 'successful-payment', 'failed-payment', '403')  # экраны вне поиска: без разметки для поисковиков


def ld(key, title, desc, path):
    if key in CALM:
        return ''
    en = W.en()
    base = build.T['en' if en else 'ru']['base']
    url = base + path
    n = {'about': _('О проекте', 'About'), 'contact': _('Контакты', 'Contact'), 'help': _('Справка', 'Help'), 'changelog': _('История изменений', 'Changelog'), 'monitoring-ips': _('IP-адреса', 'IP addresses'), 'methodology': _('Методология', 'Methodology')}.get(key) or _(*B.DOCS[key][:2])
    way = [(_('Главная', 'Home'), base + '/')] + ([(_('Мониторинг', 'Monitoring'), base + '/monitoring')] if key == 'monitoring-ips' else []) + [(n, url)]
    org = {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Enterno.io', 'url': SITE}
    pg = {'@context': 'https://schema.org', '@type': TYPE.get(key, 'WebPage'), '@id': url + '#page', 'name': title, 'description': desc, 'url': url, 'inLanguage': 'en' if en else 'ru', 'publisher': org}
    if key in ('about', 'contact'):
        pg['mainEntity'] = dict(org, foundingDate='2025') if key == 'about' else dict(org, contactPoint=[{'@type': 'ContactPoint', 'contactType': c, 'email': m, 'availableLanguage': ['ru', 'en']} for c, m in [('customer support', 'support@enterno.io'), ('sales', 'sales@enterno.io'), ('security', 'security@enterno.io'), ('legal', 'legal@enterno.io')]])
    if key in B.DOCS:
        pg['dateModified'] = B.DOCS[key][5 if en else 4]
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
