"""Данные девятого пакета (p9_*.py): та же раскладка, что у второго и восьмого."""
import p9_al
import p9_am
import p9_bp
import p9_rd
import p9_sg
from pack2_data import spread
from pack6_data import host

ALL = {'seo-guard': p9_sg, 'radar': p9_rd, 'agency-leads': p9_al, 'brand-protect': p9_bp, 'agent-commerce': p9_am}
for m in ALL.values():
    m.D['seo'] = host(m.D['seo'])
spread(ALL)
