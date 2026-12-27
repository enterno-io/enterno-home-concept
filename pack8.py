"""Восьмой пакет страниц инструментов: extended, batch, heartbeat, compliance, compliance-152, ai-visibility, accessibility, attack-surface.

Первый экран и отчет собирает pack4 (hero, rep); здесь новые кирпичи и рабочие блоки.
Список адресов домен не проверяет (t['own']): после кнопки пример справа сменяется карточкой с ответом (mine из pack6).
Расчеты в pack8-core.js, вывод в pack8.js.
"""
from html import escape as e

import pack4
import pack6
from pack2 import field, out_box, seg, ticks
from pack3 import area, block, err
from pack4 import hero, rep
from pack6 import RES, how

_F = {'extended': 'ex', 'batch': 'ba', 'heartbeat': 'hb', 'compliance': 'cp', 'compliance-152': 'fz', 'ai-visibility': 'av', 'accessibility': 'ac', 'attack-surface': 'as'}
KEYS = list(_F)
IC = {'ok': 'circle-check', 'bad': 'octagon-x', 'warn': 'alert-triangle', 'info': 'circle-help'}
D = lambda x: f' aria-describedby="{x}"'
mine = pack6.mine


def form(t, tt, url):
    """Расписание и время работы: два поля, затем кнопка. У полей нет name: ввод не попадет в адрес, даже если скрипт не загрузился."""
    if t['own']['kind'] != 'beat':
        return pack6.form(t, tt, url)
    o, x = t['own'], 'autocomplete="off" autocapitalize="off" spellcheck="false" required aria-describedby="chk-hint chk-err"'
    ex = ''.join(f'<li><button type="button" class="ex" data-ex1="{e(v)}" data-ex1r="{e(r)}">{e(n)}</button></li>' for n, v, r in o['ex'])
    return f'''<form class="chk chk--pair" id="check" action="{e(url)}" method="get" novalidate data-own="beat" data-to="{o['to']}" data-to2="{o['to2']}">
        <div class="pr7"><p class="tin"><label for="own-in">{e(t['f_l'])}</label><input class="chk__in" id="own-in" type="text" maxlength="500" value="{e(o['v'])}" {x}></p>
          <p class="tin"><label for="own-in2">{e(o['l2'])}</label><input class="chk__in" id="own-in2" type="text" inputmode="numeric" maxlength="4" value="{e(o['v2'])}" {x}></p>
          <button class="btn btn--primary btn--lg" type="submit">{sm(t['icon'])}<span>{e(t['btn'])}</span></button></div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(o['err'])}"></p>
        <div class="chips"><span>{e(o['ex_l'])}</span><ul>{ex}</ul></div>
        <p class="chk__hint" id="chk-hint">{e(t['hint'])}</p>
      </form>'''


def more(html, t):
    """Заголовки и тело запроса: свернуты, чтобы первый экран остался прежним. Без name: ключи не попадут в адрес страницы."""
    b = t['body8']
    f = lambda i, l, p: f'<p class="tin"><label for="{i}">{e(l)}</label><textarea id="{i}" class="p3a" rows="3" maxlength="65536" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{e(p)}"></textarea></p>'
    d = f'<details class="mr8"><summary>{e(b["l"])}{sm("chevron-down")}</summary><div>{f("rq8-h", b["h"], b["hp"])}{f("rq8-b", b["b"], b["bp"])}</div></details>'
    return html.replace('<p class="chk__err" id="chk-err"', d + '<p class="chk__err" id="chk-err"', 1)


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico', 'copybtn')})


# ── кирпичи ──
def rq8(x):
    """Запрос и ответ друг под другом, как в терминале."""
    a, sent, b, got = x
    return f'<div class="rq8"><p>{sm("send")}{e(a)}</p><pre tabindex="0">{e(sent)}</pre><p>{sm("arrow-right")}{e(b)}</p><pre tabindex="0">{e(got)}</pre></div>'


def grp8(rows):
    """Неполадки по причинам: причина и адреса под ней."""
    return '<ul class="gp8">' + ''.join(f'<li class="gp8--{k}">{sm(IC[k])}<div><b>{e(h)}</b>{"".join(f"<code>{e(u)}</code>" for u in us)}{"".join(f"<span>{e(x)}</span>" for x in fix)}</div></li>' for k, h, us, *fix in rows) + '</ul>'


def hb8(x):
    """Запуски по дням: высота — время работы, пустой столбец — запуска не было."""
    runs, a, b, cap = x
    top, w = max(n for _, n in runs), 20
    r = ''.join(f'<rect class="hb8--{k}" x="{i * w + 3}" y="{4 if k == "bad" else 64 - n / top * 56:.1f}" width="14" height="{60 if k == "bad" else n / top * 56:.1f}" rx="3"/>' for i, (k, n) in enumerate(runs))
    return f'<figure class="hb8"><svg viewBox="0 0 {len(runs) * w} 66" aria-hidden="true">{r}</svg><p aria-hidden="true"><span>{e(a)}</span><span>{e(b)}</span></p><figcaption>{e(cap)}</figcaption></figure>'


CI = {'bad': 'octagon-x', 'ok': 'check', 'off': 'lock'}


def co8(x):
    """Три захода с разным ответом на баннер: строка на сервис."""
    h, cols, rows = x
    body = ''.join(f'<tr><th scope="row">{e(n)}</th>' + ''.join(f'<td class="co8--{k}">{sm(CI[k])}<span>{e(v)}</span></td>' for k, v in cells) + '</tr>' for n, cells in rows)
    return f'<table class="co8"><thead><tr><th scope="col">{e(h)}</th>{"".join(f"<th scope=\"col\">{e(c)}</th>" for c in cols)}</tr></thead><tbody>{body}</tbody></table>'


def fz8(groups):
    """Требования закона: что видно снаружи и что знает только владелец."""
    ic = IC | {'ask': 'user'}
    li = lambda k, n, law, v: f'<li class="fz8--{k}">{sm(ic[k])}<div><b>{e(n)}</b><small>{e(law)}</small></div><span>{e(v)}</span></li>'
    return ''.join(f'<p class="fz8h">{e(h)}</p><ul class="fz8">{"".join(li(*r) for r in rows)}</ul>' for h, rows in groups)


def av8(x):
    """Кого назвал ИИ на каждый вопрос, по порядку в ответе."""
    you, none, rows = x
    def one(q, ns):
        me = you in ns
        chips = ''.join(f'<li{" class=av8--me" if n == you else ""}>{e(n)}</li>' for n in ns)
        return f'<li><b>{e(q)}</b><ol>{chips}</ol>' + ('' if me else f'<span>{sm("x")}{e(none)}</span>') + '</li>'
    return f'<ul class="av8">{"".join(one(*r) for r in rows)}</ul>'


def ac8(x):
    """Схема страницы с метками ошибок и список к ней: номер метки = номер строки."""
    alt, rows = x
    box = lambda x, y, w, h, c='': f'<rect{f" class={c}" if c else ""} x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>'
    pin = lambda n, x, y, k: f'<g class="ac8p ac8p--{k}"><circle cx="{x}" cy="{y}" r="10"/><text x="{x}" y="{y + 4}">{n}</text></g>'
    art = box(0, 0, 320, 132, 'ac8b') + box(12, 10, 60, 8) + box(236, 10, 72, 8)
    art += ''.join(box(12 + i * 62, 30, 54, 44, 'ac8f') + box(12 + i * 62, 80, 40, 5) + box(12 + i * 62, 90, 26, 6, 'ac8d') for i in range(3))
    art += ''.join(box(212, 32 + i * 22, 96, 15, 'ac8i') for i in range(3)) + box(212, 100, 60, 18, 'ac8a')
    art += pin(1, 212, 39, rows[0][0]) + pin(2, 66, 34, rows[1][0]) + pin(3, 46, 106, rows[2][0])
    li = ''.join(f'<li class="ac8--{k}"><b>{e(n)}</b><span>{e(v)}</span></li>' for k, n, v in rows)
    return f'<div class="ac8"><svg viewBox="0 0 320 132" role="img" aria-label="{e(alt)}">{art}</svg><ol>{li}</ol></div>'


def as8(rows):
    """Хосты по срочности: имя, открытые порты и причина."""
    ic = IC | {'off': 'lock'}
    ports = lambda ps: f'<ul>{"".join(f"<li class=as8p--{k}>{e(n)}</li>" for k, n in ps)}</ul>' if ps else ''
    return '<ul class="as8">' + ''.join(f'<li class="as8--{k}">{sm(ic[k])}<div><b>{e(h)}</b><span>{e(w)}</span></div>{ports(ps)}</li>' for k, h, ps, w in rows) + '</ul>'


pack4.KIND.update(rq8=rq8, grp8=grp8, hb8=hb8, co8=co8, fz8=fz8, av8=av8, ac8=ac8, as8=as8)


# ── рабочие блоки ──
def _ex(c, to):
    return f'<div class="chips ch6"><span>{e(c["exl"])}</span><ul>' + ''.join(f'<li><button type="button" class="ex" data-put="{to}" data-text="{e(x)}">{e(n)}</button></li>' for n, x in c['ex']) + '</ul></div>'


def sig_ex(t, s):
    c = t['exx']
    q = area('ex-v', c['l'], c['v'], 7, D('ex-e'), 200000).replace('wrap="off"', 'wrap="soft"') + err('ex-e') + _ex(c, 'ex-v') + how(c) + RES(c['res'], '<p class="p5s" data-p></p>')
    keep = f'<label class="tk b64"><input type="checkbox" data-keep><span><b>{e(c["keep"])}</b></span></label>'
    return block('exx', c, q, out_box(c, 'ex-out', s, seg('exs', c['s'], c['ss'], 'p3v'), keep))


def sig_ba(t, s):
    c = t['bax']
    q = area('ba-v', c['l'], c['v'], 10, D('ba-e'), 2000000) + err('ba-e') + seg('baz', c['z'], c['zs']) + how(c)
    return block('bax', c, q, out_box(c, 'ba-out', s, RES(c['res'], '<p class="p5s" data-p></p>') + seg('bas', c['s'], c['ss'], 'p3v')))


def sig_hb(t, s):
    c = t['hbx']
    q = field('hb-v', c['l'], c['v'], 'text', 'maxlength="500"' + D('hb-e')) + field('hb-r', c['r'], c['rv'], 'text', 'inputmode="numeric" maxlength="4"' + D('hb-e')) + field('hb-c', c['c'], c['cv'], 'text', 'maxlength="500"') + err('hb-e') + how(c) + RES(c['res'], '<ol class="tl4" data-tl></ol>')
    return block('hbx', c, q, out_box(c, 'hb-out', s, seg('hbs', c['s'], c['ss'], 'p3v')))


def sig_cp(t, s):
    c = t['cpx']
    q = area('cp-v', c['l'], c['v'], 10, D('cp-e'), 2000000) + err('cp-e') + how(c)
    return block('cpx', c, q, out_box(c, 'cp-out', s, RES(c['res']) + seg('cps', c['s'], c['ss'], 'p3v')))


def sig_fz(t, s):
    c = t['fzx']
    q = seg('fzw', c['w'], c['ws']) + f'<fieldset class="fz8q"><legend>{e(c["l"])}</legend>{ticks(c["q"], "data-fq")}</fieldset>' + field('fz-n', c['n'], c['nv'], 'text', 'maxlength="300"') + field('fz-m', c['m'], c['mv'], 'text', 'inputmode="email" maxlength="200"') + field('fz-d', c['d'], c['dv'], 'text', 'maxlength="300"')
    return block('fzx', c, q, out_box(c, 'fz-out', s, RES(c['res'], '<p class="p5s" data-p></p>') + seg('fzs', c['s'], c['ss'], 'p3v')))


def sig_av(t, s):
    c = t['avx']
    q = field('av-b', c['b'], c['bv'], 'text', 'maxlength="100"' + D('av-e')) + field('av-r', c['r'], c['rv'], 'text', 'maxlength="500"') + field('av-n', c['n'], c['nv'], 'text', 'maxlength="150"') + field('av-u', c['u'], c['uv'], 'text', 'inputmode="url" maxlength="253"') + area('av-v', c['l'], c['v'], 9, D('av-e'), 200000).replace('wrap="off"', 'wrap="soft"') + err('av-e') + how(c)
    return block('avx', c, q, out_box(c, 'av-out', s, RES(c['res'], '<p class="p5s" data-p></p><ul class="mo7" data-bars></ul>') + seg('avs', c['s'], c['ss'], 'p3v')))



def sig_ac(t, s):
    c = t['acx']
    col = lambda i, l, v: f'<div class="ac8c">{field(i, l, v, "text", "maxlength=30" + D("ac-ce"))}<input type="color" id="{i}p" value="{e(v)}" aria-label="{e(c["pick"].format(x=l.lower()))}"></div>'
    pv = f'<div class="ac8v" data-pv><p><span>{e(c["was"])}</span><b>{e(c["smp"])}</b></p><p><span>{e(c["new"])}</span><b>{e(c["smp"])}</b></p></div>'
    q = f'<div class="ac8q">{col("ac-f", c["f"], c["fv"])}{col("ac-b", c["b"], c["bv"])}</div>' + err('ac-ce') + seg('acz', c['z'], c['zs']) + pv + area('ac-v', c['l'], c['v'], 9, D('ac-e'), 2000000) + err('ac-e') + how(c) + RES(c['res'])
    return block('acx', c, q, out_box(c, 'ac-out', s, '<div aria-live="polite" class="ac8r"><p class="p2r h6r" data-c></p><p class="p5s" data-cp></p></div>' + seg('acs', c['s'], c['ss'], 'p3v')))


def sig_as(t, s):
    c = t['asx']
    q = field('as-d', c['d'], c['dv'], 'text', 'inputmode="url" maxlength="253"' + D('as-e')) + area('as-v', c['l'], c['v'], 11, D('as-e'), 500000) + err('as-e') + how(c) + RES(c['res'])
    return block('asx', c, q, out_box(c, 'as-out', s, seg('ass', c['s'], c['ss'], 'p3v')))


R = {k: (hero, rep, globals()[f'sig_{v}']) for k, v in _F.items()}
