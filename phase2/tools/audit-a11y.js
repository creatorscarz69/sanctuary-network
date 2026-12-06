#!/usr/bin/env node
/**
 * Agent-run accessibility audit for the Phase Two prototype.
 * Uses headless Chromium + axe-core, a keyboard walkthrough, and
 * accessibility-tree snapshots. This is not a substitute for testing
 * with real people or a real screen reader.
 *
 *   python3 phase2/prototype/server.py --port 8765 &
 *   node phase2/tools/audit-a11y.js
 *
 * Writes phase2/tools/audit-a11y-results.json
 */
"use strict";

const fs = require("fs");
const path = require("path");
const http = require("http");
const puppeteer = require("puppeteer-core");

const ROOT = path.resolve(__dirname, "..");
const RESULTS = path.join(__dirname, "audit-a11y-results.json");
const CHROME = process.env.CHROME_PATH || "/usr/bin/google-chrome";
const BASE = process.env.P2_BASE || "http://127.0.0.1:8765";
const axeSource = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");

function waitForServer(url, tries) {
  return new Promise((resolve, reject) => {
    const tick = (n) => {
      http.get(url, (r) => { r.resume(); resolve(); }).on("error", () => {
        if (n <= 0) reject(new Error("server not up: " + url));
        else setTimeout(() => tick(n - 1), 150);
      });
    };
    tick(tries || 40);
  });
}

async function axeRun(page) {
  await page.evaluate(axeSource);
  return page.evaluate(async () => {
    const r = await axe.run(document, { resultTypes: ["violations", "incomplete", "passes"] });
    return {
      violations: r.violations.map((v) => ({
        id: v.id, impact: v.impact, description: v.description, help: v.help, helpUrl: v.helpUrl,
        nodes: v.nodes.map((n) => ({ html: n.html, target: n.target, failureSummary: n.failureSummary }))
      })),
      incomplete: r.incomplete.map((v) => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length })),
      passes: r.passes.map((v) => v.id)
    };
  });
}

async function tree(page) {
  const snap = await page.accessibility.snapshot({ interestingOnly: true });
  const rows = [];
  (function walk(n, depth) {
    if (!n) return;
    rows.push({
      depth, role: n.role, name: n.name || "",
      description: n.description || "",
      focused: !!n.focused, disabled: !!n.disabled,
      value: n.value != null ? String(n.value) : ""
    });
    (n.children || []).forEach((c) => walk(c, depth + 1));
  })(snap, 0);
  return rows;
}

async function keyboardWalk(page, limit) {
  const seen = [];
  for (let i = 0; i < (limit || 40); i++) {
    await page.keyboard.press("Tab");
    const info = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return { tag: "BODY", id: "", text: "", role: "", name: "" };
      const name = (el.getAttribute("aria-label") || (el.labels && el.labels[0] && el.labels[0].textContent) || el.textContent || "").trim().slice(0, 120);
      return { tag: el.tagName, id: el.id || "", href: el.getAttribute("href") || "", text: (el.textContent || "").trim().slice(0, 80), role: el.getAttribute("role") || "", name };
    });
    seen.push(info);
    if (seen.length > 1 && info.tag === seen[0].tag && info.id === seen[0].id && info.href === seen[0].href && info.text === seen[0].text) break;
  }
  return seen;
}

async function contrastSample(page) {
  return page.evaluate(() => {
    function lum(hex) {
      const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
        .map((x) => (x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4));
      return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    }
    function hex(color) {
      const m = color.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
      if (!m) return null;
      return "#" + [m[1], m[2], m[3]].map((n) => Number(n).toString(16).padStart(2, "0")).join("");
    }
    function ratio(a, b) {
      if (!a || !b) return null;
      const pair = [lum(a), lum(b)].sort((x, y) => y - x);
      return (pair[0] + 0.05) / (pair[1] + 0.05);
    }
    return Array.from(document.querySelectorAll("h1,h2,p,a,button,label,li,dt,dd,.hint,.tag,.example-label,.banner")).slice(0, 80).map((el) => {
      const s = getComputedStyle(el);
      let bg = s.backgroundColor, node = el;
      while (bg === "rgba(0, 0, 0, 0)" && node.parentElement) {
        node = node.parentElement;
        bg = getComputedStyle(node).backgroundColor;
      }
      const fg = hex(s.color), bgh = hex(bg);
      const r = ratio(fg, bgh);
      return { tag: el.tagName, text: (el.textContent || "").trim().slice(0, 40), fg, bg: bgh, ratio: r, fail: r != null && r < 4.5 };
    });
  });
}

async function auditView(page, name) {
  const title = await page.title();
  const h1 = await page.$eval("main h1, h1", (el) => el.textContent).catch(() => "");
  const focused = await page.evaluate(() => {
    const el = document.activeElement;
    return el ? { tag: el.tagName, text: (el.textContent || "").trim().slice(0, 80), id: el.id } : null;
  });
  const issues = [];
  // Basic structural checks
  const structure = await page.evaluate(() => ({
    lang: document.documentElement.lang,
    mains: document.querySelectorAll("main").length,
    h1s: document.querySelectorAll("h1").length,
    skip: !!document.querySelector("a.skip-link"),
    live: !!document.querySelector("[aria-live]"),
    unlabeled: Array.from(document.querySelectorAll("input,textarea,select")).filter((el) => {
      if (el.id && document.querySelector('label[for="' + el.id + '"]')) return false;
      if (el.getAttribute("aria-label") || el.getAttribute("aria-labelledby")) return false;
      return true;
    }).map((el) => el.id || el.outerHTML.slice(0, 80)),
    positiveTabindex: Array.from(document.querySelectorAll("[tabindex]")).filter((el) => Number(el.getAttribute("tabindex")) > 0).map((el) => el.outerHTML.slice(0, 80))
  }));
  if (structure.lang !== "en") issues.push("html lang is not en");
  if (structure.mains !== 1) issues.push("expected one main, found " + structure.mains);
  if (structure.h1s !== 1) issues.push("expected one h1, found " + structure.h1s);
  if (!structure.skip) issues.push("missing skip link");
  if (structure.unlabeled.length) issues.push("unlabeled controls: " + structure.unlabeled.join(", "));
  if (structure.positiveTabindex.length) issues.push("positive tabindex present");

  const axe = await axeRun(page);
  const acc = await tree(page);
  const keys = await keyboardWalk(page);
  const contrast = await contrastSample(page);
  const contrastFails = contrast.filter((c) => c.fail);

  // Screen-reader emulation: every button/link/heading in the tree has a name
  const unnamed = acc.filter((n) => ["button", "link", "textbox", "checkbox", "heading"].includes(n.role) && !String(n.name).trim());
  if (unnamed.length) issues.push("accessibility tree: unnamed interactive or heading: " + unnamed.map((n) => n.role).join(", "));

  return {
    name, title, h1, focusedAfterLoad: focused, structure,
    axe, unnamedRoles: unnamed, accessibilityTree: acc,
    keyboard: keys, contrastFails,
    issues,
    axeViolations: axe.violations
  };
}

(async () => {
  await waitForServer(BASE + "/healthz");
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: true,
    args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 800 });

  const views = [];
  async function go(hash, name) {
    await page.goto(BASE + "/" + hash, { waitUntil: "networkidle0" });
    await new Promise((r) => setTimeout(r, 80));
    views.push(await auditView(page, name));
  }

  await go("#/", "home");
  await go("#/about", "about");
  await go("#/consent", "consent");

  // Enter without saving, then explore / finding / data / step back
  await page.click("main button.btn"); // Enter
  await new Promise((r) => setTimeout(r, 80));
  views.push(await auditView(page, "explore-empty"));

  await page.type("#q-text", "Is this an example question?");
  await page.click("form button[type=submit]");
  await new Promise((r) => setTimeout(r, 80));
  views.push(await auditView(page, "explore-after-submit"));

  await page.goto(BASE + "/#/finding/example-finding-002", { waitUntil: "networkidle0" });
  await new Promise((r) => setTimeout(r, 80));
  views.push(await auditView(page, "finding"));

  await go("#/data", "data");
  await go("#/stepped-back", "stepped-back");

  // Re-enter with saving and recognition for that surface
  await page.goto(BASE + "/#/consent", { waitUntil: "networkidle0" });
  await page.click("#opt-save");
  await page.click("#opt-recognition");
  await page.click("main button.btn");
  await new Promise((r) => setTimeout(r, 80));
  views.push(await auditView(page, "explore-after-opt-in"));

  await browser.close();

  const summary = {
    when: new Date().toISOString(),
    base: BASE,
    tool: "axe-core " + JSON.parse(fs.readFileSync(require.resolve("axe-core/package.json"), "utf8")).version + " + puppeteer-core + Chrome accessibility tree",
    disclaimer: "Agent-run automated audit only. Real-user and real screen-reader testing is still pending.",
    views: views.map((v) => ({
      name: v.name, h1: v.h1, issues: v.issues,
      axeViolations: v.axeViolations.map((x) => ({ id: x.id, impact: x.impact, help: x.help, nodes: x.nodes.length })),
      contrastFails: v.contrastFails.length, unnamedRoles: v.unnamedRoles.length,
      keyboardStops: v.keyboard.length
    })),
    detail: views
  };
  fs.writeFileSync(RESULTS, JSON.stringify(summary, null, 2));
  const viol = views.flatMap((v) => v.axeViolations.map((x) => v.name + ": " + x.id + " (" + x.impact + ")"));
  const extra = views.flatMap((v) => v.issues.map((i) => v.name + ": " + i));
  console.log("Wrote", RESULTS);
  console.log("Axe violations:", viol.length ? viol.join("\n") : "none");
  console.log("Other issues:", extra.length ? extra.join("\n") : "none");
  // non-zero exit only used by the test runner if we want; audit itself always writes
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
