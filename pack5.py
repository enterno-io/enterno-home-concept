"""Пятый пакет страниц инструментов: uptime-calc, password-generator, protocol-test, ip-calc, schema-checker, api-latency, cron-tester, har.

Первый экран и отчет собирает pack4 (hero, rep); здесь рабочие блоки.
У шести инструментов (BENCH) рабочий блок и есть первый экран: ответ виден сразу, без кнопки и прокрутки.
Пять из них домен не принимают (t['own']); у schema-checker над блоком остается проверка по адресу.
"""
from html import escape as e

import pack4
from pack2 import field, out_box, seg, ticks
from pack3 import area, block, data, err
from pack4 import LIVE, hero, rep

_F = {'uptime-calc': 'up', 'password-generator': 'pw', 'protocol-test': 'pr', 'ip-calc': 'ip', 'schema-checker': 'sc', 'api-latency': 'al', 'cron-tester': 'cr', 'har': 'hr'}
KEYS = list(_F)


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico', 'copybtn')})


def phases(x):
    """Этапы запроса: (подпись, [(вид, название, мс)])."""
    label, rows = x
    tot, at, r = sum(v for *_, v in rows), 0, ''
    for k, _, v in rows:
        w = v / tot * 300
        r += f'<rect class="ph5--{k}" x="{at:.1f}" width="{max(w - 2, 2):.1f}" height="14" rx="3"/>'
        at += w
    li = ''.join(f'<li><i class="ph5--{k}" aria-hidden="true"></i><span>{e(n)}</span><b>{v} {e(label[1])}</b></li>' for k, n, v in rows)
    return f'<div class="ph5"><svg viewBox="0 0 300 14" preserveAspectRatio="none" role="img" aria-label="{e(label[0])}">{r}</svg><ul>{li}</ul></div>'


pack4.KIND['phases'] = phases


BENCH = ('uptime-calc', 'password-generator', 'ip-calc', 'cron-tester', 'har', 'schema-checker')


def bench(t, name, c, main, ans, rest, out):
    """Первый экран-инструмент: ввод, живой ответ, настройки. Кнопки «посчитать» нет: ответ готов при открытии."""
    own = t.get('own')
    tag, x = ('form', f' id="check" data-own="{own["kind"]}" novalidate') if own else ('div', '')
    return f'''<div class="bwrap bwrap--{name}" id="more"><h2 class="sr" id="sg-h" tabindex="-1">{e(t["sig_h"])}</h2>
    <{tag} class="bench frame bench--{name}" data-{name} data-t="{data(c["txt"])}"{x}><div class="bench__in">{main}</div><div class="bench__ans">{ans}</div><div class="bench__set">{rest}</div></{tag}>
    {out}</div>'''


def big(i, label, val, desc, extra='', chips=(), chl=''):
    li = ''.join(f'<li><button type="button" class="ex" data-ex="{e(d)}">{e(d)}</button></li>' for d in chips)
    ch = f'<div class="chips"><span>{e(chl)}</span><ul>{li}</ul></div>' if li else ''
    return f'<label class="chk__l" for="{i}">{e(label)}</label><input class="bench__f" id="{i}" type="text" value="{e(val)}" autocomplete="off" autocapitalize="off" spellcheck="false" aria-describedby="{desc}" data-main {extra}>', ch


# ── рабочие блоки ──
def sig_up(t, s):
    c = t['upx']
    f, ch = big('up-p', c['p'], c['pv'], 'up-e', 'inputmode="decimal" maxlength="9"', t['own']['ex'], t['_ex'])
    ans = f'<div aria-live="polite"><p class="bench__big" data-big></p><p class="bench__sub" data-sub></p></div><dl class="bench__t" data-tab></dl>' + LIVE(c['res'])
    rest = seg('upd', c['d'], c['ds'], 'p3v') + area('up-l', c['l'], c['lv'], 3, ' aria-describedby="up-e" placeholder="38"') + field('up-c', c['c'], c['cv'], 'text', 'maxlength="200" aria-describedby="up-e" placeholder="99,9 99,9"')
    return bench(t, 'upx', c, f + err('up-e') + ch, ans, rest, out_box(c, 'up-out', s))


def sig_pw(t, s):
    c, x = t['pwx'], t['pwx']['txt']
    main = f'<h3 class="sr">{e(c["out_h"])}</h3><pre class="pwo" id="pw-out" tabindex="0"></pre><p class="sr" role="status" data-say></p><p class="pwo__b">{copybtn("pw-out", s)}<button type="button" class="btn btn--ghost" data-new>{sm("refresh-cw")}<span>{e(c["new"])}</span></button></p>'
    ans = '<div class="pwm" data-lvl="0"><i aria-hidden="true"></i><i aria-hidden="true"></i><i aria-hidden="true"></i><i aria-hidden="true"></i></div><p class="p2r" data-h></p><p class="bench__sub" data-crack></p><ul class="p3o" data-l></ul>'
    rng = f'<div class="pwl"><p class="tin"><label for="pw-n">{e(x["len"])}</label><input id="pw-n" type="text" value="24" autocomplete="off" inputmode="numeric" maxlength="3" aria-describedby="pw-e"></p><input class="pwl__r" type="range" min="15" max="64" value="24" aria-labelledby="pw-nl" data-r><span class="sr" id="pw-nl">{e(x["len"])}</span></div>'
    rest = seg('pwp', c['pl'], c['pls']) + rng + err('pw-e') + f'<label class="tk pws"><input type="checkbox" data-sym checked><span><b>{e(c["sym"])}</b></span></label>'
    return bench(t, 'pwx', c, main, ans, rest, f'<p class="pl__note bench__n">{e(c["note"])}</p>')


def sig_pr(t, s):
    c = t['prx']
    q = field('pr-d', c['d'], t['host'], 'text', 'inputmode="url" aria-describedby="pr-e"') + seg('prs', c['s'], c['ss'], 'p3v') + f'<fieldset class="tfs"><legend>{e(c["more"])}</legend>{ticks(c["opts"], "data-h3")}</fieldset>' + err('pr-e') + LIVE(c['res'])
    return block('prx', c, q, out_box(c, 'pr-out', s))


def sig_ip(t, s):
    c = t['ipx']
    f, ch = big('ip-q', c['q'], '192.168.1.0/24', 'ip-e', 'maxlength="60"', t['own']['ex'], t['_ex'])
    ans = f'<div aria-live="polite"><p class="bench__big" data-big></p><p class="bench__sub" data-h></p></div><div class="ipb" data-bits aria-hidden="true">{"<i></i>" * 32}</div><p class="bench__sub" data-bt></p><ul class="p3o" data-l></ul>'
    rest = field('ip-n', c['n'], '50', 'text', 'inputmode="numeric" maxlength="8" aria-describedby="ip-e"') + seg('ipo', c['o'], c['os'], 'p3v')
    return bench(t, 'ipx', c, f + err('ip-e') + ch, ans, rest, out_box(c, 'ip-out', s))


def sig_sc(t, s):
    c = t['scx']
    return bench(t, 'scx', c, area('sc-v', c['l'], c['v'], 13, ' aria-describedby="sc-e"', 2000000) + err('sc-e'), LIVE(c['res']), '', out_box(c, 'sc-out', s))


def sig_al(t, s):
    c = t['alx']
    q = field('al-u', c['u'], f'https://api.{t["host"]}/v1/orders', 'text', 'inputmode="url" aria-describedby="al-e"') + field('al-n', c['n'], '20', 'text', 'inputmode="numeric" maxlength="3" aria-describedby="al-e"') + f'<fieldset class="tfs"><legend>{e(c["more"])}</legend>{ticks(c["opts"], "data-tok")}</fieldset>' + err('al-e') + area('al-v', c['l'], c['v'], 6, ' aria-describedby="al-e2"') + err('al-e2') + LIVE(c['res'])
    return block('alx', c, q, out_box(c, 'al-out', s))


def sig_cr(t, s):
    c = t['crx']
    f, ch = big('cr-e', c['e'], '30 2 * * *', 'cr-e2 cr-fs', 'maxlength="120"', t['own']['ex'], t['_ex'])
    fs = '<ol class="crf" id="cr-fs">' + ''.join(f'<li>{e(x)}</li>' for x in c['txt']['f']) + '</ol>'
    tz = f'<p class="tin"><label for="cr-z">{e(c["z"])}</label><select id="cr-z">' + ''.join(f'<option value="{a}">{e(b)}</option>' for a, b in c['zs']) + '</select></p>'
    ans = f'<div aria-live="polite"><p class="bench__big bench__big--t" data-big></p><p class="bench__sub" data-h></p></div><h3 class="p2h">{e(c["res"])}</h3><ul class="p3o crn" data-l></ul>'
    rest = tz + field('cr-c', c['c'], '/opt/shop/backup.sh', 'text', 'maxlength="120" aria-describedby="cr-e2"') + seg('crw', c['w'], c['ws'], 'p3v')
    return bench(t, 'crx', c, f + fs + err('cr-e2') + ch, ans, rest, out_box(c, 'cr-out', s))


def sig_hr(t, s):
    c = t['hrx']
    main = f'<label class="drop" for="hr-f" data-drop>{sm("file-code")}<b>{e(c["drop"])}</b><small>{e(t["hint"])}</small><input id="hr-f" type="file" accept=".har,application/json" aria-describedby="hr-e" data-main></label>' + err('hr-e') + \
        f'<p class="p5b"><button type="button" class="btn btn--ghost btn--sm" data-sample>{sm("refresh-cw")}<span>{e(c["sm"])}</span></button></p>'
    ans = f'<div aria-live="polite"><p class="bench__sub" data-name></p><p class="bench__big bench__big--t" data-h></p><ul class="p3o" data-l></ul></div><p class="p5b"><button type="button" class="btn btn--primary" data-dl>{sm("download")}<span>{e(c["dl"])}</span></button></p>'
    return bench(t, 'hrx', c, main, ans, '', out_box(c, 'hr-out', s))


R = {k: (hero, rep, globals()[f'sig_{v}']) for k, v in _F.items()}
