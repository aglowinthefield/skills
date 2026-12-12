---
name: test-audit
description: >-
  Apply the test rules when adding or changing tests, auditing a suite, or considering more CI machines.
  Find real-time waits, slow or flaky tests, tests tied to internals, and untested lifecycle states.
  Use for "audit tests", "why is the suite slow", "find flaky tests", or "/test-audit".
  Land fixes that preserve coverage and submit deletions for review.
---

# Test audit

Test behaviour callers can observe. Make the suite fast enough to run on each change before adding CI capacity.

## Rules

Findings cite these ids. This skill is the one home for test rules. [PHILOSOPHY.md](../../philosophy/PHILOSOPHY.md) covers design, including the state machines T7 tests.

- **T1 Outside in.** Test behaviour through the system's boundary: end to end, API, integration. Unit tests are for pure functions whose cases multiply, such as parsers, validators and calculations.
- **T2 No real time.** No test waits on a wall-clock duration.
  - Every delay, timeout, retry and poll runs on mocked time that the test advances instantly.
  - A browser test waits on the event itself (an element appears, a request finishes), never on a set time.
  - A timeout that only fires when the test is already failing is fine.
  - See [references/time.md](references/time.md) for each stack.
- **T3 One owner.** Each contract has one owning test, at the strongest boundary that can reach it. A second test at another layer needs a risk the first can't reach.
- **T4 No test-only hooks.** A test that needs an export, flag, wrapper or injection point no production caller uses moves to the real boundary instead. Time is the one exception: prefer the runtime's fake timers, and when the code under test runs in another process, allow one clock or delay setting for the whole process, never one per timer.
- **T5 Survives refactors.** A test still passes after internal functions are renamed, split or merged. When a refactor that keeps behaviour breaks a test, rewrite the test at the boundary. Never edit it to match the new internals.
- **T6 Slow means act.** A slow test is always worked on, in this order: make it fast (mocked time, shared setup), move it to a faster layer, merge it with a neighbour covering the same behaviour, and only then delete it. Deleting needs proof (see Retention).
- **T7 Lifecycles reach every state.** A named state machine's tests reach every state and test each of its written rules (what must never happen, what must eventually happen).
- **T8 Changes carry tests.** Every behaviour change carries a test. A bug's regression test fails on the code before the fix, for the reason the bug describes.
- **T9 Two tiers.** While an agent works, it runs the fast checks its change affects, such as the typecheck and the tests for the files it touched, in seconds. The full suite, browser tests included, runs before the change lands.

## Gate

Before adding or changing a test, answer all five:

1. What observable behaviour or contract does the test protect?
2. What believable regression makes it fail?
3. What do existing tests miss, and why (T3)?
4. Does the test need a test-only hook (T4)?
5. Does the test wait on wall-clock time (T2)?

Extend an existing table of cases or shared fixture rather than adding a near-copy of a test. Then check the junk patterns below.

## Junk patterns

Reject a new test that matches any pattern below. Investigate existing matches during an audit:

- it asserts nothing, compares a value with itself, or only copies values;
- its fixture copies the code: an inventory, manifest or export list;
- it searches source text, unless it guards a byte, key or path someone outside depends on;
- it tests a private helper or call shape that a boundary test already covers;
- it exists only to keep a test-only export alive, or it is the only caller of a production path;
- its expected value comes from the code under test;
- its mock implements the behaviour being asserted;
- its fixture supplies a side effect or ordering the production code should produce;
- it's a negative test that passes because an unrelated guard rejects the input;
- its name or fixture promises more than the test exercises;
- it pays expensive setup (a server process, a browser, a database) per test when one per file would do;
- it proves at a slow layer what a faster layer already proves, such as a UI test for a rule the API test covers.

## Audit

1. **Measure.**
   - Run the full suite with per-test timing and record its wall time.
   - List the fewest tests that together take half of it, with each one's share.
   - Read the CI history for flake suspects: a test that failed and then passed on the same commit, or failed on a branch whose next commit didn't touch it.
   - Rerun each suspect locally about 20 times and record its failure rate.
2. **Scan.** Read the tests and the code they drive, read-only.
   - Find every T2 violation: sleeps, loops polling until a wall-clock deadline, real timers or retry delays inside the code under test, raised per-test timeouts.
   - Find every junk pattern, and every T1, T3, T5 and T7 break.
   - A lifecycle still spread across flags and status strings is one finding that points at PHILOSOPHY's state machine principle. Rewriting it is separate work.
3. **Report.** Write one vault report following the vault-writing skill.
   - Each finding has the test at `file:line`, the rule it breaks, the failure it would catch, what else covers it, the risk, the fix, and the command that checks the fix.
   - Rank by the estimated seconds a finding costs per suite run, biggest first. A flake's cost includes the reruns it causes.
4. **Fix what keeps coverage.** One subsystem per commit, biggest cost first.
   - Safe fixes: real waits moved to mocked time or event waits, shared setup, assertion-free tests made to assert.
   - After each commit, run the full suite and record its wall time before and after in the report.
   - A test that fails on unchanged code may show a real bug. Reproduce it and fix the product code.
5. **Queue the rest.** File each delete, merge or move to another layer as an item in the project's task tracker, marked as awaiting approval and linked to its finding in the report. In a repo other people work in, keep them as proposals in the report unless its `AGENTS.md` says to file them. Set `status: needs-review`, give the user the report path and the item links, and end the run. Act on an item only after the user approves it.

## Retention

Keep a test if it is the only check on any of the following:

- A public API, protocol, configuration, or default.
- A migration, storage format, generated artifact, package, or release.
- Security, platform behaviour, architecture, or ordering users can observe.
- A believable regression.

Keep a source-text test if it is the cheapest check on a key, byte, or path an external caller needs. Apply T6's first three steps to tests you keep.

Any other deletion names the test that still covers its contract, or says why no contract remains.

## Don'ts

- Don't raise a timeout to fix a slow or flaky test. Find the wall-clock wait.
- Don't add CI machines or shards while T6 work is open.
- Don't add a test to raise a coverage number.
- Don't judge whether a change does what was asked. That's review.
