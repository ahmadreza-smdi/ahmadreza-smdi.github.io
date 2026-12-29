// Run the actual calculator against a minimal local document. No network or packages.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const code = fs.readFileSync(path.join(__dirname, "../tools/ai-api-cost-calculator/bill.js"), "utf8");
const fields = ["fee", "cap", "extra", "rate", ...Array.from({length: 12}, (_, i) => "m"+i)];
for (const digits of ["0123456789", "۰۱۲۳۴۵۶۷۸۹", "٠١٢٣٤٥٦٧٨٩"]) {
  const elements = {};
  function id(key) {
    return elements[key] ??= {
      addEventListener(event, callback) { this[event] = callback; },
      setAttribute(k,v) { this[k] = v; }
    };
  }
  id("api").dataset = {digits, planwin:"subscription", paywin:"metered", draw:"tie", none:"no fee", empty:"too high",gain:"gain",loss:"loss"};
  vm.runInNewContext(code, {document:{getElementById:id}}, {timeout: 2000});
  function edit(name, text) {
    id(name).value = text;
    id(name).input();
  }
  const normalized = key => id(key).textContent.replace(/[۰-۹٠-٩]/g,s=>s.charCodeAt(0)%16)
    .replace(/[٬,]/g,"").replace(/٫/g,".");
  function preset(k) { id("preset").value = k; id("preset").change(); }
  for (const [k, limit, choice] of [["0","200.00","subscription"],["4","150.00","tie"],["6","125.00","metered"]]) {
    preset(k);
    assert.equal(normalized("ceiling"), limit);
    assert.equal(id("outcome").textContent, choice);
    assert.equal(normalized("requests"), "12000");
  }
  edit("fee","۱۲۵");
  assert.equal(id("outcome").textContent,"tie");
  edit("fee","١٢٥٫٠١");
  assert.equal(normalized("difference"),"0.12");
  edit("extra","1");
  assert.equal(id("impossible").textContent,"no fee");
  assert.equal(normalized("ceiling"),"");
  preset("0");
  edit("rate","0.000019");
  assert.equal(normalized("ceiling"), "0.01");
  for (const f of fields) {
    const saved = id(f).value;
    for (const invalid of ["", "1000000001", "1.0000001", "2e3", "100,000", "-1"]) {
      edit(f, invalid);
      assert.equal(id(f)["aria-invalid"],"true");
      assert(id("result").hidden && !id("problem").hidden);
    }
    edit(f, saved);
    assert(!id("result").hidden && id("problem").hidden);
  }
  for (const [k, old, fresh] of [
    ["6","50.00","50.00"], ["pairs","50.00","12.50"],
    ["low","0.00",""], ["high","",""], ["0","0.00","0.00"]
  ]) {
    preset(k);
    assert.equal(normalized("old-limit"),old);
    assert.equal(normalized("new-limit"),fresh);
    assert.equal(id("old-never").textContent,old?"":"too high");
    assert.equal(id("new-never").textContent,fresh?"":"too high");
  }
  preset("pairs");
  edit("addon","۱۲٫۵۰");
  assert.equal(id("new-effect").textContent,"tie");
  assert.equal(normalized("baseline"),"2400.00");
  edit("addon","١٢٫٥١");
  assert.equal(normalized("old-bill"),"1950.12");
  assert.equal(normalized("new-bill"),"2400.12");
  assert.equal(normalized("old-amount"),"449.88");
  assert.equal(normalized("new-amount"),"0.12");
  assert.equal(id("old-effect").textContent,"gain");
  assert.equal(id("new-effect").textContent,"loss");
  for (const bad of ["","-2","1000000001","2e3","0.0000001","3,2"]) {
    edit("addon",bad);
    assert(id("carry-result").hidden && !id("carry-problem").hidden);
    assert(!id("result").hidden);
  }
  edit("addon","0");
  assert(!id("carry-result").hidden && id("carry-problem").hidden);
  edit("m11","");
  assert(id("carry-result").hidden && id("result").hidden);
  preset("6");
  edit("extra","0.111111");
  edit("rate","0.160001");
  assert.equal(normalized("old-limit"),"10.00");
  edit("addon","10.001");
  assert.equal(id("old-effect").textContent,"tie");
  for (const f of fields) edit(f,"0");
  assert.equal(normalized("ceiling"),"0.00");
  assert.equal(id("outcome").textContent,"tie");
  for (const f of fields) edit(f,"1000000000");
  assert.equal(normalized("metered"),"12000000000000000000.00");
  assert.equal(normalized("ceiling"), "1000000000000000000.00");
}
console.log("PASS API subscription fee ceilings, exact arithmetic, localized input and invalid states");
