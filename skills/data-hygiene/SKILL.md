---
name: data-hygiene
description: >-
  Find rows and write paths that break a rule the code assumes. Measure the gap on real data and file one item per finding, awaiting approval.
  Use for a data hygiene audit, after a fix that needed a backfill, or to find similar bugs ("where else does this happen", "sweep for siblings").
  Check unfinished backfills, duplicated rules, skipped normalization, collation mismatches, stale reader filters, and duplicate identities.
  Do not use for schema style, missing foreign keys, or index tuning.
---

# Data hygiene

Find where stored data breaks an assumed rule and readers compensate instead of failing. The gap can still produce wrong results or extra work.

Require four parts for each finding:

1. **Rule.** One sentence about stored data: "every tag carries `key = normalize(text)`".
2. **Enforced.** The write paths that keep it (path:line).
3. **Broken.** The rows or write paths that don't (a measured count, or a path shown to write a bad row).
4. **Coping.** The read-side code that covers for the gap (path:line). This is usually what the fix deletes.

Change no code or data. Write a report, file one item per finding marked as awaiting approval, and end. The user approves or drops the items in one pass.

## Modes

- **Audit:** "data hygiene audit". Runs every signal over the whole repo.
- **Sweep:** "sweep for siblings of <rule>", run after fixing a bug of this class. Runs only the signals the fixed bug matched, plus the rule's own other copies. The `build` skill calls this when its task fixed one.

## 0. Load private state

Keep audit data in the private vault, never in this skill's folder:

- `$DEV_VAULT/Data hygiene/ledger.md`: hits per signal across every repo, and runs since each signal's last hit.
- `$DEV_VAULT/Data hygiene/repos/<repo>.md`: data access, database locale and collation, ORM and schema file, table owners (Personas or teams), patterns known to be harmless here, and where reports go. Keep it under 40 lines. On a repo's first run, write it at the end.

`$DEV_VAULT` falls back to `~/Documents/somewhere.garden`. Never write repo names, counts or paths from a private repo into this skill's files.

## 1. Find candidates

Read the [audit signals](references/signals.md) for code patterns, implied rules, query templates, and false positives. Run one read-only explorer per signal, in parallel when subagents are allowed. Read the default branch with `git show origin/main:<path>` rather than a dirty checkout.

For each candidate, record:

- The rule, the writes that enforce it, and the code that compensates, each with `path:line`.
- One read-only counting query against the real schema, with its denominator.
- The effect on users or cost.

Skip anything the repo file or an open issue already covers, and say so in one line.

## 2. Measure

No candidate becomes an item without a measurement. One measurer runs every query against real data:

- **Production read access** (a read-only fork, replica or snapshot): counts are `MEASURED`, with the source id and date.
- **Staging only:** counts go in the report labelled `STAGING` and never into a filed item.
- **No access:** stop after step 1 and hand over the candidates with their queries.

Set a statement timeout on every read-only query. Return only counts, group counts, dates, or a few nonpersonal example values that show the problem. Prefer exact counts; for a sample, state its size.

Drop candidates with a count of zero unless a write path can still violate the rule. Mark that finding `latent`. Prove it with a rolled-back write or a database test, and record which you used.

## 3. Rank

1. Wrong results users see. Safety and privacy come first.
2. What the gap costs: paid API spend in dollars, extra queries or lookups the coping code runs, latency.
3. Rows affected.

Put effort (S/M/L) beside the rank, never in it. Row count alone is the weakest reason a finding matters.

## 4. Report and drafts

Write one vault report following the vault-writing skill, in the folder the repo file names. It opens with the ranked findings in one picture. Then:

- **Finding cards:** record the four parts, the `MEASURED` count and denominator, impact, effort, and guard level.
  - Prevent the violation with a constraint, type, or shared definition; catch it in CI with a database test; pair a backfill with a guard; or record a note. Never recommend a backfill alone.
- **Items:** one per finding, marked as awaiting approval.
  - File them in the project's task tracker: an issue tracker, a task board, or a `TODO` file if it has none. Mark them with whatever the tracker offers, such as a label, a column or a section.
  - In a repo other people work in, file them only if the repo file allows it. Otherwise keep them as drafts in the report.
  - Each item links to its card in the report. Include the count, the proposed invariant for the owning domain, and acceptance criteria. Use the counting query as the post-deploy check, with an expected count of zero.
  - If a backfill is needed, make it a separate task before any task that removes the code that compensates.
- **Latent** findings, then a collapsed **checked, clean** list with each zero count, then a collapsed **how this was measured**.

Set `status: needs-review`. Give the user the report path and the item links, and end the run. Act on an item only after the user approves it.

## 5. Update the ledger

For each signal: add a hit line (repo, date, rule, count, ref) or increment its runs-since-hit. A signal that reaches **3 runs without a hit** across all repos is proposed for removal in the report. A new shape that produced a measured finding and fits no signal gets proposed as a new signal, scrubbed of private detail before it goes into `references/signals.md`.

## Don'ts

- Don't change code, open change requests or write to any database. The report and the items awaiting approval are the output.
- Don't count a finding from code reading alone. "Probably affects many rows" is a query you haven't run yet.
- Don't widen the class. Missing indexes, naming, unused columns and foreign keys belong to other audits.
