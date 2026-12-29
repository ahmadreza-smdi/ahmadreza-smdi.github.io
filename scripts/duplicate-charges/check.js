"use strict";
const by = id => document.getElementById(id);
const {words, urls, amounts, reported, fixed, accepted} = JSON.parse(by("data").textContent);
const scale = 1000000n;
const lines = [...document.querySelectorAll('input[type="checkbox"]')];
const fields = [...document.querySelectorAll('input[type="text"]')];
let custom = false, lang = 'en', stale = false;

function parse(raw, integer) {
  const num = raw.trim().replace(/[۰-۹٠-٩]/g, c => String(c.charCodeAt(0) & 15)).replace(/٫/g, ".");
  if (!(integer ? /^\d{1,9}$/ : /^\d{1,9}(\.\d{1,6})?$/).test(num)) throw "input";
  if (integer) return BigInt(num);
  const [whole, fraction = ""] = num.split(".");
  return BigInt(whole + fraction.padEnd(6, "0"));
}
function fmt(m) {
  const digits = m.toString().padStart(7,"0");
  const part = digits.slice(-6).replace(/0+$/,"").padEnd(2,"0");
  return digits.slice(0,-6)+"."+part;
}
function range(a,b) { return a === b ? fmt(a) : fmt(a)+" – "+fmt(b); }
function unit([gross,n,yes,maybe]) {
  if (!n) throw "zero";
  if (yes+maybe>gross) throw "high";
  return {lo:gross-yes-maybe, hi:gross-yes, n};
}
function verdict(a,b) {
  const x = a.hi*b.n - b.lo*a.n, y = b.hi*a.n - a.lo*b.n;
  if (x<0n) return 'A';
  if (y<0n) return 'B';
  if (x===0n && y===0n) return 'tie';
  return x===0n ? 'aTie' : y===0n ? 'bTie' : 'open';
}
function values(prefix) {
  return ["total","tasks","confirmed","pending"].map(k=>parse(by(prefix+k).value,k==="tasks"));
}
function show() {
  const w = words[lang];
  by("message").textContent="";
  by("result").hidden=true;
  by("answer").textContent="";
  by("currency").hidden=custom;
  by("summary").hidden=custom;
  if (custom && stale) { by("message").textContent=w.stale; return; }
  const paid = lines.reduce((s,c,i)=>s+(c.checked?BigInt(amounts[i]):0n),0n);
  const left = BigInt(amounts.reduce((x,y)=>x+y,0))-paid;
  by("paid").textContent=fmt(paid);
  by("left").textContent=fmt(left);
  try {
    const a=unit(custom?values("A"):[BigInt(reported),BigInt(accepted),paid,left]);
    const b=unit(custom?values("B"):[BigInt(fixed),BigInt(accepted),0n,0n]);
    for (const [k,v] of [["A",a],["B",b]]) {
      by(k+"unit").textContent=range(v.lo/v.n,(v.hi+v.n-1n)/v.n);
      by(k+"batch").textContent=range(v.lo,v.hi);
      by(k+"done").textContent=v.n.toString();
    }
    by("answer").textContent=w[verdict(a,b)];
    by("result").hidden=false;
  } catch(e) {
    if (!["input","zero","high"].includes(e)) throw e;
    by("message").textContent=w[e];
  }
}
function select(which) {
  lines.forEach((v,i)=>{v.checked=which.includes(i);});
  show();
}
function display(isCustom) {
  custom=isCustom;
  for (const id of ["demo","custom"]) {
    const active=custom===(id==="custom");
    by(id).setAttribute("aria-pressed",String(active));
    by(id+"Panel").hidden=!active;
  }
  show();
}
function translate() {
  lang=by("lang").value;
  document.documentElement.lang=lang;
  document.documentElement.dir=lang==="en"?"ltr":"rtl";
  document.title=words[lang].title+" | Ahmadreza Samadi";
  document.querySelectorAll("[data-t]").forEach(n=>{n.textContent=words[lang][n.dataset.t];});
  by("source").href=urls[lang];
  show();
}
by("lang").addEventListener("change",translate);
by("demo").onclick=()=>display(false);
by("custom").onclick=()=>display(true);
by("remove").onclick=()=>select([]);
by("one").onclick=()=>select([0]);
by("two").onclick=()=>select([3,4]);
by("all").onclick=()=>select([0,1,2,3,4]);
lines.forEach(c=>c.onchange=show);
fields.forEach(n=>{n.oninput=()=>{stale=true;show();};});
by("compare").onclick=()=>{stale=false;show();};
by("reset").onclick=()=>{fields.forEach(n=>n.value=n.defaultValue);stale=false;show();};
by("app").hidden=false;
translate();
