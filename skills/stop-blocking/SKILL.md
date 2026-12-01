---
name: stop-blocking
description: Find code that can freeze a whole process, event loop, UI thread or async runtime for a time nothing bounds. Covers synchronous child processes and I/O on a server's event loop, hooks and git run inline, parsing, hashing, compression or regexes on input of any size, locks and database transactions held across slow work, blocking calls inside async runtimes, and main-thread work in desktop and mobile apps. Measures each candidate and writes a ranked report with a fix per finding. Use when asked to "find blocking code", "why does the server/app freeze", "stop blocking", "/stop-blocking", or when reviewing a change that adds work to a request path, timer or UI thread. Not for slow code that already runs off the shared thread, throughput profiling, or test timing (use test-audit).
---

# Stop blocking

One class of bug, hunted on purpose: **work on a shared thread whose duration something else decides.** While it runs, every other request, frame, timer, heartbeat and progress update waits. Nothing fails, so nobody notices until a slow hook or a big input freezes everything.

A finding has four parts. Without all four it isn't a finding:

1. **Thread.** What freezes: the Node event loop, the browser main thread, a desktop app's main thread, an async runtime's worker, a database write lock.
2. **Call.** The call that holds it (path:line).
3. **Unbounded by.** What decides how long it takes: input size, the network, another process, a hook the user wrote, another lock holder. A small call of fixed size (reading a 2 KB config) is not a finding.
4. **Reached from.** The long-lived path that runs it while others wait: a request handler, timer, render, IPC command or message handler (path:line). Code that only runs at startup, in a one-shot CLI, in a script or in a test is not a finding.

## Modes

- **Audit:** "stop-blocking audit" or "why does X freeze". Runs every signal over the whole repo and writes a report. It changes no code.
- **Diff:** reviewing a branch or PR, or before landing code that runs on a server, a UI thread or an async runtime. Runs the signals over the changed lines only, and reports findings in the review.

## 0. Map the threads

Before searching, write down in a few lines:

- the long-lived processes (server, daemon, desktop app, service worker, queue worker) and their runtimes
- what shares a thread: one Node process serving HTTP, SSE and timers; a Tauri app's main thread; one tokio runtime
- measurement that already exists: an event-loop delay metric, a histogram of blocking calls by call site, long-task logging, a tracing span on locks. Use it in step 2.

## 1. Find candidates

Read [references/signals.md](references/signals.md) and run the signals for each runtime the map found. When subagents are allowed, run one read-only explorer per runtime. For every hit:

- Trace it to an entry point from the map. Drop hits that only startup, CLIs, scripts, tests, or a thread built for blocking work can reach.
- Name what bounds it. A hit with a timeout still counts if the timeout is longer than a user would wait for the whole app (a 120 s push on the event loop is a 120 s freeze).
- Skip what an open issue or card already covers, and say so in one line.

## 2. Measure

No finding goes in the report from code reading alone when a measurement is possible:

1. **Reproduce.** Make the unbounded factor large (a hook that sleeps 5 s, a 50 MB input, a fake server that never answers). Meanwhile, time something cheap on the same thread: a status request, a frame, a timer. The cheap thing's delay is the finding's number, `MEASURED`.
2. **Read existing metrics.** Event-loop delay p99, blocking time by call site, long tasks. `MEASURED`, with the source and window.
3. **Neither possible.** Label it `INFERRED` and state the reproduction that would prove it.

Measurements run against a local or forked copy, never a shared production process.

## 3. Rank

1. Who freezes: the whole app or every user, then one user's request, then a background job.
2. How long it can last: an outside system or a user's hook, then input size, then a short bound.
3. How often the path runs: every request or frame, then a timer, then a rare action.

Put effort (S/M/L) beside the rank, never in it.

## 4. Fix

Each finding names one fix, in this order of preference:

1. **The async form of the same call:** `execFile` for `execFileSync`, `fs.promises`, `tokio::fs`, an `async` Tauri command. This usually needs the least code.
2. **Shrink the critical section:** commit the transaction or drop the lock before the slow work, and recheck after.
3. **Move it off the thread** only when no async form exists: a worker thread, `spawn_blocking`, a background queue.
4. **Bound it where it really breaks**, as a last resort: a timeout or size cap at the real limit, with a message that names which limit hit. Never guess a cap that throws away finished work.

Each fix carries a regression test that holds the slow call on a gate the test controls (a hook waiting on a file, a fake server that answers when told), checks that the cheap request answers meanwhile, then releases the gate. It waits on events, never on a duration (test-audit T2).

## 5. Report

- **Audit:** one vault report following the vault-writing skill. It opens with the ranked findings in one picture, then one card per finding: thread, call, unbounded by, reached from, the measurement, the fix and effort. Draft one issue (or tracker card) per finding, ready to file, with the reproduction as its acceptance check. Then a collapsed **checked, clean** list of signals with no hit. Set `status: needs-review`, give the user the path, and wait.
- **Diff:** one review comment per finding on the line that adds it, with the four parts and the fix.

## Don'ts

- Don't change code, file issues or open PRs during an audit. The report is the output.
- Don't flag slow code that already runs off the shared thread. Slow isn't blocking.
- Don't fix a freeze with a shorter timeout alone. The thread still stops for the whole timeout.
- Don't widen the class. Throughput, N+1 queries and memory belong to other audits.
