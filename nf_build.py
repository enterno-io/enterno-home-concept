#!/usr/bin/env python3
"""Концепт страницы 404 enterno.io: 404.html (RU) и 404-en.html (EN).

Шапка и подвал те же, что у главной (build.shell). GitHub Pages отдает 404.html
на любой несуществующий адрес проекта, поэтому все относительные ссылки на файлы
переписываются от корня ROOT, иначе на адресе /enterno-home-concept/a/b не найдутся стили.
Подсказки похожих адресов считает nf.js в браузере по каталогу инструментов (tools-data.js),
как smart-404.php продукта считает их на сервере.
"""
import re
from html import escape as e

import build

ROOT = '/enterno-home-concept/'
DEMO = '/ssl-chek'
POPULAR = ['/health', '/ssl', '/speed', '/dns', '/broken-links']

T = {
    'ru': dict(
        file='404.html', other='404-en.html', title='Страница не найдена (404), enterno.io',
        proto='Концепт страницы 404 enterno.io', proto_r='Похожие страницы подбираются в браузере по каталогу инструментов.',
        demo_a='Открыть несуществующий адрес',
        h1='Такой страницы нет',
        lead='Возможно, адрес изменился или в ссылке опечатка. Выберите нужную страницу ниже или найдите ее через поиск.',
        q_l='Поиск по enterno.io', q_ph='Например, проверка SSL', q_btn='Найти',
        home='На главную', all='Все инструменты',
        res_h='Ответ сервера', demo='пример', st_t='Страница не найдена',
        site_k='Сайт', site_v='Работает, остальные разделы открываются',
        do_k='Что делать', do_v='Проверьте адрес или выберите страницу ниже',
        more='Проверить ответ любого адреса',
        sug_h='Популярные проверки', sug_p='Чаще всего открывают эти инструменты.',
        own_h='Битые ссылки бывают и на вашем сайте',
        own_p='Проверка найдет ссылки, которые ведут на несуществующие страницы. А мониторинг сообщит в Telegram, если важная страница начнет отвечать ошибкой.',
        own_a='Найти битые ссылки', own_b='Настроить мониторинг',
    ),
    'en': dict(
        file='404-en.html', other='404.html', title='Page not found (404), enterno.io',
        proto='Concept of the enterno.io 404 page', proto_r='Similar pages are matched in the browser against the tool catalog.',
        demo_a='Open a missing address',
        h1='This page doesn’t exist',
        lead='The address may have changed, or the link has a typo. Pick a page below or use search.',
        q_l='Search enterno.io', q_ph='For example, SSL check', q_btn='Search',
        home='Back to home', all='All tools',
        res_h='Server response', demo='example', st_t='Page not found',
        site_k='Website', site_v='Up, other pages open normally',
        do_k='What to do', do_v='Check the address or pick a page below',
        more='Check the response of any URL',
        sug_h='Popular checks', sug_p='The tools people open most.',
        own_h='Your site may have broken links too',
        own_p='The check finds links that lead to missing pages. Monitoring alerts you in Telegram when an important page starts returning errors.',
        own_a='Find broken links', own_b='Set up monitoring',
    ),
}


def tools(lang):
    seen, out = set(), []
    for g in build.TOOLS[lang]['groups']:
        for it in g['items']:
            if it['h'] not in seen:
                seen.add(it['h'])
                out.append(it)
    return out


def card(base, it):
    return (f'<li><a class="cap spot" href="{e(base + it["h"])}"><span class="cap__ic">{build.ico(it["i"], "ico ico--sm")}</span>'
            f'<span class="cap__h">{e(it["t"])}</span><span class="cap__p">{e(it["d"])}</span></a></li>')


def main_html(lang):
    t, H = T[lang], build.T[lang]
    base = H['base']
    by_h = {it['h']: it for it in tools(lang)}
    pop = ''.join(card(base, by_h[h]) for h in POPULAR)
    return f'''<main id="main" class="hm nf" tabindex="-1" data-base="{e(base)}" data-root="{ROOT}" data-demo="{DEMO}">
  <div class="proto" role="note"><span class="proto__l">{e(t['proto'])}</span><span>{e(t['proto_r'])} <a href="{ROOT}ssl-chek">{e(t['demo_a'])}</a></span></div>

  <section class="hero nf__hero" aria-labelledby="h1">
    <div class="hero__txt">
      <h1 id="h1">{e(t['h1'])}</h1>
      <p class="lead">{e(t['lead'])}</p>
      <form class="chk nf__q" action="{e(base)}/search" method="get" role="search">
        <label class="chk__l" for="nf-q">{e(t['q_l'])}</label>
        <div class="chk__row">
          <div class="chk__f">{build.ico('search', 'ico chk__ic')}<input class="chk__in" id="nf-q" name="q" type="search" placeholder="{e(t['q_ph'])}" autocomplete="off" enterkeyhint="search"></div>
          <button class="btn btn--primary btn--lg" type="submit">{e(t['q_btn'])}</button>
        </div>
      </form>
      <div class="nf__acts">
        <a class="btn btn--ghost" href="{e(base)}/">{build.ico('home', 'ico ico--sm')}{e(t['home'])}</a>
        <a class="btn btn--ghost" href="{e(base)}/tools">{build.ico('list', 'ico ico--sm')}{e(t['all'])}</a>
      </div>
    </div>

    <aside class="frame nf__res" aria-labelledby="nf-res-h">
      <div class="frame__bar"><h2 id="nf-res-h" class="nf__res-h">{build.ico('globe', 'ico ico--sm')}{e(t['res_h'])}</h2><span class="tag">GET</span></div>
      <p class="nf__url"><span class="url"><span class="nf__host">enterno.io</span><span id="nf-path">{e(DEMO)}</span></span><span class="tag nf__demo" id="nf-demo">{e(t['demo'])}</span></p>
      <p class="nf__st"><span class="nf__num">404</span><span class="nf__txt"><span class="nf__nf">Not Found</span><span>{e(t['st_t'])}</span></span></p>
      <dl class="nf__dl">
        <div><dt>{e(t['site_k'])}</dt><dd><span class="dot dot--up" aria-hidden="true"></span>{e(t['site_v'])}</dd></div>
        <div><dt>{e(t['do_k'])}</dt><dd>{e(t['do_v'])}</dd></div>
      </dl>
      <a class="nf__more" href="{e(base)}/">{e(t['more'])}{build.ico('arrow-right', 'ico ico--sm')}</a>
    </aside>
  </section>

  <section class="sec" aria-labelledby="nf-sug-h">
    <div class="sec__head"><h2 id="nf-sug-h">{e(t['sug_h'])}</h2><p class="sec__p" id="nf-sug-p">{e(t['sug_p'])}</p></div>
    <ul class="caps nf__caps" id="nf-sug">{pop}</ul>
  </section>

  <section class="sec" aria-labelledby="nf-own-h">
    <div class="nf__own spot">
      <div><h2 id="nf-own-h">{e(t['own_h'])}</h2><p class="sec__p">{e(t['own_p'])}</p></div>
      <div class="nf__own-a">
        <a class="btn btn--primary btn--lg" href="{e(base)}/broken-links">{build.ico('link-2-off', 'ico ico--sm')}{e(t['own_a'])}</a>
        <a class="btn btn--ghost btn--lg" href="{e(base)}/monitoring">{build.ico('monitor-check', 'ico ico--sm')}{e(t['own_b'])}</a>
      </div>
    </div>
  </section>
</main>'''


def page(lang):
    t = T[lang]
    have = set(build.SPRITE) | set(build.EXTRA)
    build.ICONS = list(dict.fromkeys(build.ICONS + ['home', 'list', 'link-2-off', 'monitor-check', 'globe', 'search']
                                     + [it['i'] for it in tools(lang) if it['i'] in have]))
    build.T[lang] = dict(build.T[lang], title=t['title'])
    out = build.shell(lang, main_html(lang))
    out = out.replace('<link rel="stylesheet" href="home.css">', '<link rel="stylesheet" href="home.css">\n<link rel="stylesheet" href="nf.css">')
    out = out.replace('<script src="home.js"></script>', '<script src="nf.js"></script>')
    # переключатель языка ведет на 404 другого языка
    out = out.replace('href="index.html"', 'href="404.html"').replace('href="en.html"', 'href="404-en.html"')
    # от корня: 404.html открывается на любом вложенном адресе
    out = re.sub(r'((?:href|src)=")(?!https?:|#|/|mailto:|data:|tel:)', r'\1' + ROOT, out)
    assert 'ё' not in out and 'Ё' not in out
    assert lang != 'ru' or 'ChatGPT' not in out
    assert 'home.js' not in out and 'noindex' in out
    return out


if __name__ == '__main__':
    for lang in T:
        (build.D / T[lang]['file']).write_text(page(lang), encoding='utf-8')
        print('ok', T[lang]['file'])
