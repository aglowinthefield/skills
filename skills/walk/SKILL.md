---
name: walk
description: >-
  Work through a list of actions or decisions one item per turn. Use when a reply has several items that need action, the user says "walk these", or they ask what an earlier walk deferred or missed.
---

Record the action items in a ledger and take one per turn. Record an outcome for each: done, forked, deferred, or dropped.

## When to walk

- For four or more action items, start the walk without asking.
- For two or three action items, list them and ask "Walk these?"
- If the user says `just list`, skip the walk for that reply.

List findings without starting a walk if they need no decision or action.

## Files

All state lives under `~/.agents/walk/` (create on first use), shared across harnesses:

- `backlog.md`: open deferred items, one `##` entry each, holding the date, source (session/repo), the item, and enough context to pick it up cold. Remove an entry when a later walk resolves it.
- `ledgers/<YYYY-MM-DD>-<slug>.md`: one file per walk, written at step 1 and updated after every outcome. The live ledger is the source of truth for position, so a long detour or a context compaction never loses the walk.
- `preferences.md`: the user's **escalation mode** (see Fork), plus any other standing walk preferences they state.

## Steps

### 1. Open the ledger

Read `backlog.md`. If it has open entries, say how many and ask: walk them first, after this ledger, or skip.

Show the ledger once as a numbered list with one line per item and its recommended outcome. Order items by dependency first, then impact. Write the ledger file, and let the user reorder, merge, split, or remove items before the walk starts.

**Done when:** the ledger file exists and the user has accepted the order.

### 2. Walk each item

One item per turn. Each turn shows:

1. The ledger strip: `✅1 Name · ✅2 Name · **3 Name** ← current · 4 Name`, so position is always visible.
2. `**Item N of M: <question or action>**`, then two or three lines of context: what it is and what rides on it.
3. Lettered options, recommended first and marked **(recommended)**. Always include the four outcomes where they fit: do now, fork, defer, drop. Free-text answers are always welcome.

Use the harness's structured-choice tool (`clarify`, `AskUserQuestion`) when it works; fall back to lettered options in chat when it fails or is absent.

Open the next turn with one line naming the outcome, such as "Recorded for item 3: deferred." Update the ledger and move to the next item. Preserve combined or qualified answers as given.

The user may answer several items at once, on the ledger or on any turn: `3a 4 defer 5 drop`, or `rest as recommended`. Record each answer, run any do-now items in ledger order, and continue at the first unanswered item. If none are left, close out.

Outcomes:

- **Do now:** handle it inline, then return to the ledger at the next item. Re-show the strip on return.
- **Fork:** hand off the item and continue the walk.
  - For a lookup or other self-contained task, use a background subagent. Add its result to the ledger when it returns.
  - For work that ships code or outlasts the session, use the escalation mode in `preferences.md`. If none is set, ask where to send larger work (an issue tracker, task board, or `TODO` file). Save the answer and reuse it without asking again.
- **Defer:** append an entry to `backlog.md` with pickup context.
- **Drop:** record the reason in the ledger.

**Done when:** every ledger item has an outcome.

### 3. Close out

Reply with the final ledger: each item, its outcome, and a link or path wherever one exists (subagent result, card, issue, PR, backlog entry). Mark the ledger file closed.

## Recall

When the user asks what got deferred, dropped, or forgotten ("what did we forget from the CI walk?"), search `backlog.md` and `ledgers/`, answer with the matching items and their outcomes, and offer to walk any of them as a new ledger.
