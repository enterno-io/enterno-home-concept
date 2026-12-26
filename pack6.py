"""Шестой пакет страниц инструментов: cookie, cors, mixed-content, email-header, smtp-test, dkim, og-preview, jwt.

Первый экран и отчет собирает pack4 (hero, rep); здесь новые кирпичи, форма без домена и рабочие блоки.
Письмо, ключ DKIM и токен домен страницы не проверяют (t['own']): после кнопки пример справа сменяется карточкой с ответом (mine).
Расчеты в pack6-core.js, вывод в pack6.js.
"""
from html import escape as e

import pack4
from pack2 import field, out_box, seg, st, ticks
from pack3 import area, block, err
from pack4 import hero, rep

_F = {'cookie': 'ck', 'cors': 'co', 'mixed-content': 'mx', 'email-header': 'ml', 'smtp-test': 'sm', 'dkim': 'dk', 'og-preview': 'og', 'jwt': 'jw'}
KEYS = list(_F)
IC = {'ok': 'circle-check', 'bad': 'octagon-x', 'warn': 'alert-triangle', 'off': 'minus', 'info': 'minus'}


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico', 'copybtn')})


# ── кирпичи ──
def passport(rows):
    """Паспорт cookie: строка на cookie, столбец на атрибут защиты."""
    ru = any('а' <= c <= 'я' for r in rows for c in r[1])
    word = dict(ok='есть', bad='нет', info='не нужен') if ru else dict(ok='set', bad='missing', info='not needed')
    cell = lambda k: f'<td class="ck6--{k}">{sm(IC[k])}<span>{word[k]}</span></td>'
    body = ''.join(f'<tr><th scope="row"><code>{e(n)}</code><small>{e(p)}</small></th>{"".join(map(cell, ks.split()))}</tr>' for n, p, ks in rows)
    return f'<table class="ck6"><thead><tr><th scope="col">Cookie</th><th scope="col">Secure</th><th scope="col">HttpOnly</th><th scope="col">SameSite</th></tr></thead><tbody>{body}</tbody></table>'


def path6(rows):
    """Проверка по шагам: на отказе линия обрывается."""
    return '<ol class="pa6">' + ''.join(f'<li class="pa6--{k}">{sm(IC[k])}<div><b>{e(h)}</b><span>{e(p)}</span></div></li>' for k, h, p in rows) + '</ol>'


def page6(rows):
    """Схема страницы: чего не хватает у посетителя."""
    ru = any('а' <= c <= 'я' for r in rows for c in r[2])
    word = dict(bad='заблокировано', up='откроет сам') if ru else dict(bad='blocked', up='fixed by browser')
    return '<ul class="pg6">' + ''.join(f'<li class="pg6--{k} pg6--{t}"><code>{e(t)}</code><b>{e(x)}</b><span>{sm(IC["bad" if k == "bad" else "warn"])}{word[k]}</span></li>' for k, t, x in rows) + '</ul>'


def auth6(rows):
    return '<ul class="au6">' + ''.join(f'<li class="au6--{k}"><b>{e(n)}</b>{st(k, x)}</li>' for k, n, x in rows) + '</ul>'


def route6(rows):
    top = max(n for *_, n, _ in rows) or 1
    return '<ol class="rt6">' + ''.join(f'<li class="rt6__i{" is-slow" if slow else ""}"><b>{e(h)}</b><span>{e(x)}</span><meter class="rt6__b" min="0" max="{top}" value="{n}" aria-hidden="true"></meter></li>' for h, x, n, slow in rows) + '</ol>'


def talk6(rows):
    """Разговор с почтовым сервером: наши команды справа, ответы слева."""
    return '<ol class="tk6">' + ''.join(f'<li class="tk6--{k}"><code>{e(x)}</code></li>' for k, x in rows) + '</ol>'


def keys6(rows):
    return '<ul class="ky6">' + ''.join(f'<li>{sm(ic)}<div><small>{e(w)}</small><code>{e(n)}</code><span>{e(p)}</span></div></li>' for ic, w, n, p in rows) + '</ul>'


PIC = '<svg viewBox="0 0 400 210" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect class="cd6__s" width="400" height="210"/><circle class="cd6__o" cx="292" cy="70" r="26"/><path class="cd6__g" d="M0 160Q90 120 190 150T400 136V210H0Z"/><rect class="cd6__f" x="70" y="18" width="260" height="174" rx="4"/><path class="cd6__m" d="M200 18V192M70 105H330"/></svg>'


def card6(c):
    """Карточка ссылки, как ее видят в чате."""
    pic = f'<div class="cd6__p">{PIC}</div>' if c['img'] else f'<div class="cd6__p cd6__p--no">{sm("alert-triangle")}<span>{e(c["no"])}</span></div>'
    cap = f'<figcaption>{e(c["cap"])}</figcaption>' if c['cap'] else ''
    return f'<figure class="cdw6"><div class="cd6"><div class="cd6__t"><small>{e(c["site"])}</small><b>{e(c["t"])}</b><span>{e(c["d"])}</span></div>{pic}</div>{cap}</figure>'


def token6(x):
    tok, parts = x
    s = [p if len(p) < 44 else p[:40] + '…' for p in tok.split('.')]
    li = ''.join(f'<li><i class="jd6--{i}" aria-hidden="true"></i><span>{e(n)}</span><b>{e(v)}</b></li>' for i, (n, v) in enumerate(parts))
    return f'<div class="to6"><p class="jp6">{".".join(f"<span class=\"jp6--{i}\">{e(p)}</span>" for i, p in enumerate(s))}</p><ul>{li}</ul></div>'


def life6(x):
    a, b, n = x
    return f'<div class="jb6 jb6--end"><meter min="0" max="100" value="100" aria-hidden="true"></meter><p><span>{e(a)}</span><span>{e(b)}</span></p><b>{e(n)}</b></div>'


pack4.KIND.update(passport=passport, path6=path6, page6=page6, auth6=auth6, route6=route6, talk6=talk6, keys6=keys6, card6=card6, token6=token6, life6=life6)


# ── первый экран без проверки адреса ──
def form(t, tt, url):
    o = t['own']
    kind, x = o['kind'], 'aria-describedby="chk-hint chk-err" autocomplete="off" autocapitalize="off" spellcheck="false" required'
    long = kind != 'dkim'
    # у текста нет name: письмо и токен не попадут в адрес, даже если скрипт не загрузился
    f = f'<textarea class="chk__in" id="own-in" rows="4" placeholder="{e(o["ph"])}" {x}></textarea>' if long else f'<input class="chk__in" id="own-in" type="text" inputmode="url" value="{e(o["v"])}" placeholder="{e(o["ph"])}" {x}>'
    ex = f'<div class="chips"><ul><li><button type="button" class="ex" data-fill="own-smp">{e(o["fill"])}</button></li></ul></div><pre id="own-smp" hidden>{e(o["sample"])}</pre>' if long else \
        f'<div class="chips"><span>{e(tt["ex_l"])}</span><ul>' + ''.join(f'<li><button type="button" class="ex" data-ex="{e(d)}">{e(d)}</button></li>' for d in o['ex']) + '</ul></div>'
    return f'''<form class="chk{" chk--area" if long else ""}" id="check" action="{e(url)}" method="get" novalidate data-own="{kind}" data-to="{o['to']}">
        <label class="chk__l" for="own-in">{e(t['f_l'])}</label>
        <div class="chk__row"><div class="chk__f">{"" if long else ico('globe', 'ico chk__ic')}{f}</div>
          <button class="btn btn--primary btn--lg" type="submit">{sm(t['icon'])}<span>{e(t['btn'])}</span></button></div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(o['err'])}"></p>
        {ex}
        <p class="chk__hint" id="chk-hint">{e(t['hint'])}</p>
      </form>'''


def mine(t, s, strip):
    """Карточка результата: после кнопки встает на место примера. Ответ берет из рабочего блока (#more), второго расчета нет."""
    c, kind, i = t['mine'], t['own']['kind'], 0 if t['ru'] else 1
    dl = f'<button type="button" class="btn btn--ghost" data-dl-own>{sm("download")}<span>{e(c["dl"])}</span></button>' if 'dl' in c else ''
    return f'''
    <div class="frame sx own own6 own--{kind}" id="mine" data-mine hidden>
      <div class="frame__bar"><span class="url sx__host">{sm(t['icon'])}<span data-in></span></span><span class="tag tag--new">{('Ваш результат', 'Your result')[i]}</span></div>
      <h2 class="own__h" id="own-h" tabindex="-1" aria-describedby="own-v own-s">{e(c['h'])}</h2>
      <p class="own__v" id="own-v"></p>
      <p class="own__s" id="own-s"></p>
      <div class="own__z" data-own-viz hidden></div>
      <ul class="own__r" data-rows></ul>
      <div class="own__b">{copybtn('own-t', dict(s, copy=c['copy']))}{dl}</div>
      <a class="sx__more" href="#more">{e(c['more'])}{sm('arrow-right')}</a>
      {strip}
      <pre id="own-t" hidden></pre>
    </div>'''


# ── рабочие блоки ──
how = lambda c: f'<p class="pl__note hw6">{e(c["how"])}</p>'
RES = lambda h, extra='': f'<div aria-live="polite"><h4 class="p2h">{e(h)}</h4><p class="p2r h6r" data-h></p>{extra}<ul class="rl6" data-l></ul></div>'
D = lambda x: f' aria-describedby="{x}"'


def sig_ck(t, s):
    c = t['ckx']
    return block('ckx', c, area('ck-v', c['l'], c['v'], 7, D('ck-e')) + err('ck-e') + how(c) + RES(c['res']), out_box(c, 'ck-out', s, seg('cks', c['s'], c['ss'], 'p3v')))


def sig_co(t, s):
    c = t['cox']
    q = field('co-o', c['o'], f'https://app.{t["host"]}', 'text', 'inputmode="url" aria-describedby="co-e"') + seg('com', c['m'], c['ms'], 'p3v') + f'<fieldset class="tfs"><legend>{e(c["more"])}</legend>{ticks(c["opts"], "data-co")}</fieldset>' + \
        field('co-h', c['h'], '', 'text', 'placeholder="x-request-id" maxlength="200" aria-describedby="co-e"') + err('co-e') + area('co-v', c['l'], c['v'], 6) + how(c) + RES(c['res'])
    return block('cox', c, q, out_box(c, 'co-out', s, seg('cos', c['s'], [('nginx', 'nginx'), ('php', 'PHP')])))


def sig_mx(t, s):
    c = t['mxx']
    return block('mxx', c, area('mx-v', c['l'], c['v'], 8, D('mx-e'), 2000000) + err('mx-e') + how(c) + RES(c['res']), out_box(c, 'mx-out', s, seg('mxo', c['s'], c['ss'], 'p3v')))


def sig_ml(t, s):
    c = t['mlx']
    q = area('ml-v', c['l'], c['v'], 9, D('ml-e'), 200000) + err('ml-e') + how(c) + RES(c['res']) + f'<h4 class="p2h">{e(c["way"])}</h4><div data-route></div>'
    return block('mlx', c, q, out_box(c, 'ml-out', s))


def sig_sm(t, s):
    c = t['smx']
    ex = f'<div class="chips ch6"><span>{e(c["exl"])}</span><ul>' + ''.join(f'<li><button type="button" class="ex" data-put="sm-v" data-text="{e(x)}">{e(n)}</button></li>' for n, x in c['ex']) + '</ul></div>'
    q = area('sm-v', c['l'], c['v'], 4, D('sm-e'), 8000).replace('wrap="off"', 'wrap="soft"') + err('sm-e') + ex + how(c) + \
        f'<div aria-live="polite"><h4 class="p2h">{e(c["res"])}</h4><p class="p2r h6r" data-h></p><p class="p5s" data-who></p><h4 class="p2h">{e(c["do"])}</h4><ol class="do6" data-l></ol></div>'
    return block('smx', c, q, out_box(c, 'sm-out', s))


def sig_dk(t, s):
    c = t['dkx']
    q = field('dk-d', c['d'], t['host'], 'text', 'inputmode="url" aria-describedby="dk-e"') + field('dk-s', c['s'], c['sv'], 'text', 'maxlength="63" aria-describedby="dk-e"') + err('dk-e') + how(c) + seg('dkb', c['b'], c['bs'], 'p3v') + \
        f'<div aria-live="polite"><p class="p2r h6r" data-h></p><h4 class="p2h">{e(c["res"])}</h4><p class="nm6" data-name></p></div>' + \
        f'<p class="p5b"><button type="button" class="btn btn--primary btn--sm" data-dl>{sm("download")}<span>{e(c["dl"])}</span></button><button type="button" class="btn btn--ghost btn--sm" data-new>{sm("refresh-cw")}<span>{e(c["new"])}</span></button></p>' + \
        area('dk-c', c['cl'], '', 3, f' placeholder="{e(c["cph"])}" aria-describedby="dk-e2"').replace('wrap="off"', 'wrap="soft"') + err('dk-e2') + '<ul class="rl6" data-c aria-live="polite"></ul>'
    return block('dkx', c, q, out_box(c, 'dk-out', s, seg('dko', c['f'], c['fs'], 'p3v')))


def sig_og(t, s):
    c, h = t['ogx'], f'https://{t["host"]}/'
    pv = f'''<div class="cd6 cd6--live" data-pv data-net="chat"><div class="cd6__t"><small data-ph></small><b data-pt></b><span data-pd></span></div><div class="cd6__p"><img alt="" hidden><p class="cd6__n" data-np>{sm("camera")}<span>{e(c["np"])}</span></p></div></div>'''
    q = field('og-t', c['t'], c['tv'], 'text', 'maxlength="300"') + field('og-d', c['d'], c['dv'], 'text', 'maxlength="500"') + field('og-u', c['u'], h, 'text', 'inputmode="url"') + field('og-i', c['i'], h + 'og/cover.jpg', 'text', 'inputmode="url"') + \
        f'<p class="tin"><label for="og-f">{e(c["f"])}</label><input id="og-f" type="file" accept="image/*" aria-describedby="og-e"></p>' + err('og-e') + how(c) + area('og-v', c['v'], '', 3, f' placeholder="{e(c["vph"])}" aria-describedby="og-e2"', 2000000) + err('og-e2')
    # теги во всю ширину под парой карточек: в правой колонке они растягивали ее вдвое выше формы
    view = f'<div class="frame p2o">{seg("ogn", c["net"], c["ns"])}{pv}{RES(c["res"])}</div>'
    return block('ogx', c, q, view + out_box(c, 'og-out', s).replace('class="frame p2o"', 'class="frame p2o ogx__t"', 1))


def sig_jw(t, s):
    c = t['jwx']
    q = area('jw-t', c['t'], c['v'], 4, D('jw-e')).replace('wrap="off"', 'wrap="soft"') + err('jw-e') + '<p class="jp6" data-seg aria-hidden="true"></p>' + \
        area('jw-k', c['k'], '', 3, f' placeholder="{e(c["kph"])}"').replace('wrap="off"', 'wrap="soft"') + f'<label class="tk b64"><input type="checkbox" data-b64><span><b>{e(c["b64"])}</b></span></label>' + how(c) + \
        '<p class="p2r h6r sg6" data-sig role="status"></p>' + RES(c['res'], '<div data-viz></div>')
    return block('jwx', c, q, out_box(c, 'jw-out', s))


R = {k: (hero, rep, globals()[f'sig_{v}']) for k, v in _F.items()}
