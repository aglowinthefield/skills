---
name: wrap-up
description: Before closing a session, sweep it for loose ends, finish what is already approved, and ask only about real decisions.
disable-model-invocation: true
---

Leave nothing that lives only in this chat. Do what you already have permission to do, then ask about the rest once.

## 1. Sweep

Read the conversation from the first message. For each category below, check current state before listing or ruling out an item. Check `git status`, the branch against its remote, open change requests and their checks, and any background tasks or containers you started.

- **Unfinished work:** promises, offers, unanswered questions, and tasks or agents still running.
- **Unshipped work and cleanup:** uncommitted changes, unpushed commits, worktrees, branches, draft change requests, and temporary containers, servers, or files.
- **Pending decisions:** choices the user has not made.
- **Stale claims:** earlier statements that are wrong or out of date and that you have not corrected.
- **Knowledge to export:** facts, preferences, or conventions the next session needs and cannot find in the code, a change request, or an existing note.

## 2. Act

Running this skill approves the following for work this session created. Do it now, without listing it first or asking:

- Commit finished work. Land it when the user or the agent instructions already approve landing there, and otherwise ask. Work the user asked to hold, keep local, or leave in draft stays that way.
- Remove worktrees and branches once you've confirmed the latest commit is merged and the worktree holds no uncommitted, untracked, or ignored files worth keeping. Stop your servers, containers, and processes. Delete your scratch files.
- Correct stale change request descriptions, notes, and docs you wrote.
- Save knowledge to memory or the user's notes. File follow-ups in the issue tracker when the agent instructions allow it.

Ask first about anything else, including:

- production deploys, releases, spending beyond a standing approval, and messages to other people
- force-pushing any branch
- deleting unmerged work, the only copy of something, or anything this session didn't create
- new work the user hasn't asked for, and product choices

If you can't tell who owns something, leave it alone and say so. A clean worktree whose change request is still open stays until it merges.

Closing should take a minute or two. Say so before starting anything longer, and run it in the background. If a check fails or a small item grows, stop and report it instead of starting a new round of work.

## 3. Report and ask

Say what you did in a few lines. Correct an earlier claim only when the correction changes what the user would do or believe about the result. Don't list things that need nothing from them.

A decision belongs here only if this session's work can't close without it. Improvements you thought of, and problems that were there before the session, are follow-ups: file them under step 2 or leave them out.

If decisions remain, ask them all at once as a numbered list. Give each one line with its verified state and your pick. If a pick deploys, spends, or can't be undone, say so on its line. End by saying that "yes" accepts every pick.

Then stop. The session isn't wrapped up yet, so don't print the closing card.

When the user answers, do only what they chose. "1 first" approves item 1. Bring up the others once more when it's done.

If they skip an item, don't ask again. File it if step 2 lets you, drop it if they said to, and otherwise name it on the card.

If no decisions remain, go straight to the closing card.

## 4. Closing card

End with one small card in a fenced code block, printed once, after the last decision is settled and any background work has finished or has an owner and a place to check it. Nothing comes after it.

Design it fresh for this session. Choose the title, rows, symbols, and sign-off from what happened here, so the card would make no sense on another session. Don't reuse the layout of an earlier card.

If it has art, draw something from the work itself, not a mascot or a persona's stock face that could open every card.

A one-fix session might get two lines. A long one might group by project, or follow the work from start to finish.

Whatever the shape:

- Show what this session produced and where each open item now lives, with IDs, file names, or links the user can follow.
- Include only rows with something in them. No zero counts. Keep it to about 15 lines, and point to a note or issue for a longer list.
- Count only what you verified.
- If something still lives only in this chat, name it on the card. Never sign off as if everything is saved.
- Keep it under 72 columns. Leave the right side open unless you can make the border line up, counting an emoji as two columns.
