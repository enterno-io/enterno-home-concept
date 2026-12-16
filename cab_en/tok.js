// Разбор cab.js на токены (esprima): строки, регулярки и комментарии с кириллицей, с позициями.
// Запуск: NODE_PATH=/root/.claude/tools/hallmark-render/node_modules node cab_en/tok.js cab.js
const esprima = require('esprima');
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const cyr = /[А-Яа-яЁё]/;
const out = [];
const toks = esprima.tokenize(src, { range: true, comment: true });
for (const t of toks) {
  if (!cyr.test(t.value)) continue;
  if (t.type === 'String') out.push({ k: 's', q: t.value[0], raw: t.value.slice(1, -1), r: t.range });
  else if (t.type === 'RegularExpression') out.push({ k: 'r', raw: t.value, r: t.range });
  else if (t.type === 'BlockComment' || t.type === 'LineComment') out.push({ k: 'c', raw: t.value, r: t.range });
  else if (t.type === 'Template') out.push({ k: 't', raw: t.value, r: t.range });
}
process.stdout.write(JSON.stringify(out));
