"""Данные четырнадцатой волны: рецепты, термины и ошибки. Адреса страниц и их число сверены с enterno.io 27.12.2026."""

CG = [('db', 'Базы данных', 'Databases'), ('cont', 'Контейнеры и Kubernetes', 'Containers and Kubernetes'), ('web', 'Сайт и веб-серверы', 'Websites and web servers'), ('cloud', 'Облака и CDN', 'Clouds and CDN'),
      ('queue', 'Очереди сообщений', 'Message queues'), ('sec', 'Сертификаты и безопасность', 'Certificates and security'), ('ci', 'Сборка и выкладка', 'Builds and deploys'), ('api', 'Почта, платежи, API', 'Email, payments, APIs'), ('sys', 'Сервер, cron, сеть', 'Server, cron, network'), ('obs', 'Метрики и логи', 'Metrics and logs')]
# адрес | группа | RU | EN | язык кода
COOK = [r.split('|') for r in '''http-uptime-bash|web|Проверка доступности сайта на bash и cron|Check that a website is up with bash and cron|bash
ssl-expiry-python|sec|Сколько дней осталось сертификату, на Python|Days left on an SSL certificate, in Python|python
postgres-replication-lag|db|PostgreSQL: реплика отстает от мастера|PostgreSQL: replica falls behind the primary|sql
python-cron-heartbeat|sys|Cron-задача на Python перестала запускаться|A Python cron job stopped running|python
k8s-deployment-health|cont|Kubernetes: проверка деплоя снаружи кластера|Kubernetes: check a deployment from outside the cluster|yaml
redis-replication-lag|db|Redis: реплика отстает|Redis: replication lag|bash
nginx-5xx-rate-spike|web|nginx: резко выросло число ошибок 5xx|nginx: spike in 5xx errors|bash
docker-container-oom|cont|Docker: контейнеру не хватило памяти|Docker: container killed for lack of memory|bash
email-dmarc-fail|api|DMARC-запись домена рассылок изменилась|DMARC record of a sending domain changed|bash
dns-resolver-timeout|sys|DNS-резолвер перестал отвечать|DNS resolver stopped answering|bash
prometheus-alertmanager-telegram|obs|Alertmanager: тревоги в Telegram|Alertmanager: send alerts to Telegram|yaml
mysql-slow-query-spike|db|MySQL: стало больше медленных запросов|MySQL: more slow queries than usual|bash
cdn-cache-hit-drop|cloud|CDN: из кеша отдается меньше ответов|CDN: cache hit ratio dropped|bash
api-rate-limit-watch|api|Заканчивается лимит запросов к чужому API|Running out of a third-party API quota|python
disk-space-warning|sys|Заканчивается место на диске|Disk is filling up|bash
kafka-consumer-lag|queue|Kafka: обработчик не успевает за очередью|Kafka: consumer cannot keep up|bash
elasticsearch-cluster-health|db|Elasticsearch: кластер стал желтым или красным|Elasticsearch: cluster went yellow or red|bash
rabbitmq-queue-depth|queue|RabbitMQ: очередь растет|RabbitMQ: queue keeps growing|bash
haproxy-backend-health|web|HAProxy: один из серверов выбыл|HAProxy: a backend went down|bash
backup-freshness-check|sys|Резервная копия старше, чем должна быть|The latest backup is too old|bash
mongodb-replica-lag|db|MongoDB: реплика отстает|MongoDB: replication lag|bash
memcached-eviction-rate|db|Memcached: данные вытесняются из кеша|Memcached: too many evictions|bash
nodejs-event-loop-lag|web|Node.js: цикл событий тормозит|Node.js: event loop is lagging|js
apache-5xx-ratio|web|Apache: выросла доля ошибок 5xx|Apache: share of 5xx errors is up|bash
tls-hsts-preload-regression|sec|Заголовок HSTS пропал после выкладки|HSTS header disappeared after a deploy|bash
websocket-disconnect-rate|web|WebSocket: клиенты часто отключаются|WebSocket: clients keep disconnecting|js
dns-zone-transfer-blocked|sec|DNS: чужим запрещено скачать всю зону|DNS: zone transfer is closed to strangers|bash
java-gc-pause-spike|web|Java: сборщик мусора надолго останавливает приложение|Java: long garbage collection pauses|bash
postgres-long-running-query|db|PostgreSQL: запрос выполняется слишком долго|PostgreSQL: a query runs too long|bash
aws-lambda-cold-start-p99|cloud|AWS Lambda: медленный холодный старт|AWS Lambda: slower cold starts|bash
redis-sentinel-failover-watch|db|Redis Sentinel: сменился мастер|Redis Sentinel: the master changed|bash
caddy-cert-renewal-watch|sec|Caddy: сертификат не обновился сам|Caddy: automatic certificate renewal failed|bash
kubernetes-pod-restart-loop|cont|Kubernetes: под постоянно перезапускается|Kubernetes: a pod keeps restarting|bash
cloudflare-worker-error-rate|cloud|Cloudflare Workers: больше ошибок 5xx|Cloudflare Workers: more 5xx errors|bash
nginx-rate-limit-saturation|web|nginx: ограничение запросов срабатывает слишком часто|nginx: rate limit is hit too often|bash
github-actions-cron-stuck|ci|GitHub Actions: задача по расписанию не запустилась|GitHub Actions: a scheduled workflow did not run|yaml
php-fpm-slow-request|web|PHP-FPM: медленные запросы|PHP-FPM: slow requests|bash
stripe-webhook-failure-rate|api|Stripe: вебхуки не доходят|Stripe: webhooks are not delivered|bash
graphql-schema-drift|api|GraphQL: схема изменилась несовместимо|GraphQL: breaking schema change|bash
tomcat-connector-saturation|web|Tomcat: заканчиваются потоки|Tomcat: running out of threads|bash
twilio-sms-delivery-rate|api|Twilio: SMS не доходят|Twilio: SMS messages are not delivered|bash
graylog-elk-ingest-rate|obs|Логи перестали поступать|Logs stopped coming in|bash
cloudfront-error-rate-alert|cloud|CloudFront: больше ошибок 5xx|CloudFront: more 5xx errors|bash
systemd-failed-units-watch|sys|systemd: упала одна из служб|systemd: a service failed|bash
jwt-token-expiry-watch|sec|JWT-токен скоро истечет|A JWT is about to expire|python
github-webhook-signature-mismatch|api|GitHub: подпись вебхука не сходится|GitHub: webhook signature does not match|js
sentry-error-rate-spike|obs|Sentry: ошибок стало больше|Sentry: more errors than usual|bash
smtp-bounce-rate-watch|api|Postfix: письма возвращаются|Postfix: more bounced emails|bash
ntp-time-drift-alert|sys|Часы сервера спешат или отстают|Server clock is drifting|bash
letsencrypt-rate-limit-warning|sec|Let’s Encrypt: близко к лимиту выпусков|Let’s Encrypt: close to the issuance limit|python
mysql-replication-broken|db|MySQL: репликация остановилась|MySQL: replication stopped|bash
fail2ban-ban-spike|sec|fail2ban: резко выросло число блокировок|fail2ban: spike in bans|bash
gitlab-pipeline-stuck|ci|GitLab CI: сборка идет слишком долго|GitLab CI: a pipeline runs too long|bash
opensearch-disk-watermark|db|OpenSearch: диск почти заполнен|OpenSearch: disk is almost full|bash
dynamodb-throttle-rate|cloud|DynamoDB: запросы отклоняются из-за лимита|DynamoDB: requests are throttled|bash
slack-incoming-webhook-down|api|Slack: входящий вебхук не работает|Slack: incoming webhook is broken|bash
redis-memory-fragmentation|db|Redis: память фрагментирована|Redis: memory is fragmented|bash
etcd-leader-flap|cont|etcd: лидер часто меняется|etcd: the leader keeps changing|bash
oauth-callback-error-rate|sec|OAuth: пользователи не могут войти|OAuth: users cannot sign in|bash
stripe-chargeback-spike|api|Stripe: больше оспоренных платежей|Stripe: more chargebacks|bash
kafka-offset-stale|queue|Kafka: обработчик остановился|Kafka: consumer stopped moving|bash
sqs-dlq-growth|queue|Amazon SQS: растет очередь необработанных сообщений|Amazon SQS: the dead-letter queue is growing|bash
prometheus-target-down|obs|Prometheus: источник метрик недоступен|Prometheus: a target is unreachable|bash
otel-collector-dropped-spans|obs|OpenTelemetry Collector теряет данные трассировки|OpenTelemetry Collector drops spans|bash
docker-daemon-dead|cont|Docker: служба зависла|Docker: the daemon hangs|bash
kubelet-not-ready|cont|Kubernetes: узел не готов|Kubernetes: a node is NotReady|bash
s3-5xx-rate|cloud|Amazon S3: больше ошибок 5xx|Amazon S3: more 5xx errors|bash
istio-sidecar-restart|cont|Istio: istio-proxy постоянно перезапускается|Istio: istio-proxy keeps restarting|bash
envoy-upstream-5xx-mismatch|web|Envoy: 5xx отдает прокси, а не приложение|Envoy: the proxy returns 5xx, not the app|bash
logrotate-stuck|sys|logrotate: лог растет без ротации|logrotate: a log grows without rotation|bash
borg-backup-failed|sys|Borg: копия не создалась или устарела|Borg: backup failed or is too old|bash
redis-streams-consumer-lag|queue|Redis Streams: сообщения копятся|Redis Streams: messages pile up|bash
k8s-pvc-pending|cont|Kubernetes: диск не выделяется (PVC Pending)|Kubernetes: volume stuck in Pending|bash
cron-job-skipped|sys|Cron-задача пропустила запуск|A cron job missed its run|bash
postgres-autovacuum-stuck|db|PostgreSQL: autovacuum не справляется|PostgreSQL: autovacuum is stuck|bash
vault-token-expiry-watch|sec|Vault: токен сервиса скоро истечет|Vault: a service token is about to expire|bash
sshd-auth-fail-spike|sec|SSH: подбирают пароль|SSH: spike in failed logins|bash
nginx-cache-hit-ratio-drop|web|nginx: кеш proxy_cache почти не работает|nginx: proxy_cache hit ratio dropped|bash
packet-loss-upstream|sys|Теряются пакеты по пути к серверу|Packet loss on the way to a server|bash
bgp-session-down|sys|BGP: сессия с соседом упала|BGP: a peer session is down|bash
dockerhub-pull-rate-limit|cont|Docker Hub: заканчивается лимит скачиваний|Docker Hub: close to the pull limit|bash
falco-runtime-events-spike|sec|Falco: всплеск подозрительных событий|Falco: spike in suspicious events|bash
alertmanager-pending-stuck|obs|Alertmanager: тревога застряла в ожидании|Alertmanager: an alert is stuck in pending|bash
airflow-dag-sla-miss|queue|Airflow: задача не успела к сроку|Airflow: a DAG missed its deadline|bash
postgres-table-bloat|db|PostgreSQL: таблица разрослась из-за мертвых строк|PostgreSQL: table bloat|bash
k8s-cronjob-suspended|cont|Kubernetes: CronJob приостановлен|Kubernetes: a CronJob is suspended|bash
azure-quota-warning|cloud|Azure: заканчивается квота|Azure: close to a quota|bash
datadog-agent-missing|obs|Datadog: сервер перестал присылать метрики|Datadog: a host stopped reporting|bash
vault-secret-rotation-drift|sec|Vault: секрет давно не меняли|Vault: a secret has not been rotated|bash
mongodb-oplog-window|db|MongoDB: журнал операций хранит слишком мало|MongoDB: the oplog window is shrinking|bash
cassandra-repair-overdue|db|Cassandra: давно не было repair|Cassandra: repair is overdue|bash
argocd-app-drift|ci|Argo CD: приложение разошлось с Git|Argo CD: an app drifted from Git|bash
jenkins-build-queue-stuck|ci|Jenkins: очередь сборок стоит|Jenkins: the build queue is stuck|bash
ecr-pull-failure|cont|Amazon ECR: образы не скачиваются|Amazon ECR: image pulls fail|bash
lighthouse-score-drop|ci|Lighthouse: оценка упала после релиза|Lighthouse: score dropped after a release|bash
webpack-bundle-size-regression|ci|Webpack: сборка стала тяжелее|Webpack: the bundle got bigger|bash
k8s-secret-stale|sec|Kubernetes: Secret давно не меняли|Kubernetes: a Secret has not been rotated|bash
vault-mount-disabled|sec|Vault: хранилище секретов отключено|Vault: a secrets engine disappeared|bash
fastly-purge-slow|cloud|Fastly: кеш очищается слишком долго|Fastly: purge takes too long|bash
gcp-quota-warning|cloud|Google Cloud: заканчивается квота|Google Cloud: close to a quota|bash'''.split('\n')]

GG = [('dns', 'DNS и домены', 'DNS and domains'), ('tls', 'Шифрование и сертификаты', 'Encryption and certificates'), ('http', 'HTTP и API', 'HTTP and APIs'), ('net', 'Сеть и доставка', 'Network and delivery'), ('mail', 'Почта', 'Email'), ('sec', 'Безопасность и вход', 'Security and sign-in'),
      ('ops', 'Мониторинг и эксплуатация', 'Monitoring and operations'), ('k8s', 'Контейнеры и инфраструктура', 'Containers and infrastructure'), ('arch', 'Архитектура', 'Architecture'), ('data', 'Данные', 'Data'), ('front', 'Браузер и фронтенд', 'Browser and front end'), ('seo', 'Поиск', 'Search'), ('ai', 'Искусственный интеллект', 'Artificial intelligence')]
# адрес | тема | термин RU | термин EN | смысл RU | смысл EN
GLOSS = [r.split('|') for r in '''ttl|dns|TTL|TTL|Сколько секунд резолвер помнит DNS-запись|How many seconds a resolver remembers a DNS record
cname-record|dns|CNAME|CNAME|Запись, которая делает одно имя псевдонимом другого|A record that makes one name an alias of another
mx-record|dns|MX|MX|Какой сервер принимает почту домена|Which server accepts mail for a domain
caa-record|dns|CAA|CAA|Кому разрешено выпускать сертификаты для домена|Who may issue certificates for a domain
ptr-record|dns|PTR|PTR|Имя по IP-адресу, обратная запись DNS|The name behind an IP address, reverse DNS
srv-record|dns|SRV|SRV|Адрес и порт, на которых работает служба|The host and port of a service
dnssec|dns|DNSSEC|DNSSEC|Подпись DNS-ответов, чтобы их не подменили|Signed DNS answers that cannot be forged
tld|dns|TLD|TLD|Домен верхнего уровня: .ru, .com, .io|Top-level domain: .com, .org, .io
tls-13|tls|TLS 1.3|TLS 1.3|Текущая версия протокола шифрования сайтов|The current version of the web encryption protocol
sni|tls|SNI|SNI|Имя сайта, которое браузер называет до шифрования|The site name a browser sends before encryption
ocsp|tls|OCSP|OCSP|Проверка, не отозван ли сертификат|Checks whether a certificate was revoked
mtls|tls|mTLS|mTLS|Сертификат показывают обе стороны, а не только сервер|Both sides present a certificate, not only the server
hsts|tls|HSTS|HSTS|Заголовок: открывать сайт только по HTTPS|A header: open this site over HTTPS only
hsts-preload|tls|HSTS preload|HSTS preload|Список сайтов только с HTTPS, встроенный в браузер|A list of HTTPS-only sites built into browsers
http2|http|HTTP/2|HTTP/2|Много запросов в одном соединении|Many requests over one connection
http3|http|HTTP/3|HTTP/3|HTTP поверх QUIC и UDP|HTTP over QUIC and UDP
503-error|http|503 Service Unavailable|503 Service Unavailable|Сервер временно не может ответить|The server cannot answer right now
redirect-chain|http|Цепочка редиректов|Redirect chain|Несколько перенаправлений подряд до нужной страницы|Several redirects in a row before the page
mime-type|http|MIME-тип|MIME type|Обозначение вида файла: text/html, image/png|The label of a file kind: text/html, image/png
cors-preflight|http|CORS preflight|CORS preflight|Запрос OPTIONS, которым браузер спрашивает разрешения|The OPTIONS request a browser sends to ask permission
graphql|http|GraphQL|GraphQL|Язык запросов к API: клиент сам выбирает поля|An API query language where the client picks fields
grpc|http|gRPC|gRPC|Быстрый вызов функций между сервисами|Fast function calls between services
webhook|http|Вебхук|Webhook|Сервис сам присылает запрос, когда что-то случилось|A service sends a request when something happens
webhook-signing|http|Подпись вебхука|Webhook signing|Доказывает, что запрос прислал тот сервис|Proof that the request came from that service
websocket|http|WebSocket|WebSocket|Постоянное соединение, данные идут в обе стороны|A lasting connection with data both ways
sse|http|SSE|SSE|Сервер шлет события браузеру по одному соединению|A server streams events to the browser
idempotency|http|Идемпотентность|Idempotency|Повтор запроса не меняет результат|Repeating a request does not change the result
rate-limiting|http|Ограничение запросов|Rate limiting|Не больше стольких-то запросов от одного клиента|A cap on requests from one client
token-bucket|http|Token bucket|Token bucket|Алгоритм лимита, который допускает короткие всплески|A limit algorithm that allows short bursts
cdn|net|CDN|CDN|Копии сайта на серверах ближе к посетителям|Copies of a site on servers near visitors
anycast|net|Anycast|Anycast|Один IP-адрес у серверов в разных местах|One IP address shared by servers in many places
pop|net|PoP|PoP|Точка присутствия: площадка провайдера или CDN|Point of presence: a provider or CDN site
bgp|net|BGP|BGP|Как провайдеры договариваются о маршрутах|How networks agree on routes
ipv6|net|IPv6|IPv6|Адреса из 128 бит, замена IPv4|128-bit addresses that replace IPv4
mtu|net|MTU|MTU|Наибольший размер пакета в сети|The largest packet a network carries
ntp|net|NTP|NTP|Синхронизация часов по сети|Clock synchronisation over the network
load-balancer|net|Балансировщик нагрузки|Load balancer|Делит запросы между серверами|Splits requests between servers
reverse-proxy|net|Обратный прокси|Reverse proxy|Сервер, который принимает запросы перед приложением|A server that takes requests in front of an app
nginx-vs-apache|net|nginx и Apache|nginx vs Apache|Чем отличаются два веб-сервера|How the two web servers differ
edge-computing|net|Edge computing|Edge computing|Код выполняется на сервере рядом с посетителем|Code runs on a server near the visitor
cloudflare-r2|net|Cloudflare R2|Cloudflare R2|Хранилище файлов без платы за отдачу|File storage with no egress fee
spf|mail|SPF|SPF|С каких серверов домен отправляет почту|Which servers send mail for a domain
dkim|mail|DKIM|DKIM|Подпись письма ключом домена|An email signature made with the domain key
dmarc|mail|DMARC|DMARC|Что делать с письмом, которое не прошло SPF и DKIM|What to do with mail that fails SPF and DKIM
csrf|sec|CSRF|CSRF|Чужой сайт отправляет запрос от имени пользователя|Another site sends a request as the user
xss|sec|XSS|XSS|Чужой скрипт выполняется на вашей странице|A foreign script runs on your page
csp|sec|CSP|CSP|Заголовок: откуда странице можно брать скрипты|A header: where a page may load scripts from
sri|sec|SRI|SRI|Контрольная сумма для скриптов с чужого сервера|A checksum for scripts from another server
ddos|sec|DDoS|DDoS|Атака потоком запросов с множества устройств|An attack that floods a site from many devices
waf|sec|WAF|WAF|Фильтр опасных запросов перед сайтом|A filter for dangerous requests in front of a site
zero-trust|sec|Zero Trust|Zero Trust|Проверять каждый запрос, даже из своей сети|Verify every request, even from inside
jwt|sec|JWT|JWT|Подписанный токен с данными о пользователе|A signed token with user data
jwk|sec|JWK|JWK|Криптографический ключ в формате JSON|A cryptographic key in JSON
oauth2|sec|OAuth 2.0|OAuth 2.0|Доступ к данным без передачи пароля|Access to data without sharing a password
pkce|sec|PKCE|PKCE|Защита входа OAuth от перехвата кода|Protects OAuth sign-in from code interception
refresh-token|sec|Refresh token|Refresh token|Токен, по которому получают новый токен доступа|A token used to get a new access token
webauthn|sec|WebAuthn и passkeys|WebAuthn and passkeys|Вход по отпечатку, лицу или ключу вместо пароля|Sign in with a fingerprint, face or key
cookie-consent-banner|sec|Баннер согласия на cookie|Cookie consent banner|Спрашивает разрешение до установки cookie|Asks permission before setting cookies
heartbeat-monitor|ops|Heartbeat-монитор|Heartbeat monitor|Тревога, если задача не прислала сигнал вовремя|An alert when a job does not report in time
p95-latency|ops|Задержка p95|p95 latency|Быстрее этого времени пришли 95% ответов|95% of responses were faster than this
p99-latency|ops|Задержка p99|p99 latency|Медленнее этого времени только 1% ответов|Only 1% of responses were slower than this
sli-slo|ops|SLI, SLO и SLA|SLI, SLO and SLA|Что измеряем, к чему стремимся, что обещали|What you measure, aim for and promise
sre|ops|SRE|SRE|Подход к надежности сервисов из Google|Google’s approach to reliable services
observability|ops|Наблюдаемость|Observability|По метрикам, логам и трассам видно, что внутри|Metrics, logs and traces show what happens inside
distributed-tracing|ops|Распределенная трассировка|Distributed tracing|Путь одного запроса через все сервисы|The path of one request through all services
log-aggregation|ops|Сбор логов|Log aggregation|Логи всех сервисов в одном месте|Logs of all services in one place
jaeger-tracing|ops|Jaeger|Jaeger|Программа для просмотра трассировок|A tool for viewing traces
opentelemetry|ops|OpenTelemetry|OpenTelemetry|Общий стандарт метрик, логов и трасс|A common standard for metrics, logs and traces
opentelemetry-collector|ops|OpenTelemetry Collector|OpenTelemetry Collector|Принимает телеметрию и пересылает дальше|Receives telemetry and passes it on
finops|ops|FinOps|FinOps|Как управлять расходами на облако|How to manage cloud spending
oci-image|k8s|OCI-образ|OCI image|Стандарт образа контейнера|The container image standard
helm|k8s|Helm|Helm|Установка приложений в Kubernetes пакетами|Installs apps in Kubernetes as packages
kubernetes-operator|k8s|Kubernetes Operator|Kubernetes Operator|Программа, которая сама обслуживает приложение в кластере|Software that runs an app in a cluster for you
argocd|k8s|Argo CD|Argo CD|Держит кластер таким, как описано в Git|Keeps a cluster as described in Git
gitops|k8s|GitOps|GitOps|Состояние системы хранится в Git|The state of a system lives in Git
terraform|k8s|Terraform|Terraform|Серверы и сети описывают кодом|Servers and networks described as code
service-mesh|k8s|Service mesh|Service mesh|Отдельный слой связи между сервисами|A separate layer for service-to-service traffic
istio|k8s|Istio|Istio|Service mesh для Kubernetes|A service mesh for Kubernetes
envoy|k8s|Envoy|Envoy|Прокси, на котором работают многие service mesh|The proxy behind many service meshes
sidecar-pattern|k8s|Sidecar|Sidecar|Вспомогательный контейнер рядом с основным|A helper container next to the main one
serverless-containers|k8s|Контейнеры без серверов|Serverless containers|Запуск образа без управления серверами|Run an image without managing servers
blue-green-deployment|k8s|Blue-green|Blue-green deployment|Две копии системы и переключение между ними|Two copies of a system and a switch between them
canary-release|k8s|Канареечный релиз|Canary release|Новая версия сначала для малой доли людей|A new version for a small share of users first
feature-flags|k8s|Флаги функций|Feature flags|Включить функцию без новой выкладки|Turn a feature on without a deploy
cqrs|arch|CQRS|CQRS|Чтение и запись данных разделены|Reads and writes are separated
event-sourcing|arch|Event sourcing|Event sourcing|Хранят не итог, а все изменения|Store every change, not only the result
event-driven-architecture|arch|Событийная архитектура|Event-driven architecture|Сервисы общаются событиями|Services talk through events
saga|arch|Сага|Saga|Длинная операция из шагов, которые можно отменить|A long operation made of steps you can undo
crdt|arch|CRDT|CRDT|Данные, копии которых сливаются без конфликтов|Data whose copies merge without conflicts
consistent-hashing|arch|Консистентное хеширование|Consistent hashing|Новый сервер забирает лишь часть ключей|A new server takes over only some keys
bloom-filter|arch|Фильтр Блума|Bloom filter|Быстро отвечает «точно нет» или «возможно»|Quickly answers “no” or “maybe”
lru-cache|arch|LRU-кеш|LRU cache|Первым удаляют то, чем давно не пользовались|Drops what was not used for the longest time
rust-web-servers|arch|Веб-фреймворки на Rust|Rust web frameworks|Axum, Actix и другие: чем отличаются|Axum, Actix and others compared
wasi|arch|WASI|WASI|Как WebAssembly работает с файлами и сетью|How WebAssembly reaches files and network
wasm-component-model|arch|Компоненты WebAssembly|WebAssembly Component Model|Модули на разных языках в одной программе|Modules in different languages in one program
avro|data|Apache Avro|Apache Avro|Формат данных по строкам со схемой|A row-based data format with a schema
parquet|data|Apache Parquet|Apache Parquet|Формат данных по столбцам для аналитики|A column format for analytics
iceberg|data|Apache Iceberg|Apache Iceberg|Таблицы поверх файлов в хранилище|Tables on top of files in storage
data-lake|data|Data lake и хранилище данных|Data lake vs data warehouse|Сырые данные против подготовленных|Raw data versus prepared data
dbt|data|dbt|dbt|Подготовка данных запросами SQL|Prepares data with SQL
cdc|data|CDC|CDC|Поток изменений из базы данных|A stream of changes from a database
materialized-view|data|Материализованное представление|Materialized view|Сохраненный результат запроса|A stored query result
core-web-vitals|front|Core Web Vitals|Core Web Vitals|Три показателя Google: LCP, INP и CLS|Three Google metrics: LCP, INP and CLS
service-worker|front|Service worker|Service worker|Скрипт, который работает отдельно от страницы|A script that runs apart from the page
indexeddb|front|IndexedDB|IndexedDB|База данных внутри браузера|A database inside the browser
import-maps|front|Import maps|Import maps|Соответствие имен модулей и адресов|Maps module names to addresses
shadow-dom|front|Shadow DOM|Shadow DOM|Часть страницы со своими стилями|A part of a page with its own styles
islands-architecture|front|Острова|Islands architecture|Скрипты только у интерактивных частей страницы|Scripts only for interactive parts of a page
partial-hydration|front|Частичная гидратация|Partial hydration|Оживляют не всю страницу, а нужные блоки|Only the needed blocks become interactive
streaming-ssr|front|Потоковый SSR|Streaming SSR|Сервер отдает страницу частями|The server sends a page in parts
rsc|front|React Server Components|React Server Components|Компоненты, которые выполняются на сервере|Components that run on the server
server-actions|front|Server Actions|Server Actions|Вызов серверной функции прямо из формы|Call a server function from a form
edge-runtime|front|Edge runtime|Edge runtime|Среда для JavaScript на серверах CDN|A JavaScript runtime on CDN servers
turbopack|front|Turbopack|Turbopack|Сборщик JavaScript от Vercel|A JavaScript bundler by Vercel
view-transitions|front|View Transitions|View Transitions|Плавные переходы между страницами|Smooth transitions between pages
web-streams|front|Web Streams|Web Streams|Обработка данных по мере загрузки|Process data while it loads
webgpu|front|WebGPU|WebGPU|Доступ к видеокарте из браузера|Access to the graphics card from a browser
robots-txt|seo|robots.txt|robots.txt|Что роботам можно обходить на сайте|What crawlers may visit on a site
sitemap-xml|seo|sitemap.xml|sitemap.xml|Список страниц сайта для поисковиков|A list of site pages for search engines
indexnow|seo|IndexNow|IndexNow|Сообщить поисковику о новой странице сразу|Tell search engines about a new page at once
llm|ai|LLM|LLM|Большая языковая модель|Large language model
ai-agent|ai|ИИ-агент|AI agent|Модель, которая сама выполняет шаги задачи|A model that carries out the steps of a task
context-window|ai|Контекстное окно|Context window|Сколько текста модель учитывает за раз|How much text a model considers at once
rag|ai|RAG|RAG|Модель отвечает по найденным документам|A model answers from retrieved documents
fine-tuning|ai|Дообучение|Fine-tuning|Обучить готовую модель на своих примерах|Train a ready model on your examples
quantization|ai|Квантизация|Quantization|Сжать модель, чтобы ей хватило памяти|Shrink a model to fit in memory
moe|ai|MoE|MoE|На каждый запрос работает лишь часть модели|Only part of the model works on each request
transformer|ai|Трансформер|Transformer|Устройство нейросети, на котором стоят LLM|The neural network design behind LLMs
tool-calling|ai|Вызов инструментов|Tool calling|Модель просит программу выполнить функцию|A model asks a program to run a function
prompt-injection|ai|Prompt injection|Prompt injection|Чужой текст меняет поведение модели|Outside text changes what a model does
semantic-search|ai|Поиск по смыслу|Semantic search|Находит по значению, а не по словам|Finds by meaning, not by words
vector-embedding|ai|Эмбеддинг|Embedding|Смысл текста в виде набора чисел|The meaning of text as numbers
vector-database|ai|Векторная база данных|Vector database|Хранит эмбеддинги и ищет похожие|Stores embeddings and finds similar ones
hnsw-index|ai|HNSW|HNSW|Индекс для быстрого поиска похожих векторов|An index for fast similarity search'''.split('\n')]

EG = [('c', 'Chrome, Edge, Яндекс Браузер', 'Chrome and Edge'), ('f', 'Firefox', 'Firefox'), ('l', 'curl, OpenSSL, языки и приложения', 'curl, OpenSSL, languages and apps'), ('p', 'Cloudflare, nginx, Envoy', 'Cloudflare, nginx, Envoy'), ('n', 'DNS и соединение', 'DNS and connection')]
# адрес EN | адрес RU («=» тот же, «-» страницы нет) | место | подпись | причина RU | причина EN | чем узнать в тексте (через «;», если мало подписи)
ERR = [r.split('|') for r in '''err-cert-authority-invalid|=|c|ERR_CERT_AUTHORITY_INVALID|Браузер не знает, кто выпустил сертификат|The browser does not know who issued the certificate|
err-cert-common-name-invalid|=|c|ERR_CERT_COMMON_NAME_INVALID|Сертификат выпущен для другого адреса|The certificate is for another address|no alternative certificate subject name matches;certificate is valid for;hostname mismatch
err-cert-date-invalid|=|c|ERR_CERT_DATE_INVALID|Сертификат истек или часы на устройстве сбились|The certificate expired or the device clock is wrong|certificate is not yet valid
err-cert-invalid|=|c|ERR_CERT_INVALID|Сертификат испорчен или составлен с ошибкой|The certificate is damaged or malformed|
err-cert-revoked|=|c|ERR_CERT_REVOKED|Сертификат отозван тем, кто его выпустил|The issuer revoked the certificate|
err-cert-symantec-legacy|=|c|ERR_CERT_SYMANTEC_LEGACY|Старый сертификат Symantec, ему больше не доверяют|An old Symantec certificate that is no longer trusted|
err-cert-validity-too-long|=|c|ERR_CERT_VALIDITY_TOO_LONG|Срок сертификата длиннее, чем разрешает браузер|The certificate lasts longer than the browser allows|
err-cert-weak-signature-algorithm|=|c|ERR_CERT_WEAK_SIGNATURE_ALGORITHM|Сертификат подписан устаревшим SHA-1 или MD5|The certificate is signed with old SHA-1 or MD5|
net-err-cert-ct-validation-failed|=|c|ERR_CERTIFICATE_TRANSPARENCY_REQUIRED|Сертификата нет в открытых журналах|The certificate is not in public logs|
err-cert-not-in-dns-caa|=|n|CAA|Запись CAA не разрешает выпуск этому центру|The CAA record does not allow this issuer|caa record;caa violation;caa check
hsts-error|=|c|HSTS|Сайт требует HTTPS, обойти ошибку нельзя|The site requires HTTPS, the error cannot be skipped|uses hsts;использует hsts;используется механизм hsts
ssl-mixed-content-fix|mixed-content|c|Mixed content|На странице HTTPS есть файлы по HTTP|An HTTPS page loads files over HTTP|mixed content;смешанное содержимое;смешанный контент
err-ssl-protocol-error|=|c|ERR_SSL_PROTOCOL_ERROR|Сервер ответил не по правилам TLS|The server reply was not valid TLS|
err-ssl-version-or-cipher-mismatch-fix|err-ssl-version-or-cipher-mismatch|c|ERR_SSL_VERSION_OR_CIPHER_MISMATCH|Нет общей версии TLS или шифра|No shared TLS version or cipher|
err-ssl-obsolete-version|=|c|ERR_SSL_OBSOLETE_VERSION|Сервер умеет только TLS 1.0 или 1.1|The server only supports TLS 1.0 or 1.1|
err-ssl-unrecognized-name-alert|=|c|ERR_SSL_UNRECOGNIZED_NAME_ALERT|Сервер не знает этого имени сайта|The server does not know this site name|
err-ssl-unrecognized-name|=|c|ERR_SSL_UNRECOGNIZED_NAME|То же, другой разбор|Same cause, another guide|
err-ssl-key-usage-incompatible|=|c|ERR_SSL_KEY_USAGE_INCOMPATIBLE|Назначение ключа не подходит для сайта|The key usage does not fit a website|
err-ssl-client-auth-signature-failed|=|c|ERR_SSL_CLIENT_AUTH_SIGNATURE_FAILED|Не удалось подписать вход личным сертификатом|Signing with your client certificate failed|
err-ssl-bad-handshake-hash-value|=|c|ERR_SSL_BAD_HANDSHAKE_HASH_VALUE|Данные рукопожатия изменились по дороге|Handshake data changed on the way|
err-ssl-bad-record-mac-alert|=|c|ERR_SSL_BAD_RECORD_MAC_ALERT|Данные испортились по дороге|Data was damaged on the way|
err-ssl-decompression-failure-alert|=|c|ERR_SSL_DECOMPRESSION_FAILURE_ALERT|Не удалось распаковать данные TLS|TLS data could not be unpacked|
err-ssl-ocsp-invalid-response|=|c|ERR_SSL_OCSP_INVALID_RESPONSE|Негодный ответ о статусе сертификата|A bad certificate status response|
err-ssl-pinned-key-not-in-cert-chain|=|c|ERR_SSL_PINNED_KEY_NOT_IN_CERT_CHAIN|Ключ не совпал с закрепленным|The key does not match the pinned one|
err-ssl-server-cert-bad-format|=|c|ERR_SSL_SERVER_CERT_BAD_FORMAT|Сертификат не читается|The certificate cannot be read|
err-ssl-weak-server-ephemeral-dh-key|=|c|ERR_SSL_WEAK_SERVER_EPHEMERAL_DH_KEY|Слишком короткий ключ Диффи-Хеллмана|The Diffie-Hellman key is too short|
err-http2-inadequate-transport-security|=|c|ERR_HTTP2_INADEQUATE_TRANSPORT_SECURITY|Шифр слишком слаб для HTTP/2|The cipher is too weak for HTTP/2|
err-http2-protocol-error-fix|err-http2-protocol-error|c|ERR_HTTP2_PROTOCOL_ERROR|Ошибка в ответе HTTP/2|An error in the HTTP/2 reply|
err-hpack-decoding-failed|=|c|ERR_HPACK_DECODING_FAILED|Не удалось разобрать заголовки HTTP/2|HTTP/2 headers could not be decoded|
err-quic-protocol-error-fix|err-quic-protocol-error|c|ERR_QUIC_PROTOCOL_ERROR|Ошибка в соединении HTTP/3|An error in the HTTP/3 connection|
err-quic-handshake-failed|=|c|ERR_QUIC_HANDSHAKE_FAILED|Не удалось начать соединение HTTP/3|The HTTP/3 connection could not start|
err-too-many-redirects-fix|err-too-many-redirects|c|ERR_TOO_MANY_REDIRECTS|Сайт перенаправляет по кругу|The site redirects in a loop|too many redirects;слишком много перенаправлений;слишком много переадресаций;неправильная переадресация
err-empty-response-fix|err-empty-response|c|ERR_EMPTY_RESPONSE|Сервер закрыл соединение без ответа|The server closed the connection with no reply|
err-incomplete-chunked-encoding|=|c|ERR_INCOMPLETE_CHUNKED_ENCODING|Ответ оборвался на середине|The response was cut off|
net-err-invalid-http-response|=|c|ERR_INVALID_HTTP_RESPONSE|Ответ сервера не похож на HTTP|The server reply is not HTTP|
err-http-response-code-failure|=|c|ERR_HTTP_RESPONSE_CODE_FAILURE|Сервер вернул код ошибки без страницы|The server returned an error code with no page|
err-blocked-by-response|=|c|ERR_BLOCKED_BY_RESPONSE|Заголовок сайта запретил показ|A site header blocked the content|
cors-blocked-by-cors-policy|-|c|Blocked by CORS policy|Сервер не разрешил чтение чужой странице|The server did not allow another site to read it|blocked by cors policy;no 'access-control-allow-origin'
failed-to-fetch|-|c|Failed to fetch|Запрос из скрипта не дошел или закрыт CORS|A script request failed or CORS hid it|failed to fetch
sec-error-unknown-issuer|=|f|SEC_ERROR_UNKNOWN_ISSUER|Firefox не знает, кто выпустил сертификат|Firefox does not know the issuer|
bad-cert-domain|=|f|SSL_ERROR_BAD_CERT_DOMAIN|Сертификат выпущен для другого адреса|The certificate is for another address|
mozilla-pkix-error-self-signed-cert|=|f|MOZILLA_PKIX_ERROR_SELF_SIGNED_CERT|Самоподписанный сертификат|A self-signed certificate|self-signed certificate;self signed certificate;depth_zero_self_signed_cert
mozilla-pkix-error-mitm-detected|=|f|MOZILLA_PKIX_ERROR_MITM_DETECTED|Кто-то на пути подменяет сертификаты|Something on the way replaces certificates|
mozilla-pkix-error-required-tls-feature-missing|=|f|MOZILLA_PKIX_ERROR_REQUIRED_TLS_FEATURE_MISSING|Сертификат требует ответ OCSP, а его нет|The certificate needs an OCSP reply that is missing|
sec-error-expired-issuer-certificate|=|f|SEC_ERROR_EXPIRED_ISSUER_CERTIFICATE|Истек промежуточный сертификат|The intermediate certificate expired|
sec-error-ca-cert-invalid|=|f|SEC_ERROR_CA_CERT_INVALID|Сертификат издателя негоден|The issuer certificate is not valid|
sec-error-inadequate-key-usage|=|f|SEC_ERROR_INADEQUATE_KEY_USAGE|Назначение ключа не подходит|The key usage does not fit|
sec-error-unknown-critical-extension|=|f|SEC_ERROR_UNKNOWN_CRITICAL_EXTENSION|Неизвестное обязательное расширение|An unknown critical extension|
firefox-sec-error-ocsp-old-response|=|f|SEC_ERROR_OCSP_OLD_RESPONSE|Устарел ответ о статусе сертификата|The certificate status response is old|
rx-record-too-long|=|f|SSL_ERROR_RX_RECORD_TOO_LONG|На порту HTTPS отвечает обычный HTTP|Plain HTTP answers on the HTTPS port|
ssl-error-rx-unknown-record-type|=|f|SSL_ERROR_RX_UNKNOWN_RECORD_TYPE|Непонятный ответ вместо TLS|An unknown reply instead of TLS|
ssl-error-no-cypher-overlap|=|f|SSL_ERROR_NO_CYPHER_OVERLAP|Нет общего шифра с сервером|No shared cipher with the server|
ssl-error-no-cipher-overlap|=|f|SSL_ERROR_NO_CIPHER_OVERLAP|То же, другой разбор|Same cause, another guide|
ssl-error-no-renegotiation|=|f|SSL_ERROR_NO_RENEGOTIATION|Сервер не дал изменить параметры соединения|The server refused to renegotiate|
ssl-error-protocol-version-alert|=|f|SSL_ERROR_PROTOCOL_VERSION_ALERT|Сервер отказался от версии TLS|The server refused the TLS version|
firefox-the-connection-was-reset|-|f|The connection was reset|Соединение оборвалось до ответа|The connection broke before a reply|the connection was reset;соединение было сброшено
curl-35-ssl-connect-error|-|l|curl: (35)|Не удалось начать TLS|TLS could not start|curl: (35)
curl-77-cert-file-not-found|=|l|curl: (77)|curl не нашел файл корневых сертификатов|curl cannot read the root certificates file|curl: (77)
curl-28-operation-timed-out|-|l|curl: (28)|Время ожидания вышло|The time limit ran out|curl: (28)
openssl-unable-to-get-local-issuer-certificate|-|l|unable to get local issuer certificate|Издатель сертификата неизвестен программе|The program does not know the issuer|curl: (60);unable_to_get_issuer_cert_locally
openssl-unable-to-verify-the-first-certificate|-|l|unable to verify the first certificate|Сервер не прислал промежуточный сертификат|The server did not send the intermediate|unable_to_verify_leaf_signature
openssl-self-signed-certificate-in-certificate-chain|-|l|self-signed certificate in certificate chain|Корень цепочки не в списке доверенных|The chain root is not trusted|self signed certificate in certificate chain;self_signed_cert_in_chain
openssl-certificate-has-expired|-|l|certificate has expired|Истек один из сертификатов|One of the certificates expired|cert_has_expired
openssl-wrong-version-number|-|l|wrong version number|На порту отвечает не TLS|Something other than TLS answers|ssl3_get_record
ssl-handshake-failed|=|l|SSL handshake failed|Стороны не договорились о TLS|The two sides did not agree on TLS|handshake failed;handshake failure;sslv3 alert handshake
python-ssl-certificate-verify-failed|=|l|CERTIFICATE_VERIFY_FAILED|Python не доверяет сертификату|Python does not trust the certificate|sslcertverificationerror
node-err-tls-cert-altname-invalid|-|l|ERR_TLS_CERT_ALTNAME_INVALID|Node.js: сертификат для другого имени|Node.js: the certificate is for another name|does not match certificate's altnames
java-pkix-path-building|=|l|PKIX path building failed|Java не знает издателя|Java does not know the issuer|unable to find valid certification path
java-sslpeerunverifiedexception|-|l|SSLPeerUnverifiedException|Java не подтвердила имя сервера|Java could not confirm the server name|
go-x509-certificate-signed-by-unknown-authority|-|l|x509: certificate signed by unknown authority|Go, Docker, kubectl: издатель неизвестен|Go, Docker, kubectl: unknown issuer|certificate signed by unknown authority
android-trust-anchor-not-found|=|l|Trust anchor for certification path not found|Android не знает издателя|Android does not know the issuer|certpathvalidatorexception
nsurlerror-server-certificate-untrusted|=|l|NSURLErrorServerCertificateUntrusted|iOS не доверяет сертификату|iOS does not trust the certificate|code=-1202;-1202
schannel-0x80072f7d|=|l|0x80072F7D|Windows не смогла установить TLS|Windows could not set up TLS|0x80072f7d;security_channel_error
epipe|-|l|write EPIPE|Запись в уже закрытое соединение|Writing to a closed connection|epipe;broken pipe
cloudflare-526-invalid-ssl-certificate|-|p|Cloudflare 526|Cloudflare не доверяет сертификату вашего сервера|Cloudflare does not trust your server certificate|error 526;error code 526;error code: 526;invalid ssl certificate
cloudflare-521-web-server-is-down|-|p|Cloudflare 521|Ваш сервер отклонил Cloudflare|Your server refused Cloudflare|error 521;error code 521;error code: 521;web server is down
cloudflare-523-origin-is-unreachable|-|p|Cloudflare 523|До вашего сервера нет маршрута|No route to your server|error 523;error code 523;error code: 523;origin is unreachable
cloudflare-1003-direct-ip-access-not-allowed|-|p|Cloudflare 1003|Открыли IP вместо имени сайта|An IP was opened instead of a name|error 1003;error code: 1003;direct ip access not allowed
cloudflare-1016-origin-dns-error|-|p|Cloudflare 1016|Cloudflare не нашел адрес сервера|Cloudflare cannot find the server address|error 1016;error code: 1016;origin dns error
nginx-no-live-upstreams|-|p|no live upstreams|nginx: не осталось рабочих серверов|nginx: no working servers left|no live upstreams
nginx-upstream-prematurely-closed-connection|-|p|upstream prematurely closed connection|Приложение закрыло соединение до ответа|The app closed the connection before replying|
envoy-no-healthy-upstream|-|p|no healthy upstream|Envoy: нет рабочих серверов|Envoy: no working servers|
envoy-upstream-connect-error|-|p|upstream connect error|Envoy не соединился с приложением|Envoy could not reach the app|disconnect/reset before headers
envoy-upstream-request-timeout|-|p|upstream request timeout|Приложение не ответило вовремя|The app did not answer in time|
dns-nxdomain|-|n|NXDOMAIN|Такого имени в DNS нет|The name does not exist in DNS|err_name_not_resolved;dns_probe_finished_nxdomain;could not resolve host;name or service not known;enotfound
dns-servfail|-|n|SERVFAIL|DNS-сервер не смог ответить|The DNS server could not answer|eai_again;temporary failure in name resolution
err-dns-malformed-response|=|n|ERR_DNS_MALFORMED_RESPONSE|Испорченный ответ DNS|A malformed DNS reply|
err-dns-no-matching-supported-alpn|=|n|ERR_DNS_NO_MATCHING_SUPPORTED_ALPN|Нет подходящего протокола в записи HTTPS|No usable protocol in the HTTPS record|
err-icann-name-collision|=|n|ERR_ICANN_NAME_COLLISION|Внутреннее имя совпало с внешним доменом|An internal name matches a public domain|
getaddrinfo-enotfound|-|n|getaddrinfo ENOTFOUND|Имя сервера не найдено|The host name was not found|enotfound
econnrefused|-|n|ECONNREFUSED|На этом порту никто не отвечает|Nothing listens on this port|err_connection_refused;connection refused
econnreset|-|n|ECONNRESET|Другая сторона оборвала соединение|The other side cut the connection|err_connection_closed;connection reset by peer
err-connection-reset|=|n|ERR_CONNECTION_RESET|Соединение оборвано|The connection was reset|connection reset by peer;соединение сброшено
etimedout|-|n|ETIMEDOUT|Ответа нет, пакеты теряются|No answer, packets are lost|err_connection_timed_out;connection timed out
err-address-unreachable-fix|err-address-unreachable|n|ERR_ADDRESS_UNREACHABLE|До адреса нет маршрута|No route to the address|'''.split('\n')]
