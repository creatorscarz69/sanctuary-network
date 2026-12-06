// Run: node --test phase2/tests/
const test = require("node:test");
const assert = require("node:assert");
const fs = require("fs");
const path = require("path");
const C = require("../prototype/static/core.js");
const ex = JSON.parse(fs.readFileSync(path.join(__dirname, "../examples/example-findings.json"), "utf8"));

function mem() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, _m: m }; }

test("consent record: nothing shared outside device, opt-out available", () => {
  const c = C.newConsent({ saveQuestions: false }, "2026-12-06T05:00:00-05:00");
  assert.equal(c.consent_status, "informed_consent_recorded");
  assert.equal(c.opt_out_available, true);
  assert.equal(c.save_questions_on_this_device, false);
  assert.equal(c.share_outside_this_device, false);
  assert.deepEqual(c.purposes, ["session"], "retain is absent unless saving was chosen");
  assert.deepEqual(C.newConsent({ saveQuestions: true }, "x").purposes, ["session", "retain"]);
});

test("question validation: empty and too long are refused, text trimmed", () => {
  assert.equal(C.validateQuestion("   ").ok, false);
  assert.equal(C.validateQuestion("x".repeat(C.MAX_QUESTION + 1)).ok, false);
  assert.deepEqual(C.validateQuestion("  hello? "), { ok: true, value: "hello?" });
});

test("question card is not a finding and claims nothing was checked", () => {
  const q = C.buildQuestionCard("Why?", "2026-12-06T05:00:00-05:00", 1);
  assert.equal(q.status, "not_investigated");
  assert.ok(!("verdict" in q) && !("epistemic_class" in q));
  assert.match(q.note, /Nothing was checked/);
});

test("save, export, and delete round trip leaves nothing behind", () => {
  const s = mem();
  const st = C.loadState(s);
  st.consent = C.newConsent({ saveQuestions: true }, "2026-12-06T05:00:00-05:00");
  C.addQuestion(st, "A question", "2026-12-06T05:01:00-05:00");
  C.addNote(st, "example-finding-001", "I disagree", "2026-12-06T05:02:00-05:00");
  C.saveState(s, st);
  const back = C.loadState(s);
  assert.equal(back.questions.length, 1);
  const exp = C.exportData(back, "2026-12-06T05:03:00-05:00");
  assert.equal(exp.export_format, C.EXPORT_FORMAT);
  assert.equal(exp.saved_questions[0].text, "A question");
  assert.equal(exp.saved_notes[0].text, "I disagree");
  assert.equal(C.deleteAll(s), true);
  assert.deepEqual(Object.keys(s._m), []);
  assert.equal(C.loadState(s).questions.length, 0);
});

test("corrupt or foreign storage content falls back to an empty state", () => {
  const s = mem(); s.setItem(C.STORAGE_KEY, "{not json");
  assert.equal(C.loadState(s).questions.length, 0);
  s.setItem(C.STORAGE_KEY, JSON.stringify({ version: 99 }));
  assert.equal(C.loadState(s).consent, null);
});

test("env rows: null is 'Not measured', never zero", () => {
  const rows = Object.fromEntries(C.envRows({ measured: false, method: "unmeasured", energy_kwh_estimate: null, co2e_kg_estimate: null, duration_seconds: null }));
  assert.equal(rows["Energy (estimate)"], "Not measured");
  assert.equal(rows["CO2e (estimate)"], "Not measured");
  assert.equal(rows["Measured?"], "No");
  const real = Object.fromEntries(C.envRows({ measured: true, method: "test-only", energy_kwh_estimate: 0.5, co2e_kg_estimate: 0.1, duration_seconds: 12 }));
  assert.equal(real["Energy (estimate)"], "0.5 kWh");
  assert.equal(real["Measured?"], "Yes");
});

test("finding view keeps every uncertainty field and the epistemic class", () => {
  for (const f of ex.findings) {
    const prov = ex.provenance.find(p => p.provenance_id === f.provenance_id);
    const v = C.findingView(f, prov);
    assert.ok(v.kind.name && v.kind.help);
    assert.equal(v.uncertainty, f.remaining_uncertainty);
    assert.deepEqual(v.contradictions, f.contradictions);
    assert.deepEqual(v.gaps, f.gaps);
    assert.deepEqual(v.other_views, f.minority_views);
    assert.ok(v.sources.length >= 1 && v.sources.every(s => /^[a-f0-9]{64}$/.test(s.sha256)));
    assert.equal(v.env.length, 8);
    assert.match(v.example_note, /EXAMPLE DATA/);
  }
});

test("minority views and contradictions are not collapsed in the contested example", () => {
  const f = ex.findings.find(x => x.verdict.status === "contested");
  const v = C.findingView(f, ex.provenance.find(p => p.provenance_id === f.provenance_id));
  assert.ok(v.contradictions.length >= 1 && v.other_views.length >= 1);
  assert.match(v.summary, /disagree/);
});

test("plain-language text never labels, scores or ranks a person", () => {
  const all = JSON.stringify([C.VERDICT_TEXT, C.TIER_TEXT, C.EPISTEMIC_TEXT]).toLowerCase();
  for (const w of ["diagnos", "disorder", "worth", "rank", "score", "rating", "gifted", "inferior", "superior", "outlier", "seer"]) {
    assert.ok(!all.includes(w), "found banned word: " + w);
  }
});

test("recognition is off by default and records each kind only once", () => {
  const st = C.emptyState();
  assert.equal(st.recognition.opted_in, false);
  assert.equal(C.addAcknowledgement(st, "explored_a_question", "2026-12-06T05:00:00-05:00"), null);
  st.recognition.opted_in = true;
  const a = C.addAcknowledgement(st, "explored_a_question", "2026-12-06T05:00:00-05:00");
  assert.equal(a.label, "You explored a question.");
  assert.equal(C.addAcknowledgement(st, "explored_a_question", "2026-12-06T05:01:00-05:00"), null, "same kind is not counted up");
  assert.equal(st.recognition.acknowledgements.length, 1);
  const b = C.addAcknowledgement(st, "added_a_note", "2026-12-06T05:02:00-05:00");
  assert.equal(b.kind, "added_a_note");
  assert.equal(C.addAcknowledgement(st, "made_up_kind", "x"), null);
});

test("savingOn is false unless the participant turned saving on", () => {
  const st = C.emptyState();
  assert.equal(C.savingOn(st, { saveQuestions: false }), false);
  assert.equal(C.savingOn(st, { saveQuestions: true }), true);
  st.consent = C.newConsent({ saveQuestions: true }, "t");
  assert.equal(C.savingOn(st, { saveQuestions: false }), true);
});

test("export includes recognition and delete still clears it", () => {
  const s = mem();
  const st = C.emptyState();
  st.consent = C.newConsent({ saveQuestions: true }, "t0");
  st.recognition.opted_in = true;
  C.addAcknowledgement(st, "explored_a_question", "t1");
  C.saveState(s, st);
  const exp = C.exportData(C.loadState(s), "t2");
  assert.equal(exp.recognition.opted_in, true);
  assert.equal(exp.recognition.acknowledgements[0].kind, "explored_a_question");
  C.deleteAll(s);
  assert.equal(C.loadState(s).recognition.opted_in, false);
});
