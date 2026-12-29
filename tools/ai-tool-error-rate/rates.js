(() => {
  "use strict";
  const by = id => document.getElementById(id);
  const panel = by("rates");
  const preset = by("preset");
  const fields = ["calls","errors","active","affected"].map(by);
  const digits = panel.dataset.digits;
  const number = n => String(n).replace(/[0-9]/g, d => digits[d]);
  function parse(field) {
    const s = field.value.trim().replace(/[۰-۹٠-٩]/g, c => String(c.charCodeAt(0) % 16));
    return /^[0-9]{1,9}$/.test(s) ? Number(s) : NaN;
  }
  function display(id, numerator, denominator) {
    const k = Math.floor((2000*numerator + denominator)/(2*denominator));
    const mark = k === 0 && numerator > 0 ? "< " : k === 1000 && numerator < denominator ? "> " : "";
    const shown = mark ? (k === 0 ? 1 : 999) : k;
    const value = number(Math.floor(shown/10)) + panel.dataset.point + number(shown%10);
    by(id).textContent = mark + value + panel.dataset.sign;
    by(id+"Count").textContent = number(numerator) + " / " + number(denominator);
    by(id+"Bar").value = numerator / denominator;
  }
  function check() {
    const values = fields.map(parse);
    const [calls, errors, active, affected] = values;
    let bad = values.findIndex((v,i) => !Number.isInteger(v) || (i%2 === 0 && !v));
    let msg = "invalid";
    if (bad < 0) {
      if (errors > calls) { bad = 1; msg = "tooMany"; }
      else if (active > calls) { bad = 2; msg = "tooFew"; }
      else if (affected > active || affected > errors || (errors > 0 && affected === 0)) {
        bad = 3; msg = "impossible";
      } else if (calls - errors < active - affected) {
        bad = 3; msg = "missing";
      }
    }
    fields.forEach((f,i) => f.setAttribute("aria-invalid", String(i === bad)));
    by("message").textContent = bad < 0 ? "" : by("label-"+fields[bad].id).textContent + ". " + panel.dataset[msg];
    by("message").hidden = bad < 0;
    by("result").hidden = bad >= 0;
    if (bad >= 0) return;
    display("perCall",errors,calls);
    display("perRun",affected,active);
    by("extra").textContent = number(errors - affected);
    by("review").textContent = number(affected);
  }
  function select() {
    if (preset.value !== "custom") {
      const row = preset.options[preset.selectedIndex].dataset.counts.split(",");
      fields.forEach((f,i) => { f.value = number(row[i]); });
    }
    check();
  }
  preset.addEventListener("change",select);
  by("reset").addEventListener("click",() => { preset.selectedIndex = 0; select(); });
  fields.forEach(f => f.addEventListener("input",() => { preset.value = "custom"; check(); }));
  select();
  panel.hidden = false;
})();
