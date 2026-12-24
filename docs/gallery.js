"use strict";

const byId = id => document.getElementById(id);
const frequency = byId("frequency");
const shape = byId("shape");

// Draw a family of curves with a small phase offset between adjacent lines.
function draw() {
  const n = frequency.valueAsNumber;
  const curves = document.createDocumentFragment();
  for (let line = 0; line < 36; line++) {
    const phase = line / 35;
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    let d = "";
    for (let i = 0; i <= 560; i++) {
      const t = (i / 560) * 2 * Math.PI;
      let x, y;
      if (shape.value === "sine") {
        x = i;
        const amplitude = 107 * Math.sin(t / 2);
        y = 132 - amplitude * Math.sin(n * t + 2.4 * phase - 1.2) + 26 * (phase - 0.5);
      } else if (shape.value === "orbit") {
        x = 280 + 235 * Math.sin(t + phase * 0.95);
        y = 132 - 108 * Math.sin(n * t);
      } else {
        const radius = 122 * Math.cos(n * t + phase * 1.1);
        x = 280 + radius * Math.cos(t);
        y = 132 - radius * Math.sin(t);
      }
      d += (i ? "L" : "M") + x.toFixed(1) + " " + y.toFixed(1);
    }
    path.setAttribute("d", d);
    curves.append(path);
  }
  byId("curves").replaceChildren(curves);
  byId("curve-title").textContent = shape.selectedOptions[0].text + ", frequency " + n;
  byId("value").value = n;
}
shape.addEventListener("change", draw);
frequency.addEventListener("input", draw);
byId("reset").addEventListener("click", () => {
  if (byId("curve-view").hidden) return;
  shape.selectedIndex = 0;
  frequency.value = frequency.defaultValue;
  draw();
});
draw();
byId("playground").hidden = false;

const search = byId("search");
const buttons = [...document.querySelectorAll("[data-filter]")];
const projects = [...document.querySelectorAll("article")];
const params = new URLSearchParams(location.search);
let category = buttons.find(b => b.dataset.filter === params.get("category"))?.dataset.filter ?? "all";
search.value = params.get("q") ?? "";

function filterProjects() {
  const terms = search.value.trim().toLowerCase().split(/\s+/);
  let count = 0;
  for (const button of buttons) {
    button.setAttribute("aria-pressed", String(category === button.dataset.filter));
  }
  for (const project of projects) {
    const text = project.textContent.toLowerCase();
    project.hidden = (category !== "all" && project.dataset.category !== category)
      || !terms.every(term => text.includes(term));
    if (!project.hidden) count++;
  }
  byId("count").textContent = count;
  byId("empty").hidden = count > 0;

  if (location.protocol !== "file:") {
    const url = new URL(location.href);
    if (category === "all") url.searchParams.delete("category");
    else url.searchParams.set("category", category);
    if (search.value.trim()) url.searchParams.set("q", search.value.trim());
    else url.searchParams.delete("q");
    history.replaceState(null, "", url);
  }
}
for (const button of buttons) {
  button.addEventListener("click", () => {
    category = button.dataset.filter;
    filterProjects();
  });
}
search.addEventListener("input", filterProjects);
byId("clear").addEventListener("click", () => {
  category = "all";
  search.value = "";
  filterProjects();
  search.focus();
});
document.querySelector(".search").hidden = false;
document.querySelector(".filters").hidden = false;
filterProjects();

const dialog = document.querySelector("dialog");
const enlarged = dialog.querySelector("img");
for (const preview of document.querySelectorAll(".preview")) {
  preview.addEventListener("click", event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    enlarged.src = preview.href;
    enlarged.alt = preview.querySelector("img").alt;
    byId("preview-title").textContent = preview.closest("article").querySelector("h3").textContent;
    dialog.showModal();
  });
}
dialog.querySelector("button").addEventListener("click", () => dialog.close());
dialog.addEventListener("click", event => {
  if (event.target === dialog) dialog.close();
});
