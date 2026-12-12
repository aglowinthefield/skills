---
name: design-audit
description: >-
  Audit a running app against house-style and its DESIGN.md. Commit each fix separately and let the user choose what to keep from before-and-after screenshots.
  Use for a design audit, a review of an existing app, or a request to bring an app in line with house-style.
---

# Design audit

Find where the app breaks a named design rule. Commit each fix separately and land only the fixes the user keeps after reviewing screenshots.

Run the Node scripts from `<skill-dir>/scripts`. Keep audit files in `.design-audit/` inside the audit worktree, and add that path to the repo's `.git/info/exclude`.

## 1. Set up

1. Load `house-style` and read the repo's `DESIGN.md` if it has one. Read `web-design-guidelines`' `references/command.md` for accessibility and mechanics.
2. Create the worktree: `git worktree add .worktrees/design-audit-<date> -b design-audit/<date> main`. Every command below runs there.
3. Follow `nitpick` setup, starting with the repo's dev server. Run it in the background and log its output. For Tauri or Electron, audit the same UI in a browser.
4. If the user named a route, component, or other target, audit that. Otherwise, list the app's screens and audit up to eight, most used first.
5. Write `.design-audit/screens.json`:

```json
{
  "baseUrl": "http://127.0.0.1:5173",
  "viewports": [{ "name": "desktop", "width": 1440, "height": 900 }],
  "modes": {
    "dark": { "colorScheme": "dark" },
    "light": { "colorScheme": "light", "init": "localStorage.setItem('theme','light')" }
  },
  "screens": [
    { "name": "board", "path": "/", "waitFor": "main" },
    { "name": "card-dialog", "path": "/", "waitFor": "main", "setup": "document.querySelector('[data-card]').click()", "after": "[role=dialog]" }
  ]
}
```

- If the app stores its theme locally, use `init` to set it before load.
- If the server sets the theme, use the mode's `setup` to set it after load, for example `"setup": "document.documentElement.dataset.theme='light'"`. Check that the light screenshots show the light theme.
- For screens that run on phones, add `{ "name": "phone", "width": 390, "height": 844 }` and select it per screen with `"viewports": ["phone"]`.

Run `node <skill-dir>/scripts/capture.mjs .design-audit/screens.json .design-audit/shots/base`. Before continuing, check that it exits `0` and inspect every screenshot.

## 2. Find

Look at each base screenshot and read the code behind it. A finding is one departure from a named rule, with:

- `rule`: the rule it breaks, cited by source (`house-style: colour is meaning`, `DESIGN.md: 11px minimum`, `web-design-guidelines: focus states`)
- `where`: `file:line`
- `why`: one sentence on what the user sees
- the fix you intend

A repo with no `DESIGN.md` gets that as finding 1: write it with house-style's DESIGN.md routine. Order the rest by how much a user would notice, and keep each finding small enough to judge from one screenshot pair. Where a rule and the repo's `DESIGN.md` disagree on purpose (a recorded exception), it is not a finding.

## 3. Fix and capture

For each finding, in order:

1. Make the change and commit it alone: `design-audit: <finding title>`.
2. Capture: `node <skill-dir>/scripts/capture.mjs .design-audit/screens.json .design-audit/shots/<id>`. Wait for the dev server to finish rebuilding first (watch its log).
3. Look at the new screenshots. If the fix did not land or broke something else, amend the commit and capture again.

Then write `.design-audit/findings.json`:

```json
{
  "repo": "topiary",
  "base": "<sha of main>",
  "findings": [
    { "id": "f1", "title": "Raise 10px labels to 11px", "rule": "DESIGN.md: 11px minimum", "why": "Lane counts are hard to read in compact density.", "commit": "<sha>", "screens": ["board"] }
  ]
}
```

Compare the first finding against `base` and each later finding against the previous capture. Use `screens` to limit what each review shows.

## 4. Review with the user

1. Start `node <skill-dir>/scripts/compare.mjs .design-audit --port 4870` in the background and open the URL it prints.
   - If the user reviews from another device over Tailscale, add `--host $(tailscale ip -4)` and give them `http://<machine>:4870/`.
   - For anyone outside the tailnet, use `share-preview`.
2. Give the finding count and name the review modes: side by side, slider, and pixel diff. Wait for the user to finish.
3. Read `.design-audit/choices.json`. A note on a finding is a request: change that fix, amend its commit, capture again, and ask the user to review that finding again.

Review is done when `choices.json` exists, its `savedAt` is newer than every capture, and every note has been answered.

## 5. Land and record

1. Create the landing branch from `main` and cherry-pick the kept commits in order. Resolve conflicts from a dropped dependency by hand, and tell the user if a kept fix needed a dropped one.
2. Run the repo's checks, then land it the way the repo lands work (straight to `main`, or a PR).
3. Write a short vault note with `vault-writing`: scope, each finding with its rule, kept or dropped, and the landed commits. Leave screenshots out; the commits carry the change.
4. Stop the review server and the dev server, then remove the worktree.
