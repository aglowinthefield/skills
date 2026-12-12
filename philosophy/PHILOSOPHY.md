# Philosophy

How I build software: each principle is a rule, its reason, and examples of decisions it has made. Read it before a design decision, such as a new module, a seam between projects, a loop, a schema change, a test strategy or where something runs.

This page is the why. The how lives in skills and in the agent instructions file, and this page doesn't restate them. The examples describe real decisions without naming the projects or products behind them, so each rule applies whatever tools you have.

## Seams

**Projects run alone, and none reimplements another.** Each project works without any other one installed. When a neighbour is missing, the feature that needs it says so plainly and `doctor` names what to install. The project doesn't carry its own copy. Swapping or dropping a project then breaks nothing else, and no behaviour is maintained twice.
- A spec runner hands its tasks to a task board. Without one, it still writes and checks specs, and running a task says which board to install.
- The task board runs cards with or without specs from the spec runner.

**Projects meet through files, CLIs and JSON schemas.** No shared library and no runtime dependency crosses a seam. A plain file or command outlives any framework, and any agent can read it.
- The spec runner's only dependencies are Markdown and scripts.
- The spec runner creates board cards by calling the board's CLI with an idempotency key, not by importing its code.

**A contract has one home, a version and fixtures.** The other side keeps a vendored copy with a check that it still matches. A shape defined twice drifts.
- The task, task-state and verdict schemas live in the spec runner's repo, and the board vendors them with a check.

**Inside a project, use a vetted dependency for real work, and write only what no vetted package covers.** A respected, maintained package has already fixed bugs I haven't met yet, and I don't maintain its code. A ten-line helper doesn't earn a dependency.
- A task board uses an embedded database for storage and a mainstream UI library for its interface.
- A desktop sync client uses a mainstream SQL mapper and the platform's credential store library. It writes its sync-protocol client itself, because no package covers that protocol.

## People and agents

**People approve intent and risk, and evidence lands the rest.** A person decides what to build and which changes are too risky to land alone. Any other change lands without a person once its checks pass, a reviewer from another model family passes it against what was asked, and one revert undoes it. A person's attention is the scarcest resource, so it goes to intent and to changes that can't be undone.
- You approve the spec. The agent merges each change that passes, and you read what landed afterwards.
- Deleting data, rewriting published history and publishing wait for a person, unless the project grants standing approval.
- An audit files its findings as items awaiting approval and ends its run. You approve or drop them in one pass, and any agent can pick up an approved item.

**An automated loop stops when it stops making progress.** A retry repeats only while each attempt changes the outcome. When the same check fails twice for the same reason, or two fixes built on one premise both fail, the loop stops and hands over both attempts and the shared cause. A fixed retry count stops a loop that was about to succeed and lets a stuck one burn every attempt.
- Failing checks go back to the agent until a failure repeats with the same cause. Then a person gets both attempts.
- A merge-conflict repair that produces the same conflict again stops instead of trying a third time.

**Code does what code can, and a model only judges.** Use the smallest model that can make the call, have it return structured output, and let code act on it. Code is free, deterministic and testable.
- A small model only classifies a person's reply, and code puts the answer in place.
- An automated reviewer returns a JSON verdict, and the comments it posts come from templates.

**A correction made twice becomes a guard.** When a person or reviewer corrects the same mistake a second time, the fix is a hook, check, test or script that makes the mistake fail. It isn't another line of instructions. An agent can skip an instruction, but a guard runs every time.
- A harness hook blocks bare `sleep` commands after agents kept adding them.
- A hook checks change request text against the writing rules before it's posted.

**A fresh agent can read the repo.** `AGENTS.md` holds rules and commands, and `CONTEXT.md` holds the domain's terms. Write an ADR only once a decision has been reversed or argued over.
- A music app defines entity, release group, note and listen in `CONTEXT.md`.
- Every project has an `AGENTS.md`.

## Depth

**Deepen before you widen.** This applies at three levels. A shallow surface spreads knowledge thin, while a deep one keeps it in one place you can drill into.
- Product: open the card you already have to see an agent's attempt, review and cost. Don't add a new view for it.
- Code: few deep modules over many shallow ones. A module hides a lot behind a small interface.
- Tools: tweak the current system before adopting a new one for the same job.

## Verification

**Test behaviour from the outside.** Prefer end-to-end, boundary, integration and smoke tests that describe what the system does. Unit tests are for pure functions whose cases multiply: parsers, validators, calculations.

Holistic tests survive refactors and say what matters. A wall of unit tests burns CPU and pins the implementation in place.
- A web app tests its UI by driving a real browser, and its server through its HTTP API.
- The same app unit-tests its reviewer verdict parser, which has many malformed-input cases.

**Lifecycles are named state machines.** A lifecycle with more than two phases, or a phase that crosses an await, timer, retry or another owner, is an enum of states with one transition function, not flags and status strings. Its rules, what must never happen and what must eventually happen, are written apart from the code. A lifecycle with concurrent callers or retries has those rules model-checked before a fix is trusted. A two-phase flag with one owner stays a flag.
- A media player's wanted-state type owns every value of its state column, records each transition with a reason, and a test proves every state is reachable.
- A playback start decides why audio isn't heard yet from one pure rule, instead of from separate loading and buffering flags.

**Every behaviour change carries a test.**
- A bug's regression test fails on the code before the fix, for the reason the bug describes.

**Tests never wait on real time.** Every delay, timeout, retry and poll runs on mocked time the test advances instantly, and a browser test waits on the event itself. CI and agents run many workers at once, so a wall-clock wait turns into a flaky test, and a slow suite gets skipped.
- UI tests wait for the element or the request, with retrying assertions.
- A harness hook blocks bare `sleep` commands.
- The `test-audit` skill enforces these Verification rules on any repo.

**Tests run in two tiers.** While an agent works, it runs the fast checks its change affects, in seconds. Before the change lands, the full suite runs. The fast tier keeps the edit loop tight, and the full tier keeps outside-in tests the bar for done.
- After each edit, an agent runs the typecheck and the tests for the files it touched. The full suite, browser tests included, runs before the change lands.

**Tests are never the bottleneck.** When agents wait on the suite, merge or delete the slowest tests before adding machines.

**Tests and lint are not review.** Review checks the change against what was asked for.
- A reviewer returns a verdict for each acceptance criterion.
- Automated review reads the task and the diff as well as the test results.

## Failure and cost

**Core work fails loudly, and courtesies fail softly.** A failed run, merge or migration stops and says why. A failed comment, reaction or notification logs and lets the work go on. Nothing fails silently.
- Posting a progress comment or a reaction logs on failure and never blocks the run.

**Every automated loop has a visible cost and a backstop.** You can see the cost per unit of work: per task, per change, per run. Besides the progress rule, each run has a time or token ceiling set so high that only a runaway reaches it. Reaching it is a failure that says so.
- Every agent run records its token cost.
- A run that reaches its ceiling stops, records why, and hands the task to a person.

**Schema changes add, and destructive changes stand alone.** Additive changes run automatically. A drop, rewrite or backfill takes a backup, runs as its own named step, and has a check that proves it finished.
- New columns are added at startup.
- The `data-hygiene` skill finds backfills that never finished.

**Every unattended tool has `doctor`.** It says what is broken right now and how to fix it, and it's the first command an agent runs when something looks off. `doctor --json` gives the same answer in a shape code and agents can act on.
- A task board ships `<tool> doctor`.
- A spec runner's `status` command grows into `doctor`.

**Anything that runs while you aren't watching is observable.** That covers services and scheduled jobs alike. The minimum:
- Metrics on the project's real units of work, in a format a standard metrics scraper reads.
- Structured logs that a log store can query.
- Dashboards and alert rules kept as code in the repo and pushed by a script.
- Alerts only on things someone would act on. Each alert opens a task with the `doctor --json` output attached, so an agent can start on it before a person looks.

A job reports when it last succeeded, how long it took and whether it failed.

`doctor` answers "is it set up right now". Dashboards answer "how has it behaved". Neither depends on the other.
- A service serves `/metrics`, and a monitoring stack scrapes it into the service's own dashboard.
- A hosted app pushes its dashboards and alert rules with a script in its `ops/` folder.
- A cluster deploys its monitoring stack from the same infrastructure code as the app.

## Hosting and stack

**Self-host what only you use, and use managed hosting for what others use.** Personal tools run on a home server, local-first. Anything other people use, or that must stay up while the home server is down, runs managed.

Observability follows the same rule: self-hosted monitoring for personal tools, hosted monitoring for the rest. Something outside the home server checks that it's up.
- A task board and a local database mirror run on the home server.
- Two public web apps run on a managed host, with dashboards on a hosted monitoring service.

**Pick the stack per platform, one language per layer.** Use the platform's native language for native apps, a compiled language where speed or a single small binary matters, and one scripting language for web and tooling.
- Apple apps are Swift, services that need speed are Rust, and web apps and tooling are TypeScript.

**Ship through the repo's review path.** Where checks run on change requests (pull or merge requests), every change goes through one, because that is where checks and the review record meet. Where nothing runs automatically, run the checks locally, land on the main branch, and keep the review record in the commit. The mechanics are in the agent instructions file.

## Departures

A project may break a principle on purpose. It says so in a `## Departures` section of its `AGENTS.md`, naming the principle and the reason:

```markdown
## Departures

- Projects meet through files, CLIs and JSON schemas: the web app imports the API's generated client, because both ship in one deploy.
```

A departure that isn't written down is a bug, and a reviewer should flag it.

## Changing this page

A principle goes in only after it has decided something in at least two projects. Its examples describe those decisions without naming the projects. Each project's `AGENTS.md` names the principles it relies on and where it applies them, so the link runs from the project to this page. A principle no project has cited in a year gets reviewed, and either gains a new example or leaves.
