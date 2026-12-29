"""Служебные страницы, часть 2: документы. Текст документов лежит в svc_docs.json дословно с сайта (29.12.2026),
меняется только разметка: якоря пунктов, ссылки между пунктами, таблицы. Имя и ИНН заменены пометкой."""
import json
import re

import build
from kb_code import lk
from kb_ref import X
from pack10 import L, _, btn, hero, ic, table
from pack11 import bar

DOC = json.loads((build.D / 'svc_docs.json').read_text(encoding='utf-8'))
# ключ: (RU, EN, дата RU, дата EN, ISO RU, ISO EN)
DOCS = {'privacy': ('Политика конфиденциальности', 'Privacy Policy', '1 января 2026', 'November 11, 2026', '2026-01-01', '2026-11-11'),
        'offer': ('Публичная оферта', 'Terms of Service', '11 ноября 2026', 'November 11, 2026', '2026-11-11', '2026-11-11'),
        'consent': ('Согласие на обработку данных', 'Personal data consent', '28 октября 2026', 'October 28, 2026', '2026-10-28', '2026-10-28'),
        'marketing-consent': ('Согласие на рекламу', 'Advertising emails consent', '28 октября 2026, вторая', 'October 28, 2026, second', '2026-10-28', '2026-10-28'),
        'reviews-rules': ('Правила отзывов', 'Review rules', '30 сентября 2026', 'September 30, 2026', '2026-09-30', '2026-09-30')}
CYR = re.compile('[А-Яа-яЁё]')


def page(k):
    return k + X('', '-en') + '.html'


def is_ru(h):
    """Русский абзац в английской версии: обязывающий текст там приведен на русском."""
    t = re.sub(r'<[^>]+>', '', h)
    return len(CYR.findall(t)) > len(re.findall('[A-Za-z]', t))


def links(h, k):
    """Свои документы открываются в макете, остальное на сайте."""
    for d in DOCS:
        h = re.sub(r'href="https://enterno\.io(?:/en)?/' + d + r'(#[^"]*)?"', lambda m: f'href="{page(d)}{m[1] or ""}"', h)
    return h


def clauses(d, h):
    """Якорь у каждого пункта вида 6.3 и ссылки «п. 6.3» на него. Слова не меняются."""
    return re.sub(r'<p>((\d+)\.(\d+)(?:\.(\d+))?\.)\s', lambda m: f'<p id="p{m[2]}-{m[3]}{"-" + m[4] if m[4] else ""}">{m[1]} ', h)


def cross(h):
    ids = set(re.findall(r'id="(p\d+-\d+(?:-\d+)?)"', h))

    def one(m):
        a = 'p' + m[2].replace('.', '-')
        return f'{m[1]}<a href="#{a}">{m[2]}</a>' if a in ids else m[0]
    return re.sub(r'(\bп\.[ \u00a0])(\d+\.\d+)(?![\d.]*\d)', one, h)


def rows(h):
    """Таблица реквизитов: первый столбец становится заголовком строки."""
    h = re.sub(r'<tr>\s*<td>(.*?)</td>', r'<tr><th scope="row">\1</th>', h, flags=re.S)
    return h.replace('<table>', f'<table class="sd-req"><caption class="sr">{_("Реквизиты", "Details")}</caption>')


def text(k):
    d = DOC[k][X('ru', 'en')]
    s = [(a, t, rows(clauses(k, h)) if '<table>' in h else clauses(k, h)) for a, t, h in d['s']]
    en = X(False, True)
    out, toc = '', []

    def wrap(h):
        """В английской версии русские куски получают lang=ru."""
        if not en:
            return h
        b = re.findall(r'<(p|ul|ol|table|h3|h4)\b(.*?)</\1>', h, flags=re.S)
        b = [f'<{t}{x}</{t}>' for t, x in b]
        assert re.sub(r'\s', '', ''.join(b)) == re.sub(r'\s', '', h), 'разбор блоков потерял текст'
        return ''.join(f'<div lang="ru">{x}</div>' if is_ru(x) else x for x in b)
    if d['pre']:
        out += wrap(d['pre'])
    for a, t, h in s:
        r = en and is_ru(t)
        toc.append((a, t, r))
        body = f'<h2 id="{a}">{t}</h2>{h if r else wrap(h)}'
        out += f'<div lang="ru">{body}</div>' if r else body
    out = out.replace('<p>Настроить cookie</p>', '<p><a class="btn btn--ghost" href="#privInventoryTitle">Настроить cookie</a></p>').replace('<p>Manage cookie preferences</p>', '<p><a class="btn btn--ghost" href="#privInventoryTitle">Manage cookie preferences</a></p>')
    return cross(links(out, k)), toc


def cookies():
    """Реестр cookie, выгрузка данных и журнал согласий: те же три блока, что под политикой на сайте."""
    body = [[f'<code>{n}</code>', c, r, w + (f' {o}' if o else ''),
             f'<span class="sv-k">{_("Обязательный", "Required")}</span>' if g == 'necessary' else f'<button type="button" class="btn btn--ghost btn--sm" data-ck aria-label="{_("Отключить", "Disable")} {n}">{_("Отключить", "Disable")}</button>']
            for n, g, c, r, w, o in DOC['cookies'][X('ru', 'en')]]
    t = table(_('Реестр cookie', 'Cookie inventory'), [_('Имя', 'Name'), _('Категория', 'Category'), _('Срок', 'Retention'), _('Назначение', 'Purpose'), _('Управление', 'Control')], body, 'sd-ck')
    login = btn(_('Войти', 'Sign in'), L('/login'), 'ghost')
    return [('privInventoryTitle', _('Реестр cookie', 'Cookie inventory'), f'<p>{_("Все cookie, которые ставит сайт: зачем нужны, сколько живут и как их отключить.", "Every cookie the site sets: why it exists, how long it lives and how to turn it off.")}</p>{t}<p class="sr" id="ck-n" role="status"></p>'),
            ('privDsarTitle', _('Копия ваших данных', 'A copy of your data'), f'<p>{_("После входа можно скачать отчет о данных аккаунта в JSON или PDF. Запрос доступен раз в 24 часа. Ключи API и секреты в отчете скрыты, данных карт и паролей в нем нет.", "Once signed in you can download a report on your account data in JSON or PDF. One request per 24 hours. API keys and secrets are masked, card details and passwords are never included.")}</p><p>{login}</p>'),
            ('privConsentTitle', _('Журнал согласий', 'Consent log'), f'<p>{_("В аккаунте видно, когда вы приняли оферту и политику и какие согласия действуют сейчас. Выбор по cookie хранится в браузере и сбрасывается вместе с ними.", "Your account shows when you accepted the terms and the policy and which consents are active now. Cookie choices live in the browser and reset when you clear cookies.")}</p>')]


# Краткое содержание: якорь раздела и одна строка. Каждая строка сверена с разделом, на который ведет.
LEAD = {'privacy': ('Какие данные собирает Enterno.io, где они лежат, сколько хранятся и как их удалить.', 'What data Enterno.io collects, where it is kept and how to get a copy or have it deleted.'),
        'offer': ('Условия договора: что входит в тариф, как проходит оплата, когда вернем деньги.', 'The terms of the agreement: what a plan includes, how payment works and when you get a refund.'),
        'consent': ('Текст, на который ссылается галочка при регистрации и в форме обращения.', 'The text behind the checkbox on the sign-up and contact forms.'),
        'marketing-consent': ('Необязательное согласие на письма о новых функциях, тарифах и скидках.', 'An optional consent to emails about new features, plans and discounts.'),
        'reviews-rules': ('Кто может оставить отзыв, что в нем запрещено и как пожаловаться.', 'Who can post a review, what is not allowed and how to report one.')}
TLDR = {
    'privacy': ([('s3', 'Храним почту, имя, пароль в виде хеша, адреса проверяемых сайтов и технические данные о визите'), ('s6', 'Данные граждан РФ хранятся только в базах на территории России'), ('s7', 'Номера карт к нам не попадают, платежи принимает Robokassa'), ('p6-3', 'Историю проверок храним от 90 дней, историю мониторов от 365, дольше, если это дает тариф'), ('s10', 'Копию данных и удаление аккаунта найдете в настройках, на письма ответим за 30 дней')],
                [('s2', 'We keep your email, hashed password, IP address and the URLs you check'), ('s4', 'Data is stored on servers in Russia, but some services abroad process part of it, see section 5'), ('s5', 'Google Analytics loads only after you agree, OpenAI is used only when you ask for an AI summary'), ('s5', 'Card details are entered on the Robokassa page and never reach us'), ('s6', 'You can download a copy of your data in Settings')]),
    'offer': ([('p7-1', 'Тариф включается сразу после оплаты, ждать не дольше 5 минут'), ('p6-5', 'Подписка сама не продлевается, напоминание придет за 3 дня до конца'), ('p10-1', 'Физлицо может запросить полный возврат в течение 7 дней после оплаты, если тарифом почти не пользовались'), ('p10-6', 'За неизрасходованные кредиты AI Visibility деньги тоже возвращаются'), ('p12-2', 'О существенных изменениях предупредим письмом за 14 дней')],
              [('s7', 'A plan switches on right after payment'), ('s6', 'You are charged in Russian rubles, dollar prices are for reference'), ('s10', 'You can ask for a full refund within 7 days if the plan was barely used'), ('s8', 'The availability target is 99.5%'), ('s12', 'We email you about material changes')]),
    'consent': ([('p1-2', 'Согласие дают отдельной галочкой, заранее она не стоит'), ('s3', 'Оно касается почты, имени, настроек аккаунта и технических данных о визите'), ('p8-4', 'Данные обрабатываются в России и за границу не передаются'), ('p10-2', 'Отозвать согласие можно письмом или на странице политики'), ('p10-3', 'После отзыва данные удалим за 30 дней, если закон не требует хранить их дольше')], None),
    'marketing-consent': ([('p1-1', 'Регистрация и доступ к сервису от него не зависят'), ('p2-2', 'Без него приходят только сервисные письма: о сбоях, оплате и безопасности'), ('p3-1', 'Третьим лицам данные для рекламы не передаем'), ('p5-2', 'Отписаться можно в настройках или по ссылке в любом письме')], None),
    'reviews-rules': ([('p2-1', 'Нужен аккаунт с подтвержденной почтой, для отзыва о хостинге еще и 2FA'), ('s4', 'Нельзя: оскорбления, чужие персональные данные, реклама, заказные отзывы'), ('p5-1', 'Каждый отзыв читает человек, прежде чем опубликовать'), ('p5-4', 'За низкую оценку отзыв не отклоняем'), ('complaints', 'Пожаловаться может любой, ответ придет за 10 рабочих дней')], None)}


def doc(k):
    d = DOCS[k]
    n = DOC[k][X('ru', 'en')]
    lst = ''.join(f'<li{" class=\"is-on\"" if x == k else ""}><a href="{page(x)}"{" aria-current=\"page\"" if x == k else ""}>{_(v[0], v[1])}</a><time datetime="{X(v[4], v[5])}">{X(v[2], v[3])}</time></li>' for x, v in DOCS.items())
    right = f'<aside class="frame res" aria-labelledby="sd-h">{bar("sd-h", _("Документы", "Documents"), _("дата редакции", "version date"))}<ul class="sd-l">{lst}</ul></aside>'
    left = f'<p class="sd-d">{ic("calendar")}{n["date"].replace("ё", "е")}</p><div class="ctas"><button type="button" class="btn btn--ghost" data-print>{ic("file-text")}{_("Распечатать", "Print")}</button>' + (btn(_("Пожаловаться на отзыв", "Report a review"), "#complaints", "ghost", False) if k == 'reviews-rules' else '') + '</div>'
    top = hero(n['h1'].replace('ё', 'е'), _(*LEAD[k]), left, right, [(_(d[0], d[1]), None)])
    body, toc = text(k)
    more = cookies() if k == 'privacy' else []
    tl = TLDR[k][X(0, 1)]
    note = _('Пересказ для удобства. Юридическую силу имеет полный текст ниже.', 'A recap for convenience. Only the full text below is binding.')
    tldr = f'<section class="kb-tldr sd-t" aria-labelledby="sd-t"><h2 id="sd-t">{_("Коротко", "In brief")}</h2><ul>' + ''.join(f'<li><a href="#{a}">{t}</a></li>' for a, t in tl) + f'</ul><p>{note}</p></section>' if tl else ''
    nav = f'<nav class="kb-toc p14toc" aria-label="{_("Содержание", "Contents")}"><details open><summary>{_("Содержание", "Contents")}{ic("chevron-down", "ico ico--sm chev")}</summary><ol>' + ''.join(f'<li><a href="#{a}"{" lang=\"ru\"" if r else ""}>{t}</a></li>' for a, t, r in toc) + ''.join(f'<li><a href="#{a}">{t}</a></li>' for a, t, h in more) + '</ol></details></nav>'
    extra = ''.join(f'<h2 id="{a}">{t}</h2>{h}' for a, t, h in more)
    end = f'<div class="kb-end"><p>{_("Вопрос по документу:", "A question about this document:")} <a href="mailto:support@enterno.io">support@enterno.io</a></p></div>'
    return top + f'<div class="kb-body sd">{nav}<article class="p14x kb-text">{tldr}<div class="sd-x"><!--doc-->{body}<!--/doc--></div>{extra}{end}</article></div>'


def make(k):
    return lambda: doc(k)
