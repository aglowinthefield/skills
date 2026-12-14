# The report

The report is one HTML file exported to the vault with the vault-report skill. Read `~/.agents/skills/vault-report/SKILL.md` and `~/.agents/skills/vault-writing/SKILL.md` before writing it.

- Save the source at `~/.cache/vault-writing/sources/<project>__Architecture review YYYY-MM-DD.html`.
- Export it to `<project>/Architecture review YYYY-MM-DD/` with `--name "Architecture review"`.
- Run `check-note.mjs` on the HTML before export and on the notes after.

## Layout

The diagrams carry the report. If a diagram needs a paragraph to be understood, redraw it.

1. **Lead:** one sentence naming the top recommendation and what it removes.
2. **Concept count:** a small table of the counts from step 1 of the skill, now and after the `Strong` candidates: containers, components, external systems, dependencies, config options, flags, and single-implementation abstractions.
3. **Current and target containers:** two Mermaid diagrams side by side. Mark what goes away with `classDef bad` on the current side and what stays with `classDef good` on the target side.
4. **Candidates:** one `<section data-note="<title>" data-props='{"strength":"Strong"}'>` per candidate, ordered by strength.
5. **Top recommendation:** one card with the candidate's name, one sentence on why, and a link to its card (`href="#id"`).
6. **Checked, clean:** a `<details>` list of the conformance checks that passed, and how the concept count was taken.

## Candidate card

- **Title:** names the move, such as "Collapse the notifier worker into the API".
- **Badges:** strength (`Strong` emerald, `Worth exploring` amber, `Speculative` slate), the move (delete, collapse, deduplicate, deepen, re-seam), the dependency category, and effort (S, M, L).
- **C4 element and checks:** which container or component changes, and the failed check ids (`M3`, `M6`).
- **Files:** a monospaced list.
- **Before and after:** two diagrams side by side.
- **Problem:** one sentence.
- **Solution:** one sentence.
- **Wins:** bullets of 6 words or fewer, in vocabulary terms: "locality: pricing bugs land in one module", "removes 3 modules and 1 queue".
- **Speed:** hops, round trips or processes before and after, marked `MEASURED` or `INFERRED`.
- **ADR callout,** when it applies: one line in an amber box, "Reopens ADR-0007 because…".

## Diagram patterns

Vary the pattern to fit the candidate.

- **Mermaid graph:** dependencies and call flow. Colour leaking edges red with `linkStyle`, and the deep module with `classDef good`. A `sequenceDiagram` fits "6 round trips before, 1 after".
- **Cross-section:** stacked bands (`h-10 border-l-4`) for the layers a call passes through. Before: 6 thin bands. After: 1 thick band named for its job.
- **Interface and implementation bars:** two rectangles per module. A shallow module has bars of near-equal height; a deep one has a short interface bar over a tall implementation bar.
- **Collapse:** before, a tree of modules as nested boxes. After, one box with the absorbed modules faded inside it.

Hand-built diagrams use `<div>`s or inline SVG and need `data-visual` on the wrapper so the checker counts them.

## Constraints from the exporter

- Use stock Tailwind classes in light mode: white cards on `bg-stone-50`, slate text. The exporter maps colours onto the vault theme.
- Colour by meaning only: red for problems, emerald for what stays or deepens, amber for caution.
- Use Tailwind hex values in `classDef`: `#ef4444`, `#10b981`, `#f59e0b`.
- A pane is about 1,100 px wide, so each side of a before-and-after pair gets about 520 px. Prefer `TB` diagrams there.
- Obsidian runs no scripts, so the report must work with no JavaScript beyond Mermaid, which the exporter renders ahead of time.

## Tone

Write plain, short sentences that use the vocabulary terms:

- "The Order intake module is shallow: its interface nearly matches its implementation."
- "Pricing leaks across the seam."
- "Deepen: one interface, one place to test."
- "Two adapters justify the seam: HTTP in production, in memory in tests."

If a sentence could be a bullet, make it one. If a bullet could be cut, cut it.
