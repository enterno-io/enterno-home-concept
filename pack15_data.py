"""Данные пятнадцатого пакета: коды ответа, заголовки, порты, записи DNS, инструкции. Адреса как на сайте."""


def _t(s):
    return [x.split('|') for x in s.strip().split('\n')]


# адрес | RU | EN
CODES = _t('''
100-continue|Сервер принял заголовки и ждет тело запроса|The server accepted the headers and waits for the body
101-switching-protocols|Соединение переходит на другой протокол, например WebSocket|The connection switches protocol, for example to WebSocket
102-processing|Запрос принят, но обработка еще идет|The request is accepted and still being processed
103-early-hints|Подсказка браузеру: начни загружать стили и скрипты заранее|A hint to start loading styles and scripts early
200-ok|Все в порядке, ответ внутри|All is well, the response is inside
201-created|Создано: новая запись, файл или аккаунт|A new record, file or account was created
202-accepted|Задача принята и выполнится позже|The job is accepted and will run later
203-non-authoritative-information|Ответ изменил прокси по дороге|A proxy changed the response on the way
204-no-content|Выполнено, показывать нечего|Done, nothing to show
205-reset-content|Выполнено, очистите форму|Done, clear the form
206-partial-content|Отдана часть файла: докачка или перемотка видео|Part of a file: a resumed download or video seek
207-multi-status|Несколько результатов в одном ответе, WebDAV|Several results in one response, WebDAV
300-multiple-choices|Есть несколько вариантов страницы|Several versions of the page exist
301-moved-permanently|Адрес сменился навсегда|The address has changed for good
302-found|Временно открыт другой адрес|Another address is used for now
303-see-other|Результат смотрите по другому адресу|See the result at another address
304-not-modified|Страница не изменилась, возьмите ее из кеша|Nothing changed, use the cached copy
307-temporary-redirect|Временный переход, метод запроса сохраняется|A temporary redirect that keeps the request method
308-permanent-redirect|Постоянный переход, метод запроса сохраняется|A permanent redirect that keeps the request method
400-bad-request|Сервер не понял запрос: в нем ошибка|The server could not read the request
401-unauthorized|Нужно войти или передать ключ|You need to sign in or send a key
402-payment-required|Нужна оплата|Payment is required
403-forbidden|Доступ запрещен|Access is denied
404-not-found|Страницы по этому адресу нет|There is no page at this address
405-method-not-allowed|Этот метод здесь не работает, например POST вместо GET|This method is not supported here, for example POST instead of GET
406-not-acceptable|Нет ответа в формате, который просит клиент|No response in the format the client asked for
407-proxy-authentication-required|Нужно войти на прокси-сервере|You need to sign in to the proxy
408-request-timeout|Клиент слишком долго отправлял запрос|The client took too long to send the request
409-conflict|Запрос спорит с тем, что уже есть на сервере|The request conflicts with what is already on the server
410-gone|Страницу удалили навсегда|The page was removed for good
411-length-required|Не указана длина тела запроса|The length of the body is missing
412-precondition-failed|Условие запроса не выполнено: данные уже изменились|A condition failed: the data has already changed
413-payload-too-large|Файл или запрос слишком большой|The file or request is too large
414-uri-too-long|Слишком длинный адрес|The address is too long
415-unsupported-media-type|Сервер не принимает такой формат данных|The server does not accept this data format
416-range-not-satisfiable|Запрошена часть файла, которой нет|The requested part of the file does not exist
417-expectation-failed|Сервер не может выполнить условие Expect|The server cannot meet the Expect condition
418-im-a-teapot|«Я чайник»: шутка из стандарта|“I’m a teapot”: a joke from a standard
421-misdirected-request|Запрос пришел не на тот сервер|The request reached the wrong server
422-unprocessable-entity|Формат верный, но данные не прошли проверку|The format is right but the data failed validation
423-locked|Файл или запись заблокированы|The file or record is locked
424-failed-dependency|Не выполнен запрос, от которого зависит этот|A request this one depends on has failed
426-upgrade-required|Нужен более новый протокол|A newer protocol is required
428-precondition-required|Сервер требует условие в запросе, например If-Match|The server wants a condition such as If-Match
429-too-many-requests|Слишком много запросов, подождите|Too many requests, please wait
431-request-header-fields-too-large|Слишком большие заголовки, часто из-за cookie|The headers are too large, often because of cookies
451-unavailable-for-legal-reasons|Закрыто по требованию закона|Blocked for legal reasons
500-internal-server-error|Ошибка в программе на сервере|An error in the program on the server
501-not-implemented|Сервер не умеет выполнять такой запрос|The server does not support this request
502-bad-gateway|Прокси получил плохой ответ от приложения|The proxy got a bad response from the app
503-service-unavailable|Сервер перегружен или на обслуживании|The server is overloaded or under maintenance
504-gateway-timeout|Прокси не дождался ответа приложения|The proxy ran out of time waiting for the app
505-http-version-not-supported|Сервер не знает эту версию HTTP|The server does not support this HTTP version
507-insufficient-storage|На сервере закончилось место|The server has run out of storage
508-loop-detected|Сервер зациклился|The server detected an infinite loop
511-network-authentication-required|Войдите в сеть Wi-Fi|Sign in to the Wi-Fi network
''')
CNAME = {'uri': 'URI', 'ok': 'OK', 'http': 'HTTP', 'im': "I'm", 'a': 'a', 'non': 'Non'}


def code_name(slug):
    n, *w = slug.split('-')
    t = ' '.join(CNAME.get(x, x.capitalize()) for x in w).replace('Non Authoritative', 'Non-Authoritative').replace('Teapot', 'teapot')
    return n, t


CG = [('1', 'Ход запроса', 'Progress'), ('2', 'Успех', 'Success'), ('3', 'Перенаправление', 'Redirects'), ('4', 'Ошибка в запросе', 'Client errors'), ('5', 'Ошибка на сервере', 'Server errors'), ('x', 'Нестандартные: nginx, Cloudflare', 'Unofficial: nginx, Cloudflare')]
# код | кто отдает | название | RU | EN. Своих страниц на сайте нет, в разметку поиска не входят
ODD = _t('''
419|Laravel|Page Expired|Устарела сессия формы, обновите страницу|The form session expired, reload the page
444|nginx|No Response|nginx закрыл соединение без ответа. Код виден только в журнале|nginx closed the connection without an answer. Seen only in the log
494|nginx|Request Header Too Large|Слишком большие заголовки, часто из-за cookie. Посетитель видит 400|Headers are too large, often because of cookies. The visitor sees 400
495|nginx|SSL Certificate Error|Сертификат клиента не прошел проверку. Посетитель видит 400|The client certificate failed verification. The visitor sees 400
496|nginx|SSL Certificate Required|Клиент не прислал сертификат. Посетитель видит 400|The client sent no certificate. The visitor sees 400
497|nginx|HTTP Request Sent to HTTPS Port|На порт HTTPS пришел запрос без шифрования. Посетитель видит 400|A plain HTTP request reached the HTTPS port. The visitor sees 400
499|nginx|Client Closed Request|Клиент ушел, не дождавшись ответа. Код виден только в журнале|The client left before the answer was ready. Seen only in the log
520|Cloudflare|Unknown Error|Ваш сервер ответил пусто или непонятно|Your server sent an empty or unexpected answer
521|Cloudflare|Web Server Is Down|Ваш сервер отказал в соединении|Your server refused the connection
522|Cloudflare|Connection Timed Out|Не удалось вовремя соединиться с сервером|Connecting to your server timed out
523|Cloudflare|Origin Is Unreachable|До вашего сервера нет маршрута|There is no route to your server
524|Cloudflare|A Timeout Occurred|Соединение есть, но ответ не пришел вовремя|Connected, but the answer did not come in time
525|Cloudflare|SSL Handshake Failed|Не удалось установить TLS с сервером|The TLS handshake with your server failed
526|Cloudflare|Invalid SSL Certificate|Сертификат на вашем сервере не принят|The certificate on your server was rejected
530|Cloudflare|Error 1xxx|Причина в номере 1xxx на странице ошибки|The cause is the 1xxx number on the error page
''')

HG = [('sec', 'Безопасность', 'Security'), ('cache', 'Кеширование', 'Caching'), ('cors', 'CORS: запросы с других сайтов', 'CORS: requests from other sites'), ('resp', 'Ответ сервера', 'Response'), ('req', 'Запрос браузера', 'Request')]
# адрес | группа | RU | EN
HEAD = _t('''
content-security-policy|sec|Откуда странице можно загружать скрипты, стили и картинки|Where the page may load scripts, styles and images from
strict-transport-security|sec|Открывать сайт только по HTTPS|Open the site over HTTPS only
x-frame-options|sec|Можно ли показать страницу внутри чужого сайта|Whether other sites may embed the page
x-content-type-options|sec|Не угадывать тип файла|Do not guess the file type
referrer-policy|sec|Что сообщать другим сайтам о том, откуда пришел посетитель|What to tell other sites about where a visitor came from
permissions-policy|sec|Можно ли странице камеру, микрофон и геолокацию|Whether the page may use the camera, microphone and location
cross-origin-opener-policy|sec|Отделить вкладку от страниц, которые ее открыли|Separate the tab from the pages that opened it
cross-origin-resource-policy|sec|Каким сайтам можно загружать этот файл|Which sites may load this file
x-xss-protection|sec|Старый фильтр XSS, браузеры его убрали|An old XSS filter that browsers have removed
cache-control|cache|Сколько хранить ответ и кому|How long to keep the response and who may do it
etag|cache|Метка версии файла|A version tag of the file
vary|cache|От каких заголовков зависит копия в кеше|Which headers make a separate cached copy
expires|cache|Дата, до которой копия годится|The date until which the copy is fresh
age|cache|Сколько секунд ответ уже лежит в кеше|How many seconds the response has been in a cache
pragma|cache|Старая замена Cache-Control|The old version of Cache-Control
access-control-allow-origin|cors|Какому сайту можно читать ответ|Which site may read the response
access-control-allow-methods|cors|Какие методы разрешены|Which methods are allowed
access-control-allow-headers|cors|Какие заголовки можно передать|Which request headers are allowed
access-control-allow-credentials|cors|Можно ли отправлять cookie|Whether cookies may be sent
access-control-max-age|cors|Сколько помнить разрешение|How long to remember the permission
content-type|resp|Тип файла и кодировка|The file type and encoding
content-length|resp|Размер ответа в байтах|The size of the response in bytes
content-encoding|resp|Чем сжат ответ: gzip, br, zstd|How the response is compressed: gzip, br, zstd
content-disposition|resp|Показать файл или скачать, и под каким именем|Show the file or download it, and under what name
transfer-encoding|resp|Ответ идет частями|The response arrives in chunks
location|resp|Куда перейти при редиректе|Where a redirect leads
set-cookie|resp|Сохранить cookie в браузере|Store a cookie in the browser
last-modified|resp|Когда файл изменили|When the file was changed
retry-after|resp|Когда повторить запрос|When to try again
www-authenticate|resp|Как войти, приходит с кодом 401|How to sign in, sent with code 401
server|resp|Название веб-сервера|The name of the web server
date|resp|Когда сервер отправил ответ|When the server sent the response
connection|resp|Закрыть соединение или оставить|Close the connection or keep it
accept|req|Какие форматы понимает браузер|Which formats the browser understands
accept-encoding|req|Какое сжатие понимает браузер|Which compression the browser understands
accept-language|req|Какой язык предпочитает посетитель|Which language the visitor prefers
authorization|req|Ключ или пароль для входа|A key or password for access
cookie|req|Cookie, которые сайт сохранил раньше|Cookies the site stored earlier
host|req|Какой сайт нужен на этом сервере|Which site on this server is wanted
if-none-match|req|Прислать файл, только если метка другая|Send the file only if the tag differs
if-modified-since|req|Прислать файл, только если он новее|Send the file only if it is newer
origin|req|С какого сайта отправлен запрос|Which site the request came from
range|req|Прислать часть файла|Send part of the file
referer|req|С какой страницы пришел посетитель|Which page the visitor came from
user-agent|req|Какой это браузер или бот|Which browser or bot it is
''')
HNAME = {'etag': 'ETag', 'x-xss-protection': 'X-XSS-Protection', 'www-authenticate': 'WWW-Authenticate'}


def head_name(s):
    return HNAME.get(s) or '-'.join(w.capitalize() for w in s.split('-'))


PG = [('web', 'Сайты', 'Web'), ('mail', 'Почта', 'Email'), ('db', 'Базы данных', 'Databases'), ('adm', 'Удаленный доступ и файлы', 'Remote access and files'), ('net', 'Сеть и VPN', 'Network and VPN'), ('dev', 'Разработка и серверные сервисы', 'Development and server services'), ('media', 'Звонки и игры', 'Calls and games'), ('old', 'Устаревшие', 'Outdated')]
# порт | протокол | сервис | группа | доступ из интернета: o открыт, l по списку адресов, x закрыт, out исходящее | RU | EN
PORTS = _t('''
80|TCP|HTTP|web|o|Сайты без шифрования, обычно ведет на HTTPS|Unencrypted websites, usually redirects to HTTPS
443|TCP, UDP|HTTPS|web|o|Сайты с шифрованием, по UDP работает HTTP/3|Encrypted websites, HTTP/3 uses UDP
8080|TCP|HTTP alt|web|l|Запасной порт для сайта, прокси и Tomcat|A spare port for websites, proxies and Tomcat
8443|TCP|HTTPS alt|web|l|Запасной HTTPS, панели управления|Spare HTTPS, control panels
25|TCP|SMTP|mail|o|Серверы передают почту друг другу|Mail servers pass messages to each other
465|TCP|SMTPS|mail|o|Отправка почты из программы, сразу с шифрованием|Sending mail from an app, encrypted from the start
587|TCP|SMTP Submission|mail|o|Отправка почты из программы, STARTTLS|Sending mail from an app, STARTTLS
993|TCP|IMAPS|mail|o|Чтение почты с шифрованием|Reading mail with encryption
995|TCP|POP3S|mail|o|Скачивание почты с шифрованием|Downloading mail with encryption
143|TCP|IMAP|mail|l|Чтение почты, шифрование через STARTTLS|Reading mail, encryption through STARTTLS
110|TCP|POP3|mail|l|Скачивание почты, шифрование через STLS|Downloading mail, encryption through STLS
3306|TCP|MySQL, MariaDB|db|x|База данных сайтов: WordPress, 1С-Битрикс и другие|The database behind WordPress and many other sites
5432|TCP|PostgreSQL|db|x|База данных приложений и сервисов|A database for apps and services
1433|TCP|MS SQL Server|db|x|База данных Microsoft, часто под 1С|The Microsoft database
1521|TCP|Oracle|db|x|База данных Oracle, прием подключений (listener)|The Oracle database listener
6379|TCP|Redis|db|x|Быстрое хранилище и кеш|A fast store and cache
27017|TCP|MongoDB|db|x|База документов. Без пароля ее быстро находят и стирают|A document database. Without a password it is quickly found and wiped
9200|TCP|Elasticsearch|db|x|Поиск по данным|A search engine
11211|TCP, UDP|Memcached|db|x|Кеш в памяти|An in-memory cache
5984|TCP|CouchDB|db|x|База документов с доступом по HTTP|A document database accessed over HTTP
8086|TCP|InfluxDB|db|x|База для показателей|A metrics database
22|TCP|SSH, SFTP|adm|l|Управление сервером и передача файлов|Server control and file transfer
3389|TCP, UDP|RDP|adm|x|Удаленный рабочий стол Windows|Windows Remote Desktop
5900|TCP|VNC|adm|x|Удаленный экран|A remote screen
445|TCP|SMB|adm|x|Общие папки Windows|Windows shared folders
2049|TCP, UDP|NFS|adm|x|Общие папки Linux|Linux shared folders
389|TCP, UDP|LDAP|adm|x|Каталог пользователей компании|A company user directory
636|TCP|LDAPS|adm|x|Каталог пользователей с шифрованием|A user directory with encryption
22000|TCP, UDP|Syncthing|adm|o|Синхронизация файлов|File sync
8384|TCP|Syncthing GUI|adm|x|Панель Syncthing|The Syncthing panel
53|TCP, UDP|DNS|net|l|Превращает имя сайта в IP-адрес. Всем открывают только сервер своего домена, без рекурсии|Turns a site name into an IP address. Only a server for your own domain is open to all, with recursion off
853|TCP, UDP|DNS over TLS, QUIC|net|l|DNS с шифрованием: по TCP TLS, по UDP QUIC|DNS with encryption: TLS over TCP, QUIC over UDP
123|UDP|NTP|net|l|Точное время|Exact time
67|UDP|DHCP, сервер/DHCP, server|net|x|Раздает адреса в локальной сети|Hands out addresses in a local network
68|UDP|DHCP, клиент/DHCP, client|net|x|Получает адрес в локальной сети|Receives an address in a local network
161|UDP|SNMP|net|x|Показатели сетевых устройств|Metrics of network devices
162|UDP|SNMP Trap|net|x|Сигналы от сетевых устройств|Alerts from network devices
179|TCP|BGP|net|l|Обмен маршрутами между провайдерами|Route exchange between providers
514|UDP|Syslog|net|x|Сбор журналов|Log collection
500|UDP|IPsec IKE|net|o|VPN, обмен ключами|VPN key exchange
4500|UDP|IPsec NAT-T|net|o|VPN через роутер|VPN through a router
1194|UDP, TCP|OpenVPN|net|o|Сервер OpenVPN, чаще по UDP|An OpenVPN server, usually over UDP
51820|UDP|WireGuard|net|o|Сервер WireGuard, только UDP|A WireGuard server, UDP only
1080|TCP|SOCKS|net|x|Прокси для любых программ. Открытым пользуются чужие|A proxy for any program. Strangers will use an open one
3128|TCP|Squid|net|x|Прокси Squid для веб-страниц|The Squid web proxy
1900|UDP|SSDP, UPnP|net|x|Поиск устройств в домашней сети|Finds devices in a home network
5353|UDP|mDNS|net|x|Имена устройств в локальной сети|Device names in a local network
5223|TCP|Apple Push|net|out|Уведомления Apple, исходящее соединение|Apple notifications, an outgoing connection
5228|TCP|Firebase|net|out|Уведомления Android, исходящее соединение|Android notifications, an outgoing connection
3000|TCP|Node.js, Grafana|dev|x|Сайт в разработке или панель Grafana|A site in development or Grafana
5000|TCP|Flask|dev|x|Сайт на Flask, пока его пишут. В macOS порт занимает AirPlay|A Flask site in development. On macOS, AirPlay uses this port
8000|TCP|Django|dev|x|Сайт на Django или простой сервер Python|A Django site or a simple Python server
8888|TCP|Jupyter|dev|x|Блокноты с кодом|Code notebooks
9000|TCP|SonarQube, PHP-FPM|dev|x|Проверка кода или обработка PHP|Code checks or PHP processing
9090|TCP|Prometheus|dev|x|Сбор показателей|Metrics collection
5601|TCP|Kibana|dev|x|Панель Elasticsearch|The Elasticsearch panel
5672|TCP|RabbitMQ|dev|x|Очередь сообщений|A message queue
9092|TCP|Kafka|dev|x|Поток событий|An event stream
4222|TCP|NATS|dev|x|Обмен сообщениями|Messaging
1883|TCP|MQTT|dev|x|Датчики и умный дом, без шифрования|Sensors and smart home, no encryption
8883|TCP|MQTT TLS|dev|l|Датчики и умный дом с шифрованием|Sensors and smart home with encryption
2375|TCP|Docker API|dev|x|Полный доступ к серверу без пароля|Full access to the server with no password
2376|TCP|Docker API, TLS|dev|x|Управление Docker с сертификатом|Docker control with a certificate
6443|TCP|Kubernetes API|dev|l|Управление кластером Kubernetes через kubectl|Kubernetes cluster control through kubectl
2379|TCP|etcd|dev|x|Хранилище Kubernetes|The Kubernetes store
3690|TCP|Subversion|dev|x|Хранилище кода SVN|An SVN code repository
5060|TCP, UDP|SIP|media|l|Звонки через интернет|Internet calls
5061|TCP|SIP TLS|media|l|Звонки с шифрованием|Encrypted calls
3478|UDP, TCP|STUN, TURN|media|o|Помогает видеозвонкам соединиться|Helps video calls connect
25565|TCP|Minecraft Java|media|o|Сервер Minecraft для компьютера|A Minecraft server for computers
19132|UDP|Minecraft Bedrock|media|o|Сервер Minecraft для телефонов и приставок|A Minecraft server for phones and consoles
27015|TCP, UDP|Steam, Source|media|o|Серверы Counter-Strike и других игр на Source|Counter-Strike and other Source game servers
7777|TCP|Terraria|media|o|Сервер Terraria|A Terraria server
21|TCP|FTP|old|x|Передача файлов без шифрования, замена SFTP|Unencrypted file transfer, use SFTP
20|TCP|FTP, данные/FTP, data|old|x|Второй канал FTP|The second FTP channel
23|TCP|Telnet|old|x|Управление без шифрования, замена SSH|Unencrypted control, use SSH
69|UDP|TFTP|old|x|Передача файлов без пароля|File transfer with no password
119|TCP|NNTP|old|x|Группы новостей|Newsgroups
1723|TCP|PPTP|old|x|VPN со слабой защитой, замена WireGuard|A VPN with weak protection, use WireGuard
6667|TCP|IRC|old|x|Чат без шифрования|Unencrypted chat
194|TCP|IRC|old|x|Старый номер для IRC, почти не используется|The old IRC number, hardly used
6697|TCP|IRC TLS|old|l|Чат с шифрованием|Encrypted chat
17|UDP|QOTD|old|x|Цитата дня, используют для атак|Quote of the day, abused in attacks
''')
PPAGE = set('80 443 8080 8443 25 110 143 465 587 993 995 1433 1521 3306 5432 6379 9200 11211 27017 22 3389 5900 53 123 161 1080 1194 3128 389 445 636 2049 3478 5060 9090 25565 21 23 1723'.split())
PREF = set('162 179 194 20 3690 5061 514 51820 6697 67 68'.split())  # у этих портов страница /ports/N

# тип | что делает | EN | пример значения
DNS = _t('''
A|Ведет имя сайта на адрес IPv4|Points a site name to an IPv4 address|203.0.113.10
AAAA|Ведет имя сайта на адрес IPv6|Points a site name to an IPv6 address|2001:db8::10
CNAME|Делает одно имя псевдонимом другого|Makes one name an alias of another|shop.example.net.
MX|Говорит, какой сервер принимает почту|Names the server that receives email|10 mail.example.com.
TXT|Хранит текст: SPF, DKIM, подтверждение домена|Holds text: SPF, DKIM, domain verification|"v=spf1 -all"
NS|Называет DNS-серверы домена|Names the DNS servers of the domain|ns1.example.com.
SOA|Описывает зону: главный сервер, номер версии и сроки|Describes the zone: main server, version number and timers|ns1.example.com. admin.example.com. 2026122801 7200 3600 1209600 3600
CAA|Разрешает выпуск сертификатов только выбранным центрам|Lets only chosen authorities issue certificates|0 issue "letsencrypt.org"
SRV|Называет сервер и порт для сервиса|Names the server and port of a service|10 5 5060 sip.example.com.
PTR|Ведет IP-адрес обратно на имя|Points an IP address back to a name|mail.example.com.
''')

TG = [('access', 'Доступность и блокировки', 'Availability and blocking'), ('mon', 'Мониторинг и сбои', 'Monitoring and incidents'), ('ssl', 'SSL и HTTPS', 'SSL and HTTPS'), ('dns', 'DNS и почта', 'DNS and email'), ('head', 'Заголовки, CORS и CSP', 'Headers, CORS and CSP'), ('speed', 'Скорость и кеш', 'Speed and caching'), ('srv', 'Серверы и базы', 'Servers and databases'), ('sec', 'Защита', 'Protection'), ('dev', 'Kubernetes и выкладка', 'Kubernetes and delivery'), ('ai', 'Приложения с ИИ', 'AI apps'), ('pd', 'Персональные данные, 152-ФЗ', 'Personal data in Russia')]
# адрес после /s/how-to- | группа | RU | EN
HOW = _t('''
check-site-availability-from-russia|access|Как проверить доступность сайта и IP из России|Check website and IP availability from Russia
check-if-site-blocked-in-russia|access|Как узнать, заблокирован ли сайт в России|Check if a website is blocked in Russia
check-domain-in-rkn-registry|access|Как проверить домен в реестре Роскомнадзора|Check a domain in the Roskomnadzor registry
fix-site-works-for-me-not-clients-russia|access|Сайт открывается у меня, но не у клиентов в России|My site works for me but not for clients in Russia
diagnose-cdn-shared-ip-block-russia|access|Сайт заблокирован из-за соседа по IP в CDN|Blocked because of a shared CDN IP
remove-site-from-rkn-registry|access|Как владельцу убрать сайт из реестра Роскомнадзора|Remove your site from the Roskomnadzor registry
monitor-website-uptime|mon|Как бесплатно следить за доступностью сайта|Monitor website uptime for free
monitor-api-uptime|mon|Как следить за доступностью API|Monitor API uptime
monitor-cron-jobs|mon|Как следить за задачами cron|Monitor cron jobs
monitor-slo-sli|mon|Как измерять SLI и SLO|Measure SLI and SLO
setup-prometheus-alerting|mon|Как настроить оповещения Prometheus|Set up Prometheus alerting
setup-prometheus-grafana|mon|Как настроить Prometheus и Grafana|Set up Prometheus and Grafana
setup-opentelemetry|mon|Как настроить OpenTelemetry|Set up OpenTelemetry
setup-structured-logging|mon|Как вести структурированные логи|Set up structured logging
trace-distributed-calls|mon|Как проследить запрос через все сервисы|Set up distributed tracing
run-incident-response|mon|Что делать при сбое: от тревоги до разбора|Incident response: from alert to postmortem
check-ssl-certificate-online|ssl|Как проверить SSL-сертификат сайта|Check a site’s SSL certificate online
fix-ssl-errors|ssl|Как исправить ошибки SSL в браузере|Fix SSL errors in Chrome, Firefox and Safari
install-ssl-nginx|ssl|Как установить SSL на nginx|Install SSL on nginx
renew-lets-encrypt|ssl|Как продлевать Let’s Encrypt автоматически|Renew Let’s Encrypt automatically
setup-letsencrypt-wildcard|ssl|Как получить wildcard-сертификат Let’s Encrypt|Get a Let’s Encrypt wildcard certificate
rotate-ssl-cert|ssl|Как сменить сертификат без простоя|Rotate an SSL certificate with no downtime
generate-csr|ssl|Как создать CSR для сертификата|Generate a CSR for a certificate
migrate-to-https|ssl|Как перейти с HTTP на HTTPS|Migrate from HTTP to HTTPS
fix-mixed-content-warning|ssl|Как исправить Mixed Content|Fix the mixed content error
debug-tls-handshake|ssl|Как разобрать ошибку TLS-соединения|Debug a TLS handshake
setup-ocsp-stapling|ssl|Как включить OCSP Stapling|Enable OCSP stapling
check-dns-records|dns|Как проверить DNS-записи домена|Check DNS records for a domain
check-dnssec|dns|Как проверить DNSSEC|Check DNSSEC for a domain
setup-spf-record|dns|Как настроить SPF|Set up an SPF record
setup-dkim-signing|dns|Как настроить DKIM|Configure DKIM
setup-dmarc-record|dns|Как настроить DMARC|Configure DMARC
check-http-headers|head|Как посмотреть HTTP-заголовки сайта|Inspect a site’s HTTP response headers
check-cors|head|Как проверить заголовки CORS|Check CORS headers of an API
configure-cors|head|Как правильно настроить CORS|Configure CORS correctly
fix-cors-preflight|head|Как исправить ошибку CORS preflight|Fix CORS preflight
configure-csp-headers|head|Как настроить Content-Security-Policy|Configure Content-Security-Policy
set-csp-nonce|head|Как добавить nonce в CSP|Add a nonce to CSP
enable-hsts|head|Как включить HSTS на nginx и Apache|Enable HSTS on nginx and Apache
redirect-www-to-non-www|head|Как сделать редирект с www на адрес без www|Redirect www to non-www
check-website-speed|speed|Как проверить скорость сайта|Check website speed (Core Web Vitals)
measure-web-vitals|speed|Как измерять Web Vitals|Measure Web Vitals
optimize-lcp|speed|Как улучшить LCP|Improve LCP
optimize-ttfb|speed|Как сократить время до первого байта|Reduce time to first byte
enable-brotli|speed|Как включить Brotli в nginx|Enable Brotli in nginx
enable-http2|speed|Как включить HTTP/2|Enable HTTP/2
set-cache-headers|speed|Как настроить заголовки кеша|Configure cache headers
setup-cdn|speed|Как подключить CDN|Connect a CDN
setup-cloudflare-cdn|speed|Как подключить Cloudflare|Set up Cloudflare CDN
debug-nginx-errors|srv|Как разобрать ошибки nginx|Debug nginx errors
setup-reverse-proxy|srv|Как настроить обратный прокси|Set up a reverse proxy
find-open-ports|srv|Как проверить открытые порты|Find open ports on a host
configure-log-rotation|srv|Как настроить logrotate|Configure logrotate
setup-systemd-service|srv|Как создать службу systemd|Create a systemd service
use-docker-compose|srv|Как использовать Docker Compose|Use Docker Compose
backup-postgresql|srv|Как настроить копии PostgreSQL|Set up PostgreSQL backups
fix-slow-queries-postgres|srv|Как ускорить медленные запросы PostgreSQL|Fix slow PostgreSQL queries
tune-postgres-performance|srv|Как настроить PostgreSQL под нагрузку|Tune PostgreSQL performance
setup-redis-cluster|srv|Как настроить Redis Cluster|Set up Redis Cluster
tune-redis-memory|srv|Как настроить память Redis|Tune Redis memory
fix-kafka-consumer-lag|srv|Как убрать отставание Kafka|Fix Kafka consumer lag
harden-ssh|sec|Как защитить SSH|Harden an SSH server
setup-fail2ban|sec|Как настроить Fail2Ban|Configure Fail2Ban
setup-nginx-rate-limit|sec|Как ограничить частоту запросов в nginx|Set up nginx rate limiting
block-country-nginx|sec|Как закрыть сайт для страны в nginx|Block a country in nginx
enable-csrf-protection|sec|Как защитить сайт от CSRF|Protect a site from CSRF
secure-api-keys|sec|Как хранить ключи API|Secure API keys
rotate-secrets|sec|Как менять секреты без простоя|Rotate production secrets
setup-vault-secrets|sec|Как настроить HashiCorp Vault|Set up HashiCorp Vault
setup-oauth2-provider|sec|Как настроить вход по OAuth 2.0|Set up an OAuth 2.0 provider
audit-supply-chain-npm|sec|Как проверить зависимости npm|Audit the npm supply chain
setup-snyk-scanning|sec|Как настроить проверку Snyk|Set up Snyk scanning
setup-sbom-generation|sec|Как составить SBOM|Generate an SBOM
sign-docker-images-cosign|sec|Как подписывать образы Docker|Sign Docker images
setup-k8s-ingress|dev|Как настроить Ingress в Kubernetes|Set up Kubernetes Ingress
migrate-to-kubernetes|dev|Как перейти на Kubernetes|Migrate to Kubernetes
setup-gitops-argocd|dev|Как настроить GitOps с Argo CD|Set up GitOps with Argo CD
setup-ci-cd-github-actions|dev|Как настроить CI/CD в GitHub Actions|Set up CI/CD in GitHub Actions
build-ai-agent-mcp|ai|Как создать ИИ-агента с MCP|Build an AI agent with MCP
build-rag-chatbot|ai|Как создать чат-бота по своим документам (RAG)|Build a RAG chatbot
add-embeddings-search|ai|Как добавить поиск по смыслу|Add semantic search to a site
setup-vector-database|ai|Как развернуть векторную базу|Deploy a vector database
stream-llm-responses|ai|Как показывать ответ модели по мере генерации|Stream LLM responses
cache-llm-calls|ai|Как кешировать запросы к модели|Cache LLM API calls
deploy-llm-serverless|ai|Как запустить модель без своего сервера|Deploy an LLM on serverless
finetune-llm|ai|Как дообучить модель|Fine-tune an LLM
evaluate-llm-quality|ai|Как оценить качество ответов модели|Evaluate LLM quality
monitor-llm-api-latency|ai|Как следить за скоростью API модели|Monitor LLM API latency
set-up-llm-cost-alerts|ai|Как получать тревогу о расходах на модель|Set up LLM cost alerts
set-up-llm-security-monitoring|ai|Как следить за безопасностью модели|Set up LLM security monitoring
detect-prompt-injection|ai|Как обнаружить подмену инструкций|Detect prompt injection
prevent-prompt-injection|ai|Как защитить модель от подмены инструкций|Prevent prompt injection
secure-ai-api-keys|ai|Как защитить ключи к моделям|Secure AI API keys
check-152-fz-compliance|pd|Как проверить сайт на соответствие 152-ФЗ|Check a website against Russian privacy law
add-consent-checkbox-to-forms|pd|Как добавить согласие к форме|Add personal data consent to a form
privacy-policy-for-website|pd|Политика обработки данных на сайте|Privacy policy for a website
file-rkn-notification|pd|Как подать уведомление в Роскомнадзор|File the Roskomnadzor notification
check-rkn-operator-registry|pd|Как найти себя в реестре операторов|Check the personal data operator registry
rkn-inspection|pd|Как проходит проверка Роскомнадзора|How a Roskomnadzor inspection works
152-fz-fines|pd|Штрафы за нарушение 152-ФЗ|Fines for violating 152-FZ
cross-border-data-transfer|pd|Передача данных за границу|Cross-border transfer of personal data
foreign-trackers-russian-site|pd|Зарубежные счетчики на российском сайте|Foreign trackers on a Russian site
delay-yandex-metrika-until-consent|pd|Как включать Метрику только после согласия|Delay Yandex Metrika until consent
website-hosting-russia-152-fz|pd|Хостинг за рубежом и 152-ФЗ|Foreign hosting and 152-FZ
152-fz-for-ip|pd|152-ФЗ для ИП|152-FZ for a sole proprietor
152-fz-for-self-employed|pd|152-ФЗ для самозанятых|152-FZ for the self-employed
152-fz-online-store|pd|Персональные данные в интернет-магазине|Personal data in an online store
152-fz-bitrix-site|pd|152-ФЗ на сайте 1С-Битрикс|152-FZ on a 1C-Bitrix website
152-fz-tilda-site|pd|152-ФЗ на сайте Tilda|152-FZ on a Tilda website
152-fz-vk-lead-forms|pd|Заявки из ВКонтакте и 152-ФЗ|VK lead forms and 152-FZ
''')
