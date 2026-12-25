"""Данные четвертого пакета (p4_*.py): та же раскладка, что у второго."""
import p4_abuse
import p4_asn
import p4_csp
import p4_keywords
import p4_rip
import p4_shot
import p4_tech
import p4_ttl
from pack2_data import spread

ALL = {'keywords': p4_keywords, 'reverse-ip': p4_rip, 'abuse': p4_abuse, 'ttl-calc': p4_ttl,
       'csp': p4_csp, 'asn': p4_asn, 'screenshot': p4_shot, 'tech-detect': p4_tech}
spread(ALL)
