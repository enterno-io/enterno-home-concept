"""Дневные лимиты и тарифы на странице инструмента: подпись у формы, экран «лимит исчерпан», таблица сравнения.

Числа сверены 26.12.2026 с enterno.io/pricing и getToolTier() в src/db.php. Лимит у каждого инструмента свой,
счетчик обнуляется в полночь по Москве. Инструменты из LOCAL на сервер не ходят, лимита у них нет.
"""
import html

e = lambda s: html.escape(str(s), quote=True)
LOCAL = ('jwt', 'cron-tester', 'ip-calc', 'uptime-calc', 'downtime-calc', 'password-generator', 'har', 'formatter')
LIGHT = ('ttl-calc', 'http-status', 'robots-checker', 'redirects', 'schema-checker', 'cms', 'asn', 'mixed-content', 'llms-txt')
HEAVY = ('speed', 'screenshot', 'og-preview', 'tech-detect', 'subdomain-enum', 'malware', 'keywords', 'email-check', 'abuse', 'broken-links', 'seo-audit', 'carbon', 'compare-sites')
# Разведчик, Следопыт, Пионер, Штурман, Капитан; 0 — без лимита
N = dict(light=(50, 150, 300, 0, 0), medium=(15, 50, 80, 500, 0), heavy=(8, 25, 50, 250, 1500))
PLANS = ((('Разведчик', '0 ₽'), ('Следопыт', '299 ₽'), ('Пионер', '490 ₽'), ('Штурман', '1 490 ₽')),
         (('Scout', '$0'), ('Explorer', '$5'), ('Pioneer', '$9'), ('Navigator', '$19')))


def tier(key):
    return None if key in LOCAL else 'light' if key in LIGHT else 'heavy' if key in HEAVY else 'medium'


def many(n):
    """15 проверок, 21 проверка, 22 проверки"""
    a, b = n % 10, n % 100
    return f'{n:,}'.replace(',', ' ') + ' ' + ('проверка' if a == 1 and b != 11 else 'проверки' if 2 <= a <= 4 and not 12 <= b <= 14 else 'проверок')


def cell(n, i):
    return ('Без лимита', 'No limit')[i] if not n else f'{n:,}'.replace(',', (' ', ',')[i])


def trust(key, i):
    """Одна честная подпись у формы вместо «без регистрации» без цифр."""
    t = tier(key)
    if not t:
        return ('circle-check', ('Без дневного лимита', 'No daily limit')[i])
    n = N[t][0]
    return ('gauge', (f'{many(n)} в день бесплатно', f'{n} free checks a day')[i])


def values(key, i):
    t = tier(key)
    return [cell(n, i) for n in (N[t][:4] if t else (0,) * 4)]


def table_html(key, i, crumb, L, sm):
    t, ru = tier(key), i == 0
    p = PLANS[i]
    rows = [(('Цена в месяц', 'Price per month')[i], [x[1] for x in p]),
            (('Проверок в день', 'Checks per day')[i] if t else ('Расчеты на этой странице', 'Use of this page')[i], values(key, i)),
            (('Полный отчет в PDF', 'Full PDF report')[i], [('Нет', 'No')[i]] + [('Есть', 'Yes')[i]] * 3),
            (('Мониторов', 'Monitors')[i], ['10', '30', '75', '150']),
            (('Монитор проверяет раз в', 'Monitor checks every')[i], [(f'{m} мин', f'{m} min')[i] for m in (5, 3, 3, 1)]),
            (('Точек проверки', 'Check locations')[i], ['1', '1', '1', '12']),
            (('История мониторов', 'Monitor history')[i], [(f'{d} дней', f'{d} days')[i] for d in (14, 30, 60, 90)])]
    me = ('Ваш тариф', 'Your plan')[i]
    head = '<td></td>' + ''.join(f'<th scope="col" data-pl="{k}">{e(x[0])}' + (f'<span class="lpl__me a-{"free" if k == 0 else "paid"}">{e(me)}</span>' if k in (0, 3) else '') + '</th>' for k, x in enumerate(p))
    no, yes = ('Нет', 'No')[i], ('Есть', 'Yes')[i]
    td = lambda v: f'<span class="lpl__n">{e(v)}</span>' if v == no else f'<span class="lpl__y">{sm("check")}{e(v)}</span>' if v == yes else e(v)
    body = ''.join(f'<tr><th scope="row">{e(h)}</th>' + ''.join(f'<td data-pl="{k}">{td(v)}</td>' for k, v in enumerate(vs)) + '</tr>' for h, vs in rows)
    free, pay = (N[t][:2] if t else (0, 0))
    q = ('«', '»') if ru else ('“', '”')
    if t:
        lead = (f'Для своего сайта обычно хватает {free} проверок в день. Тариф нужен, когда сайтов много, отчет уходит клиенту или о сбое надо узнавать сразу.' if free != 1 else '') if ru else \
            f'{free} checks a day are usually enough for your own site. A plan helps when you look after many sites, send reports to clients or need to hear about downtime at once.'
    else:
        lead = 'Эта страница считает все в браузере и останется бесплатной без лимита. Тариф нужен для отчета в PDF и для мониторов ваших сайтов.' if ru else \
            'This page runs in your browser and stays free with no limit. A plan is for the PDF report and for monitoring your sites.'
    h = (f'Что бесплатно, а что на тарифах', 'What is free and what plans add')[i]
    reg, pr = L('/register'), L('/pricing')
    cta = (f'<div class="lpl__c a-guest"><a class="btn btn--primary" href="{reg}">{e(("Начать бесплатно", "Start for free")[i])}</a><p>{e(("После подтверждения почты включатся 14 дней «Штурмана». Карта не нужна, списаний не будет.", "Confirm your email and 14 days of Navigator start. No card, no charges.")[i])}</p></div>'
           f'<div class="lpl__c a-free"><a class="btn btn--primary" href="{pr}">{e(("Перейти на «Следопыт» за 299 ₽", "Move to Explorer for $5")[i])}</a><p>{e(("Самый недорогой тариф с отчетом в PDF. При оплате за год дешевле.", "The lowest-priced plan with PDF reports. Paying yearly costs less.")[i])}</p></div>'
           f'<div class="lpl__c a-paid"><a class="btn btn--ghost" href="{pr}">{e(("Посмотреть «Капитан»", "See Captain")[i])}</a><p>{e(("Для агентств: 750 мониторов и ваш логотип в отчетах.", "For agencies: 750 monitors and your logo on reports.")[i])}</p></div>')
    return f'''<section class="sec" id="plans" aria-labelledby="lpl-h"><div class="sec__head"><h2 id="lpl-h">{e(h)}</h2><p class="sec__p">{e(lead)}</p></div>
    <div class="lpl"><table><caption class="sr">{e(h)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>
    <div class="lpl__f">{cta}<a class="lpl__a" href="{pr}">{e(("Все тарифы и возможности", "All plans and features")[i])}{sm("arrow-right")}</a></div></section>
'''


def limit_html(key, i, crumb, L, sm, tag):
    """Экран исчерпанного лимита: что произошло, когда пройдет само и что можно сделать сейчас."""
    t = tier(key)
    if not t:
        return ''
    ru, n = i == 0, N[t]
    left = f'<span data-left data-h="{e(("ч", "h")[i])}" data-m="{e(("мин", "min")[i])}" data-t="{e((", через {t}", ", in {t}")[i])}"></span>'
    def top(c, k, h):
        a = cell(n[k], i)
        p = (f'Сделано {a} из {a} за сегодня, инструмент «{crumb}». Счетчик обнулится в 00:00 по Москве', f'{a} of {a} used today in “{crumb}”. The counter resets at midnight Moscow time (UTC+3)')[i]
        return f'<div class="{c}"><h2>{sm("gauge")}{e(h)}</h2><p class="lim9__p">{e(p)}{left}.</p><progress max="1" value="1" aria-label="{e(("Использовано за день", "Used today")[i])}"></progress></div>'
    def opt(ic, h, p, a='', c=''):
        return f'<li{f" class=\"{c}\"" if c else ""}>{sm(ic)}<div><h3>{e(h)}</h3><p>{e(p)}</p></div>{a}</li>'
    btn = lambda u, x, k='ghost': f'<a class="btn btn--{k}" href="{L(u)}">{e(x)}</a>'
    now, wait, auto = (('Продолжить сейчас', 'Continue now'), ('Подождать до завтра', 'Wait until tomorrow'), ('Не проверять вручную', 'Stop checking by hand'))
    nav = cell(n[3], i).lower() if not n[3] else (f'до {cell(n[3], i)} таких проверок в день', f'up to {cell(n[3], i)} of these checks a day')[i]
    nav = ('без дневного лимита на этот инструмент', 'no daily limit on this tool')[i] if not n[3] else nav
    guest = opt('zap', now[i], (f'14 дней «Штурмана» после регистрации: {nav}. Карта не нужна.', f'14 days of Navigator after sign-up: {nav}. No card needed.')[i], btn('/register', ('Начать бесплатно', 'Start for free')[i], 'primary'), 'a-guest')
    free = opt('zap', now[i], (f'«Следопыт» за 299 ₽ в месяц: {many(n[1])} в день вместо {n[0]} и полный отчет в PDF.', f'Explorer for $5 a month: {n[1]} checks a day instead of {n[0]}, plus the full PDF report.')[i], btn('/pricing', ('Выбрать «Следопыт»', 'Choose Explorer')[i], 'primary'), 'a-free')
    paid = opt('zap', now[i], (f'На «Капитане» {"лимита на этот инструмент нет" if not n[4] else many(n[4]) + " в день"}, 750 мониторов и ваш логотип в отчетах.', f'Captain has {"no limit on this tool" if not n[4] else cell(n[4], 1) + " checks a day"}, 750 monitors and your logo on reports.')[i], btn('/pricing', ('Посмотреть «Капитан»', 'See Captain')[i], 'primary'), 'a-paid')
    mon = opt('bell', auto[i], ('Монитор сам проверяет, открывается ли сайт, и пишет о сбое. Дневной лимит он не тратит, 10 мониторов бесплатно.', 'A monitor checks that the site is up and writes when it is not. It does not use the daily limit, and 10 monitors are free.')[i], btn('/monitoring', ('Как это работает', 'How it works')[i]))
    rest = opt('clock', wait[i], ('Другие инструменты работают: у каждого свой лимит. Готовые отчеты открываются по сохраненным ссылкам.', 'Other tools still work, each has its own limit. Finished reports open from the links you saved.')[i], btn('/tools', ('Все инструменты', 'All tools')[i]))
    if n[3]:
        heads = top('a-nopaid', 0, ('Бесплатные проверки на сегодня закончились', 'You have used today’s free checks')[i]) + top('a-paid', 3, ('Проверки на сегодня закончились', 'You have used today’s checks')[i])
        extra, cls = paid, ''
    else:
        heads = top('a-nopaid', 0, ('Бесплатные проверки на сегодня закончились', 'You have used today’s free checks')[i]) + f'<div class="a-paid"><h2>{sm("circle-check")}{e(("На «Штурмане» этот инструмент без лимита", "This tool has no limit on Navigator")[i])}</h2><p class="lim9__p">{e(("Проверяйте сколько нужно: такого экрана на вашем тарифе не бывает.", "Check as often as you need: this screen never appears on your plan.")[i])}</p></div>'
        extra, cls = '', ' lim9--free'
    note = ('Сейчас продукт в этом месте показывает одну строку с советом обновить тариф.', 'Today the product shows a single line here that suggests an upgrade.')[i]
    return f'''  <section class="sec v-lim lim9{cls}" aria-label="{e(("Лимит на сегодня", "Daily limit")[i])}"><div class="frame lim9__c" role="status">{heads}<p class="tag tag--new">{e(tag)}</p></div>
    <ul class="lim9__o">{guest}{free}{extra}{mon}{rest}</ul><p class="lim9__n">{e(note)}</p></section>
'''


def strip(key, i):
    """Предложение вошедшему на бесплатном тарифе: ближайший шаг, а не сразу «Штурман»."""
    t = tier(key)
    if t:
        a, b = N[t][:2]
        return ((f'Больше проверок и отчет в PDF за 299 ₽', 'More checks and a PDF report for $5')[i],
                (f'На «Следопыте» {many(b)} этим инструментом в день вместо {a}, 30 мониторов и проверка раз в 3 минуты.', f'Explorer gives {b} checks a day with this tool instead of {a}, 30 monitors and checks every 3 minutes.')[i])
    return (('Отчет в PDF и 30 мониторов за 299 ₽', 'PDF reports and 30 monitors for $5')[i],
            ('Сам расчет останется бесплатным. На «Следопыте» его можно выгрузить в PDF, а сайты проверять раз в 3 минуты.', 'The calculation stays free. Explorer lets you export it to PDF and checks your sites every 3 minutes.')[i])


def left(key, i):
    """Остаток на сегодня рядом с результатом: человек видит лимит заранее, а не когда уперся."""
    t = tier(key)
    if not t:
        return ''
    n = N[t][0]
    a = (f'Сегодня осталось {n - 1} из {n} бесплатных проверок', f'{n - 1} of {n} free checks left today')[i]
    return f'<p class="lim9l a-nopaid"><span>{e(a)}</span> <a href="#plans">{e(("Сколько на тарифах", "Compare plans")[i])}</a></p>'


def kept(key, i):
    """Экран ошибки: неудачная проверка лимит не тратит."""
    return ('Эта попытка не списана с дневного лимита.', 'This attempt does not count towards your daily limit.')[i] if tier(key) else ''
