"""Данные пятого пакета (p5_*.py): та же раскладка, что у второго."""
import p5_al
import p5_cr
import p5_hr
import p5_ip
import p5_pr
import p5_pw
import p5_sc
import p5_up
from pack2_data import spread

ALL = {'uptime-calc': p5_up, 'password-generator': p5_pw, 'protocol-test': p5_pr, 'ip-calc': p5_ip,
       'schema-checker': p5_sc, 'api-latency': p5_al, 'cron-tester': p5_cr, 'har': p5_hr}
spread(ALL)
