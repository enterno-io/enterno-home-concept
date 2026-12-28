#!/usr/bin/env python3
"""Концепты страниц инструментов enterno.io в стиле ssl.html: health, dns, speed, whois, ping, seo-audit, security и каталог tools (RU и EN).

Тексты и примеры — tool_data.py. Общие блоки (состояния, тарифы, каналы, финал) — из ssl_build.py и ssl_states.py.
Сборка: python3 tool_build.py
"""
import json
import re
from html import escape as e

import build
import fixes as fx
import limits
import pack2
import pack2_data  # noqa: F401  добавляет второй пакет в TOOLS, tool_more, tool_seo и tool_deep
import pack3
import pack3_data  # noqa: F401  то же для третьего пакета
import pack4
import pack4_data  # noqa: F401  то же для четвертого пакета
import pack5
import pack5_data  # noqa: F401  то же для пятого пакета
import pack6
import pack6_data  # noqa: F401  то же для шестого пакета
import pack7
import pack7_data  # noqa: F401  то же для седьмого пакета
import pack8
import pack8_data  # noqa: F401  то же для восьмого пакета
import pack9
import pack9_data  # noqa: F401  то же для девятого пакета
import pack16
import pack16_data  # noqa: F401  то же для шестнадцатого пакета
import ssl_build as sb
import ssl_states as st
import tool_deep as td
import tool_more as tm
import tool_seo as seo
import tool_seo_report as sr
from tool_data import CATALOG, P, SUBJ, TOOLS, WATCH_NOTE, WF_META

ico = build.ico
sm = lambda n: ico(n, 'ico ico--sm')
CK = {'ok': 'circle-check', 'warn': 'alert-triangle', 'bad': 'x'}
LOCAL = {TOOLS[k]['path']: k for k in TOOLS} | {'/ssl': 'ssl', '/tools': 'tools'}


def loc(x, i, host):
    """P → нужный язык, @H → домен примера, рекурсивно."""
    if isinstance(x, P):
        x = x[i]
    if isinstance(x, str):
        return x.replace('@H', host)
    if isinstance(x, dict):
        return {k: loc(v, i, host) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return type(x)(loc(v, i, host) for v in x) if type(x) in (list, tuple) else x
    return x


def linker(lang):
    """Страницы, у которых уже есть концепт, открываются в концепте, остальные — на enterno.io."""
    base = build.T[lang]['base']
    return lambda p: (LOCAL[p] + ('.html' if lang == 'ru' else '-en.html')) if p in LOCAL else base + p


def bar(pct, tone='ok'):
    return f'<svg class="mb mb--{tone}" viewBox="0 0 100 4" preserveAspectRatio="none" aria-hidden="true"><rect class="mb__t" width="100" height="4"/><rect class="mb__f" width="{pct:g}" height="4"/></svg>'


def tone(got, mx):
    r = got / mx
    return 'ok' if r >= .85 else 'warn' if r >= .5 else 'bad'


def tile(t, small=False):
    v, sub, k = t
    return f'<p class="gr gr--{k}{" gr--num" if v[0].isdigit() else ""}{" gr--w3" if len(v) == 3 else ""}"><span class="gr__l">{e(v)}</span><span class="gr__s">{e(sub)}</span></p>'


def tiles(t):
    if 'tile' not in t:
        return f'<p class="gr gr--ic">{ico(t["icon"])}</p>'
    return tile(t['tile']) + (tile(t['tile2']) if 'tile2' in t else '')


def bars(rows, unit=''):
    return '<ul class="pts">' + ''.join(f'<li class="pt"><span class="pt__n">{e(n)}</span><span class="pt__v">{g}{f"/{m}" if not unit else unit}</span>{bar(g / m * 100, tone(g, m))}</li>' for n, g, m in rows) + '</ul>'


def checks(rows):
    return '<ul class="cks">' + ''.join(f'<li class="ck ck--{"no" if r[0] == "bad" else r[0]}">{sm(CK[r[0]])}<span>{e(r[1])}{f"<small>{e(r[3])}</small>" if len(r) > 3 else ""}</span>{f"<b>{e(r[2])}</b>" if len(r) > 2 else ""}</li>' for r in rows) + '</ul>'


def facts(rows):
    return '<dl class="fcts">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows) + '</dl>'


def hdr(h, t=None):
    """Заголовок карточки. Метка «новое» стоит справа, поэтому заголовки соседних карточек на одной линии."""
    return f'<div class="fhd"><h3 class="rp__h">{e(h)}</h3>{newtag(t)}</div>' if t else f'<h3 class="rp__h">{e(h)}</h3>'


def frame(h, body, cls='', extra=''):
    return f'<div class="frame {cls}">{hdr(h)}{extra}{body}</div>'


def table(cap, cols, rows, cls=''):
    """rows: список строк, первая ячейка — заголовок строки; ячейки уже HTML."""
    head = ''.join(f'<th scope="col">{e(c)}</th>' for c in cols)
    body = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td data-l="{e(cols[k + 1])}">{c}</td>' for k, c in enumerate(r[1:])) + '</tr>' for r in rows)
    return f'<div class="cmp {cls}"><table><caption class="sr">{e(cap)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def newtag(t):
    return f'<p class="tag tag--new">{e(t["new"])}</p>'


def meth(t, link):
    return f'<a class="sx__more" href="{e(link(t["meth"][1]))}">{e(t["meth"][0])}{sm("arrow-right")}</a>' if 'meth' in t else ''


# ── первый экран: своя картинка у каждого инструмента ──
def hero_health(t, s):
    return bars(t['cats'])


def hero_security(t, s):
    return '<ul class="hd">' + ''.join(f'<li class="hd__{k}">{sm(CK[k])}<code>{e(n)}</code><span>{e(t["have"] if k == "ok" else t["miss"])}</span></li>' for k, n in t['hero']) + '</ul>'


def hero_dns(t, s):
    pick = [r for r in t['recs'] if r[0] in ('A', 'MX', 'NS', 'TXT', 'DMARC')]
    pick = [r for k, r in enumerate(pick) if r[0] not in [q[0] for q in pick[:k]]]
    return '<ul class="zr">' + ''.join(f'<li><b>{e(r[0])}</b><span class="zr__v">{e(r[1])}</span><span class="zr__w{" zr__w--warn" if r[0] == "DMARC" else ""}">{e(r[4])}</span></li>' for r in pick) + '</ul>'


def film_svg(k):
    r = lambda x, y, w, h, c='a': f'<rect class="fm-{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5"/>'
    out = ''
    if k >= 1:
        out += r(5, 6, 14, 4) + r(5, 46, 40, 4) + r(5, 53, 30, 3, 'b')
    if k >= 2:
        out += r(33, 6, 12, 4, 'b') + r(5, 60, 34, 3, 'b')
    if k >= 3:
        out += r(5, 15, 40, 26, 'p')
    if k >= 4:
        out += r(5, 69, 18, 8, 'p') + r(27, 69, 18, 8, 'b')
    return f'<svg viewBox="0 0 50 84" aria-hidden="true">{out}</svg>'


def hero_speed(t, s):
    return f'<div class="life"><p class="life__h"><span>{e(t["film_h"])}</span></p>{film(t)}</div>{checks(t["hero_ck"])}'


def hero_whois(t, s):
    n = t['line']
    rem = ''.join(f'<li><b>{e(d)} {e(t["rem_u"])}</b><span>{e(x)}</span></li>' for d, x in t['rem'])
    return f'''<div class="life wl"><p class="life__h"><span>{e(n['h'])}</span><span class="life__left">{e(n['left'])}</span></p>
        <div class="life__track" aria-hidden="true"><span class="life__done"></span><span class="life__tick wl__60"></span><span class="life__tick wl__30"></span><span class="life__tick wl__14"></span><span class="life__tick wl__7"></span><span class="life__now"><span>{e(n['now'])}</span></span></div>
        <p class="life__ends" aria-hidden="true"><span>{e(n['a'])}</span><span>{e(n['b'])}</span></p><p class="sr">{e(n['sr'])}</p></div>
      <div class="rem"><p>{sm('bell')}{e(t['rem_h'])}</p><ul>{rem}</ul></div>'''


def hero_ping(t, s):
    mx = 40
    b = ''.join(f'<rect class="rt{" rt--hi" if v > 30 else ""}" x="{k * 30 + 4}" y="{104 - v / mx * 88:.1f}" width="22" height="{v / mx * 88:.1f}" rx="3"><title>{e(t["pk"].format(n=k + 1))}: {v} {e(t["ms"])}</title></rect><text x="{k * 30 + 15}" y="98">{v}</text>' for k, v in enumerate(t['rtt']))
    y = 104 - 24 / mx * 88
    return f'''<figure class="life rtts"><figcaption class="life__h"><span>{e(t['rtt_h'])}</span><span class="life__left">{e(t['rtt_avg'])}</span></figcaption>
        <svg viewBox="0 0 300 106" role="img" aria-label="{e(t['rtt_h'])}: {', '.join(map(str, t['rtt']))}">{b}<line class="rt__avg" x1="0" x2="300" y1="{y:.1f}" y2="{y:.1f}"/><line class="rt__base" x1="0" x2="300" y1="104.5" y2="104.5"/></svg></figure>'''


def hero_seo(t, s):
    li = ''.join(f'<li><span>{e(n)}</span>{bar(v, "ok" if v >= 70 else "warn")}<b>{v}</b><i>{g}</i></li>' for n, v, g in t['eng'])
    return f'<div class="life eng"><p class="life__h"><span>{e(t["eng_h"])}</span></p><ul>{li}</ul><p class="eng__p">{e(t["eng_p"])}</p></div>'


# ── отчет ──
def rep_health(t, s, link):
    ds = [f'<details class="ct"{" open" if k == 0 else ""}><summary><span>{e(n)}</span><b>{g}/{m}</b>{ico("chevron-down", "ico ico--sm chev")}{bar(g / m * 100, tone(g, m))}</summary>{checks(t["checks"][k])}{f'<a class="ct__a" href="{e(link(t["cat_l"][k][0]))}">{e(t["cat_l"][k][1])}</a>' if t["cat_l"][k] else ""}</details>' for k, (n, g, m) in enumerate(t['cats'])]
    # раскрытая категория слева, остальные и сравнение справа: колонки одной высоты
    return f'<div class="frame">{ds[0]}</div>', f'<div class="frame">{"".join(ds[1:])}{meth(t, link)}</div>' + frame(t['side_h'], facts(t['facts']))


def rep_security(t, s, link):
    rows = [(f'<code>{e(a)}</code>', e(b)) for a, b in t['att']]
    return f'<div class="frame">{hdr(t["cats_h"])}{bars(t["cats"], "%")}{meth(t, link)}</div>', f'<div class="frame"><h3 class="rp__h">{e(t["att_h"])}</h3><ul class="at">' + ''.join(f'<li>{a}<p>{b}</p></li>' for a, b in rows) + '</ul></div>', expo_html(t)


def expo_html(t):
    c = t['expo']
    seg = ''.join(f'<label class="tseg"><input type="radio" name="xf" value="{k}"{" checked" if not k else ""}><span>{e(x[0])}</span></label>' for k, x in enumerate(c['items']))
    pan = ''.join(f'<div class="xf__p xf--{k}"{" hidden" if n else ""}>{sm(CK[k])}<div><h4>{e(h)}</h4><p>{e(p)}</p></div></div>' for n, (_, h, p, k) in enumerate(c['items']))
    return f'''<div class="frame xf" data-expo><div class="xf__h"><div><h3 class="rp__h">{e(c['h'])}</h3><p class="rp__conn">{e(c['p'])}</p></div><button class="btn btn--primary" type="button" aria-expanded="false" aria-controls="xf-r" data-xf>{sm('file-code')}<span>{e(c['btn'])}</span></button></div>
      <div id="xf-r" hidden><fieldset class="segs"><legend>{e(c['l'])}</legend>{seg}</fieldset><div aria-live="polite">{pan}</div></div></div>'''


def rep_dns(t, s, link):
    rows = [(f'<b class="zt">{e(a)}</b>', f'<code>{e(v)}</code>', f'<span title="{e(n)}">{e(h)}</span>', e(w)) for a, v, n, h, w in t['recs']]
    chain = ''.join(f'<li class="cn{" cn--leaf" if k else ""}"><span class="cn__n">{e(n)}</span><span class="cn__d">{e(d)}</span></li>' for n, d, k in t['chain'])
    return table(t['rep_h'], t['cols'], rows, 'zn'), frame(t['chain_h'], f'<ol class="cns">{chain}</ol>') + frame(t['side_h'], facts(t['facts'])), seen_html(t)


def seen_html(t):
    c = t['seen']
    now = ''.join(f'<div><dt>{e(a)}</dt><dd><code>{e(v)}</code><span>{e(n)}</span></dd></div>' for a, v, n in c['now'])
    li = ''.join(f'<li{" class=is-on" if on else ""}>{sm("arrow-right" if on else "minus")}<p><b>{e(h)}</b> {e(p)}</p></li>' for h, p, on in c['li'])
    return f'<div class="frame seen"><div>{hdr(c["h"], t)}<p class="rp__conn">{e(c["p"])}</p><dl>{now}</dl></div><ul>{li}</ul></div>'


def film(t, cls=''):
    fr = ''.join(f'<li class="fm{" fm--lcp" if k == 3 else ""}">{film_svg(k)}<span>{e(tm)} {e(t["sec"])}</span>{"<b>LCP</b>" if k == 3 else ""}</li>' for tm, k in t['film'])
    return f'<ol class="fms {cls}" aria-hidden="true">{fr}</ol><p class="sr">{e(t["film_sr"])}</p>'


def fall_html(t):
    c, mx = t['fall'], 4.5
    n = lambda v: f'{v:.1f}'.replace('.', ',') if t['ru'] else f'{v:.1f}'
    rows = [(f'<code>{e(f)}</code>', f'<svg class="wf wf--{k}" viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true"><rect class="wf__t" width="100" height="8"/><rect class="wf__b" x="{a / mx * 100:.1f}" width="{(z - a) / mx * 100:.1f}" height="8"/></svg><span class="sr">{n(a)}–{n(z)} {e(t["sec"])}</span>', f'{n(a)}–{n(z)} {e(t["sec"])}', e(d)) for f, a, z, k, d in c['rows']]
    fl = ''.join(f'<li>{e(a)} <b>{v}</b></li>' for a, v in c['flt'])
    return f'<div class="frame wfl"><h3 class="rp__h">{e(c["h"])}</h3><p class="rp__conn">{e(c["p"])}</p><ul class="wfl__f">{fl}</ul>{table(c["h"], c["cols"], rows, "wft")}<p class="fair">{sm("lightbulb")}<span>{e(c["end"])}</span></p></div>'


def rep_speed(t, s, link):
    out = ''
    for n, d, v, x, a, b in t['scales']:
        pos = x / a * 40 if x <= a else 40 + (x - a) / (b - a) * 35 if x <= b else 90
        z = 'ok' if x <= a else 'warn' if x <= b else 'bad'
        word = t['zones'][('ok', 'warn', 'bad').index(z)]
        out += f'<li class="sc"><p><b>{e(n)}</b> <span>{e(d)}</span></p><p class="sc__v sc__v--{z}">{e(v)} <span>{e(word)}</span></p><svg viewBox="0 0 100 6" preserveAspectRatio="none" aria-hidden="true"><rect class="z-ok" width="39.5" height="6"/><rect class="z-warn" x="40.5" width="34" height="6"/><rect class="z-bad" x="75.5" width="24.5" height="6"/><rect class="z-now" x="{pos - .5:.1f}" width="1" height="6"/></svg></li>'
    f = ''.join(f'<li class="fd fd--{k}"><b>{e(v)}</b><span>{e(n)}</span></li>' for n, v, k in t['field'])
    w = '<ul class="pts">' + ''.join(f'<li class="pt"><span>{e(n)}</span><span class="pt__v">{e(v)}</span>{bar(p, "info")}</li>' for n, p, v in t['weight']) + '</ul>'
    return frame(t['scales_h'], f'<ul class="scs">{out}</ul>') + frame(t['field_h'], f'<ul class="fds">{f}</ul><p class="rp__conn">{e(t["field_p"])}</p>'), frame(t['weight_h'], w) + frame(t['lcp_h'], '<ul class="pts">' + ''.join(f'<li class="pt"><span>{e(n)}</span><span class="pt__v">{e(v)}</span>{bar(p, k)}</li>' for n, p, v, k in t['lcp']) + f'</ul><p class="rp__conn">{e(t["lcp_p"])}</p>'), fall_html(t), f'<div class="frame fmr"><div><h3 class="rp__h">{e(t["frames"]["h"])}</h3><dl>' + ''.join(f'<div><dt>{e(a)}</dt><dd>{e(p)}</dd></div>' for a, p in t['frames']['li']) + f'</dl></div>{film(t)}</div>'


def rep_whois(t, s, link):
    stt = '<ul class="at">' + ''.join(f'<li><code>{e(a)}</code><p>{e(b)}</p></li>' for a, b in t['stat']) + '</ul>'
    return f'<div class="frame">{facts(t["facts"])}<p class="rp__conn">{e(t["facts_p"])}</p></div>', frame(t['stat_h'], stt) + f'<details class="frame ct raw"><summary><span>{e(t["raw_h"])}</span>{ico("chevron-down", "ico ico--sm chev")}</summary><div class="code"><pre tabindex="0">{e(t["raw"])}</pre></div></details>', deps_html(t, s, link)


def deps_html(t, s, link):
    c = t['deps']
    rows = [(f'<code>{e(a)}</code>', e(w), f'<span class="dp dp--{k}">{sm(CK[k])}{e(d)}</span>', e(p)) for a, w, d, p, k in c['rows']]
    return f'''<div class="frame deps">{hdr(c['h'], t)}<p class="rp__conn">{e(c['p'])}</p><p class="deps__s">{e(c['sum'])}</p>{table(c['h'], c['cols'], rows, 'dpt')}
      <div class="deps__m"><h4>{e(c['msg_h'])}</h4><div class="code"><pre id="dp-msg" tabindex="0">{e(c['msg'])}</pre></div><p class="ctas">{copybtn('dp-msg', s, 'btn--ghost btn--sm')}<a class="tw__a" href="{e(link('/dns'))}?url={t['host']}">{e(c['link'])}</a></p></div>
      <p class="pl__note">{e(c['ex'])} {e(c['note'])}</p></div>'''


def uses(t, ok, live=False):
    return '<ul class="us">' + ''.join(f'<li class="{"us--ok" if k in ok else "us--no"}"{f" data-use={k}" if live else ""}><span class="us__y">{sm("circle-check")}</span><span class="us__n">{sm("minus")}</span><p><b>{e(n)}</b><span>{e(d)}</span></p><i class="us__y">{e(t["yes"])}</i><i class="us__n">{e(t["no"])}</i></li>' for k, n, d in t['use']) + '</ul>'


def rep_ping(t, s, link):
    ss = '<dl class="sts">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in t['stats']) + '</dl>'
    pt = '<ul class="pls">' + ''.join(f'<li class="pl pl--{"on" if o else "shut"}">{sm("check" if o else "lock")}{n} {e(d)}<span class="sr">: {e(t["open"] if o else t["closed"])}</span></li>' for n, d, o in t['ports']) + '</ul>'
    return f'<div class="frame">{hero_ping(t, s)}{ss}</div>', frame(t['use_h'], uses(t, ('voip', 'video', 'game', 'web'))), frame(t['port_h'], pt + f'<p class="rp__conn">{e(t["port_p"])}</p>')


def rep_seo(t, s, link):
    """Полный отчет: вердикт, план с прогнозом балла, сниппет, данные страницы, доверие, роботы, сервер, конкуренты."""
    x = t['seo']
    ru = t['ru']
    go = lambda a: f'<a class="sx__more" href="{e(link(a[1]))}">{e(a[0])}{sm("arrow-right")}</a>'
    note = lambda v: f'<p class="rp__conn">{e(v)}</p>'
    fr = lambda i, h, body, new=0, cls='': f'<div class="frame {cls}"{f" id=\"{i}\"" if i else ""}>{hdr(h, t if new else None)}{body}</div>'
    two = lambda l, r: f'<div class="rp"><div class="rp__side">{l}</div><div class="rp__side">{r}</div></div>'
    nums = lambda rows: '<dl class="snm">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows) + '</dl>'
    # можно ли найти
    find = fr('seo-find', x['v_h'], f'<p class="sv__t">{ico("circle-check")}<b>{e(x["v_t"])}</b></p><p class="sv__p">{e(x["v_p"])}</p>' + checks(x['v']), 1)
    cats = frame(t['cat_h'], bars([(x['cats'][k], g, m) for k, g, m in sr.CATN]))
    # план правок
    by = {c[0]: c for c in sr.CHECKS}
    gain = lambda ids, eng='': sr.score(eng, ids)[0] - sr.score(eng)[0]
    names = (('g', 'Google'), ('y', x['s_y']), ('b', 'Bing'), ('a', t['eng'][3][0]))
    first = [i for ph, ids, *_ in x['plan'] if ph == 'now' for i in ids]
    worth = lambda ids: max(1, int(gain(ids) / sr.score()[1] * 100 + .5))  # прибавка в баллах из 100, а не в весах реестра
    lis, done = '', []
    for ph, title in x['phase'].items():
        rows = [r for r in x['plan'] if r[0] == ph]
        body = ''
        for n, (_p, ids, h, why, code, chk) in enumerate(rows):
            crit = [nm for k, (_k, nm) in enumerate(names) if any(by[i][3][k] == 'c' for i in ids)]
            cid = 'seo-c-' + ids[0]
            k_ = [r[2] for r in x['plan']].index(h)
            steps, meta, task = fx.steps_html('seo-audit', k_, 0 if ru else 1, t['host'], h, why, code, chk, cid, lambda v: copybtn(v, s, 'btn--ghost btn--sm'))
            more = steps + meta + f'<pre id="{cid}-t" hidden>{e(task)}</pre>' + copybtn(f'{cid}-t', s | {'copy': fx.W['task'][0 if ru else 1]}, 'btn--ghost btn--sm')
            text = f'<p>{e(why)}</p>'
            det = f'<details class="spl__d"{" open" if not lis and not n else ""}><summary>{e(x["p_how"])}<span class="sr">: {e(h)}</span>{ico("chevron-down", "ico ico--sm chev")}</summary><div>{more}</div></details>' if more else ''
            d = ''.join(f' data-{k}="{gain(ids, k)}"' for k, _n in names)
            tag = f'<span class="sv sv--c">{e(x["p_crit"].format(n=", ".join(crit)))}</span>' if crit else ''
            body += f'<li class="spl__i"><label class="tk"><input type="checkbox" data-o="{gain(ids)}"{d}{" checked" if ph == "now" else ""}><span><b>{e(h)}</b>{tag}</span><i>+{worth(ids)}</i></label><div class="spl__b">{text}{det}</div></li>'
        was = sr.pct(sr.score('', done)); done += [i for r in rows for i in r[1]]
        lis += f'<h4 class="spl__ph"><span>{e(title)}</span><b>{e(x["p_step"].format(a=was, b=sr.pct(sr.score("", done))))}</b></h4><ul>{body}</ul>'
    after = sr.pct(sr.score('', first))
    li = ''.join(f'<li data-e="{k}" data-got="{sr.score(k)[0]}" data-max="{sr.score(k)[1]}"><span>{e(n)}</span>{bar(sr.pct(sr.score(k, first)), "ok")}<b><small>{sr.ENG[k]}</small> <span data-v>{sr.pct(sr.score(k, first))}</span></b></li>' for k, n in names)
    fore = f'''<div class="frame spl__r" data-got="{sr.score()[0]}" data-max="{sr.score()[1]}">{newtag(t)}<div class="tcalc__two"><div><p>{e(x['p_now'])}</p>{tile((sr.grade(sr.OVERALL), f"{sr.OVERALL} {x['p_of']}", "mid"))}</div>{ico('arrow-right')}<div><p>{e(x['p_then'])}</p><p class="gr gr--{"ok" if after >= 85 else "mid"}" data-tile><span class="gr__l">{sr.grade(after)}</span><span class="gr__s"><span data-n>{after}</span> {e(x['p_of'])}</span></p></div></div>
      <p class="sr" role="status" data-say="{e(x['p_then'])}: "></p><ul class="spl__e">{li}</ul><p class="spl__a"><button type="button" class="btn btn--ghost btn--sm" data-all="1">{e(x['p_all'])}</button><button type="button" class="btn btn--ghost btn--sm" data-all="">{e(x['p_none'])}</button></p>{note(x['p_note'])}</div>'''
    plan = f'<div class="spl" id="seo-plan" data-splan>{fore}<div class="frame"><h3 class="rp__h">{e(x["p_h"])}</h3><p class="sv__p">{e(x["p_p"])}</p>{lis}<p class="spl__m" aria-hidden="true"><span>{e(x["p_then"])}</span><b><span data-mini>{after}</span> {e(x["p_of"])}</b></p></div></div>'
    # сниппет
    lim = lambda k, lo, hi: f' data-lo="{lo}" data-hi="{hi}" data-out="{k}"'
    ser = lambda k, n, url: f'<div class="snp__c snp__c--{k}"><p class="snp__e">{e(n)}</p><div class="snp__r"><p class="snp__u"><span class="snp__f" aria-hidden="true">E</span><span><b>{e(x["s_site"])}</b><span>{e(url)}</span></span></p><p class="snp__t" data-pt>{e(x["title"])}</p><p class="snp__d is-auto" data-pd>{e(x["s_frag"])}</p></div></div>'
    snip = fr('seo-snip', x['s_h'], f'''<p class="sv__p">{e(x['s_p'])}</p><div class="snp" data-snip data-len="{e(x['s_len'])}" data-ok="{e(x['s_ok'])}" data-lo="{e(x['s_lo'])}" data-hi="{e(x['s_hi'])}" data-no="{e(x['s_no'])}" data-frag="{e(x['s_frag'])}">
      <div class="snp__in"><label for="ss-t">{e(x['s_t'])}</label><input id="ss-t" type="text" autocomplete="off" value="{e(x['title'])}" aria-describedby="ss-tn"{lim('t', 30, 65)}><p class="snp__n" id="ss-tn"></p>
        <label for="ss-d">{e(x['s_d'])}</label><textarea id="ss-d" rows="4" placeholder="{e(x['s_dph'])}" aria-describedby="ss-dn"{lim('d', 120, 160)}></textarea><p class="snp__n" id="ss-dn"></p><p class="rp__conn" data-fragn>{e(x['s_fragn'])}</p></div>
      <div class="snp__o">{ser('g', x['s_g'], 'https://' + t['host'] + ' › catalog')}{ser('y', x['s_y'], t['host'] + ' › ' + x['s_cat'])}</div></div>{note(x['s_same'] + ' ' + x['s_note'])}''', 1)
    # заголовки и слова
    tree = lambda rows: '<ul class="str">' + ''.join(f'<li class="str__{n if n else 2}{" str--gap" if c else ""}"><b>{"H" + str(n) if n else sm("alert-triangle")}</b><span>{e(v)}</span></li>' for n, v, c in rows) + '</ul>'
    heads = fr('seo-text', x['h_h'], tree(x['h']) + note(x['h_p']) + f'<h4 class="sub">{e(x["h_b"])}</h4>' + tree(x['h_g']), 1)
    wc = 220
    share = lambda n: f'{n / wc * 100:.1f}%'.replace('.', ',' if ru else '.')
    words = fr('', x['w_h'], nums(x['w_f']) + table(x['w_h'], x['w_c'], [(e(w), str(n), share(n), e(z)) for w, n, z in x['w']], 'sdt sdt--w') + note(x['w_p']), 1)
    # ссылки и картинки
    mark = lambda k, v: f'<span class="smk smk--{k}">{sm(CK[k])}<span>{e(v)}</span></span>'
    path = lambda v: f'<code>{e(v)}</code>' if '/' in v or '.' in v else e(v)
    links = fr('seo-links', x['l_h'], nums(x['l_f']) + table(x['l_h'], x['l_c'], [(e(a), path(b), e(x['l_t'][k]), mark(c, d)) for a, b, k, c, d in x['l']], 'sdt') + note(x['l_more']) + go(x['l_a']), 1)
    none = lambda v, alt: e(v) if v else f'<span class="smk--no">{e(alt)}</span>'
    imgs = fr('seo-img', x['i_h'], nums(x['i_f']) + table(x['i_h'], x['i_c'], [(f'<code>{e(f)}</code>', none(a, x['i_no']), none(z, x['i_nos']), e(l), mark('ok', x['i_ok']) if d == 'ok' else mark('warn', d)) for f, a, z, l, d in x['i']], 'sdt'), 1)
    # разметка, соцсети
    mk = fr('seo-mark', x['m_h'], checks(x['m_f']) + f'<h4 class="sub">{e(x["m_p"])}</h4><ul class="sgl">' + ''.join(f'<li><code>{e(a)}</code><span>{e(b)}</span></li>' for a, b in x['m']) + '</ul>' + go(x['m_a']), 1)
    og = fr('', x['o_h'], f'<div class="sog"><p class="sog__i">{e(x["o_im"])}</p><div><p class="sog__t">{e(x["o_t"])}</p><p class="sog__u">{t["host"]}</p></div></div>' + checks(x['o_f']) + note(x['o_p']), 1)
    # доверие, роботы
    eat = fr('seo-trust', x['e_h'], f'<p class="sv__p">{e(x["e_p"])}</p><p class="set__s"><b>{e(x["e_s"])}</b></p><ul class="set">' + ''.join(f'<li>{mark("ok" if o else "warn", h)}<p>{e(p)}</p></li>' for o, h, p in x['e']) + '</ul>' + f'<h4 class="sub">{e(x["e_n"])}</h4><ul class="todo">' + ''.join(f'<li>{sm("plus")}<span>{e(v)}</span></li>' for v in x['e_l']) + '</ul>')
    bots = fr('seo-bots', x['b_h'], table(x['b_h'], x['b_c'], [(f'<code>{b}</code>', e(p), mark('ok', x['b_o'])) for b, p in x['b']], 'sdt sdt--b') + note(x['b_p']) + f'<a class="sx__more" href="#ace">{e(x["b_a"])}{sm("arrow-right")}</a>', 1)
    # сервер
    srv = two(fr('seo-srv', x['r_h'], checks(x['r']) + note(x['r_n'])), fr('seo-speed', x['f_h'], f'<p class="set__s"><b>{e(x["f_s"])}</b></p><p class="sv__p">{e(x["f_p"])}</p>' + checks(x['f']) + note(x['f_n']) + go(x['r_a'])))
    # конкуренты
    rows = [(e(n), *(f'<b>{e(str(sr.OVERALL) if v is None else v)}</b>' if k == 0 else e(v) for k, v in enumerate(vs))) for n, *vs in x['k']]
    comp = fr('seo-comp', x['k_h'], f'<p class="sv__p">{e(x["k_p"])}</p><form class="kf" novalidate data-comp data-bad="{e(x["k_x"])}" data-done="{e(x["k_ok"])}" data-none="{e(x["k_0"])}">' + ''.join(f'<p><label for="k-{n}">{e(l)}</label><input id="k-{n}" type="text" inputmode="url" autocomplete="off" spellcheck="false" value="{x["k_c"][n + 1]}" aria-describedby="k-s"></p>' for n, l in enumerate(x['k_f'], 1)) + f'<button type="submit" class="btn btn--ghost">{e(x["k_b"])}</button></form><p class="rp__conn" id="k-s" role="status"></p>' + table(x['k_h'], x['k_c'], rows, 'sdt sdt--k') + f'<p class="rp__conn" data-kn>{e(x["k_n"])}</p>', 1)
    t['rep_top'] = f'<nav class="sj" aria-label="{e(x["jump"])}"><p>{e(x["jump"])}</p><ul>' + ''.join(f'<li><a href="#{a}">{e(n)}</a></li>' for a, n in x['jl']) + '</ul></nav>'
    return find, cats, plan, snip, two(heads, words), links, imgs, two(mk, og), two(eat, bots), srv, comp


# ── главный раздел: у каждого инструмента свой ──
def copybtn(i, s, cls='btn--primary', dis=False):
    return f'<button class="btn {cls}" type="button" data-copy="{i}" data-done="{e(s["copied"])}" data-fail="{e(s["copy_fail"])}"{" disabled" if dis else ""}>{sm("copy")}<span>{e(s["copy"])}</span></button>'


def brief(c, s, i, h, p, empty, data=''):
    """Готовый текст с кнопкой копирования. Собирает toolx.js, пока ничего не отмечено — подсказка."""
    return f'<div class="frame tbr" data-brief{data} data-empty="{e(empty)}"><div class="tbr__h"><div><h3>{e(h)}</h3><p>{e(p)}</p></div>{copybtn(i, s, dis=True)}</div><div class="code"><pre id="{i}" tabindex="0">{e(empty)}</pre></div></div>'


def sig_health(t, s):
    c = t['calc_l']
    li = ''.join(f'<li><label class="tk"><input type="checkbox" value="{n}" data-w="{w}" data-n="{e(h)}"{"" if k else " checked"}><span><b>{e(h)}</b><small>{e(d)}</small></span><i>+{n}</i></label></li>' for k, ((n, h, d), w) in enumerate(zip(t['calc'], t['task']['who'])))
    g = ''.join(f'<li data-g="{a}"><b>{a}</b><span>{b}</span></li>' for a, b in t['grades'])
    return f'''<div class="tcalc" data-calc data-base="85" data-max="120" data-pts="{e(c['pts'])}" data-of="{e(c['of'])}" data-gap="{e(c['gap'])}" data-unit="{e(c['unit'])}">
      <fieldset class="frame"><legend class="sr">{e(c['group'])}</legend><ul class="tks">{li}</ul><p class="tbar" data-bar aria-hidden="true"></p></fieldset>
      <div class="frame tcalc__r"><div class="tcalc__two"><div><p>{e(c['before'])}</p>{tile(t['tile'])}</div>{ico('arrow-right')}<div><p>{e(c['after'])}</p><p class="gr gr--mid" data-tile><span class="gr__l">B</span><span class="gr__s">{e(c['of'].format(n=71))}</span></p></div></div>
        <p class="tcalc__p" role="status">{e(c['pts'].format(n=85))}</p><h3 class="sr">{e(t['grades_h'])}</h3><ul class="gs">{g}</ul><button type="button" class="btn btn--ghost btn--sm" data-reset>{e(c['reset'])}</button></div></div>
      {brief(t['task'], s, 'hs-task', t['task']['h'], t['task']['p'], t['task']['empty'], ''.join(f' data-{k}="{e(t["task"][k])}"' for k in ('top', 'a', 'd')))}'''


def sig_dns(t, s):
    c, m = t['ttl'], t['move']
    o = ''.join(f'<label class="tseg"><input type="radio" name="ttl" value="{v}" data-t="{e(n)}"{" checked" if v == "3600" else ""}><span>{e(n)}</span></label>' for v, n in c['opts'])
    now = c['opts'][0][1]
    li = ''.join(f'<li><h3{f" data-tpl=\"{e(h)}\"" if "{t}" in h else ""}>{e(h.replace("{t}", now))}</h3><p class="stp__d" hidden></p><p>{e(p)}</p></li>' for h, p in c['steps'])
    return f'''<div class="ttl" data-ttl><div class="mv"><fieldset class="segs"><legend>{e(c['l'])}</legend>{o}</fieldset>
      <p class="tin"><label for="mv-ttl">{e(m['own'])}</label><input id="mv-ttl" type="number" min="60" max="604800" step="60" inputmode="numeric" value="3600" aria-describedby="mv-e" data-err="{e(m['err'])}"></p><p class="tin__e" id="mv-e" role="status"></p>
      <p class="tin"><label for="mv-at">{e(m['at'])}</label><input id="mv-at" type="datetime-local"></p></div><ol class="stp" data-by="{e(m['by'])}" data-late="{e(m['late'])}">{li}</ol><p class="fair mv__late" role="status" hidden>{sm('clock')}<span>{e(m['late'])}</span></p>
      <p class="fair">{sm('alert-triangle')}<span data-tpl="{e(c['no'])}" role="status">{e(c['no'].replace('{t}', now))}</span></p><p class="pl__note">{e(c['note'])}</p>
      <a class="btn btn--ghost" href="{e(s['L'](c['link'][1]))}">{e(c['link'][0])}</a></div>'''


def sig_speed(t, s):
    c, hrs, col, k = t['brief'], (1, 8, 40), '', 0
    for (h, xs), n in zip(t['effort'], hrs):
        li = ''.join(f'<li><label class="tk"><input type="checkbox" data-h="{n}" data-g="{e(re.sub(r"[^0-9.,]", "", v).replace(",", "."))}" data-n="{e(x)}"{" checked" if n == 1 and j < 2 else ""}><span><b>{e(x)}</b></span><i>{e(v)}</i></label></li>' for j, (x, v) in enumerate(xs))
        col += f'<fieldset class="frame ef"><legend class="sr">{e(h)}</legend><h3 aria-hidden="true">{e(h)}</h3><ul class="tks">{li}</ul></fieldset>'
    vs = ''.join(f'<div><h4>{e(h)}</h4><p>{e(p)}</p></div>' for h, p in t['vs'])
    tot = f'<dl class="tot" aria-live="polite"><div><dt>{e(c["hrs"])}</dt><dd data-hrs="{e(c["hrs_v"])}"></dd></div><div><dt>{e(c["gain"])}</dt><dd data-gain="{e(c["gain_v"])}"></dd></div></dl>'
    return f'''<div data-spd data-top="{e(c['top'])}" data-end="{e(c['end'])}"><div class="efs">{col}</div>
      <div class="frame tbr" data-brief data-empty="{e(c['empty'])}"><div class="tbr__h"><div><h3>{e(c['h'])}</h3>{tot}</div>{copybtn('sp-task', s)}</div><div class="code"><pre id="sp-task" tabindex="0">{e(c['empty'])}</pre></div></div>
      <p class="pl__note">{e(c['note'])}</p></div><div class="vs"><h3>{e(t["vs_h"])}</h3>{vs}</div>'''


def sig_whois(t, s):
    out = ''
    for name, k, steps, (sn, su) in t['after']:
        track = ''.join(f'<span class="lc__{a}"></span>' for a, *_ in steps)
        li = ''.join(f'<li><span class="lc__d lc__{a}" aria-hidden="true"></span><div><p class="lc__w">{e(w)}</p><h4>{e(h)}</h4><p>{e(p)}</p></div></li>' for a, w, h, p in steps)
        out += f'<div class="frame lc"><h3>{e(name)}</h3><div class="lc__t lc__t--{k}" aria-hidden="true">{track}</div><ol>{li}</ol>{f'<p class="rp__conn">{e(t["ru_d"])}</p>' if k == 'ru' else ''}<a class="srcl" href="{e(su)}" target="_blank" rel="noopener">{e(t["src"])} {e(sn)}</a></div>'
    c, g = t['ics'], t['gos']
    gl = ''.join(f'<li>{sm("circle-check")}<div><h4>{e(h)}</h4><p>{e(p)}</p></div></li>' for h, p in g['li'])
    return f'''<div class="lcs">{out}</div>
      <div class="frame gos"><div><h3>{e(g['h'])}</h3><p>{e(g['p'])}</p></div><ul>{gl}</ul><p class="gos__e">{sm('alert-triangle')}<span>{e(g['end'])} <a class="srcl" href="{e(g['src'][1])}" target="_blank" rel="noopener">{e(t['src'])} {e(g['src'][0])}</a></span></p></div>
      <form class="frame ics" data-ics data-sum="{e(c['sum'])}" data-desc="{e(c['desc'])}" data-ok="{e(c['ok'])}" data-err="{e(c['err'])}" novalidate><div><h3>{e(c['h'])}</h3><p>{e(c['p'])}</p></div>
      <p class="tin"><label for="ics-d">{e(c['dom'])}</label><input id="ics-d" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" value="{e(t['host'])}"></p><p class="tin"><label for="ics-t">{e(c['date'])}</label><input id="ics-t" type="date" value="2027-03-14"></p>
      <button class="btn btn--primary" type="submit">{sm('download')}<span>{e(c['btn'])}</span></button><p class="ics__m" role="status"></p></form>'''


def sig_ping(t, s):
    c = t['sim']
    r = ''.join(f'<div class="trg"><label for="sm-{k}">{e(n)}</label><output for="sm-{k}" id="so-{k}">{v} {u}</output><input type="range" id="sm-{k}" data-k="{k}" data-u="{e(u)}" min="{a}" max="{b}" step="1" value="{v}"></div>'
                for k, n, a, b, v, u in (('lat', c['lat'], 1, 400, 24, t['ms']), ('jit', c['jit'], 0, 100, 5, t['ms']), ('loss', c['loss'], 0, 20, 0, '%')))
    pre = ''.join(f'<li><button type="button" class="ex" data-pre="{a},{b},{d}">{e(n)}</button></li>' for n, a, b, d in c['pre'])
    return f'''<div class="tcalc" data-sim data-bands="{e(json.dumps(c['bands'], ensure_ascii=False))}">
      <div class="frame"><div class="chips"><span>{e(c['pre_l'])}</span><ul>{pre}</ul></div>{r}<p class="rp__conn">{e(c['hint'])}</p></div>
      <div class="frame"><p class="mos__l">{e(c['mos'])}</p><p class="mos" role="status"><b data-mos>{'4,39' if t['ms'] == 'мс' else '4.39'}</b> <span data-band>{e(c['bands'][0][1])}</span></p>{uses(t, ('voip', 'video', 'game', 'web'), True)}<p class="fair" data-far role="status" hidden>{sm('alert-triangle')}<span>{e(c['late'])}</span></p></div></div>'''


def sig_seo(t, s):
    """Все 41 проверка: что нашли и насколько это важно каждому поисковику. Порядок ведет toolx.js, фильтр — seox.js."""
    x = t['seo']
    seg = ''.join(f'<label class="tseg"><input type="radio" name="eng" value="{k}"{" checked" if k == 1 - (not t["ru"]) else ""}><span>{e(n)}</span></label>' for k, n in enumerate(t['mx_cols'][1:]))
    cnt = {'': 41, 'iss': 41 - sr.PASSED, 'ok': sr.PASSED}
    flt = ''.join(f'<label class="tseg"><input type="radio" name="sf" value="{k}"{"" if k else " checked"}><span>{e(n)} <small>{cnt[k]}</small></span></label>' for k, n in (('', x['a_all']), ('iss', x['a_iss']), ('ok', x['a_ok'])))
    opt = f'<option value="">{e(x["a_cats"])}</option>' + ''.join(f'<option value="{k}">{e(n)}</option>' for k, n in x['cats'].items())
    cols = t['mx_cols']
    main = 1 if t['ru'] else 0
    rows = ''
    for cid, cat, _w, sev, _e, st_, name, val in sorted(x['checks'], key=lambda c: 'cwin'.index(c[3][main])):
        cell = ''.join(f'<td data-l="{e(cols[k + 1])}"><span class="sv sv--{v}">{e(t["sev"][v])}</span></td>' for k, v in enumerate(sev))
        rows += f'<tr data-sec="{cat}" data-st="{"ok" if st_ == "ok" else "iss"}"><th scope="row"><span class="ac ac--{st_}">{sm(CK[st_])}<span><b>{e(name)}</b><span class="sr">, {e(x["a_st"][st_])}: </span><small>{e(val)}</small></span></span></th>{cell}</tr>'
    head = ''.join(f'<th scope="col">{e(c)}</th>' for c in cols)
    return f'''<div data-checks><div class="af"><fieldset class="segs"><legend>{e(x['a_l'])}</legend>{flt}</fieldset><p class="af__c"><label for="af-c">{e(x['a_cat'])}</label><select id="af-c">{opt}</select></p></div><div data-mx><fieldset class="segs af__e"><legend>{e(t['mx_sort'])}</legend>{seg}</fieldset>
      <p class="af__n" role="status" data-n="{e(x['a_n'])}">{e(x['a_n'].format(n=41))}</p><p class="af__0" hidden>{e(x['a_none'])}</p>
      <div class="cmp mx mx--all"><table><caption class="sr">{e(t['sig_h'])}</caption><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div><p class="pl__note">{e(t['mx_note'])}</p></div></div>'''


def conf(srv, heads):
    q = lambda v: v.replace('"', '\\"')
    f = {'nginx': lambda h, v: f'add_header {h} "{q(v)}" always;', 'Apache': lambda h, v: f'Header always set {h} "{q(v)}"', 'Caddy': lambda h, v: f'\t{h} "{q(v)}"'}[srv]
    body = '\n'.join(f(h, v) for _, h, v in heads)
    return 'header {\n' + body + '\n}' if srv == 'Caddy' else body


# баллы за заголовки, которых в примере нет (из 110); CSP дает 15 только без Report-Only
PTS = {'perm': 8, 'coop': 7}


def sig_security(t, s):
    g = t['gen']
    seg = ''.join(f'<label class="tseg"><input type="radio" name="srv" value="{n}"{" checked" if n == "nginx" else ""}><span>{n}</span></label>' for n in ('nginx', 'Apache', 'Caddy'))
    hs = ''.join(f'<li><label class="tk"><input type="checkbox" checked{f' data-p="{PTS[k]}"' if k in PTS else ''} data-h="{e(h)}" data-v="{e(v)}"><span><b>{e(h)}</b><small>{e(v)}</small></span></label></li>' for k, h, v in t['heads'])
    return f'''<div class="tcalc" data-gen data-empty="{e(g['empty'])}"><div class="frame"><fieldset class="segs"><legend>{e(g['srv'])}</legend>{seg}</fieldset><fieldset class="tfs"><legend>{e(g['hd'])}</legend><ul class="tks">{hs}</ul></fieldset><p class="tbar" data-bar aria-hidden="true"></p></div>
      <div class="frame gen__o"><p class="mos__l">{e(t['score']['l'])}</p><p class="mos" role="status"><b data-score>74</b> <span>{e(t['score']['of'])}</span></p><p class="gen__c" data-csp="{e(t['score']['csp'])}"></p><h3 class="rp__h">{e(g['out'])}</h3><div class="code"><pre id="gen-code" tabindex="0">{e(conf('nginx', t['heads']))}</pre></div><button class="btn btn--primary" type="button" data-copy="gen-code" data-done="{e(s['copied'])}" data-fail="{e(s['copy_fail'])}">{sm('copy')}<span>{e(s['copy'])}</span></button><p class="fair">{sm('alert-triangle')}<span>{e(g['warn'])}</span></p></div></div>'''


# ── второй раздел инструмента ──
def pick(t, s, c, L):
    """Выбор случая → что значит, что делать, к кому, готовый текст."""
    seg, pan = '', ''
    kinds = c.get('kinds', '').split()  # что лежит в блоке справа: письмо (по умолчанию), команда, настройка, адрес, запись
    for k, (n, mean, do, who, msg) in enumerate(c['items']):
        seg += f'<label class="tseg"><input type="radio" name="pk" value="{k}"{" checked" if not k else ""}><span>{e(n)}</span></label>'
        m = f'<div class="pk__m"><h4>{e(L[kinds[k] if kinds else "msg"])}</h4><div class="code"><pre id="pk-{k}" tabindex="0">{e(msg)}</pre></div>{copybtn(f"pk-{k}", s, "btn--ghost btn--sm")}</div>' if msg else ''
        pan += f'<div class="pk__p{"" if msg else " pk__p--one"}"{" hidden" if k else ""}><div><h3>{e(n)}</h3><dl><dt>{e(L["mean"])}</dt><dd>{e(mean)}</dd><dt>{e(L["do"])}</dt><dd>{e(do)}</dd><dt>{e(L["who"])}</dt><dd>{e(who)}</dd></dl></div>{m}</div>'
    return f'<div class="pk" data-pick><fieldset class="segs"><legend>{e(c["l"])}</legend>{seg}</fieldset><div class="frame" aria-live="polite">{pan}</div></div>'


def ace_seo(t, s, i):
    c = loc(tm.BOTS, i, '')
    li = ''.join(f'<li><label class="tk"><input type="checkbox" data-b="{b}"{" checked" if on else ""}><span><b>{e(h)}</b><small>{e(p)}</small></span></label></li>' for on, b, h, p in c['rows'])
    return f'<div class="tcalc" data-bots data-empty="{e(c["empty"])}"><fieldset class="frame"><legend class="sr">{e(c["l"])}</legend><h3 class="rp__h" aria-hidden="true">{e(c["l"])}</h3><ul class="tks">{li}</ul></fieldset><div class="frame"><h3 class="rp__h">{c["out"]}</h3><p class="sr" role="status" data-bn="{"Закрыто роботов: {n}" if not i else "Bots blocked: {n}"}"></p><div class="code"><pre id="bots-t" tabindex="0"></pre></div><p class="gen__b">{copybtn("bots-t", s)}</p><p class="pl__note">{e(c["note"])}</p></div></div>'


def ace_security(t, s, i):
    c = loc(tm.FILES, i, '')
    li = ''.join(f'<li class="fl fl--{k}"><span class="ft__ic">{ico(a)}</span><div><h3>{e(h)}</h3><p class="fl__a">{"".join(f"<code>{e(x)}</code>" for x in f.split(" · "))}</p></div><p>{e(p)}</p></li>' for a, h, f, p, k in c['rows'])
    return f'<ul class="frame fls">{li}</ul><div class="fl__n"><p>{sm("circle-check")}<span>{e(c["guard"])}</span></p><p>{sm("alert-triangle")}<span>{e(c["own"])}</span></p></div>'


def ace_html(key, t, s, i, host, new, h2=None):
    if key not in tm.ACE:
        return ''
    c = loc(tm.ACE[key], i, host)
    body = {'seo-audit': ace_seo, 'security': ace_security}[key](t, s, i) if 'items' not in c else pick(t, s, c, loc(tm.PICK_L, i, host))
    tag = f'<p class="tag tag--new">{e(new)}</p>' if c['prop'] else ''
    return f'<section class="sec" id="ace" aria-labelledby="ace-h"><div class="sec__head">{tag}<h2 id="ace-h">{e(h2 or c["h"])}</h2><p class="sec__p">{e(c["p"])}</p></div>{body}</section>'


def tasks_html(key, i, host, h2=None):
    li = ''.join(f'<li class="tj"><span class="ft__ic">{ico(a)}</span><h3>{e(h)}</h3><p>{e(p)}</p></li>' for a, h, p in loc(tm.TASKS[key], i, host))
    return f'<section class="sec" id="tasks" aria-labelledby="tj-h"><div class="sec__head"><h2 id="tj-h">{e(h2 or tm.TASKS_H[key][i])}</h2></div><ul class="tjs">{li}</ul></section>'


def caps_html(key, i, host, s, L, h2=None):
    li = ''.join(f'<li>{ico(a)}<div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>' for a, h, p in loc(tm.CAPS[key], i, host))
    if key not in tm.API:  # публичного API у инструмента нет
        return f'<section class="sec" id="caps" aria-labelledby="cp-h"><div class="sec__head"><h2 id="cp-h">{e(h2 or tm.CAPS_H[i])}</h2></div><ul class="tcp">{li}</ul></section>'
    path, arg, val, ask = loc(tm.API[key], i, host)
    a = loc(tm.API_T, i, host)
    code = f'curl -H "X-API-Key: $ENTERNO_KEY" \\\n  "https://enterno.io/api/v4/{path}?{arg}={val}"'
    return f'''<section class="sec" id="caps" aria-labelledby="cp-h"><div class="sec__head"><h2 id="cp-h">{e(h2 or tm.CAPS_H[i])}</h2></div><ul class="tcp">{li}</ul>
    <div class="frame tapi" id="api"><div><h3>{e(tm.API_H[key][i])}</h3><p>{e(a['p'])}</p><p class="tapi__q">{sm('bot')}<span>{e(a['ask'])}: {"«" if not i else "“"}{e(ask)}{"»" if not i else "”"}</span></p><p class="tapi__l"><a href="{L('/mcp-setup')}">{e(a['mcp'])}</a><a href="{L('/api-docs')}">{e(a['docs'])}</a></p></div>
      <div><div class="code"><pre id="api-code" tabindex="0">{e(code)}</pre></div>{copybtn('api-code', s, 'btn--ghost btn--sm')}</div></div></section>'''


def mon_html(key, t, i, host, L, toast_h):
    h, p, cta, note = loc(tm.MON[key], i, host)
    if 'plan_row' in t:
        n, vs = t['plan_row']
        names = [x[0] for x in build.T[('ru', 'en')[i]]['plans']]
        side = f'<div class="tw__pl"><h3>{e(n)}</h3><dl>' + ''.join(f'<div><dt>{e(a)}</dt><dd>{e(v)}</dd></div>' for a, v in zip(names, vs)) + '</dl></div>'
    else:
        side = f'<div class="toast sl__toast"><span class="toast__ic">{sm("bell")}</span><div><p class="toast__h">{e(toast_h)}</p><p>{e(t["toast"])}</p></div></div>'
    return f'''<section class="sec" id="mon" aria-labelledby="mon-h"><div class="frame tw"><div><h2 id="mon-h">{e(h)}</h2><p>{e(p)}</p><div class="ctas"><a class="btn btn--ghost" href="{L(tm.MON_URL.get(key, '/register'))}">{e(cta)}</a><a class="tw__a" href="{L('/pricing')}">{e(tm.MON_ALL[i])}</a></div><p class="tw__n">{e(note)}</p><p class="tw__n a-guest">{e(fx.O["mon"][i])}</p></div>{side}</div></section>'''


def fin_html(c, i, href, icon, cls='', m=''):
    h, p, b = (x[i] for x in c)
    return f'<section class="fin tfin {cls}" aria-labelledby="fin-h{cls}"><div class="fin__txt"><h2 id="fin-h{cls}">{e(h)}</h2><p>{e(p)}</p></div><a class="btn btn--primary btn--lg" href="{e(href)}"{f' data-m="{m}"' if m else ""}>{sm(icon)}<span>{e(b)}</span></a></section>'


def nav_html(key, i):
    lang = ('ru', 'en')[i]
    tm.NAV_L['guide'] = (seo.GUIDE_NAME['ru'].get(key), seo.GUIDE_NAME['en'].get(key))
    it = [('report', tm.NAV_L['report'])] + [('seo-plan' if key == 'seo-audit' else 'plan', tm.NAV_PLAN), ('more', tm.NAV_SIG[key])] + ([('ace', tm.NAV_ACE[key])] if key in tm.ACE else []) + [(k, tm.NAV_L[k]) for k in ('tasks', 'guide', 'caps', 'api', 'plans', 'faq') if k != 'api' or key in tm.API]
    return f'<nav class="tnav" aria-label="{e(tm.NAV[i])}"><ul>' + ''.join(f'<li><a href="#{a}">{e(n[i])}</a></li>' for a, n in it) + '</ul></nav>'


# инструменты, которым нужен только домен: из ссылки или почты берем его сами
HOST_KEYS = ('dns', 'whois', 'ping', 'ip', 'mx-lookup', 'subdomain-enum', 'traceroute', 'email-check', 'spam', 'port-scanner', 'propagation', 'reverse-ip', 'abuse', 'ttl-calc', 'asn', 'smtp-test')
HOST_ERR = ('Это адрес внутренней сети: снаружи его не проверить. Введите внешний адрес или домен.', 'This is a private network address and cannot be checked from outside. Enter a public address or a domain.')
NX = (('Начните с этого', 'К плану правок'), ('Start here', 'See the fix plan'))


def next_step(key, i, host, t):
    """Первый шаг плана прямо в карточке вердикта: сам план ниже на два-три экрана."""
    if key in td.DEEP:
        _, _, h, why, *_ = loc(td.DEEP[key], i, host)['plan'][0]
        to = 'plan'
    else:
        (_, _, h, why, *_), to = t['seo']['plan'][0], 'seo-plan'
    return f'<div class="nx"><p><span>{e(NX[i][0])}</span><b>{e(h)}</b><small>{e(why)}</small></p><a class="btn btn--primary btn--sm" href="#{to}">{e(NX[i][1])}{sm("arrow-right")}</a></div>'


def guide_html(lang, key, link):
    """Справочник под поисковые запросы: таблица и короткие ответы со ссылками на соседние инструменты."""
    g = seo.SEO[lang][key]['guide']
    cell = lambda c: f'<a href="{e(link(c[1]))}">{e(c[0])}</a>' if isinstance(c, tuple) else re.sub(r'(\d) (с|мс|s|ms)(?!\w)', '\\1\u00a0\\2', e(c))
    code = key in ('dns', 'whois', 'security')
    if g.get('cmd'):  # второй столбец — команда для сервера
        plain = cell
        cell = lambda c: f'<code>{e(c)}</code>' if isinstance(c, str) and re.match(r'(find|grep|crontab|mailq) ', c) else plain(c)
    rows = [(f'<code>{e(r[0])}</code>' if code else e(r[0]), *map(cell, r[1:])) for r in g['rows']]
    li = ''.join(f'<li><h3>{e(h)}</h3><p>{e(p)}</p><a class="tw__a" href="{e(link(u))}">{e(a)}</a></li>' for h, p, a, u in g['items'])
    return f'''<section class="sec gd" id="guide" aria-labelledby="gd-h"><div class="sec__head"><h2 id="gd-h">{e(g['h'])}</h2><p class="sec__p">{e(g['p'])}</p></div>
    {table(g['h'], g['cols'], rows, f'gdt gdt--{len(g["cols"])}')}{f'<ul class="gd__li">{li}</ul>' if li else ''}</section>'''


def demote(x):
    """Служебные карточки общих блоков не должны быть h2: в отчете это h3 под его заголовком, на экранах хода и ошибки — роль без тега."""
    x = re.sub(r'<h3 class="ai__h">(.*?)</h3>', r'<h4 class="ai__h">\1</h4>', x)
    return re.sub(r'<h2([^>]*)>(.*?)</h2>', r'<h3\1>\2</h3>', x)


def as_role(x):
    return re.sub(r'<h2([^>]*)>(.*?)</h2>', r'<p role="heading" aria-level="2"\1>\2</p>', x)


TERM = re.compile(r'(?<![\w-])((?:DNS|SEO|IP|SSL|TLS|WHOIS|HTTP|HTML|URL|MX|NS|TXT|PTR|SPF|A|AI|API|MCP)-[а-я]+)')


def glue(x):
    """Термин «DNS-запись» не рвется по дефису. Меняем только текст страницы, не код, не скрипты и не атрибуты."""
    def wrap(m):
        # весь текст в одной обертке n-t: во flex-строках он остается одним элементом, а правила для span его не касаются
        new = TERM.sub(r'<n-b>\1</n-b>', m[0][1:])
        return m[0] if new == m[0][1:] else f'><n-t>{new}</n-t>'
    out = []
    for part in re.split(r'(<(script|pre|code|option|textarea|title)\b.*?</\2>)', x, flags=re.S)[::3]:
        out.append(re.sub(r'>[^<]+', wrap, part))
    keep = [m[0] for m in re.finditer(r'<(script|pre|code|option|textarea|title)\b.*?</\1>', x, flags=re.S)]
    return ''.join(p + (keep[k] if k < len(keep) else '') for k, p in enumerate(out))


def item(it, i):
    """Пункт каталога с уточненными названием и подписью."""
    n, d = tm.OVR.get(it['h'], (None, None))
    return it | {'t': n[i] if n else it['t'], 'd': d[i] if d else it['d']}


def rel_html(key, i, t, link, host):
    """«Что дальше»: на экране результата первая карточка говорит о находке, а домен уходит в ссылку (toolx.js)."""
    by = {x['h']: item(x, i) for g in build.TOOLS[('ru', 'en')[i]]['groups'] for x in g['items']}
    res = loc(tm.NEXT[key], i, host)
    return ''.join(f'<li><a class="cap spot" href="{e(link(h))}"><span class="cap__ic">{sm(by[h]["i"])}</span><span class="cap__h">{e(by[h]["t"])}</span><span class="cap__p"{f" data-res=\"{e(res)}\"" if not k else ""}>{e(by[h]["d"])}</span></a></li>' for k, h in enumerate(t['rel']))


R = {k: tuple(globals()[f'{p}_{ {"seo-audit": "seo"}.get(k, k)}'.replace(' ', '')] for p in ('hero', 'rep', 'sig')) for k in TOOLS if k not in (*pack2.KEYS, *pack3.KEYS, *pack4.KEYS, *pack5.KEYS, *pack6.KEYS, *pack7.KEYS, *pack8.KEYS, *pack9.KEYS, *pack16.KEYS)} | pack2.R | pack3.R | pack4.R | pack5.R | pack6.R | pack7.R | pack8.R | pack9.R | pack16.R
pack2.setup(globals())
pack3.setup(globals())
pack4.setup(globals())
pack5.setup(globals())
pack6.setup(globals())
pack7.setup(globals())
pack8.setup(globals())
pack9.setup(globals())
pack16.setup(globals())


def faq_ld(qa):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}


def opts_html(t):
    """Настройки проверки под полем адреса: список или поле ввода."""
    if 'opt' not in t:
        return ''
    out = ''
    for n, label, v in t['opt']:
        f = f'<input id="op-{n}" name="{n}" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{e(v)}">' if isinstance(v, str) else f'<select id="op-{n}" name="{n}">' + ''.join(f'<option value="{e(a)}">{e(b)}</option>' for a, b in v) + '</select>'
        out += f'<p class="tin"><label for="op-{n}">{e(label)}</label>{f}</p>'
    return f'<div class="opts opts--{len(t["opt"])}">{out}</div>'


# подпись кнопки «начать заново» там, где проверяют не адрес
AGAIN = {
    'brand-protect': ('Проверить другое имя', 'Check another name'),
    'heartbeat': ('Рассчитать другую задачу', 'Calculate another job'),
    'batch': ('Проверить другой список', 'Check another list'),
    'downtime-calc': ('Посчитать другой простой', 'Calculate another outage'),
    'formatter': ('Вставить другой JSON', 'Paste another JSON'),
    'email-header': ('Разобрать другое письмо', 'Analyse another message'),
    'jwt': ('Разобрать другой токен', 'Decode another token'),
    'dkim': ('Создать ключ для другого домена', 'Create a key for another domain'),
    'har': ('Открыть другой файл', 'Open another file'),
    'password-generator': ('Создать другой пароль', 'Create another password'),
}


def main_html(key, lang):
    i = 0 if lang == 'ru' else 1
    ru, host = lang == 'ru', 'example.ru' if lang == 'ru' else 'example.com'
    t = loc(TOOLS[key], i, host)
    t |= {'host': host, 'task': loc(tm.TASK, i, host), 'move': loc(tm.MOVE, i, host), 'brief': loc(tm.BRIEF, i, host), 'ics': loc(tm.ICS, i, host), 'gos': loc(tm.GOS, i, host), 'score': loc(tm.SCORE, i, host), 'ru': ru, 'new': sb.T[lang]['bw_new'],
          'seen': loc(tm.SEEN, i, host), 'deps': loc(tm.DEPS, i, host), 'fall': loc(tm.FALL, i, host), 'frames': loc(tm.FRAMES, i, host), 'expo': loc(tm.EXPO, i, host), 'cat_l': loc(tm.CAT_L, i, host)}
    if key == 'seo-audit':
        t['seo'] = loc(sr.T, i, host) | {'title': sr.TITLE[i], 'cats': {k: v[i] for k, v in sr.CATS.items()}, 'plan': loc(sr.PLAN, i, host), 'phase': loc(sr.PHASE, i, host), 'checks': loc(sr.CHECKS, i, host), 'jl': loc(sr.JUMP, i, host)}
    if key == 'speed':
        t['sig_h'], t['sig_p'] = t['brief']['sig_h'], t['brief']['sig_p']
    x = seo.SEO[lang][key]
    H = x['h']
    t['h1'] = x.get('h1', t['h1'])
    t['rep_h'], t['sig_h'] = H.get('rep', t['rep_h']), H.get('sig', t['sig_h'])
    t['faq'] = [*t['faq'], *x['faq']]
    day = 28 if key in pack16.KEYS else 27 if key in (*pack8.KEYS, *pack9.KEYS) else 26 if key in pack7.KEYS else 25 if key in (*pack3.KEYS, *pack4.KEYS, *pack5.KEYS, *pack6.KEYS) else 23 if key in pack2.KEYS else 22
    tt = sb.T[lang]
    link = linker(lang)
    base = build.T[lang]['base']
    L = lambda p: e(link(p) if '?' not in p else base + p)
    s = dict(st.S[lang], rh_st=t['st'], rh_meta=(f'Проверено {day}.12.2026 в 14:32' if ru else f'Checked on {day} Dec 2026 at 14:32'), wf_meta=WF_META[i], wp_note='', **{})
    s.update(loc(tm.AI_T, i, host))
    if key in tm.WATCH:
        s |= {'w_h': loc(tm.WATCH[key], i, host), 'w_btn': tm.WATCH_BTN[i]}
    if not ru:
        s['w_hint'] = tm.WATCH_HINT_EN
    s.update(t['s'])
    if s['rh_left'] == t['st']:  # заголовок итога строкой ниже не повторяем: там пояснение с первого экрана
        s['rh_left'] = t['by']
    s['copy'], s['L'] = tt['copy'], link
    s['watch_prop'] = key != 'ping'  # форма «Следить» без регистрации в продукте есть только на /ssl и /ping
    s['wp_note'] = 'Такой карточки в продукте пока нет: он не знает, что домен уже под мониторингом.' if ru else 'The product has no such card yet: it does not know the domain is already monitored.'
    s['er_note'] = 'Сейчас продукт показывает короткую ошибку без подсказок.' if ru else 'Today the product shows a short error without hints.'
    subj = t.get('subj')
    if subj:  # домена нет: карточка говорит о расчете, а не о сайте
        s |= {'subj': subj, 'wp_tl_h': ('История монитора', 'Monitor history')[i], 'again': ('Посчитать другое', 'Try another')[i],
              'wp_note': ('Такой карточки в продукте пока нет.', 'The product has no such card yet.')[i]}
    if key in AGAIN:
        s['again'] = AGAIN[key][i]
    name = e(subj or host)
    hero, rep, sig = R[key]
    crumbs = ''.join(f'<li><a href="{L(u)}">{e(n)}</a></li>' for n, u in tt['crumbs']) + f'<li aria-current="page">{e(t["crumb"])}</li>'
    exs = ''.join(f'<li><button type="button" class="ex" data-ex="{d}" aria-label="{e(tt["ex_aria"].format(d=d))}">{d}</button></li>' for d in t.get('exs', tt['ex']))
    trust = ''.join(f'<li>{sm(a)}{e(b)}</li>' for a, b in [*t['trust'], limits.trust(key, i)])
    left, right, *wide = rep(t, s, link)
    mh, mp, _c, mn = loc(tm.MON[key], i, host)
    offer = fx.offer_html(key, i, host, mh, mp, mn, L('/register'), tt['bw_new'])
    strip = fx.strip_html(key, i, host, mh, mp, L('/register'), '#plans')
    if key in td.DEEP:
        plan, rest = td.blocks(key, i, host, loc(sr.PHASE, i, host), s, offer)
        wide = [plan, *wide, rest]
        tally = None
    else:
        wide[0] += offer
        tally = fx.tally_html(i, [c[5] for c in sr.CHECKS], [], 'more')
    err = st.error_block(lang, L, s, limits.kept(key, i)).replace('#i-check"', '#i-arrow-right"')
    lim = ''.join(f'<li>{sm("minus")}<p>{e(x)}' + (f' <a href="{L(u)}">{e(a)}</a>' if u else '') + '</p></li>' for x, a, u in t['lim'])
    head = tiles(t)
    url = base + t['path']
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebApplication', '@id': url + '#software', 'name': t['h1'], 'url': url, 'applicationCategory': t['cat'], 'operatingSystem': 'Any', 'inLanguage': lang,
         'featureList': t.get('feat', s['pg_inc']), 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'RUB' if ru else 'USD'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': n, 'item': base + u} for k, (n, u) in enumerate(tt['crumbs'] + [(t['crumb'], t['path'])])]},
        faq_ld(t['faq'])]}, ensure_ascii=False).replace('</', '<\\/')
    note = f' {WATCH_NOTE[i]}' if s['watch_prop'] and key not in ('rkn', 'email-check') else ''
    if key == 'broken-links':  # продукт считает 403 и 429 сломанными
        note += ' Отдельная группа для ответов 403 и 429 — предложение концепта: сейчас продукт считает их сломанными.' if ru else ' A separate group for 403 and 429 is a concept proposal: today the product counts them as broken.'
    if key == 'seo-audit':
        note += ' ' + sr.CYR[i]
    if 'cnote' in t:
        note += ' ' + t['cnote']
    s['ai_lock_btn'] = 'Сравнить тарифы' if ru else 'Compare plans'
    proto = (f'Концепт страницы «{t["crumb"]}» enterno.io', f'Все данные отчета и уведомлений — вымышленный пример{'' if subj else ' для ' + host}. Тарифы и правила подсчета сверены с продуктом {day}.12.2026.{note}') if ru else \
            (f'Concept of the enterno.io “{t["crumb"]}” page', f'All report and alert data is a made-up example{'' if subj else ' for ' + host}. Plans and scoring rules checked against the product on {day} Dec 2026.{note}')
    limh, faqh = H['lim'], H['faq']
    stn = ' '.join(filter(None, (t['st'],)))
    form = f'''<form class="chk" id="check" action="{e(url)}" method="get" novalidate data-chk{" data-raw" if key == "redirects" else ""}{f' data-host="{e(HOST_ERR[i])}"' if key in HOST_KEYS else ""}{" data-asn" if key == "asn" else ""}>
        <input type="hidden" name="autorun" value="1">
        <label class="chk__l" for="chk-url">{e(t.get('f_l', tt['f_l']))}</label>
        <div class="chk__row"><div class="chk__f">{ico('globe', 'ico chk__ic')}<input class="chk__in" id="chk-url" name="{t.get('arg', 'url')}" type="text" inputmode="url" autocomplete="url" autocapitalize="off" spellcheck="false" placeholder="{e(tt['f_ph'])}" aria-describedby="chk-hint chk-err" required></div>
          <button class="btn btn--primary btn--lg" type="submit">{sm(t['icon'])}<span>{e(t['btn'])}</span></button></div>
        {opts_html(t)}<p class="chk__err" id="chk-err" role="alert" data-msg="{e(tt['f_err'])}"></p>
        <div class="chips"><span>{e(tt['ex_l'])}</span><ul>{exs}</ul></div>
        <p class="chk__hint" id="chk-hint">{e(t.get('hint', tt['f_hint']))}</p>{f'<p class="chk__alt"><a href="#more">{e(t["alt"])}{sm("arrow-right")}</a></p>' if 'alt' in t else ''}
      </form>'''
    if key in ('http-compare', 'compare-sites'):  # два адреса подряд, кнопка после обоих
        form = pack7.two(form, opts_html(t), t)
    if 'body8' in t:
        form = pack8.more(form, t)
    sample = f'''<div class="frame sx" role="group" aria-label="{e(('Пример отчета для ' if ru else 'Sample report for ') + name)}">
      <div class="frame__bar"><span class="url sx__host">{sm(t['icon'] if subj else 'globe')}{name}</span><span class="tag">{e(tt['tag'])}</span></div>
      <div class="sx__top">{head}<div><p class="sx__st"><span class="dot dot--{t['dot']}" aria-hidden="true"></span>{e(stn)}</p><p class="sx__by">{e(t['by'])}</p></div></div>
      <div class="sx__v">{hero(t, s)}</div>
      <a class="sx__more" href="#report">{e(tt['sx_more'])}{sm('arrow-right')}</a>
    </div>'''
    more = f'''  <section class="sec band" id="more" aria-labelledby="sg-h">
    <div class="sec__head">{f'<p class="tag tag--new">{e(tt["bw_new"])}</p>' if t.get('sig_prop') or key in ('health', 'dns', 'ping', 'speed', 'whois') else ''}<h2 id="sg-h"{f' data-res="{e(t["sig_res"])}"' if 'sig_res' in t else ''}>{e(t['sig_h'])}</h2><p class="sec__p">{e(t['sig_p'])}</p></div>
    {sig(t, s)}
  </section>
'''
    return f'''<main id="main" class="hm sl tx tx--{key}" tabindex="-1">
  {sb.concept(lang, *proto, st.switcher(lang, limits.daily(key)))}
  <nav class="crumbs" aria-label="{e(tt['crumbs_aria'])}"><ol>{crumbs}</ol></nav>

  <section class="hero sl__hero" aria-labelledby="h1">
    <div class="hero__txt">
      <h1 id="h1">{e(t['h1'])}</h1>
      <p class="lead">{e(t['lead'])}</p>
      {(pack9 if key in pack9.KEYS else pack8 if key in pack8.KEYS else pack7 if key in pack7.KEYS else pack6 if key in pack6.KEYS else pack5).form(t, tt, url) if 'own' in t else form}
      <ul class="trust">{trust}</ul>
    </div>
    {sample}{(pack6 if key in (*pack6.KEYS, *pack7.KEYS, *pack8.KEYS, *pack9.KEYS) else pack5).mine(t, s, strip) if 'own' in t else ''}
  </section>
{as_role(err)}{limits.limit_html(key, i, t['crumb'], L, sm, tt['bw_new'])}{as_role(st.progress_block(lang, s, ''))}{st.result_head(lang, L, '', next_step(key, i, host, t), s, head, t['icon'] if subj else 'globe', t['dot'], '', key, tally, strip)}
  {nav_html(key, i)}
  <section class="sec" id="report" aria-labelledby="rep-h">
    <div class="sec__head"><h2 id="rep-h">{e(t['rep_h'])}</h2><p class="sec__p">{e(t['rep_p'])}</p></div>
    {t.get('rep_top', '')}<div class="rp"><div class="rp__side">{left}</div><div class="rp__side">{right}</div></div>{"".join(f'<div class="rp__w">{w}</div>' for w in wide)}
  </section>
{demote(st.result_more(lang, L, s))}
{td.export_html(key, i, host, '#plans', L('/register'))}{more}
  {ace_html(key, t, s, i, host, tt['bw_new'], H.get('ace'))}

  {tasks_html(key, i, host, H.get('tasks'))}

  {guide_html(lang, key, link)}

  {caps_html(key, i, host, s, L, H.get('caps'))}

  <section class="sec lim" id="limits" aria-labelledby="lm-h"><h2 id="lm-h">{e(limh)}</h2><ul>{lim}</ul></section>

  {limits.table_html(key, i, t['crumb'], L, sm)}
  {mon_html(key, t, i, host, L, tt['toast_h'])}

  <section class="sec faq" id="faq" aria-labelledby="faq-h"><div><h2 id="faq-h">{e(faqh)}</h2><p class="faq__ask">{e(tt['faq_ask'])} <a href="mailto:support@enterno.io">support@enterno.io</a></p></div><div class="faq__l">{sb.faq_html(t)}</div></section>

  <section class="sec" id="related" aria-labelledby="rel-h"><div class="sec__head"><h2 id="rel-h" data-res="{e(loc(tm.NEXT_H, i, host))}">{e(tt['rel_h'])}</h2></div><ul class="caps">{rel_html(key, i, t, link, host)}</ul></section>
  <script type="application/ld+json">{ld}</script>

  {fin_html(tm.FIN[key], i, '#check', t['icon'])}
  {fin_html((P(*[v.replace('@H', host) for v in fx.O['fin_own' if subj else 'fin_h']]), fx.O['fin_p'], fx.O['btn']), i, L('/register'), 'bell', 'fin--reg', '' if subj else host)}
</main>'''


# слова, которыми люди ищут, но которых нет в названиях из меню продукта
SYN = {
    '/email-check': 'почта письма спам mail spam', '/email-header': 'почта письма mail', '/smtp-test': 'почта письма mail', '/dkim': 'почта письма подпись mail', '/mx-lookup': 'почта письма mail',
    '/spam': 'почта письма черный список blacklist mail', '/speed': 'скорость загрузка lighthouse speed performance', '/ssl': 'https tls сертификат certificate', '/dns': 'домен записи domain records',
    '/whois': 'домен владелец регистратор domain owner', '/ping': 'задержка доступность latency', '/malware': 'вирус взлом virus hacked', '/health': 'оценка проверка сайта score audit',
    '/security': 'защита заголовки headers', '/port-scanner': 'порт port', '/redirects': '301 302 переадресация redirect', '/propagation': 'распространение переезд', '/broken-links': '404 ошибка',
}


def tools_html(lang):
    i = 0 if lang == 'ru' else 1
    c, tt, link = loc(CATALOG, i, ''), sb.T[lang], linker(lang)
    x, base = seo.SEO[lang]['tools'], build.T[lang]['base']
    gs = [g | {'items': [item(it, i) for it in g['items']]} for g in build.TOOLS[lang]['groups']]
    by = {it['h']: it for g in gs for it in g['items']}
    n = len(by)
    assert set(SYN) <= set(by), set(SYN) - set(by)
    assert n == 69, n
    seg = f'<label class="tseg"><input type="radio" name="sec" value="" checked><span>{e(c["all"])} <small>{n}</small></span></label>' + ''.join(f'<label class="tseg"><input type="radio" name="sec" value="{g["a"].split("#")[1]}"><span>{e(g["name"])} <small>{len(g["items"])}</small></span></label>' for g in gs)
    tasks = ''.join(f'<li class="frame"><details open><summary>{sm(ic)}<h3>{e(h)}</h3>{ico("chevron-down", "ico ico--sm chev")}</summary><ol>' + ''.join(f'<li><a href="{e(link(p))}">{e(by[p]["t"])}</a></li>' for p in ps) + '</ol></details></li>' for ic, h, ps in c['tasks'])
    card = lambda it: f'<li data-q="{e((it["t"] + " " + it["d"] + " " + it["h"] + " " + SYN.get(it["h"], "")).lower())}"><a class="tc" href="{e(link(it["h"]))}">{ico(it["i"])}<span><b>{e(it["t"])}</b><small>{e(it["d"])}</small></span></a></li>'
    secs = ''.join(f'<section class="tcs" id="{g["a"].split("#")[1]}" aria-labelledby="t-{k}"><h2 id="t-{k}">{e(g["name"])} <small>{len(g["items"])}</small></h2><ul>{"".join(map(card, g["items"]))}</ul></section>' for k, g in enumerate(gs))
    m = loc(tm.CAT, i, '')
    go = ''.join(f'<li><a class="btn btn--ghost btn--sm" href="{e(link(p))}">{sm(by[p]["i"])}{e(by[p]["t"])}</a></li>' for p in ('/health', '/ssl', '/dns', '/ping', '/speed', '/security', '/whois'))
    crumbs = f'<li><a href="{e(link("/"))}">{e(tt["crumbs"][0][0])}</a></li><li aria-current="page">{e(c["crumb"])}</li>'
    url = base + '/tools'
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': url + '#page', 'name': x['h1'], 'description': x['desc'], 'url': url, 'inLanguage': lang,
         'mainEntity': {'@type': 'ItemList', 'numberOfItems': n, 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': it['t'], 'url': base + it['h']} for k, it in enumerate(by.values())]}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': tt['crumbs'][0][0], 'item': base + '/'}, {'@type': 'ListItem', 'position': 2, 'name': c['crumb'], 'item': url}]},
        faq_ld(x['faq'])]}, ensure_ascii=False).replace('</', '<\\/')
    return f'''<main id="main" class="hm sl tx tx--tools" tabindex="-1">
  {sb.concept(lang, 'Концепт каталога инструментов enterno.io' if lang == 'ru' else 'Concept of the enterno.io tool catalogue', c['proto_r'])}
  <nav class="crumbs" aria-label="{e(tt['crumbs_aria'])}"><ol>{crumbs}</ol></nav>
  <section class="hero tcat" aria-labelledby="h1"><div class="hero__txt"><h1 id="h1">{e(x['h1'])}</h1><p class="lead">{e(c['lead'])}</p>
    <div class="chk"><label class="chk__l" for="t-q">{e(m['s_l'])}</label><div class="chk__row"><div class="chk__f">{ico('search', 'ico chk__ic')}<input class="chk__in" id="t-q" type="search" autocomplete="off" placeholder="{e(m['s_ph'])}"></div></div>
      <div class="tgo" data-tgo="{e(m['go'])}" hidden><p role="status"></p><ul>{go}</ul><p class="tgo__p">{e(m['carry'])}</p></div>
      <div class="trec" data-rec hidden><p class="trec__h">{e(m['rec'])}</p><ul></ul></div></div></div></section>
  <div data-cat data-found="{e(c['found'])}">
    <fieldset class="segs tcs__s"><legend class="sr">{e(c['sec'])}</legend>{seg}</fieldset>
    <p class="tcs__n" role="status"></p>
    <div class="tcs__none" hidden><p>{e(c['none'])}</p><button type="button" class="btn btn--ghost" data-reset>{e(c['reset'])}</button></div>
    <section class="sec tsk" aria-labelledby="tk-h" data-tasks><div class="sec__head"><h2 id="tk-h">{e(c['task_h'])}</h2><p class="sec__p">{e(c['task_p'])}</p></div><ul>{tasks}</ul></section>
    {secs}
  </div>
  {guide_html(lang, 'tools', link)}
  <section class="sec faq" id="faq" aria-labelledby="faq-h"><div><h2 id="faq-h">{e('Вопросы о проверке сайтов' if not i else 'Website check questions')}</h2><p class="faq__ask">{e(tt['faq_ask'])} <a href="mailto:support@enterno.io">support@enterno.io</a></p></div><div class="faq__l">{sb.faq_html(x)}</div></section>
  <script type="application/ld+json">{ld}</script>
  {fin_html(tm.FIN_TOOLS, i, link('/health'), 'heart-pulse')}
</main>'''


def page(key, lang):
    ru = lang == 'ru'
    i = 0 if ru else 1
    d = CATALOG if key == 'tools' else TOOLS[key]
    main = tools_html(lang) if key == 'tools' else main_html(key, lang)
    build.ICONS = list(dict.fromkeys(build.ICONS + re.findall(r'href="#i-([a-z0-9-]+)"', main)))
    build.T[lang] = dict(build.T[lang], title=seo.SEO[lang][key]['title'])
    out = build.shell(lang, main)
    out = out.replace('<link rel="stylesheet" href="home.css">', '<link rel="stylesheet" href="home.css">\n<link rel="stylesheet" href="sslx.css">\n<link rel="stylesheet" href="shell.css">\n<link rel="stylesheet" href="toolx.css">').replace('</head>', '<link rel="stylesheet" href="fixes.css">\n<link rel="stylesheet" href="limits.css">\n</head>')
    x, path = seo.SEO[lang][key], d['path'] if key != 'tools' else '/tools'
    og = {'type': 'website', 'site_name': 'Enterno.io', 'locale': 'ru_RU' if ru else 'en_US', 'locale:alternate': 'en_US' if ru else 'ru_RU', 'title': x['title'], 'description': x['desc'], 'url': build.T[lang]['base'] + path}
    # canonical намеренно нет: noindex вместе с canonical на боевой адрес — противоречивый сигнал для поисковика
    out = out.replace('</title>', '</title>\n<meta name="description" content="' + e(x['desc']) + '">\n' + '\n'.join(f'<meta property="og:{k}" content="{e(v)}">' for k, v in og.items()), 1)
    a, foot = out.split('<footer class="foot">', 1)
    if ru:
        top, mid = a.split('<main', 1)
        a = top + '<main' + glue(mid)
    out = a + '<footer class="foot">' + re.sub(r'<h2>(.*?)</h2>', r'<p class="fcol__h">\1</p>', foot)
    js = '' if key == 'tools' else '<script src="sslstate.js"></script>\n'
    assert out.count('<script src="home.js"></script>') == 1 and out.count('<body ') == 1
    out = out.replace('<script src="home.js"></script>', f'<script src="home.js"></script>\n{js}<script src="toolx.js"></script>')
    if key != 'tools':
        out = out.replace('href="toolx.css">', 'href="toolx.css">\n<link rel="stylesheet" href="deep.css">').replace('<script src="toolx.js"></script>', '<script src="toolx.js"></script>\n<script src="deep.js"></script>')
    if key in (*pack2.KEYS, *pack3.KEYS, *pack4.KEYS, *pack5.KEYS, *pack6.KEYS, *pack7.KEYS, *pack8.KEYS, *pack9.KEYS):  # следующий пакет берет и стили предыдущих
        n = 9 if key in pack9.KEYS else 8 if key in pack8.KEYS else 7 if key in pack7.KEYS else 6 if key in pack6.KEYS else 5 if key in pack5.KEYS else 4 if key in pack4.KEYS else 3 if key in pack3.KEYS else 2
        css = ''.join(f'\n<link rel="stylesheet" href="pack{k}.css">' for k in range(2, n + 1))
        out = out.replace('<link rel="stylesheet" href="deep.css">', '<link rel="stylesheet" href="deep.css">' + css).replace('<script src="deep.js"></script>', '<script src="deep.js"></script>\n' + (('<script src="pack5-words.js"></script>\n' if key == 'password-generator' else '') + f'<script src="pack{n}-core.js"></script>\n' if n >= 5 else '') + f'<script src="pack{n}.js"></script>')
    if key in pack16.KEYS:  # стили второго — шестого пакетов и свои; скриптов прежних пакетов странице не нужно
        css = ''.join(f'\n<link rel="stylesheet" href="pack{k}.css">' for k in (2, 3, 4, 5, 6, 16))
        out = out.replace('<link rel="stylesheet" href="deep.css">', '<link rel="stylesheet" href="deep.css">' + css).replace('<script src="deep.js"></script>', '<script src="deep.js"></script>\n<script src="pack16-core.js"></script>\n<script src="pack16.js"></script>')
    if key == 'seo-audit':
        out = out.replace('href="toolx.css">', 'href="toolx.css">\n<link rel="stylesheet" href="seox.css">').replace('<script src="toolx.js"></script>', '<script src="toolx.js"></script>\n<script src="seox.js"></script>')
    if key != 'tools':
        out = out.replace('</body>', '<script src="fixes.js"></script>\n</body>')
        out = out.replace('<body ', f'<body data-acct="guest" data-view="landing" data-tool="{key}" data-mon="{d["mon"]}" ')
    # элементы форм как в кабинете вместо системных
    assert not re.search(r'class="[^"]*\buf-', out), 'приставка uf- занята под ui.js'
    out = out.replace('</body>', '<script src="ui.js"></script>\n</body>').replace('</head>', '<link rel="stylesheet" href="ui.css">\n</head>')
    out = out.replace('href="index.html" hreflang', f'href="{key}.html" hreflang').replace('href="en.html" hreflang', f'href="{key}-en.html" hreflang')
    assert f'{key}.html" hreflang' in out and f'{key}-en.html" hreflang' in out
    assert 'ё' not in out and 'Ё' not in out and '@H' not in out and "('" not in main.split('<script')[0]
    assert not ru or 'ChatGPT' not in out
    assert 'noindex' in out and 'style="' not in out
    if not ru:
        bad = re.findall(r'[А-Яа-я]+', re.sub(r'<[^>]+>', ' ', main))
        assert not set(bad), set(bad)
    return out


if __name__ == '__main__':
    for lang in ('ru', 'en'):
        for key in [*TOOLS, 'tools']:
            f = f'{key}.html' if lang == 'ru' else f'{key}-en.html'
            (build.D / f).write_text(td.glue(page(key, lang)), encoding='utf-8')
            print('ok', f)
