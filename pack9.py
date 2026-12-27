"""Девятый пакет страниц инструментов: seo-guard, radar, agency-leads, brand-protect, agent-commerce.

Первый экран и отчет собирает pack4 (hero, rep); здесь новые кирпичи и рабочие блоки.
Похожие домены (t['own']) считаются в браузере: после кнопки пример сменяется карточкой с ответом (mine из pack6).
Расчеты в pack9-core.js, вывод в pack9.js.
"""
from html import escape as e

import pack4
import pack6
from pack2 import field, out_box, seg, ticks
from pack3 import area, block, err
from pack4 import hero, rep
from pack6 import RES, how

_F = {'seo-guard': 'sg', 'radar': 'rd', 'agency-leads': 'al', 'brand-protect': 'bp', 'agent-commerce': 'am'}
KEYS = list(_F)
D = lambda x: f' aria-describedby="{x}"'
IC = {'ok': 'circle-check', 'bad': 'octagon-x', 'warn': 'alert-triangle', 'info': 'circle-help'}


def form(t, tt, url):
    """Один домен без проверки на сервере. У поля нет name: ввод не попадет в адрес, даже если скрипт не загрузился."""
    o = t['own']
    ex = ''.join(f'<li><button type="button" class="ex" data-ex9="{e(d)}">{e(d)}</button></li>' for d in o['ex'].split())
    return f'''<form class="chk" id="check" action="{e(url)}" method="get" novalidate data-own="{o['kind']}" data-to="{o['to']}">
        <label class="chk__l" for="own-in">{e(t['f_l'])}</label>
        <div class="chk__row"><div class="chk__f">{ico('globe', 'ico chk__ic')}<input class="chk__in" id="own-in" type="text" inputmode="url" maxlength="253" value="{e(o['v'])}" placeholder="{e(o['ph'])}" aria-describedby="chk-hint chk-err" autocomplete="off" autocapitalize="off" spellcheck="false" required></div>
          <button class="btn btn--primary btn--lg" type="submit">{sm(t['icon'])}<span>{e(t['btn'])}</span></button></div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(o['err'])}"></p>
        <div class="chips"><span>{e(tt["ex_l"])}</span><ul>{ex}</ul></div>
        <p class="chk__hint" id="chk-hint">{e(t['hint'])}</p>
      </form>'''


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico', 'copybtn')})


# ── кирпичи ──
def sg9(x):
    """Решение по релизу и список «было → стало»."""
    verdict, rel, was, now, rows = x
    li = ''.join(f'<li class="sg9--{k}">{sm(IC[k])}<div><b>{e(prop)}</b><code>{e(page)}</code></div><p><span class="sr">{e(was)}: </span><del>{e(a)}</del>{sm("arrow-right")}<span class="sr">{e(now)}: </span><ins>{e(b)}</ins></p></li>' for k, page, prop, a, b in rows)
    return f'<div class="sg9"><p class="sg9__v">{sm("octagon-x")}<b>{e(verdict)}</b><span>{e(rel)}</span></p><ul>{li}</ul></div>'


def rd9(x):
    """Тарифы конкурента: старая цена, новая, разница. Ниже смена заголовка."""
    rows, h, a, b = x
    ic = {'up': 'trending-up', 'down': 'trending-down', 'new': 'zap', 'same': 'check'}
    li = ''.join(f'<li class="rd9--{k}"><b>{e(n)}</b><span class="rd9__p">{f"<del>{e(o)}</del>" if o else ""}<ins>{e(w)}</ins></span><span class="rd9__d">{sm(ic[k])}{e(d)}</span></li>' for k, n, o, w, d in rows)
    return f'<ul class="rd9">{li}</ul><div class="rd9t"><b>{e(h)}</b><del>{e(a)}</del><ins>{e(b)}</ins></div>'


def al9(rows):
    """Очередь сайтов: балл, группа и причина."""
    li = lambda h, n, k, l, w: f'<li class="al9--{k}"><span class="al9__n">{n}</span><div><b>{e(h)}</b><small>{e(w)}</small></div><span class="al9__l">{e(l)}</span><svg viewBox="0 0 100 4" preserveAspectRatio="none" aria-hidden="true"><rect class="al9__t" width="100" height="4"/><rect class="al9__f" width="{n}" height="4"/></svg></li>'
    return f'<ol class="al9">{"".join(li(*r) for r in rows)}</ol>'


def bp9(rows):
    """Похожие имена: выделена та часть, которую подменили."""
    li = lambda k, a, m, z, how, tags: f'<li class="bp9--{k}"><p><code>{e(a)}{f"<mark>{e(m)}</mark>" if m else ""}{e(z) if m else f"<mark>{e(z)}</mark>"}</code><small>{e(how)}</small></p><ul>{"".join(f"<li>{e(t)}</li>" for t in tags)}</ul></li>'
    return f'<ul class="bp9">{"".join(li(*r) for r in rows)}</ul>'


def am9(x):
    """Одна карточка товара двумя глазами: слева человек, справа программа."""
    h1, h2, rows = x
    tr = ''.join(f'<tr class="am9--{k}"><th scope="row">{e(n)}</th><td>{e(a)}</td><td>{sm(IC[k])}<span>{e(b)}</span></td></tr>' for k, n, a, b in rows)
    return f'<table class="am9"><thead><tr><td></td><th scope="col">{sm("eye")}{e(h1)}</th><th scope="col">{sm("bot")}{e(h2)}</th></tr></thead><tbody>{tr}</tbody></table>'


pack4.KIND.update(sg9=sg9, rd9=rd9, al9=al9, bp9=bp9, am9=am9)


# ── рабочие блоки ──
def _out(c, k, s, extra=''):
    return out_box(c, f'{k}-out', s, RES(c['res'], extra) + seg(f'{k}s', c['s'], c['ss'], 'p3v'))


SUM = '<p class="p5s" data-p></p>'


def sig_sg(t, s):
    c = t['sgx']
    return block('sgx', c, area('sg-a', c['a'], c['av'], 8, D('sg-e'), 1000000) + area('sg-b', c['b'], c['bv'], 8, D('sg-e'), 1000000) + err('sg-e') + seg('sgc', c['c'], c['cs']) + how(c), _out(c, 'sg', s, SUM))


def sig_rd(t, s):
    c = t['rdx']
    return block('rdx', c, field('rd-n', c['n'], c['nv'], 'text', 'maxlength="100"') + area('rd-a', c['a'], c['av'], 6, D('rd-e'), 1000000) + area('rd-b', c['b'], c['bv'], 6, D('rd-e'), 1000000) + err('rd-e') + how(c), _out(c, 'rd', s, SUM))


def sig_al(t, s):
    c = t['alx']
    q = field('al-d', c['d'], c['dv'], 'text', 'maxlength="200"' + D('al-e')) + err('al-e') + seg('alw', c['w'], c['ws']) + f'<fieldset class="fz8q"><legend>{e(c["l"])}</legend>{ticks(c["q"], "data-aq")}</fieldset>' + field('al-n', c['n'], c['nv'], 'text', 'maxlength="150"') + how(c)
    return block('alx', c, q, _out(c, 'al', s, SUM))


def sig_bp(t, s):
    c = t['bpx']
    return block('bpx', c, field('bp-v', c['d'], c['dv'], 'text', 'inputmode="url" maxlength="253"' + D('bp-e')) + err('bp-e') + seg('bpk', c['w'], c['ws']) + RES(c['res'], SUM) + how(c), out_box(c, 'bp-out', s, seg('bps', c['s'], c['ss'], 'p3v')))


def sig_am(t, s):
    c = t['amx']
    return block('amx', c, area('am-v', c['l'], c['v'], 18, D('am-e'), 1000000) + err('am-e') + how(c), _out(c, 'am', s, SUM))


R = {k: (hero, rep, globals()[f'sig_{v}']) for k, v in _F.items()}
mine = pack6.mine
