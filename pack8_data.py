"""Данные восьмого пакета (p8_*.py): та же раскладка, что у второго и шестого."""
import p8_ac
import p8_as
import p8_av
import p8_ba
import p8_cp
import p8_ex
import p8_fz
import p8_hb
from pack2_data import spread
from pack6_data import host

ALL = {'extended': p8_ex, 'batch': p8_ba, 'heartbeat': p8_hb, 'compliance': p8_cp, 'compliance-152': p8_fz, 'ai-visibility': p8_av, 'accessibility': p8_ac, 'attack-surface': p8_as}
for m in ALL.values():
    m.D['seo'] = host(m.D['seo'])
spread(ALL)
