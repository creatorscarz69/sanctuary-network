// UI test for the optional "Investigate this claim (example / mock)" path. jsdom is NOT a project dependency:
// skipped when it cannot be resolved (install it anywhere and set NODE_PATH).
const test = require("node:test");
const assert = require("node:assert");
const fs = require("fs");
const path = require("path");
let JSDOM;
try { ({ JSDOM } = require("jsdom")); } catch (e) { /* skipped below */ }
const C = require("../prototype/static/core.js");
const root = path.join(__dirname, "..");
const read = f => fs.readFileSync(path.join(root, f), "utf8");
const skip = JSDOM ? false : "jsdom not installed";
const swarm = JSON.parse(read("examples/swarm-mock-runs.json"));

async function boot(hash, withSwarm = true) {
  const dom = new JSDOM(read("prototype/static/index.html").replace(/<script[^>]*><\/script>/g, ""), { url: "http://localhost/" + (hash || ""), runScripts: "outside-only", pretendToBeVisual: true });
  const w = dom.window;
  const files = { "/data/example-findings.json": "examples/example-findings.json", "/data/prototype-accounting.json": "examples/prototype-accounting.json", "/static/promos.json": "prototype/static/promos.json", "/data/swarm-mock-runs.json": "examples/swarm-mock-runs.json" };
  w.fetch = async u => {
    if (u === "/data/swarm-mock-runs.json" && !withSwarm) return { ok: false, status: 404, json: async () => { throw new Error("404"); } };
    return { ok: true, json: async () => JSON.parse(read(files[u])) };
  };
  w.URL.createObjectURL = () => "blob:x"; w.URL.revokeObjectURL = () => {};
  w.scrollTo = () => {};
  w.eval(read("prototype/static/core.js")); w.eval(read("prototype/static/app.js"));
  await new Promise(r => setTimeout(r, 30));
  return w;
}
const wait = () => new Promise(r => setTimeout(r, 120));
async function enter(w) {
  [...w.document.querySelectorAll("button")].find(b => /^Enter/.test(b.textContent)).click();
  await wait();
}

test("swarmView: every stored run is labeled mock and keeps all uncertainty fields", () => {
  assert.match(swarm.label, /MOCK OUTPUT/);
  for (const run of swarm.runs) {
    const v = C.swarmView(run);
    assert.match(v.banner, /MOCK OUTPUT/);
    assert.match(v.outcome, /Placeholder outcome/);
    assert.ok(v.roles.length >= 3 && v.roles.every(r => /no model|built-in rule/.test(r)), "each role says it is code or a stand-in");
    assert.ok(v.uncertainty.length > 20);
    assert.ok(Array.isArray(v.gaps) && Array.isArray(v.contradictions) && Array.isArray(v.other_views));
    assert.match(v.beacon, /never marked as certain/);
    assert.ok(v.env.some(r => r[0] === "Measured?"));
  }
});

test("swarmView: plain text never labels, scores or ranks a person", () => {
  const all = JSON.stringify([C.ROLE_TEXT]).toLowerCase();
  for (const w of ["diagnos", "disorder", "worth", "rank", "score", "rating", "gifted", "inferior", "superior", "outlier", "seer"]) assert.ok(!all.includes(w), w);
});

test("finding page: mock investigation is optional, collapsed, labeled, and keyboard operable", { skip }, async () => {
  const w = await boot("#/consent");
  const d = w.document;
  await enter(w);
  w.location.hash = "#/finding/example-finding-002"; await wait();
  const btn = d.querySelector("#s-swarm").closest("section").querySelector("button");
  assert.equal(btn.getAttribute("aria-expanded"), "false");
  assert.equal(d.getElementById("swarm-panel").hasAttribute("hidden"), true);
  assert.match(d.querySelector("#s-swarm").textContent, /example \/ mock/);
  btn.click(); await wait();
  assert.equal(btn.getAttribute("aria-expanded"), "true");
  const panel = d.getElementById("swarm-panel");
  assert.equal(panel.hasAttribute("hidden"), false);
  const t = panel.textContent;
  assert.match(t, /MOCK OUTPUT/);
  for (const s of ["How closely it was checked", "Who looked", "Measured or directly checked", "Interpretation", "Where checkers disagree", "What was not checked", "What is still uncertain", "Other views that were kept", "Extra checker decisions", "Truth Beacon", "Energy and environmental cost"]) assert.ok(t.includes(s), s);
  assert.ok(!/subscribe|premium|upgrade|checkout|buy now|gumroad|promo/i.test(t));
  btn.click(); await wait();
  assert.equal(d.getElementById("swarm-panel").hasAttribute("hidden"), true);
});

test("finding page still works when the mock-run file is missing (path is optional)", { skip }, async () => {
  const w = await boot("#/consent", false);
  const d = w.document;
  await enter(w);
  w.location.hash = "#/finding/example-finding-001"; await wait();
  assert.equal(d.querySelector("#s-swarm"), null);
  assert.ok(d.querySelector("main").textContent.includes("The claim looked at"));
});

test("typed questions are never sent to the swarm: no network call beyond the three local files", { skip }, async () => {
  const w = await boot("#/consent");
  const calls = [];
  const orig = w.fetch; w.fetch = async u => { calls.push(u); return orig(u); };
  await enter(w);
  const ta = w.document.getElementById("q-text"); ta.value = "Is the harbor lamp lit at dusk?";
  w.document.querySelector("form").dispatchEvent(new w.Event("submit", { cancelable: true, bubbles: true }));
  await wait();
  assert.deepEqual(calls, []);
});
