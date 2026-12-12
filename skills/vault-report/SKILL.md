---
name: vault-report
description: >-
  Export a Tailwind and Mermaid HTML report to Obsidian as themed notes, one per marked section plus an index.
  Use for HTML audits, architecture reviews, explainers, or comparisons, when asked to save a report to the vault, or when report colours need refreshing after a theme or palette change.
---

# Vault report

Run `scripts/vault-report.mjs` to export an HTML report to the vault. The script writes a note for each `data-note` section and puts the remaining content in the index.

The exporter renders Mermaid to static SVG and maps colour roles to Compline's `--c-*` variables, falling back to Obsidian's variables. It rebuilds and enables `.obsidian/snippets/vault-report.css` from all report notes in the vault.

## Write the source report

- Use stock Tailwind classes and design for light mode: white cards on a stone background with slate text. The exporter ignores custom `tailwind.config`.
- Choose colours by role: red for problems, emerald for positive or deep accents, amber for caution, sky or blue for links, and neutrals for structure. The exporter maps `bg-slate-900` to a raised dark surface.
- Put the content in `<main>`. Add `data-note="<note name>"` and a heading to each section that needs its own note. Obsidian hides the inline title.
- Use `data-props='{"strength":"Strong"}'` to add frontmatter to a note, or put it on `<main>` to add frontmatter to the index. Use `data-note-skip` to omit a wrapper from the index, such as an emptied card grid.
- Link between sections with `href="#id"`. Links become internal links to the note that holds the target.
- Diagrams go in `<pre class="mermaid">`. Classic `classDef` colours from the Tailwind palette map like everything else.
- The report's own `<style>` is kept, scoped to this report and themed.
- Notes are static. Obsidian runs no scripts, so anything built or toggled by JS at view time is lost. Images need absolute URLs or data URIs.

## Run it

```bash
node ~/.agents/skills/vault-report/scripts/vault-report.mjs <report.html> \
  --dest "<folder inside the vault>" --name "<index note name>" [--date YYYY-MM-DD]
```

- The script writes to `$DEV_VAULT`; `--vault` overrides. Put the folder where the vault-writing skill says, such as `Silk/<topic>/`. Notes get `status: needs-review`, `date`, and a `report:` link to the index; `--status` changes the first.
- It refuses to overwrite existing notes. Check them for the user's annotations first (`rg -n '%%|\{>>' <folder>`); if there are none, rerun with `--force`. Notes in the folder that this export didn't write are listed, never deleted.
- `--rebuild` regenerates the snippet only: after deleting a report folder, or after changing the colour roles in `scripts/palette.mjs`.
- Needs Chrome (Playwright's cached Chromium, an installed Chrome, Edge on Windows, or `$CHROME`) and network for Mermaid. The first run installs Tailwind 3 and PostCSS into `~/.cache/vault-report`.
- A render error (bad Mermaid, duplicate note names) stops the export before anything is written.

## Checking the result

Obsidian reloads the snippet automatically. To inspect the note with the CLI, enable **Settings** > **General** > **Advanced** > **Command line interface**. Read the output even if the CLI exits `0`.

- On macOS, run `/Applications/Obsidian.app/Contents/MacOS/obsidian-cli open vault=<name> path="<folder>/<note>.md"`.
- On Windows, run `%LOCALAPPDATA%\Programs\Obsidian\Obsidian.com` with the same arguments.
- On Linux, set `OBSIDIAN_CLI` to the CLI's path, which both this script and vault-writing's checker read. Without it, the export enables the snippet through `appearance.json`, and the checker renders diagrams with `mermaid-cli`.

If Obsidian's window is hidden, the active leaf has no rendered reading view. Render into a detached element instead:

1. Walk the prototype chain of `app.workspace.activeLeaf.view.previewMode` to find the constructor with a static `render` method.
2. Put the detached element inside a `.markdown-preview-view.markdown-rendered.vault-report` wrapper and call `render(app, markdown, el, path, view)`.
3. Check the computed styles on `.vr-page`.

## Why it works the way it does

- Obsidian strips `<style>` and `<foreignObject>` inside SVG, so Mermaid renders with SVG text labels and every computed style is inlined.
- A blank line ends an HTML block and indented lines after it read as code, so notes go out with no blank lines and no indentation; `<pre>` keeps its newlines as entities.
- Theme and snippet rules on `h1`, `code`, `table`, `td` and `li` outrank plain utilities, so preflight and utilities are `!important` under `.vault-report .vr-page`, and a reset block covers what Obsidian styles more specifically.
- A pane is narrower than the window, so viewport breakpoints become container queries; Obsidian's root font size is its text size, so `rem` becomes `px`.
