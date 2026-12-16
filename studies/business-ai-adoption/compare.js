'use strict';
(() => {
const $=id=>document.getElementById(id);
const {ids,packed,refs,notes,countries:C,bands:B,fields:F}=JSON.parse($('facts').textContent);
// Signed little-endian hundredths, one reserved missing sentinel, independent flags.
const words=new DataView(Uint8Array.from(atob(packed),x=>x.charCodeAt(0)).buffer);
const G=Object.create(null);
ids.forEach((id,r)=>{
 G[id]=[ids[refs[r]]||null,F.map((_,i)=>{
  const j=r*F.length+i,x=words.getInt16(j*2,true),v=x===-32768?null:x;
  return notes[j]?[v,notes[j]]:v;
 })];
});
const fa=document.documentElement.lang==='fa';
const l=(en,ir)=>fa?ir:en;
const local=s=>fa?String(s).replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[d]).replace(/\./g,'٫'):String(s);
const ui=[$('mode'),$('geo'),$('band')], [m,g,b]=ui;
const sets=[
 [l('AI use · All firms in scope','استفاده از هوش مصنوعی · کل بنگاه‌های مشمول'),['TANY','EC']],
 [l('Purposes · Among AI users','کاربردها · از میان کاربران هوش مصنوعی'),F.slice(6,13)],
 [l('How they got it · Among AI users','شیوهٔ تهیه · از میان کاربران هوش مصنوعی'),F.slice(13,18)],
 [l('Reasons · Among non-users who considered AI','دلایل · از میان بنگاه‌هایی که استفاده را بررسی کرده‌اند ولی کاربر نیستند'),F.slice(18,26)],
 [l('Earlier use · All firms in scope, each year','استفاده در گذشته · کل بنگاه‌های مشمول در هر سال'),[...F.slice(0,4),'change']]
];
const labels=l(['2021','2023','2024','2025','Using AI','Considered, currently not using','Marketing or sales','Production or services','Administration or management','Logistics','IT security','Accounting or finance','Research or innovation','Developed by staff','Developed by an outside provider','Open source','Closed source','Either type of software or both','High cost','Missing expertise','Systems incompatible','Data access or quality','Privacy concerns','Unclear legal consequences','Ethical concerns','No useful application','2021–26 change (points)'],
['۲۰۲۱','۲۰۲۳','۲۰۲۴','۲۰۲۵','استفاده از هوش مصنوعی','بررسی کرده‌اند ولی استفاده نمی‌کنند','بازاریابی یا فروش','تولید یا خدمات','اداره و مدیریت','تدارکات','امنیت فناوری اطلاعات','حسابداری یا امور مالی','پژوهش یا نوآوری','ساخت توسط کارکنان','ساخت توسط تأمین‌کنندهٔ بیرونی','متن‌باز','متن‌بسته','نرم‌افزار متن‌باز، متن‌بسته یا هر دو','هزینهٔ زیاد','کمبود تخصص','ناسازگاری با سیستم‌ها','دسترسی یا کیفیت داده','حریم خصوصی','ابهام در پیامدهای حقوقی','ملاحظات اخلاقی','نبود کاربرد مفید','تغییر از ۲۰۲۱ تا ۲۰۲۶ (واحد درصد)']);
const label=k=>labels[F.indexOf(k)];
const missing=l('not published','منتشر نشده');
const flags={n:l('not significant','معنادار نیست'),be:l('break and estimate','تغییر سری و برآورد'),e:l('estimate','برآورد'),u:l('low reliability','اطمینان پایین'),b:l('series break','شکست سری زمانی'),'|C':l('confidential','محرمانه')};
flags['C|']=flags['|C'];
function read(id,k){
 const val=G[id][1][F.indexOf(k)];
 const [v,f='']=Array.isArray(val)?val:[val];
 const raw=v===null?'':(v/100).toFixed(1);
 const show=raw===''?missing:local(raw)+(k==='change'?'':l('%','٪'));
 return {v,f,raw,show:show+(f?' · '+flags[f]:'')};
}
function add(p,t,s,cls=''){
 const el=document.createElement(t);el.textContent=s;el.className=cls;p.append(el);return el;
}
const desc=id=>{const [mode,c,k]=id.split('.');return C[c]+' · '+B[mode][k]};
const keys=Object.keys(G).filter(i=>G[i][0]);
const valid=new Set(keys);
const idNow=()=>ui.map(s=>s.value).join('.');
function fill(select,choices,keep){
 select.replaceChildren(...choices.map(([v,n])=>new Option(n,v)));
 if(choices.some(([v])=>v===keep))select.value=keep;
}
let csv=[];
function render(id,update){
 if(!valid.has(id)) id='size.EU27_2020.10-49';
 const [mode,c,k]=id.split('.');
 m.value=mode;
 fill(g,Object.entries(C).map(([v,n])=>[v,v==="EU27_2020"?l("EU","اتحادیهٔ اروپا"):n]).filter(([v])=>keys.some(x=>x.startsWith(mode+'.'+v+'.'))),c);
 const available=Object.entries(B[mode]).filter(([v])=>valid.has([mode,g.value,v].join('.')));
 fill(b,available,k);
 $('bandName').textContent=mode==='size'?l('People employed','تعداد شاغلان'):l('Industry · 10+ people','صنعت · دست‌کم ۱۰ شاغل');
 id=idNow();
 const ref=G[id][0], name=desc(id), csvBase=desc(ref);
 const base=csvBase.replace(/ · C10-T951_X_L$/, '');
 const rate=read(id,'TANY'),count=Math.round(rate.v/100),loc=c==='EU27_2020'?l('the EU','اتحادیهٔ اروپا'):C[c];
 const who=mode==='size'?l('firms with '+B.size[k],'بنگاه با '+B.size[k]):l('firms with 10+ people in '+B.sector[k].split(' · ')[0],'بنگاه با دست‌کم ۱۰ شاغل در بخش '+B.sector[k].split(' · ')[0]);
 const how=count>0&&count<100?l('About '+count+' in 100 ','حدود '+local(count)+' بنگاه از هر ۱۰۰ '):l(rate.show.split(' · ')[0]+' of ',rate.show.split(' · ')[0]+' از ');
 $('plain').textContent=l(how+who+' in '+loc+' used AI in 2026.', 'در سال ۲۰۲۶ در '+loc+'، '+how+who+' از هوش مصنوعی استفاده کردند.')+(rate.f?' · '+flags[rate.f]:'');
 $('selected').textContent=name;
 $('reference').textContent=base;
 for(const [el,who] of [['selectedRate',id],['referenceRate',ref]]){
  const x=read(who,'TANY');$(el).textContent=x.show;$(el).className=x.f?'long':'';
 }
 $('live').textContent=$('plain').textContent+' · '+l('Reference','مبنا')+' '+base+' '+read(ref,'TANY').show;
 $('results').replaceChildren();
 csv=[['selection','selection_label','reference','reference_label','population','year','code','item','unit','value','flag','reference_value','reference_flag']];
 sets.forEach(([title,items],index)=>{
   const t=add($('results'),'table','');add(t,'caption',title);
   const tr=t.createTHead().insertRow();
   for(const h of [index===4?l('Year','سال'):local(2026),l('Selected','انتخاب شما'),l('Reference','مبنا')])add(tr,'th',h).scope='col';
   const body=t.createTBody();
   for(const key of items){
     const a=read(id,key),r=read(ref,key),row=body.insertRow();
     row.dataset.code=key;add(row,'th',label(key)).scope='row';
     for(const x of [a,r]){const td=add(row,'td',x.show,x.v===null?'missing':'');td.dataset.flag=x.f;td.dataset.raw=x.raw}
     csv.push([id,name,ref,csvBase,title,index===4?(key==='change'?'2021-2026':key):'2026',key,label(key),key==='change'?'pp':'percent',a.raw,a.f,r.raw,r.f]);
   }
 });
 const pick=i=>sets[i][1].filter(x=>{const a=read(id,x);return x!=="AEITHER"&&!a.f&&a.v!==null}).sort((x,y)=>read(id,y).v-read(id,x).v)[0];
 const topic=i=>pick(i)?label(pick(i)):null;
 const p=topic(1),a=topic(2),r=topic(3);
 $('questions').replaceChildren();
 for(const q of [
   p?l('For “'+p+'”, what would we do differently with a better answer?','در «'+p+'» پاسخ بهتر کدام تصمیم را تغییر می‌دهد؟'):l('Which decision could we observe here before testing AI?','قبل از آزمون، کدام تصمیم را می‌توانیم بررسی کنیم؟'),
   r?l('Who could stop a trial over “'+r+'”, and what would resolve their concern?','چه کسی می‌تواند به دلیل «'+r+'» آزمایش را متوقف کند؟ برای رفع نگرانی او چه لازم است؟'):l('Which local risk would make us stop when peer data is missing?','وقتی دادهٔ مشابه نداریم، کدام ریسک داخلی دلیل توقف است؟'),
   a?l('What does each accepted result cost after checks and rework under this route — “'+a+'”?','با روش «'+a+'»، هزینهٔ هر خروجی پذیرفته‌شده با بازبینی و اصلاح چقدر است؟'):l('What does one accepted result cost today, including every correction?','امروز با احتساب همهٔ اصلاحات، هزینهٔ یک خروجی پذیرفته‌شده چقدر است؟')
 ])add($('questions'),'li',q);
 $('share').href='#compare/'+id;
 if(update){try{history.replaceState(null,'','#compare/'+id)}catch{location.hash='compare/'+id}}
}
const fromHash=()=>location.hash.slice(9);
ui.forEach((s,i)=>s.onchange=()=>{
 const id=idNow(),prefix=m.value+'.'+g.value+'.';
 render(valid.has(id)?id:keys.find(x=>x.startsWith(prefix)&&(i!==0||m.value!=='sector'||x.endsWith('.M')))||keys.find(x=>x.startsWith(prefix))||keys.find(x=>x.startsWith(m.value+'.')),true);
});
window.addEventListener('hashchange',()=>{if(valid.has(fromHash())){render(fromHash(),false);$('compare').scrollIntoView()}});
$('print').onclick=()=>window.print();
$('share').onclick=async ev=>{
 ev.preventDefault();
 try{await navigator.clipboard.writeText($('share').href);$('live').textContent=l('Link copied','پیوند کپی شد')}
 catch{$('link').hidden=false;$('link').value=$('share').href;$('link').select()}
};
$('csv').onclick=()=>{
 const quote=v=>'"'+v.replace(/"/g,'""')+'"';
 const url=URL.createObjectURL(new Blob(['\ufeff'+csv.map(r=>r.map(quote).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));
 const a=document.createElement('a');a.href=url;a.download=idNow()+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),10000);
};
render(fromHash(),false);$('controls').hidden=false;$('loading').hidden=true;
if(valid.has(fromHash()))$('compare').scrollIntoView();
})();
