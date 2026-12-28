"""Каталог статей и статья. Плашка, крошки, первый экран, секции и финал общие для концепта (pack10), свои только рисунки, схема и чтение."""
import re
from html import escape as e

import build
from pack10 import _, btn, hero, ic, sec
from pack11 import bar, code


def K():
    import pack14
    return pack14


def cpt():
    """Плашка концепта как на других страницах, без переключателя посетителя: вид от тарифа не зависит."""
    return f'<div class="cpt" role="note"><details><summary><span>{_("Концепт страницы", "Page concept")}</span><b>{_("Что это", "What is this")}</b>{ic("chevron-down", "ico ico--sm chev")}</summary><p>{_("Так страница будет выглядеть на enterno.io. Тексты, даты и числа взяты из опубликованных статей и сверены 27.12.2026.", "This is how the page will look on enterno.io. Texts, dates and figures come from published articles and were checked on December 27, 2026.")}</p></details></div>'


def rows(R):
    """Список статей: та же строка, что в остальных каталогах."""
    k = K()
    return ''.join(f'<li data-g="{e(r["c"])}" data-q="{e((r["t"] + " " + r["s"].replace("-", " ") + " " + r["c"] + " " + r["x"]).lower())}"><a href="{k.art_url(r["s"])}"><b>{e(r["t"])}</b><span>{e(r["c"])}</span><time datetime="{r["d"]}">{k.day(r["d"])}</time></a></li>' for r in R)


def dots(n, cols, cls):
    """n точек одним контуром на каждый цвет; cls(i) возвращает класс точки."""
    g = {}
    for i in range(n):
        g.setdefault(cls(i), []).append(f'M{i % cols * 10 + 5} {i // cols * 10 + 5}h0')
    r = ''.join(f'<path d="{"".join(v)}"{f" class={chr(34)}{c}{chr(34)}" if c else ""}/>' for c, v in g.items())
    return f'<svg class="kb-dots" viewBox="0 0 {cols * 10} {-(-n // cols) * 10}" aria-hidden="true" focusable="false">{r}</svg>'


def _ns():
    return f'<noscript><p>{_("Здесь нужен JavaScript. Без него проверьте цепочку скриптом из статьи.", "This part needs JavaScript. Without it, check the chain with the script in the article.")}</p></noscript>'


def nb(h):
    """P-256 не рвется на переносе: неразрывный дефис в тексте, но не в коде и не в тегах."""
    return ''.join(x if i % 2 else re.sub(r'\bP-(256|384)\b', 'P\u2011\\1', x) for i, x in enumerate(re.split(r'(<pre.*?</pre>|<code.*?</code>|<[^>]+>)', h, flags=re.S)))


STUDIES = ('llms-txt-adoption-study', 'ssl-expiry-near-miss-study', 'state-of-website-uptime-2026', '152fz-sites-study-2026')


def studies():
    k = K()
    fig = lambda s, cls, pic, h, p: f'<li{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><a class="frame" href="{k.art_url(s)}"><div class="kb-pic">{pic}</div><div><h3>{h}</h3><p>{p}</p></div></a></li>'
    locks = '<span class="kb-locks" aria-hidden="true">' + ''.join(f'<i{" class=%son%s" % (chr(34), chr(34)) if n == 10 else ""}>{ic("lock", "ico")}</i>' for n in range(18)) + '</span>'
    out = fig('llms-txt-adoption-study', 'kb-st--w', dots(1000, 50, lambda i: 'on' if i < 96 else 'half' if i < 134 else ''), _('Файл llms.txt есть у 96 сайтов из 1000', '96 of 1,000 sites have an llms.txt file'), _('Еще 38 отвечают обычной страницей вместо файла. Каждая точка здесь один домен из случайной выборки.', 'Another 38 return an ordinary page instead of the file. Each dot is one domain from a random sample.'))
    out += fig('ssl-expiry-near-miss-study', '', locks, _('У каждого восемнадцатого сайта до конца сертификата не больше месяца', 'One site in eighteen has a month or less left on its certificate'), _('392 из 7220 популярных сайтов на 5 ноября 2026. У 22 из них срок уже вышел.', '392 of 7,220 popular sites on November 5, 2026. For 22 of them it had already expired.'))
    # 271 день = 6504 часа, медианный простой 34 часа: одна точка из 191
    out += fig('state-of-website-uptime-2026', '', dots(191, 24, lambda i: 'bad' if i == 100 else ''), _('Типичный сайт простоял 34 часа за девять месяцев', 'A typical site was down for 34 hours in nine months'), _('Медиана по 390 сайтам в нашем мониторинге, аптайм 99,48%. Одна точка равна 34 часам.', 'Median of 390 sites in our monitoring, 99.48% uptime. Each dot is 34 hours.'))
    if not k.en():
        out += fig('152fz-sites-study-2026', '', '<span class="kb-half" aria-hidden="true"><i></i></span>', 'Каждый второй сайт ставит трекинговые cookie до согласия', '52,3% сайтов по данным 303 проверок на соответствие 152\u2011ФЗ. Там же: чего не хватает формам.')
    return f'<ul class="kb-st{" kb-st--en" if k.en() else ""}">{out}</ul>'


def articles():
    k = K()
    R, tg = k.raw()['rss'], k.raw()['tags']
    by = {r['s']: r for r in R}
    ld = by['chrome-p256-ca-transition']
    f, gs = k.finder(_('Найти статью', 'Find an article'), _('Например, 502 или вебхук', 'For example, 502 or webhook'), [(t, t) for t, n in tg], _('Все темы', 'All topics'))
    f += k.count()
    lead = f'''<a class="frame kb-lead" href="{k.art_url(ld["s"])}">{k.cover(ld["s"], True)}<h2>{_("Chrome перестанет открывать часть сайтов 15 марта. Проверьте свой", "Chrome will stop opening some sites on March 15. Check yours")}</h2><p>{_("Причина в ключе удостоверяющего центра. Вставьте вывод одной команды и получите ответ.", "The cause is a certificate authority key. Paste the output of one command and get the answer.")}</p><time datetime="{ld["d"]}">{k.day(ld["d"])}</time></a>'''
    top = hero(_('Статьи о том, как не терять сайт', 'Articles on keeping your site up'), _('Разборы ошибок, инструкции с командами и наши собственные замеры.', 'Error breakdowns, how-tos with commands and our own measurements.'), f, lead, [(_('Статьи', 'Articles'), None)])
    pick = [r['s'] for r in sorted(R, key=lambda r: r['d'], reverse=True) if r is not ld and r['s'] not in STUDIES and (build.D / 'img14' / f'{r["s"]}.webp').exists()][:3]
    new = '<ul class="p14c">' + ''.join(f'<li><a href="{k.art_url(s)}">{k.cover(s)}<h3>{e(by[s]["t"])}</h3><p>{e(by[s]["x"].split(". ")[0].rstrip("."))}.</p><small>{k.day(by[s]["d"])}</small></a></li>' for s in pick) + '</ul>'
    way = [('site-down-first-15-minutes', _('Первые 15 минут', 'The first 15 minutes'), _('Убедиться, что сайт лежит у всех, и назначить ответственного', 'Make sure it is down for everyone and put one person in charge')),
           ('php-fpm-502-max-children', _('Сервер отвечает 502', 'The server returns 502'), _('Проверить очередь PHP-FPM и память', 'Check the PHP-FPM queue and memory')),
           ('nginx-upstream-timed-out-110', _('nginx не дождался ответа', 'nginx timed out'), _('Понять, какой из трех таймаутов сработал', 'Find out which of the three timeouts fired')),
           ('incident-status-update-templates', _('Что написать клиентам', 'What to tell customers'), _('Готовые тексты, когда причина еще неизвестна', 'Ready texts for when the cause is still unknown')),
           ('alert-escalation-policy', _('Чтобы ночью ответил человек', 'Make sure someone answers at night'), _('Кого звать следующим и через сколько минут', 'Whom to call next and after how many minutes'))]
    path = f'<section class="sec kb-way" id="down" aria-labelledby="down-h"><div><h2 id="down-h">{_("Сайт упал", "Your site is down")}</h2><p class="sec__p">{_("Пять статей в том порядке, в котором они понадобятся.", "Five articles in the order you will need them.")}</p></div><ol>' + ''.join(f'<li><a href="{k.art_url(s)}">{t}</a><span>{p}</span></li>' for s, t, p in way) + '</ol></section>'
    more = f'<div class="ctas"><button type="button" class="btn btn--ghost" id="m14" hidden>{_("Показать остальные", "Show the rest")}</button><a class="btn btn--ghost" id="a14" href="{k.site("/articles?page=2")}" data-u="{k.site("/articles?tag=")}">{_("Весь архив", "Full archive")}</a></div>'
    sub = f'<p class="kb-sub">{_("Новые статьи приходят в", "New articles arrive by")} <a href="{k.site("/rss.xml")}">RSS</a> {_("и в", "and on")} <a href="https://t.me/enterno_io">Telegram</a>.</p>'
    arch = sec('all', _('Последние статьи', 'Recent articles'), '', gs + f'<ul class="p14l" id="l14" data-max="14">{rows(R)}</ul>' + k.nothing(_('Попробуйте одно слово или другую тему. Старые статьи есть в архиве.', 'Try a single word or another topic. Older articles are in the archive.')) + more + sub)
    return cpt() + top + sec('fresh', _('Свежее', 'Latest'), '', new) + sec('num', _('Мы проверили и посчитали', 'We checked and counted'), _('Рисунки построены на числах из наших исследований.', 'The pictures are drawn from the numbers in our studies.'), studies(), 'band') + path + arch + k.end()


def article():
    k = K()
    toc, body = k.art_body()
    toc, body = [(a, nb(t)) for a, t in toc], nb(body)
    cut = body.rindex('<h2 id=')
    body, src = body[:cut], body[cut:]
    day = k.day('2026-12-16')
    keys = lambda n, lab, cur, small: f'<fieldset class="kb-key" data-key="{n}"><legend>{lab}</legend><div>' + ''.join(f'<label><input type="radio" name="k{n}" value="{x}"{" checked" if x == cur else ""}><span>{x.replace("-", chr(0x2011))}</span></label>' for x in ('P-256', 'P-384', 'RSA')) + f'</div><small>{small}</small></fieldset>'
    fig = f'''<figure class="frame kb-lab" id="lab">{bar("lab-t", _("Откроет ли Chrome сайт", "Will Chrome open the site"))}<div class="kb-lab__c">{keys(0, _("Сертификат сайта", "Site certificate"), "P-256", _("ключ вашего сервера", "the key on your server"))}{keys(1, _("Промежуточный центр", "Intermediate authority"), "P-256", _("подписал сертификат сайта", "signed the site certificate"))}{keys(2, _("Корневой центр", "Root authority"), "P-384", _("лежит в списке Chrome", "sits in the Chrome list"))}</div>
      <div class="kb-win" aria-live="polite"><div class="kb-win__b"><i></i><i></i><i></i><span>example.com</span></div><div class="kb-win__p"><b id="lab-h">{_("Сайт открывается", "The site opens")}</b><p id="lab-p">{_("Пока открывается. С 15 марта эта цепочка не пройдет.", "It opens for now. From March 15 this chain fails.")}</p></div></div>
      <div class="kb-date"><label for="lab-d">{_("Дата", "Date")}</label><output id="lab-o" for="lab-d" aria-live="off">{k.day("2027-01-20")}</output><input type="range" id="lab-d" min="0" max="120" value="23"><span class="kb-date__m">{k.day("2027-03-15")}</span></div>
      {_ns()}<figcaption>{_("Поменяйте ключи и сдвиньте дату за 15 марта. По этому правилу ключ самого сайта на ответ не влияет.", "Change the keys and move the date past March 15. Under this rule the key of the site itself does not change the answer.")}</figcaption></figure>'''
    cmd = 'openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null'
    chk = f'''<section class="frame kb-chk" id="chk" aria-labelledby="chk-h"><h2 id="chk-h">{_("Проверьте свой сайт", "Check your own site")}</h2><p>{_("Замените example.com на свой сайт, выполните команду и вставьте весь ответ. Он не уходит из браузера.", "Replace example.com with your site, run the command and paste the whole output. It stays in your browser.")}</p>{_ns()}
      <form class="p11f p14z" id="px" novalidate>{code("px-c", cmd, _("Терминал", "Terminal"))}<p class="pk__r"><label for="px-t">{_("Ответ команды", "Command output")}</label><textarea class="pk__in p14ta" id="px-t" spellcheck="false" autocomplete="off" aria-describedby="px-v">{e(k.SNAP)}</textarea></p><div class="ctas"><button class="btn btn--primary" type="submit">{_("Проверить цепочку", "Check the chain")}</button><button class="btn btn--ghost" type="button" id="px-x">{_("Очистить", "Clear")}</button></div></form>
      <div class="p14s"><p class="kb-chk__g" id="px-g">{_("пример: cloudflare.com, 16.12.2026", "sample: cloudflare.com, Dec 16, 2026")}</p><div id="px-v" aria-live="polite"></div><ol class="p14ch" id="px-l"></ol></div></section>'''
    first = body.index('<h2 id=', 10)
    body = body[:first] + chk + body[first:]
    nav = f'<nav class="kb-toc p14toc" aria-label="{_("Содержание", "Contents")}"><details open><summary>{_("Содержание", "Contents")}{ic("chevron-down", "ico ico--sm chev")}</summary><ol>' + ''.join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc[:1] + [('chk', _('Проверьте свой сайт', 'Check your own site'))] + toc[1:-1]) + '</ol></details></nav>'
    by = {r['s']: r for r in k.raw()['rss']}
    rel = [r for r in k.raw()['rss'] if r['c'] == by['chrome-p256-ca-transition']['c'] and r['s'] != 'chrome-p256-ca-transition'][:4]
    nxt = sec('next', _('Дальше по теме', 'Read next'), '', f'<ul class="p14l">{rows(rel)}</ul>')
    src = f'<details class="p14src"><summary>{_("Источники", "Sources")}{ic("chevron-down", "ico ico--sm chev")}</summary>{src[src.index("</h2>") + 5:]}</details>'
    left = f'<p class="kb-by">{_("Игорь Веренцов", "Igor Verentsov")}, <time datetime="2026-12-16">{day}</time></p><div class="ctas"><a class="btn btn--primary btn--lg" href="#chk">{_("Проверить свой сайт", "Check your site")}</a></div>'
    top = hero(_("Chrome с 15\u00a0марта 2027 отклонит цепочки с УЦ на P\u2011256", "Chrome will reject P\u2011256 certificate authorities from March 15, 2027"), _("Сайт может сломаться, даже если вы ничего не меняли. Дело в ключе центра, который выпустил сертификат.", "A site can break even if you changed nothing. What matters is the key of the authority that issued the certificate."), left, fig, [(_("Статьи", "Articles"), k.L("/articles")), (_("Chrome и P\u2011256", "Chrome and P\u2011256"), None)])
    return cpt() + top + f'<div class="kb-body">{nav}<article class="p14x kb-text">{body}{src}</article></div>' + nxt + k.end(_('Узнайте об ошибке сертификата раньше посетителей', 'Learn about a certificate error before your visitors do'))
