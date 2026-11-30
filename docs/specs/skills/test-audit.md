---
domain: skills
status: approved
issues: []
surfaces:
  - agent skill
  - vault report
---

## Goal

A test suite exists so a person or an agent can trust its answer quickly: green means the behaviour works, red means it broke, and nobody waits long for either.

Speed matters most. People and agents skip verification they don't want to wait for, and a suite that burns CPU makes CI expensive.

This skill holds any repo's tests to the Verification principles in PHILOSOPHY.md. It audits an existing suite and fixes what it finds. It also gates every test an agent writes, so the suite stays trustworthy and fast: tests of behaviour, deterministic, and cheap to run.

## Non-goals

- Review. Tests and lint aren't review; this skill doesn't judge whether a change does what was asked.
- Coverage targets. It never adds a test to raise a percentage.
- Adding CI machines or shards. It makes the suite cheaper before anything scales out.

## Acceptance criteria

- AC1: An audit of a repo writes one report to the vault. Every finding names the test at `file:line`, the principle it breaks, the evidence and the fix, ranked by the estimated seconds it costs per suite run, biggest first. A flaky test's cost includes the reruns it causes.
- AC2: The audit lists every test that waits on real time: a sleep, a loop polling until a wall-clock deadline, a real timer or retry delay inside the code under test, or a raised per-test timeout. On Topiary at `b4e8592` it reports at least the 91 sleeps and 36 deadline loops counted on 2026-11-30.
- AC3: After a real-time fix, the test waits on no wall-clock duration. Every delay, timeout and retry runs on mocked time the test advances instantly. A browser UI test waits only on the event itself (an element appears, a request finishes), never on a set time.
- AC4: The audit runs the suite with timing and reports the fewest tests that together take half the suite's wall time, with each one's share.
- AC5: The audit flags tests that pin implementation instead of behaviour: a unit test of code that isn't a pure function with many cases, a mock that implements what is asserted, a test that breaks under a refactor that keeps behaviour.
- AC6: For each named state machine, the audit flags every state no test reaches and every written rule (must never happen, must eventually happen) with no test. A lifecycle still spread across flags and status strings is one finding; rewriting it is out of scope.
- AC7: A test is deleted only when the report names the stronger test that still covers its contract, or says no contract remains and why.
- AC8: Fixes that keep coverage (mocked time, shared setup, assertion-free tests made to assert) land one subsystem per commit, biggest cost first, and the full suite passes after each commit with its wall time recorded. Deletes, merges and moves to another layer wait in the report for review.
- AC9: Before an agent adds or changes a test, it answers the gate: what behaviour the test protects, what regression makes it fail, which existing test doesn't already catch that, that it needs no test-only hook other than a clock, and that it waits on no real time. A test with any answer missing isn't written.
- AC10: The audit finds flaky tests from CI history: a test that failed and then passed on the same commit, or failed on a branch whose next commit didn't touch it. It reruns only those suspects locally, about 20 times each, and reports each one's failure rate.

## Setup note

A repo with a test suite that runs locally. AC2 uses Topiary at `b4e8592`. AC10 may need CI history (GitHub Actions) for the repo.

## Surfaces touched

- Agent skill
- Vault report
- PHILOSOPHY.md (the Verification principles it enforces)

## Cost and scale

One audit runs the suite at least once with timing, plus about 20 local reruns of each flake suspect. No paid services. Model cost scales with the number of test files read; a large repo is audited one subsystem at a time.

## Decided beyond the criteria

- Name: `test-audit`. ClearStack's skill of that name is removed; rules worth keeping from it are folded in here.
- Languages and runners: whatever the repo uses. The skill names how to mock time in the four stacks Tom's repos use (JavaScript and TypeScript, Rust, Swift, Python); for anything else the audit works it out from the repo.
