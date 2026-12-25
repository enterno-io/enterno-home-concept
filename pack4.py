"""Четвертый пакет страниц инструментов: keywords, reverse-ip, abuse, ttl-calc, csp, asn, screenshot, tech-detect.

Первый экран и отчет собираются из одинаковых кирпичей: t['hero'] и t['cols'] перечисляют (вид, данные).
Своя разметка только у рабочих блоков (sig_). Тексты лежат в p4_*.py, раскладывает их pack4_data.py.
"""
from html import escape as e

from pack2 import field, note, out_box, seg, split, st, ticks, wide
from pack3 import area, block, err, para

_F = {'keywords': 'kw', 'reverse-ip': 'rip', 'abuse': 'abuse', 'ttl-calc': 'ttl', 'csp': 'csp', 'asn': 'asn', 'screenshot': 'shot', 'tech-detect': 'tech'}
KEYS = list(_F)


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico', 'bars', 'checks', 'facts', 'frame', 'table', 'hdr')})


# ── кирпичи ──
def words(rows):
    """Слова и сколько раз встретились: полоса относительно самого частого."""
    top = max(n for _, n, _ in rows)
    li = ''.join(f'<li><span>{e(w)}</span><svg viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true"><rect class="ho__t" width="100" height="8" rx="2"/><rect class="ho__f" width="{n / top * 100:.1f}" height="8" rx="2"/></svg><b>{n}</b><small>{e(p)}</small></li>' for w, n, p in rows)
    return f'<ul class="kwb">{li}</ul>'


def names(rows):
    return '<ul class="lk">' + ''.join(f'<li><code>{e(n)}</code>{f"<b>{e(x)}</b>" if k == "info" else st(k, x)}</li>' for k, n, x in rows) + '</ul>'


def codeb(x):
    return f'<div class="code p4c"><pre tabindex="0">{e(x)}</pre></div>'


def shots(rows):
    """Две рамки снимка: широкая и узкая. Рисунок условный, подписи настоящие."""
    r = lambda c, x, y, w, h, rx=2: f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
    big = r('sh-p', .5, .5, 159, 99, 5) + r('sh-a', 10, 10, 26, 5) + r('sh-b', 104, 10, 46, 5) + r('sh-a', 10, 28, 64, 8) + r('sh-b', 10, 42, 52, 4) + r('sh-b', 10, 50, 44, 4) + r('sh-c', 10, 62, 30, 10, 3) + r('sh-i', 88, 26, 62, 48, 3) + r('sh-w', 0, 84, 160, 16, 0) + r('sh-c', 126, 88, 26, 8, 2) + r('sh-b', 8, 90, 80, 4)
    sml = r('sh-p', .5, .5, 45, 99, 5) + r('sh-a', 6, 9, 16, 4) + r('sh-a', 6, 22, 32, 6) + r('sh-b', 6, 32, 28, 3) + r('sh-i', 6, 40, 34, 26, 3) + r('sh-w', 0, 74, 46, 26, 0) + r('sh-b', 6, 79, 34, 4) + r('sh-c', 6, 88, 20, 7, 2)
    fig = ''.join(f'<figure><svg viewBox="0 0 {w} 100" aria-hidden="true">{b}</svg><figcaption><b>{e(h)}</b><span>{e(p)}</span></figcaption></figure>' for (h, p), b, w in zip(rows, (big, sml), (160, 46)))
    return f'<div class="shs">{fig}</div>'


def line(rows):
    """События по порядку: (вид, когда, что)."""
    return '<ol class="tl4">' + ''.join(f'<li class="tl4--{k}"><b>{e(a)}</b><span>{e(b)}</span></li>' for k, a, b in rows) + '</ol>'


def conv(c):
    """Живой перевод секунд прямо на первом экране: за этим сюда чаще всего приходят."""
    return f'<div class="cv4" data-conv data-t="{e(c["u"])}">{field("cv-s", c["l"], "3600", "text", """inputmode="numeric" maxlength="10" """)}<p class="cv4__o" role="status" data-o></p></div>'


KIND = dict(facts=lambda x: facts(x), checks=lambda x: checks(x), note=lambda x: note(x), tip=lambda x: note(x, 'info'), words=words, names=names,
            p=lambda x: para(x), code=codeb, shots=shots, line=line, conv=conv, bars=lambda x: bars(x), split=lambda x: split(*x), h=lambda x: f'<p class="life__h p4h"><span>{e(x)}</span></p>')
draw = lambda parts: ''.join(KIND[k](v) for k, v in parts)


def hero(t, s):
    return draw(t['hero'])


def rep(t, s, link):
    """t['cols'] = (левая колонка, правая): в каждой карточки (заголовок, кирпичи). Затем таблицы t['wide'] во всю ширину."""
    side = lambda cs: ''.join(f'<div class="frame">{hdr(h, t if new else None)}{draw(ps)}</div>' for h, ps, new in ((*c, 0)[:3] for c in cs))
    return side(t['cols'][0]), side(t['cols'][1]), ''.join(wide(t, k) for k in t['wide'].split())


# ── рабочие блоки ──
LIVE = lambda h, cls='p3o': f'<div aria-live="polite"><h4 class="p2h">{e(h)}</h4><p class="p2r" data-h></p><ul class="{cls}" data-l></ul></div>'


def sig_kw(t, s):
    c = t['kwt']
    q = field('kw-q', c['q'], c['qv'], 'text', 'maxlength="120"') + area('kw-v', c['l'], c['v'], 11) + err('kw-e') + LIVE(c['res'])
    return block('kwt', c, q, out_box(c, 'kw-out', s))


def sig_rip(t, s):
    c = t['nbr']
    q = field('nb-ip', c['ip'], c['ipv'], 'text', 'inputmode="decimal" aria-describedby="nb-e"') + area('nb-l', c['l'], c['v'], 8) + seg('nbo', c['os'], [('sh', 'macOS, Linux'), ('ps', 'Windows')]) + err('nb-e')
    return block('nbr', c, q, out_box(c, 'nb-out', s, '<p class="p2p" data-h aria-live="polite"></p>'))


def sig_abuse(t, s):
    c = t['abz']
    q = seg('abc', c['case'], c['cases'], 'p3v') + field('ab-ip', c['ip'], c['ipv'], 'text', 'inputmode="decimal" aria-describedby="ab-e"') + err('ab-e') + LIVE(c['res'])
    return block('abz', c, q, out_box(c, 'ab-out', s))


def sig_ttl(t, s):
    c = t['ttp']
    q = seg('ttv', c['old'], c['olds']) + f'<div data-own hidden>{field("tt-s", c["own"], "7200", "text", """inputmode="numeric" maxlength="7" aria-describedby="tt-e" """)}</div>' + f'<p class="tin"><label for="tt-at">{e(c["at"])}</label><input id="tt-at" type="datetime-local" aria-describedby="tt-e"></p>' + err('tt-e') + f'<div aria-live="polite"><h4 class="p2h">{e(c["res"])}</h4><ol class="tl4" data-l></ol></div>'
    return block('ttp', c, q, out_box(c, 'tt-out', s))


def sig_csp(t, s):
    c = t['csb']
    q = f'<fieldset class="tfs"><legend>{e(c["l"])}</legend>{ticks(c["items"], "data-svc")}</fieldset>' + seg('csm', c['mode'], c['modes']) + seg('css', c['srv'], [('nginx', 'nginx'), ('apache', 'Apache'), ('php', 'PHP')])
    return block('csb', c, q, out_box(c, 'cs-out', s, '<p class="p2p" data-h aria-live="polite"></p>'))


def sig_asn(t, s):
    c = t['asq']
    q = field('as-n', c['n'], 'AS3333', 'text', 'maxlength="14" aria-describedby="as-e"') + seg('asf', c['fmt'], c['fmts']) + err('as-e') + LIVE(c['res'])
    return block('asq', c, q, out_box(c, 'as-out', s))


def sig_shot(t, s):
    c = t['sht']
    q = field('sh-u', c['u'], f'https://{t["host"]}/', 'text', 'inputmode="url" aria-describedby="sh-e"') + seg('shd', c['dev'], c['devs'], 'p3v') + seg('shf', c['area'], c['areas']) + f'<fieldset class="tfs"><legend>{e(c["more"])}</legend>{ticks(c["opts"], "data-op")}</fieldset>' + err('sh-e')
    return block('sht', c, q, out_box(c, 'sh-out', s, '<p class="p2p" data-h aria-live="polite"></p>'))


def sig_tech(t, s):
    c = t['hdx']
    q = area('hx-v', c['l'], c['v'], 9) + seg('hxs', c['srv'], [('nginx', 'nginx'), ('apache', 'Apache')]) + err('hx-e') + LIVE(c['res'])
    return block('hdx', c, q, out_box(c, 'hx-out', s))


R = {k: (hero, rep, globals()[f'sig_{v}']) for k, v in _F.items()}
