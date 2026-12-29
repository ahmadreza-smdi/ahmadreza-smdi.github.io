"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const {bank, words, urls, prompts} = JSON.parse($("archive").textContent);
  const cases = Object.entries(bank);
  const filters = ["request","size","model","kind","grade","case"];
  let position = 0, selected = [], t, number;
  const show = (id, value) => { $(id).textContent = value; };
  const labels = (k) => t[k] || k;
  function page() {
    const item = selected[position];
    $("example").hidden = !item;
    $("back").disabled = position === 0;
    $("next").disabled = position + 1 >= selected.length;
    show("position", item ? number(position + 1) + " / " + number(selected.length) : t.empty);
    if (!item) return;
    const {id, test, model, reply} = item;
    show("idLabel", id + " · " + model);
    show("records", t.records + " " + number(test.records));
    show("code", reply.code);
    show("meaning", labels(reply.code));
    const addition = prompts[$("request").value];
    show("prompt", test.prompt + (addition ? "\n\n" + addition : ""));
    show("reply", reply.text);
    show("key", test.answer + " " + test.why);
    $("original").open = false;
  }
  function apply(keep) {
    const [mode, size, model, kind, grade, key] = filters.map(k => $(k).value);
    const pool = [];
    for (const [id, test] of cases) {
      if (key !== "all" && key !== id) continue;
      if (size !== "all" && (size === "two") !== (test.records === 2)) continue;
      if (kind !== "all" && (kind === "conflict") !== (test.truth === "conflict")) continue;
      for (const [name, reply] of Object.entries(test.replies[mode]).sort(([a],[b]) => a.localeCompare(b))) {
        if (model === "all" || model === name) pool.push({id, test, model:name, reply});
      }
    }
    selected = pool.filter(r => grade === "all" || grade === r.reply.code);
    if (!keep) position = 0;
    show("found", number(selected.length) + " " + t.outOf + " " + number(pool.length));
    show("count", t.count + " " + number(new Set(selected.map(r => r.id)).size));
    show("reason", labels(mode));
    page();
  }
  function translate() {
    const lang = $("language").value;
    t = words[lang];
    number = n => String(n).replace(/[0-9]/g, v => t.digits[Number(v)]);
    const doc = document.documentElement;
    doc.lang = lang;
    doc.dir = lang === "en" ? "ltr" : "rtl";
    document.title = t.title + " | " + t.name;
    document.querySelectorAll("[data-word]").forEach(el => {el.textContent = t[el.dataset.word];});
    $("source").href = urls[lang];
    apply(true);
  }
  function load(values) {
    filters.forEach((key, index) => { $(key).value = values[index]; });
    apply(false);
  }
  for (const [id] of cases) $("case").add(new Option(id, id));
  for (const key of filters) $(key).addEventListener("change", () => apply(false));
  $("language").addEventListener("change", translate);
  $("back").addEventListener("click", () => { if (position > 0) { position--; page(); } });
  $("next").addEventListener("click", () => { if (position + 1 < selected.length) { position++; page(); } });
  $("chairs").addEventListener("click", () => load(["ordinary","all","all","conflict","all","P8911"]));
  $("long").addEventListener("click", () => load(["ordinary","many","all","conflict","SILENT","all"]));
  $("short").addEventListener("click", () => load(["ordinary","two","all","conflict","SILENT","all"]));
  $("reset").addEventListener("click", () => load(["ordinary","all","all","all","all","all"]));
  translate();
  $("long").click();
  $("reader").hidden = false;
})();
