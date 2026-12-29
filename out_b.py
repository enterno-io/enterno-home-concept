"""Поиск по сайту, общий FAQ, шпаргалки, отчет о безопасности сайтов, мониторинг для российского бизнеса."""
import json
import re
from html import escape as e, unescape

import build
from kb_read import K, qa_list, faq_ld
from kb_ref import X
from out_a import DATA, SYN, WORLD, cpt, finder, mine, nothing, pin, svcs, u, wide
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
    res = f'''<section class="sec os-r" id="os-r" aria-labelledby="os-h" hidden><h2 id="os-h"></h2><p class="os-s" id="os-s" role="status"></p><div id="os-go"></div><div class="p14gs" role="group" aria-label="{_("Где искать", "Where to search")}" id="os-k"><button type="button" class="seg__b p14g" data-kind="" aria-pressed="true">{_("Все", "All")} <small></small></button>{kinds}</div><div class="frame os-best" id="os-b" hidden></div><ol class="os-l" id="os-l"></ol><button type="button" class="btn btn--ghost" id="os-m" hidden>{_("Показать еще", "Show more")}</button>
      <div class="ice" id="os-0" hidden><p><b>{_("Ничего не нашлось", "Nothing found")}</b></p><p>{_("Попробуйте одно слово или код ошибки. Можно и спросить нас: ответим за рабочий день.", "Try a single word or an error code. You can also ask us: we reply within a business day.")}</p><a class="btn btn--ghost" href="{u("contact")}">{_("Написать в поддержку", "Contact support")}</a></div></section>'''
    data = json.dumps({'k': {k: X(a, b) for k, a, b in KIND}, 'r': ix, 't': [[t, K().L(h)] for t, h in ((_('Доступность', 'Availability'), '/ping'), ('SSL', '/ssl'), ('DNS', '/dns'), (_('Скорость', 'Speed'), '/speed'), (_('Безопасность', 'Security'), '/security'))]}, ensure_ascii=False).replace('</', '<\\/')
    rec = f'<div class="o-rec" id="os-rec" hidden><div class="of-gr__h"><h3>{_("Вы недавно искали", "Your recent searches")}</h3><button type="button" class="btn btn--ghost btn--sm" data-rx>{_("Очистить", "Clear")}</button></div><p></p></div>'
    return cpt(_('Поиск работает прямо в макете: по страницам концепта, инструментам и сбоям. На сайте он ищет по всему содержимому.', 'Search works right in this mockup: over concept pages, tools and outages. On the site it covers all content.')) + hero(_('Поиск по сайту', 'Search the site'), _('Инструменты, статьи, коды ошибок, порты и команды. Введете адрес сайта, предложим проверку.', 'Tools, articles, error codes, ports and commands. Enter a website address and we will offer a check.'), form, '', [(_('Поиск', 'Search'), None)]).replace('p10h"', 'p10h o-wide"', 1) \
        + res + sec('start', _('С чего начать', 'Where to start'), '', rec + f'<ul class="kb-do kb-do--4">{start}</ul>') + f'<script type="application/json" id="os-d">{data}</script>'


# ── FAQ ───────────────────────────────────────────────────────────────────
TOPIC = [('open', 'Сайт не открывается', 'Site will not open', '/ping', 'Проверить доступность', 'Check availability'), ('ssl', 'SSL-сертификат', 'SSL certificate', '/ssl', 'Проверить сертификат', 'Check a certificate'), ('dns', 'DNS и домен', 'DNS and domain', '/dns', 'Посмотреть записи', 'Look up records'), ('mail', 'Почта и спам', 'Email and spam', '/email-check', 'Проверить почту домена', 'Check domain email'),
         ('seo', 'Поиск и скорость', 'Search and speed', '/seo-audit', 'Проверить страницу', 'Audit a page'), ('mon', 'Мониторинг', 'Monitoring', '/monitoring', 'О мониторинге', 'About monitoring'), ('law', '152-ФЗ и РКН', 'Russian data law', '/compliance-152', 'Проверить сайт на 152-ФЗ', 'Check a site for 152-FZ'), ('acc', 'Тарифы и аккаунт', 'Plans and account', '/pricing', 'Сравнить тарифы', 'Compare plans')]


def mysite(hint):
    """Поле «Ваш сайт»: подставляет адрес в ссылки на проверки, хранится в браузере."""
    return f'<form class="o-site" data-site hidden><label for="ms">{_("Ваш сайт", "Your site")}</label><input class="pk__in" id="ms" type="text" inputmode="url" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="253" placeholder="example.com" aria-describedby="ms-e"><p class="chk__hint" id="ms-e" role="status">{hint}</p></form>'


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
        act = f'<a class="btn btn--ghost btn--sm" href="{K().L(h)}"{"" if k in ("mon", "acc") else " data-chk"}><span>{X(ra, rb)}</span></a>'
        grp += f'<section class="of-gr" data-gr="{k}" aria-labelledby="{k}"><div class="of-gr__h"><h3 id="{k}">{X(a, b)}</h3>{act}</div><div class="kb-faq">{q}</div></section>'
    side = f'<div class="o-side">{gs}{mysite(_("Кнопки проверок откроются с этим адресом. Он хранится только в вашем браузере.", "The check buttons will open with this address. It is stored only in your browser."))}<p class="chk__hint">{_("Не нашли ответ?", "No answer here?")} <a class="o-l" href="{u("contact")}">{_("Напишите нам", "Write to us")}</a>{_(", ответим за рабочий день.", ", we reply within a business day.")}</p></div>'
    more = '<ul class="p14d">' + ''.join(f'<li><a href="{h}">{t}</a><span>{x}</span></li>' for h, t, x in [
        (K().L('/glossary'), _('Глоссарий', 'Glossary'), _('330 вопросов о терминах', '330 questions about terms')), (K().L('/how-to'), _('Инструкции', 'How-to guides'), _('373 вопроса о настройке', '372 setup questions')), (K().L('/ssl-errors'), _('Ошибки', 'Errors'), _('390 вопросов об ошибках SSL и сети', '379 questions about SSL and network errors')), (K().L('/ports'), _('Порты', 'Ports'), _('195 вопросов о портах', '195 questions about ports')),
        (K().site('/research'), _('Исследования', 'Research'), _('169 вопросов о данных', '169 questions about data')), (K().site('/alternatives'), _('Сравнения сервисов', 'Service comparisons'), _('146 вопросов', '189 questions'))]) + '</ul>'
    qa = [(q, x) for k in ('open', 'ssl', 'dns', 'mail') for q, x, s in A[k][:3]]
    return cpt() + wide(hero(_('Частые вопросы о сайтах, SSL, DNS и мониторинге', 'FAQ: websites, SSL, DNS and monitoring'), _('Короткие ответы по задачам. Почти под каждым ответом есть ссылка на подробный разбор.', 'Short answers grouped by task. Most link to a detailed page.'), f, '', [(_('Вопросы и ответы', 'FAQ'), None)])) + f'<section class="sec o-split" id="list" aria-labelledby="list-h"><h2 class="sr" id="list-h">{_("Ответы по темам", "Answers by topic")}</h2>{side}<div><div data-fl>{grp}</div>{nothing(_("Попробуйте одно слово или напишите нам.", "Try a single word or write to us."))}</div></section>' + sec('more', _('Ответы в других разделах', 'Answers in other sections'), '', more) + faq_ld([(e(a), b) for a, b in qa]) \
        + fin(_('Ответ проще увидеть на своем сайте', 'See the answer on your own site'), _('Проверьте адрес: результат за минуту, без регистрации.', 'Check an address: results in a minute, no sign-up.'), btn(_('Проверить сайт', 'Check a website'), K().L('/tools')), btn(_('Написать в поддержку', 'Contact support'), u('contact'), 'ghost'))


# ── шпаргалки ─────────────────────────────────────────────────────────────
TOOL = {'curl': 'curl', 'nginx': 'nginx', 'htaccess': '.htaccess'}


def cheatsheets():
    S = DATA['snip'][X('ru', 'en')]
    f, gs = finder(_('Найти команду', 'Find a command'), _('Например, редирект или gzip', 'For example, redirect or gzip'), [(t, TOOL[t], len(S[t][0])) for t in S], sum(len(v[0]) for v in S.values()))
    body, toc, n = '', '', 0
    for t, (rows, cats) in S.items():
        links = ''
        for c, name in cats:
            li = ''
            for r in (x for x in rows if x[0] == c):
                n += 1
                ttl = r[2] if not K().en() else r[1]
                sub = f'<p>{e(r[2])}</p>' if K().en() else ''
                li += f'<li class="o-cm" data-id="{t}:{e(r[1])}" data-g="{t}" data-q="{e((t + " " + name + " " + r[1] + " " + r[2] + " " + r[3]).lower())}"><div><h4>{e(ttl)}</h4>{sub}</div><div class="cb"><pre class="p10pre" id="s{n}" tabindex="0"><code>{e(r[3])}</code></pre></div><div class="o-cm__a"><button type="button" class="btn btn--ghost btn--sm" data-copy="s{n}" aria-label="{_("Скопировать:", "Copy:")} {e(ttl)}">{ic("copy")}<span>{_("Скопировать", "Copy")}</span></button>{pin(e(ttl))}</div></li>'
            if li:
                nm = e(name[0].lower() + name[1:] if name[:2] not in ("SS", "CO", "Lo", "Ra") else name)
                body += f'<section class="of-gr" data-gr="{t}" aria-labelledby="{t}-{c}"><h3 id="{t}-{c}">{TOOL[t]}: {nm}</h3><ul class="o-sn">{li}</ul></section>'
                links += f'<li data-tl="{t}"><a href="#{t}-{c}">{nm[0].upper() + nm[1:]}</a></li>'
        toc += f'<li class="o-toc__h" data-tl="{t}">{TOOL[t]}</li>{links}'
    top = [('curl -I https://example.com', _('Посмотреть заголовки ответа', 'See response headers')), ('curl -sS -o /dev/null -w "%{http_code}" https://example.com', _('Узнать только код ответа', 'Get only the status code')), ('curl -vI https://example.com', _('Посмотреть сертификат и TLS', 'See the certificate and TLS'))]
    host = f'<form class="o-host" id="ch" hidden><label for="ch-h">{_("Подставить свой домен", "Use your own domain")}</label><input class="pk__in" id="ch-h" type="text" inputmode="url" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="253" placeholder="example.com" aria-describedby="ch-e"><p class="chk__hint" id="ch-e" role="status">{_("Заменим example.com во всех командах и запомним в этом браузере.", "We will replace example.com in every command and remember it in this browser.")}</p></form>'
    right = f'<aside class="frame res o-first" aria-labelledby="cs-h">{bar("cs-h", _("Команды для вашего сайта", "Commands for your site"))}{host}<div id="cs-top">' + ''.join(f'<div class="o-first__c"><p>{b}</p><code id="t{j}">{e(a)}</code><button type="button" class="btn btn--ghost btn--sm" data-copy="t{j}" aria-label="{_("Скопировать:", "Copy:")} {b}">{ic("copy")}<span class="sr">{_("Скопировать", "Copy")}</span></button></div>' for j, (a, b) in enumerate(top)) + '</div></aside>'
    ref = '<ul class="p14d">' + ''.join(f'<li><a href="{K().L(h)}">{t}</a><span>{x}</span></li>' for h, t, x in [
        ('/status-codes', _('Коды ответа HTTP', 'HTTP status codes'), _('Что значит 301, 404 или 502', 'What 301, 404 or 502 means')), ('/headers', _('Заголовки HTTP', 'HTTP headers'), 'HSTS, CSP, Cache-Control'), ('/ports', _('Порты', 'Ports'), _('Какой сервис на каком порту', 'Which service uses which port')), ('/dns-record', _('Записи DNS', 'DNS records'), 'A, MX, TXT, CAA'),
        ('/cookbook', _('Рецепты', 'Cookbook'), _('Скрипты мониторинга и оповещений', 'Monitoring and alert scripts')), ('/how-to', _('Инструкции', 'How-to guides'), _('Настройка по шагам', 'Step-by-step setup'))]) + '</ul>'
    warn = f'<p class="o-warn">{ic("alert-triangle")}<span>{_("Перед правкой nginx или .htaccess сохраните копию файла. Ключ -k в curl отключает проверку сертификата: он только для отладки. HSTS с preload трудно отменить: начните с короткого срока. Let’s Encrypt больше не поддерживает OCSP, для его сертификатов строки ssl_stapling не нужны.", "Back up the file before you edit nginx or .htaccess. The -k flag in curl turns off certificate checks: use it for debugging only. HSTS with preload is hard to undo: start with a short max-age. Let’s Encrypt no longer runs OCSP, so its certificates do not need ssl_stapling.")}</span></p>'
    m = mine(_('Мои команды', 'My commands'), f'<button type="button" class="btn btn--ghost btn--sm" data-copy="o-all">{ic("copy")}<span>{_("Скопировать все", "Copy all")}</span></button>')
    side = f'<div class="o-side">{gs}<nav class="o-toc" aria-label="{_("Содержание", "Contents")}"><ul>{toc}</ul></nav></div>'
    return cpt() + hero(_('Шпаргалки curl, nginx и .htaccess', 'curl, nginx and .htaccess cheat sheets'), _('121 готовая команда. Подставьте свой домен, скопируйте и вставьте. Нужные отметьте звездой.', '121 ready commands. Put in your domain, copy and paste. Star the ones you need.'), f, right, [(_('Шпаргалки', 'Cheat sheets'), None)]) + f'<section class="sec o-split" id="list" aria-labelledby="list-h"><h2 class="sr" id="list-h">{_("Все команды", "All commands")}</h2>{side}<div>{warn}<div data-fl data-pins="cheat" id="cs">{m}{body}</div><pre id="o-all" hidden></pre>{nothing(_("Попробуйте название команды или слово из нее.", "Try a command name or a word from it."))}</div></section>' + sec('ref', _('Справочники', 'References'), '', ref) \
        + fin(_('Проверьте, что настройка сработала', 'Check that the setting works'), _('Посмотрим на ваш сайт снаружи: заголовки, редиректы и сжатие.', 'We will look at your site from outside: headers, redirects and compression.'), btn(_('Проверить заголовки', 'Check headers'), K().site('/')), btn(_('Проверить редиректы', 'Check redirects'), K().L('/redirects'), 'ghost'))


# ── отчет ─────────────────────────────────────────────────────────────────
SHARE = [('https', 'Главная открывается по HTTPS', 'Home page opens over HTTPS', '67,3', '75,1', '9 498'), ('hsts', 'Есть заголовок HSTS', 'HSTS header is set', '69,0', '58,2', '5 501'), ('hsts1', 'HSTS на год и дольше', 'HSTS for a year or longer', '55,4', '44,8', '5 501'), ('pre', 'HSTS готов к списку preload', 'HSTS is ready for the preload list', '23,4', '16,3', '5 501'), ('csp', 'Работает Content-Security-Policy', 'Content-Security-Policy is enforced', '51,6', '35,1', '5 501'), ('cspr', 'CSP только в режиме отчета', 'CSP in report-only mode', '4,0', '4,1', '5 501'),
         ('tls13', 'Поддерживает TLS 1.3', 'TLS 1.3 is supported', '90,6', '90,1', '7 220'), ('tls10', 'Принимает старый TLS 1.0', 'Old TLS 1.0 is accepted', '20,7', '25,5', '7 220'), ('exp', 'Сертификат истек', 'Certificate has expired', '0,0', '0,3', '7 220'), ('soon', 'Сертификат истечет за 14 дней', 'Certificate expires within 14 days', '1,4', '1,0', '7 220'), ('bots', 'robots.txt закрывает хотя бы одного ИИ-робота', 'robots.txt blocks at least one AI crawler', '20,9', '17,2', '6 594'), ('llms', 'Есть файл llms.txt', 'llms.txt is published', '16,8', '11,6', '7 278')]
BOTS = [('GPTBot', 'OpenAI', 0, '15,0'), ('ClaudeBot', 'Anthropic', 0, '14,5'), ('Google-Extended', 'Google', 0, '13,1'), ('Applebot-Extended', 'Apple', 0, '12,5'), ('PerplexityBot', 'Perplexity', 1, '9,2'), ('OAI-SearchBot', 'OpenAI', 1, '6,5'), ('Claude-SearchBot', 'Anthropic', 1, '6,4')]
TERM = [('до 47 дней', 'up to 47 days', '0,8'), ('48–100 дней', '48–100 days', '54,1'), ('101–200 дней', '101–200 days', '31,9'), ('больше 200 дней', 'over 200 days', '13,3')]


def d(v):
    return v if not K().en() else v.replace(',', '.') if ',' in v else v.replace(' ', ',')


def web_security():
    """Отчет главами: крупная цифра, вывод, сравнение первой тысячи со всем списком."""
    pc = lambda v: d(v) + X('\u00a0%', '%')
    num = lambda v: float(v.replace(',', '.'))
    G = {k: (X(a, b), t, v, n) for k, a, b, t, v, n in SHARE}
    val = {k: num(v) for k, a, b, t, v, n in SHARE}
    # врезка первого экрана: из 100 сайтов
    W = [('hsts', 'HSTS', _('велят браузеру всегда открывать сайт по HTTPS', 'tell the browser to always use HTTPS')), ('https', 'HTTPS', _('открывают главную страницу по HTTPS', 'open the home page over HTTPS')), ('csp', 'CSP', _('ограничивают, откуда грузятся скрипты', 'limit where scripts can load from')), ('tls10', 'TLS 1.0', _('до сих пор принимают протокол 1999 года', 'still accept a protocol from 1999')), ('bots', _('ИИ-роботы', 'AI crawlers'), _('закрыли хотя бы одного ИИ-робота', 'block at least one AI crawler'))]
    dots = ''.join(f'<rect class="{"is-on" if k < round(val["hsts"]) else ""}" x="{k % 20 * 20}" y="{k // 20 * 20}" width="14" height="14" rx="4"/>' for k in range(100))
    key = f'<aside class="frame res o-waf" id="waf" aria-labelledby="ws-h">{bar("ws-h", _("Из 100 популярных сайтов", "Out of 100 popular sites"), _("ноябрь 2026", "November 2026"))}<div aria-live="polite"><p class="o-waf__n"><b>{round(val["hsts"])}</b><span>{W[0][2]}</span></p></div><svg viewBox="0 0 394 94" aria-hidden="true">{dots}</svg><div class="sv-top" role="group" aria-label="{_("Показатель", "Figure")}" hidden data-waf>' + ''.join(f'<button type="button" class="seg__b p14g" data-v="{round(val[k])}" data-t="{t}" aria-pressed="{"true" if j == 0 else "false"}">{a}</button>' for j, (k, a, t) in enumerate(W)) + '</div></aside>'
    left = f'<div class="ctas">{btn(_("Скачать CSV", "Download CSV"), "https://enterno.io/state-of-web-security.csv")}{btn(_("Сравнить свой сайт", "Compare your site"), "#you", "ghost")}</div>'
    ask = [('hsts', _('Есть HSTS', 'HSTS is set')), ('csp', _('Работает CSP', 'CSP is enforced')), ('tls13', 'TLS 1.3'), ('tls10', _('TLS 1.0 выключен', 'TLS 1.0 is off')), ('llms', _('Есть llms.txt', 'llms.txt is published'))]
    you = f'<form class="frame o-you" id="you-f"><fieldset class="sv-top"><legend>{_("Что есть на вашем сайте", "What your site has")}</legend>' + ''.join(f'<label><input type="checkbox" value="{k}" data-v="{100 - val[k] if k == "tls10" else val[k]:.1f}"><span>{t}</span></label>' for k, t in ask) + f'</fieldset><ul class="o-you__r" id="you-r" aria-live="polite"></ul><p class="chk__hint">{_("Не знаете? Проверьте:", "Not sure? Check:")} <a href="{K().L("/security")}">{_("заголовки", "headers")}</a>, <a href="{K().L("/ssl")}">TLS</a>, <a href="{K().L("/llms-txt")}">llms.txt</a>.</p></form>'

    def duo(keys):
        """Две точки на одной шкале: первая тысяча и весь список."""
        li = ''
        for k in keys:
            t, a, b, n = G[k]
            x, y = num(a), num(b)
            li += f'<li><p><b>{t}</b><small>{_("измерено сайтов:", "sites measured:")} {d(n)}</small></p><svg aria-hidden="true" height="20"><line class="o-duo__l" x1="0" x2="100%" y1="10" y2="10"/><line class="o-duo__d" x1="{min(x, y)}%" x2="{max(x, y)}%" y1="10" y2="10"/><circle class="is-t" cx="{x}%" cy="10" r="6"/><circle class="is-a" cx="{y}%" cy="10" r="6"/></svg><p class="o-duo__v"><span><i class="is-t" aria-hidden="true"></i><span class="sr">{_("первая тысяча", "top 1,000")}</span>{pc(a)}</span><span><i class="is-a" aria-hidden="true"></i><span class="sr">{_("весь список", "full list")}</span><b>{pc(b)}</b></span></p></li>'
        return f'<div class="o-duo"><p class="o-duo__k" aria-hidden="true"><span><i class="is-t"></i>{_("первая тысяча", "top 1,000")}</span><span><i class="is-a"></i>{_("весь список", "full list")}</span></p><ul>{li}</ul></div>'
    bars = lambda rows, mx: '<ul class="sv-w o-w">' + ''.join(f'<li><span><b>{a}</b><small>{b}</small></span><progress max="{mx}" value="{num(v)}" aria-label="{a}"></progress><b>{pc(v)}</b></li>' for a, b, v in rows) + '</ul>'
    chap = lambda i, h, n, lead, body: f'<section class="o-chap" id="{i}" aria-labelledby="{i}-h"><h2 id="{i}-h">{h}</h2><div class="o-chap__n">{f"<b>{pc(n)}</b>" if n else ""}<p>{lead}</p></div>{body}</section>'
    role = (_('обучение моделей', 'model training'), _('поиск и ответы', 'search and answers'))
    how = dl([(_('Выборка', 'Sample'), _('Первые 10 000 доменов рейтинга Tranco от 04.11.2026', 'First 10,000 domains of the Tranco list, November 4, 2026')), (_('Когда', 'When'), _('05.11.2026', 'November 5, 2026')), (_('Откуда', 'From where'), _('Один сервер в Сингапуре', 'One server in Singapore')), (_('Что запрашивали', 'What we requested'), _('Главную страницу, robots.txt, llms.txt и два соединения TLS', 'The home page, robots.txt, llms.txt and two TLS connections')),
              (_('Что не вошло', 'What was left out'), _('195 сайтов с запрещенным содержимым, 239 закрылись в robots.txt, 68 ответили на robots.txt ошибкой', '195 sites with prohibited content, 239 opted out in robots.txt, 68 returned an error for robots.txt'))])
    lim = '<ul class="p10l">' + ''.join(f'<li>{ic("circle-help")}<span>{x}</span></li>' for x in [_('Сайты, которые не пускают иностранные или серверные адреса, из подсчета выпали.', 'Sites that reject foreign or data-center addresses dropped out of the count.'), _('Читали только главную. Заголовки других страниц могут отличаться.', 'We read only the home page. Other pages may send different headers.'), _('Доли считали от сайтов, где показатель удалось измерить, поэтому базы разные.', 'Shares are based on sites where the figure could be measured, so the bases differ.')]) + '</ul>'
    allt = table(_('Все показатели', 'All figures'), [_('Показатель', 'Figure'), _('Первая тысяча', 'Top 1,000'), _('Весь список', 'Full list'), _('Измерено сайтов', 'Sites measured')], [[X(a, b), pc(t), f'<b>{pc(v)}</b>', d(n).replace(' ', '\u00a0')] for k, a, b, t, v, n in SHARE])
    cite = _('Enterno.io. Безопасность популярных сайтов: топ-10 000, ноябрь 2026. CC BY 4.0. https://enterno.io/state-of-web-security', 'Enterno.io. State of Web Security: the top 10,000 sites, November 2026. CC BY 4.0. https://enterno.io/en/state-of-web-security')
    from pack11 import code
    own = f'<div class="p10two"><div class="upk"><h3>{_("Как сослаться", "How to cite")}</h3><p>{_("Данные можно использовать свободно, со ссылкой на источник.", "You may use the data freely with a link to the source.")}</p>{code("ws-c", cite, _("Ссылка", "Citation"))}</div><div class="upk" id="owners"><h3>{_("Вы владелец сайта?", "Do you own a site?")}</h3><p>{_("Чтобы наш робот больше не приходил, добавьте правило в robots.txt. Личных данных он не собирает, формы не отправляет.", "To keep our crawler away, add a rule to robots.txt. It collects no personal data and submits no forms.")}</p>{code("ws-r", "User-agent: EnternoResearch" + chr(10) + "Disallow: /", "robots.txt")}</div></div>'
    act = lambda t, h: f'<a class="p10a" href="{K().L(h)}">{t}{ic("arrow-right")}</a>'
    C = [('you', _('Ваш сайт против списка', 'Your site against the list'), '', _('Отметьте, что у вас уже есть, и увидите, сколько популярных сайтов сделали то же.', 'Tick what you already have and see how many popular sites did the same.'), you),
         ('hsts', _('HTTPS и HSTS', 'HTTPS and HSTS'), '58,2', _('сайтов ставят HSTS. В первой тысяче таких 69 %, но к списку preload там готов примерно каждый четвертый.', 'of sites set HSTS. In the top 1,000 it is 69%, yet only about one in four there is ready for the preload list.'), duo(['https', 'hsts', 'hsts1', 'pre']) + act(_('Проверить заголовки', 'Check headers'), '/security')),
         ('csp', _('Защита от чужих скриптов', 'Protection from foreign scripts'), '35,1', _('сайтов применяют Content-Security-Policy. Среди крупнейших это уже половина.', 'of sites enforce Content-Security-Policy. Among the largest it is already half.'), duo(['csp', 'cspr']) + act(_('Собрать свою политику', 'Build your policy'), '/csp')),
         ('tls', _('Версии TLS', 'TLS versions'), '25,5', _('сайтов все еще принимают TLS 1.0, хотя 90 % уже умеют TLS 1.3.', 'of sites still accept TLS 1.0, although 90% already support TLS 1.3.'), duo(['tls13', 'tls10']) + act(_('Проверить TLS', 'Check TLS'), '/ssl')),
         ('term', _('Сроки сертификатов', 'Certificate lifetimes'), '54,1', _('сертификатов выпущены на 48–100 дней. С 15 марта 2027 года дольше 100 дней нельзя, с 2029 года дольше 47.', 'of certificates are issued for 48–100 days. From March 15, 2027 the maximum is 100 days, and from 2029 it is 47.'), f'<div class="frame">{bars([(X(a, b), "", v) for a, b, v in TERM], 60)}</div>' + duo(['soon', 'exp'])),
         ('bots', _('Каких ИИ-роботов закрывают', 'Which AI crawlers get blocked'), '17,2', _('сайтов закрывают хотя бы одного ИИ-робота. Роботов для обучения моделей закрывают почти вдвое чаще, чем поисковых.', 'of sites block at least one AI crawler. Training crawlers are blocked almost twice as often as search ones.'), f'<div class="frame">{bars([(a, b + ", " + role[c], v) for a, b, c, v in BOTS], 20)}</div>' + duo(['bots', 'llms'])),
         ('how', _('Как мы измеряли', 'How we measured'), '', _('Один проход по списку, только открытые страницы.', 'One pass over the list, public pages only.'), how + lim),
         ('all', _('Все цифры таблицей', 'All figures in a table'), '', _('Те же данные есть в CSV.', 'The same data is available as CSV.'), allt),
         ('use', _('Данные и робот', 'Data and crawler'), '', _('Отчет открыт для цитирования.', 'The report is open for citation.'), own)]
    toc = f'<nav class="o-side o-toc" aria-label="{_("Содержание", "Contents")}"><ul>' + ''.join(f'<li><a href="#{i}">{h}</a></li>' for i, h, *z in C) + '</ul></nav>'
    return cpt() + hero(_('Безопасность популярных сайтов: топ-10 000', 'State of Web Security: the top 10,000 sites'), _('Мы проверили HTTPS, заголовки, TLS и правила для ИИ-роботов на самых популярных доменах мира. Данные открыты.', 'We checked HTTPS, headers, TLS and AI crawler rules on the most popular domains in the world. The data is open.'), left, key, [(_('Исследования', 'Research'), K().site('/research')), (_('Безопасность сайтов', 'Web security'), None)]) \
        + f'<div class="sec o-split o-rep">{toc}<div>{"".join(chap(*x) for x in C)}</div></div>' \
        + fin(_('Проверьте безопасность своего сайта', 'Check the security of your site'), _('Покажем, каких заголовков не хватает и как их добавить.', 'We will show which headers are missing and how to add them.'), btn(_('Проверить сайт', 'Check a site'), K().L('/security')), btn(_('Проверить SSL', 'Check SSL'), K().L('/ssl'), 'ghost'))


# ── российский бизнес ─────────────────────────────────────────────────────
CHAIN = [('globe', 'Домен', 'Domain', 'Срок регистрации истек', 'The registration expired', 'Вместо сайта откроется заглушка регистратора.', 'A registrar placeholder opens instead of the site.', 'Монитор напишет до окончания срока.', 'The monitor writes before the expiry date.', '/whois', 'Узнать срок домена', 'Check the expiry date'),
         ('server', 'DNS', 'DNS', 'Запись пропала или изменилась', 'A record is gone or changed', 'Браузер скажет, что не может найти сайт.', 'The browser says it cannot find the site.', 'Монитор DNS сравнит записи и сообщит об изменении.', 'The DNS monitor compares records and reports a change.', '/dns', 'Посмотреть записи', 'Look up records'),
         ('ban', 'Доступ из России', 'Access from Russia', 'Домен или адрес сервера попал в реестр РКН', 'The domain or server address is in the RKN registry', 'Сайт не откроется у российских операторов, хотя за рубежом работает.', 'The site will not open on Russian networks, though it works abroad.', 'Проверка по реестру и из разных городов. Ее запускаете вы.', 'A registry check and a check from several cities. You run it yourself.', '/rkn', 'Проверить реестр РКН', 'Check the RKN registry'),
         ('lock', 'Сертификат', 'Certificate', 'Срок сертификата вышел', 'The certificate expired', 'Вместо сайта браузер покажет предупреждение об опасности.', 'The browser shows a security warning instead of the site.', 'Монитор предупредит до окончания срока.', 'The monitor warns before it expires.', '/ssl', 'Проверить сертификат', 'Check the certificate'),
         ('activity', 'Сервер', 'Server', 'Хостинг не отвечает или отдает ошибку', 'The host does not answer or returns an error', 'Белый экран, ошибка 502 или бесконечная загрузка.', 'A blank screen, a 502 error or endless loading.', 'Монитор открывает сайт из Москвы и пишет о сбое в Telegram, Битрикс24 или на почту.', 'The monitor opens the site from Moscow and alerts you in Telegram, Bitrix24 or by email.', '/ping', 'Проверить доступность', 'Check availability'),
         ('file-text', 'Форма заявки', 'Contact form', 'Форма собирает данные без согласия', 'The form collects data without consent', 'Клиент ничего не заметит, а у вас будет риск по 152-ФЗ.', 'The customer notices nothing, but you carry a 152-FZ risk.', 'Проверка найдет формы без согласия и зарубежные счетчики. Это подсказка, а не заключение юриста.', 'The check finds forms without consent and foreign trackers. It is a hint, not legal advice.', '/compliance-152', 'Проверить на 152-ФЗ', 'Check for 152-FZ'),
         ('mail', 'Письмо клиенту', 'Email to the customer', 'Нет записей SPF, DKIM или DMARC', 'SPF, DKIM or DMARC is missing', 'Счет или подтверждение заказа попадет в спам.', 'The invoice or order confirmation lands in spam.', 'Проверка покажет, каких записей не хватает.', 'The check shows which records are missing.', '/email-check', 'Проверить почту домена', 'Check domain email')]
SETS = [('shop', 'Интернет-магазин', 'Online store', ['Главная', 'Каталог', 'Карточка товара', 'Корзина', 'Страница оплаты', 'Сертификат', 'DNS'], ['Home page', 'Catalog', 'Product page', 'Cart', 'Payment page', 'Certificate', 'DNS']),
        ('serv', 'Услуги', 'Services', ['Главная', 'Страница с формой заявки', 'Контакты', 'Сертификат', 'DNS'], ['Home page', 'Page with the contact form', 'Contacts', 'Certificate', 'DNS']),
        ('app', 'Личный кабинет или сервис', 'Web app', ['Главная', 'Страница входа', 'API', 'Плановая задача (cron)', 'Сертификат', 'DNS'], ['Home page', 'Sign-in page', 'API', 'Scheduled job (cron)', 'Certificate', 'DNS']),
        ('agency', 'Веб-студия', 'Web agency', ['Главная клиента', 'Сертификат', 'DNS'], ["Client's home page", 'Certificate', 'DNS'])]


def yandex_stack():
    import pack10_data as PD
    left = f'<div class="ctas">{btn(_("Собрать набор мониторов", "Build a monitor set"), "#set")}{btn(_("Проверить сайт на 152-ФЗ", "Check a site for 152-FZ"), K().L("/compliance-152"), "ghost")}</div>'
    right = f'<aside class="frame res o-msg" aria-labelledby="ys-h">{bar("ys-h", _("Так выглядит сообщение о сбое", "What an outage alert looks like"), _("пример", "sample"))}<div class="o-msg__b"><p><b>{_("shop.example не отвечает", "shop.example is not responding")}</b></p><p>{_("Страница оплаты, ошибка 502. Проверка из Москвы в 14:05.", "Payment page, error 502. Checked from Moscow at 14:05.")}</p></div><div class="o-msg__b is-ok"><p><b>{_("shop.example снова работает", "shop.example is back up")}</b></p><p>{_("Сбой длился 12 минут.", "The outage lasted 12 minutes.")}</p></div><p class="chk__hint">{_("Приходит в Telegram, Битрикс24, Mattermost, на почту и в другие каналы.", "Sent to Telegram, Bitrix24, Mattermost, email and other channels.")} <a class="o-l" href="{K().L("/integrations")}">{_("Все каналы", "All channels")}</a></p></aside>'
    tabs = ''.join(f'<li><button type="button" data-ct="{j}" aria-pressed="{"true" if j == 4 else "false"}">{ic(i, "ico")}<span>{X(a, b)}</span></button></li>' for j, (i, a, b, *z) in enumerate(CHAIN))
    pan = ''.join(f'<div class="frame" data-cp="{j}"><h3>{X(a, b)}: {X(c[0].lower() + c[1:], c2[0].lower() + c2[1:])}</h3><dl><div><dt>{_("Что увидит клиент", "What the customer sees")}</dt><dd>{X(s, s2)}</dd></div><div><dt>{_("Как узнаете вы", "How you find out")}</dt><dd>{X(w, w2)}</dd></div></dl><a class="btn btn--ghost" href="{K().L(h)}" data-chk><span>{X(t, t2)}</span></a></div>' for j, (i, a, b, c, c2, s, s2, w, w2, h, t, t2) in enumerate(CHAIN))
    chain = f'<ol class="o-chain" id="chain" aria-label="{_("Путь клиента к сайту", "The customer path to the site")}">{tabs}</ol><div id="chain-p" aria-live="polite">{pan}</div>{mysite(_("Проверки откроются с этим адресом. Он хранится только в вашем браузере.", "The checks will open with this address. It is stored only in your browser."))}'
    data = {'s': {k: X(c, d_) for k, a, b, c, d_ in SETS}, 'p': [[X(p[1], p[2]), X(f'{p[3]:,}'.replace(',', '\u00a0') + '\u00a0₽', f'${p[5]}'), m, i] for p, m, i in zip(PD.PLANS, (10, 30, 75, 150, 750), (5, 3, 3, 1, 1))]}
    calc = f'<form class="frame o-set" id="kit-f" hidden><div><fieldset class="sv-top"><legend>{_("Чем вы занимаетесь", "What you do")}</legend>' + ''.join(f'<label><input type="radio" name="kind" value="{k}"{" checked" if k == "shop" else ""}><span>{X(a, b)}</span></label>' for k, a, b, *z in SETS) + f'</fieldset><p class="pk__r"><label for="kit-n">{_("Сколько сайтов", "How many sites")}</label><input class="pk__in" id="kit-n" type="number" inputmode="numeric" min="1" max="500" value="1"></p><p class="pk__r"><label for="kit-i">{_("Как часто проверять", "How often to check")}</label><select id="kit-i"><option value="5">{_("Раз в 5 минут", "Every 5 minutes")}</option><option value="3">{_("Раз в 3 минуты", "Every 3 minutes")}</option><option value="1">{_("Раз в минуту", "Every minute")}</option></select></p></div><div class="o-set__r"><p>{_("За чем следить на каждом сайте", "What to watch on each site")}</p><ul id="set-l"></ul><p id="set-r" role="status"></p><div class="ctas">{btn(_("Начать бесплатно", "Start free"), K().L("/register"), "primary", False)}{btn(_("Сравнить тарифы", "Compare plans"), K().L("/pricing"), "ghost", False)}</div></div></form><script type="application/json" id="set-d">{json.dumps(data, ensure_ascii=False)}</script><noscript><p>{_("Магазину обычно хватает семи мониторов, бесплатно доступно десять.", "A store usually needs seven monitors, ten are free.")} <a href="{K().L("/pricing")}">{_("Тарифы", "Plans")}</a></p></noscript>'
    loc = dl([(_('Откуда проверяем', 'Where we check from'), _('Из Москвы. Зарубежные города добавляются с тарифа «Штурман».', 'From Moscow. Cities abroad are available from the Navigator plan.')), (_('Где данные аккаунта', 'Where account data is'), X(f'Хранятся в России. Кто и зачем их обрабатывает, написано в <a href="{u("privacy")}">политике конфиденциальности</a>.', f'Stored in Russia. Some data may be processed by services abroad, the list is in the <a href="{u("privacy")}">privacy policy</a>.')), (_('Как платить', 'How to pay'), X(f'В рублях через Robokassa, чек приходит на почту. По счету для компаний: <a href="mailto:sales@enterno.io">sales@enterno.io</a>.', f'In rubles via Robokassa, the receipt comes by email. Company invoices: <a href="mailto:sales@enterno.io">sales@enterno.io</a>.')),
              (_('На каком языке', 'Language'), _('Интерфейс и поддержка на русском. Пояснения к проверкам готовит YandexGPT, число зависит от тарифа.', 'The interface is available in Russian and English. Russian summaries are written by YandexGPT, the number depends on the plan.')),
              (_('Чего не делаем', 'What we do not do'), _('Не подключаем ваш Вебмастер и Метрику к аккаунту. Соответствие 152-ФЗ не подтверждаем, только находим видимые нарушения.', 'We do not connect your Yandex Webmaster or Metrica to the account. We do not certify 152-FZ compliance, only find visible violations.'))])
    qa = [(_('Подойдет ли сервис, если сайт на Битриксе или Tilda?', 'Does it work for Bitrix or Tilda sites?'), _('Да. Мы проверяем сайт снаружи, ставить на него ничего не нужно.', 'Yes. We check the site from outside, there is nothing to install.')),
          (_('Можно ли оплатить с расчетного счета?', 'Can a company pay by invoice?'), X('Напишите на <a href="mailto:sales@enterno.io">sales@enterno.io</a>, пришлем условия и счет.', 'Write to <a href="mailto:sales@enterno.io">sales@enterno.io</a> for terms and an invoice.')),
          (_('Заблокируют ли сайт из-за проверки?', 'Can a check get my site blocked?'), _('Нет. Проверка открывает страницу как обычный посетитель и ничего никуда не сообщает.', 'No. The check opens the page like a normal visitor and reports nothing to anyone.')),
          (_('Что делать, если домен попал в реестр?', 'What if my domain is in the registry?'), X(f'Узнайте основание записи и устраните причину. Порядок описан в <a href="{K().site("/s/how-to-remove-site-from-rkn-registry")}">инструкции</a>.', f'Find the reason for the entry and fix it. The steps are in the <a href="{K().site("/s/how-to-remove-site-from-rkn-registry")}">guide</a>.'))]
    return cpt() + hero(_('Мониторинг сайтов для российского бизнеса', 'Website monitoring for business in Russia'), _('Проверяем сайт из Москвы, следим за сертификатом, доменом и DNS. О сбое пишем в Telegram, Битрикс24 или на почту.', 'We check the site from Moscow and watch the certificate, domain and DNS. Alerts go to Telegram, Bitrix24 or email.'), left, right, [(_('Мониторинг', 'Monitoring'), K().L('/monitoring')), (_('Для бизнеса в России', 'For business in Russia'), None)]) \
        + sec('map', _('Где теряется клиент', 'Where customers get lost'), _('Семь мест между клиентом и заявкой. Выберите любое и узнайте, что там ломается.', 'Seven places between a customer and an order. Pick one to see what breaks there.'), chain) + sec('set', _('Сколько мониторов нужно вам', 'How many monitors you need'), _('Подскажем набор и самый дешевый тариф, которого хватит.', 'We suggest a set and the cheapest plan that covers it.'), calc) + sec('work', _('Как устроена работа в России', 'How it works in Russia'), '', loc) + sec('faq', _('Частые вопросы', 'Common questions'), '', qa_list(qa)) + faq_ld(qa) \
        + fin(_('Поставьте сайт под наблюдение', 'Start watching your site'), _('10 мониторов бесплатно, карта не нужна.', '10 monitors free, no card needed.'), btn(_('Создать аккаунт', 'Create account'), K().L('/register')), btn(_('Сравнить тарифы', 'Compare plans'), K().L('/pricing'), 'ghost'))
