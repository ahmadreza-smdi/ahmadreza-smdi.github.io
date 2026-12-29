"use strict";
(() => {
  const id = name => document.getElementById(name);
  const input = id("query"), file = id("file"), status = id("status");
  const text = JSON.parse(id("labels").textContent);
  const digits = n => String(n).replace(/[0-9]/g, s => text.digits[Number(s)]);
  function normalize(value) {
    return value.normalize("NFKC").toLowerCase().replace(/[\u064B-\u065F\u0670\u0640]/g, "")
      .replace(/[يى]/g, "ی").replace(/ك/g, "ک").replace(/[٠-٩۰-۹]/g, d => String(d.charCodeAt(0) & 15))
      .replace(/[\s._/\u200C\u200D-]+/g, " ").trim();
  }
  const rows = Array.from(document.querySelectorAll("article[data-hash]"), el => ({
    el, words: normalize(el.dataset.terms + " " + el.querySelector("a").textContent + " " +
      Array.from(el.querySelectorAll("code"), node => node.textContent).join(" ")), hash: el.dataset.hash
  }));
  let request = 0;
  function show(accept, message) {
    let count = 0;
    for (const row of rows) {
      row.el.hidden = !accept(row);
      if (!row.el.hidden) count++;
    }
    status.textContent = message || (count ? text.found.replace("{n}", digits(count)) : text.none);
  }
  function search() {
    request++;
    file.value = "";
    const terms = normalize(input.value).split(" ");
    show(row => terms.every(t => row.words.includes(t)));
  }
  input.addEventListener("input", search);
  id("reset").addEventListener("click", () => {
    input.value = "";
    search();
    input.focus();
  });
  async function identify() {
    const selected = file.files[0];
    if (!selected) return search();
    input.value = "";
    const token = ++request;
    const none = statusText => show(() => false, statusText);
    if (!rows.some(r => Number(r.el.dataset.bytes) === selected.size)) return none(text.unmatched);
    if (!globalThis.crypto?.subtle || !selected.arrayBuffer) return none(text.unavailable);
    none(text.wait);
    try {
      const digest = await crypto.subtle.digest("SHA-256", await selected.arrayBuffer());
      if (token !== request) return;
      const hash = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, "0")).join("");
      if (!rows.some(r => r.hash === hash)) return none(text.unmatched);
      show(row => row.hash === hash, text.match);
    } catch (error) {
      if (token === request) none(text.unavailable);
    }
  }
  file.addEventListener("change", identify);
  input.value = "";
  search();
  id("controls").hidden = false;
})();
