"""Данные седьмого пакета (p7_*.py): та же раскладка, что у второго и шестого."""
import p7_cb
import p7_cs
import p7_dc
import p7_fm
import p7_hc
import p7_lm
import p7_ng
import p7_ph
from pack2_data import spread
from pack6_data import host

ALL = {'http-compare': p7_hc, 'compare-sites': p7_cs, 'php2shell': p7_ph, 'nginx2root': p7_ng,
       'llms-txt': p7_lm, 'carbon': p7_cb, 'downtime-calc': p7_dc, 'formatter': p7_fm}
for m in ALL.values():
    m.D['seo'] = host(m.D['seo'])
spread(ALL)
