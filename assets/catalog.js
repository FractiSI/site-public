"use strict";
const query = document.getElementById("query");
const category = document.getElementById("category");
const status = document.getElementById("status");
const clear = document.getElementById("clear");
const controls = document.querySelector(".filter");
const rows = [...document.querySelectorAll(".repo-list li")];
function filter() {
  const term = query.value.trim().toLowerCase();
  let count = 0;
  for (const row of rows) {
    const match = (!category.value || row.dataset.category === category.value)
      && row.textContent.toLowerCase().includes(term);
    row.hidden = !match;
    count += Number(match);
  }
  status.textContent = count === 0
    ? "No matching repositories. Try clearing filters."
    : count + " of " + rows.length + " repositories";
}
if (query && category && status && clear && controls) {
  controls.hidden = false;
  query.addEventListener("input", filter);
  category.addEventListener("change", filter);
  clear.addEventListener("click", () => {
    query.value = "";
    category.value = "";
    filter();
    query.focus();
  });
  filter();
}
