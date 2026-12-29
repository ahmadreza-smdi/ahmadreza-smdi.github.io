"use strict";
(() => {
  const get = id => document.getElementById(id);
  const panel = get("stock-demo");
  const words = panel.dataset;
  const number = n => String(n).replace(/[0-9]/g, c => words.digits[c]);
  const decision = (first, second) =>
    words.pair.replace("{first}", first ? words.yes : words.no)
              .replace("{second}", second ? words.yes : words.no);
  function show() {
    const x = Number(get("available").value);
    const a = Number(get("order-a").value), b = Number(get("order-b").value);
    const first = a <= x;
    const second = b <= x;
    const shortage = Math.max(0, (first ? a : 0) + (second ? b : 0) - x);
    const next = b <= x - (first ? a : 0);
    const reversed = a <= x - (second ? b : 0);
    get("together").textContent = decision(first, second);
    get("sequential").textContent = decision(first, next);
    get("opposite").textContent = decision(reversed, second);
    get("deficit").textContent = shortage ? words.deficit.replace("{n}", number(shortage)) : words.safe;
    get("remainder").textContent = words.left.replace("{n}", number(x - (first ? a : 0) - (next ? b : 0)));
    get("priority").textContent = (reversed === first && next === second) ? words.equal : words.switched;
    get("reference").textContent = "P" + [a, b, x].map(n => String(n).padStart(2, "0")).join("-");
  }
  ["available", "order-a", "order-b"].forEach(id => get(id).addEventListener("change", show));
  window.addEventListener("pageshow", show);
  show();
  panel.hidden = false;
})();
