---
name: stop-blocking
description: >-
  Find and measure calls that can stall shared execution. Rank findings and propose one fix per finding.
  Check synchronous I/O, child processes, inline hooks and git, input-sized parsing, hashing, compression and regexes, locks, transactions, and blocking work on async or UI threads.
  Use for "find blocking code", "why does the server/app freeze", "stop blocking", "/stop-blocking", or reviews that add work to a request path, timer, or UI thread.
  Do not use for slow work off the shared thread, throughput profiling, or test timing (use test-audit).
---

# Stop blocking

Find work that stalls a shared thread for as long as an input, lock, or outside system takes. Other requests, frames, and timers wait even if the call succeeds.

Require four parts for each finding:

1. **Thread.** Name what stalls: a Node event loop, a main thread, a runtime worker, or writes waiting on a database lock.
2. **Call.** Give the blocking operation and its `path:line`.
3. **Unbounded by.** Name what determines the duration: input size, network, another process, a user hook, or a lock holder. Exclude small fixed-size calls, such as reading a 2 KB config.
4. **Reached from.** Give the long-lived entry point and its `path:line`: a request handler, timer, render, IPC command, or message handler. Exclude startup-only code, one-shot CLIs, scripts, and tests.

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

1. **Reproduce.** Increase the blocking factor, for example with a hook that sleeps for 5 s, a 50 MB input, or a fake server that never answers. Time a cheap status request, frame, or timer on the same thread. Record that delay as `MEASURED`.
2. **Use existing metrics.** Use p99 event-loop delay, blocking time by call site, or long-task records. Mark the result `MEASURED` and include the source and time window.
3. **If neither is possible**, mark it `INFERRED` and state how to verify it.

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

For each fix, use a regression test that holds the slow call behind a gate it controls, such as a fake server that answers on command. Check that the cheap request answers while the call is held, then release the gate. Wait on events, not time (test-audit T2).

## 5. Report

For an audit, write one report using `vault-writing`:

1. Open with a diagram of the ranked findings.
2. Add one card per finding with the four parts, measurement, fix, and effort.
3. Draft one issue or tracker card per finding, with the reproduction as its acceptance check.
4. List signals with no findings in a collapsed **Checked, clean** section.
5. Set `status: needs-review`, give the user the path, and wait.

For a diff, write one review comment per finding on the line that introduces it. Include the four parts and the fix.

## Don'ts

- Don't change code, file issues or open PRs during an audit. The report is the output.
- Don't flag slow code that already runs off the shared thread. Slow isn't blocking.
- Don't fix a freeze with a shorter timeout alone. The thread still stops for the whole timeout.
- Don't widen the class. Throughput, N+1 queries and memory belong to other audits.
