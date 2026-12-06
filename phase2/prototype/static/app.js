/* Accessible Sanctuary prototype UI. Builds the page with textContent only
 * (never innerHTML), makes no network requests except to load its own example
 * files from the same origin, and stores participant data only in this
 * browser and only if the participant chooses that. */
(function () {
  "use strict";
  var C = window.SanctuaryCore;
  var main = document.getElementById("main");
  var announcer = document.getElementById("announcer");

  // ---- storage (falls back to memory if the browser blocks localStorage)
  var storageNote = "";
  var storage = (function () {
    try {
      var k = "__sanctuary_probe__";
      window.localStorage.setItem(k, "1");
      window.localStorage.removeItem(k);
      return window.localStorage;
    } catch (e) {
      storageNote = "This browser blocks local storage, so nothing can be saved on this device. Everything you type is forgotten when you close the page.";
      var mem = {};
      return {
        getItem: function (k) { return Object.prototype.hasOwnProperty.call(mem, k) ? mem[k] : null; },
        setItem: function (k, v) { mem[k] = String(v); },
        removeItem: function (k) { delete mem[k]; }
      };
    }
  })();

  var state = C.loadState(storage);
  var session = { entered: false, saveQuestions: false, lastQuestion: null };
  var data = { findings: null, provenance: null, accounting: null, promos: null, swarm: null, error: null };

  function now() {
    var d = new Date();
    var pad = function (n) { return String(n).padStart(2, "0"); };
    var off = -d.getTimezoneOffset();
    var sign = off >= 0 ? "+" : "-";
    off = Math.abs(off);
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) + "T" + pad(d.getHours()) + ":" + pad(d.getMinutes()) + ":" + pad(d.getSeconds()) + sign + pad(Math.floor(off / 60)) + ":" + pad(off % 60);
  }

  // ---- tiny DOM helper
  function h(tag, attrs) {
    var el = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      if (k === "text") el.textContent = attrs[k];
      else if (k.indexOf("on") === 0) el.addEventListener(k.slice(2), attrs[k]);
      else if (attrs[k] !== null && attrs[k] !== undefined && attrs[k] !== false) el.setAttribute(k, attrs[k] === true ? "" : attrs[k]);
    });
    for (var i = 2; i < arguments.length; i++) {
      var c = arguments[i];
      if (c === null || c === undefined || c === false) continue;
      if (Array.isArray(c)) { c.forEach(function (x) { if (x) el.appendChild(x); }); continue; }
      el.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
    }
    return el;
  }
  function p(text, cls) { return h("p", { text: text, "class": cls || null }); }
  function ul(items) { return h("ul", null, items.map(function (t) { return h("li", { text: t }); })); }
  function listOrNone(items, none) { return items && items.length ? ul(items) : p(none, "hint"); }
  function canPersist() { return C.savingOn(state, session); }
  function persist() { if (canPersist()) C.saveState(storage, state); }

  function load() {
    function get(u) { return fetch(u, { credentials: "omit", cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error(u + " " + r.status); return r.json(); }); }
    return Promise.all([get("/data/example-findings.json"), get("/data/prototype-accounting.json"), get("/static/promos.json").catch(function () { return null; }), get("/data/swarm-mock-runs.json").catch(function () { return null; })])
      .then(function (r) { data.findings = r[0].findings; data.provenance = r[0].provenance; data.accounting = r[1]; data.promos = r[2]; data.swarm = r[3]; })
      .catch(function (e) { data.error = String(e && e.message || e); });
  }
  function provFor(f) { return (data.provenance || []).filter(function (x) { return x.provenance_id === f.provenance_id; })[0]; }

  // ---- pages
  function pageHome() {
    var out = [
      h("h1", { text: "Welcome to the Sanctuary", tabindex: "-1" }),
      p("This is a place to explore a question at your own pace. You choose to come in, you choose what to keep, and you can step back at any time."),
      p("It will not label you, score you, or ask you to prove anything about yourself."),
      h("div", { "class": "btn-row" },
        h("a", { "class": "btn", href: "#/consent", text: "Enter the Sanctuary" }),
        h("a", { "class": "btn btn-secondary", href: "#/about", text: "Read how this works first" })),
      h("p", { "class": "hint", text: "Entering is a choice. Nothing is saved unless you say so." })
    ];
    out.push(maybePromo("home"));
    return out;
  }

  function promotionsHidden() {
    return !!(state.preferences && state.preferences.hide_promotions);
  }

  function maybePromo(stageId) {
    if (!data.promos || !data.promos.items || promotionsHidden()) return null;
    return promoPanel(data.promos, stageId);
  }

  function promoPanel(promos, stageId) {
    var hid = "promo-h-" + (stageId || "page");
    var hideLabel = canPersist() ? "Hide promotions on this device" : "Hide promotions for this visit";
    var hideHint = canPersist()
      ? "Your choice to hide this will be kept on this device because saving is on."
      : "This will stay hidden until you close or reload the page. Turn on saving if you want that remembered.";
    var sec = h("section", { "class": "panel promo", "aria-labelledby": hid, "data-promo-stage": stageId || "" },
      h("h2", { id: hid, text: "Promotion: optional books" }),
      p("This is an advertisement, not Sanctuary guidance and not a finding. You do not need to buy anything to use the Sanctuary, and it will never be required."),
      h("ul", null, promos.items.map(function (it) {
        return h("li", null, h("a", { href: it.url, target: "_blank", rel: "noopener noreferrer sponsored", text: it.title + " (opens Gumroad in a new tab)" }));
      })),
      p(hideHint, "hint"),
      h("button", { type: "button", "class": "btn btn-secondary", text: hideLabel, onclick: function () {
        state.preferences.hide_promotions = true;
        persist();
        announce(canPersist() ? "Promotions hidden on this device." : "Promotions hidden for this visit.");
        // Remove every promo currently on the page (home or end-of-stage).
        Array.prototype.forEach.call(document.querySelectorAll(".promo"), function (el) { el.remove(); });
      } }));
    return sec;
  }

  function recognitionPanel() {
    if (!state.recognition) state.recognition = C.emptyRecognition();
    var rec = state.recognition;
    var opt = h("input", { type: "checkbox", id: "opt-recognition", checked: rec.opted_in ? true : null });
    var pub = h("input", { type: "checkbox", id: "opt-public-credit", checked: rec.public_credit_consent ? true : null, disabled: rec.opted_in ? null : true });
    function apply() {
      rec.opted_in = opt.checked;
      rec.public_credit_consent = !!(opt.checked && pub.checked);
      pub.disabled = !opt.checked;
      if (!opt.checked) pub.checked = false;
      persist();
      announce(rec.opted_in ? "Participation acknowledgements are on." : "Participation acknowledgements are off.");
    }
    opt.addEventListener("change", apply);
    pub.addEventListener("change", apply);
    var list;
    if (rec.opted_in && rec.acknowledgements.length) {
      list = h("ul", null, rec.acknowledgements.map(function (a) {
        return h("li", { text: a.label + (a.recorded_at ? " First recorded " + a.recorded_at + "." : "") });
      }));
    } else if (rec.opted_in) {
      list = p("No acknowledgements yet. If you explore a question or add a note, a record of that action can appear here. It is not a score or a rank.", "hint");
    } else {
      list = p("Acknowledgements are off, so none are shown.", "hint");
    }
    return h("section", { "class": "panel", "aria-labelledby": "rec-h", id: "recognition" },
      h("h2", { id: "rec-h", text: "Participation acknowledgements (optional)" }),
      p("These are records of actions you took here. They are not a score, a rank, a badge of worth, or a judgment of you. Matrix stage names have not been defined, so this prototype does not issue stage badges."),
      h("div", { "class": "check" }, opt, h("label", { "for": "opt-recognition", text: "I would like optional participation acknowledgements on this device (off by default)" })),
      h("div", { "class": "check" }, pub, h("label", { "for": "opt-public-credit", text: "If a public contributor list is ever published, I would like to be credited. Nothing is published from this prototype. Off by default." })),
      list);
  }

  function pageConsent() {
    var c = state.consent;
    var save = h("input", { type: "checkbox", id: "opt-save", checked: c && c.save_questions_on_this_device ? true : null });
    var out = [
      h("h1", { text: "Before you come in", tabindex: "-1" }),
      p("You do not have to do this. You can leave at any time with the Step back button at the top of every page."),
      h("h2", { text: "What happens to what you type" }),
      ul([
        "By default, nothing is kept. When you close or reload this page, what you typed is gone.",
        "If you choose to save, your questions and notes are kept in this browser on this device only.",
        "Nothing is sent to us or to anyone else. This prototype has no way to share your data outside your device.",
        "You can download everything or delete everything on the My data page, whenever you like."
      ]),
      storageNote ? p(storageNote, "error") : null,
      h("h2", { text: "Your choice" }),
      h("div", { "class": "check" }, save, h("label", { "for": "opt-save", text: "Save my questions and notes on this device (off by default)" })),
      h("div", { "class": "check" },
        h("input", { type: "checkbox", id: "opt-share", disabled: true }),
        h("label", { "for": "opt-share", text: "Share with other apps or people (not available in this prototype)" })),
      h("h2", { text: "Optional acknowledgements" }),
      p("Off by default. These record actions you take, not a score or a judgment of you. You can change this later under My data."),
      h("div", { "class": "check" },
        h("input", { type: "checkbox", id: "opt-recognition", checked: state.recognition && state.recognition.opted_in ? true : null }),
        h("label", { "for": "opt-recognition", text: "I would like optional participation acknowledgements on this device (off by default)" })),
      h("div", { "class": "check" },
        h("input", { type: "checkbox", id: "opt-public-credit", checked: state.recognition && state.recognition.public_credit_consent ? true : null }),
        h("label", { "for": "opt-public-credit", text: "If a public contributor list is ever published, I would like to be credited. Nothing is published from this prototype. Off by default." })),
      h("div", { "class": "btn-row" },
        h("button", { type: "button", "class": "btn", text: "Enter", onclick: function () {
          session.entered = true; session.saveQuestions = save.checked;
          if (!state.recognition) state.recognition = C.emptyRecognition();
          var wantRec = document.getElementById("opt-recognition").checked;
          var wantPub = document.getElementById("opt-public-credit").checked;
          state.recognition.opted_in = wantRec;
          state.recognition.public_credit_consent = !!(wantRec && wantPub);
          if (save.checked) { state.consent = C.newConsent({ saveQuestions: true }, now()); persist(); }
          else if (state.consent) { state.consent = C.newConsent({ saveQuestions: false }, now()); persist(); }
          else if (canPersist()) persist();
          location.hash = "#/explore";
        } }),
        h("a", { "class": "btn btn-secondary", href: "#/stepped-back", text: "Not now" }))
    ];
    return out;
  }

  function pageExplore() {
    var result = h("div", { id: "q-result", "aria-live": "polite" });
    var err = h("p", { id: "q-error", "class": "error", role: "alert" });
    var ta = h("textarea", { id: "q-text", rows: "5", maxlength: String(C.MAX_QUESTION), "aria-describedby": "q-hint q-error" });
    var form = h("form", { novalidate: true, onsubmit: function (ev) {
      ev.preventDefault();
      var v = C.validateQuestion(ta.value);
      if (!v.ok) { err.textContent = v.error; ta.setAttribute("aria-invalid", "true"); ta.focus(); return; }
      err.textContent = ""; ta.removeAttribute("aria-invalid");
      var card;
      if (session.saveQuestions) { card = C.addQuestion(state, v.value, now()); persist(); }
      else card = C.buildQuestionCard(v.value, now(), 0);
      session.lastQuestion = card;
      result.textContent = "";
      var ack = C.addAcknowledgement(state, "explored_a_question", now());
      if (ack) persist();
      result.appendChild(h("section", { "class": "panel", "aria-labelledby": "qr-h" },
        h("h2", { id: "qr-h", text: "Your question" }),
        p(card.text),
        p("Nothing has looked into this question. This prototype has no live checking yet. " + (session.saveQuestions ? "It was saved on this device." : "It was not saved.")),
        ack ? p("A participation acknowledgement was recorded on this device. It is not a score or a rank.") : null,
        p("Below are made-up examples that show what a structured answer will look like.")));
      var stagePromo = maybePromo("explore");
      if (stagePromo) result.appendChild(stagePromo);
      announce("Your question was received. Examples are listed below.");
    } },
      h("label", { "for": "q-text", text: "What would you like to explore?" }),
      h("p", { id: "q-hint", "class": "hint", text: "Up to " + C.MAX_QUESTION + " characters. A question about the world, a text, or an idea. Please do not include private details about yourself." }),
      ta, err,
      h("div", { "class": "btn-row" }, h("button", { type: "submit", "class": "btn", text: "Explore this question" })));
    var out = [
      h("h1", { text: "Explore a question", tabindex: "-1" }),
      p(session.saveQuestions ? "Saving is on: questions and notes stay on this device." : "Saving is off: nothing you type is kept. You can change this in Change my choices."),
      h("p", null, h("a", { href: "#/consent", text: "Change my choices" })),
      form, result,
      h("h2", { text: "Examples of structured answers" }),
      h("p", null, h("span", { "class": "example-label", text: "EXAMPLE DATA" }), " These are invented to show the layout. They are not about you or your question.")
    ];
    if (session.lastQuestion) {
      var card0 = session.lastQuestion;
      result.appendChild(h("section", { "class": "panel", "aria-labelledby": "qr-h" },
        h("h2", { id: "qr-h", text: "Your question" }),
        p(card0.text),
        p("Nothing has looked into this question. This prototype has no live checking yet. " + (session.saveQuestions ? "It was saved on this device." : "It was not saved."))));
      var stagePromo0 = maybePromo("explore");
      if (stagePromo0) result.appendChild(stagePromo0);
    }
    out.push(findingList());
    return out;
  }

  function findingList() {
    if (data.error) return p("The example files could not be loaded: " + data.error, "error");
    if (!data.findings) return p("Loading examples\u2026");
    return h("ul", null, data.findings.map(function (f) {
      return h("li", null, h("a", { href: "#/finding/" + encodeURIComponent(f.finding_id), text: f.claim_text }));
    }));
  }

  function rows(pairs) {
    var dl = h("dl", { "class": "rows" });
    pairs.forEach(function (r) { dl.appendChild(h("dt", { text: r[0] })); dl.appendChild(h("dd", { text: r[1] })); });
    return dl;
  }

  function pageFinding(id) {
    var f = (data.findings || []).filter(function (x) { return x.finding_id === id; })[0];
    if (!f) return [h("h1", { text: "That example was not found", tabindex: "-1" }), h("p", null, h("a", { href: "#/explore", text: "Back to Explore" }))];
    var v = C.findingView(f, provFor(f));
    var noteErr = h("p", { id: "n-error", "class": "error", role: "alert" });
    var noteTa = h("textarea", { id: "n-text", rows: "3", maxlength: String(C.MAX_NOTE), "aria-describedby": "n-error" });
    var noteList = h("div", { id: "n-list" });
    function refreshNotes() {
      noteList.textContent = "";
      var mine = state.notes.filter(function (n) { return n.finding_id === v.id; });
      if (mine.length) noteList.appendChild(ul(mine.map(function (n) { return n.text; })));
    }
    refreshNotes();
    return [
      h("p", null, h("a", { href: "#/explore", text: "\u2190 Back to Explore" })),
      h("h1", { text: "Example answer", tabindex: "-1" }),
      h("p", null, h("span", { "class": "example-label", text: "EXAMPLE DATA" }), " " + v.example_note),
      h("p", { "class": "hint", text: "This describes a claim and its sources. It says nothing about you." }),

      h("section", { "aria-labelledby": "s-claim" }, h("h2", { id: "s-claim", text: "The claim looked at" }), p(v.claim)),
      h("section", { "aria-labelledby": "s-sum" }, h("h2", { id: "s-sum", text: "What the sources show" }), p(v.summary), p("How closely it was checked: " + v.depth)),
      h("section", { "aria-labelledby": "s-kind", "class": "kind" }, h("h2", { id: "s-kind", text: "Kind of statement: " + v.kind.name }), p(v.kind.help)),
      h("section", { "aria-labelledby": "s-con" }, h("h2", { id: "s-con", text: "Where sources disagree" }), listOrNone(v.contradictions, "No disagreements were recorded.")),
      h("section", { "aria-labelledby": "s-gap" }, h("h2", { id: "s-gap", text: "What is missing" }), listOrNone(v.gaps, "No gaps were recorded.")),
      h("section", { "aria-labelledby": "s-unc" }, h("h2", { id: "s-unc", text: "What is still uncertain" }), p(v.uncertainty)),
      h("section", { "aria-labelledby": "s-min" }, h("h2", { id: "s-min", text: "Other views that were kept" }), listOrNone(v.other_views, "No other views were recorded. That does not mean nobody could disagree.")),
      h("section", { "aria-labelledby": "s-src" }, h("h2", { id: "s-src", text: "Where this came from" }),
        v.sources.length ? h("ul", null, v.sources.map(function (s) {
          return h("li", null, rows([["Source", s.name + (s.cited ? " (relied on)" : "")], ["Fingerprint (SHA-256)", s.sha256], ["Rights note", s.license || "Not stated"], ["Retrieved", s.retrieved_at]]));
        })) : p("No sources are recorded.", "hint"),
        p("A matching fingerprint means the text is unchanged. It does not mean the text is true."),
        p("Checker: " + (v.checker || "not recorded") + ". Steps: " + (v.custody.join(", ") || "none") + ".")),
      h("section", { "aria-labelledby": "s-env" }, h("h2", { id: "s-env", text: "Energy and environmental cost of this answer" }), rows(v.env)),
      swarmSection(f),
      h("section", { "aria-labelledby": "s-data" }, h("h2", { id: "s-data", text: "Your data" }), p(v.data_note)),
      h("section", { "aria-labelledby": "s-note" }, h("h2", { id: "s-note", text: "Disagree or add a note" }),
        p("You may challenge anything on this page. " + (session.saveQuestions ? "Your note stays on this device." : "Saving is off, so a note is shown here but not kept.")),
        h("label", { "for": "n-text", text: "Your note" }), noteTa, noteErr,
        h("div", { "class": "btn-row" }, h("button", { type: "button", "class": "btn btn-secondary", text: "Add note", onclick: function () {
          var r = C.validateNote(noteTa.value);
          if (!r.ok) { noteErr.textContent = r.error; noteTa.focus(); return; }
          noteErr.textContent = "";
          if (session.saveQuestions) { C.addNote(state, v.id, r.value, now()); }
          else noteList.appendChild(ul([r.value]));
          var nack = C.addAcknowledgement(state, "added_a_note", now());
          if (session.saveQuestions || nack) persist();
          if (session.saveQuestions) refreshNotes();
          noteTa.value = ""; announce(nack ? "Note added. A participation acknowledgement was recorded." : "Note added.");
        } })), noteList)
    ];
  }

  // Optional path: shows a STORED mock run of the swarm for an example. Runs nothing, sends nothing.
  function swarmSection(f) {
    var run = data.swarm && data.swarm.runs ? data.swarm.runs.filter(function (x) { return x.example_finding_id === f.finding_id; })[0] : null;
    if (!run) return null;
    var panel = h("div", { id: "swarm-panel", hidden: true });
    var btn = h("button", { type: "button", "class": "btn btn-secondary", "aria-expanded": "false", "aria-controls": "swarm-panel", text: "Show the mock investigation of this example", onclick: function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      if (!open && !panel.firstChild) panel.appendChild(swarmPanel(C.swarmView(run)));
      btn.setAttribute("aria-expanded", open ? "false" : "true");
      if (open) panel.setAttribute("hidden", ""); else panel.removeAttribute("hidden");
      btn.textContent = open ? "Show the mock investigation of this example" : "Hide the mock investigation";
      announce(open ? "Mock investigation hidden." : "Mock investigation shown below the button.");
    } });
    return h("section", { "aria-labelledby": "s-swarm" }, h("h2", { id: "s-swarm", text: "Investigate this claim (example / mock)" }),
      p("This does not investigate anything real. It shows a stored, pretend run of the Integrity Swarm on this invented example, so you can see how the parts fit together. Nothing you typed is used, and nothing is sent anywhere."),
      btn, panel);
  }

  function swarmPanel(v) {
    function sec3(title, body) { return h("div", null, h("h3", { text: title }), body); }
    return h("div", { "class": "panel" },
      h("p", { "class": "example-label", role: "note", text: v.banner }),
      sec3("How closely it was checked", p(v.tier)),
      sec3("Who looked (each part is code, not a person)", ul(v.roles)),
      sec3("What the pretend run found", p(v.outcome)),
      sec3("Measured or directly checked", listOrNone(v.measured, "Nothing was directly checked.")),
      sec3("Interpretation (a reading, not established fact)", listOrNone(v.opinions, "No checker gave a reading.")),
      sec3("Where checkers disagree", listOrNone(v.contradictions, "No disagreements were recorded.")),
      sec3("What was not checked", listOrNone(v.gaps, "No gaps were recorded.")),
      sec3("What is still uncertain", p(v.uncertainty)),
      sec3("Other views that were kept", listOrNone(v.other_views, "No other views were recorded.")),
      sec3("Extra checker decisions", h("div", null, listOrNone(v.spawn, "No extra checker was asked for."), p(v.spawn_limits, "hint"))),
      sec3("Energy and environmental cost of this mock run", rows(v.env)),
      sec3("Truth Beacon", p(v.beacon)));
  }

  function pageData() {
    var preview = h("pre", { id: "data-preview", tabindex: "0", role: "region", "aria-labelledby": "preview-h" });
    var confirmBox = h("div", { id: "confirm-box" });
    function refresh() { preview.textContent = JSON.stringify(C.exportData(state, now()), null, 2); }
    refresh();
    var qs = state.questions.length, ns = state.notes.length;
    return [
      h("h1", { text: "My data", tabindex: "-1" }),
      p("This is everything the prototype keeps about you. It is stored in this browser only. Nothing has been sent anywhere."),
      storageNote ? p(storageNote, "error") : null,
      rows([
        ["Saving is", state.consent && state.consent.save_questions_on_this_device ? "On" : "Off"],
        ["Saved questions", String(qs)],
        ["Saved notes", String(ns)]
      ]),
      h("div", { "class": "btn-row" },
        h("button", { type: "button", "class": "btn", text: "Download my data (JSON file)", onclick: download }),
        h("button", { type: "button", "class": "btn btn-danger", text: "Delete everything on this device", onclick: askDelete })),
      confirmBox,
      recognitionPanel(),
      h("h2", { id: "preview-h", text: "Preview" }), preview,
      maybePromo("data")
    ];
    function download() {
      var blob = new Blob([JSON.stringify(C.exportData(state, now()), null, 2)], { type: "application/json" });
      var url = URL.createObjectURL(blob);
      var a = h("a", { href: url, download: "sanctuary-prototype-my-data.json" });
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      announce("Your data was downloaded to your device.");
    }
    function askDelete() {
      confirmBox.textContent = "";
      var yes = h("button", { type: "button", "class": "btn btn-danger", text: "Yes, delete everything", onclick: function () {
        var ok = C.deleteAll(storage);
        state = C.emptyState(); session = { entered: false, saveQuestions: false, lastQuestion: null };
        announce(ok ? "Everything was deleted from this device." : "Deletion could not be confirmed.");
        route();
      } });
      var no = h("button", { type: "button", "class": "btn btn-secondary", text: "Cancel", onclick: function () { confirmBox.textContent = ""; announce("Cancelled. Nothing was deleted."); } });
      confirmBox.appendChild(h("div", { "class": "panel", role: "group", "aria-label": "Confirm deletion" }, p("This removes your saved questions, notes, choices and settings from this device. It cannot be undone."), h("div", { "class": "btn-row" }, yes, no)));
      yes.focus();
    }
  }

  function pageAbout() {
    var acc = data.accounting;
    return [
      h("h1", { text: "About this prototype", tabindex: "-1" }),
      h("p", null, h("span", { "class": "example-label", text: "PROTOTYPE" }), " This is a small local demonstration for the Phase Two work. It is not a live service."),
      h("h2", { text: "What it does" }),
      ul(["Lets you enter by choice, and step back at any time.", "Lets you type a question and see what a structured answer looks like, using invented example data.", "Lets you download or delete everything it keeps."]),
      h("h2", { text: "What it does not do" }),
      ul(["It does not investigate your question. No real checking system is connected. A stored, pretend (mock) run of the Integrity Swarm can be shown for the invented examples, and it is always labeled as mock.", "It does not diagnose, label, score, or rank you.", "It does not send anything off your device, and it has no accounts, payments, or tracking.", "It is not connected to Truth Beacon or MOS, and it does not run the Monstrum Integrity Swarm on anything you type."]),
      h("h2", { text: "Environmental accounting for this page" }),
      acc ? rows(C.envRows(acc)) : p("Not loaded."),
      h("h2", { text: "Accessibility" }),
      p("Built toward WCAG 2.2 AA with keyboard use, plain language, visible focus, and text that resizes. An agent-run automated audit is in the project's accessibility report. Real people, including people who use screen readers, have not tested it yet. That testing is still pending. If something does not work for you, please write to scarzfrmgod@gmail.com.")
    ];
  }

  function pageStepped() {
    session.entered = false; session.saveQuestions = false; session.lastQuestion = null;
    var saved = state.questions.length + state.notes.length;
    return [
      h("h1", { text: "You have stepped back", tabindex: "-1" }),
      p("That is fine. Nothing more will happen. You do not need to give a reason."),
      p(saved ? "You still have " + saved + " saved item(s) on this device. They stay there until you delete them." : "Nothing is saved on this device."),
      h("div", { "class": "btn-row" }, h("a", { "class": "btn btn-secondary", href: "#/data", text: "Download or delete my data" }), h("a", { "class": "btn btn-secondary", href: "#/", text: "Return home" })),
      maybePromo("stepped-back")
    ];
  }

  // ---- routing
  function announce(msg) { announcer.textContent = ""; setTimeout(function () { announcer.textContent = msg; }, 50); }

  function route() {
    var hash = location.hash || "#/";
    var parts = hash.replace(/^#\/?/, "").split("/");
    var name = parts[0] || "home";
    var content;
    if (name === "explore" || name === "finding") {
      if (!session.entered) { location.hash = "#/consent"; return; }
    }
    if (name === "home") content = pageHome();
    else if (name === "consent") content = pageConsent();
    else if (name === "explore") content = pageExplore();
    else if (name === "finding") content = pageFinding(decodeURIComponent(parts[1] || ""));
    else if (name === "data") content = pageData();
    else if (name === "about") content = pageAbout();
    else if (name === "stepped-back") content = pageStepped();
    else content = [h("h1", { text: "Page not found", tabindex: "-1" }), h("p", null, h("a", { href: "#/", text: "Go home" }))];
    main.textContent = "";
    content.forEach(function (n) { if (n) main.appendChild(n); });
    Array.prototype.forEach.call(document.querySelectorAll("[data-nav]"), function (a) {
      if (a.getAttribute("data-nav") === name || (name === "finding" && a.getAttribute("data-nav") === "explore")) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    var h1 = main.querySelector("h1");
    document.title = (h1 ? h1.textContent : "Sanctuary") + " \u2013 Sanctuary (prototype)";
    window.scrollTo(0, 0);
    if (h1) { h1.focus(); announce(h1.textContent); }
  }

  document.getElementById("step-back").addEventListener("click", function () {
    if (location.hash === "#/stepped-back") route(); else location.hash = "#/stepped-back";
  });
  window.addEventListener("hashchange", route);
  load().then(route);
})();
