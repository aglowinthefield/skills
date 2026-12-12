---
name: wrap-up
description: Before closing a session, sweep it for loose ends and ask which to finish, export, or drop.
disable-model-invocation: true
---

Before the session ends, find unresolved work and ask the user what to finish, export, or drop.

## 1. Sweep

Read the conversation from the first message. For each category below, check current state before listing or ruling out an item. Check `git status`, the branch against its remote, open change requests and their checks, and any background tasks or containers you started.

- **Unfinished work:** promises, offers, unanswered questions, and tasks or agents still running.
- **Unshipped work and cleanup:** uncommitted changes, unpushed commits, worktrees, branches, draft change requests, and temporary containers, servers, or files.
- **Pending decisions:** choices the user has not made.
- **Stale claims:** earlier statements that are wrong or out of date and that you have not corrected.
- **Knowledge to export:** facts, preferences, or conventions the next session needs. Name where each belongs: memory, the issue tracker, a repo doc, a change request description, or a handoff doc.

## 2. Report

Show one numbered list grouped under **Finish now**, **Export**, and **Safe to drop**. Give each item one line with its verified state and proposed action. For exports, name the destination.

Take no action yet.

If the sweep found nothing, say so plainly and name what you checked.

## 3. Act

Use a multi-select question to ask which items to act on. Do only the selected work. Selecting an item approves the action listed for it, including the commit, the push, and the post to the named destination. Land work the way the repo and the agent instructions say. Still ask before deleting work you didn't create or force-pushing.

State what you did, what remains open, and where each open item now lives.

## 4. Banner

The last thing you print is this tally, in a fenced code block so the columns hold. Nothing comes after it.

```
╭─ ✦ wrapped up ✦ ──────────────────────────╮
│  🐙 Issues    2   #468, #469                │
│  🧠 Memory    1   pr-body-hook-file-order   │
│  📄 Repo docs 0                             │
│  🔀 PRs       0                             │
├─────────────────────────────────────────────┤
│  ⏳ Still open 5 → Issues ×4, PR #2604 ×1   │
│  🗑  Dropped   5                             │
╰─────────────────────────────────────────────╯
   nothing left only in this chat. bye! 👋
```

- The export rows count only what this wrap-up actually wrote in step 3: issues filed, memory files saved, repo docs changed, PR descriptions or comments updated. Name the issue tracker the project uses. Always show those four rows, zeros included; add a row only for another destination that received something, such as a handoff doc.
- List the IDs, file names or PR numbers after each count. If they do not fit, show the first two and `+N more`.
- **Still open** counts the open items from your closing statement, grouped by where each now lives. **Dropped** counts the Safe to drop items.
- Count an emoji as two columns when padding, so the right border lines up.
- If an item still lives only in this conversation, replace the sign-off line with `⚠ N item(s) still only in this chat` and name them above the banner.
