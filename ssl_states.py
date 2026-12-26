"""Состояния страницы /ssl для концепта: кто смотрит (гость, «Разведчик», «Штурман») и экран (до проверки, отчет, ошибка).

Тексты продукта взяты из lang/*.php (watch.*, ai-summary.js, api/ai/ssl.php). Чего в продукте нет, помечено «Предложение».
"""
from html import escape as e

import build
import tool_deep

ico = build.ico

S = {
    'ru': dict(
        sw_h='Показать страницу как', sw_who='Кто смотрит', sw_view='Экран',
        who=[('guest', 'Гость'), ('free', 'Вошел, «Разведчик»'), ('paid', 'Вошел, «Штурман»')],
        views=[('landing', 'До проверки'), ('progress', 'Идет проверка'), ('result', 'После проверки'), ('error', 'Ошибка проверки'), ('limit', 'Лимит на сегодня')],
        sw_note='Переключатель есть только в концепте. У каждого состояния своя ссылка, например ?acct=paid&view=result.',
        prop='Предложение',
        rh_aria='Результат проверки', rh_meta='Проверено 15.12.2026 в 14:32 за 0,8 с',
        rh_st='Сертификат действителен', rh_left='Осталось 46 дней, до 30.01.2027',
        share_l='Отчет по ссылке, хранится 90 дней:', share_url='https://enterno.io/result/7Kq2mX9pLr4T',
        share_btn='Скопировать ссылку', copied='Скопировано', copy_fail='Выделите и нажмите Ctrl+C',
        again='Проверить другой домен',
        ai_h='AI ТЗ на исправление', ai_model='YandexGPT',
        ai_lock_p='ИИ-разбор результата с планом исправлений работает в оплаченный период. В пробные 14 дней он не входит.',
        ai_lock_li=['Срочность и дата, до которой продлить сертификат', 'Команда продления для вашего сервера',
                    'ТЗ по пунктам: что сломано, как исправить, как проверить', 'Кнопка «Скопировать», чтобы отдать задачу разработчику'],
        ai_lock_btn='Тарифы', ai_lock_note='Разбор делает YandexGPT, данные остаются в России.',
        ai_sum=[('Срочность: в норме.', 'Осталось 46 дней. Продлить до 31.12.2026, за 30 дней до конца срока.'),
                ('Продление.', 'Let’s Encrypt продлевается сам, проверьте таймер: `systemctl list-timers | grep certbot`. Вручную: `certbot renew --dry-run`.'),
                ('Шифр и протокол.', 'TLS 1.3 и AES-128-GCM надежны, менять не нужно.'),
                ('Проверка.', '`openssl s_client -connect example.ru:443 -servername example.ru </dev/null | openssl x509 -noout -dates`'),
                ('Неочевидное.', 'С 15.03.2026 сертификат живет не больше 200 дней, а Let’s Encrypt к 2028 году перейдет на 45. Ручное продление перестанет успевать.')],
        ai_spec_h='ТЗ на исправление',
        ai_spec=[('Medium', 'HSTS с max-age 1 день почти не защищает от понижения до HTTP.',
                  '`add_header Strict-Transport-Security "max-age=31536000" always;`', '`curl -sI https://example.ru | grep -i strict`'),
                 ('Low', 'HSTS без preload: первый заход на сайт идет без защиты.',
                  'Сначала перевести все поддомены на HTTPS и добавить includeSubDomains. Потом решить, нужен ли preload: выйти из списка можно только через месяцы.', 'hstspreload.org показывает статус домена.')],
        fix='Исправить:', verify='Проверить:', ai_copy='Скопировать ТЗ',
        ai_disc='Сгенерировано AI, возможны неточности. Проверяйте критичные находки.',
        w_h='Следить за example.ru и предупредить об изменениях',
        w_p='Бесплатный мониторинг сертификата: предупредим заранее, до истечения срока, и сразу, если он сломается.',
        w_mail='Почта', w_ph='you@company.ru', w_ok='Согласен на обработку персональных данных',
        w_btn='Следить', w_hint='Без анкеты: укажите email, подтвердите одним кликом из письма, и мониторинг заработает.',
        w_reg='Или зарегистрируйтесь', w_demo='В концепте письмо не отправляется. В продукте придет ссылка для подтверждения.',
        w_err='Укажите почту и согласие на обработку данных',
        wf_btn='Следить и предупредить об изменениях', wf_meta='Занято 3 из 10 мониторов на тарифе «Разведчик», проверка раз в 5 минут.',
        wf_done='Готово, следим и предупредим об изменениях.', wf_open='Открыть монитор',
        wp_h='example.ru уже под мониторингом',
        wp_dl=[('Проверка', 'раз в 1 минуту из 12 точек'), ('Последняя', 'минуту назад, все точки в порядке'),
               ('Следующее уведомление', '31.12.2026, за 30 дней до конца'), ('Куда', 'Telegram и почта')],
        wp_tl_h='История сертификатов example.ru',
        wp_tl=[('01.11.2026', 'Сертификат продлен автоматически, промежуточный сменился с E8 на E7. Уведомление «Цепочка изменилась».'),
               ('02.09.2026', 'Выпущен сертификат Let’s Encrypt (E8) на 90 дней.'),
               ('14.08.2026', 'Монитор добавлен.')],
        wp_open='Открыть монитор', wp_note='В продукте /ssl не знает, что домен уже под мониторингом, и снова предлагает «Следить».',
        er_h='Не удалось подключиться к example.ru:443', er_p='Сервер не ответил за 10 секунд. Что проверить:',
        er_li=[('Домен указывает на ваш сервер', 'Проверка DNS', '/dns'), ('Порт 443 открыт снаружи', 'Сканер портов', '/port-scanner'),
               ('Сайт работает на другом порту? Укажите его через двоеточие: example.ru:8443', '', '')],
        er_again='Проверить еще раз',
        er_note='Сейчас продукт показывает системный текст вроде «Не удалось подключиться: Connection timed out (код 110)».',
        mine='Ваш тариф',
        pg_h='Проверяем', pg_aria='Проверка идет',
        pg_ph=['Проверяем…', 'Проверка идет дольше обычного…', 'Ответа нет больше минуты. Сайт может не отвечать — можно обновить страницу и повторить.'],
        pg_sec='с', pg_busy='Проверяем…',
        pg_inc_h='Что входит в проверку',
        pg_inc=['Сертификат и срок', 'Цепочка доверия', 'Протоколы и шифры', 'HSTS', 'Журналы CT', 'Отзыв сертификата'],
        pg_cancel='Отменить',
        pg_demo='Только в концепте — как это выглядит через:',
        pg_note='Один вид для всех инструментов. Время и фразы на 15 и 60 секундах — как в продукте, этапов, которых страница не видит, нет. Новое: адрес, желтая полоса после 15 секунд, «Отменить» и заготовка отчета.',
    ),
    'en': dict(
        sw_h='Show the page as', sw_who='Who is looking', sw_view='Screen',
        who=[('guest', 'Guest'), ('free', 'Signed in, Scout'), ('paid', 'Signed in, Navigator')],
        views=[('landing', 'Before the check'), ('progress', 'Checking'), ('result', 'After the check'), ('error', 'Check failed'), ('limit', 'Daily limit')],
        sw_note='The switcher exists only in the concept. Every state has its own link, for example ?acct=paid&view=result.',
        prop='Proposal',
        rh_aria='Check result', rh_meta='Checked on 15 Dec 2026 at 14:32 in 0.8 s',
        rh_st='Certificate is valid', rh_left='46 days left, until 30 Jan 2027',
        share_l='Report link, kept for 90 days:', share_url='https://enterno.io/result/7Kq2mX9pLr4T',
        share_btn='Copy link', copied='Copied', copy_fail='Select it and press Ctrl+C',
        again='Check another domain',
        ai_h='AI remediation spec', ai_model='OpenAI',
        ai_lock_p='AI review of this result with a fix plan works in a paid period. The 14-day trial does not include it.',
        ai_lock_li=['How urgent it is and the date to renew by', 'The renewal command for your server',
                    'A spec item by item: what is broken, how to fix it, how to verify', 'A Copy button to hand the task to a developer'],
        ai_lock_btn='See plans', ai_lock_note='The review runs on OpenAI and asks for your consent first.',
        ai_sum=[('Urgency: fine.', '46 days left. Renew by 31 Dec 2026, 30 days before expiry.'),
                ('Renewal.', 'Let’s Encrypt renews on its own, check the timer: `systemctl list-timers | grep certbot`. By hand: `certbot renew --dry-run`.'),
                ('Cipher and protocol.', 'TLS 1.3 with AES-128-GCM is solid, no change needed.'),
                ('Verify.', '`openssl s_client -connect example.com:443 -servername example.com </dev/null | openssl x509 -noout -dates`'),
                ('Easy to miss.', 'Since 15 Mar 2026 a certificate lives at most 200 days, and Let’s Encrypt moves to 45 days by 2028. Manual renewal will stop keeping up.')],
        ai_spec_h='Remediation spec',
        ai_spec=[('Medium', 'HSTS with a 1-day max-age barely protects against downgrade to HTTP.',
                  '`add_header Strict-Transport-Security "max-age=31536000" always;`', '`curl -sI https://example.com | grep -i strict`'),
                 ('Low', 'HSTS without preload: the first visit is unprotected.',
                  'First move every subdomain to HTTPS and add includeSubDomains. Then decide on preload: leaving the list takes months.', 'hstspreload.org shows the domain status.')],
        fix='Fix:', verify='Verify:', ai_copy='Copy spec',
        ai_disc='Generated by AI and may contain mistakes. Double-check critical findings.',
        w_h='Watch example.com and alert me on change',
        w_p='Free certificate monitoring: we warn you before it expires and right away if it breaks.',
        w_mail='Email', w_ph='you@company.com', w_ok='I agree to the processing of my personal data',
        w_btn='Watch this', w_hint='No forms: enter your email, confirm with one click from the message, and monitoring starts.',
        w_reg='Or sign up', w_demo='The concept sends no email. The product sends a confirmation link.',
        w_err='Enter your email and tick the consent box',
        wf_btn='Watch this and alert me on change', wf_meta='3 of 10 monitors used on the Scout plan, checked every 5 minutes.',
        wf_done='Done, we are watching and will alert you on change.', wf_open='Open monitor',
        wp_h='example.com is already monitored',
        wp_dl=[('Checks', 'every minute from 12 locations'), ('Last check', 'a minute ago, all locations fine'),
               ('Next alert', '31 Dec 2026, 30 days before expiry'), ('Sent to', 'Telegram and email')],
        wp_tl_h='Certificate history for example.com',
        wp_tl=[('01 Nov 2026', 'Renewed automatically, the intermediate changed from E8 to E7. “Chain changed” alert sent.'),
               ('02 Sep 2026', 'Let’s Encrypt certificate (E8) issued for 90 days.'),
               ('14 Aug 2026', 'Monitor added.')],
        wp_open='Open monitor', wp_note='In the product, /ssl does not know the domain is monitored and offers “Watch this” again.',
        er_h='Could not connect to example.com:443', er_p='The server did not answer within 10 seconds. What to check:',
        er_li=[('The domain points to your server', 'DNS lookup', '/dns'), ('Port 443 is open to the internet', 'Port scanner', '/port-scanner'),
               ('Is the site on another port? Add it after a colon: example.com:8443', '', '')],
        er_again='Check again',
        er_note='Today the product shows the raw system text, like “Could not connect: Connection timed out (code 110)”.',
        mine='Your plan',
        pg_h='Checking', pg_aria='Check in progress',
        pg_ph=['Checking…', 'Taking longer than usual…', 'No answer for over a minute. The site may not be responding — you can reload and try again.'],
        pg_sec='s', pg_busy='Checking…',
        pg_inc_h='What the check covers',
        pg_inc=['Certificate and expiry', 'Chain of trust', 'Protocols and ciphers', 'HSTS', 'CT logs', 'Revocation'],
        pg_cancel='Cancel',
        pg_demo='Concept only — how it looks after:',
        pg_note='One look for every tool. The time and the phrases at 15 and 60 seconds are as in the product, with no stages the page cannot see. New: the address, a yellow bar after 15 seconds, Cancel and the report skeleton.',
    ),
}

ICONS = ['link-2', 'copy', 'refresh-cw', 'file-text', 'sparkles', 'lock', 'mail', 'bell', 'clock', 'globe', 'activity', 'check',
         'circle-check', 'alert-triangle', 'arrow-right', 'eye']


SEV_RU = {'High': 'Важно', 'Medium': 'Средне', 'Low': 'Желательно'}


def code(s):
    """`код` в тексте AI → <code>, остальное экранируется."""
    parts = s.split('`')
    return ''.join(f'<code>{e(p)}</code>' if k % 2 else e(p) for k, p in enumerate(parts))


def tag(t):
    return f'<span class="tag tag--prop">{e(t["prop"])}</span>'


def switcher(lang, lim=True):
    s = S[lang]
    who = ''.join(f'<button type="button" class="stw__b" data-acct="{k}" aria-pressed="{str(k == "guest").lower()}">{e(v)}</button>' for k, v in s['who'])
    vw = ''.join(f'<button type="button" class="stw__b" data-view="{k}" aria-pressed="{str(k == "landing").lower()}">{e(v)}</button>' for k, v in s['views'] if lim or k != 'limit')
    return f'''  <div class="stw" role="group" aria-labelledby="stw-h">
    <p class="stw__h" id="stw-h">{e(s['sw_h'])}</p>
    <div class="stw__g" role="group" aria-label="{e(s['sw_who'])}"><span class="stw__l" aria-hidden="true">{e(s['sw_who'])}</span>{who}</div>
    <div class="stw__g" role="group" aria-label="{e(s['sw_view'])}"><span class="stw__l" aria-hidden="true">{e(s['sw_view'])}</span>{vw}</div>
    <p class="stw__n">{e(s['sw_note'])}</p>
    <button type="button" data-st="plan" aria-pressed="false" hidden></button>
  </div>
'''


def _host(lang):
    return 'example.ru' if lang == 'ru' else 'example.com'


def result_head(lang, L, score, bt='', s=None, tile=None, icon='lock', dot='up', port=':443', key='ssl', tally=None, strip=''):
    """s, tile, icon, dot, port — для остальных инструментов (tool_build.py); по умолчанию страница SSL."""
    s = s or S[lang]
    host = e(s.get('subj') or _host(lang) + port)
    tile = tile or f'<p class="gr gr--a"><span class="gr__l">A</span><span class="gr__s">{e(score)}</span></p>'
    return f'''  <section class="sec v-res rh" aria-label="{e(s['rh_aria'])}">
    <div class="frame rh__card rh--{dot}">
      <div class="rh__top">
        {tile}
        <div>
          <p class="rh__host">{ico(icon, 'ico ico--sm')}{host}</p>
          <p class="sx__st"><span class="dot dot--{dot}" aria-hidden="true"></span>{e(s['rh_st'])}</p>
          <p class="sx__by">{e(s['rh_left'])}. {e(s['rh_meta'])}</p>
        </div>
      </div>
      {tally or tool_deep.tally(key, 0 if lang == 'ru' else 1, _host(lang))}
      {bt}
      {strip}
      <div class="rh__bar">
        <p class="rh__share"><span>{e(s['share_l'])}</span> <b id="rh-link">{e(s['share_url'])}</b></p>
        <ul class="rh__acts">
          <li><button type="button" class="btn btn--ghost btn--sm" data-copy="rh-link" data-done="{e(s['copied'])}" data-fail="{e(s['copy_fail'])}">{ico('copy', 'ico ico--sm')}<span>{e(s['share_btn'])}</span></button></li>
          {tool_deep.head_btn(key, 0 if lang == 'ru' else 1, _host(lang))}
          <li><a class="btn btn--ghost btn--sm" href="#check" data-again>{ico('refresh-cw', 'ico ico--sm')}<span>{e(s['again'])}</span></a></li>
        </ul>
      </div>
    </div>
  </section>
'''


def result_more(lang, L, s=None):
    s = s or S[lang]
    wt_tag = tag(s) if s.get('watch_prop') else ''
    ai_tag = tag(s) if s.get('ai_prop') else ''
    lis = ''.join(f'<li>{ico("check", "ico ico--sm")}{e(x)}</li>' for x in s['ai_lock_li'])
    summ = ''.join(f'<li><b>{e(h)}</b> {code(p)}</li>' for h, p in s['ai_sum'])
    spec = ''.join(f'<li><span class="sev sev--{k.lower()}">{SEV_RU[k] if lang == "ru" else k}</span> {e(w)}<br><span class="ai__k">{e(s["fix"])}</span> {code(f)}<br>'
                   f'<span class="ai__k">{e(s["verify"])}</span> {code(v)}</li>' for k, w, f, v in s['ai_spec'])
    plain = '\n\n'.join(f'{i}. [{SEV_RU[k] if lang == "ru" else k}] {w}\n{s["fix"]} {f.replace("`", "")}\n{s["verify"]} {v.replace("`", "")}'
                          for i, (k, w, f, v) in enumerate(s['ai_spec'], 1))
    host = 'example.ru' if lang == 'ru' else 'example.com'
    tl = ''.join(f'<li><span class="tl__d">{e(d)}</span><span>{e(x)}</span></li>' for d, x in s['wp_tl'])
    dl = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in s['wp_dl'])
    return f'''  <section class="sec v-res rm" aria-labelledby="ai-h">
    <div class="rm__grid">
      <div class="frame sai">
        <div class="frame__bar"><h2 id="ai-h" class="rp__h">{ico('sparkles', 'ico ico--sm')}{e(s['ai_h'])}</h2>{ai_tag}<span class="tag a-paid">{e(s['ai_model'])}</span></div>
        <div class="a-nopaid">
          <p class="ai__p">{e(s['ai_lock_p'])}</p>
          <ul class="ai__lock">{lis}</ul>
          <a class="btn btn--primary" href="{L('/pricing?feature=ai_summary')}">{e(s['ai_lock_btn'])}</a>
          <p class="ai__n">{e(s['ai_lock_note'])}</p>
        </div>
        <div class="a-paid">
          <ol class="ai__sum">{summ}</ol>
          <h3 class="ai__h">{e(s['ai_spec_h'])}</h3>
          <ol class="ai__spec">{spec}</ol>
          <pre id="ai-spec-txt" hidden>{e(plain)}</pre>
          <button type="button" class="btn btn--ghost btn--sm" data-copy="ai-spec-txt" data-done="{e(s['copied'])}" data-fail="{e(s['copy_fail'])}">{ico('copy', 'ico ico--sm')}<span>{e(s['ai_copy'])}</span></button>
          <p class="ai__n">{e(s['ai_disc'])}</p>
        </div>
      </div>
      <div class="frame wt">
        <div class="a-guest">
          {'<div class="wt__top">' if wt_tag else ''}<h2 class="rp__h">{ico('bell', 'ico ico--sm')}{e(s['w_h'])}</h2>{wt_tag + '</div>' if wt_tag else ''}
          <p class="wt__p">{e(s['w_p'])}</p>
          <form class="wt__f" action="#" data-demo-watch novalidate>
            <label class="wt__l" for="wt-mail">{e(s['w_mail'])}</label>
            <input class="wt__in" id="wt-mail" name="email" type="email" autocomplete="email" placeholder="{e(s['w_ph'])}" aria-describedby="wt-msg" required>
            <label class="wt__ok"><input type="checkbox" name="consent" aria-describedby="wt-msg" required> <span>{e(s['w_ok'])}</span></label>
            <button class="btn btn--primary" type="submit">{e(s['w_btn'])}</button>
            <p class="wt__msg" id="wt-msg" role="status" data-ok="{e(s['w_demo'])}" data-err="{e(s['w_err'])}"></p>
          </form>
          <p class="wt__p">{e(s['w_hint'])} <a href="{L('/register' if s.get('subj') else '/register?m=' + host)}">{e(s['w_reg'])}</a></p>
        </div>
        <div class="a-free">
          <h2 class="rp__h">{ico('bell', 'ico ico--sm')}{e(s['w_h'])}</h2>
          <p class="wt__p">{e(s['w_p'])}</p>
          <button type="button" class="btn btn--primary" data-demo-follow>{e(s['wf_btn'])}</button>
          <p class="wt__p">{e(s['wf_meta'])}</p>
          <p class="wt__done" role="status" hidden>{ico('circle-check', 'ico ico--sm')}{e(s['wf_done'])} <a href="{L('/monitors')}">{e(s['wf_open'])}</a></p>
        </div>
        <div class="a-paid">
          <div class="wt__top"><h2 class="rp__h">{ico('activity', 'ico ico--sm')}{e(s['wp_h'])}</h2>{tag(s)}</div>
          <dl class="fcts">{dl}</dl>
          <h3 class="ai__h">{e(s['wp_tl_h'])}</h3>
          <ol class="tl">{tl}</ol>
          <a class="sx__more" href="{L('/monitors')}">{e(s['wp_open'])}{ico('arrow-right', 'ico ico--sm')}</a>
          <p class="ai__n">{e(s['wp_note'])}</p>
        </div>
      </div>
    </div>
  </section>
'''


def progress_block(lang, s=None, port=':443'):
    s = s or S[lang]
    host = e(s.get('subj') or _host(lang) + port)
    inc = ''.join(f'<li>{e(x)}</li>' for x in s['pg_inc'])
    jumps = ''.join(f'<button type="button" class="prg__j" data-prg-jump="{n}">{n} {e(s["pg_sec"])}</button>' for n in (20, 65))
    return f'''  <section class="sec v-prg prg-st" aria-label="{e(s['pg_aria'])}">
    <div class="frame prg" data-prg data-ph="{e('|'.join(s['pg_ph']))}" data-sec="{e(s['pg_sec'])}">
      <div class="wt__top"><h2 class="prg__h"><span class="prg__spin" aria-hidden="true"></span>{e(s['pg_h'])} <span class="prg__host">{host}</span></h2>{tag(s)}</div>
      <div class="prg__bar" aria-hidden="true"><span></span></div>
      <p class="prg__st"><span class="prg__ph" role="status">{e(s['pg_ph'][0])}</span><span class="prg__t" aria-hidden="true"></span></p>
      <div class="prg__inc"><p class="prg__l">{e(s['pg_inc_h'])}</p><ul>{inc}</ul></div>
      <div class="prg__ft">
        <button type="button" class="btn btn--ghost btn--sm" data-prg-cancel>{e(s['pg_cancel'])}</button>
        <p class="prg__demo"><span>{e(s['pg_demo'])}</span>{jumps}</p>
      </div>
      <p class="ai__n">{e(s['pg_note'])}</p>
    </div>
    <div class="frame prg-sk" aria-hidden="true">
      <div class="prg-sk__top"><span class="sk sk--gr"></span><span class="prg-sk__c"><span class="sk sk--l"></span><span class="sk sk--m"></span><span class="sk sk--s"></span></span></div>
      <span class="sk sk--bar"></span>
      <span class="prg-sk__row"><span class="sk sk--b"></span><span class="sk sk--b"></span><span class="sk sk--b"></span></span>
    </div>
  </section>
'''


def error_block(lang, L, s=None, kept=''):
    s = s or S[lang]
    host = _host(lang)
    li = ''.join(f'<li>{ico("check", "ico ico--sm")}<span>{e(x)}' + (f' <a href="{L(u + ("" if s.get("subj") else "?url=" + host))}">{e(a)}</a>' if u else '') + '</span></li>'
                 for x, a, u in s['er_li'])
    return f'''  <section class="sec v-err er-st" aria-labelledby="er-st-h">
    <div class="frame er-st__card">
      <div class="wt__top"><h2 id="er-st-h" class="rp__h">{ico('alert-triangle', 'ico ico--sm')}{e(s['er_h'])}</h2>{tag(s)}</div>
      <p class="wt__p">{e(s['er_p'])}</p>{f'<p class="lim9k">{ico("circle-check", "ico ico--sm")}{e(kept)}</p>' if kept else ''}
      <ul class="er-st__li">{li}</ul>
      <a class="btn btn--primary" href="#check" data-recheck>{e(s['er_again'])}</a>
      <p class="ai__n">{e(s['er_note'])}{e(('' if not kept else ' Возврат попытки после ошибки — предложение концепта: сейчас он работает только в ASN.' if lang == 'ru' else ' Returning the attempt after an error is a concept proposal: today only ASN does it.'))}</p>
    </div>
  </section>
'''
