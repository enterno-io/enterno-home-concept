"""Общее для данных второго пакета. Факты: код продукта aa743496f и первоисточники, прочитаны 23.12.2026
(work/tool-pages-research-20261222/product-pack2.md и competitors-pack2.md). Все данные отчетов — вымышленный пример."""
from tool_data import CHANNELS_LINE, P

W = {'h': 'h', 'm': 'm', 'l': 'l'}
HI, MD, LO = 'High', 'Medium', 'Low'
TO = P('Куда', 'Sent to')


def S(left, lock, asum, spec, w, dl, tl, er, inc):
    """Подписи экранов результата, ИИ, слежения и ошибки. w: (заголовок, текст, кнопка, готово); er: (заголовок, текст, пункты)."""
    return dict(rh_left=left, ai_lock_li=lock, ai_sum=asum, ai_spec=spec, w_h=w[0], w_p=w[1], w_btn=w[2], wf_btn=w[2], wf_done=w[3],
                wp_dl=[*dl, (TO, CHANNELS_LINE)], wp_tl_h=P('История @H', 'History of @H'), wp_tl=tl, er_h=er[0], er_p=er[1], er_li=er[2],
                again=P('Проверить другой адрес', 'Check another address'), pg_inc=inc)
