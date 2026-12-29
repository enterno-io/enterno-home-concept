"""Сбои и рейтинги: каталог сервисов, страница сервиса, рейтинги, рейтинг хостингов, карточка провайдера.
Данные в out_data.json: публичные страницы сайта на 29.12.2026. Состояние «сбой» показано на вымышленном сервисе."""
import json
from html import escape as e

import build
from kb_read import K, qa_list, faq_ld
from kb_ref import X, UL
from pack10 import _, btn, fin, hero, ic, sec, table
from pack11 import bar, dl

DATA = json.loads((build.D / 'out_data.json').read_text(encoding='utf-8'))
SVC, WORLD, PROV = DATA['svc'], DATA['world'], DATA['prov']
CAT = {'Госсервисы': ('gov', 'Government'), 'Банки': ('bank', 'Banks'), 'Маркетплейсы': ('shop', 'Marketplaces'), 'Порталы': ('portal', 'Portals'), 'Соцсети': ('social', 'Social'), 'Связь': ('tel', 'Telecom'), 'Медиа': ('media', 'Media'),
       'Доставка': ('post', 'Delivery'), 'Транспорт': ('trip', 'Travel'), 'Финтех': ('fin', 'Fintech'), 'IT': ('it', 'IT'), 'Игры': ('game', 'Gaming'), 'AI': ('ai', 'AI')}
MIX = ('telegram', 'whatsapp', 'discord')  # у них в продукте одна цифра на Россию и зарубеж, поэтому общий процент не показываем


def svcs():
    """В русской версии без ChatGPT, в английской без тех, кто есть среди мировых."""
    w = {r[0] for r in WORLD}
    return [r for r in SVC if (r[0] not in w if K().en() else r[0] != 'chatgpt')]


def u(k):
    return k + X('', '-en') + '.html'


def cpt(t=''):
    """Плашка концепта: откуда взяты цифры."""
    t = t or _('Так страница будет выглядеть на enterno.io. Названия и цифры взяты с сайта 29.12.2026 и сами не обновляются.', 'This is how the page will look on enterno.io. Names and figures were taken from the site on December 29, 2026 and do not update.')
    return f'<div class="cpt" role="note"><details><summary><span>{_("Концепт страницы, данные на 29.12.2026", "Page concept, data as of Dec 29, 2026")}</span><b>{_("Что это", "What is this")}</b>{ic("chevron-down", "ico ico--sm chev")}</summary><p>{t}</p></details></div>'


def finder(lab, ph, groups, n, hint='', extra=''):
    """Поиск и разделы для списка data-fl на этой же странице. Без скрипта скрыты."""
    f = f'<form class="p14f of-f" data-ff hidden role="search"><label class="chk__l" for="of-q">{lab}</label><div class="chk__row"><div class="chk__f">{ic("search", "ico chk__ic")}<input class="chk__in" id="of-q" name="q" type="search" maxlength="100" autocomplete="off" placeholder="{ph}"></div></div>{f"<p class=\"chk__hint\">{hint}</p>" if hint else ""}</form>'
    b = f'<button type="button" class="seg__b p14g" data-k="" aria-pressed="true">{_("Все", "All")} <small>{n}</small></button>' + ''.join(f'<button type="button" class="seg__b p14g" data-k="{k}" aria-pressed="false">{t} <small>{c}</small></button>' for k, t, c in groups)
    return f, f'<div class="p14gs of-g" data-fg hidden role="group" aria-label="{_("Раздел", "Section")}">{b}</div>{extra}<p class="p14n" id="of-n" role="status"></p>'


def nothing(t):
    return f'<div class="ice" id="of-0" hidden><p><b>{_("Ничего не нашлось", "Nothing found")}</b></p><p>{t}</p><button type="button" class="btn btn--ghost" id="of-x">{_("Показать все", "Show all")}</button></div>'


def dot(k, t):
    return f'<span class="o-s is-{k}"><i aria-hidden="true"></i>{t}</span>'


def pct(v):
    return v if K().en() else v.replace('.', ',').replace('%', '\u00a0%')


def ms(v):
    return v.replace(' ms', X('\u00a0мс', '\u00a0ms'))


# ── сбои ──────────────────────────────────────────────────────────────────
SYN = {'telegram': 'телеграм телеграмм тг', 'whatsapp': 'ватсап вацап вотсап', 'discord': 'дискорд', 'youtube': 'ютуб ютьюб', 'ozon': 'озон', 'wildberries': 'вайлдберриз вб wb', 'hh': 'хедхантер хх', 'google': 'гугл', 'tiktok': 'тикток тик ток', 'steam': 'стим', 'twitch': 'твич', 'roblox': 'роблокс', 'okko': 'окко', 'rutube': 'рутуб', 'mailru': 'мейл ру', 'rambler': 'рамблер', 'max': 'макс', 'vk': 'вк', 'nalog': 'налоговая', 'tbank': 'тинькофф т банк', 'sberbank': 'сбер', 'timeweb': 'таймвеб', 'selectel': 'селектел', 'regru': 'рег ру'}


def svc_row(r):
    s, ru, en, c, up, m = r
    n = X(e(ru), e(en))
    href = u('outage-service') if s == 'hh' else K().site('/outages/' + s)
    st = dot('warn', _('Заблокирован в РФ', 'Blocked in Russia')) if 'блок' in m else dot('ok', _('Работает', 'Up'))
    up = f'<span title="{_("Россию и зарубежье считаем отдельно", "Russia and abroad are counted apart")}">{_("по регионам", "by region")}</span>' if s in MIX else pct(up)
    return f'<tr data-g="{CAT[c][0]}" data-q="{e((ru + " " + en + " " + s + " " + c + " " + SYN.get(s, "")).lower())}" data-n="{n.lower()}" data-u="{0 if s in MIX else r[4].rstrip("%")}" data-m="{m.split()[0] if m[0].isdigit() else 99999}"><th scope="row"><a href="{href}">{n}</a><small>{X(c, CAT[c][1])}</small></th><td data-l="{_("Сейчас", "Now")}">{st}</td><td data-l="{_("Ответ", "Response")}">{ms(m) if m[0].isdigit() else "—"}</td><td data-l="{_("За 30 дней", "30 days")}">{up}</td></tr>'


def outages():
    from collections import Counter
    V = svcs()
    n = Counter(r[3] for r in V)
    f, gs = finder(_('Какой сервис не открывается?', 'Which service will not open?'), _('Например, Сбербанк или hh', 'For example, Telegram or hh'), [(CAT[c][0], X(c, CAT[c][1]), k) for c, k in n.items()], len(V))
    now = f'<aside class="frame res o-now" aria-labelledby="ou-h">{bar("ou-h", _("Сейчас", "Right now"), "29.12.2026")}<p class="o-now__b">{ic("circle-check", "ico")}<b>{_("Массовых сбоев нет", "No major outages")}</b></p>' + dl([
        (_('Под наблюдением', 'Watched'), X(f'{len(V)} сервиса', f'{len(V) + len(WORLD)} services')), (_('Со сбоем', 'Down'), '0'), (_('Заблокирован в России', 'Blocked in Russia'), '<a href="%s">WhatsApp</a>' % K().site('/outages/whatsapp')),
        (_('Последний сбой', 'Latest outage'), X(f'<a href="{u("outage-service")}">HeadHunter</a>, 28.12, 15 минут', f'<a href="{u("outage-service")}">HeadHunter</a>, Dec 28, 15 minutes'))]) + '</aside>'
    top = hero(_('Не работает сайт? Проверка сбоев Рунета', 'Is it down? Live outage status'), _('Найдите сервис и узнайте, сбой у него или проблема у вас. Проверяем каждые 5 минут из Москвы.', 'Find a service and see whether it is down or the problem is on your side. We check Russian services from Moscow every 5 minutes.'), f, now, [(_('Сбои', 'Outages'), None)])
    order = f'<p class="pk__r o-sort" hidden><label for="o-sort">{_("Сначала", "Sort by")}</label><select id="o-sort"><option value="">{_("По разделам", "Section")}</option><option value="n">{_("По названию", "Name")}</option><option value="u">{_("Чаще всего недоступны", "Least available")}</option><option value="m">{_("Медленнее отвечают", "Slowest response")}</option></select></p>'
    th = ''.join(f'<th scope="col">{x}</th>' for x in (_('Сервис', 'Service'), _('Сейчас', 'Now'), _('Ответ', 'Response'), _('Доступен за 30 дней', 'Available, 30 days')))
    tb = f'<div class="p10cmp p10t o-t" data-fl tabindex="0" role="region" aria-label="{_("Состояние сервисов", "Service status")}"><table><caption class="sr">{_("Состояние сервисов", "Service status")}</caption><thead><tr>{th}</tr></thead><tbody>{"".join(svc_row(r) for r in V)}</tbody></table></div>'
    lst = sec('list', _('Все сервисы', 'Russian services'), '', gs + order + tb + nothing(X(f'Мы следим не за всеми. Любой адрес можно <a href="{K().L("/ping")}">проверить самому</a>.', f'We do not watch every service. You can <a href="{K().L("/ping")}">check any address</a> yourself.')))
    world = ''
    if K().en():
        rows = [[f'<a href="{K().site("/outages/" + s)}">{e(n)}</a>', c, dot('ok', 'Up'), ms(m)] for s, n, c, m in WORLD]
        world = sec('world', 'Global services', 'Checked every 5 minutes from Frankfurt and New York. We call it an outage only when both cities fail twice in a row.', table('Global services', ['Service', 'Category', 'Now', 'Response'], rows[:20], 'o-t') + f'<details class="faq__i o-more"><summary>{len(rows) - 20} more services{ic("chevron-down", "ico ico--sm chev")}</summary>{table("More global services", ["Service", "Category", "Now", "Response"], rows[20:], "o-t")}</details>')
    me = sec('me', _('Сбой у всех или только у вас', 'Down for everyone or just you'), '', '<ol class="p10s">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in [
        (_('Посмотрите статус здесь', 'Look at the status here'), _('«Сбой» значит, что сервис не ответил нам три раза подряд. Ждать придется всем.', '“Down” means repeated failures: three in a row for Russian services, two in a row in both cities for global ones. Everyone has to wait.')),
        (_('Смените сеть', 'Switch the network'), _('Откройте сайт через мобильный интернет вместо Wi-Fi. Открылся: дело в роутере или провайдере.', 'Open the site on mobile data instead of Wi-Fi. If it opens, the router or provider is to blame.')),
        (_('Выключите VPN и смените DNS', 'Turn off VPN and change DNS'), _('Часть сервисов не пускает зарубежные адреса. Попробуйте DNS 1.1.1.1 или 77.88.8.8.', 'Some services reject foreign addresses. Try DNS 1.1.1.1 or 8.8.8.8.')),
        (_('Проверьте адрес', 'Check the address'), X(f'<a href="{u("availability")}">Проверка из разных городов</a> покажет, где сайт открывается.', f'A <a href="{u("availability")}">check from several cities</a> shows where the site opens.'))]) + '</ol>')
    how = sec('how', _('Как мы решаем, что это сбой', 'How we decide it is an outage'), '', dl([
        (_('Что проверяем', 'What we check'), _('Открываем главную страницу и ждем ответ до 12 секунд, из них на соединение 6', 'We open the home page and wait up to 12 seconds, 6 of them to connect')), (_('Что считаем ошибкой', 'What counts as an error'), _('Код 5xx, нет ответа, ошибка DNS или TLS', 'A 5xx code, no answer, a DNS or TLS error')),
        (_('Когда пишем «Сбой»', 'When we say “Down”'), _('После трех ошибок подряд. Одна ошибка сбоем не считается', 'Russian services: after three errors in a row. Global services: after two in a row in both cities. A single error is not an outage')), (_('Чего не видим', 'What we cannot see'), _('Проходит ли оплата, приходят ли коды, работает ли приложение', 'Whether payments pass, codes arrive or the app works'))]))
    qa = [(_('Как понять, что сервис не работает: это только у меня или у всех?', 'Is the service down for everyone, or just me?'), _('Найдите сервис в таблице. «Сбой» значит, что проблема у него. «Работает» значит, что причина ближе к вам: сеть, DNS, VPN или устройство.', 'Find the service in the table. “Down” means the problem is on its side. “Up” means the cause is closer to you: network, DNS, VPN or device.')),
          (_('Чем это отличается от Downdetector (даундетектора)?', 'How is this different from Downdetector?'), _('Downdetector собирает жалобы. Мы сами открываем сервисы каждые 5 минут, а жалобы показываем отдельно от результата проверки.', 'Downdetector collects user reports. We open the services ourselves every 5 minutes and show user reports apart from the check result.')),
          (_('Почему сервис заблокирован, но помечен как работающий за рубежом?', 'Why is a service blocked in Russia but up abroad?'), _('Для Telegram, WhatsApp и Discord есть вторая проверка из-за рубежа. Если там сервис отвечает, а из Москвы нет, это ограничение доступа.', 'Telegram, WhatsApp and Discord are also checked from abroad. If the service answers there but not in Moscow, access is restricted.')),
          (_('Можно ли узнать о сбое сразу?', 'Can I learn about an outage at once?'), X(f'О сбоях чужих сервисов подписки нет. За своим сайтом следит <a href="{K().L("/monitoring")}">монитор</a>: он пишет в Telegram или на почту.', f'There is no subscription to other services. A <a href="{K().L("/monitoring")}">monitor</a> watches your own site and writes to Telegram or email.'))]
    return cpt() + top + (world + lst if K().en() else lst) + me + how + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('Узнавайте о сбое своего сайта первыми', 'Be the first to know when your site is down'), _('10 мониторов бесплатно, карта не нужна.', '10 monitors free, no card needed.'), btn(_('Следить за сайтом', 'Monitor my site'), K().L('/monitoring')), btn(_('Проверить сейчас', 'Check now'), K().L('/ping'), 'ghost'))


def chart():
    """Время ответа за сутки: настоящие точки со страницы сервиса, полоса показывает сбой 28.12 в 12:20."""
    P = DATA['hh']
    y = lambda v: round(190 - min(v, 7000) / 7000 * 170, 1)
    x = lambda v: round(48 + (v - 52) / 1050 * 740, 1)
    line = 'M' + ' L'.join(f'{x(a)} {y(b)}' for a, b in P)
    g = ''.join(f'<line x1="48" x2="788" y1="{y(v)}" y2="{y(v)}"/><text x="40" y="{y(v) + 4}">{t}</text>' for v, t in ((0, '0'), (2000, '2'), (4000, '4'), (6000, '6')))
    tm = ''.join(f'<text class="o-ch__t" x="{x(52 + k * 1050 / 4)}" y="212">{t}</text>' for k, t in enumerate(('10:40', '16:40', '22:40', '04:40', '10:40')))
    a = 48 + 740 * 100 / 1440
    return f'<svg class="o-ch" viewBox="0 0 800 220" role="img" aria-label="{_("Время ответа за сутки: обычно меньше секунды, 28.12 в 12:20 сбой на 15 минут", "Response time over a day: usually under a second, a 15-minute outage on Dec 28 at 12:20")}"><rect class="o-ch__f" x="{a:.1f}" y="20" width="8" height="170"/><g class="o-ch__g">{g}</g>{tm}<path d="{line}"/></svg>'


def outage_service():
    from svc_c import screen
    N = 'HeadHunter'
    F = _('Сервис-пример', 'Sample Service')
    info = lambda rows, tag='29.12.2026': f'<aside class="frame res sp-i" aria-labelledby="sp-h">{bar("sp-h", _("Что мы видим", "What we see"), tag)}{dl(rows)}</aside>'
    me = f'<div class="ctas"><button type="button" class="btn btn--primary btn--lg" data-me>{_("У меня тоже не работает", "It is down for me too")}</button>{btn(_("Что сделать самому", "What you can do"), "#fix", "ghost")}</div><p class="chk__hint" id="me-n" role="status">{_("За последний час никто не сообщал. Жалобы не меняют результат проверки.", "Nobody reported in the last hour. Reports do not change the check result.")}</p>'
    q = lambda n: X(f'{n} не работает?', f'Is {n} down?')
    st = [('up', _('Работает', 'Up'), 'ok', q(N), _('Сейчас работает. Если у вас не открывается, причина в вашей сети, DNS или VPN.', 'It is up right now. If it does not open for you, the cause is your network, DNS or VPN.'), me, info([(_('Из Москвы', 'From Moscow'), dot('ok', _('Работает', 'Up'))), (_('Ответ', 'Response'), X('596 мс', '596 ms')), (_('Доступен за 30 дней', 'Available, 30 days'), X('99,84 %', '99.84%')), (_('Последний сбой', 'Latest outage'), X('28.12, 15 минут', 'Dec 28, 15 minutes'))])),
          ('down', _('Сбой', 'Down'), 'bad', q(F), _('Сейчас сбой. Сервис не отвечает нам 25 минут, ошибка на его стороне.', 'It is down. The service has not answered us for 25 minutes, the fault is on its side.'), me, info([(_('Из Москвы', 'From Moscow'), dot('bad', _('Не отвечает', 'No answer'))), (_('Началось', 'Started'), X('в 14:05 по Москве', 'at 14:05 Moscow time')), (_('Ошибка', 'Error'), X('Не удалось соединиться за 6 секунд', 'Could not connect within 6 seconds')), (_('Проверок подряд', 'Checks in a row'), '5')], _('пример', 'sample'))),
          ('block', _('Заблокирован', 'Blocked'), 'bad', q(F), _('За рубежом работает, а из Москвы не открывается. Похоже на ограничение доступа, а не на сбой.', 'It works abroad but does not open from Moscow. This looks like restricted access, not an outage.'), me, info([(_('Из Москвы', 'From Moscow'), dot('bad', _('Не открывается', 'Does not open'))), (_('Из-за рубежа', 'From abroad'), dot('ok', _('Работает', 'Up'))), (_('Реестр РКН', 'RKN registry'), f'<a href="{K().L("/rkn")}">{_("Проверить запись", "Check the entry")}</a>')], _('пример', 'sample'))),
          ('stale', _('Нет данных', 'No data'), '', q(F), _('Пока не знаем. Последняя проверка была больше 15 минут назад, поэтому статус не показываем.', 'We do not know yet. The last check was over 15 minutes ago, so we do not show a status.'), me, info([(_('Последняя проверка', 'Last check'), X('22 минуты назад', '22 minutes ago')), (_('Что сделать', 'What to do'), f'<a href="{K().L("/ping")}">{_("Проверить самому", "Check it yourself")}</a>')], _('пример', 'sample')))]
    top = screen(X(N, N), st).replace(f'<span aria-hidden="true">/</span><span aria-current="page">{N}</span>', f'<span aria-hidden="true">/</span><a href="{u("outages")}">{_("Сбои", "Outages")}</a><span aria-hidden="true">/</span><span aria-current="page">{N}</span>')
    ch = sec('day', _('Последние сутки', 'The last 24 hours'), _('Время ответа в секундах. Красная полоса: сбой, время московское.', 'Response time in seconds. The red band is an outage, Moscow time.'), f'<figure class="frame o-fig">{chart()}<figcaption>{_("За другой период:", "Other periods:")} <a href="{K().site("/outages/hh?period=7d")}">{_("7 дней", "7 days")}</a>, <a href="{K().site("/outages/hh?period=30d")}">{_("30 дней", "30 days")}</a></figcaption></figure>')
    H = [('2026-12-28', '12:20', '15 минут', '15 minutes', 'Сервер оборвал соединение', 'The server reset the connection'), ('2026-11-09', '02:05', '4 часа 5 минут', '4 hours 5 minutes', 'Имя hh.ru не находилось в DNS', 'The name hh.ru did not resolve in DNS'), ('2026-09-24', '00:45', '25 минут', '25 minutes', 'Не удалось соединиться за 6 секунд', 'Could not connect within 6 seconds'), ('2026-09-24', '00:05', '25 минут', '25 minutes', 'Не удалось соединиться за 6 секунд', 'Could not connect within 6 seconds')]
    hist = sec('history', _('История сбоев', 'Outage history'), _('За 90 дней два сбоя. Более ранние хранятся здесь же.', 'Two outages in 90 days. Earlier ones stay here too.'), table(_('История сбоев', 'Outage history'), [_('Когда', 'When'), _('Длился', 'Lasted'), _('Что увидела проверка', 'What the check saw')], [[f'{K().day(a)}, {b}', X(c, d), X(f, g)] for a, b, c, d, f, g in H]))
    do = [('globe', _('Открыть из других городов', 'Open from other cities'), _('Видно, где сайт отвечает', 'See where the site answers'), u('availability')), ('server' if 'server' in build.ICONS else 'activity', _('Проверить DNS', 'Check DNS'), _('Находится ли адрес hh.ru', 'Does hh.ru resolve'), K().L('/dns')), ('lock', _('Проверить SSL', 'Check SSL'), _('Срок и цепочка сертификата', 'Certificate expiry and chain'), K().L('/ssl')), ('route', _('Трассировка', 'Traceroute'), _('Где теряется путь', 'Where the path breaks'), K().L('/traceroute'))]
    fix = sec('fix', _('Если не открывается только у вас', 'If it fails only for you'), '', '<ol class="p10s">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in [
        (_('Обновите без кеша', 'Reload without cache'), 'Ctrl+Shift+R' + X(', на Mac Cmd+Shift+R', ', on a Mac Cmd+Shift+R')), (_('Смените сеть', 'Switch the network'), _('Мобильный интернет вместо Wi-Fi', 'Mobile data instead of Wi-Fi')), (_('Выключите VPN', 'Turn off the VPN'), _('Сервис может не пускать зарубежные адреса', 'The service may reject foreign addresses')), (_('Смените DNS', 'Change DNS'), X('Например, 1.1.1.1 или 77.88.8.8', 'For example, 1.1.1.1 or 8.8.8.8'))]) + '</ol><ul class="kb-do kb-do--4 o-do">' + ''.join(f'<li><a href="{h}">{ic(i, "ico")}<b>{t}</b><span>{x}</span></a></li>' for i, t, x, h in do) + '</ul>')
    near = [r for r in svcs() if r[3] == 'Порталы' and r[0] != 'hh']
    other = sec('near', _('Соседние сервисы', 'Related services'), '', '<ul class="p14d o-near">' + ''.join(f'<li><a href="{K().site("/outages/" + r[0])}">{X(e(r[1]) + " не работает?", "Is " + e(r[2]) + " down?")}</a><span>{_("Работает", "Up")}, {ms(r[5])}</span></li>' for r in near) + '</ul>')
    qa = [(X('HeadHunter не работает: это только у меня или у всех?', 'Is HeadHunter down for everyone or just me?'), _('Смотрите статус вверху. «Сбой» значит, что сервис не отвечает и нам. «Работает» значит, что причина в вашей сети или устройстве.', 'Look at the status at the top. “Down” means the service does not answer us either. “Up” means the cause is your network or device.')),
          (X('Почему сегодня не работает HeadHunter?', 'Why is HeadHunter down today?'), _('Мы видим сам сбой и его вид: ошибка сервера, нет ответа, DNS или TLS. Причину называет только сервис.', 'We see the outage and its kind: a server error, no answer, DNS or TLS. Only the service can name the cause.')),
          (X('Как часто бывают сбои у HeadHunter?', 'How often does HeadHunter have outages?'), _('За последние 90 дней два: 28 декабря на 15 минут и 9 ноября на 4 часа 5 минут.', 'Twice in the last 90 days: December 28 for 15 minutes and November 9 for 4 hours 5 minutes.')),
          (X('HeadHunter тормозит: это считается сбоем?', 'HeadHunter is slow: does that count as an outage?'), _('Нет. Замедление видно на графике, а сбоем считаем только ошибки и отсутствие ответа три раза подряд.', 'No. Slowdowns show on the chart, and we count an outage only after three errors or timeouts in a row.'))]
    return cpt() + top + ch + hist + fix + other + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('А ваш сайт сейчас работает?', 'Is your own site up?'), _('Монитор проверит его сам и напишет о сбое.', 'A monitor will check it and tell you about an outage.'), btn(_('Следить за сайтом', 'Monitor my site'), K().L('/monitoring')), btn(_('Все сервисы', 'All services'), u('outages'), 'ghost'))


# ── рейтинги ──────────────────────────────────────────────────────────────
TYPES = {'shared': ('виртуальный', 'shared'), 'vps': ('VPS', 'VPS'), 'dedicated': ('выделенный', 'dedicated'), 'cloud': ('облако', 'cloud')}
FACT = [('ipv6', 'IPv6', 'IPv6'), ('http3', 'HTTP/3', 'HTTP/3'), ('tls13', 'TLS 1.3', 'TLS 1.3'), ('dnssec', 'DNSSEC', 'DNSSEC'), ('status_page', 'Страница статуса', 'Status page'), ('sla_comp', 'SLA с компенсацией', 'SLA with compensation')]
PIL = [('network', 'Сеть', 'Network', 15), ('security', 'Безопасность', 'Security', 10), ('transparency', 'Прозрачность', 'Transparency', 10)]
EN_NAME = {'Спринтхост': 'Sprinthost', 'Джино': 'Jino', 'Макхост': 'Mchost', 'Ростелеком-ЦОД': 'Rostelecom DC'}
RANK = [p for p in PROV if p['b'] is not None]
RULE = [('Доступность', 'Availability', 30, 'пока не измеряем', 'not measured yet'), ('Скорость отклика', 'Response speed', 20, 'пока не измеряем', 'not measured yet'), ('Сеть', 'Network', 15, 'IPv6, HTTP/2, HTTP/3, TLS 1.3, DNSSEC', 'IPv6, HTTP/2, HTTP/3, TLS 1.3, DNSSEC'), ('Отзывы клиентов', 'Customer reviews', 15, 'опубликованных пока нет', 'none published yet'),
        ('Безопасность', 'Security', 10, 'старые версии TLS, HSTS, заголовки, контакт для жалоб', 'old TLS versions, HSTS, headers, abuse contact'), ('Прозрачность', 'Transparency', 10, 'страница статуса, SLA, данные RIPE', 'status page, SLA, RIPE data')]


def pname(p):
    n = p['n']
    if K().en():
        for a, b in EN_NAME.items():
            n = n.replace(a, b)
    return e(n)


def money(v):
    return f'{int(v):,}'.replace(',', '\u00a0') + '\u00a0₽'


def rules():
    return f'<ul class="sv-w o-w">' + ''.join(f'<li><span><b>{X(a, b)}</b><small>{X(c, d)}</small></span><progress max="30" value="{w}" aria-label="{X(a, b)}"></progress><b>{w}</b></li>' for a, b, w, c, d in RULE) + '</ul>'


def ratings():
    top3 = ''.join(f'<li><span>{pname(p)}</span><b>{p["b"]}</b></li>' for p in RANK[:5])
    right = f'<aside class="frame res o-top" aria-labelledby="rt-h">{bar("rt-h", _("Хостинг-провайдеры России", "Russian hosting providers"), "28.12.2026")}<ol>{top3}</ol><a class="p10a" href="{u("rating-hosting")}">{_("Все 27 провайдеров", "All 27 providers")}{ic("arrow-right")}</a></aside>'
    left = f'<div class="ctas">{btn(_("Открыть рейтинг хостингов", "Open the hosting rating"), u("rating-hosting"))}{btn(_("Как считаем", "How we score"), K().site("/methodology/hosting-rating"), "ghost")}</div>'
    how = '<ol class="p10s">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in [
        (_('Сначала формула', 'Formula first'), _('Публикуем веса и правила до того, как появится первый балл.', 'We publish weights and rules before the first score appears.')), (_('Потом замеры', 'Then measurements'), _('Проверяем сами. Данные из рекламы провайдера в балл не идут.', 'We measure ourselves. Provider advertising does not count.')),
        (_('Балл в конце', 'The score comes last'), _('Показываем его, когда измерено хотя бы два раздела. Иначе пишем «нет балла».', 'It appears once at least two sections are measured. Otherwise we say “no score”.')), (_('Все данные открыты', 'All data is open'), _('Каждый замер можно скачать и перепроверить.', 'You can download and recheck every measurement.'))]) + '</ol>'
    base = dl([(_('Провайдеров в справочнике', 'Providers listed'), '49'), (_('С баллом', 'With a score'), '27'), (_('Версия формулы', 'Formula version'), 'v1.2'), (_('Лицензия данных', 'Data license'), 'CC BY 4.0')])
    qa = [(_('Можно ли купить место в рейтинге?', 'Can a provider buy a place?'), _('Нет. Балл считается по формуле из замеров, оплата на него не влияет.', 'No. The score comes from measurements by formula, payment does not affect it.')),
          (_('Почему у некоторых провайдеров нет балла?', 'Why do some providers have no score?'), _('Измерено меньше двух разделов. Ставить ноль было бы неверно, поэтому пишем «нет балла».', 'Fewer than two sections are measured. A zero would be wrong, so we say “no score”.')),
          (_('Появятся ли другие рейтинги?', 'Will there be other ratings?'), _('Раздел на это рассчитан, но сейчас рейтинг один. Дат не обещаем.', 'The section is built for it, but there is one rating now. We promise no dates.'))]
    return cpt() + hero(_('Рейтинги', 'Ratings'), _('Сравниваем сервисы по своим замерам. Формула открыта, данные можно скачать.', 'We compare services by our own measurements. The formula is open and the data can be downloaded.'), left, right, [(_('Рейтинги', 'Ratings'), None)]) \
        + sec('how', _('Как появляется балл', 'How a score appears'), '', how) + sec('one', _('Что уже опубликовано', 'What is published'), _('Рейтинг хостингов: из чего складываются 100 баллов.', 'The hosting rating: what makes up 100 points.'), f'<div class="p10two"><div class="frame">{rules()}</div><div>{base}</div></div>') + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('Выбираете хостинг?', 'Choosing a host?'), _('Отфильтруйте провайдеров по цене, типу и технике.', 'Filter providers by price, type and technology.'), btn(_('Открыть рейтинг', 'Open the rating'), u('rating-hosting')), btn(_('Проверить свой сервер', 'Check your server'), K().L('/ping'), 'ghost'))


def rating_hosting():
    yes = lambda v: f'<span class="o-y is-{"y" if v == 1 else "n" if v == 0 else "u"}">{ic("check" if v == 1 else "x") if v is not None else ""}<span class="{"sr" if v is not None else ""}">{_("да", "yes") if v == 1 else _("нет", "no") if v == 0 else "—"}</span></span>'
    li = ''
    for k, p in enumerate(RANK):
        name = f'<a href="{u("rating-provider") if p["s"] == "selectel" else K().site("/ratings/hosting-russia/" + p["s"])}">{pname(p)}</a>'
        d = f'data-t="{" ".join(p["t"])}" data-r="{p["r"] or 0}" data-f="{" ".join(a for a, b, c in FACT if p["f"].get(a) == 1)}" data-b="{p["b"]}" data-p="{";".join("" if p["p"][a] is None else str(p["p"][a]) for a, *x in PIL)}" data-n="{pname(p).lower()}"'
        bars = ''.join(f'<div><dt>{X(b, c)}</dt><dd>' + (f'<progress max="1" value="{p["p"][a]}" aria-label="{X(b, c)}"></progress><span>{round(p["p"][a] * 100)}</span>' if p['p'][a] is not None else f'<span class="o-na">{_("не измерено", "not measured")}</span>') + '</dd></div>' for a, b, c, w in PIL)
        facts = ''.join(f'<li>{yes(p["f"].get(a))}{X(b, c)}</li>' for a, b, c in FACT)
        li += f'<li class="frame o-p" {d}><div class="o-p__h"><span class="o-p__n">{k + 1}</span><div><h3>{name}</h3><p>{", ".join(X(*TYPES[t]) for t in p["t"]) or _("тип не указан", "type not stated")}</p></div><p class="o-p__b"><b>{p["b"]}</b><small>{_("из 100", "of 100")}</small></p></div><dl class="o-p__d">{bars}</dl><ul class="o-p__f">{facts}</ul><p class="o-p__r">{(_("от", "from") + " " + money(p["r"]) + _(" в месяц", " a month") + f"<small>{_('проверено', 'checked')} {K().day(p['rd'])}</small>") if p["r"] else _("цену не нашли", "price not found")}</p></li>'
    ty = ''.join(f'<label><input type="checkbox" name="t" value="{k}"><span>{X(*v)}</span></label>' for k, v in TYPES.items())
    fc = ''.join(f'<label><input type="checkbox" name="f" value="{a}"><span>{X(b, c)}</span></label>' for a, b, c in FACT)
    pr = ''.join(f'<option value="{v}">{t}</option>' for v, t in [('', _('Любая', 'Any'))] + [(str(v), X(f'до {v} ₽ в месяц', f'up to {v} ₽ a month')) for v in (200, 300, 500, 1000)])
    we = ''.join(f'<p class="o-wt"><label for="w-{a}">{X(b, c)}</label><input type="range" id="w-{a}" min="0" max="30" step="5" value="{w}" data-w="{w}"><output for="w-{a}">{w}</output></p>' for a, b, c, w in PIL)
    form = f'<form class="frame o-flt" id="rf" hidden aria-label="{_("Подбор хостинга", "Host picker")}"><fieldset class="sv-top"><legend>{_("Тип", "Type")}</legend>{ty}</fieldset><fieldset class="sv-top"><legend>{_("Обязательно", "Must have")}</legend>{fc}</fieldset><p class="pk__r"><label for="rf-p">{_("Цена", "Price")}</label><select id="rf-p">{pr}</select></p><details class="o-my"><summary>{_("Задать свои веса", "Set your own weights")}{ic("chevron-down", "ico ico--sm chev")}</summary><p class="chk__hint">{_("Пересчитаем порядок по измеренным разделам. Официальный балл не изменится.", "We will reorder by the measured sections. The official score stays the same.")}</p>{we}</details><div class="o-flt__e"><p id="rf-n" role="status"></p><button type="reset" class="btn btn--ghost btn--sm">{_("Сбросить", "Reset")}</button></div></form>'
    rest = [p for p in PROV if p['b'] is None]
    none = sec('none', _('Пока без балла', 'No score yet'), X(f'{len(rest)} провайдера: измерено меньше двух разделов.', f'{len(rest)} providers: fewer than two sections measured.'), '<p class="o-none">' + ', '.join(f'<a href="{K().site("/ratings/hosting-russia/" + p["s"])}">{pname(p)}</a>' for p in rest) + '</p>')
    right = f'<aside class="frame res" aria-labelledby="rh-h">{bar("rh-h", _("О замерах", "About the data"), "28.12.2026")}' + dl([(_('Провайдеров с баллом', 'Providers with a score'), X('27 из 49', '27 of 49')), (_('Измерено', 'Measured'), _('Сеть, безопасность, прозрачность', 'Network, security, transparency')), (_('Пока нет', 'Not yet'), _('Доступности и скорости отклика', 'Availability and response speed')), (_('Формула', 'Formula'), f'<a href="{K().site("/methodology/hosting-rating")}">v1.2</a>')]) + '</aside>'
    left = f'<div class="ctas">{btn(_("Подобрать хостинг", "Find a host"), "#list")}{btn(_("Скачать CSV", "Download CSV"), "https://enterno.io/ratings/hosting-russia/scores.csv", "ghost")}</div>'
    qa = [(_('Почему здесь нет доступности и скорости?', 'Why are availability and speed missing?'), _('Для честного замера нужны свои тестовые серверы у каждого провайдера. Их пока нет, поэтому эти разделы в балл не входят.', 'A fair measurement needs our own test servers at every provider. We do not have them yet, so these sections are left out.')),
          (_('Высокий балл значит, что хостинг быстрый?', 'Does a high score mean a fast host?'), _('Нет. Сейчас балл говорит о технике сайта провайдера и открытости, а не о скорости вашего сервера.', 'No. For now the score covers the provider site technology and openness, not the speed of your server.')),
          (_('Откуда цены?', 'Where do prices come from?'), _('С сайтов провайдеров: самый дешевый тариф с оплатой помесячно на дату проверки. В балл цена не входит.', 'From provider sites: the cheapest monthly plan on the check date. Price does not affect the score.')),
          (_('Провайдер нашел ошибку. Куда писать?', 'A provider found a mistake. Where to write?'), X('На <a href="mailto:support@enterno.io">support@enterno.io</a>, приложите ссылку на карточку и доказательство.', 'To <a href="mailto:support@enterno.io">support@enterno.io</a>, with a link to the card and the evidence.'))]
    return cpt() + hero(_('Хостинг-провайдеры России: рейтинг', 'Russian hosting providers: rating'), _('27 провайдеров по нашим замерам сети, безопасности и открытости. Доступность и скорость пока не измеряем.', '27 providers by our measurements of network, security and openness. We do not measure availability or speed yet.'), left, right, [(_('Рейтинги', 'Ratings'), u('ratings')), (_('Хостинг-провайдеры', 'Hosting providers'), None)]) \
        + sec('list', _('Подберите хостинг', 'Find a host'), _('Выше стоят те, у кого измерены все три раздела, затем по баллу.', 'Providers with all three sections measured come first, then by score.'), form + f'<ol class="o-ps" id="rl">{li}</ol><div class="ice" id="rl-0" hidden><p><b>{_("Под условия никто не подошел", "No provider fits")}</b></p><p>{_("Уберите одно из обязательных требований или поднимите цену.", "Drop one requirement or raise the price.")}</p></div>') + none \
        + sec('how', _('Из чего складывается балл', 'What makes up the score'), _('Раздел без замеров выходит из расчета и не считается нулем.', 'A section without data leaves the calculation and does not count as zero.'), f'<div class="frame">{rules()}</div>') + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('Уже выбрали хостинг?', 'Already picked a host?'), _('Проверяйте его сами: монитор откроет сайт по расписанию.', 'Check it yourself: a monitor opens your site on schedule.'), btn(_('Следить за сайтом', 'Monitor my site'), K().L('/monitoring')), btn(_('Проверить скорость', 'Test speed'), K().L('/speed'), 'ghost'))


def rating_provider():
    p = next(x for x in PROV if x['s'] == 'selectel')
    NM = {'ipv6': ('Адрес IPv6', 'IPv6 address'), 'http2': ('HTTP/2', 'HTTP/2'), 'http3': ('HTTP/3', 'HTTP/3'), 'tls13': ('TLS 1.3', 'TLS 1.3'), 'dnssec': ('DNSSEC', 'DNSSEC'), 'no_legacy_tls': ('Старые TLS 1.0 и 1.1 выключены', 'Old TLS 1.0 and 1.1 are off'), 'hsts': ('HSTS', 'HSTS'), 'headers_grade': ('Заголовки безопасности', 'Security headers'), 'abuse_contact': ('Контакт для жалоб', 'Abuse contact'), 'status_page': ('Страница статуса', 'Status page'), 'sla_comp': ('SLA с компенсацией', 'SLA with compensation'), 'ripe_complete': ('Данные в RIPE заполнены', 'RIPE data is complete')}
    HOW = {'network': ('запрос к selectel.ru', 'request to selectel.ru'), 'security': ('запрос к selectel.ru', 'request to selectel.ru'), 'transparency': ('сайт провайдера', 'provider site')}
    rows = []
    for a, ru, en, w in PIL:
        for k, v in p['f'].items():
            if DATA['sel'][k][0] == a:
                src = _('реестр RIPE', 'RIPE registry') if k in ('abuse_contact', 'ripe_complete') else X(*HOW[a])
                rows.append([X(*NM[k]), X(ru, en), dot('ok', _('Да', 'Yes')) if v == 1 else dot('bad', _('Нет', 'No')) if v == 0 else dot('warn', _('Оценка C', 'Grade C')), src])
    bars = '<ul class="sv-w o-w">' + ''.join(f'<li><span><b>{X(b, c)}</b><small>{X("вес", "weight")} {w}</small></span><progress max="100" value="{round(p["p"][a] * 100)}" aria-label="{X(b, c)}"></progress><b>{round(p["p"][a] * 100)}</b></li>' for a, b, c, w in PIL) + '</ul>'
    right = f'<aside class="frame res o-card" aria-labelledby="pv-h">{bar("pv-h", _("Балл", "Score"), "28.12.2026")}<p class="o-big"><b>71</b><span>{_("из 100, делит 2–4 место из 27", "of 100, tied for 2nd to 4th of 27")}</span></p>{bars}</aside>'
    left = f'<div class="ctas">{btn(_("Сравнить с другими", "Compare with others"), u("rating-hosting") + "#list")}<a class="btn btn--ghost btn--lg" href="https://selectel.ru" rel="nofollow noopener">{_("Сайт провайдера", "Provider site")}</a></div>'
    price = table(_('Цены Selectel', 'Selectel prices'), [_('Услуга', 'Service'), _('Цена от', 'From'), _('Когда проверили', 'Checked')], [[_('Облако', 'Cloud'), money(949) + _(' в месяц', ' a month'), K().day('2026-09-12')], [_('Выделенный сервер', 'Dedicated server'), money(5390) + _(' в месяц', ' a month'), K().day('2026-09-12')], ['VPS', _('не проверяли', 'not checked'), '—']])
    warn = f'<p class="chk__hint">{_("28.12.2026 цену на сайте провайдера подтвердить не удалось. Уточните ее перед заказом.", "On December 28, 2026 we could not confirm the price on the provider site. Check it before you order.")}</p>'
    rev = f'<div class="ice"><p><b>{_("Отзывов пока нет", "No reviews yet")}</b></p><p>{_("Чтобы написать отзыв, нужны подтвержденная почта и 2FA. Подтвердите еще и свой сайт у провайдера: только такие отзывы идут в оценку клиентов. Все отзывы проходят модерацию.", "You need a confirmed email and 2FA to write a review. Verify your site with this provider too: only verified reviews count toward the customer rating. All reviews are moderated.")}</p>{btn(_("Войти и написать", "Sign in to write"), K().site("/login"), "ghost", False)}<p><a href="{u("reviews-rules")}">{_("Правила отзывов", "Review rules")}</a></p></div>'
    look = '<ul class="kb-do kb-do--4">' + ''.join(f'<li><a href="{K().L(h)}">{ic(i, "ico")}<b>{t}</b><span>{x}</span></a></li>' for i, t, x, h in [('shield', _('Заголовки безопасности', 'Security headers'), _('Какие есть и каких нет', 'What is set and what is missing'), '/security'), ('lock', _('Сертификат', 'Certificate'), _('Срок и версии TLS', 'Expiry and TLS versions'), '/ssl'), ('gauge', _('Скорость сайта', 'Site speed'), _('Время ответа и загрузки', 'Response and load time'), '/speed'), ('globe', 'DNS', _('Записи и серверы имен', 'Records and name servers'), '/dns')]) + '</ul>'
    return cpt() + hero(_('Selectel в рейтинге хостингов', 'Selectel in the hosting rating'), _('VPS, выделенные серверы и облако. Балл по технике и открытости: скорость и доступность серверов мы пока не измеряем.', 'VPS, dedicated servers and cloud. The score covers technology and openness: we do not measure server speed or availability yet.'), left, right, [(_('Рейтинги', 'Ratings'), u('ratings')), (_('Хостинг-провайдеры', 'Hosting providers'), u('rating-hosting')), ('Selectel', None)]) \
        + sec('facts', _('Что показали проверки', 'What the checks showed'), _('12 проверок от 28.12.2026.', '12 checks from December 28, 2026.'), table(_('Проверки Selectel', 'Selectel checks'), [_('Проверка', 'Check'), _('Раздел', 'Section'), _('Результат', 'Result'), _('Откуда', 'Source')], rows)) + sec('price', _('Цены', 'Prices'), _('В балл не входят.', 'Not part of the score.'), price + warn) + sec('reviews', _('Отзывы клиентов', 'Customer reviews'), '', rev) + sec('look', _('Проверить провайдера самому', 'Check the provider yourself'), '', look) \
        + fin(_('Сайт уже на этом хостинге?', 'Already hosted here?'), _('Монитор покажет, как часто он недоступен.', 'A monitor will show how often it is down.'), btn(_('Следить за сайтом', 'Monitor my site'), K().L('/monitoring')), btn(_('Весь рейтинг', 'Full rating'), u('rating-hosting'), 'ghost'))
