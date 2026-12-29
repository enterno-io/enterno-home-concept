"""Служебные страницы, часть 2: экраны одного действия. Отписка, смена почты, подтверждения, оплата, 403.
У экрана несколько состояний: первое стоит в разметке, остальные лежат в <template>, их меняет svc.js.
Открытие ссылки из письма ничего не меняет, действие выполняет только кнопка."""
from kb_ref import X
import pack10 as B
from pack10 import L, _, btn, hero, ic, price
from pack11 import bar, dl
import pack10_data as D

ME = 'i***@example.ru'
SUP = 'support@enterno.io'


def me():
    return X(ME, 'j***@example.com')


def go(t, to, kind='primary'):
    """Кнопка действия: в продукте отправляет форму, в макете показывает следующее состояние."""
    return f'<button type="button" class="btn btn--{kind} btn--lg" data-go="{to}">{t}</button>'


def acts(*b):
    return '<div class="ctas">' + ''.join(b) + '</div>'


def info(h, rows, tag=''):
    return f'<aside class="frame res sp-i" aria-labelledby="sp-h">{bar("sp-h", h, tag)}{dl(rows)}</aside>'


def listing(h, rows, tag=''):
    return f'<aside class="frame res sp-i" aria-labelledby="sp-h">{bar("sp-h", h, tag)}<ul class="sp-l">' + ''.join(f'<li>{ic(i, "ico")}<div><b>{a}</b><p>{b}</p></div></li>' for i, a, b in rows) + '</ul></aside>'


def screen(crumb, states):
    """states: (ключ, подпись переключателя, вид, H1, лид, действия, врезка справа)."""
    one = lambda s: hero(s[3], s[4], s[5], s[6], [(crumb, None)]).replace('class="hero p10h"', f'class="hero p10h spg" data-s="{s[0]}"', 1).replace('<h1 id="h1">', f'<h1 id="h1" tabindex="-1">{MARK[s[2]]}', 1)
    sw = ''
    if len(states) > 1:
        sw = f'<div class="proto sp-sw"><span class="proto__l" id="sp-w">{_("Состояния экрана, только в макете", "Screen states, mockup only")}</span><div role="group" aria-labelledby="sp-w">' + ''.join(f'<button type="button" data-st="{s[0]}" aria-pressed="{"true" if n == 0 else "false"}">{s[1]}</button>' for n, s in enumerate(states)) + '</div></div>'
    return sw + f'<div id="sp">{one(states[0])}</div>' + ''.join(f'<template data-t="{s[0]}">{one(s)}</template>' for s in states)


MARK = {'': '', 'ok': f'<span class="sp-m is-ok">{ic("check", "ico")}</span>', 'bad': f'<span class="sp-m is-bad">{ic("x", "ico")}</span>', 'wait': f'<span class="sp-m">{ic("timer", "ico")}</span>'}


def mail(t):
    return btn(t, 'mailto:' + SUP, 'ghost')


def help_(t=None):
    return btn(t or _('Написать в поддержку', 'Contact support'), L('/contact'), 'ghost')


# ── отписка ───────────────────────────────────────────────────────────────
def unsubscribe():
    keep = lambda: listing(_('Что продолжит приходить', 'What you will still get'), [
        ('bell', _('Уведомления мониторинга', 'Monitoring alerts'), _('О сбое и о том, что сайт снова работает', 'When a site goes down and when it recovers')),
        ('file-text', _('Письма об оплате', 'Billing emails'), _('Платеж, окончание тарифа, исчерпанный лимит', 'Payments, plan expiry, limits reached')),
        ('lock', _('Безопасность аккаунта', 'Account security'), _('Подтверждение адреса и восстановление доступа', 'Address confirmation and access recovery'))])
    how = lambda: info(_('Другие способы', 'Other ways'), [
        (_('В аккаунте', 'In your account'), _('Настройки, переключатель «Советы, новости и предложения»', 'Settings, the “Tips, news and offers” switch')),
        (_('По почте', 'By email'), X(f'Напишите на {SUP} с адреса аккаунта, отпишем в день получения', f'Write to {SUP} from your account address, we unsubscribe you the same day'))])
    st = btn(_('Открыть настройки', 'Open settings'), L('/settings'), 'ghost')
    return screen(_('Отписка', 'Unsubscribe'), [
        ('ask', _('Из письма', 'From the email'), '', _('Отписаться от рекламных писем?', 'Unsubscribe from marketing emails?'), X(f'На {me()} перестанут приходить письма о новых функциях, тарифах и скидках.', f'We will stop sending news about features, plans and discounts to {me()}.'), acts(go(_('Отписаться', 'Unsubscribe'), 'done')), keep()),
        ('done', _('Готово', 'Done'), 'ok', _('Вы отписаны', 'You are unsubscribed'), X(f'Рекламных писем на {me()} больше не будет, запланированные тоже отменены. Передумаете — включите «Советы, новости и предложения» в настройках.', f'No more marketing emails to {me()}, the scheduled ones are cancelled too. If you change your mind, turn on “Tips, news and offers” in settings.'), acts(btn(_('На главную', 'Go to the home page'), X('index.html', 'en.html')), st), keep()),
        ('guest', _('Без ссылки', 'No link'), '', _('Отписаться от рекламных писем', 'Unsubscribe from marketing emails'), _('Откройте ссылку «Отписаться» внизу любого нашего письма. Если письма нет под рукой, войдите в аккаунт.', 'Open the “Unsubscribe” link at the bottom of any of our emails. No email at hand? Sign in to your account.'), acts(btn(_('Войти и отписаться', 'Sign in to unsubscribe'), L('/login'))), how()),
        ('bad', _('Ссылка не подошла', 'Link rejected'), 'bad', _('Ссылка не сработала', 'This link did not work'), _('Подписка не изменилась. Возможно, адрес скопирован не полностью или почта аккаунта с тех пор сменилась.', 'Your subscription has not changed. The address may be cut off, or the account email has changed since.'), acts(btn(_('Войти и отписаться', 'Sign in to unsubscribe'), L('/login')), mail(_('Отписаться письмом', 'Unsubscribe by email'))), how()),
        ('err', _('Сбой', 'Failure'), 'bad', _('Не удалось отписать', 'We could not unsubscribe you'), _('Ошибка на нашей стороне, подписка пока действует. Попробуйте еще раз.', 'Something failed on our side and the subscription is still active. Please try again.'), acts(go(_('Повторить', 'Try again'), 'done'), mail(_('Отписаться письмом', 'Unsubscribe by email'))), how())])


# ── смена почты ───────────────────────────────────────────────────────────
def email_change():
    new = X('n***@example.ru', 'n***@example.com')
    chg = lambda: info(_('Что изменится', 'What will change'), [
        (_('Вход', 'Sign-in'), X(f'По адресу {new}', f'With {new}')), (_('Другие устройства', 'Other devices'), _('Выйдут из аккаунта, войдите на них заново', 'Will be signed out, sign in again there')),
        (_('Мониторы и история', 'Monitors and history'), _('Останутся как были', 'Stay as they are'))])
    old = lambda: info(_('Как сменить почту', 'How to change your email'), [
        (_('Шаг 1', 'Step 1'), _('В настройках укажите новый адрес и текущий пароль', 'In settings enter the new address and your current password')), (_('Шаг 2', 'Step 2'), _('Откройте письмо на новом адресе, ссылка действует 24 часа', 'Open the email at the new address, the link works for 24 hours')),
        (_('Если это не вы', 'If this was not you'), _('Отмените смену по ссылке из письма на старом адресе', 'Cancel the change with the link sent to the old address'))])
    st = lambda: btn(_('Открыть настройки', 'Open settings'), L('/settings'))
    pw = lambda: btn(_('Сменить пароль', 'Change password'), L('/settings'))
    return screen(_('Смена почты', 'Email change'), [
        ('ask', _('Подтвердить', 'Confirm'), '', _('Подтвердите новую почту', 'Confirm your new email'), X(f'Адрес аккаунта сменится на {new}. До подтверждения работает прежний.', f'Your account email will change to {new}. The old one works until you confirm.'), acts(go(_('Подтвердить адрес', 'Confirm the address'), 'done')), chg()),
        ('done', _('Почта изменена', 'Changed'), 'ok', _('Почта изменена', 'Your email is changed'), X(f'Теперь входите по адресу {new}. Другие устройства отключены.', f'Sign in with {new} from now on. Other devices have been signed out.'), acts(btn(_('Войти', 'Sign in'), L('/login'))), chg()),
        ('cancel', _('Отменить', 'Cancel'), '', _('Отменить смену почты?', 'Cancel the email change?'), X(f'Кто-то запросил смену адреса аккаунта на {new}. Если это не вы, отмените смену и поменяйте пароль.', f'Someone asked to change the account email to {new}. If it was not you, cancel it and change your password.'), acts(go(_('Отменить смену', 'Cancel the change'), 'kept')), old()),
        ('kept', _('Отменено', 'Cancelled'), 'ok', _('Смена отменена', 'The change is cancelled'), _('Почта аккаунта осталась прежней. Если смену запросили не вы, поменяйте пароль: его ввели при запросе.', 'Your account email stays the same. If you did not ask for this, change your password: it was entered with the request.'), acts(pw()), old()),
        ('late', _('Ссылка истекла', 'Expired'), 'bad', _('Ссылка истекла', 'This link has expired'), _('Она действует 24 часа. Почта не изменилась, начните смену заново в настройках.', 'It works for 24 hours. Your email has not changed, start again in settings.'), acts(st()), old()),
        ('taken', _('Адрес занят', 'Address taken'), 'bad', _('Этот адрес уже занят', 'This address is already in use'), _('Пока ссылка ждала, на него зарегистрировали другой аккаунт. Почта не изменилась, укажите другой адрес.', 'Another account was registered with it while the link was waiting. Your email has not changed, choose another address.'), acts(st(), help_()), old()),
        ('sso', _('Вход через компанию', 'Company SSO'), 'bad', _('Почтой управляет ваша компания', 'Your company manages this email'), _('Вы входите через корпоративный SSO, поэтому сменить адрес здесь нельзя. Обратитесь к администратору компании.', 'You sign in through company SSO, so the address cannot be changed here. Ask your company administrator.'), acts(st()), old()),
        ('bad', _('Ссылка не подошла', 'Link rejected'), 'bad', _('Ссылка не сработала', 'This link did not work'), _('Заявку уже обработали, или адрес скопирован не полностью. Почта, которая указана сейчас, видна в настройках.', 'The request was already handled, or the address is cut off. Settings show the email currently on the account.'), acts(st(), help_()), old())])


# ── подтверждение мониторинга ─────────────────────────────────────────────
def watch_confirm():
    a = lambda k, r, e_: f'<a href="{k}{X("", "-en")}.html">{X(r, e_)}</a>'
    box = lambda i, req, t: f'<div><label class="sv-ok"><input type="checkbox" id="wc-{i}"{" required aria-describedby=\"wc-" + i + "-e\"" if req else ""}><span>{t}</span></label>' + (f'<p class="chk__err" id="wc-{i}-e" role="alert"></p>' if req else '') + '</div>'
    form = lambda: '<form class="sp-f" id="wc" novalidate>' + box('t', 1, X('Принимаю ' + a('offer', 'оферту', '') + ', с ' + a('privacy', 'политикой конфиденциальности', '') + ' ознакомлен(а)', 'I accept the ' + a('offer', '', 'Terms') + ' and have read the ' + a('privacy', '', 'Privacy Policy'))) + box('p', 1, X('Даю ' + a('consent', 'согласие на обработку персональных данных', ''), 'I give ' + a('consent', '', 'consent to the processing of my personal data'))) + box('m', 0, X('Хочу получать письма о новых функциях, тарифах и скидках. Это ' + a('marketing-consent', 'согласие на рекламу', '') + ', необязательно', 'Send me emails about new features, plans and discounts. This is ' + a('marketing-consent', '', 'consent to advertising') + ', optional')) + f'<div class="ctas"><button type="submit" class="btn btn--primary btn--lg">{_("Начать мониторинг", "Start monitoring")}</button></div></form>'
    what = lambda: info(_('Что будет', 'What happens next'), [(_('Адрес', 'Address'), '<code>https://example.ru/</code>' if not B.i else '<code>https://example.com/</code>'), (_('Уведомления', 'Alerts'), me()), (_('Аккаунт', 'Account'), _('Создадим бесплатный и войдем в него, пароль не нужен', 'We create a free one and sign you in, no password needed')), (_('Ссылка', 'Link'), _('Действует 2 часа и срабатывает один раз', 'Works for 2 hours, once'))])
    again = lambda: info(_('Как получить новую ссылку', 'How to get a new link'), [(_('Шаг 1', 'Step 1'), _('Проверьте сайт любым инструментом', 'Check the site with any tool')), (_('Шаг 2', 'Step 2'), _('Нажмите «Следить» и укажите почту', 'Press “Watch this” and enter your email')), (_('Шаг 3', 'Step 3'), _('Откройте письмо в течение 2 часов', 'Open the email within 2 hours'))])
    added = lambda s: info(_('Монитор', 'Monitor'), [(_('Адрес', 'Address'), '<code>https://example.ru/</code>' if not B.i else '<code>https://example.com/</code>'), (_('Аккаунт', 'Account'), me()), (_('Состояние', 'Status'), s)])
    login = lambda: btn(_('Войти', 'Sign in'), L('/login'))
    chk = lambda: btn(_('Проверить сайт', 'Check a website'), L('/tools'))
    h = X('example.ru', 'example.com')
    return screen(_('Подтверждение мониторинга', 'Confirm monitoring'), [
        ('ask', _('Новый адрес', 'New address'), '', X(f'Следить за {h}?', f'Watch {h}?'), X(f'Если сайт перестанет отвечать, напишем на {me()}.', f'If the site stops responding, we will email {me()}.'), form(), what()),
        ('made', _('Аккаунт создан', 'Account created'), 'ok', X(f'Следим за {h}', f'We are watching {h}'), _('Аккаунт создан, вы уже вошли. Первая проверка появится в истории монитора.', 'Your account is ready and you are signed in. The first check will appear in the monitor history.'), acts(btn(_('Открыть монитор', 'Open the monitor'), L('/monitors'))), added(_('Включен', 'On'))),
        ('have', _('Аккаунт уже был', 'Existing account'), 'ok', _('Монитор добавлен', 'The monitor is added'), X(f'Он в аккаунте {me()}. Войдите по паролю или по ссылке из письма.', f'It is in the account {me()}. Sign in with your password or an email link.'), acts(login()), added(_('Включен', 'On'))),
        ('other', _('Вы в другом аккаунте', 'Other account'), 'ok', _('Монитор добавлен в другой аккаунт', 'Added to another account'), X(f'Он в аккаунте {me()}, а в этом браузере вы вошли в другой.', f'It is in {me()}, while this browser is signed in to a different account.'), acts(btn(_('К моим мониторам', 'Go to my monitors'), L('/monitors'))), added(_('Включен', 'On'))),
        ('full', _('Лимит тарифа', 'Plan limit'), 'bad', _('Монитор не добавлен: лимит тарифа', 'Not added: plan limit reached'), _('Адрес подтвержден. Войдите, чтобы удалить лишний монитор или сменить тариф.', 'Your address is confirmed. Sign in to remove a monitor you no longer need or change the plan.'), acts(login(), btn(_('Сравнить тарифы', 'Compare plans'), L('/pricing'), 'ghost')), added(_('Не добавлен', 'Not added'))),
        ('late', _('Ссылка не подошла', 'Link rejected'), 'bad', _('Ссылка не сработала', 'This link did not work'), _('Она устарела или уже использована. Повторите проверку, чтобы получить новую.', 'It has expired or was already used. Run the check again to get a new one.'), acts(chk(), btn(_('Войти', 'Sign in'), L('/login'), 'ghost')), again()),
        ('many', _('Много попыток', 'Too many attempts'), 'bad', _('Слишком много попыток', 'Too many attempts'), _('Подождите 10 минут и откройте ссылку из письма еще раз.', 'Wait 10 minutes and open the link from the email again.'), acts(help_()), again()),
        ('deny', _('Адрес не подходит', 'Address refused'), 'bad', _('За этим адресом следить нельзя', 'This address cannot be watched'), _('Он внутренний или не открывается из интернета. Укажите публичный адрес сайта.', 'It is internal or not reachable from the internet. Use a public website address.'), acts(chk()), again()),
        ('err', _('Сбой', 'Failure'), 'bad', _('Не удалось включить мониторинг', 'We could not start monitoring'), _('Ошибка на нашей стороне. Повторите через минуту, ссылка из письма еще действует.', 'Something failed on our side. Try again in a minute, the link from the email still works.'), acts(go(_('Повторить', 'Try again'), 'ask'), help_()), again())])


# ── жалоба на отзыв ───────────────────────────────────────────────────────
def complaint():
    r = lambda: btn(_('Правила отзывов', 'Review rules'), 'reviews-rules' + X('', '-en') + '.html#complaints', 'ghost')
    how = lambda n: f'<aside class="frame res sp-i" aria-labelledby="sp-h">{bar("sp-h", _("Как рассматривается жалоба", "How a report is handled"))}<ol class="sp-n">' + ''.join(f'<li{" class=\"is-on\" aria-current=\"step\"" if k == n else ""}><b>{a}</b><p>{b}</p></li>' for k, (a, b) in enumerate([
        (_('Вы подтверждаете почту', 'You confirm your email'), _('Ссылка действует 48 часов', 'The link works for 48 hours')), (_('Модератор проверяет отзыв', 'A moderator reviews it'), _('По основаниям из раздела 4 правил отзыв обычно скрывают сразу', 'On the grounds in section 4 of the rules it is usually hidden at once')), (_('Вы получаете ответ', 'You get an answer'), _('Решение и причина придут на почту за 10 рабочих дней', 'The decision and its grounds arrive within 10 business days'))])) + '</ol></aside>'
    return screen(_('Жалоба на отзыв', 'Report a review'), [
        ('ask', _('Подтвердить', 'Confirm'), '', _('Подтвердите жалобу на отзыв', 'Confirm your report'), _('Жалобу отправили с вашей почты. Пока вы ее не подтвердите, мы ее не рассматриваем.', 'A report was sent with your email. We do not consider it until you confirm.'), acts(go(_('Подтвердить жалобу', 'Confirm the report'), 'hidden'), r()), how(0)),
        ('hidden', _('Отзыв скрыт', 'Review hidden'), 'ok', _('Жалоба принята, отзыв скрыт', 'Report accepted, review hidden'), _('Отзыв не виден на сайте до решения модератора. Ответ придет на почту в течение 10 рабочих дней.', 'The review is off the site until a moderator decides. We will email you within 10 business days.'), acts(r()), how(1)),
        ('queue', _('В очереди', 'Queued'), 'ok', _('Жалоба передана модератору', 'Your report is with a moderator'), _('Отзыв пока остается на сайте. Ответ придет на почту в течение 10 рабочих дней.', 'The review stays on the site for now. We will email you within 10 business days.'), acts(r()), how(1)),
        ('bad', _('Ссылка не подошла', 'Link rejected'), 'bad', _('Ссылка не сработала', 'This link did not work'), _('Прошло больше 48 часов, или жалоба уже подтверждена. Если нужно, отправьте ее заново кнопкой под отзывом.', 'More than 48 hours have passed, or the report is already confirmed. If needed, send it again with the button under the review.'), acts(r(), help_()), how(0)),
        ('old', _('Страница устарела', 'Page expired'), 'bad', _('Страница устарела', 'This page has expired'), _('Жалоба еще не подтверждена. Откройте ссылку из письма еще раз.', 'The report is not confirmed yet. Open the link from the email again.'), acts(r()), how(0))])


# ── оплата ────────────────────────────────────────────────────────────────
def paid():
    p = next(x for x in D.PLANS if x[0] == 'pro')
    pay = lambda s: info(_('Платеж', 'Payment'), [(_('Что оплачено', 'Item'), X(f'Тариф «{p[1]}», месяц', f'{p[2]} plan, one month')), (_('Сумма', 'Amount'), price(p)), (_('Состояние', 'Status'), s)], _('пример', 'example'))
    where = lambda: info(_('Где найти платеж', 'Where to find a payment'), [(_('Счета', 'Invoices'), _('Кабинет, раздел «Оплата»', 'Dashboard, Billing')), (_('Чек', 'Receipt'), _('Приходит на почту, указанную при оплате', 'Sent to the email used for payment')), (_('Вопрос', 'Question'), X(f'{SUP}, приложите номер платежа', f'{SUP}, include the payment number'))])
    dash = lambda k='primary': btn(_('Перейти в кабинет', 'Go to the dashboard'), L('/dashboard'), k)
    more = lambda: btn(_('Оплатить снова', 'Pay again'), L('/upgrade'))
    note = lambda t: f'<p class="sp-w" role="status">{ic("timer")}<span>{t}</span></p>'
    return screen(_('Статус оплаты', 'Payment status'), [
        ('paid', _('Оплачено', 'Paid'), 'ok', _('Оплата прошла', 'Payment complete'), _('Тариф уже включен, ждать ничего не нужно. Чек придет на почту.', 'Your plan is already on, no need to wait. The receipt will arrive by email.'), acts(dash(), btn(_('Добавить монитор', 'Add a monitor'), L('/monitors'), 'ghost')), pay(_('Зачислен', 'Received'))),
        ('wait', _('Подтверждается', 'Confirming'), 'wait', _('Ждем подтверждения оплаты', 'Waiting for confirmation'), _('Обычно это занимает до минуты. Страницу можно закрыть: тариф включится сам.', 'It usually takes under a minute. You can close this page: the plan switches on by itself.'), note(_('Проверяем каждые 5 секунд', 'Checking every 5 seconds')) + acts(dash('ghost')), pay(_('Подтверждается', 'Confirming'))),
        ('fail', _('Не прошла', 'Failed'), 'bad', _('Оплата не прошла', 'The payment did not go through'), _('Тариф не изменился. Если деньги все же списались, напишите нам и приложите номер платежа.', 'Your plan has not changed. If money was taken anyway, write to us with the payment number.'), acts(more(), help_()), pay(_('Не оплачен', 'Not paid'))),
        ('none', _('Платежей нет', 'No payments'), '', _('Недавних платежей нет', 'No recent payments'), _('За последние сутки на этом аккаунте не было счетов. Проверьте, в тот ли аккаунт вы вошли.', 'There were no invoices on this account in the last day. Check that you are signed in to the right one.'), acts(btn(_('Выбрать тариф', 'Choose a plan'), L('/pricing')), help_()), where()),
        ('unk', _('Статус неизвестен', 'Status unknown'), 'wait', _('Не можем прочитать статус', 'We cannot read the status'), _('Попробуем еще раз сами. Если платеж прошел, тариф включится в любом случае.', 'We will try again on our own. If the payment went through, the plan switches on either way.'), note(_('Повторяем каждые 5 секунд', 'Retrying every 5 seconds')) + acts(dash('ghost'), help_()), where()),
        ('guest', _('Без входа', 'Signed out'), '', _('Войдите, чтобы увидеть платеж', 'Sign in to see your payment'), _('Платеж привязан к аккаунту. Тариф включится, даже если сейчас не входить.', 'The payment is tied to your account. The plan switches on even if you do not sign in now.'), acts(btn(_('Войти', 'Sign in'), L('/login'))), where())])


def unpaid():
    why = listing(_('Почему так бывает', 'Why this happens'), [
        ('timer', _('Окно оплаты закрыто', 'The payment window was closed'), _('Платеж не успели подтвердить в банке', 'The payment was not confirmed in time')),
        ('x', _('Банк отклонил операцию', 'The bank declined it'), _('Причину подскажет банк. Можно оплатить другой картой или через СБП', 'Your bank can tell you why. Try another card or SBP')),
        ('alert-triangle', _('Не хватило денег или лимита', 'Balance or limit too low'), _('Проверьте баланс и лимит на оплату в интернете', 'Check the balance and the online payment limit'))])
    return screen(_('Оплата не завершена', 'Payment not completed'), [('fail', '', 'bad', _('Оплата не завершена', 'Payment not completed'), _('Платеж отменен или не прошел, тариф не изменился. Если банк все же списал деньги, напишите нам и приложите номер платежа.', 'The payment was cancelled or failed, your plan has not changed. If the bank took the money anyway, write to us with the payment number.'), acts(btn(_('Попробовать снова', 'Try again'), L('/upgrade')), help_()), why)])


# ── 403 ───────────────────────────────────────────────────────────────────
RID = '6f1c2a90-4b7e-4d15-9c38-0a5e7d21b46f'


def forbidden():
    rows = [(_('Код', 'Code'), '403 Forbidden'), (_('Номер запроса', 'Request ID'), f'<code id="rq-id">{RID}</code>'), (_('Время, UTC', 'Time, UTC'), '<time id="rq-t" datetime="2026-12-29T09:14:05Z">2026-12-29 09:14:05</time>'), (_('Адрес', 'Address'), '<code>/reports</code>'), (_('Сеть', 'Network'), '<code>203.0.113.0/24</code>')]
    right = lambda: f'<aside class="frame res sp-i" aria-labelledby="sp-h">{bar("sp-h", _("Данные запроса", "Request details"), _("пример", "example"))}{dl(rows)}<button type="button" class="btn btn--ghost" data-rq>{ic("copy")}<span>{_("Скопировать для поддержки", "Copy for support")}</span></button><p class="sr" id="rq-n" role="status"></p></aside>'
    sup = lambda: btn(_('Написать в поддержку', 'Contact support'), 'contact' + X('', '-en') + f'.html?from=error&amp;request_id={RID}&amp;status=403', 'ghost')
    return screen(_('Нет доступа', 'Access denied'), [
        ('guest', _('Без входа', 'Signed out'), '', _('Нет доступа к этой странице', 'You cannot open this page'), _('Она доступна после входа. Если вы уже входили, сессия могла закончиться.', 'It is available after you sign in. If you were signed in, the session may have ended.'), acts(btn(_('Войти', 'Sign in'), L('/login')), sup()), right()),
        ('role', _('Нет прав', 'No permission'), '', _('Вашему аккаунту эта страница недоступна', 'Your account cannot open this page'), _('Попросите владельца команды выдать доступ или войдите в другой аккаунт.', 'Ask the team owner for access or sign in with another account.'), acts(btn(_('Сменить аккаунт', 'Switch account'), L('/login')), sup()), right()),
        ('block', _('Сработала защита', 'Blocked'), '', _('Запрос остановила защита', 'Our protection stopped this request'), _('Так бывает, когда из одной сети приходит много запросов подряд. Подождите минуту и обновите страницу. Если не помогло, напишите нам.', 'This happens when one network sends many requests in a row. Wait a minute and reload the page. If that does not help, write to us.'), acts(f'<button type="button" class="btn btn--primary btn--lg" data-re>{_("Обновить страницу", "Reload the page")}</button>', sup()), right())])
