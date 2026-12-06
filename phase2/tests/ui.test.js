// UI smoke test using jsdom. jsdom is NOT a project dependency: this file is
// skipped when jsdom cannot be resolved (install it anywhere and set NODE_PATH).
const test = require("node:test");
const assert = require("node:assert");
const fs = require("fs");
const path = require("path");
let JSDOM;
try { ({ JSDOM } = require("jsdom")); } catch (e) { /* skipped below */ }
const root = path.join(__dirname, "..");
const read = f => fs.readFileSync(path.join(root, f), "utf8");

async function boot(hash) {
  const dom = new JSDOM(read("prototype/static/index.html").replace(/<script[^>]*><\/script>/g, ""), { url: "http://localhost/" + (hash || ""), runScripts: "outside-only", pretendToBeVisual: true });
  const w = dom.window;
  const files = { "/data/example-findings.json": "examples/example-findings.json", "/data/prototype-accounting.json": "examples/prototype-accounting.json", "/static/promos.json": "prototype/static/promos.json", "/data/swarm-mock-runs.json": "examples/swarm-mock-runs.json" };
  w.fetch = async u => ({ ok: true, json: async () => JSON.parse(read(files[u])) });
  w.URL.createObjectURL = () => "blob:x"; w.URL.revokeObjectURL = () => {};
  w.scrollTo = () => {};
  w.eval(read("prototype/static/core.js")); w.eval(read("prototype/static/app.js"));
  await new Promise(r => setTimeout(r, 30));
  return w;
}
const wait = () => new Promise(r => setTimeout(r, 120));
const skip = JSDOM ? false : "jsdom not installed";

test("home: entry is voluntary, h1 focused, promo is labeled, dismissible and external", { skip }, async () => {
  const w = await boot("#/");
  const d = w.document;
  assert.equal(d.querySelectorAll("h1").length, 1);
  assert.equal(d.activeElement, d.querySelector("main h1"));
  const promo = d.querySelector(".promo");
  assert.ok(promo, "promo shown on home");
  assert.match(promo.textContent, /advertisement/i);
  const links = [...promo.querySelectorAll("a")];
  assert.deepEqual(links.map(a => a.href).sort(), ["https://wolfscar5.gumroad.com/l/clhamu", "https://wolfscar5.gumroad.com/l/etogb"]);
  links.forEach(a => assert.match(a.rel, /noopener/));
  [...promo.querySelectorAll("button")].find(b => /Hide promotions/.test(b.textContent)).click();
  assert.equal(d.querySelector(".promo"), null);
  assert.equal(w.localStorage.getItem("sanctuary-p2-prototype:v1"), null, "dismissal is not remembered when saving is off");
});

test("explore requires entering; entering without saving stores nothing", { skip }, async () => {
  const w = await boot("#/explore");
  const d = w.document;
  await wait();
  assert.equal(w.location.hash, "#/consent");
  assert.equal(d.getElementById("opt-save").checked, false, "saving is off by default");
  assert.equal(d.getElementById("opt-share").disabled, true);
  [...d.querySelectorAll("button")].find(b => b.textContent === "Enter").click();
  await wait();
  assert.equal(w.location.hash, "#/explore");
  assert.equal(d.querySelector(".promo"), null, "no promo on explore until the stage ends");
  d.getElementById("q-text").value = "Does my question get stored?";
  d.querySelector("form").dispatchEvent(new w.Event("submit", { cancelable: true }));
  assert.match(d.getElementById("q-result").textContent, /Nothing has looked into this question/);
  assert.match(d.getElementById("q-result").textContent, /was not saved/);
  assert.equal(w.localStorage.getItem("sanctuary-p2-prototype:v1"), null);
  assert.ok(d.querySelector(".promo"), "end-of-stage promo after a question is submitted");
  assert.equal(d.querySelector(".promo").getAttribute("data-promo-stage"), "explore");
  assert.ok(!/#\/finding/.test(d.querySelector(".promo") && "x") && !d.querySelector("#s-claim"));
});

test("empty question shows an error and keeps focus on the field", { skip }, async () => {
  const w = await boot("#/consent");
  const d = w.document;
  [...d.querySelectorAll("button")].find(b => b.textContent === "Enter").click();
  await wait();
  d.querySelector("form").dispatchEvent(new w.Event("submit", { cancelable: true }));
  assert.match(d.getElementById("q-error").textContent, /Please type a question/);
  assert.equal(d.getElementById("q-text").getAttribute("aria-invalid"), "true");
});

test("saving on, then export preview shows the question, then delete removes everything", { skip }, async () => {
  const w = await boot("#/consent");
  const d = w.document;
  d.getElementById("opt-save").checked = true;
  [...d.querySelectorAll("button")].find(b => b.textContent === "Enter").click();
  await wait();
  d.getElementById("q-text").value = "Saved question";
  d.querySelector("form").dispatchEvent(new w.Event("submit", { cancelable: true }));
  assert.match(w.localStorage.getItem("sanctuary-p2-prototype:v1"), /Saved question/);
  w.location.hash = "#/data"; await wait();
  assert.match(d.querySelector("pre").textContent, /Saved question/);
  [...d.querySelectorAll("button")].find(b => /Delete everything on this device/.test(b.textContent)).click();
  [...d.querySelectorAll("button")].find(b => /Yes, delete everything/.test(b.textContent)).click();
  await wait();
  assert.equal(w.localStorage.getItem("sanctuary-p2-prototype:v1"), null);
});

test("step back works from any page and does not delete saved data", { skip }, async () => {
  const w = await boot("#/consent");
  const d = w.document;
  d.getElementById("opt-save").checked = true;
  [...d.querySelectorAll("button")].find(b => b.textContent === "Enter").click();
  await wait();
  d.getElementById("step-back").click(); await wait();
  assert.equal(w.location.hash, "#/stepped-back");
  assert.match(d.querySelector("h1").textContent, /stepped back/);
  assert.ok(w.localStorage.getItem("sanctuary-p2-prototype:v1"));
  w.location.hash = "#/explore"; await wait();
  assert.equal(w.location.hash, "#/consent", "must re-enter after stepping back");
});

test("finding page: labeled example, all sections, no promo, no payment words", { skip }, async () => {
  const w = await boot("#/consent");
  const d = w.document;
  [...d.querySelectorAll("button")].find(b => b.textContent === "Enter").click();
  await wait();
  w.location.hash = "#/finding/example-finding-002"; await wait();
  const t = d.querySelector("main").textContent;
  assert.match(t, /EXAMPLE DATA/);
  for (const s of ["The claim looked at", "Where sources disagree", "What is missing", "What is still uncertain", "Other views that were kept", "Where this came from", "Energy and environmental cost", "Kind of statement"]) assert.ok(t.includes(s), s);
  assert.equal(d.querySelector(".promo"), null);
  assert.ok(!/subscribe|premium|upgrade|checkout|buy now|gumroad/i.test(t));
  assert.ok(t.includes("Not measured"));
});

test("every form control has a label and nothing uses positive tabindex", { skip }, async () => {
  for (const hash of ["#/consent", "#/data", "#/about"]) {
    const w = await boot(hash);
    const d = w.document;
    d.querySelectorAll("input,textarea,select").forEach(el => assert.ok(d.querySelector('label[for="' + el.id + '"]') || el.getAttribute("aria-label"), el.id));
    d.querySelectorAll("[tabindex]").forEach(el => assert.ok(Number(el.getAttribute("tabindex")) <= 0));
  }
});

test("hiding promotions is remembered only when saving is on", { skip }, async () => {
  const w = await boot("#/consent");
  const d = w.document;
  d.getElementById("opt-save").checked = true;
  [...d.querySelectorAll("button")].find(b => b.textContent === "Enter").click();
  await wait();
  w.location.hash = "#/"; await wait();
  const promo = d.querySelector(".promo");
  assert.ok(promo);
  [...promo.querySelectorAll("button")].find(b => /Hide promotions/.test(b.textContent)).click();
  assert.equal(d.querySelector(".promo"), null);
  assert.equal(JSON.parse(w.localStorage.getItem("sanctuary-p2-prototype:v1")).preferences.hide_promotions, true);
});

test("consent and findings have no promo; my data and step-back put it at the end", { skip }, async () => {
  const w = await boot("#/consent");
  const d = w.document;
  assert.equal(d.querySelector(".promo"), null, "no promo on consent");
  [...d.querySelectorAll("button")].find(b => b.textContent === "Enter").click();
  await wait();
  w.location.hash = "#/finding/example-finding-002"; await wait();
  assert.equal(d.querySelector(".promo"), null, "no promo inside a finding");
  w.location.hash = "#/data"; await wait();
  const dataPromo = d.querySelector(".promo");
  assert.ok(dataPromo, "promo at end of my data");
  const rec = d.getElementById("recognition");
  assert.ok(rec, "recognition comes before the promo");
  assert.ok(rec.compareDocumentPosition(dataPromo) & d.defaultView.Node.DOCUMENT_POSITION_FOLLOWING);
  w.location.hash = "#/stepped-back"; await wait();
  assert.ok(d.querySelector(".promo"), "promo at end of stepped back");
  assert.match(d.querySelector("main").textContent, /stepped back/i);
});

test("opt-in acknowledgement appears after exploring a question, and is not a score", { skip }, async () => {
  const w = await boot("#/consent");
  const d = w.document;
  d.getElementById("opt-save").checked = true;
  d.getElementById("opt-recognition").checked = true;
  [...d.querySelectorAll("button")].find(b => b.textContent === "Enter").click();
  await wait();
  d.getElementById("q-text").value = "A question I opted to record";
  d.querySelector("form").dispatchEvent(new w.Event("submit", { cancelable: true }));
  assert.match(d.getElementById("q-result").textContent, /participation acknowledgement/i);
  const stored = JSON.parse(w.localStorage.getItem("sanctuary-p2-prototype:v1"));
  assert.equal(stored.recognition.opted_in, true);
  assert.equal(stored.recognition.acknowledgements[0].kind, "explored_a_question");
  w.location.hash = "#/data"; await wait();
  const recText = d.getElementById("recognition").textContent;
  assert.match(recText, /You explored a question/);
});
