(()=>{'use strict';
const root=document.documentElement,key='tn-theme-v1';
let installPrompt=null;
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();installPrompt=e});
window.addEventListener('appinstalled',()=>{installPrompt=null});
if(!document.querySelector('link[rel="manifest"]')){const link=document.createElement('link');link.rel='manifest';link.href='/site.webmanifest';document.head.append(link)}

let theme='light';try{theme=localStorage.getItem(key)==='dark'?'dark':'light'}catch(e){}
root.dataset.tnTheme=theme;
const catalog=[["الرئيسية","/","انترنت الإنترنت تورك نت"],["الأسعار والفواتير","/tariffs.html","باقات رسوم اشتراك"],["GigaFiber الألياف","/gigafiber.html","سرعة فايبر 1000"],["العروض","/campaigns.html","خصم"],["الانتقال من مزود آخر","/switching.html","شركة تغيير"],["الدعم وخدمة العملاء","/support.html","مودم مساعدة"],["دليل الأجانب والسوريين","/foreigners-internet.html","إقامة حماية كيملك تسجيل شروط"],["تحميل تطبيق TurkNet Live","/app.html","اندرويد أندرويد ويندوز APK EXE"],["تطبيقات IPTV","/iptv.html","تلفزيون اشتراكات تحميل"],["تطبيقات شامنا","/shamna.html","Shamna تحميل"],["الفيديوهات والشروحات","/#videos","بصمة شكوى إلغاء"],["تواصل معنا","/#contact","واتساب WhatsApp"],["من نحن","/about.html","معلومات"],["سياسة الخصوصية","/privacy-policy.html","بيانات"],["شامنا الرسمي","/iptv.html?q=%D8%B4%D8%A7%D9%85%D9%86%D8%A7%20%D8%A7%D9%84%D8%B1%D8%B3%D9%85%D9%8A","تطبيق تحميل"],["StarSat PLUS","/iptv.html?q=StarSat%20PLUS","تطبيق تحميل"],["StarSat Ultra","/iptv.html?q=StarSat%20Ultra","تطبيق تحميل"],["Pablo TV RED","/iptv.html?q=Pablo%20TV%20RED","تطبيق تحميل"],["G+ IPTV","/iptv.html?q=G%2B%20IPTV","تطبيق تحميل"],["BIIF App","/iptv.html?q=BIIF%20App","تطبيق تحميل"],["Star One","/iptv.html?q=Star%20One","تطبيق تحميل"],["StarSat signed","/iptv.html?q=StarSat%20signed","تطبيق تحميل"],["Blue 4K Pro","/iptv.html?q=Blue%204K%20Pro","تطبيق تحميل"],["Blue 4K Ultra","/iptv.html?q=Blue%204K%20Ultra","تطبيق تحميل"],["Zain 4K","/iptv.html?q=Zain%204K","تطبيق تحميل"],["Zain TV Ultra","/iptv.html?q=Zain%20TV%20Ultra","تطبيق تحميل"],["Red IPTV Plus","/iptv.html?q=Red%20IPTV%20Plus","تطبيق تحميل"],["Delta 6","/iptv.html?q=Delta%206","تطبيق تحميل"],["TEMU VIP v6","/iptv.html?q=TEMU%20VIP%20v6","تطبيق تحميل"],["Tango v6","/iptv.html?q=Tango%20v6","تطبيق تحميل"],["look 4k","/iptv.html?q=look%204k","تطبيق تحميل"],["android33","/iptv.html?q=android33","تطبيق تحميل"],["Myhd max","/iptv.html?q=Myhd%20max","تطبيق تحميل"],["MyHD Lion","/iptv.html?q=MyHD%20Lion","تطبيق تحميل"],["XT v3","/iptv.html?q=XT%20v3","تطبيق تحميل"],["SES 2023","/iptv.html?q=SES%202023","تطبيق تحميل"],["JMF Player","/shamna.html?q=JMF%20Player","تطبيق تحميل"],["Shamna UltraPro Player","/shamna.html?q=Shamna%20UltraPro%20Player","تطبيق تحميل"],["شامنا 2027","/shamna.html?q=%D8%B4%D8%A7%D9%85%D9%86%D8%A7%202027","تطبيق تحميل"],["شامنا 2027 للتلفزيون","/shamna.html?q=%D8%B4%D8%A7%D9%85%D9%86%D8%A7%202027%20%D9%84%D9%84%D8%AA%D9%84%D9%81%D8%B2%D9%8A%D9%88%D9%86","تطبيق تحميل"],["شامنا 2026","/shamna.html?q=%D8%B4%D8%A7%D9%85%D9%86%D8%A7%202026","تطبيق تحميل"],["شامنا 2026 بالصور","/shamna.html?q=%D8%B4%D8%A7%D9%85%D9%86%D8%A7%202026%20%D8%A8%D8%A7%D9%84%D8%B5%D9%88%D8%B1","تطبيق تحميل"],["شامنا ألترا","/shamna.html?q=%D8%B4%D8%A7%D9%85%D9%86%D8%A7%20%D8%A3%D9%84%D8%AA%D8%B1%D8%A7","تطبيق تحميل"],["شامنا جولد","/shamna.html?q=%D8%B4%D8%A7%D9%85%D9%86%D8%A7%20%D8%AC%D9%88%D9%84%D8%AF","تطبيق تحميل"]];
const norm=s=>String(s).toLowerCase().normalize('NFKD').replace(/[\u064B-\u065F\u0670\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').trim();
const mount=()=>{
if(document.getElementById('tn-tools'))return;
const bar=document.createElement('div');bar.id='tn-tools';bar.style.padding='4px 10px';bar.setAttribute('role','group');bar.setAttribute('aria-label','أدوات عرض الموقع');
const make=(label,icon)=>{const b=document.createElement('button');b.type='button';b.innerHTML=icon;b.setAttribute('aria-label',label);b.title=label;b.style.cssText='width:44px;height:44px;min-height:44px;padding:0;justify-content:center;flex:none';b.querySelector('svg').style.cssText='width:22px;height:22px';bar.append(b);return b};
const moon='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.9 13.3A9 9 0 0 1 10.7 3.1 9 9 0 1 0 20.9 13.3Z"/></svg>';
const sun='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/></svg>';
const toggle=make('الوضع الليلي',moon);
const refresh=()=>{const dark=theme==='dark';toggle.innerHTML=dark?sun:moon;toggle.querySelector('svg').style.cssText='width:22px;height:22px';toggle.title=dark?'الوضع الفاتح':'الوضع الليلي';toggle.setAttribute('aria-label',toggle.title);toggle.setAttribute('aria-pressed',String(dark))};refresh();
toggle.addEventListener('click',()=>{theme=theme==='dark'?'light':'dark';root.dataset.tnTheme=theme;try{localStorage.setItem(key,theme)}catch(e){}refresh()});
const search=make('بحث في الموقع','<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg>');

const more=make('أدوات إضافية','<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/></svg>');
const favKey='tn-favorites-v1';
const readFav=()=>{try{const a=JSON.parse(localStorage.getItem(favKey)||'[]');return Array.isArray(a)?a.filter(x=>x&&typeof x.title==='string'&&typeof x.url==='string'&&x.url.startsWith('/')&&!x.url.startsWith('//')):[]}catch(e){return []}};
const saveFav=(a)=>{try{localStorage.setItem(favKey,JSON.stringify(a));return true}catch(e){return false}};
const current={title:document.querySelector('h1')?.textContent.trim()||document.title,url:location.pathname+(new URLSearchParams(location.search).has('q')?'?q='+encodeURIComponent(new URLSearchParams(location.search).get('q')):'')};
let menu, favoritesOnly=false;
more.addEventListener('click',()=>{
if(!menu){menu=document.createElement('dialog');menu.id='tn-more';menu.setAttribute('aria-label','أدوات الموقع');menu.style.cssText='box-sizing:border-box;width:min(90vw,400px);max-height:75vh;overflow:auto;border:1px solid #927ba8;border-radius:16px;padding:16px;background:Canvas;color:CanvasText;direction:rtl;font:inherit';document.body.append(menu)}
menu.replaceChildren();
const head=document.createElement('div');head.style.cssText='display:flex;justify-content:space-between;align-items:center;gap:8px';const title=document.createElement('strong');title.textContent=favoritesOnly?'المفضلة':'المزيد';head.append(title);menu.append(head);
const action=(label,fn,parent=menu)=>{const b=document.createElement('button');b.type='button';b.textContent=label;b.style.cssText='display:block;min-height:44px;padding:8px 12px;margin:6px 0;border:1px solid #927ba8;border-radius:9px;background:transparent;color:inherit;font:inherit;cursor:pointer';b.onclick=fn;parent.append(b);return b};
action('×',()=>menu.close(),head).setAttribute('aria-label','إغلاق');
const status=document.createElement('p');status.setAttribute('role','status');
if(!favoritesOnly){action('المفضلة',()=>{menu.close();favoritesOnly=true;more.click()});action(theme==='dark'?'الوضع الفاتح':'الوضع الليلي',()=>{toggle.click();menu.close()});
action('مشاركة الصفحة',async()=>{const url=location.origin+current.url;try{if(navigator.share){await navigator.share({title:current.title,url});return}if(navigator.clipboard){await navigator.clipboard.writeText(url);status.textContent='تم نسخ الرابط';return}}catch(e){if(e.name==='AbortError')return}const a=document.createElement('a');a.href='https://wa.me/?text='+encodeURIComponent(current.title+' '+url);a.textContent='مشاركة عبر واتساب';a.target='_blank';a.rel='noopener noreferrer';status.replaceChildren(a)});
}
const saved=readFav();const exists=saved.some(x=>x.url===current.url);
if(favoritesOnly)action(exists?'إزالة الصفحة من المفضلة':'حفظ الصفحة في المفضلة',()=>{if(saveFav(exists?saved.filter(x=>x.url!==current.url):[...saved,current])){menu.close();more.click()}else status.textContent='تعذر حفظ المفضلة على هذا الجهاز'});
if(!favoritesOnly){action('العودة إلى أعلى الصفحة',()=>{menu.close();window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})});
if(!matchMedia('(display-mode: standalone)').matches&&!navigator.standalone){
action('تثبيت الموقع على الجهاز',async()=>{if(installPrompt){const p=installPrompt;installPrompt=null;try{await p.prompt();const choice=await p.userChoice;status.textContent=choice.outcome==='accepted'?'تم قبول طلب التثبيت':'تم إلغاء التثبيت'}catch(e){status.textContent='استخدم قائمة المتصفح لتثبيت الموقع'}}else{status.textContent='من قائمة المتصفح اختر تثبيت التطبيق أو إضافة إلى الشاشة الرئيسية، إذا كان الخيار متاحاً.'}});
}
for(const [label,url] of [['الأسعار','/tariffs.html'],['الدعم والخدمات','/support.html'],['من نحن','/about.html'],['سياسة الخصوصية','/privacy-policy.html']]){const a=document.createElement('a');a.href=url;a.textContent=label;a.style.cssText='display:block;padding:10px;color:inherit';menu.append(a)}
}
menu.append(status);if(favoritesOnly){const h=document.createElement('strong');h.textContent='المفضلة';menu.append(h);
if(!saved.length){const p=document.createElement('p');p.textContent='لا توجد صفحات محفوظة بعد';menu.append(p)}
for(const item of saved){const row=document.createElement('div');row.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:8px';const a=document.createElement('a');a.href=item.url;a.textContent=item.title;a.style.color='inherit';row.append(a);action('حذف',()=>{if(saveFav(readFav().filter(x=>x.url!==item.url))){menu.close();more.click()}else status.textContent='تعذر الحذف'},row);menu.append(row)}
}
if(typeof menu.showModal==='function'&&!menu.open)menu.showModal();
});
document.addEventListener('tn-nav-action',e=>{if(e.detail==='search'){search.click()}else{favoritesOnly=e.detail==='favorites';more.click()}});

const target=document.querySelector('header')||document.querySelector('main')||document.body.firstElementChild;
const slot=target?.querySelector('nav.nav,nav.wrap,.wrap')||target;
bar.style.cssText='direction:rtl;display:flex;align-items:center;justify-content:flex-end;gap:2px;flex-wrap:nowrap;padding:0;background:transparent;color:inherit;margin-inline-start:auto;width:max-content;max-width:100%;flex:none';
for(const b of bar.querySelectorAll('button')){b.style.background='transparent';b.style.borderColor='currentColor';b.style.borderRadius='50%';b.style.color='inherit';b.style.opacity='.9'}
if(slot){if(slot.matches('nav.nav,nav.wrap')){const brand=slot.querySelector(':scope > a');if(brand){const row=document.createElement('div');row.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:8px;flex:1 1 auto;min-width:0;max-width:100%';brand.before(row);row.append(brand,bar)}else slot.prepend(bar)}else slot.prepend(bar)}else document.body.prepend(bar);

const syncNav=()=>{if(document.querySelector('#tn-site-quicknav [data-tn-action="search"]'))bar.hidden=true,bar.style.display='none'};syncNav();document.addEventListener('tn-nav-ready',syncNav);
const progress=document.createElement('div');progress.setAttribute('aria-hidden','true');progress.style.cssText='position:fixed;top:0;left:0;width:100%;height:2px;background:#aa79db;transform:scaleX(0);transform-origin:right;pointer-events:none;z-index:1000';document.body.append(progress);
const up=document.createElement('button');up.type='button';up.textContent='↑';up.title='العودة إلى أعلى الصفحة';up.setAttribute('aria-label',up.title);up.style.cssText='position:fixed;inset-inline-start:12px;top:48%;width:40px;height:40px;border:1px solid #927ba8;border-radius:50%;background:#241036e6;color:white;font:22px Arial,sans-serif;z-index:900;cursor:pointer;display:none';document.body.append(up);up.onclick=()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
let queued=false;const updateScroll=()=>{queued=false;const max=document.documentElement.scrollHeight-innerHeight;const y=Math.max(0,window.scrollY);progress.style.transform='scaleX('+Math.min(1,max>0?y/max:0)+')';up.style.display=y>900?'block':'none'};
const schedule=()=>{if(!queued){queued=true;requestAnimationFrame(updateScroll)}};window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule,{passive:true});window.addEventListener('load',schedule,{once:true});schedule();
let dialog;
search.addEventListener('click',()=>{
if(!dialog){dialog=document.createElement('dialog');dialog.id='tn-search';dialog.style.boxSizing='border-box';dialog.style.overflow='hidden';dialog.style.maxHeight='75vh';dialog.style.maxHeight='75dvh';dialog.setAttribute('aria-labelledby','tn-search-label');dialog.innerHTML='<label id="tn-search-label" for="tn-query">ابحث عن خدمة أو تطبيق</label><div style="display:flex;align-items:center;gap:8px"><input id="tn-query" type="search" placeholder="مثلاً: الأسعار، شامنا، الألياف" autocomplete="off" style="flex:1;min-width:0"><button type="button" aria-label="إغلاق البحث" title="إغلاق البحث" style="flex:none;width:44px;height:44px;padding:0;font-size:26px;line-height:1">×</button></div><p role="status"></p><ul style="min-height:0;overflow:auto;overscroll-behavior:contain"></ul>';document.body.append(dialog);
const input=dialog.querySelector('input'),list=dialog.querySelector('ul'),status=dialog.querySelector('[role=status]');
const render=()=>{const terms=norm(input.value).split(/\s+/).filter(Boolean);const matches=catalog.filter(x=>terms.every(t=>norm(x[0]+' '+x[2]).includes(t)));list.replaceChildren();for(const [title,url] of matches.slice(0,30)){const li=document.createElement('li'),a=document.createElement('a');a.href=url;a.textContent=title;li.append(a);list.append(li)}status.textContent=matches.length?'النتائج: '+matches.length:'لا توجد نتائج مطابقة';};input.addEventListener('input',render);dialog.querySelector('button').onclick=()=>dialog.close();dialog.addEventListener('click',e=>{if(e.target===dialog){const b=dialog.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dialog.close()}});dialog.addEventListener('close',()=>{dialog.style.display='none';search.focus()});render();}
if(typeof dialog.showModal==='function'){if(!dialog.open)dialog.showModal();dialog.style.display='flex';dialog.style.flexDirection='column';dialog.querySelector('input').focus()}else{location.href='/';}
});
if(/\/(iptv|shamna)\.html$/.test(location.pathname)){const q=new URLSearchParams(location.search).get('q');if(q){const match=[...document.querySelectorAll('.apps li,.cards li')].find(el=>norm(el.querySelector('h2,h3')?.textContent||'')===norm(q));if(match){match.style.outline='3px solid #b482e5';match.scrollIntoView({block:'center'})}}}
};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount,{once:true});else mount();
})();