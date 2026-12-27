const test = require("node:test");
const assert = require("node:assert");
const { convertText } = require("../assets/text.js");

test("small caps", () => assert.strictEqual(convertText("Hello", "smallCaps"), "ʜᴇʟʟᴏ"));
test("superscript digits", () => assert.strictEqual(convertText("x2", "superscript"), "ˣ²"));
test("subscript formula", () => assert.strictEqual(convertText("H2O", "subscript"), "ₕ₂ₒ"));
test("gothic", () => assert.strictEqual(convertText("Dark", "gothic"), "𝔇𝔞𝔯𝔨"));
test("italic", () => assert.strictEqual(convertText("soft", "italic"), "𝑠𝑜𝑓𝑡"));
test("script", () => assert.strictEqual(convertText("Love", "script"), "ℒℴ𝓋ℯ"));
test("strikethrough keeps spaces clean", () =>
  assert.strictEqual(convertText("a b", "strike"), "a\u0336 b\u0336"));
test("flip reverses and rotates", () =>
  assert.strictEqual(convertText("turn", "flip"), "uɹnʇ"));
test("flip round trip", () =>
  assert.strictEqual(convertText(convertText("hello world", "flip"), "flip"), "hello world"));
test("glitch deterministic", () =>
  assert.strictEqual(convertText("error", "glitchMedium"), convertText("error", "glitchMedium")));
test("glitch adds marks", () =>
  assert.ok(convertText("ab", "glitchLight").length > 2));
test("empty input", () => assert.strictEqual(convertText("", "smallCaps"), ""));
test("punctuation passes through maps", () =>
  assert.strictEqual(convertText("hi!", "smallCaps"), "ʜɪ!"));
const { unstyleText } = require("../assets/text.js");
test("bold and circled", () => {
  assert.strictEqual(convertText("Hi 2", "bold"), "𝗛𝗶 𝟮");
  assert.strictEqual(convertText("Hi 2", "circled"), "Ⓗⓘ ②");
});
test("underline", () => assert.strictEqual(convertText("a b", "underline"), "a\u0332 b\u0332"));
test("accents kept on mapped base", () =>
  assert.strictEqual(convertText("café", "bold").normalize("NFC"), "𝗰𝗮𝗳𝗲́".normalize("NFC")));
test("unstyle round trip", () =>
  assert.strictEqual(unstyleText(convertText("Hello 123", "gothic")), "Hello 123"));
test("unstyle strips strike marks", () =>
  assert.strictEqual(unstyleText(convertText("gone", "strike")), "gone"));
