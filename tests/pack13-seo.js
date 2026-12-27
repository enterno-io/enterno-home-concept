// node tests/pack13-seo.js — заголовки, описания, крошки, вопросы и ссылки девяти страниц волны 13
const fs = require('fs'), path = require('path'), R = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'); let ok = 0, bad = 0;
const t = (n, v) => { v ? ok++ : (bad++, console.log('ПРОВАЛ', n)); }, un = s => s.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, '&');
const seen = new Set(['integrations', 'integration-telegram', 'integration-slack', 'monitoring', 'integration-ntfy', 'integration-webhooks', 'integration-jira'].flatMap(k => ['', '-en'].map(l => un(R(k + l + '.html').match(/<title>(.*?)</)[1]))));
const K = ['pagerduty', 'splunk', 'opsgenie', 'servicenow', 'push', 'zapier', 'make', 'n8n', 'mattermost'];
for (const k of K) for (const l of ['', '-en']) {
  const f = `integration-${k}${l}`, s = R(f + '.html'), title = un(s.match(/<title>(.*?)</)[1]), d = un(s.match(/name="description" content="(.*?)"/)[1]), vis = s.replace(/<script[\s\S]*?<\/script>/g, ''), main = vis.slice(vis.indexOf('<main'), vis.indexOf('</main>'));
  const L = [...s.matchAll(/ld\+json">(.*?)<\/script>/gs)].map(m => JSON.parse(m[1])), by = x => L.find(j => j['@type'] === x);
  t(`${f} title ${title.length} ${title}`, title.length <= 60 && !seen.has(title)); seen.add(title); t(`${f} описание ${d.length}`, d.length > 120 && d.length <= 156); t(f + ' H1', (s.match(/<h1/g) || []).length === 1);
  t(f + ' крошки', by('BreadcrumbList').itemListElement.length === 3); t(f + ' вопросы', by('FAQPage').mainEntity.length >= 4 && by('FAQPage').mainEntity.every(q => un(vis).includes(q.name)));
  const ids = [...vis.matchAll(/ id="([^"]+)"/g)].map(m => m[1]); t(f + ' повтор id', new Set(ids).size === ids.length);
  t(f + ' якоря', [...vis.matchAll(/href="#([a-z][\w-]*)"/g)].every(m => m[1].startsWith('i-') || ids.includes(m[1]))); t(f + ' копия', [...vis.matchAll(/data-copy="([^"]+)"/g)].every(m => ids.includes(m[1])));
  t(f + ' ссылки в концепте', [...main.matchAll(/href="([\w-]+\.html)/g)].every(m => fs.existsSync(path.join(__dirname, '..', m[1]))));
  const cat = R('integrations' + l + '.html'); t(f + ' есть в каталоге', cat.includes(`href="${f}.html"`)); t(f + ' обратно в каталог', main.includes(`integrations${l}.html`));
  t(f + ' noindex', /noindex/.test(s)); t(f + ' нет настоящих ключей', !/hooks\.slack\.com\/services\/T|AIza[\w-]{10}|webhooks\/\d{15}/.test(s));
}
console.log(`pack13-seo: ${ok} прошло, ${bad} провалов`); process.exit(bad ? 1 : 0);
