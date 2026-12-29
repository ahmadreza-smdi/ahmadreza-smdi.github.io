"use strict";
(()=>{
const $=id=>document.getElementById(id);
const {sample,labels,urls,titles}=JSON.parse($("data").textContent);
const cap=$("cap"),small=$("a"),large=$("b"),pick=$("pick"),group=$("group");
let data=sample,w,n,active=[],state="",line=0;
function parse(raw){
 const rows=[],used=new Set();
 const codes=s=>s.trim()?s.trim().split(/\s+/):[];
 const good=seq=>seq.length<=100 && new Set(seq).size===seq.length &&
   seq.every(x=>/^[A-Za-z0-9._-]{1,40}$/.test(x));
 if(raw.length>60000)return {error:"size"};
 for(const [i,s] of raw.split(/\r\n?|\n/).entries()){
  if(!s.trim())continue;
  const [id,needed,found,...more]=s.split("|").map(x=>x.trim());
  if(found===undefined || more.length || !good([id]) || used.has(id) || !needed ||
     !good(codes(needed)) || !good(codes(found)))return {error:"bad",line:i+1};
  rows.push({id,need:codes(needed),rank:codes(found)});used.add(id);
 }
 if(!rows.length||rows.length>200)return {error:"size"};
 return {rows};
}
function assess(item,a,b){
 const take=item.rank.slice(0,a);
 const extra=item.rank.slice(a,b);
 const first=item.need.filter(x=>take.includes(x));
 const more=extra.filter(x=>item.need.includes(x));
 const wrong=extra.filter(x=>!item.need.includes(x));
 const miss=item.need.filter(x=>!take.includes(x)&&!more.includes(x));
 return {...item,first,more,wrong,miss,gain:more.length>0&&miss.length===0};
}
function display(id,items){
 const tag=$(id);
 tag.dir=items.length?"ltr":"auto";
 tag.textContent=items.length?items.map(x=>data===sample?titles[x]:x).join(" · "):w.empty;
}
function detail(){
 const item=active[pick.selectedIndex];
 $("detail").hidden=!item;
 if(!item)return;
 $("question").textContent=item.question||item.id;
 for(const id of ["need","first","more","miss","wrong"])display(id,item[id]);
}
function draw(){
 const a=Number(small.value),b=Number(large.value);
 const issue=state||(a>=b?"invalid":"");
 $("error").textContent=issue?w[issue]+(line?" "+n(line):""):"";
 $("out").hidden=!!issue;
 if(issue){
  $("detail").hidden=true;active=[];pick.replaceChildren();
  $("question").textContent="";
  for(const id of ["need","first","more","miss","wrong","hit","full","gain","extras","useful","other","caption","total"])$(id).textContent="";
  return;
 }
 const list=data.map(item=>assess(item,a,b));
 const count=f=>list.filter(f).length;
 const sum=k=>list.reduce((v,x)=>v+x[k].length,0);
 const pair=(x,y)=>n(x)+" → "+n(y);
 $("caption").textContent=data===sample?w.sample:w.custom+" · "+n(data.length)+" "+w.count;
 $("hit").textContent=pair(count(x=>x.first.length),count(x=>x.first.length+x.more.length));
 $("full").textContent=pair(count(x=>x.need.length===x.first.length),count(x=>!x.miss.length));
 $("gain").textContent=n(count(x=>x.gain));
 $("extras").textContent=n(sum("more")+sum("wrong"));
 $("useful").textContent=n(sum("more"));
 $("other").textContent=n(sum("wrong"));
 const keep=pick.value;
 active=list.filter(x=>({all:true,gain:x.gain,improved:x.more.length>0,same:x.more.length===0})[group.value]);
 pick.replaceChildren();
 for(const x of active){
  const option=document.createElement("option");option.value=x.id;option.textContent=x.id;
  pick.append(option);
 }
 if(active.some(x=>x.id===keep))pick.value=keep;
 pick.disabled=!active.length;
 $("total").textContent=active.length?n(active.length)+" "+w.count:w.zero;
 detail();
}
function translate(){
 const lang=$("lang").value;
 w=labels[lang];n=new Intl.NumberFormat(lang,{useGrouping:false}).format;
 document.documentElement.lang=lang;
 document.documentElement.dir=lang==="en"?"ltr":"rtl";
 document.title=w.title+" | "+w.name;
 for(const node of document.querySelectorAll("[data-t]"))node.textContent=w[node.dataset.t];
 for(const el of [small,large])for(const opt of el.options)opt.textContent=n(Number(opt.value));
 $("source").href=urls[lang];
 draw();
}
function use(){
 const result=parse(cap.value);
 state=result.error||"";line=result.line||0;
 if(result.rows){data=result.rows;group.value="all";pick.replaceChildren()}
 draw();
 if(!$("out").hidden)$("caption").focus();
}
$("lang").addEventListener("change",translate);
for(const el of [group,small,large])el.addEventListener("change",draw);
pick.addEventListener("change",detail);
cap.addEventListener("input",()=>{state="pending";line=0;draw()});
$("apply").addEventListener("click",use);
$("demo").addEventListener("click",()=>{
 cap.value="Q1 | A B | A C D E B\nQ2 | X Y | X Y Z";
 small.value=3;large.value=5;use();
});
$("reset").addEventListener("click",()=>{
 data=sample;state="";line=0;cap.value="";pick.replaceChildren();
 group.value="gain";small.value=3;large.value=5;draw();
});
translate();$("app").hidden=false;
})();
