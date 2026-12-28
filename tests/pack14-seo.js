// node tests/pack14-seo.js — заголовки, описания, крошки, вопросы и ссылки восьми страниц волны 14
const fs = require('fs'), path = require('path'), R = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'); let ok = 0, bad = 0;
const t = (n, v) => { v ? ok++ : (bad++, console.log('ПРОВАЛ', n)); }, un = s => s.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, '&');
const seen = new Set(['integrations', 'integration-telegram', 'integration-slack', 'monitoring', 'integration-ntfy', 'integration-webhooks', 'integration-jira'].flatMap(k => ['', '-en'].map(l => un(R(k + l + '.html').match(/<title>(.*?)</)[1]))));
/* у статьи title, описание и H1 те же, что на сайте: страница уже в поиске */
const LIVE = { article: 'Chrome с 15 марта 2027 отклонит цепочки с УЦ на P-256: как проверить', 'article-en': 'Chrome P-256 CA Distrust: Check Every CA Key in Your Chain' };
/* слова, по которым страницы показывает Google (Search Console, 90 дней): должны быть в видимом тексте */
const ASK = { 'ssl-error': ['NET::ERR_CERT_AUTHORITY_INVALID', 'Как обойти', 'Что значит', 'Failed to load resource', 'localhost', 'Android', 'fullchain.pem', 'Cloudflare', 'FortiGate', 'certmgr.msc', 'Минцифры'], 'ssl-error-en': ['NET::ERR_CERT_AUTHORITY_INVALID', 'bypass', 'means', 'GoDaddy', 'localhost', 'Android', 'Claude Code', 'every website', 'FortiGate', 'certmgr.msc', 'Keychain', 'Russian Trusted'], 'glossary-term': ['Как расшифровывается TTL', '3600', '300', '86400', '21600', '14400', 'TTL 0', '32 секунды', 'SOA', 'ping', 'Фиксация TTL', '60 минут'], 'glossary-term-en': ['Time to Live', '3600', '60 minutes', '14400', 'SOA', 'ping'], 'ssl-errors': ['ERR_SSL_UNRECOGNIZED_NAME_ALERT', 'ERR_DNS_NO_MATCHING_SUPPORTED_ALPN', 'Что такое ошибка SSL'], 'ssl-errors-en': ['What is an SSL error', 'ERR_DNS_NO_MATCHING_SUPPORTED_ALPN'] };
const TYPE = { article: 'TechArticle', 'cookbook-recipe': 'TechArticle', 'glossary-term': 'Article', 'ssl-error': 'Article' };
const K = ['articles', 'article', 'cookbook', 'cookbook-recipe', 'glossary', 'glossary-term', 'ssl-errors', 'ssl-error'], UP = { article: 'articles', 'cookbook-recipe': 'cookbook', 'glossary-term': 'glossary', 'ssl-error': 'ssl-errors' };
for (const k of K) for (const l of ['', '-en']) {
  const f = `${k}${l}`, s = R(f + '.html'), title = un(s.match(/<title>(.*?)</)[1]), d = un(s.match(/name="description" content="(.*?)"/)[1]), vis = s.replace(/<script[\s\S]*?<\/script>/g, ''), main = vis.slice(vis.indexOf('<main'), vis.indexOf('</main>'));
  const L = [...s.matchAll(/ld\+json">(.*?)<\/script>/gs)].map(m => JSON.parse(m[1])), by = x => L.find(j => j['@type'] === x);
  t(`${f} title ${title.length} ${title}`, (title.length <= 60 || LIVE[f] === title) && !seen.has(title)); seen.add(title); t(`${f} описание ${d.length}`, d.length > 120 && d.length <= 160); t(f + ' H1', (s.match(/<h1/g) || []).length === 1);
  t(f + ' крошки', by('BreadcrumbList').itemListElement.length === (UP[k] ? 3 : 2)); t(f + ' вопросы', k === 'articles' ? !by('FAQPage') : by('FAQPage').mainEntity.length >= 4 && by('FAQPage').mainEntity.every(q => un(vis.replace(/<\/?span[^>]*>/g, '')).includes(q.name)));
  { const a = by(TYPE[k] || 'CollectionPage'); t(f + ' разметка', TYPE[k] ? (k === 'cookbook-recipe' ? a.author['@type'] === 'Organization' : a.author.url.endsWith('/about')) && a.datePublished <= a.dateModified && a.image.startsWith('https://') && by('BreadcrumbList') : a.mainEntity.itemListElement.length === a.mainEntity.numberOfItems && new Set(a.mainEntity.itemListElement.map(x => x.url)).size === a.mainEntity.numberOfItems && a.mainEntity.itemListElement.every(x => x.url.startsWith('https://enterno.io/'))); }
  { const txt = un(main.replace(/<wbr>/g, '').replace(/<[^>]+>/g, ' ')).toLowerCase(), no = (ASK[f] || []).filter(x => !txt.includes(x.toLowerCase())); t(f + ' нет ответа на запрос: ' + no, !no.length); }
  if (TYPE[k]) t(f + ' автор', (k === 'cookbook-recipe' || /rel="author"/.test(main)) && !/noindex/.test(main)); if (k === 'articles') t(f + ' архив ссылками', [...main.matchAll(/href="[^"]*\/articles\?page=\d+"/g)].length >= 5 && [...main.matchAll(/href="[^"]*\/articles\?tag=[^"]+"/g)].length >= 8);
  t(f + ' обычный дефис', !/P\u2011/.test(main));
  if (LIVE[f]) t(f + ' H1 как на сайте', un(main.match(/<h1[^>]*>(.*?)<\/h1>/)[1].replace(/<[^>]+>/g, '')) === LIVE[f]);
  const ids = [...vis.matchAll(/ id="([^"]+)"/g)].map(m => m[1]); t(f + ' повтор id', new Set(ids).size === ids.length);
  t(f + ' якоря', [...vis.matchAll(/href="#([a-z][\w-]*)"/g)].every(m => m[1].startsWith('i-') || ids.includes(m[1]))); t(f + ' копия', [...vis.matchAll(/data-copy="([^"]+)"/g)].every(m => ids.includes(m[1])));
  t(f + ' ссылки в концепте', [...main.matchAll(/href="([\w-]+\.html)/g)].every(m => fs.existsSync(path.join(__dirname, '..', m[1]))));
  if (UP[k]) { t(f + ' есть в каталоге', R(UP[k] + l + '.html').includes(`href="${f}.html"`)); t(f + ' обратно в каталог', main.includes(`${UP[k]}${l}.html`)); }
  /* внешние адреса справочников сверены со списком страниц сайта */
  { const U = require('./urls14.json'), A = { ru: new Set(U.ru), en: new Set(U.en) }, x = [...main.matchAll(/href="https:\/\/enterno\.io(\/en)?((?:\/s\/|\/articles\/)(?:ssl-|glossary-)[^"#?]*)"/g)].filter(m => m[2].startsWith('/s/') && !A[m[1] ? 'en' : 'ru'].has(m[2])).map(m => m[0]); t(f + ' адреса есть на сайте: ' + x.slice(0, 3), x.length === 0); if (k === 'ssl-errors') t(f + ' адреса найдены', [...main.matchAll(/\/s\/ssl-error-/g)].length > 50); }
  t(f + ' noindex', /noindex/.test(s)); t(f + ' нет настоящих ключей', !/hooks\.slack\.com\/services\/T|AIza[\w-]{10}|webhooks\/\d{15}/.test(s));
}
console.log(`pack14-seo: ${ok} прошло, ${bad} провалов`); process.exit(bad ? 1 : 0);
