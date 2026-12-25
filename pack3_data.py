"""Данные третьего пакета (p3_*.py): та же раскладка, что у второго."""
import p3_ai
import p3_cms
import p3_ip
import p3_mx
import p3_robots
import p3_status
import p3_subs
import p3_trace
from pack2_data import spread

ALL = {'ip': p3_ip, 'subdomain-enum': p3_subs, 'http-status': p3_status, 'mx-lookup': p3_mx,
       'traceroute': p3_trace, 'cms': p3_cms, 'robots-checker': p3_robots, 'ai-check': p3_ai}
spread(ALL)
