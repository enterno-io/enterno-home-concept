// node tests/pack11-core.js — расчеты одиннадцатой волны, SEO и разметка восьми страниц
const C = require('../pack11-core.js'), fs = require('fs'), path = require('path'), R = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'); let ok = 0, bad = 0;
const eq = (n, a, b) => { JSON.stringify(a) === JSON.stringify(b) ? ok++ : (bad++, console.log('ПРОВАЛ', n, a, '≠', b)); }, t = (n, v) => eq(n, !!v, true);
eq('10 на Штурмане', C.partner(1490, 10, 0), { one: 447, month: 4470, months: 12, total: 53640 });
eq('Следопыт копейки', C.partner(299, 1, 0).one, 89.7); eq('доллары', C.partner(19, 10, 6), { one: 5.7, month: 57, months: 6, total: 342 }); eq('срок вышел', C.partner(490, 3, 12).total, 0);
eq('мусор', [C.int('', 9), C.int('абв', 9), C.int('-3', 9), C.int('1 000', 9999), C.int('99', 12)], [0, 0, 0, 1000, 12]);
eq('рефералы', [C.referral(3).days, C.referral(12).days, C.referral(20)], [90, 360, { count: 12, days: 360, over: 8 }]);
t('бейдж экранирует', !C.badge('<img onerror=1>', '"x"', '#fff"', 0).includes('<img')); const b = C.badgeCode('a.ru', 'ssl-days', 'flat', 'SSL a.ru');
eq('md', b.md, '[![SSL a.ru](https://enterno.io/api/badge-domain.php?domain=a.ru&type=ssl-days)](https://enterno.io/badges)'); t('html', b.html.includes('rel="nofollow"') && b.html.includes('&amp;type=')); t('вид', C.badgeCode('a.ru', 'seo', 'flat-square', 'x').url.endsWith('&style=flat-square'));
const un = s => s.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, '&'), seen = new Set(['pricing', 'monitoring', 'integrations'].flatMap(k => ['', '-en'].map(l => un(R(k + l + '.html').match(/<title>(.*?)</)[1]))));
for (const k of ['partners', 'referral', 'advertise', 'api-docs', 'mcp-server', 'for-ai-agents', 'badges', 'chrome-extension']) for (const l of ['', '-en']) {
  const s = R(k + l + '.html'), f = k + l, title = un(s.match(/<title>(.*?)</)[1]), d = un(s.match(/name="description" content="(.*?)"/)[1]), L = [...s.matchAll(/ld\+json">(.*?)<\/script>/gs)].map(m => JSON.parse(m[1])), by = x => L.find(j => j['@type'] === x), vis = s.replace(/<script[\s\S]*?<\/script>/g, '');
  t(f + ' title ' + title.length, title.length <= 60 && !seen.has(title)); seen.add(title); t(f + ' описание ' + d.length, d.length > 120 && d.length <= 156); eq(f + ' H1', (s.match(/<h1/g) || []).length, 1);
  eq(f + ' крошки', by('BreadcrumbList').itemListElement.length, /mcp|agents/.test(k) ? 3 : 2); t(f + ' вопросы', by('FAQPage').mainEntity.every(q => un(vis).includes(q.name))); eq(f + ' программа', !!by('SoftwareApplication'), /mcp|badges|chrome/.test(k)); eq(f + ' статья', !!by('TechArticle'), k === 'api-docs');
  const ids = [...vis.matchAll(/ id="([^"]+)"/g)].map(m => m[1]); eq(f + ' повтор id', ids.filter((x, n) => ids.indexOf(x) !== n), []); eq(f + ' пустой якорь', [...vis.matchAll(/href="#([a-z][\w-]*)"/g)].map(m => m[1]).filter(x => !ids.includes(x) && !x.startsWith('i-')), []); eq(f + ' копия без цели', [...vis.matchAll(/data-copy="([^"]+)"/g)].map(m => m[1]).filter(x => !ids.includes(x)), []);
}
const p = R('api-docs.html'); t('ключ в примерах ненастоящий', !/ent_[a-z0-9]{8,}/i.test(p + R('mcp-server.html'))); t('нет чужих инструментов', !/rg_run|rg_scenario/.test(R('mcp-server.html')));
console.log(`pack11-core: ${ok} прошло, ${bad} провалов`); process.exit(bad ? 1 : 0);
