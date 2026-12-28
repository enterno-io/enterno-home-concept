"""Раздел блога и подробная статья. Плашка, крошки, первый экран, секции и финал общие для концепта (pack10), данные ленты в data/blog.json."""
import re
from html import escape as e
from urllib.parse import quote

import build
from pack10 import _, btn, hero, ic, sec
from pack11 import bar, code


def K():
    import pack14
    return pack14


def cpt():
    """Плашка концепта как на других страницах, без переключателя посетителя: вид от тарифа не зависит."""
    return f'<div class="cpt" role="note"><details><summary><span>{_("Концепт страницы", "Page concept")}</span><b>{_("Что это", "What is this")}</b>{ic("chevron-down", "ico ico--sm chev")}</summary><p>{_("Так страница будет выглядеть на enterno.io. Тексты, даты и числа взяты из опубликованных статей и сверены 28.12.2026.", "This is how the page will look on enterno.io. Texts, dates and figures come from published articles and were checked on December 28, 2026.")}</p></details></div>'


def _ns():
    return f'<noscript><p>{_("Здесь нужен JavaScript. Без него проверьте цепочку скриптом из статьи.", "This part needs JavaScript. Without it, check the chain with the script in the article.")}</p></noscript>'


def nb(h):
    """P-256 не рвется на переносе: запрет переноса в стилях, сам дефис обычный, чтобы слово находилось поиском."""
    return ''.join(x if i % 2 else re.sub(r'\bP-(256|384)\b', r'<span class="kb-nw">P-\1</span>', x) for i, x in enumerate(re.split(r'(<pre.*?</pre>|<code.*?</code>|<[^>]+>)', h, flags=re.S)))


def B():
    import json
    return json.loads((build.D / 'data' / 'blog.json').read_text(encoding='utf-8'))['en' if K().en() else 'ru']


def about():
    """Автор со ссылкой на страницу о нем: так же, как в статьях на сайте."""
    return f'<a href="{K().site("/about")}#author" rel="author">{_("Игорь Веренцов", "Igor Verentsov")}</a>'


def qa_list(qa):
    return '<div class="kb-faq">' + ''.join(f'<details class="faq__i"><summary>{q}{ic("chevron-down", "ico ico--sm chev")}</summary><p>{a}</p></details>' for q, a in qa) + '</div>'


def faq_ld(qa):
    """Вопросы для поиска: ровно те, что видны на странице."""
    import json
    from html import unescape
    t = lambda x: unescape(re.sub('<[^>]+>', '', x))
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': t(q), 'acceptedAnswer': {'@type': 'Answer', 'text': t(a)}} for q, a in qa]}, ensure_ascii=False).replace('</', '<\\/') + '</script>'


LEAD = 'chrome-p256-ca-transition'


def mins(n):
    return f'{n}\u00a0min read' if K().en() else f'{n}\u00a0мин'


def info(r):
    """Рубрика, дата и время чтения: одинаково в ленте, главной записи и похожих статьях."""
    m = f'<span>{mins(r["m"])}</span>' if r.get('m') else ''
    return f'<p class="kb-meta"><b>{e(r["c"])}</b><time datetime="{r["d"]}">{K().day(r["d"])}</time>{m}</p>'


def card(r, h='h3', li=''):
    k = K()
    x = f'<p>{e(r["x"])}</p>' if r.get('x') else ''
    return f'<li{li}><a href="{k.art_url(r["s"])}">{k.cover(r["s"])}{info(r)}<{h}>{nb(e(r["t"]))}</{h}>{x}</a></li>'


def articles():
    """Раздел блога: поиск, рубрики, главная запись, лента карточек по страницам."""
    k = K()
    R = [r for r in B()['cards'] if k.en() or 'ChatGPT' not in r['t'] + r['x']]
    ld = next(r for r in R if r['s'] == LEAD)
    have = {r['c'] for r in R}
    f, gs = k.finder(_('Поиск по статьям', 'Search articles'), _('Например, 502 или сертификат', 'For example, 502 or certificate'), [(t, t) for t in dict.fromkeys([t for t, n in k.raw()['tags']] + [r['c'] for r in R]) if t in have], _('Все', 'All'))
    # без скрипта поиск и рубрики не работают, их показывает pack14.js
    f, gs = f.replace('<form ', '<form hidden ', 1), gs.replace('<div ', '<div hidden ', 1)
    top = hero(_('Блог Enterno.io: статьи и руководства', 'Enterno.io blog: articles and guides'), _('Пишем о доступности, безопасности и скорости сайтов: разборы ошибок, инструкции с командами и собственные исследования.', 'We write about website uptime, security and speed: error breakdowns, how-tos with commands and our own research.'), '', f, [(_('Блог', 'Blog'), None)]).replace('p10h"', 'p10h kb-top"', 1)
    lead = f'<a class="frame kb-lead" id="lead" href="{k.art_url(LEAD)}">{k.cover(LEAD, True)}<div>{info(ld)}<h3>{nb(e(ld["t"]))}</h3><p>{nb(e(ld["x"]))}</p><span class="kb-go">{_("Читать статью", "Read the article")}</span></div></a>'
    q = lambda r: e((r['t'] + ' ' + r['s'].replace('-', ' ') + ' ' + r['c'] + ' ' + r['x']).lower())
    li = ''.join(card(r, li=f' data-g="{e(r["c"])}" data-q="{q(r)}"' + (' data-lead hidden' if r is ld else '')) for r in R)
    n = _("457", "461")
    arch = f'<p class="kb-arch">{_(f"Здесь {len(R)} недавние статьи. Всего в блоге {n}, остальные", f"{len(R)} recent articles are here. The blog has {n}, the rest are")} <a id="a14" href="{k.site("/articles?page=2")}" data-u="{k.site("/articles?tag=")}">{_("в архиве", "in the archive")}</a>.</p>'
    # без скрипта и для поиска: страницы архива и рубрики на сайте обычными ссылками
    old = ''.join(f'<a href="{k.site(f"/articles?page={p}")}">{p}</a>' for p in (2, 3, 4, 5, 47 if k.en() else 46))
    arch += f'<p class="kb-arch">{_("Рубрики архива:", "Archive topics:")} ' + ', '.join(f'<a href="{k.site("/articles?tag=")}{quote(t, safe="")}">{e(t)}</a>' for t, c in k.raw()['tags']) + '</p>'
    do = [('alert-triangle', _('Разобрать ошибку', 'Decode an error'), _('Вставьте текст из браузера или журнала', 'Paste the text from a browser or log'), '/ssl-errors'), ('lock', _('Проверить сертификат', 'Check a certificate'), _('Срок, издатель и цепочка', 'Expiry, issuer and chain'), '/ssl'), ('mail', _('Письма попадают в спам', 'Emails land in spam'), 'SPF, DKIM, DMARC', '/email-check'), ('bar-chart-2', _('Просели позиции', 'Rankings dropped'), _('Технический аудит SEO', 'Technical SEO audit'), '/seo-audit'), ('clock', _('Переезд на новый сервер', 'Moving to a new server'), _('Расчет TTL без простоя', 'TTL planning without downtime'), '/ttl-calc')]
    task = sec('task', _('Проверить свой сайт', 'Check your own site'), '', '<ul class="kb-do">' + ''.join(f'<li><a href="{k.L(u)}">{ic(i, "ico")}<b>{t}</b><span>{x}</span></a></li>' for i, t, x, u in do) + '</ul>')
    feed = sec('all', _('Все статьи', 'All articles'), '', gs + k.count() + lead + f'<ul class="p14c kb-feed" id="l14" data-page="9">{li}</ul>' + k.nothing(_('Попробуйте одно слово или другую рубрику.', 'Try a single word or another topic.')) + f'<nav class="kb-pg" id="p14p" aria-label="{_("Страницы", "Pages")}">{old}</nav>' + arch)
    # канал в Telegram на русском, поэтому в английской версии только RSS
    rss = btn('RSS' if not k.en() else 'Open the RSS feed', k.site('/rss.xml'), 'ghost' if not k.en() else 'primary')
    go = rss if k.en() else btn('Открыть канал', 'https://t.me/enterno_io') + rss
    sub = f'<section class="sec" aria-labelledby="sub-h"><div class="frame kb-sub"><div><h2 id="sub-h">{_("Новые статьи в Telegram", "Follow new articles")}</h2><p>{_("Присылаем анонс, когда выходит статья. Можно читать и через RSS.", "Add the feed to your reader and new articles will show up there.")}</p></div><div class="ctas">{go}</div></div></section>'
    return cpt() + top + feed + task + sub + k.end()


OURS = (
    '<p>Инструмент <a href="https://enterno.io/ssl">проверки SSL</a> показывает ключ сертификата сайта, издателя и звенья присланной цепочки. Ключи удостоверяющих центров он не показывает. Мы проверили это 16.12.2026 на cloudflare.com.</p><ul><li><b>Сертификат сайта:</b> тип ключа, длина в битах и алгоритм подписи. Кривая не выводится, только «EC 256».</li><li><b>Звенья цепочки:</b> имя, издатель и даты. Поэтому WE1 на P-256 и GTS Root R4 на P-384 выглядят одинаково.</li><li><b>Доверие браузеров:</b> учитываются срок, имя, самоподпись и недостающий промежуточный сертификат, но не ключи УЦ. После 15 марта у Chrome может остаться галочка для цепочки, которую он отклонит.</li></ul><p>Для ключей УЦ используйте скрипт выше, а Enterno для срока действия, имени и издателя сертификата. Как настроить такие проверки, описано в статье <a href="https://enterno.io/articles/ssl-certificate-monitoring">про мониторинг SSL-сертификатов</a>.</p>',
    '<p>The <a href="https://enterno.io/en/ssl">SSL checker</a> reports the site certificate key, the issuer and the names in the chain you serve. It does not show the keys of the certificate authorities. We confirmed this on cloudflare.com on December 16, 2026.</p><ul><li><b>Site certificate:</b> key type, size in bits and signature algorithm. No curve name, just "EC 256".</li><li><b>Chain entries:</b> name, issuer and dates. So WE1 on P-256 and GTS Root R4 on P-384 look the same.</li><li><b>Browser trust:</b> expiry, name match, self-signing and missing intermediates count, but CA keys do not. After March 15 it can still show Chrome as trusting a chain Chrome rejects.</li></ul><p>Use the script above for CA keys, and Enterno.io for the expiry, hostname and issuer of the certificate. More in the article on <a href="https://enterno.io/en/articles/check-ssl-certificate">how to check an SSL certificate</a>.</p>')
HOW = (
    '<p>Первоисточники прочитаны 16.12.2026: объявление Chrome Root Program, пост Google с уточнением от 11.12.2026, политика Chrome Root Program 1.8, список Chrome Root Store версии 45, заявления Microsoft, Apple и Mozilla, страница программы корней Яндекс Браузера и пост Cloudflare.</p><p>Цепочки сняты в тот же день с 06:25 до 06:52 UTC командой <code>openssl s_client</code> из OpenSSL 3.5.10. Вывод в статье настоящий, сокращения помечены <code># …</code>. Поведение Chrome после 15 марта мы не наблюдали: оно описано по объявлению.</p>',
    '<p>We read the primary sources on December 16, 2026: the Chrome Root Program announcement, the Google post with its December 11 clarification, Chrome Root Program Policy 1.8, the Chrome Root Store list version 45, statements by Microsoft, Apple and Mozilla, the Yandex Browser root program page and the Cloudflare post.</p><p>The chains were captured the same day between 06:25 and 06:52 UTC with <code>openssl s_client</code> from OpenSSL 3.5.10. The output is real, and cuts are marked <code># …</code>. We have not observed Chrome after March 15: its behaviour is described from the announcement.</p>')


def article():
    k = K()
    toc, body = k.art_body()
    toc, body = [(a, nb(t)) for a, t in toc], nb(body)
    cut = body.rindex('<h2 id=')
    body, src = body[:cut], body[cut:]
    keys = lambda n, lab, cur, small: f'<fieldset class="kb-key" data-key="{n}"><legend>{lab}</legend><div>' + ''.join(f'<label><input type="radio" name="k{n}" value="{x}"{" checked" if x == cur else ""}><span>{nb(x)}</span></label>' for x in ('P-256', 'P-384', 'RSA')) + f'</div><small>{small}</small></fieldset>'
    fig = f'''<figure class="frame kb-lab" id="lab">{bar("lab-t", _("Откроет ли Chrome сайт", "Will Chrome open the site"))}<div class="kb-lab__c">{keys(0, _("Сертификат сайта", "Site certificate"), "P-256", _("ключ вашего сервера", "the key on your server"))}{keys(1, _("Промежуточный центр", "Intermediate authority"), "P-256", _("подписал сертификат сайта", "signed the site certificate"))}{keys(2, _("Корневой центр", "Root authority"), "P-384", _("лежит в списке Chrome", "sits in the Chrome list"))}</div>
      <div class="kb-win" aria-live="polite"><div class="kb-win__b"><i></i><i></i><i></i><span>example.com</span></div><div class="kb-win__p"><b id="lab-h">{_("Сайт открывается", "The site opens")}</b><p id="lab-p">{_("Пока открывается. С 15 марта эта цепочка не пройдет.", "It opens for now. From March 15 this chain fails.")}</p></div></div>
      <div class="kb-date"><label for="lab-d">{_("Дата", "Date")}</label><output id="lab-o" for="lab-d" aria-live="off">{k.day("2027-01-20")}</output><input type="range" id="lab-d" min="0" max="120" value="23"><span class="kb-date__m">{k.day("2027-03-15")}</span></div>
      {_ns()}<figcaption>{_("Поменяйте ключи и сдвиньте дату за 15 марта. По этому правилу ключ самого сайта на ответ не влияет.", "Change the keys and move the date past March 15. Under this rule the key of the site itself does not change the answer.")}</figcaption></figure>'''
    cmd = 'openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null'
    chk = f'''<section class="frame kb-chk" id="chk" aria-labelledby="chk-h"><h2 id="chk-h">{_("Проверьте свой сайт", "Check your own site")}</h2><p>{_("Замените example.com на свой сайт, выполните команду и вставьте весь ответ. Он не уходит из браузера.", "Replace example.com with your site, run the command and paste the whole output. It stays in your browser.")}</p>{_ns()}
      <form class="p11f p14z" id="px" novalidate>{code("px-c", cmd, _("Терминал", "Terminal"))}<p class="pk__r"><label for="px-t">{_("Ответ команды", "Command output")}</label><textarea class="pk__in p14ta" id="px-t" spellcheck="false" autocomplete="off" aria-describedby="px-v">{e(k.SNAP)}</textarea></p><div class="ctas"><button class="btn btn--primary" type="submit">{_("Проверить цепочку", "Check the chain")}</button><button class="btn btn--ghost" type="button" id="px-x">{_("Очистить", "Clear")}</button></div></form>
      <div class="p14s"><p class="kb-chk__g" id="px-g">{_("пример: cloudflare.com, 16.12.2026", "sample: cloudflare.com, Dec 16, 2026")}</p><div id="px-v" aria-live="polite"></div><ol class="p14ch" id="px-l"></ol></div></section>'''
    d = B()
    me = next(r for r in d['cards'] if r['s'] == LEAD)
    # схема и рисунок к разделу про два ключа, проверка сразу после разбора ключей
    H = [m.start() for m in re.finditer('<h2 id=', body)]
    pic = f'<figure class="kb-fig"><img src="img14/p256-keys.webp" alt="{e(d["alt"][1])}" width="1280" height="720" loading="lazy" decoding="async"><figcaption>{nb(e(d["cap"][1]))}</figcaption></figure>'
    body = body[:H[1]] + pic + body[H[1]:H[2]] + fig + body[H[2]:H[4]] + chk + body[H[4]:]
    ours = f'<h2 id="enterno">{_("Что покажет проверка Enterno.io, а что нет", "What the Enterno.io checker shows and what it misses")}</h2>{nb(OURS[k.en()])}'
    how = f'<h2 id="how">{_("Как сделан материал", "How we made this")}</h2>{nb(HOW[k.en()])}'
    qa = f'<h2 id="faq">{_("Частые вопросы", "Common questions")}</h2>' + qa_list([(nb(q), nb(a)) for q, a in d['faq']])
    T = toc[:4] + [('chk', _('Проверьте свой сайт', 'Check your own site'))] + toc[4:-1] + [('enterno', _('Что покажет Enterno.io', 'What Enterno.io shows')), ('how', _('Как сделан материал', 'How we made this')), ('faq', _('Частые вопросы', 'Common questions')), toc[-1]]
    nav = f'<nav class="kb-toc p14toc" aria-label="{_("Содержание", "Contents")}"><details open><summary>{_("Содержание", "Contents")}{ic("chevron-down", "ico ico--sm chev")}</summary><ol>' + ''.join(f'<li><a href="#{a}">{t}</a></li>' for a, t in T) + '</ol></details></nav>'
    url = k.site('/articles/' + LEAD)
    tldr = f'<div class="kb-tldr"><b>{_("Коротко", "In brief")}</b><p>{nb(d["tldr"])}</p></div>'
    share = f'<div class="kb-end"><p>{_("Рубрика:", "Topic:")} <a href="{_("articles.html", "articles-en.html")}?tag=SSL%2FTLS">SSL/TLS</a></p><div><a class="btn btn--ghost btn--sm" href="https://t.me/share/url?url={url}">{_("Отправить в Telegram", "Share on Telegram")}</a><button type="button" class="btn btn--ghost btn--sm" id="cpl" data-u="{url}" data-ok="{_("Ссылка скопирована", "Link copied")}" data-no="{_("Не получилось, скопируйте адрес страницы", "Failed, copy the page address")}">{ic("copy")}<span aria-live="polite">{_("Скопировать ссылку", "Copy link")}</span></button></div></div>'
    rel = sec('next', _('Похожие статьи', 'Related articles'), '', '<ul class="p14c kb-rel">' + ''.join(card(r) for r in d['rel'][:3]) + '</ul>')
    by = f'<p class="kb-by">{about()}<time datetime="{me["d"]}">{k.day(me["d"])}</time><span>{mins(me["m"])}{_(" чтения", "")}</span></p>'
    cov = f'<img class="kb-cov" src="img14/p256-lead.webp" alt="{e(d["alt"][0])}" width="1280" height="720" fetchpriority="high" decoding="async">'
    top = hero(nb(e(me['t'])), _('Сайт может перестать открываться, даже если вы ничего не меняли. Разбираем новое правило, проверяем цепочку сертификатов и меняем ее, если нужно.', 'A site can stop opening even if you changed nothing. We explain the new rule, check the certificate chain and replace it where needed.'), by, cov, [(_('Блог', 'Blog'), k.L('/articles')), ('SSL/TLS', _('articles.html', 'articles-en.html') + '?tag=SSL%2FTLS'), (nb(_('Chrome и P-256', 'Chrome and P-256')), None)])
    return cpt() + top + f'<div class="kb-body">{nav}<article class="p14x kb-text">{tldr}<p>{nb(d["intro"])}</p>{body}{ours}{how}{qa}{src}{share}</article></div>' + rel + faq_ld(d['faq']) + k.end(_('Узнайте об ошибке сертификата раньше посетителей', 'Learn about a certificate error before your visitors do'))
