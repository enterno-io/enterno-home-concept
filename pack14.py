#!/usr/bin/env python3
"""Четырнадцатая волна: статьи, рецепты, глоссарий и ошибки. Каталог и страница-образец каждого раздела (RU и EN).

Общие части из pack10.py и pack11.py. Списки в pack14_data.py и data/p14.json, тело статьи в data/p256-*.html.
"""
import json
import re
import subprocess
from html import escape as e

import build
import pack10 as P
import pack14_data as D
from pack10 import _, acct_sw, btn, faq, fin, hero, ic, meta, sec, switch, table
from pack11 import bar, cards, code, dl, inp, sample, sel, steps, tabs

L = P.L
RAW = json.loads((build.D / 'data' / 'p14.json').read_text(encoding='utf-8'))
KEYS = ('articles', 'cookbook', 'glossary', 'ssl-errors')
SITE = 'https://enterno.io'


def en():
    return P.i == 1


def raw():
    return RAW['en' if en() else 'ru']


def site(p):
    return build.T['en' if en() else 'ru']['base'] + p


def lk(p, t):
    return f'<a class="p12lk" href="{L(p)}">{t}</a>'


def js(expr):
    """Стартовый вид считает тот же код, что работает в браузере."""
    return subprocess.run(['node', '-e', f'const C=require("./pack14-core.js");process.stdout.write({expr})'], cwd=build.D, capture_output=True, text=True, check=True).stdout


def data(x):
    return f'<script type="application/json" id="p14d">{json.dumps(x, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>'


def finder(lab, ph, groups, allt, tries=()):
    """Поле поиска по списку на этой же странице и кнопки разделов."""
    b = f'<button type="button" class="seg__b p14g" data-g14="" aria-pressed="true">{allt}</button>' + ''.join(f'<button type="button" class="seg__b p14g" data-g14="{k}" aria-pressed="false">{t}</button>' for k, t in groups)
    t = f'<p class="p14try">{_("Например:", "Try:")} ' + ' '.join(f'<button type="button" class="p12re" data-q14="{x}">{x}</button>' for x in tries) + '</p>' if tries else ''
    f = f'<form class="p14f" id="f14" role="search"><label class="chk__l" for="q14">{lab}</label><div class="chk__row"><div class="chk__f">{ic("search", "ico chk__ic")}<input class="chk__in" id="q14" name="q" type="search" autocomplete="off" placeholder="{ph}"></div><button class="btn btn--primary btn--lg" type="submit">{_("Найти", "Search")}</button></div>{t}</form>'
    return f, f'<div class="p14gs" role="group" aria-label="{_("Раздел", "Section")}">{b}</div>'


def nothing(t):
    return f'<div class="ice" id="e14" hidden><p><b>{_("Ничего не нашлось", "Nothing found")}</b></p><p>{t}</p><button type="button" class="btn btn--ghost" id="c14">{_("Показать все", "Show all")}</button></div>'


def count():
    return f'<p class="p14n" id="n14" role="status" data-t="{_("Найдено:", "Found:")}"></p>'


def crumb(*x):
    return list(x)


# ── статьи ────────────────────────────────────────────────────────────────
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def day(d):
    y, m, x = d.split('-')
    return f'{MON[int(m) - 1]} {int(x)}, {y}' if en() else f'{x}.{m}.{y}'


def art_url(s):
    return ('article-en.html' if en() else 'article.html') if s == 'chrome-p256-ca-transition' else site('/articles/' + s)


def cover(s, big=False):
    return f'<img src="img14/{s}.webp" alt="" width="640" height="360" loading="{"eager" if big else "lazy"}" decoding="async">'


def articles():
    R, tg = raw()['rss'], raw()['tags']
    names = [t for t, n in tg]
    f, gs = finder(_('Найти статью', 'Find an article'), _('Например, 502 или вебхук', 'For example, 502 or webhook'), [(t, f'{t} <small>{n}</small>') for t, n in tg], _('Все темы', 'All topics'), ('nginx', _('трафик', 'traffic'), 'Playwright'))
    todo = [('activity', _('Сайт не открывается', 'My site is down'), 'site-down-first-15-minutes'), ('trending-down', _('Просел трафик из Google', 'Google traffic dropped'), 'google-update-or-site-outage'), ('bell', _('Приходят ложные тревоги', 'I get false alerts'), 'false-positive-alerts-multi-location'),
            ('server', _('nginx отдает 502', 'PHP-FPM returns 502'), 'php-fpm-502-max-children'), ('lock', _('Настроить HTTPS в nginx', 'Set up HTTPS in nginx'), 'nginx-ssl-a-plus-config'), ('credit-card', _('Не проходит оплата на сайте', 'Checkout is failing'), 'checkout-payment-monitoring')]
    right = f'<aside class="frame" aria-labelledby="todo-h">{bar("todo-h", _("Что случилось?", "What happened?"))}<ul class="p14t">' + ''.join(f'<li><a href="{art_url(s)}">{ic(a, "ico")}<span>{t}</span>{ic("arrow-right")}</a></li>' for a, t, s in todo) + '</ul></aside>'
    top = hero(_('Статьи о работе сайтов', 'Articles on running websites'), _('Разборы ошибок, инструкции и собственные замеры. В каждой статье есть команды и примеры, которые можно повторить.', 'Error breakdowns, how-tos and our own measurements. Every article has commands and examples you can repeat.'), f, right, [(_('Статьи', 'Articles'), None)])
    lead = next(r for r in R if r['s'] == 'chrome-p256-ca-transition')
    new = [r for r in R if (build.D / 'img14' / f'{r["s"]}.webp').exists() and r is not lead][:3]
    big = f'<a class="p14big" href="{art_url(lead["s"])}">{cover(lead["s"], True)}<div><span class="tag">{_("Срок: 15 марта 2027", "Deadline: March 15, 2027")}</span><h3>{e(lead["t"])}</h3><p>{_("Проверьте цепочку своего сайта: вставьте вывод одной команды и получите ответ.", "Check the chain of your own site: paste the output of one command and get the answer.")}</p><small>{day(lead["d"])}</small></div></a>'
    row = '<ul class="p14c">' + ''.join(f'<li><a href="{art_url(r["s"])}">{cover(r["s"])}<h3>{e(r["t"])}</h3><small>{r["c"]} · {day(r["d"])}</small></a></li>' for r in new) + '</ul>'
    li = ''.join(f'<li data-g="{e(r["c"])}" data-q="{e((r["t"] + " " + r["s"].replace("-", " ") + " " + r["c"] + " " + r["x"]).lower())}"><a href="{art_url(r["s"])}"><b>{e(r["t"])}</b><span>{e(r["c"])}</span><time datetime="{r["d"]}">{day(r["d"])}</time></a></li>' for r in R)
    more = f'<div class="ctas"><button type="button" class="btn btn--ghost" id="m14" hidden>{_("Показать остальные", "Show the rest")}</button><a class="btn btn--ghost" id="a14" href="{site("/articles?page=2")}" data-u="{site("/articles?tag=")}">{_("Архив на сайте", "Archive on the website")}</a></div>'
    qa = [(_('Кто пишет статьи?', 'Who writes the articles?'), _('Редакция Enterno.io. Команды и замеры выполняем сами, дату проверки ставим в тексте.', 'The Enterno.io editorial team. We run the commands and measurements ourselves and put the check date in the text.')),
          (_('Можно ли перепечатать статью?', 'Can I republish an article?'), _('Цитируйте с активной ссылкой на оригинал. Для полной перепечатки напишите на support@enterno.io.', 'Quote it with a link to the original. For a full reprint, write to support@enterno.io.')),
          (_('Как узнавать о новых статьях?', 'How do I hear about new articles?'), _('Подпишитесь на RSS', 'Subscribe to the') + f' <a href="{site("/rss.xml")}">{_("по этому адресу", "RSS feed")}</a>. ' + _('Лента обновляется сразу после публикации.', 'It updates as soon as an article is published.')),
          (_('Где найти тему, которой здесь нет?', 'Where is a topic I cannot find here?'), _('В поиске на этой странице последние статьи, остальные в архиве. Определения собраны в глоссарии, готовый код в рецептах, сообщения об ошибках в отдельном справочнике.', 'Search on this page covers the latest articles, the rest are in the archive. Definitions are in the glossary, ready code is in the cookbook and error messages have their own reference.'))]
    return switch([acct_sw()]) + top + sec('fresh', _('Свежее', 'Latest'), '', big + row) \
        + sec('all', _('Последние статьи', 'Recent articles'), _('Число рядом с темой: сколько статей в ней всего.', 'The number next to a topic shows how many articles it has.'), gs + count() + f'<ul class="p14l" id="l14" data-max="12">{li}</ul>' + nothing(_('Попробуйте одно слово или другую тему. Старые статьи есть в архиве.', 'Try a single word or another topic. Older articles are in the archive.')) + more) \
        + sec('more', _('Другие разделы', 'Other sections'), '', refs('articles')) + faq(qa) + end()


def refs(cur):
    r = [('articles', 'book-open', _('Статьи', 'Articles'), _('Разборы и замеры', 'Breakdowns and measurements'), '/articles'), ('cookbook', 'code', _('Рецепты', 'Cookbook'), _('100 готовых скриптов для тревог', '100 ready scripts for alerts'), '/cookbook'),
         ('glossary', 'list-checks', _('Глоссарий', 'Glossary'), _('134 термина простыми словами', '134 terms in plain words'), '/glossary'), ('ssl-errors', 'lock', _('Ошибки', 'Errors'), _('Вставьте текст ошибки и найдите причину', 'Paste an error message and find the cause'), '/ssl-errors')]
    return cards([(a, t, x, L(u), _('Открыть', 'Open')) for k, a, t, x, u in r if k != cur]).replace('p10g', 'p10g p11s3', 1)


def end(h=None, p=None):
    return fin(h or _('Узнавайте о сбое сайта первыми', 'Be the first to know when your site is down'), p or _('10 мониторов бесплатно: доступность, сертификат, DNS. Тревога в Telegram, на почту или в Slack.', '10 free monitors: uptime, certificate, DNS. Alerts in Telegram, email or Slack.'), btn(_('Добавить сайт', 'Add a website'), L('/register')), btn(_('Как это работает', 'How it works'), L('/monitoring'), 'ghost'))


# ── статья ────────────────────────────────────────────────────────────────
SNAP = '''Certificate chain
 0 s:CN=cloudflare.com
   i:C=US, O=Google Trust Services, CN=WE1
   a:PKEY: EC, (prime256v1); sigalg: ecdsa-with-SHA256
 1 s:C=US, O=Google Trust Services, CN=WE1
   i:C=US, O=Google Trust Services LLC, CN=GTS Root R4
   a:PKEY: EC, (prime256v1); sigalg: ecdsa-with-SHA384
 2 s:C=US, O=Google Trust Services LLC, CN=GTS Root R4
   i:C=BE, O=GlobalSign nv-sa, OU=Root CA, CN=GlobalSign Root CA
   a:PKEY: EC, (secp384r1); sigalg: sha256WithRSAEncryption
---'''


def art_body():
    """Текст статьи: таблицы в общей обертке, у команд кнопка «Скопировать»."""
    t = (build.D / 'data' / f'p256-{"en" if en() else "ru"}.html').read_text(encoding='utf-8')
    toc = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', t)

    def tb(m):
        x = m[0]
        heads = [re.sub('<[^>]+>', '', h) for h in re.findall(r'<th>(.*?)</th>', x, re.S)]

        def tr(r):
            n = [-1]

            def td(c):
                n[0] += 1
                return f'<th scope="row">{c[1]}</th>' if n[0] == 0 else f'<td data-l="{heads[n[0]]}">{c[1]}</td>'
            return re.sub(r'<td>(.*?)</td>', td, r[0], flags=re.S)
        x = re.sub(r'<tr>.*?</tr>', tr, x, flags=re.S).replace('<th>', '<th scope="col">')
        return f'<div class="p10cmp p10t p10st" tabindex="0" role="region" aria-label="{heads[0]}, {heads[1]}">{x}</div>'
    t = re.sub(r'<table>.*?</table>', tb, t, flags=re.S)
    k = [0]

    def pre(m):
        k[0] += 1
        return f'<div class="cb"><div class="cb__b"><span>{_("Терминал", "Terminal") if k[0] != 5 else "ca-keys.sh"}</span><button type="button" class="btn btn--ghost btn--sm" data-copy="pre{k[0]}">{ic("copy")}<span>{_("Скопировать", "Copy")}</span></button></div><pre class="p10pre" id="pre{k[0]}" tabindex="0">{m[1]}</pre></div>'
    t = re.sub(r'<pre>(.*?)</pre>', pre, t, flags=re.S)
    return toc, t


def article():
    toc, body = art_body()
    cut = body.rindex('<h2 id=')
    body, src = body[:cut], body[cut:]
    left = f'''<p class="p14by">{_("Игорь Веренцов", "Igor Verentsov")} · <time datetime="2026-12-16">{day("2026-12-16")}</time> · {_("23 минуты на чтение, ответ для своего сайта за минуту", "24 min read, an answer for your site in one minute")}</p>
      <div class="ctas">{btn(_("Проверить свой сайт", "Check my site"), "#chk")}{btn(_("Что делать, если затронут", "What to do if affected"), "#" + toc[8][0], "ghost")}</div>'''
    node = lambda t, k, x, c='': f'<li class="{c}"><b>{t}</b><span class="tag">{k}</span><small>{x}</small></li>'
    pic = f'<aside class="frame" aria-labelledby="ch-h">{bar("ch-h", _("Какой ключ проверит Chrome", "Which key Chrome will check"))}<ol class="p14ch">' + node(_('Сертификат сайта', 'Site certificate'), 'P-256', _('Можно оставить', 'Can stay'), 'is-ok') + node(_('Промежуточный УЦ', 'Intermediate CA'), 'P-256', _('Chrome отклонит сайт', 'Chrome will reject the site'), 'is-bad') + node(_('Корневой УЦ', 'Root CA'), 'P-384', _('Подходит', 'Fine'), 'is-ok') + f'</ol><p class="pkr__s">{_("УЦ: удостоверяющий центр, который выпустил сертификат", "CA: the certificate authority that issued the certificate")}</p></aside>'
    h1 = _('Chrome с 15 марта 2027 отклонит цепочки с УЦ на P-256: как проверить', 'Chrome P-256 CA distrust: check every CA key in your chain')
    top = hero(h1.replace('P-256', 'P\u2011256'), _('Chrome 164 перестанет открывать сайт, если в цепочке его сертификата есть удостоверяющий центр с ключом P-256. Ключ самого сайта ни на что не влияет.', 'Chrome 164 will stop opening a site if a certificate authority in its chain has a P-256 key. The key of the site itself does not matter.'), left, pic, [(_('Статьи', 'Articles'), L('/articles')), ('SSL/TLS', None)])
    cmd = 'openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null'
    tool = sec('chk', _('Проверьте свой сайт', 'Check your site'), _('Впишите в команду свой сайт вместо example.com, выполните ее и вставьте весь ответ. Разбор идет в браузере, на сервер ничего не уходит.', 'Replace example.com with your site, run the command and paste the whole output. It is parsed in your browser, nothing is sent.'),
               f'<div class="p10two p14w"><form class="p11f p14z" id="px" novalidate>{code("px-c", cmd, _("1. Выполните в терминале", "1. Run in a terminal"))}<p class="pk__r"><label for="px-t">{_("2. Вставьте ответ", "2. Paste the output")}</label><textarea class="pk__in p14ta" id="px-t" spellcheck="false" autocomplete="off" aria-describedby="px-v">{e(SNAP)}</textarea></p><div class="ctas"><button class="btn btn--primary" type="submit">{_("Разобрать", "Read the chain")}</button><button class="btn btn--ghost" type="button" id="px-x">{_("Очистить", "Clear")}</button></div></form>'
               f'<div class="frame p14s"><div class="frame__bar"><h3 class="pkr__t">{_("Ответ", "Answer")}</h3><span class="tag" id="px-g">{_("пример: cloudflare.com, 16.12.2026", "sample: cloudflare.com, Dec 16, 2026")}</span></div><div id="px-v" aria-live="polite"></div><ol class="p14ch" id="px-l"></ol></div></div>')
    nav = f'<nav class="p14toc" aria-label="{_("Содержание", "Contents")}"><details open><summary>{_("Содержание", "Contents")}{ic("chevron-down", "ico ico--sm chev")}</summary><ol>' + ''.join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc[:-1]) + f'<li><a href="#faq">{_("Частые вопросы", "Common questions")}</a></li></ol></details></nav>'
    ours = f'<h2 id="ours">{_("Что видно в проверке SSL от Enterno.io", "What the Enterno.io SSL check shows")}</h2><p>{_("Проверка показывает ключ сайта, издателя, срок и состав цепочки. Кривые ключей у удостоверяющих центров она пока не выводит, поэтому для этого правила используйте форму выше или скрипт.", "The check shows the site key, issuer, expiry and the chain. It does not show the key curves of certificate authorities yet, so use the form above or the script for this rule.")}</p><p><a href="{L("/ssl")}">{_("Проверить срок и цепочку сертификата", "Check certificate expiry and chain")}</a></p>'
    how = f'<h2 id="how">{_("Как мы проверяли", "How we checked")}</h2><p>{_("Цепочки сняты 16.12.2026 с сервера в Литве, OpenSSL 3.5.10. Ключи всех 95 корней взяты из Chrome Root Store версии 45. Поведение Chrome после 15 марта описано по объявлению: проверить его заранее нельзя.", "The chains were captured on Dec 16, 2026 from a server in Lithuania with OpenSSL 3.5.10. The keys of all 95 roots come from Chrome Root Store version 45. Chrome’s behaviour after March 15 is taken from the announcement, as it cannot be tested in advance.")}</p>'
    qa = [(_('Нужно ли менять ключ сайта с P-256 до 15 марта?', 'Must I replace a P-256 site key before March 15?'), _('Нет. Правило смотрит только на ключи удостоверяющих центров. Google советует уйти с P-256 и на сайте, но это не условие доверия.', 'No. The rule looks only at the keys of certificate authorities. Google advises moving sites off P-256 too, but trust does not depend on it.')),
          (_('Сертификат истекает до 15 марта. Можно ничего не делать?', 'My certificate expires before March 15. Am I safe?'), _('Только если следующий придет из цепочки без P-256. После продления вставьте вывод команды в форму еще раз.', 'Only if the next one comes from a chain without P-256. After renewal, paste the command output into the form again.')),
          (_('Затронет ли это сертификаты Минцифры?', 'Will our internal CA break in Chrome?'), _('Нет. Правило касается корней из хранилища Chrome, а корня Минцифры там нет. Такие сайты по-прежнему открываются, только если корень установлен вручную.', 'No. The rule covers chains that end at a root in the Chrome Root Store. Roots you installed yourself are out of scope.')),
          (_('Что будет в Safari, Edge и Firefox?', 'What about Safari, Edge and Firefox?'), _('Edge и Apple назвали тот же срок, 15 марта 2027. Windows снимает доверие с корней P-256 23 февраля 2027. Mozilla на 16.12.2026 срока не назвала.', 'Edge and Apple announced the same date, March 15, 2027. Windows removes trust in P-256 roots on February 23, 2027. Mozilla had not named a date as of Dec 16, 2026.')),
          (_('Как проверить сразу много сайтов?', 'How do I check many sites at once?'), _('Запустите скрипт из статьи по списку. Код возврата 1 означает, что найден P-256, код 2, что сайт не ответил.', 'Run the script from the article over a list. Exit code 1 means P-256 was found, 2 means the site did not answer.'))]
    rel = [('ecdsa-vs-rsa-certificates', 'lock'), ('ssl-expiry-near-miss-study', 'clock'), ('nginx-ssl-a-plus-config', 'server')]
    by = {r['s']: r for r in raw()['rss']}
    rl = cards([(a, e(by[s]['t']), day(by[s]['d']), art_url(s), _('Читать', 'Read')) for s, a in rel]).replace('p10g', 'p10g p11s3', 1)
    return switch([acct_sw()]) + top + tool + f'<div class="p14a">{nav}<article class="p14x">{body}{ours}{how}<details class="p14src"><summary>{re.search(">(.*?)</h2>", src)[1]}{ic("chevron-down", "ico ico--sm chev")}</summary>{re.sub("<h2.*?</h2>", "", src)}</details></article></div>' \
        + faq(qa) + sec('rel', _('Читайте дальше', 'Read next'), '', rl) + end(_('Напомним, когда сертификат нужно продлить', 'Get a reminder before the certificate expires'), _('Монитор SSL предупредит за 30, 14, 7, 3 и 1 день до конца срока. Бесплатно для 10 мониторов.', 'An SSL monitor warns you 30, 14, 7, 3 and 1 day before expiry. Free for 10 monitors.'))


# ── рецепты ───────────────────────────────────────────────────────────────
LANG = {'bash': 'bash', 'python': 'Python', 'js': 'Node.js', 'yaml': 'YAML', 'sql': 'SQL'}


def rec_url(s):
    return ('cookbook-recipe-en.html' if en() else 'cookbook-recipe.html') if s == 'ssl-expiry-python' else site('/cookbook/' + s)


def cookbook():
    f, gs = finder(_('Найти рецепт', 'Find a recipe'), _('Например, PostgreSQL или диск', 'For example, PostgreSQL or disk'), [(k, f'{b if en() else a} <small>{sum(r[1] == k for r in D.COOK)}</small>') for k, a, b in D.CG], _('Все', 'All'), ('PostgreSQL', 'nginx', 'Kubernetes', _('сертификат', 'certificate'), 'Redis'))
    demo = js('C.recipe("example.com",14,"code",%s).split("\\n").slice(5,11).join("\\n")' % str(P.i))
    right = f'<aside class="frame" aria-labelledby="dm-h">{bar("dm-h", _("Рецепт с вашими данными", "A recipe with your data"), "Python")}<p class="p14p">{_("Впишите сайт и порог, скопируйте готовый скрипт. Он предупредит, когда сертификат скоро истечет.", "Enter a site and a threshold, then copy the finished script. It warns you before a certificate expires.")}</p><pre class="p10pre p14pre" tabindex="0"><code>{e(demo)}</code></pre>{btn(_("Собрать скрипт", "Build the script"), rec_url("ssl-expiry-python"), "ghost")}</aside>'
    top = hero(_('Рецепты: 100 скриптов, которые предупредят о сбое', 'Cookbook: 100 scripts that warn you about failures'), _('Скопируйте код, поставьте в cron и получайте тревогу. Базы, контейнеры, веб-серверы, облака.', 'Copy the code, put it in cron and get an alert. Databases, containers, web servers, clouds.'), f + meta([_('Лицензия MIT: можно использовать в работе', 'MIT licence: use it at work')]), right, [(_('Рецепты', 'Cookbook'), None)])
    lst = ''
    for k, a, b in D.CG:
        rs = [r for r in D.COOK if r[1] == k]
        lst += f'<div class="g14" data-g="{k}"><h3>{b if en() else a}</h3><ul class="p14l p14l--2">' + ''.join(f'<li data-g="{k}" data-q="{e(" ".join(((r[3] if en() else r[2] + " " + r[3]), r[0].replace("-", " "), r[4], b if en() else a)).lower())}"><a href="{rec_url(r[0])}"><b>{r[3] if en() else r[2]}</b><span>{LANG[r[4]]}</span></a></li>' for r in rs) + '</ul></div>'
    st = steps([(_('Скопируйте', 'Copy'), _('Рецепт короткий: его можно прочитать целиком перед запуском.', 'Recipes are short, so you can read one in full before running it.')), (_('Подставьте свои значения', 'Set your values'), _('Адрес, порог и куда писать. Пароли и токены храните в переменных окружения.', 'The address, the threshold and where to write. Keep passwords and tokens in environment variables.')), (_('Запустите вручную', 'Run it by hand'), _('Проверьте оба случая: все в порядке и порог превышен.', 'Check both cases: all is well and the threshold is crossed.')), (_('Поставьте в cron', 'Put it in cron'), _('И следите, что сам cron работает: для этого есть heartbeat-монитор.', 'And watch cron itself: a heartbeat monitor does that.'))])
    own = table(_('Скрипт или монитор', 'Script or monitor'), ['', _('Скрипт из рецепта', 'Recipe script'), _('Монитор Enterno.io', 'Enterno.io monitor')], [
        [_('Что видит', 'What it sees'), _('То, что внутри сервера: реплики, очереди, диск', 'Inside the server: replicas, queues, disk'), _('То, что видит посетитель: открывается ли сайт, сертификат, DNS', 'What a visitor sees: uptime, certificate, DNS')],
        [_('Если сервер выключился', 'If the server goes down'), _('Скрипт выключится вместе с ним', 'The script goes down with it'), _('Тревога придет', 'You get an alert')],
        [_('Кто поддерживает', 'Who maintains it'), _('Вы', 'You'), _('Мы', 'We do')],
        [_('Когда выбрать', 'When to choose'), _('Нужны внутренние показатели', 'You need internal metrics'), _('Нужно знать, что сайт работает', 'You need to know the site works')]], 'p10st')
    qa = [(_('Можно ли использовать код в коммерческом проекте?', 'Can I use the code in a commercial project?'), _('Да, лицензия MIT это разрешает.', 'Yes, the MIT licence allows it.')),
          (_('Кто узнает, если сам скрипт перестанет запускаться?', 'Who notices if the script itself stops running?'), _('Никто, если за ним не следить. Добавьте в конец скрипта запрос на адрес', 'No one, unless you watch it. Add a request to a') + f' <a href="{L("/heartbeat")}">{_("heartbeat-монитора", "heartbeat monitor")}</a>: ' + _('тревога придет, когда запрос не поступит вовремя.', 'you get an alert when the request does not arrive in time.')),
          (_('Как отправить тревогу в Telegram?', 'How do I send an alert to Telegram?'), _('Нужны токен бота и номер чата. Готовый пример есть в рецепте про сертификат: выберите «Telegram», и код отправки добавится сам.', 'You need a bot token and a chat ID. The certificate recipe has a ready example: choose Telegram and the sending code is added.')),
          (_('Можно ли предложить свой рецепт?', 'Can I suggest a recipe?'), _('Да, пришлите код и пару слов о задаче на support@enterno.io.', 'Yes, send the code and a few words about the task to support@enterno.io.'))]
    return switch([acct_sw()]) + top + sec('list', _('Все рецепты', 'All recipes'), '', gs + count() + f'<div id="l14">{lst}</div>' + nothing(_('Попробуйте название системы: Redis, nginx, Kafka.', 'Try the name of a system: Redis, nginx, Kafka.'))) \
        + sec('how', _('Как запустить рецепт', 'How to run a recipe'), '', st) + sec('own', _('Скрипт или готовый монитор', 'A script or a ready monitor'), _('Они дополняют друг друга.', 'They complement each other.'), own) + faq(qa) + end()


def recipe():
    src = js('C.recipe("example.com",14,"code",%s)' % str(P.i))
    dest = [('code', _('Никуда, только код возврата', 'Nowhere, exit code only'), 1), ('tg', 'Telegram', 0), ('slack', 'Slack', 0)]
    left = f'''<form class="p11f" id="rc14" autocomplete="off" novalidate><p class="pk__r"><label for="r-h">{_("Ваш сайт", "Your website")}</label><input class="pk__in" id="r-h" type="text" inputmode="url" autocomplete="url" placeholder="example.com" aria-describedby="r-e"></p>
      <div class="p14r2">{inp("r-d", _("Предупредить за, дней", "Warn this many days ahead"), 'inputmode="numeric" value="14" maxlength="2" autocomplete="off" aria-describedby="r-e"')}{sel("r-t", _("Куда написать", "Send the alert to"), dest)}</div>
      <p class="chk__err" id="r-e" role="alert" data-h="{_("Введите адрес сайта, например example.com", "Enter a website address, for example example.com")}" data-d="{_("Укажите от 1 до 90 дней", "Enter 1 to 90 days")}"></p></form>''' + meta([_('Только стандартная библиотека Python 3', 'Python 3 standard library only'), _('Лицензия MIT', 'MIT licence')])
    right = f'<div class="p14z">{code("r-c", src, "ssl_days.py")}<p class="sr" id="r-s" role="status"></p></div>'
    top = hero(_('Проверка срока SSL-сертификата на Python', 'Check SSL certificate expiry with Python'), _('Скрипт считает, сколько дней осталось сертификату, и предупреждает заранее. Впишите свой сайт, код изменится сам.', 'The script counts the days left on a certificate and warns you early. Enter your site and the code updates itself.'), left, right, [(_('Рецепты', 'Cookbook'), L('/cookbook')), (_('Срок SSL-сертификата', 'SSL certificate expiry'), None)])
    cron = '0 9 * * * /usr/bin/python3 /opt/ssl_days.py > /dev/null'
    run = steps([(_('Сохраните файл и запустите', 'Save the file and run it'), code('r-1', 'python3 /opt/ssl_days.py', _('Терминал', 'Terminal'))),
                 (_('Проверьте тревогу', 'Test the alert'), _('Поставьте порог 90 дней и запустите скрипт еще раз. Если сертификату осталось меньше, сработает предупреждение. Потом верните свой порог.', 'Set the threshold to 90 days and run the script again. If the certificate has less than that left, the warning fires. Then restore your threshold.')),
                 (_('Поставьте в cron', 'Put it in cron'), f'<span id="r-env" hidden>{_("Сначала добавьте в crontab строки с вашими значениями, затем саму задачу.", "First add the lines with your values to crontab, then the job itself.")}</span>' + code('r-2', cron, 'crontab -e') + f'<p>{_("Проверка каждый день в 9:00. Если все в порядке, скрипт молчит.", "Runs every day at 9:00. When all is well, the script stays silent.")}</p>')], True)
    ans = table(_('Что напишет скрипт', 'What the script prints'), [_('Что случилось', 'What happened'), _('Сообщение', 'Message'), _('Код возврата', 'Exit code')], [
        [_('Времени достаточно', 'Enough time left'), _('осталось дней: 57', 'days left: 57'), '0'], [_('Порог пройден', 'Threshold crossed'), _('сертификат истекает, осталось дней: 9', 'certificate expires, days left: 9'), '1'],
        [_('Сертификат уже истек', 'Already expired'), _('сертификат не принят', 'certificate rejected') + ': certificate has expired', '1'], [_('Сертификат для другого имени', 'Wrong name'), _('сертификат не принят', 'certificate rejected') + ': Hostname mismatch', '1'], [_('Сайт не ответил', 'No answer'), _('нет соединения', 'no connection') + ': timed out', '1']], 'p10st')
    own = table(_('Скрипт или монитор', 'Script or monitor'), ['', _('Этот скрипт', 'This script'), _('Монитор SSL в Enterno.io', 'Enterno.io SSL monitor')], [
        [_('Когда предупреждает', 'When it warns'), _('Каждый день после порога', 'Every day after the threshold'), _('За 30, 14, 7, 3 и 1 день и в день окончания', '30, 14, 7, 3 and 1 day before, and on the last day')], [_('Куда пишет', 'Where it writes'), _('Туда, что вы допишете в код', 'Wherever your code sends it'), _('Почта, Telegram, Slack и еще 8 каналов бесплатно', 'Email, Telegram, Slack and 8 more channels for free')],
        [_('Если сервер выключен', 'If your server is off'), _('Не предупредит', 'No warning'), _('Предупредит: проверяем со своих серверов', 'Still warns: we check from our servers')], [_('Сколько стоит', 'Price'), _('Бесплатно', 'Free'), _('Бесплатно до 10 мониторов', 'Free for up to 10 monitors')]], 'p10st')
    qa = [(_('Почему порог 14 дней?', 'Why 14 days?'), _('Сертификат Let’s Encrypt на 90 дней обычно обновляется за 30 дней до конца. Если осталось 14, автопродление уже не сработало, и есть время разобраться.', 'A 90-day Let’s Encrypt certificate is usually renewed 30 days before expiry. At 14 days left, automatic renewal has already failed and there is still time to fix it.')),
          (_('Как проверить несколько сайтов?', 'How do I check several sites?'), _('Замените HOST списком и вызовите days_left в цикле. Не прерывайте цикл на первой ошибке, иначе остальные сайты останутся без проверки.', 'Replace HOST with a list and call days_left in a loop. Do not stop at the first error, or the other sites are never checked.')),
          (_('Как проверить почтовый сервер или другой порт?', 'How do I check a mail server or another port?'), _('Передайте порт вторым аргументом: days_left(HOST, 465). Для порта 587 нужен STARTTLS, этот код его не поддерживает.', 'Pass the port as the second argument: days_left(HOST, 465). Port 587 needs STARTTLS, which this code does not support.')),
          (_('Что делать с самоподписанным сертификатом?', 'What about a self-signed certificate?'), _('Скрипт сообщит, что сертификат не принят. Если это ваш внутренний сервер, передайте корневой сертификат: ssl.create_default_context(cafile="ca.pem").', 'The script reports it as rejected. For your own internal server, pass the root certificate: ssl.create_default_context(cafile="ca.pem").'))]
    by = {r[0]: r for r in D.COOK}
    rel = cards([(a, by[s][3 if en() else 2], x, rec_url(s), _('Открыть', 'Open')) for s, a, x in [('caddy-cert-renewal-watch', 'lock', 'bash'), ('letsencrypt-rate-limit-warning', 'clock', 'Python'), ('python-cron-heartbeat', 'activity', 'Python')]]).replace('p10g', 'p10g p11s3', 1)
    return switch([acct_sw()]) + top + sec('run', _('Как запустить', 'How to run it'), '', run) + sec('ans', _('Что напишет скрипт', 'What the script prints'), '', ans) + sec('own', _('То же самое без кода', 'The same without code'), '', own + f'<div class="ctas">{btn(_("Проверить сертификат сейчас", "Check a certificate now"), L("/ssl"))}</div>') + sec('rel', _('Похожие рецепты', 'Related recipes'), '', rel) + faq(qa) + end(_('Следите за сертификатом без своего сервера', 'Watch the certificate without your own server'))


# ── глоссарий ─────────────────────────────────────────────────────────────
def gl_url(s):
    return ('glossary-term-en.html' if en() else 'glossary-term.html') if s == 'ttl' else site('/s/glossary-' + s)


def glossary():
    f, gs = finder(_('Найти термин', 'Find a term'), _('Например, TTL или вебхук', 'For example, TTL or webhook'), [(k, f'{b if en() else a} <small>{sum(r[1] == k for r in D.GLOSS)}</small>') for k, a, b in D.GG], _('Все темы', 'All topics'), ('DKIM', 'HTTP/3', 'JWT', _('прокси', 'proxy')))
    path = [(_('Подключаете почту на домене', 'Setting up email on a domain'), ['mx-record', 'spf', 'dkim', 'dmarc']), (_('Переносите сайт на новый сервер', 'Moving a site to a new server'), ['ttl', 'cname-record', 'reverse-proxy', 'cdn']), (_('Включаете HTTPS', 'Turning on HTTPS'), ['tls-13', 'sni', 'caa-record', 'hsts']), (_('Договариваетесь о качестве сервиса', 'Agreeing on service quality'), ['sli-slo', 'p95-latency', 'heartbeat-monitor'])]
    by = {r[0]: r for r in D.GLOSS}
    nm = lambda s: by[s][3 if en() else 2]
    right = f'<aside class="frame" aria-labelledby="gp-h">{bar("gp-h", _("Термины для вашей задачи", "Terms for your task"))}<dl class="p14pa">' + ''.join(f'<div><dt>{t}</dt><dd>' + ''.join(f'<a class="p14chip" href="{gl_url(s)}">{nm(s)}</a>' for s in ss) + '</dd></div>' for t, ss in path) + '</dl></aside>'
    top = hero(_('Глоссарий: 134 термина простыми словами', 'Glossary: 134 terms in plain words'), _('DNS, почта, HTTPS, мониторинг и разработка. Смысл каждого термина виден сразу, подробности на его странице.', 'DNS, email, HTTPS, monitoring and development. The meaning is right here, details are on the term’s page.'), f, right, [(_('Глоссарий', 'Glossary'), None)])
    lst = ''
    for k, a, b in D.GG:
        lst += f'<div class="g14" data-g="{k}"><h3>{b if en() else a}</h3><ul class="p14d">' + ''.join(f'<li data-g="{k}" data-n="{e(r[3 if en() else 2])}" data-q="{e(" ".join(((r[3] + " " + r[5]) if en() else " ".join(r[2:]), r[0].replace("-", " "))).lower())}"><a href="{gl_url(r[0])}">{r[3 if en() else 2]}</a><span>{r[5 if en() else 4]}</span></li>' for r in D.GLOSS if r[1] == k) + '</ul></div>'
    view = f'<div class="p14bar">{count()}<div class="seg" role="group" aria-label="{_("Порядок", "Order")}"><button type="button" class="seg__b" data-o14="g" aria-pressed="true">{_("По темам", "By topic")}</button><button type="button" class="seg__b" data-o14="a" aria-pressed="false">{_("По алфавиту", "A to Z")}</button></div></div>'
    pairs = table(_('Что с чем путают', 'Terms people mix up'), [_('Пара', 'Pair'), _('В чем разница', 'The difference')], [
        ['SPF, DKIM', _('SPF проверяет сервер отправителя, DKIM подпись самого письма', 'SPF checks the sending server, DKIM checks the signature of the message')], [_('Авторитативный сервер и резолвер', 'Authoritative server and resolver'), _('Первый хранит записи домена, второй ищет их для вас и запоминает', 'The first stores domain records, the second looks them up for you and remembers them')],
        ['p95, ' + _('среднее', 'average'), _('Среднее прячет редкие долгие ответы, p95 их показывает', 'The average hides rare slow responses, p95 shows them')], ['SLO, SLA', _('SLO внутренняя цель, SLA обещание клиенту с последствиями', 'SLO is an internal goal, SLA is a promise to a customer with consequences')], ['CORS, CSRF', _('CORS правило браузера о чтении чужих ответов, CSRF вид атаки', 'CORS is a browser rule about reading other sites’ responses, CSRF is an attack')]], 'p10st')
    qa = [(_('С чего начать, если я не программист?', 'Where do I start if I am not a developer?'), _('С терминов под вашу задачу в начале страницы. Для своего сайта обычно хватает TTL, CNAME, HTTPS и SPF с DKIM для почты.', 'With the terms for your task at the top of the page. For your own site, TTL, CNAME, HTTPS, and SPF with DKIM for email are usually enough.')),
          (_('Можно ли проверить термин на своем сайте?', 'Can I check a term on my own site?'), _('Да. На страницах терминов есть ссылка на подходящую проверку: DNS, SSL, заголовки или почта.', 'Yes. Term pages link to the matching check: DNS, SSL, headers or email.')),
          (_('Какого термина не хватает?', 'Is a term missing?'), _('Напишите на support@enterno.io, добавим.', 'Write to support@enterno.io and we will add it.')),
          (_('Чем глоссарий отличается от статей?', 'How is the glossary different from articles?'), _('Термин отвечает на вопрос «что это». Статья показывает, как решить задачу, с командами и примерами.', 'A term answers “what is it”. An article shows how to solve a task, with commands and examples.'))]
    return switch([acct_sw()]) + top + sec('list', _('Все термины', 'All terms'), '', gs + view + f'<div id="l14">{lst}</div>' + nothing(_('Проверьте написание или впишите только часть слова.', 'Check the spelling or type only part of the word.'))) + sec('pairs', _('Что часто путают', 'Terms people mix up'), '', pairs) + sec('more', _('Другие разделы', 'Other sections'), '', refs('glossary')) + faq(qa) + end()


def term():
    T = [(300, _('5 минут (300)', '5 minutes (300)')), (3600, _('1 час (3600)', '1 hour (3600)')), (14400, _('4 часа (14400)', '4 hours (14400)')), (86400, _('1 день (86400)', '1 day (86400)')), (172800, _('2 дня (172800)', '2 days (172800)'))]
    left = f'''<form class="p11f p14r2" id="tt" novalidate>{sel("tt-s", _("Текущий TTL записи", "Current TTL of the record"), [(k, t, k == 86400) for k, t in T])}<p class="pk__r"><label for="tt-d">{_("Когда меняете запись", "When you change the record")}</label><input class="pk__in" id="tt-d" type="datetime-local" aria-describedby="tt-e"></p><p class="chk__err" id="tt-e" role="alert" data-m="{_("Укажите дату и время", "Enter a date and time")}"></p></form><p class="chk__hint">{_("Не знаете TTL?", "Not sure about your TTL?")} <a href="{L("/ttl-calc")}">{_("Посмотрите его для своего домена", "Look it up for your domain")}</a></p>'''
    li = lambda k, c='': f'<li{f" class=\"{c}\"" if c else ""}><time id="tt-{k}t"></time><div><b id="tt-{k}b"></b><p id="tt-{k}p"></p></div></li>'
    right = f'<aside class="frame p14tt" aria-labelledby="tt-h" aria-live="polite">{bar("tt-h", _("Когда увидят новую запись", "When everyone sees the new record"))}<p class="pkr__n" id="tt-n"></p><p class="pkr__p" id="tt-m"></p><noscript><p class="p14p">{_("Расчет работает с JavaScript. Без него: срок равен времени смены плюс прежний TTL.", "The calculator needs JavaScript. Without it: the time of the change plus the old TTL.")}</p></noscript><ol class="ol">{li("a")}{li("b")}{li("c", "ol--up")}</ol><p class="pkr__s">{_("Время вашего устройства", "Times are in your device’s time zone")}</p></aside>'
    top = hero(_('Что такое TTL в DNS', 'What is TTL in DNS'), _('TTL (Time to Live): сколько секунд DNS-серверы помнят запись, прежде чем спросить о ней снова. Пока срок не вышел, часть посетителей видит старое значение.', 'TTL (Time to Live) is how many seconds DNS servers remember a record before asking for it again. Until it runs out, some visitors see the old value.'), left, right, [(_('Глоссарий', 'Glossary'), L('/glossary')), ('TTL', None)])
    how = steps([(_('Посетитель открывает сайт', 'A visitor opens your site'), _('Его DNS-сервер (резолвер) спрашивает адрес у сервера вашего домена.', 'Their DNS server (resolver) asks your domain’s server for the address.')), (_('Резолвер запоминает ответ', 'The resolver remembers the answer'), _('Вместе с TTL, например 3600 секунд.', 'Together with the TTL, for example 3600 seconds.')), (_('Час отвечает сам', 'For an hour it answers itself'), _('Если вы сменили адрес, он об этом еще не знает.', 'If you changed the address, it does not know yet.')), (_('Срок вышел', 'The time runs out'), _('Резолвер спрашивает снова и получает новый адрес.', 'The resolver asks again and gets the new address.'))])
    val = table(_('Какой TTL поставить', 'Which TTL to set'), [_('Запись', 'Record'), 'TTL', _('Почему', 'Why')], [
        [_('Адрес сайта: A, AAAA, CNAME', 'Site address: A, AAAA, CNAME'), _('1 час (3600)', '1 hour (3600)'), _('Можно быстро сменить сервер, а лишних запросов немного', 'You can switch servers quickly with few extra queries')], [_('Перед переездом', 'Before a move'), _('5 минут (300)', '5 minutes (300)'), _('Снизьте заранее, минимум на срок старого TTL', 'Lower it in advance, at least one old TTL ahead')],
        [_('Почта: MX', 'Email: MX'), _('от 4 часов до суток', '4 hours to a day'), _('Меняется редко', 'Rarely changes')], ['SPF, DKIM, DMARC (TXT)', _('1 час (3600)', '1 hour (3600)'), _('Ошибку в записи можно быстро исправить', 'A mistake can be fixed quickly')], [_('Резервный сервер с переключением через DNS', 'Failover through DNS'), _('1 минута (60)', '1 minute (60)'), _('Иначе переключение затянется на срок TTL', 'Otherwise the switch takes a full TTL')]], 'p10st')
    see = f'<div class="p10two p14w"><div>{code("d1", "dig +noall +answer example.com A", _("Сколько осталось в кеше", "Time left in the cache"))}<p>{_("Число после имени домена и есть TTL. Повторите команду: оно уменьшается, потому что резолвер отсчитывает срок.", "The second field in the answer is the TTL. Repeat the command and it goes down, because the resolver is counting.")}</p></div><div>{code("d2", "dig +short NS example.com" + chr(10) + "dig +noall +answer @ns1.example.com example.com A", _("Какой TTL настроен", "The configured TTL"))}<p>{_("Первая команда назовет серверы домена. Впишите один из них после знака @: он всегда показывает полный срок.", "The first command lists the domain’s servers. Put one of them after the @ sign: it always shows the full value.")}</p></div></div>'
    chg = f'<div class="p10def"><p>{_("TTL меняют там, где лежат записи домена: у регистратора, хостинга или в Cloudflare. Откройте раздел DNS, найдите запись и впишите новое число секунд. Команда dig только показывает записи, изменить их она не может. В Cloudflare у записей с включенным проксированием TTL всегда «Auto», это 300 секунд.", "Change the TTL where your domain’s records live: at the registrar, the host or in Cloudflare. Open the DNS section, find the record and enter a new number of seconds. The dig command only shows records, it cannot change them. In Cloudflare, proxied records always have the TTL set to Auto, which is 300 seconds.")}</p></div>'
    bad = table(_('Частые ошибки', 'Common mistakes'), [_('Ошибка', 'Mistake'), _('Что будет', 'What happens'), _('Как правильно', 'What to do')], [
        [_('Снизили TTL вместе со сменой адреса', 'Lowering the TTL together with the change'), _('Резолверы помнят старую запись со старым сроком', 'Resolvers keep the old record for the old time'), _('Сначала снизьте TTL и подождите старый срок', 'Lower the TTL first and wait out the old one')], [_('Сразу выключили старый сервер', 'Turning the old server off at once'), _('Часть посетителей попадет в никуда', 'Some visitors reach nothing'), _('Держите старый сервер, пока не выйдет TTL, и еще сутки', 'Keep the old server until the TTL runs out, plus a day')],
        [_('Забыли про NS', 'Forgetting about NS'), _('Смена DNS-серверов идет дольше: срок задает доменная зона, у .ru это 4 дня, у .com 2 дня', 'Changing name servers takes longer: the zone sets the time, 2 days for .com'), _('Оставьте те же записи у старого DNS-провайдера', 'Keep the same records at the old DNS provider')], [_('Снизили TTL, чтобы статьи обновлялись быстрее', 'Lowering the TTL to update articles faster'), _('Ничего: TTL относится к адресу сервера, а не к страницам', 'Nothing: the TTL is about the server address, not pages'), _('Настройте кеш страниц: заголовок Cache-Control', 'Set up page caching with the Cache-Control header')]], 'p10st')
    qa = [(_('Почему TTL вышел, а я вижу старый сайт?', 'The TTL has run out. Why do I still see the old site?'), _('Адрес помнят еще браузер и операционная система. Откройте сайт с телефона через мобильный интернет. Если там новый, очистите кеш DNS на компьютере.', 'The browser and the operating system remember the address too. Open the site on a phone over mobile data. If it is new there, clear the DNS cache on your computer.')),
          (_('Можно ли поставить TTL 0?', 'Can I set the TTL to 0?'), _('Можно, но тогда каждый визит начинается с нового DNS-запроса. К тому же часть резолверов держит запись дольше указанного. 60 секунд почти всегда хватает.', 'You can, but then every visit starts with a new DNS query. Some resolvers also keep records longer than you ask. 60 seconds is almost always enough.')),
          (_('Влияет ли TTL на скорость сайта?', 'Does the TTL affect site speed?'), _('Почти нет. DNS-запрос обычно занимает десятки миллисекунд и нужен только при первом заходе.', 'Hardly. A DNS query usually takes tens of milliseconds and is only needed on the first visit.')),
          (_('Как увидеть, что запись обновилась в мире?', 'How do I see whether the record updated worldwide?'), _('Проверьте ее через серверы разных стран:', 'Check it through servers in different countries:') + f' <a href="{L("/propagation")}">{_("проверка распространения DNS", "DNS propagation check")}</a>.')]
    by = {r[0]: r for r in D.GLOSS}
    rel = '<ul class="p14d">' + ''.join(f'<li><a href="{gl_url(s)}">{by[s][3 if en() else 2]}</a><span>{by[s][5 if en() else 4]}</span></li>' for s in ('cname-record', 'mx-record', 'caa-record', 'dnssec', 'cdn', 'ptr-record')) + '</ul>'
    return switch([acct_sw()]) + top + sec('how', _('Как это работает', 'How it works'), '', how) + sec('val', _('Какой TTL поставить', 'Which TTL to set'), '', val) + sec('see', _('Как узнать TTL', 'How to see the TTL'), '', see) + sec('chg', _('Как изменить TTL', 'How to change the TTL'), '', chg) + sec('bad', _('Частые ошибки', 'Common mistakes'), '', bad) + faq(qa) + sec('rel', _('Связанные термины', 'Related terms'), '', rel) + end(_('Узнайте, если DNS-запись изменится', 'Get told when a DNS record changes'), _('DNS-монитор сравнивает записи домена и сообщает об изменении. Бесплатно для 10 мониторов.', 'A DNS monitor compares your records and reports any change. Free for 10 monitors.'))


# ── ошибки ────────────────────────────────────────────────────────────────
def er_url(r):
    if r[0] == 'err-cert-authority-invalid':
        return f'ssl-error{"-en" if en() else ""}.html'
    if not en() and r[1] != '-':
        return site('/s/ssl-error-' + (r[0] if r[1] == '=' else r[1]))
    return build.T['en']['base'] + ('/articles/' + r[0] if r[0].endswith('-fix') or r[0] == 'ssl-handshake-failed' else '/s/ssl-error-' + r[0])


def er_only(r):
    return not en() and r[1] == '-'


def pats(r):
    x = [r[3].lower()] + [p for p in r[6].split(';') if p]
    return [p for p in dict.fromkeys(x) if not (en() and re.search('[а-я]', p))]


def errors():
    gn = {k: (b if en() else a) for k, a, b in D.EG}
    ex = ['NET::ERR_CERT_AUTHORITY_INVALID', 'curl: (60) SSL certificate problem: unable to get local issuer certificate', 'connect ECONNREFUSED 127.0.0.1:3000']
    left = f'''<form class="p11f" id="er" novalidate><p class="pk__r"><label for="er-t">{_("Текст ошибки", "Error message")}</label><textarea class="pk__in p14ta p14ta--s" id="er-t" spellcheck="false" autocomplete="off" placeholder="{ex[1]}" aria-describedby="er-v"></textarea></p>
      <div class="ctas"><button class="btn btn--primary btn--lg" type="submit">{_("Найти причину", "Find the cause")}</button></div><p class="p14try">{_("Например:", "Try:")} ''' + ' '.join(f'<button type="button" class="p12re" data-er="{e(x)}">{t}</button>' for x, t in zip(ex, ('ERR_CERT_AUTHORITY_INVALID', 'curl: (60)', 'ECONNREFUSED'))) + f'</p></form><p class="chk__hint">{_("Можно вставить весь текст целиком. Он остается в браузере.", "Paste the whole message. It stays in your browser.")}</p>'
    right = f'<aside class="frame p14er" id="er-v" aria-live="polite" aria-labelledby="er-h"><div class="frame__bar"><h2 class="pkr__t" id="er-h">{_("Где взять текст ошибки", "Where to find the message")}</h2></div><div id="er-b"><dl class="p14w3"><div><dt>Chrome, Edge</dt><dd>{_("Серая строка под текстом, начинается с ERR_ или NET::ERR_", "The grey line under the text, starts with ERR_ or NET::ERR_")}</dd></div><div><dt>Firefox</dt><dd>{_("Кнопка «Дополнительно», код вида SEC_ERROR_ или SSL_ERROR_", "The Advanced button, a code like SEC_ERROR_ or SSL_ERROR_")}</dd></div><div><dt>{_("Программа или сервер", "A program or server")}</dt><dd>{_("Последние строки вывода или журнала", "The last lines of the output or log")}</dd></div></dl></div></aside>'
    n = sum(r[1] != '-' for r in D.ERR)
    top = hero(_('Ошибки SSL и соединения: найдите причину по тексту', 'SSL and connection errors: find the cause by message'), _(f'Вставьте сообщение из браузера, терминала или журнала. В справочнике 95 ошибок, {n} из них разобраны на русском.', 'Paste a message from a browser, terminal or log. The reference covers 95 errors.'), left, right, [(_('Ошибки', 'Errors'), None)])
    f, gs = finder(_('Фильтр по списку', 'Filter the list'), _('Например, сертификат или DNS', 'For example, certificate or DNS'), [(k, f'{b if en() else a} <small>{sum(r[2] == k for r in D.ERR)}</small>') for k, a, b in D.EG], _('Все', 'All'))
    f = f.replace('chk__row', 'chk__row p14one').replace(f'<button class="btn btn--primary btn--lg" type="submit">{_("Найти", "Search")}</button>', '')
    lst = ''.join(f'<div class="g14" data-g="{k}"><h3>{gn[k]}</h3><ul class="p14d p14d--e">' + ''.join(f'<li data-g="{k}" data-q="{e(" ".join((r[3], r[5] if en() else r[4], *pats(r))).lower())}"><a href="{er_url(r)}"{" hreflang=\"en\"" if er_only(r) else ""}>{r[3]}</a><span>{r[5] if en() else r[4]}{" <b class=\"tag\">" + "на английском</b>" if er_only(r) else ""}</span></li>' for r in D.ERR if r[2] == k) + '</ul></div>' for k, a, b in D.EG)
    who = table(_('Кто может исправить ошибку', 'Who can fix the error'), [_('Что вы видите', 'What you see'), _('Скорее всего', 'Most likely'), _('Что сделать', 'What to do')], [
        [_('Ошибка на одном сайте у всех', 'One site, everyone sees it'), _('Проблема на сервере сайта', 'A problem on the site’s server'), _('Владельцу: проверить сертификат. Посетителю: подождать или написать на сайт', 'Owner: check the certificate. Visitor: wait or tell the site')], [_('Ошибка на одном сайте только у вас', 'One site, only you see it'), _('Кеш, часы, антивирус или сеть', 'Cache, clock, antivirus or network'), _('Откройте сайт с телефона через мобильный интернет и сравните', 'Open the site on a phone over mobile data and compare')],
        [_('Ошибка на всех сайтах', 'Every site fails'), _('Неверные дата и время или программа, которая проверяет трафик', 'A wrong clock or software that inspects traffic'), _('Проверьте часы, затем антивирус и VPN', 'Check the clock, then the antivirus and VPN')], [_('Ошибка только в скрипте или приложении', 'Only a script or app fails'), _('У программы свой список доверенных центров', 'The program has its own list of trusted authorities'), _('Обновите его. Не отключайте проверку сертификата', 'Update it. Do not turn certificate checks off')]], 'p10st')
    qa = [(_('Можно ли просто нажать «Перейти на сайт»?', 'Can I just click “Proceed”?'), _('На чужом сайте не стоит: пароль или карту могут перехватить. Допустимо для своего сервера, где вы сами поставили такой сертификат.', 'Not on someone else’s site: a password or card number could be intercepted. It is acceptable for your own server where you installed that certificate.')),
          (_('Почему у меня ошибка есть, а у коллеги нет?', 'Why do I get the error when a colleague does not?'), _('У браузеров разные списки доверенных центров, а недостающую часть цепочки один браузер находит сам, другой нет. Для владельца это признак, что цепочка настроена не полностью.', 'Browsers have different lists of trusted authorities, and some can find a missing part of the chain on their own. For an owner, it is a sign that the chain is incomplete.')),
          (_('Моей ошибки нет в списке. Что делать?', 'My error is not in the list. What now?'), f'{_("Проверьте сайт целиком:", "Check the whole site:")} <a href="{L("/ssl")}">{_("проверка SSL", "SSL check")}</a> {_("покажет сертификат и цепочку.", "shows the certificate and the chain.")} {_("Текст ошибки можно прислать на support@enterno.io.", "You can send the message to support@enterno.io.")}'),
          (_('Передаете ли вы текст ошибки на сервер?', 'Do you send the message to a server?'), _('Нет, поиск идет в браузере. И все же уберите из текста пароли и токены, прежде чем пересылать его кому-либо.', 'No, the search runs in your browser. Still, remove passwords and tokens before you share the text with anyone.'))]
    J = data([[r[3], r[5] if en() else r[4], gn[r[2]], er_url(r), int(er_only(r)), pats(r)] for r in D.ERR])
    return switch([acct_sw()]) + top + sec('list', _('Все ошибки', 'All errors'), '', f + gs + count() + f'<div id="l14">{lst}</div>' + nothing(_('Попробуйте часть кода, например CERT или 526.', 'Try part of the code, for example CERT or 526.'))) + sec('who', _('Чья это проблема', 'Whose problem is it'), '', who) + faq(qa) + sec('more', _('Другие разделы', 'Other sections'), '', refs('ssl-errors')) + end() + J


VIS = [('one', 'Ошибка только на одном сайте', 'Only one site shows the error', 'Скорее всего, сломан сам сайт', 'The site itself is probably broken', 'Не вводите на нем пароль и номер карты. Попробуйте позже или напишите владельцу. Со своей стороны это не исправить.', 'Do not enter a password or card number there. Try later or tell the owner. You cannot fix it on your side.'),
       ('all', 'На многих сайтах сразу', 'Many sites at once', 'Причина на вашем устройстве', 'The cause is on your device', 'Проверьте дату и время. Затем на минуту выключите в антивирусе проверку HTTPS и отключите VPN. Если помогло, обновите эту программу.', 'Check the date and time. Then turn off HTTPS scanning in your antivirus for a minute and disconnect the VPN. If that helps, update that program.'),
       ('work', 'Только на работе или в гостях', 'Only at work or on guest Wi-Fi', 'Сеть подменяет сертификаты', 'The network replaces certificates', 'На работе так проверяют трафик: администратор должен установить корневой сертификат на ваш компьютер. В гостевой сети сначала откройте страницу входа в Wi-Fi.', 'Companies inspect traffic this way: your admin must install the root certificate on your computer. On guest Wi-Fi, open the sign-in page of the network first.'),
       ('gov', 'На сайте банка или госуслуг', 'On my router or a home device', 'Сайту нужен сертификат Минцифры', 'The device made its own certificate', 'Chrome и Firefox не знают этот центр. Откройте сайт в Яндекс Браузере или установите корневой сертификат с Госуслуг.', 'That is normal for routers, printers and network storage. If you typed the address yourself and you are on your own network, you can continue.')]


def error():
    seg = f'<div class="seg p14who" role="group" aria-label="{_("Кто вы", "Who you are")}"><button type="button" class="seg__b" data-w14="v" aria-pressed="true">{_("Я посетитель", "I am a visitor")}</button><button type="button" class="seg__b" data-w14="o" aria-pressed="false">{_("Это мой сайт", "It is my site")}</button></div>'
    rad = f'<fieldset class="p14rad"><legend>{_("Где вы видите ошибку?", "Where do you see the error?")}</legend>' + ''.join(f'<label class="ckb"><input type="radio" name="v14" value="{k}"{" checked" if n == 0 else ""}><span>{b if en() else a}</span></label>' for n, (k, a, b, *z) in enumerate(VIS)) + '</fieldset>'
    vis = f'<div data-p14="v">{rad}<div class="p12v" aria-live="polite"><b id="v-h">{_(VIS[0][3], VIS[0][4])}</b><p id="v-p">{_(VIS[0][5], VIS[0][6])}</p><p id="v-l" hidden><a class="p12lk" href="{site("/articles/ssl-russian-cas")}">{_("Как устроены российские сертификаты", "How it works")}</a></p></div></div>'
    cmd = 'openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null'
    own = f'<noscript><p class="p14p">{_("Это ваш сайт? Настройка сервера ниже на странице.", "Is this your site? Server settings are further down the page.")} <a class="p12lk" href="#fix">{_("Как исправить", "How to fix it")}</a></p></noscript><div data-p14="o" hidden><form class="p11f p14z" id="ow" novalidate>{inp("ow-u", _("Ваш сайт", "Your website"), "inputmode=%surl%s autocomplete=%surl%s placeholder=%sexample.com%s" % ((chr(34),) * 6))}{code("ow-c", cmd, _("Выполните в терминале", "Run in a terminal"))}<p class="pk__r"><label for="ow-t">{_("Вставьте ответ", "Paste the output")}</label><textarea class="pk__in p14ta p14ta--s" id="ow-t" spellcheck="false" autocomplete="off" aria-describedby="ow-v"></textarea></p><button class="btn btn--primary" type="submit">{_("Найти причину", "Find the cause")}</button></form><div id="ow-v" aria-live="polite"></div></div>'
    right = f'<div class="frame p14s">{seg}{vis}{own}</div>'
    left = f'<p class="p14by">{_("Проверено 27.12.2026 по списку корней Chrome и OpenSSL 3.5", "Checked on Dec 27, 2026 against the Chrome root list and OpenSSL 3.5")}</p>' + meta([_('Сайт не обязательно взломан, но проверить его подлинность нельзя', 'The site is not necessarily hacked, but its identity cannot be verified'), _('В Firefox это SEC_ERROR_UNKNOWN_ISSUER', 'In Firefox it is SEC_ERROR_UNKNOWN_ISSUER')]) + f'<div class="ctas">{btn(_("Проверить сайт", "Check a site"), L("/ssl"))}{btn(_("Исправить на сервере", "Fix the server"), "#fix", "ghost")}</div>'
    top = hero(_('Ошибка ERR_CERT_AUTHORITY_INVALID: как исправить', 'How to fix ERR_CERT_AUTHORITY_INVALID').replace('ERR_CERT_', 'ERR_CERT_<wbr>'), _('Браузер не знает, кто выпустил сертификат сайта. Посетителю чаще всего нужно просто не вводить данные, владельцу проверить цепочку сертификатов.', 'The browser does not know who issued the site’s certificate. A visitor should not enter any data. The owner should check the certificate chain.'), left, right, [(_('Ошибки', 'Errors'), L('/ssl-errors')), ('ERR_CERT_AUTHORITY_INVALID', None)])
    A = lambda h, t: f'<a href="#{h}">{t}</a>'
    why = table(_('Причины', 'Causes'), [_('Причина', 'Cause'), _('Как узнать', 'How to tell'), _('Что сделать', 'What to do')], [
        [_('Сервер не прислал промежуточный сертификат', 'The server did not send the intermediate certificate'), _('В ответе openssl один сертификат, код 20 или 21. На одних устройствах сайт открывается, на других нет', 'openssl shows one certificate, code 20 or 21. The site opens on some devices but not others'), A('fix', _('Подключить полную цепочку', 'Install the full chain'))],
        [_('Сертификат подписан сам собой', 'A self-signed certificate'), _('Издатель и владелец совпадают, код 18', 'Issuer and subject match, code 18'), A('new', _('Выпустить бесплатный', 'Get a free one'))],
        [_('Центр не входит в список браузера', 'The authority is not in the browser’s list'), _('Код 19, или код 20 при полной цепочке', 'Code 19, or code 20 with a complete chain'), A('corp', _('Сменить центр или установить корень', 'Change the authority or install the root'))],
        [_('Трафик проверяет антивирус или прокси', 'An antivirus or proxy inspects traffic'), _('Издателем указана программа или компания, а не удостоверяющий центр', 'The issuer is a program or company, not a certificate authority'), _('Настроить программу, сайт исправен', 'Configure the program, the site is fine')]], 'p10st')
    ng = 'server {\n    listen 443 ssl;\n    server_name example.com;\n    ssl_certificate     /etc/letsencrypt/live/example.com/fullchain.pem;\n    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;\n}'
    ap = '<VirtualHost *:443>\n    ServerName example.com\n    SSLEngine on\n    SSLCertificateFile    /etc/letsencrypt/live/example.com/fullchain.pem\n    SSLCertificateKeyFile /etc/letsencrypt/live/example.com/privkey.pem\n</VirtualHost>'
    ha = 'cat fullchain.pem privkey.pem > /etc/haproxy/certs/example.com.pem\n# haproxy.cfg\nbind :443 ssl crt /etc/haproxy/certs/example.com.pem'
    nd = "const https = require('https'), fs = require('fs');\nhttps.createServer({\n  cert: fs.readFileSync('fullchain.pem'),\n  key: fs.readFileSync('privkey.pem')\n}, app).listen(443);"
    fx = tabs(_('Сервер', 'Server'), [('ng', 'nginx', code('fx-n', ng, 'nginx') + f'<p class="p14p">{_("Проверьте и перечитайте настройки: nginx -t && nginx -s reload", "Test and reload: nginx -t && nginx -s reload")}</p>'), ('ap', 'Apache', code('fx-a', ap, 'Apache 2.4.8+') + f'<p class="p14p">{_("Проверьте и перечитайте настройки: apachectl configtest && apachectl graceful", "Test and reload: apachectl configtest && apachectl graceful")}</p>'), ('ha', 'HAProxy', code('fx-h', ha, 'HAProxy') + f'<p class="p14p">{_("В файле лежит закрытый ключ: доступ к нему должен быть только у HAProxy.", "The file holds the private key: only HAProxy should be able to read it.")}</p>'), ('nd', 'Node.js', code('fx-j', nd, 'Node.js') + f'<p class="p14p">{_("Перезапустите приложение после каждого обновления сертификата.", "Restart the app after every certificate renewal.")}</p>'),
        ('pn', _('Панель хостинга', 'Hosting panel'), f'<p class="p14p">{_("Найдите раздел SSL. Кроме сертификата и ключа там есть поле «Промежуточные сертификаты» или CA Bundle. Вставьте в него файл ca-bundle или chain.pem из письма удостоверяющего центра.", "Find the SSL section. Besides the certificate and key it has a field called Intermediate certificates or CA Bundle. Paste the ca-bundle or chain.pem file from your certificate authority.")}</p>')], 'p14fx')
    ver = code('fx-v', 'openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | grep -E "^ *[0-9]+ s:|Verify return code"', _('Проверьте результат', 'Check the result')) + f'<p class="p14p">{_("Должны быть две и больше строк «s:» с сертификатами и Verify return code: 0 (ok). Код 0 без сертификатов означает, что HTTPS не работает. Браузер для проверки не подходит: он мог запомнить недостающий сертификат.", "You need two or more “s:” lines with certificates and Verify return code: 0 (ok). Code 0 with no certificates means HTTPS is not working. Do not rely on the browser: it may remember the missing certificate.")}</p>'
    new = f'<div class="p10two p14w"><div>{code("fx-c", "certbot --nginx -d example.com -d www.example.com", "Let’s Encrypt")}</div><div><p>{_("Certbot выпустит сертификат, впишет полную цепочку в настройки nginx и будет продлевать его сам. Домен должен вести на этот сервер, порт 80 открыт.", "Certbot issues the certificate, adds the full chain to nginx and renews it on its own. The domain must point to this server and port 80 must be open.")}</p></div></div>'
    corp = dl([(_('Внутренний сайт компании', 'An internal company site'), _('Установите корневой сертификат компании на все рабочие компьютеры через групповую политику или MDM. Firefox берет корни Windows и macOS сам, если это не выключено.', 'Install the company root certificate on all computers through Group Policy or MDM. Firefox picks up Windows and macOS roots by itself unless that is turned off.')),
               (_('Публичный сайт с сертификатом Минцифры', 'A public site with a private authority'), _('Без установленного корня сайт откроется только в Яндекс Браузере и других российских браузерах. Если нужны все посетители, возьмите сертификат международного центра.', 'Visitors do not have your root, so they will always see the error. Get a certificate from a public authority.')),
               (_('Сайт за Cloudflare', 'A site behind Cloudflare'), _('Сертификат Cloudflare Origin CA подходит только для связи Cloudflare с сервером. Если отключить проксирование, посетители увидят эту ошибку.', 'A Cloudflare Origin CA certificate only works between Cloudflare and your server. If you turn the proxy off, visitors see this error.'))])
    qa = [(_('Безопасно ли продолжить?', 'Is it safe to continue?'), _('На чужом сайте нет: кто угодно мог подменить его по дороге. Не вводите пароль и карту.', 'Not on someone else’s site: anyone on the way could have replaced it. Do not enter a password or card number.')),
          (_('Почему в одном браузере ошибка есть, а в другом нет?', 'Why does one browser show the error and another does not?'), _('Недостающий промежуточный сертификат один браузер находит сам, другой нет. И списки доверенных центров у них разные. Исправлять нужно сервер.', 'Some browsers find a missing intermediate certificate on their own. Their lists of trusted authorities differ too. Fix the server.')),
          (_('Я поставил сертификат, но ошибка осталась', 'I installed a certificate but the error is still there'), _('Чаще всего в настройках указан cert.pem вместо fullchain.pem или сервер не перечитал настройки. Если перед сервером стоит CDN или балансировщик, сертификат нужно обновить и там.', 'Usually the config points to cert.pem instead of fullchain.pem, or the server was not reloaded. If a CDN or load balancer sits in front, update the certificate there too.')),
          (_('Поможет ли очистка кеша браузера?', 'Will clearing the browser cache help?'), _('Нет. Сертификат приходит от сервера при каждом новом соединении.', 'No. The certificate comes from the server with every new connection.')),
          (_('Как убрать ошибку при локальной разработке?', 'How do I avoid it in local development?'), _('Поставьте mkcert: он создаст свой корень и сертификат для localhost, которым ваш компьютер будет доверять.', 'Use mkcert: it creates a local root and a certificate for localhost that your computer trusts.'))]
    by = {r[0]: r for r in D.ERR}
    rel = '<ul class="p14d p14d--e">' + ''.join(f'<li><a href="{er_url(by[s])}">{by[s][3]}</a><span>{by[s][5 if en() else 4]}</span></li>' for s in ('err-cert-common-name-invalid', 'err-cert-date-invalid', 'sec-error-unknown-issuer', 'err-ssl-protocol-error')) + '</ul>'
    J = data({k: [h2 if en() else h1, p2 if en() else p1] for k, a, b, h1, h2, p1, p2 in VIS})
    return switch([acct_sw()]) + top + sec('why', _('Почему появляется ошибка', 'Why the error appears'), _('Причины для владельца сайта, от частых к редким.', 'Causes for the site owner, from common to rare.'), why) + sec('fix', _('Как подключить полную цепочку', 'How to install the full chain'), _('Нужен файл fullchain.pem: в нем сертификат сайта и промежуточные. Файл cert.pem содержит только первый.', 'You need fullchain.pem: it holds the site certificate and the intermediates. cert.pem holds only the first.'), fx + f'<div class="p14ver">{ver}</div>') \
        + sec('new', _('Как заменить самоподписанный сертификат', 'How to replace a self-signed certificate'), '', new) + sec('corp', _('Если центр известен только вам', 'If only you know the authority'), '', corp) + faq(qa) + sec('rel', _('Похожие ошибки', 'Related errors'), '', rel) + end(_('Узнайте об ошибке раньше посетителей', 'Find out before your visitors do'), _('Монитор SSL сообщит о проблеме с сертификатом и напомнит о продлении. Бесплатно для 10 мониторов.', 'An SSL monitor reports certificate problems and reminds you to renew. Free for 10 monitors.')) + J


FILES = {  # ключ: (функция, title RU, title EN, описание RU, описание EN, адрес на сайте). Слова, по которым страницу находят, взяты с сайта
    'articles': (articles, 'Блог Enterno.io: статьи и руководства о работе сайтов', 'Enterno.io Blog: Articles & Guides on Running Websites', 'Статьи и руководства для тех, кто отвечает за сайт: SSL/TLS, DNS, HTTP, мониторинг, SEO и безопасность. Разборы ошибок, команды и свои исследования.', 'Articles and guides for people who run websites: SSL/TLS, DNS, HTTP, monitoring, SEO and security. Error breakdowns, commands and our own research.', '/articles'),
    'article': (article, 'Chrome с 15 марта 2027 отклонит цепочки с УЦ на P-256: как проверить', 'Chrome P-256 CA Distrust: Check Every CA Key in Your Chain', 'С 15.03.2027 Chrome отклонит цепочки, где у УЦ ключ P-256, а ключ сайта не в счет. Команды openssl, скрипт на 43 строки и пять реальных цепочек от 16.12.2026.', 'From March 15, 2027 Chrome rejects chains with a P-256 CA key, whatever your server key. openssl commands, a 43-line script and five live chains, Dec 16, 2026.', '/articles/chrome-p256-ca-transition'),
    'cookbook': (cookbook, '100 рецептов мониторинга: uptime, SSL, cron, Kubernetes', '100 Monitoring Recipes: Uptime, SSL, Cron, Kubernetes', 'Готовые рецепты мониторинга: HTTP uptime, срок SSL, репликация PostgreSQL, cron heartbeat, Kubernetes, nginx, Redis. Скрипты с лицензией MIT.', 'Ready monitoring recipes: HTTP uptime, SSL expiry, PostgreSQL replication, cron heartbeat, Kubernetes, nginx, Redis. Scripts under the MIT licence.', '/cookbook'),
    'cookbook-recipe': (recipe, 'Проверка срока SSL-сертификата на Python: скрипт', 'SSL Certificate Expiry Check in Python: Script', 'Скрипт на Python считает, сколько дней осталось SSL-сертификату. Впишите сайт и порог, выберите Telegram или Slack и скопируйте готовый код для cron.', 'A Python script that counts days until an SSL certificate expires. Enter your site and threshold, pick Telegram or Slack and copy cron-ready code.', '/cookbook/ssl-expiry-python'),
    'glossary': (glossary, 'Глоссарий: термины веб-инфраструктуры и безопасности', 'Glossary: Web Infrastructure and Security Terms', 'Глоссарий на 134 термина: записи DNS, SSL/TLS, заголовки HTTP, почта и безопасность. Простыми словами, с поиском по алфавиту и темам.', 'A glossary of 134 terms: DNS records, SSL/TLS, HTTP headers, email and security. In plain words, with search, an A to Z list and topics.', '/glossary'),
    'glossary-term': (term, 'TTL в DNS: что это, расшифровка и как рассчитать', 'TTL in DNS: What It Is and How to Calculate It', 'TTL (Time to Live) в DNS: сколько это 300, 3600 и 86400, какое значение поставить и когда все увидят новую запись. Калькулятор и команды dig.', 'TTL (Time to Live) in DNS: how long 300, 3600 and 86400 are, which value to set and when everyone sees a new record. Calculator and dig commands.', '/s/glossary-ttl'),
    'ssl-errors': (errors, 'Ошибки SSL, HTTP, DNS и браузера: справочник и как исправить', 'SSL, HTTP, DNS & Browser Errors: Reference and How to Fix', 'Справочник ошибок Chrome, Firefox, SSL/TLS, HTTP и DNS: NET::ERR_CERT_*, ERR_SSL_*, SSL_ERROR_*, SEC_ERROR_* и curl. Причины и исправление.', 'Browser, SSL/TLS, HTTP, DNS and proxy errors: NET::ERR_CERT_*, ERR_SSL_*, SSL_ERROR_*, curl, nginx, Envoy and Cloudflare. Root causes and fixes.', '/ssl-errors'),
    'ssl-error': (error, 'NET::ERR_CERT_AUTHORITY_INVALID: как исправить ошибку', 'NET::ERR_CERT_AUTHORITY_INVALID: How to Fix (Chrome)', 'Браузер показывает NET::ERR_CERT_AUTHORITY_INVALID? Что это значит, можно ли обойти и как исправить: полная цепочка для nginx, Apache и HAProxy.', 'NET::ERR_CERT_AUTHORITY_INVALID means no path to a trusted root: a missing intermediate, a self-signed certificate or HTTPS scanning. How to fix each.', '/s/ssl-error-err-cert-authority-invalid'),
}
P.FILES.update(FILES)
UP = {'article': 'articles', 'cookbook-recipe': 'cookbook', 'glossary-term': 'glossary', 'ssl-error': 'ssl-errors'}


def ld(key, title, desc, path):
    n = {'articles': _('Блог', 'Blog'), 'cookbook': _('Рецепты', 'Cookbook'), 'glossary': _('Глоссарий', 'Glossary'), 'ssl-errors': _('Ошибки', 'Errors'), 'article': _('Chrome и P-256', 'Chrome and P-256'), 'cookbook-recipe': _('Срок SSL-сертификата', 'SSL certificate expiry'), 'glossary-term': 'TTL', 'ssl-error': 'ERR_CERT_AUTHORITY_INVALID'}
    base = build.T['en' if en() else 'ru']['base']
    way = [(_('Главная', 'Home'), base + '/')] + ([(n[UP[key]], base + '/' + UP[key])] if key in UP else []) + [(n[key], base + path)]
    out = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': a, 'item': u} for k, (a, u) in enumerate(way)]}]
    lang, url, img = 'en' if en() else 'ru', base + path, SITE + '/assets/images/'
    org = {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Enterno.io', 'url': SITE}
    who = {'@type': 'Person', '@id': SITE + '/about#author', 'name': _('Игорь Веренцов', 'Igor Verentsov'), 'url': SITE + '/about'}
    art = lambda typ, made, seen, pic, **x: out.append({'@context': 'https://schema.org', '@type': typ, '@id': url + '#article', 'headline': title, 'description': desc, 'url': url, 'inLanguage': lang, 'author': who, 'publisher': org, 'datePublished': made, 'dateModified': seen, 'mainEntityOfPage': url, 'image': img + pic, **x})
    if key == 'article':
        art('TechArticle', '2026-12-16', '2026-12-28', 'articles/chrome-p256-ca-transition/lead.webp', articleSection='SSL/TLS')
    if key == 'cookbook-recipe':
        art('TechArticle', '2026-04-28', '2026-12-28', 'og-default.png', author=org, articleSection='Monitoring', about='python, ssl, tls', proficiencyLevel='Intermediate')
    if key == 'glossary-term':
        art('Article', '2026-04-17', '2026-12-28', 'seo/glossary-ttl.webp', articleSection='Glossary')
        out.append({'@context': 'https://schema.org', '@type': 'DefinedTerm', '@id': url + '#term', 'name': 'TTL', 'alternateName': 'Time to Live', 'description': desc, 'url': url, 'inLanguage': lang, 'inDefinedTermSet': {'@type': 'DefinedTermSet', 'name': _('Глоссарий Enterno.io', 'Enterno.io Glossary'), 'url': base + '/glossary'}})
    if key == 'ssl-error':
        art('Article', '2026-04-17', '2026-12-28', 'seo/ssl-error-err-cert-authority-invalid.webp', articleSection='SSL & Network Errors')
    if key in KEYS:  # список каталога: те же адреса, что в видимых ссылках
        n_ = 3 if en() else 2
        rows = {'articles': [(base + '/articles/' + r['s'], r['t']) for r in kb_read.B()['cards'] if en() or 'ChatGPT' not in r['t'] + r['x']],
                'cookbook': [(base + '/cookbook/' + r[0], r[n_]) for r in D.COOK], 'glossary': [(base + '/s/glossary-' + r[0], r[n_]) for r in D.GLOSS],
                'ssl-errors': [(base + '/s/ssl-error-err-cert-authority-invalid' if r[0] == 'err-cert-authority-invalid' else er_url(r), r[3]) for r in D.ERR if not er_only(r)]}[key]
        out.append({'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': url + '#collection', 'name': title, 'description': desc, 'url': url, 'inLanguage': lang, 'publisher': org, 'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(rows), 'itemListElement': [{'@type': 'ListItem', 'position': p + 1, 'url': u, 'name': t} for p, (u, t) in enumerate(rows)]}})
    return ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in out)


import sys  # noqa: E402
sys.modules.setdefault('pack14', sys.modules[__name__])
import kb_read  # noqa: E402
import kb_ref  # noqa: E402

for _k, _m in (('articles', kb_read), ('article', kb_read), ('cookbook', kb_ref), ('cookbook-recipe', kb_ref), ('glossary', kb_ref), ('glossary-term', kb_ref), ('ssl-errors', kb_ref), ('ssl-error', kb_ref)):
    FILES[_k] = (getattr(_m, {'cookbook-recipe': 'recipe', 'glossary-term': 'term', 'ssl-errors': 'errors', 'ssl-error': 'error'}.get(_k, _k)),) + FILES[_k][1:]
P.FILES.update(FILES)

if __name__ == '__main__':
    for lang in ('ru', 'en'):
        for key in FILES:
            f = key + ('' if lang == 'ru' else '-en') + '.html'
            out = P.page(key, lang, FILES, 'pack14', ld)
            out = out.replace('<link rel="stylesheet" href="pack14.css">', ''.join(f'<link rel="stylesheet" href="{c}.css">\n' for c in ('pack11', 'pack12', 'pack14', 'kb')).rstrip(), 1)
            out = out.replace('<script src="pack14.js">', '<script src="pack11-core.js"></script>\n<script type="application/json" id="p11d">{}</script>\n<script src="pack11.js"></script>\n<script src="pack14-core.js"></script>\n<script src="pack14.js"></script>\n<script src="kb.js">', 1)
            if key in UP:
                out = out.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1)
            out = out.replace('</head>', '<noscript><link rel="stylesheet" href="nojs.css"></noscript>\n</head>', 1)
            for k in KEYS:  # меню и подвал ведут в разделы концепта
                out = re.sub(r'href="(?:https://enterno\.io)?(?:/en)?/' + k + '"', f'href="{k}{"-en" if lang == "en" else ""}.html"', out)
            (build.D / f).write_text(out, encoding='utf-8')
            print('ok', f)
