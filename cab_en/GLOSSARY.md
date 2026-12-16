# EN-версия кабинета enterno.io — правила перевода

Продукт: enterno.io — мониторинг сайтов (uptime, SSL, домены, DNS), инциденты, оповещения, статус-страницы, AI-разбор сбоев.
Это клиентский кабинет (dashboard) для англоязычного пользователя. Тон: короткий, ясный, как Linear / Better Stack / Stripe.
Sentence case в заголовках и кнопках («Add monitor», не «Add Monitor»). Кнопки — глагол + объект.

## Формат
- Возвращать JSON-объект `{"русский ключ": "English"}` — ключи байт в байт как в задании.
- НИКОГДА не использовать ASCII-кавычки `'` и `"` в переводе. Апостроф — `’` (don’t, you’re), кавычки — `“ ”`.
  Русские «ёлочки» → “ ” (или убрать, если в английском кавычки не нужны: «Штурман» → Navigator).
- Сохранять HTML-теги, атрибуты, `&nbsp;`, переносы `\n`, плейсхолдеры, ведущие/хвостовые пробелы во фрагментах-кусках
  (фрагмент — часть фразы между тегами: переводить так, чтобы целая фраза читалась по-английски; контекст в `ctx`, сам фрагмент в `[[…]]`).
- Нельзя ничего добавлять от себя: ни новых фактов, ни обещаний. Слово «Новое» (метка функции, которой нет в продукте) → “New”.
- «Данные вымышленные» → “Sample data”. «Демо: …» в уведомлениях → “Demo: …”.
- Числа: десятичная точка (0,8 с → 0.8 s), тысячи через запятую (1 500 → 1,500). Даты дд.мм.гггг и дд.мм НЕ менять
  (продукт показывает так на обоих языках). Время 22:41 не менять. «МСК» → “Moscow time” (UTC+3).
- Единицы: мс → ms, с → s, мин → min, ч → h, дн./дней → days, в мес. → /mo, в сутки → /day, КБ → KB.
- Падежные формы для плюрала в JS (например `'поле'`, `'поля'`, `'полей'`): единственное число → singular, остальные → plural
  (`field`, `fields`, `fields`).

## Тарифы и деньги (из кода продукта, EN-цены в долларах)
| RU | EN |
|---|---|
| Разведчик | Scout (free) |
| Следопыт | Explorer |
| Пионер | Pioneer |
| Штурман | Navigator |
| Капитан | Captain |
| Командующий | Commander |
| 0 ₽ | $0 |
| 299 ₽ (Следопыт, в месяц) | $3 |
| 490 ₽ (Пионер, в месяц) | $9 |
| 1 490 ₽ (Штурман, в месяц) | $19 |
| 3 990 ₽ (Капитан, в месяц) | $49 |
| год: 4 116 / 12 516 / 33 516 ₽ | $91 / $193 / $499 per year (годовая скидка в EN ≈15%, не 30%) |
| скидка 30% на 3 месяца, 1 043 ₽ вместо 1 490 ₽ | 30% off for 3 months, $13.30 instead of $19 |
| дополнения 490 / 1 990 / 6 990 ₽ в месяц | $9 / $29 / $89 per month |
| средний чек 2 600 ₽, под угрозой 31 000 ₽ | average order $35, $420 at risk |
| прочие суммы в ₽ | пересчитать ≈ 1 $ = 75 ₽ и округлить |
«с тарифа «Капитан»» → “Captain plan and up” / “from the Captain plan”. «Пробный «Штурман»» → “Navigator trial”.

## Оплата, право, локальные сервисы
- Карта (Робокасса/ЮKassa) → “Card”; в EN-продукте карта списывается в рублях по курсу: можно писать “Card (charged in RUB at the current rate)”, если речь о способе оплаты.
- Криптовалюта CryptoCloud — оставить “Cryptocurrency (CryptoCloud)”.
- «Счет для юрлица», «закрывающие документы в ЭДО» → “Invoice for a company”, “closing documents via EDI”.
  ИНН → “Tax ID (INN)”, КПП → “KPP”, ОГРН → “OGRN”, БИК → “BIC”, р/с → “account no.”, «ИП» → “sole proprietor”, «организация» → “company”.
- 152-ФЗ → “privacy law” / “Privacy compliance” (раздел «Соответствие 152-ФЗ» → “Privacy compliance”); «закон о персональных данных» → “personal data law”; ПДн → “personal data”.
- AI-разбор: в EN работает через OpenAI (ChatGPT API) и только после согласия. YandexGPT в списке нейросетей AI-видимости оставить как есть; «Алиса» → “Alice (Yandex)”; GigaChat, DeepSeek, Perplexity — как есть.
- Яндекс Метрика → “Yandex Metrica”; Битрикс24 → “Bitrix24”; MAX (мессенджер) → “MAX”; Telegram, Slack, Discord и пр. — как есть.
- ЭДО → EDI; Госуслуги → не встречается.

## Демо-данные
- Магазин «Ромашка», «Ромашка, интернет-магазин» → “Daisyfield”, “Daisyfield online store”. «ромашка» в поисковых запросах → “daisyfield”.
- Имена: Анна → Anna, Борис → Boris, Мария → Maria, Дмитрий → Dmitry, Игорь → Igor, Олег → Oleg, Елена → Elena, Сергей → Sergey и т. п. (латиницей, без перевода).
  Инициалы аватаров: «А» → “A”, «Б» → “B”, «Р» → “D” (Daisyfield), «Л» → “P” (Personal).
- Города: Москва → Moscow, Казань → Kazan, Санкт-Петербург → St Petersburg, Франкфурт → Frankfurt и т. д.
- Теги мониторов: «критично» → “critical”, «ночь» → “night”, «магазин» → “store”, «оплата» → “payments”.
- Домены (*.ru) не трогать — их заменит сборка.

## Термины интерфейса
| RU | EN |
|---|---|
| Кабинет | Dashboard (в тексте — “your account” где уместно) |
| Обзор | Overview |
| Монитор / мониторы | Monitor / monitors |
| Добавить монитор | Add monitor |
| Инцидент | Incident |
| Сбой | Outage (сайт лежит) / failure (проверка не прошла) |
| Тревога (оповещение о сбое) | Alert |
| Уведомления (раздел каналов) | Notifications |
| Канал уведомлений | Notification channel |
| Правила оповещений | Alert rules |
| Эскалация | Escalation |
| Дежурный, дежурства | On-call, on-call schedule |
| Сроки и наблюдения | Expiry & watch |
| Статус-страница | Status page |
| Бейджи статуса | Status badges |
| Отчеты и SLA | Reports & SLA |
| AI-помощник | AI assistant |
| AI-разбор сбоя | AI incident analysis |
| Команда | Team |
| Роль: Владелец / Администратор / Инженер / Наблюдатель / Плательщик | Owner / Admin / Engineer / Viewer / Billing |
| Тариф | Plan |
| Тариф и оплата | Plan & billing |
| Пробный период | Trial |
| Продлить / Продление | Renew / renewal |
| Отмена продления | Cancel renewal |
| Рефералы | Referrals |
| Настройки | Settings |
| Вход и сеансы | Sign-in & sessions |
| Двухфакторная защита | Two-factor authentication |
| Журналы | Logs |
| IP-адреса мониторинга | Monitoring IP addresses |
| API-ключи / Вебхуки / MCP-сервер | API keys / Webhooks / MCP server |
| Все разделы и тарифы | All sections & plans |
| Карта разделов | Section map |
| Элементы и состояния | Components & states |
| Первые шаги | Getting started |
| Все события кабинета | All account events (лента: “Activity”) |
| Колокольчик (панель уведомлений) | Notifications |
| Прочитать все | Mark all as read |
| Поддержка | Support |
| Справка | Help |
| Тур | Tour |
| Cron-задачи | Cron jobs (Heartbeat) |
| Синтетические проверки | Synthetic checks |
| Лента сигналов | Signal feed |
| Реестр активов | Asset registry |
| Мои домены | My domains |
| Обходы сайта | Site crawls |
| Сертификаты в журналах CT / CT Watch | Certificates in CT logs / CT Watch |
| Внешняя поверхность | Attack surface |
| Защита бренда | Brand protection |
| Скорость страниц / Производительность | Page speed / Performance |
| RUM: реальные посетители | RUM: real visitors |
| Визуальные изменения | Visual changes |
| История проверок | Check history |
| AI-видимость бренда | Brand AI visibility |
| Контроль SEO-регрессий | SEO regression guard |
| Радар конкурентов | Competitor radar |
| Доступность для всех / Доступность | Accessibility |
| Агентная торговля / Готовность к агентной торговле | Agent commerce / Agent commerce readiness |
| Пакетная проверка | Batch check |
| Снимок сайта | Site snapshot |
| Дополнение | Add-on |
| Пауза / на паузе | Pause / paused |
| Работает / Сбой / Есть проблемы | Up / Down / Degraded |
| Время отклика | Response time |
| Доступность (uptime, проценты) | Uptime |
| Интервал проверки | Check interval |
| Регион / точка проверки | Region / check location |
| «Было потеряно» / «Было: …» (как было в продукте) | “Previously hidden” / “Before: …” |
| «есть» в матрице тарифов | “Included” (или ✓-смысл: “Yes”) |
| «—» | “—” |
| Сохранить / Отмена / Закрыть | Save / Cancel / Close |
| Закрыть без сохранения? | Close without saving? |
| Подключить / Подключен | Connect / Connected |
| Тест (кнопка канала) | Send test |
| Повысить тариф | Upgrade plan |
| Оплатить | Pay now |
