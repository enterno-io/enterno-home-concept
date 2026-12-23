"""Второй пакет страниц инструментов: rkn, malware, broken-links, redirects, propagation, port-scanner, email-check, spam.

Здесь разметка: первый экран, отчет и рабочий блок каждого инструмента. Тексты лежат в p2_*.py (данные P(ru, en)), их раскладывает pack2_data.py.
Общие помощники (frame, table, facts...) передает tool_build через setup(), чтобы не импортировать его по кругу.
"""
import json
from html import escape as e

KEYS = ['rkn', 'malware', 'broken-links', 'redirects', 'propagation', 'port-scanner', 'email-check', 'spam']
MARK = {'ok': 'circle-check', 'warn': 'alert-triangle', 'bad': 'x', 'off': 'minus'}


def setup(g):
    globals().update({k: g[k] for k in ('sm', 'ico', 'bars', 'checks', 'facts', 'frame', 'table', 'hdr', 'copybtn')})


def st(k, x):
    """Статус: значок и слово, цвет не единственный признак."""
    return f'<span class="ps ps--{k}">{sm(MARK[k])}<span>{e(x)}</span></span>'


def code(i, x, s, cls=''):
    return f'<div class="code {cls}"><pre id="{i}" tabindex="0">{e(x)}</pre></div>{copybtn(i, s, "btn--ghost btn--sm")}'


def split(rows, label):
    """Доли одной полосой. rows: (вид, название, число)."""
    tot, x, out = sum(r[2] for r in rows), 0, ''
    for k, n, v in rows:
        w = v / tot * 300
        out += f'<rect class="sp-{k}" x="{x:.1f}" y="0" width="{max(w - 2, 2):.1f}" height="14" rx="3"><title>{e(n)}: {v}</title></rect>'
        x += w
    li = ''.join(f'<li><i class="sw sw--{k}" aria-hidden="true"></i><span>{e(n)}</span><b>{v}</b></li>' for k, n, v in rows)
    return f'<div class="spx"><svg viewBox="0 0 300 14" preserveAspectRatio="none" role="img" aria-label="{e(label)}">{out}</svg><ul>{li}</ul></div>'


def rows_t(t, k, s=None):
    """Таблица из данных t[k] = dict(h, cols, rows); ячейка (вид, текст) превращается в статус, `текст` в код."""
    c = t[k]

    def cell(x):
        if isinstance(x, (tuple, list)):
            return st(*x)
        return f'<code>{e(x[1:-1])}</code>' if x[:1] == x[-1:] == '`' else e(x)
    return table(c['h'], c['cols'], [tuple(map(cell, r)) for r in c['rows']], 'p2t ' + c.get('cls', ''))


def wide(t, k):
    c = t[k]
    return f'<div class="frame">{hdr(c["h"], t if c.get("prop") else None)}' + (f'<p class="rp__conn">{e(c["p"])}</p>' if 'p' in c else '') + rows_t(t, k) + (f'<p class="pl__note">{e(c["n"])}</p>' if 'n' in c else '') + '</div>'


def note(x, k='warn'):
    return f'<p class="p2n p2n--{k}">{sm({"warn": "alert-triangle", "info": "lightbulb", "ok": "circle-check"}[k])}<span>{e(x)}</span></p>'


# ── первые экраны ──
def hero_rkn(t, s):
    li = ''.join(f'<li><span class="pth__i pth__i--{k}">{ico(i)}</span><div><b>{e(h)}</b><span>{e(p)}</span></div></li>' for k, i, h, p in t['pth'])
    return f'<p class="life__h"><span>{e(t["path_h"])}</span></p><ol class="pth">{li}</ol>'


def hero_malware(t, s):
    n, bad = t['eng_n'], t['eng_bad']
    cells = ''.join(f'<rect class="{"eg-b" if k in bad else "eg-n"}" x="{k % 24 * 12.5:.1f}" y="{k // 24 * 12.5:.1f}" width="10" height="10" rx="2.5"/>' for k in range(n))
    return f'<figure class="eng2"><figcaption class="life__h"><span>{e(t["eng_h"])}</span></figcaption><svg viewBox="0 0 298 48" role="img" aria-label="{e(t["eng_a"])}">{cells}</svg></figure>' + checks(t['hero_ck'])


def hero_links(t, s):
    li = ''.join(f'<li><code>{e(a)}</code>{st("bad", c)}</li>' for a, c in t['hero_bad'])
    return split(t['split'], t['split_h']) + f'<p class="life__h p2gap"><span>{e(t["hero_h"])}</span></p><ul class="lk">{li}</ul>'


def chain(t, small=False):
    li = ''
    for k, u, c, ms, why in t['chain']:
        li += f'<li class="hp hp--{k}"><span class="hp__c">{c}</span><div><code>{e(u)}</code>' + ('' if small else f'<p>{e(why)}</p>') + f'</div><span class="hp__t">{e(ms)}</span></li>'
    return f'<ol class="hps{" hps--s" if small else ""}">{li}</ol>'


def hero_redirects(t, s):
    return chain(t, True) + note(t['hero_n'])


def hero_prop(t, s):
    out = ''
    for name, dots in t['regions']:
        d = ''.join(f'<i class="rd rd--{x}"></i>' for x in dots)
        n = dots.count('n')
        out += f'<li><span>{e(name)}</span><span class="rds" aria-hidden="true">{d}</span><b>{n}/{len(dots)}</b></li>'
    leg = ''.join(f'<li><i class="rd rd--{k}" aria-hidden="true"></i>{e(x)}</li>' for k, x in t['leg'])
    return f'<ul class="rgn">{out}</ul><ul class="lgd">{leg}</ul>'


def ports_grid(t):
    li = ''.join(f'<li class="pr pr--{k}"><b>{p}</b><span>{e(n)}</span><span class="sr">{e(t["pst"][k])}</span></li>' for p, n, k in t['ports'])
    leg = ''.join(f'<li><i class="pr__d pr__d--{k}" aria-hidden="true"></i>{e(x)}</li>' for k, x in t['pst'].items())
    return f'<ul class="prs">{li}</ul><ul class="lgd">{leg}</ul>'


def hero_ports(t, s):
    return ports_grid(t)


def hero_email(t, s):
    return bars(t['parts'])


def hero_spam(t, s):
    li = ''.join(f'<li>{st(k, n)}</li>' for k, n in t['zones'])
    return f'<ul class="zns">{li}</ul><ul class="lgd lgd--t">' + ''.join(f'<li>{e(x)}</li>' for x in t['zones_l']) + '</ul>'


# ── отчеты: (левая колонка, правая колонка, блоки во всю ширину) ──
def rep_rkn(t, s, link):
    return frame(t['ev_h'], checks(t['ev'])), frame(t['host_h'], facts(t['hostf']) + f'<p class="rp__conn">{e(t["host_p"])}</p>'), wide(t, 'nodes'), wide(t, 'law')


def rep_malware(t, s, link):
    return frame(t['det_h'], checks(t['det']) + f'<p class="rp__conn">{e(t["det_p"])}</p>'), frame(t['src_h'], checks(t['src']) + f'<p class="rp__conn">{e(t["src_p"])}</p>'), wide(t, 'why')


def rep_links(t, s, link):
    return frame(t['sum_h'], split(t['split'], t['split_h']) + f'<p class="rp__conn">{e(t["sum_p"])}</p>'), frame(t['grp_h'], bars(t['grp'], t['grp_u'])), wide(t, 'broken'), wide(t, 'pages')


def rep_redirects(t, s, link):
    return frame(t['ch_h'], chain(t)) + frame(t['id_h'], chain({'chain': t['ideal']})), frame(t['sum_h'], facts(t['sumf'])) + frame(t['seo_h'], checks(t['seo'])), wide(t, 'hd')


def rep_prop(t, s, link):
    return frame(t['reg_h'], hero_prop(t, s)), frame(t['st_h'], facts(t['stf'])) , wide(t, 'res')


def rep_ports(t, s, link):
    return frame(t['pg_h'], ports_grid(t)), frame(t['sv_h'], checks(t['sv']) + f'<p class="rp__conn">{e(t["sv_p"])}</p>'), wide(t, 'open'), wide(t, 'cve')


def rep_email(t, s, link):
    return frame(t['bal_h'], bars(t['parts']) + f'<p class="rp__conn">{e(t["bal_p"])}</p>'), frame(t['ck_h'], checks(t['ck'])), wide(t, 'raw')


def rep_spam(t, s, link):
    return frame(t['ip_h'], checks(t['ipl']) + f'<p class="rp__conn">{e(t["ip_p"])}</p>'), frame(t['vs_h'], facts(t['vs']) + f'<p class="rp__conn">{e(t["vs_p"])}</p>') + frame(t['dm_h'], checks(t['dml'])), wide(t, 'why')


# ── рабочие блоки ──
def seg(name, leg, items, cls=''):
    li = ''.join(f'<label class="tseg"><input type="radio" name="{name}" value="{e(v)}"{" checked" if not k else ""}><span>{e(n)}</span></label>' for k, (v, n) in enumerate(items))
    return f'<fieldset class="segs {cls}"><legend>{e(leg)}</legend>{li}</fieldset>'


def ticks(items, attr='data-v'):
    """items: (значение, название, пояснение, отмечено)."""
    return '<ul class="tks">' + ''.join(f'<li><label class="tk"><input type="checkbox" {attr}="{e(v)}"{" checked" if on else ""}><span><b>{e(h)}</b><small>{e(p)}</small></span></label></li>' for v, h, p, on in items) + '</ul>'


def field(i, label, val, typ='text', extra=''):
    return f'<p class="tin"><label for="{i}">{e(label)}</label><input id="{i}" type="{typ}" value="{e(val)}" autocomplete="off" autocapitalize="off" spellcheck="false" {extra}></p>'


def out_box(c, i, s, lead='', tail=''):
    return f'<div class="frame p2o"><h3 class="rp__h">{e(c["out_h"])}</h3>{lead}<div class="code"><pre id="{i}" tabindex="0"></pre></div><p class="gen__b">{copybtn(i, s)}</p>{tail}<p class="pl__note">{e(c["note"])}</p></div>'


def sig_rkn(t, s):
    c = t['dx']
    q = ''.join(seg(f'dx{k}', h, [('1', a), ('0', b)]) for k, (h, a, b) in enumerate(c['q']))
    return f'<div class="tcalc p2" data-dx="{e(json.dumps(c["a"], ensure_ascii=False))}"><div class="frame p2q">{q}</div><div class="frame" aria-live="polite"><p class="mos__l">{e(c["l"])}</p><h3 class="p2r" data-h></h3><p class="p2p" data-p></p><h4 class="p2h">{e(c["do"])}</h4><ol class="p2l" data-l></ol></div></div>'


def sig_malware(t, s):
    c = t['tri']
    return f'<div class="tcalc p2" data-tri="{e(json.dumps(c["bands"], ensure_ascii=False))}"><fieldset class="frame"><legend class="sr">{e(c["l"])}</legend><h3 class="rp__h" aria-hidden="true">{e(c["l"])}</h3>{ticks(c["items"], "data-w")}</fieldset><div class="frame tri__o" aria-live="polite"><div><p class="mos__l">{e(c["out"])}</p><h3 class="p2r" data-h></h3><p class="p2p" data-p></p></div><div><h4 class="p2h">{e(c["do"])}</h4><ol class="p2l" data-l></ol></div></div></div>'


def sig_links(t, s):
    c = t['fix']
    li = ''
    for k, (u, n, to, d) in enumerate(c['rows']):
        op = ''.join(f'<option value="{v}"{" selected" if v == d else ""}>{e(x)}</option>' for v, x in c['acts'])
        li += f'<li data-u="{e(u)}" data-from="{e(n)}"><p><code>{e(u)}</code><small>{e(n)}</small></p><p class="tin"><label class="sr" for="fx-{k}">{e(c["act_l"])} {e(u)}</label><select id="fx-{k}">{op}</select></p><p class="tin" data-to><label class="sr" for="ft-{k}">{e(c["to_l"])} {e(u)}</label><input id="ft-{k}" type="text" value="{e(to)}" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{e(c["to_l"])}"></p></li>'
    return f'<div class="p2 p2v" data-fix data-t="{e(json.dumps(c["txt"], ensure_ascii=False))}"><div class="frame"><h3 class="rp__h">{e(c["l"])}</h3><ul class="fxl">{li}</ul><p class="chk__err" id="fx-e" role="status"></p></div><div class="p2two">{out_box(c, "fx-conf", s, seg("fxs", c["srv"], [("nginx", "nginx"), ("Apache", "Apache")]))}{out_box(c["task"], "fx-task", s)}</div></div>'


def sig_redirects(t, s):
    c = t['rule']
    q = field('rl-d', c['dom'], t['host']) + seg('rlw', c['www'], [('0', c['w0']), ('1', c['w1'])]) + seg('rls', c['slash'], [('', c['s_']), ('1', c['s1']), ('0', c['s0'])]) + seg('rlv', c['srv'], [('nginx', 'nginx'), ('Apache', 'Apache'), ('Caddy', 'Caddy')])
    return f'<div class="tcalc p2" data-rule data-t="{e(json.dumps(c["txt"], ensure_ascii=False))}"><div class="frame p2q">{q}<p class="chk__err" id="rl-e" role="status"></p><h4 class="p2h">{e(c["res"])}</h4><ul class="rlm" data-m></ul></div>{out_box(c, "rl-code", s)}</div>'


def sig_prop(t, s):
    c = t['eta']
    q = seg('ett', c['ttl'], c['ttls']) + field('et-own', c['own'], '3600', 'number', 'min="30" max="604800" step="1"') + field('et-at', c['at'], '', 'datetime-local')
    return f'<div class="tcalc p2" data-eta data-t="{e(json.dumps(c["txt"], ensure_ascii=False))}"><div class="frame p2q">{q}<p class="chk__err" id="et-e" role="status"></p></div><div class="frame"><p class="mos__l">{e(c["l"])}</p><h3 class="p2r" data-h aria-live="polite"></h3><p class="p2p" data-p></p><svg class="etb" viewBox="0 0 300 10" preserveAspectRatio="none" aria-hidden="true"><rect class="mb__t" width="300" height="10" rx="4"/><rect class="etb__f" data-f width="0" height="10" rx="4"/></svg><p class="etb__l"><span data-a></span><span data-b></span></p><h4 class="p2h">{e(c["do"])}</h4><ol class="p2l">{"".join(f"<li>{e(x)}</li>" for x in c["li"])}</ol></div></div>'


def sig_ports(t, s):
    c = t['fw']
    return f'<div class="tcalc p2" data-fw data-t="{e(json.dumps(c["txt"], ensure_ascii=False))}"><div class="frame p2q"><fieldset class="tfs"><legend>{e(c["l"])}</legend>{ticks(c["items"], "data-port")}</fieldset>{field("fw-ip", c["ip"], "", "text", """placeholder="198.51.100.24" inputmode="decimal" aria-describedby="fw-e" """)}<p class="chk__err" id="fw-e" role="status"></p><div data-own hidden>{ticks([("own", c["own"], c["own_n"], 0)], "data-ok")}</div></div>{out_box(c, "fw-code", s, seg("fws", c["srv"], [("ufw", "ufw"), ("firewalld", "firewalld"), ("nftables", "nftables")]) + note(c["ssh"]), f"""<div data-undo hidden><h4 class="p2h">{e(c["okq"])}</h4><div class="code"><pre id="fw-undo" tabindex="0">systemctl stop ports-undo.timer</pre></div><p class="gen__b">{copybtn("fw-undo", s)}</p></div>""")}</div>'


def sig_email(t, s):
    c = t['bld']
    q = field('bl-d', c['dom'], t['host']) + f'<fieldset class="tfs"><legend>{e(c["l"])}</legend>{ticks(c["items"], "data-inc")}</fieldset>' + field('bl-ip', c['ip'], '', 'text', f'placeholder="203.0.113.10" aria-describedby="bl-e"') + '<p class="chk__err" id="bl-e" role="status"></p>' + seg('bla', c['all'], c['alls']) + seg('blp', c['pol'], c['pols']) + field('bl-r', c['rua'], c['rua_v'], 'email')
    return f'<div class="tcalc p2" data-bld data-t="{e(json.dumps(c["txt"], ensure_ascii=False))}"><div class="frame p2q">{q}</div>{out_box(c, "bl-out", s, f"""<p class="mos__l">{e(c["sc_l"])}</p><p class="mos" role="status"><b data-sc></b> <span data-gr></span></p>""")}</div>'


def sig_spam(t, s):
    c = t['drf']
    return f'''<div class="tcalc p2" data-drf data-t="{e(json.dumps(c["txt"], ensure_ascii=False))}"><div class="frame p2q"><p class="tin"><label for="dr-s">{e(c["subj"])}</label><input id="dr-s" type="text" maxlength="500" value="{e(c["subj_v"])}" autocomplete="off"></p><p class="tin"><label for="dr-b">{e(c["body"])}</label><textarea id="dr-b" rows="9" maxlength="4000">{e(c["body_v"])}</textarea></p><p class="ctas"><button type="button" class="btn btn--ghost btn--sm" data-good="{e(json.dumps(c["good"], ensure_ascii=False))}">{e(c["good_l"])}</button></p><p class="pl__note">{e(c["priv"])}</p></div>
      <div class="frame"><p class="mos__l">{e(c["out"])}</p><p class="mos" role="status"><b data-sc></b> <span data-v></span></p><h4 class="p2h">{e(c["why"])}</h4><ul class="drl" data-l></ul><p class="pl__note">{e(c["note"])}</p></div></div>'''


_F = {'rkn': 'rkn', 'malware': 'malware', 'broken-links': 'links', 'redirects': 'redirects', 'propagation': 'prop', 'port-scanner': 'ports', 'email-check': 'email', 'spam': 'spam'}
R = {k: tuple(globals()[f'{p}_{v}'] for p in ('hero', 'rep', 'sig')) for k, v in _F.items()}
