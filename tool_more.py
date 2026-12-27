"""Тексты новых разделов страниц инструментов: задачи, свой интерактив, возможности, API, полоса наблюдения, финал.

Факты сверены с кодом продукта 22.12.2026. Чего в продукте нет, помечено prop=1 (на странице метка «Новое в концепте»).
"""
from tool_data import P

TASKS_H = {
    'health': P('Когда пригодится общая оценка', 'When an overall grade helps'),
    'dns': P('Какие вопросы решают DNS-записи', 'Questions DNS records answer'),
    'speed': P('Что можно выяснить за один замер', 'What one test can tell you'),
    'whois': P('Что можно узнать о домене', 'What you can learn about a domain'),
    'ping': P('Когда нужен ping', 'When to use ping'),
    'seo-audit': P('С чем приходят на SEO-аудит', 'Why people run an SEO audit'),
    'security': P('Когда стоит проверить защиту', 'When to check your protection'),
}
# (иконка, ситуация, что делать)
TASKS = {
    'health': [
        ('users', P('Приняли сайт у разработчика', 'You are taking over a site'), P('Оценка покажет слабые категории. Отдайте список правок подрядчику до того, как закроете работу.', 'The grade shows weak categories. Hand the fix list to the contractor before you sign off.')),
        ('refresh-cw', P('Переехали на другой хостинг', 'You moved to another host'), P('Сверьте SSL, заголовки и время ответа. Если категория просела, верните настройку на новом сервере.', 'Compare SSL, headers and response time. If a category dropped, restore the setting on the new server.')),
        ('list-checks', P('Непонятно, что чинить первым', 'You do not know what to fix first'), P('У каждой правки указаны баллы. Начните с той, что вернет больше всего при меньшей работе.', 'Each fix shows its points. Start with the one that gives the most for the least work.')),
        ('message-circle', P('Нужно объяснить руководителю', 'You need to explain it to a manager'), P('Буква и шесть категорий понятны без технических знаний. Покажите, где потери, и согласуйте время на правки.', 'A letter and six categories need no technical background. Show the gaps and agree on time for fixes.'))],
    'dns': [
        ('route', P('Сайт открывается на старом сервере', 'The site still opens on the old server'), P('Смотрите A-запись и TTL. Исправьте адрес или дождитесь, пока истечет срок кеша.', 'Look at the A record and TTL. Fix the address or wait for the cache to expire.')),
        ('mail-x', P('Письма не доходят', 'Email does not arrive'), P('Проверьте MX, SPF и DMARC. Добавьте недостающую запись в панели, где управляете доменом.', 'Check MX, SPF and DMARC. Add the missing record in your domain control panel.')),
        ('plug', P('Подключаете почту или сервис', 'You are connecting email or a service'), P('Сравните MX, CNAME и TXT с инструкцией сервиса. Так находятся опечатки и пропущенные записи.', 'Compare MX, CNAME and TXT with the service’s instructions to spot typos and missing records.')),
        ('shield-check', P('Пора защитить домен от подделки', 'You want to stop domain spoofing'), P('Отчет покажет DNSSEC и политику DMARC. Усиливайте настройку по шагам, начиная с наблюдения.', 'The report shows DNSSEC and the DMARC policy. Tighten it step by step, starting with monitoring mode.'))],
    'speed': [
        ('smartphone', P('Сайт медленно открывается с телефона', 'The site is slow on phones'), P('Кадры загрузки показывают, когда появляется содержимое. Начните с правки, которая задерживает первый экран.', 'Load frames show when content appears. Start with the fix that holds up the first screen.')),
        ('megaphone', P('Страница под рекламу теряет людей', 'An ad landing page loses visitors'), P('Замерьте именно посадочную страницу. Если главный блок появляется поздно, облегчите картинку и скрипты.', 'Test the landing page itself. If the main block appears late, lighten the image and scripts.')),
        ('rocket', P('Обновили дизайн или подключили виджет', 'You changed the design or added a widget'), P('Повторите замер. Если стало хуже, отключите новое и проверьте снова.', 'Run the test again. If it got worse, turn the new part off and test once more.')),
        ('file-text', P('Нужно задание для разработчика', 'You need a brief for a developer'), P('Отметьте правки выше: задание с часами и ожидаемым эффектом соберется само.', 'Tick fixes above: a brief with hours and expected effect writes itself.'))],
    'whois': [
        ('calendar', P('Не помните, когда платить за домен', 'You forgot when the domain is due'), P('Смотрите дату окончания и регистратора. Продлите заранее или поставьте напоминание в календарь.', 'See the expiry date and registrar. Renew early or add a calendar reminder.')),
        ('users', P('Приняли проект от подрядчика', 'You took over a project'), P('Проверьте регистратора и данные о владельце. Если домен не на вас, оформите передачу до расчета.', 'Check the registrar and owner data. If the domain is not yours, arrange a transfer before paying.')),
        ('search', P('Хотите занять нужное имя', 'You want a certain name'), P('Если домен свободен, отчет так и скажет. Если занят, смотрите дату окончания и статусы.', 'The report says plainly if the domain is free. If it is taken, look at the expiry date and statuses.')),
        ('eye', P('Сомневаетесь в незнакомом сайте', 'You do not trust a site'), P('Смотрите возраст домена. Совсем новый домен — повод до оплаты проверить продавца другими способами.', 'Look at the domain’s age. A brand new domain is a reason to check the seller in other ways before paying.'))],
    'ping': [
        ('octagon-x', P('Сайт не открывается у клиента', 'The site will not open for a client'), P('Ping и порт 443 отвечают? Причина, скорее всего, на стороне клиента. Ping есть, а порт закрыт? Проверьте веб-сервер. Нет ответа? Проверьте порт и хостинг.', 'Ping and port 443 both answer? The cause is likely on the client side. Ping works but the port is closed? Check the web server. No reply? Check the port and the host.')),
        ('building-2', P('Хостер говорит, что все в порядке', 'The host says all is fine'), P('Один потерянный пакет не доказательство. Повторите замер три раза и приложите все три к обращению: готовый текст выше.', 'One lost packet proves nothing. Run the test three times and attach all three to your ticket: the text is ready above.')),
        ('plug', P('Нужно узнать, открыт ли порт', 'You need to know if a port is open'), P('Ответ на ping не значит, что служба работает. Проверьте нужный порт и настройки файрвола.', 'A ping reply does not mean the service works. Check the port and the firewall.')),
        ('smartphone', P('Сервер для звонков или игры', 'A server for calls or a game'), P('Смотрите задержку, джиттер и MOS. Отчет скажет, для чего такой связи хватит.', 'Look at latency, jitter and MOS. The report says what the connection is good enough for.'))],
    'seo-audit': [
        ('trending-down', P('Страница пропала из поиска', 'A page dropped out of search'), P('Проверьте noindex, canonical и ответ сервера. Исправьте запрет и отправьте страницу на переобход.', 'Check noindex, canonical and the server response. Remove the block and request a recrawl.')),
        ('rocket', P('Запускаете новую страницу', 'You are launching a page'), P('Отчет покажет пропуски в title, описании и разметке. Закройте их до того, как звать поисковик.', 'The report shows gaps in the title, description and markup. Close them before inviting search engines.')),
        ('list-checks', P('Принимаете работу по SEO', 'You are signing off SEO work'), P('Ошибки отсортированы по важности. Сверьте, что сделано, и отдайте остаток исполнителю.', 'Issues are sorted by severity. See what is done and send the rest back.')),
        ('columns-2', P('В Яндексе и Google результат разный', 'Yandex and Google rank you differently'), P('Сравните баллы по поисковикам. Начните с ошибок, критичных там, откуда идут ваши клиенты.', 'Compare scores per engine. Start with issues that matter where your customers come from.'))],
    'security': [
        ('settings', P('Настраиваете новый сервер', 'You are setting up a server'), P('Отчет назовет недостающие заголовки. Скопируйте строки в конфигурацию и повторите проверку.', 'The report names missing headers. Copy the lines into your config and check again.')),
        ('alert-triangle', P('Получили замечания по безопасности', 'You received security findings'), P('Проверьте HTTPS, заголовки и cookies. Исправьте отмеченное и приложите новый отчет.', 'Check HTTPS, headers and cookies. Fix what is flagged and attach a new report.')),
        ('file-code', P('После переноса или бэкапа', 'After a move or a backup'), P('Рядом с сайтом часто остаются копии конфигурации и дампы базы. Проверьте, не открыты ли они всем.', 'Config copies and database dumps are often left next to the site. Check that they are not public.')),
        ('shield-x', P('Боитесь сломать сайт новой защитой', 'You fear breaking the site'), P('Начните с простых заголовков, а CSP включите в режиме отчетов. Увидите, что она заблокирует.', 'Start with simple headers and run CSP in report-only mode. You will see what it would block.'))],
}

CAPS_H = P('Что еще есть в проверке', 'What else the check does')
CAPS = {
    'health': [
        ('bar-chart-2', P('Место среди других сайтов', 'Your place among other sites'), P('Сравним с сайтами, которые проверяли у нас раньше.', 'We compare you with sites checked here before.')),
        ('clock', P('Что изменилось с прошлого раза', 'What changed since last time'), P('Повторная проверка покажет разницу с предыдущей.', 'A repeat check shows the difference from the previous one.')),
        ('users', P('Данные посетителей Chrome', 'Chrome visitor data'), P('LCP, INP, CLS и FCP, если у сайта хватает посещений.', 'LCP, INP, CLS and FCP, if the site has enough visits.'))],
    'dns': [
        ('list', P('Все записи одним запросом', 'All records in one request'), P('A, AAAA, MX, NS, TXT, CNAME и SOA. Лишние типы можно отключить.', 'A, AAAA, MX, NS, TXT, CNAME and SOA. Turn off the types you do not need.')),
        ('file-text', P('Кому можно выпускать сертификаты', 'Who may issue certificates'), P('Запись CAA разбираем по полям и называем центры.', 'We parse the CAA record and name the authorities.')),
        ('unlock', P('Не открыта ли зона целиком', 'Is the whole zone exposed'), P('Проверяем, отдает ли сервер весь список записей посторонним.', 'We check whether the server hands the full record list to strangers.'))],
    'speed': [
        ('monitor-check', P('Телефон и компьютер', 'Mobile and desktop'), P('Два замера сразу, переключать режим не нужно.', 'Two tests at once, no mode switching.')),
        ('trending-up', P('Стало хуже или это разброс?', 'Slower, or just noise?'), P('Сверяем с медианой прошлых замеров. Ухудшение — это LCP больше на 500 мс или балл ниже на 10. До трех замеров сравнивать рано.', 'We compare with the median of past tests. A slowdown is LCP up by 500 ms or a score down by 10. Under three tests it is too early to compare.')),
        ('calendar', P('История замеров', 'Test history'), P('Платные тарифы хранят ее от 30 до 180 дней.', 'Paid plans keep it for 30 to 180 days.'))],
    'whois': [
        ('search', P('Любой формат адреса', 'Any address format'), P('Вставьте ссылку, поддомен или имя кириллицей: домен найдем сами. Понимаем .рф и зоны вроде msk.ru и com.ru.', 'Paste a link, a subdomain or an international name: we find the domain ourselves.')),
        ('list', P('Список доменов сразу', 'A list of domains at once'), P('До 5 доменов бесплатно, до 100 на старшем тарифе. Результат в CSV.', 'Up to 5 domains free, up to 100 on the top plan. Results in CSV.')),
        ('circle-check', P('Свободен или занят', 'Free or taken'), P('Не заставляем искать ответ в служебном тексте.', 'You do not have to hunt for the answer in raw text.'))],
    'ping': [
        ('plug', P('Свой список портов', 'Your own list of ports'), P('До 50 портов за раз: веб, SSH, почта, базы данных. Покажем, какой открыт и за сколько ответил.', 'Up to 50 ports at once: web, SSH, mail, databases. See which are open and how fast they answered.')),
        ('alert-circle', P('Выбросы на гистограмме', 'Outliers on a histogram'), P('Видно редкие скачки, которые среднее прячет.', 'See rare spikes that the average hides.')),
        ('circle-check', P('Вывод для пяти задач', 'A verdict for five uses'), P('Звонки, видео, игры, сайты и торговля на бирже.', 'Calls, video, games, websites and trading.'))],
    'seo-audit': [
        ('file-text', P('Что есть в HTML сразу', 'What is in the HTML at once'), P('Считаем текст до запуска скриптов. На экране слов много, а у нас мало? Часть роботов тоже увидит пустоту.', 'We count text before scripts run. Plenty of words on screen but few here? Some bots see the same gap.')),
        ('users', P('Видно ли, кто отвечает за текст', 'Who stands behind the text'), P('Ищем автора, дату, контакты и страницу о компании. Это наша оценка, не балл Google.', 'We look for an author, a date, contacts and an about page. It is our estimate, not a Google score.')),
        ('bot', P('Файлы для AI-систем', 'Files for AI systems'), P('Ищем llms.txt и agents.json и смотрим, упомянуты ли AI-роботы в robots.txt.', 'We look for llms.txt and agents.json and check whether robots.txt mentions AI bots.')),
        ('braces', P('Микроразметка', 'Structured data'), P('Показываем, какие типы Schema.org есть на странице. Ошибки в полях ищет отдельная проверка Schema-разметки.', 'We show which Schema.org types the page has. The separate Schema Checker finds errors in the fields.')),
        ('link', P('Ссылки и картинки', 'Links and images'), P('Пустые анкоры, картинки без alt и в старых форматах.', 'Empty anchors, images without alt text or in old formats.')),
        ('globe-2', P('Языковые версии', 'Language versions'), P('Проверяем hreflang и canonical.', 'We check hreflang and canonical.'))],
    'security': [
        ('list-checks', P('12 проверок заголовков', '12 header checks'), P('У каждой свой вес: HSTS и CSP стоят дороже остальных.', 'Each has a weight: HSTS and CSP are worth more than others.')),
        ('code', P('Чужие скрипты и доступ с других сайтов', 'Third-party scripts and cross-site access'), P('CORS, контрольные суммы внешних скриптов и смешанный контент. На букву заголовков эти три проверки не влияют.', 'CORS, checksums of external scripts and mixed content. These three do not change the header grade.')),
        ('shield', P('Если ответила защита, а не сайт', 'When protection answers instead of the site'), P('Код 403 вместо страницы заметим и скажем, что оценка относится к заглушке. Разрешите наш робот и повторите.', 'We spot a 403 instead of the page and say the grade is for the block page. Allow our bot and run it again.'))],
}
for _k, _v in CAPS.items():
    CAPS[_k] = [(('cpu' if a == 'server' else a), b, c) for a, b, c in _v]

# метод API v4, параметр, фраза для AI-ассистента (MCP)
API = {
    'health': ('health', 'url', 'https://@H', P('Проверь @H и скажи, какие три правки поднимут оценку сильнее всего', 'Check @H and name the three fixes that raise the grade most')),
    'dns': ('dns', 'domain', '@H', P('Какие DNS-записи у @H и все ли в порядке с почтой?', 'What DNS records does @H have, and is its email set up right?')),
    'speed': ('pagespeed', 'url', 'https://@H', P('Замерь скорость @H на телефоне и составь список правок', 'Test the mobile speed of @H and list the fixes')),
    'whois': ('whois', 'host', '@H', P('Когда заканчивается домен @H?', 'When does the domain @H expire?')),
    'ping': ('ping', 'host', '@H&count=10', P('Пропингуй @H и скажи, хватит ли связи для звонков', 'Ping @H and tell me if it is good enough for calls')),
    'seo-audit': ('seo-audit', 'url', 'https://@H', P('Проведи SEO-аудит @H и начни с ошибок, важных для Яндекса', 'Run an SEO audit of @H and start with the critical issues')),
    'security': ('security', 'url', 'https://@H', P('Проверь заголовки безопасности @H', 'Check the security headers of @H')),
}
API_T = {
    'h': P('Эта же проверка из кода и AI-ассистента', 'The same check from code or an AI assistant'),
    'p': P('Ключ API бесплатный на любом тарифе, действует суточный лимит запросов. Подключите MCP-сервер к Claude Desktop, Cursor или другому клиенту и спрашивайте словами.', 'The API key is free on every plan, with a daily request limit. Connect the MCP server to Claude Desktop, Cursor or another client and ask in plain words.'),
    'ask': P('Например', 'For example'), 'mcp': P('Подключить ассистента', 'Connect an assistant'), 'docs': P('Документация API', 'API docs'),
}

# полоса наблюдения: заголовок, фраза, кнопка, строка тарифа
MON = {
    'health': (P('Узнайте, если оценка упадет', 'Know when the grade drops'), P('Обычно это случается после релиза или смены хостинга. Назовем категорию, которая просела.', 'It usually happens after a release or a hosting change. We name the category that dropped.'), P('Следить за оценкой', 'Watch the grade'), P('За оценкой трех сайтов можно следить бесплатно. Пишем на почту и в Telegram.', 'You can watch the grade of three sites for free. We write by email and Telegram.')),
    'dns': (P('Записи изменились. Это вы?', 'Records changed. Was it you?'), P('Смена NS или MX без вашего ведома означает ошибку или угон домена. Пришлем, что было и что стало. Если меняли сами, примите новые значения как верные.', 'A change of NS or MX you did not make means a mistake or a hijack. We send the old and new values. If it was you, accept the new ones as correct.'), P('Следить за записями', 'Watch the records'), P('A, AAAA, MX, NS, CNAME и TXT на любом тарифе.', 'A, AAAA, MX, NS, CNAME and TXT on any plan.')),
    'speed': (P('Повторяйте замер по расписанию', 'Repeat the test on a schedule'), P('Раз в 1–5 дней страница замеряется сама. В истории видно, после какого релиза она стала медленнее.', 'The page is tested automatically every 1–5 days. The history shows which release slowed it down.'), P('Выбрать тариф', 'Choose a plan'), P('Разовый замер бесплатный, расписание есть на платных тарифах.', 'One-off tests are free, schedules come with paid plans.')),
    'whois': (P('Напомним, пока домен еще ваш', 'A reminder while the domain is still yours'), P('Письмо регистратора часто уходит на старую почту. Мы напишем туда, где вы читаете: за 60, 30, 14 и 7 дней.', 'Registrar emails often go to an old address. We write where you read: 60, 30, 14 and 7 days ahead.'), P('Напоминать о продлении', 'Remind me to renew'), P('Работает на любом тарифе. Telegram, почта и другие каналы.', 'Works on any plan. Telegram, email and other channels.')),
    'ping': (P('Поймайте потери, когда вас нет рядом', 'Catch loss while you are away'), P('Разовый ping — это несколько секунд из жизни сервера. Монитор пингует сервер раз в 1–5 минут и помнит, когда связь стала хуже.', 'One ping shows a few seconds. The monitor pings the server every 1–5 minutes and remembers when it got worse.'), P('Пинговать постоянно', 'Keep pinging'), P('Бесплатно раз в 5 минут. На платных тарифах до 12 точек проверки.', 'Free every 5 minutes. Up to 12 locations on paid plans.')),
    'seo-audit': (P('Проверьте релиз до того, как его увидит поиск', 'Check a release before search engines see it'), P('Контроль SEO-регрессий сравнивает страницу с эталоном и ловит случайный noindex или пропавший canonical. Его можно встроить в сборку: при ошибке она остановится.', 'SEO Guard compares a page with a reference and catches a stray noindex or a lost canonical. Add it to your build and it stops on errors.'), P('Настроить контроль', 'Set up the guard'), P('Отдельный инструмент, условия на его странице.', 'A separate tool, see its page for terms.')),
    'security': (P('Заголовки пропадают тихо', 'Headers vanish quietly'), P('Обновили nginx, и защита исчезла. Сайт работает, поэтому никто не замечает. Мы напишем, если оценка ухудшится, и назовем пропавшую проверку.', 'You updated nginx and the protection is gone. The site works, so nobody notices. We write when the grade gets worse and name the check that failed.'), P('Следить за оценкой', 'Watch the grade'), P('За оценкой трех сайтов можно следить бесплатно. Открытые файлы наблюдение не проверяет, только разовая проверка.', 'You can watch the grade of three sites for free. Exposed files are covered by the one-off check only.')),
}
MON_URL = {'speed': '/pricing', 'seo-audit': '/seo-guard'}
MON_ALL = P('Что входит в тарифы', 'What the plans include')

FIN = {
    'health': (P('Узнайте, что чинить первым', 'Find out what to fix first'), P('Одна проверка: оценка, шесть категорий и список правок с баллами.', 'One check: a grade, six categories and a fix list with points.'), P('Проверить сайт', 'Check a site')),
    'dns': (P('Проверьте, куда ведет ваш домен', 'See where your domain points'), P('Записи, срок кеша, защита почты и DNSSEC в одном отчете.', 'Records, cache time, email protection and DNSSEC in one report.'), P('Проверить DNS', 'Check DNS')),
    'speed': (P('Посмотрите на загрузку глазами посетителя', 'See the load through a visitor’s eyes'), P('Кадры, метрики и правки для телефона и компьютера.', 'Frames, metrics and fixes for mobile and desktop.'), P('Измерить скорость', 'Test the speed')),
    'whois': (P('Узнайте, до какого числа оплачен домен', 'Find out when the domain is paid until'), P('Регистратор, возраст, дата окончания и статусы простыми словами.', 'Registrar, age, expiry date and statuses in plain words.'), P('Проверить домен', 'Check a domain')),
    'ping': (P('Проверьте, отвечает ли сервер', 'Check that the server responds'), P('Задержка, потери и разброс по каждому пакету.', 'Latency, loss and spread for every packet.'), P('Проверить пинг', 'Run ping')),
    'seo-audit': (P('Найдите, что мешает странице в поиске', 'Find what holds the page back in search'), P('41 проверка и отдельные баллы для четырех видов поиска.', '41 checks and separate scores for four kinds of search.'), P('Проверить страницу', 'Check a page')),
    'security': (P('Закройте слабые места сервера', 'Fix your server’s weak spots'), P('Заголовки, HTTPS, cookies и утечки версий со строками для исправления.', 'Headers, HTTPS, cookies and version leaks with lines to fix them.'), P('Проверить безопасность', 'Check security')),
}
FIN_TOOLS = (P('Не знаете, с чего начать?', 'Not sure where to start?'), P('Health Score проверит сайт по шести категориям и подскажет, какой инструмент открыть дальше.', 'Health Score checks a site in six categories and tells you which tool to open next.'), P('Оценить сайт целиком', 'Grade the whole site'))

NAV = P('На этой странице', 'On this page')
# короткая подпись раздела с интерактивом (#more) и второго раздела (#ace)
NAV_SIG = {'health': P('Калькулятор', 'Calculator'), 'dns': P('План переезда', 'Move plan'), 'speed': P('Задание разработчику', 'Developer brief'), 'whois': P('Если не продлить', 'If you do not renew'), 'ping': P('Симулятор связи', 'Connection simulator'), 'seo-audit': P('Важность ошибок', 'Issue severity'), 'security': P('Сборка настройки', 'Config builder')}
NAV_ACE = {'dns': P('Сбои DNSSEC', 'DNSSEC failures'), 'whois': P('Статусы домена', 'Domain statuses'), 'ping': P('Где сломалось', 'Where it broke'), 'seo-audit': P('Доступ AI-роботов', 'AI bot access'), 'security': P('Открытые файлы', 'Exposed files')}
NAV_PLAN = P('План правок', 'Fix plan')
NAV_L = {'plans': P('Тарифы', 'Plans'), 'report': P('Отчет', 'Report'), 'tasks': P('Задачи', 'Tasks'), 'caps': P('Возможности', 'Features'), 'api': P('API и AI', 'API and AI'), 'limits': P('Ограничения', 'Limits'), 'faq': P('Вопросы', 'Questions')}

PICK_L = {'mean': P('Что это значит', 'What it means'), 'do': P('Что делать', 'What to do'), 'who': P('К кому обращаться', 'Who to contact'), 'msg': P('Текст обращения', 'Message to send'),
          'cmd': P('Команда', 'Command'), 'conf': P('Настройка', 'Configuration'), 'url': P('Откройте в браузере', 'Open in your browser'), 'rec': P('Запись для DNS', 'DNS record')}

# (подпись, что значит, что делать, к кому, текст обращения или '')
ACE = {
    'dns': dict(prop=1, h=P('Где порвалась цепочка DNSSEC', 'Where the DNSSEC chain broke'), p=P('Ошибка в DNSSEC выключает домен целиком, а в панели при этом все выглядит нормально. Найдите свой случай.', 'A DNSSEC error takes the whole domain down while the control panel looks fine. Find your case.'), l=P('Что показал отчет', 'What the report showed'), items=[
        (P('DS есть, ключа нет', 'DS exists, key does not'), P('Регистратор говорит, что зона подписана, а DNS-хостинг подпись не отдает. Проверяющие резолверы домен не откроют.', 'The registrar says the zone is signed, but the DNS host serves no key. Validating resolvers will not open the domain.'), P('Удалите запись DS у регистратора. Подпись включите заново, когда новый DNS-хостинг выдаст ключ.', 'Remove the DS record at the registrar. Turn signing back on when the new DNS host gives you a key.'), P('К регистратору домена', 'The domain registrar'), P('Удалите, пожалуйста, запись DS для домена @H. На текущих серверах DNS нет ключа DNSKEY, поэтому домен не открывается у части пользователей.', 'Please remove the DS record for @H. The current name servers have no DNSKEY, so the domain fails for some users.')),
        (P('Ключ есть, DS нет', 'Key exists, DS does not'), P('Зона подписана, но родительская зона об этом не знает. Домен работает, защиты пока нет.', 'The zone is signed, but the parent zone does not know. The domain works but is not protected.'), P('Скопируйте значение DS в панели DNS-хостинга и добавьте его у регистратора.', 'Copy the DS value from the DNS host’s panel and add it at the registrar.'), P('К регистратору, данные возьмите у DNS-хостинга', 'The registrar, with data from the DNS host'), ''),
        (P('DS и ключ не совпадают', 'DS and key do not match'), P('Ключ сменили, а запись DS осталась от прежнего. Итог такой же, как без ключа: домен не открывается.', 'The key was changed but the DS record is from the old one. The result is the same as no key: the domain fails.'), P('Замените DS на значение для нового ключа. Старый ключ удаляйте только после этого.', 'Replace the DS with the value for the new key. Remove the old key only after that.'), P('К регистратору', 'The registrar'), P('Замените, пожалуйста, запись DS для домена @H на новую: ключ подписи зоны изменился. Новое значение DS прилагаю.', 'Please replace the DS record for @H: the zone signing key has changed. The new DS value is attached.')),
        (P('Старый алгоритм', 'Outdated algorithm'), P('Алгоритмы 5 и 7 используют SHA-1. Часть резолверов уже считает такую зону неподписанной.', 'Algorithms 5 and 7 use SHA-1. Some resolvers already treat such a zone as unsigned.'), P('Перейдите на алгоритм 13. Сначала добавьте новый ключ и DS, потом уберите старые.', 'Move to algorithm 13. Add the new key and DS first, then remove the old ones.'), P('К DNS-хостингу', 'The DNS host'), '')]),
    'whois': dict(prop=1, h=P('Что значит статус домена', 'What a domain status means'), p=P('Статусы в ответе реестра пишут латиницей и без пояснений. Выберите свой: объясним, срочно ли это и что делать.', 'Registries return statuses without explanations. Pick yours: we say how urgent it is and what to do.'), l=P('Статус в ответе', 'Status in the response'), items=[
        (P('NOT DELEGATED (.ru)', 'NOT DELEGATED (.ru)'), P('Домен зарегистрирован, но серверы DNS не работают для него. Сайт и почта недоступны.', 'The domain is registered but has no active name servers. The site and email are down.'), P('Проверьте, оплачен ли домен, затем откройте проверку DNS и сверьте серверы.', 'Check that the domain is paid for, then open the DNS lookup and compare the name servers.'), P('К регистратору', 'The registrar'), ''),
        (P('UNVERIFIED (.ru)', 'UNVERIFIED (.ru)'), P('Регистратор не подтвердил данные владельца. Делегирование могут снять.', 'The registrar has not confirmed the owner’s data. Delegation may be removed.'), P('Отправьте регистратору документы, которые он запросил.', 'Send the registrar the documents it asked for.'), P('К регистратору', 'The registrar'), ''),
        ('clientHold', P('Регистратор отключил домен. Частые причины: неоплата, неподтвержденная почта, жалоба.', 'The registrar switched the domain off. Common causes: no payment, unconfirmed email, a complaint.'), P('Найдите письмо от регистратора и устраните причину. После этого статус снимут.', 'Find the registrar’s email and fix the cause. The status is then lifted.'), P('К регистратору', 'The registrar'), P('Домен @H получил статус clientHold. Сообщите, пожалуйста, причину и что нужно сделать, чтобы его снять.', 'The domain @H has the clientHold status. Please tell me the reason and what is needed to lift it.')),
        ('serverHold', P('Домен отключил сам реестр. Регистратор снять такой статус не может.', 'The registry itself switched the domain off. The registrar cannot lift this status.'), P('Попросите регистратора узнать причину в реестре.', 'Ask the registrar to find out the reason from the registry.'), P('К регистратору, он передаст запрос в реестр', 'The registrar, who will contact the registry'), ''),
        ('redemptionPeriod', P('Домен удален после неоплаты, но прежний владелец еще может его вернуть. Обычно на это дается около 30 дней.', 'The domain was deleted for non-payment, but the previous owner can still recover it, usually for about 30 days.'), P('Восстанавливайте сразу: это дороже продления, а потом будет поздно.', 'Recover it now: it costs more than renewal, and later will be too late.'), P('К регистратору, у которого был домен', 'The registrar that held the domain'), P('Прошу восстановить домен @H из статуса redemptionPeriod. Сообщите стоимость и срок.', 'Please restore the domain @H from redemptionPeriod. Let me know the cost and timing.')),
        ('pendingDelete', P('Восстановить домен уже нельзя. Через несколько дней он станет свободным.', 'The domain can no longer be recovered. It becomes free in a few days.'), P('Если домен вам нужен, заранее закажите перехват освобождающихся имен.', 'If you need it, order a backorder in advance.'), P('К регистратору с услугой перехвата', 'A registrar that offers backorders'), ''),
        ('clientTransferProhibited', P('Перенос к другому регистратору закрыт. Это обычная защита от угона, тревожиться не нужно.', 'Transfer to another registrar is locked. This is normal protection against theft.'), P('Ничего. Снимайте запрет только перед своим переносом домена.', 'Nothing. Lift the lock only before you transfer the domain yourself.'), P('Ни к кому', 'Nobody'), '')]),
    'ping': dict(prop=1, h=P('Найдите, где сломалось', 'Find where it broke'), p=P('Сопоставьте три признака: отвечает ли сервер на ping, открыт ли порт 443, открывается ли сайт у вас.', 'Compare three signs: does the server answer ping, is port 443 open, does the site open for you.'), l=P('Что вы видите', 'What you see'), items=[
        (P('Ping есть, порт закрыт', 'Ping works, port is closed'), P('Машина включена, а веб-сервер не отвечает или закрыт файрволом.', 'The machine is on, but the web server is down or blocked by a firewall.'), P('Перезапустите веб-сервер и проверьте правило файрвола для порта 443.', 'Restart the web server and check the firewall rule for port 443.'), P('К администратору сервера или хостеру', 'The server admin or the host'), P('Сервер @H отвечает на ping, но порт 443 закрыт. Проверьте, пожалуйста, запущен ли веб-сервер и не блокирует ли его файрвол.', 'The server @H answers ping, but port 443 is closed. Please check that the web server is running and not blocked by a firewall.')),
        (P('Нет ни ping, ни порта', 'Neither ping nor port'), P('Сервер выключен, пропала сеть у хостера или домен ведет на чужой адрес.', 'The server is off, the host lost its network, or the domain points elsewhere.'), P('Сверьте адрес в DNS с адресом сервера. Если совпадает, пишите хостеру.', 'Compare the DNS address with the server’s address. If they match, write to the host.'), P('К хостеру', 'The host'), P('Сервер @H не отвечает на ping, порт 443 тоже недоступен. Проверка шла из внешней сети. Уточните, пожалуйста, состояние сервера и сети.', 'The server @H does not answer ping and port 443 is unreachable. The check ran from an outside network. Please confirm the state of the server and network.')),
        (P('Ping нет, сайт работает', 'No ping, but the site works'), P('На сервере закрыт протокол ICMP. Это нормальная настройка.', 'The server blocks ICMP. This is a normal setting.'), P('Ничего чинить не нужно. Следите за сайтом по порту 443 или по ответу страницы.', 'Nothing to fix. Watch the site by port 443 or by page response.'), P('Ни к кому', 'Nobody'), ''),
        (P('У нас все есть, у вас нет', 'Works for us, not for you'), P('Сервер доступен снаружи. Причина ближе к вам: провайдер, VPN, DNS-кеш или блокировка вашего адреса.', 'The server is reachable from outside. The cause is closer to you: provider, VPN, DNS cache or a block on your address.'), P('Откройте сайт через мобильный интернет. Если открылся, очистите DNS-кеш и отключите VPN.', 'Open the site over mobile data. If it works, clear the DNS cache and turn off the VPN.'), P('К вашему провайдеру', 'Your internet provider'), P('Сайт @H не открывается из вашей сети, но доступен через другого оператора. Проверьте, пожалуйста, маршрут до этого адреса.', 'The site @H does not open from your network but works through another carrier. Please check the route to this address.')),
        (P('Ping есть, но с потерями', 'Ping works, with loss'), P('Канал перегружен или на пути сбоит узел. Сайт будет открываться рывками.', 'The link is congested or a hop is failing. The site will load in fits.'), P('Повторите проверку через час и запустите traceroute. Потери на узле в середине пути не важны, если дальше пакеты доходят. Смотрите, откуда они тянутся до самого сервера.', 'Repeat in an hour and run traceroute. Loss at a hop in the middle does not matter if later hops answer. Look for the point where loss continues all the way to the server.'), P('К хостеру, приложите оба замера', 'The host, with both results attached'), P('На пути к серверу @H теряются пакеты. Прилагаю два замера ping с интервалом в час и traceroute. Проверьте, пожалуйста, канал.', 'Packets are lost on the way to @H. I attach two ping results an hour apart and a traceroute. Please check the link.'))]),
    'seo-audit': dict(prop=1, h=P('Решите, что брать AI-роботам', 'Decide what AI bots may take'), p=P('Один и тот же сервис присылает разных роботов: один собирает ответы со ссылкой на вас, другой берет тексты для обучения. Их можно разделить.', 'One service sends different bots: one builds answers that link to you, another takes texts for training. You can treat them separately.')),
    'security': dict(prop=0, h=P('32 адреса, которые не должны открываться', '32 addresses that should not open'), p=P('Кнопка «Проверить открытые файлы» в отчете узнает, не отдает ли сервер служебные файлы всем подряд. Работает после подтверждения прав на сайт.', 'The “Check exposed files” button in the report shows whether the server hands service files to everyone. It works once you confirm the site is yours.')),
}

BOTS = dict(
    l=P('Что закрыть', 'What to block'), out='robots.txt',
    empty=P('# Ничего закрывать не нужно: без запрета роботы заходят сами', '# Nothing to block: without a ban, bots come on their own'),
    note=P('Добавьте строки к своему robots.txt, остальное не меняйте. Файл — просьба, а не замок: добросовестные роботы ее соблюдают. Правила Яндекса и других компаний меняются, сверяйте с их справкой.', 'Add these lines to your robots.txt and leave the rest. The file is a request, not a lock: well-behaved bots follow it. Rules change, so check each company’s docs.'),
    # (отмечено, роботы, заголовок, последствие)
    rows=[(1, 'GPTBot ClaudeBot', P('Обучение моделей', 'Model training'), P('GPTBot и ClaudeBot. На место в AI-поиске не влияет.', 'GPTBot and ClaudeBot. Does not affect AI search.')),
          (0, 'Google-Extended', P('Обучение и ответы Gemini', 'Gemini training and answers'), P('Google-Extended. На обычный поиск Google не влияет.', 'Google-Extended. Does not affect Google Search.')),
          (0, 'YandexAdditional YandexAdditionalBot', P('Быстрые ответы Яндекса', 'Yandex AI answers (Alice)'), P('YandexAdditional. Обычная выдача останется, ответы Алисы без вас.', 'YandexAdditional. Regular results stay, Alice stops using your pages.')),
          (0, 'OAI-SearchBot Claude-SearchBot PerplexityBot', P('AI-поиск со ссылками', 'AI search with links'), P('OAI-SearchBot, Claude-SearchBot, PerplexityBot. Закроете — на вас перестанут ссылаться.', 'OAI-SearchBot, Claude-SearchBot, PerplexityBot. Block them and they stop linking to you.'))])

FILES = dict(
    rows=[('key', P('Пароли и ключи', 'Passwords and keys'), '/.env · /wp-config.php.bak · /database.yml', P('В файле лежит доступ к базе. Закройте адрес и сразу смените пароли.', 'The file holds database access. Block the address and change passwords at once.'), 'bad'),
          ('file-code', P('Копии базы и сайта', 'Database and site copies'), '/backup.sql · /dump.sql · /backup.tar.gz', P('Скачают все данные клиентов. Перенесите копии за пределы папки сайта.', 'Anyone can download customer data. Move the copies out of the site folder.'), 'bad'),
          ('code-2', P('История кода', 'Code history'), '/.git/config · /.svn/entries', P('По ней восстанавливают исходники целиком. Запретите доступ к папке.', 'It lets others rebuild your source code. Deny access to the folder.'), 'warn'),
          ('activity', P('Отладка сервера', 'Server debugging'), '/phpinfo.php · /server-status', P('Показывает пути, модули и внутренние адреса. Удалите или закройте паролем.', 'Shows paths, modules and internal addresses. Remove it or add a password.'), 'warn'),
          ('settings', P('Следы редакторов', 'Editor leftovers'), '/sftp-config.json · /.idea/workspace.xml', P('Выдают структуру проекта, а иногда и пароль от сервера.', 'They reveal the project structure and sometimes the server password.'), 'warn')],
    guard=P('Сначала запросим адрес, которого точно нет. Если сервер ответит «все хорошо» и на него, мы не станем пугать ложными находками, а скажем, что проверить не удалось.', 'First we request an address that cannot exist. If the server says “OK” to that too, we do not scare you with false findings and say the check was not possible.'),
    own=P('Проверяйте только свои сайты или те, на проверку которых есть разрешение.', 'Check only your own sites or those you have permission to test.'))

# WHOIS: напоминание в календарь (собирается в браузере)
ICS = dict(h=P('Добавьте дату в календарь', 'Add the date to your calendar'), p=P('Событие с напоминаниями за 60, 30, 14 и 7 дней. Файл собирается в браузере, регистрация не нужна.', 'An event with reminders 60, 30, 14 and 7 days ahead. The file is made in your browser, no sign-up.'), dom=P('Домен', 'Domain'), date=P('Оплачен до', 'Paid until'), btn=P('Скачать событие', 'Download the event'), ok=P('Файл скачан. Откройте его, и календарь предложит добавить событие.', 'Downloaded. Open the file and your calendar will offer to add the event.'), err=P('Укажите домен и дату в будущем', 'Enter a domain and a future date'), sum=P('Продлить домен {d}', 'Renew the domain {d}'),
           desc=P('Продлите домен у регистратора. Для .ru, .рф и .su заранее проверьте учетную запись на Госуслугах.', 'Renew the domain with your registrar. For .ru domains, check your Gosuslugi account in advance.'))

# Госуслуги: справка Координационного центра (cctld.ru/help/faq), прочитана 22.12.2026
GOS = dict(h=P('Готовы ли вы продлить домен .ru', 'Do you own a .ru domain? Check that you can renew it'),
           p=P('С 1 сентября 2026 года домены .ru, .рф и .su продлевают только после входа через Госуслуги. Проверьте три вещи до срока оплаты.', 'Since 1 September 2026, .ru renewals require identification through Gosuslugi, the Russian state services portal. Check three things before the due date.'),
           li=[(P('Учетная запись', 'Account'), P('У человека подтвержденная, у компании запись организации и сотрудник с правами.', 'A confirmed personal account, or a company account with an authorised employee.')),
               (P('Одинаковые данные', 'Matching details'), P('Данные у регистратора совпадают с Госуслугами. Старый паспорт или фамилию исправьте заранее.', 'Your details at the registrar match those in Gosuslugi.')),
               (P('Верный владелец', 'The right owner'), P('Если домен компании записан на сотрудника, переоформите его, пока срок не вышел.', 'People without legal status in Russia and companies without a branch there cannot renew. Transfer the domain to someone who can before it expires.'))],
           end=P('Без этого домен проработает до конца оплаченного срока, потом отключится.', 'Without this the domain works until the paid term ends, then it is switched off.'),
           src=(P('Справка Координационного центра .RU/.РФ', '.RU registry help (in Russian)'), 'https://cctld.ru/help/faq/'))

# DNS: свой TTL и дата переезда
MOVE = dict(err=P('Введите от 60 до 604800 секунд. Пока план рассчитан для 1 часа.', 'Enter 60 to 604800 seconds. The plan below assumes 1 hour for now.'), own=P('Свой TTL, секунд', 'Your TTL, seconds'), at=P('Когда переезжаете', 'When you move'), by=P('не позже {d}', 'no later than {d}'), late=P('Срок уже прошел: сдвиньте переезд или будьте готовы держать старый сервер дольше.', 'That time has passed: move the date or keep the old server longer.'))

# Health: задание по выбранным правкам. who: a = администратор сервера, d = разработчик
TASK = dict(h=P('Задание администратору и разработчику', 'Brief for the admin and developer'), p=P('Собрано из отмеченных правок. Отправьте его администратору и разработчику.', 'Built from the fixes you ticked. Send it to the admin and the developer.'),
            a=P('Администратору сервера', 'For the server admin'), d=P('Разработчику', 'For the developer'), empty=P('Отметьте правки, и здесь появится задание.', 'Tick fixes and the brief appears here.'),
            top=P('Сайт @H: Health Score сейчас {a}, после правок {b}.', 'Site @H: Health Score is {a} now, {b} after the fixes.'), who='dadadaa')

# PageSpeed: сборщик задания. Часы — оценка по типу правки
BRIEF = dict(sig_h=P('Соберите задание для разработчика', 'Build a brief for the developer'), sig_p=P('Правки из примера разложены по трудоемкости. Отметьте нужные: посчитаем время работы и ожидаемый выигрыш.', 'The sample fixes are sorted by effort. Tick the ones you need: we add up the work and the expected gain.'),
             h=P('Задание', 'Brief'), hrs=P('Работа', 'Work'), gain=P('Выигрыш', 'Gain'), hrs_v=P('до {n} ч', 'up to {n} h'), gain_v=P('до {n} с', 'up to {n} s'),
             top=P('Ускорить @H на телефоне. Сейчас LCP 3,9 с, цель до 2,5 с.', 'Speed up @H on mobile. LCP is 3.9 s now, the goal is under 2.5 s.'), end=P('После работ повторить замер на той же странице.', 'Run the same test again when done.'),
             empty=P('Отметьте хотя бы одну правку', 'Tick at least one fix'), note=P('Оценка для типового сайта, исполнитель ее уточнит. Выигрыши пересекаются, поэтому общий обычно меньше суммы.', 'An estimate for a typical site, your developer will refine it. Gains overlap, so the total is usually smaller than the sum.'))

# Безопасность: пересчет. База 60 из 110 баллов за заголовки, остальное 33,6 балла общей оценки
SCORE = dict(l=P('Оценка примера после правок', 'Sample score after the fixes'), of=P('из 100, было 67', 'of 100, was 67'), csp=P('CSP прибавит баллы, когда вы уберете Report-Only: оценка станет {n}.', 'CSP adds points once you drop Report-Only: the score becomes {n}.'))

# Каталог
CAT = dict(go=P('Проверить {d}', 'Check {d}'), carry=P('Домен подставится и в шаги ниже.', 'The domain is also carried into the steps below.'), rec=P('Недавние', 'Recent'), s_l=P('Домен или название проверки', 'Domain or check name'), s_ph=P('example.ru или «почта»', 'example.com or “mail”'))

# свой заголовок блока API у каждого инструмента
API_H = {
    'health': P('Проверяйте после каждого релиза из скрипта', 'Check every release from a script'),
    'dns': P('Спросите ассистента, в порядке ли почта домена', 'Ask your assistant if the domain’s mail is set up'),
    'speed': P('Пусть ассистент в редакторе замерит и предложит правки', 'Let your editor’s assistant test and suggest fixes'),
    'whois': P('Проверяйте сроки доменов из своего скрипта', 'Check domain expiry from your own script'),
    'ping': P('Проверяйте узел из скрипта при сбое', 'Ping a host from your incident script'),
    'seo-audit': P('Проверяйте страницы из сборки или ассистента', 'Audit pages from your build or assistant'),
    'security': P('Проверьте заголовки сразу после выката конфига', 'Check headers right after a config deploy'),
}

# форма «Следить»: называем ровно то, что пришлет бесплатный монитор
_DOWN = P('Напишем, если @H перестанет открываться', 'Get an email if @H goes down')
WATCH = {k: _DOWN for k in ('health', 'speed', 'security')} | {
    'ping': P('Напишем, если @H перестанет отвечать', 'Get an email if @H stops replying'),
    'seo-audit': P('Напишем, если эта страница перестанет открываться', 'Get an email if this page stops opening'),
    'dns': P('Напишем, если записи @H изменятся', 'Get an email if @H records change')}
WATCH_BTN = P('Напишите мне', 'Notify me')
WATCH_HINT_EN = 'No account form: enter your email, confirm with one click from the message, and monitoring starts.'
AI_T = dict(ai_h=P('План исправлений от ИИ', 'AI fix plan'), ai_spec_h=P('Что исправить', 'What to fix'), ai_copy=P('Скопировать план', 'Copy the plan'))

# экран результата: заголовок и первая карточка «что дальше» по находке
NEXT_H = P('Продолжить с @H', 'Continue with @H')
NEXT = {
    'health': P('Больше всего баллов снято за CSP. Здесь дадим строки для сервера.', 'CSP costs you the most points. Get the lines for your server here.'),
    'dns': P('DMARC пока не защищает. Проверьте SPF и DKIM.', 'DMARC does not protect you yet. Check SPF and DKIM.'),
    'speed': P('Сервер отвечает долго? Посмотрите, что настроить.', 'Is the server slow to respond? See what to set up.'),
    'whois': P('Домен оплачен, а сайт не открывается? Проверьте записи.', 'Paid up, but the site does not open? Check the records.'),
    'ping': P('Задержка скачет? Посмотрите, на каком узле.', 'Latency jumps? See at which hop.'),
    'seo-audit': P('Нужна разметка? Посмотрите, что есть на странице.', 'Need markup? See what the page has.'),
    'security': P('Включили CSP? Разберите политику подробно.', 'Turned CSP on? Go through the policy in detail.'),
}

# уточненные названия и подписи каталога: адрес → (название или None, подпись или None)
OVR = {
    '/health': (P('Проверка сайта: общая оценка', 'Website health score'), P('Оценка настроек: защита, SSL, ответ сервера, cookies', 'Setup grade: security, SSL, server response, cookies')),
    '/batch': (P('Массовая проверка', 'Batch check'), None),
    '/http-compare': (P('Сравнение HTTP-ответов', 'HTTP response compare'), P('Чем отличаются ответы двух адресов', 'How two addresses answer differently')),
    '/seo-guard': (P('Контроль SEO после обновления', 'SEO release check'), P('Что сломалось в SEO после релиза', 'What a release broke for search')),
    '/radar': (P('Радар конкурентов', 'Competitor radar'), P('Что изменилось в ценах и тарифах конкурента', 'What changed in a rival’s prices and plans')),
    '/agency-leads': (P('Клиенты для веб-студии', 'Leads for web agencies'), P('Кому из списка сайтов предложить услуги', 'Which sites on your list are worth pitching')),
    '/brand-protect': (P('Похожие домены', 'Lookalike domains'), P('Кто занял домены, похожие на ваш', 'Who registered names that look like yours')),
    '/agent-commerce': (P('Магазин для ИИ-покупателей', 'AI shopping readiness'), P('Прочитает ли товар и цену ИИ-агент', 'Can an AI agent read your product and price')),
    '/accessibility': (P('Цифровая доступность (WCAG)', 'Website accessibility (WCAG)'), P('Удобен ли сайт людям со слабым зрением и без мыши', 'Can people with low vision or no mouse use the site')),
    '/ai-check': (P('Доступ нейросетей к сайту', 'AI readiness'), P('Пускает ли сайт ИИ-роботов, есть ли llms.txt', 'Can AI bots read the site, is there an llms.txt')),
    '/compliance': (P('Согласие на cookie', 'Cookie consent'), P('Какие счетчики срабатывают до согласия', 'Which trackers fire before consent')),
    '/email-check': (P('SPF, DKIM и DMARC', 'SPF, DKIM and DMARC'), P('Почему письма домена попадают в спам', 'Why mail from a domain lands in spam')),
    '/speed': (P('Скорость сайта', 'Website speed'), None),
    '/propagation': (P('Обновление DNS', 'DNS propagation'), None),
    '/reverse-ip': (P('Сайты на одном IP', 'Reverse IP lookup'), None),
    '/mixed-content': (P('Смешанный контент', 'Mixed content'), None),
    '/spam': (P('Черные списки спама', 'Spam blacklists'), None),
    '/malware': (P('Проверка на вирусы', 'Malware check'), None),
    '/tech-detect': (P('Технологии сайта', 'Site technologies'), None),
    '/extended': (P('HTTP-запрос', 'HTTP request'), None),
    '/smtp-test': (P('Проверка SMTP-сервера', 'SMTP server test'), None),
    '/attack-surface': (P('Поверхность атаки', 'Attack surface'), None),
    '/heartbeat': (P('Мониторинг cron-задач', 'Cron job monitoring'), P('Сообщит, если задача не запустилась', 'Tells you when a job did not run')),
    '/ai-visibility': (P('Бренд в ответах нейросетей', 'AI visibility'), P('Называет ли ИИ вашу компанию', 'Does AI mention your business')),
    '/http-status': (P('Коды ответа HTTP', 'HTTP status codes'), None),
}

# Health: куда идти из категории отчета
CAT_L = [('/security', P('Разобрать заголовки', 'Go through the headers')), ('/ssl', P('Проверить SSL подробно', 'Check SSL in detail')), ('/speed', P('Замерить загрузку страницы', 'Test the page load')), None, ('/cookie', P('Проверить cookies', 'Check cookies')), ('/csp', P('Разобрать CSP', 'Go through the CSP'))]

# DNS: видна ли уже новая запись [новое]
SEEN = dict(h=P('Правка уже дошла?', 'Has the change gone through?'), p=P('Пример: запись A поменяли 22 минуты назад.', 'Example: the A record was changed 22 minutes ago.'),
    now=[(P('На ваших серверах DNS', 'On your name servers'), 'A 192.0.2.20', P('новое значение', 'new value')), (P('В кеше обычного резолвера', 'In a regular resolver’s cache'), 'A 192.0.2.10', P('старое, еще 38 минут', 'old, 38 more minutes'))],
    li=[(P('Правка сохранена, но ее видят не все', 'Saved, but not everyone sees it'), P('Подождите до 38 минут, менять ничего не нужно.', 'Wait up to 38 minutes, nothing to change.'), 1),
        (P('Значения совпали', 'The values match'), P('Правку видят все, кто спросит заново.', 'Anyone who asks again sees the change.'), 0),
        (P('На ваших серверах старое значение', 'Your servers still have the old value'), P('Правка не сохранилась. Проверьте панель DNS-хостинга.', 'The change was not saved. Check the DNS host’s panel.'), 0),
        (P('ns1 и ns2 отвечают по-разному', 'ns1 and ns2 disagree'), P('Серверы не обменялись зоной. Напишите DNS-хостингу.', 'The servers have not synced the zone. Write to the DNS host.'), 0)])

# WHOIS: чужие домены, от которых зависит почта [новое]
DEPS = dict(h=P('Домены, от которых зависит ваша почта', 'Domains your email depends on'),
    p=P('Письма могут пропасть, даже если ваш домен оплачен. Проверяем сроки доменов, которые указаны в MX, SPF, DMARC и NS.', 'Mail can vanish even when your own domain is paid for. We check the expiry of domains named in your MX, SPF, DMARC and NS records.'),
    ex=P('Пример для shop.example. У @H почта и DNS на своем домене, чужих сроков помнить не нужно.', 'Example for shop.example. @H runs mail and DNS on its own domain, so there are no other dates to remember.'),
    sum=P('Проверено 4 домена. Один свободен, один заканчивается через 18 дней.', '4 domains checked. One is free, one expires in 18 days.'),
    cols=[P('Домен', 'Domain'), P('Где указан', 'Where it is named'), P('Оплачен до', 'Paid until'), P('Если срок выйдет', 'If it expires')],
    rows=[('old-mailer.example', 'SPF, include', P('свободен', 'free'), P('Его может занять посторонний и слать письма от вашего имени: SPF их пропустит. Уберите include из SPF сегодня.', 'A stranger can register it and send mail in your name that passes SPF. Remove the include from SPF today.'), 'bad'),
          ('reports.example', 'DMARC, rua', P('09.01.2027, 18 дней', '9 Jan 2027, 18 days'), P('Отчеты о подделках перестанут приходить или попадут новому владельцу. Уточните у сервиса отчетов или смените адрес.', 'Forgery reports stop or go to the new owner. Ask the report service or change the address.'), 'warn'),
          ('mail-host.example', 'MX', P('30.06.2028', '30 Jun 2028'), P('Входящие письма не дойдут. Сейчас все в порядке.', 'Incoming mail is lost. All fine for now.'), 'ok'),
          ('dns-host.example', 'NS', P('11.11.2027', '11 Nov 2027'), P('Перестанут работать и сайт, и почта. Сейчас все в порядке.', 'Both the site and mail stop. All fine for now.'), 'ok')],
    msg_h=P('Задание администратору', 'Message to the admin'),
    msg=P('В SPF домена shop.example указан include:old-mailer.example. Этот домен свободен, его может занять кто угодно. Удалите include, если сервисом больше не пользуетесь, и проверьте запись.', 'The SPF record of shop.example has include:old-mailer.example. That domain is free and anyone can register it. Remove the include if you no longer use the service, then check the record.'),
    note=P('Смотрим записи первого уровня, вложенные include не раскрываем. Срок видно не во всех зонах.', 'We read first-level records and do not follow nested includes. Not every zone shows an expiry date.'),
    link=P('Открыть записи @H', 'Open the records of @H'))

# PageSpeed: какой запрос всех держит (в продукте есть) и ключевые кадры
FALL = dict(h=P('Какой запрос всех держит', 'Which request holds everything up'), p=P('Каждый файл на шкале времени: когда начал грузиться и сколько занял.', 'Every file on a timeline: when it started and how long it took.'),
    flt=[(P('Все', 'All'), 64), (P('Блокирующие', 'Blocking'), 5), (P('Ошибки', 'Errors'), 1), (P('Незавершенные', 'Incomplete'), 0)],
    cols=[P('Файл', 'File'), P('Когда грузился', 'When it loaded'), P('Время', 'Time'), P('Что это', 'What it is')],
    rows=[('app.css', .3, 1.4, 'warn', P('блокирует показ', 'blocks rendering')), ('vendor.js', .4, 2.1, 'warn', P('блокирует показ', 'blocks rendering')), ('chat.js', 1.2, 2.6, 'n', P('сторонний скрипт', 'third-party script')), ('hero.jpg', 2.3, 3.9, 'p', P('главная картинка', 'main image')), ('icon-old.png', 2.4, 2.6, 'bad', P('ошибка 404', 'error 404'))],
    end=P('Картинка начинает грузиться только на 2,3 с: ей мешают стили и скрипты.', 'The image starts loading only at 2.3 s: styles and scripts are in its way.'))
FRAMES = dict(h=P('Как страница появлялась на телефоне', 'How the page appeared on a phone'),
    li=[(P('до 2,1 с', 'until 2.1 s'), P('Экран пустой. Посетитель ждет.', 'The screen is blank. The visitor waits.')), (P('3,0 с', '3.0 s'), P('Есть текст, читать уже можно.', 'Text is there, reading can start.')), (P('3,9 с', '3.9 s'), P('Пришла главная картинка. Это и есть LCP.', 'The main image arrives. This is LCP.'))])

# Безопасность: кнопка проверки открытых файлов и три исхода
EXPO = dict(h=P('Не лежат ли рядом с сайтом пароли и копии базы?', 'Are passwords or database copies lying next to your site?'), p=P('Проверим 32 адреса, но только на вашем сайте: войдите в аккаунт и подтвердите права на домен. На оценку заголовков проверка не влияет.', 'We check 32 addresses, but only on your own site: sign in and confirm that the domain is yours. The check does not change the header grade.'),
    btn=P('Проверить открытые файлы', 'Check exposed files'), l=P('Возможные ответы', 'Possible answers'),
    items=[(P('Права не подтверждены', 'Not confirmed yet'), P('Сначала подтвердите, что сайт ваш', 'First confirm that the site is yours'), P('Добавьте TXT-запись _enterno-verify с кодом из аккаунта или метатег на главную страницу. До этого адреса не проверяем.', 'Add a _enterno-verify TXT record with the code from your account, or a meta tag on the home page. Until then we check nothing.'), 'warn'),
           (P('Файл открыт', 'A file is open'), P('Открыт 1 адрес из 32: /.git/config', '1 of 32 addresses is open: /.git/config'), P('Закройте папку и смените пароли, которые были в коде.', 'Block the folder and change any passwords that were in the code.'), 'bad'),
           (P('Все закрыто', 'All closed'), P('Все 32 адреса закрыты', 'All 32 addresses are closed'), P('Делать ничего не нужно. Повторите после переноса сайта или бэкапа.', 'Nothing to do. Repeat after a move or a backup.'), 'ok'),
           (P('Не удалось проверить', 'Could not check'), P('Сервер отвечает «найдено» на любой адрес', 'The server says “found” to any address'), P('Настройте ответ 404 для страниц, которых нет, и повторите.', 'Return 404 for pages that do not exist, then try again.'), 'warn')])
