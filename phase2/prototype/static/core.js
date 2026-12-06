/*
 * Pure logic for the Phase Two Accessible Sanctuary prototype.
 * No DOM access and no network access here, so it can be tested with Node.
 * Participant data lives only in this browser (localStorage) and only if the
 * participant chooses "save on this device".
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.SanctuaryCore = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var STORAGE_KEY = "sanctuary-p2-prototype:v1";
  var EXPORT_FORMAT = "sanctuary-p2-prototype-export/0.1";
  var MAX_QUESTION = 500;
  var MAX_NOTE = 1000;

  // Plain-language description of a claim's status. These describe the CLAIM
  // and its sources. They never describe, label, or rank the person.
  var VERDICT_TEXT = {
    supports: "The sources shown support this claim.",
    refutes: "The sources shown go against this claim.",
    not_enough_info: "The sources shown do not say enough to decide.",
    contested: "The sources shown disagree with each other.",
    not_started: "Nobody has looked into this yet.",
    in_progress: "This is still being looked into.",
    error: "Something went wrong while looking into this."
  };
  var TIER_TEXT = {
    intake: "Just received. Not checked.",
    single_model: "Checked once.",
    majority_vote: "Checked several times and compared.",
    cross_checked: "Checked by different checkers and compared."
  };
  var EPISTEMIC_TEXT = {
    empirical_measurement: {
      name: "Measured or directly checked",
      help: "This part reports something that was directly checked, such as what a text says or a digital fingerprint."
    },
    speculation_or_interpretation: {
      name: "Interpretation or speculation",
      help: "This part is a reading or a guess. It is kept apart from measurements and is not established fact."
    }
  };

  function emptyState() {
    return { version: 1, consent: null, questions: [], notes: [], preferences: { hide_promotions: false } };
  }

  function newConsent(opts, nowIso) {
    return {
      consent_status: "informed_consent_recorded",
      opt_out_available: true,
      // Same vocabulary as schemas/exchange-envelope.schema.json consent_scope.purposes:
      // "retain" is present only when the participant chose to save on this device.
      purposes: opts && opts.saveQuestions ? ["session", "retain"] : ["session"],
      save_questions_on_this_device: !!(opts && opts.saveQuestions),
      share_outside_this_device: false,
      recorded_at: nowIso
    };
  }

  function loadState(storage) {
    try {
      var raw = storage.getItem(STORAGE_KEY);
      if (!raw) return emptyState();
      var s = JSON.parse(raw);
      if (!s || s.version !== 1) return emptyState();
      var base = emptyState();
      return {
        version: 1,
        consent: s.consent || null,
        questions: Array.isArray(s.questions) ? s.questions : [],
        notes: Array.isArray(s.notes) ? s.notes : [],
        preferences: Object.assign(base.preferences, s.preferences || {})
      };
    } catch (e) {
      return emptyState();
    }
  }

  function saveState(storage, state) {
    storage.setItem(STORAGE_KEY, JSON.stringify(state));
  }

  // Deletes everything this prototype keeps in the browser. Returns true if
  // nothing remains under our key afterwards.
  function deleteAll(storage) {
    storage.removeItem(STORAGE_KEY);
    return storage.getItem(STORAGE_KEY) === null;
  }

  function exportData(state, nowIso) {
    return {
      export_format: EXPORT_FORMAT,
      exported_at: nowIso,
      note: "This is everything the Sanctuary prototype keeps about you, and it is stored only in your browser. It was not sent anywhere.",
      consent: state.consent,
      saved_questions: state.questions,
      saved_notes: state.notes,
      preferences: state.preferences
    };
  }

  function validateText(text, max, what) {
    var t = (text == null ? "" : String(text)).trim();
    if (!t) return { ok: false, error: "Please type " + what + " first." };
    if (t.length > max) return { ok: false, error: "That is " + t.length + " characters. The limit is " + max + "." };
    return { ok: true, value: t };
  }
  function validateQuestion(text) { return validateText(text, MAX_QUESTION, "a question"); }
  function validateNote(text) { return validateText(text, MAX_NOTE, "a note"); }

  function newId(prefix, nowIso, n) {
    return prefix + "-" + nowIso.replace(/[^0-9]/g, "").slice(0, 14) + "-" + n;
  }

  // A local question card. It is NOT a finding record: no investigation has
  // happened and the provenance schema (v0.1.0) needs at least one source.
  function buildQuestionCard(text, nowIso, n) {
    return {
      id: newId("q", nowIso, n),
      text: text,
      created_at: nowIso,
      status: "not_investigated",
      note: "No verification path is live in this prototype. Nothing was checked."
    };
  }

  function addQuestion(state, text, nowIso) {
    var card = buildQuestionCard(text, nowIso, state.questions.length + 1);
    state.questions.push(card);
    return card;
  }

  function addNote(state, findingId, text, nowIso) {
    var n = { id: newId("n", nowIso, state.notes.length + 1), finding_id: findingId, text: text, created_at: nowIso };
    state.notes.push(n);
    return n;
  }

  function fmtNum(v, unit) {
    return v === null || v === undefined ? "Not measured" : String(v) + (unit ? " " + unit : "");
  }

  // Environmental accounting display rows, from the schema's field names.
  function envRows(env) {
    var e = env || {};
    return [
      ["Measured?", e.measured === true ? "Yes" : "No"],
      ["Method", e.method || "Not stated"],
      ["Method version", e.method_version || "Not stated"],
      ["Energy (estimate)", fmtNum(e.energy_kwh_estimate, "kWh")],
      ["CO2e (estimate)", fmtNum(e.co2e_kg_estimate, "kg")],
      ["Time taken", fmtNum(e.duration_seconds, "seconds")],
      ["Hardware", e.hardware_description || "Not stated"],
      ["Notes", e.notes || "None"]
    ];
  }

  function shortHash(h) { return h ? h.slice(0, 12) + "\u2026" : ""; }

  // Builds the plain-language view of a finding. The renderer only displays
  // what is returned here, in this order. No person is described anywhere.
  function findingView(f, prov) {
    var ec = EPISTEMIC_TEXT[f.epistemic_class] || { name: f.epistemic_class, help: "" };
    var sources = (prov && prov.sources ? prov.sources : []).map(function (s) {
      return {
        id: s.source_id,
        name: s.identity && s.identity.display_name,
        license: s.identity && s.identity.license,
        retrieved_at: s.retrieved_at,
        sha256: s.content_hash && s.content_hash.value,
        cited: (f.cited_source_ids || []).indexOf(s.source_id) !== -1
      };
    });
    return {
      id: f.finding_id,
      claim: f.claim_text,
      summary: VERDICT_TEXT[f.verdict.status] || f.verdict.status,
      status: f.verdict.status,
      depth: TIER_TEXT[f.verdict.tier] || f.verdict.tier,
      kind: ec,
      kind_key: f.epistemic_class,
      contradictions: f.contradictions,
      gaps: f.gaps,
      uncertainty: f.remaining_uncertainty,
      other_views: f.minority_views,
      sources: sources,
      checker: f.verdict.verifier ? f.verdict.verifier.display_name : null,
      custody: prov && prov.chain_of_custody ? prov.chain_of_custody.map(function (c) { return c.activity; }) : [],
      env: envRows(prov && prov.environmental_accounting),
      data_note: f.consent && f.consent.human_data_involved ? "This record involves a person's data." : "This record involves no personal data.",
      example_note: f.notes || ""
    };
  }

  return {
    STORAGE_KEY: STORAGE_KEY, EXPORT_FORMAT: EXPORT_FORMAT, MAX_QUESTION: MAX_QUESTION, MAX_NOTE: MAX_NOTE,
    VERDICT_TEXT: VERDICT_TEXT, TIER_TEXT: TIER_TEXT, EPISTEMIC_TEXT: EPISTEMIC_TEXT,
    emptyState: emptyState, newConsent: newConsent, loadState: loadState, saveState: saveState,
    deleteAll: deleteAll, exportData: exportData, validateQuestion: validateQuestion, validateNote: validateNote,
    buildQuestionCard: buildQuestionCard, addQuestion: addQuestion, addNote: addNote,
    envRows: envRows, shortHash: shortHash, findingView: findingView
  };
});
