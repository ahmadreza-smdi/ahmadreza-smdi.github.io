// Price the twelve monthly request totals locally. No network or storage.
(() => {
"use strict";
const $=id=>document.getElementById(id);
function parse(raw,money){
 const s=raw.trim().replace(/[۰-۹٠-٩]/g,x=>String(x.charCodeAt(0)%16)).replace(/٫/g,".");
 if(!(money?/^[0-9]{1,10}(\.[0-9]{1,6})?$/:/^[0-9]{1,10}$/).test(s)) return null;
 const [a,b=""]=s.split(".");
 const v=BigInt(a)*1000000n+BigInt(b.padEnd(6,"0"));
 return v>1000000000000000n?null:money?v:v/1000000n;
}
function priceYear(values){
 const [fee,cap,extra,rate,...months]=values;
 if(months.length!==12||values.some(n=>typeof n!=="bigint"||n<0n))throw new Error("Check twelve monthly counts and four offer terms");
 let requests=0n,over=0n,lost=0n;
 for(const n of months){
  requests+=n;
  if(n>cap)over+=n-cap;
  else lost+=cap-n;
 }
 const charge=extra*over;
 const subscription=12n*fee+charge;
 const metered=rate*requests;
 // Prices are in millionths. Find a monthly fee in whole cents, rounding down.
 const ceiling=metered<charge?null:((metered-charge)/120000n)*10000n;
 return {requests,over,lost,charge,subscription,metered,ceiling,premium:(lost<over?lost:over)*extra};
}
function priceCarry(values,result,surcharge,freshFirst){
 const [fee,cap,extra,,...months]=values;
 let carry=0n,over=0n;
 for(const n of months){
  const balance=carry+cap;
  if(n>balance)over+=n-balance;
  // Old units expire here. Only unused units from this month's grant survive.
  const due=freshFirst?n:n>carry?n-carry:0n;
  carry=due<cap?cap-due:0n;
 }
 const baseline=result.metered<result.subscription?result.metered:result.subscription;
 const annual=12n*fee+over*extra;
 const bill=annual+12n*surcharge;
 const headroom=baseline-annual;
 const limit=headroom<0n?null:(headroom/120000n)*10000n;
 return {baseline,annual,over,limit,bill,difference:baseline-bill};
}
function activate(){
 const widget=$("api");
 const digits=widget.dataset.digits;
 const local=s=>String(s).replace(/[0-9]/g,n=>digits[Number(n)]).replace(/\./g,digits[0]==="0"?".":"٫").replace(/,/g,digits[0]==="0"?",":"٬");
 const integer=n=>local(n.toString().replace(/\B(?=(\d{3})+(?!\d))/g,","));
 function money(n){
  const fraction=(n%1000000n).toString().padStart(6,"0").replace(/0+$/,"").padEnd(2,"0");
  return integer(n/1000000n)+local("."+fraction);
 }
 const fields=["fee","cap","extra","rate",...Array.from({length:12},(_,i)=>"m"+i)];
 function update(){
  const numbers=fields.map((id,i)=>{
   const n=parse($(id).value,i===0||i===2||i===3);
   $(id).setAttribute("aria-invalid",String(n===null));
   return n;
  });
  const invalid=numbers.includes(null);
  const surcharge=parse($("addon").value,true);
  $("addon").setAttribute("aria-invalid",String(surcharge===null));
  $("carry-problem").hidden=!invalid&&surcharge!==null;
  $("carry-result").hidden=invalid||surcharge===null;
  $("problem").hidden=!invalid;
  $("result").hidden=invalid;
  if(invalid)return;
  const r=priceYear(numbers);
  if(surcharge!==null){
   for(const key of ["old","new"]){
    const c=priceCarry(numbers,r,surcharge,key==="new");
    $("baseline").textContent=money(c.baseline);
    $(key+"-limit").textContent=c.limit===null?"":money(c.limit);
    $(key+"-never").textContent=c.limit===null?widget.dataset.empty:"";
    $(key+"-bill").textContent=money(c.bill);
    const diff=c.difference;
    $(key+"-effect").textContent=widget.dataset[diff>0n?"gain":diff<0n?"loss":"draw"];
    $(key+"-amount").textContent=diff===0n?"":money(diff<0n?-diff:diff);
   }
  }
  for(const key of ["requests","over","lost"])$(key).textContent=integer(r[key]);
  for(const key of ["charge","premium","subscription","metered"])$(key).textContent=money(r[key]);
  const peak=r.subscription>r.metered?r.subscription:r.metered;
  for(const key of ["subscription","metered"])$(key+"-bar").value=peak===0n?0:Number(1000n*r[key]/peak);
  const none=r.ceiling===null;
  $("impossible").textContent=none?widget.dataset.none:"";
  $("ceiling").textContent=none?"":money(r.ceiling);
  $("rounding").hidden=none;
  const diff=r.metered-r.subscription;
  $("outcome").textContent=widget.dataset[diff>0n?"planwin":diff<0n?"paywin":"draw"];
  $("difference").textContent=diff===0n?"":money(diff<0n?-diff:diff);
 }
 function preset(){
  const mode=$("preset").value;
  if(mode==="custom")return;
  $("addon").value=local("0");
  ["150","1000","0.30","0.20"].forEach((value,i)=>$(fields[i]).value=local(value));
  for(let i=0;i<12;i++){
   const n=mode==="0"?1000:mode==="4"?[500,1000,1500][i%3]:
           mode==="pairs"?(i%4<2?500:1500):mode==="low"?(i<6?500:1500):
           mode==="high"?(i<6?1500:500):[500,1500][i%2];
   $("m"+i).value=local(n);
  }
  update();
 }
 for(const id of [...fields,"addon"])$(id).addEventListener("input",()=>{
  $("preset").value="custom";
  update();
 });
 $("preset").addEventListener("change",preset);
 $("preset").value="6";
 preset();
 widget.hidden=false;
}
activate();
})();
