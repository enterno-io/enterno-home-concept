"""Поиск по сайту, общий FAQ, шпаргалки, отчет о безопасности сайтов, мониторинг для российского бизнеса."""
import json
import re
from html import escape as e, unescape

import build
from kb_read import K, qa_list, faq_ld
from kb_ref import X
from out_a import DATA, SYN, WORLD, cpt, finder, nothing, svcs, u
from pack10 import _, btn, fin, hero, ic, sec, table
from pack11 import bar, dl

# ── поиск ─────────────────────────────────────────────────────────────────
KIND = [('tool', 'Инструменты', 'Tools'), ('article', 'Статьи', 'Articles'), ('error', 'Ошибки', 'Errors'), ('code', 'Коды ответа', 'Status codes'), ('header', 'Заголовки', 'Headers'), ('port', 'Порты', 'Ports'), ('dns', 'DNS', 'DNS records'), ('recipe', 'Рецепты', 'Cookbook'), ('term', 'Глоссарий', 'Glossary'), ('service', 'Сбои', 'Outages'), ('faq', 'Вопросы', 'Questions'), ('cheat', 'Шпаргалки', 'Cheat sheets')]
SRC = {'article': 'articles', 'error': 'ssl-errors', 'code': 'status-codes', 'header': 'headers', 'port': 'ports', 'dns': 'dns-record', 'recipe': 'cookbook', 'term': 'glossary'}


def index():
    """Индекс из готовых страниц концепта: [вид, заголовок, пояснение, адрес, слова]."""
    out, l = [], X('ru', 'en')
    raw = (build.D / 'tools-data.js').read_text(encoding='utf-8')
    tools = json.loads(raw[raw.index('{'):raw.rindex('}') + 1])[l]
    for g in tools['groups']:
        for t in g['items']:
            out.append(['tool', t['t'], t['d'], K().L(t['h']), t['h'].strip('/').replace('-', ' ') + ' ' + g['name']])
    text = lambda h: re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
    for kind, f in SRC.items():
        s = (build.D / u(f)).read_text(encoding='utf-8')
        n = 0
        for q, b in re.findall(r'<li[^>]*data-q="([^"]*)"[^>]*>(.*?)</li>', s, re.S):
            a = re.search(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>(.*)', b, re.S)
            if not a:
                continue
            h = re.search(r'<h[34][^>]*>(.*?)</h[34]>', a[2], re.S)
            title, sub = (text(h[1]), text(a[2][h.end():])) if h else (text(re.split(r'</b>\s*<span>(?!.*</span></a>)', a[2])[0]), text(a[3]))
            out.append([kind, title, sub[:150], a[1], unescape(q)[:140]])
            n += 1
        assert n, f
    for r in svcs():
        out.append(['service', X(r[1] + ' не работает?', 'Is ' + r[2] + ' down?'), _('Состояние сейчас и история сбоев', 'Current status and outage history'), u('outage-service') if r[0] == 'hh' else K().site('/outages/' + r[0]), r[0] + ' ' + r[1] + ' ' + r[2] + ' ' + SYN.get(r[0], '')])
    if l == 'en':
        out += [['service', 'Is ' + r[1] + ' down?', 'Current status and outage history', K().site('/outages/' + r[0]), r[0] + ' ' + r[1] + ' ' + r[2]] for r in WORLD]
    for k, v in DATA['faq'][l].items():
        out += [['faq', q, a[:150], u('faq') + '?q=' + q.split('?')[0][:60].replace(' ', '+').replace('&', ''), s.replace('-', ' ')] for q, a, s in v]
    for t, (rows, cats) in DATA['snip'][l].items():
        out += [['cheat', (r[2] if l == 'ru' else r[1]) + ' · ' + TOOL[t], r[3].split('\n')[0][:110], u('cheatsheets') + '?cat=' + t, t + ' ' + r[1]] for r in rows]
    bad = [r for r in out if l == 'ru' and 'ChatGPT' in r[1] + r[2]]
    if l == 'en':
        out = [r[:4] + [re.sub(r'[А-Яа-яЁё]+', '', r[4])] for r in out]
    return [r for r in out if r not in bad]


def search():
    ix = index()
    pop = ''.join(f'<button type="button" class="p12re" data-sq="{e(x)}">{e(x)}</button> ' for x in [_('сертификат истек', 'certificate expired'), '502', 'SPF', _('порт 443', 'port 443'), 'robots.txt', _('hh не работает', 'hh down')])
    form = f'<form class="p14f os-f" id="os" role="search" action="{K().site("/search")}" method="get"><label class="chk__l" for="os-q">{_("Что найти", "What to find")}</label><div class="chk__row"><div class="chk__f">{ic("search", "ico chk__ic")}<input class="chk__in" id="os-q" name="q" type="search" maxlength="100" autocomplete="off" placeholder="{_("Ошибка, инструмент или адрес сайта", "An error, a tool or a website address")}"></div><button class="btn btn--primary btn--lg" type="submit">{_("Найти", "Search")}</button></div><p class="p14try">{_("Часто ищут:", "Popular:")} {pop}</p></form>'
    kinds = ''.join(f'<button type="button" class="seg__b p14g" data-kind="{k}" aria-pressed="false" hidden>{X(a, b)} <small></small></button>' for k, a, b in KIND)
    start = ''.join(f'<li><a href="{K().L(h)}">{ic(i, "ico")}<b>{t}</b><span>{x}</span></a></li>' for i, t, x, h in [
        ('alert-triangle', _('Расшифровать ошибку', 'Decode an error'), _('Текст из браузера или журнала', 'Text from a browser or log'), '/ssl-errors'), ('list', _('Все инструменты', 'All tools'), _('69 проверок по задачам', '69 checks by task'), '/tools'),
        ('activity', _('Сбои сервисов', 'Service outages'), _('Что не работает сейчас', 'What is down now'), '/outages'), ('book-open', _('Статьи', 'Articles'), _('Инструкции и разборы', 'How-tos and breakdowns'), '/articles')])
    res = f'''<section class="sec os-r" id="os-r" aria-labelledby="os-h" hidden><h2 id="os-h"></h2><p class="os-s" id="os-s" role="status"></p><div id="os-go"></div><div class="p14gs" role="group" aria-label="{_("Где искать", "Where to search")}" id="os-k"><button type="button" class="seg__b p14g" data-kind="" aria-pressed="true">{_("Все", "All")} <small></small></button>{kinds}</div><ol class="os-l" id="os-l"></ol><button type="button" class="btn btn--ghost" id="os-m" hidden>{_("Показать еще", "Show more")}</button>
      <div class="ice" id="os-0" hidden><p><b>{_("Ничего не нашлось", "Nothing found")}</b></p><p>{_("Попробуйте одно слово или код ошибки. Можно и спросить нас: ответим за рабочий день.", "Try a single word or an error code. You can also ask us: we reply within a business day.")}</p><a class="btn btn--ghost" href="{u("contact")}">{_("Написать в поддержку", "Contact support")}</a></div></section>'''
    data = json.dumps({'k': {k: X(a, b) for k, a, b in KIND}, 'r': ix, 't': [[t, K().L(h)] for t, h in ((_('Доступность', 'Availability'), '/ping'), ('SSL', '/ssl'), ('DNS', '/dns'), (_('Скорость', 'Speed'), '/speed'), (_('Безопасность', 'Security'), '/security'))]}, ensure_ascii=False).replace('</', '<\\/')
    return cpt(_('Поиск работает прямо в макете: по страницам концепта, инструментам и сбоям. На сайте он ищет по всему содержимому.', 'Search works right in this mockup: over concept pages, tools and outages. On the site it covers all content.')) + hero(_('Поиск по сайту', 'Search the site'), _('Инструменты, статьи, коды ошибок, порты и команды. Введете адрес сайта, предложим проверку.', 'Tools, articles, error codes, ports and commands. Enter a website address and we will offer a check.'), form, '', [(_('Поиск', 'Search'), None)]).replace('p10h"', 'p10h os-top"', 1) \
        + res + sec('start', _('С чего начать', 'Where to start'), '', f'<ul class="kb-do kb-do--4">{start}</ul>') + f'<script type="application/json" id="os-d">{data}</script>'


# ── FAQ ───────────────────────────────────────────────────────────────────
TOPIC = [('open', 'Сайт не открывается', 'Site will not open', '/ping', 'Проверить доступность', 'Check availability'), ('ssl', 'SSL-сертификат', 'SSL certificate', '/ssl', 'Проверить сертификат', 'Check a certificate'), ('dns', 'DNS и домен', 'DNS and domain', '/dns', 'Посмотреть записи', 'Look up records'), ('mail', 'Почта и спам', 'Email and spam', '/email-check', 'Проверить почту домена', 'Check domain email'),
         ('seo', 'Поиск и скорость', 'Search and speed', '/seo-audit', 'Проверить страницу', 'Audit a page'), ('mon', 'Мониторинг', 'Monitoring', '/monitoring', 'О мониторинге', 'About monitoring'), ('law', '152-ФЗ и РКН', 'Russian data law', '/compliance-152', 'Проверить сайт на 152-ФЗ', 'Check a site for 152-FZ'), ('acc', 'Тарифы и аккаунт', 'Plans and account', '/pricing', 'Сравнить тарифы', 'Compare plans')]


def faq():
    A = dict(DATA['faq'][X('ru', 'en')])
    A['acc'] = [[_('Нужна ли регистрация, чтобы проверить сайт?', 'Do I need to sign up to check a site?'), _('Для большинства проверок нет. Аккаунт нужен для мониторинга, истории и больших лимитов.', 'Not for most checks. You need an account for monitoring, history and higher limits.'), ''],
                [_('Сколько мониторов бесплатно?', 'How many monitors are free?'), _('Десять, проверка раз в 5 минут. Карта не нужна.', 'Ten, checked every 5 minutes. No card needed.'), ''],
                [_('Как вернуть деньги?', 'How do I get a refund?'), X(f'Физлицо может запросить возврат в течение 7 дней после оплаты, если тарифом почти не пользовались. Условия в <a href="{u("offer")}">оферте</a>.', f'An individual can request a refund within 7 days of payment if the plan was barely used. See the <a href="{u("offer")}">terms</a>.'), '']]
    n = sum(len(v) for v in A.values())
    f, gs = finder(_('Ваш вопрос', 'Your question'), _('Например, письма в спаме', 'For example, lower TTL'), [(k, X(a, b), len(A[k])) for k, a, b, *z in TOPIC], n)
    src = lambda s: f' <a href="{K().site("/s/" + s)}">{_("Подробнее", "Read more")}</a>' if s else ''
    grp = ''
    for k, a, b, h, ra, rb in TOPIC:
        q = ''.join(f'<details class="faq__i" id="q-{k}-{j}" data-g="{k}" data-q="{e((q + " " + re.sub("<[^>]+>", "", x)).lower())}"><summary>{e(q)}{ic("chevron-down", "ico ico--sm chev")}</summary><p>{x if s == "" else e(x)}{src(s)}</p></details>' for j, (q, x, s) in enumerate(A[k]))
        grp += f'<div class="of-gr" data-gr="{k}"><div class="of-gr__h"><h3 id="{k}">{X(a, b)}</h3><a class="p10a" href="{K().L(h)}">{X(ra, rb)}{ic("arrow-right")}</a></div><div class="kb-faq">{q}</div></div>'
    more = '<ul class="p14d">' + ''.join(f'<li><a href="{h}">{t}</a><span>{x}</span></li>' for h, t, x in [
        (K().L('/glossary'), _('Глоссарий', 'Glossary'), _('330 вопросов о терминах', '330 questions about terms')), (K().L('/how-to'), _('Инструкции', 'How-to guides'), _('373 вопроса о настройке', '372 setup questions')), (K().L('/ssl-errors'), _('Ошибки', 'Errors'), _('390 вопросов об ошибках SSL и сети', '379 questions about SSL and network errors')), (K().L('/ports'), _('Порты', 'Ports'), _('195 вопросов о портах', '195 questions about ports')),
        (K().site('/research'), _('Исследования', 'Research'), _('169 вопросов о данных', '169 questions about data')), (K().site('/alternatives'), _('Сравнения сервисов', 'Service comparisons'), _('146 вопросов', '189 questions'))]) + '</ul>'
    right = f'<aside class="frame res" aria-labelledby="fq-h">{bar("fq-h", _("Не нашли ответ?", "No answer here?"))}<p class="o-ask">{_("Напишите нам, ответим за рабочий день. Приложите адрес сайта и текст ошибки.", "Write to us, we reply within a business day. Include the site address and the error text.")}</p><div class="ctas">{btn(_("Написать", "Contact us"), u("contact"), "ghost", False)}{btn(_("Справка", "Help"), u("help"), "ghost", False)}</div></aside>'
    qa = [(q, x) for k in ('open', 'ssl', 'dns', 'mail') for q, x, s in A[k][:3]]
    return cpt() + hero(_('Частые вопросы о сайтах, SSL, DNS и мониторинге', 'FAQ: websites, SSL, DNS and monitoring'), _('Короткие ответы по задачам. Почти под каждым ответом есть ссылка на подробный разбор.', 'Short answers grouped by task. Most link to a detailed page.'), f, right, [(_('Вопросы и ответы', 'FAQ'), None)]) + sec('list', _('Ответы по темам', 'Answers by topic'), '', gs + f'<div data-fl>{grp}</div>' + nothing(_('Попробуйте одно слово или напишите нам.', 'Try a single word or write to us.'))) + sec('more', _('Ответы в других разделах', 'Answers in other sections'), '', more) + faq_ld([(e(a), b) for a, b in qa]) \
        + fin(_('Ответ проще увидеть на своем сайте', 'See the answer on your own site'), _('Проверьте адрес: результат за минуту, без регистрации.', 'Check an address: results in a minute, no sign-up.'), btn(_('Проверить сайт', 'Check a website'), K().L('/tools')), btn(_('Написать в поддержку', 'Contact support'), u('contact'), 'ghost'))


# ── шпаргалки ─────────────────────────────────────────────────────────────
TOOL = {'curl': 'curl', 'nginx': 'nginx', 'htaccess': '.htaccess'}


def cheatsheets():
    S = DATA['snip'][X('ru', 'en')]
    f, gs = finder(_('Найти команду', 'Find a command'), _('Например, редирект или gzip', 'For example, redirect or gzip'), [(t, TOOL[t], len(S[t][0])) for t in S], sum(len(v[0]) for v in S.values()),
                   extra=f'<form class="o-host" id="ch" hidden><label for="ch-h">{_("Подставить свой домен", "Use your own domain")}</label><input class="pk__in" id="ch-h" type="text" inputmode="url" autocomplete="off" spellcheck="false" placeholder="example.com" aria-describedby="ch-e"><p class="chk__hint" id="ch-e" role="status">{_("Заменим example.com во всех командах.", "We will replace example.com in every command.")}</p></form>')
    body, n = '', 0
    for t, (rows, cats) in S.items():
        for c, name in cats:
            li = ''
            for r in (x for x in rows if x[0] == c):
                n += 1
                ttl = r[2] if not K().en() else r[1]
                sub = f'<p>{e(r[2])}</p>' if K().en() else ''
                li += f'<li data-g="{t}" data-q="{e((t + " " + name + " " + r[1] + " " + r[2] + " " + r[3]).lower())}"><h4>{e(ttl)}</h4>{sub}<div class="cb"><pre class="p10pre" id="s{n}" tabindex="0"><code>{e(r[3])}</code></pre><button type="button" class="btn btn--ghost btn--sm" data-copy="s{n}" aria-label="{_("Скопировать:", "Copy:")} {e(ttl)}">{ic("copy")}<span>{_("Скопировать", "Copy")}</span></button></div></li>'
            if li:
                body += f'<div class="of-gr" data-gr="{t}"><h3 id="{t}-{c}">{TOOL[t]}: {e(name[0].lower() + name[1:] if name[:2] not in ("SS", "CO", "Lo", "Ra") else name)}</h3><ul class="o-sn">{li}</ul></div>'
    top = [('curl -I https://example.com', _('Посмотреть заголовки ответа', 'See response headers')), ('curl -sS -o /dev/null -w "%{http_code}" https://example.com', _('Узнать только код ответа', 'Get only the status code')), ('nginx -t && nginx -s reload', _('Проверить настройки и применить', 'Test the config and reload'))]
    right = f'<aside class="frame res o-first" aria-labelledby="cs-h">{bar("cs-h", _("Нужны чаще всего", "Used most often"))}' + ''.join(f'<p>{b}</p><code>{e(a)}</code>' for a, b in top) + '</aside>'
    ref = '<ul class="p14d">' + ''.join(f'<li><a href="{K().L(h)}">{t}</a><span>{x}</span></li>' for h, t, x in [
        ('/status-codes', _('Коды ответа HTTP', 'HTTP status codes'), _('Что значит 301, 404 или 502', 'What 301, 404 or 502 means')), ('/headers', _('Заголовки HTTP', 'HTTP headers'), 'HSTS, CSP, Cache-Control'), ('/ports', _('Порты', 'Ports'), _('Какой сервис на каком порту', 'Which service uses which port')), ('/dns-record', _('Записи DNS', 'DNS records'), 'A, MX, TXT, CAA'),
        ('/cookbook', _('Рецепты', 'Cookbook'), _('Скрипты мониторинга и оповещений', 'Monitoring and alert scripts')), ('/how-to', _('Инструкции', 'How-to guides'), _('Настройка по шагам', 'Step-by-step setup'))]) + '</ul>'
    warn = f'<p class="o-warn">{ic("alert-triangle")}<span>{_("Перед правкой nginx или .htaccess сохраните копию файла. Ключ -k в curl отключает проверку сертификата: он только для отладки. HSTS с preload трудно отменить: начните с короткого срока. Let’s Encrypt больше не поддерживает OCSP, для его сертификатов строки ssl_stapling не нужны.", "Back up the file before you edit nginx or .htaccess. The -k flag in curl turns off certificate checks: use it for debugging only. HSTS with preload is hard to undo: start with a short max-age. Let’s Encrypt no longer runs OCSP, so its certificates do not need ssl_stapling.")}</span></p>'
    return cpt() + hero(_('Шпаргалки curl, nginx и .htaccess', 'curl, nginx and .htaccess cheat sheets'), _('121 готовая команда. Подставьте свой домен, скопируйте и вставьте.', '121 ready commands. Put in your domain, copy and paste.'), f, right, [(_('Шпаргалки', 'Cheat sheets'), None)]) + sec('list', _('Все команды', 'All commands'), '', gs + warn + f'<div data-fl id="cs">{body}</div>' + nothing(_('Попробуйте название команды или слово из нее.', 'Try a command name or a word from it.'))) + sec('ref', _('Справочники', 'References'), '', ref) \
        + fin(_('Проверьте, что настройка сработала', 'Check that the setting works'), _('Посмотрим на ваш сайт снаружи: заголовки, редиректы и сжатие.', 'We will look at your site from outside: headers, redirects and compression.'), btn(_('Проверить заголовки', 'Check headers'), K().site('/')), btn(_('Проверить редиректы', 'Check redirects'), K().L('/redirects'), 'ghost'))


# ── отчет ─────────────────────────────────────────────────────────────────
SHARE = [('https', 'Главная открывается по HTTPS', 'Home page opens over HTTPS', '67,3', '75,1', '9 498'), ('hsts', 'Есть заголовок HSTS', 'HSTS header is set', '69,0', '58,2', '5 501'), ('hsts1', 'HSTS на год и дольше', 'HSTS for a year or longer', '55,4', '44,8', '5 501'), ('pre', 'HSTS готов к списку preload', 'HSTS is ready for the preload list', '23,4', '16,3', '5 501'), ('csp', 'Работает Content-Security-Policy', 'Content-Security-Policy is enforced', '51,6', '35,1', '5 501'), ('cspr', 'CSP только в режиме отчета', 'CSP in report-only mode', '4,0', '4,1', '5 501'),
         ('tls13', 'Поддерживает TLS 1.3', 'TLS 1.3 is supported', '90,6', '90,1', '7 220'), ('tls10', 'Принимает старый TLS 1.0', 'Old TLS 1.0 is accepted', '20,7', '25,5', '7 220'), ('exp', 'Сертификат истек', 'Certificate has expired', '0,0', '0,3', '7 220'), ('soon', 'Сертификат истечет за 14 дней', 'Certificate expires within 14 days', '1,4', '1,0', '7 220'), ('bots', 'robots.txt закрывает хотя бы одного ИИ-робота', 'robots.txt blocks at least one AI crawler', '20,9', '17,2', '6 594'), ('llms', 'Есть файл llms.txt', 'llms.txt is published', '16,8', '11,6', '7 278')]
BOTS = [('GPTBot', 'OpenAI', 0, '15,0'), ('ClaudeBot', 'Anthropic', 0, '14,5'), ('Google-Extended', 'Google', 0, '13,1'), ('Applebot-Extended', 'Apple', 0, '12,5'), ('PerplexityBot', 'Perplexity', 1, '9,2'), ('OAI-SearchBot', 'OpenAI', 1, '6,5'), ('Claude-SearchBot', 'Anthropic', 1, '6,4')]
TERM = [('до 47 дней', 'up to 47 days', '0,8'), ('48–100 дней', '48–100 days', '54,1'), ('101–200 дней', '101–200 days', '31,9'), ('больше 200 дней', 'over 200 days', '13,3')]


def d(v):
    return v if not K().en() else v.replace(',', '.') if ',' in v else v.replace(' ', ',')


def web_security():
    pc = lambda v: d(v) + X('\u00a0%', '%')
    num = lambda v: float(v.replace(',', '.'))
    bars = lambda rows, mx: '<ul class="sv-w o-w">' + ''.join(f'<li><span><b>{a}</b><small>{b}</small></span><progress max="{mx}" value="{num(v)}" aria-label="{a}"></progress><b>{pc(v)}</b></li>' for a, b, v in rows) + '</ul>'
    key = f'<aside class="frame res" aria-labelledby="ws-h">{bar("ws-h", _("Главное", "Key figures"), _("ноябрь 2026", "November 2026"))}<dl class="sv-n">' + ''.join(f'<div><dt>{X(a, b)}</dt><dd>{pc(v)}</dd></div>' for a, b, v in [('ставят HSTS', 'set HSTS', '58,2'), ('применяют CSP', 'enforce CSP', '35,1'), ('принимают старый TLS 1.0', 'accept old TLS 1.0', '25,5'), ('закрывают хотя бы одного ИИ-робота', 'block at least one AI crawler', '17,2')]) + '</dl></aside>'
    left = f'<div class="ctas">{btn(_("Скачать CSV", "Download CSV"), "https://enterno.io/state-of-web-security.csv")}{btn(_("Сравнить свой сайт", "Compare your site"), "#you", "ghost")}</div>'
    ask = [('hsts', _('Есть HSTS', 'HSTS is set')), ('csp', _('Работает CSP', 'CSP is enforced')), ('tls13', 'TLS 1.3'), ('tls10', _('TLS 1.0 выключен', 'TLS 1.0 is off')), ('llms', _('Есть llms.txt', 'llms.txt is published'))]
    val = {k: num(v) for k, a, b, t, v, n in SHARE}
    you = f'<form class="frame o-you" id="you-f"><fieldset class="sv-top"><legend>{_("Что есть на вашем сайте", "What your site has")}</legend>' + ''.join(f'<label><input type="checkbox" value="{k}" data-v="{100 - val[k] if k == "tls10" else val[k]:.1f}"><span>{t}</span></label>' for k, t in ask) + f'</fieldset><ul class="o-you__r" id="you-r" aria-live="polite"></ul><p class="chk__hint">{_("Не знаете? Проверьте:", "Not sure? Check:")} <a href="{K().L("/security")}">{_("заголовки", "headers")}</a>, <a href="{K().L("/ssl")}">TLS</a>, <a href="{K().L("/llms-txt")}">llms.txt</a>.</p></form>'
    allt = table(_('Все показатели', 'All figures'), [_('Показатель', 'Figure'), _('Первая тысяча', 'Top 1,000'), _('Весь список', 'Full list'), _('Измерено сайтов', 'Sites measured')], [[X(a, b), pc(t), f'<b>{pc(v)}</b>', d(n).replace(' ', '\u00a0')] for k, a, b, t, v, n in SHARE])
    role = (_('обучение моделей', 'model training'), _('поиск и ответы', 'search and answers'))
    bots = f'<div class="frame">{bars([(a, b + ", " + role[c], v) for a, b, c, v in BOTS], 20)}</div>'
    term = f'<div class="frame">{bars([(X(a, b), "", v) for a, b, v in TERM], 60)}</div>'
    how = dl([(_('Выборка', 'Sample'), _('Первые 10 000 доменов рейтинга Tranco от 04.11.2026', 'First 10,000 domains of the Tranco list, November 4, 2026')), (_('Когда', 'When'), _('05.11.2026', 'November 5, 2026')), (_('Откуда', 'From where'), _('Один сервер в Сингапуре', 'One server in Singapore')), (_('Что запрашивали', 'What we requested'), _('Главную страницу, robots.txt, llms.txt и два соединения TLS', 'The home page, robots.txt, llms.txt and two TLS connections')),
              (_('Что не вошло', 'What was left out'), _('195 сайтов с запрещенным содержимым, 239 закрылись в robots.txt, 68 ответили на robots.txt ошибкой', '195 sites with prohibited content, 239 opted out in robots.txt, 68 returned an error for robots.txt'))])
    lim = '<ul class="p10l">' + ''.join(f'<li>{ic("circle-help")}<span>{x}</span></li>' for x in [_('Сайты, которые не пускают иностранные или серверные адреса, из подсчета выпали.', 'Sites that reject foreign or data-center addresses dropped out of the count.'), _('Читали только главную. Заголовки других страниц могут отличаться.', 'We read only the home page. Other pages may send different headers.'), _('Доли считали от сайтов, где показатель удалось измерить, поэтому базы разные.', 'Shares are based on sites where the figure could be measured, so the bases differ.')]) + '</ul>'
    cite = _('Enterno.io. Безопасность популярных сайтов: топ-10 000, ноябрь 2026. CC BY 4.0. https://enterno.io/state-of-web-security', 'Enterno.io. State of Web Security: the top 10,000 sites, November 2026. CC BY 4.0. https://enterno.io/en/state-of-web-security')
    from pack11 import code
    own = f'<div class="p10two"><div class="upk"><h3>{_("Как сослаться", "How to cite")}</h3><p>{_("Данные можно использовать свободно, со ссылкой на источник.", "You may use the data freely with a link to the source.")}</p>{code("ws-c", cite, _("Ссылка", "Citation"))}</div><div class="upk" id="owners"><h3>{_("Вы владелец сайта?", "Do you own a site?")}</h3><p>{_("Чтобы наш робот больше не приходил, добавьте правило в robots.txt. Личных данных он не собирает, формы не отправляет.", "To keep our crawler away, add a rule to robots.txt. It collects no personal data and submits no forms.")}</p>{code("ws-r", "User-agent: EnternoResearch" + chr(10) + "Disallow: /", "robots.txt")}</div></div>'
    return cpt() + hero(_('Безопасность популярных сайтов: топ-10 000', 'State of Web Security: the top 10,000 sites'), _('Мы проверили HTTPS, заголовки, TLS и правила для ИИ-роботов на самых популярных доменах мира. Данные открыты.', 'We checked HTTPS, headers, TLS and AI crawler rules on the most popular domains in the world. The data is open.'), left, key, [(_('Исследования', 'Research'), K().site('/research')), (_('Безопасность сайтов', 'Web security'), None)]) \
        + sec('you', _('Сравните со своим сайтом', 'Compare with your site'), '', you) + sec('all', _('Все показатели', 'All figures'), '', allt) + sec('bots', _('Каких ИИ-роботов закрывают', 'Which AI crawlers get blocked'), _('Доля сайтов, где robots.txt запрещает роботу главную страницу.', 'Share of sites whose robots.txt keeps the crawler off the home page.'), bots) \
        + sec('term', _('На сколько выпускают сертификаты', 'How long certificates last'), _('С 15 марта 2027 года новые публичные сертификаты будут действовать не дольше 100 дней, с 2029 года не дольше 47.', 'From March 15, 2027 new public certificates may last at most 100 days, and from 2029 at most 47.'), term) + sec('how', _('Как мы измеряли', 'How we measured'), '', how + lim) + sec('use', _('Данные и робот', 'Data and crawler'), '', own) \
        + fin(_('Проверьте безопасность своего сайта', 'Check the security of your site'), _('Покажем, каких заголовков не хватает и как их добавить.', 'We will show which headers are missing and how to add them.'), btn(_('Проверить сайт', 'Check a site'), K().L('/security')), btn(_('Проверить SSL', 'Check SSL'), K().L('/ssl'), 'ghost'))


# ── российский бизнес ─────────────────────────────────────────────────────
def yandex_stack():
    left = f'<div class="ctas">{btn(_("Начать бесплатно", "Start free"), K().L("/register"))}{btn(_("Проверить сайт на 152-ФЗ", "Check a site for 152-FZ"), K().L("/compliance-152"), "ghost")}</div>'
    right = f'<aside class="frame res" aria-labelledby="ys-h">{bar("ys-h", _("Коротко", "In brief"))}' + dl([(_('Основная точка проверки', 'Main check location'), _('Москва', 'Moscow')), (_('Данные аккаунта', 'Account data'), _('Хранятся в России', 'Stored in Russia')), (_('Оплата', 'Payment'), _('В рублях через Robokassa', 'In rubles via Robokassa')), (_('Бесплатно', 'Free'), _('10 мониторов, раз в 5 минут', '10 monitors, every 5 minutes'))]) + '</aside>'
    why = '<ul class="p10g">' + ''.join(f'<li>{ic(i, "ico")}<h3>{a}</h3><p>{b}</p><a class="p10a" href="{K().L(h)}">{t}{ic("arrow-right")}</a></li>' for i, a, b, h, t in [
        ('map-pin', _('Видите сайт как клиент из России', 'See the site as a customer in Russia'), _('Проверяем из Москвы. Зарубежные города добавляются с тарифа «Штурман».', 'We check from Moscow. Cities abroad are available from the Navigator plan.'), '/monitoring', _('О мониторинге', 'About monitoring')),
        ('ban', _('Узнаете о записи в реестре РКН', 'Learn about an RKN registry entry'), _('Проверим домен и адрес сервера по реестру блокировок.', 'We look up the domain and the server address in the blocking registry.'), '/rkn', _('Проверить домен', 'Check a domain')),
        ('file-text', _('Найдете проблемы с 152-ФЗ', 'Find 152-FZ problems'), _('Формы без согласия, зарубежные счетчики, нет политики. Это подсказка, а не заключение юриста.', 'Forms without consent, foreign trackers, a missing policy. This is a hint, not legal advice.'), '/compliance-152', _('Проверить сайт', 'Check a site')),
        ('sparkles', _('Получите разбор на русском', 'Get a summary in Russian'), _('Русские пояснения к проверкам готовит YandexGPT. Число разборов зависит от тарифа.', 'Russian summaries are written by YandexGPT. The number depends on the plan.'), '/pricing', _('Лимиты тарифов', 'Plan limits')),
        ('bell', _('Сбой придет туда, где вы работаете', 'Alerts arrive where you work'), _('Telegram, почта, Битрикс24, Mattermost и другие каналы.', 'Telegram, email, Bitrix24, Mattermost and other channels.'), '/integrations', _('Все каналы', 'All channels')),
        ('calculator', _('Оплатите в рублях', 'Pay in rubles'), _('Платеж проходит через Robokassa, чек приходит на почту.', 'Payment goes through Robokassa, the receipt comes by email.'), '/payment', _('Способы оплаты', 'Payment methods'))]) + '</ul>'
    lay = table(_('Чем закрыть каждую задачу', 'How to cover each task'), [_('Что может сломаться', 'What can break'), _('Как заметить', 'How to notice'), _('Чем проверить сейчас', 'Check it now')], [[a, b, f'<a href="{K().L(h)}">{t}</a>'] for a, b, h, t in [
        (_('Домен и DNS', 'Domain and DNS'), _('Монитор срока домена и записей DNS', 'Domain expiry and DNS monitor'), '/dns', 'DNS'), (_('Сертификат', 'Certificate'), _('Предупреждение до окончания срока', 'A warning before it expires'), '/ssl', 'SSL'), (_('Хостинг', 'Hosting'), _('Монитор доступности из Москвы', 'Uptime monitor from Moscow'), '/ping', _('Доступность', 'Availability')),
        (_('Почта домена', 'Domain email'), _('Проверка SPF, DKIM и DMARC', 'SPF, DKIM and DMARC check'), '/email-check', _('Почта', 'Email')), (_('Формы и согласия', 'Forms and consents'), _('Проверка сайта на 152-ФЗ', '152-FZ site check'), '/compliance-152', _('152-ФЗ', '152-FZ')), (_('Доступ из России', 'Access from Russia'), _('Реестр РКН и проверка по городам', 'RKN registry and city check'), '/rkn', _('Реестр РКН', 'RKN registry'))]])
    lim = '<ul class="p10l">' + ''.join(f'<li>{ic("circle-help")}<span>{x}</span></li>' for x in [
        _('Подключить ваш Яндекс Вебмастер или Метрику к аккаунту пока нельзя.', 'You cannot connect your Yandex Webmaster or Metrica to the account yet.'),
        *([f'Some data may be processed by services abroad. The full list is in the <a href="{u("privacy")}">privacy policy</a>.'] if K().en() else []),
        _('Проверка находит видимые нарушения. Соответствие 152-ФЗ она не подтверждает.', 'The check finds visible violations. It does not certify 152-FZ compliance.')]) + '</ul>'
    qa = [(_('Подойдет ли сервис, если сайт на Битриксе или Tilda?', 'Does it work for Bitrix or Tilda sites?'), _('Да. Мы проверяем сайт снаружи, ставить на него ничего не нужно.', 'Yes. We check the site from outside, there is nothing to install.')),
          (_('Можно ли оплатить с расчетного счета?', 'Can a company pay by invoice?'), X('Напишите на <a href="mailto:sales@enterno.io">sales@enterno.io</a>, пришлем условия и счет.', 'Write to <a href="mailto:sales@enterno.io">sales@enterno.io</a> for terms and an invoice.')),
          (_('Заблокируют ли сайт из-за проверки?', 'Can a check get my site blocked?'), _('Нет. Проверка открывает страницу как обычный посетитель и ничего никуда не сообщает.', 'No. The check opens the page like a normal visitor and reports nothing to anyone.')),
          (_('Что делать, если домен попал в реестр?', 'What if my domain is in the registry?'), X(f'Узнайте основание записи и устраните причину. Порядок описан в <a href="{K().site("/s/how-to-remove-site-from-rkn-registry")}">инструкции</a>.', f'Find the reason for the entry and fix it. The steps are in the <a href="{K().site("/s/how-to-remove-site-from-rkn-registry")}">guide</a>.'))]
    return cpt() + hero(_('Мониторинг сайтов для российского бизнеса', 'Website monitoring for business in Russia'), _('Проверяем сайт из Москвы, следим за сертификатом, доменом и реестром РКН. О сбое пишем в Telegram, Битрикс24 или на почту.', 'We check the site from Moscow and watch the certificate, domain and RKN registry. Alerts go to Telegram, Bitrix24 or email.'), left, right, [(_('Мониторинг', 'Monitoring'), K().L('/monitoring')), (_('Для бизнеса в России', 'For business in Russia'), None)]) \
        + sec('why', _('Что вы получите', 'What you get'), '', why) + sec('map', _('Что может сломаться и как это заметить', 'What can break and how to notice'), '', lay) + sec('limits', _('Чего сервис не делает', 'What the service does not do'), '', lim) + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('Поставьте сайт под наблюдение', 'Start watching your site'), _('10 мониторов бесплатно, карта не нужна.', '10 monitors free, no card needed.'), btn(_('Создать аккаунт', 'Create account'), K().L('/register')), btn(_('Сравнить тарифы', 'Compare plans'), K().L('/pricing'), 'ghost'))
