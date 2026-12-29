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


def wide(h):
    """Первый экран в одну колонку: справа ничего нет, содержимое начинается сразу под ним."""
    return h.replace('p10h"', 'p10h o-wide"', 1)


def pin(name):
    return f'<button type="button" class="o-pin" data-pin aria-pressed="false" aria-label="{_("Закрепить наверху:", "Pin to the top:")} {name}" hidden>{ic("star")}</button>'


def mine(h, p):
    """Полка закрепленного: заполняет скрипт, хранится в браузере посетителя."""
    return f'<section class="o-mine" id="mine" aria-labelledby="mine-h" hidden><div class="of-gr__h"><h3 id="mine-h">{h}</h3>{p}</div><ul data-mine></ul></section>'


WCAT = {'AI': 'w-ai', 'Email': 'w-mail', 'Work and productivity': 'w-work', 'Cloud and developer': 'w-dev', 'Social and messaging': 'w-soc', 'Video and music': 'w-video', 'Gaming': 'w-game', 'Search': 'w-find'}


def tile(s, n, g, q, st, up, m, href, warn=''):
    """Плитка сервиса: одна разметка на вид «Плитка» и вид «Список»."""
    low = up[:1].isdigit() and float(up.replace(',', '.').split('\u00a0')[0].rstrip('%')) < 99
    u_ = f'<span class="o-tl__u{" is-low" if low else ""}">{up}</span>' if up else ''
    num = up.replace(',', '.').split('\u00a0')[0].rstrip('%') if up[:1].isdigit() else ''
    return f'<li class="o-tl{warn}" data-id="{s}" data-g="{g}" data-q="{e(q.lower())}" data-n="{n.lower()}" data-u="{num or 0}" data-m="{m.split()[0] if m[0].isdigit() else 99999}"><a href="{href}">{n}</a>{pin(n)}<p>{st}<span class="o-tl__m">{ms(m) if m[0].isdigit() else ""}</span>{u_}</p></li>'


def svc_tile(r):
    s, ru, en, c, up, m = r
    blk = 'блок' in m
    st = dot('warn', _('Заблокирован в РФ', 'Blocked in Russia')) if blk else dot('ok', _('Работает', 'Up'))
    return tile(s, X(e(ru), e(en)), 'ru' if K().en() else CAT[c][0], ' '.join((ru, en, s, c, CAT[c][1], SYN.get(s, ''))), st, '' if s in MIX else pct(up), m, u('outage-service') if s == 'hh' else K().site('/outages/' + s), ' is-warn' if blk else '')


def outages():
    from collections import Counter
    V = svcs()
    n = Counter(r[3] for r in V)
    n = {c: n[c] for c in sorted(n, key=['Госсервисы', 'Доставка', 'Банки', 'Маркетплейсы', 'Соцсети', 'Порталы', 'Связь', 'Медиа', 'Финтех', 'IT', 'Транспорт', 'Игры', 'AI'].index)}
    shelf = lambda k, h, li, p='': f'<section class="of-gr o-gr o-n{min(5, li.count("<li"))}" data-gr="{k}"><div class="of-gr__h"><h3>{h}</h3>{p}</div><ul>{li}</ul></section>'
    if K().en():
        w = Counter(r[2] for r in WORLD)
        gs_ = [(WCAT[c], c, k) for c, k in w.items()] + [('ru', 'Russian services', len(V))]
        body = ''.join(shelf(WCAT[c], c, ''.join(tile(s, e(nm), WCAT[c], f'{nm} {s} {c}', dot('ok', 'Up'), '', m, K().site('/outages/' + s)) for s, nm, x, m in WORLD if x == c)) for c in w) \
            + shelf('ru', 'Russian services', ''.join(svc_tile(r) for r in V), '<span class="o-note">Checked from Moscow, with 30-day availability</span>')
    else:
        gs_ = [(CAT[c][0], c, k) for c, k in n.items()]
        body = ''.join(shelf(CAT[c][0], c, ''.join(svc_tile(r) for r in V if r[3] == c)) for c in n)
    total = sum(k for *z, k in gs_)
    f, gs = finder(_('Какой сервис не открывается?', 'Which service will not open?'), _('Например, Сбербанк или hh', 'For example, Telegram or hh'), gs_, total)
    f = f.replace('</form>', f'<ul class="o-sum"><li>{ic("circle-check", "ico")}<span><b>{_("Массовых сбоев нет", "No major outages")}</b> {X(f"{total} сервиса под наблюдением", f"{total} services watched")}</span></li><li>{ic("ban", "ico")}<span><b><a href="{K().site("/outages/whatsapp")}">WhatsApp</a></b> {_("заблокирован в России", "is blocked in Russia")}</span></li><li>{ic("clock", "ico")}<span><b><a href="{u("outage-service")}">HeadHunter</a></b> {X("последний сбой 28.12, 15 минут", "latest outage Dec 28, 15 minutes")}</span></li></ul></form>', 1)
    top = wide(hero(_('Не работает сайт? Проверка сбоев Рунета', 'Is it down? Live outage status'), _('Найдите сервис и узнайте, сбой у него или проблема у вас. Проверяем каждые 5 минут из Москвы.', 'Find a service and see whether it is down or the problem is on your side. Global services are checked from Frankfurt and New York, Russian ones from Moscow.'), f, '', [(_('Сбои', 'Outages'), None)]))
    tools = f'<div class="o-bar" data-bar hidden><p class="pk__r o-sort"><label for="o-sort">{_("Сначала", "Sort by")}</label><select id="o-sort"><option value="">{_("По разделам", "Section")}</option><option value="n">{_("По названию", "Name")}</option>' + ('' if K().en() else '<option value="u">Чаще недоступны</option>') + f'<option value="m">{_("Медленнее отвечают", "Slowest response")}</option></select></p><div class="seg o-view" role="group" aria-label="{_("Вид", "View")}"><button type="button" class="seg__b" data-view="" aria-pressed="true">{_("Плитка", "Tiles")}</button><button type="button" class="seg__b" data-view="rows" aria-pressed="false">{_("Список", "List")}</button></div><p class="o-note">{ic("star")}{_("Отметьте звездой свои сервисы, и они встанут первыми", "Star your services to keep them on top")}</p></div>'
    lst = sec('list', _('Все сервисы', 'All services'), '', gs + tools + f'<div class="o-wall" data-fl data-pins="svc">{mine(_("Мои сервисы", "My services"), "<span class=\"o-note\">" + _("Список хранится только в этом браузере", "Stored only in this browser") + "</span>")}<ul id="o-flat" data-flat hidden></ul>{body}</div>' + nothing(X(f'Мы следим не за всеми. Любой адрес можно <a href="{K().L("/ping")}">проверить самому</a>.', f'We do not watch every service. You can <a href="{K().L("/ping")}">check any address</a> yourself.')))
    me = sec('me', _('Сбой у всех или только у вас', 'Down for everyone or just you'), '', '<ol class="p10s">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in [
        (_('Посмотрите статус здесь', 'Look at the status here'), _('«Сбой» значит, что сервис не ответил нам три раза подряд. Ждать придется всем.', '“Down” means repeated failures: three in a row for Russian services, two in a row in both cities for global ones. Everyone has to wait.')),
        (_('Смените сеть', 'Switch the network'), _('Откройте сайт через мобильный интернет вместо Wi-Fi. Открылся: дело в роутере или провайдере.', 'Open the site on mobile data instead of Wi-Fi. If it opens, the router or provider is to blame.')),
        (_('Выключите VPN и смените DNS', 'Turn off VPN and change DNS'), _('Часть сервисов не пускает зарубежные адреса. Попробуйте DNS 1.1.1.1 или 77.88.8.8.', 'Some services reject foreign addresses. Try DNS 1.1.1.1 or 8.8.8.8.')),
        (_('Проверьте адрес', 'Check the address'), X(f'<a href="{u("availability")}">Проверка из разных городов</a> покажет, где сайт открывается.', f'A <a href="{u("availability")}">check from several cities</a> shows where the site opens.'))]) + '</ol>')
    qa = [(_('Как понять, что сервис не работает: это только у меня или у всех?', 'Is the service down for everyone, or just me?'), _('Найдите сервис на этой странице. «Сбой» значит, что проблема у него. «Работает» значит, что причина ближе к вам: сеть, DNS, VPN или устройство.', 'Find the service on this page. “Down” means the problem is on its side. “Up” means the cause is closer to you: network, DNS, VPN or device.')),
          (_('Как вы решаете, что это сбой?', 'How do you decide it is an outage?'), _('Открываем главную страницу и ждем ответ до 12 секунд, из них на соединение 6. Ошибка: код 5xx, нет ответа, сбой DNS или TLS. «Сбой» пишем после трех ошибок подряд.', 'We open the home page and wait up to 12 seconds, 6 of them to connect. An error is a 5xx code, no answer, a DNS or TLS failure. Russian services are marked “Down” after three errors in a row, global ones after two in a row in both cities.')),
          (_('Чего проверка не видит?', 'What does the check miss?'), _('Проходит ли оплата, приходят ли коды и работает ли приложение. Мы проверяем только сайт.', 'Whether payments pass, codes arrive or the app works. We check only the website.')),
          (_('Чем это отличается от Downdetector (даундетектора)?', 'How is this different from Downdetector?'), _('Downdetector собирает жалобы. Мы сами открываем сервисы каждые 5 минут, а жалобы показываем отдельно от результата проверки.', 'Downdetector collects user reports. We open the services ourselves every 5 minutes and show user reports apart from the check result.')),
          (_('Почему сервис заблокирован, но помечен как работающий за рубежом?', 'Why is a service blocked in Russia but up abroad?'), _('Для Telegram, WhatsApp и Discord есть вторая проверка из-за рубежа. Если там сервис отвечает, а из Москвы нет, это ограничение доступа.', 'Telegram, WhatsApp and Discord are also checked from abroad. If the service answers there but not in Moscow, access is restricted.')),
          (_('Можно ли узнать о сбое сразу?', 'Can I learn about an outage at once?'), X(f'О сбоях чужих сервисов подписки нет. За своим сайтом следит <a href="{K().L("/monitoring")}">монитор</a>: он пишет в Telegram или на почту.', f'There is no subscription to other services. A <a href="{K().L("/monitoring")}">monitor</a> watches your own site and writes to Telegram or email.'))]
    return cpt() + top + lst + me + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('Узнавайте о сбое своего сайта первыми', 'Be the first to know when your site is down'), _('10 мониторов бесплатно, карта не нужна.', '10 monitors free, no card needed.'), btn(_('Следить за сайтом', 'Monitor my site'), K().L('/monitoring')), btn(_('Проверить сейчас', 'Check now'), K().L('/ping'), 'ghost'))


def diag():
    """Вопросы на странице сервиса: каждый ответ ведет к одному выводу."""
    Q = [('q1', _('Откройте hh.ru через мобильный интернет, без Wi-Fi. Получилось?', 'Open hh.ru on mobile data, without Wi-Fi. Does it work?'), [(_('Да, открылся', 'Yes, it opens'), 'r1'), (_('Нет', 'No'), 'q2')]),
         ('q2', _('Другие сайты открываются?', 'Do other websites open?'), [(_('Да', 'Yes'), 'q3'), (_('Нет', 'No'), 'r2')]),
         ('q3', _('Включен VPN или прокси?', 'Is a VPN or proxy on?'), [(_('Да', 'Yes'), 'r3'), (_('Нет', 'No'), 'r4')])]
    R = [('r1', _('Дело в домашней сети', 'Your home network is the cause'), _('Перезагрузите роутер. Не помогло: поставьте в нем DNS 1.1.1.1 или 77.88.8.8.', 'Restart the router. If that fails, set its DNS to 1.1.1.1 or 8.8.8.8.'), '/dns', _('Проверить DNS', 'Check DNS')),
         ('r2', _('Не работает сам интернет', 'Your internet is down'), _('Перезагрузите роутер или телефон и позвоните провайдеру.', 'Restart the router or phone and call your provider.'), '', ''),
         ('r3', _('Скорее всего, мешает VPN', 'The VPN is the likely cause'), _('Выключите его и обновите страницу: сервис может не пускать зарубежные адреса.', 'Turn it off and reload: the service may reject foreign addresses.'), '', ''),
         ('r4', _('Похоже на кеш или маршрут', 'Probably the cache or the route'), _('Обновите страницу без кеша: Ctrl+Shift+R, на Mac Cmd+Shift+R. Потом посмотрите, открывается ли сайт в других городах.', 'Reload without cache: Ctrl+Shift+R, on a Mac Cmd+Shift+R. Then see whether the site opens in other cities.'), '/availability', _('Открыть из других городов', 'Open from other cities'))]
    out = ''.join(f'<div data-n="{k}" tabindex="-1"{" hidden" if j else ""}><p class="o-dg__q">{t}</p><div class="ctas">' + ''.join(f'<button type="button" class="btn btn--ghost" data-to="{to}">{b}</button>' for b, to in a) + '</div></div>' for j, (k, t, a) in enumerate(Q))
    out += ''.join(f'<div data-n="{k}" tabindex="-1" hidden><p class="o-dg__q">{t}</p><p>{x}</p><div class="ctas">' + (btn(l, u('availability') if h == '/availability' else K().L(h), 'primary', False) if h else '') + f'<button type="button" class="btn btn--ghost" data-to="q1">{_("Начать заново", "Start over")}</button></div></div>' for k, t, x, h, l in R)
    return f'<aside class="frame res o-dg" data-dg aria-labelledby="sp-h">{bar("sp-h", _("Не открывается только у вас?", "Does it fail only for you?"), _("до 3 вопросов", "up to 3 questions"))}{out}</aside>'


def days90():
    """90 дней по одному штриху: сбои 09.11 и 28.12."""
    r = ''.join(f'<rect class="{"is-bad" if k in (39, 88) else ""}" x="{k * 10}" width="7" height="36" rx="2"/>' for k in range(90))
    return f'<figure class="o-90"><svg viewBox="0 0 897 36" preserveAspectRatio="none" role="img" aria-label="{_("90 дней: сбои были 09.11.2026 и 28.12.2026", "90 days: outages on Nov 9 and Dec 28, 2026")}">{r}</svg><figcaption><span>{K().day("2026-10-01")}</span><span>{K().day("2026-12-29")}</span></figcaption></figure>'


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
    st = [('up', _('Работает', 'Up'), 'ok', q(N), _('Сейчас работает. Если у вас не открывается, причина в вашей сети, DNS или VPN.', 'It is up right now. If it does not open for you, the cause is your network, DNS or VPN.'), me, diag()),
          ('down', _('Сбой', 'Down'), 'bad', q(F), _('Сейчас сбой. Сервис не отвечает нам 25 минут, ошибка на его стороне.', 'It is down. The service has not answered us for 25 minutes, the fault is on its side.'), me, info([(_('Из Москвы', 'From Moscow'), dot('bad', _('Не отвечает', 'No answer'))), (_('Началось', 'Started'), X('в 14:05 по Москве', 'at 14:05 Moscow time')), (_('Ошибка', 'Error'), X('Не удалось соединиться за 6 секунд', 'Could not connect within 6 seconds')), (_('Проверок подряд', 'Checks in a row'), '5')], _('пример', 'sample'))),
          ('block', _('Заблокирован', 'Blocked'), 'bad', q(F), _('За рубежом работает, а из Москвы не открывается. Похоже на ограничение доступа, а не на сбой.', 'It works abroad but does not open from Moscow. This looks like restricted access, not an outage.'), me, info([(_('Из Москвы', 'From Moscow'), dot('bad', _('Не открывается', 'Does not open'))), (_('Из-за рубежа', 'From abroad'), dot('ok', _('Работает', 'Up'))), (_('Реестр РКН', 'RKN registry'), f'<a href="{K().L("/rkn")}">{_("Проверить запись", "Check the entry")}</a>')], _('пример', 'sample'))),
          ('stale', _('Нет данных', 'No data'), '', q(F), _('Пока не знаем. Последняя проверка была больше 15 минут назад, поэтому статус не показываем.', 'We do not know yet. The last check was over 15 minutes ago, so we do not show a status.'), me, info([(_('Последняя проверка', 'Last check'), X('22 минуты назад', '22 minutes ago')), (_('Что сделать', 'What to do'), f'<a href="{K().L("/ping")}">{_("Проверить самому", "Check it yourself")}</a>')], _('пример', 'sample')))]
    top = screen(X(N, N), st).replace(f'<span aria-hidden="true">/</span><span aria-current="page">{N}</span>', f'<span aria-hidden="true">/</span><a href="{u("outages")}">{_("Сбои", "Outages")}</a><span aria-hidden="true">/</span><span aria-current="page">{N}</span>')
    facts = ''.join(f'<div><dt>{t}</dt><dd>{v}</dd></div>' for t, v in [(_('Ответ в 10:40', 'Response at 10:40'), X('596 мс', '596 ms')), (_('Доступен за 30 дней', 'Available, 30 days'), X('99,84 %', '99.84%')), (_('Последний сбой', 'Latest outage'), X('28.12, 15 минут', 'Dec 28, 15 minutes'))])
    ch = sec('day', _('Последние сутки', 'The last 24 hours'), _('Проверка из Москвы, время ответа в секундах. Красная полоса: сбой.', 'Checked from Moscow, response time in seconds. The red band is an outage.'), f'<figure class="frame o-fig"><dl class="o-facts">{facts}</dl><div class="o-ch__w" tabindex="0" role="region" aria-label="{_("График времени ответа", "Response time chart")}">{chart()}</div><figcaption>{_("За другой период:", "Other periods:")} <a href="{K().site("/outages/hh?period=7d")}">{_("7 дней", "7 days")}</a>, <a href="{K().site("/outages/hh?period=30d")}">{_("30 дней", "30 days")}</a></figcaption></figure>')
    H = [('2026-12-28', '12:20', '15 минут', '15 minutes', 'Сервер оборвал соединение', 'The server reset the connection'), ('2026-11-09', '02:05', '4 часа 5 минут', '4 hours 5 minutes', 'Имя hh.ru не находилось в DNS', 'The name hh.ru did not resolve in DNS'), ('2026-09-24', '00:45', '25 минут', '25 minutes', 'Не удалось соединиться за 6 секунд', 'Could not connect within 6 seconds'), ('2026-09-24', '00:05', '25 минут', '25 minutes', 'Не удалось соединиться за 6 секунд', 'Could not connect within 6 seconds')]
    rows = [f'<li><p><b>{K().day(a)}</b><small>{b}</small></p><p>{X(f, g)}</p><b>{X(c, d)}</b></li>' for a, b, c, d, f, g in H]
    hist = sec('history', _('Сбои за 90 дней: два', 'Outages in 90 days: two'), _('Один штрих равен дню, красный означает сбой. Время московское.', 'One bar is one day, red means an outage. Moscow time.'), f'{days90()}<ol class="o-log">{rows[0]}{rows[1]}</ol><h3 class="o-old">{_("Раньше", "Earlier")}</h3><ol class="o-log">{rows[2]}{rows[3]}</ol>')
    fix = sec('fix', _('Если не открывается только у вас', 'If it fails only for you'), '', '<ol class="p10s">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in [
        (_('Обновите без кеша', 'Reload without cache'), 'Ctrl+Shift+R' + X(', на Mac Cmd+Shift+R', ', on a Mac Cmd+Shift+R')), (_('Смените сеть', 'Switch the network'), _('Мобильный интернет вместо Wi-Fi', 'Mobile data instead of Wi-Fi')), (_('Выключите VPN', 'Turn off the VPN'), _('Сервис может не пускать зарубежные адреса', 'The service may reject foreign addresses')), (_('Смените DNS', 'Change DNS'), X('Например, 1.1.1.1 или 77.88.8.8', 'For example, 1.1.1.1 or 8.8.8.8'))]) + '</ol>')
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


def p100(v):
    """Доля в баллы: половина всегда вверх, как Math.round в скрипте."""
    return int(v * 100 + .5)


def money(v):
    return f'{int(v):,}'.replace(',', '\u00a0') + '\u00a0₽'


def rules():
    return f'<ul class="sv-w o-w">' + ''.join(f'<li><span><b>{X(a, b)}</b><small>{X(c, d)}</small></span><progress max="30" value="{w}" aria-label="{X(a, b)}"></progress><b>{w}</b></li>' for a, b, w, c, d in RULE) + '</ul>'


def ratings():
    """Витрина раздела: посетитель говорит, что ему важно, и сразу видит пятерку."""
    pil = lambda a: [(p, str(p100(p['p'][a]))) for p in sorted((p for p in RANK if p['p'][a] is not None), key=lambda p: -p['p'][a])]
    WAY = [('all', _('Все сразу', 'Everything'), _('Общий балл по формуле', 'Overall score by formula'), '', [(p, str(p['b'])) for p in RANK]),
           ('price', _('Цена', 'Price'), _('Самый дешевый тариф в месяц', 'Cheapest monthly plan'), '?sort=price', [(p, money(p['r'])) for p in sorted((p for p in RANK if p['r']), key=lambda p: int(p['r']))]),
           ('sec', _('Безопасность', 'Security'), _('Балл раздела «Безопасность»', 'Security section score'), '?w=0-30-0', pil('security')),
           ('net', _('Современная сеть', 'Modern network'), _('IPv6, HTTP/3, TLS 1.3, DNSSEC', 'IPv6, HTTP/3, TLS 1.3, DNSSEC'), '?w=30-0-0', pil('network')),
           ('open', _('Гарантии', 'Guarantees'), _('SLA, страница статуса, данные RIPE', 'SLA, status page, RIPE data'), '?w=0-0-30', pil('transparency'))]
    link = lambda p: u('rating-provider') if p['s'] == 'selectel' else K().site('/ratings/hosting-russia/' + p['s'])
    pick = f'<fieldset class="sv-top o-way" id="way"><legend>{_("Что для вас важнее в хостинге?", "What matters most in a host?")}</legend>' + ''.join(f'<label><input type="radio" name="way" value="{k}"{" checked" if k == "all" else ""}><span>{t}</span></label>' for k, t, *z in WAY) + '</fieldset>'
    tops = ''.join(f'<div data-way="{k}"{" hidden" if k != "all" else ""}><p class="o-way__p">{x}</p><ol>' + ''.join(f'<li><a href="{link(p)}">{pname(p)}</a><b>{v}</b></li>' for p, v in rows[:5]) + f'</ol><a class="p10a" href="{u("rating-hosting")}{q}">{_("Показать всех в этом порядке", "See all in this order")}{ic("arrow-right")}</a></div>' for k, t, x, q, rows in WAY)
    right = f'<aside class="frame res o-top" aria-labelledby="rt-h">{bar("rt-h", _("Первые пять", "Top five"), "28.12.2026")}<div aria-live="polite">{tops}</div></aside>'
    left = pick + f'<div class="ctas">{btn(_("Подобрать хостинг", "Find a host"), u("rating-hosting"))}{btn(_("Скачать данные", "Download the data"), "https://enterno.io/ratings/hosting-russia/scores.csv", "ghost")}</div>'
    x, seg, leg = 0, '', ''
    for a, b, w, c, d in RULE:
        on = a in ('Сеть', 'Безопасность', 'Прозрачность')
        seg += f'<rect class="{"is-on" if on else ""}" x="{x * 10 + 2}" width="{w * 10 - 4}" height="44" rx="6"/>'
        x += w
        leg += f'<li class="{"is-on" if on else ""}"><b>{w}</b><span><b>{X(a, b)}</b><small>{X(c, d)}</small></span></li>'
    form = f'<div class="o-rule"><svg viewBox="0 0 1000 44" preserveAspectRatio="none" role="img" aria-label="{_("Измерено 35 весов из 100", "35 of 100 weight points are measured")}">{seg}</svg><ul>{leg}</ul><p class="chk__hint">{_("Синим отмечено то, что уже измеряем. Остальное в балл пока не входит: раздел без замеров не считается нулем.", "Blue marks what we already measure. The rest is not in the score yet: a section without data does not count as zero.")} <a class="o-l" href="{K().site("/methodology/hosting-rating")}">{_("Формула v1.2", "Formula v1.2")}</a></p></div>'
    qa = [(_('Можно ли купить место в рейтинге?', 'Can a provider buy a place?'), _('Нет. Балл считается по формуле из замеров, оплата на него не влияет.', 'No. The score comes from measurements by formula, payment does not affect it.')),
          (_('Откуда берутся данные?', 'Where does the data come from?'), _('Проверяем провайдеров сами и смотрим реестр RIPE. Рекламные обещания в балл не идут. Каждый замер можно скачать, лицензия CC BY 4.0.', 'We check providers ourselves and read the RIPE registry. Advertising claims do not count. Every measurement can be downloaded under CC BY 4.0.')),
          (_('Почему у некоторых провайдеров нет балла?', 'Why do some providers have no score?'), _('Измерено меньше двух разделов. Ставить ноль было бы неверно, поэтому пишем «нет балла». Сейчас балл есть у 27 из 49.', 'Fewer than two sections are measured. A zero would be wrong, so we say “no score”. 27 of 49 have a score now.')),
          (_('Появятся ли другие рейтинги?', 'Will there be other ratings?'), _('Раздел на это рассчитан, но сейчас рейтинг один. Дат не обещаем.', 'The section is built for it, but there is one rating now. We promise no dates.'))]
    return cpt() + hero(_('Рейтинги', 'Ratings'), _('Сравниваем сервисы по своим замерам. Формула открыта, данные можно скачать. Первым вышел рейтинг хостингов.', 'We compare services by our own measurements. The formula is open and the data can be downloaded. Hosting comes first.'), left, right, [(_('Рейтинги', 'Ratings'), None)]) \
        + sec('how', _('Из чего складываются 100 баллов', 'What makes up 100 points'), '', form) + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('Уже выбрали хостинг?', 'Already picked a host?'), _('Проверяйте его сами: монитор откроет сайт по расписанию.', 'Check it yourself: a monitor opens your site on schedule.'), btn(_('Следить за сайтом', 'Monitor my site'), K().L('/monitoring')), btn(_('Проверить свой сервер', 'Check your server'), K().L('/ping'), 'ghost'))


def rating_hosting():
    part = lambda p: f'<p class="o-p__k">{_("измерено 2 раздела из 3", "2 of 3 sections measured")}</p>' if any(v is None for v in p['p'].values()) else ''
    li = ''
    for k, p in enumerate(RANK):
        nm = pname(p)
        name = f'<a href="{u("rating-provider") if p["s"] == "selectel" else K().site("/ratings/hosting-russia/" + p["s"])}">{nm}</a>'
        d = f'data-s="{p["s"]}" data-t="{" ".join(p["t"])}" data-r="{p["r"] or 0}" data-f="{" ".join(a for a, b, c in FACT if p["f"].get(a) == 1)}" data-z="{" ".join(a for a, b, c in FACT if p["f"].get(a) is None)}" data-b="{p["b"]}" data-p="{";".join("" if p["p"][a] is None else str(p["p"][a]) for a, *x in PIL)}" data-n="{nm.lower()}"'
        bars = ''.join(f'<div><dt>{X(b, c)}</dt><dd>' + (f'<progress max="1" value="{p["p"][a]}" aria-label="{X(b, c)}"></progress><span>{p100(p["p"][a])}</span>' if p['p'][a] is not None else f'<span class="o-na">{_("не измерено", "not measured")}</span>') + '</dd></div>' for a, b, c, w in PIL)
        has = [X(b, c) for a, b, c in FACT if p['f'].get(a) == 1]
        price = (f'<b>{_("от", "from")} {money(p["r"])}</b><small>{_("в месяц", "a month")}, {K().day(p["rd"])}</small>') if p['r'] else f'<small>{_("цену не нашли", "price not found")}</small>'
        li += f'<li class="o-p" {d}><p class="o-p__b"><b>{p["b"]}</b><small>{_("из 100", "of 100")}</small></p><div class="o-p__h"><h3><span class="o-p__n">{k + 1}</span> {name}</h3><p>{", ".join(X(*TYPES[t]) for t in p["t"]) or _("тип не указан", "type not stated")}</p>{part(p)}<p class="o-p__f">{ic("check") if has else ""}{", ".join(x if not j or x[1:2].isupper() else x[0].lower() + x[1:] for j, x in enumerate(has)) or _("из шести признаков ни одного", "none of the six features")}</p></div><dl class="o-p__d">{bars}</dl><div class="o-p__r"><p>{price}</p><label class="o-cb" hidden><input type="checkbox" data-cmp value="{p["s"]}"><span>{_("Сравнить", "Compare")}<span class="sr"> {nm}</span></span></label></div></li>'
    ty = ''.join(f'<label><input type="checkbox" name="t" value="{k}"><span>{X(*v)}</span></label>' for k, v in TYPES.items())
    fc = ''.join(f'<label><input type="checkbox" name="f" value="{a}"><span>{X(b, c)}</span></label>' for a, b, c in FACT)
    pr = ''.join(f'<option value="{v}">{t}</option>' for v, t in [('', _('Любая', 'Any'))] + [(str(v), X(f'до {v} ₽ в месяц', f'up to {v} ₽ a month')) for v in (200, 300, 500, 1000)])
    we = ''.join(f'<p class="o-wt"><label for="w-{a}">{X(b, c)}</label><input type="range" id="w-{a}" min="0" max="30" step="5" value="{w}" data-w="{w}"><output for="w-{a}">{w}</output></p>' for a, b, c, w in PIL)
    form = f'<form class="o-flt" id="rf" hidden aria-label="{_("Подбор хостинга", "Host picker")}"><div class="o-flt__t"><p id="rf-n" role="status" tabindex="-1"></p><button type="button" class="btn btn--ghost btn--sm" id="rf-o" aria-expanded="false">{ic("settings")}<span>{_("Фильтры", "Filters")}</span></button></div><p class="pk__r"><label for="rf-s">{_("Сначала", "Sort by")}</label><select id="rf-s"><option value="">{_("Как в рейтинге", "Rating order")}</option><option value="price">{_("Дешевле", "Lowest price")}</option></select></p><p class="pk__r"><label for="rf-p">{_("Цена", "Price")}</label><select id="rf-p">{pr}</select></p><fieldset class="o-ck"><legend>{_("Тип", "Type")}</legend>{ty}</fieldset><fieldset class="o-ck"><legend>{_("Обязательно", "Must have")}</legend>{fc}</fieldset><details class="o-my"><summary>{_("Свои веса", "Your own weights")}{ic("chevron-down", "ico ico--sm chev")}</summary><p class="chk__hint">{_("Пересчитаем порядок. Официальный балл не изменится.", "We will reorder the list. The official score stays the same.")}</p>{we}</details><button type="reset" class="btn btn--ghost btn--sm">{_("Сбросить", "Reset")}</button></form>'
    PS = [('leaf', _('Небольшой сайт', 'A small site'), _('Виртуальный, до 300 ₽', 'Shared, up to 300 ₽'), 't=shared&p=300'), ('shopping-cart', _('Интернет-магазин', 'An online store'), _('SLA с компенсацией и страница статуса', 'SLA with compensation, status page'), 'f=sla_comp,status_page'), ('server', _('Проект на VPS', 'A project on a VPS'), _('VPS, сначала дешевле', 'VPS, cheapest first'), 't=vps&sort=price'), ('zap', _('Быстрые протоколы', 'Fast protocols'), 'HTTP/3, TLS 1.3, IPv6', 'f=http3,tls13,ipv6')]
    ps = f'<div class="o-ps4" id="ps" role="group" aria-label="{_("Готовые подборки", "Ready-made picks")}" hidden>' + ''.join(f'<button type="button" data-ps="{q}" aria-pressed="false">{ic(i, "ico")}<b>{t}</b><span>{x}</span></button>' for i, t, x, q in PS) + '</div>'
    rest = [p for p in PROV if p['b'] is None]
    none = sec('none', _('Пока без балла', 'No score yet'), X(f'{len(rest)} провайдера: измерено меньше двух разделов.', f'{len(rest)} providers: fewer than two sections measured.'), '<p class="o-none">' + ', '.join(f'<a href="{K().site("/ratings/hosting-russia/" + p["s"])}">{pname(p)}</a>' for p in rest) + '</p>')
    qa = [(_('Из чего складывается балл?', 'What makes up the score?'), X(f'Сейчас из трех разделов: сеть (вес 15), безопасность (10) и прозрачность (10). Раздел без замеров выходит из расчета и не считается нулем. Вся <a href="{u("ratings")}#how">формула</a> открыта.', f'Three sections for now: network (weight 15), security (10) and transparency (10). A section without data leaves the calculation and does not count as zero. The full <a href="{u("ratings")}#how">formula</a> is open.')),
          (_('Почему здесь нет доступности и скорости?', 'Why are availability and speed missing?'), _('Для честного замера нужны свои тестовые серверы у каждого провайдера. Их пока нет, поэтому эти разделы в балл не входят.', 'A fair measurement needs our own test servers at every provider. We do not have them yet, so these sections are left out.')),
          (_('Высокий балл значит, что хостинг быстрый?', 'Does a high score mean a fast host?'), _('Нет. Сейчас балл говорит о технике сайта провайдера и открытости, а не о скорости вашего сервера.', 'No. For now the score covers the provider site technology and openness, not the speed of your server.')),
          (_('Откуда цены?', 'Where do prices come from?'), _('С сайтов провайдеров: самый дешевый тариф с оплатой помесячно на дату проверки. В балл цена не входит.', 'From provider sites: the cheapest monthly plan on the check date. Price does not affect the score.')),
          (_('Провайдер нашел ошибку. Куда писать?', 'A provider found a mistake. Where to write?'), X('На <a href="mailto:support@enterno.io">support@enterno.io</a>, приложите ссылку на карточку и доказательство.', 'To <a href="mailto:support@enterno.io">support@enterno.io</a>, with a link to the card and the evidence.'))]
    FJ = json.dumps({'f': [[a, X(b, c)] for a, b, c in FACT], 'p': [X(b, c) for a, b, c, w in PIL], 't': {k: X(*v) for k, v in TYPES.items()}}, ensure_ascii=False)
    cmp_ = f'<section class="frame o-cmp" id="cmp" aria-labelledby="cmp-h" tabindex="-1" hidden><div class="frame__bar"><h3 class="pkr__t" id="cmp-h">{_("Сравнение", "Comparison")}</h3><button type="button" class="btn btn--ghost btn--sm" data-cx>{_("Закрыть", "Close")}</button></div><div id="cmp-t"></div></section>'
    tray = f'<div class="o-tray" id="tray" hidden><p role="status"></p><div><button type="button" class="btn btn--primary btn--sm" data-cg>{_("Сравнить", "Compare")}</button><button type="button" class="btn btn--ghost btn--sm" data-cx>{_("Очистить", "Clear")}</button></div></div>'
    return cpt() + wide(hero(_('Хостинг-провайдеры России: рейтинг', 'Russian hosting providers: rating'), _('27 провайдеров по нашим замерам сети, безопасности и открытости. Доступность и скорость пока не измеряем.', '27 providers by our measurements of network, security and openness. We do not measure availability or speed yet.'), ps, '', [(_('Рейтинги', 'Ratings'), u('ratings')), (_('Хостинг-провайдеры', 'Hosting providers'), None)])) \
        + f'<section class="sec o-split" id="list" aria-labelledby="list-h"><h2 class="sr" id="list-h">{_("Провайдеры", "Providers")}</h2><div class="o-side">{form}</div><div>{cmp_}<p class="chk__hint o-ord" id="rl-o">{_("Сначала те, у кого измерены все три раздела, затем по баллу.", "Providers with all three sections measured come first, then by score.")}</p><ol class="o-ps" id="rl">{li}</ol><div class="ice" id="rl-0" hidden><p><b>{_("Под условия никто не подошел", "No provider fits")}</b></p><p>{_("Уберите одно из обязательных требований или поднимите цену.", "Drop one requirement or raise the price.")}</p></div><p class="chk__hint o-src">{_("Замеры от 28.12.2026.", "Measured on December 28, 2026.")} <a class="o-l" href="https://enterno.io/ratings/hosting-russia/scores.csv">{_("Скачать CSV", "Download CSV")}</a></p></div></section>{tray}<script type="application/json" id="rl-d">{FJ}</script>' + none \
        + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('Уже выбрали хостинг?', 'Already picked a host?'), _('Проверяйте его сами: монитор откроет сайт по расписанию.', 'Check it yourself: a monitor opens your site on schedule.'), btn(_('Следить за сайтом', 'Monitor my site'), K().L('/monitoring')), btn(_('Проверить скорость', 'Test speed'), K().L('/speed'), 'ghost'))


def rating_provider():
    p = next(x for x in PROV if x['s'] == 'selectel')
    NM = {'ipv6': ('Адрес IPv6', 'IPv6 address'), 'http2': ('HTTP/2', 'HTTP/2'), 'http3': ('HTTP/3', 'HTTP/3'), 'tls13': ('TLS 1.3', 'TLS 1.3'), 'dnssec': ('DNSSEC', 'DNSSEC'), 'no_legacy_tls': ('Старые TLS 1.0 и 1.1 выключены', 'Old TLS 1.0 and 1.1 are off'), 'hsts': ('HSTS', 'HSTS'), 'headers_grade': ('Заголовки безопасности', 'Security headers'), 'abuse_contact': ('Контакт для жалоб', 'Abuse contact'), 'status_page': ('Страница статуса', 'Status page'), 'sla_comp': ('SLA с компенсацией', 'SLA with compensation'), 'ripe_complete': ('Данные в RIPE заполнены', 'RIPE data is complete')}
    HOW = {'network': ('запрос к selectel.ru', 'request to selectel.ru'), 'security': ('запрос к selectel.ru', 'request to selectel.ru'), 'transparency': ('сайт провайдера', 'provider site')}
    num = lambda v: X(f'{v:.1f}'.replace('.', ','), f'{v:.1f}')
    W = sum(w for *z, w in PIL)
    cols, lost, total = '', [], 0
    for a, ru, en, w in PIL:
        ks = [k for k in p['f'] if DATA['sel'][k][0] == a]
        mx = w / W * 100
        one, got, li = mx / len(ks), 0, ''
        for k in sorted(ks, key=lambda k: -p['f'][k]):
            v = p['f'][k]
            got += v * one
            if v < 1:
                lost.append((one * (1 - v), X(*NM[k])))
            src = _('реестр RIPE', 'RIPE registry') if k in ('abuse_contact', 'ripe_complete') else X(*HOW[a])
            res = _('Есть', 'Yes') if v == 1 else _('Нет', 'No') if v == 0 else _('Оценка C', 'Grade C')
            li += f'<li class="is-{"y" if v == 1 else "n" if v == 0 else "h"}">{ic("check" if v == 1 else "x" if v == 0 else "minus", "ico")}<span><b>{X(*NM[k])}</b><small>{res}, {src}</small></span><i>{"+" + num(v * one) if v else "0"}</i></li>'
        total += got
        cols += f'<section class="frame o-led__c" aria-labelledby="led-{a}"><h3 id="led-{a}">{X(ru, en)}</h3><p>{_("Очков", "Points")} <b>{num(got)}</b> {_("из", "of")} {num(mx)}</p><progress max="100" value="{round(got / mx * 100)}" aria-label="{X(ru, en)}"></progress><ul>{li}</ul></section>'
    assert round(total) == p['b'], total
    lost.sort(key=lambda x: -x[0])
    gap = ''.join(f'<li><span>{t}</span><b>+{num(v)}</b></li>' for v, t in lost)
    right = f'<aside class="frame res o-card" aria-labelledby="pv-h">{bar("pv-h", _("Балл", "Score"), "28.12.2026")}<p class="o-big"><b>71</b><span>{_("из 100, делит 2–4 место из 27", "of 100, tied for 2nd to 4th of 27")}</span></p><p class="o-gap__h">{_("Чего не хватает до 100", "What is missing to reach 100")}</p><ul class="o-gap">{gap}</ul></aside>'
    left = f'<div class="ctas">{btn(_("Сравнить с другим", "Compare with another"), "#vs")}<a class="btn btn--ghost btn--lg" href="https://selectel.ru" rel="nofollow noopener">{_("Сайт провайдера", "Provider site")}</a></div>'
    D = [{'s': x['s'], 'n': pname(x), 'b': x['b'], 'r': int(x['r'] or 0), 'f': [x['f'].get(k) for k in NM]} for x in RANK]
    opt = ''.join(f'<option value="{x["s"]}"{" selected" if x["s"] == "timeweb" else ""}>{x["n"]}, {x["b"]}</option>' for x in D if x['s'] != 'selectel')
    vs = f'<div class="frame o-vs" id="vsf" data-u="{u("rating-hosting")}" hidden><p class="pk__r"><label for="vs-s">{_("Selectel и", "Selectel and")}</label><select id="vs-s">{opt}</select></p><div id="vs-r" aria-live="polite"></div></div><script type="application/json" id="vs-d">{json.dumps({"k": [X(*NM[k]) for k in NM], "p": D}, ensure_ascii=False)}</script>'
    price = '<ul class="o-price">' + ''.join(f'<li><span>{a}</span><b>{b}</b><small>{c}</small></li>' for a, b, c in [(_('Облако', 'Cloud'), _('от ', 'from ') + money(949), _('в месяц, проверено ', 'a month, checked ') + K().day('2026-09-12')), (_('Выделенный сервер', 'Dedicated server'), _('от ', 'from ') + money(5390), _('в месяц, проверено ', 'a month, checked ') + K().day('2026-09-12')), ('VPS', '—', _('цену не проверяли', 'price not checked'))]) + '</ul>'
    warn = f'<p class="chk__hint">{_("28.12.2026 цену на сайте провайдера подтвердить не удалось. Уточните ее перед заказом.", "On December 28, 2026 we could not confirm the price on the provider site. Check it before you order.")}</p>'
    rev = f'<h3>{_("Отзывов пока нет", "No reviews yet")}</h3><p>{_("Чтобы написать отзыв, нужны подтвержденная почта и 2FA. Подтвердите еще и свой сайт у провайдера: только такие отзывы идут в оценку клиентов.", "You need a confirmed email and 2FA to write a review. Verify your site with this provider too: only verified reviews count toward the customer rating.")}</p><div class="ctas">{btn(_("Войти и написать", "Sign in to write"), K().site("/login"), "ghost", False)}<a class="p10a" href="{u("reviews-rules")}">{_("Правила отзывов", "Review rules")}{ic("arrow-right")}</a></div>'
    look = ', '.join(f'<a class="o-l" href="{K().L(h)}?url=selectel.ru">{t}</a>' for t, h in [(_('заголовки', 'headers'), '/security'), (_('сертификат', 'certificate'), '/ssl'), (_('скорость', 'speed'), '/speed'), ('DNS', '/dns')])
    return cpt() + hero(_('Selectel в рейтинге хостингов', 'Selectel in the hosting rating'), _('VPS, выделенные серверы и облако. Балл по технике и открытости: скорость и доступность серверов мы пока не измеряем.', 'VPS, dedicated servers and cloud. The score covers technology and openness: we do not measure server speed or availability yet.'), left, right, [(_('Рейтинги', 'Ratings'), u('ratings')), (_('Хостинг-провайдеры', 'Hosting providers'), u('rating-hosting')), ('Selectel', None)]) \
        + sec('facts', _('Как сложился 71 балл', 'How 71 points add up'), _('12 проверок от 28.12.2026. Очки пересчитаны на 100: измерены три раздела из шести.', '12 checks from December 28, 2026. Points are scaled to 100, since three of six sections are measured.'), f'<div class="o-led">{cols}</div><p class="chk__hint o-look">{_("Перепроверьте сами:", "Check it yourself:")} {look}.</p>') \
        + sec('vs', _('Сравните с другим провайдером', 'Compare with another provider'), _('Покажем только различия.', 'We show only the differences.'), vs) \
        + sec('price', _('Цены и отзывы', 'Prices and reviews'), _('Цены в балл не входят.', 'Prices are not part of the score.'), f'<div class="p10two"><div>{price}{warn}</div><div class="upk" id="reviews">{rev}</div></div>') \
        + fin(_('Сайт уже на этом хостинге?', 'Already hosted here?'), _('Монитор покажет, как часто он недоступен.', 'A monitor will show how often it is down.'), btn(_('Следить за сайтом', 'Monitor my site'), K().L('/monitoring')), btn(_('Весь рейтинг', 'Full rating'), u('rating-hosting'), 'ghost'))
