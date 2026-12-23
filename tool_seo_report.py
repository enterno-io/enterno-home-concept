"""Отчет SEO-аудита (seo-audit.html): все 41 проверка с найденными значениями и данные страницы.

Веса, важность и состав поисковиков взяты из src/seo-audit.php (_seoGetRegistry), пороги — из функций проверок.
Баллы страницы (общий, по поисковикам, по категориям) здесь не вписаны руками, а считаются по тому же правилу:
пройдено — весь вес, предупреждение — половина веса с округлением вверх, ошибка — ноль.
"""
from tool_data import P

CATS = dict(seo=('SEO', 'SEO'), indexing=('Индексация', 'Indexing'), links=('Ссылки', 'Links'), images=('Изображения', 'Images'), markup=('Микроразметка', 'Structured data'),
            technical=('Техническое', 'Technical'), content=('Контент', 'Content'), security=('Безопасность', 'Security'), ai=('AI-готовность', 'AI readiness'))
TITLE = P('Каталог товаров — интернет-магазин Example', 'Product catalog — Example online store')

# id, категория, вес, важность google/yandex/bing/ai (c критично, w важно, i желательно, n не влияет), кому идет в балл, статус, название, что нашли
_ = lambda *a: a
CHECKS = [
    _('title_presence', 'seo', 5, 'cwcw', 'gyba', 'ok', P('Title', 'Title'), TITLE),
    _('title_length', 'seo', 3, 'iiwi', 'gyb', 'ok', P('Длина title', 'Title length'), P('42 символа, норма 30–65', '38 characters, aim for 30–65')),
    _('meta_desc', 'seo', 4, 'wwwi', 'gyba', 'bad', P('Описание страницы', 'Meta description'), P('Не найдено', 'Not found')),
    _('meta_desc_length', 'seo', 2, 'iiwn', 'gyb', 'bad', P('Длина описания', 'Description length'), P('Нет описания, норма 120–160', 'No description, aim for 120–160')),
    _('h1_presence', 'seo', 5, 'iwww', 'gyba', 'ok', P('Заголовок H1', 'H1 heading'), P('Каталог товаров', 'Product catalog')),
    _('h1_single', 'seo', 2, 'iiii', 'gyb', 'ok', P('H1 на странице один', 'Only one H1'), P('1 заголовок H1', '1 H1 heading')),
    _('heading_hierarchy', 'seo', 2, 'iiiw', 'gyba', 'warn', P('Порядок заголовков', 'Heading order'), P('H1: 1, H3: 2. Уровень H2 пропущен', 'H1: 1, H3: 2. H2 is skipped')),
    _('canonical', 'seo', 4, 'wcwi', 'gyb', 'warn', P('Canonical', 'Canonical'), P('Не указан', 'Not set')),
    _('robots_txt', 'indexing', 3, 'wwww', 'gyba', 'ok', P('Файл robots.txt', 'robots.txt file'), P('Найден, 14 строк, 312 байт', 'Found, 14 lines, 312 bytes')),
    _('robots_meta', 'indexing', 3, 'cccc', 'gyba', 'ok', P('Запрет в robots meta', 'Block in robots meta'), P('Запрета нет', 'No block')),
    _('sitemap_xml', 'indexing', 3, 'wwwi', 'gyb', 'ok', P('Карта сайта', 'Sitemap'), P('/sitemap.xml найден', '/sitemap.xml found')),
    _('lang_attr', 'indexing', 2, 'iiii', 'gyba', 'ok', P('Язык страницы', 'Page language'), P('lang="ru"', 'lang="en"')),
    _('hreflang', 'indexing', 2, 'wwwi', 'gb', 'ok', P('Языковые версии', 'Language versions'), P('Не указаны, сайт на одном языке', 'Not set, single-language site')),
    _('redirect_chain', 'indexing', 2, 'wwwi', 'gyb', 'ok', P('Цепочка редиректов', 'Redirect chain'), P('Редиректов нет', 'No redirects')),
    _('internal_links', 'links', 2, 'wwww', 'gyb', 'ok', P('Внутренние ссылки', 'Internal links'), P('31 ссылка', '31 links')),
    _('external_links', 'links', 2, 'iiin', 'gyb', 'ok', P('Внешние ссылки', 'External links'), P('3 ссылки', '3 links')),
    _('empty_anchors', 'links', 2, 'wiin', 'gyb', 'ok', P('Ссылки без текста', 'Links without text'), P('2 из 34, допустимо до 10', '2 of 34, up to 10 is fine')),
    _('img_alt', 'images', 3, 'wwwi', 'gyba', 'warn', P('Alt у картинок', 'Image alt text'), P('Нет у 6 из 9', 'Missing on 6 of 9')),
    _('img_formats', 'images', 2, 'iiin', 'gyb', 'ok', P('Форматы картинок', 'Image formats'), P('7 webp, 2 jpg', '7 webp, 2 jpg')),
    _('og_tags', 'markup', 3, 'iiii', 'gyba', 'ok', P('Open Graph', 'Open Graph'), 'og:title, og:type, og:url, og:image'),
    _('og_image', 'markup', 2, 'iiin', 'gyb', 'ok', P('Картинка для соцсетей', 'Social image'), '/img/og-catalog.jpg'),
    _('twitter_card', 'markup', 1, 'inin', 'b', 'ok', P('Карточка X (Twitter)', 'X (Twitter) card'), 'summary_large_image'),
    _('json_ld', 'markup', 4, 'wiiw', 'gyba', 'warn', P('Разметка JSON-LD', 'JSON-LD markup'), P('Не найдена', 'Not found')),
    _('https', 'technical', 4, 'wcwi', 'gyba', 'ok', P('HTTPS', 'HTTPS'), P('Работает', 'Works')),
    _('http_status', 'technical', 4, 'cccc', 'gyba', 'ok', P('Код ответа', 'Status code'), 'HTTP 200'),
    _('ttfb', 'technical', 4, 'wcwi', 'gyb', 'bad', P('Скорость ответа сервера', 'Server response time'), P('1 100 мс, хорошо до 400', '1,100 ms, good is under 400')),
    _('page_size', 'technical', 3, 'iiii', 'gyb', 'ok', P('Размер HTML', 'HTML size'), P('48 КБ, норма до 200', '48 KB, limit is 200')),
    _('gzip', 'technical', 3, 'iiin', 'gyb', 'ok', P('Сжатие', 'Compression'), 'gzip'),
    _('viewport', 'technical', 4, 'wwwn', 'gyb', 'ok', P('Настройка для телефонов', 'Mobile viewport'), 'width=device-width'),
    _('content_length', 'content', 3, 'iwww', 'gyba', 'warn', P('Объем текста', 'Amount of text'), P('220 слов, ориентир от 300', '220 words, aim for 300 or more')),
    _('doctype', 'content', 1, 'iiin', 'gyb', 'ok', P('DOCTYPE', 'DOCTYPE'), 'HTML5'),
    _('favicon', 'content', 1, 'iwin', 'gyb', 'ok', P('Иконка сайта', 'Favicon'), P('Найдена', 'Found')),
    _('mixed_content', 'security', 4, 'wwin', 'gyb', 'ok', P('Файлы по HTTP', 'Files over HTTP'), P('Нет', 'None')),
    _('hsts', 'security', 2, 'iiin', 'gb', 'ok', P('Заголовок HSTS', 'HSTS header'), 'max-age=31536000'),
    _('csp', 'security', 2, 'iiin', 'gb', 'ok', P('Заголовок CSP', 'CSP header'), P('Настроен, 64 символа', 'Set, 64 characters')),
    _('xframe', 'security', 1, 'iiin', 'gb', 'ok', P('Защита от встраивания', 'Framing protection'), 'SAMEORIGIN'),
    _('server_hidden', 'security', 1, 'iiin', 'gb', 'ok', P('Версия сервера', 'Server version'), P('nginx, версия скрыта', 'nginx, version hidden')),
    _('llms_txt', 'ai', 3, 'nnni', 'a', 'warn', P('Файл llms.txt', 'llms.txt file'), P('Не найден', 'Not found')),
    _('ai_robots', 'ai', 3, 'iniw', 'a', 'warn', P('AI-роботы в robots.txt', 'AI bots in robots.txt'), P('Правил нет', 'No rules')),
    _('agents_json', 'ai', 2, 'nnni', 'a', 'warn', P('Файл agents.json', 'agents.json file'), P('Не найден', 'Not found')),
    _('structured_ai', 'ai', 2, 'wwwc', 'a', 'warn', P('Структура текста', 'Text structure'), P('3 заголовка, 1 список, 0 таблиц', '3 headings, 1 list, 0 tables')),
]
assert len(CHECKS) == 41

half = lambda w: (w + 1) // 2
pts = lambda c: c[2] if c[5] == 'ok' else half(c[2]) if c[5] == 'warn' else 0
grade = lambda s: 'A' if s >= 85 else 'B' if s >= 70 else 'C' if s >= 50 else 'D' if s >= 30 else 'F'


def score(eng='', ids=()):
    """(набрано, максимум) для поисковика g/y/b/a или общий; ids — проверки, которые считаем исправленными."""
    r = [c for c in CHECKS if not eng or eng in c[4]]
    return sum(c[2] if c[0] in ids else pts(c) for c in r), sum(c[2] for c in r)


pct = lambda t: int(t[0] / t[1] * 100 + .5)
OVERALL = pct(score())
ENG = {k: pct(score(k)) for k in 'gyba'}
PASSED = sum(c[5] == 'ok' for c in CHECKS)
CATN = [(k, sum(c[5] == 'ok' for c in CHECKS if c[1] == k), sum(c[1] == k for c in CHECKS)) for k in CATS]

# План: срок (как в продукте: ошибки сразу, затем по цене), какие проверки закрывает, что сделать, почему, код, как проверить
NGX = ('fastcgi_cache_path /var/cache/nginx/pages levels=1:2 keys_zone=pages:20m inactive=30m;',
       'set $skip 0;\nif ($request_method = POST) { set $skip 1; }\nif ($http_cookie ~* "sess|sid|auth|cart") { set $skip 1; }\nif ($request_uri ~* "^/(cart|order|account|admin)") { set $skip 1; }',
       'fastcgi_cache pages;\nfastcgi_cache_key "$scheme$request_method$host$request_uri";\nfastcgi_cache_valid 200 10m;\nfastcgi_cache_bypass $skip;\nfastcgi_no_cache $skip;')
PLAN = [
    ('now', ('meta_desc', 'meta_desc_length'), P('Напишите описание страницы', 'Write a meta description'), P('Без описания поисковик сам выберет кусок текста, и он может оказаться неудачным. Опишите в 120–160 символах, что человек найдет на странице.', 'Without a description, engines pick a piece of text themselves, and it may be a poor one. Say in 120–160 characters what a visitor finds here.'),
     P('<meta name="description" content="Каталог Example: 240 товаров для дома в наличии. Лампы, стулья, столы и полки с ценами и фото. Доставка по России от 2 дней, оплата при получении.">', '<meta name="description" content="Example catalog: 240 home goods in stock. Lamps, chairs, tables and shelves with prices and photos. Delivery from 2 days, pay on delivery.">'), 'curl -s https://@H/catalog/ | grep \'name="description"\''),
    ('now', ('ttfb',), P('Ускорьте ответ сервера', 'Speed up the server response'), P('Сервер думает 1,1 с, хорошо — до 0,4 с. Включите кеш страниц, но без корзины, кабинета и вошедших посетителей: их страницы личные.', 'The server takes 1.1 s, good is under 0.4 s. Turn on page caching, but skip the cart, the account and signed-in visitors: their pages are personal.'),
     P('# nginx + PHP-FPM, блок http\n' + NGX[0] + '\n\n# блок server: подставьте cookie и адреса своего сайта\n' + NGX[1] + '\n\n# location, где работает PHP\n' + NGX[2],
       '# nginx + PHP-FPM, http block\n' + NGX[0] + '\n\n# server block: use your own cookies and addresses\n' + NGX[1] + '\n\n# the location that runs PHP\n' + NGX[2]), "curl -so /dev/null -w '%{time_starttransfer}\\n' https://@H/catalog/"),
    ('week', ('canonical',), P('Укажите canonical', 'Set the canonical address'), P('Каталог открывается и с метками, и с сортировкой. Без canonical поисковик может принять их за разные страницы.', 'The catalog also opens with tracking tags and sorting. Without a canonical, engines may treat those as separate pages.'),
     '<link rel="canonical" href="https://@H/catalog/">', 'curl -s https://@H/catalog/ | grep canonical'),
    ('week', ('json_ld',), P('Добавьте разметку JSON-LD', 'Add JSON-LD markup'), P('Начните с хлебных крошек: по ним поисковик поймет место страницы на сайте.', 'Start with breadcrumbs: they tell engines where the page sits on the site.'),
     P('<script type="application/ld+json">\n{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[\n {"@type":"ListItem","position":1,"name":"Главная","item":"https://@H/"},\n {"@type":"ListItem","position":2,"name":"Каталог"}]}\n</script>',
       '<script type="application/ld+json">\n{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[\n {"@type":"ListItem","position":1,"name":"Home","item":"https://@H/"},\n {"@type":"ListItem","position":2,"name":"Catalog"}]}\n</script>'), 'curl -s https://@H/catalog/ | grep -c ld+json'),
    ('week', ('heading_hierarchy',), P('Замените H3 на H2', 'Change H3 to H2'), P('После H1 сразу идет H3. Сделайте разделы «Доставка» и «Оплата» заголовками H2.', 'H3 comes right after H1. Make the “Delivery” and “Payment” sections H2.'),
     P('<h2>Доставка</h2>\n<h2>Оплата</h2>', '<h2>Delivery</h2>\n<h2>Payment</h2>'), "curl -s https://@H/catalog/ | grep -oE '<h[1-6]'"),
    ('month', ('img_alt',), P('Подпишите 6 картинок', 'Describe 6 images'), P('Напишите в alt, что на снимке. Для украшений оставьте alt пустым.', 'Say in the alt what the picture shows. Leave it empty for decoration.'),
     P('<img src="/img/lamp.webp" alt="Настольная лампа с белым абажуром">', '<img src="/img/lamp.webp" alt="Table lamp with a white shade">'), "curl -s https://@H/catalog/ | grep -oE '<img[^>]*>' | grep -vc 'alt='"),
    ('month', ('content_length',), P('Допишите текст', 'Add more text'), P('На странице 220 слов. Ответьте на вопросы покупателя: как выбрать, сколько ждать, как вернуть.', 'The page has 220 words. Answer buyer questions: how to choose, how long to wait, how to return.'),
     P('<h2>Как выбрать лампу</h2>\n<p>Для чтения берите 400–600 люмен…</p>\n<h2>Сколько ждать доставку</h2>\n<p>По Москве 2 дня, по России до 7…</p>\n<h2>Как вернуть товар</h2>', '<h2>How to choose a lamp</h2>\n<p>For reading pick 400–600 lumens…</p>\n<h2>How long delivery takes</h2>\n<p>From 2 days…</p>\n<h2>How to return an item</h2>'), P('Повторный аудит: в строке «Объем текста» не меньше 300 слов', 'Run the audit again: “Amount of text” shows 300 words or more')),
    ('month', ('ai_robots',), P('Решите, что можно AI-роботам', 'Decide what AI bots may do'), P('В robots.txt о них ничего нет, поэтому открыто все. Балл вернет любое явное правило: и разрешение, и запрет.', 'robots.txt does not mention them, so everything is open. Any explicit rule brings the point back, whether it allows or blocks.'),
     P('# Разрешить AI-поиск\nUser-agent: OAI-SearchBot\nAllow: /\n\n# Если не хотите отдавать тексты для обучения\nUser-agent: GPTBot\nDisallow: /', '# Allow AI search\nUser-agent: OAI-SearchBot\nAllow: /\n\n# If you do not want your texts used for training\nUser-agent: GPTBot\nDisallow: /'), 'curl -s https://@H/robots.txt | grep -A1 GPTBot'),
    ('month', ('structured_ai',), P('Разбейте текст на части', 'Break the text into parts'), P('Списки и таблица с ценами помогут AI-поиску взять с вашей страницы точный ответ.', 'Lists and a price table help AI search take an exact answer from your page.'),
     P('<table>\n <tr><th>Товар</th><th>Цена</th><th>Доставка</th></tr>\n <tr><td>Настольная лампа</td><td>2 490 ₽</td><td>2 дня</td></tr>\n</table>', '<table>\n <tr><th>Item</th><th>Price</th><th>Delivery</th></tr>\n <tr><td>Table lamp</td><td>$29</td><td>2 days</td></tr>\n</table>'), "curl -s https://@H/catalog/ | grep -c '<table'"),
    ('month', ('llms_txt',), P('Создайте llms.txt', 'Create llms.txt'), P('Короткое описание сайта для AI-систем. Google этот файл не использует, поэтому правка не срочная.', 'A short site summary for AI systems. Google does not use it, so there is no rush.'),
     P('# Example\n> Интернет-магазин товаров для дома\n- [Каталог](https://@H/catalog/)', '# Example\n> Online home goods store\n- [Catalog](https://@H/catalog/)'), 'curl -sI https://@H/llms.txt | head -1'),
    ('month', ('agents_json',), P('Опишите сайт в agents.json', 'Describe the site in agents.json'), P('Нужен, только если сайт что-то умеет для AI-агентов: например, принимает заказы через API.', 'Only needed if the site offers something to AI agents, such as orders through an API.'),
     P('{\n  "name": "Example",\n  "description": "Интернет-магазин товаров для дома",\n  "url": "https://@H",\n  "api": "https://@H/api/openapi.json"\n}', '{\n  "name": "Example",\n  "description": "Online home goods store",\n  "url": "https://@H",\n  "api": "https://@H/api/openapi.json"\n}'), 'curl -sI https://@H/agents.json | head -1'),
]
assert sorted(i for p in PLAN for i in p[1]) == sorted(c[0] for c in CHECKS if c[5] != 'ok')
PHASE = dict(now=P('Сразу', 'Right away'), week=P('На этой неделе', 'This week'), month=P('В течение месяца', 'This month'))

T = dict(
    jump=P('Что в отчете', 'In this report'),
    # 1. вердикт
    v_h=P('Можно ли найти страницу', 'Can this page be found'), v_t=P('Да, поисковики могут ее показывать', 'Yes, search engines can show it'),
    v_p=P('Запретов нет. Но без canonical копии страницы могут попасть в поиск вместо нее.', 'Nothing blocks it. But without a canonical, copies of the page may rank instead.'),
    v=[('ok', P('Сервер отвечает', 'The server responds'), 'HTTP 200'), ('ok', P('Редиректов по пути нет', 'No redirects on the way'), '0'), ('ok', P('Нет noindex в коде', 'No noindex in the code'), 'robots meta'),
       ('ok', P('Нет noindex в заголовке ответа', 'No noindex in the response header'), 'X-Robots-Tag'), ('ok', P('robots.txt разрешает адрес', 'robots.txt allows the address'), 'Allow: /catalog/'),
       ('ok', P('Адрес есть в карте сайта', 'The address is in the sitemap'), '/sitemap.xml'), ('warn', P('Основной адрес не указан', 'No main address set'), 'canonical')],
    # 2. план
    p_h=P('План правок: что вернет баллы', 'Fix plan: what brings points back'), p_p=P('Отметьте, что готовы исправить, и балл пересчитается для каждого поисковика.', 'Tick what you are ready to fix and the score updates for each engine.'),
    p_now=P('Сейчас', 'Now'), p_then=P('После правок', 'After fixes'), p_of=P('из 100', 'of 100'), p_all=P('Отметить все', 'Tick all'), p_none=P('Снять все', 'Clear all'), p_how=P('Как исправить', 'How to fix'), p_chk=P('Как проверить', 'How to verify'), p_step=P('с {a} до {b}', '{a} to {b}'), p_crit=P('критично: {n}', 'critical: {n}'),
    p_note=P('Балл считаем мы, а не поисковики. Он показывает, сколько технических помех убрано, и не обещает место в выдаче. Прибавки округлены до целого, поэтому их сумма может отличаться от итога.', 'This is our score, not one from the search engines. It shows how many technical obstacles are gone and does not promise a ranking. Gains are rounded to whole points, so their sum can differ from the total.'),
    # 3. сниппет
    s_h=P('Как страница выглядит в поиске', 'How the page looks in search'), s_p=P('Поправьте тексты прямо здесь: вид и длина обновятся сразу.', 'Edit the text right here: the preview and length update at once.'),
    s_t=P('Title', 'Title'), s_d=P('Описание', 'Description'), s_dph=P('На странице описания нет. Напишите свое', 'The page has no description. Write one'), s_frag=P('Доставка по России от 2 дней. Подробнее. Оплата картой или при получении. Подробнее', 'Delivery from 2 days. Learn more. Pay by card or on delivery. Learn more'),
    s_fragn=P('Описания нет, поэтому показан пример текста со страницы. Поисковик может взять другой.', 'No description, so a sample of the page text is shown. An engine may pick another.'), s_site='Example', s_cat=P('Каталог', 'Catalog'), s_len=P('{n} симв., примерно {p} px', '{n} chars, about {p} px'),
    s_ok=P('длина в норме', 'good length'), s_lo=P('коротко', 'too short'), s_hi=P('может обрезаться', 'may be cut'), s_no=P('пусто', 'empty'), s_g=P('Google', 'Google'), s_y=P('Яндекс', 'Yandex'),
    s_note=P('Вид примерный. Точных границ поисковики не публикуют и могут показать другой текст.', 'The preview is approximate. Engines do not publish exact limits and may show different text.'),
    s_same=P('Title и H1 начинаются одинаково, это хорошо: человек видит то, что обещала выдача.', 'The title and H1 start the same way, which is good: visitors see what the result promised.'),
    # 4. заголовки и текст
    h_h=P('Заголовки на странице', 'Headings on the page'), h=[(1, P('Каталог товаров', 'Product catalog'), ''), (0, P('H2 пропущен', 'H2 is missing'), 'gap'), (3, P('Доставка', 'Delivery'), ''), (3, P('Оплата', 'Payment'), '')],
    h_p=P('Разделов всего два, и оба не про товары. Добавьте H2 для групп товаров.', 'There are only two sections and neither is about products. Add an H2 for each product group.'),
    h_b=P('Как лучше', 'A better structure'), h_g=[(1, P('Каталог товаров', 'Product catalog'), ''), (2, P('Лампы', 'Lamps'), ''), (2, P('Доставка и оплата', 'Delivery and payment'), '')],
    w_h=P('Текст и частые слова', 'Text and frequent words'), w_f=[(P('Слов', 'Words'), '220'), (P('Абзацев', 'Paragraphs'), '6'), (P('Списков', 'Lists'), '1'), (P('Таблиц', 'Tables'), '0')],
    w_c=[P('Слово', 'Word'), P('Раз', 'Times'), P('Доля', 'Share'), P('Где еще', 'Also in')], w=[(P('доставка', 'delivery'), 9, 'H3'), (P('каталог', 'catalog'), 7, 'title, H1'), (P('товар', 'product'), 6, 'title, H1'), (P('цена', 'price'), 5, '—'), (P('заказ', 'order'), 4, '—')],
    w_p=P('Чаще всего звучит «доставка», а страница о товарах. Добавьте названия групп.', 'The most frequent word is “delivery”, but the page is about products. Add group names.'),
    # 5. ссылки
    l_h=P('Ссылки: 34', 'Links: 34'), l_f=[(P('Внутренних', 'Internal'), '31'), (P('Внешних', 'External'), '3'), (P('Без текста', 'Without text'), '2'), (P('С nofollow', 'With nofollow'), '1')], l_c=[P('Текст ссылки', 'Link text'), P('Куда ведет', 'Leads to'), P('Тип', 'Type'), P('Что заметили', 'What we noticed')],
    l=[(P('Подробнее', 'Learn more'), P('9 разных страниц', '9 different pages'), 'in', 'warn', P('Один текст у 9 ссылок', 'Same text on 9 links')), (P('Без текста', 'No text'), '/cart/', 'in', 'warn', P('Добавьте aria-label', 'Add an aria-label')), (P('Без текста', 'No text'), '/favorites/', 'in', 'warn', P('Добавьте aria-label', 'Add an aria-label')),
       (P('Настольные лампы', 'Table lamps'), '/catalog/lamps/', 'in', 'ok', P('Понятный текст', 'Clear text')), (P('Доставка', 'Delivery'), '/delivery/', 'in', 'ok', P('Понятный текст', 'Clear text')), (P('Отзывы', 'Reviews'), 'reviews.example', 'out', 'ok', P('Передает вес', 'Passes weight')), (P('Партнер', 'Partner'), 'partner.example', 'out', 'ok', 'nofollow')],
    l_t=dict(**{'in': P('внутренняя', 'internal'), 'out': P('внешняя', 'external')}), l_more=P('Показаны 7 строк из 26: ссылки «Подробнее» собраны в одну. Коды ответа по каждой ссылке проверяет отдельный инструмент.', '7 of 26 rows shown: the “Learn more” links share one row. A separate tool checks the status code of every link.'), l_a=(P('Проверить битые ссылки', 'Check broken links'), '/broken-links'),
    # 6. картинки
    i_h=P('Картинки: 9', 'Images: 9'), i_f=[(P('Без alt', 'Without alt'), '6'), (P('Для украшения', 'Decorative'), '1'), (P('Без размеров', 'Without size'), '3'), (P('Старый формат', 'Old format'), '2')], i_c=[P('Файл', 'File'), 'Alt', P('Размер в коде', 'Size in code'), P('Загрузка', 'Loading'), P('Что сделать', 'What to do')],
    i=[('hero.jpg', '', '', P('сразу', 'at once'), P('Alt, размеры, WebP', 'Alt, size, WebP')), ('lamp.webp', '', '640×640', 'lazy', P('Добавить alt', 'Add alt')), ('chair.webp', '', '640×640', 'lazy', P('Добавить alt', 'Add alt')), ('table.webp', '', '640×640', 'lazy', P('Добавить alt', 'Add alt')), ('shelf.webp', '', '', 'lazy', P('Alt и размеры', 'Alt and size')), ('sale.jpg', '', '', 'lazy', P('Alt, размеры, WebP', 'Alt, size, WebP')),
       ('sofa.webp', P('Серый диван', 'Grey sofa'), '640×640', 'lazy', 'ok'), ('logo.webp', 'Example', '120×32', P('сразу', 'at once'), 'ok'), ('wave.webp', P('пустой, украшение', 'empty, decorative'), '1200×80', 'lazy', 'ok')],
    i_no=P('нет', 'none'), i_nos=P('не указан', 'not set'), i_ok=P('Все в порядке', 'All good'),
    # 7. разметка и соцсети
    m_h=P('Микроразметка', 'Structured data'), m_f=[('warn', 'JSON-LD', P('нет', 'missing')), ('warn', 'Microdata', P('нет', 'missing')), ('ok', P('Карточка X (Twitter)', 'X (Twitter) card'), P('есть', 'set'))], m_p=P('Что подойдет каталогу', 'What suits a catalog'),
    m=[('BreadcrumbList', P('Путь до страницы вместо длинного адреса', 'The path to the page instead of a long address')), ('ItemList', P('Список товаров по порядку', 'The products in order')), ('Organization', P('Название, логотип и контакты магазина', 'The store’s name, logo and contacts'))], m_a=(P('Проверить разметку по полям', 'Check markup field by field'), '/schema-checker'),
    o_h=P('Как ссылка выглядит в соцсетях', 'How the link looks in social media'), o_t=P('Каталог товаров Example', 'Example product catalog'), o_f=[('ok', 'og:title', P('есть', 'set')), ('ok', 'og:image', P('есть', 'set')), ('ok', 'og:url', P('есть', 'set')), ('warn', 'og:description', P('нет', 'missing'))], o_im=P('Ваша картинка из og:image', 'Your og:image picture'), o_p=P('Без og:description соцсеть оставит место под заголовком пустым или сама выберет текст.', 'Without og:description the network leaves the space under the title empty or picks a text itself.'),
    # 8. доверие
    e_h=P('Видно ли, кто отвечает за страницу', 'Is it clear who stands behind the page'), e_p=P('Сигналы опыта, экспертизы, авторитета и доверия (E-E-A-T). Это наша оценка, а не балл Google.', 'Signals of experience, expertise, authority and trust (E-E-A-T). This is our estimate, not a Google score.'), e_s=P('50 из 100', '50 of 100'),
    e=[(0, P('Опыт', 'Experience'), P('Нет даты публикации и обновления', 'No publication or update date')), (0, P('Экспертиза', 'Expertise'), P('Не указан автор или специалист', 'No author or specialist named')), (1, P('Авторитет', 'Authority'), P('Есть ссылка «О компании»', 'There is an About link')), (1, P('Доверие', 'Trust'), P('HTTPS, контакты, политика данных', 'HTTPS, contacts, privacy policy'))],
    e_n=P('Чего не хватает', 'What is missing'), e_l=[P('Дата публикации и обновления в разметке', 'Publication and update dates in markup'), P('Имя и опыт консультанта или автора', 'Name and experience of an author or consultant'), P('Разметка Organization: логотип и адрес', 'Organization markup: logo and address'), P('Ссылки на профили компании (sameAs)', 'Links to company profiles (sameAs)')],
    # 9. роботы
    b_h=P('Кто может читать страницу', 'Who can read this page'), b_c=[P('Робот', 'Bot'), P('Зачем приходит', 'Why it comes'), P('Доступ', 'Access')],
    b=[('Googlebot', P('Поиск Google', 'Google Search')), ('YandexBot', P('Поиск Яндекса', 'Yandex Search')), ('Bingbot', P('Поиск Bing', 'Bing Search')), ('OAI-SearchBot', P('AI-поиск OpenAI', 'OpenAI search')), ('PerplexityBot', P('AI-поиск Perplexity', 'Perplexity search')), ('GPTBot', P('Обучение моделей OpenAI', 'OpenAI model training')), ('ClaudeBot', P('Обучение моделей Anthropic', 'Anthropic model training'))],
    b_o=P('открыт', 'open'), b_p=P('Для AI-роботов правил нет, поэтому открыт и поиск, и обучение.', 'There are no rules for AI bots, so both search and training are open.'), b_a=P('Собрать правила', 'Build the rules'),
    # 10. сервер
    r_h=P('Ответ сервера', 'Server response'), r=[('ok', P('Код ответа', 'Status code'), '200'), ('bad', P('До первого байта', 'Time to first byte'), P('1 100 мс', '1,100 ms')), ('ok', P('Размер HTML', 'HTML size'), P('48 КБ', '48 KB')), ('ok', P('Сжатие', 'Compression'), 'gzip'), ('ok', 'HTTPS', P('да', 'yes')), ('ok', 'HSTS', P('365 дней', '365 days')), ('ok', 'CSP', P('настроен', 'set')), ('ok', P('Файлы по HTTP', 'Files over HTTP'), '0')],
    r_n=P('Красным отмечен медленный ответ: 1 100 мс при норме до 400 мс. Пока сервер думает, браузер ничего не рисует, а робот успевает обойти меньше страниц.', 'The slow response is marked red: 1,100 ms against a target of 400 ms. While the server thinks, the browser draws nothing and bots crawl fewer pages.'),
    r_a=(P('Проверить скорость загрузки', 'Test loading speed'), '/speed'),
    # 11. конкуренты
    k_h=P('Рядом с конкурентами', 'Next to your competitors'), k_p=P('Укажите одну или две страницы из выдачи, и отчет сравнит их с вашей по одним правилам.', 'Add one or two pages from the results and the report compares them with yours by the same rules.'), k_c=[P('Что сравниваем', 'What we compare'), P('Ваша страница', 'Your page'), 'shop-one.example', 'shop-two.example'],
    k=[(P('Балл', 'Score'), None, '91', '74'), (P('Длина title', 'Title length'), P('42 символа', '38 characters'), P('58 символов', '58 characters'), P('71 символ', '71 characters')), (P('Описание', 'Description'), P('нет', 'none'), P('148 символов', '148 characters'), P('96 символов', '96 characters')), (P('Слов в тексте', 'Words in the text'), '220', '640', '410'),
       (P('Заголовков H2', 'H2 headings'), '0', '7', '3'), (P('Разметка', 'Markup'), P('нет', 'none'), 'BreadcrumbList, ItemList', 'BreadcrumbList'), (P('Ответ сервера', 'Server response'), P('1 100 мс', '1,100 ms'), P('280 мс', '280 ms'), P('520 мс', '520 ms')), (P('Картинок без alt', 'Images without alt'), P('6 из 9', '6 of 9'), P('0 из 24', '0 of 24'), P('5 из 18', '5 of 18'))],
    k_n=P('Главная разница с первым: у него втрое больше текста и семь разделов. Когда сделаете срочное, возьмитесь за текст.', 'The main gap with the first one: three times more text and seven sections. Once the urgent fixes are done, work on the text.'),
    k_f=(P('Первая страница конкурента', 'First competitor page'), P('Вторая страница, если нужна', 'Second page, optional')), k_b=P('Сравнить', 'Compare'),
    k_0=P('Укажите хотя бы один адрес, и здесь появится сравнение.', 'Enter at least one address and the comparison appears here.'),
    k_x=P('В концепте есть данные только для shop-one.example и shop-two.example.', 'This concept only has data for shop-one.example and shop-two.example.'), k_ok=P('Сравнение обновлено.', 'Comparison updated.'),
    # скорость: в продукте этот блок есть, assets/js/seo-audit.js, loadSpeedBlock
    f_h=P('Скорость на телефоне', 'Speed on a phone'), f_s=P('74 из 100', '74 of 100'), f_p=P('Оценка Lighthouse. Это пробный запуск на медленной сети, а не данные ваших посетителей. На балл аудита не влияет.', 'Lighthouse score. This is a test run on a slow network, not data from your visitors. It does not change the audit score.'),
    f=[('warn', P('LCP, главное содержимое', 'LCP, main content'), P('3,9 с', '3.9 s')), ('warn', P('CLS, сдвиги макета', 'CLS, layout shifts'), P('0,12', '0.12')), ('warn', P('TBT, блокировка скриптами', 'TBT, script blocking'), P('240 мс', '240 ms')), ('warn', P('FCP, первый текст', 'FCP, first text'), P('2,4 с', '2.4 s')), ('warn', P('SI, заполнение экрана', 'SI, screen fill'), P('4,5 с', '4.5 s'))],
    f_n=P('Начните с ответа сервера: он задерживает LCP. Размеры в коде у трех картинок уберут сдвиги.', 'Start with the server response: it delays LCP. Setting sizes on three images stops the shifts.'),
    # 12. все проверки
    a_l=P('Показать', 'Show'), a_all=P('Все', 'All'), a_iss=P('С замечаниями', 'With issues'), a_ok=P('Пройденные', 'Passed'), a_cat=P('Раздел', 'Section'), a_cats=P('Все разделы', 'All sections'), a_n=P('Показано проверок: {n}', 'Checks shown: {n}'), a_none=P('В этом разделе таких проверок нет.', 'No such checks in this section.'),
    a_st=dict(ok=P('пройдено', 'passed'), warn=P('замечание', 'warning'), bad=P('ошибка', 'error')),
)
JUMP = [('seo-find', P('Индексация', 'Indexing')), ('seo-plan', P('План правок', 'Fix plan')), ('seo-snip', P('Вид в поиске', 'Search preview')), ('seo-text', P('Заголовки и текст', 'Headings and text')), ('seo-links', P('Ссылки', 'Links')), ('seo-img', P('Картинки', 'Images')), ('seo-mark', P('Разметка', 'Markup')), ('seo-trust', P('Доверие', 'Trust')), ('seo-bots', P('Роботы', 'Bots')), ('seo-speed', P('Скорость', 'Speed')), ('seo-comp', P('Конкуренты', 'Competitors')), ('more', P('Все 41 проверка', 'All 41 checks'))]
CYR = P('Сейчас продукт не считает русские слова: до переноса отчета это нужно исправить, иначе объем текста будет неверным.', 'The product does not count Cyrillic words yet: fix that before launch or text length on Russian pages will be wrong.')
