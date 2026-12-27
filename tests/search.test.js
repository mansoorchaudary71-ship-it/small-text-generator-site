const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const { searchEntries } = require("../assets/header.js");

const index = JSON.parse(fs.readFileSync(
  path.join(__dirname, "..", "assets", "search-index.json"), "utf8"));
const entries = index.entries;

test("search index covers home, all tools and company pages", () => {
  assert.strictEqual(entries.length, 19);
  assert.strictEqual(entries.filter(e => e.category === "Tool").length, 10);
});

test("empty search browses all ten tools", () => {
  const results = searchEntries(entries, "");
  assert.strictEqual(results.length, 10);
  assert.ok(results.every(e => e.category === "Tool"));
});

test("blackletter finds gothic first", () => {
  assert.strictEqual(searchEntries(entries, "blackletter")[0].url,
    "gothic-text-generator/");
});

test("H2O finds subscript first", () => {
  assert.strictEqual(searchEntries(entries, "H2O")[0].url,
    "subscript-generator/");
});

test("zalgo finds glitch first", () => {
  assert.strictEqual(searchEntries(entries, "zalgo")[0].url,
    "glitch-text-generator/");
});

test("cross out finds strikethrough first", () => {
  assert.strictEqual(searchEntries(entries, "cross out")[0].url,
    "strikethrough-text-generator/");
});

test("small typo still finds gothic", () => {
  assert.strictEqual(searchEntries(entries, "gothc")[0].url,
    "gothic-text-generator/");
});
