"""Формы добавления кабинета: выдвижная панель справа (на телефоне — снизу во весь экран).

Каждая кнопка «Добавить/Создать/Подключить», которая раньше показывала тост «Демо: форма…»,
открывает здесь настоящую форму: группы полей, подсказки, проверка с ошибкой под полем,
сохранение с ожиданием, подтверждение закрытия с несохраненными данными и результат —
новая строка в таблице раздела (подсвечена) или отметка «Подключен».

Описание поля: F(вид, имя, подпись, ...). Виды: text, url (адрес сайта), path (страница или адрес),
email, password, textarea, select, seg (выбор одного), checks (несколько), code (короткий код).
rule — дополнительная проверка: cron, kv (ИМЯ=значение), lines:5-20, inn, kpp, digits:6, len:32, slug.
when='поле=значение' — поле видно только при этом выборе.
Шаблон строки (row): {поле}, {поле:преобразование}, {a|b|=литерал} — первое непустое.
"""
from html import escape as e


def F(kind, name, label, req=False, ph='', hint='', opts=(), on=(), cur=0, rule='', when='', need='', mono=False, rows=4, pre='', auto='', msg=''):
    return dict(kind=kind, name=name, label=label, req=req, ph=ph, hint=hint, opts=opts, on=on, cur=cur, rule=rule,
                when=when, need=need, mono=mono, rows=rows, pre=pre, auto=auto, msg=msg)


def G(title, *fields):
    return (title, fields)


TEAM = ['Анна (вы)', 'Борис', 'Без ответственного']
EVERY = ['каждые 5 минут', 'каждые 15 минут', 'каждый час', 'каждые 6 часов', 'каждый день']

# id, заголовок, пояснение, группы, кнопка, тост (с {поле}), куда вставить строку (заголовок карточки), шаблон строки
SHEETS = [
    ('cron', 'Новая cron-задача', 'Скрипт по расписанию шлет сигнал на ваш адрес. Сигнал не пришел вовремя — придет тревога.', [
        G('Задача', F('text', 'name', 'Название', True, 'Например, ночная выгрузка 1С', 'Так задача будет подписана в тревоге', need='Назовите задачу, чтобы узнать ее в тревоге')),
        G('Расписание',
          F('seg', 'mode', 'Как задать', opts=('Интервал', 'Расписание cron')),
          F('select', 'every', 'Как часто', opts=EVERY, cur=4, when='mode=Интервал'),
          F('text', 'cron', 'Выражение cron', True, '0 3 * * *', 'Пять полей: минута, час, день, месяц, день недели', rule='cron', when='mode=Расписание cron', need='Впишите расписание, например 0 3 * * *', mono=True),
          F('select', 'grace', 'Допуск опоздания', opts=('5 мин', '15 мин', '30 мин', '1 ч'), cur=1, hint='Столько ждем после срока, прежде чем поднять тревогу')),
        G('Куда сообщать', F('checks', 'ch', 'Каналы', opts=('Почта', 'Telegram', 'MAX', 'Push в браузере'), on=(0, 1)))],
     'Создать задачу', 'Задача «{name}» создана. Адрес для сигнала — в блоке «Как подключить»', 'Задачи',
     '<tr><td><b>{name}</b><br><span class="mut">{every|=по расписанию cron}</span></td><td class="mono">{cron|=—}</td><td>—</td><td>{grace}</td><td><span class="st wr-t"><span class="dot dot--wr"></span>Ждем первый сигнал</span></td></tr>'),

    ('env', 'Новое окружение', 'Набор адресов и переменных для синтетических проверок: боевое, тестовое, предпрод.', [
        G('Окружение',
          F('text', 'name', 'Название', True, 'Например, тестовое', need='Назовите окружение'),
          F('url', 'base', 'Базовый адрес', True, 'test.shop-romashka.ru', 'Подставится в проверки вместо адреса боевого сайта')),
        G('Данные для шагов',
          F('textarea', 'vars', 'Переменные', ph='TEST_SKU=12345', hint='По одной в строке: ИМЯ=значение', rule='kv', mono=True, rows=3),
          F('textarea', 'sec', 'Секреты', ph='TEST_PASSWORD=…', hint='Значения шифруем и больше не показываем, даже вам', rule='kv', mono=True, rows=3))],
     'Создать окружение', 'Окружение «{name}» создано. Выберите его в настройках проверки', 'Окружения',
     '<tr><td><b>{name}</b></td><td>{vars:keys|=—}</td><td>{sec:keys|=—}</td><td>пока нигде</td></tr>'),

    ('asset', 'Новый актив', 'Сайт, поддомен или сервис компании. Сроки и изменения начнем собирать сразу.', [
        G('Что добавить',
          F('url', 'addr', 'Адрес', True, 'Например, pay.shop-romashka.ru'),
          F('select', 'type', 'Тип', opts=('Сайт', 'Поддомен', 'API', 'Домен', 'Сервис', 'Почта'))),
        G('Кто отвечает',
          F('seg', 'crit', 'Критичность', opts=('Высокая', 'Средняя', 'Низкая'), cur=1, hint='Высокая — сбой бьет по выручке, тревога без тихих часов'),
          F('select', 'owner', 'Ответственный', opts=TEAM)),
        G('Проверки', F('checks', 'chk', 'Добавить сразу', opts=('Доступность', 'SSL', 'Срок домена', 'DNS'), on=(0, 1, 2)))],
     'Добавить актив', 'Актив {addr} добавлен, первые проверки через минуту', 'Активы',
     '<tr><td><b>{addr}</b></td><td>{type}</td><td>{crit:pill}</td><td>—</td><td class="r">{chk:count}</td><td class="r">0</td><td>добавлен сейчас</td></tr>'),

    ('perf', 'Новая страница для замера скорости', 'Будем проверять скорость по расписанию и сообщим, если страница станет медленнее.', [
        G('Страница', F('path', 'url', 'Адрес страницы', True, '/catalog или shop-romashka.ru/catalog', 'Путь от корня сайта или полный адрес')),
        G('Как проверять',
          F('seg', 'dev', 'Устройство', opts=('Телефон и компьютер', 'Только телефон', 'Только компьютер')),
          F('select', 'every', 'Как часто', opts=('каждые 6 часов', 'каждые 12 часов', 'раз в сутки')),
          F('select', 'alert', 'Сообщить, если', opts=('оценка ниже 50', 'оценка ниже 70', 'оценка ниже 90', 'не сообщать'), cur=1))],
     'Добавить страницу', 'Страница {url} добавлена, первый замер через минуту', 'Страницы',
     '<tr><td>{url}</td><td class="r"><span class="mut">ждем</span></td><td class="r"><span class="mut">ждем</span></td><td class="r">—</td><td><span class="mut">первый замер через минуту</span></td></tr>'),

    ('ai', 'Новый проект AI-видимости', 'Раз в неделю зададим нейросетям вопросы ваших покупателей и посчитаем, как часто упоминают вас.', [
        G('Бренд',
          F('url', 'dom', 'Сайт', True, 'shop-romashka.ru'),
          F('text', 'brand', 'Название бренда', True, 'Ромашка', need='Укажите, как называется бренд'),
          F('text', 'alias', 'Другие написания', ph='Romashka, «Ромашка-косметика»', hint='Через запятую: как еще вас называют покупатели')),
        G('Вопросы покупателей',
          F('textarea', 'q', 'Вопросы', True, 'где купить натуральную косметику\nлучший интернет-магазин косметики в Москве', 'От 5 до 20, по одному в строке. Пишите так, как спрашивают люди', rule='lines:5-20', rows=6, need='Добавьте от 5 до 20 вопросов')),
        G('Где спрашивать', F('checks', 'eng', 'Нейросети', opts=('YandexGPT', 'GigaChat', 'DeepSeek', 'Perplexity'), on=(0, 1, 2)))],
     'Создать проект', 'Проект «{brand}» создан: вопросов {q:lines}. Первые ответы — в течение часа', '', ''),

    ('seo', 'Новый сайт под контролем SEO', 'После каждой выкладки сравним теги ключевых страниц с прошлой версией.', [
        G('Сайт',
          F('url', 'site', 'Адрес сайта', True, 'shop-romashka.ru'),
          F('textarea', 'pages', 'Ключевые страницы', ph='/\n/catalog\n/cart', hint='По одному адресу в строке, до 50 на тарифе', rows=4, rule='lines:0-50')),
        G('Что сравнивать', F('checks', 'what', 'Теги', opts=('title', 'description', 'canonical', 'robots', 'h1', 'Код ответа'), on=(0, 1, 2, 3, 5))),
        G('Когда', F('seg', 'when', 'Сравнивать', opts=('После каждой выкладки', 'Раз в сутки'), hint='После выкладки — по вызову адреса из CI, адрес покажем после создания'))],
     'Взять под контроль', 'Сайт {site} под контролем. Первый снимок тегов — эталон', '', ''),

    ('pin', 'Закрепить страницу', 'Страница попадет в каждое сравнение после выкладки.', [
        G('Страница', F('path', 'page', 'Адрес страницы', True, '/delivery'))],
     'Закрепить', 'Страница {page} закреплена, снимаем эталон', 'Закрепленные страницы',
     '<tr><td>{page}</td><td><span class="mut">эталон снимается</span></td><td>—</td><td>—</td></tr>'),

    ('tag', 'Новый тег', 'Ярлык для мониторов: по нему фильтруют список, направляют уведомления и собирают отчеты.', [
        G('Тег',
          F('text', 'name', 'Название', True, 'например, витрина', hint='Коротко и по делу: «оплата», «ночь», «клиент Север»', rule='tagname', need='Назовите тег, например «витрина»'),
          F('seg', 'color', 'Цвет', opts=('Синий', 'Красный', 'Желтый', 'Зеленый', 'Фиолетовый'))),
        G('Где действует',
          F('seg', 'scope', 'Область', opts=('Для всех сайтов', 'Для одного сайта'), hint='Общий тег можно ставить мониторам любого сайта. Тег сайта виден только у его мониторов'),
          F('select', 'site', 'Сайт', opts=('shop-romashka.ru', 'romashka-blog.ru', 'romashka.ru'), when='scope=Для одного сайта')),
        G('Мониторы и уведомления',
          F('checks', 'mons', 'Сразу поставить тег мониторам', opts=('shop-romashka.ru — HTTP', 'api.shop-romashka.ru — API', 'shop-romashka.ru — SSL', 'romashka-blog.ru — HTTP', 'cdn.shop-romashka.ru — Ping', 'Ночная выгрузка 1С — Cron'), hint='Можно пропустить и назначить позже: отметьте мониторы в списке и нажмите «Назначить тег»'),
          F('select', 'route', 'Куда уведомлять о мониторах с тегом', opts=('Как настроено у монитора', 'Telegram команды', 'Только почта, без звонков', 'Звонок дежурному')))],
     'Создать тег', 'Тег «{name}» создан', 'Теги',
     '<tr><td><span class="tagc tagc--{color:tagc}">{name}</span></td><td>{site|=Все сайты}</td><td class="r">{mons:count}</td><td>{route}</td><td></td></tr>'),
    ('tagset', 'Назначить тег', 'Тег встанет у мониторов, отмеченных в списке. Общие теги подходят любому сайту, теги сайта — только его мониторам.', [
        G('Тег',
          F('select', 'tag', 'Тег', opts=('критично', 'ночь', 'магазин', 'оплата'), hint='«магазин» и «оплата» — теги сайта shop-romashka.ru: мониторам других сайтов они не ставятся'),
          F('seg', 'act', 'Действие', opts=('Поставить', 'Снять')))],
     'Применить', 'Тег «{tag}» обновлен у выбранных мониторов', '', ''),
    ('rival', 'Новый конкурент', 'Сообщим, когда у конкурента меняются цены, страницы или сайт перестает отвечать.', [
        G('Конкурент',
          F('url', 'site', 'Сайт конкурента', True, 'natura-shop.ru'),
          F('text', 'name', 'Как подписать', ph='Натура', hint='Так конкурент будет назван в сводке')),
        G('Что отслеживать',
          F('checks', 'what', 'Изменения', opts=('Цены', 'Новые и удаленные страницы', 'Тексты и заголовки', 'Скорость', 'Сбои и недоступность'), on=(0, 1, 4)),
          F('textarea', 'price', 'Страницы с ценами', ph='/catalog/krem-dlya-ruk', hint='Если следите за ценами: карточки или раздел каталога, по одному в строке', rows=3))],
     'Добавить конкурента', 'Конкурент {site} добавлен. Первую сводку пришлем завтра утром', 'Конкуренты',
     '<tr><td><b>{site}</b></td><td class="r">0</td><td>—</td><td><button type="button" class="sw" role="switch" aria-checked="true" aria-label="Следить за {site}"></button></td></tr>'),

    ('ct', 'Домен в слежение за сертификатами', 'Сообщим о каждом новом сертификате на домен в публичных журналах.', [
        G('Домен',
          F('url', 'dom', 'Домен', True, 'romashka.ru'),
          F('checks', 'sub', 'Охват', opts=('Включая все поддомены',), on=(0,))),
        G('Свои сертификаты',
          F('checks', 'ca', 'Центры, которыми пользуетесь', opts=('Let’s Encrypt', 'GlobalSign', 'Sectigo', 'НУЦ Минцифры'), on=(0,), hint='Их сертификаты не будем считать подозрительными'),
          F('select', 'to', 'Кому сообщать', opts=('Во все каналы тревог', 'Только на почту')))],
     'Начать слежение', 'Домен {dom} добавлен. Покажем сертификаты за последние 90 дней', '', ''),

    ('path', 'Новый путь выручки', 'Робот проходит путь покупателя по шагам и считает, сколько заказов теряется при сбое.', [
        G('Путь',
          F('text', 'name', 'Название', True, 'Например, оформление заказа', need='Назовите путь'),
          F('textarea', 'steps', 'Шаги', True, '/\n/catalog\n/cart\n/checkout', 'Адреса по порядку, по одному в строке, от 2 до 10', rule='lines:2-10', rows=5, need='Добавьте от 2 до 10 шагов')),
        G('Расчет потерь',
          F('select', 'every', 'Как часто проходить', opts=EVERY[:3], cur=1),
          F('code', 'flow', 'Заказов в час в норме', ph='42', hint='От этого числа считаем потери, если путь сломан', rule='digits:1-6'))],
     'Добавить путь', 'Путь «{name}» добавлен, первый прогон через минуту', 'Пути выручки',
     '<tr><td>{name}</td><td><span class="pill">Первый прогон</span></td><td>—</td><td>{flow:perh|=—}</td><td>—</td></tr>'),

    ('vis', 'Новая страница для визуального сравнения', 'Первый снимок станет эталоном, дальше сравним каждый новый и покажем разницу.', [
        G('Страница', F('path', 'url', 'Адрес страницы', True, '/catalog')),
        G('Как сравнивать',
          F('checks', 'w', 'Ширина экрана', opts=('1440', '1024', '390'), on=(0, 2), need='Выберите хотя бы одну ширину', req=True),
          F('select', 'thr', 'Сообщать, если отличие больше', opts=('1% площади', '3% площади', '5% площади'), cur=1),
          F('textarea', 'ign', 'Не сравнивать блоки', ph='.promo-banner\n#counter', hint='CSS-селекторы того, что меняется само: баннеры, счетчики, слайдеры', rows=3, mono=True))],
     'Добавить страницу', 'Страница {url} добавлена, эталонный снимок через 2–3 минуты', 'Страницы',
     '<tr><td><b>{url}</b></td><td>{w:and}</td><td><span class="pill">Эталон снимается</span></td><td class="r">—</td><td>сейчас</td></tr>'),

    ('comp', 'Новый компонент статус-страницы', 'Компонент — то, что видят клиенты: «Сайт», «Оплата». Его состояние берется из мониторов.', [
        G('Компонент',
          F('text', 'name', 'Название для клиентов', True, 'Например, Доставка', need='Назовите компонент'),
          F('text', 'desc', 'Пояснение', ph='Расчет стоимости и трекинг', hint='Видно клиентам под названием'),
          F('select', 'grp', 'Группа', opts=('Сайт', 'Оплата', 'API', 'Без группы'))),
        G('Откуда брать состояние', F('checks', 'mon', 'Мониторы', opts=('shop-romashka.ru', 'api.shop-romashka.ru', 'Оплата: /checkout', 'romashka-blog.ru'), on=(0,), req=True, need='Выберите хотя бы один монитор', hint='Худший из выбранных определяет состояние'))],
     'Добавить компонент', 'Компонент «{name}» добавлен в конец списка', '', ''),

    ('stp', 'Новая статус-страница', 'Отдельная страница для другого бренда, сервиса или клиента агентства.', [
        G('Страница',
          F('text', 'name', 'Название', True, 'Например, Ромашка API', need='Назовите страницу'),
          F('text', 'slug', 'Адрес', True, 'romashka-api', 'Латиница, цифры и дефис', rule='slug', pre='enterno.io/status/', need='Придумайте адрес страницы', mono=True)),
        G('Доступ', F('seg', 'vis', 'Кто видит', opts=('Все по ссылке', 'По паролю', 'Только команда')))],
     'Создать страницу', 'Страница «{name}» создана: enterno.io/status/{slug}', '', ''),

    ('dom', 'Новый домен', 'Напомним об оплате домена заранее, чтобы его не перехватили.', [
        G('Домен', F('url', 'dom', 'Домен', True, 'romashka.ru')),
        G('Напоминания', F('checks', 'days', 'Напомнить за', opts=('60 дней', '30 дней', '14 дней', '7 дней', '1 день'), on=(1, 2, 3, 4)))],
     'Добавить домен', 'Домен {dom} добавлен. Срок узнаем из WHOIS за минуту', '', ''),

    ('recip', 'Получатель оповещений без входа', 'Получает только выбранные тревоги. В кабинет не входит и место в команде не занимает.', [
        G('Получатель',
          F('text', 'name', 'Кто это', True, 'например, Директор или Чат разработки', need='Назовите получателя'),
          F('seg', 'ch', 'Канал', opts=('Почта', 'Telegram', 'Звонок и SMS')),
          F('email', 'mail', 'Почта', True, 'name@company.ru', when='ch=Почта', need='Укажите почту', auto='email'),
          F('text', 'tg', 'Имя в Telegram или ссылка на чат', True, '@romashka_dev', 'Для чата: добавьте в него бота enterno, он пришлет ссылку', when='ch=Telegram', need='Укажите имя или ссылку на чат'),
          F('text', 'tel', 'Телефон', True, '+7 900 000-00-00', when='ch=Звонок и SMS', rule='tel', need='Укажите телефон', auto='tel')),
        G('Что присылать',
          F('checks', 'what', 'События', opts=('Сбои и восстановления', 'Только критичные сбои', 'Сроки SSL и доменов', 'Утренняя сводка'), on=(0,), req=True, need='Выберите хотя бы одно событие'),
          F('select', 'scope', 'По каким мониторам', opts=('Все мониторы', 'Группа «Магазин»', 'Группа «Блог»', 'Тег «оплата»', 'Тег «ночь»'), hint='Группы и теги — с тарифа «Штурман», на «Пионере» — все мониторы')),
        G('Подтверждение', F('note', 'n1', 'Пришлем код или ссылку. Пока получатель не подтвердит, тревоги ему не уходят. В каждом сообщении есть ссылка «Отписаться».'))],
     'Добавить получателя', 'Получатель «{name}» добавлен. Ждем подтверждения', 'Оповещения без входа',
     '<tr><td><b>{name}</b></td><td>{ch}<br><span class="mut">{mail|tg|tel}</span></td><td>{what:and}<br><span class="mut">{scope}</span></td><td><span class="pill pill--wr">Ждет подтверждения</span></td><td></td></tr>'),
    ('access', 'Доступ участника', 'Что участник видит и правит. Роль решает, что можно делать, доступ — с какими мониторами.', [
        G('Участник', F('select', 'who', 'Участник', opts=('Борис', 'Вера', 'Глеб', 'Дарья'))),
        G('Мониторы',
          F('seg', 'scope', 'Доступ', opts=('Все мониторы', 'Выбранные группы', 'Выбранные теги')),
          F('checks', 'grp', 'Группы', opts=('Магазин', 'Блог', 'Корпоративный сайт', 'Внутренние сервисы'), req=True, when='scope=Выбранные группы', need='Выберите хотя бы одну группу'),
          F('checks', 'tags', 'Теги', opts=('оплата', 'ночь', 'критично', 'магазин'), req=True, when='scope=Выбранные теги', need='Выберите хотя бы один тег'),
          F('note', 'n1', 'Новые мониторы в этих группах или с этими тегами участник увидит сразу. Остальные мониторы, их инциденты и отчеты скрыты.'))],
     'Сохранить доступ', 'Доступ сохранен: {who}', '', ''),
    ('swap', 'Поменяться сменой', 'Заменяющий получит уведомление и должен принять смену. Пока не принял, дежурит прежний.', [
        G('Смена',
          F('select', 'shift', 'Какую смену', opts=('Ср 16.12, ночь — Борис', 'Чт 17.12, день — Вера', 'Чт 17.12, ночь — Глеб', 'Пт 18.12, день — Анна')),
          F('select', 'to', 'Кто заменит', opts=('Анна', 'Борис', 'Вера', 'Глеб'), cur=2, rule='other:shift', msg='{v} и так дежурит в эту смену: выберите другого')),
        G('Комментарий', F('textarea', 'why', 'Для заменяющего', ph='Например: утром врач, вернусь к 12:00', rows=2))],
     'Предложить замену', 'Замену предложили: {to} получит уведомление', 'Замены и отпуска',
     '<tr><td>{shift}</td><td>{to}</td><td><span class="pill pill--wr">Ждет ответа</span></td></tr>'),
    ('away', 'Отпуск', 'На время отпуска смены уйдут другому, а тревоги не будут будить.', [
        G('Кто и когда',
          F('select', 'who', 'Участник', opts=('Анна (вы)', 'Борис', 'Вера', 'Глеб')),
          F('text', 'from', 'С', True, 'дд.мм', rule='ddmm', need='Укажите дату начала'),
          F('text', 'till', 'По', True, 'дд.мм', rule='ddmm-after:from', need='Укажите дату окончания')),
        G('На время отпуска',
          F('select', 'sub', 'Смены передать', opts=('Борис', 'Вера', 'Глеб', 'Решить позже'), rule='other:who', msg='{v} сам уходит в отпуск: передайте смены другому'),
          F('checks', 'mute', 'Тревоги', opts=('Присылать только критичные',), on=(0,)))],
     'Запланировать', 'Отпуск запланирован, смены у: {sub}', 'Замены и отпуска',
     '<tr><td>Отпуск {from}–{till}</td><td>{who}, смены у: {sub}</td><td><span class="pill pill--up">Запланирован</span></td></tr>'),
    ('owner', 'Передать владение', 'Новый владелец получит оплату, тариф, роли и право удалить пространство. Вы станете администратором.', [
        G('Кому', F('select', 'to', 'Новый владелец', opts=('Борис — администратор, 2FA включена',), hint='Передать можно только администратору с включенной 2FA')),
        G('Подтверждение',
          F('password', 'pw', 'Ваш пароль', True, '', 'Подтверждает, что передаете вы', need='Введите пароль', auto='current-password'),
          F('note', 'n1', 'Борис получит письмо и должен принять передачу за 72 часа. До этого владелец — вы, передачу можно отменить.'))],
     'Передать владение', 'Запрос отправлен Борису. Владелец сменится после его согласия', '', ''),

    ('email', 'Смена почты для входа', 'Пришлем ссылку на новую почту. Пока вы не перейдете по ней, вход остается по старой.', [
        G('Новая почта',
          F('email', 'mail', 'Новая почта', True, 'name@company.ru', auto='email'),
          F('password', 'pw', 'Текущий пароль', True, '', 'Подтверждает, что почту меняете вы', need='Введите текущий пароль', auto='current-password'))],
     'Отправить ссылку', 'Ссылку отправили на {mail}. Почта сменится после перехода по ней', '', ''),

    ('req', 'Реквизиты для счетов', 'Счета и закрывающие документы будут выходить на эту организацию.', [
        G('Организация',
          F('text', 'org', 'Название', True, 'ООО «Ромашка»', need='Укажите название организации', auto='organization'),
          F('code', 'inn', 'ИНН', True, '10 или 12 цифр', rule='inn', need='Укажите ИНН'),
          F('code', 'kpp', 'КПП', ph='9 цифр', hint='Только для юрлиц', rule='kpp')),
        G('Документы',
          F('textarea', 'addr', 'Юридический адрес', ph='Город, улица, дом', rows=2),
          F('email', 'mail', 'Почта для счетов', ph='buh@company.ru', hint='Сюда придут счета и акты, если не подключен ЭДО'))],
     'Сохранить реквизиты', 'Реквизиты сохранены. Следующий счет выйдет на {org}', '', ''),
]

HOOK_EV = F('select', 'ev', 'Что присылать', opts=('Все тревоги и восстановления', 'Только критичные', 'Тревоги, восстановления и сроки'))
CH_SHEETS = {
    'MAX': ('Подключить MAX', 'Запасной канал на случай, если Telegram недоступен.', [
        G('Шаг 1', F('note', 'n1', 'Найдите в MAX бота enterno и нажмите «Начать». Бот пришлет шестизначный код.')),
        G('Шаг 2', F('code', 'code', 'Код от бота', True, '6 цифр', rule='digits:6', need='Введите код от бота', auto='one-time-code'), HOOK_EV)]),
    'Slack': ('Подключить Slack', 'Тревоги придут в выбранный канал Slack.', [
        G('Канал', F('url', 'hook', 'Адрес входящего вебхука', True, 'https://hooks.slack.com/services/…', 'В Slack: приложение Incoming Webhooks → канал → скопировать адрес', rule='https', need='Вставьте адрес вебхука'), HOOK_EV)]),
    'Microsoft Teams': ('Подключить Microsoft Teams', 'Тревоги придут в канал Teams.', [
        G('Канал', F('url', 'hook', 'Адрес входящего вебхука', True, 'https://…webhook.office.com/…', 'В Teams: канал → Соединители → Входящий вебхук', rule='https', need='Вставьте адрес вебхука'), HOOK_EV)]),
    'Битрикс24': ('Подключить Битрикс24', 'Тревоги придут в чат Битрикс24, по желанию — задачей ответственному.', [
        G('Портал', F('url', 'hook', 'Адрес входящего вебхука', True, 'https://company.bitrix24.ru/rest/1/…', 'В Битрикс24: Приложения → Вебхуки → Входящий, права «Чат»', rule='https', need='Вставьте адрес вебхука'), HOOK_EV,
          F('checks', 'task', 'Задачи', opts=('Ставить задачу дежурному при сбое',)))]),
    'PagerDuty': ('Подключить PagerDuty', 'Сбой создаст инцидент в PagerDuty, восстановление его закроет.', [
        G('Сервис', F('code', 'key', 'Ключ интеграции (Events API v2)', True, '32 символа', 'В PagerDuty: Service → Integrations → Events API v2', rule='len:32', mono=True, need='Вставьте ключ интеграции'), HOOK_EV)]),
    'Вебхуки': ('Новый вебхук', 'POST с событием на ваш адрес. Каждый запрос подписан HMAC: так вы проверите, что он от нас.', [
        G('Адрес', F('url', 'hook', 'Куда отправлять', True, 'https://api.company.ru/hooks/enterno', 'Только https', rule='https', need='Вставьте адрес вебхука')),
        G('События', F('checks', 'ev', 'Типы событий', opts=('Сбой', 'Восстановление', 'Сроки SSL и доменов', 'Изменения конфигурации'), on=(0, 1), req=True, need='Выберите хотя бы одно событие')),
        G('Подпись', F('note', 'n1', 'Секрет для проверки подписи покажем один раз сразу после создания.'))]),
    'Discord': ('Подключить Discord', 'Тревоги придут в канал Discord.', [
        G('Канал', F('url', 'hook', 'Адрес вебхука', True, 'https://discord.com/api/webhooks/…', 'В Discord: настройки канала → Интеграции → Вебхуки', rule='https', need='Вставьте адрес вебхука'), HOOK_EV)]),
}


def _desc(sid, f, extra=''):
    ids = [f'{sid}-{f["name"]}-e'] + ([f'{sid}-{f["name"]}-h'] if f['hint'] else [])
    return f' aria-describedby="{" ".join(ids)}"' + extra


def _tail(sid, f):
    h = f'<small id="{sid}-{f["name"]}-h">{e(f["hint"])}</small>' if f['hint'] else ''
    return h + f'<p class="fld__e" id="{sid}-{f["name"]}-e"><span></span></p>'


def _attrs(f):
    a = ''
    if f['req']:
        a += ' data-req'
    if f['rule']:
        a += f' data-rule="{f["rule"]}"'
    if f['need']:
        a += f' data-need="{e(f["need"])}"'
    if f['msg']:
        a += f' data-msg="{e(f["msg"])}"'
    return a


def field(sid, f, ico, defaults):
    k, n, i = f['kind'], f['name'], f'{sid}-{f["name"]}'
    wh = f' data-when="{e(f["when"])}"' if f['when'] else ''
    if f['when']:
        wn, wv = f['when'].split('=', 1)
        if defaults.get(wn) != wv:
            wh += ' hidden'
    star = '<span class="fld__req" aria-hidden="true">*</span>' if f['req'] else ''
    if k == 'note':
        return f'<p class="sheet__note">{ico("info", "ico ico--sm")}<span>{e(f["label"])}</span></p>'
    if k in ('seg', 'checks'):
        typ = 'radio' if k == 'seg' else 'checkbox'
        cls = 'rseg' if k == 'seg' else 'chks'
        items = ''
        for j, o in enumerate(f['opts']):
            c = (j == f['cur']) if k == 'seg' else (j in f['on'])
            items += f'<label><input type="{typ}" name="{n}" value="{e(o)}"{" checked" if c else ""}><span>{e(o)}</span></label>'
        lg = f'<legend>{e(f["label"])}{star}</legend>'
        return f'<fieldset class="fld fld--set" data-f="{n}"{_attrs(f)}{wh}{_desc(sid, f)}>{lg}<div class="{cls}">{items}</div>{_tail(sid, f)}</fieldset>'
    lab = f'<label class="fld__l" for="{i}">{e(f["label"])}{star}</label>'
    ph = f' placeholder="{e(f["ph"])}"' if f['ph'] else ''
    ac = f' autocomplete="{f["auto"]}"' if f['auto'] else (' autocomplete="off"' if k in ('url', 'path', 'code') else '')
    mono = ' mono' if f['mono'] else ''
    common = f'id="{i}" name="{n}"{_attrs(f)}{_desc(sid, f)}{"" if not f["req"] else " aria-required=" + chr(34) + "true" + chr(34)}'
    if k == 'textarea':
        ctl = f'<textarea class="inp inp--ta{mono}" rows="{f["rows"]}" {common}{ph}></textarea>'
    elif k == 'select':
        ctl = f'<select class="sel" {common}>' + ''.join(f'<option{" selected" if j == f["cur"] else ""}>{e(o)}</option>' for j, o in enumerate(f['opts'])) + '</select>'
    else:
        typ = {'email': 'email', 'password': 'password', 'url': 'text', 'path': 'text', 'code': 'text'}.get(k, 'text')
        im = ' inputmode="tel"' if f['rule'] == 'tel' else ' inputmode="numeric"' if f['rule'].startswith(('digits', 'inn', 'kpp')) else (' inputmode="url"' if k == 'url' else '')
        kd = f' data-kind="{k}"' if k in ('url', 'path', 'email') else ''
        ctl = f'<input class="inp{mono}" type="{typ}" {common}{kd}{ph}{ac}{im} spellcheck="false">'
        if f['pre']:
            ctl = f'<span class="inp-pre"><span class="inp-pre__t" aria-hidden="true">{e(f["pre"])}</span>{ctl}</span>'
    return f'<div class="fld" data-f="{n}"{wh}>{lab}{ctl}{_tail(sid, f)}</div>'


def sheet(sid, title, lead, groups, submit, ok, into, row, ico, mark=''):
    body = ''
    defaults = {f['name']: f['opts'][f['cur']] for _, fs in groups for f in fs if f['kind'] == 'seg'}
    for gt, fs in groups:
        body += f'<section class="fsec"><h3 class="fsec__h">{e(gt)}</h3><div class="fsec__b">{"".join(field(sid, f, ico, defaults) for f in fs)}</div></section>'
    req = any(f['req'] for _, fs in groups for f in fs)
    into_a = f' data-into="{e(into)}"' if into else ''
    mark_a = f' data-mark="{e(mark)}"' if mark else ''
    tpl = f'<template data-row>{row}</template>' if row else ''
    return f'''<div class="dlg sheet" id="sh-{sid}" role="dialog" aria-modal="true" aria-labelledby="sh-{sid}-t" aria-describedby="sh-{sid}-p" hidden>
<form class="sheet__f" novalidate data-sheet-form data-ok="{e(ok)}"{into_a}{mark_a}>
<div class="sheet__h"><div class="sheet__ht"><h2 id="sh-{sid}-t">{e(title)}</h2><p id="sh-{sid}-p">{e(lead)}</p></div><button type="button" class="ibtn" data-close aria-label="Закрыть">{ico("x")}</button></div>
<div class="sheet__b"><p class="sheet__sum" data-sheet-sum role="alert" hidden>{ico("alert-triangle")}<span></span></p>{body}</div>
<div class="sheet__leave" data-sheet-leave role="alertdialog" aria-labelledby="sh-{sid}-lt" aria-describedby="sh-{sid}-ld" hidden><div class="sheet__lc"><span class="sheet__li">{ico("alert-triangle")}</span><h3 id="sh-{sid}-lt">Закрыть без сохранения?</h3><p id="sh-{sid}-ld">В форме есть введенные данные. Если закрыть ее сейчас, они пропадут.</p><div class="sheet__la"><button type="button" class="btn btn--primary" data-sheet-stay>Остаться и дописать</button><button type="button" class="btn btn--danger" data-sheet-drop>Закрыть без сохранения</button></div><p class="sheet__lk"><kbd>Esc</kbd> — вернуться к форме</p></div></div>
<div class="sheet__ft"><button type="submit" class="btn btn--primary">{e(submit)}</button><button type="button" class="btn btn--ghost" data-close>Отмена</button>{'<span class="sheet__req"><span aria-hidden="true">*</span> обязательные поля</span>' if req else ''}</div>
</form>{tpl}</div>'''


def ch_id(name):
    return {'MAX': 'max', 'Slack': 'slack', 'Microsoft Teams': 'teams', 'Битрикс24': 'b24', 'PagerDuty': 'pd', 'Вебхуки': 'hooks', 'Discord': 'discord'}[name]


def all_sheets(ico):
    out = ''.join(sheet(s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7], ico) for s in SHEETS)
    for name, (t, lead, groups) in CH_SHEETS.items():
        ok = 'Вебхук создан, отправили тестовое событие' if name == 'Вебхуки' else f'{name} подключен, отправили тестовое уведомление'
        out += sheet('ch-' + ch_id(name), t, lead, groups, 'Создать вебхук' if name == 'Вебхуки' else 'Подключить', ok, '', '', ico, mark=name)
    return out
