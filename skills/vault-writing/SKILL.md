---
name: vault-writing
description: >-
  Lead with diagrams for processes, architecture, boundaries, flows, and failures. Use when writing or rewriting notes in $DEV_VAULT or another Obsidian vault, when a write-up runs past a short reply, or when asked to make a note more visual.
---

# Vault writing

Open with the answer and one overview diagram. Use prose for reasons, evidence, and caveats the diagram cannot show.

## Where notes go

- Use `$DEV_VAULT`, or `~/Documents/somewhere.garden` if it is unset. Put Silk work in `Silk/<topic>/` and other work in `<project>/`.
- Name the file for its content, for example `CI scripts audit.md`. Use `/tmp` only for scratch data such as query output and logs.
- The filename is the title. Never start a note with an H1. Begin with frontmatter, then the lead or an `##`.
- Frontmatter must be valid YAML. Write lists as `- item` lines. A wikilink is the whole value of its own property (`superseded-by: "[[Note]]"`), never mixed into prose.
- Set `status: needs-review` and `date: YYYY-MM-DD`, and tell the user the path.
- A plan or spec waits for the user's approval before anyone builds it. Findings that need action don't wait on the note: file each as an item awaiting approval in the project's task tracker, linked to its section, and end the run.
- Before overwriting a note, check it for the user's annotations (`rg -n '%%|\{>>' <note>`). Keep any you find, or ask.
- Prose follows clear-voice.

## Pick the format

| Note | Format |
| --- | --- |
| Audit, investigation, architecture review, comparison, explainer, or anything the reader reviews and doesn't edit | **vault-report HTML** (default) |
| Plan, spec, checklist, Now page, or a note the user edits or annotates inline | native Markdown |
| Short note (under ~400 words), or an append to an existing native note | native Markdown |

Use `vault-report` for side-by-side cards, before-and-after columns, scorecards, or diagrams with adjacent legends. The exported notes are static HTML, which is harder to edit and does not support CriticMarkup comments. Without `data-note` sections, the exporter writes one note.

1. Before writing HTML, read `~/.agents/skills/vault-report/SKILL.md`.
2. Save the source at `~/.cache/vault-writing/sources/<folder, with / as _>__<note name>.html` so notes in different folders can share a name.
3. To update a note, edit the source and export again with `--force` after checking for annotations. Restore any frontmatter properties the exporter replaces.

Both formats render the same Mermaid. Obsidian 1.15 parses every current diagram type, including `architecture-beta`, `block-beta`, `xychart-beta`, `sankey-beta`, `packet-beta`, and `radar-beta`.

## The rule: picture first

1. The note opens with a lead of one or two sentences: the answer, the decision, or the blocker. **One overview diagram** comes right after it, so the whole system or finding fits on the first screen.
2. Every section that describes how something runs, connects, fails, waits, or changes state opens with a diagram. The prose under it explains only what the diagram can't show.
3. Keep sections without a diagram or image to 150 words of prose or fewer. Draw the subject, cut the prose, or move detail into a collapsed callout.
   - If the section needs to stay text-only, add `%% text-only: <reason> %%` in Markdown or `<!-- text-only: <reason> -->` in HTML under the heading.
   - For a diagram built from HTML elements, add `data-visual` to the wrapper so `scripts/check-note.mjs` counts it.
4. A table cell holds a value, a name, or a short phrase of 20 words or fewer. A longer cell is prose, so move it out.
5. Methodology, sample sizes, and raw evidence go in a collapsed callout (`> [!info]- How this was measured`) or in `<details>` in HTML. The reader opens them on purpose.

## Choose the picture

| You're showing | Draw |
| --- | --- |
| A pipeline, a request path, or steps in order | `flowchart LR` |
| Who calls whom, waits, and on what | `sequenceDiagram`, with the waits as notes or `rect` blocks |
| Architecture and boundaries (process, runner, network, trust, team) | `flowchart` with one `subgraph` per boundary, or `architecture-beta` for infrastructure |
| A flaw, a failure, or a risk | The same diagram as the working system, with the broken edge or node marked `bad` and a numbered marker the prose refers to |
| A lifecycle or retries | `stateDiagram-v2` |
| Where time goes, or critical paths | `gantt` (as a timeline of one run) or a bar chart |
| Numbers across groups, or before and after | `xychart-beta` bars, or a small table |
| Where effort or cost flows | `sankey-beta` |
| Options against two criteria | `quadrantChart` |
| A decision or a proposal sequence | `flowchart TB` from the current state to each step, with each node naming what it unblocks |

Recipes and the theme-safe colour classes are in [references/diagrams.md](references/diagrams.md). Read it before drawing.

## Draw well

- One idea per diagram, with no more than about 12 nodes. Split anything bigger into an overview and a zoom.
- Label nodes with the real names from the code (`verify:pr`, `ci-heavy`), not generic roles. Label edges with the verb and the number: `awaits, 59 s p50`.
- Put numbers on the picture. A diagram that says "slow" is worse than one that says `36 s wait`.
- A subgraph title names the boundary: `GitHub runner (4 vCPU)`, not `Backend`.
- Colour by meaning only: red is a problem, green is what works or stays, amber is caution, and a dashed outline is outside our control. Leave everything else neutral.
- Mark a flaw where it happens. Put a numbered marker (`①`) on the node or edge, and start the matching paragraph with the same marker.
- Prefer `LR` for pipelines and `TB` for hierarchies and plans. If the checker says a diagram is too wide, switch the direction or split it.

## Native Markdown extras

- Callouts take the place of bold-label paragraphs. Use `> [!warning]` for risks, `> [!question] Decision` for calls the user makes, `> [!success]` for what to keep, and `> [!info]-` (collapsed) for methodology.
- Link sibling notes with `[[Note]]`, and code with GitHub permalinks.
- Leave inline HTML out of native notes. If you want layout, switch to vault-report.

## Check before you hand it over

```bash
node ~/.agents/skills/vault-writing/scripts/check-note.mjs <note.md | report.html>
```

The checker exits `1` for sections over the prose budget, long table cells, diagrams that fail to render, or diagrams wider than 1,100 px. For `vault-report`, check the HTML before export and the resulting note after export to catch wide rendered diagrams.

The checker renders Markdown diagrams in Obsidian when the app and its CLI are available. Otherwise, it reports why and uses `mermaid-cli` through `npx`. To open the note, follow `vault-report`'s instructions for `obsidian-cli open`.

For before-and-after pairs of each kind of rewrite (pipeline, table, retry loop, trend, decision), see [references/example.md](references/example.md).
