"""Шестнадцатый пакет: проверка доступности сайта из 8 городов (availability).

Первый экран и отчет собирает pack4 (hero, rep); здесь список городов, карта и разбор «где открывается, а где нет».
Расчет причины в pack16-core.js, вывод и ход проверки по городам в pack16.js. Города и их порядок только в p16_av.CITY.
"""
from html import escape as e

import pack4
from geo16 import LAND, XY
from p16_av import CITY
from pack2 import field, out_box, seg
from pack3 import block, err
from pack4 import hero, rep
from pack6 import RES

KEYS = ['availability']
IC = {'ok': 'circle-check', 'bad': 'octagon-x', 'warn': 'alert-triangle'}


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico')})


def ct16(x):
    """Города по одному в строке: значок, время полосой, код. rows: (вид, город, мс, подпись времени, код, слово)."""
    top = max(r[2] for r in x)
    li = ''.join(f'<li class="ct16--{k}">{sm(IC[k])}<b>{e(n)}</b><svg viewBox="0 0 100 6" preserveAspectRatio="none" aria-hidden="true"><rect class="ct16__t" width="100" height="6"/><rect class="ct16__f" width="{v / top * 100:.1f}" height="6"/></svg><span class="ct16__m">{e(m)}</span><span class="ct16__c"><span class="sr">{e(w)}, </span>{e(c)}</span></li>' for k, n, v, m, c, w in x)
    return f'<ul class="ct16">{li}</ul>'


def mp16(x):
    """Карта: круг — открылся, ромб — отказ. Подписи рядом с точками, тот же список есть текстом в таблице."""
    label, rows, leg = x
    pt = ''
    for (_c, _n, lat, lon, dx, dy, anc), (k, name) in zip(CITY, rows):
        cx, cy = XY(lat, lon)
        mark = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6"/>' if k == 'ok' else f'<rect x="{cx - 3.4:.1f}" y="{cy - 3.4:.1f}" width="6.8" height="6.8" transform="rotate(45 {cx:.1f} {cy:.1f})"/>'
        pt += f'<g class="mp16--{k}">{mark}<text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anc}">{e(name)}</text></g>'
    lg = ''.join(f'<li><i class="mp16__k mp16__k--{k}" aria-hidden="true"></i>{e(n)}</li>' for k, n in leg)
    return f'<div class="mp16"><svg viewBox="8 0 352 134" role="img" aria-label="{e(label)}"><path d="{LAND}"/>{pt}</svg><ul class="lgd">{lg}</ul></div>'


pack4.KIND.update(ct16=ct16, mp16=mp16)


def sig_av(t, s):
    c = t['avx']
    opt = lambda cur: ''.join(f'<option value="{v}"{" selected" if v == cur else ""}>{e(n)}</option>' for v, n in c['st'])
    li = ''.join(f'<li class="tin"><label for="av-{k}">{e(n)}</label><select id="av-{k}" data-city="{k}">{opt(cur)}</select></li>' for (k, *_), n, cur in zip(CITY, c['names'], c['cur']))
    q = field('av-h', c['h'], t['host'], 'text', 'inputmode="url" maxlength="253" aria-describedby="av-e"') + err('av-e') + seg('avp', c['p'], c['ps'], 'p3v') + f'<fieldset class="av16"><legend>{e(c["l"])}</legend><ul>{li}</ul></fieldset>'
    return block('avx', c, q, out_box(c, 'av-out', s, RES(c['res'], '<p class="p5s" data-p></p>') + seg('avs', c['s'], c['ss'], 'p3v')))


R = {'availability': (hero, rep, sig_av)}
