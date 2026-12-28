// node tests/pack14-seo.js — заголовки, описания, крошки, вопросы и ссылки восьми страниц волны 14
const fs = require('fs'), path = require('path'), R = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'); let ok = 0, bad = 0;
const t = (n, v) => { v ? ok++ : (bad++, console.log('ПРОВАЛ', n)); }, un = s => s.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, '&');
const seen = new Set(['integrations', 'integration-telegram', 'integration-slack', 'monitoring', 'integration-ntfy', 'integration-webhooks', 'integration-jira'].flatMap(k => ['', '-en'].map(l => un(R(k + l + '.html').match(/<title>(.*?)</)[1]))));
const K = ['articles', 'article', 'cookbook', 'cookbook-recipe', 'glossary', 'glossary-term', 'ssl-errors', 'ssl-error'], UP = { article: 'articles', 'cookbook-recipe': 'cookbook', 'glossary-term': 'glossary', 'ssl-error': 'ssl-errors' };
for (const k of K) for (const l of ['', '-en']) {
  const f = `${k}${l}`, s = R(f + '.html'), title = un(s.match(/<title>(.*?)</)[1]), d = un(s.match(/name="description" content="(.*?)"/)[1]), vis = s.replace(/<script[\s\S]*?<\/script>/g, ''), main = vis.slice(vis.indexOf('<main'), vis.indexOf('</main>'));
  const L = [...s.matchAll(/ld\+json">(.*?)<\/script>/gs)].map(m => JSON.parse(m[1])), by = x => L.find(j => j['@type'] === x);
  t(`${f} title ${title.length} ${title}`, title.length <= 60 && !seen.has(title)); seen.add(title); t(`${f} описание ${d.length}`, d.length > 120 && d.length <= 156); t(f + ' H1', (s.match(/<h1/g) || []).length === 1);
  t(f + ' крошки', by('BreadcrumbList').itemListElement.length === (UP[k] ? 3 : 2)); t(f + ' вопросы', /^articles?$/.test(k) ? !by('FAQPage') : by('FAQPage').mainEntity.length >= 4 && by('FAQPage').mainEntity.every(q => un(vis).includes(q.name)));
  const ids = [...vis.matchAll(/ id="([^"]+)"/g)].map(m => m[1]); t(f + ' повтор id', new Set(ids).size === ids.length);
  t(f + ' якоря', [...vis.matchAll(/href="#([a-z][\w-]*)"/g)].every(m => m[1].startsWith('i-') || ids.includes(m[1]))); t(f + ' копия', [...vis.matchAll(/data-copy="([^"]+)"/g)].every(m => ids.includes(m[1])));
  t(f + ' ссылки в концепте', [...main.matchAll(/href="([\w-]+\.html)/g)].every(m => fs.existsSync(path.join(__dirname, '..', m[1]))));
  if (UP[k]) { t(f + ' есть в каталоге', R(UP[k] + l + '.html').includes(`href="${f}.html"`)); t(f + ' обратно в каталог', main.includes(`${UP[k]}${l}.html`)); }
  /* внешние адреса справочников сверены со списком страниц сайта */
  { const U = require('./urls14.json'), A = { ru: new Set(U.ru), en: new Set(U.en) }, x = [...main.matchAll(/href="https:\/\/enterno\.io(\/en)?((?:\/s\/|\/articles\/)(?:ssl-|glossary-)[^"#?]*)"/g)].filter(m => m[2].startsWith('/s/') && !A[m[1] ? 'en' : 'ru'].has(m[2])).map(m => m[0]); t(f + ' адреса есть на сайте: ' + x.slice(0, 3), x.length === 0); if (k === 'ssl-errors') t(f + ' адреса найдены', [...main.matchAll(/\/s\/ssl-error-/g)].length > 50); }
  t(f + ' noindex', /noindex/.test(s)); t(f + ' нет настоящих ключей', !/hooks\.slack\.com\/services\/T|AIza[\w-]{10}|webhooks\/\d{15}/.test(s));
}
console.log(`pack14-seo: ${ok} прошло, ${bad} провалов`); process.exit(bad ? 1 : 0);
