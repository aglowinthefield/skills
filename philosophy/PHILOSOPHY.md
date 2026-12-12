# Philosophy

How I design software: each principle is a rule, its reason, and examples of decisions it has made. Read it before a design decision, such as a new project or module, a seam between projects, an automated loop, a schema change, a lifecycle, a service, or where something runs.

This page covers design only. How agents work, land and review lives in the agent instructions file, and test rules live in the `test-audit` skill. The examples describe real decisions without naming the projects behind them.

## Seams

**Projects run alone, and none reimplements another.** Each project works without any other one installed. When a neighbour is missing, the feature that needs it says so plainly and `doctor` names what to install. The project doesn't carry its own copy. Swapping or dropping a project then breaks nothing else, and no behaviour is maintained twice.
- A spec runner hands its tasks to a task board. Without one, it still writes and checks specs, and running a task says which board to install.

**Projects meet through files, CLIs and JSON schemas.** No shared library and no runtime dependency crosses a seam. A plain file or command outlives any framework, and any agent can read it.
- The spec runner creates board cards by calling the board's CLI with an idempotency key, not by importing its code.

**A contract has one home, a version and fixtures.** The other side keeps a vendored copy with a check that it still matches. A shape defined twice drifts.
- The task, task-state and verdict schemas live in the spec runner's repo, and the board vendors them with a check.

**Inside a project, use a vetted dependency for real work, and write only what no vetted package covers.** A respected, maintained package has already fixed bugs I haven't met yet, and I don't maintain its code. A ten-line helper doesn't earn a dependency.
- A desktop sync client uses a mainstream SQL mapper and the platform's credential store library. It writes its sync-protocol client itself, because no package covers that protocol.

## Code

**Deepen before you widen.** A shallow surface spreads knowledge thin, while a deep one keeps it in one place you can drill into.
- Product: open the card you already have to see an agent's attempt, review and cost. Don't add a new view for it.
- Code: few deep modules over many shallow ones. A module hides a lot behind a small interface.

**Lifecycles are named state machines.** A lifecycle with more than two phases, or a phase that crosses an await, timer, retry or another owner, is an enum of states with one transition function, not flags and status strings. Its rules, what must never happen and what must eventually happen, are written apart from the code. A lifecycle with concurrent callers or retries has those rules model-checked before a fix is trusted. A two-phase flag with one owner stays a flag.
- A media player's wanted-state type owns every value of its state column, records each transition with a reason, and a test proves every state is reachable.
- A playback start decides why audio isn't heard yet from one pure rule, instead of from separate loading and buffering flags.

**Code does what code can, and a model only judges.** Use the smallest model that can make the call, have it return structured output, and let code act on it. Code is free, deterministic and testable.
- An automated reviewer returns a JSON verdict, and the comments it posts come from templates.

**A fresh agent can read the repo.** `AGENTS.md` holds rules and commands, and `CONTEXT.md` holds the domain's terms. Write an ADR only once a decision has been reversed or argued over.
- A music app defines entity, release group, note and listen in `CONTEXT.md`.

## Failure and cost

**Core work fails loudly, and courtesies fail softly.** A failed run, merge or migration stops and says why. A failed comment, reaction or notification logs and lets the work go on. Nothing fails silently.
- Posting a progress comment or a reaction logs on failure and never blocks the run.

**An automated loop stops when it stops making progress, and shows what it cost.** A retry repeats only while each attempt changes the outcome. When the same check fails twice for the same reason, or two fixes built on one premise both fail, the loop stops and hands over both attempts and the shared cause. Each run also records its cost per unit of work and has a time or token ceiling set so high that only a runaway reaches it.
- Failing checks go back to the agent until a failure repeats with the same cause. Then a person gets both attempts.
- Every agent run records its token cost.

**Schema changes add, and destructive changes stand alone.** Additive changes run automatically. A drop, rewrite or backfill takes a backup, runs as its own named step, and has a check that proves it finished.
- New columns are added at startup.

**Every unattended tool has `doctor`.** It says what is broken right now and how to fix it, and it's the first command an agent runs when something looks off. `doctor --json` gives the same answer in a shape code and agents can act on.

**Anything that runs while you aren't watching is observable.** That covers services and scheduled jobs alike. The minimum:
- Metrics on the project's real units of work, in a format a standard metrics scraper reads.
- Structured logs that a log store can query.
- Dashboards and alert rules kept as code in the repo and pushed by a script.
- Alerts only on things someone would act on. Each alert opens a task with the `doctor --json` output attached.

A job reports when it last succeeded, how long it took and whether it failed. `doctor` answers "is it set up right now", and dashboards answer "how has it behaved".

## Hosting and stack

**Self-host what only you use, and use managed hosting for what others use.** Personal tools run on a home server, local-first. Anything other people use, or that must stay up while the home server is down, runs managed. Monitoring follows the same split, and something outside the home server checks that it's up.

**Pick the stack per platform, one language per layer.** Use the platform's native language for native apps, a compiled language where speed or a single small binary matters, and one scripting language for web and tooling.
- Apple apps are Swift, services that need speed are Rust, and web apps and tooling are TypeScript.

## Departures

A project may break a principle on purpose. It says so in a `## Departures` section of its `AGENTS.md`, naming the principle and the reason:

```markdown
## Departures

- Projects meet through files, CLIs and JSON schemas: the web app imports the API's generated client, because both ship in one deploy.
```

A departure that isn't written down is a bug, and a reviewer should flag it.

## Changing this page

A principle goes in only after it has decided something in at least two projects. A rule about how agents work goes in the agent instructions file instead, and a test rule goes in `test-audit`.
