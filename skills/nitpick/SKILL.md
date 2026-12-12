---
name: nitpick
description: >-
  Preview a page, component, route, or stylesheet locally with hot reload, then make one small design change per message.
  Use for "/nitpick <thing>", "nitpick X", "let's polish X", "design pass on X", or quick visual iteration.
---

# Nitpick

Open a live preview, then make and commit one design tweak per message until the user exits. If the user asks a question instead, answer it and resume the loop.

## 1. Pin the target

If the user gives no target, use the whole project without asking them to pick a page. Start the repo's dev server, open the home route, and tell the user they can narrow the target at any time.

For the whole project, start with global styles, tokens, and layout. Follow each tweak to the files that render the part the user points to.

1. Find the files that render the target: component, styles, tokens, and the route that mounts it. Use `rg` on visible text, class names, or component names.
2. If the target maps to two or more places, pick the likeliest and say so. Ask only when a wrong pick would waste real setup time.
3. Note the data the target needs to render: auth, API data, feature flags. This decides the surface in step 2.

**Done when:** you can name the target's main file and the URL or route where it shows.

## 2. Pick the live surface

Take the first option that works, and tell the user which one you picked and why in one line.

1. **Dev server with hot reload.** Find the command in `package.json`, `AGENTS.md`, or the README. If the target needs a backend, start one or connect to one already running.
2. **Existing story.** If Storybook, Ladle, or Histoire has a story for the target, run it to skip auth and data setup.
3. **Scratch route.** If login, navigation, or live data makes the real page hard to reach, add `nitpick-<slug>` to render only the target with fixture data.
4. **Static file with reload.** For plain HTML and CSS or an exported snippet, serve the folder with `npx browser-sync start --server --files "**/*"` or `npx live-server`.
5. **Rebuild and screenshot.** If no preview reloads, rebuild and take a screenshot after each tweak. Tell the user that each tweak needs a rebuild.

If there's a companion skill named `nitpick-<project>` for the target's project (for example, one that starts a dev server against production data), follow its setup instead of section 3.

## 3. Set up

1. Work in a separate worktree so the main checkout stays clean: create `.worktrees/nitpick-<slug>` on branch `nitpick/<slug>`. If you are already in a linked worktree, or the repo's instructions say otherwise, follow those instead.
2. Install dependencies in the worktree if `node_modules` or the equivalent is missing.
3. Find a free port. Do not take ports the user's main dev server or other sessions use. `lsof -iTCP -sTCP:LISTEN -nP` lists them.
4. Start the server in the background with output logged to `/tmp/nitpick-<slug>.log`. Wait for it with a bounded poll on the URL, not a fixed sleep.
5. Open the URL with `open <url>` on macOS.
6. Write the session state to `/tmp/nitpick-<slug>.md`: worktree path, branch, server command, PID, URL, main files, and the base commit. If the context is compacted, this file holds what you need to continue.
7. Tell the user the URL, the surface, and the main files in three lines or fewer. Then say the loop is on.

For a hot-reload preview, confirm the URL loads and a no-op edit, such as a whitespace change, triggers a reload without a restart. Check the page or server log.

## 4. The loop

Each user message is one tweak, such as "more padding", "the gray is too warm", "make the title wrap less", or "match the card above".

For each tweak:

1. Change the smallest set of values that satisfies the request. Prefer existing tokens, variables, and utility classes to raw values. Leave structure, names, and nearby formatting alone.
2. Commit it in the worktree with a message that quotes the tweak: `nitpick: more padding on the card header`. One commit per tweak makes undo exact.
3. Reply in one or two lines: what changed, as `file:line` and the before and after values. Example: `` `Card.tsx:42` padding `12px` to `16px` ``.
4. If hot reload may miss the change (component structure, new imports, config, or CSS-in-JS edge cases), say "hard refresh needed".

Rules for the loop:

- Do not run tests, lint, or typecheck unless the user asks or the change breaks the page. If the dev server log shows an error after an edit, fix it before replying.
- If a tweak is ambiguous ("make it pop"), make your best guess, say what you chose, and offer one alternative in a few words. Do not stop to ask.
- If a tweak would change more than about 20 lines or touch shared components used elsewhere, say so in one line and ask before doing it.
- Only screenshot when the user asks, or when you cannot tell whether a change worked. Use Playwright or the harness's browser tool if one is available.

### Loop commands

- **"undo"** or **"back N":** `git reset --hard HEAD~N` (default 1) in the worktree, and name the tweaks removed.
- **"compare"** or **"log":** show the diff or one-line commit list since the base.

## 5. Exit

The loop ends when the user says "done", "ship it", "that's it", or switches to unrelated work.

1. Stop the server by PID. Delete the scratch route from step 2 if you made one, in its own commit.
2. Squash the tweak commits into one commit with a message that lists the net changes, in the repo's commit style. If the user wants per-tweak history, skip the squash.
3. Follow the repo's commit and PR rules. Report the branch, the net diff stat, and whether to merge, open a PR, or continue later.
4. Delete `/tmp/nitpick-<slug>.md`.
