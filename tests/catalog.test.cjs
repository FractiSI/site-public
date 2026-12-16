// Tests the actual filter script with a dependency-free DOM fixture.
const assert = require("node:assert/strict");
const vm = require("node:vm");
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const events = {};
const query = {value: "", addEventListener: (_, cb) => events.query = cb, focus(){this.focused=true}};
const category = {value: "", addEventListener: (_, cb) => events.category = cb};
const clear = {addEventListener: (_, cb) => events.clear = cb};
const status = {textContent: ""};
const controls = {hidden: true};
const rows = [
  {dataset: {category: "World models"}, textContent: "Frontier model"},
  {dataset: {category: "Computing"}, textContent: "Fractal computer"},
  {dataset: {category: "World models"}, textContent: "Agent state"}
];
const elements = {query, category, status, clear};
const document = {
  getElementById: id => elements[id],
  querySelector: () => controls,
  querySelectorAll: () => rows
};
vm.runInNewContext(readFileSync(join(__dirname, "../assets/catalog.js"), "utf8"), {document});
const visible = () => rows.filter(r => !r.hidden).length;
assert.equal(controls.hidden, false);
assert.equal(visible(), 3);
query.value = " FRONTIER "; events.query();
assert.equal(visible(), 1);
category.value = "Computing"; events.category();
assert.equal(visible(), 0);
assert.match(status.textContent, /No matching/);
events.clear();
assert.equal(visible(), 3);
assert.equal(query.focused, true);
category.value = "World models"; events.category();
assert.equal(visible(), 2);
console.log("PASS catalog: case-insensitive search, category intersection, empty result, reset, focus");
