# Accessibility report (Phase Two prototype)

**Date:** 2026-12-06, morning (America/New_York).  
**Authors:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network. Audit run by the lead agent (sanctuaryscarz).  
**Scope:** the local Accessible Sanctuary prototype (`phase2/prototype/`).  
**Status of this report:** agent-run automated testing only.

## Important limit

**Real-user testing and testing with a real screen reader have not been done.** They are still pending. The owner said an agent would do testing for now, or that one would be assigned later. This report is that agent-run pass. It is not a WCAG certification, not a manual expert audit, and not a substitute for people who use assistive technology, including disabled testers.

A later agent or real users should re-test with NVDA, VoiceOver, JAWS, or TalkBack, and with keyboard-only use on a real device, before any public release.

## How this audit was run

| Method | Tool | What it covers |
|---|---|---|
| Automated rules | axe-core 4.14.1 injected into headless Google Chrome 156, driven by puppeteer-core | WCAG-oriented automated checks on nine views |
| Keyboard-only walkthrough | Chrome: Tab through each view after load; record the focused control | Order, labels, whether a keyboard user can reach actions |
| Contrast | (1) Unit test of the CSS palette (WCAG 2.2 AA: 4.5:1 text, 3:1 focus and borders). (2) Computed styles sampled from live elements. (3) axe `color-contrast` among the passing rules | Color contrast |
| Screen-reader *emulation* | Chrome DevTools accessibility tree (`page.accessibility.snapshot`), plus checks that buttons, links, headings, text boxes, and checkboxes have an accessible name | Roles and names a screen reader would typically see. **Not** a real screen reader |

The runner is `phase2/tools/audit-a11y.js`. Re-run:

```bash
python3 phase2/prototype/server.py --port 8765
# in another terminal, after: npm install --prefix phase2/tools
node phase2/tools/audit-a11y.js
```

Views audited: Home, About, Consent, Explore (empty and after submitting a question), an example finding, My data, Stepped back, and Explore after opting in to acknowledgements.

## Findings and fixes

### Fixed in this update

| ID | Severity | Finding | Fix |
|---|---|---|---|
| axe `region` | Moderate | The prototype notice sat in a `div` with `role="note"`, which is not a landmark, so that content was outside header / main / footer | Changed to `<aside class="banner" aria-label="Prototype notice">`. After the fix, axe reported **no violations** on all nine views |
| axe `aria-prohibited-attr` (needs review) | Serious, incomplete | The data preview was a `<pre aria-label="…">`. A generic `pre` must not take `aria-label` under current ARIA rules | Gave the preview `role="region"` and `aria-labelledby="preview-h"`, and an `id` on the Preview heading. Axe then reported the check as a pass, with no incomplete results |

### Checks that passed (after the fixes)

- **axe-core:** 0 violations and 0 incomplete results on all nine views (38–44 passing rules per view, including `color-contrast`, `label`, `button-name`, `link-name`, `page-has-heading-one`, `landmark-one-main`, `html-has-lang`, `bypass`).
- **Structure:** `lang="en"`, one `h1` per view, skip link, `header` / `nav` / `main` / `footer` landmarks, a polite live region, no positive `tabindex`, every input and textarea has a visible label.
- **Focus on arrival:** after each navigation, focus is moved to the new `h1`, and the heading is announced.
- **Keyboard:** all actions (Enter, Explore, Hide promotions, Add note, Download, Delete, Step back, acknowledgement checkboxes, Gumroad links) are native controls and are reachable by Tab. Promotional links are named and marked as opening in a new tab. The optional mock-investigation control on the finding page (added by the Integrity Swarm worker) is a named button and is keyboard-operable.
- **Contrast:** palette unit tests still meet 4.5:1 (text) and 3:1 (focus and borders). Live computed samples found no text below 4.5:1. axe `color-contrast` passed.
- **Accessibility tree:** no unnamed buttons, links, headings, text boxes, or checkboxes. Landmarks present: `banner`, `navigation`, `complementary` (the prototype notice), `main`, `contentinfo`, plus `status` for announcements.
- **Target size and motion:** controls are at least 2.75rem tall; `prefers-reduced-motion` and `forced-colors` remain in the CSS; zoom is not locked.

### Notes, not treated as failures

- Because focus is moved to the `h1` after each view change, the first Tab goes to the first control *after* that heading (the page content), and the skip link and main navigation are reached after the tab order wraps, or by Shift+Tab. That is intentional, so a keyboard or screen-reader user is placed on the new page's heading. It is worth re-checking with a real screen reader.
- The automated keyboard walk sometimes recorded a brief `BODY` focus between the last footer link and the skip link. It did not block any control. Worth watching in a real browser.

## What was not tested

- Real screen readers (NVDA, VoiceOver, JAWS, TalkBack) or braille displays
- Real people, including disabled testers
- Mobile phones, switch devices, or voice control
- A manual 400% zoom / reflow pass (WCAG 1.4.10)
- Reading-level measurement
- Browsers other than headless Chrome 156
- Automated visual regression

## Charter and policy

No change in this audit introduced a paywall, a rank, or a label of a person. Promotional spots stay labeled and dismissible. The About page states that real-user testing is still pending and points to scarzfrmgod@gmail.com if something does not work.

## Next step

Assign a later agent, or invite real users, to do a screen-reader and keyboard pass on a real device, and record their findings here.
