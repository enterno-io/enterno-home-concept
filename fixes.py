"""Инструкции к шагам плана, счетчики итогов и предложение регистрации. Общее для /ssl и всех инструментов.

Вид шага (KIND) говорит, где менять, как применить, кто делает и как откатить. Какой вид у какого шага — STEPS.
"""
import re
from html import escape as e

import build
import limits
from tool_data import P, SUBJ

sm = lambda n: build.ico(n, 'ico ico--sm')
ICONS = ['bell', 'circle-check', 'check', 'arrow-right', 'copy']

SRV = P('Администратор сервера', 'Server administrator')
DOM = P('Тот, у кого доступ к домену', 'Whoever has access to the domain')
DEV = P('Разработчик сайта', 'Site developer')
YOU = P('Вы сами', 'You')
SAFE = P('Откатывать нечего: шаг ничего не меняет на сайте.', 'Nothing to undo: this step changes nothing on the site.')
GIT = P('Верните прежний файл из копии или из git.', 'Restore the previous file from the backup or git.')

# вид: (где открыть, как применить, команда, кто, если что-то пошло не так)
KIND = dict(
    nginx=(P('Скопируйте файл сайта в /root/nginx-backup/ и откройте его. Обычно он лежит в /etc/nginx/sites-enabled/, нужен блок server.', 'Copy the site file to /root/nginx-backup/ and open it. It is usually in /etc/nginx/sites-enabled/, and you need the server block.'),
           P('Проверьте настройку и примените ее без остановки сайта', 'Test the config and apply it without downtime'), 'nginx -t && systemctl reload nginx', SRV,
           P('Верните копию файла и повторите команду применения. Если nginx -t ругается, сайт работает на старой настройке.', 'Restore the backup and run the apply command again. If nginx -t fails, the site keeps running on the old config.')),
    nginxh=(P('Скопируйте nginx.conf и файл сайта в /root/nginx-backup/. Строки до блока server ставьте в блок http, остальные — в server.', 'Copy nginx.conf and the site file to /root/nginx-backup/. Lines above the server block go into the http block, the rest into server.'),
            P('Проверьте настройку и примените ее без остановки сайта', 'Test the config and apply it without downtime'), 'nginx -t && systemctl reload nginx', SRV,
            P('Верните обе копии и повторите команду применения.', 'Restore both backups and run the apply command again.')),
    php=(P('Откройте php.ini. Путь покажет команда php --ini, у PHP-FPM файл может быть свой.', 'Open php.ini. Run php --ini to see its path; PHP-FPM may use its own file.'),
         P('Перезагрузите PHP-FPM, подставив свою версию', 'Reload PHP-FPM, using your version'), 'systemctl reload php8.3-fpm', SRV,
         P('Верните прежнюю строку и снова перезагрузите PHP-FPM.', 'Put the old line back and reload PHP-FPM again.')),
    dns=(P('Откройте панель DNS: у регистратора домена или там, куда указывают его NS-серверы.', 'Open the DNS panel: at your registrar or wherever the domain’s NS servers point.'),
         P('Сохраните. Ответ обновится, когда истечет TTL', 'Save. Answers update once the TTL expires'), '', DOM,
         P('Верните прежнее значение записи. Запишите его до правки.', 'Restore the old value of the record. Write it down before editing.')),
    html=(P('Откройте шаблон страницы в теме сайта. Сначала сделайте копию файла.', 'Open the page template in the site theme. Back up the file first.'),
          P('Выложите файл и сбросьте кеш сайта', 'Deploy the file and clear the site cache'), '', DEV, GIT),
    build=(P('Откройте папку проекта на своем компьютере или на копии сайта.', 'Open the project folder on your computer or on a staging copy.'),
           P('Проверьте страницы на копии сайта, затем выложите', 'Check the pages on a staging copy, then deploy'), '', DEV, GIT),
    file=(P('Откройте этот файл в корне сайта. Если его нет, создайте.', 'Open this file in the site root. Create it if it is missing.'),
          P('Сохраните и откройте файл в браузере: он должен отдаваться без входа', 'Save and open the file in a browser: it must load without a login'), '', DEV,
          P('Верните прежний текст файла.', 'Restore the previous text of the file.')),
    text=(P('Откройте страницу в редакторе сайта.', 'Open the page in your site editor.'),
          P('Сохраните и посмотрите страницу без входа в админку', 'Save and view the page while logged out'), '', P('Редактор сайта', 'Content editor'),
          P('Верните прежний текст: в большинстве CMS есть история правок.', 'Restore the old text: most CMSs keep a revision history.')),
    panel=(P('Войдите в личный кабинет сервиса.', 'Log in to the provider’s control panel.'), '', '', P('Владелец кабинета', 'Account owner'),
           P('Верните прежнее значение в том же разделе кабинета.', 'Set the old value back in the same section.')),
    svc=(P('Подготовьте обращение.', 'Prepare the request.'), '', '', YOU, SAFE),
    sh=(P('Подключитесь к серверу по SSH. Второе подключение держите открытым, пока не проверите результат.', 'Connect to the server over SSH. Keep a second session open until you have verified the result.'),
        '', '', SRV, P('Сделайте снимок сервера до команды: с ним можно вернуться за несколько минут.', 'Take a server snapshot before running it, so you can roll back in minutes.')),
    diag=(P('Подключитесь к серверу по SSH.', 'Connect to the server over SSH.'), '', '', SRV, SAFE),
    sql=(P('Откройте консоль базы данных на сервере.', 'Open the database console on the server.'), '', '', SRV, SAFE),
    pc=(P('Откройте терминал на своем компьютере.', 'Open a terminal on your computer.'), '', '', YOU, SAFE),
    web=(P('Откройте браузер.', 'Open your browser.'), '', '', YOU, SAFE),
    own=(P('Войдите в кабинет Enterno и откройте раздел «Мониторы».', 'Log in to Enterno and open Monitors.'), '', '', YOU, SAFE),
    plan=(P('Заведите общий документ для команды.', 'Create a shared document for the team.'), '', '', YOU, SAFE),
)
STEPS = {
    'ssl': 'nginx diag sh nginx dns',
    'health': 'nginx nginx php nginx php nginx nginx',
    'security': 'nginx php nginx nginx nginx nginx nginx',
    'dns': 'dns pc dns dns dns dns',
    'speed': 'html nginx html build html build build nginxh panel',
    'whois': 'panel panel panel panel pc panel',
    'ping': 'pc pc pc own',
    'seo-audit': 'html nginxh html html html html text file text file file',
    'rkn': 'web diag svc own plan',
    'malware': 'diag web svc nginx panel',
    'broken-links': 'nginx nginx text text text',
    'redirects': 'nginx nginx html nginx',
    'propagation': 'pc web diag dns',
    'port-scanner': 'sh sql sh sh sh',
    'email-check': 'dns svc dns dns dns',
    'spam': 'diag web sh pc panel',
    'ip': 'diag pc nginxh svc',
    'subdomain-enum': 'dns nginx plan dns',
    'http-status': 'diag pc nginx nginx',
    'mx-lookup': 'dns sh diag dns',
    'traceroute': 'pc panel pc',
    'cms': 'sh sh panel html',
    'robots-checker': 'file file file',
    'ai-check': 'file text file html',
    'keywords': 'text text text text',
    'reverse-ip': 'web svc nginx panel',
    'abuse': 'diag diag svc svc',
    'ttl-calc': 'dns dns diag dns',
    'csp': 'nginx nginx html html',
    'asn': 'nginxh pc pc plan',
    'screenshot': 'html html own',
    'tech-detect': 'html sh panel nginx',
    'uptime-calc': 'diag own plan plan',
    'password-generator': 'panel panel html panel',
    'protocol-test': 'nginx sh pc',
    'ip-calc': 'sh panel panel',
    'schema-checker': 'html web panel',
    'api-latency': 'diag pc html',
    'cron-tester': 'sh sh diag plan',
    'har': 'web diag text',
    'cookie': 'php html html own', 'cors': 'nginx nginx pc', 'mixed-content': 'html panel pc nginx', 'email-header': 'panel svc plan',
    'smtp-test': 'pc diag pc', 'dkim': 'dns sh sh dns', 'og-preview': 'html web web', 'jwt': 'web html html',
    'http-compare': 'diag nginx nginx php', 'compare-sites': 'html text html html', 'php2shell': 'sh diag sh', 'nginx2root': 'sh nginx diag nginx',
    'extended': 'web pc nginx html', 'batch': 'diag sh nginx nginx',
    'seo-guard': 'html html html build', 'radar': 'text text text own', 'agency-leads': 'text plan panel text', 'brand-protect': 'text pc dns panel', 'agent-commerce': 'html html pc plan',
    'availability': 'diag panel pc own',
    'heartbeat': 'diag sh sh sh', 'compliance': 'html html html text', 'compliance-152': 'html html web plan', 'ai-visibility': 'text file text web', 'accessibility': 'html html html web', 'attack-surface': 'sh dns sh plan',
    'llms-txt': 'file file file', 'carbon': 'pc html plan', 'downtime-calc': 'own plan plan', 'formatter': 'web pc web',
}
STEPS = {k: v.split() for k, v in STEPS.items()}
# поправки к отдельным шагам, где общего вида мало: where, apply, cmd, who, undo — вместо общих; ins — заголовок пункта с кодом;
# li — свои пункты вместо «где / код / применить» (заголовок, код или текст с «~»); chk — своя проверка
BAK = P('Верните прежнюю строку и примените настройку еще раз.', 'Put the old line back and apply the config again.')
_CAA = dict(ins=P('Добавьте запись', 'Add the record'), apply=P('Сохраните как новую запись. Прежнюю CAA issue не трогайте: она разрешает выпуск вашему центру.', 'Save it as a new record. Leave the existing CAA issue record alone: it lets your CA issue certificates.'),
            undo=P('Удалите только новую запись.', 'Delete only the new record.'))
_ONE = dict(apply=P('Сохраните. DMARC у домена может быть только один: если запись уже есть, измените ее, а не добавляйте вторую.', 'Save. A domain may have only one DMARC record: if it exists, edit it instead of adding a second one.'))
_ROB = dict(where=P('Откройте robots.txt в корне сайта. Сохраните себе прежний текст.', 'Open robots.txt in the site root. Keep a copy of the old text.'),
            apply=P('Сохраните и откройте /robots.txt в браузере: текст должен быть новым', 'Save and open /robots.txt in a browser: you should see the new text'))
_TXT = dict(where=P('Создайте llms.txt в корне сайта.', 'Create llms.txt in the site root.'), undo=P('Удалите файл.', 'Delete the file.'))
_MTA = lambda rec: dict(li=[
    (P('Создайте поддомен mta-sts с сертификатом SSL. На нем положите файл /.well-known/mta-sts.txt, в строке mx — ваши почтовые серверы', 'Create the mta-sts subdomain with an SSL certificate. Put /.well-known/mta-sts.txt on it, with your own mail servers in the mx line'), 'version: STSv1\nmode: testing\nmx: mx.yandex.net\nmax_age: 86400'),
    (P('Когда файл открывается, добавьте запись в панели DNS', 'Once the file opens, add the record in the DNS panel'), rec)],
    who=P('Администратор сервера и тот, у кого доступ к домену', 'Server administrator and whoever has access to the domain'),
    undo=P('Удалите запись _mta-sts. В режиме testing письма не теряются.', 'Delete the _mta-sts record. In testing mode no mail is lost.'))
FIX = {
    ('email-check', 1): dict(where=P('Откройте почтовый ящик, указанный в записи DMARC.', 'Open the mailbox named in the DMARC record.'), ins=P('Найдите в отчетах сервисы, которые пишут от вашего домена, и добавьте свои в SPF или включите им DKIM', 'Find the services in the reports that send for your domain, then add yours to SPF or enable DKIM for them'), undo=P('Верните прежние записи SPF и DKIM. Запишите их до правки.', 'Restore the old SPF and DKIM records. Write them down before editing.')),
    ('ssl', 0): dict(ins=P('Найдите строку Strict-Transport-Security и замените ее на эту. Вторую не добавляйте', 'Find the Strict-Transport-Security line and replace it with this one. Do not add a second line')),
    ('ssl', 4): _CAA, ('dns', 4): _CAA,
    ('dns', 0): _ONE, ('dns', 3): _ONE, ('email-check', 0): _ONE, ('email-check', 2): _ONE, ('mx-lookup', 0): _ONE,
    ('dns', 2): dict(li=[
        (P('Подготовьте второй DNS-сервер в другой сети: перенесите на него зону и проверьте, что он отвечает', 'Prepare a second DNS server on another network: copy the zone to it and check that it answers'), 'dig @198.51.100.53 @H A +short'),
        (P('Только после этого смените адрес ns2 в зоне', 'Only then change the ns2 address in the zone'), 'ns2.@H. 86400 IN A 198.51.100.53'),
        (P('Укажите тот же адрес ns2 у регистратора домена', 'Set the same ns2 address at the domain registrar'), '')],
        undo=P('Верните прежний адрес ns2 в зоне и у регистратора. Старый сервер не выключайте двое суток.', 'Restore the old ns2 address in the zone and at the registrar. Keep the old server running for two days.')),
    ('dns', 5): _MTA('_mta-sts.@H. 3600 IN TXT "v=STSv1; id=20261222"\n_smtp._tls.@H. 3600 IN TXT "v=TLSRPTv1; rua=mailto:tls@@H"'),
    ('email-check', 4): _MTA('_mta-sts.@H.  TXT  "v=STSv1; id=20261223"'),
    ('security', 1): dict(li=[
        (P('Откройте php.ini, путь покажет команда php --ini. Внесите правку', 'Open php.ini, php --ini shows its path. Make the change'), 'session.cookie_samesite = "Lax"'),
        (P('Перезагрузите PHP-FPM, подставив свою версию', 'Reload PHP-FPM, using your version'), 'systemctl reload php8.3-fpm'),
        (P('Если сайт не на PHP, вместо этого добавьте строку в nginx, рядом с proxy_pass, и примените настройку', 'If the site does not run on PHP, add this line in nginx next to proxy_pass instead and apply the config'), 'proxy_cookie_flags sid secure httponly samesite=lax;')]),
    ('redirects', 1): dict(li=[
        (P('Скопируйте файл сайта в /root/nginx-backup/ и откройте его. Обычно он лежит в /etc/nginx/sites-enabled/', 'Copy the site file to /root/nginx-backup/ and open it. It is usually in /etc/nginx/sites-enabled/'), ''),
        (P('Найдите правило, которое добавляет слеш, и смените код', 'Find the rule that adds the slash and change the code'), P('~return 302 замените на return 301. В строке rewrite слово redirect замените на permanent.', '~Replace return 302 with return 301. In a rewrite line replace redirect with permanent.')),
        (P('Проверьте настройку и примените ее без остановки сайта', 'Test the config and apply it without downtime'), 'nginx -t && systemctl reload nginx')]),
    ('redirects', 2): dict(li=[
        (P('Откройте папку проекта и найдите старые адреса', 'Open the project folder and find the old addresses'), "grep -rn 'http://@H' templates/ | head"),
        (P('Замените их на окончательный адрес', 'Replace them with the final address'), 'https://www.@H/'),
        (P('Выложите файлы, сбросьте кеш и обновите карту сайта', 'Deploy the files, clear the cache and update the sitemap'), '')]),
    ('broken-links', 2): dict(ins=P('Удалите ссылку на /akcii/leto или поставьте адрес действующей акции', 'Remove the link to /akcii/leto or point it to a current offer')),
    ('broken-links', 3): dict(ins=P('Замолчавший сайт замените другим источником, удаленную статью — копией из web.archive.org', 'Replace the silent site with another source, and the deleted article with a copy from web.archive.org')),
    ('broken-links', 4): dict(ins=P('В каждой из 8 ссылок поставьте адрес, на который она приводит: он указан в отчете', 'In each of the 8 links put the address it leads to: the report shows it')),
    ('rkn', 0): dict(ins=P('Откройте эту страницу через час и запустите проверку @H еще раз', 'Come back to this page in an hour and check @H again')),
    ('malware', 1): dict(ins=P('По очереди вставьте в форму на этой странице адреса оплаты, входа и корзины', 'Paste the addresses of your payment, login and cart pages into the form on this page, one by one')),
    ('rkn', 3): dict(ins=P('Создайте монитор для https://@H и отправьте тестовое уведомление', 'Create a monitor for https://@H and send a test alert')),
    ('rkn', 2): dict(undo=P('Когда хостинг выдаст адрес, проверьте сайт на нем и только потом меняйте A-запись. Старый адрес сохраните.', 'Once the host gives you an address, test the site on it before changing the A record. Keep the old address.')),
    ('rkn', 4): dict(li=[
        (P('Разверните копию сайта на сервере в России. DNS сейчас не меняйте', 'Deploy a copy of the site on a server in Russia. Do not change DNS now'), ''),
        (P('Проверьте копию, не трогая рабочий сайт', 'Test the copy without touching the live site'), 'curl -sI --resolve @H:443:198.51.100.20 https://@H/'),
        (P('Снизьте TTL действующей A-записи до 300 секунд: переключение займет минуты', 'Lower the TTL of the current A record to 300 seconds, so a switch takes minutes'), ''),
        (P('Сохраните эту запись в документе. В DNS ее ставят, только если сайт заблокируют', 'Keep this record in a document. Put it in DNS only if the site gets blocked'), '@H.  300  IN  A  198.51.100.20')],
        who=SRV, undo=P('Рабочий сайт не затронут. Прежний TTL можно вернуть в любой момент.', 'The live site is untouched. You can restore the old TTL at any time.')),
    ('cms', 0): dict(li=[
        (P('Подключитесь по SSH и перейдите в папку сайта. Копию базы и файлов сохраните вне этой папки, иначе ее сможет скачать любой', 'Connect over SSH and go to the site folder. Save the database and file copies outside it, or anyone could download them'), 'wp db export ~/backup-$(date +%F).sql\ntar czf ~/wp-content-$(date +%F).tgz wp-content'),
        (P('Обновите WordPress и модули', 'Update WordPress and the plugins'), 'wp core update\nwp plugin update --all')],
        undo=P('Распакуйте копию wp-content и загрузите базу командой wp db import.', 'Unpack the wp-content copy and load the database with wp db import.')),
    ('cms', 2): dict(chk=P('В админке, раздел «Здоровье сайта», версия PHP 8.3 или новее', 'In the admin, Site Health shows PHP 8.3 or newer')),
    ('cms', 3): dict(where=P('Откройте functions.php дочерней темы. Сначала сделайте копию файла.', 'Open functions.php of the child theme. Back up the file first.'), ins=P('Добавьте строку в конец файла', 'Add this line at the end of the file')),
    ('speed', 4): dict(ins=P('Уберите прежний код чата и вставьте этот перед </body>, внутри тега script', 'Remove the old chat code and paste this before </body>, inside a script tag')),
    ('speed', 6): dict(ins=P('Уберите галерею из общего файла и подключите ее так', 'Remove the gallery from the shared file and load it like this')),
    ('subdomain-enum', 0): dict(apply=P('Сохраните. Ответ обновится, когда истечет TTL', 'Save. Answers update once the TTL expires'), undo=P('Создайте запись заново с прежним значением. Запишите его до удаления.', 'Create the record again with the old value. Write it down before deleting.')),
    ('subdomain-enum', 1): dict(li=[
        (P('Создайте файл с логином и паролем. Команда спросит пароль', 'Create the login and password file. The command asks for a password'), 'htpasswd -c /etc/nginx/.htpasswd admin'),
        (P('Скопируйте файл сайта в /root/nginx-backup/ и добавьте строки в server для test.@H', 'Copy the site file to /root/nginx-backup/ and add these lines to the server block of test.@H'), 'auth_basic "test";\nauth_basic_user_file /etc/nginx/.htpasswd;'),
        (P('Проверьте настройку и примените ее без остановки сайта', 'Test the config and apply it without downtime'), 'nginx -t && systemctl reload nginx')]),
    ('whois', 4): dict(li=[
        (P('Подключите DNS-хостинг, у которого серверы в разных сетях, и перенесите туда все записи домена', 'Sign up for DNS hosting with servers on different networks and copy all domain records there'), ''),
        (P('Сравните ответы нового и прежнего сервера: они должны совпасть. Имя нового сервера подставьте свое', 'Compare the new and old servers: the answers must match. Use the name of your new server'), 'dig @ns1.new-dns.example @H A @H MX @H TXT +noall +answer\ndig @ns1.@H @H A @H MX @H TXT +noall +answer'),
        (P('Смените NS-серверы в кабинете регистратора. Старые не выключайте двое суток', 'Change the NS servers at the registrar. Keep the old ones running for two days'), '')],
        chk='dig +short NS @H', who=DOM, undo=P('Верните прежние NS у регистратора: старые серверы еще отвечают.', 'Restore the old NS at the registrar: the old servers still answer.')),
    ('robots-checker', 0): _ROB, ('robots-checker', 1): _ROB, ('robots-checker', 2): _ROB, ('ai-check', 0): _ROB, ('ai-check', 2): _TXT,
    ('ip', 2): dict(li=[
        (P('Скопируйте nginx.conf в /root/nginx-backup/. В его блок http добавьте строку', 'Copy nginx.conf to /root/nginx-backup/. Add this line to its http block'), 'limit_req_zone $binary_remote_addr zone=site:10m rate=10r/s;'),
        (P('Скопируйте туда же файл сайта и в его действующий блок server добавьте строку', 'Copy the site file there too and add this line to its existing server block'), 'limit_req zone=site burst=40 nodelay;'),
        (P('Проверьте настройку и примените ее без остановки сайта', 'Test the config and apply it without downtime'), 'nginx -t && systemctl reload nginx')]),
    ('spam', 2): dict(undo=P('Снимите запрет: ufw delete deny out 25/tcp.', 'Remove the rule: ufw delete deny out 25/tcp.'), chk=P('Команда nc -vz -w 5 mx.yandex.net 25 не подключается', 'The command nc -vz -w 5 mx.yandex.net 25 fails to connect')),
    ('port-scanner', 0): dict(undo=P('Верните прежнюю строку bind-address и перезапустите MySQL.', 'Restore the old bind-address line and restart MySQL.')),
    ('port-scanner', 2): dict(undo=P('Через открытое второе подключение верните PasswordAuthentication yes и перезагрузите SSH.', 'In the second open session set PasswordAuthentication yes again and reload SSH.')),
    ('port-scanner', 4): dict(ins=P('Если SSH работает не на порту 22, сначала исправьте первую строку, иначе потеряете вход. Выполните', 'If SSH does not use port 22, fix the first line first or you will lock yourself out. Run'), undo=P('Через открытое второе подключение выполните ufw disable.', 'In the second open session run ufw disable.')),
    ('reverse-ip', 2): dict(where=P('Подходит для своего сервера, не для общего хостинга. Найдите нынешний блок с default_server: grep -rn default_server /etc/nginx/. Скопируйте его файл в /root/nginx-backup/. Не ставьте, если перед сервером балансировщик: он проверяет сервер по IP и сочтет его упавшим.', 'For your own server only, not shared hosting. Find the current default_server block: grep -rn default_server /etc/nginx/. Copy its file to /root/nginx-backup/. Skip this behind a load balancer: it probes the server by IP and would mark it down.'),
        ins=P('Уберите слово default_server у прежнего блока и создайте файл /etc/nginx/conf.d/00-default.conf. Нет IPv6 — удалите строки с [::]. Если у сайтов в listen указан IP, укажите его и здесь', 'Remove the word default_server from the old block and create /etc/nginx/conf.d/00-default.conf. No IPv6? Delete the [::] lines. If your sites use an IP in listen, use it here too'),
        undo=P('Удалите новый файл, верните копию прежнего и примените настройку еще раз. Нужен nginx 1.19.4 или новее.', 'Delete the new file, restore the old one and apply the config again. Requires nginx 1.19.4 or newer.')),
    ('reverse-ip', 3): dict(where=P('Войдите в панель хостинга или почтовой службы.', 'Log in to your hosting or mail service panel.')),
    ('abuse', 2): dict(where=P('Сначала исправьте причину из шагов выше.', 'Fix the cause from the steps above first.')),
    ('abuse', 3): dict(where=P('Откройте https://www.abuseipdb.com/check/203.0.113.10 и нажмите Takedown Request.', 'Open https://www.abuseipdb.com/check/203.0.113.10 and click Takedown Request.'), ins=P('Отправьте текст, дополнив его: что нашли и когда исправили', 'Send this text and add what you found and when you fixed it')),
    ('ttl-calc', 1): dict(ins=P('Поменяйте в SOA последнее число и увеличьте номер зоны. Многие панели ведут SOA сами: тогда напишите в поддержку', 'Change the last SOA number and raise the serial. Many panels manage SOA themselves: then ask support')),
    ('ttl-calc', 3): dict(where=P('Через сутки после переезда откройте панель DNS.', 'A day after the move open the DNS panel.')),
    ('cookie', 1): dict(where=P('Откройте код, который ставит эту cookie. Поиск по setcookie или по ее имени.', 'Open the code that sets this cookie. Search for setcookie or the cookie name.')),
    ('cookie', 2): dict(where=P('Откройте код, который ставит эту cookie. Поиск по setcookie или по ее имени.', 'Open the code that sets this cookie. Search for setcookie or the cookie name.')),
    ('cors', 0): dict(ins=P('Замените строку Access-Control-Allow-Headers в том же location, где остальные заголовки CORS', 'Replace the Access-Control-Allow-Headers line in the location that holds the other CORS headers')),
    ('cors', 1): dict(ins=P('Добавьте в тот же location, рядом с остальными заголовками CORS', 'Add this to the same location, next to the other CORS headers')),
    ('mixed-content', 0): dict(ins=P('Найдите строку с theme.css и замените ее', 'Find the line with theme.css and replace it')),
    ('mixed-content', 1): dict(apply=P('Вставьте новый код в шаблон сайта вместо старого и сбросьте кеш', 'Paste the new code into the site template instead of the old one and clear the cache')),
    ('mixed-content', 3): dict(undo=P('Удалите строку и перезагрузите nginx: браузер снова возьмет адреса как есть.', 'Delete the line and reload nginx: the browser goes back to the addresses as written.')),
    ('http-compare', 0): dict(li=[
        (P('Подключитесь к новому серверу по SSH.', 'Connect to the new server over SSH.'), ''),
        (P('Найдите строку, которая ставит запрет', 'Find the line that sets the ban'), "grep -rn -i 'x-robots-tag' /etc/nginx/"),
        (P('Удалите строку с noindex в найденном файле и примените настройку', 'Delete the noindex line in that file and apply the config'), 'nginx -t && systemctl reload nginx')], undo=BAK),
    ('http-compare', 1): dict(ins=P('Внесите правку. Если страницу отдает PHP, вместо proxy_hide_header напишите fastcgi_hide_header', 'Make the change. If PHP serves the page, write fastcgi_hide_header instead of proxy_hide_header')),
    ('nginx2root', 1): dict(ins=P('Измените все блоки server на этом порту. Версию покажет nginx -v', 'Change every server block on this port. nginx -v shows the version'), cmd='nginx -t && systemctl restart nginx'),
    ('heartbeat', 3): dict(where=P('Откройте список задач командой crontab -e. Сохраните себе прежнюю строку.', 'Open the job list with crontab -e. Keep a copy of the old line.'), ins=P('Замените строку бэкапа на эту. Вместо ТОКЕН вставьте свой', 'Replace the backup line with this one. Put your own token in place of TOKEN'), apply=P('Сохраните файл. Перезапускать cron не нужно', 'Save the file. There is no need to restart cron'), undo=P('Верните прежнюю строку через crontab -e.', 'Put the old line back with crontab -e.')),
    ('compliance', 0): dict(where=P('Откройте шаблон сайта, где подключен счетчик.', 'Open the site template where the tracker is added.'), ins=P('Замените тег счетчика на этот. Включать его будет код из блока «Включение по кнопке» ниже', 'Replace the tracker tag with this one. The code under “Start on click” below will turn it on')),
    ('compliance-152', 0): dict(where=P('Откройте шаблон формы. Сначала сделайте копию файла.', 'Open the form template. Back up the file first.'), ins=P('Добавьте эту галочку перед кнопкой, а старую общую оставьте только для оферты', 'Add this box above the button and keep the old one for the terms only')),
    ('compliance-152', 1): dict(where=P('Откройте шаблон формы звонка.', 'Open the callback form template.'), ins=P('Добавьте строку под кнопкой', 'Add this line under the button')),
    ('compliance-152', 2): dict(ins=P('Откройте реестр операторов и введите ИНН компании', 'Open the operator registry and enter the company number'), who=P('Владелец сайта', 'Site owner')),
    ('accessibility', 0): dict(where=P('Откройте шаблон формы. Сначала сделайте копию файла.', 'Open the form template. Back up the file first.'), ins=P('Добавьте подпись и свяжите ее с полем: for и id должны совпадать', 'Add a label and connect it to the field: for and id must match')),
    ('accessibility', 1): dict(ins=P('Допишите alt: суть картинки или пустые кавычки, если она для украшения', 'Add alt: what the picture shows, or empty quotes if it is decorative')),
    ('accessibility', 2): dict(where=P('Откройте файл стилей. Сначала сделайте его копию.', 'Open the stylesheet. Back it up first.'), ins=P('Замените цвет, имена классов возьмите свои', 'Change the colour, using your own class names')),
    ('availability', 1): dict(where=P('Откройте правила безопасности в кабинете Cloudflare или другой защиты.', 'Open the security rules in Cloudflare or your other protection.'), ins=P('Найдите запрещающее правило с таким условием. Уберите из него нужные страны или выключите правило целиком', 'Find the blocking rule with this condition. Remove the countries you need from it or turn the rule off')),
    ('availability', 3): dict(ins=P('Добавьте монитор сайта @H и отметьте в нем нужные города. Москва есть на любом тарифе, остальные с «Штурмана»', 'Add a monitor for @H and tick the cities you need. Moscow comes with any plan, the others start with Navigator')),
    ('seo-guard', 0): dict(where=P('Откройте шаблон раздела каталога в теме сайта. Сделайте копию файла.', 'Open the catalogue section template in the site theme. Back up the file.'), ins=P('Найдите meta robots с noindex и замените на эту строку. Если запрет ставит модуль SEO, снимите галочку там', 'Find meta robots with noindex and replace it with this line. If an SEO module adds the ban, untick it there')),
    ('seo-guard', 1): dict(ins=P('Замените canonical в шаблоне страницы цен на ее собственный адрес', 'Replace the canonical in the price page template with its own address')),
    ('seo-guard', 2): dict(ins=P('Верните заголовок в шаблон главной вместо обычного блока', 'Put the heading back into the home page template instead of a plain block')),
    ('seo-guard', 3): dict(where=P('Откройте .gitlab-ci.yml в папке проекта. Ключ API положите в переменную ENTERNO_KEY с отметкой Masked.', 'Open .gitlab-ci.yml in the project folder. Store the API key in the ENTERNO_KEY variable marked as Masked.'), ins=P('Добавьте эту задачу в конец файла. Проект @H в Enterno должен уже следить за страницами', 'Add this job at the end of the file. The @H project in Enterno must already be watching pages'), apply=P('Отправьте файл в основную ветку и откройте сборку', 'Push the file to the main branch and open the pipeline'), undo=P('Удалите задачу seo-check из файла: на саму выкладку она не влияет.', 'Remove the seo-check job from the file: it does not affect the deploy itself.')),
    ('radar', 0): dict(where=P('Откройте общий чат или рассылку отдела продаж.', 'Open the sales team chat or mailing list.'), ins=P('Сверьте цены на странице конкурента и отправьте сообщение', 'Check the prices on the competitor’s page and send the message'), apply='', who=P('Маркетолог', 'Marketer'), undo=P('Если цена окажется другой, напишите в тот же чат новую цифру.', 'If the price turns out different, post the right number in the same chat.')),
    ('radar', 1): dict(where=P('Откройте CRM и выберите сделки, где клиент сравнивал вас с другими.', 'Open your CRM and pick deals where the customer compared you with others.'), ins=P('Подставьте свою цену и отправьте письмо тем, кто дал согласие на переписку', 'Put in your price and send the email to those who agreed to be contacted'), apply='', who=P('Менеджер по продажам', 'Sales manager'), undo=P('Откатывать нечего. Не пишите второй раз тем, кто отказался.', 'Nothing to undo. Do not write again to those who refused.')),
    ('radar', 2): dict(where=P('Откройте страницу сравнения в редакторе сайта.', 'Open the comparison page in your site editor.')),
    ('radar', 3): dict(where=P('Войдите в Enterno и откройте раздел «Радар конкурентов».', 'Log in to Enterno and open Competitor radar.')),
    ('agency-leads', 0): dict(where=P('Найдите на сайте компании адрес для деловых предложений.', 'Find the company’s address for business offers on its site.'), ins=P('Подпишитесь своим именем и отправьте одно письмо', 'Sign with your own name and send one email'), apply='', who=P('Вы', 'You'), undo=P('Попросили не писать? Отметьте это в списке и больше не беспокойте.', 'Asked not to write? Mark it in your list and do not contact them again.')),
    ('agency-leads', 1): dict(ins=P('Заполните и приложите ссылку на макет экрана', 'Fill it in and attach a link to the screen mock-up'), who=P('Дизайнер', 'Designer')),
    ('agency-leads', 2): dict(where=P('Войдите в Enterno и откройте раздел «Лиды».', 'Log in to Enterno and open Leads.'), who=P('Вы', 'You'), undo=P('Ссылку можно отозвать в том же разделе.', 'You can revoke the link in the same section.')),
    ('agency-leads', 3): dict(where=P('Откройте прошлое письмо и ответьте в той же переписке.', 'Open your previous email and reply in the same thread.'), apply='', ins=P('Отправьте одно короткое напоминание', 'Send one short reminder'), who=P('Вы', 'You'), undo=P('Откатывать нечего. Второе напоминание не отправляйте.', 'Nothing to undo. Do not send a second reminder.')),
    ('brand-protect', 0): dict(where=P('Подготовьте письмо бухгалтерии, менеджерам и крупным клиентам.', 'Prepare an email to accounting, managers and key customers.'), ins=P('Подставьте свои домены и телефон, отправьте с основного адреса', 'Put in your domains and phone number and send it from your main address'), apply='', who=P('Владелец или директор', 'Owner or director'), undo=P('Если домен окажется честным, напишите, что тревога снята.', 'If the domain turns out to be honest, write that the alarm is off.')),
    ('brand-protect', 1): dict(ins=P('Команда покажет регистратора и адрес для жалоб. Письмо возьмите ниже, в разделе со списком имен', 'The command shows the registrar and the complaint address. Take the letter from the name list section below'), who=P('Юрист или владелец', 'Lawyer or owner')),
    ('brand-protect', 2): dict(ins=P('Добавьте запись и две недели читайте отчеты. Когда все ваши сервисы проходят проверку, смените p=none на p=quarantine', 'Add the record and read the reports for two weeks. Once all your services pass, change p=none to p=quarantine'), undo=P('С p=none письма идут как раньше. Если после p=quarantine что-то пропало, верните p=none.', 'With p=none mail flows as before. If something goes missing after p=quarantine, set p=none again.')),
    ('brand-protect', 3): dict(where=P('Войдите в кабинет регистратора, где куплен основной домен.', 'Log in to the registrar where your main domain is.'), undo=P('Отключите автопродление: через год имя освободится.', 'Turn off auto-renewal: the name is released in a year.')),
    ('agent-commerce', 0): dict(where=P('Откройте шаблон карточки товара. Сделайте копию файла.', 'Open the product page template. Back up the file.'), ins=P('Замените блок Product на этот. Вместо значений подставьте поля товара из базы: цена, код валюты, остаток, артикул', 'Replace the Product block with this one. Use product fields from the database instead of the values: price, currency code, stock, article number')),
    ('agent-commerce', 1): dict(where=P('Откройте тот же шаблон карточки.', 'Open the same product template.'), ins=P('Проверьте, что артикул и производитель берутся из базы, а не вписаны руками', 'Make sure the article number and manufacturer come from the database and are not typed in')),
    ('agent-commerce', 2): dict(ins=P('Замените oslo, bergen и malmo на адреса своих товаров и запустите', 'Replace oslo, bergen and malmo with your product addresses and run it')),
    ('attack-surface', 0): dict(where=P('Подключитесь к серверу базы по SSH. Подставьте адрес сервера сайта вместо 203.0.113.10.', 'Connect to the database server over SSH. Put your web server address in place of 203.0.113.10.'), ins=P('Уберите общий доступ и разрешите только сервер сайта. Если база в Docker, порт закрывают в настройке контейнера: 127.0.0.1:3306:3306', 'Remove public access and allow only the web server. If the database runs in Docker, close the port in the container settings: 127.0.0.1:3306:3306'), undo=P('Верните правило: ufw allow 3306/tcp. Сайт снова подключится, и можно искать причину.', 'Put the rule back: ufw allow 3306/tcp. The site connects again while you look for the cause.')),
    ('attack-surface', 1): dict(undo=P('Создайте запись заново с прежним значением. Запишите его до удаления.', 'Create the record again with the old value. Write it down before deleting.')),
    ('attack-surface', 2): dict(where=P('Проверьте, что вход по ключу уже работает. Второе подключение держите открытым.', 'Make sure key login already works. Keep a second session open.'), ins=P('Создайте файл /etc/ssh/sshd_config.d/00-keys.conf с этими строками. В старых системах (CentOS 7, Ubuntu 18.04) впишите их в начало /etc/ssh/sshd_config', 'Create /etc/ssh/sshd_config.d/00-keys.conf with these lines. On older systems (CentOS 7, Ubuntu 18.04) put them at the top of /etc/ssh/sshd_config'), apply=P('Проверьте и примените. В CentOS и AlmaLinux служба называется sshd', 'Test and apply. On CentOS and AlmaLinux the service is called sshd'), cmd='sshd -t && systemctl reload ssh', undo=P('Удалите этот файл через открытое подключение и повторите команду применения.', 'Delete this file from the open session and run the apply command again.')),
    ('ai-visibility', 0): dict(where=P('Создайте страницу в редакторе сайта.', 'Create a page in your site editor.'), ins=P('Возьмите этот каркас и подставьте свои цифры', 'Use this outline and fill in your own numbers'), undo=P('Снимите страницу с публикации.', 'Unpublish the page.')),
    ('ai-visibility', 2): dict(where=P('Спросите у ИИ, на какие сайты он опирался, и откройте их.', 'Ask the AI which sites it relied on and open them.'), ins=P('Заполните карточку компании одинаково на всех площадках', 'Fill in the company listing the same way everywhere'), apply=P('Дождитесь проверки карточки', 'Wait until the listing is approved'), who=P('Маркетолог', 'Marketer'), undo=P('Карточку можно изменить или удалить в кабинете площадки.', 'You can edit or remove the listing in your account there.')),
    ('ai-visibility', 3): dict(ins=P('Задайте вопрос в новом чате и сохраните ответ', 'Ask the question in a new chat and save the answer')),
    ('extended', 0): dict(where=P('Откройте код, который отправляет заказ.', 'Open the code that sends the order.'), ins=P('Найдите старый адрес и замените http на https', 'Find the old address and replace http with https'), apply=P('Проверьте на копии проекта, затем выложите', 'Test on a copy of the project, then deploy'), who=DEV, undo=GIT),
    ('extended', 2): dict(ins=P('В server с listen 80 замените строку return 301 этими блоками. Если она стоит внутри if (так пишет certbot), уберите и if: иначе блоки не сработают', 'In the server with listen 80 replace the return 301 line with these blocks. If it sits inside an if (certbot writes it that way), remove the if too, or the blocks will not work')),
    ('extended', 3): dict(where=P('Откройте код, который отправляет заказ.', 'Open the code that sends the order.'), apply=P('Проверьте на копии проекта, затем выложите', 'Test on a copy of the project, then deploy')),
    ('formatter', 0): dict(where=P('Откройте код, который печатает заказ.', 'Open the code that prints the order.'), ins=P('Замените печать словаря', 'Replace the plain print'), apply=P('Проверьте на копии проекта, затем выложите', 'Test on a copy of the project, then deploy'), who=P('Разработчик', 'Developer'), undo=P('Верните прежний файл из git.', 'Restore the old file from git.')),
    ('formatter', 2): dict(where=P('Откройте код, который собирает JSON.', 'Open the code that builds the JSON.'), ins=P('Возьмите номер в кавычки', 'Put the id in quotes'), apply=P('Предупредите тех, кто читает этот JSON: тип поля изменился', 'Tell everyone who reads this JSON: the field type changed'), who=P('Разработчик', 'Developer'), undo=P('Верните прежний файл из git.', 'Restore the old file from git.')),
    ('dkim', 1): dict(undo=P('Удалите папку с ключом: пока подпись не включена, почта работает как раньше.', 'Delete the key folder: until signing is on, mail works as before.')),
    ('dkim', 2): dict(undo=P('Уберите строки smtpd_milters и non_smtpd_milters из main.cf и перезагрузите Postfix: письма пойдут без подписи.', 'Remove smtpd_milters and non_smtpd_milters from main.cf and reload Postfix: mail goes out unsigned.')),
    ('cookie', 3): dict(where=P('Войдите в свой аккаунт Enterno и откройте эту страницу.', 'Log in to your Enterno account and open this page.')),
    ('jwt', 1): dict(where=P('Откройте код сайта, который отправляет запросы к API.', 'Open the site code that calls the API.'), apply=P('Выложите код', 'Deploy the code')),
    ('jwt', 2): dict(where=P('Откройте код API, который принимает токен.', 'Open the API code that accepts the token.'), apply=P('Проверьте вход на копии сайта, затем выложите', 'Test sign-in on a staging copy, then deploy')),
    ('csp', 0): dict(ins=P('Добавьте строку рядом с нынешней Content-Security-Policy. Прежнюю не трогайте', 'Add this line next to the current Content-Security-Policy. Leave the old one alone'), undo=P('Удалите новую строку. Режим наблюдения ничего не блокирует, посетители разницы не увидят.', 'Delete the new line. Report mode blocks nothing, visitors see no difference.')),
    ('csp', 1): dict(ins=P('Найдите строку Content-Security-Policy и допишите это перед закрывающей кавычкой', 'Find the Content-Security-Policy line and add this before the closing quote')),
    ('csp', 2): dict(ins=P('Добавьте в начало шаблона, до любого вывода. Наблюдающую строку из nginx уберите: ее заменит эта', 'Add this at the top of the template, before any output. Remove the report-only line from nginx: this one replaces it')),
    ('csp', 3): dict(where=P('Откройте шаблон страницы и файл сайта в nginx. Сохраните копии обоих.', 'Open the page template and the nginx site file. Back up both.'), undo=P('Верните в название заголовка -Report-Only: блокировки сразу прекратятся.', 'Put -Report-Only back into the header name: blocking stops at once.'), who=P('Разработчик и администратор сервера', 'Developer and server administrator')),
    ('asn', 0): dict(where=P('Подключитесь к серверу по SSH. Скопируйте nginx.conf и файл сайта в /root/nginx-backup/.', 'Connect to the server over SSH. Copy nginx.conf and the site file to /root/nginx-backup/.'), ins=P('Первые три части — в блок http. Последние две строки — в тот location, где стоит fastcgi_pass или proxy_pass, чтобы не задеть картинки и стили', 'The first three parts go into http. The last two lines go into the location with fastcgi_pass or proxy_pass, so images and styles are not limited'), undo=P('Удалите добавленные строки и примените настройку еще раз.', 'Delete the added lines and apply the config again.')),
    ('screenshot', 0): dict(ins=P('Добавьте в файл стилей', 'Add this to the stylesheet')),
    ('screenshot', 2): dict(undo=P('Удалите монитор: на сайт он не влияет.', 'Delete the monitor: it does not affect the site.')),
    ('tech-detect', 0): dict(ins=P('Скачайте оба файла с code.jquery.com, положите на сайт и замените ими строку со старой версией', 'Download both files from code.jquery.com, put them on the site and replace the line with the old version')),
    ('tech-detect', 2): dict(undo=P('Верните прежнюю версию PHP в той же панели: данные сайта не меняются.', 'Switch PHP back in the same panel: the site data does not change.')),
    ('password-generator', 2): dict(where=P('Откройте код регистрации и смены пароля. Сначала сделайте копию файла.', 'Open the sign-up and password change code. Back up the file first.'), ins=P('Замените проверку пароля на эту', 'Replace the password check with this')),
    ('api-latency', 0): dict(undo=P('Через час выключите журнал и верните прежний порог из первой команды: SET GLOBAL slow_query_log=0; SET GLOBAL long_query_time=10;', 'After an hour turn the log off and restore the threshold shown by the first command: SET GLOBAL slow_query_log=0; SET GLOBAL long_query_time=10;')),
    ('api-latency', 2): dict(where=P('Откройте код метода, который отдает справочник. Личные данные так не кешируйте.', 'Open the code of an endpoint that returns reference data. Never cache personal data this way.'), ins=P('Добавьте к ответу заголовок', 'Add this response header'), apply=P('Выложите код', 'Deploy the code')),
    ('cron-tester', 0): dict(ins=P('Создайте /opt/shop/backup-run.sh с этим текстом, подставьте адрес сигнала и запускайте из cron его', 'Create /opt/shop/backup-run.sh with this text, put in the signal address and run it from cron'), apply=P('Разрешите запуск файла', 'Make it executable'), cmd='chmod 700 /opt/shop/backup-run.sh', undo=P('Верните в cron прежнюю команду.', 'Put the old command back in cron.')),
    ('cron-tester', 1): dict(ins=P('Откройте crontab -e и замените строку задачи', 'Run crontab -e and replace the job line'), undo=P('Верните прежнюю строку. Список задач заранее сохраните: crontab -l > cron.bak', 'Put the old line back. Save the list first: crontab -l > cron.bak')),
    ('ip-calc', 0): dict(undo=P('Удалите только это правило: ufw delete allow from 192.168.1.0/24 to any port 5432 proto tcp', 'Delete only this rule: ufw delete allow from 192.168.1.0/24 to any port 5432 proto tcp')),
    ('protocol-test', 1): dict(undo=P('Закройте порт: ufw delete allow 443/udp', 'Close the port: ufw delete allow 443/udp')),
    ('uptime-calc', 2): dict(undo=P('Пока договор не подписан, правки можно убрать.', 'Until the contract is signed you can withdraw the changes.')),
    ('health', 0): dict(ins=P('Добавьте строку в location, который отдает страницы, а не картинки и стили', 'Add this line to the location that serves pages, not images and styles')),
}

W = dict(ins=P('Внесите правку', 'Make the change'), run=P('Выполните', 'Run'), do=P('Сделайте', 'Do this'), chk=P('Проверьте результат', 'Verify the result'),
         who=P('Кто делает', 'Who does it'), undo=P('Если что-то пошло не так', 'If something goes wrong'), done=P('Сделано', 'Done'),
         task=P('Скопировать задание', 'Copy as a task'), why=P('Зачем', 'Why'),
         prog=P('Сделано {a} из {b}', 'Done: {a} of {b}'), fin=P('Все шаги отмечены. Проверьте еще раз, чтобы увидеть новый результат.', 'All steps are ticked. Run the check again to see the new result.'),
         again=P('Проверить заново', 'Check again'), keep=P('Отметки хранятся в этом браузере', 'Ticks are saved in this browser'))
RUN = {'sh', 'diag', 'sql', 'pc', 'build'}
CMD = re.compile(r'(curl|dig|openssl|ls|hstspreload|grep|tail|exim|wp|php|nc|ss|ufw|https://|SELECT)(?= |:|/|$)')
t_ = lambda x, i: x[i] if isinstance(x, P) else x


def steps_html(key, n, i, host, h, why, code, chk, pid, copy=None):
    """Шаг n (с нуля): (нумерованная инструкция, кто и как откатить, текст задания). copy(id) — кнопка; без нее (PDF) кнопок нет."""
    kind, fix = STEPS[key][n], FIX.get((key, n), {})
    own = lambda x: t_(x, i).replace('@H', host)
    where, apply_, cmd, who, undo = (own(fix.get(k, x)) for k, x in zip(('where', 'apply', 'cmd', 'who', 'undo'), KIND[kind]))
    chk = own(fix['chk']) if 'chk' in fix else chk
    assert code or 'li' in fix or 'ins' in fix, f'{key} {n}: в шаге нет действия'
    w = {k: v[i] for k, v in W.items()}
    li, txt = [], [f'{h}', f'{w["why"]}: {why}', '']
    box = lambda c, k: f'<div class="code"><pre id="{k}" tabindex="0">{e(c)}</pre></div>{copy(k) if copy else ""}'

    def add(title, body='', plain=''):
        li.append(f'<li><p class="fxs__h">{e(title)}</p>{body}</li>')
        txt.append(f'{len(li)}. {title}' + (f'\n{plain}' if plain else ''))
    for j, (title, body) in enumerate(fix.get('li', ())):
        body = own(body)
        add(own(title), f'<p class="dpl__c">{e(body[1:])}</p>' if body.startswith('~') else box(body, f'{pid}-{j}') if body else '', body.lstrip('~'))
    if 'li' in fix:
        where, code, apply_ = '', '', ''
    if where:
        add(where)
    if not code and 'ins' in fix:
        add(own(fix['ins']))
    if code.startswith('~'):
        add(w['do'], f'<p class="dpl__c">{e(code[1:])}</p>', code[1:])
    elif code:
        parts = code.split('\n---\n')
        for j, c in enumerate(parts):  # вторая часть кода — команда применения
            add(own(fix['ins']) if 'ins' in fix and not j else w['run'] if kind in RUN and (j or not c.startswith('#')) else w['do'] if kind in ('panel', 'web') else w['ins'], box(c, f'{pid}{"abc"[j] if j else ""}'), c)
    if apply_:
        add(apply_, box(cmd, f'{pid}-r') if cmd else '', cmd)
    if chk:
        add(w['chk'], f'<p class="dpl__c">{f"<code>{e(chk)}</code>" if CMD.match(chk) else e(chk)}</p>', chk)
    txt += ['', f'{w["undo"]}: {undo}']
    meta = f'<dl class="fxs__m"><div><dt>{e(w["who"])}</dt><dd>{e(who)}</dd></div><div><dt>{e(w["undo"])}</dt><dd>{e(undo)}</dd></div></dl>'
    return f'<ol class="fxs">{"".join(li)}</ol>', meta, '\n'.join(txt)


# --- счетчики итогов в карточке вердикта ---
TL = (('bad', 'x', P('Исправить', 'To fix')), ('warn', 'alert-triangle', P('Проверить', 'To review')), ('info', 'lightbulb', P('Советы', 'Tips')), ('ok', 'circle-check', P('В порядке', 'Fine')))
PILL = dict(bad=P('Исправить', 'Fix'), warn=P('Проверить', 'Review'), info=P('Совет', 'Tip'), ok=P('В порядке', 'Passed'))
TL_H = P('Итоги проверок', 'Check totals')
SV = (('bad', 'x', 'h', P('Важных правок', 'High priority')), ('warn', 'alert-triangle', 'm', P('Средних', 'Medium')), ('info', 'lightbulb', 'l', P('Желательных', 'Nice to have')))


def tally_html(i, sts, sevs, to='all'):
    """sts — статусы всех проверок; если их нет (Health Score), считаем правки по важности."""
    rows = [(k, a, n[i], sts.count(k)) for k, a, n in TL] if sts else [(k, a, n[i], sevs.count(s)) for k, a, s, n in SV]
    to = to if sts else 'plan'
    li = ''.join(f'<li class="tly__i tly__i--{k if c else "zero"}"><a href="#{to}"{f" data-dck-go=\"{'iss' if k in ('bad', 'warn') else k}\"" if sts and to == "all" and (c or k != "ok") else ""}>{sm(a)}<b>{c}</b><span>{e(n)}</span></a></li>' for k, a, n, c in rows if c or k in ('bad', 'ok'))
    return f'<ul class="tly" aria-label="{e(TL_H[i])}">{li}</ul>'


# --- регистрация: 14 дней «Штурмана» дает продукт (register.php, activateProTrial) ---
O = dict(
    tag=P('Бесплатно', 'Free'), btn=P('Начать бесплатно', 'Start for free'), sub=P('Нужны почта и пароль. Карта не нужна.', 'Email and password. No card needed.'),
    f_h=P('Останется навсегда', 'Yours to keep'), f=(P('10 мониторов, проверка раз в 5 минут', '10 monitors, checked every 5 minutes'), P('Оповещения на почту, в Telegram и другие каналы', 'Alerts by email, Telegram and other channels')),
    p_h=P('14 дней «Штурмана» в подарок', '14 days of Navigator on us'), p=(P('Полный отчет в PDF', 'Full PDF report'), P('Проверка раз в минуту', 'Checks every minute'), P('До 12 точек проверки', 'Up to 12 check locations')),
    n=P('Подарок включится после подтверждения почты. Через 14 дней тариф сам станет бесплатным, списаний не будет.', 'The trial starts once you confirm your email. After 14 days the plan switches to free by itself, with no charges.'),
    try_=P('Открыть на 14 дней бесплатно', 'Unlock free for 14 days'), try_n=P('Входит в 14 дней «Штурмана» после регистрации. Карта не нужна.', 'Included in 14 days of Navigator after sign-up. No card needed.'),
    cmp=P('Сравнить тарифы', 'Compare plans'), mon=P('После регистрации еще и 14 дней «Штурмана» без карты.', 'Sign-up also gives you 14 days of Navigator, no card needed.'),
    fin_own=P('Оставьте сайт под присмотром', 'Keep an eye on your site'), fin_h=P('Оставьте @H под присмотром', 'Keep an eye on @H'), fin_p=P('10 мониторов бесплатно и 14 дней «Штурмана» без карты.', '10 free monitors and 14 days of Navigator, no card needed.'),
)

# тип монитора, который продукт создаст после регистрации: src/monitor-cta.php
MK = dict(http=P('Монитор доступности @H создадим сразу', 'We set up an uptime monitor for @H right away'), dns=P('Монитор DNS-адреса @H создадим сразу', 'We set up a DNS address monitor for @H right away'),
          dns_change=P('Монитор «DNS-изменения» для @H создадим сразу', 'We set up a “DNS changes” monitor for @H right away'),
          ping=P('Монитор пинга @H создадим сразу', 'We set up a ping monitor for @H right away'), ssl=P('Монитор сертификата @H создадим сразу', 'We set up a certificate monitor for @H right away'),
          api=P('Монитор API @H создадим сразу', 'We set up an API monitor for @H right away'),
          visual=P('Визуальный монитор @H создадим сразу', 'We set up a visual monitor for @H right away'),
          domain=P('Напоминания о сроке @H включим сразу', 'We turn on expiry reminders for @H right away'), port=P('Монитор порта создадим сразу, номер порта укажите в нем сами', 'We set up a port monitor right away, you set the port number'))
MK_OWN = {'': P('Монитор сайта: адрес укажете в кабинете', 'A site monitor: you enter the address in your account'), 'cron-tester': P('Heartbeat-монитор для задачи добавите в кабинете', 'Add a heartbeat monitor for the job in your account'),
          'ip-calc': P('Монитор пинга: внешний адрес укажете в кабинете', 'A ping monitor: you enter the public address in your account')}
MTYPE = dict(ssl='ssl', abuse='dns', screenshot='visual', whois='domain', ping='ping', traceroute='ping', ip='ping', dns='dns_change', propagation='dns', spam='dns', **{'ttl-calc': 'dns_change', 'mx-lookup': 'dns', 'email-check': 'dns', 'smtp-test': 'dns', 'dkim': 'dns', 'port-scanner': 'port', 'api-latency': 'api'})
# страницы, где обещание блока #mon включают в кабинете отдельно: здесь это сказано прямо
OF = {
    'health': (None, P('Обычно это случается после релиза или смены хостинга. Включите в кабинете слежение за оценкой, и мы назовем категорию, которая просела.', 'It usually happens after a release or a hosting change. Turn on grade watching in your account and we name the category that dropped.'), None),
    'security': (None, P('Обновили nginx, и защита исчезла. Сайт работает, поэтому никто не замечает. Включите в кабинете слежение за оценкой, и мы назовем пропавшую проверку.', 'You updated nginx and the protection is gone. The site works, so nobody notices. Turn on grade watching in your account and we name the check that failed.'), None),
    'dns': (None, P('Смена NS или MX без вашего ведома означает ошибку или угон домена. Монитор сравнивает записи A, MX и NS и присылает, что было и что стало.', 'A change of NS or MX you did not make means a mistake or a hijack. The monitor compares A, MX and NS records and sends the old and new values.'), None),
    'propagation': (None, P('Добавьте в кабинете монитор «DNS-изменения»: он напишет, если адрес, почта или серверы домена стали другими.', 'Add a “DNS changes” monitor in your account: it writes when the address, mail or name servers change.'), None),
    'email-check': (None, P('Добавьте в кабинете монитор «DNS-изменения» и отметьте MX и TXT: он заметит смену почтового сервера и SPF. DKIM и DMARC он не видит, их перепроверяйте здесь.', 'Add a “DNS changes” monitor in your account and tick MX and TXT: it notices a changed mail server or SPF. It does not see DKIM and DMARC, so recheck those here.'), P('Работает на любом тарифе. Telegram, почта и другие каналы.', 'Works on any plan. Telegram, email and other channels.')),
    'spam': (None, P('Добавьте в кабинете монитор «DNS-изменения» и отметьте MX и TXT: он заметит смену почтового сервера и SPF. На тарифах для бизнеса IP сайтов из мониторов раз в сутки сверяются и со спам-листами.', 'Add a “DNS changes” monitor in your account and tick MX and TXT: it notices a changed mail server or SPF. Business plans also check the IPs of monitored sites against blocklists once a day.'), None),
    'speed': (P('Быстрый сайт полезен, пока он открывается', 'A fast site only helps while it is up'), P('Монитор напишет, если сайт перестал отвечать. Замер скорости по расписанию, раз в 1–5 дней, есть на платных тарифах.', 'The monitor writes when the site stops responding. Scheduled speed tests, every 1–5 days, come with paid plans.'), P('', '')),
    'seo-audit': (P('Узнайте о сбое раньше поисковых роботов', 'Hear about downtime before search bots do'), P('Если сайт долго не отвечает, страницы выпадают из поиска. Монитор напишет, когда сайт перестал открываться.', 'If a site stays down, its pages drop out of search. The monitor writes when the site stops opening.'), P('Контроль SEO-регрессий настраивают отдельно.', 'SEO Guard is set up separately.')),
    'robots-checker': (P('Робот придет, а сайт не открывается', 'A bot arrives and the site is down'), P('Монитор напишет, если сайт перестал отвечать. Для самого robots.txt добавьте в кабинете второй монитор.', 'The monitor writes when the site stops responding. Add a second monitor for robots.txt itself in your account.'), None),
}


def o_(k, i, host):
    v = O[k]
    return v[i].replace('@H', host) if isinstance(v, P) else [x[i].replace('@H', host) for x in v]


def offer_html(key, i, host, h, p, note, reg, new):
    g = lambda k: o_(k, i, host)
    h, p, note = (t_(b, i) if b else a for a, b in zip((h, p, note), OF.get(key, (None,) * 3)))
    own = key in SUBJ  # инструмент без домена: адрес сайта человек укажет сам
    more = {'f': [MK_OWN.get(key, MK_OWN[''])[i] if own else MK[MTYPE.get(key, 'http')][i].replace('@H', host)], 'p': []}
    ul = lambda k: '<ul>' + ''.join(f'<li>{sm("check")}<span>{e(x)}</span></li>' for x in g(k) + more[k]) + '</ul>'
    return f'''<section class="frame ofr v-res a-guest" id="offer" aria-labelledby="of-h"><div class="ofr__t"><h3 id="of-h">{e(h)}</h3><p>{e(p)}</p><a class="btn btn--primary btn--lg" href="{reg}"{"" if own else f' data-m="{host}"'}>{sm("bell")}<span>{e(g("btn"))}</span></a><p class="ofr__s">{e(g("sub"))}</p><p class="tag tag--new">{e(new)}</p></div>
    <div class="ofr__c"><div><h4>{e(g("f_h"))}</h4>{ul("f")}</div><div class="ofr__p"><h4>{e(g("p_h"))}</h4>{ul("p")}</div><p class="ofr__n">{e(note)} {e(g("n"))}</p></div></section>'''


# бесплатный тариф: ближайший платный шаг с числами этого инструмента — limits.strip()
UP = (P('Проверяйте сайт каждую минуту', 'Check your site every minute'), P('На бесплатном тарифе мониторы проверяют раз в 5 минут, на «Штурмане» — раз в минуту и до 12 точек.', 'On the free plan monitors check every 5 minutes. Navigator checks every minute, from up to 12 locations.'), P('Сравнить тарифы', 'Compare plans'))


def strip_html(key, i, host, h, p, reg, pricing):
    """Короткое предложение прямо в карточке результата: полное (#offer) стоит на несколько экранов ниже."""
    h, p = (t_(b, i) if b else a for a, b in zip((h, p), OF.get(key, (None,) * 3)))
    m = '' if key in SUBJ else f' data-m="{host}"'
    row = lambda c, h, p, n, a: f'<div class="sbs {c}">{sm("bell")}<p><b>{e(h)}</b><span>{e(p)}</span>{f"<small>{e(n)}</small>" if n else ""}</p>{a}</div>'
    return limits.left(key, i) + row('a-guest', h, p, o_('fin_p', i, host), f'<a class="btn btn--primary btn--sm" href="{reg}"{m}>{e(o_("btn", i, host))}</a>') + \
        row('a-free', *limits.strip(key, i), '', f'<a class="btn btn--ghost btn--sm" href="{pricing}">{e(t_(UP[2], i))}</a>')


def unlock_html(i, host, reg, pricing):
    """Замок для гостя: пробный период вместо сравнения тарифов."""
    g = lambda k: o_(k, i, '')
    return f'<div class="a-guest unl"><p class="unl__b"><a class="btn btn--primary" href="{reg}"{f' data-m="{host}"' if host else ""}>{e(g("try_"))}</a><a class="btn btn--ghost" href="{pricing}">{e(g("cmp"))}</a></p><p class="unl__n">{e(g("try_n"))}</p></div>'
