---
name: session-retro
description: >-
  Close-read Pi session transcripts and propose workflow fixes. Finds failed tool calls and their common causes, the same command or script written again and again, and asks to the operator that the agent could have settled itself.
  Use for "review this session", "retro on session X", "why did that session go badly", "what do my agents keep getting wrong", "/session-retro", or an audit of the last N sessions in a repo. Also use when the retro-loop timer starts you, or when the operator answers one of its proposals.
---

# Session retro

Find where the workflow cost agents turns, and propose the smallest change that stops it recurring. Each fix goes in an instruction, a guard, a tool, or a script, at the narrowest layer that covers it.

For the unattended weekly run, or an answer to one of its proposals, follow [references/weekly.md](references/weekly.md) instead of the steps below.

## 1. Pick the sessions

`scripts/session-digest` reads Pi's `.jsonl` transcripts from `~/.pi/agent/sessions/<cwd>/`:

| Ask | Run |
| --- | --- |
| This session | `scripts/session-digest` |
| One session | `scripts/session-digest <path or id prefix>` |
| A repo's recent work | `scripts/session-digest --last 20`, run from the directory the sessions started in |
| Everything recent | `scripts/session-digest --last 10 ~/.pi/agent/sessions/*/` |
| Subagents | add `<session dir>/subagent-artifacts/` as a target |

One session shows slips. A pattern needs at least 10 sessions, so widen the set before you call anything a habit.

## 2. Digest

The digest ranks failed calls by error signature, repeated commands and inline scripts, and asks with the reply each got. It cites entries as `S3:L120`, meaning session 3, line 120 of its file. Send output over 300 lines to a scratch file, and raise `--top` when a section ends in `+N more`.

The digest only finds leads. Open each one before you count it: `scripts/session-digest <file> --show <line>` prints the entry and the results of its tool calls. The cause is often two calls earlier, so read the turns around it too.

## 3. Close read

### Failed calls

Count a failure only when it cost something: a retry, a detour, or a wrong conclusion. Drop probes that fail by design, like `grep` exit 1 with no output, `test -f`, or a `git diff --quiet` check.

For each pattern, find the cause. Prefer a fix that makes the failure impossible over one the agent must remember:

| Signal | Usual cause | Fix |
| --- | --- | --- |
| `ENOENT`, wrong file, exit 1 after `cd` | Relative path, wrong worktree, guessed path | Name the exact path in the skill or AGENTS.md that sends the agent there |
| Edit `oldText` not found | Stale read, or text changed by an earlier edit | Reread before editing; batch edits to one file in one call |
| `Validation failed`, unknown field, `--help` then retry | Agent guessed a tool's or CLI's arguments | Record the exact call in the skill that uses it |
| Guard message (fixed sleep, main checkout edit) | The rule reached the agent only as a block | Move the rule to where the agent reads it first, and make the guard name the command to use |
| Timeout, `killed after Ns`, exit 124 | Agent blocked its turn on a long wait | A wait command, `--watch`, or a background job |
| Exit 127, command not found | Missing tool, or wrong name for this machine | Install it, or name the right command for each machine in the skill |
| `SyntaxError`, broken quoting | Script embedded in a shell string or template literal | A script file, a heredoc with a quoted delimiter, or a committed script |

Skip outages and rate limits unless the agent kept retrying them.

### Repeated work

Pick the lowest step that removes the repetition:

1. **Independent calls one per turn:** batch them as parallel calls or one codemode script. No new file.
2. **The same file re-read:** usually a long session or compaction. A skill reread after compaction is fine. Ten reads of one file between edits means the agent lost track of it.
3. **The same call polled:** replace it with a command that blocks until the condition holds.
4. **A script that does a tool's job:** a Python `open().read().replace()` edit, `cat > file <<EOF`, or `sed -n` to read. Fix the reason the agent avoided the tool, such as an earlier edit failure. A new script is the wrong fix here.
5. **The same discovery every session:** `describeNamespace`, `--help`, a schema read. Write down the two or three calls the agent needs, with exact arguments, in the skill that uses them.
6. **The same hand-written script in 3 or more sessions:** commit it.

Before proposing a committed script, read [references/script-spec.md](references/script-spec.md). It says where the script lives, how agents find it, and what it prints.

### Asks

An ask is too cautious when the agent could have answered it. Before you count one, run the check the agent should have run:

1. Do AGENTS.md, a repo AGENTS.md, or a skill already grant this action?
2. Can it be undone cheaply: a revert, a branch delete, a closed PR?
3. Did the agent already name its pick ("I'd do X. Want me to?")?

If all three answers are yes, the agent should have acted and named the choice in its report. An `APPROVED AS-IS` reply confirms it.

The agent instructions decide what's granted. Under the usual grants, these never need an ask:

- commits, pushes to the agent's own branches, and opening or updating a change request
- merging in a repo the operator owns once checks and any reviewer verdict pass
- screenshots and other evidence, and rerunning a check
- creating and removing worktrees, and cleaning up the agent's own leftovers
- "should I continue?" on work the operator asked for

These do:

- spending money beyond a standing approval, or deleting work the agent didn't create
- releasing or publishing, unless a repo's AGENTS.md or a skill grants standing approval
- acting in someone else's repo without a grant
- a product or taste call with no stated preference
- credentials or a physical action
- a plan that waits for approval by rule

A `[[Needs you]]` for a check the agent could have run itself is also too cautious.

For each cautious pattern, quote the text that made the agent ask, such as an "ask before" line or a gate in a skill. Propose new wording or a standing grant. If a grant already existed, the agent missed it, so fix where the grant lives or how it reads instead of adding a second copy.

## 4. Report

Rank findings by turns lost times how often they recur. Each finding has:

- **Pattern:** one sentence.
- **Evidence:** count, number of sessions, and two citations with the session file.
- **Cost:** calls or turns lost, and operator round trips for asks.
- **Cause:** what the transcript shows, checked against the instruction or tool involved.
- **Fix:** the file to change and the exact text to add or replace.

For one session with a few findings, reply inline. Otherwise write the report where the agent instructions put reports.

Don't apply fixes during the retro, since they change instructions that every later session reads. File each fix for approval, then land the approved ones through each repo's own path.

## Don'ts

- Don't copy secrets from transcripts. Tool results hold tokens and keys, so redact them in quotes.
- Don't add a rule that an existing rule already states. Find why the existing one didn't reach the agent: it was too far from the moment, buried, or contradicted.
- Don't call a one-off slip a pattern. It needs a fix only if it cost several turns or will happen again.
- Don't treat batching boilerplate in codemode as repetition. Writing codemode fresh each time is how it works.
