"""Третий пакет страниц инструментов: ip, subdomain-enum, http-status, mx-lookup, traceroute, cms, robots-checker, ai-check.

Разметка первого экрана, отчета и рабочего блока. Тексты лежат в p3_*.py, раскладывает их pack3_data.py.
Мелкие детали (статус, таблица, поле, переключатель, блок с кодом) общие со вторым пакетом.
"""
import json
from html import escape as e

from pack2 import field, note, out_box, rows_t, seg, split, st, ticks, wide

_F = {'ip': 'ip', 'subdomain-enum': 'subs', 'http-status': 'status', 'mx-lookup': 'mx', 'traceroute': 'trace', 'cms': 'cms', 'robots-checker': 'robots', 'ai-check': 'ai'}
KEYS = list(_F)


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico', 'bars', 'checks', 'facts', 'frame', 'table', 'hdr')})


def data(x):
    return e(json.dumps(x, ensure_ascii=False))


def para(x):
    return f'<p class="rp__conn">{e(x)}</p>'


def area(i, label, val, rows, extra='', mx=20000):
    return f'<p class="tin"><label for="{i}">{e(label)}</label><textarea id="{i}" class="p3a" rows="{rows}" maxlength="{mx}" autocomplete="off" autocapitalize="off" spellcheck="false" wrap="off"{extra}>{e(val)}</textarea></p>'


def err(i):
    return f'<p class="chk__err" id="{i}" role="status"></p>'


def block(name, c, q, out):
    return f'<div class="tcalc p2" data-{name} data-t="{data(c["txt"])}"><div class="frame p2q">{q}</div>{out}</div>'


# ── первые экраны ──
def hero_ip(t, s):
    return facts(t['herof']) + checks(t['heroc'])


def hero_subs(t, s):
    return '<ul class="lk">' + ''.join(f'<li><code>{e(n)}</code>{st(k, x)}</li>' for k, n, x in t['hsub']) + '</ul>'


def hero_status(t, s):
    return facts(t['herof']) + note(t['hero_n'])


def hero_mx(t, s):
    return '<ol class="hps hps--s">' + ''.join(f'<li class="hp hp--ok"><span class="hp__c">{e(p)}</span><code>{e(n)}</code><span class="hp__t">{e(x)}</span></li>' for p, n, x in t['hmx']) + '</ol>' + checks(t['heroc'])


def hops(t):
    num = lambda v: float(v.replace(',', '.'))
    top = max(num(v) for _, _, v, _ in t['hops'] if v)
    li = ''
    for n, a, v, k in t['hops']:
        w = max(num(v) / top * 100, 1.5) if v else 0
        li += f'<li class="ho ho--{k}"><span class="ho__n">{n}</span><code>{e(a)}</code><svg viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true"><rect class="ho__t" width="100" height="8" rx="2"/>' + (f'<rect class="ho__f" width="{w:.1f}" height="8" rx="2"/>' if v else '') + f'</svg><b>{e(v if t["ru"] else v.replace(",", ".")) if v else e(t["hops_no"])}</b></li>'
    return f'<ol class="hos">{li}</ol>'


def hero_trace(t, s):
    return f'<p class="life__h"><span>{e(t["hops_h"])}</span></p>' + hops(t) + note(t['hero_n'], 'info')


def stack(t):
    return '<ul class="stk">' + ''.join(f'<li><span class="stk__i">{ico(i)}</span><span>{e(n)}</span><b>{e(v)}</b></li>' for i, n, v in t['stack']) + '</ul>'


def hero_cms(t, s):
    return stack(t) + note(t['hero_n'])


def hero_robots(t, s):
    rows = [(f'<code>{e(n)}</code>', st(*a), st(*b)) for n, a, b in t['bots']]
    return table(t['bots_h'], t['bots_c'], rows, 'p2t p3b') + note(t['hero_n'])


def hero_ai(t, s):
    return bars(t['parts']) + note(t['hero_n'], 'info')


# ── отчеты: (левая колонка, правая колонка, блоки во всю ширину) ──
def rep_ip(t, s, link):
    return frame(t['own_h'], facts(t['ownf'])), frame(t['net_h'], checks(t['net']) + para(t['net_p'])), wide(t, 'conf')


def rep_subs(t, s, link):
    return frame(t['sum_h'], split(t['split'], t['split_h']) + para(t['sum_p'])), frame(t['src_h'], checks(t['src'])), wide(t, 'names') + wide(t, 'hosts')


def rep_status(t, s, link):
    return frame(t['ans_h'], facts(t['ansf'])), frame(t['who_h'], checks(t['who'])), wide(t, 'way') + wide(t, 'cls')


def rep_mx(t, s, link):
    li = ''.join(f'<li><span class="pth__i pth__i--{k}">{ico(i)}</span><div><b>{e(h)}</b><span>{e(p)}</span></div></li>' for k, i, h, p in t['ord'])
    return frame(t['ord_h'], f'<ol class="pth">{li}</ol>'), frame(t['def_h'], checks(t['deff']) + para(t['def_p'])), wide(t, 'srv') + wide(t, 'svc')


def rep_trace(t, s, link):
    return frame(t['hops_h'], hops(t)), frame(t['read_h'], checks(t['read'])) + frame(t['sum_h'], facts(t['sumf'])), wide(t, 'nets') + wide(t, 'tab')


def rep_cms(t, s, link):
    miss = f'<div class="frame">{hdr(t["miss_h"], t)}{facts(t["miss"])}{para(t["miss_p"])}</div>'
    sgn = f'<div class="frame">{hdr(t["sgn_h"], t)}{checks(t["sgn"])}</div>'
    return frame(t['stk_h'], stack(t)), sgn, miss + wide(t, 'vis')


def rep_robots(t, s, link):
    return frame(t['file_h'], facts(t['filef'])), frame(t['warn_h'], checks(t['warns'])), wide(t, 'bt')


def rep_ai(t, s, link):
    top = ''.join(f'<li><b>{e(h)}</b><span class="p3n">{e(v)}</span><small>{e(p)}</small></li>' for h, v, p in t['top'])
    top = f'<div class="frame">{hdr(t["top_h"], t)}<ol class="p3t">{top}</ol></div>'
    return frame(t['bal_h'], bars(t['parts']) + para(t['bal_p'])) + top, frame(t['cit_h'], checks(t['cit']) + para(t['cit_p'])), wide(t, 'need')


# ── рабочие блоки ──
def sig_ip(t, s):
    c = t['acl']
    q = field('ac-ip', c['ip'], dict(t['herof']).get(c['adr'], ''), 'text', 'placeholder="8.8.8.8" data-demo inputmode="decimal" aria-describedby="ac-e"') + err('ac-e') + seg('aca', c['act'], [('deny', c['deny']), ('allow', c['allow'])]) + seg('acn', c['net'], [('32', c['n32']), ('24', c['n24'])]) + seg('acs', c['srv'], [('nginx', 'nginx'), ('Apache', 'Apache'), ('ufw', 'ufw')])
    return block('acl', c, q, out_box(c, 'ac-out', s, '<p class="p2p" data-r></p>'))


def sig_subs(t, s):
    c = t['inv']
    q = area('iv-l', c['l'], c['v'], 9) + err('iv-e') + f'<div aria-live="polite"><h4 class="p2h">{e(c["out"])}</h4><ul class="p3g" data-l></ul></div>'
    return block('inv', c, q, out_box(c, 'iv-out', s))


def sig_status(t, s):
    c = t['sel']
    q = seg('scw', c['l'], c['items'], 'p3v') + seg('scs', c['srv'], [('nginx', 'nginx'), ('php', 'PHP')])
    lead = f'<div aria-live="polite"><p class="mos__l p3m">{e(c["code"])}</p><p class="p2r" data-h></p><p class="p2p" data-p></p></div>'
    return block('sel', c, q, out_box(c, 'sc-out', s, lead))


def sig_mx(t, s):
    c = t['mxb']
    q = field('mb-d', c['dom'], t['host'], 'text', 'aria-describedby="mb-e"') + seg('mbs', c['l'], c['items'] if t['ru'] else sorted(c['items'], key=lambda x: x[0] in ('ya', 'vk'))) + f'<div data-ip hidden>{field("mb-ip", c["ip"], "", "text", """placeholder="8.8.8.8" inputmode="decimal" aria-describedby="mb-e" """)}</div>' + err('mb-e')
    return block('mxb', c, q, out_box(c, 'mb-out', s))


def sig_trace(t, s):
    c = t['trc']
    q = seg('trx', c['ex'], c['exs']) + area('tr-v', c['l'], c['v'], 10) + err('tr-e')
    return block('trc', c, q, out_box(c, 'tr-out', s, f'<div aria-live="polite"><p class="mos__l p3m">{e(c["out"])}</p><ul class="p3o" data-l></ul></div>'))


def sig_cms(t, s):
    c = t['hrd']
    q = seg('hcm', c['cms'], c['names']) + seg('hca', c['act'], c['acts']) + f'<div data-ip hidden>{field("hc-ip", c["ip"], "", "text", """placeholder="8.8.8.8" inputmode="decimal" aria-describedby="hc-e" """)}</div>' + err('hc-e') + f'<div aria-live="polite"><h4 class="p2h">{e(c["why"])}</h4><p class="p2p" data-p></p></div>'
    return block('hrd', c, q, out_box(c, 'hc-out', s))


def sig_robots(t, s):
    c = t['rbt']
    op = ''.join(f'<option>{e(b)}</option>' for b in c['bots']) + f'<option value="">{e(c["own"])}</option>'
    q = area('rt-v', c['l'], c['v'], 14)
    o = f'<div class="frame p2q"><p class="tin"><label for="rt-b">{e(c["bot"])}</label><select id="rt-b">{op}</select></p><div data-own hidden>{field("rt-o", c["own"], "", "text", """placeholder="AhrefsBot" aria-describedby="rt-e" """)}</div>{field("rt-p", c["path"], c["pv"], "text", """aria-describedby="rt-e" """)}{err("rt-e")}<div aria-live="polite"><p class="mos__l">{e(c["out"])}</p><p class="p2r p3d" data-h></p><p class="p3w"><code data-c></code></p><ul class="p3o" data-l></ul></div><p class="pl__note">{e(c["note"])}</p></div>'
    m = t['rbm']
    th = ''.join(f'<th scope="col">{e(x)}</th>' for x in m['cols'])
    m = f'<div class="frame p3l" data-rbm data-t="{data(m["txt"])}" data-cols="{data(m["cols"])}"><div class="p2q"><h3 class="rp__h">{e(m["h"])}</h3>{area("rt-m", m["l"], m["v"], 8)}</div><div><p class="p3s" data-s aria-live="polite"></p><div class="cmp p2t" data-w><table><caption class="sr">{e(m["h"])}</caption><thead><tr>{th}</tr></thead><tbody></tbody></table></div><p class="gen__b"><button class="btn btn--primary" type="button" data-csv>{sm("download")}<span>{e(m["csv"])}</span></button></p></div></div>'
    return block('rbt', c, q, o) + m


def sig_ai(t, s):
    c = t['pol']
    q = f'<fieldset class="tfs"><legend>{e(c["l"])}</legend>{ticks(c["items"], "data-pol")}</fieldset><div aria-live="polite"><ul class="p3o" data-l></ul></div>'
    return block('pol', c, q, out_box(c, 'po-out', s))


R = {k: tuple(globals()[f'{p}_{v}'] for p in ('hero', 'rep', 'sig')) for k, v in _F.items()}
