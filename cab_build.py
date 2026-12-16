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
    ('Подключения', [('alerts', 'bell', 'Уведомления', ''), ('status', 'monitor', 'Статус-страницы', ''), ('api', 'code', 'API и вебхуки', '')]),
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
    return (f'<div class="mr{" mr--paused" if st == "pz" else ""}{"" if box else " mr--o"}" role="row">'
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
    <div class="card__h"><h3>Первые шаги</h3><span class="mut num">0 из 6</span></div>
    <ul class="ob">{''.join(f'<li><span class="ob__c"></span><span class="ob__t">{t}</span>{a}</li>' for t, a in [
        ('Пройти тур по кабинету, 1 минута', '<button type="button" class="btn btn--sec btn--sm" data-tour-start>Начать тур</button>'), ('Добавить сайт', ''), ('Подключить Telegram и получить тестовое уведомление', new()), ('Проверить сайт в Health Score', ''),
        ('Открыть статус-страницу', ''), ('Пригласить коллегу', '')])}</ul>
    <p class="note">Подсказки на главной кабинета исчезнут, когда все шаги будут пройдены.</p>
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
  <div class="card" data-show="free overdue"><div class="card__h"><h2>Первые шаги</h2><span class="mut num">3 из 5</span></div>
    <ul class="ob">{''.join(f'<li class="{c}"><span class="ob__c">{ico("check", "ico ico--sm") if c else ""}</span><span class="ob__t">{t}</span></li>' for t, c in [
        ('Добавить сайт', 'done'), ('Подключить Telegram', 'done'), ('Проверить сайт в Health Score', 'done'), ('Открыть статус-страницу', ''), ('Пригласить коллегу', '')])}</ul>
  </div>
  <div class="card"><div class="card__h"><h2>{ico("sparkles")}Что сделать сейчас</h2>{new()}</div>
    <p class="card__p">Самое полезное на сегодня по данным ваших мониторов:</p>
    <ul class="ob" style="margin-top:8px">
      <li><span class="ob__c"></span><span class="ob__t">Проверить автопродление сертификата на shop-romashka.ru: certbot не запускался с 22.11</span></li>
      <li><span class="ob__c"></span><span class="ob__t">Включить проверку ключевой страницы /checkout: магазин может отвечать 200, а оплата не работать</span></li>
    </ul>
    <p class="note">AI только читает данные. Изменения в мониторах предлагает черновиком, применяете вы.</p>
  </div>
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


def v_monitors():
    filt = ''.join(f'<button type="button" aria-pressed="{str(i == 0).lower()}">{t}</button>' for i, t in enumerate(
        ['Все 10', 'Не работают 1', 'Внимание 2', 'На паузе 1']))
    return f'''{ph('Мониторы', f'Занято {k("monOf", "8 из 10")} мониторов по тарифу «{k("plan", "Разведчик")}». Проверка раз в {k("intv", "5 минут")}.',
                btn("Импорт CSV", "btn--sec", "download", 'data-min="pro" data-why="Импорт списка мониторов из CSV"') + btn("Добавить монитор", "btn--primary", "plus", 'data-go="add"'))}
<div class="bn bn--warn" data-show="free">{ico("alert-triangle")}<div class="bn__t"><b>Осталось 2 монитора из 10</b>На «Пионере» 75 мониторов и проверка раз в 3 минуты, на «Штурмане» 150 и раз в минуту.</div><div class="bn__a">{go("billing", "Сравнить тарифы", "btn btn--sec btn--sm")}</div></div>
<div class="tb"><label class="inp inp--s grow">{ico("search")}<span class="sr-only">Найти монитор</span><input type="search" placeholder="Адрес, название или тег" data-filter></label>
  <div class="seg" role="group" aria-label="Фильтр по состоянию">{filt}</div>
  <div class="seg" role="group" aria-label="Вид списка"><button type="button" aria-pressed="true">Группы</button><button type="button" aria-pressed="false">Список</button></div></div>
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
<div class="tabs" role="group" aria-label="Разделы монитора"><button type="button" aria-pressed="true">Обзор</button><button type="button" aria-pressed="false">Проверки</button><button type="button" aria-pressed="false">Инциденты 3</button><button type="button" aria-pressed="false">Уведомления</button><button type="button" aria-pressed="false">Плановые работы</button><button type="button" aria-pressed="false">Настройки</button></div>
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
</div></div>'''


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
<div class="grid g-main"><div class="card"><div class="card__h"><h2>Хронология</h2>{new()}</div><ol class="tl">{items}</ol>
  <form class="fld" style="margin-top:8px" data-demo-comment><label class="sr-only" for="cm">Комментарий к инциденту</label><textarea class="inp" id="cm" rows="2" style="height:auto;padding:10px 12px" placeholder="Комментарий для команды, видно в хронологии"></textarea></form></div>
<div class="stack">
  <div class="card"><div class="card__h"><h2>Кто реагирует</h2>{new()}</div>
    <ul class="att"><li><span class="av">А</span><span class="att__t"><b>Анна</b><span>подтвердила в 14:09, в Telegram</span></span></li>
    <li data-show="pro business trial"><span class="av av--b">Б</span><span class="att__t"><b>Борис, дежурный</b><span>получил бы звонок в 14:13, если бы никто не подтвердил</span></span></li></ul>
    <p class="note" data-show="new free starter overdue">Подтверждение видно всей команде. Цепочка эскалации — с тарифа «Штурман».</p></div>
  <div class="card"><div class="card__h"><h2>После инцидента</h2></div><p class="card__p">Черновик разбора соберется из хронологии: что случилось, сколько длилось, кого задело, что сделали.</p>
    <div class="card__f">{btn("Черновик разбора", "btn--sec btn--sm", "file-text")}{btn("Обновить статус-страницу", "btn--sec btn--sm", "monitor")}</div></div>
  <div class="card"><div class="card__h"><h2>Недавние инциденты</h2></div><dl class="dl"><dt>11.12, romashka-blog.ru</dt><dd>7 мин</dd><dt>03.12, shop-romashka.ru</dt><dd>2 мин</dd><dt>Среднее время до решения</dt><dd>18 мин</dd></dl></div>
</div></div>'''


CHANNELS = [('mail', 'Почта', 'anna@example.ru, ops@example.ru', 'on', '', ''), ('telegram', 'Telegram', '@anna_romashka, чат «Дежурные»', 'on', '', 'logo'),
            ('max', 'MAX', 'Запасной канал, если Telegram недоступен', 'off', '', 'new'), ('smartphone', 'Push в браузере', 'Chrome на рабочем ноутбуке', 'off', 'starter', ''),
            ('slack', 'Slack', 'Не подключен', 'off', '', 'logo'), ('teams', 'Microsoft Teams', 'Не подключен', 'off', '', 'logo'),
            ('bitrix24', 'Битрикс24', 'Не подключен', 'off', '', 'logo'), ('pagerduty', 'PagerDuty', 'Не подключен', 'off', '', 'logo'),
            ('code', 'Вебхуки', 'POST на ваш адрес с подписью HMAC', 'off', 'pro', ''), ('discord', 'Discord', 'Не подключен', 'off', '', 'logo')]


def v_alerts():
    rows = ''
    for key, n, d, on, m, kind in CHANNELS:
        ic = build.logo(key, 20) if kind == 'logo' else ico(key)
        mm = f' data-min="{m}"' if m else ''
        right = (f'<span class="pill pill--up">Подключен</span>{btn("Тест", "btn--sec btn--sm", "", f"data-load=\"Тестовое уведомление отправлено в {n}\"")}' if on == 'on'
                 else f'{lock(m) if m else ""}{new() if kind == "new" else ""}<span class="unlock-only">{btn("Подключить", "btn--sec btn--sm")}</span>')
        rows += f'<li class="ch"{mm}><span class="ch__ic">{ic}</span><span class="ch__t"><b>{n}</b><span>{d}</span></span>{right}</li>'
    return f'''{ph('Уведомления', 'Куда и когда сообщать о сбоях. Каналы, правила и тихие часы в одном месте, а не в трех разделах.')}
{hint("alerts-test", "Проверьте канал до сбоя.", "Кнопка «Тест» отправит пробное сообщение: если оно не пришло, вы узнаете об этом сейчас, а не ночью во время аварии.")}
<div class="bn bn--warn">{ico("alert-triangle")}<div class="bn__t"><b>Telegram — единственный мессенджер</b>Если он будет недоступен, тревоги придут только на почту. Добавьте MAX или push в браузере.</div></div>
<div class="grid g-main"><div class="stack"><div class="card"><div class="card__h"><h2>Каналы</h2><span class="mut">14 интеграций</span></div><ul class="grid" style="gap:8px">{rows}</ul></div></div>
<div class="stack">
  <div class="card"><div class="card__h"><h2>Правила</h2>{new()}</div>
    <ul class="att"><li><span class="att__t"><b>Магазин: все сбои</b><span>Telegram сразу, почта через 5 минут без подтверждения</span></span></li>
    <li><span class="att__t"><b>Сроки SSL и доменов</b><span>Почта за 30, 14, 7 и 1 день</span></span></li>
    <li data-min="pro"><span class="att__t"><b>Эскалация дежурному</b><span>звонок Борису через 10 минут без подтверждения</span></span>{lock("pro")}</li></ul>
    <div class="card__f">{btn("Новое правило", "btn--sec btn--sm", "plus")}</div></div>
  <div class="card"><div class="card__h"><h2>Тихие часы {qi("Тихие часы", "Ночью приходят только тревоги о полном сбое сайта. Остальное — утром одной сводкой.")}</h2>{new()}</div><p class="card__p">С 23:00 до 08:00 только сбои всего сайта. Медленные ответы и частичные сбои — утром одной сводкой.</p>
    <div class="card__f"><button type="button" class="sw" role="switch" aria-checked="true" aria-label="Тихие часы"></button></div></div>
  <div class="card"><div class="card__h"><h2>Повтор, пока не подтвердят</h2></div><p class="card__p">Напоминать каждые 15 минут, пока кто-то не нажмет «Подтвердить».</p>
    <div class="card__f"><button type="button" class="sw" role="switch" aria-checked="false" aria-label="Повтор уведомлений"></button></div></div>
</div></div>'''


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


def v_status():
    return f'''{ph('Статус-страницы', 'Публичная страница, где клиенты видят, работает ли сервис, и подписываются на новости о сбоях.', btn("Новая страница", "btn--primary", "plus"))}
<div class="grid g-main"><div class="stack">
  <div class="card"><div class="card__h"><h2>status.shop-romashka.ru</h2><span class="pill pill--wr">Частичный сбой</span></div>
    <dl class="dl"><dt>Компоненты</dt><dd>Сайт, Корзина и оплата, API, Почта</dd><dt>Подписчики</dt><dd>214</dd><dt>Сейчас показано</dt><dd>«Корзина работает с перебоями»</dd></dl>
    <div class="card__f"><a class="btn btn--sec btn--sm" href="status-client.html">{ico("external-link", "ico ico--sm")}Открыть пример страницы</a>{btn("Компоненты", "btn--sec btn--sm", "layers")}{btn("Сообщение о сбое", "btn--sec btn--sm", "megaphone")}</div></div>
</div><div class="stack">
  <div class="card"><h2 style="font-size:1rem;margin-bottom:12px">Оформление</h2>
    <ul class="grid" style="gap:8px">
      <li class="ch"><span class="ch__t"><b>Логотип и цвета</b><span>на всех тарифах</span></span><span class="pill pill--up">Есть</span></li>
      <li class="ch" data-min="pro"><span class="ch__t"><b>Без подписи Enterno</b><span>убрать «Работает на Enterno.io»</span></span>{lock("pro")}<span class="unlock-only"><button type="button" class="sw" role="switch" aria-checked="true" aria-label="Без подписи Enterno"></button></span></li>
      <li class="ch" data-min="business"><span class="ch__t"><b>Свой домен</b><span>status.shop-romashka.ru вместо адреса на enterno.io</span></span>{lock("business")}</li>
      <li class="ch" data-min="business"><span class="ch__t"><b>Свой CSS</b><span>полностью в стиле вашего сайта</span></span>{lock("business")}</li>
    </ul></div>
</div></div>'''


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


def v_team():
    m = [('А', '', 'Анна', 'anna@example.ru', 'Владелец', 'сейчас'), ('Б', 'av--b', 'Борис', 'boris@example.ru', 'Администратор', '2 часа назад'),
         ('В', 'av--c', 'Вера', 'vera@example.ru', 'Только просмотр', 'вчера')]
    rows = ''.join(f'<tr><td><span style="display:flex;gap:10px;align-items:center"><span class="av {c}">{a}</span><span><b>{n}</b><br><span class="mut">{em}</span></span></span></td><td>{r}</td><td class="mut">{s}</td></tr>' for a, c, n, em, r, s in m)
    return f'''{ph('Команда', f'Участников: <span data-k="team">3</span> из <span data-k="teamL">5</span>. Пригласите тех, кто чинит сайт и кому нужен отчет.', btn("Пригласить", "btn--primary", "user-plus", 'data-min="starter" data-why="Команда и роли"'))}
<div class="empty" data-show="new free overdue"><h2>{ico("users")} Работайте над сайтами вместе</h2><p>Коллеги видят мониторы и инциденты, подтверждают сбои и получают уведомления. На «Пионере» — 1 коллега, на «Штурмане» — до 5, на «Капитане» — до 30 с ролями и журналом действий.</p>{go("billing", "Сравнить тарифы", "btn btn--primary btn--sm")}</div>
<div data-show="trial starter pro business"><div class="tbl-w"><table class="tbl"><thead><tr><th>Участник</th><th>Роль</th><th>Был в кабинете</th></tr></thead><tbody>{rows}</tbody></table></div>
<section class="sec" data-min="business" data-why="Журнал действий"><div class="sec__h"><h2>Журнал действий</h2>{lock("business")}</div><div><div class="tbl-w unlock-only"><table class="tbl"><tbody>
<tr><td class="mono">14:09</td><td>Анна подтвердила инцидент «API корзины не отвечает»</td></tr><tr><td class="mono">11:20</td><td>Борис поставил old.romashka.ru на паузу</td></tr></tbody></table></div>
<p class="note lock-b">Кто, что и когда менял в мониторах, уведомлениях и тарифе.</p></div></section></div>'''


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
  <div class="card" style="padding:0"><div class="card__h" style="padding:16px 16px 0"><h2>Сравнить тарифы</h2><a class="lnk" href="{SITE}/pricing">Все возможности</a></div>
    <div class="tbl-w" style="border:0;margin-top:8px"><table class="tbl tbl--plans"><thead><tr><th><span class="sr-only">Параметр</span></th>{head}</tr></thead><tbody>{rows}</tbody></table></div>
    <p class="note" style="padding:0 16px 16px">Цены и лимиты — из кода продукта на 15.12.2026, перед запуском сверить с таблицей тарифов. «Командующий» — по запросу.</p></div>
</div><div class="stack">
  <div class="card" data-show="new free"><div class="card__h"><h2>Попробуйте «Штурман» 14 дней</h2></div><p class="card__p">Проверка раз в минуту, вебхуки, недельные отчеты и до 5 коллег. Без привязки карты, после подтверждения почты.</p><div class="card__f">{btn("Включить пробный период", "btn--primary btn--sm")}</div></div>
  <div class="card" data-show="starter pro business"><div class="card__h"><h2>Следующий платеж</h2></div><dl class="dl"><dt>Сумма</dt><dd data-k="price">1 490 ₽</dd><dt>Дата</dt><dd>15 января 2027</dd><dt>Карта</dt><dd>•• 4242</dd><dt>Продление</dt><dd>автоматически</dd></dl>
    <p class="note">Напомним письмом и здесь за 3 дня до списания.</p><div class="card__f">{btn("Сменить карту", "btn--sec btn--sm")}{btn("Годовая оплата", "btn--sec btn--sm")}</div></div>
  <div class="card" data-show="starter pro business overdue"><div class="card__h"><h2>Счета и чеки</h2></div><dl class="dl"><dt>15.12.2026</dt><dd>1 490 ₽ · чек</dd><dt>15.11.2026</dt><dd>1 490 ₽ · чек</dd><dt>15.10.2026</dt><dd>1 490 ₽ · чек</dd></dl><p class="note">Для юрлиц: счет и закрывающие документы.</p></div>
  <div class="card card--flat" data-show="starter pro business"><p class="card__p">Отменить продление можно в любой момент: тариф доработает до конца оплаченного месяца.</p><a class="lnk" href="#" style="display:inline-block;margin-top:8px">Отменить продление</a></div>
</div></div>'''


def v_api():
    return f'''{ph('API и вебхуки', 'Ключи для API v4, подписки на события и журнал доставки.', btn("Новый ключ", "btn--primary", "plus") + f'<a class="btn btn--sec" href="{SITE}/api/docs">{ico("book-open", "ico ico--sm")}Документация</a>')}
<div class="grid g3"><div class="kpi"><p class="kpi__l">Запросов сегодня</p><p class="kpi__v">38 <span class="mut" style="font-size:1rem">из <span data-k="api">200</span></span></p></div>
<div class="kpi"><p class="kpi__l">Подписки на вебхуки</p><p class="kpi__v">1 <span class="mut" style="font-size:1rem">из <span data-k="wh">1</span></span></p></div>
<div class="kpi"><p class="kpi__l">Доставлено за сутки</p><p class="kpi__v">100%</p><p class="kpi__s">12 событий</p></div></div>
<section class="sec"><div class="sec__h"><h2>Ключи</h2></div><div class="tbl-w"><table class="tbl"><thead><tr><th>Название</th><th>Ключ</th><th>Права</th><th>Последний запрос</th></tr></thead><tbody>
<tr><td><b>Сайт, бейдж статуса</b></td><td class="mono">ent_••••••••3f2a</td><td>Чтение</td><td class="mut">5 минут назад</td></tr>
<tr><td><b>CI, создание мониторов</b></td><td class="mono">ent_••••••••91c0</td><td>Чтение и запись</td><td class="mut">вчера</td></tr></tbody></table></div>
<p class="note">Полный ключ показываем один раз при создании. Ключи в примере вымышленные.</p></section>
<section class="sec" data-min="pro" data-why="Журнал доставки вебхуков"><div class="sec__h"><h2>Журнал доставки вебхуков</h2>{lock("pro")}</div><div><div class="tbl-w unlock-only"><table class="tbl"><tbody>
<tr><td class="mono">14:03</td><td>incident.opened → https://hooks.example.ru/enterno</td><td class="r"><span class="pill pill--up">200 за 0,3 с</span></td></tr>
<tr><td class="mono">14:09</td><td>incident.acknowledged → https://hooks.example.ru/enterno</td><td class="r"><span class="pill pill--up">200 за 0,2 с</span></td></tr></tbody></table></div>
<p class="note lock-b">Раньше журнал жил на отдельной странице, в которую нельзя было попасть из меню.</p></div></section>
<section class="sec grid g2"><div class="card"><div class="card__h"><h2>IP-адреса мониторинга</h2></div><p class="card__p">Добавьте в белый список файрвола, чтобы проверки не блокировались.</p><div class="card__f"><a class="lnk" href="{SITE}/monitoring-ips">Список адресов</a></div></div>
<div class="card"><div class="card__h"><h2>MCP-сервер</h2>{new()}</div><p class="card__p">Подключите кабинет к ИИ-агенту в IDE: агент сможет читать мониторы и инциденты по вашему ключу.</p></div></section>'''


def v_settings():
    return f'''{ph('Настройки', 'Профиль, вход и безопасность, язык и часовой пояс.')}
<div class="tabs" role="group" aria-label="Разделы настроек"><button type="button" aria-pressed="true">Профиль</button><button type="button" aria-pressed="false">Безопасность</button><button type="button" aria-pressed="false">Язык и время</button><button type="button" aria-pressed="false">Рассылки</button><button type="button" aria-pressed="false">Удаление</button></div>
<div class="grid g2"><div class="card"><div class="grid" style="gap:14px"><label class="fld"><span>Имя</span><input class="inp" value="Анна"></label><label class="fld"><span>Почта</span><input class="inp" value="anna@example.ru" type="email"><small>Подтверждена</small></label>
<label class="fld"><span>Часовой пояс</span><input class="inp" value="Москва, UTC+3"></label></div><div class="card__f">{btn("Сохранить", "btn--primary btn--sm")}</div></div>
<div class="stack"><div class="card"><div class="card__h"><h2>Вход и безопасность</h2></div><ul class="grid" style="gap:8px">
<li class="ch"><span class="ch__ic">{ico("key-round")}</span><span class="ch__t"><b>Ключ доступа (passkey)</b><span>вход по отпечатку или Face ID</span></span>{btn("Добавить", "btn--sec btn--sm")}</li>
<li class="ch"><span class="ch__ic">{ico("smartphone")}</span><span class="ch__t"><b>Двухфакторная защита</b><span>включена, приложение-аутентификатор</span></span><span class="pill pill--up">Включена</span></li>
<li class="ch"><span class="ch__ic">{ico("monitor")}</span><span class="ch__t"><b>Активные сеансы</b><span>3 устройства, последнее — сейчас</span></span>{btn("Показать", "btn--sec btn--sm")}</li></ul></div></div></div>'''


def v_referral():
    return f'''{ph('Рефералы', 'Приглашайте коллег и клиентов: когда приглашенный оплатит тариф, вам 30 дней «Штурмана», ему — 14 дней.')}
<div class="grid g-main"><div class="stack"><div class="card"><label class="fld"><span>Ваша ссылка</span><input class="inp mono" readonly value="https://enterno.io/r/anna7"></label><div class="card__f">{btn("Скопировать", "btn--primary btn--sm", "copy", 'data-toast="Ссылка скопирована"')}{btn("Отправить в Telegram", "btn--sec btn--sm", "send")}</div></div>
<div class="grid g3"><div class="kpi"><p class="kpi__l">Перешли</p><p class="kpi__v">41</p></div><div class="kpi"><p class="kpi__l">Зарегистрировались</p><p class="kpi__v">9</p></div><div class="kpi"><p class="kpi__l">Получено дней «Штурмана»</p><p class="kpi__v">60</p></div></div></div>
<div class="card"><div class="card__h"><h2>Бонус мониторами</h2>{new()}</div><p class="card__p">За каждого приглашенного, кто пользуется кабинетом, +2 монитора вам и +3 ему. Подходит тем, кто пока на бесплатном тарифе.</p><p class="note">Предложение для обсуждения, цифры не утверждены.</p></div></div>'''


def v_products():
    grp = {'obs': 'Наблюдение', 'assets': 'Активы и безопасность', 'data': 'Данные и рост'}
    out = ''
    for g, gn in grp.items():
        cards = ''.join(f'<a class="prod" href="?view=prod&amp;p={p[0]}" data-go="prod" data-p="{p[0]}"><span class="prod__h">{ico(p[1])}{e(p[2])}</span><p>{e(p[4])}</p>'
                        f'<span class="prod__f">{"<span class=" + chr(34) + "pill pill--wr" + chr(34) + ">Не было в меню</span>" if "нигде" in p[6] else ""}</span></a>' for p in PRODUCTS if p[5] == g)
        out += f'<section class="sec"><div class="sec__h"><h2>{gn}</h2></div><div class="grid g3">{cards}</div></section>'
    return ph('Все продукты', 'Все, что есть в кабинете, на одном экране. Включенные продукты закрепляются в боковом меню.') + out


def v_prod():
    return f'''{ph('<span data-prod-t>Продукт</span>', '<span data-prod-d></span>', f'<a class="btn btn--primary" data-prod-a href="{SITE}">{ico("external-link", "ico ico--sm")}Открыть текущий раздел</a>', crumb=go("products", "Все продукты", ""))}
<div class="card"><p class="card__p">Этот раздел в концепте не перерисован: он открывается в общем каркасе кабинета, с той же шапкой, меню и подсказками. Сейчас в продукте: <b data-prod-w></b>.</p></div>'''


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


VIEW_FN = dict(overview=v_overview, monitors=v_monitors, monitor=v_monitor, add=v_add, incidents=v_incidents, alerts=v_alerts,
               watch=v_watch, status=v_status, reports=v_reports, ai=v_ai, team=v_team, billing=v_billing, api=v_api,
               settings=v_settings, referral=v_referral, products=v_products, prod=v_prod, map=v_map, kit=v_kit)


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
    syms = ''.join(f'<symbol id="i-{key}" viewBox="0 0 24 24">{v}</symbol>' for key, v in SPRITE.items())
    data = json.dumps(dict(states=STATES, rank=RANK, plans=PLAN_OF, products={p[0]: dict(t=p[2], d=p[4], u=SITE + p[3], w=p[6]) for p in PRODUCTS},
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
    <button type="button" class="btn btn--sec" data-go="add" data-tip="Добавить монитор · клавиша N">{ico("plus", "ico ico--sm")}Добавить</button>
    <button type="button" class="ibtn" aria-label="Справка" aria-expanded="false" aria-controls="pop-help" data-pop="pop-help" data-tip="Справка, тур и горячие клавиши">{ico("help")}</button>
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
  <ul class="mm__l"><li><a href="?view=settings" data-go="settings">{ico("settings")}Настройки</a></li><li><a href="?view=team" data-go="team">{ico("users")}Команда</a></li><li><a href="?view=referral" data-go="referral">{ico("gift")}Пригласить и получить бонус</a></li><li><a href="{SITE}/">{ico("home")}На сайт</a></li><li><a href="{SITE}/logout">{ico("log-out")}Выйти</a></li></ul></div>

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
