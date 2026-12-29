(() => {
  "use strict";
  const agenda = document.querySelector(".agenda");
  const questions = Array.from(document.querySelectorAll(".question"));
  const list = document.getElementById("open");
  const count = new Intl.NumberFormat(document.documentElement.lang);
  function refresh() {
    const totals = {waiting: 0, seen: 0, skipCase: 0};
    const links = document.createDocumentFragment();
    for (const section of questions) {
      const status = section.querySelector("select").value;
      const key = status === "seen" || status === "skipCase" ? status : "waiting";
      totals[key]++;
      section.dataset.state = key;
      if (key !== "waiting") continue;
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = "#" + section.id;
      link.textContent = section.querySelector("h2").textContent;
      item.append(link);
      links.append(item);
    }
    list.replaceChildren(links);
    list.hidden = totals.waiting === 0;
    document.getElementById("none").hidden = !list.hidden;
    for (const target of agenda.querySelectorAll("[data-count]")) {
      target.textContent = count.format(totals[target.dataset.count]);
    }
  }
  refresh();
  for (const section of questions) {
    section.querySelector("select").addEventListener("change", refresh);
    section.querySelector(".choice").hidden = false;
  }
  window.addEventListener("pageshow", refresh);
  window.addEventListener("beforeprint", refresh);
  document.getElementById("print").addEventListener("click", () => window.print());
  agenda.hidden = false;
})();
