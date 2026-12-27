#!/usr/bin/env python3
"""EN-версия кабинета из русской сборки и словаря.

  python3 cab_en.py extract   — русские фрагменты без перевода → cab_en/todo-h.json, cab_en/todo-j.json
  python3 cab_en.py build     — dashboard.html + cab.js + cab_en/dict-*.json → dashboard-en.html, cab-en.js

Словари: cab_en/dict-h*.json — текст страницы, атрибуты и данные window.CAB (ключ — текст без лишних пробелов);
cab_en/dict-j*.json — строки cab.js (ключ — строка как в исходнике, с экранированием JS).
Сначала собирается русская страница (python3 cab_build.py), потом этот шаг.
"""
import glob
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'cab_en')
CYR = re.compile('[А-Яа-яЁё]')
TOKENS = re.compile(r'(<!--.*?-->|<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<[^>]+>)', re.S)
ATTR = re.compile(r'(\s)([\w:.-]+)="([^"]*)"')
SPLIT_ATTRS = {'data-tags'}  # список через запятую: переводится по частям, как теги в cab.js
KEEP_RU = {'Русский'}  # самоназвание языка в переключателе остается по-русски

# Демо-данные: русские адреса → англоязычные. Порядок важен: длинные раньше.
DOMAINS = [
    ('shoproma-shka.ru', 'shopdaisy-field.com'), ('shop-romashka.com', 'shop-daisyfield.net'),
    ('1c.shop-romashka.ru', 'erp.shop-daisyfield.com'), ('shop-romashka.ru', 'shop-daisyfield.com'),
    ('romashka-shop.ru', 'daisyfield-shop.com'), ('romashka-blog.ru', 'daisyfield-blog.com'),
    ('eco-romashka.ru', 'eco-daisyfield.com'), ('romashka.ru', 'daisyfield.com'),
    ('natura-shop.ru', 'natura-store.com'), ('stom-ulybka.ru', 'bright-smile-dental.com'),
    ('okna-sever.ru', 'northwindows.com'), ('pekarnya-hleb.ru', 'corner-bakery.com'),
    ('company.bitrix24.ru', 'company.bitrix24.com'), ('hooks.example.ru', 'hooks.example.com'),
    ('crm.example.ru', 'crm.example.com'), ('example.ru', 'example.com'), ('api.company.ru', 'api.company.com'),
    ('company.ru', 'company.com'), ('mx1.mail.ru', 'mx2.zoho.com'), ('mx.yandex.net', 'aspmx.l.google.com'),
    ('+7 900 000-00-00', '+1 555 010 0000'), ('romashka', 'daisyfield'),
]
PAGES = [('dashboard.html', 'dashboard-en.html'), ('status-client.html', 'status-client-en.html'),
         ('status.html', 'status-en.html'), ('index.html', 'en.html'), ('ssl.html', 'ssl-en.html')]
SITE_EN_SKIP = ('logout', 'r/', 'status/')  # эти адреса продукта одинаковы на обоих языках
SITE_EN_SAME = ('mcp',)  # точные адреса без EN-версии (у mcp/setup она есть)


def norm(s):
    return re.sub(r'\s+', ' ', s.replace(' ', ' ')).strip()


def load(prefix):
    out = {}
    for f in sorted(glob.glob(os.path.join(D, prefix + '*.json'))):
        for k, v in json.load(open(f, encoding='utf-8')).items():
            if k in out and out[k] != v:
                sys.exit(f'Разный перевод «{k}» в {f}: «{out[k]}» и «{v}»')
            out[k] = v
    return out


def js_tokens(path):
    env = dict(os.environ, NODE_PATH='/root/.claude/tools/hallmark-render/node_modules')
    r = subprocess.run(['node', os.path.join(D, 'tok.js'), path], capture_output=True, text=True, env=env, check=True)
    return json.loads(r.stdout)


def walk_json(o, fn):
    if isinstance(o, str):
        return fn(o) if CYR.search(o) else o
    if isinstance(o, list):
        return [walk_json(x, fn) for x in o]
    if isinstance(o, dict):
        return {(fn(k) if CYR.search(k) else k): walk_json(v, fn) for k, v in o.items()}
    return o


RUB = [('31 000', '$420'), ('6 990', '$89'), ('3 990', '$49'), ('2 600', '$35'), ('1 990', '$29'), ('1 490', '$19'),
       ('1 043', '$13.30'), ('490', '$9'), ('299', '$3'), ('0', '$0')]


def en_money(t):
    """Суммы в рублях без кириллицы рядом: 1 490 ₽ → $19 (цены EN из кода продукта)."""
    for ru, en in RUB:
        t = re.sub(r'(?<!\d)(?<!\d[ \u00a0\u202f])' + ru.replace(' ', '[ \u00a0\u202f]') + r'[ \u00a0\u202f]?₽', en, t)
    return t


def en_numbers(t):
    """Числа в тексте без кириллицы: 99,48 → 99.48, 1 490 → 1,490."""
    t = re.sub(r'(?<![\d,.])(\d+),(\d+)(?![\d,])', r'\1.\2', t)
    return re.sub(r'(?<![\d,.])(\d{1,3})((?:[ \u00a0\u202f]\d{3})+)(?![\d.])', lambda m: m.group(1) + re.sub(r'[ \u00a0\u202f]', ',', m.group(2)), t)


class Html:
    """Обходит страницу и для каждого русского фрагмента зовет fn(ключ, контекст, вид) → перевод или None."""

    def __init__(self, src):
        self.parts = TOKENS.split(src)
        self.text = [None] * len(self.parts)
        for i, p in enumerate(self.parts):
            if i % 2 == 0:
                self.text[i] = norm(html.unescape(p))

    def ctx(self, i, seg):
        before, after, j = '', '', i - 2 if i % 2 == 0 else i - 1
        while j >= 0 and len(before) < 70:
            before = (self.text[j] + ' ' + before).strip(); j -= 2
        j = i + 2 if i % 2 == 0 else i + 1
        while j < len(self.parts) and len(after) < 70:
            after = (after + ' ' + self.text[j]).strip(); j += 2
        return f'…{before[-70:]} [[{seg}]] {after[:70]}…'

    def run(self, fn):
        out = []
        for i, p in enumerate(self.parts):
            if i % 2 == 0:
                t = html.unescape(p)
                if CYR.search(t):
                    k = norm(t)
                    en = fn(k, self.ctx(i, k), 'text')
                    if en is None:
                        out.append(p); continue
                    lead = re.match(r'^\s*', t).group(0); tail = re.search(r'\s*$', t).group(0)
                    out.append(lead + html.escape(en, quote=False).replace(' ', '&nbsp;') + tail)
                else:
                    out.append(html.escape(en_numbers(en_money(t)), quote=False).replace(' ', '&nbsp;') if t.strip() else p)
                continue
            if p.startswith('<!--') or p.startswith('<style'):
                out.append(p); continue
            if p.startswith('<script'):
                m = re.match(r'(<script[^>]*>\s*window\.CAB = )(.*?)(;?\s*</script>)$', p, re.S)
                if m:
                    data = json.loads(m.group(2))
                    data = walk_json(data, lambda s: fn(norm(s), 'данные window.CAB', 'data') or s)
                    out.append(m.group(1) + json.dumps(data, ensure_ascii=False) + m.group(3))
                else:
                    out.append(p)
                continue
            tag = re.match(r'<(\w+)', p)
            tag = tag.group(1) if tag else ''

            def attr(m, i=i, tag=tag):
                name, val = m.group(2), html.unescape(m.group(3))
                if not CYR.search(val):
                    return m.group(0)
                c = f'<{tag} {name}> рядом: {self.ctx(i, "")[:150]}'
                if name in SPLIT_ATTRS:
                    en = ','.join((fn(norm(x), c, 'attr') or x) for x in val.split(','))
                elif val.strip() in KEEP_RU:
                    return m.group(0)
                else:
                    en = fn(norm(val), c, 'attr')
                    if en is None:
                        return m.group(0)
                return f'{m.group(1)}{name}="{html.escape(en, quote=True)}"'.replace(' ', '&nbsp;')
            out.append(ATTR.sub(attr, p))
        return ''.join(out)


def extract():
    dh, dj = load('dict-h'), load('dict-j')
    todo = {}

    def fn(k, ctx, kind):
        if k not in dh and k not in KEEP_RU and k not in todo:
            todo[k] = {'k': k, 'kind': kind, 'ctx': ctx if len(k) < 60 else ''}
        return None
    Html(open(os.path.join(HERE, 'dashboard.html'), encoding='utf-8').read()).run(fn)
    src = open(os.path.join(HERE, 'cab.js'), encoding='utf-8').read()
    tj = {}
    for t in js_tokens(os.path.join(HERE, 'cab.js')):
        if t['k'] == 's' and t['raw'] not in dj and t['raw'] not in tj:
            a, b = t['r']
            ls = src.rfind('\n', 0, a) + 1; le = src.find('\n', b)
            line = src[ls:le].strip()
            tj[t['raw']] = {'k': t['raw'], 'kind': 'js', 'ctx': line[:220] if len(t['raw']) < 60 else ''}
    json.dump(list(todo.values()), open(os.path.join(D, 'todo-h.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(list(tj.values()), open(os.path.join(D, 'todo-j.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'нет перевода: страница {len(todo)}, cab.js {len(tj)}')


def site_en(s):
    def rep(m):
        path = m.group(2)
        if path.startswith(SITE_EN_SKIP) or path.startswith('en/') or path.split('?')[0].split('#')[0].rstrip('/') in SITE_EN_SAME:
            return m.group(0)
        return m.group(1) + 'en/' + path
    return re.sub(r'(https://enterno\.io/)([^"\'\s<&]*)', rep, s)


def localize(s):
    s = en_money(s).replace('«', '“').replace('»', '”')
    for ru, en in DOMAINS:
        s = s.replace(ru, en)
    for ru, en in PAGES:
        s = re.sub(r'(?<![\w-])' + re.escape(ru), en, s)
    return site_en(s)


def build():
    dh, dj = load('dict-h'), load('dict-j')
    miss = []

    def fn(k, ctx, kind):
        if k in dh:
            return dh[k]
        if k not in KEEP_RU:
            miss.append(k)
        return None
    page = Html(open(os.path.join(HERE, 'dashboard.html'), encoding='utf-8').read()).run(fn)
    page = page.replace('<html lang="ru">', '<html lang="en">', 1).replace('src="cab.js"', 'src="cab-en.js"')
    # переключатель языка в подвале и выбор языка в настройках: в EN выбран English
    page = page.replace('<a href="dashboard.html" lang="ru" aria-current="page">RU</a>', '<a href="dashboard.html" lang="ru" hreflang="ru" data-lang-sw>RU</a>')
    page = page.replace('<a href="dashboard-en.html" lang="en" hreflang="en" data-lang-sw>EN</a>', '<a href="dashboard-en.html" lang="en" aria-current="page">EN</a>')
    page = re.sub(r'<option selected>Русский</option><option>English</option>', '<option lang="ru">Русский</option><option selected>English</option>', page)
    page = page.replace('<option>Русский</option>', '<option lang="ru">Русский</option>')
    page = localize(page)
    page = page.replace('<a href="dashboard-en.html" lang="ru" hreflang="ru" data-lang-sw>RU</a>', '<a href="dashboard.html" lang="ru" hreflang="ru" data-lang-sw>RU</a>')

    src = open(os.path.join(HERE, 'cab.js'), encoding='utf-8').read()
    toks = sorted(js_tokens(os.path.join(HERE, 'cab.js')), key=lambda t: -t['r'][0])
    jmiss = []
    for t in toks:
        a, b = t['r']
        if t['k'] == 's':
            if t['raw'] in dj:
                en = dj[t['raw']]
                if "'" in en.replace("\\'", ''):
                    sys.exit(f'Неэкранированная кавычка в переводе строки cab.js: {en}')
                src = src[:a] + "'" + en + "'" + src[b:]
            else:
                jmiss.append(t['raw'])
        elif t['k'] == 'c':
            src = src[:a] + ('/* */' if src[a:a + 2] == '/*' else '//') + src[b:]
        elif t['k'] == 'r':
            en = JS_RE.get(t['raw'])
            if en is not None:
                src = src[:a] + en + src[b:]
    src = localize(src)

    if miss or jmiss:
        print(f'нет перевода: страница {len(set(miss))}, cab.js {len(set(jmiss))}')
        for k in sorted(set(miss))[:15] + sorted(set(jmiss))[:15]:
            print('  ', k[:120])
        sys.exit(1)
    left = [m for m in re.findall(r'[^<>"\n]{0,40}[А-Яа-яЁё]+[^<>"\n]{0,40}', page) if not any(r in m for r in KEEP_RU)]
    if '₽' in page or '₽' in src:
        sys.exit('в EN остался знак рубля: ' + re.search(r'.{0,40}₽', page + src).group(0))
    jleft = [m for m in re.findall(r'.{0,30}[А-Яа-яЁё].{0,30}', src) if '/ё/g' not in m]
    if left or jleft:
        print('кириллица осталась:', len(left), len(jleft))
        for m in (left + jleft)[:20]:
            print('  ', m)
        sys.exit(1)
    page = page.replace('href="pricing.html"', 'href="pricing-en.html"').replace('href="upgrade.html"', 'href="upgrade-en.html"')
    open(os.path.join(HERE, 'dashboard-en.html'), 'w', encoding='utf-8').write(page)
    open(os.path.join(HERE, 'cab-en.js'), 'w', encoding='utf-8').write(src)
    print('ok dashboard-en.html', len(page.encode()), 'cab-en.js', len(src.encode()))


# Регулярки cab.js с русским текстом: EN-аналог
JS_RE = {
    '/с тарифа.*$/': '/(?:from|on) the .*$/',
    '/ \\(вы\\)$/': '/ \\(you\\)$/',
}

if __name__ == '__main__':
    {'extract': extract, 'build': build}[sys.argv[1] if len(sys.argv) > 1 else 'build']()
