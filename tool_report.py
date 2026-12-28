#!/usr/bin/env python3
"""Единый отчет по проверке: reports/<инструмент>-<язык>.html и .csv; PDF из них делает report_pdf.js.

Данные те же, что на страницах: tool_data.py, tool_deep.py, tool_seo_report.py, ssl_build.py.
Сборка: python3 tool_report.py && node report_pdf.js && python3 tool_report.py pages && node report_pdf.js
Второй проход ставит в оглавление номера страниц, найденные в готовом PDF.
"""
import csv
import json
import re
import sys
from html import escape as e

import build
import ssl_build as sb
import ssl_states as st
import tool_build as tb
import tool_deep as td
import tool_seo_report as sr
from tool_data import P

OUT = build.D / 'reports'
KEYS = ['seo-audit', 'ssl', 'health', 'security', 'dns', 'speed', 'whois', 'ping', *tb.pack2.KEYS, *tb.pack3.KEYS, *tb.pack4.KEYS, *tb.pack5.KEYS, *tb.pack6.KEYS, *tb.pack7.KEYS, *tb.pack8.KEYS, *tb.pack9.KEYS, *tb.pack16.KEYS]
T = dict(
    rep=P('Полный отчет', 'Full report'), toc=P('Содержание', 'Contents'), sum=P('Сводка', 'Summary'), first=P('С чего начать', 'Where to start'),
    plan=P('План правок', 'Fix plan'), data=P('Что показала проверка', 'What the check found'), all=P('Все проверки', 'All checks'),
    ai=P('План исправлений от ИИ', 'AI fix plan'), hist=P('История и наблюдение', 'History and monitoring'), lim=P('Границы проверки', 'Limits of the check'),
    chk=P('Проверка', 'Check'), found=P('Нашли', 'Found'), mean=P('Что это значит', 'What it means'), date=P('Дата', 'Date'), ev=P('Событие', 'Event'),
    sample=P('Образец. Все данные вымышлены.', 'Sample. All data is made up.'), n=P('Проверок', 'Checks'), iss=P('Замечаний', 'Issues'), todo=P('Правок в плане', 'Fixes in the plan'),
    imp=P('Важность', 'Severity'), fix=P('Правка', 'Fix'), gain=P('Что даст', 'Benefit'), when=P('Срок', 'When'), stat=P('Статус', 'Status'), how=P('Как сделать', 'How to do it'), ver=P('Как проверить', 'How to verify'))


def clean(x):
    """Из блока страницы убирает все, что не работает на бумаге: кнопки, поля, ссылки, метки концепта."""
    x = re.sub(r'<p class="sv__p">[^<]*</p>(?=<form)', '', x)  # подсказка к форме без формы не нужна
    for tag in ('button', 'form', 'nav', 'textarea', 'select', 'script'):
        x = re.sub(rf'<{tag}\b.*?</{tag}>', '', x, flags=re.S)
    x = re.sub(r'<p class="tag[^>]*>.*?</p>|<a class="(?:sx__more|ct__a|tw__a)".*?</a>|<input[^>]*>', '', x, flags=re.S)
    x = re.sub(r'<a\b[^>]*>', '<span>', x).replace('</a>', '</span>')
    x = re.sub(r'<label\b', '<span', x).replace('</label>', '</span>')
    x = re.sub(r'<details(?: open)?', '<details open', x)
    return re.sub(r'\s(?:id|tabindex|for|role|aria-(?:describedby|controls|live))="[^"]*"|\shidden(?=[\s>])', '', x)


def seo_deep(i, host):
    """План и проверки SEO-аудита в общем виде tool_deep."""
    by, tot = {c[0]: c for c in sr.CHECKS}, sr.score()[1]
    plan = []
    for ph, ids, h, why, code, chk in sr.PLAN:
        g = max(1, int((sr.score('', ids)[0] - sr.score()[0]) / tot * 100 + .5))
        crit = any('c' in by[k][3][:2] for k in ids)
        plan.append((ph, 'h' if crit or ph == 'now' else 'm' if ph == 'week' else 'l', h, why, code, chk, P(f'+{g} к оценке', f'+{g} to the score')))
    sev, names = tb.TOOLS['seo-audit']['sev'], ('Google', P('Яндекс', 'Yandex'))
    mean = lambda c: '; '.join(f'{tb.loc(n, i, host)}: {tb.loc(sev[c[3][k]], i, host)}' for k, n in enumerate(names))
    return td.loc(dict(plan=plan, plan_n=P('Прибавки округлены до целого, поэтому их сумма может отличаться от итога.', 'Gains are rounded to whole points, so their sum can differ from the total.'), checks=[(c[1], c[5], c[6], c[7], mean(c)) for c in sr.CHECKS], groups={k: P(*v) for k, v in sr.CATS.items()}, tables=[]), i, host)


def data(key, i, host):
    """(название, плитка, статус, подпись, числа, блоки отчета, границы, строки ИИ/истории)"""
    lang = ('ru', 'en')[i]
    if key == 'ssl':
        t, s = sb.T[lang], st.S[lang]
        tot = sum(p for _, p, _ in t['pts'])
        ch = [(n, d) for n, d, _ in t['chain']]
        body = [tb.frame(t['pts_h'], tb.bars(t['pts'])), tb.frame(t['chain_h'], tb.facts(ch)),
                tb.frame(t['facts_h'], tb.facts([(t['prot_h'], ', '.join(n for n, v in t['prot'] if v)), *t['facts']]) + f'<p class="rp__conn">{e(t["conn"])}</p>')]
        lim = [('Проверяет один адрес и порт 443. Поддомены нужно проверять отдельно.', 'Показывает ответ с нашего сервера: другой узел CDN может отдать другой сертификат.', 'Не ищет уязвимости в самом сайте и не проверяет, где хранится закрытый ключ.'), ('It checks one host on port 443. Check subdomains separately.', 'It shows the answer our server gets: another CDN node may serve a different certificate.', 'It does not look for flaws in the site itself or check where the private key is stored.')][i]
        return t['crumb'], tb.tile(('A', t['score'].format(n=tot), 'ok')), s['rh_st'], f'{s["rh_left"]}. {s["rh_meta"]}', body, lim, s
    seen = {}
    old, tb.R[key] = tb.R[key], None
    orig = old[1]

    def spy(t, s, link):
        seen.update(t=t, s=s, out=orig(t, s, link))
        return seen['out']
    tb.R[key] = (old[0], spy, old[2])
    tb.main_html(key, lang)
    tb.R[key] = old
    t, s, out = seen['t'], seen['s'], list(seen['out'])
    if key == 'seo-audit':
        out.pop(2)  # план выводится отдельным разделом
    if key in ('security', 'dns'):
        out[2:] = []  # поиск открытых файлов и «правка уже дошла?» — отдельные проверки, их примеры в отчет не идут
    return t['crumb'], tb.tiles(t), t['st'], f'{s["rh_left"]}. {s["rh_meta"]}', out, [x[0] for x in t['lim']], s


def build_one(key, i, pages):
    host = ('example.ru', 'example.com')[i]
    lang = ('ru', 'en')[i]
    t, w = tb.loc(T, i, host), td.words(i)
    phase = tb.loc(sr.PHASE, i, host)
    name, tile, status, by, body, lim, s = data(key, i, host)
    d = seo_deep(i, host) if key == 'seo-audit' else td.loc(td.DEEP[key], i, host)
    if key == 'health':
        ht = tb.loc(tb.TOOLS['health'], i, host)
        d['groups'] = {str(k): c[0] for k, c in enumerate(ht['cats'])}
        d['checks'] = [(str(k), 'ok' if r[0] == 'ok' else r[0], r[1], r[3] if len(r) > 3 else w['st'][r[0]], r[2]) for k, rs in enumerate(ht['checks']) for r in rs]
    iss = sum(c[1] in ('bad', 'warn') for c in d['checks'])
    code = lambda v: re.sub(r'`([^`]+)`', r'<code>\1</code>', e(v))
    top = ''.join(f'<li><b>{e(r[2])}</b><span>{e(r[3])}</span></li>' for r in d['plan'][:3])
    brief = td.table(t['plan'], [t['fix'], t['imp'], t['when'], t['gain']], [(f'{n}. {r[2]}', w['sev'][r[1]], phase[r[0]], r[6] or '—') for n, r in enumerate(d['plan'], 1)])
    secs = [('sum', t['sum'], f'<div class="cv__n"><p><b>{len(d["checks"])}</b>{e(t["n"])}</p><p><b>{iss}</b>{e(t["iss"])}</p><p><b>{len(d["plan"])}</b>{e(t["todo"])}</p></div><h3>{e(t["first"])}</h3><ol class="cv__f">{top}</ol><h3>{e(t["plan"])}</h3>{brief}'),
            ('plan', t['plan'], td.plan_html(d, w, phase, None, key, i, host)),
            ('data', t['data'], clean(''.join(body)) + td.tables_html(d)),
            ('all', t['all'], td.rows_html(d, w)),
            ('ai', t['ai'], '<ul class="rl">' + ''.join(f'<li><b>{e(h)}</b> {code(p)}</li>' for h, p in s['ai_sum']) + '</ul>' + ''.join(f'<div class="frame"><h3 class="rp__h">{e(p)}</h3><p>{e(s["fix"])} {code(f)}</p><p>{e(s["verify"])} {code(v)}</p></div>' for _, p, f, v in s['ai_spec']) + f'<p class="rl__n">{e(s["ai_disc"])}</p>'),
            ('hist', t['hist'], td.table(t['hist'], [t['date'], t['ev']], s['wp_tl']) + tb.facts(s['wp_dl']))]
    if lim:
        secs.append(('lim', t['lim'], '<ul class="rl">' + ''.join(f'<li>{e(x)}</li>' for x in lim) + '</ul>'))
    pg = pages.get(f'{key}-{lang}', {})
    toc = ''.join(f'<li><a href="#{a}"><span>{n}. {e(h)}</span><b>{pg.get(a, "")}</b></a></li>' for n, (a, h, _) in enumerate(secs, 1))
    main = ''.join(f'<section class="rsec" id="{a}"><h2>{n}. {e(h)}</h2>{x}</section>' for n, (a, h, x) in enumerate(secs, 1))
    shown = tb.loc(tb.SUBJ[key], i, host) if key in tb.SUBJ else host
    title = f'{t["rep"]}: {name}, {shown}'
    ic = sorted(set(re.findall(r'href="#i-([a-z0-9-]+)"', tile + main)))
    build.ICONS = list(dict.fromkeys(build.ICONS + ic))
    shell = build.shell(lang, '')
    sprite = ''.join(re.search(rf'<symbol id="i-{re.escape(n)}".*?</symbol>', shell, re.S)[0] for n in ic)
    css = ''.join(f'<link rel="stylesheet" href="../{c}.css">' for c in ('header', 'home', 'sslx', 'toolx', 'seox', 'deep', 'pack2', *(['pack3'] if key in (*tb.pack3.KEYS, *tb.pack4.KEYS, *tb.pack5.KEYS, *tb.pack6.KEYS, *tb.pack7.KEYS, *tb.pack8.KEYS, *tb.pack9.KEYS) else []), *(['pack4'] if key in (*tb.pack4.KEYS, *tb.pack5.KEYS, *tb.pack6.KEYS, *tb.pack7.KEYS, *tb.pack8.KEYS, *tb.pack9.KEYS) else []), *(['pack5'] if key in (*tb.pack5.KEYS, *tb.pack6.KEYS, *tb.pack7.KEYS, *tb.pack8.KEYS, *tb.pack9.KEYS) else []), *(['pack6'] if key in (*tb.pack6.KEYS, *tb.pack7.KEYS, *tb.pack8.KEYS, *tb.pack9.KEYS) else []), *(['pack7'] if key in (*tb.pack7.KEYS, *tb.pack8.KEYS, *tb.pack9.KEYS) else []), *(['pack8'] if key in tb.pack8.KEYS else []), *(['pack3', 'pack4', 'pack5', 'pack6', 'pack16'] if key in tb.pack16.KEYS else []), 'fixes', 'report'))
    out = f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{e(title)}</title>{css}</head>
<body class="rpt"><svg class="sprite-x" aria-hidden="true">{sprite}</svg><main class="hm sl tx tx--{key}">
<header class="cv"><p class="cv__l"><img src="../logo.svg" alt="" width="28" height="28">Enterno.io</p><h1>{e(name)}<span>{e(shown)}</span></h1><div class="cv__t">{tile}<div><p class="cv__s">{e(status)}</p><p>{e(by)}</p></div></div>
<nav class="cv__toc" aria-label="{e(t['toc'])}"><h2>{e(t['toc'])}</h2><ol>{toc}</ol></nav><p class="cv__x">{e(t['sample'])}</p></header>
{main}</main></body></html>'''
    assert 'ё' not in out and 'style="' not in out and '@H' not in out
    if i:
        bad = set(re.findall(r'[А-Яа-я]+', re.sub(r'<[^>]+>', ' ', out)))
        assert not bad, (key, bad)
    (OUT / f'{key}-{lang}.html').write_text(td.glue(out), encoding='utf-8')
    with open(OUT / f'{key}-{lang}.csv', 'w', encoding='utf-8-sig', newline='') as f:
        c = csv.writer(f, delimiter=';' if not i else ',')
        c.writerow([t['chk'], t['stat'], t['found'], t['mean']])
        c.writerows((x[2], w['st'][x[1]], x[3], x[4]) for x in d['checks'])
        c.writerow([])
        c.writerow([t['fix'], t['imp'], t['when'], t['gain'], t['how'], t['ver']])
        c.writerows((r[2], w['sev'][r[1]], phase[r[0]], r[6].lstrip('+'), r[4].lstrip('~').replace('\n---\n', '\n\n'), r[5]) for r in d['plan'])


def pdf_pages(f):
    """Раздел → номер страницы: именованные цели в PDF от Chromium лежат открытым текстом."""
    b = f.read_bytes().decode('latin-1')
    kids = [k for m in re.finditer(r'/Type /Pages\s.*?/Kids \[(.*?)\]|/Kids \[(.*?)\]', b, re.S) for k in re.findall(r'(\d+) 0 R', m[1] or m[2])]
    leaf = [k for k in dict.fromkeys(kids) if re.search(rf'(?:^|\n){k} 0 obj\s*<</Type /Page\s', b)]
    leaf.sort(key=int) if not leaf else None
    return {a: leaf.index(p) + 1 for a, p in re.findall(r'/([a-z]+) \[(\d+) 0 R /XYZ', b) if p in leaf}


if __name__ == '__main__':
    pages = {f.stem: pdf_pages(f) for f in OUT.glob('*.pdf')} if 'pages' in sys.argv else {}
    for key in KEYS:
        for i in (0, 1):
            build_one(key, i, pages)
    print(json.dumps(pages.get('ssl-ru', {})), len(KEYS) * 2, 'ok')
