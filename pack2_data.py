"""Раскладывает данные второго пакета (p2_*.py) по словарям первого: TOOLS, tool_more, tool_seo, tool_deep."""
import p2_email
import p2_links
import p2_malware
import p2_ports
import p2_prop
import p2_redirects
import p2_rkn
import p2_spam
import tool_deep as td
import tool_more as tm
import tool_seo as seo
from tool_data import P, SUBJ, TOOLS

ALL = {'rkn': p2_rkn, 'malware': p2_malware, 'broken-links': p2_links, 'redirects': p2_redirects,
       'propagation': p2_prop, 'port-scanner': p2_ports, 'email-check': p2_email, 'spam': p2_spam}


def side(x, i):
    """P → язык, рекурсивно: справочник в tool_seo хранится отдельно по языкам."""
    if isinstance(x, P):
        return x[i]
    if isinstance(x, dict):
        return {k: side(v, i) for k, v in x.items()}
    return type(x)(side(v, i) for v in x) if isinstance(x, (list, tuple)) else x


def spread(mods):
    for key, mod in mods.items():
        d = mod.D
        if 'subj' in d['tool']:
            SUBJ[key] = d['tool']['subj']
        TOOLS[key] = d['tool'] | {'rep_h': '', 'title': d['seo']['title'], 'desc': d['seo']['desc']}
        for name, part in (('TASKS', 'tasks'), ('TASKS_H', 'tasks'), ('CAPS', 'caps'), ('MON', 'mon'), ('FIN', 'fin'), ('NEXT', 'next'), ('NAV_SIG', 'nav_sig'), ('NAV_ACE', 'nav_ace'), ('ACE', 'ace')):
            getattr(tm, name)[key] = d['seo']['h']['tasks'] if name == 'TASKS_H' else d[part]
        if 'api' in d:
            tm.API[key], tm.API_H[key] = d['api'], d['api_h']
        td.DEEP[key] = d['deep']
        for i, lang in enumerate(('ru', 'en')):
            seo.SEO[lang][key] = side(d['seo'], i)
            seo.GUIDE_NAME[lang][key] = d['guide_name'][i]


spread(ALL)
