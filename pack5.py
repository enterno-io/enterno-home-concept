"""Пятый пакет страниц инструментов: uptime-calc, password-generator, protocol-test, ip-calc, schema-checker, api-latency, cron-tester, har.

Первый экран и отчет собирает pack4 (hero, rep); здесь один новый кирпич, своя форма и рабочие блоки.
Пять инструментов домен не принимают (t['own']): после кнопки пример справа сменяется карточкой с ответом (mine).
"""
from html import escape as e

import pack4
from pack2 import field, out_box, seg, ticks
from pack3 import area, block, err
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


def form(t, tt, url):
    """Форма первого экрана без домена."""
    o = t['own']
    kind, x = o['kind'], 'aria-describedby="chk-hint chk-err"'
    if kind == 'place':
        f = f'<select class="chk__in" id="own-in" {x}>' + ''.join(f'<option value="{e(a)}">{e(b)}</option>' for a, b in o['items']) + '</select>'
    elif kind == 'file':
        f = f'<input class="chk__in" id="own-in" type="file" accept=".har,application/json" {x} required>'
    else:
        f = f'<input class="chk__in" id="own-in" name="q" type="text" value="{e(o["v"])}" autocomplete="off" autocapitalize="off" spellcheck="false" {x} required>'
    ex = ''.join(f'<li><button type="button" class="ex" data-ex="{e(d)}">{e(d)}</button></li>' for d in o.get('ex', ()))
    chips = f'<div class="chips"><span>{e(tt["ex_l"])}</span><ul>{ex}</ul></div>' if ex else ''
    return f'''<form class="chk" id="check" action="{e(url)}" method="get" novalidate data-own="{kind}" data-to="{o['to']}">
        <label class="chk__l" for="own-in">{e(t['f_l'])}</label>
        <div class="chk__row"><div class="chk__f">{ico(t['icon'], 'ico chk__ic')}{f}</div>
          <button class="btn btn--primary btn--lg" type="submit">{sm(t['icon'])}<span>{e(t['btn'])}</span></button></div>
        <p class="chk__err" id="chk-err" role="alert" data-msg="{e(o['err'])}"></p>
        {chips}
        <p class="chk__hint" id="chk-hint">{e(t['hint'])}</p>
      </form>'''


def mine(t, s, strip):
    """Карточка результата: после кнопки встает на место примера. Числа берет из рабочего блока (#more), второго расчета нет."""
    c, kind, i = t['mine'], t['own']['kind'], 0 if t['ru'] else 1
    x = f' data-pw="{e(c["h"])}" data-rules="{e(c["rules"])}"' if kind == 'place' else ''
    cp = lambda x: copybtn(x, dict(s, copy=c['copy']))
    act = {'place': cp('own-v') + f'<button type="button" class="btn btn--ghost" data-again-own>{sm("refresh-cw")}<span>{e(t["pwx"]["new"])}</span></button>' if kind == 'place' else '',
           'pct': cp('own-t') if kind == 'pct' else '', 'net': cp('own-t') if kind == 'net' else '', 'cron': cp('own-t') if kind == 'cron' else '',
           'file': f'<button type="button" class="btn btn--primary" data-dl-own>{sm("download")}<span>{e(t["hrx"]["dl"])}</span></button>' if kind == 'file' else ''}[kind]
    return f'''
    <div class="frame sx own own--{kind}" id="mine" data-mine hidden>
      <div class="frame__bar"><span class="url sx__host">{sm(t['icon'])}<span data-in></span></span><span class="tag tag--new">{('Ваш результат', 'Your result')[i]}</span></div>
      <h2 class="own__h" id="own-h" tabindex="-1" aria-describedby="{"own-s" if kind == "place" else "own-v own-s"}"{x}>{e(c['h'])}</h2>
      <p class="own__v" id="own-v"></p>
      <p class="own__s" id="own-s"></p>
      <div class="own__b">{act}</div>
      <ul class="own__r" data-rows></ul>
      <a class="sx__more" href="#more">{e(c['more'])}{sm('arrow-right')}</a>
      {strip}
      <pre id="own-t" hidden></pre>
    </div>'''


# ── рабочие блоки ──
def sig_up(t, s):
    c = t['upx']
    q = field('up-p', c['p'], c['pv'], 'text', 'inputmode="decimal" maxlength="9" aria-describedby="up-e"') + seg('upd', c['d'], c['ds'], 'p3v') + area('up-l', c['l'], c['lv'], 3, ' aria-describedby="up-e" placeholder="38"') + field('up-c', c['c'], c['cv'], 'text', 'maxlength="200" aria-describedby="up-e" placeholder="99,9 99,9"') + err('up-e') + \
        f'<div aria-live="polite"><p class="p5v" data-big></p><p class="p5s" data-sub></p></div><dl class="p5t" data-tab></dl>' + LIVE(c['res'])
    return block('upx', c, q, out_box(c, 'up-out', s))


def sig_pw(t, s):
    c, x = t['pwx'], t['pwx']['txt']
    rng = f'<div class="pwl"><p class="tin"><label for="pw-n">{e(x["len"])}</label><input id="pw-n" type="text" value="24" autocomplete="off" inputmode="numeric" maxlength="3" aria-describedby="pw-e"></p><input class="pwl__r" type="range" min="15" max="64" value="24" aria-labelledby="pw-nl" data-r><span class="sr" id="pw-nl">{e(x["len"])}</span></div>'
    q = seg('pwp', c['pl'], c['pls'], 'p3v') + rng + err('pw-e') + f'<label class="tk pws"><input type="checkbox" data-sym checked><span><b>{e(c["sym"])}</b></span></label>' + \
        f'<h4 class="p2h">{e(c["res"])}</h4><div class="pwm" data-lvl="0">{"<i></i>" * 4}</div><p class="p2r" data-h></p><p class="p5s" data-crack></p><ul class="p3o" data-l></ul><p class="sr" role="status" data-say></p>' + \
        f'<p class="p5b"><button type="button" class="btn btn--ghost btn--sm" data-new>{sm("refresh-cw")}<span>{e(c["new"])}</span></button></p>'
    return block('pwx', c, q, out_box(c, 'pw-out', s))


def sig_pr(t, s):
    c = t['prx']
    q = field('pr-d', c['d'], t['host'], 'text', 'inputmode="url" aria-describedby="pr-e"') + seg('prs', c['s'], c['ss'], 'p3v') + f'<fieldset class="tfs"><legend>{e(c["more"])}</legend>{ticks(c["opts"], "data-h3")}</fieldset>' + err('pr-e') + LIVE(c['res'])
    return block('prx', c, q, out_box(c, 'pr-out', s))


def sig_ip(t, s):
    c = t['ipx']
    q = field('ip-q', c['q'], '192.168.1.0/24', 'text', 'maxlength="60" aria-describedby="ip-e"') + field('ip-n', c['n'], '50', 'text', 'inputmode="numeric" maxlength="8" aria-describedby="ip-e"') + seg('ipo', c['o'], c['os'], 'p3v') + err('ip-e') + \
        f'<div aria-live="polite"><h4 class="p2h">{e(c["res"])}</h4><p class="p5v" data-big></p><p class="p5s" data-h></p></div><div class="ipb" data-bits aria-hidden="true">{"<i></i>" * 32}</div><p class="p5s" data-bt></p><ul class="p3o" data-l></ul>'
    return block('ipx', c, q, out_box(c, 'ip-out', s))


def sig_sc(t, s):
    c = t['scx']
    return block('scx', c, area('sc-v', c['l'], c['v'], 14, ' aria-describedby="sc-e"', 2000000) + err('sc-e') + LIVE(c['res']), out_box(c, 'sc-out', s))


def sig_al(t, s):
    c = t['alx']
    q = field('al-u', c['u'], f'https://api.{t["host"]}/v1/orders', 'text', 'inputmode="url" aria-describedby="al-e"') + field('al-n', c['n'], '20', 'text', 'inputmode="numeric" maxlength="3" aria-describedby="al-e"') + f'<fieldset class="tfs"><legend>{e(c["more"])}</legend>{ticks(c["opts"], "data-tok")}</fieldset>' + err('al-e') + area('al-v', c['l'], c['v'], 6, ' aria-describedby="al-e2"') + err('al-e2') + LIVE(c['res'])
    return block('alx', c, q, out_box(c, 'al-out', s))


def sig_cr(t, s):
    c = t['crx']
    fs = '<ol class="crf" id="cr-fs">' + ''.join(f'<li>{e(x)}</li>' for x in c['txt']['f']) + '</ol>'
    tz = f'<p class="tin"><label for="cr-z">{e(c["z"])}</label><select id="cr-z">' + ''.join(f'<option value="{a}">{e(b)}</option>' for a, b in c['zs']) + '</select></p>'
    q = seg('crw', c['w'], c['ws'], 'p3v') + field('cr-e', c['e'], '30 2 * * *', 'text', 'maxlength="120" aria-describedby="cr-e2 cr-fs"') + fs + tz + field('cr-c', c['c'], '/opt/shop/backup.sh', 'text', 'maxlength="120" aria-describedby="cr-e2"') + err('cr-e2') + \
        f'<div aria-live="polite"><p class="p5v p5v--t" data-big></p><p class="p5s" data-h></p></div><h4 class="p2h">{e(c["res"])}</h4><ul class="p3o" data-l></ul>'
    return block('crx', c, q, out_box(c, 'cr-out', s))


def sig_hr(t, s):
    c = t['hrx']
    q = f'<label class="drop" for="hr-f" data-drop>{sm("file-code")}<b>{e(c["drop"])}</b><small>{e(t["hint"])}</small><input id="hr-f" type="file" accept=".har,application/json" aria-describedby="hr-e"></label>' + err('hr-e') + \
        f'<div aria-live="polite"><p class="p5s" data-name></p><p class="p5v p5v--t" data-h></p><ul class="p3o" data-l></ul></div>' + \
        f'<p class="p5b"><button type="button" class="btn btn--primary btn--sm" data-dl>{sm("download")}<span>{e(c["dl"])}</span></button><button type="button" class="btn btn--ghost btn--sm" data-sample>{sm("refresh-cw")}<span>{e(c["sm"])}</span></button></p>'
    return block('hrx', c, q, out_box(c, 'hr-out', s))


R = {k: (hero, rep, globals()[f'sig_{v}']) for k, v in _F.items()}
