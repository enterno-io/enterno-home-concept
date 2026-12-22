#!/usr/bin/env python3
"""Концепты страниц инструментов enterno.io в стиле ssl.html: health, dns, speed, whois, ping, seo-audit, security и каталог tools (RU и EN).

Тексты и примеры — tool_data.py. Общие блоки (состояния, тарифы, каналы, финал) — из ssl_build.py и ssl_states.py.
Сборка: python3 tool_build.py
"""
import json
import re
from html import escape as e

import build
import ssl_build as sb
import ssl_states as st
from tool_data import CATALOG, FREE, P, TOOLS, WATCH_NOTE, WF_META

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
    return f'<p class="gr gr--{k}{" gr--num" if v[0].isdigit() else ""}"><span class="gr__l">{e(v)}</span><span class="gr__s">{e(sub)}</span></p>'


def tiles(t):
    if 'tile' not in t:
        return f'<p class="gr gr--ic">{ico(t["icon"])}</p>'
    return tile(t['tile']) + (tile(t['tile2']) if 'tile2' in t else '')


def bars(rows, unit=''):
    return '<ul class="pts">' + ''.join(f'<li class="pt"><span class="pt__n">{e(n)}</span><span class="pt__v">{g}{f"/{m}" if not unit else unit}</span>{bar(g / m * 100, tone(g, m))}</li>' for n, g, m in rows) + '</ul>'


def checks(rows):
    return '<ul class="cks">' + ''.join(f'<li class="ck ck--{"no" if r[0] == "bad" else r[0]}">{sm(CK[r[0]])}<span>{e(r[1])}</span>{f"<b>{e(r[2])}</b>" if len(r) > 2 else ""}</li>' for r in rows) + '</ul>'


def facts(rows):
    return '<dl class="fcts">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows) + '</dl>'


def frame(h, body, cls='', extra=''):
    return f'<div class="frame {cls}"><h3 class="rp__h">{e(h)}</h3>{extra}{body}</div>'


def table(cap, cols, rows, cls=''):
    """rows: список строк, первая ячейка — заголовок строки; ячейки уже HTML."""
    head = ''.join(f'<th scope="col">{e(c)}</th>' for c in cols)
    body = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td data-l="{e(cols[k + 1])}">{c}</td>' for k, c in enumerate(r[1:])) + '</tr>' for r in rows)
    return f'<div class="cmp {cls}"><table><caption class="sr">{e(cap)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def fixbox(t, s):
    h, p, code, note = t['fix']
    return f'''<div class="fx"><h4>{sm('lightbulb')}{e(h)}</h4><p>{e(p)}</p>
          <div class="code"><pre id="fix-code" tabindex="0">{e(code)}</pre><button class="btn btn--ghost btn--sm code__copy" type="button" data-copy="fix-code" data-done="{e(s['copied'])}" data-fail="{e(s['copy_fail'])}">{sm('copy')}<span>{e(s['copy'])}</span></button></div>
          <p class="fx__note">{e(note)}</p></div>'''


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
    fr = ''.join(f'<li class="fm{" fm--lcp" if k == 3 else ""}">{film_svg(k)}<span>{e(tm)} {e(t["sec"])}</span>{"<b>LCP</b>" if k == 3 else ""}</li>' for tm, k in t['film'])
    return f'<div class="life"><p class="life__h"><span>{e(t["film_h"])}</span></p><ol class="fms" aria-hidden="true">{fr}</ol><p class="sr">{e(t["film_sr"])}</p></div>{checks(t["hero_ck"])}'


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
    ds = ''.join(f'<details class="ct"{" open" if k == 0 else ""}><summary><span>{e(n)}</span><b>{g}/{m}</b>{ico("chevron-down", "ico ico--sm chev")}{bar(g / m * 100, tone(g, m))}</summary>{checks(t["checks"][k])}</details>' for k, (n, g, m) in enumerate(t['cats']))
    return f'<div class="frame">{ds}{meth(t, link)}</div>', frame(t['side_h'], facts(t['facts'])) + fixbox(t, s)


def rep_security(t, s, link):
    rows = [(f'<code>{e(a)}</code>', e(b)) for a, b in t['att']]
    return f'<div class="frame">{bars(t["cats"], "%")}{fixbox(t, s)}{meth(t, link)}</div>', f'<div class="frame"><h3 class="rp__h">{e(t["att_h"])}</h3><ul class="at">' + ''.join(f'<li>{a}<p>{b}</p></li>' for a, b in rows) + '</ul></div>'


def rep_dns(t, s, link):
    rows = [(f'<b class="zt">{e(a)}</b>', f'<code>{e(v)}</code>', f'<span title="{e(n)}">{e(h)}</span>', e(w)) for a, v, n, h, w in t['recs']]
    chain = ''.join(f'<li class="cn{" cn--leaf" if k else ""}"><span class="cn__n">{e(n)}</span><span class="cn__d">{e(d)}</span></li>' for n, d, k in t['chain'])
    return table(t['rep_h'], t['cols'], rows, 'zn') + fixbox(t, s), frame(t['chain_h'], f'<ol class="cns">{chain}</ol>') + frame(t['side_h'], facts(t['facts']))


def rep_speed(t, s, link):
    out = ''
    for n, d, v, x, a, b in t['scales']:
        pos = x / a * 40 if x <= a else 40 + (x - a) / (b - a) * 35 if x <= b else 90
        z = 'ok' if x <= a else 'warn' if x <= b else 'bad'
        word = t['zones'][('ok', 'warn', 'bad').index(z)]
        out += f'<li class="sc"><p><b>{e(n)}</b> <span>{e(d)}</span></p><p class="sc__v sc__v--{z}">{e(v)} <span>{e(word)}</span></p><svg viewBox="0 0 100 6" preserveAspectRatio="none" aria-hidden="true"><rect class="z-ok" width="39.5" height="6"/><rect class="z-warn" x="40.5" width="34" height="6"/><rect class="z-bad" x="75.5" width="24.5" height="6"/><rect class="z-now" x="{pos - .5:.1f}" width="1" height="6"/></svg></li>'
    f = ''.join(f'<li class="fd fd--{k}"><b>{e(v)}</b><span>{e(n)}</span></li>' for n, v, k in t['field'])
    w = '<ul class="pts">' + ''.join(f'<li class="pt"><span>{e(n)}</span><span class="pt__v">{e(v)}</span>{bar(p, "info")}</li>' for n, p, v in t['weight']) + '</ul>'
    return f'<div class="frame"><ul class="scs">{out}</ul>{fixbox(t, s)}</div>', frame(t['field_h'], f'<ul class="fds">{f}</ul><p class="rp__conn">{e(t["field_p"])}</p>') + frame(t['weight_h'], w)


def rep_whois(t, s, link):
    stt = '<ul class="at">' + ''.join(f'<li><code>{e(a)}</code><p>{e(b)}</p></li>' for a, b in t['stat']) + '</ul>'
    return f'<div class="frame">{facts(t["facts"])}</div>', frame(t['stat_h'], stt) + f'<details class="frame ct raw"><summary><span>{e(t["raw_h"])}</span>{ico("chevron-down", "ico ico--sm chev")}</summary><div class="code"><pre tabindex="0">{e(t["raw"])}</pre></div></details>'


def uses(t, ok, live=False):
    return '<ul class="us">' + ''.join(f'<li class="{"us--ok" if k in ok else "us--no"}"{f" data-use={k}" if live else ""}><span class="us__y">{sm("circle-check")}</span><span class="us__n">{sm("minus")}</span><p><b>{e(n)}</b><span>{e(d)}</span></p><i class="us__y">{e(t["yes"])}</i><i class="us__n">{e(t["no"])}</i></li>' for k, n, d in t['use']) + '</ul>'


def rep_ping(t, s, link):
    ss = '<dl class="sts">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in t['stats']) + '</dl>'
    pt = '<ul class="pls">' + ''.join(f'<li class="pl pl--{"on" if o else "shut"}">{sm("check" if o else "lock")}{n} {e(d)}<span class="sr">: {e(t["open"] if o else t["closed"])}</span></li>' for n, d, o in t['ports']) + '</ul>'
    return f'<div class="frame">{ss}</div>' + frame(t['port_h'], pt + f'<p class="rp__conn">{e(t["port_p"])}</p>'), frame(t['use_h'], uses(t, ('voip', 'video', 'game', 'web')))


def rep_seo(t, s, link):
    iss = '<ul class="is">' + ''.join(f'<li class="is--{k}">{sm("octagon-x" if k == "bad" else "alert-triangle")}<div><b>{e(h)}</b><p>{e(p)}</p></div></li>' for k, h, p in t['iss']) + '</ul>'
    return frame(t['iss_h'], iss), frame(t['cat_h'], bars(t['cats'])) + fixbox(t, s)


# ── главный раздел: у каждого инструмента свой ──
def sig_health(t, s):
    c = t['calc_l']
    li = ''.join(f'<li><label class="tk"><input type="checkbox" value="{n}"><span><b>{e(h)}</b><small>{e(d)}</small></span><i>+{n}</i></label></li>' for n, h, d in t['calc'])
    g = ''.join(f'<li data-g="{a}"><b>{a}</b><span>{b}</span></li>' for a, b in t['grades'])
    return f'''<div class="tcalc" data-calc data-base="85" data-max="120" data-pts="{e(c['pts'])}" data-of="{e(c['of'])}">
      <fieldset class="frame"><legend class="sr">{e(c['group'])}</legend><ul class="tks">{li}</ul></fieldset>
      <div class="frame tcalc__r"><div class="tcalc__two"><div><p>{e(c['before'])}</p>{tile(t['tile'])}</div>{ico('arrow-right')}<div><p>{e(c['after'])}</p><p class="gr gr--mid" data-tile><span class="gr__l">B</span><span class="gr__s">{e(c['of'].format(n=71))}</span></p></div></div>
        <p class="tcalc__p" role="status">{e(c['pts'].format(n=85))}</p><h3 class="sr">{e(t['grades_h'])}</h3><ul class="gs">{g}</ul><button type="button" class="btn btn--ghost btn--sm" data-reset>{e(c['reset'])}</button></div></div>'''


def sig_dns(t, s):
    c = t['ttl']
    o = ''.join(f'<label class="tseg"><input type="radio" name="ttl" value="{v}" data-t="{e(n)}"{" checked" if v == "3600" else ""}><span>{e(n)}</span></label>' for v, n in c['opts'])
    now = c['opts'][0][1]
    li = ''.join(f'<li><h3{f" data-tpl=\"{e(h)}\"" if "{t}" in h else ""}>{e(h.replace("{t}", now))}</h3><p>{e(p)}</p></li>' for h, p in c['steps'])
    return f'''<div class="ttl" data-ttl><fieldset class="segs"><legend>{e(c['l'])}</legend>{o}</fieldset><ol class="stp">{li}</ol>
      <p class="fair">{sm('alert-triangle')}<span data-tpl="{e(c['no'])}" role="status">{e(c['no'].replace('{t}', now))}</span></p><p class="pl__note">{e(c['note'])}</p>
      <a class="btn btn--ghost" href="{e(s['L'](c['link'][1]))}">{e(c['link'][0])}</a></div>'''


def sig_speed(t, s):
    col = ''.join(f'<div class="frame ef"><h3>{e(h)}</h3><ol>' + ''.join(f'<li><span>{e(n)}</span><b>{e(v)}</b></li>' for n, v in xs) + '</ol></div>' for h, xs in t['effort'])
    vs = ''.join(f'<div><h4>{e(h)}</h4><p>{e(p)}</p></div>' for h, p in t['vs'])
    return f'<div class="efs">{col}</div><p class="pl__note">{e(t["effort_note"])}</p><div class="vs"><h3>{e(t["vs_h"])}</h3>{vs}</div>'


def sig_whois(t, s):
    out = ''
    for name, k, steps, (sn, su) in t['after']:
        track = ''.join(f'<span class="lc__{a}"></span>' for a, *_ in steps)
        li = ''.join(f'<li><span class="lc__d lc__{a}" aria-hidden="true"></span><div><p class="lc__w">{e(w)}</p><h4>{e(h)}</h4><p>{e(p)}</p></div></li>' for a, w, h, p in steps)
        out += f'<div class="frame lc"><h3>{e(name)}</h3><div class="lc__t lc__t--{k}" aria-hidden="true">{track}</div><ol>{li}</ol><a class="srcl" href="{e(su)}" target="_blank" rel="noopener">{e(t["src"])} {e(sn)}</a></div>'
    return f'<div class="lcs">{out}</div>'


def sig_ping(t, s):
    c = t['sim']
    r = ''.join(f'<div class="trg"><label for="sm-{k}">{e(n)}</label><output for="sm-{k}" id="so-{k}">{v} {u}</output><input type="range" id="sm-{k}" data-k="{k}" data-u="{e(u)}" min="{a}" max="{b}" step="1" value="{v}"></div>'
                for k, n, a, b, v, u in (('lat', c['lat'], 1, 400, 24, t['ms']), ('jit', c['jit'], 0, 100, 5, t['ms']), ('loss', c['loss'], 0, 20, 0, '%')))
    pre = ''.join(f'<li><button type="button" class="ex" data-pre="{a},{b},{d}">{e(n)}</button></li>' for n, a, b, d in c['pre'])
    return f'''<div class="tcalc" data-sim data-bands="{e(json.dumps(c['bands'], ensure_ascii=False))}">
      <div class="frame"><div class="chips"><span>{e(c['pre_l'])}</span><ul>{pre}</ul></div>{r}<p class="rp__conn">{e(c['hint'])}</p></div>
      <div class="frame"><p class="mos__l">{e(c['mos'])}</p><p class="mos" role="status"><b data-mos>{'4,39' if t['ms'] == 'мс' else '4.39'}</b> <span data-band>{e(c['bands'][0][1])}</span></p>{uses(t, ('voip', 'video', 'game', 'web'), True)}</div></div>'''


def sig_seo(t, s):
    seg = ''.join(f'<label class="tseg"><input type="radio" name="eng" value="{k}"{" checked" if k == 1 else ""}><span>{e(n)}</span></label>' for k, n in enumerate(t['mx_cols'][1:]))
    order = sorted(t['mx'], key=lambda r: 'cwin'.index(r[1][1]))
    rows = [(e(n), *(f'<span class="sv sv--{c}">{e(t["sev"][c])}</span>' for c in v)) for n, v in order]
    return f'<div data-mx><fieldset class="segs"><legend>{e(t["mx_sort"])}</legend>{seg}</fieldset>{table(t["sig_h"], t["mx_cols"], rows, "mx")}<p class="pl__note">{e(t["mx_note"])}</p></div>'


def conf(srv, heads):
    q = lambda v: v.replace('"', '\\"')
    f = {'nginx': lambda h, v: f'add_header {h} "{q(v)}" always;', 'Apache': lambda h, v: f'Header always set {h} "{q(v)}"', 'Caddy': lambda h, v: f'\t{h} "{q(v)}"'}[srv]
    body = '\n'.join(f(h, v) for _, h, v in heads)
    return 'header {\n' + body + '\n}' if srv == 'Caddy' else body


def sig_security(t, s):
    g = t['gen']
    seg = ''.join(f'<label class="tseg"><input type="radio" name="srv" value="{n}"{" checked" if n == "nginx" else ""}><span>{n}</span></label>' for n in ('nginx', 'Apache', 'Caddy'))
    hs = ''.join(f'<li><label class="tk"><input type="checkbox" checked data-h="{e(h)}" data-v="{e(v)}"><span><b>{e(h)}</b><small>{e(v)}</small></span></label></li>' for _, h, v in t['heads'])
    return f'''<div class="tcalc" data-gen data-empty="{e(g['empty'])}"><div class="frame"><fieldset class="segs"><legend>{e(g['srv'])}</legend>{seg}</fieldset><fieldset class="tfs"><legend>{e(g['hd'])}</legend><ul class="tks">{hs}</ul></fieldset></div>
      <div class="frame gen__o"><h3 class="rp__h">{e(g['out'])}</h3><div class="code"><pre id="gen-code" tabindex="0">{e(conf('nginx', t['heads']))}</pre></div><button class="btn btn--primary" type="button" data-copy="gen-code" data-done="{e(s['copied'])}" data-fail="{e(s['copy_fail'])}">{sm('copy')}<span>{e(s['copy'])}</span></button><p class="fair">{sm('alert-triangle')}<span>{e(g['warn'])}</span></p></div></div>'''


R = {k: tuple(globals()[f'{p}_{ {"seo-audit": "seo"}.get(k, k)}'.replace(' ', '')] for p in ('hero', 'rep', 'sig')) for k in TOOLS}


def main_html(key, lang):
    i = 0 if lang == 'ru' else 1
    ru, host = lang == 'ru', 'example.ru' if lang == 'ru' else 'example.com'
    t = loc(TOOLS[key], i, host)
    tt = sb.T[lang]
    link = linker(lang)
    base = build.T[lang]['base']
    L = lambda p: e(link(p) if '?' not in p else base + p)
    s = dict(st.S[lang], rh_st=t['st'], rh_meta=('Проверено 22.12.2026 в 14:32' if ru else 'Checked on 22 Dec 2026 at 14:32'), wf_meta=WF_META[i], wp_note='', **{})
    s.update(t['s'])
    s['copy'], s['L'] = tt['copy'], link
    s['watch_prop'] = key != 'ping'  # форма «Следить» без регистрации в продукте есть только на /ssl и /ping
    if s['watch_prop']:
        s['w_hint'] = f'{s["w_hint"]} {WATCH_NOTE[i]}'
    s['wp_note'] = 'Такой карточки в продукте пока нет: он не знает, что домен уже под мониторингом.' if ru else 'The product has no such card yet: it does not know the domain is already monitored.'
    s['er_note'] = 'Сейчас продукт показывает короткую ошибку без подсказок.' if ru else 'Today the product shows a short error without hints.'
    hero, rep, sig = R[key]
    crumbs = ''.join(f'<li><a href="{L(u)}">{e(n)}</a></li>' for n, u in tt['crumbs']) + f'<li aria-current="page">{e(t["crumb"])}</li>'
    exs = ''.join(f'<li><button type="button" class="ex" data-ex="{d}" aria-label="{e(tt["ex_aria"].format(d=d))}">{d}</button></li>' for d in tt['ex'])
    trust = ''.join(f'<li>{sm(a)}{e(b)}</li>' for a, b in t['trust'])
    left, right = rep(t, s, link)
    monx = ''.join(f'<li class="ft"><span class="ft__ic">{ico(a)}</span><div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>' for a, h, p in t['mon_x'])
    ph, pb, pc = sb.plan_rows(lang, tt, t.get('plan_row'))
    lim = ''.join(f'<li>{sm("minus")}<p>{e(x)}' + (f' <a href="{L(u)}">{e(a)}</a>' if u else '') + '</p></li>' for x, a, u in t['lim'])
    head = tiles(t)
    url = base + t['path']
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebApplication', '@id': url + '#software', 'name': t['h1'], 'url': url, 'applicationCategory': t['cat'], 'operatingSystem': 'Any', 'inLanguage': lang,
         'featureList': s['pg_inc'], 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'RUB' if ru else 'USD'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': n, 'item': base + u} for k, (n, u) in enumerate(tt['crumbs'] + [(t['crumb'], t['path'])])]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]}]}, ensure_ascii=False)
    proto = (f'Концепт страницы «{t["crumb"]}» enterno.io', f'Все данные отчета и уведомлений — вымышленный пример для {host}. Тарифы и правила подсчета сверены с продуктом 22.12.2026.') if ru else \
            (f'Concept of the enterno.io “{t["crumb"]}” page', f'All report and alert data is a made-up example for {host}. Plans and scoring rules checked against the product on 22 Dec 2026.')
    limh = 'Чего эта проверка не делает' if ru else 'What this check does not do'
    faqh = 'Частые вопросы' if ru else 'Common questions'
    stn = ' '.join(filter(None, (t['st'],)))
    return f'''<main id="main" class="hm sl tx tx--{key}" tabindex="-1">
  <div class="proto" role="note"><span class="proto__l">{e(proto[0])}</span><span>{e(proto[1])}</span></div>
{st.switcher(lang)}  <nav class="crumbs" aria-label="{e(tt['crumbs_aria'])}"><ol>{crumbs}</ol></nav>

  <section class="hero sl__hero" aria-labelledby="h1">
    <div class="hero__txt">
      <h1 id="h1">{e(t['h1'])}</h1>
      <p class="lead">{e(t['lead'])}</p>
      <form class="chk" id="check" action="{e(url)}" method="get" novalidate data-chk>
        <input type="hidden" name="autorun" value="1">
        <label class="chk__l" for="chk-url">{e(t.get('f_l', tt['f_l']))}</label>
        <div class="chk__row"><div class="chk__f">{ico('globe', 'ico chk__ic')}<input class="chk__in" id="chk-url" name="url" type="text" inputmode="url" autocomplete="url" autocapitalize="off" spellcheck="false" placeholder="{e(tt['f_ph'])}" aria-describedby="chk-hint chk-err" required></div>
          <button class="btn btn--primary btn--lg" type="submit">{sm(t['icon'])}<span>{e(t['btn'])}</span></button></div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(tt['f_err'])}"></p>
        <div class="chips"><span>{e(tt['ex_l'])}</span><ul>{exs}</ul></div>
        <p class="chk__hint" id="chk-hint">{e(t.get('hint', tt['f_hint']))} <a href="{L('/register')}">{e(t['mon_cta'])}</a></p>
      </form>
      <ul class="trust">{trust}</ul>
    </div>
    <div class="frame sx" role="group" aria-label="{e(('Пример отчета для ' if ru else 'Sample report for ') + host)}">
      <div class="frame__bar"><span class="url sx__host">{sm('globe')}{host}</span><span class="tag">{e(tt['tag'])}</span></div>
      <div class="sx__top">{head}<div><p class="sx__st"><span class="dot dot--{t['dot']}" aria-hidden="true"></span>{e(stn)}</p><p class="sx__by">{e(t['by'])}</p></div></div>
      <div class="sx__v">{hero(t, s)}</div>
      <a class="sx__more" href="#report">{e(tt['sx_more'])}{sm('arrow-right')}</a>
    </div>
  </section>
{st.error_block(lang, L, s)}{st.progress_block(lang, s, '')}{st.result_head(lang, L, '', '', s, head, 'globe', t['dot'], '')}
  <section class="sec" id="report" aria-labelledby="rep-h">
    <div class="sec__head"><h2 id="rep-h">{e(t['rep_h'])}</h2><p class="sec__p">{e(t['rep_p'])}</p></div>
    <div class="rp"><div class="rp__side">{left}</div><div class="rp__side">{right}</div></div>
  </section>
{st.result_more(lang, L, s)}
  <section class="sec band" id="more" aria-labelledby="sg-h">
    <div class="sec__head">{f'<p class="tag tag--new">{e(tt["bw_new"])}</p>' if t.get('sig_prop') or key in ('health', 'dns', 'ping') else ''}<h2 id="sg-h">{e(t['sig_h'])}</h2><p class="sec__p">{e(t['sig_p'])}</p></div>
    {sig(t, s)}
  </section>

  <section class="sec" id="mon" aria-labelledby="mon-h">
    <div class="sec__head"><h2 id="mon-h">{e(t['mon_h'])}</h2><p class="sec__p">{e(t['mon_p'])}</p></div>
    <div class="mt"><ul class="fts mw__x">{monx}</ul><div class="toast sl__toast"><span class="toast__ic">{sm('bell')}</span><div><p class="toast__h">{e(tt['toast_h'])}</p><p>{e(t['toast'])}</p></div></div></div>
    <div class="chans sl__chans"><div class="chans__head"><p>{e(tt['ch_p'])}</p></div><ul class="chs">{sb.chans_html(lang)}</ul></div>
    <div class="ctas"><a class="btn btn--primary btn--lg" href="{L('/register')}">{e(t['mon_cta'])}</a><a class="btn btn--ghost btn--lg" href="{L('/monitoring')}">{e(tt['mon_cta2'])}</a></div>
  </section>

  <section class="sec" id="plans" aria-labelledby="pl-h">
    <div class="sec__head"><h2 id="pl-h">{e(FREE[i])}</h2><p class="sec__p">{e(t.get('plan_p') or ('Разовые проверки доступны на любом тарифе. Платные добавляют AI-разбор, частые проверки из 12 точек, вебхуки и отчеты для клиентов.' if ru else 'One-off checks come with every plan. Paid plans add AI reviews, more frequent checks from 12 locations, webhooks and client reports.'))}</p></div>
    <div class="cmp plt"><table><caption class="sr">{e(FREE[i])}</caption><thead><tr>{ph}</tr></thead><tbody>{pb}{pc}</tbody></table></div>
    <p class="pl__note">{e(tt['pl_note'])}</p>
    <p class="cmpl"><a href="{L('/pricing')}">{e(tt['pl_all'])}</a></p>
  </section>

  <section class="sec lim" id="limits" aria-labelledby="lm-h"><h2 id="lm-h">{e(limh)}</h2><ul>{lim}</ul></section>

  <section class="sec faq" id="faq" aria-labelledby="faq-h"><div><h2 id="faq-h">{e(faqh)}</h2><p class="faq__ask">{e(tt['faq_ask'])} <a href="mailto:support@enterno.io">support@enterno.io</a></p></div><div class="faq__l">{sb.faq_html(t)}</div></section>

  <section class="sec" id="related" aria-labelledby="rel-h"><div class="sec__head"><h2 id="rel-h">{e(tt['rel_h'])}</h2></div><ul class="caps">{sb.rel_html(lang, t, link)}</ul></section>
  <script type="application/ld+json">{ld}</script>

{sb.fin_block(lang)}</main>'''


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
    gs = build.TOOLS[lang]['groups']
    by = {it['h']: it for g in gs for it in g['items']}
    n = len(by)
    assert set(SYN) <= set(by), set(SYN) - set(by)
    assert n == 69, n
    seg = f'<label class="tseg"><input type="radio" name="sec" value="" checked><span>{e(c["all"])} <small>{n}</small></span></label>' + ''.join(f'<label class="tseg"><input type="radio" name="sec" value="{g["a"].split("#")[1]}"><span>{e(g["name"])} <small>{len(g["items"])}</small></span></label>' for g in gs)
    tasks = ''.join(f'<li class="frame"><h3>{sm(ic)}{e(h)}</h3><ol>' + ''.join(f'<li><a href="{e(link(p))}">{e(by[p]["t"])}</a></li>' for p in ps) + '</ol></li>' for ic, h, ps in c['tasks'])
    card = lambda it: f'<li data-q="{e((it["t"] + " " + it["d"] + " " + it["h"] + " " + SYN.get(it["h"], "")).lower())}"><a class="tc" href="{e(link(it["h"]))}">{ico(it["i"])}<span><b>{e(it["t"])}</b>{f"<em>{e(c["new"])}</em>" if it["h"] in LOCAL else ""}<small>{e(it["d"])}</small></span></a></li>'
    secs = ''.join(f'<section class="tcs" id="{g["a"].split("#")[1]}" aria-labelledby="t-{k}"><h2 id="t-{k}">{e(g["name"])} <small>{len(g["items"])}</small></h2><ul>{"".join(map(card, g["items"]))}</ul></section>' for k, g in enumerate(gs))
    crumbs = f'<li><a href="{e(link("/"))}">{e(tt["crumbs"][0][0])}</a></li><li aria-current="page">{e(c["crumb"])}</li>'
    return f'''<main id="main" class="hm sl tx tx--tools" tabindex="-1">
  <div class="proto" role="note"><span class="proto__l">{e('Концепт каталога инструментов enterno.io' if lang == 'ru' else 'Concept of the enterno.io tool catalogue')}</span><span>{e(c['proto_r'])}</span></div>
  <nav class="crumbs" aria-label="{e(tt['crumbs_aria'])}"><ol>{crumbs}</ol></nav>
  <section class="hero tcat" aria-labelledby="h1"><div class="hero__txt"><h1 id="h1">{e(c['h1'])}</h1><p class="lead">{e(c['lead'])}</p>
    <div class="chk"><label class="chk__l" for="t-q">{e(c['s_l'])}</label><div class="chk__row"><div class="chk__f">{ico('search', 'ico chk__ic')}<input class="chk__in" id="t-q" type="search" autocomplete="off" placeholder="{e(c['s_ph'])}"></div></div></div></div></section>
  <div data-cat data-found="{e(c['found'])}">
    <fieldset class="segs"><legend class="sr">{e(c['sec'])}</legend>{seg}</fieldset>
    <p class="tcs__n" role="status"></p>
    <div class="tcs__none" hidden><p>{e(c['none'])}</p><button type="button" class="btn btn--ghost" data-reset>{e(c['reset'])}</button></div>
    <section class="sec tsk" aria-labelledby="tk-h" data-tasks><div class="sec__head"><h2 id="tk-h">{e(c['task_h'])}</h2><p class="sec__p">{e(c['task_p'])}</p></div><ul>{tasks}</ul></section>
    {secs}
  </div>
{sb.fin_block(lang).replace('href="#check"', 'href="' + link('/health') + '#check"')}</main>'''


def page(key, lang):
    ru = lang == 'ru'
    i = 0 if ru else 1
    d = CATALOG if key == 'tools' else TOOLS[key]
    main = tools_html(lang) if key == 'tools' else main_html(key, lang)
    build.ICONS = list(dict.fromkeys(build.ICONS + re.findall(r'href="#i-([a-z0-9-]+)"', main)))
    build.T[lang] = dict(build.T[lang], title=d['title'][i])
    out = build.shell(lang, main)
    out = out.replace('<link rel="stylesheet" href="home.css">', '<link rel="stylesheet" href="home.css">\n<link rel="stylesheet" href="sslx.css">\n<link rel="stylesheet" href="toolx.css">')
    out = out.replace('</title>', '</title>\n<meta name="description" content="' + e(d['desc'][i]) + '">', 1)
    js = '' if key == 'tools' else '<script src="sslstate.js"></script>\n'
    assert out.count('<script src="home.js"></script>') == 1 and out.count('<body ') == 1
    out = out.replace('<script src="home.js"></script>', f'<script src="home.js"></script>\n{js}<script src="toolx.js"></script>')
    if key != 'tools':
        out = out.replace('<body ', f'<body data-acct="guest" data-view="landing" data-tool="{key}" data-mon="{d["mon"]}" ')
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
            (build.D / f).write_text(page(key, lang), encoding='utf-8')
            print('ok', f)
