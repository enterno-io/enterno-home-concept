#!/usr/bin/env python3
"""Статус-страницы, концепт: status.html (Enterno.io о себе) и status-client.html (типовая страница клиента).

Обе страницы собраны на одном шаблоне. Он повторяет то, что уже умеет публичная статус-страница
продукта (templates/_status-render.php):
- общий статус и время данных;
- компоненты с вложенностью, uptime за 30 дней и полосой по дням;
- точки проверки с задержкой;
- плановые работы;
- инциденты с хроникой обновлений;
- подписка на почту;
- подпись «Работает на Enterno.io».
Enterno.io здесь такой же клиент своего продукта.
Значения и события на макете условные; список точек проверки взят из живого списка агентов на 15.12.2026.
"""
import json
from datetime import date, timedelta
from html import escape
from pathlib import Path

D = Path(__file__).resolve().parent
SPRITE = json.loads((D / 'icons.json').read_text(encoding='utf-8'))
EXTRA = {
    'server': '<rect width="20" height="8" x="2" y="2" rx="2"/><rect width="20" height="8" x="2" y="14" rx="2"/><path d="M6 6h.01"/><path d="M6 18h.01"/>',
    'wrench': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    'arrow-left': '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
}
ICONS = ['activity', 'globe', 'clock', 'mail', 'send', 'code-2', 'credit-card', 'layout-dashboard', 'smartphone',
         'search', 'map-pin', 'chevron-down', 'calendar', 'server', 'wrench', 'arrow-left']

TODAY = date(2026, 12, 15)
DAYS = [TODAY - timedelta(days=29 - i) for i in range(30)]
# Тексты интерфейса по языкам. Подписи статусов — как в lang/ru.php и lang/en.php продукта (sp.st.*), без «е».
UI = {
    'ru': dict(
        st={'ok': 'Работает', 'deg': 'Работает с ухудшением', 'part': 'Частичный сбой', 'down': 'Сбой', 'none': 'Нет данных'},
        overall={'ok': 'Все системы работают', 'deg': 'Деградация', 'part': 'Частичные проблемы', 'down': 'Серьезный сбой'},
        mon=['янв', 'фев', 'мар', 'апр', 'мая', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек'],
        clean='без сбоев', bar_l='30 дней: {n} без сбоев', ago='30 дней назад', today='Сегодня', up_t='Uptime за 30 дней',
        regions='Точки проверки', sub_some='{a} из {b} работают', sub_all='все {b} работают', open='Идет сейчас',
        resolved='Решен', aff='Затронуто', no_inc='Без инцидентов', skip='К содержанию', nav='Страница статуса',
        hist_l='История', subscribe='Подписаться', as_of='Данные на {t}', comps='Компоненты',
        comps_note='Uptime за 30 дней. Наведите на день, чтобы увидеть, что было.', last7='Последние 7 дней',
        sub_h='Узнавать о сбоях первым', email='Электронная почта', ph='you@example.ru', lsw='Язык', lname={'ru': 'Русский', 'en': 'English'},
        font='fonts/inter-cyrillic.woff2'),
    'en': dict(
        st={'ok': 'Operational', 'deg': 'Degraded', 'part': 'Partial outage', 'down': 'Outage', 'none': 'No data'},
        overall={'ok': 'All systems operational', 'deg': 'Degraded', 'part': 'Partial outage', 'down': 'Major outage'},
        mon=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        clean='no incidents', bar_l='30 days: {n} without incidents', ago='30 days ago', today='Today', up_t='Uptime, last 30 days',
        regions='Check locations', sub_some='{a} of {b} operational', sub_all='all {b} operational', open='Ongoing',
        resolved='Resolved', aff='Affected', no_inc='No incidents', skip='Skip to content', nav='Status page',
        hist_l='History', subscribe='Subscribe', as_of='Data as of {t}', comps='Components',
        comps_note='Uptime for the last 30 days. Hover over a day to see what happened.', last7='Last 7 days',
        sub_h='Hear about outages first', email='Email', ph='you@example.com', lsw='Language', lname={'ru': 'Русский', 'en': 'English'},
        font='fonts/inter-latin.woff2'),
}
U = UI['ru']
RANK = {'ok': 0, 'none': 0, 'deg': 1, 'part': 2, 'down': 3}


def e(s):
    return escape(str(s), quote=True)


def ico(name, cls='ico'):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"></use></svg>'


def sprite():
    out = []
    for n in ICONS:
        body = EXTRA.get(n) or SPRITE[n]
        out.append(f'<symbol id="i-{n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                   f'stroke-linecap="round" stroke-linejoin="round">{body}</symbol>')
    return '<svg class="sprite-x" aria-hidden="true">' + ''.join(out) + '</svg>'


def dlabel(d):
    return f'{d.day} {U["mon"][d.month - 1]}' if U is UI['ru'] else f'{U["mon"][d.month - 1]} {d.day}'


def bar(events):
    """events: {индекс дня 0..29: (состояние, текст)}; остальные дни — без сбоев."""
    segs, bad = [], []
    for i, d in enumerate(DAYS):
        st, txt = events.get(i, ('ok', U['clean']))
        if st != 'ok':
            bad.append(f'{dlabel(d)}: {txt}')
        segs.append(f'<i class="seg seg--{st}" data-t="{e(dlabel(d) + ": " + txt)}"></i>')
    label = U['bar_l'].format(n=30 - len(bad)) + ('. ' + '; '.join(bad) if bad else '')
    return (f'<div class="bar" role="img" aria-label="{e(label)}">{"".join(segs)}</div>'
            f'<div class="bar__ax" aria-hidden="true"><span>{U["ago"]}</span><span>{U["today"]}</span></div>')


def comp(c, depth=0):
    """c: dict(name, st, up, desc?, ev?, kids?, regions?)."""
    kids = c.get('kids', [])
    st = c['st']
    head = (f'<span class="cdot cdot--{st}" aria-hidden="true"></span>'
            f'<span class="c__n">{e(c["name"])}</span>'
            + (f'<span class="c__up" title="{e(U['up_t'])}">{e(c["up"])}</span>' if c.get('up') else '')
            + f'<span class="c__st c__st--{st}">{e(U['st'][st])}</span>')
    body = ''
    if c.get('desc'):
        body += f'<p class="c__d">{e(c["desc"])}</p>'
    if 'ev' in c:
        body += bar(c['ev'])
    if c.get('regions'):
        body += f'<ul class="rg" aria-label="{e(U["regions"])}">' + ''.join(
            f'<li class="rg__i"><span class="cdot cdot--{r[2]}" aria-hidden="true"></span>'
            f'<span class="rg__n">{e(r[0])}<span class="sr">: {e(U['st'][r[2]].lower())}</span></span><span class="rg__ms">{e(r[1])}</span></li>'
            for r in c['regions']) + '</ul>'
    if not kids:
        return f'<li class="c c--d{depth}"><div class="c__row">{head}</div>{body}</li>'
    worst = max((k['st'] for k in kids), key=lambda s: RANK[s])
    okn = sum(k['st'] == 'ok' for k in kids)
    is_open = ' open' if RANK[worst] > 0 or c.get('open') else ''
    sub = '' if len(kids) == 1 else (U['sub_some'].format(a=okn, b=len(kids)) if okn < len(kids) else U['sub_all'].format(b=len(kids)))
    return (f'<li class="c c--grp"><details class="g"{is_open}><summary class="c__row g__s">'
            f'<span class="cdot cdot--{st}" aria-hidden="true"></span>'
            f'<span class="c__n">{ico(c["icon"], "ico ico--sm g__i")}{e(c["name"])}</span>'
            + (f'<span class="g__sub">{e(sub)}</span>' if sub else '') +
            f'<span class="c__st c__st--{st}">{e(U['st'][st])}</span>{ico("chevron-down", "ico ico--sm g__chev")}</summary>'
            f'{body}<ul class="g__kids">{"".join(comp(k, depth + 1) for k in kids)}</ul></details></li>')


def incident(i):
    ups = ''.join(
        f'<li class="tl__i"><span class="tl__b tl__b--{u[0]}">{e(u[1])}</span>'
        f'<time class="tl__t">{e(u[2])}</time><p>{e(u[3])}</p></li>' for u in i['ups'])
    return (f'<article class="inc inc--{i["state"]}"><header class="inc__h">'
            f'<span class="inc__s inc__s--{i["state"]}">{e(U["open"] if i["state"] == "open" else U["resolved"])}</span>'
            f'<span class="inc__sev">{e(i["sev_l"])}</span>'
            f'<h3>{e(i["title"])}</h3><span class="inc__d">{e(i["when"])}</span></header>'
            f'<p class="inc__aff">{e(U["aff"])}: {e(i["aff"])}</p><ol class="tl">{ups}</ol></article>')


def history(days):
    """days: {date: html-описание}; остальные дни — «Без инцидентов»."""
    out = []
    for k in range(7):
        d = TODAY - timedelta(days=k)
        v = days.get(d)
        out.append(f'<li class="hist__i"><time class="hist__d">{e(dlabel(d))}</time>'
                   + (f'<a class="hist__a" href="#{v[0]}">{e(v[1])}</a>' if v else f'<span class="hist__n">{e(U["no_inc"])}</span>')
                   + '</li>')
    return '<ol class="hist">' + ''.join(out) + '</ol>'


def page(cfg, lang):
    global U
    U = UI[lang]
    lsw = (f'<div class="lsw" role="group" aria-label="{e(U["lsw"])}">'
           + ''.join(f'<a class="lsw__a" href="{e(cfg["files"][l])}" hreflang="{l}" lang="{l}"'
                     + (' aria-current="page"' if l == lang else '') + f'>{l.upper()}<span class="sr">, {U["lname"][l]}</span></a>' for l in ('ru', 'en'))
           + '</div>')
    comps = ''.join(comp(c) for c in cfg['comps'])
    worst = max((c['st'] for c in cfg['comps']), key=lambda s: RANK[s])
    maint = ''.join(
        f'<div class="mt mt--{m["mod"]}">{ico("wrench", "ico mt__i")}<div><h3>{e(m["title"])}</h3>'
        f'<p class="mt__t">{ico("calendar", "ico ico--sm")}{e(m["when"])}</p><p>{e(m["desc"])}</p></div></div>'
        for m in cfg['maint'])
    live = ''.join(f'<div id="{i["id"]}">{incident(i)}</div>' for i in cfg['incs'] if i['state'] == 'open')
    past = ''.join(f'<div id="{i["id"]}">{incident(i)}</div>' for i in cfg['incs'] if i['state'] != 'open')
    live_sec = f'<section class="sec" aria-labelledby="ai-h"><h2 id="ai-h">{e(U["open"])}</h2>{live}</section>' if live else ''
    past_div = f'<div class="past">{past}</div>' if past else ''
    maint_sec = f'<section class="sec" aria-labelledby="mt-h"><h2 id="mt-h">{e(cfg["maint_h"])}</h2>{maint}</section>' if maint else ''
    brand_in = f'{cfg["logo"]}<span class="brand__n">{e(cfg["brand"])}</span><span class="brand__sub">{e(cfg["brand_sub"])}</span>'
    brand = f'<a class="brand" href="{e(cfg["home"])}">{brand_in}</a>' if cfg.get('home') else f'<span class="brand">{brand_in}</span>'
    return f'''<!DOCTYPE html>
<html lang="{lang}" class="sp {cfg['cls']}" data-theme="{cfg['theme']}" data-accent="{cfg['accent']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(cfg['title'])}</title>
<meta name="description" content="{e(cfg['meta'])}">
<meta name="robots" content="noindex">
<link rel="alternate" hreflang="ru" href="{e(cfg['files']['ru'])}">
<link rel="alternate" hreflang="en" href="{e(cfg['files']['en'])}">
<link rel="preload" href="{U['font']}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="status.css">
<script src="status.js" defer></script>
</head>
<body>
{sprite()}
<a class="skip" href="#main">{e(U['skip'])}</a>
<div class="proto" role="note"><span class="proto__l">{e(cfg['proto'])}</span>{cfg['proto_links']}</div>
{cfg.get('panel', '')}
<header class="top">
  <div class="top__in">
    {brand}
    <nav class="top__nav" aria-label="{e(U['nav'])}">
      {lsw}
      <a class="top__a" href="#history">{e(U['hist_l'])}</a>
      <a class="btn btn--s" href="#subscribe">{ico('mail', 'ico ico--sm')}<span class="btn__l">{e(U['subscribe'])}</span></a>
    </nav>
  </div>
</header>
<main id="main" class="wrap" tabindex="-1">
  <section class="ov ov--{worst}" aria-labelledby="ov-h">
    <span class="ov__pulse" aria-hidden="true"><span class="cdot cdot--{worst}"></span></span>
    <div class="ov__tx">
      <h1 id="ov-h">{e(U['overall'][worst])}</h1>
      <p class="ov__sub">{e(cfg['ov_sub'])}</p>
    </div>
    <p class="ov__fresh">{ico('clock', 'ico ico--sm')}<span>{e(U['as_of'].format(t=cfg['as_of']))}</span></p>
  </section>
  {cfg.get('lead', '')}
  {maint_sec}
  {live_sec}
  <section class="sec" aria-labelledby="cm-h">
    <div class="sec__h"><h2 id="cm-h">{e(U['comps'])}</h2><p class="sec__note">{e(U['comps_note'])}</p></div>
    <ul class="cl">{comps}</ul>
  </section>
  {cfg.get('extra', '')}
  <section class="sec" id="history" aria-labelledby="hi-h">
    <h2 id="hi-h">{e(U['last7'])}</h2>
    {history(cfg['hist'])}
    {past_div}
  </section>
  <section class="sub" id="subscribe" aria-labelledby="sb-h">
    <div class="sub__tx"><h2 id="sb-h">{e(U['sub_h'])}</h2><p>{e(cfg['sub_p'])}</p></div>
    <form class="sub__f" novalidate data-sub>
      <label class="sr" for="sb-email">{e(U['email'])}</label>
      <input id="sb-email" type="email" name="email" placeholder="{U['ph']}" autocomplete="email" required maxlength="255" aria-describedby="sb-msg">
      <button class="btn btn--p" type="submit">{e(U['subscribe'])}</button>
      <p class="sub__msg" id="sb-msg" role="status" aria-live="polite"></p>
    </form>
    {cfg.get('sub_more', '')}
  </section>
</main>
<footer class="ft"><div class="ft__in">{cfg['foot']}</div></footer>
<div class="tip" id="tip" role="tooltip" hidden></div>
</body>
</html>
'''


EN_LOGO = ('<svg class="brand__m" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#14171f"/>'
           '<path d="M9 10h14M9 16h10M9 22h14" stroke="#59a8ff" stroke-width="3" stroke-linecap="round"/></svg>')
logo_file = D / 'logo.svg'
if logo_file.exists():
    EN_LOGO = '<img class="brand__m" src="logo.svg" alt="" width="32" height="32">'

REG_EN = [('Москва', '38 мс', 'ok'), ('Франкфурт', '71 мс', 'ok'), ('Нью-Йорк', '142 мс', 'ok'), ('Дубай', '118 мс', 'ok'),
          ('Сингапур', '203 мс', 'ok'), ('Токио', '236 мс', 'ok'), ('Сидней', '298 мс', 'ok'), ('Сан-Паулу', '254 мс', 'ok')]
I_TG = (24, ('deg', 'оповещения в Telegram приходили с задержкой до 4 минут, 37 минут'))

ENTERNO = dict(
    cls='sp--enterno', theme='dark', accent='blue', files={'ru': 'status.html', 'en': 'status-en.html'},
    title='Статус Enterno.io: сайт, проверки, мониторинг, оповещения и API',
    meta='Работают ли сайт Enterno.io, инструменты проверки, мониторинг, оповещения, API и статус-страницы клиентов. Данные обновляются каждую минуту.',
    proto='Макет статус-страницы Enterno.io, предложение. Сейчас Enterno.io свои компоненты не мониторит, а статус-страницы работают на том же сервере, что и сайт. Uptime, задержки, события, показатели вверху и блок «Как будем следить за собой» условные. Точки проверки — живой список агентов на 15.12.2026.',
    proto_links='<a href="index.html">Главная (концепт)</a><a href="status-client.html">Типовая страница клиента</a>',
    home='index.html', logo=EN_LOGO, brand='Enterno.io', brand_sub='Статус сервисов',
    ov_sub='Сайт, проверки, мониторинг, оповещения и API работают в обычном режиме.',
    as_of='15.12.2026, 17:30 МСК. Обновляется каждую минуту',
    lead='''<ul class="kpi" aria-label="Коротко о последних 30 днях">
    <li><b>99,98%</b><span>доступность сайта за 30 дней</span></li>
    <li><b>8 с</b><span>медиана от подтвержденного сбоя до сообщения в Telegram</span></li>
    <li><b>8 точек</b><span>собственной сети в 8 странах проверяют Enterno.io снаружи</span></li>
  </ul>''',
    maint_h='Плановые работы',
    maint=[dict(mod='upcoming', title='Обновление базы данных',
                when='20 декабря, 03:00–03:30 МСК',
                desc='Мониторинг и оповещения продолжат работать. Личный кабинет и история проверок могут открываться медленнее до 10 минут.')],
    comps=[
        dict(name='Сайт и личный кабинет', icon='layout-dashboard', st='ok', open=True, kids=[
            dict(name='Сайт enterno.io', st='ok', up='99,98%', ev={11: ('deg', 'страницы открывались дольше 3 секунд, 12 минут')}),
            dict(name='Вход, регистрация и личный кабинет', st='ok', up='99,99%', ev={}),
        ]),
        dict(name='Инструменты проверки', icon='search', st='ok', kids=[
            dict(name='Проверка сайта целиком', st='ok', up='99,97%', ev={}),
            dict(name='SSL, DNS и заголовки', st='ok', up='99,99%', ev={}),
            dict(name='Скорость и Core Web Vitals', st='ok', up='99,91%', ev={17: ('deg', 'замер скорости шел дольше обычного, 40 минут')}),
            dict(name='AI-разбор и ТЗ (YandexGPT)', st='ok', up='99,84%', desc='Если YandexGPT не отвечает, проверка работает, а разбор появится позже.',
                 ev={6: ('part', 'AI-разбор был недоступен 28 минут: не отвечал YandexGPT')}),
        ]),
        dict(name='Мониторинг 24/7', icon='activity', st='ok', open=True, kids=[
            dict(name='Проверки по расписанию', st='ok', up='99,99%', desc='Запуск проверок мониторов вовремя, без пропусков.', ev={}),
            dict(name='Точки проверки', st='ok', up='99,95%', desc='Сбой одной точки не останавливает мониторинг: проверку берут остальные.',
                 ev={20: ('part', 'точка Сидней не отвечала 51 минуту, проверки шли из остальных')}, regions=REG_EN),
            dict(name='Heartbeat: контроль крон-задач', st='ok', up='99,99%', ev={}),
            dict(name='Сроки SSL и доменов', st='ok', up='100%', ev={}),
        ]),
        dict(name='Оповещения', icon='send', st='ok', kids=[
            dict(name='Telegram', st='ok', up='99,93%', ev={I_TG[0]: I_TG[1]}),
            dict(name='Почта', st='ok', up='99,99%', ev={}),
            dict(name='Битрикс24', st='ok', up='99,98%', ev={}),
            dict(name='Slack, Discord, Microsoft Teams', st='ok', up='99,99%', ev={}),
            dict(name='Вебхуки с HMAC-подписью', st='ok', up='99,99%', ev={}),
        ]),
        dict(name='API и интеграции', icon='code-2', st='ok', kids=[
            dict(name='REST API', st='ok', up='99,98%', ev={}),
            dict(name='MCP-сервер для AI-ассистентов', st='ok', up='99,96%', ev={}),
        ]),
        dict(name='Статус-страницы клиентов', icon='globe', st='ok', kids=[
            dict(name='Страницы на enterno.io/status', st='ok', up='100%', ev={}),
            dict(name='Страницы на своих доменах', st='ok', up='99,99%', ev={}),
            dict(name='Письма подписчикам', st='ok', up='99,99%', ev={}),
        ]),
        dict(name='Оплата', icon='credit-card', st='ok', kids=[
            dict(name='Оплата тарифов', st='ok', up='99,99%', ev={}),
        ]),
    ],
    incs=[dict(id='inc-1211', state='resolved', sev_l='Низкая важность',
               title='Оповещения в Telegram приходили с задержкой',
               when='11 декабря, 14:06–14:43 МСК', aff='оповещения в Telegram. Почта, Битрикс24 и вебхуки работали без задержек',
               ups=[('resolved', 'Решен', '11 дек, 14:43', 'Очередь разобрана, сообщения снова уходят за секунды. Задержанных оповещений не потеряли.'),
                    ('monitoring', 'Наблюдаем', '11 дек, 14:31', 'Включили резервную отправку. Задержка снижается.'),
                    ('identified', 'Нашли причину', '11 дек, 14:18', 'Telegram ограничил скорость отправки для нашего бота. Сообщения стоят в очереди и уходят с задержкой до 4 минут.'),
                    ('investigating', 'Разбираемся', '11 дек, 14:06', 'Оповещения в Telegram приходят с задержкой. Почта и вебхуки работают.')])],
    hist={date(2026, 12, 11): ('inc-1211', 'Оповещения в Telegram приходили с задержкой')},
    extra='''<section class="sec" aria-labelledby="hw-h">
    <h2 id="hw-h">Как будем следить за собой</h2>
    <ul class="how">
      <li>{i1}<h3>Снаружи, а не изнутри</h3><p>Enterno.io будут проверять те же точки, что и сайты клиентов, с тем же правилом: сбой — после 3 неудачных проверок подряд.</p></li>
      <li>{i2}<h3>Отдельно от основного сайта</h3><p>Страницу статуса нужно вынести на отдельную площадку, чтобы она открывалась, даже когда enterno.io недоступен.</p></li>
      <li>{i3}<h3>Пишем, пока чиним</h3><p>Предлагаемое правило: первое сообщение об инциденте — в течение 10 минут, дальше обновления каждые 30 минут до решения.</p></li>
    </ul>
  </section>'''.format(i1=ico('map-pin', 'ico how__i'), i2=ico('server', 'ico how__i'), i3=ico('clock', 'ico how__i')),
    sub_p='Пришлем письмо, когда начнется сбой или плановые работы, и когда все снова заработает. Только о статусе, без рассылок.',
    sub_more=f'<p class="sub__alt">Новости и разборы — в Telegram-канале <a href="https://t.me/enterno_io">@enterno_io</a>.</p>',
    foot=f'<a class="ft__back" href="index.html">{ico("arrow-left", "ico ico--sm")}На главную Enterno.io</a>'
         '<span>Страница собрана на статус-страницах Enterno.io — тех же, что получают клиенты.</span>'
         '<a href="status-client.html">Как выглядит страница клиента</a>',
)

REG_CL = [('Москва', '42 мс', 'ok'), ('Франкфурт', '68 мс', 'ok'), ('Дубай', '121 мс', 'ok')]
CLIENT_LOGO = '<span class="brand__m brand__m--cl" aria-hidden="true">П</span>'
PANEL = f'''<section class="cp" aria-label="Панель концепта: что клиент настраивает сам">
  <div class="cp__in">
    <p class="cp__h">Что клиент настраивает сам</p>
    <div class="cp__ctl">
      <fieldset class="cp__g"><legend>Тема</legend>
        <button type="button" class="cp__b" data-set-theme="light" aria-pressed="true">Светлая</button>
        <button type="button" class="cp__b" data-set-theme="dark" aria-pressed="false">Темная</button>
      </fieldset>
      <fieldset class="cp__g"><legend>Цвет</legend>
        <button type="button" class="cp__b cp__sw cp__sw--blue" data-set-accent="blue" aria-pressed="true"><span class="sr">Синий</span></button>
        <button type="button" class="cp__b cp__sw cp__sw--emerald" data-set-accent="emerald" aria-pressed="false"><span class="sr">Изумрудный</span></button>
        <button type="button" class="cp__b cp__sw cp__sw--pink" data-set-accent="pink" aria-pressed="false"><span class="sr">Розовый</span></button>
      </fieldset>
    </div>
    <ul class="cp__list">
      <li>Логотип, название и описание</li><li>Свой адрес status.example.ru — на тарифе «Капитан»</li><li>Какие мониторы показать и как сгруппировать</li>
      <li>Показывать ли время ответа и точки проверки</li><li>Свой CSS</li><li>Подпись «Работает на Enterno.io» убирается на платных тарифах</li>
    </ul>
  </div>
</section>'''

CLIENT = dict(
    cls='sp--client', theme='light', accent='blue', files={'ru': 'status-client.html', 'en': 'status-client-en.html'},
    title='Статус сервисов «Пример»',
    meta='Работают ли сайт, оплата, доставка и приложение «Пример». Данные мониторинга Enterno.io.',
    proto='Макет типовой статус-страницы клиента на Enterno.io. Компания «Пример» и события выдуманы. Основа — блоки, которые уже есть в продукте. Новое, это предложение: группы сворачиваются со счетчиком «N из M работают», у инцидента есть строка «Затронуто», история по дням за неделю, в подсказке дня описание события, частичный сбой отдельным цветом.',
    proto_links='<a href="status.html">Статус Enterno.io</a><a href="index.html">Главная (концепт)</a>',
    panel=PANEL,
    home='', logo=CLIENT_LOGO, brand='Пример', brand_sub='Статус сервисов',
    ov_sub='Оплата картой проходит с задержкой. Остальное работает, заказы принимаем.',
    as_of='15.12.2026, 17:30 МСК',
    maint_h='Плановые работы',
    maint=[dict(mod='upcoming', title='Обновление каталога',
                when='Каждый вторник, 04:00–04:20 МСК',
                desc='Каталог и поиск могут показывать старые цены до 20 минут. Оформлять заказы можно.')],
    comps=[
        dict(name='Сайт shop.example.ru', icon='globe', st='part', kids=[
            dict(name='Главная и каталог', st='ok', up='99,97%', ev={}),
            dict(name='Поиск', st='ok', up='99,95%', ev={22: ('deg', 'поиск отвечал медленно, 25 минут')}),
            dict(name='Корзина и оформление заказа', st='ok', up='99,99%', ev={}),
            dict(name='Оплата картой', st='part', up='99,62%', desc='Платежи проходят, но часть из них подтверждается до 5 минут.',
                 ev={29: ('part', 'платежи подтверждаются с задержкой, идет сейчас'), 9: ('down', 'оплата не работала 18 минут')},
                 regions=REG_CL),
            dict(name='Личный кабинет', st='ok', up='99,98%', ev={}),
        ]),
        dict(name='Мобильное приложение', icon='smartphone', st='ok', kids=[
            dict(name='API приложения', st='ok', up='99,96%', ev={}),
        ]),
        dict(name='Доставка', icon='map-pin', st='ok', kids=[
            dict(name='Расчет стоимости и сроков', st='ok', up='99,90%', ev={15: ('deg', 'служба доставки отвечала медленно, 1 час 10 минут')}),
            dict(name='Отслеживание заказа', st='ok', up='99,94%', ev={3: ('none', 'нет данных: монитор был на паузе')}),
        ]),
    ],
    incs=[dict(id='inc-1512', state='open', sev_l='Средняя важность',
               title='Оплата картой подтверждается с задержкой',
               when='15 декабря, с 16:52 МСК', aff='оплата картой на сайте и в приложении',
               ups=[('identified', 'Нашли причину', '15 дек, 17:14', 'Банк-эквайер медленно отвечает на запросы. Платежи проходят, подтверждение приходит до 5 минут. Повторно оплачивать не нужно.'),
                    ('investigating', 'Разбираемся', '15 дек, 16:58', 'Часть платежей картой подтверждается дольше обычного. Заказы сохраняются.')])],
    hist={date(2026, 12, 15): ('inc-1512', 'Оплата картой подтверждается с задержкой')},
    sub_p='Напишем на почту, когда что-то перестанет работать и когда все починим.',
    foot='<span>Работает на <a href="index.html">Enterno.io</a></span><a class="ft__cta" href="index.html">Сделать такую страницу бесплатно</a>',
)

# ── Английские версии ─────────────────────────────────────────────────────
REG_EN_EN = [('Moscow', '38 ms', 'ok'), ('Frankfurt', '71 ms', 'ok'), ('New York', '142 ms', 'ok'), ('Dubai', '118 ms', 'ok'),
             ('Singapore', '203 ms', 'ok'), ('Tokyo', '236 ms', 'ok'), ('Sydney', '298 ms', 'ok'), ('Sao Paulo', '254 ms', 'ok')]

ENTERNO_EN = dict(
    ENTERNO, files=ENTERNO['files'],
    title='Enterno.io status: website, checks, monitoring, alerts and API',
    meta='Whether the Enterno.io website, check tools, monitoring, alerts, API and customer status pages are working. Updated every minute.',
    proto='Enterno.io status page mockup, a proposal. Today Enterno.io does not monitor its own components, and status pages run on the same server as the website. Uptime, latency, events, the figures at the top and the "How we will monitor ourselves" block are illustrative. Check locations are the live agent list as of Dec 15, 2026.',
    proto_links='<a href="en.html">Homepage (concept)</a><a href="status-client-en.html">Typical customer page</a>',
    home='en.html', brand_sub='Service status',
    ov_sub='Website, checks, monitoring, alerts and API are working normally.',
    as_of='Dec 15, 2026, 17:30 MSK (UTC+3). Updated every minute',
    lead='''<ul class="kpi" aria-label="The last 30 days at a glance">
    <li><b>99.98%</b><span>website availability over 30 days</span></li>
    <li><b>8 s</b><span>median from a confirmed outage to the Telegram message</span></li>
    <li><b>8 locations</b><span>of our own network in 8 countries check Enterno.io from outside</span></li>
  </ul>''',
    maint_h='Scheduled maintenance',
    maint=[dict(mod='upcoming', title='Database upgrade', when='Dec 20, 03:00–03:30 MSK (UTC+3)',
                desc='Monitoring and alerts keep working. The dashboard and check history may load slower for up to 10 minutes.')],
    comps=[
        dict(name='Website and dashboard', icon='layout-dashboard', st='ok', open=True, kids=[
            dict(name='enterno.io website', st='ok', up='99.98%', ev={11: ('deg', 'pages took over 3 seconds to load, 12 minutes')}),
            dict(name='Sign-in, sign-up and dashboard', st='ok', up='99.99%', ev={}),
        ]),
        dict(name='Check tools', icon='search', st='ok', kids=[
            dict(name='Full website check', st='ok', up='99.97%', ev={}),
            dict(name='SSL, DNS and headers', st='ok', up='99.99%', ev={}),
            dict(name='Speed and Core Web Vitals', st='ok', up='99.91%', ev={17: ('deg', 'speed tests ran slower than usual, 40 minutes')}),
            dict(name='AI analysis and fix spec', st='ok', up='99.84%', desc='If the AI model does not respond, the check still runs and the analysis arrives later.',
                 ev={6: ('part', 'AI analysis unavailable for 28 minutes: the model did not respond')}),
        ]),
        dict(name='24/7 monitoring', icon='activity', st='ok', open=True, kids=[
            dict(name='Scheduled checks', st='ok', up='99.99%', desc='Monitor checks start on time, none skipped.', ev={}),
            dict(name='Check locations', st='ok', up='99.95%', desc='If one location fails, monitoring goes on: the others take over its checks.',
                 ev={20: ('part', 'the Sydney location did not respond for 51 minutes, checks ran from the others')}, regions=REG_EN_EN),
            dict(name='Heartbeat: cron job monitoring', st='ok', up='99.99%', ev={}),
            dict(name='SSL and domain expiry', st='ok', up='100%', ev={}),
        ]),
        dict(name='Alerts', icon='send', st='ok', kids=[
            dict(name='Telegram', st='ok', up='99.93%', ev={24: ('deg', 'Telegram alerts were delayed by up to 4 minutes, 37 minutes')}),
            dict(name='Email', st='ok', up='99.99%', ev={}),
            dict(name='Bitrix24', st='ok', up='99.98%', ev={}),
            dict(name='Slack, Discord, Microsoft Teams', st='ok', up='99.99%', ev={}),
            dict(name='HMAC-signed webhooks', st='ok', up='99.99%', ev={}),
        ]),
        dict(name='API and integrations', icon='code-2', st='ok', kids=[
            dict(name='REST API', st='ok', up='99.98%', ev={}),
            dict(name='MCP server for AI assistants', st='ok', up='99.96%', ev={}),
        ]),
        dict(name='Customer status pages', icon='globe', st='ok', kids=[
            dict(name='Pages on enterno.io/status', st='ok', up='100%', ev={}),
            dict(name='Pages on custom domains', st='ok', up='99.99%', ev={}),
            dict(name='Subscriber emails', st='ok', up='99.99%', ev={}),
        ]),
        dict(name='Billing', icon='credit-card', st='ok', kids=[
            dict(name='Plan payments', st='ok', up='99.99%', ev={}),
        ]),
    ],
    incs=[dict(id='inc-1211', state='resolved', sev_l='Low severity',
               title='Telegram alerts were delayed',
               when='Dec 11, 14:06–14:43 MSK (UTC+3)', aff='Telegram alerts. Email, Bitrix24 and webhooks were not delayed',
               ups=[('resolved', 'Resolved', 'Dec 11, 14:43', 'The queue is cleared and messages go out within seconds again. No delayed alerts were lost.'),
                    ('monitoring', 'Monitoring', 'Dec 11, 14:31', 'Backup delivery is on. The delay is going down.'),
                    ('identified', 'Identified', 'Dec 11, 14:18', 'Telegram rate-limited our bot. Messages wait in the queue and go out up to 4 minutes late.'),
                    ('investigating', 'Investigating', 'Dec 11, 14:06', 'Telegram alerts are arriving late. Email and webhooks are working.')])],
    hist={date(2026, 12, 11): ('inc-1211', 'Telegram alerts were delayed')},
    extra='''<section class="sec" aria-labelledby="hw-h">
    <h2 id="hw-h">How we will monitor ourselves</h2>
    <ul class="how">
      <li>{i1}<h3>From outside, not inside</h3><p>Enterno.io will be checked from the same locations as customer websites, with the same rule: an outage counts after 3 failed checks in a row.</p></li>
      <li>{i2}<h3>Apart from the main website</h3><p>The status page should move to separate hosting so it opens even when enterno.io is down.</p></li>
      <li>{i3}<h3>We write while we fix</h3><p>Proposed rule: the first incident update within 10 minutes, then an update every 30 minutes until it is resolved.</p></li>
    </ul>
  </section>'''.format(i1=ico('map-pin', 'ico how__i'), i2=ico('server', 'ico how__i'), i3=ico('clock', 'ico how__i')),
    sub_p='We will email you when an outage or maintenance starts, and when everything works again. Status only, no newsletters.',
    sub_more='<p class="sub__alt">News and outage breakdowns: Telegram channel <a href="https://t.me/enterno_io">@enterno_io</a> (in Russian).</p>',
    foot=f'<a class="ft__back" href="en.html">{ico("arrow-left", "ico ico--sm")}Enterno.io homepage</a>'
         '<span>This page is built on Enterno.io status pages, the same ones customers get.</span>'
         '<a href="status-client-en.html">See a customer page</a>',
)

REG_CL_EN = [('Moscow', '42 ms', 'ok'), ('Frankfurt', '68 ms', 'ok'), ('Dubai', '121 ms', 'ok')]
PANEL_EN = (PANEL
    .replace('aria-label="Панель концепта: что клиент настраивает сам"', 'aria-label="Concept panel: what the customer sets up"')
    .replace('>Что клиент настраивает сам<', '>What the customer sets up<')
    .replace('<legend>Тема</legend>', '<legend>Theme</legend>').replace('>Светлая<', '>Light<').replace('>Темная<', '>Dark<')
    .replace('<legend>Цвет</legend>', '<legend>Color</legend>').replace('>Синий<', '>Blue<')
    .replace('>Изумрудный<', '>Emerald<').replace('>Розовый<', '>Pink<'))
PANEL_EN = PANEL_EN[:PANEL_EN.index('<ul class="cp__list">')] + '''<ul class="cp__list">
      <li>Logo, name and description</li><li>Custom domain status.example.com, on the Captain plan</li><li>Which monitors to show and how to group them</li>
      <li>Whether to show response time and check locations</li><li>Custom CSS</li><li>The "Powered by Enterno.io" line can be removed on paid plans</li>
    </ul>
  </div>
</section>'''

CLIENT_EN = dict(
    CLIENT,
    title='Example service status',
    meta='Whether the Example website, payments, delivery and app are working. Monitoring data by Enterno.io.',
    proto='Mockup of a typical customer status page on Enterno.io. The Example company and its events are made up. It is built from blocks the product already has. New, as a proposal: collapsible groups with an "N of M operational" counter, an "Affected" line on incidents, a day-by-day week history, event details in the day tooltip, and a separate color for partial outages.',
    proto_links='<a href="status-en.html">Enterno.io status</a><a href="en.html">Homepage (concept)</a>',
    panel=PANEL_EN, logo='<span class="brand__m brand__m--cl" aria-hidden="true">E</span>', brand='Example', brand_sub='Service status',
    ov_sub='Card payments are confirmed with a delay. Everything else works, orders are being accepted.',
    as_of='Dec 15, 2026, 17:30 MSK (UTC+3)',
    maint_h='Scheduled maintenance',
    maint=[dict(mod='upcoming', title='Catalog update', when='Every Tuesday, 04:00–04:20 MSK (UTC+3)',
                desc='Catalog and search may show old prices for up to 20 minutes. Orders can still be placed.')],
    comps=[
        dict(name='shop.example.com website', icon='globe', st='part', kids=[
            dict(name='Home page and catalog', st='ok', up='99.97%', ev={}),
            dict(name='Search', st='ok', up='99.95%', ev={22: ('deg', 'search was slow, 25 minutes')}),
            dict(name='Cart and checkout', st='ok', up='99.99%', ev={}),
            dict(name='Card payments', st='part', up='99.62%', desc='Payments go through, but some take up to 5 minutes to confirm.',
                 ev={29: ('part', 'payments are confirmed with a delay, ongoing'), 9: ('down', 'payments were down for 18 minutes')},
                 regions=REG_CL_EN),
            dict(name='Customer account', st='ok', up='99.98%', ev={}),
        ]),
        dict(name='Mobile app', icon='smartphone', st='ok', kids=[
            dict(name='App API', st='ok', up='99.96%', ev={}),
        ]),
        dict(name='Delivery', icon='map-pin', st='ok', kids=[
            dict(name='Delivery cost and time', st='ok', up='99.90%', ev={15: ('deg', 'the delivery service responded slowly, 1 hour 10 minutes')}),
            dict(name='Order tracking', st='ok', up='99.94%', ev={3: ('none', 'no data: the monitor was paused')}),
        ]),
    ],
    incs=[dict(id='inc-1512', state='open', sev_l='Medium severity',
               title='Card payments are confirmed with a delay',
               when='Dec 15, since 16:52 MSK (UTC+3)', aff='card payments on the website and in the app',
               ups=[('identified', 'Identified', 'Dec 15, 17:14', 'The acquiring bank is responding slowly. Payments go through and are confirmed within 5 minutes. There is no need to pay again.'),
                    ('investigating', 'Investigating', 'Dec 15, 16:58', 'Some card payments take longer than usual to confirm. Orders are saved.')])],
    hist={date(2026, 12, 15): ('inc-1512', 'Card payments are confirmed with a delay')},
    sub_p='We will email you when something stops working and when it is fixed.',
    foot='<span>Powered by <a href="en.html">Enterno.io</a></span><a class="ft__cta" href="en.html">Create a page like this for free</a>',
)

if __name__ == '__main__':
    import re
    for cfg, lang in ((ENTERNO, 'ru'), (CLIENT, 'ru'), (ENTERNO_EN, 'en'), (CLIENT_EN, 'en')):
        name = cfg['files'][lang]
        out = page(cfg, lang)
        assert 'ё' not in out and 'Ё' not in out, name
        if lang == 'ru':
            assert 'ChatGPT' not in out, name
        else:
            body = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', out, flags=re.S)
            cyr = re.findall(r'[А-Яа-я]+', re.sub(r'<[^>]+>', ' ', body))
            assert set(cyr) <= {'Русский'}, (name, cyr[:10])  # название языка у ссылки lang="ru"
        (D / name).write_text(out, encoding='utf-8')
        print(name, len(out))
