// node tests/pack10-seo.js — заголовки, описания, один H1 и разметка семи страниц
const fs = require('fs'), path = require('path'); let ok = 0, bad = 0;
const t = (n, v) => { v ? ok++ : (bad++, console.log('ПРОВАЛ', n)); }, un = s => s.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, '&');
const seen = new Set();
for (const k of ['pricing', 'monitoring', 'integrations', 'integration-telegram', 'integration-slack', 'upgrade', 'payment']) for (const l of ['', '-en']) {
  const s = fs.readFileSync(path.join(__dirname, '..', k + l + '.html'), 'utf8'), f = k + l, title = un(s.match(/<title>(.*?)<\/title>/)[1]), d = un(s.match(/name="description" content="(.*?)"/)[1]);
  t(f + ' title ' + title.length, title.length <= 60); t(f + ' title повторяется', !seen.has(title)); seen.add(title);
  const L = [...s.matchAll(/ld\+json">(.*?)<\/script>/gs)].map(m => JSON.parse(m[1])), by = x => L.find(j => j['@type'] === x);
  if (k === 'upgrade' || k === 'payment') { t(f + ' без крошек', !by('BreadcrumbList')); continue; }
  t(f + ' описание ' + d.length, d.length > 120 && d.length <= 156); t(f + ' один H1', (s.match(/<h1/g) || []).length === 1);
  t(f + ' крошки', by('BreadcrumbList').itemListElement.length === (k.startsWith('integration-') ? 3 : 2));
  t(f + ' вопросы есть на странице', by('FAQPage').mainEntity.every(q => s.replace(/<script[\s\S]*?<\/script>/g, '').includes(q.name)));
  const o = by('SoftwareApplication'); t(f + ' цены', k === 'pricing' || k === 'monitoring' ? o.offers.lowPrice === 0 && o.offers.highPrice === (l ? 49 : 3990) && o.offers.priceCurrency === (l ? 'USD' : 'RUB') && o.offers.offerCount === 5 : !o);
}
console.log(`pack10-seo: ${ok} прошло, ${bad} провалов`); process.exit(bad ? 1 : 0);
