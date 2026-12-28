"""Данные шестнадцатого пакета (p16_av.py): та же раскладка, что у второго."""
import p16_av
from pack2_data import spread
from pack6_data import host

ALL = {'availability': p16_av}
for m in ALL.values():
    m.D['seo'] = host(m.D['seo'])
spread(ALL)
