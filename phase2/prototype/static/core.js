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

  var ACK_LABELS = {
    explored_a_question: "You explored a question.",
    added_a_note: "You added a note."
  };

  function emptyRecognition() {
    return { opted_in: false, public_credit_consent: false, acknowledgements: [] };
  }

  function emptyState() {
    return {
      version: 1,
      consent: null,
      questions: [],
      notes: [],
      preferences: { hide_promotions: false },
      recognition: emptyRecognition()
    };
  }

  function savingOn(state, session) {
    if (session && session.saveQuestions) return true;
    return !!(state && state.consent && state.consent.save_questions_on_this_device);
  }

  function normalizeRecognition(raw) {
    var r = emptyRecognition();
    if (!raw || typeof raw !== "object") return r;
    r.opted_in = !!raw.opted_in;
    r.public_credit_consent = !!raw.public_credit_consent;
    r.acknowledgements = Array.isArray(raw.acknowledgements) ? raw.acknowledgements.filter(function (a) {
      return a && a.kind && ACK_LABELS[a.kind];
    }) : [];
    return r;
  }

  // Adds a participation acknowledgement once per kind. Returns the record if
  // it was added, or null if recognition is off or that kind is already present.
  // This is not a score: the display lists kinds, it does not count them as a rank.
  function addAcknowledgement(state, kind, nowIso) {
    if (!state.recognition) state.recognition = emptyRecognition();
    if (!state.recognition.opted_in) return null;
    if (!ACK_LABELS[kind]) return null;
    var already = state.recognition.acknowledgements.some(function (a) { return a.kind === kind; });
    if (already) return null;
    var rec = { kind: kind, label: ACK_LABELS[kind], recorded_at: nowIso };
    state.recognition.acknowledgements.push(rec);
    return rec;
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
        preferences: Object.assign(base.preferences, s.preferences || {}),
        recognition: normalizeRecognition(s.recognition)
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
      preferences: state.preferences,
      recognition: state.recognition || emptyRecognition()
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

  var ROLE_TEXT = {
    scoper: "Chooses how closely to check (never more than asked for)",
    retriever: "Puts the sources that came with the claim in order of relevance",
    verifier: "Compares the claim with the sources",
    cross_checker: "A checker from a different model family looks at the first answer",
    contradiction_finder: "Rule-based check for disagreements and bad citations",
    second_opinion_verifier: "One extra checker, added once because the others disagreed. It may challenge, it cannot add more",
    gap_reporter: "Lists what was not checked and keeps other views"
  };

  // Plain-language view of one stored MOCK swarm run. Everything shown is labeled as mock.
  function swarmView(run) {
    var r = run.report, f = run.finding;
    var roles = r.roles.map(function (x) {
      var who = x.kind === "code" ? "built-in rule (no model)" : (r.is_mock ? "stand-in for " + x.model_family + " (no model ran)" : x.model_family);
      return (ROLE_TEXT[x.role] || x.role) + " \u2013 " + who;
    });
    var measured = r.empirical.map(function (e) {
      if (e.check === "source_sha256") return "Fingerprint of " + e.source_id + ": " + shortHash(e.sha256);
      if (e.check === "citation") return "Citation of " + e.source_id + " by " + e.by + ": " + (e.valid ? "found in the sources" : "problem \u2013 " + e.issue);
      if (e.check === "run_duration_seconds") return "Time the whole mock run took: " + fmtNum(e.value, "seconds") + " (" + (e.measured ? "estimate by " + e.method : "not measured") + "; whole run only)";
      return e.check;
    });
    var opinions = r.interpretive.map(function (i) { return i.role + " (" + i.model_family + ", stand-in): " + i.label; });
    var spawn = r.spawn_log.map(function (d) { return (d.approved ? "Approved: " : "Refused: ") + d.reason; });
    return {
      banner: r.label,
      tier: (TIER_TEXT[f.verdict.tier] || f.verdict.tier) + " " + r.tier.reasons.join("; "),
      outcome: "Placeholder outcome (carries no information): " + (VERDICT_TEXT[f.verdict.status] || f.verdict.status),
      roles: roles, measured: measured, opinions: opinions,
      contradictions: f.contradictions, gaps: f.gaps, uncertainty: f.remaining_uncertainty, other_views: f.minority_views,
      spawn: spawn,
      spawn_limits: "Limits for this run: one level of extra checkers, at most " + r.spawn_limits.max_children + " extra checker, at most " +
        r.spawn_limits.max_model_calls + " model calls. Used: " + r.spawn_limits.children_approved + " extra checker, " + r.spawn_limits.model_calls_used + " calls.",
      env: envRows(run.provenance && run.provenance.environmental_accounting),
      beacon: "Nothing was sent to Truth Beacon. This result is never marked as certain there."
    };
  }

  return {
    STORAGE_KEY: STORAGE_KEY, EXPORT_FORMAT: EXPORT_FORMAT, MAX_QUESTION: MAX_QUESTION, MAX_NOTE: MAX_NOTE,
    VERDICT_TEXT: VERDICT_TEXT, TIER_TEXT: TIER_TEXT, EPISTEMIC_TEXT: EPISTEMIC_TEXT,
    emptyState: emptyState, emptyRecognition: emptyRecognition, newConsent: newConsent,
    loadState: loadState, saveState: saveState, savingOn: savingOn,
    normalizeRecognition: normalizeRecognition, addAcknowledgement: addAcknowledgement, ACK_LABELS: ACK_LABELS,
    deleteAll: deleteAll, exportData: exportData, validateQuestion: validateQuestion, validateNote: validateNote,
    buildQuestionCard: buildQuestionCard, addQuestion: addQuestion, addNote: addNote,
    envRows: envRows, shortHash: shortHash, findingView: findingView, swarmView: swarmView, ROLE_TEXT: ROLE_TEXT
  };
});
