"""Седьмой пакет страниц инструментов: http-compare, compare-sites, php2shell, nginx2root, llms-txt, carbon, downtime-calc, formatter.

Первый экран и отчет собирает pack4 (hero, rep); здесь новые кирпичи, форма без домена и рабочие блоки.
Простой и JSON домен не проверяют (t['own']): после кнопки пример справа сменяется карточкой с ответом (mine из pack6).
Расчеты в pack7-core.js, вывод в pack7.js.
"""
from html import escape as e

import pack4
import pack6
from pack2 import field, out_box, seg
from pack3 import area, block, err
from pack4 import hero, rep
from pack6 import RES, how

_F = {'http-compare': 'hc', 'compare-sites': 'cs', 'php2shell': 'ph', 'nginx2root': 'ng', 'llms-txt': 'lm', 'carbon': 'cb', 'downtime-calc': 'dc', 'formatter': 'fm'}
KEYS = list(_F)
IC = {'ok': 'circle-check', 'bad': 'octagon-x', 'warn': 'alert-triangle', 'info': 'circle-help'}
D = lambda x: f' aria-describedby="{x}"'


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico', 'copybtn')})


# ── кирпичи ──
def df7(rows):
    """Отличия двух ответов: было (A) и стало (B) друг под другом."""
    return '<ul class="df7">' + ''.join(f'<li class="df7--{k}"><b>{sm(IC[k])}{e(n)}</b><p><i>A</i><code>{e(a)}</code></p><p><i>B</i><code>{e(b)}</code></p></li>' for k, n, a, b in rows) + '</ul>'


def vs7(x):
    """Две колонки, впереди тот, у кого отметка."""
    me, he, rows = x
    c = lambda v, on: f'<td{" class=\"is-win\"" if on else ""}>{sm("check") if on else ""}<span>{e(v)}</span></td>'
    body = ''.join(f'<tr><th scope="row">{e(n)}</th>{c(a, w == "a")}{c(b, w == "b")}</tr>' for n, a, b, w in rows)
    return f'<table class="vs7"><thead><tr><td></td><th scope="col">{e(me)}</th><th scope="col">{e(he)}</th></tr></thead><tbody>{body}</tbody></table>'


def br7(x):
    """Ветки PHP: с какой версии закрыто, что ставить, где стоите вы."""
    w, rows = x
    body = ''.join(f'<tr{" class=\"is-me\"" if y else ""}><th scope="row">{e(b)}{f"<small>{e(w[3].format(y))}</small>" if y else ""}</th><td>{e(f)}</td><td><b>{e(l)}</b></td></tr>' for b, f, l, y in rows)
    return f'<table class="br7"><thead><tr><th scope="col">{w[0]}</th><th scope="col">{w[1]}</th><th scope="col">{w[2]}</th></tr></thead><tbody>{body}</tbody></table>'


def cv7(rows):
    return '<ul class="cv7">' + ''.join(f'<li class="cv7--{k}">{sm(IC[k])}<div><b>{e(n)}</b><span>{e(p)}</span></div></li>' for k, n, p in rows) + '</ul>'


def fl7(rows):
    """Файл построчно с пометками."""
    return '<ul class="fl7">' + ''.join(f'<li class="fl7--{k}"><code>{e(x)}</code><span>{sm(IC[k])}{e(p)}</span></li>' for k, x, p in rows) + '</ul>'


def sc7(x):
    """Шкала оценок от A+ до F, отмечена своя."""
    me, cap = x
    li = ''.join(f'<li{" class=\"is-me\" aria-current=\"true\"" if g == me else ""}><b>{g}</b></li>' for g in ('A+', 'A', 'B', 'C', 'D', 'E', 'F'))
    return f'<ol class="sc7">{li}</ol><p class="sc7__c">{e(cap)}: <b>{e(me)}</b></p>'


def mo7(rows):
    """Из чего сложилась сумма."""
    return '<ul class="mo7">' + ''.join(f'<li><span>{e(n)}</span><b>{e(v)}</b><meter class="mo7--{k}" min="0" max="100" value="{p}" aria-hidden="true"></meter></li>' for k, n, v, p in rows) + '</ul>'


def js7(x):
    """Строка с ошибкой, указатель под ней и исправленный вид."""
    row, why, fixed = x
    return f'<div class="js7"><pre class="js7__b" tabindex="0">{e(row)}\n <mark>^</mark></pre><p>{sm("alert-triangle")}<span>{e(why)}</span></p><pre class="js7__g" tabindex="0">{e(fixed)}</pre></div>'


pack4.KIND.update(df7=df7, vs7=vs7, br7=br7, cv7=cv7, fl7=fl7, sc7=sc7, mo7=mo7, js7=js7)


# ── первый экран без проверки адреса ──
def form(t, tt, url):
    if t['own']['kind'] == 'json':
        return pack6.form(t, tt, url)
    o, x = t['own'], 'autocomplete="off" spellcheck="false" required aria-describedby="chk-hint chk-err"'
    ex = ''.join(f'<li><button type="button" class="ex" data-ex2="{e(v)}">{e(n)}</button></li>' for n, v in o['ex'])
    # у полей нет name: выручка не попадет в адрес, даже если скрипт не загрузился
    return f'''<form class="chk chk--pair" id="check" action="{e(url)}" method="get" novalidate data-own="{o['kind']}" data-to="{o['to']}" data-to2="{o['to2']}">
        <div class="pr7"><p class="tin"><label for="own-in">{e(t['f_l'])}</label><input class="chk__in" id="own-in" type="text" inputmode="decimal" maxlength="24" value="{e(o['v'])}" {x}></p>
          <p class="tin"><label for="own-in2">{e(o['l2'])}</label><input class="chk__in" id="own-in2" type="text" inputmode="numeric" maxlength="7" value="{e(o['v2'])}" {x}></p>
          <button class="btn btn--primary btn--lg" type="submit">{sm(t['icon'])}<span>{e(t['btn'])}</span></button></div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(o['err'])}"></p>
        <div class="chips"><span>{e(o['ex_l'])}</span><ul>{ex}</ul></div>
        <p class="chk__hint" id="chk-hint">{e(t['hint'])}</p>
      </form>'''


mine = pack6.mine


def two(html, opts, t):
    """Форма с двумя адресами: оба поля, затем кнопка."""
    a, z = html.index('<button class="btn btn--primary'), html.index('</button></div>') + 9
    btn, html = html[a:z], html[:a].rstrip() + html[z:]
    e2 = t['err2']
    return html.replace('class="chk"', f'class="chk chk--two" data-err2="{e(e2)}"', 1).replace(opts, opts.replace('<input ', '<input aria-describedby="chk-err" ') + btn, 1)


# ── рабочие блоки ──
def _ex(c, to):
    return f'<div class="chips ch6"><span>{e(c["exl"])}</span><ul>' + ''.join(f'<li><button type="button" class="ex" data-put="{to}" data-text="{e(x)}">{e(n)}</button></li>' for n, x in c['ex']) + '</ul></div>'


def sig_hc(t, s):
    c = t['hcx']
    q = area('hc-a', c['a'], c['av'], 7, D('hc-e')) + area('hc-b', c['b'], c['bv'], 7, D('hc-e')) + err('hc-e') + how(c)
    return block('hcx', c, q, out_box(c, 'hc-out', s, RES(c['res'], '<p class="p5s" data-more></p>') + seg('hco', c['s'], c['ss'], 'p3v')))


def sig_cs(t, s):
    c = t['csx']
    q = area('cs-a', c['a'], c['av'], 8, D('cs-e'), 2000000) + area('cs-b', c['b'], c['bv'], 8, D('cs-e'), 2000000) + err('cs-e') + how(c)
    return block('csx', c, q, f'<div class="frame p2o"><div aria-live="polite"><h3 class="rp__h">{e(c["res"])}</h3><p class="p2r h6r" data-h></p></div><div data-tab></div></div>' + out_box(c, 'cs-out', s, seg('cso', c['s'], c['ss'])).replace('class="frame p2o"', 'class="frame p2o ogx__t"', 1))


def sig_ph(t, s):
    c = t['phx']
    q = area('ph-v', c['l'], c['v'], 3, D('ph-e'), 200000).replace('wrap="off"', 'wrap="soft"') + err('ph-e') + _ex(c, 'ph-v') + how(c) + \
        f'<div aria-live="polite"><h4 class="p2h">{e(c["res"])}</h4><p class="p2r h6r" data-h></p><p class="p5s" data-p></p></div><h4 class="p2h">{e(c["do"])}</h4><ol class="do6" data-l></ol>'
    return block('phx', c, q, out_box(c, 'ph-out', s, seg('pho', c['s'], c['ss'])))


def sig_ng(t, s):
    c = t['ngx']
    q = area('ng-v', c['l'], c['v'], 3, D('ng-e'), 200000).replace('wrap="off"', 'wrap="soft"') + _ex(c, 'ng-v') + area('ng-c', c['c'], c['cv'], 9, D('ng-e'), 2000000) + err('ng-e') + how(c)
    return block('ngx', c, q, out_box(c, 'ng-out', s, RES(c['res'], '<p class="p5s" data-p></p>') + seg('ngo', c['s'], c['ss'])))


def sig_lm(t, s):
    c = t['lmx']
    q = field('lm-d', c['d'], t['host'], 'text', 'inputmode="url" aria-describedby="lm-e"') + area('lm-v', c['l'], c['v'], 13, D('lm-e'), 2000000) + err('lm-e') + \
        f'<p class="p5b"><button type="button" class="btn btn--ghost btn--sm" data-put="lm-v" data-text="{e(c["gv"])}">{sm("eye")}<span>{e(c["good"])}</span></button></p>' + how(c)
    dl = f'<p class="p5b"><button type="button" class="btn btn--primary btn--sm" data-dl>{sm("download")}<span>{e(c["dl"])}</span></button></p>'
    return block('lmx', c, q, out_box(c, 'lm-out', s, RES(c['res'], '<p class="p5s" data-p></p>'), dl))


def sig_cb(t, s):
    c = t['cbx']
    q = field('cb-w', c['w'], c['wv'], 'text', 'inputmode="decimal" maxlength="8" aria-describedby="cb-e"') + field('cb-n', c['n'], c['nv'], 'text', 'inputmode="numeric" maxlength="16" aria-describedby="cb-e"') + err('cb-e') + seg('cbg', c['g'], c['gs'], 'p3v') + how(c) + \
        f'<div aria-live="polite"><h4 class="p2h">{e(c["res"])}</h4><p class="p2r h6r" data-h></p><ul class="own__r" data-rows></ul></div>{sc7(("E", "")).split("<p")[0]}'
    return block('cbx', c, q, out_box(c, 'cb-out', s))


def sig_dc(t, s):
    c = t['dcx']
    f = ''.join(field(i, l, v, 'text', 'inputmode="decimal" maxlength="24" aria-describedby="dc-e"') for i, l, v in c['f'])
    q = field('dc-m', c['m'], c['mv'], 'text', 'inputmode="decimal" maxlength="24" aria-describedby="dc-e"') + field('dc-t', c['t'], '90', 'text', 'inputmode="numeric" maxlength="7" aria-describedby="dc-e"') + seg('dcp', c['pk'], c['ps'], 'p3v') + f'<div class="gr7">{f}</div>' + err('dc-e') + how(c)
    lead = f'<div aria-live="polite"><h4 class="p2h">{e(c["res"])}</h4><p class="p5v" data-big></p><p class="p5s" data-p></p></div><h4 class="p2h">{e(c["sum"])}</h4><div data-viz></div><ul class="own__r" data-rows></ul>'
    return block('dcx', c, q, f'<div class="rt7"><div class="frame p2o">{lead}</div>{out_box(c, "dc-out", s)}</div>')


def sig_fm(t, s):
    c = t['fmx']
    q = area('fm-v', c['l'], c['v'], 11, D('fm-e'), 2000000) + seg('fmm', c['m'], c['ms'], 'p3v') + f'<div data-b hidden>{area("fm-b", c["b"], c["bv"], 8, D("fm-e"), 2000000)}</div>' + err('fm-e') + '<pre class="js7__b" data-at hidden></pre>' + \
        f'<div data-fmt>{seg("fmi", c["ind"], c["ins"])}<label class="tk b64"><input type="checkbox" data-sort><span><b>{e(c["sort"])}</b></span></label></div>' + how(c)
    dl = f'<p class="p5b"><button type="button" class="btn btn--primary btn--sm" data-dl>{sm("download")}<span>{e(c["dl"])}</span></button></p>'
    return block('fmx', c, q, out_box(c, 'fm-out', s, RES(c['res'], '<p class="p5s" data-p></p>'), dl))


R = {k: (hero, rep, globals()[f'sig_{v}']) for k, v in _F.items()}
