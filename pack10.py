#!/usr/bin/env python3
"""Десятая волна: тарифы, мониторинг, интеграции, каналы Telegram и Slack, повышение тарифа, экраны после оплаты (RU и EN).

Шапка и подвал общие (build.shell). Цифры только из pack10_data.py. Предложения, которых нет в продукте, помечены «Новое в концепте».
"""
import json
import re
from html import escape as e

import build
import pack10_data as D
import tool_data as td

CH = {c[0]: c for c in D.CHANNELS}
BRAND = {'telegram': 'telegram', 'slack': 'slack', 'discord': 'discord', 'teams': 'teams', 'google-chat': 'google-chat', 'pagerduty': 'pagerduty', 'splunk': 'splunk',
         'jira': 'jira', 'bitrix24': 'bitrix24', 'zapier': 'zapier', 'make': 'make', 'n8n': 'n8n', 'mattermost': 'mattermost-icon'}
GLYPH = {'email': 'mail', 'push': 'monitor', 'webhooks': 'code', 'ntfy': 'smartphone', 'opsgenie': 'bell', 'servicenow': 'briefcase'}
FLAGS = [('reg', 'Проверки из разных стран', 'Checks from several countries'), ('weekly', 'Еженедельный отчет', 'Weekly report'), ('csv', 'Выгрузка в CSV', 'CSV export'),
         ('domain', 'Статус-страница на своем домене', 'Status page on my domain'), ('brand', 'Отчеты под моим брендом', 'White-label reports'), ('sso', 'Вход через SSO', 'SSO sign-in')]
SITE_EN = '/en'
i = 0  # 0 = RU, 1 = EN


def _(ru, en):
    return e(ru if i == 0 else en)


def ic(n, c='ico ico--sm'):
    return build.ico(n, c)


def L(p):
    """Страницы, которые есть в концепте, открываются в нем, остальные на сайте."""
    k = p.strip('/')
    if (build.D / f'{k}.html').exists() or k in FILES:
        return f'{k}{"-en" if i else ""}.html'
    return build.T['ru' if i == 0 else 'en']['base'] + p


def has(k):
    """Страница канала есть в концепте."""
    return (build.D / f'integration-{k}.html').exists() or f'integration-{k}' in FILES


def cname(k):
    return _('Битрикс24', 'Bitrix24') if k == 'bitrix24' else CH[k][1]


def num(v):
    return v if isinstance(v, str) else f'{v:,}'.replace(',', '\u00a0' if i == 0 else ',')


def price(p, year=False):
    v = p[4 if year else 3] if i == 0 else p[6 if year else 5]
    return None if v is None else (f'{num(v)}\u00a0₽' if i == 0 else f'${num(v)}')


def plan_js():
    rows = {r[0]: r[2] for g in D.MATRIX for r in g[3]}
    out = []
    for k, p in enumerate(D.PLANS):
        g = lambda n: rows[n][k]
        out.append(dict(k=p[0], n=[p[1], p[2]], rub=[p[3], p[4]], usd=[p[5], p[6]], mon=g('Мониторы'), intv=g('Проверка раз в, минут'), hist=g('История, дней'), regs=g('Регионы проверки'),
                        team=g('Команда, включая вас'), api=g('Запросов в день'),
                        has=dict(reg=g('Регионы проверки') > 1, weekly=g('Еженедельные отчеты'), csv=g('CSV результатов инструментов'), domain=g('Свой домен и свой CSS'),
                                 brand=g('Отчеты под вашим брендом'), sso=g('Вход через SAML SSO'))))
    return out


def new():
    return f'<span class="tag tag--new">{_("Новое в концепте", "New in this concept")}</span>'


def sec(id_, h, p, body, cls='', right=''):
    head = f'<div class="sec__head{" sec__head--row" if right else ""}">{"<div>" if right else ""}<h2 id="{id_}-h">{h}</h2>{f"<p class=\"sec__p\">{p}</p>" if p else ""}{"</div>" + right if right else ""}</div>'
    return f'<section class="sec{" " + cls if cls else ""}" id="{id_}" aria-labelledby="{id_}-h">{head}{body}</section>'


def hero(h1, lead, left, right, crumb):
    cr = f'<nav class="p10cr" aria-label="{_("Путь", "Breadcrumbs")}"><a href="{"index.html" if i == 0 else "en.html"}">{_("Главная", "Home")}</a>' + ''.join(f'<span aria-hidden="true">/</span><a href="{u}">{t}</a>' if u else f'<span aria-hidden="true">/</span><span aria-current="page">{t}</span>' for t, u in crumb) + '</nav>'
    return f'<section class="hero p10h" aria-labelledby="h1"><div class="hero__txt">{cr}<h1 id="h1">{h1}</h1><p class="lead">{lead}</p>{left}</div>{right}</section>'


def faq(qa):
    items = ''.join(f'<details class="faq__i"><summary>{q}{ic("chevron-down", "ico ico--sm chev")}</summary><p>{a}</p></details>' for q, a in qa)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': re.sub('<[^>]+>', '', q), 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in qa]}, ensure_ascii=False)
    return f'<section class="sec faq" id="faq" aria-labelledby="faq-h"><div><h2 id="faq-h">{_("Частые вопросы", "Common questions")}</h2><p class="faq__ask">{_("Не нашли ответ? Напишите:", "No answer here? Write to")} <a href="mailto:support@enterno.io">support@enterno.io</a></p></div><div class="faq__l">{items}</div></section><script type="application/ld+json">{ld}</script>'


def fin(h, p, a, b):
    return f'<section class="fin p10fin" aria-labelledby="fin-h"><div class="fin__txt"><h2 id="fin-h">{h}</h2><p>{p}</p></div><div class="ctas">{a}{b}</div></section>'


def btn(t, u, kind='primary', lg=True, x=''):
    return f'<a class="btn btn--{kind}{" btn--lg" if lg else ""}" href="{u}"{x}>{t}</a>'


def switch(groups):
    """Плашка концепта с переключателями: [(атрибут, подпись, [(значение, подпись)])]."""
    g = ''.join(f'<div class="stw__g" role="group" aria-label="{lab}"><span class="stw__l">{lab}</span>' + ''.join(f'<button type="button" class="stw__b" data-p10="{a}" data-v="{v}" aria-pressed="false">{t}</button>' for v, t in opts) + '</div>' for a, lab, opts in groups)
    return f'<div class="cpt" role="note"><div class="stw">{g}<button type="button" data-st="plan" aria-pressed="false" hidden>{_("тариф", "plan")}</button></div><details><summary><span>{_("Концепт страницы, данные в примерах условные", "Page concept, sample data is made up")}</span><b>{_("Что это", "What is this")}</b>{ic("chevron-down", "ico ico--sm chev")}</summary><p>{_("Кнопки выше показывают, как страница выглядит для разных посетителей. Оплата и отправка форм здесь не работают. Цены и лимиты сверены с enterno.io 27.12.2026.", "The buttons above show the page for different visitors. Payments and forms do not work here. Prices and limits were checked against enterno.io on 27 December 2026.")}</p></details></div>'


def mark(k):
    return (f'<span class="chi chi--l">{build.logo(BRAND[k], 24)}</span>' if k == "splunk" else build.logo(BRAND[k], 28)) if k in BRAND else f'<span class="chi" aria-hidden="true">{ic(GLYPH[k], "ico")}</span>'


def plan_name(k):
    return D.PLANS[k][1 + i]


def bill():
    return f'<div class="seg" role="group" aria-label="{_("Период оплаты", "Billing period")}"><button type="button" class="seg__b" data-per="m" aria-pressed="true">{_("Месяц", "Monthly")}</button><button type="button" class="seg__b" data-per="y" aria-pressed="false">{_("Год, −30%", "Yearly")}</button></div>'


def both(p):
    m, y = price(p), price(p, True)
    if m is None:
        return f'<b>{_("По запросу", "Custom")}</b>'
    per = lambda a, b: _(a, b)
    return f'<b data-m>{m}</b><b data-y>{y}</b><small data-m>{per("в месяц", "a month")}</small><small data-y>{per("в год", "a year")}</small>'


def msg(kind='telegram'):
    """Сообщение о сбое. Поля как в продукте."""
    site = _('shop.example', 'shop.example')
    tg = {
        'down': (_('Сайт недоступен', 'Site is down'), 'down', [(_('Монитор', 'Monitor'), f'https://{site}'), (_('Статус', 'Status'), 'HTTP 502'), (_('Время ответа', 'Response time'), '412ms'), (_('Время', 'Time'), '27.12.2026 14:06 MSK')]),
        'up': (_('Сайт восстановлен', 'Site is back up'), 'up', [(_('Монитор', 'Monitor'), f'https://{site}'), (_('Время простоя', 'Downtime'), _('11 мин', '11 min')), (_('Время ответа', 'Response time'), '238ms'), (_('Время', 'Time'), '27.12.2026 14:17 MSK')]),
        'ssl': (_('SSL-сертификат истекает', 'SSL certificate expires soon'), 'warn', [(_('Домен', 'Domain'), site), (_('Осталось дней', 'Days left'), '14'), (_('Истекает', 'Expires'), '10.01.2027')]),
    }
    sl = {
        'down': (_('[DOWN] Монитор недоступен', '[DOWN] Monitor is down'), 'down', [('', site), (_('Ошибка', 'Error'), 'HTTP 502 Bad Gateway'), (_('С', 'Since'), '2026-12-27 14:06:12 MSK')]),
        'up': (_('[UP] Монитор восстановлен', '[UP] Monitor recovered'), 'up', [('', site), (_('Простой', 'Downtime'), _('11 мин', '11 min'))]),
    }
    src = tg if kind == 'telegram' else sl
    names = {'down': _('Сбой', 'Down'), 'up': _('Восстановление', 'Recovery'), 'ssl': 'SSL'}
    tabs = ''.join(f'<button type="button" class="seg__b" data-msg="{k}" aria-pressed="{"true" if k == "down" else "false"}">{names[k]}</button>' for k in src)
    body = ''
    for k, (h, tone, rows) in src.items():
        dl = ''.join(f'<p>{f"<b>{a}:</b> " if a else ""}{b}</p>' for a, b in rows)
        ack = f'<span class="msg__ack">{_("Принял (ACK)", "Acknowledge")}</span>' if k == 'down' else ''
        body += f'<div class="msg__b" data-msgv="{k}"{"" if k == "down" else " hidden"}><p class="msg__h"><span class="dot dot--{tone}" aria-hidden="true"></span>{h}</p>{dl}{ack}</div>'
    who = '@enterno_monitor_bot' if kind == 'telegram' else 'Enterno.io'
    return f'<aside class="frame p10m" aria-label="{_("Пример сообщения", "Sample message")}"><div class="frame__bar"><p class="p10m__w">{mark(kind)}<span><b>{CH[kind][1]}</b><small>{who}</small></span></p>{new() if i and kind == "telegram" else ""}<span class="tag">{_("пример", "sample")}</span></div><div class="msg">{body}</div><div class="seg p10m__s" role="group" aria-label="{_("Какое сообщение показать", "Which message to show")}">{tabs}</div></aside>'


def table(cap, head, rows, cls=''):
    h = ''.join(f'<th scope="col">{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<th scope="row">{x}</th>' if n == 0 else f'<td data-l="{re.sub("<[^>]+>", "", head[n])}">{x}</td>' for n, x in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="p10cmp p10t {cls}" tabindex="0" role="region" aria-label="{cap}"><table><caption class="sr">{cap}</caption><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def acct_sw():
    return ('acct', _('Кто смотрит', 'Viewer'), [('guest', _('Гость', 'Guest')), ('free', plan_name(0)), ('trial', _('Пробный период', 'Trial')), ('paid', plan_name(3))])


def paytext():
    return _('Карты Visa, MasterCard и МИР, СБП и SberPay через Robokassa, в рублях', 'Visa, Mastercard and PayPal in USD or EUR through lava.top, or roubles through Robokassa')


# ── тарифы ────────────────────────────────────────────────────────────────
def pricing():
    flags = ''.join(f'<label class="ckb"><input type="checkbox" name="{k}"><span>{_(a, b)}</span></label>' for k, a, b in FLAGS)
    left = f'''<form class="pk" id="pk" novalidate>
      <div class="pk__r"><label for="pk-mon">{_("Сколько адресов проверять", "How many addresses to check")}</label><input class="pk__in" id="pk-mon" name="mon" type="number" inputmode="numeric" min="1" max="100000" value="50"></div>
      <div class="pk__r"><label for="pk-int">{_("Как часто", "How often")}</label><select id="pk-int" name="intv"><option value="5">{_("Раз в 5 минут", "Every 5 minutes")}</option><option value="3">{_("Раз в 3 минуты", "Every 3 minutes")}</option><option value="1" selected>{_("Раз в минуту", "Every minute")}</option></select></div>
      <div class="pk__r"><label for="pk-team">{_("Сколько коллег добавить", "Teammates to add")}</label><input class="pk__in" id="pk-team" name="team" type="number" inputmode="numeric" min="0" max="10000" value="0"></div>
      <fieldset class="pk__f"><legend>{_("Что еще нужно", "What else you need")}</legend>{flags}</fieldset></form>'''
    right = f'''<aside class="frame frame--ai pkr" aria-labelledby="pkr-h"><div class="frame__bar"><h2 id="pkr-h" class="pkr__t">{_("Вам подойдет", "Your plan")}</h2>{bill()}</div>
      <div aria-live="polite"><p class="pkr__n" id="pkr-n"></p><p class="pkr__p"><b id="pkr-p"></b> <span id="pkr-per"></span></p><p class="pkr__eq" id="pkr-eq"></p><p class="pkr__w" id="pkr-w"></p><ul class="pkr__l" id="pkr-l"></ul></div>
      <a class="btn btn--primary btn--lg" id="pkr-go" href="#"></a><p class="pkr__s" id="pkr-s"></p></aside>'''
    cards = ''
    rows = {r[0]: r[2] for g in D.MATRIX for r in g[3]}
    tag = [_('Личный сайт', 'Personal site'), _('Несколько сайтов', 'A few sites'), _('Небольшая студия', 'Small studio'), _('Бизнес и команда', 'Business and team'), _('Агентство, много сайтов', 'Agency, many sites')]
    extra = [[_('Все каналы, кроме Push, Opsgenie и ServiceNow', 'All channels except Push, Opsgenie and ServiceNow'), _('Статус-страница', 'Status page')],
             [_('PDF результатов инструментов', 'Tool results as PDF'), _('UDP-мониторы', 'UDP monitors')],
             [_('CSV, push в браузере', 'CSV, browser push'), _('1 500 запросов к API в день', '1,500 API requests a day')],
             [_('12 регионов проверки', '12 check regions'), _('Команда до 5 человек с вами, отчет каждую неделю', 'A team of 5 including you, a weekly report')],
             [_('Свой домен статус-страницы', 'Custom status page domain'), _('Команда до 30 человек с вами, SSO, отчеты под вашим брендом', 'A team of 30 including you, SSO, white-label reports')]]
    for k, p in enumerate(D.PLANS[:5]):
        feats = [_(f'Проверка раз в {rows["Проверка раз в, минут"][k]} мин', f'A check every {rows["Проверка раз в, минут"][k]} min'), _(f'История {rows["История, дней"][k]} дней', f'{rows["История, дней"][k]}-day history')] + extra[k]
        cards += f'''<li class="plan{" plan--pop" if k == 3 else ""}{" plan--free" if k == 0 else ""}" data-plan-k="{p[0]}"><div class="plan__top"><h3>{p[1 + i]}</h3><span class="plan__badge" data-now hidden>{_("Ваш тариф", "Your plan")}</span>{f'<span class="plan__badge" data-pop>{_("Популярный", "Popular")}</span>' if k == 3 else ""}</div>
          <p class="p10who">{tag[k]}</p><p class="plan__p p10p">{both(p)}</p><p class="plan__lim">{_(f"До {num(rows['Мониторы'][k])} мониторов", f"Up to {num(rows['Мониторы'][k])} monitors")}</p>
          <ul class="plan__f">{"".join(f"<li>{ic('check')}<span>{x}</span></li>" for x in feats)}</ul><a class="btn btn--{"primary" if k == 3 else "ghost"}" data-buy="{p[0]}" href="{L("/upgrade")}">{_("Выбрать", "Choose")}</a></li>'''
    ent = f'''<div class="ent"><div><h3>{plan_name(5)}</h3><p>{_("Мониторы и участники без ограничений, 500 000 запросов к API в день, приоритетная поддержка по договору, установка на ваш сервер по запросу.", "Unlimited monitors and members, 500,000 API requests a day, contract support, on-premise setup on request.")}</p></div><a class="btn btn--ghost" href="mailto:sales@enterno.io">{_("Написать в отдел продаж", "Contact sales")}</a></div>'''
    inc = [('activity', _('Все виды проверок', 'All check types'), _('HTTP, SSL, DNS, ping и сигналы от cron-задач', 'HTTP, SSL, DNS, ping and cron job signals')), ('bell', _('11 каналов оповещений', '11 alert channels'), _('Почта, Telegram, Slack, Discord, Teams, Google Chat, ntfy, PagerDuty, Jira, Splunk On-Call, вебхук', 'Email, Telegram, Slack, Discord, Teams, Google Chat, ntfy, PagerDuty, Jira, Splunk On-Call, webhook')),
           ('globe', _('Статус-страница', 'Status page'), _('Публичная, со своим логотипом', 'Public, with your logo')), ('list-checks', _('69 инструментов', '69 tools'), _('С дневным лимитом по тарифу', 'With a daily limit by plan')),
           ('code', _('API и MCP-сервер', 'API and MCP server'), _('От 200 запросов в день', 'From 200 requests a day')), ('clock', _('Журнал инцидентов', 'Incident log'), _('Начало, конец и длительность каждого сбоя', 'Start, end and length of every outage'))]
    inc = '<ul class="p10g">' + ''.join(f'<li>{ic(a, "ico")}<h3>{b}</h3><p>{c}</p></li>' for a, b, c in inc) + '</ul>'
    cell = lambda v: f'<span class="y">{ic("check")}<span class="sr">{_("есть", "yes")}</span></span>' if v is True else f'<span class="n">{ic("minus")}<span class="sr">{_("нет", "no")}</span></span>' if v is False else num(v) if v != D.INF else f'<span title="{_("Без ограничений", "Unlimited")}">∞<span class="sr"> {_("без ограничений", "unlimited")}</span></span>'
    th = ''.join(f'<th scope="col" data-c="{p[0]}"><span>{p[1 + i]}</span><small>{both(p)}</small></th>' for p in D.PLANS)
    tb = ''
    for gk, gr, ge, rs in D.MATRIX:
        tb += f'<tbody><tr class="mx__g"><th scope="rowgroup" colspan="7">{_(gr, ge)}</th></tr>'
        for r in rs:
            same = len(set(map(str, r[2]))) == 1
            tb += f'<tr{" data-same" if same else ""}><th scope="row">{_(r[0], r[1])}</th>' + ''.join(f'<td data-c="{D.PLANS[k][0]}">{cell(v)}</td>' for k, v in enumerate(r[2])) + '</tr>'
        tb += '</tbody>'
    opts = ''.join(f'<option value="{p[0]}"{" selected" if p[0] == "pro" else ""}>{p[1 + i]}</option>' for p in D.PLANS[1:])
    mx = f'''<div class="mxb"><label class="ckb"><input type="checkbox" id="mx-diff"><span>{_("Только различия", "Differences only")}</span></label><p class="mxb__s"><label for="mx-sel">{_("Сравнить «Разведчика» с тарифом", "Compare Scout with")}</label><select id="mx-sel">{opts}</select></p></div>
      <div class="p10cmp mx" id="mx" tabindex="0" role="region" aria-label="{_("Сравнение тарифов", "Plan comparison")}"><table><caption class="sr">{_("Сравнение тарифов", "Plan comparison")}</caption><thead><tr><th scope="col">{_("Возможность", "Feature")}</th>{th}</tr></thead>{tb}</table></div>'''
    rules = [(_('Повысить тариф', 'Upgrade'), _('Новый тариф включается сразу после оплаты. Срок начинается заново: оплаченные дни прежнего тарифа не переносятся, поэтому выгоднее переходить ближе к концу срока.', 'The new plan starts right after payment. The term starts over: paid days of the old plan do not carry over, so it is cheaper to switch near the end of the term.')),
             (_('Продлить тот же тариф', 'Renew the same plan'), _('Оставшиеся дни сохраняются и добавляются к новому сроку.', 'Remaining days are kept and added to the new term.')),
             (_('Понизить тариф', 'Downgrade'), _('Через поддержку. Или дождитесь конца срока и оплатите тариф ниже.', 'Through support. Or wait until the term ends and pay for a lower plan.')),
             (_('Тариф закончился', 'The plan has ended'), _('Аккаунт переходит на «Разведчик». История не удаляется, лимиты становятся как у бесплатного.', 'The account moves to Scout. History is not deleted, limits become those of the free plan.')),
             (_('Вернуть деньги', 'Refund'), _('Полный возврат в течение 7 дней после оплаты: support@enterno.io.', 'A full refund within 7 days of payment: support@enterno.io.')),
             (_('Способы оплаты', 'Payment methods'), paytext() + '.')]
    rules = '<dl class="p10d">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rules) + '</dl>'
    x = lambda n, u: f'<a href="{u}" rel="nofollow noopener" target="_blank">{n}</a>'
    riv = table(_('Цена 50 мониторов с проверкой раз в минуту', 'Price of 50 monitors checked every minute'), [_('Сервис', 'Service'), _('Тариф', 'Plan'), _('Мониторов в тарифе', 'Monitors included'), _('Цена в месяц', 'Price a month')],
                [[f'<b>Enterno.io</b>', plan_name(3), '150', f'<b>{price(D.PLANS[3])}</b>'], [x('HetrixTools', 'https://hetrixtools.com/pricing/uptime-monitor/'), 'Professional', '54', '$17.95' if i else '17,95 $'], [x('StatusCake', 'https://www.statuscake.com/pricing/'), 'Superior', '100', '€19.99' if i else '19,99 €'],
                 [x('UptimeRobot', 'https://uptimerobot.com/pricing/'), 'Solo', '50', '€22' if i else '22 €'], [x('Checkly', 'https://www.checklyhq.com/pricing/'), 'Starter', '50', '$29' if i else '29 $']], 'p10riv') + f'<p class="fair">{ic("alert-triangle")}{_("Цены со страниц сервисов на 27.12.2026, при оплате помесячно. Валюты разные, как у самих сервисов. Состав тарифов отличается: перед выбором сравните каналы, регионы и историю.", "Prices from the services’ own pages on 27 December 2026, billed monthly, in their own currencies. Plans differ: compare channels, regions and history before you choose.")}</p>'
    qa = [(_('Сколько стоит мониторинг одного сайта?', 'How much does it cost to monitor one website?'), _('0 ₽, если хватает проверки раз в 5 минут: на «Разведчике» 10 мониторов. Проверка раз в минуту начинается со «Штурмана», 1 490 ₽ в месяц за 150 мониторов.', '$0 if a check every 5 minutes is enough: Scout has 10 monitors. Checks every minute start with Navigator, $19 a month for 150 monitors.')),
          (_('Когда бесплатного тарифа мало?', 'When is the free plan not enough?'), _('Если нужно больше 10 мониторов, проверка чаще раза в 5 минут или история длиннее 14 дней.', 'When you need more than 10 monitors, checks more often than every 5 minutes or a history longer than 14 days.')),
          (_('Есть ли пробный период?', 'Is there a trial?'), _('Да, 14 дней тарифа «Штурман» после подтверждения почты. Карта не нужна. Потом аккаунт сам перейдет на «Разведчик».', 'Yes, 14 days of Navigator after you confirm your email. No card needed. Then the account moves to Scout by itself.')),
          (_('Деньги спишутся автоматически?', 'Will I be charged automatically?'), _('Нет. На русской версии вы платите один раз за выбранный срок, автосписания нет.', 'With a card or PayPal through lava.top the subscription renews until you turn it off in account settings. lava.top adds its own fee, and the page shows it before you pay. Rouble payments through Robokassa are one-off.')),
          (_('Сколько стоит год?', 'How much is a year?'), _('На 30% дешевле двенадцати месяцев. «Штурман» стоит 12 516 ₽ в год вместо 17 880 ₽.', 'Less than twelve monthly payments. Navigator is $193 a year instead of $228.')),
          (_('Что считается монитором?', 'What counts as a monitor?'), _('Одна проверка одного адреса. Если следите за сайтом и отдельно за его DNS, это два монитора.', 'One check of one address. Watching a site and separately its DNS takes two monitors.')),
          (_('Можно ли оплатить по счету от компании?', 'Can a company pay by invoice?'), _('Напишите на sales@enterno.io: условия для компаний согласуются отдельно.', 'Write to sales@enterno.io: terms for companies are agreed separately.'))]
    return switch([acct_sw()]) + hero(_('Тарифы на мониторинг сайтов: от 0 ₽ в месяц', 'Website monitoring pricing: from $0 a month'), _('Ответьте, сколько сайтов и как часто проверять. Покажем самый дешевый тариф, которого хватит.', 'Tell us how many sites and how often to check. We will show the cheapest plan that is enough.'), left, right, [(_('Тарифы', 'Pricing'), '')]) \
        + sec('plans', _('Все тарифы', 'All plans'), _('Цена за аккаунт, а не за человека.', 'Priced per account, not per person.'), f'<ol class="plans p10pl">{cards}</ol>{ent}', right=bill()) \
        + sec('all', _('Есть в каждом тарифе, и в бесплатном', 'Included in every plan, even the free one'), '', inc) \
        + sec('compare', _('Сравнение по пунктам', 'Compare line by line'), '', mx) \
        + sec('rules', _('Что будет с деньгами и сроком', 'What happens to your money and term'), _('Правила до оплаты, а не после.', 'The rules before you pay, not after.'), rules) \
        + sec('rivals', _('Сколько стоят 50 мониторов раз в минуту', 'What 50 monitors a minute cost elsewhere'), '', riv) + faq(qa) \
        + fin(_('Начните с бесплатного тарифа', 'Start with the free plan'), _('10 мониторов, карта не нужна. После подтверждения почты 14 дней работает «Штурман».', '10 monitors, no card. Navigator works for 14 days after you confirm your email.'), btn(_('Создать аккаунт', 'Create account'), L('/register')), btn(_('Как устроен мониторинг', 'How monitoring works'), L('/monitoring'), 'ghost'))


# ── мониторинг ────────────────────────────────────────────────────────────
def monitoring():
    left = f'''<form class="chk" id="mf" novalidate><label class="chk__l" for="mf-u">{_("Адрес сайта", "Website address")}</label><div class="chk__row"><div class="chk__f">{ic("globe", "ico chk__ic")}<input class="chk__in" id="mf-u" type="text" inputmode="url" autocomplete="url" placeholder="shop.example" aria-describedby="mf-e"></div><button class="btn btn--primary btn--lg" type="submit">{_("Показать мой монитор", "Preview my monitor")}</button></div>
      <p class="chk__err" id="mf-e" role="alert" data-msg="{_("Введите адрес сайта, например shop.example", "Enter a website address, for example shop.example")}"></p><p class="chk__hint">{_("10 мониторов бесплатно, карта не нужна. Первые 14 дней после подтверждения почты работает «Штурман» с проверкой раз в минуту.", "10 monitors free, no card. For the first 14 days after you confirm your email you get Navigator, with checks every minute.")}</p></form>'''
    ev = [('down', '14:01', _('Проверка не прошла: HTTP 502', 'Check failed: HTTP 502'), _('Ждем: это может быть разовая помеха', 'We wait: it may be a one-off glitch')), ('down', '14:02', _('Вторая неудача подряд', 'Second failure in a row'), ''), ('down', '14:03', _('Третья подряд: открыт инцидент', 'Third in a row: incident opened'), _('Тревога ушла в Telegram и на почту', 'Alert sent to Telegram and email')), ('up', '14:14', _('Сайт отвечает: 200, 238 мс', 'Site responds: 200, 238 ms'), _('Инцидент закрыт, простой 13 минут', 'Incident closed, 13 minutes down'))]
    li = ''.join(f'<li class="ol--{a}"><time>{b}</time><div><b>{c}</b>{f"<p>{d}</p>" if d else ""}</div></li>' for a, b, c, d in ev)
    right = f'''<aside class="frame olf" aria-labelledby="ol-h"><div class="frame__bar"><h2 id="ol-h" class="pkr__t"><span id="ol-host">shop.example</span></h2><span class="tag">{_("пример сбоя", "sample outage")}</span></div><ol class="ol">{li}</ol>
      <div class="olr" id="ol-r" hidden><p>{_("Так сбой выглядел бы для вашего сайта при проверке раз в минуту. Сейчас сайт мы не проверяли.", "This is how an outage of your site would look with a check every minute. We have not checked the site now.")}</p><div class="ctas"><a class="btn btn--primary" href="{L("/register")}">{_("Включить мониторинг", "Start monitoring")}</a><a class="btn btn--ghost" href="{L("/health")}">{_("Проверить сайт сейчас", "Check the site now")}</a></div></div></aside>'''
    opts = ''.join(f'<option value="{k}"{" selected" if k == 3 else ""}>{p[1 + i]}</option>' for k, p in enumerate(D.PLANS[:5]))
    speed = f'''<div class="frame spd"><form class="spd__f" id="spd"><p class="pk__r"><label for="spd-p">{_("Тариф", "Plan")}</label><select id="spd-p">{opts}</select></p><p class="pk__r"><label for="spd-n">{_("Неудачных проверок подряд до тревоги", "Failed checks in a row before an alert")}</label><select id="spd-n"><option value="1">1</option><option value="2">2</option><option value="3" selected>3 {_("(так настроено сразу)", "(default)")}</option><option value="5">5</option></select></p></form>
      <div class="spd__o" aria-live="polite"><p>{_("Тревога придет через", "The alert arrives within")}</p><b id="spd-o"></b><p id="spd-t"></p></div></div>'''
    what = [('globe', _('Сайт или API', 'Website or API'), _('Код ответа и время загрузки страницы', 'Response code and page response time'), '/health', _('Проверить сайт', 'Check a site')), ('lock', 'SSL', _('Предупреждение до окончания сертификата', 'A warning before the certificate expires'), '/ssl', _('Проверить сертификат', 'Check a certificate')), ('server', 'DNS', _('Записи A, MX и NS: сообщим, если изменились', 'A, MX and NS records: we tell you when they change'), '/dns', _('Посмотреть записи', 'See records')),
            ('activity', 'Ping', _('Сервер на связи и как быстро отвечает', 'Is the server reachable and how fast'), '/ping', _('Проверить пинг', 'Run a ping')), ('clock', _('Cron-задачи', 'Cron jobs'), _('Задача не прислала сигнал вовремя', 'A job did not report in time'), '/heartbeat', _('Настроить задачу', 'Set up a job')), ('gauge', _('Скорость у посетителей', 'Real visitor speed'), _('LCP, INP и CLS от живых людей, со «Штурмана»', 'LCP, INP and CLS from real people, from Navigator'), '/speed', _('Измерить скорость', 'Measure speed'))]
    what = '<ul class="p10g">' + ''.join(f'<li>{ic(a, "ico")}<h3>{b}</h3><p>{c}</p><a class="p10a" href="{L(u)}">{t}{ic("arrow-right")}</a></li>' for a, b, c, u, t in what) + '</ul>'
    first = [(_('Кто-то один', 'Just you'), ['telegram', 'email', 'ntfy']), (_('Команда в чате', 'A team chat'), ['slack', 'discord', 'teams', 'google-chat']), (_('Дежурные', 'On-call staff'), ['pagerduty', 'splunk', 'opsgenie']), (_('Задачи и свои системы', 'Tasks and your own systems'), ['jira', 'servicenow', 'webhooks'])]
    chans = '<ul class="p10c">' + ''.join(f'<li><h3>{h}</h3><ul>' + ''.join(f'<li>{mark(k)}<span>{CH[k][1]}{f"<small>{_("с", "from")} {plan_name(CH[k][3]) if i else ACC[CH[k][3]]}</small>" if CH[k][3] else ""}</span></li>' for k in ks) + '</ul></li>' for h, ks in first) + f'</ul><div class="ctas">{btn(_("Все каналы и настройка", "All channels and setup"), L("/integrations"), "ghost")}</div>'
    rule = [('refresh-cw', _('Не будим из-за одной помехи', 'One glitch does not wake you'), _('Инцидент открывается после трех неудач подряд. Число можно поменять у каждого монитора через API.', 'An incident opens after three failures in a row. You can change the number for each monitor through the API.')), ('map-pin', _('Видно, где именно сбой', 'You see where it fails'), _('Со «Штурмана» до 12 регионов: понятно, сайт упал везде или не открывается из одной страны.', 'From Navigator, up to 12 regions: see whether the site is down everywhere or in one country.')), ('circle-check', _('Сообщим, когда заработало', 'We tell you when it is back'), _('Инцидент закрывается сам, в журнале остаются начало, конец и длительность.', 'The incident closes by itself; start, end and length stay in the log.'))]
    rule = '<ul class="p10g p10g--3">' + ''.join(f'<li>{ic(a, "ico")}<h3>{b}</h3><p>{c}</p></li>' for a, b, c in rule) + '</ul>'
    st = [(_('Создайте аккаунт', 'Create an account'), _('Почта и пароль. Карта не нужна.', 'Email and password. No card.')), (_('Добавьте адрес', 'Add an address'), _('Выберите вид проверки и как часто проверять.', 'Choose the check type and how often to run it.')), (_('Подключите канал', 'Connect a channel'), _('Почта работает сразу. Telegram подключается кодом из письма.', 'Email works right away. Telegram connects with a code from an email.')), (_('Отправьте тест', 'Send a test'), _('Убедитесь, что тревога приходит туда, где ее увидят.', 'Make sure the alert lands where someone will see it.'))]
    st = '<ol class="p10s">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in st) + '</ol>'
    rows = {r[0]: r[2] for g in D.MATRIX for r in g[3]}
    pl = table(_('Тарифы мониторинга', 'Monitoring plans'), [_('Тариф', 'Plan'), _('Мониторы', 'Monitors'), _('Проверка', 'Check'), _('Регионы', 'Regions'), _('История', 'History'), _('В месяц', 'A month')], [[p[1 + i], num(rows['Мониторы'][k]), _(f'раз в {rows["Проверка раз в, минут"][k]} мин', f'every {rows["Проверка раз в, минут"][k]} min'), str(rows['Регионы проверки'][k]), _(f'{rows["История, дней"][k]} дней', f'{rows["История, дней"][k]} days'), f'<b>{price(p)}</b>'] for k, p in enumerate(D.PLANS[:5])], 'p10st') + f'<div class="ctas">{btn(_("Подобрать тариф", "Find my plan"), L("/pricing"), "ghost")}</div>'
    qa = [(_('Как быстро я узнаю о сбое?', 'How fast will I know about an outage?'), _('При проверке раз в минуту и пороге в три неудачи тревога уходит через 2-3 минуты после начала сбоя. На бесплатном тарифе, при проверке раз в 5 минут, через 10-15 минут.', 'With a check every minute and a threshold of three failures, the alert goes out 2 to 3 minutes after the outage starts. On the free plan, with a check every 5 minutes, it takes 10 to 15 minutes.')),
          (_('Нужно ли что-то ставить на сайт?', 'Do I need to install anything?'), _('Нет, проверки идут снаружи, как обычный посетитель. Код на страницы нужен только для измерения скорости у живых посетителей.', 'No, checks come from outside, like a normal visitor. Only real visitor speed needs a snippet on your pages.')),
          (_('Проверки нагрузят сайт?', 'Will checks load my site?'), _('Нет: это один запрос страницы раз в минуту или реже из каждого региона.', 'No: it is one page request a minute or less from each region.')),
          (_('Мой сайт закрыт защитой от ботов', 'My site blocks bots'), _('Добавьте в разрешенные адреса, с которых идут проверки. Список открыт на странице enterno.io/monitoring-ips.', 'Allow the addresses our checks come from. The list is public at enterno.io/en/monitoring-ips.')),
          (_('Можно ли показать клиентам, что сайт работает?', 'Can I show clients that the site is up?'), _('Да, публичная статус-страница есть на всех тарифах. Свой домен для нее доступен с «Капитана».', 'Yes, every plan has a public status page. A custom domain for it is available from Captain.'))]
    about = f"""<div class="p10two p10def"><p>{_("Это регулярная проверка: открывается ли сайт, какой код он отвечает и как быстро. Сервис сам открывает адрес раз в несколько минут и пишет вам, если что-то сломалось.", "It is a regular check of whether your site opens, which code it returns and how fast. The service opens the address every few minutes and messages you when something breaks.")}</p>
      <p>{_("Разовая проверка показывает только эту минуту. Мониторинг замечает сбой, когда вы не смотрите, и хранит историю: когда сайт не работал и как долго.", "A one-off check shows this minute only. Monitoring notices an outage while you are not looking and keeps a history of when the site was down and for how long.")} <a href="{L("/health")}">{_("Проверить сайт один раз", "Run a one-off check")}</a></p></div>"""
    choose = '<dl class="p10d">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [
        (_('Как часто идут проверки?', 'How often do checks run?'), _('Раз в 5 минут бесплатно, раз в 3 минуты на «Следопыте» и «Пионере», раз в минуту со «Штурмана».', 'Every 5 minutes free, every 3 minutes on Explorer and Pioneer, every minute from Navigator.')),
        (_('Сколько неудач нужно до тревоги?', 'How many failures trigger an alert?'), _('Три подряд. Число можно поменять у каждого монитора через API.', 'Three in a row. You can change the number for each monitor through the API.')),
        (_('Из скольких регионов проверяют?', 'How many regions check the site?'), _('Из одного до «Пионера» включительно, до 12 со «Штурмана».', 'One up to Pioneer, up to 12 from Navigator.')),
        (_('Какие каналы есть на вашем тарифе?', 'Which channels does your plan include?'), _('11 каналов есть и на бесплатном. Push работает с «Пионера», Opsgenie со «Штурмана», ServiceNow с «Капитана».', '11 channels are on the free plan too. Push starts with Pioneer, Opsgenie with Navigator, ServiceNow with Captain.'))]) + f'</dl><p class="ctas">{btn(_("Сравнить с другими сервисами", "Compare with other services"), L("/compare"), "ghost")}</p>'
    return switch([acct_sw()]) + hero(_('Мониторинг сайта 24/7: узнайте о сбое раньше клиентов', 'Website monitoring 24/7: know about an outage before your customers'), _('Проверяем сайт раз в 5 минут бесплатно, а со «Штурмана» раз в минуту. Если он не отвечает, пишем в Telegram, на почту или в рабочий чат.', 'We check your site every 5 minutes for free, or every minute from Navigator. If it stops responding, we message you in Telegram, email or your team chat.'), left, right, [(_('Мониторинг', 'Monitoring'), '')]) \
        + sec('speed', _('Через сколько минут вы узнаете о сбое', 'How many minutes until you know'), _('Зависит от частоты проверок и от того, сколько неудач подряд считать сбоем.', 'It depends on how often we check and how many failures in a row count as an outage.'), speed) \
        + sec('def', _('Что такое мониторинг сайта', 'What is website monitoring?'), '', about) + sec('what', _('Что можно проверять', 'What you can watch'), '', what) + sec('alerts', _('Куда придет тревога', 'Where the alert goes'), '', chans) + sec('false', _('Как не получать ложных тревог', 'How false alarms are avoided'), '', rule) \
        + sec('start', _('Как включить', 'How to start'), '', st) + sec('choose', _('Как выбрать сервис мониторинга', 'How to choose a monitoring service'), _('Четыре вопроса, которые стоит задать любому сервису, и наши ответы.', 'Four questions to ask any service, and our answers.'), choose) + sec('price', _('Сколько это стоит', 'What it costs'), '', pl) + faq(qa) \
        + fin(_('Поставьте сайт под наблюдение', 'Start watching your site'), _('10 мониторов бесплатно и без срока.', '10 monitors free, with no time limit.'), btn(_('Создать аккаунт', 'Create account'), L('/register')), btn(_('Сравнить с другими сервисами', 'Compare with other services'), L('/compare'), 'ghost'))


ACC = ['«Разведчика»', '«Следопыта»', '«Пионера»', '«Штурмана»', '«Капитана»', '«Командующего»']


# ── интеграции ────────────────────────────────────────────────────────────
def integrations():
    grp = {'email': 'me', 'telegram': 'me', 'ntfy': 'me', 'push': 'me', 'slack': 'chat', 'discord': 'chat', 'teams': 'chat', 'google-chat': 'chat', 'mattermost': 'chat', 'pagerduty': 'duty', 'splunk': 'duty', 'opsgenie': 'duty', 'jira': 'sys', 'bitrix24': 'sys', 'servicenow': 'sys', 'webhooks': 'sys', 'zapier': 'sys', 'make': 'sys', 'n8n': 'sys'}
    names = [('all', _('Все', 'All')), ('me', _('Себе', 'For me')), ('chat', _('Чат команды', 'Team chat')), ('duty', _('Дежурным', 'On-call')), ('sys', _('Задачи и системы', 'Tasks and systems'))]
    fl = ''.join(f'<button type="button" class="seg__b" data-g="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in names)
    left = f'''<div class="chk"><label class="chk__l" for="iq">{_("Найти канал", "Find a channel")}</label><div class="chk__row"><div class="chk__f">{ic("search", "ico chk__ic")}<input class="chk__in" id="iq" type="search" autocomplete="off" placeholder="{_("Например, Telegram", "For example, Telegram")}"></div></div><p class="chk__hint">{_("Почта работает сразу после регистрации. Остальные каналы подключаются в кабинете, есть кнопка тестовой отправки.", "Email works right after sign-up. Other channels are connected in your account, with a test button.")}</p></div>'''
    cards = ''
    for k, q, kind, pl, scope, ru, en in D.CHANNELS:
        pg, n = has(k), cname(k)
        url = L(f'/integration-{k}') if pg else build.T['en' if i else 'ru']['base'] + ('/integrations/' + {'splunk': 'splunk-on-call'}.get(k, k) if k != 'push' else '/integrations')
        need = _('На всех тарифах', 'On every plan') if pl == 0 else (f'From {plan_name(pl)}' if i else f'С {ACC[pl]}')
        sc = {'all': _('Один адрес на все мониторы', 'One address for all monitors'), 'each': _('Адрес задается у каждого монитора', 'Address set for each monitor'), '-': _('Через ваш вебхук', 'Through your webhook') if kind == 'hook' else ''}[scope]
        cards += f'<li class="ich" data-g="{grp[k]}" data-q="{e(q.lower())}"><div class="ich__t">{mark(k)}<h3>{n}</h3></div><p>{_(ru, en)}</p><p class="ich__m"><span class="tag{" tag--p" if pl else ""}">{need}</span>{f"<span>{sc}</span>" if sc else ""}</p><a class="p10a" href="{url}" aria-label="{_("Как подключить", "How to connect")} {n}">{_("Как подключить", "How to connect")}{ic("arrow-right")}</a></li>'
    cat = f'<p class="sr" id="ic-n" aria-live="polite" data-t="{_("Найдено каналов:", "Channels found:")}"></p><ul class="ics" id="ics">{cards}</ul><div class="ice" id="ice" hidden><h3>{_("Такого канала пока нет", "This channel is not available yet")}</h3><p>{_("Подключите его через вебхук: он отправит JSON на любой ваш адрес. Или напишите нам, какой канал нужен.", "Connect it with a webhook: it sends JSON to any URL. Or tell us which channel you need.")}</p><div class="ctas">{btn(_("Как работает вебхук", "How the webhook works"), "#hook", "ghost", False)}<button type="button" class="btn btn--ghost" id="ic-x">{_("Показать все", "Show all")}</button></div></div>'
    js = '{\n  "event": "monitor.down",\n  "data": { … }\n}'
    hook = f'''<div class="p10two"><div><p>{_("Вебхук отправляет JSON на ваш адрес, когда монитор падает и восстанавливается. Подпись HMAC подтверждает, что запрос пришел от нас.", "The webhook sends JSON to your URL when a monitor goes down and recovers. An HMAC signature proves the request came from us.")}</p><ul class="p10l"><li>{ic("check")}{_("Zapier, Make и n8n: готовый прием вебхука, дальше ваш сценарий", "Zapier, Make and n8n: built-in webhook trigger, then your scenario")}</li><li>{ic("check")}{_("Своя система: любой адрес, который принимает HTTPS", "Your own system: any URL that accepts HTTPS")}</li><li>{ic("check")}{_("Журнал доставки со «Штурмана»: видно, что ответил ваш сервер", "Delivery log from Navigator: see what your server answered")}</li></ul><div class="ctas">{btn(_("Описание событий в API", "Events in the API docs"), L("/api-docs"), "ghost")}</div></div><pre class="p10pre" tabindex="0" aria-label="{_("Пример события", "Sample event")}"><code>{e(js)}</code></pre></div>'''
    miss = f'<div class="ent"><div><h3>{_("MAX, ВКонтакте, SMS и звонки", "SMS and phone calls")}</h3><p>{_("Прямой отправки пока нет. Напишите, какой канал нужен вам: так мы поймем, с чего начать.", "There is no direct delivery yet. Tell us which one you need so we know where to start.")}</p></div><a class="btn btn--ghost" href="mailto:support@enterno.io">{_("Попросить канал", "Request a channel")}</a></div>'
    how = table(_('Какой канал выбрать', 'Which channel to choose'), [_('Ситуация', 'Situation'), _('Канал', 'Channel'), _('Почему', 'Why')], [[_('Слежу за сайтом один', 'I watch the site alone'), _('Telegram и почта', 'Telegram and email'), _('Одно уведомление на телефон, второе останется в архиве', 'One reaches your phone, the other stays in the archive')], [_('Есть рабочий чат', 'We have a team chat'), 'Slack, Teams, Google Chat, Discord', _('Сбой видят все, кто может его починить', 'Everyone who can fix it sees the outage')], [_('Есть дежурные смены', 'We have on-call shifts'), 'PagerDuty, Splunk On-Call, Opsgenie', _('Служба сама поднимет дежурного и закроет инцидент', 'The service pages the person on call and closes the incident')], [_('Нужно учитывать сбои', 'We track outages'), _('Битрикс24, Jira, ServiceNow', 'Jira, Bitrix24, ServiceNow'), _('Задача создается сама, история остается', 'A ticket is created by itself and history stays')]], 'p10st')
    qa = [(_('Какие каналы есть на каждом тарифе?', 'Which channels does each plan include?'), _('Telegram, почта, Slack, Discord, Teams, Google Chat, ntfy, PagerDuty, Jira, Битрикс24, Splunk On-Call и вебхук есть на всех тарифах. Push с «Пионера», Opsgenie со «Штурмана», ServiceNow с «Капитана».', 'Telegram, email, Slack, Discord, Teams, Google Chat, ntfy, PagerDuty, Jira, Bitrix24, Splunk On-Call and webhooks are on every plan. Push starts with Pioneer, Opsgenie with Navigator, ServiceNow with Captain.')), (_('Можно ли отправлять разные мониторы в разные чаты?', 'Can different monitors go to different chats?'), _('Да, в Discord и Microsoft Teams: там адрес задается у каждого монитора. У Slack и Google Chat адрес один на аккаунт.', 'Yes, in Discord and Microsoft Teams: the address is set for each monitor. Slack and Google Chat use one address per account.')), (_('Можно ли подключить несколько каналов сразу?', 'Can I connect several channels?'), _('Да. Советуем не меньше двух: если чат недоступен, останется почта.', 'Yes. We suggest at least two: if the chat is down, email remains.')), (_('Как проверить, что канал работает?', 'How do I test a channel?'), _('В кабинете рядом с каналом есть «Тестовая отправка». Она присылает сообщение с пометкой TEST, сбоя в вашем журнале при этом не появится.', 'There is a test button next to the channel in your account. It sends a message marked TEST and creates no incident at Enterno.io.')), (_('Сколько стоят интеграции?', 'How much do integrations cost?'), _('Отдельной платы нет. Большинство каналов есть на бесплатном тарифе, push доступен с «Пионера», Opsgenie со «Штурмана», ServiceNow с «Капитана».', 'There is no extra fee. Most channels are on the free plan; push starts from Pioneer, Opsgenie from Navigator, ServiceNow from Captain.')), (_('Где хранится адрес моего чата?', 'Where is my chat address stored?'), _('В настройках вашего аккаунта. Адрес с ключом доступа, например у Google Chat и Splunk, после сохранения целиком не показывается.', 'In your account settings. An address with an access key, such as Google Chat or Splunk, is not shown in full after saving.'))]
    n = sum(1 for c in D.CHANNELS if c[2] == 'direct')
    return switch([acct_sw()]) + hero(_('Интеграции мониторинга: куда придет тревога о сбое сайта', 'Uptime monitoring integrations: where your site alerts go'), _(f'{n} каналов подключаются напрямую: Telegram, почта, Slack, Teams, Jira и другие. Остальные сервисы через вебхук.', f'{n} channels connect directly: Telegram, email, Slack, Teams, Jira and more. Other services connect through a webhook.'), left, msg(), [(_('Интеграции', 'Integrations'), '')]) \
        + sec('cat', _('Все каналы', 'All channels'), '', cat, right=f'<div class="seg p10seg" role="group" aria-label="{_("Кому отправлять", "Who gets the alert")}">{fl}</div>') + sec('which', _('Какой канал выбрать', 'Which channel to choose'), '', how) \
        + sec('hook', _('Нет нужного сервиса? Подключите вебхуком', 'Service not listed? Use a webhook'), '', hook) + sec('miss', _('Чего пока нет', 'Not available yet'), '', miss) + faq(qa) \
        + fin(_('Подключите первый канал', 'Connect your first channel'), _('Почта заработает сразу, Telegram подключается за четыре шага.', 'Email works at once, Telegram takes four steps.'), btn(_('Создать аккаунт', 'Create account'), L('/register')), btn(_('Настроить Telegram', 'Set up Telegram'), L('/integration-telegram'), 'ghost'))


def others(k):
    ks = [x for x in ('telegram', 'slack', 'email', 'discord' if i else 'bitrix24', 'teams', 'google-chat') if x != k][:5]
    base = build.T['en' if i else 'ru']['base']
    return '<ul class="p10o">' + ''.join(f'<li><a href="{L("/integration-" + x) if has(x) else base + "/integrations/" + x}">{mark(x)}<span>{cname(x)}</span></a></li>' for x in ks) + f'</ul><div class="ctas">{btn(_("Все каналы", "All channels"), L("/integrations"), "ghost")}</div>'


def meta(rows):
    return '<ul class="p10mt">' + ''.join(f'<li>{ic("check")}{x}</li>' for x in rows) + '</ul>'


def bonus(days, what):
    """Награда за первое подключение канала."""
    return f'<div class="p12b">{ic("gift", "ico")}<div><h3>{_(f"+{days} дней «Штурмана» за первое подключение", f"+{days} days of Navigator for your first connection")}</h3><p>{what} {_("Дни начисляются один раз. На бесплатном тарифе на это время включится «Штурман», на оплаченном «Штурмане» сдвинется срок.", "Granted once. On the free plan Navigator turns on for that time, on a paid Navigator plan the end date moves.")}</p></div></div>'


def telegram():
    left = meta([_('На всех тарифах, и на бесплатном', 'On every plan, including the free one'), _('Подключается напрямую, через бота', 'Connects directly, through a bot'), _('Пишет о сбое и о восстановлении', 'Reports outages and recovery')]) + f'<div class="ctas">{btn(_("Подключить Telegram", "Connect Telegram"), "#setup")}{btn(_("Открыть бота", "Open the bot"), "https://t.me/enterno_monitor_bot", "ghost", x=" rel=\"noopener\" target=\"_blank\"")}</div>' + bonus(7, _('Подключите бота в первый раз.', 'Connect the bot for the first time.'))
    cmd = f'''<form class="cmdf" id="tg" novalidate><label for="tg-e">{_("Почта вашего аккаунта Enterno.io", "Your Enterno.io account email")}</label><input class="pk__in" id="tg-e" type="email" autocomplete="email" placeholder="you@shop.example" aria-describedby="tg-m"><p class="cmdl"><code id="tg-c">/link you@shop.example</code><button type="button" class="btn btn--ghost btn--sm" id="tg-b" disabled>{ic("copy")}<span>{_("Скопировать", "Copy")}</span></button></p><p class="chk__hint" id="tg-m" aria-live="polite" data-ok="{_("Команда готова. Почта никуда не отправлялась.", "The command is ready. Your email was not sent anywhere.")}" data-done="{_("Скопировано", "Copied")}" data-err="{_("Не похоже на адрес почты", "This does not look like an email address")}">{_("Введите почту, и команда соберется сама.", "Enter your email and the command is ready.")}</p></form>'''
    st = f'<ol class="p10s p10s--v"><li><h3>{_("Откройте @enterno_monitor_bot и нажмите Start", "Open @enterno_monitor_bot and press Start")}</h3><p>{_("Проверьте имя бота: у похожих имен может быть чужой владелец.", "Check the bot name: a similar one may belong to someone else.")}</p></li><li><h3>{_("Отправьте боту команду с вашей почтой", "Send the bot a command with your email")}</h3>{cmd}</li><li><h3>{_("Найдите в почте код из шести цифр", "Find the six-digit code in your inbox")}</h3><p>{_("Код действует 10 минут.", "The code is valid for 10 minutes.")}</p></li><li><h3>{_("Отправьте код боту", "Send the code to the bot")}</h3><p>{_("Готово: тревоги придут в этот чат.", "Done: alerts will arrive in this chat.")}</p></li></ol>'
    cm = table(_('Команды бота', 'Bot commands'), [_('Команда', 'Command'), _('Что покажет', 'What it shows')], [['<code>/monitors</code>', _('Список ваших мониторов', 'The list of your monitors')], ['<code>/status</code>', _('Что сейчас работает, а что нет', 'What is up and what is down now')], ['<code>/check</code>', _('Проверит адрес прямо из чата', 'Checks an address right from the chat')]], 'p10st')
    fx = table(_('Если сообщения не приходят', 'If messages do not arrive'), [_('Что видите', 'What you see'), _('Причина', 'Cause'), _('Что сделать', 'What to do')], [[_('Код не пришел', 'No code arrived'), _('Почта не та или письмо в спаме', 'Wrong email or the message is in spam'), _('Сверьте почту в настройках аккаунта, проверьте спам, отправьте команду еще раз', 'Check the email in account settings, look in spam, send the command again')], [_('Бот не принял код', 'The bot rejected the code'), _('Прошло больше 10 минут', 'More than 10 minutes have passed'), _('Запросите новый код той же командой', 'Request a new code with the same command')], [_('Раньше приходило, теперь нет', 'It worked before and stopped'), _('Бот заблокирован или чат удален', 'The bot is blocked or the chat was deleted'), _('Разблокируйте бота, нажмите Start и подключитесь заново', 'Unblock the bot, press Start and connect again')], [_('Уведомления без звука', 'Silent notifications'), _('Чат заглушен в Telegram', 'The chat is muted in Telegram'), _('Включите звук для чата с ботом', 'Unmute the chat with the bot')]], 'p10st')
    qa = [(_('Бот видит мою переписку?', 'Can the bot read my chats?'), _('Нет. Бот получает только то, что вы отправили ему сами.', 'No. The bot only gets what you send to it yourself.')), (_('Telegram не работает, я пропущу сбой?', 'What if Telegram is down?'), _('Письмо о сбое придет на почту отдельно, поэтому не выключайте почту.', 'The email about the outage is sent separately, so keep email turned on.')), (_('Можно подключить группу?', 'Can I connect a group?'), _('Нет, команда /link работает только в личном чате с ботом. Для команды подключите Slack, Discord, Teams или Google Chat.', 'No, the /link command works only in a private chat with the bot. For a team, connect Slack, Discord, Teams or Google Chat.')), (_('Что делает кнопка «Принял»?', 'What does “Acknowledge” do?'), _('Отмечает в инциденте, что сбоем уже занимаются.', 'It marks in the incident that someone is already on it.')), (_('Это платно?', 'Is it paid?'), _('Нет, Telegram есть на всех тарифах. Тариф влияет на число мониторов и частоту проверок.', 'No, Telegram is on every plan. The plan sets the number of monitors and how often they run.'))]
    return switch([acct_sw()]) + hero(_('Уведомления о падении сайта в Telegram', 'Website downtime alerts in Telegram'), _('Бот напишет, когда сайт перестанет отвечать, когда заработает снова и когда заканчивается SSL-сертификат.', 'The bot messages you when your site stops responding, when it is back and when the SSL certificate is about to expire.'), left, msg('telegram'), [(_('Интеграции', 'Integrations'), L('/integrations')), ('Telegram', '')]) \
        + sec('setup', _('Как подключить', 'How to connect'), '', st) + sec('cmd', _('Что умеет бот', 'What the bot can do'), '', cm) + sec('fix', _('Если сообщения не приходят', 'If messages do not arrive'), '', fx) + faq(qa) + sec('other', _('Другие каналы', 'Other channels'), _('Подключите второй канал на случай, если первый не сработает.', 'Connect a second channel in case the first one fails.'), others('telegram')) \
        + fin(_('Подключите Telegram к своему сайту', 'Connect Telegram to your site'), _('10 мониторов бесплатно, карта не нужна.', '10 monitors free, no card.'), btn(_('Создать аккаунт', 'Create account'), L('/register')), btn(_('Как работает мониторинг', 'How monitoring works'), L('/monitoring'), 'ghost'))


def slack():
    left = meta([_('На всех тарифах, и на бесплатном', 'On every plan, including the free one'), _('Один адрес на все мониторы', 'One address for all monitors'), _('Кнопка «Принял» прямо в сообщении', 'An “Acknowledge” button in the message')]) + f'<div class="ctas">{btn(_("Подключить Slack", "Connect Slack"), "#setup")}{btn(_("Создать вебхук в Slack", "Create a Slack webhook"), "https://api.slack.com/messaging/webhooks", "ghost", x=" rel=\"noopener nofollow\" target=\"_blank\"")}</div>' + bonus(7, _('Подключите Slack в первый раз.', 'Connect Slack for the first time.'))
    er = {'ok': _('Адрес похож на правильный. Проверен только вид адреса, в Slack ничего не отправлялось.', 'The address looks right. Only its format was checked, nothing was sent to Slack.'), 'empty': _('Вставьте адрес из Slack.', 'Paste the address from Slack.'), 'url': _('Это не адрес. Он начинается с https://hooks.slack.com/', 'This is not an address. It starts with https://hooks.slack.com/'), 'https': _('Нужен адрес с https://', 'The address must start with https://'), 'host': _('Это не адрес вебхука Slack. Он начинается с https://hooks.slack.com/', 'This is not a Slack webhook. It starts with https://hooks.slack.com/'), 'path': _('Адрес скопирован не целиком. После hooks.slack.com должно идти /services/ и длинный код.', 'The address is incomplete. After hooks.slack.com it must have /services/ and a long code.')}
    chk = f'<form class="cmdf" id="sl" novalidate><label for="sl-u">{_("Проверить адрес вебхука перед вставкой", "Check the webhook address before you paste it")}</label><p class="cmdl"><input class="pk__in" id="sl-u" type="password" autocomplete="off" spellcheck="false" placeholder="https://hooks.slack.com/services/…" aria-describedby="sl-m"><button class="btn btn--ghost" type="submit">{_("Проверить", "Check")}</button></p><p class="chk__hint" id="sl-m" aria-live="polite" ' + ' '.join(f'data-{k}="{v}"' for k, v in er.items()) + f'>{_("Проверка идет в браузере. Не показывайте этот адрес другим: по нему любой напишет в ваш канал.", "The check runs in your browser. Keep this address private: anyone who has it can post to your channel.")}</p></form>'
    st = f'<ol class="p10s p10s--v"><li><h3>{_("Создайте в Slack входящий вебхук", "Create an incoming webhook in Slack")}</h3><p>{_("Apps, затем Incoming Webhooks. Выберите канал, куда писать о сбоях.", "Apps, then Incoming Webhooks. Choose the channel for outage messages.")}</p></li><li><h3>{_("Скопируйте адрес", "Copy the address")}</h3>{chk}</li><li><h3>{_("Вставьте его в кабинете", "Paste it in your account")}</h3><p>{_("Кабинет, Интеграции, Slack. Сохраните.", "Dashboard, Integrations, Slack. Save.")}</p></li><li><h3>{_("Нажмите «Тестовая отправка»", "Press the test button")}</h3><p>{_("В канал придет сообщение с пометкой TEST.", "A message marked TEST arrives in the channel.")}</p></li></ol>'
    ev = '<ul class="p10g p10g--3">' + ''.join(f'<li>{ic(a, "ico")}<h3>{b}</h3><p>{c}</p></li>' for a, b, c in [('alert-circle', _('Сбой и восстановление', 'Down and recovery'), _('По всем мониторам аккаунта', 'For every monitor in the account')), ('circle-check', _('Кто взялся за сбой', 'Who is on it'), _('Кнопка «Принял» отмечает это в инциденте', 'The “Acknowledge” button marks it in the incident')), ('shield', _('Поддомены и безопасность', 'Subdomains and security'), _('Новые поддомены и результаты повторных проверок безопасности', 'New subdomains and results of repeated security checks') + _('. С «Капитана»', '. From Captain'))]) + '</ul>'
    fx = table(_('Если сообщения не приходят', 'If messages do not arrive'), [_('Что видите', 'What you see'), _('Причина', 'Cause'), _('Что сделать', 'What to do')], [[_('Тест не дошел', 'The test did not arrive'), _('Адрес скопирован не целиком', 'The address was not copied in full'), _('Проверьте его в шаге 2 и сохраните заново', 'Check it in step 2 and save again')], [_('Раньше приходило, теперь нет', 'It worked before and stopped'), _('В Slack удалили вебхук, приложение или канал', 'The webhook, app or channel was removed in Slack'), _('Создайте новый вебхук и замените адрес', 'Create a new webhook and replace the address')], [_('Slack не дает создать вебхук', 'Slack will not let you create a webhook'), _('Приложения разрешает администратор', 'An administrator approves apps'), _('Попросите администратора Slack одобрить Incoming Webhooks', 'Ask your Slack administrator to approve Incoming Webhooks')], [_('Канал отправили в архив', 'The channel was archived'), _('В архивный канал Slack не пишет', 'Slack does not post to archived channels'), _('Верните канал или создайте вебхук для другого', 'Restore the channel or create a webhook for another one')], [_('Сообщения не в том канале', 'Messages go to the wrong channel'), _('Канал задан в самом вебхуке', 'The channel is set in the webhook itself'), _('Создайте вебхук для нужного канала', 'Create a webhook for the right channel')]], 'p10st')
    qa = [(_('Можно ли разные мониторы отправлять в разные каналы?', 'Can different monitors go to different channels?'), _('Через Slack пока нет: адрес один на аккаунт. У Discord и Microsoft Teams адрес задается у каждого монитора.', 'Not in Slack yet: there is one address per account. In Discord and Microsoft Teams the address is set for each monitor.')), (_('Что делает кнопка «Принял»?', 'What does “Acknowledge” do?'), _('Отмечает, что сбоем уже занимаются. Остальные видят это в инциденте.', 'It marks that someone is already on it. Others see it in the incident.')), (_('Можно ли писать в закрытый канал?', 'Can alerts go to a private channel?'), _('Да, если вы в нем состоите: выберите его при создании вебхука.', 'Yes, if you are a member: choose it when you create the webhook.')), (_('Адрес вебхука попал в чужие руки, что делать?', 'My webhook address leaked. What now?'), _('Удалите вебхук в Slack и создайте новый, затем замените адрес в кабинете.', 'Delete the webhook in Slack, create a new one and replace the address in your account.'))]
    return switch([acct_sw()]) + hero(_('Уведомления о падении сайта в Slack', 'Website downtime alerts in Slack'), _('Сообщение о сбое придет в рабочий канал: какой сайт, какая ошибка и с какого времени.', 'The outage message goes to your team channel: which site, what error and since when.'), left, msg('slack'), [(_('Интеграции', 'Integrations'), L('/integrations')), ('Slack', '')]) \
        + sec('setup', _('Как подключить', 'How to connect'), '', st) + sec('ev', _('О чем напишем', 'What we report'), '', ev) + sec('fix', _('Если сообщения не приходят', 'If messages do not arrive'), '', fx) + faq(qa) + sec('other', _('Другие каналы', 'Other channels'), _('Подключите второй канал на случай, если первый не сработает.', 'Connect a second channel in case the first one fails.'), others('slack')) \
        + fin(_('Подключите Slack к своему сайту', 'Connect Slack to your site'), _('10 мониторов бесплатно, карта не нужна.', '10 monitors free, no card.'), btn(_('Создать аккаунт', 'Create account'), L('/register')), btn(_('Как работает мониторинг', 'How monitoring works'), L('/monitoring'), 'ghost'))


# ── повышение тарифа ──────────────────────────────────────────────────────
def upgrade():
    radios = ''.join(f'<label class="upr"><input type="radio" name="to" value="{p[0]}"{" checked" if p[0] == "pro" else ""}><span class="upr__n"><b>{p[1 + i]}</b><small data-lim="{p[0]}"></small></span><span class="upr__p">{both(p)}</span></label>' for p in D.PLANS[1:5])
    pays = [('robo', _('Карта, СБП или SberPay', 'Card in roubles'), _('Robokassa, в рублях, без автосписания', 'Robokassa, one-off, your bank converts the amount'))] if i == 0 else [('lava', 'Card or PayPal', 'lava.top, in USD, adds its own fee, renews until you turn it off'), ('robo', 'Card in roubles', 'Robokassa, one-off. Not for cards issued in the US, Canada, Turkey and some other countries')]
    pay = ''.join(f'<label class="upr"><input type="radio" name="pay" value="{k}"{" checked" if n == 0 else ""}><span class="upr__n"><b>{a}</b><small>{b}</small></span></label>' for n, (k, a, b) in enumerate(pays))
    know = [_('Мониторы и история останутся на месте, настраивать заново ничего не нужно', 'Monitors and history stay, nothing to set up again'), _('Новые лимиты начинают работать сразу после оплаты', 'New limits apply right after payment'), _('Передумали в течение 7 дней: вернем всю сумму, напишите на support@enterno.io', 'Changed your mind within 7 days? We refund the full amount: support@enterno.io')]
    main = f'''<section class="upg" aria-labelledby="h1"><div class="upg__h"><h1 id="h1">{_("Сменить или продлить тариф", "Change or renew your plan")}</h1>{bill()}</div>
      <div class="upg__g"><form id="up" novalidate><fieldset class="upf"><legend>{_("Тариф", "Plan")}</legend>{radios}</fieldset><fieldset class="upf"><legend>{_("Как оплатить", "How to pay")}</legend>{pay}</fieldset><div class="upk"><h2>{_("Перед оплатой", "Before you pay")}</h2>{meta(know)}</div></form>
      <aside class="frame upo" aria-labelledby="up-h"><h2 id="up-h">{_("Что изменится", "What changes")}</h2>
        <div aria-live="polite"><table class="upt"><caption class="sr">{_("Сейчас и после оплаты", "Now and after payment")}</caption><thead><tr><th scope="col"><span class="sr">{_("Возможность", "Feature")}</span></th><th scope="col">{_("Сейчас", "Now")}<small id="up-now"></small></th><th scope="col">{_("Станет", "After")}<small id="up-new"></small></th></tr></thead><tbody id="up-rows"></tbody></table>
        <p class="upd10" id="up-days"></p><dl class="ups10"><div><dt>{_("К оплате сегодня", "To pay today")}</dt><dd id="up-sum"></dd></div><div><dt>{_("Тариф действует до", "Plan is active until")}</dt><dd id="up-end"></dd></div><div><dt>{_("Следующее списание", "Next charge")}</dt><dd id="up-next"></dd></div></dl></div>
        <a class="btn btn--primary btn--lg" id="up-go" href="{L("/payment")}?state=paid">{_("Перейти к оплате", "Go to payment")}</a><a class="btn btn--ghost btn--lg" id="up-ask" href="mailto:support@enterno.io" hidden>{_("Написать в поддержку", "Contact support")}</a>
        <p class="upo__n">{_("Карта, СБП или SberPay на странице Robokassa.", "Payment opens on the provider’s page.")}</p></aside></div></section>'''
    keep = ''.join(f'<li><label class="ckb"><input type="checkbox"{" checked" if n < 3 else ""}><span><b>{a}</b><small>{b}</small></span></label></li>' for n, (a, b) in enumerate([('shop.example', _('Сбои 2 раза за месяц', '2 outages this month')), ('api.shop.example', _('Сбоев не было', 'No outages')), ('pay.shop.example', _('Сбои 1 раз за месяц', '1 outage this month')), ('blog.shop.example', _('Сбоев не было', 'No outages')), ('old.shop.example', _('Не отвечает 40 дней', 'No response for 40 days'))]))
    down = f'<div class="p10two"><div><p>{_("Если мониторов больше, чем в новом тарифе, вы сами отмечаете, какие оставить. Остальные встанут на паузу и сохранят историю. Советуем оставить те, где бывали сбои.", "If you have more monitors than the new plan allows, you choose which ones stay. The rest are paused and keep their history. We suggest keeping the ones that had outages.")}</p><p class="p10n">{new()}{_("Выбор мониторов при понижении.", "Choosing monitors when you downgrade.")}</p><p>{_("Сейчас тариф понижает поддержка. Проверяться продолжают мониторы, добавленные раньше других, остальные ждут на паузе. Выключите один, и его место займет следующий.", "Today support downgrades the plan. The monitors added first keep running and the rest wait on pause. Switch one off and the next one takes its place.")}</p></div><form class="frame kp" id="kp"><p class="kp__h" id="kp-n" aria-live="polite" data-t="{_("Останется мониторов:", "Monitors that stay:")}"></p><ul>{keep}</ul></form></div>'
    hist = table(_('История платежей', 'Payment history'), [_('Дата', 'Date'), _('Тариф', 'Plan'), _('Срок', 'Term'), _('Сумма', 'Amount'), _('Статус', 'Status')], [['12.12.2026', plan_name(2), _('1 месяц', '1 month'), price(D.PLANS[2]), _('Оплачен', 'Paid')], ['12.11.2026', plan_name(2), _('1 месяц', '1 month'), price(D.PLANS[2]), _('Оплачен', 'Paid')]], 'p10st')
    empty = f'<p class="p10e">{_("Платежей пока не было.", "No payments yet.")}</p>'
    qa = [(_('Почему оплаченные дни не переносятся на новый тариф?', 'Why do paid days not carry over to a new plan?'), _('Срок нового тарифа начинается со дня оплаты. Если до конца прежнего осталось много дней, выгоднее перейти ближе к его окончанию. При продлении того же тарифа дни сохраняются.', 'The new term starts on the day of payment. If many days remain, it is cheaper to switch near the end of the term. When you renew the same plan, days are kept.')), (_('Что будет, если не продлить?', 'What if I do not renew?'), _('Аккаунт перейдет на «Разведчик», история сохранится. Проверяться будут мониторы, добавленные раньше других, остальные встанут на паузу. Ничего не удалится.', 'The account moves to Scout and history is kept. The monitors added first keep running, the rest are paused. Nothing is deleted.')), (_('Где взять чек?', 'Where is my receipt?'), _('Напишите на support@enterno.io и укажите дату и сумму платежа.', 'Write to support@enterno.io with the payment date and amount.'))]
    sw = switch([('from', _('Сейчас у вас', 'Current plan'), [('free', plan_name(0)), ('trial', _('Пробный, 6 дней', 'Trial, 6 days')), ('starter', _('Пионер, 18 дней', 'Pioneer, 18 days')), ('pro', _('Штурман, 10 дней', 'Navigator, 10 days'))])])
    return sw + main + sec('down', _('Как перейти на тариф ниже', 'How to move to a lower plan'), '', down) + sec('hist', _('История платежей', 'Payment history'), '', f'<div data-when="starter pro">{hist}</div><div data-when="free trial">{empty}</div>') + faq(qa)


# ── экраны после оплаты ───────────────────────────────────────────────────
def payment():
    P3 = price(D.PLANS[3])
    S = [('paid', 'circle-check', 'ok', _('Оплата прошла', 'Payment complete'), _('Тариф «Штурман» уже работает. Теперь доступно 150 мониторов.', 'Navigator is already active. You now have 150 monitors.'), [(_('Тариф', 'Plan'), plan_name(3)), (_('Оплачено', 'Paid'), P3), (_('Действует до', 'Active until'), '27.01.2027')], btn(_('Добавить мониторы', 'Add monitors'), L('/dashboard') + '?view=add') + btn(_('Открыть кабинет', 'Open dashboard'), L('/dashboard'), 'ghost')),
         ('pending', 'clock', 'wait', _('Ждем подтверждения оплаты', 'Waiting for payment confirmation'), _('Второй раз платить не нужно. Обычно это меньше минуты. Страница обновится сама, и ее можно закрыть: тариф включится, когда придет подтверждение. Если этого не случилось, напишите на support@enterno.io, укажите дату и сумму.', 'Do not pay again. It usually takes less than a minute. The page updates by itself and you can close it: the plan starts once the payment is confirmed. If it does not, write to support@enterno.io with the date and amount.'), [(_('Тариф', 'Plan'), plan_name(3)), (_('Сумма', 'Amount'), P3)], btn(_('Открыть кабинет', 'Open dashboard'), L('/dashboard'), 'ghost')),
         ('failed', 'octagon-x', 'bad', _('Оплата не прошла', 'The payment did not go through'), _('Тариф не изменился, мониторы работают как раньше. Если банк показывает списание, не платите еще раз и напишите нам.', 'Your plan has not changed and monitors work as before. If your bank shows a charge, do not pay again and write to us.'), [(_('Тариф сейчас', 'Current plan'), plan_name(0)), (_('Сумма', 'Amount'), P3)], btn(_('Попробовать еще раз', 'Try again'), L('/upgrade')) + btn(_('Написать в поддержку', 'Contact support'), 'mailto:support@enterno.io', 'ghost')),
         ('none', 'search', 'wait', _('Недавних платежей нет', 'No recent payment found'), _('За последние сутки оплат на этом аккаунте не было. Проверьте, под той ли почтой вы вошли.', 'There were no payments on this account in the last day. Check that you signed in with the right email.'), [(_('Вы вошли как', 'Signed in as'), 'you@shop.example')], btn(_('Выбрать тариф', 'Choose a plan'), L('/upgrade')) + btn(_('Написать в поддержку', 'Contact support'), 'mailto:support@enterno.io', 'ghost')),
         ('unknown', 'refresh-cw', 'wait', _('Проверяем платеж', 'Checking your payment'), _('Не получилось узнать статус. Попробуем еще раз сами. Второй раз платить не нужно: если оплата прошла, тариф включится.', 'We could not read the status. We will try again by ourselves. Do not pay again: if the payment went through, the plan will start.'), [], btn(_('Проверить сейчас', 'Check now'), L('/payment') + '?state=paid', 'ghost') + btn(_('Открыть кабинет', 'Open dashboard'), L('/dashboard'), 'ghost')),
         ('signed_out', 'lock', 'wait', _('Войдите, чтобы увидеть платеж', 'Sign in to see your payment'), _('Платеж привязан к аккаунту и включится там, даже если вы не войдете сейчас.', 'The payment is tied to your account and starts there even if you do not sign in now.'), [], btn(_('Войти', 'Sign in'), L('/login')))]
    out = ''
    for k, icn, tone, h, p, rows, b in S:
        dl = '<dl class="ups10">' + ''.join(f'<div><dt>{x}</dt><dd>{y}</dd></div>' for x, y in rows) + '</dl>' if rows else ''
        out += f'<section class="pmt pmt--{tone}" data-when="{k}" aria-labelledby="pm-{k}"><span class="pmt__i">{ic(icn, "ico")}</span><h1 id="pm-{k}">{h}</h1><p>{p}</p>{dl}<div class="ctas">{b}</div></section>'
    nx = '<ol class="p10s">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in [(_('Проверяйте чаще', 'Check more often'), _('Поставьте важным мониторам проверку раз в минуту.', 'Set your key monitors to run every minute.')), (_('Включите регионы', 'Turn on regions'), _('Добавьте страны, где живут ваши клиенты.', 'Add the countries where your customers live.')), (_('Позовите коллег', 'Invite teammates'), _('Вместе с вами до 5 человек, у каждого своя роль.', 'Up to 5 people including you, each with a role.')), (_('Включите отчет', 'Turn on the report'), _('Раз в неделю письмо о том, как работали сайты.', 'A weekly email on how your sites performed.'))]) + '</ol>'
    why = table(_('Частые причины отказа', 'Common reasons'), [_('Причина', 'Reason'), _('Что сделать', 'What to do')], [[_('Не хватает денег или превышен лимит карты', 'Not enough funds or a card limit'), _('Проверьте лимит на оплату в интернете или возьмите другую карту', 'Check the online payment limit or use another card')], [_('Банк не принял код из SMS', 'The bank did not accept the code'), _('Повторите оплату и дождитесь нового кода', 'Repeat the payment and wait for a new code')], [_('Карта выпущена за границей', 'The card was issued in a country that is not accepted'), _('Оплатите по СБП или картой российского банка', 'Choose card or PayPal through lava.top')], [_('Страница оплаты закрылась', 'The payment page was closed'), _('Начните оплату заново: незавершенный платеж не списывается', 'Start again if your bank shows no charge') if i else 'Если банк не показывает списание, начните оплату заново']], 'p10st')
    note = '' if i else f'<p class="p10n p10n--c">{new()}Отдельный экран для каждого исхода оплаты.</p>'
    sw = switch([('state', _('Экран', 'Screen'), [('paid', _('Успех', 'Paid')), ('pending', _('Ожидание', 'Pending')), ('failed', _('Отказ', 'Failed')), ('none', _('Нет платежа', 'Not found')), ('unknown', _('Статус неизвестен', 'Unknown')), ('signed_out', _('Не вошел', 'Signed out'))])])
    return sw + f'<div class="pmw">{out}{note}</div><div data-when="paid">{sec("next", _("Что включить в первую очередь", "What to turn on first"), "", nx)}</div><div data-when="failed">{sec("why", _("Частые причины отказа", "Common reasons a payment fails"), _("Точную причину знает ваш банк.", "Your bank knows the exact reason."), why)}</div>'


FILES = {  # ключ: (функция, title RU, title EN, описание RU, описание EN, адрес на сайте)
    'pricing': (pricing, 'Тарифы на мониторинг сайтов: от 0 ₽ в месяц | Enterno.io', 'Website Monitoring Pricing: Free Plan, Paid from $5', 'Сколько стоит мониторинг сайта: 10 мониторов бесплатно, платные тарифы от 299 ₽ в месяц. Подбор по числу сайтов и частоте проверок, сравнение лимитов.', 'Website monitoring pricing: 10 monitors free, paid plans from $5 a month. Find a plan by sites and check frequency, and compare every limit side by side.', '/pricing'),
    'monitoring': (monitoring, 'Мониторинг сайта 24/7 с уведомлениями о сбоях | Enterno.io', 'Website Monitoring with Telegram, Slack and Email Alerts', 'Мониторинг доступности сайта: проверка раз в 5 минут бесплатно, раз в минуту со «Штурмана». Тревога в Telegram, на почту или в Slack. SSL, DNS, ping, cron.', 'Website uptime monitoring: checks every 5 minutes free, every minute on Navigator. Alerts in Telegram, Slack and email. SSL, DNS, ping and cron included.', '/monitoring'),
    'integrations': (integrations, 'Интеграции мониторинга сайта: 15 каналов | Enterno.io', 'Uptime Monitoring Integrations: 15 Alert Channels', 'Куда отправить уведомление о сбое сайта: Telegram, Slack, Teams, Discord, Jira, PagerDuty, вебхук. Тариф для каждого канала и подключение по шагам.', 'Send website downtime alerts to Telegram, Slack, Teams, Discord, PagerDuty, Jira or a webhook. See which plan each channel needs and how to connect it.', '/integrations'),
    'integration-telegram': (telegram, 'Уведомления о падении сайта в Telegram | Enterno.io', 'Website Downtime Alerts in Telegram | Enterno.io', 'Бот напишет в Telegram, когда сайт упадет и когда снова заработает. Подключение за 4 шага, команды бота и частые ошибки. Есть на бесплатном тарифе.', 'Get a Telegram message when your website goes down and when it recovers. Connect the bot in 4 steps, see its commands and fix missing alerts. Free plan.', '/integrations/telegram'),
    'integration-slack': (slack, 'Уведомления о падении сайта в Slack | Enterno.io', 'Slack Website Downtime Alerts: Webhook Setup | Enterno.io', 'Сообщения о сбое и восстановлении сайта в канале Slack: настройка Incoming Webhook за 4 шага, проверка адреса и частые ошибки. Есть на бесплатном тарифе.', 'Send website downtime and recovery alerts to a Slack channel. Set up an incoming webhook in 4 steps, check the address and fix common errors. Free plan.', '/integrations/slack'),
    'upgrade': (upgrade, 'Сменить или продлить тариф | Enterno.io', 'Change or renew your plan | Enterno.io', 'Что изменится на новом тарифе, сколько платить сегодня и что будет с оплаченными днями.', 'What changes on the new plan, what you pay today and what happens to paid days.', '/upgrade'),
    'payment': (payment, 'Результат оплаты | Enterno.io', 'Payment result | Enterno.io', 'Состояние платежа и что делать дальше.', 'Payment status and next steps.', '/successful-payment'),
}


def schema(key, title, desc, path):
    """Крошки и цены для поиска. Смена тарифа и оплата закрыты от индекса, им разметка не нужна."""
    if key in ('upgrade', 'payment'):
        return ''
    base = build.T['ru' if i == 0 else 'en']['base']
    names = {'pricing': _('Тарифы', 'Pricing'), 'monitoring': _('Мониторинг', 'Monitoring'), 'integrations': _('Интеграции', 'Integrations'), 'integration-telegram': 'Telegram', 'integration-slack': 'Slack'}
    way = [(_('Главная', 'Home'), base + '/')] + ([(names['integrations'], base + '/integrations')] if key.startswith('integration-') else []) + [(names[key], base + path)]
    out = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'name': a, 'item': u} for n, (a, u) in enumerate(way)]}]
    if key in ('pricing', 'monitoring'):
        paid = [p for p in D.PLANS if p[3] is not None]
        val = [p[3] if i == 0 else p[5] for p in paid]
        out.append({'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'Enterno.io', 'applicationCategory': 'DeveloperApplication', 'operatingSystem': 'Web', 'url': base + path, 'description': desc,
                    'offers': {'@type': 'AggregateOffer', 'priceCurrency': 'RUB' if i == 0 else 'USD', 'lowPrice': min(val), 'highPrice': max(val), 'offerCount': len(val)}})
    return ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in out)


def page(key, lang, files=None, pack='pack10', ld=None):
    global i
    i = 0 if lang == 'ru' else 1
    fn, tr, te, dr, de, path = (files or FILES)[key]
    main = f'<main id="main" class="hm tx p10{" p11" if pack != "pack10" else ""} p10-{key}" tabindex="-1">{fn()}</main>'
    build.ICONS = list(dict.fromkeys(build.ICONS + re.findall(r'href="#i-([a-z0-9-]+)"', main)))
    # дословный текст документов обходит проверки букв и расстановку пробелов: он такой же, как на сайте
    own = []
    main = re.sub(r'<!--doc-->.*?<!--/doc-->|<a [^>]*lang="ru">.*?</a>', lambda m: own.append(m[0]) or f'<!--own{len(own) - 1}-->', main, flags=re.S)
    title, desc = (tr, dr) if i == 0 else (te, de)
    build.T[lang] = dict(build.T[lang], title=title)
    out = build.shell(lang, main)
    out = out.replace('<link rel="stylesheet" href="home.css">', ''.join(f'<link rel="stylesheet" href="{c}.css">\n' for c in dict.fromkeys(('home', 'sslx', 'shell', 'ui', 'pack10', pack))))
    og = {'type': 'website', 'site_name': 'Enterno.io', 'title': title, 'description': desc, 'url': build.T[lang]['base'] + path}
    out = out.replace('</title>', f'</title>\n<meta name="description" content="{e(desc)}">\n' + '\n'.join(f'<meta property="og:{k}" content="{e(v)}">' for k, v in og.items()), 1)
    out = out.replace('</head>', (ld or schema)(key, title, desc, path) + '</head>', 1)
    a, foot = out.split('<footer class="foot">', 1)
    out = a + '<footer class="foot">' + re.sub(r'<h2>(.*?)</h2>', r'<p class="fcol__h">\1</p>', foot)
    data = json.dumps({'plans': plan_js(), 'i': i, 'reg': L('/register'), 'up': L('/upgrade')}, ensure_ascii=False)
    assert out.count('<script src="home.js"></script>') == 1
    out = out.replace('<script src="home.js"></script>', f'<script type="application/json" id="p10d">{data}</script>\n<script src="pack10-core.js"></script>\n<script src="pack10.js"></script>\n' + (f'<script src="{pack}.js"></script>\n' if pack != 'pack10' else '') + '<script src="ui.js"></script>')
    out = out.replace('href="index.html" hreflang', f'href="{key}.html" hreflang').replace('href="en.html" hreflang', f'href="{key}-en.html" hreflang')
    assert f'{key}.html" hreflang' in out and f'{key}-en.html" hreflang' in out
    assert 'ё' not in out and 'Ё' not in out and 'noindex' in out and 'style="' not in main
    if i:
        assert not re.findall(r'[А-Яа-я]+', re.sub(r'<[^>]+>', ' ', main)), re.findall(r'[А-Яа-я]+', main)
    else:
        assert 'ChatGPT' not in out
    out = td.glue(out) if hasattr(td, 'glue') else out
    return re.sub(r'<!--own(\d+)-->', lambda m: own[int(m[1])], out)


if __name__ == '__main__':
    for lang in ('ru', 'en'):
        for key in FILES:
            f = key + ('' if lang == 'ru' else '-en') + '.html'
            (build.D / f).write_text(page(key, lang), encoding='utf-8')
            print('ok', f)
