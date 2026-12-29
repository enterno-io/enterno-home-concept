"""500, 503 и «нет сети»: python3 svc_err.py. Один файл без внешних стилей, шрифтов и скриптов:
страница должна открыться, когда не отвечают база, PHP или сеть. Цвета и размеры те же, что в header.css."""
import re

import build

LOGO = re.sub(r'\s+', ' ', re.sub(r'<!--.*?-->', '', build.D.joinpath('logo.svg').read_text(encoding='utf-8'), flags=re.S)).replace('role="img" aria-label="enterno.io"', 'width="32" height="32" aria-hidden="true"')
CSS = """*{box-sizing:border-box}[hidden]{display:none!important}.sr{position:absolute;width:1px;height:1px;margin:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap}html{color-scheme:dark}body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:#0c0e16;color:#c5ccdf;font:400 1rem/1.6 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:#59a8ff;text-underline-offset:3px}:focus-visible{outline:2px solid #59a8ff;outline-offset:3px;border-radius:4px}
header,main,footer{width:100%;max-width:1200px;margin:0 auto;padding:0 24px}header{display:flex;align-items:center;justify-content:space-between;min-height:72px}header a,header span{display:inline-flex;align-items:center;gap:10px;min-height:44px;color:#f0f2f8;font-weight:650;text-decoration:none}header a.l{color:#c5ccdf;font-size:.9375rem;font-weight:500}
main{flex:1;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:64px;align-items:start;padding-top:72px;padding-bottom:72px}
h1{margin:0;color:#f0f2f8;font-size:2.5rem;font-weight:700;line-height:1.15;letter-spacing:-.02em;text-wrap:balance}.lead{max-width:56ch;margin:20px 0 0;font-size:1.125rem}.w{margin:20px 0 0;color:#f0f2f8}.w b{font-variant-numeric:tabular-nums}
.b{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}.b a,.b button,aside button{display:inline-flex;align-items:center;justify-content:center;height:52px;padding:0 24px;border:1px solid rgba(255,255,255,.1);border-radius:12px;background:none;color:#f0f2f8;font-family:inherit;font-size:.9375rem;font-weight:600;line-height:1;text-decoration:none;cursor:pointer}.b .p{border-color:#59a8ff;background:#59a8ff;color:#0c0e16}.b .p:hover{background:#7ab9ff}.b a:hover,aside button:hover{border-color:rgba(255,255,255,.3)}aside button{height:44px;margin-top:16px;padding:0 16px}
aside{padding:24px;border:1px solid rgba(255,255,255,.1);border-radius:16px;background:#14171f}h2{margin:0;color:#f0f2f8;font-size:1.0625rem;font-weight:600}dl{margin:8px 0 0}dl div{display:grid;grid-template-columns:132px minmax(0,1fr);gap:4px 20px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.06)}dl div:last-child{border:0}dt{color:#f0f2f8;font-weight:600}dd{margin:0;overflow-wrap:anywhere}code{font:400 .875rem/1.6 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
footer{padding-top:20px;padding-bottom:28px;color:#8494ae;font-size:.875rem}
@media (max-width:760px){header,main,footer{padding-left:16px;padding-right:16px}main{grid-template-columns:minmax(0,1fr);gap:32px;padding-top:32px;padding-bottom:40px}h1{font-size:1.875rem}.b a,.b button{width:100%}aside{padding:20px}dl div{grid-template-columns:minmax(0,1fr)}}"""
NAME = {'503': 'error-503'}  # адрес 503.html GitHub Pages занимает своей страницей
RID = '6f1c2a90-4b7e-4d15-9c38-0a5e7d21b46f'
COPY = "var c=document.getElementById('c');if(c)c.hidden=false,c.onclick=function(){var t=document.getElementById('d').innerText,say=function(k){c.textContent=c.getAttribute(k);document.getElementById('say').textContent=c.textContent},ok=function(){say('data-ok')},no=function(){say('data-no')};navigator.clipboard?navigator.clipboard.writeText(t).then(ok,no):no()};"
RE = "document.getElementById('r').onclick=function(e){e.preventDefault();location.reload()};"
BACK = """var s=+document.getElementById('w').getAttribute('data-s'),e=Date.now()+s*1000,w=document.getElementById('w'),d=document.getElementById('at'),x=new Date(e);
d.textContent=('0'+x.getHours()).slice(-2)+':'+('0'+x.getMinutes()).slice(-2);w.hidden=false;document.getElementById('w0').hidden=true;
var i=setInterval(function(){var l=Math.max(0,Math.ceil((e-Date.now())/1000));document.getElementById('n').textContent=Math.floor(l/60)+':'+('0'+l%60).slice(-2);if(!l){clearInterval(i);w.textContent=w.getAttribute('data-go');document.getElementById('say').textContent=w.textContent}},1000);"""
ONLINE = "window.addEventListener('online',function(){location.reload()});"


def out(key, en, title, h1, lead, wait, acts, aside, js):
    t = lambda r, e: e if en else r
    other = NAME.get(key, key) + ('' if en else '-en') + '.html'
    home = 'https://enterno.io' + t('/', '/en')
    return f'''<!DOCTYPE html>
<html lang="{t('ru', 'en')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title} · Enterno.io</title>
<meta name="theme-color" content="#0c0e16">
<style>{CSS}</style>
</head>
<body>
<header><a href="{home}">{LOGO}Enterno.io</a><a class="l" href="{other}" hreflang="{t('en', 'ru')}" lang="{t('en', 'ru')}">{t('English', 'Русский')}</a></header>
<main id="main"><div><h1>{h1}</h1><p class="lead">{lead}</p>{wait}<div class="b">{acts}</div></div>{aside}</main>
<footer>{t('Почта поддержки', 'Support email')}: <a href="mailto:support@enterno.io">support@enterno.io</a></footer>
<script>{js}</script>
</body>
</html>
'''


def page(key, en):
    t = lambda r, e: e if en else r
    base = 'https://enterno.io' + t('', '/en')
    again = lambda x: f'<a class="p" href="" id="r">{x}</a>'
    status = f'<a href="{base}/status">{t("Статус сервиса", "Service status")}</a>'
    box = lambda h, rows, x='': f'<aside aria-labelledby="h2"><h2 id="h2">{h}</h2><dl id="d">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows) + f'</dl>{x}</aside>'
    if key == '500':
        copy = f'<button type="button" id="c" hidden data-ok="{t("Скопировано", "Copied")}" data-no="{t("Выделите и скопируйте вручную", "Select and copy it by hand")}">{t("Скопировать для поддержки", "Copy for support")}</button><p class="sr" id="say" role="status"></p>'
        return out(key, en, t('500: ошибка сервера', '500: Server Error'), t('Ошибка на нашей стороне', 'Something broke on our side'), t('Страница не открылась из-за сбоя на сервере. Повторите через несколько секунд. Если ошибка вернется, пришлите нам номер запроса.', 'The page did not open because of a server failure. Try again in a few seconds. If the error returns, send us the request ID.'), '', again(t('Повторить', 'Try again')) + status,
                   box(t('Данные запроса', 'Request details'), [(t('Код', 'Code'), '500 Internal Server Error'), (t('Номер запроса', 'Request ID'), f'<code>{RID}</code>'), (t('Время, UTC', 'Time, UTC'), '2026-12-29 09:14:05')], copy), RE + COPY)
    if key == '503':
        wait = f'<p class="w" id="w0">{t("Попробуйте снова через 5 минут.", "Try again in 5 minutes.")}</p><p class="w" id="w" hidden data-s="300" data-go="{t("Можно пробовать снова.", "You can try again now.")}">{t("Вернемся примерно в", "Back at about")} <b id="at"></b>, {t("осталось", "time left")} <b id="n">5:00</b></p><p class="sr" id="say" role="status"></p>'
        return out(key, en, t('503: сервис недоступен', '503: Service Unavailable'), t('Сервис ненадолго недоступен', 'The service is briefly unavailable'), t('Скорее всего, идут технические работы. Обычно они занимают до 5 минут.', 'This is most likely maintenance. It usually takes up to 5 minutes.'), wait, again(t('Проверить сейчас', 'Check now')) + status,
                   box(t('Пока идут работы', 'While we work'), [(t('Мониторы', 'Monitors'), t('Проверки продолжатся сами, включать ничего не нужно', 'Checks resume on their own, nothing to switch on')), (t('Ваши данные', 'Your data'), t('Мониторы, история и настройки сохраняются', 'Monitors, history and settings are kept')), ('API', t('Ответ 503 содержит Retry-After: 300, повторите запрос через 5 минут', 'The 503 response carries Retry-After: 300, repeat the request in 5 minutes'))]), RE + BACK)
    return out(key, en, t('Нет подключения', 'No Connection'), t('Нет подключения к интернету', 'No internet connection'), t('Страница откроется сама, когда связь вернется.', 'The page will open by itself once you are back online.'), '', again(t('Повторить', 'Try again')),
               box(t('Что проверить', 'What to check'), [('Wi-Fi', t('Включен и подключен к сети с интернетом', 'On and connected to a network with internet access')), (t('Мобильная сеть', 'Mobile data'), t('Включена, режим полета выключен', 'On, with airplane mode off')), ('VPN', t('Отключите на минуту и попробуйте снова', 'Turn it off for a minute and try again'))]), RE + ONLINE)


if __name__ == '__main__':
    for key in ('500', '503', 'offline'):
        for en in (False, True):
            h = page(key, en)
            assert 'ё' not in h and 'style="' not in h and not re.search(r'<link|<img|src=|@import|url\(https?', h)
            f = NAME.get(key, key) + ('-en' if en else '') + '.html'
            (build.D / f).write_text(h, encoding='utf-8')
            print('ok', f, len(h.encode()))
