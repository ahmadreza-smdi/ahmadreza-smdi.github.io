"use strict";
(() => {
  const byId = id => document.getElementById(id);
  const {rows, words, digits} = JSON.parse(byId("data").textContent);
  const groups = ["small", "medium", "large"];
  const el = (tag, value) => {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = value;
    return node;
  };
  function render() {
    const lang = byId("language").value;
    const t = words[lang];
    const local = a => String(a).replace(/\d/g, x => digits[lang][x]).replace(".", lang === "en" ? "." : "٫");
    const number = x => local((x / 10).toFixed(1));
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "en" ? "ltr" : "rtl";
    document.title = t.title + " | " + t.name;
    document.querySelectorAll("[data-word]").forEach(node => {node.textContent = t[node.dataset.word];});
    function options(key, items, fallback) {
      const field = byId(key), previous = field.value || fallback;
      field.replaceChildren(...items.map(([v, s]) => new Option(s, v)));
      field.value = previous;
      return field.value;
    }
    const names = rows.map(r => [r.geo, t.places[r.geo]]);
    const left = options("left", names, "ES"), right = options("right", names, "EU27_2020");
    const year = Number(options("period", [2025, 2026].map(y => [y, local(y - 1) + " – " + local(y)]), "2026"));
    function card(code) {
      const r = rows.find(v => v.geo === code);
      const section = el("section");
      section.append(el("h2", t.places[code]));
      if (r.panel === "series_break" || r.panel === "missing_rate") section.append(el("p", t[r.panel]));
      for (const k of groups) {
        const part = el("div");
        part.append(el("h3", t[k]));
        for (const y of [year - 1, year]) {
          const key = k + "_" + y, value = r[key + "_pct"];
          const line = el("div");
          line.className = "line";
          line.append(el("span", local(y)));
          const track = el("span");
          if (value !== null) {
            const bar = el("meter");
            bar.max = 1000;
            bar.value = value;
            bar.setAttribute("aria-hidden", "true");
            track.append(bar);
          }
          const share = value === null ? t.missing : number(value) + (lang === "en" ? "%" : "٪");
          line.append(track, el("strong", share + (r[key + "_flag"] === "b" ? " *" : "")));
          part.append(line);
        }
        const gain = r[k + "_gain_" + year + "_pp"];
        const delta = el("p", t.increase + " ");
        const value = el("bdi", gain === null ? "—" : (gain > 0 ? "+" : "") + number(gain));
        value.dir = "ltr";
        delta.append(value);
        part.append(delta);
        section.append(part);
      }
      const top = r["largest_gain_" + year], lead = r["lead_" + year + "_pp"];
      if (top) {
        const note = el("aside");
        note.append(el("strong", t.leader + " · " + t[top]));
        note.append(el("p", t.lead + " · " + number(lead)));
        if (lead <= 10) note.append(el("p", t.closeNote));
        section.append(note);
      }
      return section;
    }
    byId("result").replaceChildren(card(left), card(right));
    byId("app").hidden = false;
  }
  document.querySelectorAll("select").forEach(s => s.addEventListener("change", render));
  render();
})();
