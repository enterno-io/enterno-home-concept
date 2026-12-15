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
MON = ['янв', 'фев', 'мар', 'апр', 'мая', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек']
ST = {  # подписи статусов — как в lang/ru.php продукта (sp.st.*), без «е»
    'ok': 'Работает', 'deg': 'Работает с ухудшением', 'part': 'Частичный сбой', 'down': 'Сбой', 'none': 'Нет данных',
}
OVERALL = {'ok': 'Все системы работают', 'deg': 'Деградация', 'part': 'Частичные проблемы',
           'down': 'Серьезный сбой'}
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
    return f'{d.day} {MON[d.month - 1]}'


def bar(events):
    """events: {индекс дня 0..29: (состояние, текст)}; остальные дни — без сбоев."""
    segs, bad = [], []
    for i, d in enumerate(DAYS):
        st, txt = events.get(i, ('ok', 'без сбоев'))
        if st != 'ok':
            bad.append(f'{dlabel(d)}: {txt}')
        segs.append(f'<i class="seg seg--{st}" data-t="{e(dlabel(d) + ": " + txt)}"></i>')
    label = f'30 дней: {30 - len(bad)} без сбоев' + ('. ' + '; '.join(bad) if bad else '')
    return (f'<div class="bar" role="img" aria-label="{e(label)}">{"".join(segs)}</div>'
            '<div class="bar__ax" aria-hidden="true"><span>30 дней назад</span><span>Сегодня</span></div>')


def comp(c, depth=0):
    """c: dict(name, st, up, desc?, ev?, kids?, regions?)."""
    kids = c.get('kids', [])
    st = c['st']
    head = (f'<span class="cdot cdot--{st}" aria-hidden="true"></span>'
            f'<span class="c__n">{e(c["name"])}</span>'
            + (f'<span class="c__up" title="Uptime за 30 дней">{e(c["up"])}</span>' if c.get('up') else '')
            + f'<span class="c__st c__st--{st}">{e(ST[st])}</span>')
    body = ''
    if c.get('desc'):
        body += f'<p class="c__d">{e(c["desc"])}</p>'
    if 'ev' in c:
        body += bar(c['ev'])
    if c.get('regions'):
        body += '<ul class="rg" aria-label="Точки проверки">' + ''.join(
            f'<li class="rg__i"><span class="cdot cdot--{r[2]}" aria-hidden="true"></span>'
            f'<span class="rg__n">{e(r[0])}<span class="sr">: {e(ST[r[2]].lower())}</span></span><span class="rg__ms">{e(r[1])}</span></li>'
            for r in c['regions']) + '</ul>'
    if not kids:
        return f'<li class="c c--d{depth}"><div class="c__row">{head}</div>{body}</li>'
    worst = max((k['st'] for k in kids), key=lambda s: RANK[s])
    okn = sum(k['st'] == 'ok' for k in kids)
    is_open = ' open' if RANK[worst] > 0 or c.get('open') else ''
    sub = '' if len(kids) == 1 else (f'{okn} из {len(kids)} работают' if okn < len(kids) else f'все {len(kids)} работают')
    return (f'<li class="c c--grp"><details class="g"{is_open}><summary class="c__row g__s">'
            f'<span class="cdot cdot--{st}" aria-hidden="true"></span>'
            f'<span class="c__n">{ico(c["icon"], "ico ico--sm g__i")}{e(c["name"])}</span>'
            + (f'<span class="g__sub">{e(sub)}</span>' if sub else '') +
            f'<span class="c__st c__st--{st}">{e(ST[st])}</span>{ico("chevron-down", "ico ico--sm g__chev")}</summary>'
            f'{body}<ul class="g__kids">{"".join(comp(k, depth + 1) for k in kids)}</ul></details></li>')


def incident(i):
    ups = ''.join(
        f'<li class="tl__i"><span class="tl__b tl__b--{u[0]}">{e(u[1])}</span>'
        f'<time class="tl__t">{e(u[2])}</time><p>{e(u[3])}</p></li>' for u in i['ups'])
    return (f'<article class="inc inc--{i["state"]}"><header class="inc__h">'
            f'<span class="inc__s inc__s--{i["state"]}">{e("Идет сейчас" if i["state"] == "open" else "Решен")}</span>'
            f'<span class="inc__sev">{e(i["sev_l"])}</span>'
            f'<h3>{e(i["title"])}</h3><span class="inc__d">{e(i["when"])}</span></header>'
            f'<p class="inc__aff">Затронуто: {e(i["aff"])}</p><ol class="tl">{ups}</ol></article>')


def history(days):
    """days: {date: html-описание}; остальные дни — «Без инцидентов»."""
    out = []
    for k in range(7):
        d = TODAY - timedelta(days=k)
        v = days.get(d)
        out.append(f'<li class="hist__i"><time class="hist__d">{e(dlabel(d))}</time>'
                   + (f'<a class="hist__a" href="#{v[0]}">{e(v[1])}</a>' if v else '<span class="hist__n">Без инцидентов</span>')
                   + '</li>')
    return '<ol class="hist">' + ''.join(out) + '</ol>'


def page(cfg):
    comps = ''.join(comp(c) for c in cfg['comps'])
    worst = max((c['st'] for c in cfg['comps']), key=lambda s: RANK[s])
    maint = ''.join(
        f'<div class="mt mt--{m["mod"]}">{ico("wrench", "ico mt__i")}<div><h3>{e(m["title"])}</h3>'
        f'<p class="mt__t">{ico("calendar", "ico ico--sm")}{e(m["when"])}</p><p>{e(m["desc"])}</p></div></div>'
        for m in cfg['maint'])
    live = ''.join(f'<div id="{i["id"]}">{incident(i)}</div>' for i in cfg['incs'] if i['state'] == 'open')
    past = ''.join(f'<div id="{i["id"]}">{incident(i)}</div>' for i in cfg['incs'] if i['state'] != 'open')
    live_sec = f'<section class="sec" aria-labelledby="ai-h"><h2 id="ai-h">Идет сейчас</h2>{live}</section>' if live else ''
    past_div = f'<div class="past">{past}</div>' if past else ''
    maint_sec = f'<section class="sec" aria-labelledby="mt-h"><h2 id="mt-h">{e(cfg["maint_h"])}</h2>{maint}</section>' if maint else ''
    brand_in = f'{cfg["logo"]}<span class="brand__n">{e(cfg["brand"])}</span><span class="brand__sub">{e(cfg["brand_sub"])}</span>'
    brand = f'<a class="brand" href="{e(cfg["home"])}">{brand_in}</a>' if cfg.get('home') else f'<span class="brand">{brand_in}</span>'
    return f'''<!DOCTYPE html>
<html lang="ru" class="sp {cfg['cls']}" data-theme="{cfg['theme']}" data-accent="{cfg['accent']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(cfg['title'])}</title>
<meta name="description" content="{e(cfg['meta'])}">
<meta name="robots" content="noindex">
<link rel="preload" href="fonts/inter-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="status.css">
<script src="status.js" defer></script>
</head>
<body>
{sprite()}
<a class="skip" href="#main">К содержанию</a>
<div class="proto" role="note"><span class="proto__l">{e(cfg['proto'])}</span>{cfg['proto_links']}</div>
{cfg.get('panel', '')}
<header class="top">
  <div class="top__in">
    {brand}
    <nav class="top__nav" aria-label="Страница статуса">
      <a class="top__a" href="#history">История</a>
      <a class="btn btn--s" href="#subscribe">{ico('mail', 'ico ico--sm')}Подписаться</a>
    </nav>
  </div>
</header>
<main id="main" class="wrap" tabindex="-1">
  <section class="ov ov--{worst}" aria-labelledby="ov-h">
    <span class="ov__pulse" aria-hidden="true"><span class="cdot cdot--{worst}"></span></span>
    <div class="ov__tx">
      <h1 id="ov-h">{e(OVERALL[worst])}</h1>
      <p class="ov__sub">{e(cfg['ov_sub'])}</p>
    </div>
    <p class="ov__fresh">{ico('clock', 'ico ico--sm')}<span>Данные на {e(cfg['as_of'])}</span></p>
  </section>
  {cfg.get('lead', '')}
  {maint_sec}
  {live_sec}
  <section class="sec" aria-labelledby="cm-h">
    <div class="sec__h"><h2 id="cm-h">Компоненты</h2><p class="sec__note">Uptime за 30 дней. Наведите на день, чтобы увидеть, что было.</p></div>
    <ul class="cl">{comps}</ul>
  </section>
  {cfg.get('extra', '')}
  <section class="sec" id="history" aria-labelledby="hi-h">
    <h2 id="hi-h">Последние 7 дней</h2>
    {history(cfg['hist'])}
    {past_div}
  </section>
  <section class="sub" id="subscribe" aria-labelledby="sb-h">
    <div class="sub__tx"><h2 id="sb-h">Узнавать о сбоях первым</h2><p>{e(cfg['sub_p'])}</p></div>
    <form class="sub__f" novalidate data-sub>
      <label class="sr" for="sb-email">Электронная почта</label>
      <input id="sb-email" type="email" name="email" placeholder="you@example.ru" autocomplete="email" required maxlength="255" aria-describedby="sb-msg">
      <button class="btn btn--p" type="submit">Подписаться</button>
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
    cls='sp--enterno', theme='dark', accent='blue',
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
    cls='sp--client', theme='light', accent='blue',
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

if __name__ == '__main__':
    for name, cfg in (('status.html', ENTERNO), ('status-client.html', CLIENT)):
        out = page(cfg)
        assert 'ё' not in out and 'Ё' not in out, name
        assert 'ChatGPT' not in out, name
        (D / name).write_text(out, encoding='utf-8')
        print(name, len(out))
