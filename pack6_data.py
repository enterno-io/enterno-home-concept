"""Данные шестого пакета (p6_*.py): та же раскладка, что у второго."""
import p6_ck
import p6_co
import p6_dk
import p6_jw
import p6_ml
import p6_mx
import p6_og
import p6_sm
from pack2_data import spread
from tool_data import P

ALL = {'cookie': p6_ck, 'cors': p6_co, 'mixed-content': p6_mx, 'email-header': p6_ml,
       'smtp-test': p6_sm, 'dkim': p6_dk, 'og-preview': p6_og, 'jwt': p6_jw}


def host(x):
    """В SEO-текстах сборщик домен не подставляет: делаем это здесь, для RU и EN свой."""
    if isinstance(x, P):
        return P(x[0].replace('@H', 'example.ru'), x[1].replace('@H', 'example.com'))
    if isinstance(x, str):
        return P(x.replace('@H', 'example.ru'), x.replace('@H', 'example.com')) if '@H' in x else x
    if isinstance(x, dict):
        return {k: host(v) for k, v in x.items()}
    return type(x)(map(host, x)) if isinstance(x, (list, tuple)) else x


for m in ALL.values():
    m.D['seo'] = host(m.D['seo'])
spread(ALL)
