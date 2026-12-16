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
from html import escape as e

import build

D = build.D
ico = build.ico
OUT = 'dashboard.html'
SITE = 'https://enterno.io'

X = {  # lucide, нет в наборе
    'plus': '<path d="M5 12h14"/><path d="M12 5v14"/>',
    'chevron-right': '<path d="m9 18 6-6-6-6"/>',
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
}
SPRITE = dict(build.SPRITE)
SPRITE.update(build.EXTRA)
SPRITE.update(X)

# ── состояния кабинета: тариф и цифры (лимиты — по src/billing.php, src/ai/quota.php, src/plan-features.php) ──
STATES = {
    'new':      dict(l='Новый аккаунт', plan='Разведчик', rank=0, mon=0, monL=10, intv='5 минут', hist=14, ai=0, aiL=25, w=0, wL=3, dns=0, team=0, teamL=0, api=200, wh=1, inc=0),
    'free':     dict(l='Разведчик', plan='Разведчик', rank=0, mon=8, monL=10, intv='5 минут', hist=14, ai=4, aiL=25, w=2, wL=3, dns=0, team=0, teamL=0, api=200, wh=1, inc=1),
    'trial':    dict(l='Пробный Штурман', plan='Штурман, пробный период', rank=3, mon=12, monL=150, intv='1 минута', hist=90, ai=31, aiL=500, w=6, wL=100, dns=25, team=2, teamL=5, api=10000, wh=20, inc=1),
    'starter':  dict(l='Пионер', plan='Пионер', rank=2, mon=23, monL=75, intv='3 минуты', hist=60, ai=12, aiL=150, w=9, wL=25, dns=5, team=1, teamL=1, api=1500, wh=5, inc=1),
    'pro':      dict(l='Штурман', plan='Штурман', rank=3, mon=42, monL=150, intv='1 минута', hist=90, ai=87, aiL=500, w=31, wL=100, dns=25, team=3, teamL=5, api=10000, wh=20, inc=1),
    'business': dict(l='Капитан', plan='Капитан', rank=4, mon=318, monL=750, intv='1 минута', hist=730, ai=412, aiL=2000, w=140, wL=500, dns=100, team=12, teamL=30, api=100000, wh=50, inc=1),
    'overdue':  dict(l='Оплата не прошла', plan='Разведчик (Штурман не продлен)', rank=0, mon=10, monL=10, intv='5 минут', hist=14, ai=3, aiL=25, w=3, wL=3, dns=0, team=0, teamL=0, api=200, wh=1, inc=1),
}
RANK = {'starter': 2, 'pro': 3, 'business': 4}
PLAN_OF = {'starter': 'Пионер', 'pro': 'Штурман', 'business': 'Капитан'}

VIEWS = [  # ключ, заголовок в переключателе
    ('overview', 'Обзор'), ('monitors', 'Мониторы'), ('monitor', 'Монитор'), ('add', 'Добавить'), ('incidents', 'Инцидент'),
    ('alerts', 'Уведомления'), ('watch', 'Сроки и наблюдения'), ('status', 'Статус-страницы'), ('reports', 'Отчеты'),
    ('ai', 'AI-помощник'), ('team', 'Команда'), ('billing', 'Тариф'), ('api', 'API'), ('settings', 'Настройки'),
    ('referral', 'Рефералы'), ('products', 'Все продукты'), ('map', 'Карта разделов'), ('kit', 'Элементы и состояния'),
    ('logs', 'Журналы'), ('ips', 'IP-адреса мониторинга'), ('cancel', 'Отмена продления'), ('twofa', 'Двухфакторная защита'), ('onboarding', 'Первые шаги'), ('invite', 'Приглашение в команду'),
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
    ('attack-surface', 'shield', 'Внешняя поверхность', '/attack-surface', 'Что видно снаружи: поддомены, порты, сервисы.', 'assets', 'нигде в кабинете'),
    ('brand-protect', 'fingerprint', 'Защита бренда и доменов', '/brand-protect', 'Похожие домены и подделки бренда.', 'assets', 'нигде в кабинете'),
    ('performance', 'gauge', 'Производительность', '/performance', 'Скорость страниц и Web Vitals по расписанию.', 'data', 'меню'),
    ('rum', 'users', 'RUM', '/rum', 'Web Vitals реальных посетителей сайта.', 'data', 'меню, с тарифа «Штурман»'),
    ('history', 'list', 'История проверок', '/history', 'Все разовые проверки инструментами.', 'data', 'меню'),
    ('ai-visibility', 'sparkles', 'AI-видимость', '/ai-visibility/projects', 'Упоминают ли ваш бренд ответы нейросетей.', 'data', 'меню'),
    ('ai-search-auditor', 'search', 'AI Search Auditor', '/ai-search-auditor', 'Аудит сайта для поиска нейросетями.', 'data', 'нигде, страница-сирота'),
    ('seo-guard', 'trending-down', 'Контроль SEO-регрессий', '/seo-guard', 'Сравнивает title, meta, canonical и robots после каждого релиза.', 'data', 'меню'),
    ('radar', 'signal', 'Радар конкурентов', '/radar', 'Изменения на сайтах конкурентов.', 'data', 'меню'),
    ('accessibility', 'eye', 'Доступность', '/accessibility', 'Проверка страниц на доступность для людей с ограничениями.', 'data', 'нигде в кабинете'),
    ('agent-commerce', 'shopping-cart', 'Готовность к агентной торговле', '/agent-commerce', 'Сможет ли ИИ-агент покупателя найти и купить товар в вашем магазине.', 'data', 'нигде в кабинете'),
    ('revenue-guard', 'trending-up', 'Revenue Guard', '/revenue-guard', 'Следит за путями, которые приносят выручку.', 'data', 'нигде, страница-сирота'),
    ('leads', 'briefcase', 'Agency Leads', '/leads', 'Для агентств: сайты-кандидаты с проблемами и готовым отчетом.', 'data', 'карточка на главной кабинета'),
]
PROD = {p[0]: p for p in PRODUCTS}

# Боковое меню: группа → пункты (ключ экрана или продукта, иконка, подпись, счетчик)
NAV = [
    (None, [('overview', 'layout-dashboard', 'Обзор', '')]),
    ('Наблюдение', [('monitors', 'monitor-check', 'Мониторы', 'mon'), ('incidents', 'alert-triangle', 'Инциденты', 'inc'),
                    ('p:heartbeat', 'clock', 'Cron-задачи', ''), ('p:synthetics', 'route', 'Синтетика', ''), ('p:signals', 'activity', 'Лента сигналов', '')]),
    ('Активы', [('watch', 'calendar', 'Сроки и наблюдения', ''), ('p:registry', 'layers', 'Реестр активов', ''),
                ('p:domains', 'globe', 'Мои домены', ''), ('p:crawls', 'scan-line', 'Обходы сайта', '')]),
    ('Данные и отчеты', [('reports', 'bar-chart-2', 'Отчеты и SLA', ''), ('ai', 'sparkles', 'AI-помощник', ''),
                         ('p:performance', 'gauge', 'Производительность', ''), ('p:rum', 'users', 'RUM', 'pro'),
                         ('p:history', 'list', 'История проверок', ''), ('products', 'grid', 'Все продукты', '')]),
    ('Подключения', [('alerts', 'bell', 'Уведомления', ''), ('status', 'monitor', 'Статус-страницы', ''), ('api', 'code', 'API и вебхуки', ''),
                     ('logs', 'file-text', 'Журналы', ''), ('ips', 'server', 'IP-адреса мониторинга', '')]),
    ('Аккаунт', [('team', 'users', 'Команда', 'starter'), ('billing', 'credit-card', 'Тариф и оплата', ''),
                 ('referral', 'gift', 'Рефералы', ''), ('settings', 'settings', 'Настройки', '')]),
]


def lock(minp, tag='button'):
    """Замок. Кнопка, чтобы окно тарифа открывалось и с клавиатуры; внутри <label> с полем — span (фокус на поле)."""
    attr = ' type="button"' if tag == 'button' else ''
    return f'<{tag}{attr} class="pill pill--lock lock-b">{ico("lock", "ico ico--sm")}с тарифа «{PLAN_OF[minp]}»</{tag}>'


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


def btn(label, cls='btn--sec', icon='', attrs=''):
    i = ico(icon, 'ico ico--sm') if icon else ''
    return f'<button type="button" class="btn {cls}" {attrs}>{i}{label}</button>'


def go(view, label, cls='lnk'):
    return f'<a class="{cls}" href="?view={view}" data-go="{view}">{label}</a>'


# ── мониторы (пример) ──
U1 = 'o' * 30
MON = [  # группа, имя, тип, статус(up/dn/wr/pz), строка статуса, uptime, отклик, шаблон полосы, искра
    ('Магазин', 'shop-romashka.ru', 'HTTP', 'up', 'Работает 41 день', '99,98%', '412 мс', 'o' * 17 + 'w' + 'o' * 12, [420, 410, 430, 405, 415, 398, 412, 440, 412]),
    ('Магазин', 'api.shop-romashka.ru', 'API', 'dn', 'Не отвечает 12 мин: 502 Bad Gateway', '99,71%', '—', 'o' * 22 + 'w' + 'o' * 6 + 'd', [180, 175, 190, 185, 210, 240, 380, 900, 1200]),
    ('Магазин', 'shop-romashka.ru', 'SSL', 'wr', 'Сертификат истекает через 23 дня', '100%', '—', U1, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ('Магазин', 'shop-romashka.ru', 'Домен', 'up', 'Оплачен до 28.02.2027', '100%', '—', U1, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ('Магазин', 'shop-romashka.ru', 'DNS-изменения', 'up', 'Записи без изменений 9 дней', '100%', '—', U1, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ('Блог', 'romashka-blog.ru', 'HTTP', 'wr', 'Медленно: 2,1 с из Москвы', '99,93%', '2,1 с', 'o' * 25 + 'wwoww', [800, 820, 900, 1100, 1500, 1900, 2050, 2100, 2100]),
    ('Инфраструктура', 'cdn.shop-romashka.ru', 'Ping', 'up', 'Работает 63 дня', '100%', '18 мс', U1, [18, 19, 18, 17, 18, 20, 18, 18, 18]),
    ('Инфраструктура', 'mail.shop-romashka.ru:587', 'Порт', 'up', 'Порт открыт', '99,99%', '34 мс', U1, [30, 34, 33, 35, 34, 32, 34, 36, 34]),
    ('Инфраструктура', 'Ночная выгрузка 1С', 'Cron', 'up', 'Сигнал получен сегодня в 03:02', '100%', '—', U1, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
    ('Инфраструктура', 'old.romashka.ru', 'HTTP', 'pz', 'На паузе с 02.12', '—', '—', 'n' * 30, [1, 1, 1, 1, 1, 1, 1, 1, 1]),
]
ST = {'up': ('dot--up', 'up-t'), 'dn': ('dot--dn', 'dn-t'), 'wr': ('dot--wr', 'wr-t'), 'pz': ('', 'mut')}


def mon_row(i, m, sel=False, box=True):
    g, name, typ, st, line, up, rt, pat, sp = m
    dot, tc = ST[st]
    href = '?view=monitor'
    cb = (f'<span role="cell"><input class="chk" type="checkbox" aria-label="Выбрать {e(name)}, {e(typ)}" data-sel{" checked" if sel else ""}></span>'
          if box else '')
    return (f'<div class="mr{" mr--paused" if st == "pz" else ""}{"" if box else " mr--o"}" role="row" data-st="{st}">'
            f'{cb}'
            f'<span class="mr__n" role="cell"><a href="{href}" data-go="monitor">{e(name)}</a><span>{e(typ)} · {e(g)}</span></span>'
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
        cnt = f'<span>{up} работают</span>' + (f'<span class="dn-t">{dn} не отвечает</span>' if dn else '') + (f'<span>{pz} на паузе</span>' if pz else '')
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
    <li><span class="att__ic att__ic--dn">{ico("alert-triangle")}</span><span class="att__t"><b>api.shop-romashka.ru не отвечает 12 минут</b><span>502 Bad Gateway из Москвы и Франкфурта. Анна подтвердила инцидент</span></span>{go("incidents", "Открыть", "btn btn--sec btn--sm")}</li>
    <li><span class="att__ic att__ic--wr">{ico("lock")}</span><span class="att__t"><b>SSL shop-romashka.ru истекает через 23 дня</b><span>Let’s Encrypt, автопродление не срабатывало 2 раза</span></span>{go("watch", "Сроки", "btn btn--sec btn--sm")}</li>
    <li><span class="att__ic att__ic--wr">{ico("gauge")}</span><span class="att__t"><b>romashka-blog.ru стал медленнее в 2,5 раза</b><span>Было 0,8 с, сейчас 2,1 с. Началось вчера в 18:40</span></span>{go("monitor", "График", "btn btn--sec btn--sm")}</li>
    <li><span class="att__ic att__ic--ai">{ico("sparkles")}</span><span class="att__t"><b>AI: у 3 мониторов нет второго канала уведомлений</b><span>Если Telegram недоступен, о сбое вы не узнаете. Добавьте почту или MAX</span></span>{go("alerts", "Настроить", "btn btn--sec btn--sm")}</li>
  </ul></div>'''
    mons = ''.join(mon_row(i, m, box=False) for i, m in enumerate(MON[:6]))
    mon_card = f'''<div class="card card--tbl"><div class="card__h"><h2>Мониторы</h2>{go("monitors", "Все мониторы")}</div>
  <div class="mrs">{mr_head(False)}<div role="table" aria-label="Мониторы, первые 6">{mons}</div></div></div>'''
    side = f'''<div class="stack">
  <div class="card" data-show="free overdue"><div class="card__h"><h2>Первые шаги</h2>{go("onboarding", f"3 из {len(ONB)}")}</div>
    <ul class="ob">{''.join(f'<li class="{"done" if n < 3 else ""}"><span class="ob__c">{ico("check", "ico ico--sm") if n < 3 else ""}</span><span class="ob__t">{t}</span></li>' for n, (v, t, d, dd) in enumerate(ONB))}</ul>
  </div>
  <div class="card"><div class="card__h"><h2>{ico("sparkles")}Что сделать сейчас</h2>{new()}</div>
    <p class="card__p">Самое полезное на сегодня по данным ваших мониторов:</p>
    <ul class="ob" style="margin-top:8px">
      <li><span class="ob__c"></span><span class="ob__t">Проверить автопродление сертификата на shop-romashka.ru: certbot не запускался с 22.11</span></li>
      <li><span class="ob__c"></span><span class="ob__t">Включить проверку ключевой страницы /checkout: магазин может отвечать 200, а оплата не работать</span></li>
    </ul>
    <p class="note">AI только читает данные. Изменения в мониторах предлагает черновиком, применяете вы.</p>
  </div>
  <div class="card"><div class="card__h"><h2>Лента сигналов за сутки</h2><a class="lnk" href="?view=prod&amp;p=signals" data-go="prod" data-p="signals">Вся лента</a></div>{tlx([("14:05", "dn", "Синтетика «Оформление заказа» упала", "шаг 4 из 6"), ("11:40", "wr", "Пропал заголовок HSTS", "shop-romashka.ru"), ("09:12", "", "Новый сертификат *.romashka.ru", "журнал CT")])}</div>
  <div class="card"><div class="card__h"><h2>Белый список для файрвола</h2>{go("ips", "Все адреса")}</div><p class="card__p">Если защита от ботов режет проверки, добавьте наши адреса в исключения.</p><div class="copyrow"><input class="inp mono grow" readonly value="192.0.2.11, 192.0.2.12, 198.51.100.34" aria-label="IP-адреса проверок">{btn("Скопировать", "btn--sec btn--sm", "copy", 'data-toast="Адреса скопированы"')}</div></div>
  <div class="card"><div class="card__h"><h2>Лимиты тарифа</h2>{go("billing", "Тариф")}</div>
    <ul class="lim">
      <li><span class="lim__r">Мониторы<b>{k("monOf", "8 из 10")}</b></span><span class="meter" data-meter="mon"><i></i></span></li>
      <li><span class="lim__r">AI-разборы сегодня<b><span data-k="ai">4</span> из <span data-k="aiL">25</span></b></span><span class="meter" data-meter="ai"><i></i></span></li>
      <li><span class="lim__r">Наблюдения за проверками<b><span data-k="w">2</span> из <span data-k="wL">3</span></b></span><span class="meter" data-meter="w"><i></i></span></li>
    </ul></div>
  <div class="card"><div class="card__h"><h2>Что нового</h2>{new()}</div>
    <ul class="att">
      <li><span class="att__t"><b>Наблюдения за проверками в одном месте</b><span>Подписки на изменения SSL, заголовков и DNS теперь в разделе «Сроки и наблюдения»</span></span></li>
      <li><span class="att__t"><b>Поиск и команды по Ctrl+K</b><span>Перейти к монитору, поставить на паузу, пригласить коллегу</span></span></li>
    </ul></div>
</div>'''
    return f'''{ph('Обзор', 'Ромашка, интернет-магазин. Данные на экране — пример.', btn("Добавить монитор", "btn--primary", "plus", 'data-go="add"'))}
{first}
{kpis}
<div class="grid g-main sec" data-show="free trial starter pro business overdue"><div class="stack">{att}{mon_card}</div>{side}</div>'''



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
    checks = [('14:13:02', 'Москва', dn, '0,2 с'), ('14:13:01', 'Франкфурт', dn, '0,2 с'), ('14:12:02', 'Москва', dn, '0,2 с'), ('14:12:01', 'Нью-Йорк', dn, '0,3 с'),
              ('14:02:04', 'Франкфурт', dn, '0,2 с'), ('14:01:03', 'Москва', ok, '1,3 с'), ('14:00:02', 'Франкфурт', ok, '1,5 с'), ('13:59:02', 'Москва', ok, '0,9 с'),
              ('13:52:01', 'Нью-Йорк', ok, '1,6 с'), ('13:51:02', 'Москва', ok, '0,4 с')]
    t_checks = f'''<div class="card card--tbl"><div class="card__h"><h2>Проверки за 2 часа</h2><div class="card__a">{sel(["Все точки", "Москва", "Франкфурт", "Нью-Йорк"], "Точка проверки")}{sel(["Все результаты", "Только ошибки", "Только медленные"], "Результат")}{btn("CSV", "btn--sec btn--sm", "download", 'data-toast="Выгрузка за 2 часа скачана"')}</div></div>
{tbl(["Время", "Точка", "Результат", "Ответ"], checks, (3,))}<p class="note">Показаны последние 10 из 240. Каждая строка раскрывается: заголовки ответа, фазы, тело ошибки.</p></div>'''
    inc = [('16.12, 14:02', '<span class="pill pill--dn">Идет</span>', '502 Bad Gateway, POST /v2/cart', '12 мин', go("incidents", "Открыть")),
           ('03.12, 02:14', '<span class="pill pill--up">Решен</span>', '504 Gateway Timeout после выкладки', '7 мин', '<a class="lnk" href="#" data-toast="Демо: разбор инцидента 03.12">Разбор</a>'),
           ('21.11, 19:40', '<span class="pill pill--up">Решен</span>', 'TLS: сертификат промежуточного центра не отдан', '3 мин', '<a class="lnk" href="#" data-toast="Демо: разбор инцидента 21.11">Разбор</a>')]
    t_inc = f'<div class="card card--tbl"><div class="card__h"><h2>Инциденты монитора</h2><span class="mut">за 90 дней: 3, всего 22 минуты</span></div>{tbl(["Начало", "Статус", "Причина", "Длительность", ""], inc, (3,))}</div>'
    t_nt = f'''<div class="grid g2"><div class="card"><div class="card__h"><h2>Кому и когда</h2>{go("alerts", "Все правила")}</div><ul class="slist">
{setrow("Telegram, чат «Дежурные»", "сразу после подтверждения сбоя", sw("Telegram для этого монитора", True))}
{setrow("Почта anna@example.ru", "через 5 минут, если никто не подтвердил", sw("Почта для этого монитора", True))}
{setrow("Звонок Борису", "через 10 минут без подтверждения", sw("Звонок для этого монитора", True))}
{setrow("Сообщить о восстановлении", "в те же каналы, с длительностью сбоя", sw("Сообщать о восстановлении", True))}</ul></div>
<div class="card"><div class="card__h"><h2>Когда не беспокоить</h2></div><ul class="slist">
{setrow("Тихие часы аккаунта", "23:00–08:00: только почта, кроме полного падения", sw("Тихие часы для этого монитора", True))}
{setrow("Частичный сбой", "сбой из одной точки — без звонка и Telegram", sw("Не будить при частичном сбое", True))}
{setrow("Медленный ответ", "дольше 2 с три проверки подряд — в Telegram", sw("Уведомлять о медленном ответе"))}</ul></div></div>'''
    mw = [('Каждое воскресенье, 03:00–04:00', 'Обновление магазина', '<span class="pill pill--up">Действует</span>'),
          ('20.12.2026, 01:00–02:00', 'Переезд базы данных', '<span class="pill">Запланировано</span>'),
          ('29.11.2026, 02:00–02:40', 'Замена сертификата', '<span class="pill">Прошло</span>')]
    t_mw = f'''<div class="card card--tbl"><div class="card__h"><h2>Плановые работы</h2>{btn("Запланировать", "btn--primary btn--sm", "plus", 'data-toast="Демо: откроется форма — дата, время, повтор, кого предупредить"')}</div>
{tbl(["Когда", "Что", "Статус"], mw)}<p class="note">Во время работ тревоги не приходят, время не идет в расчет SLA, на статус-странице висит заметка «Плановые работы».</p></div>'''
    t_set = f'''<form class="card" data-demo-save><div class="grid g2 fgrid">
<label class="fld"><span>Адрес</span><input class="inp" value="https://api.shop-romashka.ru/v2/cart"></label>
<label class="fld"><span>Название</span><input class="inp" value="API корзины"></label>
<label class="fld"><span>Метод</span>{sel(["GET", "POST", "HEAD", "PUT"], "Метод", 1)}</label>
<label class="fld"><span>Ожидаемый ответ</span><input class="inp" value="200–299"></label>
<label class="fld"><span>Интервал {qi("Интервал", "Как часто проверять. 1 минута — с тарифа «Штурман».")}</span>{sel(["1 минута", "3 минуты", "5 минут"], "Интервал")}</label>
<label class="fld"><span>Таймаут</span>{sel(["10 секунд", "30 секунд", "60 секунд"], "Таймаут", 1)}</label>
<label class="fld"><span>Текст в ответе</span><input class="inp" value="&quot;ok&quot;:true"><small>Сбой, если текста нет, даже при коде 200</small></label>
<label class="fld"><span>Группа</span>{sel(["Магазин", "Блог", "Без группы"], "Группа")}</label></div>
<fieldset class="pick"><legend>Точки проверки</legend><div class="pick__g">
<label><input type="checkbox" checked> Москва</label><label><input type="checkbox" checked> Франкфурт</label><label><input type="checkbox" checked> Нью-Йорк</label><label data-min="business"><input type="checkbox" disabled> Сингапур {lock("business", "span")}</label></div>
<small>Сбой подтверждается, когда его видят 2 точки из 3</small></fieldset>
<label class="fld"><span>Заголовки запроса</span><textarea class="inp mono" rows="3">Authorization: Bearer ••••••
Content-Type: application/json</textarea></label>
<div class="card__f">{btn("Отмена", "btn--ghost btn--sm")}<button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>
<div class="card card--bad"><div class="card__h"><h2>Удалить монитор</h2></div><p class="card__p">История проверок и инциденты удалятся. Если проверки нужны позже, поставьте на паузу.</p><div class="card__f">{btn("Удалить монитор", "btn--danger btn--sm", "trash-2", 'data-confirm="one"')}</div></div>'''
    return [('over', 'Обзор', ''), ('checks', 'Проверки', t_checks), ('inc', 'Инциденты <span class="cnt">3</span>', t_inc), ('nt', 'Уведомления', t_nt), ('mw', 'Плановые работы', t_mw), ('set', 'Настройки', t_set)]


def set_tabs():
    prof = f'''<form class="card" data-demo-save><div class="grid g2 fgrid"><label class="fld"><span>Имя</span><input class="inp" value="Анна"></label>
<label class="fld"><span>Почта</span><input class="inp" value="anna@example.ru" type="email"><small>Подтверждена 02.03.2026</small></label>
<label class="fld"><span>Телефон для звонков о сбоях</span><input class="inp" value="+7 ••• ••• 12 34"><small>Только для эскалации, в рассылки не попадает</small></label>
<label class="fld"><span>Telegram</span><input class="inp" value="@anna_romashka" readonly></label></div>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    sec = f'''<div class="grid g2"><div class="card"><div class="card__h"><h2>Вход</h2></div><ul class="slist">
{setrow("Пароль", "изменен 14.09.2026", btn("Сменить", "btn--sec btn--sm"))}
{setrow("Ключ доступа (passkey)", "вход по отпечатку или Face ID", btn("Добавить", "btn--sec btn--sm"))}
{setrow("Почта для входа", "anna@example.ru, смена — с подтверждением паролем", btn("Изменить", "btn--sec btn--sm", "", demo_t("форма: новая почта и текущий пароль")))}
{setrow("Двухфакторная защита", "приложение-аутентификатор, 8 резервных кодов", go("twofa", "Настроить", "btn btn--sec btn--sm"))}
{setrow("Вход через Яндекс ID", "не привязан", btn("Привязать", "btn--sec btn--sm"))}</ul></div>
<div class="card card--tbl"><div class="card__h"><h2>Активные сеансы</h2>{btn("Выйти везде, кроме этого", "btn--sec btn--sm", "", 'data-toast="Демо: остальные сеансы завершены"')}</div>
{tbl(["Устройство", "Где", "Когда"], [("Chrome, Windows <span class=" + chr(34) + "pill pill--up" + chr(34) + ">Этот</span>", "Москва", "сейчас"), ("Safari, iPhone", "Москва", "вчера, 22:10"), ("Telegram-бот", "—", "16.12, 14:09")])}</div></div>'''
    lang = f'''<form class="card" data-demo-save><div class="grid g2 fgrid">
<label class="fld"><span>Язык кабинета и писем</span>{sel(["Русский", "English"], "Язык")}</label>
<label class="fld"><span>Часовой пояс</span>{sel(["Москва, UTC+3", "Екатеринбург, UTC+5", "Новосибирск, UTC+7", "Владивосток, UTC+10"], "Часовой пояс")}<small>В нем приходят уведомления и строятся отчеты</small></label>
<label class="fld"><span>Формат даты</span>{sel(["16.12.2026", "2026-12-16"], "Формат даты")}</label>
<label class="fld"><span>Начало недели</span>{sel(["Понедельник", "Воскресенье"], "Начало недели")}</label></div>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    mail = f'''<div class="card"><ul class="slist">
{setrow("Отчет о доступности", "1-го числа: SLA, инциденты, медленные страницы", sw("Отчет о доступности", True))}
{setrow("Сроки SSL и доменов", "за 30, 14, 7 и 1 день до окончания", sw("Письма о сроках", True))}
{setrow("Счета и оплата", "чеки, напоминание за 3 дня до списания", '<span class="pill">Всегда</span>')}
{setrow("Новое в продукте", "раз в месяц, без рекламы партнеров", sw("Новости продукта"))}
{setrow("Советы по настройке", "первые две недели после регистрации", sw("Советы по настройке"))}</ul></div>'''
    dele = f'''<div class="grid g2"><div class="card"><div class="card__h"><h2>Выгрузить данные</h2></div><p class="card__p">Мониторы, история проверок, инциденты и отчеты одним архивом JSON и CSV. Ссылка придет на почту.</p><div class="card__f">{btn("Запросить архив", "btn--sec btn--sm", "download", 'data-load="Архив готовится, ссылка придет на anna@example.ru"')}</div></div>
<div class="card card--bad"><div class="card__h"><h2>Удалить аккаунт</h2></div><p class="card__p">Проверки остановятся сразу, данные удалятся через 30 дней. Оплаченный период не возвращается, остаток можно перенести на коллегу через поддержку.</p><div class="card__f">{btn("Удалить аккаунт", "btn--danger btn--sm", "trash-2", 'data-confirm="acct"')}</div></div></div>'''
    sec += f'''<div class="sec">{tcard("Журнал входов", ["Когда", "Устройство", "IP", "Итог"], [("16.12, 09:02", "Chrome, Windows", '<span class="mono">94.25.••.18</span>', pl("Вход", "up")), ("15.12, 22:10", "Safari, iPhone", '<span class="mono">94.25.••.18</span>', pl("Вход", "up")), ("15.12, 03:41", "Firefox, Linux", '<span class="mono">45.140.••.7</span>', pl("Неверный пароль", "dn"))], note="Входы за 30 дней. О входе с нового устройства пишем на почту.")}</div>'''
    nt = f'''<form class="card" data-demo-save><div class="grid g2 fgrid">{fld("Минимальная важность " + qi("Важность", "Ниже этого уровня уведомления не приходят, но видны в ленте сигналов."), sel(["Информация", "Предупреждение", "Критично"], "Минимальная важность", 1))}{fld("Часовой пояс уведомлений", sel(["Москва, UTC+3", "Екатеринбург, UTC+5"], "Часовой пояс уведомлений"))}</div>
<ul class="slist">{setrow("Тихие часы", "23:00–08:00, критичные приходят всегда", go("alerts", "Настроить", "btn btn--sec btn--sm"))}{setrow("Недельный отчет", "по понедельникам, с тарифа «Штурман»", sw("Недельный отчет", True))}{setrow("Месячный отчет", "1-го числа, с тарифа «Капитан»", sw("Месячный отчет"))}</ul>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    brand = f'''<form class="card" data-demo-save data-min="business" data-why="Брендинг отчетов"><div class="bn bn--info">{ico("lock")}<div class="bn__t"><b>Отчеты со своим логотипом — на «Капитане»</b>Для агентств: клиент видит ваш бренд, а не наш.</div><div class="bn__a">{lock("business")}</div></div>
<div class="grid g2 fgrid">{fld("Название компании", inp("Агентство «Север»"))}{fld("Цвет акцента", inp("#1565c0", cls="mono"))}{fld("Подпись внизу отчета", inp("Отчет подготовлен агентством «Север», support@sever.example"))}{fld("Логотип", btn("Загрузить PNG или SVG", "btn--sec btn--sm", "download"))}</div>
<div class="card__f">{btn("Пример отчета", "btn--sec btn--sm", "file-text", demo_t("откроется PDF с вашим логотипом"))}<button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>'''
    return [('prof', 'Профиль', prof), ('sec', 'Безопасность', sec), ('nt', 'Уведомления', nt), ('brand', 'Брендинг отчетов', brand), ('lang', 'Язык и время', lang), ('mail', 'Рассылки', mail), ('del', 'Удаление', dele)]

def v_monitors():
    filt = ''.join(f'<button type="button" data-f="{f}" aria-pressed="{str(i == 0).lower()}">{t}</button>' for i, (f, t) in enumerate(
        [('', 'Все 10'), ('dn', 'Не работают 1'), ('wr', 'Внимание 2'), ('pz', 'На паузе 1')]))
    return f'''{ph('Мониторы', f'Занято {k("monOf", "8 из 10")} мониторов по тарифу «{k("plan", "Разведчик")}». Проверка раз в {k("intv", "5 минут")}.',
                btn("Импорт CSV", "btn--sec", "download", 'data-min="pro" data-why="Импорт списка мониторов из CSV"') + btn("Добавить монитор", "btn--primary", "plus", 'data-go="add"'))}
<div class="bn bn--warn" data-show="free">{ico("alert-triangle")}<div class="bn__t"><b>Осталось 2 монитора из 10</b>На «Пионере» 75 мониторов и проверка раз в 3 минуты, на «Штурмане» 150 и раз в минуту.</div><div class="bn__a">{go("billing", "Сравнить тарифы", "btn btn--sec btn--sm")}</div></div>
<div class="tb"><label class="inp inp--s grow">{ico("search")}<span class="sr-only">Найти монитор</span><input type="search" placeholder="Адрес, название или тег" data-filter></label>
  <div class="seg" role="group" aria-label="Фильтр по состоянию" data-st-filter>{filt}</div>
  {sel(["Все типы", "HTTP", "API", "SSL", "Домен", "DNS", "Ping", "Порт", "Cron"], "Тип монитора")}{sel(["Все теги", "магазин", "оплата", "ночь"], "Тег")}
  <div class="seg" role="group" aria-label="Вид списка" data-mview><button type="button" data-m="groups" aria-pressed="true">Группы</button><button type="button" data-m="list" aria-pressed="false">Список</button></div></div>
<div class="bulk" data-bulk hidden><b><span data-bulk-n>0</span> выбрано</b><button type="button" class="lnk" data-sel-all>Выбрать все</button><button type="button" class="lnk" data-sel-none>Снять</button>{btn("Проверить сейчас", "btn--sec btn--sm", "refresh-cw")}{btn("Пауза", "btn--sec btn--sm", "pause")}{btn("Плановые работы", "btn--sec btn--sm", "calendar")}{btn("Каналы уведомлений", "btn--sec btn--sm", "bell")}{btn("Группа и теги", "btn--sec btn--sm", "tag")}{btn("Удалить", "btn--danger btn--sm", "x", 'data-confirm="bulk"')}</div>
{hint("mon-bulk", "Несколько мониторов сразу.", "Отметьте строки, чтобы поставить на паузу, включить плановые работы или сменить каналы. Shift+клик отмечает подряд. Меню «…» в строке — действия с одним монитором.")}
<div class="mrs">{mr_head()}{groups_html()}</div>
<p class="note">В примере 10 мониторов. Группа показывает худшее состояние своих мониторов. Порядок групп меняется перетаскиванием, свернутые группы запоминаются. Плановые работы и статус-страницу можно включить на всю группу.</p>'''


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
             f'{grid}<rect class="inc" x="404" y="0" width="260" height="160"/>{line(msk, "ln--a")}<g data-min-svg="starter">{line(fra, "ln--b")}{line(nyc, "ln--c")}</g>{times}</svg>')
    return f'''{ph('api.shop-romashka.ru', '', btn("Проверить сейчас", "btn--sec", "refresh-cw", 'data-load="Проверено из Москвы: 502 Bad Gateway за 0,2 с"') + btn("Пауза", "btn--sec", "pause", 'data-undo="api.shop-romashka.ru на паузе"') + btn("Изменить", "btn--sec", "pencil"), crumb=go("monitors", "Мониторы", "") + " / Магазин")}
<div class="mh"><div class="mh__t"><span class="dot dot--dn"></span><div><p class="st dn-t" style="font-size:1rem">Не отвечает 12 минут</p><p class="mh__m">502 Bad Gateway · {term("подтверждено из 2 точек", "Сбой засчитывается, когда его видит вторая точка проверки. Так сбой сети у одной точки не будит вас ночью.")} · API-монитор, POST /v2/cart, проверка раз в {k("intv", "5 минут")}</p></div></div>
  <div class="bn__a">{go("incidents", "Открыть инцидент", "btn btn--primary btn--sm")}{btn("Разобрать причину", "btn--sec btn--sm", "sparkles", 'data-go="incidents"')}</div></div>
{tabs_open("mon", "Разделы монитора", mon_tabs())}
<div class="grid g-main"><div class="stack">
  <div class="card"><div class="card__h"><h2>Время ответа</h2><div class="seg" role="group" aria-label="Период"><button type="button" aria-pressed="true">2 часа</button><button type="button" aria-pressed="false">24 часа</button><button type="button" aria-pressed="false">7 дней</button><button type="button" aria-pressed="false">30 дней</button></div></div>
    <div class="chart">{chart}</div>
    <div class="lg"><span><i class="a"></i>Москва</span><span data-show="trial starter pro business"><i class="b"></i>Франкфурт</span><span data-show="trial starter pro business"><i class="c"></i>Нью-Йорк</span><span><i style="background:var(--danger);height:8px;opacity:.5"></i>Инцидент</span></div>
    <p class="note" data-show="new free overdue">{ico("lock", "ico ico--sm")} На бесплатном тарифе проверка идет из Москвы. Сбой из одной страны на платных тарифах считается частичным и не будит ночью.</p>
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
    <dl class="dl"><dt>SSL</dt><dd class="wr-t">23 дня</dd><dt>Домен</dt><dd>до 28.02.2027</dd><dt>DNS</dt><dd>без изменений</dd><dt>Уведомления</dt><dd>Telegram, почта</dd><dt>Статус-страница</dt><dd>компонент «API»</dd></dl></div>
  <div class="card"><div class="card__h"><h2>Бейдж для сайта</h2></div><p class="card__p">Покажите доступность на сайте или в README.</p>
    <div class="badge-r"><span class="pill pill--up"><span class="dot dot--up"></span>uptime 99,71%</span>{btn("Скопировать код", "btn--sec btn--sm", "copy", 'data-toast="Код бейджа скопирован"')}</div></div>
</div></div>{tabs_close("mon", mon_tabs())}'''


def v_add():
    types = [('HTTP(S)', 'Сайт или страница отвечает и содержит нужный текст', 'globe', ''), ('SSL', 'Срок и цепочка сертификата', 'lock', ''),
             ('Домен', 'Срок регистрации по WHOIS/RDAP', 'calendar', ''), ('DNS-изменения', 'Записи A, MX, NS, TXT не изменились', 'route', ''),
             ('API', 'Метод, заголовки, тело и проверка ответа', 'braces', ''), ('Ping', 'Сервер отвечает на ICMP', 'activity', ''),
             ('Порт TCP', 'Почта, база, SSH', 'plug', ''), ('UDP', 'DNS-сервер, игровые и VoIP-сервисы', 'signal', 'starter'),
             ('Cron-задача', 'Ваше задание присылает сигнал по расписанию', 'clock', ''), ('DNS', 'Ответ DNS-сервера', 'server', '')]
    tiles = ''.join(f'<label class="opt"{f" data-min={chr(34)}{m}{chr(34)}" if m else ""}><input type="radio" name="t"{" checked" if i == 0 else ""}><span><b>{ico(ic, "ico ico--sm")} {t}</b><span>{d}</span></span>{lock(m) if m else ""}</label>' for i, (t, d, ic, m) in enumerate(types))
    iv = [('5 минут', ''), ('3 минуты', 'starter'), ('1 минута', 'pro')]
    ivs = ''.join(f'<button type="button" aria-pressed="{str(i == 0).lower()}"{f" data-min={chr(34)}{m}{chr(34)}" if m else ""}>{t}{" " + ico("lock", "ico ico--sm lock-b") if m else ""}</button>' for i, (t, m) in enumerate(iv))
    checks = ['Сайт shop-romashka.ru — HTTP', 'Страница /checkout — HTTP, текст «Оформить заказ»', 'SSL-сертификат', 'Срок домена', 'Изменения DNS', 'Почта mail.shop-romashka.ru:587 — порт']
    return f'''{ph('Добавить монитор', 'Введите адрес: мы определим, что можно проверять, и предложим набор. Его можно поправить перед созданием.')}
<div class="grid g-main" data-addf><div class="stack">
  <div class="card"><div class="fld"><label for="add-url">Адрес сайта или страницы</label>
    <div class="inp-w"><input class="inp" id="add-url" value="shop-romashka.ru" inputmode="url" autocomplete="url" aria-describedby="add-url-h add-url-e" data-url></div>
    <small id="add-url-h">Можно без https://. Для страницы укажите путь: shop-romashka.ru/checkout</small>
    <p class="fld__err" id="add-url-e" hidden>{ico("alert-triangle", "ico ico--sm")}<span></span></p></div>
    <div class="bn bn--ai" style="margin:16px 0 0">{ico("sparkles")}<div class="bn__t"><b>Нашли на shop-romashka.ru {new()}</b>Сайт, SSL до 07.01.2027, домен до 28.02.2027, почта на mail.shop-romashka.ru, страницы /cart и /checkout.</div></div>
    <fieldset class="pick"><legend>Что проверять</legend>{''.join(f'<label class="pick__i"><input type="checkbox" checked data-pick> {t}</label>' for t in checks)}</fieldset>
  </div>
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Или выберите тип вручную</h2><div class="grid g2" role="radiogroup" aria-label="Тип монитора">{tiles}</div></div>
</div><div class="stack">
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Как часто проверять {qi("Интервал", "Чем чаще проверка, тем быстрее вы узнаете о сбое. Тревога — после 3 неудач подряд, то есть через 3 интервала.")}</h2><div class="seg" role="group" aria-label="Интервал">{ivs}</div>
    <p class="note">Тревога после 3 неудачных проверок подряд, подтверждение из второй точки на платных тарифах.</p></div>
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Откуда</h2>
    <label class="opt"><input type="checkbox" checked disabled><span><b>Москва</b><span>на всех тарифах</span></span></label>
    <label class="opt" data-min="starter" style="margin-top:8px"><input type="checkbox"><span><b>Франкфурт, Нью-Йорк и другие точки</b><span>сбой из одной страны — частичный</span></span>{lock("starter", "span")}</label></div>
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Куда сообщать</h2>
    <ul class="grid" style="gap:8px"><li class="ch"><span class="ch__ic">{ico("mail")}</span><span class="ch__t"><b>Почта</b><span>anna@example.ru</span></span><span class="pill pill--up">Включено</span></li>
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
        ('14:03', 'dn', 'Подтверждено из Франкфурта, открыт инцидент', 'Тревога после 3 неудач подряд'),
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
<div class="ai-src"><a href="#">Проверка 14:02, заголовки</a><a href="#">График времени ответа</a><a href="#">Проверки DNS и TLS</a></div>
<p class="note">Пример разбора. AI читает только данные проверок и ничего не меняет. Потрачен 1 разбор из <span data-k="aiL">25</span>.</p></div>'''
        items += f'<li><span class="tl__tm">{t}</span><div class="tl__b {c}"><b>{h}</b>{f"<small>{s}</small>" if s else ""}{extra}</div></li>'
    return f'''{ph('API корзины не отвечает', 'Инцидент открыт 12 минут назад · api.shop-romashka.ru · ' + term('подтвержден Анной', 'Подтверждение говорит команде «я разбираюсь» и останавливает эскалацию: дежурному не позвонят.'),
                btn("Комментарий", "btn--sec", "message-circle") + btn("Эскалировать", "btn--sec", "users", 'data-min="pro" data-why="Эскалация по цепочке: Telegram, через 10 минут почта и звонок дежурному"') + btn("Закрыть", "btn--primary", "check"), crumb=go("incidents", "Инциденты", "") + " / открытые 1")}
{tabs_open("inc", "Инциденты", inc_tabs())}<div class="istat"><span class="mut">Статус для команды и статус-страницы:</span><div class="seg" role="group" aria-label="Статус инцидента">{''.join(f'<button type="button" aria-pressed="{str(i == 1).lower()}">{t}</button>' for i, t in enumerate(["Принял", "Разбираюсь", "Причина ясна", "Наблюдаю"]))}</div></div>
<div class="grid g-main"><div class="card"><div class="card__h"><h2>Хронология</h2>{new()}</div><ol class="tl">{items}</ol>
  <form class="fld" style="margin-top:8px" data-demo-comment><label class="sr-only" for="cm">Комментарий к инциденту</label><textarea class="inp" id="cm" rows="2" style="height:auto;padding:10px 12px" placeholder="Комментарий для команды, видно в хронологии"></textarea></form></div>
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
            ('message-circle', 'MAX', 'Запасной канал, если Telegram недоступен', 'off', '', 'new'), ('smartphone', 'Push в браузере', 'Chrome на рабочем ноутбуке', 'off', 'starter', ''),
            ('slack', 'Slack', 'Не подключен', 'off', '', 'logo'), ('teams', 'Microsoft Teams', 'Не подключен', 'off', '', 'logo'),
            ('bitrix24', 'Битрикс24', 'Не подключен', 'off', '', 'logo'), ('pagerduty', 'PagerDuty', 'Не подключен', 'off', '', 'logo'),
            ('code', 'Вебхуки', 'POST на ваш адрес с подписью HMAC', 'off', 'pro', ''), ('discord', 'Discord', 'Не подключен', 'off', '', 'logo')]


def v_watch():
    rows = [('shop-romashka.ru', 'SSL, Let’s Encrypt', '07.01.2027', 23, 'wr'), ('romashka-blog.ru', 'SSL, Let’s Encrypt', '18.02.2027', 65, 'up'),
            ('shop-romashka.ru', 'Домен, RU-CENTER', '28.02.2027', 75, 'up'), ('romashka.ru', 'Домен, REG.RU', '12.01.2027', 28, 'wr'),
            ('api.shop-romashka.ru', 'SSL, GlobalSign', '30.09.2027', 289, 'up')]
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
<div class="tb"><div class="seg" role="group" aria-label="Период"><button type="button" aria-pressed="false">7 дней</button><button type="button" aria-pressed="true">30 дней</button><button type="button" aria-pressed="false">Квартал</button><button type="button" aria-pressed="false">Год</button></div><span class="mut">Мониторы: группа «Магазин», 5</span></div>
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
  <div class="ai-src"><a href="#">Проверки 14.12, 18:35–19:00</a><a href="#">Заголовки ответа</a></div><p class="note">Пример ответа. Каждый вывод ссылается на проверку, из которой он сделан.</p></div></div>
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
<div class="bn bn--warn" data-show="trial">{ico("clock")}<div class="bn__t"><b>Пробный «Штурман» закончится через 3 дня, 18 декабря</b>После этого останутся 10 мониторов, проверка раз в 5 минут и история 14 дней. Остальные мониторы встанут на паузу, данные сохранятся.</div><div class="bn__a">{btn("Оплатить «Штурман»", "btn--primary btn--sm")}</div></div>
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
  <div class="card" data-show="starter pro business overdue"><div class="card__h"><h2>Способ оплаты</h2></div><ul class="slist">{setrow("Карта •• 4242", "Robokassa, автопродление", btn("Сменить", "btn--sec btn--sm", "", demo_t("откроется страница Robokassa")))}{setrow("Счет для юрлица", "оплата по счету, закрывающие документы в ЭДО", btn("Реквизиты", "btn--sec btn--sm", "", demo_t("форма реквизитов")))}{setrow("Криптовалюта", "CryptoCloud, без автопродления", btn("Оплатить", "btn--ghost btn--sm", "", demo_t("откроется CryptoCloud")))}</ul></div>
  <div class="card card--flat" data-show="starter pro business"><p class="card__p">Отменить продление можно в любой момент: тариф доработает до конца оплаченного месяца.</p><p class="u-mt8">{go("cancel", "Отменить продление")}</p></div>
</div></div>
<div class="sec" data-show="starter pro business overdue">{tcard("История платежей", ["Дата", "Тариф", "Период", "Сумма", "Статус", ""], [("15.12.2026", "Штурман", "месяц", "1 490 ₽", pl("Оплачен", "up"), lnk_t("Чек", "чек скачан")), ("15.11.2026", "Штурман", "месяц", "1 490 ₽", pl("Оплачен", "up"), lnk_t("Чек", "чек скачан")), ("12.10.2026", "Штурман", "месяц", "1 490 ₽", pl("Отклонен банком", "dn"), ""), ("15.09.2026", "Пионер", "месяц", "490 ₽", pl("Оплачен", "up"), lnk_t("Чек", "чек скачан"))], r=(3,))}</div>'''


def v_settings():
    t = set_tabs()
    return ph('Настройки', 'Профиль, вход и безопасность, язык и время, письма.') + tabs_open('set', 'Разделы настроек', t) + t[0][2] + tabs_close('set', t)


def v_products():
    grp = {'obs': 'Наблюдение', 'assets': 'Активы и безопасность', 'data': 'Данные и рост'}
    out = ''
    for g, gn in grp.items():
        cards = ''.join(f'<a class="prod" href="?view=prod&amp;p={p[0]}" data-go="prod" data-p="{p[0]}"><span class="prod__h">{ico(p[1])}{e(p[2])}</span><p>{e(p[4])}</p>'
                        f'<span class="prod__f">{"<span class=" + chr(34) + "pill pill--wr" + chr(34) + ">Не было в меню</span>" if "нигде" in p[6] else ""}</span></a>' for p in PRODUCTS if p[5] == g)
        out += f'<section class="sec"><div class="sec__h"><h2>{gn}</h2></div><div class="grid g3">{cards}</div></section>'
    return ph('Все продукты', 'Все, что есть в кабинете, на одном экране. Включенные продукты закрепляются в боковом меню.') + out


def v_map():
    rows = [
        ('Лента сигналов /signals', 'Ссылка только внутри карточки реестра на главной', 'Наблюдение → Лента сигналов', 'lost'),
        ('Правила оповещений /rules', 'Ссылка только внутри карточки реестра', 'Уведомления → Правила', 'lost'),
        ('Журнал вебхуков /webhook-logs', 'Только поиск по сайту, карточка вела на /monitor-logs', 'API и вебхуки → Журнал доставки', 'lost'),
        ('Наблюдения за проверками', 'Своей страницы нет: список и удаление только на странице инструмента', 'Сроки и наблюдения', 'lost'),
        ('Обходы сайта /crawls', 'Только из реестра и синтетики', 'Активы → Обходы сайта', 'lost'),
        ('Компоненты статус-страницы', 'Только кнопкой в настройках статус-страницы', 'Статус-страницы → Компоненты', 'moved'),
        ('Доступность, Защита бренда, Внешняя поверхность, Агентная торговля', 'Только в публичном меню «Инструменты»', 'Все продукты', 'lost'),
        ('AI Search Auditor, Revenue Guard', 'Нигде, страницы-сироты', 'Все продукты', 'lost'),
        ('Agency Leads /leads', 'Карточка на главной, в меню нет', 'Все продукты', 'moved'),
        ('Каналы уведомлений', '14 вкладок в «Интеграциях» плюс «#notif» в настройках', 'Уведомления: каналы, правила, тихие часы', 'moved'),
        ('API-ключи', 'Вкладка в «Интеграциях», ссылка меню с неверным #api-keys', 'API и вебхуки', 'moved'),
        ('Мастер нового сайта', '«Добавить монитор» вел на ?action=new, параметр не читается', 'Добавить: адрес → набор проверок', 'new'),
        ('Сроки SSL и доменов', 'Полоска на главной при сроке меньше 30 дней', 'Сроки и наблюдения: таблица всех сроков', 'new'),
        ('Напоминание о продлении тарифа', 'Только письмо за 3 дня', 'Тариф и оплата, баннер и меню аккаунта', 'new'),
    ]
    lab = {'lost': ('pill--wr', 'Было потеряно'), 'moved': ('', 'Собрано в одно место'), 'new': ('pill--new', 'Новое')}
    t = ''.join(f'<tr><td><b>{a}</b></td><td class="mut">{b}</td><td>{c}</td><td><span class="pill {lab[s][0]}">{lab[s][1]}</span></td></tr>' for a, b, c, s in rows)
    return f'''{ph('Карта разделов', 'Для согласования: что в текущем кабинете было трудно найти и куда оно переехало в концепте. Подробности со ссылками на код — в README.')}
<div class="tbl-w"><table class="tbl"><thead><tr><th>Что</th><th>Как сейчас</th><th>Где в концепте</th><th>Итог</th></tr></thead><tbody>{t}</tbody></table></div>
<section class="sec grid g2"><div class="card"><div class="card__h"><h2>Шапка кабинета</h2></div><p class="card__p">Вместо маркетинговой шапки сайта: рабочее пространство, поиск и команды по Ctrl+K, состояние мониторов, «Добавить», уведомления, справка и аккаунт. Логотип ведет на сайт.</p></div>
<div class="card"><div class="card__h"><h2>Подвал кабинета</h2></div><p class="card__p">Одна строка: состояние самого enterno.io, документация, поддержка, что нового, IP мониторинга. Большой подвал с SEO-ссылками остается на сайте.</p></div></section>'''


def v_kit():
    def row(label, items):
        return f'<div class="kit"><p class="kit__l">{label}</p><div class="kit__r">{items}</div></div>'
    b = lambda cls, st, lab='Сохранить', extra='': f'<button type="button" class="btn {cls} {st}" {extra}>{lab}</button>'
    states = [('', 'обычная'), ('is-hover', 'наведение'), ('is-focus', 'фокус с клавиатуры'), ('is-active', 'нажатие'), ('is-loading', 'загрузка'), ('', 'недоступна')]
    def brow(cls, lab):
        return ''.join(f'<span class="kit__c">{b(cls, st, lab, "disabled" if n == "недоступна" else ("aria-busy=" + chr(34) + "true" + chr(34) if st == "is-loading" else ""))}<small>{n}</small></span>' for st, n in states)
    return f'''{ph('Элементы и состояния', 'Из чего собран кабинет: одна система кнопок, полей, меток и подсказок. Каждое состояние нарисовано, чтобы разработчик не придумывал его сам.')}
<section class="card">{row('Основная кнопка: одна на экран, главное действие', brow('btn--primary', 'Создать монитор'))}
{row('Второстепенная: остальные действия', brow('btn--sec', 'Проверить сейчас'))}
{row('Тихая и опасная', f'<span class="kit__c">{b("btn--ghost", "", "Отмена")}<small>тихая</small></span><span class="kit__c">{b("btn--danger", "", "Удалить")}<small>опасная, всегда с подтверждением</small></span><span class="kit__c">{b("btn--sec btn--sm", "", "Тест")}<small>малая, в строках и карточках</small></span><span class="kit__c"><button type="button" class="ibtn" aria-label="Действия" data-tip="Иконка без подписи всегда с подсказкой">{ico("more-horizontal")}</button><small>иконка + подсказка</small></span>')}</section>
<section class="card sec"><div class="grid g2"><div>
{row('Поле: обычное, с подсказкой, с ошибкой, недоступное', f'<div class="kit__f"><label class="fld"><span>Адрес</span><input class="inp" placeholder="shop-romashka.ru"><small>Можно без https://</small></label><label class="fld"><span>Адрес</span><input class="inp" value="shop romashka" aria-invalid="true" aria-describedby="kit-e"><span class="fld__err" id="kit-e">{ico("alert-triangle", "ico ico--sm")}В адресе пробел. Пример: shop-romashka.ru</span></label><label class="fld"><span>Тариф</span><input class="inp" value="Штурман" disabled></label></div>')}
</div><div>
{row('Флажок, переключатель, выбор', f'<label class="kit__c"><input type="checkbox" checked> включено</label><label class="kit__c"><input type="checkbox"> выключено</label><label class="kit__c"><input type="checkbox" disabled> недоступно</label><label class="kit__c"><input type="radio" name="kr" checked> один</label><label class="kit__c"><input type="radio" name="kr"> из</label><span class="kit__c"><button type="button" class="sw" role="switch" aria-checked="true" aria-label="Пример переключателя"></button></span>')}
{row('Метки состояния: цвет + точка + слово, не только цвет', f'<span class="pill pill--up"><span class="dot dot--up"></span>Работает</span><span class="pill pill--wr"><span class="dot dot--wr"></span>Медленно</span><span class="pill pill--dn"><span class="dot dot--dn"></span>Не отвечает</span><span class="pill">На паузе</span>{new()}{lock("pro", "span")}')}
</div></div></section>
<section class="sec"><div class="sec__h"><h2>Подсказки: от легкой к заметной</h2></div><div class="grid g2">
<div class="card"><p class="kit__l">1. Подсказка у термина и иконки — по наведению, фокусу и касанию</p><p class="card__p" style="margin-top:8px">Доступность {qi("Доступность", "Доля успешных проверок. 99,9% за 30 дней — это 43 минуты простоя.")} и {term("частичный сбой", "Сайт не отвечает из одной страны, а из других работает. Ночью о нем не будим.")} в тексте.</p>
<p class="kit__l" style="margin-top:16px">2. Пояснение под полем — всегда видно, читается с полем</p><p class="kit__l" style="margin-top:16px">3. Совет по месту — закрывается и больше не появляется</p>{hint("kit-demo", "Совет.", "Появляется там, где помогает прямо сейчас, и не возвращается после закрытия.")}</div>
<div class="card"><p class="kit__l">4. Уведомление после действия, с отменой</p><div class="toast toast--demo is-on">{ico("circle-check")}<span>old.romashka.ru на паузе</span><button type="button" class="toast__a">Отменить</button></div>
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


def chk(label, on=False, dis=False):
    return f'<label><input type="checkbox"{" checked" if on else ""}{" disabled" if dis else ""}> {label}</label>'


def code(txt, lang=''):
    return f'<pre class="code" tabindex="0" aria-label="Пример кода{", " + lang if lang else ""}"><code>{e(txt)}</code></pre>'


def tlx(items):
    """Хронология: (время, класс, заголовок, подпись)."""
    return '<ul class="tl">' + ''.join(f'<li><span class="tl__tm">{t}</span><div class="tl__b {c}"><b>{h}</b>{f"<small>{s}</small>" if s else ""}</div></li>' for t, c, h, s in items) + '</ul>'


def demo_t(text):
    return f'data-toast="Демо: {text}"'


def lnk_t(label, text):
    return f'<a class="lnk" href="#" {demo_t(text)}>{label}</a>'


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
    return f'''{ph('Cron-задачи', 'Задание по расписанию шлет сигнал на ваш адрес. Сигнал не пришел вовремя — приходит тревога.', btn("Новая задача", "btn--primary", "plus", demo_t("форма: название, расписание cron или интервал, допуск, каналы")), crumb=go("products", "Все продукты", ""))}
<div class="grid g3">{kp("Задач", "4", "3 активны, 1 на паузе")}{kp("Отчитываются вовремя", "2 из 3", "за последние сутки")}{kp("Молчит", "1", "Бэкап базы: тишина 26 ч", "dn-t")}</div>
<div class="sec">{tcard("Задачи", ["Задача", "Расписание", "Последний сигнал", "Допуск", "Состояние"], rows, btn("CSV", "btn--sec btn--sm", "download", demo_t("список задач скачан")))}</div>
<div class="grid g-main sec"><div class="card"><div class="card__h"><h2>Как подключить</h2><span class="mut">адрес задачи «Ночная выгрузка 1С»</span></div>
<div class="copyrow"><input class="inp mono grow" readonly value="{url}" aria-label="Адрес для сигнала">{btn("Скопировать", "btn--sec btn--sm", "copy", 'data-toast="Адрес скопирован"')}</div>
{tabs_open("hb", "Примеры вызова", tabs)}{tabs[0][2]}{tabs_close("hb", tabs)}</div>
{card("Три шага", how)}</div>'''


def p_synthetics():
    rows = [('<b>Оформление заказа</b><br><span class="mut">браузер, 6 шагов</span>', stx('dn', 'Упала на шаге 4'), '14:05, Москва', '15 мин', sw("Проверка «Оформление заказа»", True)),
            ('<b>Вход в личный кабинет</b><br><span class="mut">браузер, 3 шага</span>', stx('up', 'Прошла за 4,2 с'), '14:10, Москва', '15 мин', sw("Проверка «Вход»", True)),
            ('<b>API: статус заказа</b><br><span class="mut">GET /v2/orders/test</span>', stx('up', '200, $.status = ok'), '14:12, Франкфурт', '1 мин', sw("Проверка «API статус заказа»", True)),
            ('<b>Поиск по каталогу</b><br><span class="mut">браузер, 2 шага</span>', stx('pz', 'Не проверялась'), '—', '1 ч', sw("Проверка «Поиск»"))]
    steps = [('ok', 'Открыть shop-romashka.ru', '0,9 с'), ('ok', 'Найти «ромашка 50 мл» и открыть товар', '1,4 с'), ('ok', 'Нажать «В корзину»', '0,6 с'),
             ('dn', 'Перейти в корзину: ждали кнопку «Оформить заказ», ее нет 10 с', 'таймаут'), ('pz', 'Заполнить контакты', 'не выполнялся'), ('pz', 'Дойти до оплаты', 'не выполнялся')]
    st = ''.join(f'<li class="is-{c}"><span class="steps__n" aria-hidden="true"></span><span><b>{t}</b><span>{d}</span></span></li>' for c, t, d in steps)
    run = f'''<div class="card card--bad"><div class="card__h"><h2>Прогон в 14:05: «Оформление заказа» упала</h2><div class="card__a">{btn("Повторить сейчас", "btn--sec btn--sm", "refresh-cw", 'data-load="Повторный прогон: снова шаг 4, кнопки нет"')}{btn("Принять", "btn--sec btn--sm", "check", demo_t("сбой принят, тревога не повторится до следующего прогона"))}</div></div>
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
    t = [('list', 'Проверки', ''), ('run', 'Последний сбой', run), ('env', 'Окружения и секреты', f'<div class="card card--tbl"><div class="card__h"><h2>Окружения</h2>{btn("Новое окружение", "btn--sec btn--sm", "plus", demo_t("форма: название, переменные, секреты"))}</div>{env}<p class="note pad">Секреты хранятся зашифрованными и не показываются после сохранения. В отчетах и снимках экрана поля с секретами закрашены.</p></div>'), ('new', 'Новая проверка', form)]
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
    rows = [('<a class="lnk" href="#" data-tab="tb-reg-card">shop-romashka.ru</a>', 'Сайт', pl('Высокая', 'dn'), '<span class="wr-t">SSL 23 дня</span>', '6', '2', 'HSTS пропал, сегодня'),
            ('api.shop-romashka.ru', 'API', pl('Высокая', 'dn'), 'SSL 289 дн.', '3', '0', '—'),
            ('romashka-blog.ru', 'Сайт', pl('Средняя', 'wr'), 'SSL 65 дн.', '3', '1', 'Server: nginx/1.26, вчера'),
            ('romashka.ru', 'Домен', pl('Средняя', 'wr'), '<span class="wr-t">домен 28 дн.</span>', '2', '1', 'MX сменился, вчера'),
            ('cdn.shop-romashka.ru', 'Сервис', pl('Низкая'), '—', '1', '0', '—'),
            ('mail.shop-romashka.ru', 'Сервис', pl('Средняя', 'wr'), '—', '1', '0', '—')]
    know = '<dl class="dl"><dt>IP</dt><dd class="mono">185.12.••.40, Москва</dd><dt>Сервер</dt><dd>nginx/1.26</dd><dt>SSL</dt><dd class="wr-t">Let’s Encrypt, до 07.01.2027</dd><dt>Домен</dt><dd>RU-CENTER, до 28.02.2027</dd><dt>DNS</dt><dd>NS Яндекса, MX Яндекса</dd><dt>Владелец</dt><dd>Борис, ответственный за сайт</dd></dl>'
    chron = tlx([('16.12', 'wr', 'Пропал заголовок HSTS', 'после выкладки в 11:32'), ('14.12', '', 'Обновлен сертификат промежуточного центра', 'цепочка в порядке'),
                 ('02.12', 'ok', 'Добавлен монитор /checkout', 'Анна'), ('21.11', 'dn', 'Сбой TLS 3 минуты', 'промежуточный сертификат не отдавался')])
    rel = '<ul class="att">' + ''.join(f'<li><span class="att__ic">{ico(i)}</span><span class="att__t"><b>{a}</b><span>{b}</span></span></li>' for i, a, b in [
        ('code', 'api.shop-romashka.ru', 'API корзины, зависит от сайта'), ('globe', 'romashka.ru', 'основной домен'), ('server', 'cdn.shop-romashka.ru', 'картинки и скрипты')]) + '</ul>'
    cardv = f'''<div class="ph ph--sub"><div><h2>shop-romashka.ru</h2><p class="ph__p">Сайт · критичность высокая · 6 проверок · ответственный Борис</p></div><div class="ph__a">{btn("Изменить", "btn--sec btn--sm", "pencil")}{go("monitor", "Мониторы актива", "btn btn--sec btn--sm")}</div></div>
<div class="grid g3">{card("Что мы знаем сейчас", know)}{card("Хроника", chron)}{card("Связанные активы", rel)}</div>'''
    t = [('all', 'Все активы <span class="cnt">6</span>', ''), ('card', 'Карточка: shop-romashka.ru', cardv)]
    return f'''{ph('Реестр активов', 'Все сайты, поддомены и сервисы компании в одном списке: что проверяется, у кого истекает срок, что менялось.', btn("Добавить актив", "btn--primary", "plus", demo_t("форма: адрес, тип, критичность, ответственный")), crumb=go("products", "Все продукты", ""))}
<div class="tb"><label class="inp inp--s grow">{ico("search")}<span class="sr-only">Найти актив</span><input type="search" placeholder="Адрес или ответственный"></label>{sel(["Любая критичность", "Высокая", "Средняя", "Низкая"], "Критичность")}{sel(["Все типы", "Сайты", "API", "Домены", "Сервисы"], "Тип")}{sel(["Любой срок", "Истекает за 30 дней", "Истекает за 7 дней"], "Срок")}</div>
{tabs_open("reg", "Реестр", t)}{tcard("Активы", ["Актив", "Тип", "Критичность", "Ближайший срок", "Проверок", "Изменений за неделю", "Последнее изменение"], rows, r=(4, 5))}{tabs_close("reg", t)}'''


def p_domains():
    rows = [('<b>romashka.ru</b>', 'REG.RU', '12.01.2027', stx('wr', '28 дн.'), 'NS Яндекса', '3'),
            ('<b>shop-romashka.ru</b>', 'RU-CENTER', '28.02.2027', stx('up', '75 дн.'), 'NS Яндекса', '6'),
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
    return f'''{ph('Производительность', 'Скорость ключевых страниц по расписанию: телефон и компьютер, оценка и Web Vitals.', btn("Проверить сейчас", "btn--sec", "refresh-cw", 'data-load="Главная, телефон: 63 из 100, LCP 3,0 с"') + btn("Добавить страницу", "btn--primary", "plus", demo_t("форма: адрес страницы, устройство, частота")), crumb=go("products", "Все продукты", ""))}
<div class="tb">{sel(["shop-romashka.ru", "romashka-blog.ru"], "Сайт")}<div class="seg" role="group" aria-label="Устройство"><button type="button" aria-pressed="true">Телефон</button><button type="button" aria-pressed="false">Компьютер</button></div><span class="mut">Проверка каждые 6 часов из Москвы</span></div>
<div class="grid g4">{kp("Оценка главной " + qi("Оценка", "Lighthouse от 0 до 100. 90 и выше — хорошо, 50–89 — нужно улучшать, ниже 50 — плохо."), '62 <span class="mut kpi__of">из 100</span>', '<span class="dn-t">−8 за неделю</span>', "wr-t")}
{kp("LCP " + qi("LCP", "Время, за которое показывается самый крупный элемент страницы. Хорошо — до 2,5 с."), "3,1 с", "хорошо до 2,5 с", "wr-t")}{kp("INP " + qi("INP", "Задержка реакции на действие посетителя. Хорошо — до 200 мс."), "240 мс", "хорошо до 200 мс", "wr-t")}{kp("CLS " + qi("CLS", "Насколько сдвигается макет при загрузке. Хорошо — до 0,1."), "0,04", "хорошо до 0,1", "up-t")}</div>
<div class="grid g-main sec">{tcard("Страницы", ["Страница", "Телефон", "Компьютер", "LCP", "За неделю"], rows, r=(1, 2, 3))}{card("Что ускорит главную", rec + '<p class="note">Из отчета Lighthouse 16.12, 12:00. ' + lnk_t("Полный отчет", "откроется полный отчет Lighthouse") + '</p>')}</div>'''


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
{tcard("Проверки", ['<span class="sr-only">Выбор</span>', "Дата", "Инструмент", "Адрес", "Итог", "Время", ""], rows, r=(5,), note="Хранится " + k("hist", 14) + " дней по тарифу. Отметьте две проверки одного адреса, чтобы увидеть, что изменилось.")}'''


def p_aivis():
    rows = [('<b>«где купить косметику ромашка»</b>', '3 из 4', '<span class="up-t">+1</span>', 'YandexGPT, GigaChat, DeepSeek'),
            ('<b>«натуральный крем для рук отзывы»</b>', '1 из 4', 'без изменений', 'GigaChat'),
            ('<b>«интернет-магазин косметики доставка»</b>', '0 из 4', '<span class="dn-t">−1</span>', '—')]
    return f'''{ph('AI-видимость', 'Упоминают ли ваш бренд ответы нейросетей на вопросы покупателей.', btn("Новый проект", "btn--primary", "plus", demo_t("форма: домен, бренд, 5–20 вопросов покупателей")), crumb=go("products", "Все продукты", ""))}
<div class="tb">{sel(["Проект: Ромашка", "Проект: Блог"], "Проект")}<span class="mut">Опрос раз в неделю, 4 нейросети, 12 вопросов</span></div>
<div class="grid g3">{kp("Доля упоминаний", "33%", '<span class="up-t">+8 п. за месяц</span>')}{kp("Вопросов с упоминанием", "4 из 12")}{kp("Чаще всего рядом", "natura-shop.ru", "конкурент в 7 ответах")}</div>
<div class="sec">{tcard("Вопросы", ["Вопрос", "Упоминаний", "За неделю", "Где упомянули"], rows, note="Пример. Ответы нейросетей меняются, поэтому считаем долю за несколько опросов, а не один ответ.")}</div>'''


def p_seoguard():
    dep = tlx([('16.12, 11:32', 'wr', 'Выкладка: изменилось 3 страницы', 'title главной стал длиннее 70 символов · пропал canonical у /catalog?page=2'),
               ('09.12, 15:10', 'ok', 'Выкладка: без SEO-изменений', '28 страниц проверено'),
               ('02.12, 18:45', 'dn', 'Выкладка: robots закрыл /blog', 'Disallow: /blog — исправлено через 40 минут')])
    pins = tbl(["Страница", "title", "canonical", "robots"], [('/', '<span class="wr-t">изменен</span>', 'на месте', 'index'), ('/catalog', 'на месте', '<span class="dn-t">пропал</span>', 'index'), ('/checkout', 'на месте', 'на месте', 'noindex')])
    upd = '<ul class="att">' + ''.join(f'<li><span class="att__t"><b>{a}</b><span>{b}</span></span></li>' for a, b in [('Яндекс: обновление поисковой базы', '13.12'), ('Google: базовое обновление', '04.12 — 18.12')]) + '</ul>'
    return f'''{ph('Контроль SEO-регрессий', 'После каждой выкладки сравниваем title, description, canonical и robots ключевых страниц.', btn("Добавить сайт", "btn--primary", "plus", 'data-min="pro" data-why="Контроль SEO-регрессий"'), crumb=go("products", "Все продукты", ""))}
<div class="bn bn--info" data-min="pro" data-why="Контроль SEO-регрессий">{ico("lock")}<div class="bn__t"><b>Входит в тариф «Штурман» и выше</b>Ниже пример по магазину.</div><div class="bn__a">{lock("pro")}</div></div>
<div class="grid g-main">{card("Выкладки", dep, sel(["shop-romashka.ru"], "Сайт"))}<div class="stack">{card("Закрепленные страницы", pins, btn("Добавить", "btn--sec btn--sm", "plus", demo_t("страница закреплена")), "card--tbl")}{card("Обновления поисковиков за 30 дней", upd)}</div></div>'''


def p_radar():
    feed = tlx([('15.12', 'wr', 'natura-shop.ru снизил цены в каталоге', '42 товара, в среднем −12%'),
                ('13.12', '', 'natura-shop.ru: новая страница «Доставка за 2 часа»', '/express'),
                ('10.12', '', 'eco-romashka.ru сменил title главной', '«Натуральная косметика» → «Органическая косметика с доставкой»')])
    rows = [('<b>natura-shop.ru</b>', '14', '15.12', sw("Следить за natura-shop.ru", True)), ('<b>eco-romashka.ru</b>', '3', '10.12', sw("Следить за eco-romashka.ru", True))]
    return f'''{ph('Радар конкурентов', 'Что меняют конкуренты: цены, страницы, тексты, скорость.', btn("Добавить конкурента", "btn--primary", "plus", 'data-min="business" data-why="Радар конкурентов"'), crumb=go("products", "Все продукты", ""))}
<div class="bn bn--info" data-min="business" data-why="Радар конкурентов">{ico("lock")}<div class="bn__t"><b>Радар входит в тариф «Капитан»</b>Ниже пример с двумя конкурентами магазина.</div><div class="bn__a">{lock("business")}</div></div>
<div class="grid g-main">{card("Что изменилось", feed)}{tcard("Конкуренты", ["Сайт", "Изменений", "Последнее", "Следить"], rows, r=(1,))}</div>'''


def p_ct():
    rows = [('*.romashka.ru', 'Let’s Encrypt R11', '16.12, 09:12', pl('Неизвестный', 'wr'), btn("Это мы", "btn--sec btn--sm", "", demo_t("сертификат отмечен как свой"))),
            ('shop-romashka.ru', 'Let’s Encrypt R10', '08.12, 03:00', pl('Автопродление', 'up'), ''),
            ('api.shop-romashka.ru', 'GlobalSign', '30.09, 12:40', pl('Свой', 'up'), '')]
    return f'''{ph('Слежение за сертификатами ' + pl('бета', 'new'), 'Новые сертификаты на ваши домены в публичных журналах Certificate Transparency. Чужой сертификат — повод проверить, кто его выпустил.', btn("Добавить домен", "btn--primary", "plus", demo_t("домен добавлен в слежение")), crumb=go("products", "Все продукты", ""))}
{tcard("Новые сертификаты", ["Домен", "Кто выпустил", "Когда", "Чей", ""], rows, note="Проверяем журналы каждые 15 минут. Свои центры сертификации можно отметить, чтобы не получать о них уведомления.")}'''


PROD_FN = {'heartbeat': p_heartbeat, 'synthetics': p_synthetics, 'signals': p_signals, 'registry': p_registry, 'domains': p_domains,
           'crawls': p_crawls, 'performance': p_performance, 'rum': p_rum, 'history': p_history, 'ai-visibility': p_aivis,
           'seo-guard': p_seoguard, 'radar': p_radar, 'ct-watch': p_ct}

# Что видит новый аккаунт на экране продукта: иконка, заголовок, текст, действие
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
    'radar': ('Конкурентов пока нет', 'Добавьте сайты конкурентов: сообщим, когда у них меняются страницы, цены или появляются сбои.', 'Добавить конкурента'),
}


def prod_view(key, html):
    """Экран продукта: у нового аккаунта вместо примера — пустое состояние с первым действием."""
    head, rest = html.split('<!--/ph-->', 1)
    if key not in PEMPTY:
        return head + rest
    t, d, a = PEMPTY[key]
    act = btn(a, 'btn--primary btn--sm', 'plus', demo_t(a.lower())) if a else go('overview', 'К первым шагам', 'btn btn--primary btn--sm')
    return f'{head}<div class="empty" data-show="new"><h2>{ico(PROD[key][1])} {t}</h2><p>{d}</p>{act}</div><div data-show="{USED}">{rest}</div>'


# ── третий проход: страницы, которых не было в концепте ──
def v_logs():
    ok, dn, wr = pl('200', 'up'), pl('502', 'dn'), pl('200, медленно', 'wr')
    rows = [('14:13:02', 'api.shop-romashka.ru', 'Москва', dn, '0,2 с', '<span class="dn-t">Bad Gateway</span>'), ('14:13:01', 'api.shop-romashka.ru', 'Франкфурт', dn, '0,2 с', '<span class="dn-t">Bad Gateway</span>'),
            ('14:12:40', 'romashka-blog.ru', 'Москва', wr, '2,1 с', 'дольше 2 с'), ('14:12:10', 'shop-romashka.ru', 'Москва', ok, '0,4 с', '—'),
            ('14:11:58', 'cdn.shop-romashka.ru', 'Москва', pl('ping', 'up'), '18 мс', '—'), ('14:11:30', 'mail.shop-romashka.ru:587', 'Франкфурт', pl('порт открыт', 'up'), '34 мс', '—')]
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
    ips = [('Москва', '192.0.2.11', '2001:db8:11::1'), ('Москва', '192.0.2.12', '2001:db8:12::1'), ('Санкт-Петербург', '192.0.2.27', '—'),
           ('Франкфурт', '198.51.100.34', '2001:db8:34::1'), ('Нью-Йорк', '198.51.100.19', '—'), ('Сингапур', '203.0.113.8', '—')]
    lst = '\n'.join(a for _, a, _ in ips)
    return f'''{ph('IP-адреса мониторинга', 'Откуда приходят проверки. Добавьте адреса в белый список файрвола или защиты от ботов, чтобы проверки не блокировались. Адреса в концепте условные.', btn("Скопировать все IPv4", "btn--primary", "copy", 'data-toast="6 адресов скопированы"') + f'{btn("Список в .txt", "btn--sec", "download", demo_t("скачается файл со всеми адресами"))}')}
{hint("ips-why", "Почему проверки иногда видят 403.", "Защита от ботов может принять робота за атаку. Если монитор показывает 403 или капчу, а сайт работает, добавьте эти адреса в исключения.")}
<div class="grid g-main">{tcard("Адреса", ["Точка", "IPv4", "IPv6"], [(a, f'<span class="mono">{b}</span>', f'<span class="mono">{c}</span>') for a, b, c in ips], note="Адреса в концепте вымышленные. Список меняется редко, о новых адресах напишем за 14 дней.")}
<div class="stack">{card("Как отличить наши запросы", '<dl class="dl"><dt>User-Agent</dt><dd class="mono">EnternoBot/2.0 (+https://enterno.io/bot)</dd><dt>Заголовок</dt><dd class="mono">X-Enterno-Check: 1</dd><dt>Проверки</dt><dd>HTTP, SSL, порт, ping, DNS</dd></dl>')}
{card("Для nginx", code("# enterno.io\n" + "\n".join(f"allow {a};" for _, a, _ in ips), "nginx"))}</div></div>'''


def v_cancel_paid():
    reasons = ['Дорого', 'Мало пользуюсь', 'Не хватает функций', 'Перехожу на другой сервис', 'Нужно на время', 'Другое']
    r = ''.join(f'<label><input type="radio" name="why"{" checked" if i == 1 else ""}> {t}</label>' for i, t in enumerate(reasons))
    return f'''{ph('Отменить продление', 'Тариф «' + k("plan", "Штурман") + '» доработает до 15 января 2027. Мониторы и история сохранятся.', '', crumb=go("billing", "Тариф и оплата", ""))}
<div class="steps-h" role="group" aria-label="Шаг 1 из 2"><span class="is-on" aria-current="step">1. Причина</span><span>2. Подтверждение</span></div>
<div class="grid g-main"><form class="card" data-demo-save="Демо: автопродление отключено"><div class="card__h"><h2>Почему отменяете?</h2><span class="mut">необязательно</span></div>
<fieldset class="pick"><legend class="sr-only">Причина</legend><div class="pick__g pick__g--col">{r}</div></fieldset>
{fld("Что могли бы сделать лучше", '<textarea class="inp" rows="3" placeholder="Например, нужен отчет для клиентов с логотипом"></textarea>')}
<div class="card__f">{go("billing", "Оставить тариф", "btn btn--sec btn--sm")}{btn("Отменить продление", "btn--danger btn--sm", "", demo_t("продление отменено, тариф работает до 15 января"))}</div></form>
<div class="stack">{card("Вместо отмены", '<ul class="att">' + ''.join(f'<li><span class="att__ic">{ico(i)}</span><span class="att__t"><b>{a}</b><span>{b}</span></span>{x}</li>' for i, a, b, x in [
        ('pause', 'Пауза на 1–3 месяца', 'мониторы встанут, оплата не спишется, настройки сохранятся', btn("Поставить на паузу", "btn--sec btn--sm", "", demo_t("тариф на паузе до 15 марта"))),
        ('trending-down', 'Тариф дешевле', '«Пионер» за 490 ₽: 75 мониторов, проверка раз в 3 минуты', go("billing", "Сравнить", "btn btn--sec btn--sm")),
        ('percent', 'Скидка 30% на 3 месяца', 'если причина в цене', btn("Получить скидку", "btn--sec btn--sm", "", demo_t("скидка 30% применится к трем следующим платежам")))]) + '</ul>')}
{card("Что будет после 15 января", '<ul class="pack"><li>' + ico("circle-check") + '10 мониторов продолжат работать на «Разведчике»</li><li>' + ico("circle-check") + 'Остальные встанут на паузу, их можно включить после оплаты</li><li>' + ico("circle-check") + 'История старше 14 дней скроется, но не удалится 90 дней</li></ul>')}</div></div>'''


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


# Продукты без своего экрана: первый вход в продукт, а не заглушка
PINTRO = {
    'attack-surface': (['Поддомены из DNS и журналов сертификатов', 'Открытые порты и сервисы с версиями', 'Что появилось за неделю'], 'pro', 'Адрес домена', 'Найти поддомены'),
    'brand-protect': (['Похожие домены: опечатки, другие зоны, дефисы', 'Есть ли на них сайт, почта и сертификат', 'Новые регистрации каждый день'], 'pro', 'Ваш домен', 'Найти похожие'),
    'accessibility': (['Контраст, подписи к полям и картинкам, клавиатура', 'Ошибки по WCAG 2.2 с указанием элемента', 'Повтор после каждой выкладки'], '', 'Адрес страницы', 'Проверить страницу'),
    'agent-commerce': (['Видит ли ИИ-агент цену, наличие и доставку', 'Разметка товаров и открытость каталога', 'Можно ли дойти до оплаты без человека'], 'pro', 'Адрес магазина', 'Проверить магазин'),
    'revenue-guard': (['Корзина, оплата и формы заявок проверяются отдельно', 'Сколько денег под угрозой при сбое', 'Тревога раньше, чем просядут продажи'], 'business', 'Адрес магазина', 'Подключить'),
    'ai-search-auditor': (['Читают ли поисковые нейросети ваш сайт', 'robots, llms.txt и разметка', 'Что исправить, чтобы вас цитировали'], '', 'Адрес сайта', 'Начать аудит'),
    'leads': (['Сайты с ошибками SSL, скорости и доступности', 'Готовый отчет для первого письма клиенту', 'Фильтр по городу и отрасли'], 'business', 'Город или отрасль', 'Найти сайты'),
}


def v_prod():
    cards = ''
    for key, (pts, mn, lab, act) in PINTRO.items():
        p = PROD[key]
        lk = f'<div class="bn bn--info" data-min="{mn}" data-why="{e(p[2])}">{ico("lock")}<div class="bn__t"><b>Входит в тариф «{PLAN_OF[mn]}» и выше</b>Проверить один адрес можно и сейчас, мониторинг и история — по тарифу.</div><div class="bn__a">{lock(mn)}</div></div>' if mn else ''
        li = ''.join(f'<li>{ico("circle-check")}{t}</li>' for t in pts)
        cards += f'''<div data-prod-i="{key}" hidden>{lk}<div class="grid g-main"><form class="card" data-demo-save="Демо: запуск принят, результат появится здесь"><div class="card__h"><h2>Начните с адреса</h2></div>
<div class="first__f">{fld(lab, inp(ph="Например, shop-romashka.ru"))}<button type="submit" class="btn btn--primary">{e(act)}</button></div>
<p class="note">Первый результат будет через 1–3 минуты. Пришлем уведомление, можно закрыть страницу.</p></form>{card("Что покажет", f'<ul class="pack">{li}</ul>')}</div></div>'''
    return f'''{ph('<span data-prod-t>Продукт</span>', '<span data-prod-d></span>', f'<a class="btn btn--sec" data-prod-a href="{SITE}">{ico("external-link", "ico ico--sm")}Справка о продукте</a>', crumb=go("products", "Все продукты", ""))}
{cards}'''


def v_alerts():
    rows = ''
    for key, n, d, on, m, kind in CHANNELS:
        ic = build.logo(key, 20) if kind == 'logo' else ico(key)
        mm = f' data-min="{m}"' if m else ''
        right = (f'<span class="pill pill--up">Подключен</span>{btn("Тест", "btn--sec btn--sm", "", f"data-load=\"Тестовое уведомление отправлено в {n}\"")}' if on == 'on'
                 else f'{lock(m) if m else ""}{new() if kind == "new" else ""}<span class="unlock-only">{btn("Подключить", "btn--sec btn--sm", "", demo_t("откроется подключение " + n))}</span>')
        rows += f'<li class="ch"{mm}><span class="ch__ic">{ic}</span><span class="ch__t"><b>{n}</b><span>{d}</span></span>{right}</li>'
    t_ch = f'''<div class="bn bn--warn">{ico("alert-triangle")}<div class="bn__t"><b>Telegram — единственный мессенджер</b>Если он будет недоступен, тревоги придут только на почту. Добавьте MAX или push в браузере.</div></div>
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
    t = [('ch', 'Каналы <span class="cnt">2</span>', t_ch), ('ru', 'Правила <span class="cnt">3</span>', t_ru), ('q', 'Тихие часы и повторы', t_q)]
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
    new_m = f'''<form class="card" data-demo-save="Демо: сообщение опубликовано"><div class="card__h"><h2>Новое сообщение</h2></div><div class="grid g2 fgrid">{fld("Заголовок", inp("Корзина работает с перебоями"))}{fld("Состояние", sel(["Исследуем", "Нашли причину", "Наблюдаем", "Решено"], "Состояние сообщения"))}</div>
{fld("Текст для клиентов", '<textarea class="inp" rows="3">Часть заказов не оформляется. Уже чиним, следующее обновление в 14:40.</textarea>')}
<fieldset class="pick"><legend>Компоненты</legend><div class="pick__g">{chk("Корзина", True)}{chk("Оплата")}{chk("Сайт")}</div></fieldset>
<div class="card__f">{chk("Отправить подписчикам", True)}<button type="submit" class="btn btn--primary btn--sm">Опубликовать</button></div></form>'''
    page = f'''<div class="grid g-main"><div class="card"><div class="card__h"><h2>status.shop-romashka.ru</h2>{pl("Частичный сбой", "wr")}</div>
<dl class="dl"><dt>Компоненты</dt><dd>Сайт, Корзина и оплата, Почта</dd><dt>Подписчики</dt><dd>214: почта 180, Telegram 34</dd><dt>Сейчас показано</dt><dd>«Корзина работает с перебоями»</dd><dt>Просмотров за 30 дней</dt><dd>3 120</dd></dl>
<div class="card__f"><a class="btn btn--sec btn--sm" href="status-client.html">{ico("external-link", "ico ico--sm")}Открыть страницу</a>{btn("Сообщить о сбое", "btn--primary btn--sm", "megaphone", 'data-tab="tb-st-msg"')}</div></div>
{card("Подписчики", '<p class="card__p">Клиенты подписываются на почту или Telegram и узнают о сбое и восстановлении сами.</p><ul class="lim"><li><span class="lim__r">Почта<b>180</b></span><span class="meter"><i style="width:84%"></i></span></li><li><span class="lim__r">Telegram<b>34</b></span><span class="meter"><i style="width:16%"></i></span></li></ul>', btn("CSV", "btn--sec btn--sm", "download", 'data-min="pro" data-why="Выгрузка подписчиков"'))}</div>'''
    look = f'''<div class="grid g2"><form class="card" data-demo-save><div class="card__h"><h2>Страница</h2></div><div class="grid g2 fgrid">{fld("Заголовок", inp("Ромашка: статус сервисов"))}{fld("Адрес на enterno.io", inp("romashka", cls="mono"), "enterno.io/status/romashka")}
{fld("Цвет акцента", inp("#2e7d32", cls="mono"))}{fld("Язык", sel(["Русский", "English"], "Язык страницы"))}</div>{fld("Описание", '<textarea class="inp" rows="2">Работа сайта, корзины и почты магазина Ромашка.</textarea>')}
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Сохранить</button></div></form>
<div class="card"><div class="card__h"><h2>Брендинг и домен</h2></div><ul class="slist">
{setrow("Логотип", "PNG или SVG до 200 КБ", btn("Загрузить", "btn--sec btn--sm", "download"))}
<li class="srow" data-min="pro"><span class="srow__t"><b>Без подписи Enterno</b><span>убрать «Работает на Enterno.io»</span></span>{lock("pro")}<span class="unlock-only">{sw("Без подписи Enterno", True)}</span></li>
<li class="srow" data-min="business"><span class="srow__t"><b>Свой домен</b><span>status.shop-romashka.ru: CNAME на status.enterno.io</span></span>{lock("business")}<span class="unlock-only">{pl("Подключен", "up")}</span></li>
<li class="srow" data-min="business"><span class="srow__t"><b>Свой CSS</b><span>полностью в стиле сайта</span></span>{lock("business")}</li>
{setrow("Ссылка «Сделано на Enterno»", "приводит к вам новых клиентов по реферальной программе", sw("Ссылка на Enterno", True))}</ul></div></div>'''
    t = [('page', 'Страница', page), ('comp', 'Компоненты', card("Компоненты", tree + '<p class="note">Порядок меняется перетаскиванием. Компонент берет состояние из своих мониторов; худший определяет группу.</p>', btn("Добавить компонент", "btn--sec btn--sm", "plus", demo_t("компонент добавлен")))),
         ('msg', 'Сообщения о сбоях', f'<div class="grid g-main">{card("История", msgs)}{new_m}</div>'), ('look', 'Оформление и домен', look)]
    return f'''{ph('Статус-страницы', 'Публичная страница, где клиенты видят, работает ли сервис, и подписываются на новости о сбоях.', btn("Новая страница", "btn--sec", "plus", demo_t("новая статус-страница создана")))}
{tabs_open("st", "Разделы статус-страницы", t)}{page}{tabs_close("st", t)}'''


def v_api():
    keys = [('<b>Сайт, бейдж статуса</b>', '<span class="mono">ent_••••3f2a</span>', 'monitors:read', 'любой', '38', '5 минут назад'),
            ('<b>CI, создание мониторов</b>', '<span class="mono">ent_••••91c0</span>', 'monitors:write, checks:run', '<span class="mono">203.0.113.0/24</span>', '4', 'вчера')]
    keys = [r + (f'<button type="button" class="ibtn" aria-label="Действия с ключом {r[0][3:-4]}" data-tip="Ротация, выключить, удалить" {demo_t("меню: ротация, выключить, права и IP, удалить")}>{ico("more-horizontal")}</button>',) for r in keys]
    sc = ['monitors:read', 'monitors:write', 'incidents:read', 'checks:run', 'status:write', 'reports:read']
    kform = f'''<form class="card" data-demo-save="Демо: ключ создан, он показывается один раз"><div class="card__h"><h2>Новый ключ</h2><span class="mut">2 из 5 на тарифе</span></div><div class="grid g2 fgrid">{fld("Название", inp("", "Для чего ключ"))}{fld("Разрешенные IP", inp("", "Любые, или 203.0.113.0/24"), "Через запятую, можно подсети")}</div>
<fieldset class="pick"><legend>Права {qi("Права", "Выдайте ключу только то, что ему нужно. Ключ для бейджа на сайте должен только читать.")}</legend><div class="pick__g">{"".join(chk(f'<span class="mono">{s}</span>', i == 0) for i, s in enumerate(sc))}</div></fieldset>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Создать ключ</button></div></form>'''
    ev = ['monitor.down', 'monitor.up', 'monitor.degraded', 'monitor.paused', 'ssl.expiring', 'ssl.expired', 'ssl.chain_changed', 'domain.expiring', 'domain.expired', 'visual.changed', 'ct.certificate_issued']
    hooks = [('<b>Основной</b><br><span class="mono mut">https://hooks.example.ru/••••</span>', pl('Активен', 'up'), '<span class="mono">monitor.down, monitor.up</span> и еще 3', btn("Тест", "btn--sec btn--sm", "", 'data-load="Тестовое событие доставлено: 200 за 0,2 с"')),
             ('<b>CRM</b><br><span class="mono mut">https://crm.example.ru/••••</span>', pl('Ошибки: 3', 'dn'), '<span class="mono">visual.changed</span>', btn("Журнал", "btn--sec btn--sm", "", 'data-go="logs"'))]
    hform = f'''<form class="card" data-demo-save="Демо: вебхук добавлен, отправили тестовое событие"><div class="card__h"><h2>Новый вебхук</h2><span class="mut">лимит <span data-k="wh">20</span></span></div><div class="grid g2 fgrid">{fld("Название", inp("", "Например, CRM"))}{fld("Адрес", inp("", "https://"))}
{fld("Секрет для подписи", inp("", "Не короче 16 символов", "password"), "Подпись HMAC-SHA256 в X-Enterno-Signature")}</div>
<fieldset class="pick"><legend>События</legend><div class="pick__g">{"".join(chk(f'<span class="mono">{x}</span>', i < 2) for i, x in enumerate(ev))}</div></fieldset>
<div class="card__f"><button type="submit" class="btn btn--primary btn--sm">Создать вебхук</button></div></form>'''
    t_k = f'''<div class="grid g3">{kp("Запросов сегодня", '38 <span class="mut kpi__of">из <span data-k="api">200</span></span>')}{kp("Ключей", "2 из 5")}{kp("Ошибок 4xx за сутки", "0")}</div>
<div class="sec">{tcard("Ключи", ["Название", "Ключ", "Права", "IP", "Сегодня", "Последний запрос", ""], keys, r=(4,), note="Полный ключ показываем один раз при создании. Ротация выдает новый ключ, старый работает еще 24 часа.")}</div><div class="sec">{kform}</div>'''
    t_h = f'<div data-min="pro" data-why="Вебхуки"><div class="bn bn--info">{ico("lock")}<div class="bn__t"><b>Вебхуки — с тарифа «Штурман»</b>На «Разведчике» один вебхук на события сбоя и восстановления.</div><div class="bn__a">{lock("pro")}</div></div>{tcard("Вебхуки", ["Вебхук", "Состояние", "События", ""], hooks)}<div class="sec">{hform}</div></div>'
    t_m = f'''<div class="grid g2">{card("MCP-сервер " + new(), '<p class="card__p">Подключите кабинет к ИИ-агенту в редакторе кода: агент прочитает мониторы и инциденты по вашему ключу и ничего не изменит без прав на запись.</p>' + code('{"mcpServers":{"enterno":{"url":"https://mcp.enterno.io","headers":{"Authorization":"Bearer ent_••••"}}}}', "JSON"))}
{card("IP-адреса мониторинга", '<p class="card__p">Добавьте в белый список файрвола, чтобы проверки не блокировались.</p><div class="card__f">' + go("ips", "Список адресов", "btn btn--sec btn--sm") + '</div>')}</div>'''
    t = [('k', 'Ключи', t_k), ('h', 'Вебхуки', t_h), ('m', 'MCP и адреса', t_m)]
    return f'''{ph('API и вебхуки', 'Ключи для API v4, подписки на события и журнал доставки.', go("logs", "Журнал доставки", "btn btn--sec") + f'<a class="btn btn--sec" href="{SITE}/api/docs">{ico("book-open", "ico ico--sm")}Документация</a>')}
{tabs_open("api", "Разделы API", t)}{t_k}{tabs_close("api", t)}'''


def v_team():
    m = [('А', '', 'Анна', 'anna@example.ru', 'Владелец', 'сейчас'), ('Б', 'av--b', 'Борис', 'boris@example.ru', 'Администратор', '2 часа назад'),
         ('В', 'av--c', 'Вера', 'vera@example.ru', 'Наблюдатель', 'вчера')]
    roles = ['Владелец', 'Администратор', 'Участник', 'Наблюдатель', 'Аудитор']
    rows = [(f'<span class="who"><span class="av {c}">{a}</span><span><b>{n}</b><br><span class="mut">{em}</span></span></span>', (r if r == 'Владелец' else sel(roles[1:], f"Роль: {n}", roles.index(r) - 1)), f'<span class="mut">{s}</span>',
             ('' if r == 'Владелец' else f'<button type="button" class="ibtn" aria-label="Убрать {n} из команды" data-tip="Убрать из команды" data-confirm="member">{ico("x")}</button>')) for a, c, n, em, r, s in m]
    inv = [('dmitry@example.ru', 'Участник', '14.12', '7 дней', btn("Отправить снова", "btn--sec btn--sm", "", demo_t("приглашение отправлено снова")) + btn("Отозвать", "btn--ghost btn--sm", "", 'data-undo="Приглашение отозвано"'))]
    iform = f'''<form class="card" data-demo-save="Демо: приглашение отправлено"><div class="card__h"><h2>Пригласить</h2></div><div class="first__f">{fld("Почта", inp("", "colleague@company.ru", "email"))}{fld("Роль", sel(roles[1:], "Роль приглашенного", 1))}<button type="submit" class="btn btn--primary">{ico("user-plus", "ico ico--sm")}Пригласить</button></div>
<p class="note">Ссылка в письме действует 7 дней. {go("invite", "Как выглядит приглашение")}</p></form>'''
    perms = [('Смотреть мониторы, инциденты, отчеты', 'ooooo'), ('Подтверждать и комментировать инциденты', 'ooo--'), ('Создавать и менять мониторы', 'ooo--'),
             ('Настраивать уведомления и статус-страницы', 'oo---'), ('Приглашать и менять роли', 'oo---'), ('Ключи API и вебхуки', 'oo---'),
             ('Журнал действий и выгрузки', 'oo--o'), ('Тариф и оплата', 'o----'), ('Удалить пространство', 'o----')]
    yes, no = f'<span class="up-t">{ico("check", "ico ico--sm")}<span class="sr-only">можно</span></span>', '<span class="mut" aria-label="нельзя">—</span>'
    rbac = tbl(['Действие'] + roles, [(p,) + tuple(yes if c == 'o' else no for c in s) for p, s in perms], right=(1, 2, 3, 4, 5))
    log = tbl(["Когда", "Кто", "Что"], [('16.12, 14:09', 'Анна', 'подтвердила инцидент «API корзины не отвечает»'), ('16.12, 11:20', 'Борис', 'поставил old.romashka.ru на паузу'),
                                       ('15.12, 18:02', 'Борис', 'изменил правило «Магазин: все сбои»: добавил почту ops@'), ('14.12, 10:00', 'Анна', 'пригласила dmitry@example.ru с ролью «Участник»')])
    t_log = f'<div data-min="business" data-why="Журнал действий"><div class="bn bn--info">{ico("lock")}<div class="bn__t"><b>Журнал действий — на тарифе «Капитан»</b>Кто, что и когда менял в мониторах, уведомлениях и тарифе.</div><div class="bn__a">{lock("business")}</div></div><div class="card card--tbl"><div class="card__h"><h2>Журнал действий</h2>{btn("CSV", "btn--sec btn--sm", "download", demo_t("журнал скачан"))}</div>{log}</div></div>'
    t_m = tcard("Участники", ["Участник", "Роль", "Был в кабинете", ""], rows)
    t = [('m', 'Участники <span class="cnt">3</span>', t_m), ('inv', 'Приглашения <span class="cnt">1</span>', tcard("Ожидают ответа", ["Почта", "Роль", "Отправлено", "Истекает через", ""], inv) + f'<div class="sec">{iform}</div>'),
         ('roles', 'Роли и права', f'<div class="card card--tbl"><div class="card__h"><h2>Что может каждая роль</h2></div>{rbac}<p class="note pad">Аудитор — для проверяющих и клиентов агентства: только смотрит и выгружает, ничего не меняет.</p></div>'), ('log', 'Журнал', t_log)]
    return f'''{ph('Команда', f'Участников: <span data-k="team">3</span> из <span data-k="teamL">5</span>. Пригласите тех, кто чинит сайт и кому нужен отчет.', btn("Пригласить", "btn--primary", "user-plus", 'data-min="starter" data-why="Команда и роли" data-tab="tb-team-inv"'))}
<div class="empty" data-show="new free overdue"><h2>{ico("users")} Работайте над сайтами вместе</h2><p>Коллеги видят мониторы и инциденты, подтверждают сбои и получают уведомления. На «Пионере» — 1 коллега, на «Штурмане» — до 5, на «Капитане» — до 30 с ролями и журналом действий.</p>{go("billing", "Сравнить тарифы", "btn btn--primary btn--sm")}</div>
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


VIEW_FN = dict(overview=v_overview, monitors=v_monitors, monitor=v_monitor, add=v_add, incidents=v_incidents, alerts=v_alerts,
               watch=v_watch, status=v_status, reports=v_reports, ai=v_ai, team=v_team, billing=v_billing, api=v_api,
               settings=v_settings, referral=v_referral, products=v_products, prod=v_prod, map=v_map, kit=v_kit,
               logs=v_logs, ips=v_ips, cancel=v_cancel, twofa=v_twofa, onboarding=v_onboarding, invite=v_invite)


def nav_html():
    out = ''
    for gi, (g, items) in enumerate(NAV):
        lis = ''
        for key, ic, label, extra in items:
            if key.startswith('p:'):
                p = key[2:]
                href, data = f'?view=prod&amp;p={p}', f'data-go="prod" data-p="{p}"'
            else:
                href, data = f'?view={key}', f'data-go="{key}"'
            mn = f' data-min="{extra}"' if extra in RANK else ''
            cnt = ''
            if extra == 'mon':
                cnt = '<span class="nv__c" data-k="mon">8</span>'
            elif extra == 'inc':
                cnt = '<span class="nv__c nv__c--bad" data-k="inc">1</span>'
            lis += f'<li><a href="{href}" {data}{mn}>{ico(ic)}<span class="nv__t">{label}</span>{cnt}<span class="nv__lk">{ico("lock", "ico ico--sm")}</span></a></li>'
        if g:
            out += f'<div class="nv__g"><button type="button" class="nv__h" aria-expanded="true" aria-controls="nv{gi}">{g}{ico("chevron-down", "ico ico--sm")}</button><ul id="nv{gi}">{lis}</ul></div>'
        else:
            out += f'<ul>{lis}</ul>'
    return out


USED = 'free trial starter pro business overdue'
EMPTY = {  # экран: иконка, заголовок, текст, действие — что видит новый аккаунт вместо примера
    'logs': ('file-text', 'Журнал пока пуст', 'Здесь появится каждая проверка и каждая доставка вебхука: когда, откуда, с каким ответом. Начните с первого монитора.', 'add', 'Добавить монитор'),
    'monitors': ('monitor-check', 'Мониторов пока нет', 'Введите адрес сайта, и мы предложим набор проверок: доступность, SSL, срок домена, DNS.', 'add', 'Добавить первый монитор'),
    'monitor': ('monitor-check', 'Карточка появится после первого монитора', 'Здесь будут время ответа по фазам, история сбоев и уведомления по одному адресу.', 'add', 'Добавить монитор'),
    'incidents': ('alert-triangle', 'Инцидентов не было', 'Когда монитор не ответит 3 раза подряд, здесь появятся хронология, AI-разбор и черновик разбора. Проверьте, куда придет тревога.', 'alerts', 'Настроить уведомления'),
    'reports': ('bar-chart-2', 'Отчет появится после первых проверок', 'Доступность, простой и время до решения считаются по истории мониторов. Через сутки после первого монитора здесь будут цифры.', 'add', 'Добавить монитор'),
    'status': ('monitor', 'Статус-страниц пока нет', 'Покажите клиентам, что сервис работает, и сообщайте о сбоях раньше, чем они напишут в поддержку. Сначала нужен хотя бы один монитор.', 'add', 'Добавить монитор'),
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
    return f'{head}{empty}<div data-show="{USED}">{rest}</div>'


def page():
    sw_who = ''.join(f'<option value="{key}"{" selected" if key == "free" else ""}>{e(s["l"])}</option>' for key, s in STATES.items())
    sw_view = ''.join(f'<option value="{key}"{" selected" if key == "overview" else ""}>{e(t)}</option>' for key, t in VIEWS)
    views = ''.join(f'<section class="view" data-v="{key}" aria-label="{e(dict(VIEWS).get(key, "Продукт"))}"{"" if key == "overview" else " hidden"}>{with_empty(key, fn())}</section>\n' for key, fn in VIEW_FN.items())
    views += ''.join(f'<section class="view" data-v="prod" data-p="{key}" aria-label="{e(PROD[key][2])}" hidden>{prod_view(key, fn())}</section>\n' for key, fn in PROD_FN.items())
    syms = ''.join(f'<symbol id="i-{key}" viewBox="0 0 24 24">{v}</symbol>' for key, v in SPRITE.items())
    data = json.dumps(dict(states=STATES, rank=RANK, plans=PLAN_OF, products={p[0]: dict(t=p[2], d=p[4], u=SITE + p[3]) for p in PRODUCTS},
                           views=dict(VIEWS), price={pl[-1]: pl[1] for pl in PLANS},
                           mons=[[m[1], f'{m[2]} · {m[4].split(":")[0].lower()} · {m[0]}'] for m in MON]), ensure_ascii=False).replace('</', '<\\/')
    notes = [('alert-triangle', 'dn-t', 'api.shop-romashka.ru не отвечает', '12 минут назад · Анна подтвердила', 'incidents', True),
             ('sparkles', '', 'AI-разбор готов', 'Вероятная причина: не отвечает приложение за nginx', 'incidents', True),
             ('lock', 'wr-t', 'SSL shop-romashka.ru: 23 дня', 'Автопродление не срабатывало 2 раза', 'watch', False),
             ('credit-card', '', 'Чек на 1 490 ₽', '15 декабря, «Штурман»', 'billing', False),
             ('gift', '', 'Новое: поиск и команды по Ctrl+K', 'Мониторы, действия и разделы с клавиатуры', 'overview', False)]
    nt = ''.join(f'<li class="{"un" if un else ""}" data-show="{USED}"><a href="?view={v}" data-go="{v}"><span class="{c}">{ico(i)}</span><span class="nt__t"><b>{t}</b><small>{s}</small></span></a></li>' for i, c, t, s, v, un in notes)
    nt = ('<li class="un" data-show="new"><a href="?view=add" data-go="add"><span>' + ico('compass') + '</span><span class="nt__t"><b>Добро пожаловать в кабинет</b><small>Начните с адреса сайта: проверки включатся за минуту</small></span></a></li>') + nt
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
    <button type="button" class="ibtn" aria-label="Уведомления, 2 новых" aria-expanded="false" aria-controls="pop-nt" data-pop="pop-nt" data-tip="Уведомления">{ico("bell")}<span class="ibtn__n" data-nt-n>2</span></button>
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
    <label>Аккаунт <select class="sel" data-demo-acct>{sw_who}</select></label><label>Экран <select class="sel" data-demo-view>{sw_view}</select></label></div>
  <div data-banners>
    <div class="bn bn--warn gbn" data-show="trial">{ico("clock")}<div class="bn__t"><b>Пробный «Штурман»: осталось 3 дня</b>18 декабря кабинет вернется на «Разведчик»: 10 мониторов, проверка раз в 5 минут.</div><div class="bn__a">{go("billing", "Оплатить", "btn btn--primary btn--sm")}</div></div>
    <div class="bn bn--bad gbn" data-show="overdue">{ico("credit-card")}<div class="bn__t"><b>Оплата «Штурмана» не прошла, 32 монитора на паузе</b>Оплатите, и мониторы включатся сами. История и настройки сохранены.</div><div class="bn__a">{go("billing", "Оплатить", "btn btn--primary btn--sm")}</div></div>
  </div>
  {views}
</div></main>
<footer class="cft">
  <span class="cft__s"><span class="dot dot--up"></span>Enterno.io работает штатно</span>
  <a href="{SITE}/api/docs">API</a><a href="{SITE}/help">Справка</a><a href="https://t.me/enterno_io">Поддержка в Telegram</a><a href="{SITE}/monitoring-ips">IP мониторинга</a><a href="{SITE}/changelog">Что нового</a>
  <span class="cft__r">© 2026 Enterno.io · <a href="dashboard.html">RU</a></span>
</footer>
<nav class="tabbar" aria-label="Быстрые разделы">
  <a href="?view=overview" data-go="overview">{ico("layout-dashboard")}<span>Обзор</span></a>
  <a href="?view=monitors" data-go="monitors">{ico("monitor-check")}<span>Мониторы</span></a>
  <a href="?view=add" data-go="add" class="tabbar__add"><span>{ico("plus")}</span><span>Добавить</span></a>
  <a href="?view=incidents" data-go="incidents">{ico("alert-triangle")}<span>Инциденты</span></a>
  <button type="button" data-burger aria-expanded="false" aria-controls="side">{ico("menu")}<span>Еще<span class="sr-only">: все разделы</span></span></button>
</nav>
</div>

<div class="pop" id="pop-nt" role="dialog" aria-label="Уведомления" hidden><div class="pop__h"><h2>Уведомления</h2><button type="button" class="lnk" data-read>Прочитать все</button></div><ul class="pop__b nt">{nt}</ul><div class="pop__f">{go("alerts", "Настроить уведомления")}</div></div>
<div class="pop pop--ws" id="pop-ws" role="dialog" aria-label="Рабочие пространства" hidden><div class="pop__h"><h2>Рабочее пространство</h2></div><ul class="pop__b wsl">
  <li><button type="button" aria-current="true"><span class="ws__av">Р</span><span>Ромашка, интернет-магазин<small>5 участников · 42 монитора</small></span></button></li>
  <li><button type="button"><span class="ws__av" style="background:var(--warn)">Л</span><span>Личное<small>Только вы · 3 монитора</small></span></button></li>
  <li><button type="button"><span class="ws__av" style="background:var(--accent)">С</span><span>Агентство «Север»<small>3 участника · 128 мониторов</small></span></button></li></ul>
  <div class="pop__f">Пространства для агентств: у каждого клиента свои мониторы, тариф и команда.</div></div>
<div class="pop" id="pop-help" role="dialog" aria-label="Справка" hidden><div class="pop__h"><h2>Справка</h2></div><ul class="pop__b mm__l" style="border:0;margin:0">
  <li><a href="{SITE}/help">{ico("book-open")}Справочный центр</a></li><li><a href="{SITE}/api/docs">{ico("code")}Документация API</a></li>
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
  <div class="dlg__f"><button type="button" class="btn btn--danger" data-cf-ok>{ico("trash-2", "ico ico--sm")}Удалить</button><button type="button" class="btn btn--sec" data-close>Отмена</button></div></div></div>
<div class="dlg" id="keys" role="dialog" aria-modal="true" aria-labelledby="keys-h" hidden><div class="dlg__b">
  <h2 id="keys-h">Горячие клавиши</h2><dl class="keys">{''.join(f'<dt>{k}</dt><dd>{d}</dd>' for k, d in [('<kbd>Ctrl</kbd> <kbd>K</kbd>', 'Поиск и команды'), ('<kbd>N</kbd>', 'Добавить монитор'), ('<kbd>G</kbd> затем <kbd>O</kbd>', 'Обзор'), ('<kbd>G</kbd> затем <kbd>M</kbd>', 'Мониторы'), ('<kbd>G</kbd> затем <kbd>I</kbd>', 'Инциденты'), ('<kbd>?</kbd>', 'Эта подсказка'), ('<kbd>Esc</kbd>', 'Закрыть окно или меню')])}</dl>
  <div class="dlg__f"><button type="button" class="btn btn--sec" data-close>Закрыть</button></div></div></div>
<div class="menu" id="rowmenu" role="menu" aria-label="Действия с монитором" hidden>
  <button type="button" role="menuitem" data-load="Проверено: 200 OK за 0,4 с">{ico("refresh-cw", "ico ico--sm")}Проверить сейчас</button>
  <button type="button" role="menuitem" data-undo="Монитор на паузе">{ico("pause", "ico ico--sm")}Поставить на паузу</button>
  <button type="button" role="menuitem" data-toast="Демо: плановые работы на 1 час, тревоги не придут">{ico("calendar", "ico ico--sm")}Плановые работы</button>
  <button type="button" role="menuitem" data-toast="Демо: копия монитора создана на паузе">{ico("copy", "ico ico--sm")}Дублировать</button>
  <hr><button type="button" role="menuitem" class="is-danger" data-confirm="row">{ico("trash-2", "ico ico--sm")}Удалить</button></div>
<div class="tour-bk" data-tour-bk hidden></div><div class="tour-hole" data-tour-hole hidden></div>
<div class="tour" role="dialog" aria-modal="true" aria-labelledby="tour-h" aria-describedby="tour-p" data-tour hidden>
  <p class="tour__s" data-tour-s></p><h2 id="tour-h" data-tour-h></h2><p class="tour__p" id="tour-p" data-tour-p></p>
  <div class="tour__f"><span class="tour__d" data-tour-d aria-hidden="true"></span><button type="button" class="btn btn--ghost btn--sm" data-tour-skip>Пропустить</button><button type="button" class="btn btn--sec btn--sm" data-tour-prev>Назад</button><button type="button" class="btn btn--primary btn--sm" data-tour-next>Далее</button></div></div>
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
    if a in src:
        src = src[:src.index(a)].rstrip() + '\n'
    block = ''.join(f'.cab .{n}{{{v}}}\n' for n, v in css.items())  # вес как у бывшего inline-стиля
    path.write_text(src + f'\n{a}\n{block}{b}\n', encoding='utf-8')
    return html


if __name__ == '__main__':
    out = destyle(page().replace('<div class="tbl-w', '<div tabindex="0" role="region" aria-label="Таблица, прокручивается" class="tbl-w'))
    out = out.replace(' class=""', '')
    assert 'style="' not in out
    assert 'ё' not in out and 'Ё' not in out, 'буква ё'
    assert 'ChatGPT' not in out and 'OpenAI' not in out
    (D / OUT).write_text(out, encoding='utf-8')
    print('ok', OUT, len(out))
