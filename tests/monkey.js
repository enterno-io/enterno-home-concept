// Нажимает все кнопки и вводит неудачные данные; переходы наружу гасятся. node tests/monkey.js <база> <страницы> <ширина>
// Пускать по одной-две страницы: на сервере мало памяти.
const {chromium}=require('playwright');const fs=require('fs');
const [base,keys,W]=process.argv.slice(2);
const JUNK=['','   ','<img src=x onerror=alert(1)>','пример.рф','https://пример.рф/путь?a=1#b','a'.repeat(300),'-1','999.999.999.999','http://','::1'];
(async()=>{const br=await chromium.launch({executablePath:process.env.CHROME,args:['--renderer-process-limit=1','--disable-gpu']});const jobs=[];for(const k of keys.split(','))for(const l of['','-en'])jobs.push(k+l);let clicks=0,inp=0;const out=[];
const one=async k=>{const ctx=await br.newContext({viewport:{width:+W,height:900},reducedMotion:'reduce'});
 await ctx.route('**/*',r=>r.request().url().startsWith(base)||/^(data|blob):/.test(r.request().url())?r.continue():(r.request().isNavigationRequest()?r.fulfill({status:204}):r.abort()));
 const pg=await ctx.newPage();pg.setDefaultTimeout(5000);pg.setDefaultNavigationTimeout(30000);let cur='';const add=t=>out.push(`${k} [${cur}] ${t}`);
 pg.on('pageerror',e=>add('ОШИБКА '+String(e).slice(0,160)));pg.on('dialog',d=>{add('СИСТЕМНОЕ ОКНО '+d.message().slice(0,60));d.dismiss()});
 const chk=()=>pg.evaluate(()=>{const r=[],d=document.documentElement;if(d.scrollWidth>d.clientWidth)r.push('вбок '+d.scrollWidth);const w=document.createTreeWalker(document.querySelector('main'),4);let n;while(n=w.nextNode()){const e=n.parentElement;if(!e||!e.checkVisibility())continue;const m=/\bundefined\b|\bNaN\b|\[object |\bnull\b|Invalid Date|Infinity/.exec(n.data);if(m&&!e.closest('pre,code,textarea')&&!/null, localhost/.test(n.data))r.push('текст «'+n.data.trim().slice(0,60)+'»')}if(document.querySelector('main img[onerror]'))r.push('ВСТАВИЛСЯ HTML');return [...new Set(r)]});
 for(const v of['landing','result']){const u=`${base}/${k}.html?acct=guest&view=${v}`;cur=v;await pg.goto(u);
  const n=await pg.evaluate(()=>{window.__b=[...document.querySelectorAll('main button,main summary,main input[type=checkbox],main input[type=radio]')];return __b.length});
  for(let i=0;i<n;i++){let t;try{t=await pg.evaluate(i=>{const b=window.__b&&__b[i];if(!b||!b.isConnected||!b.checkVisibility()||b.disabled)return null;const t=(b.textContent||b.getAttribute('aria-label')||b.name||'').trim().slice(0,30);b.click();return t||b.className||'?'},i)}catch(e){add('клик '+i+' '+String(e).slice(0,80));await pg.goto(u);continue}
   if(t===null)continue;clicks++;cur=v+' > '+t;if(i%6===0||i===n-1){let c;try{c=await chk()}catch(e){c=['ушли со страницы']}c.forEach(add);}
   if(!pg.url().includes('/'+k+'.html')){add('переход '+pg.url());await pg.goto(u);await pg.evaluate(()=>{window.__b=[...document.querySelectorAll('main button,main summary,main input[type=checkbox],main input[type=radio]')]})}}}
 for(const j of JUNK){cur='ввод '+j.slice(0,24);await pg.goto(`${base}/${k}.html?acct=guest&view=landing`);
  const ok=await pg.evaluate(j=>{const f=document.querySelector('main form');if(!f)return 0;const e=[...f.querySelectorAll('input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=file]):not([type=hidden]),textarea')].find(x=>x.checkVisibility());if(!e)return 0;e.focus();e.value=j;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));const b=f.querySelector('button[type=submit],button:not([type])');b?b.click():f.requestSubmit();return 1},j);
  if(!ok)break;inp++;await pg.waitForTimeout(120);let c;try{c=await chk()}catch(e){c=['ушли со страницы']}c.forEach(add);if(!pg.url().includes('/'+k+'.html'))add('переход '+pg.url())}
 await ctx.close()};
await Promise.all([0].map(async()=>{while(jobs.length)await one(jobs.shift()).catch(e=>out.push('СБОЙ '+String(e).slice(0,200)))}));await br.close();
console.log(`${W} ${keys.slice(0,30)} нажатий ${clicks} вводов ${inp} находок ${out.length}`);[...new Set(out)].slice(0,40).forEach(x=>console.log('  '+x))})();
