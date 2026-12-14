---
name: simplify-architecture
description: >-
  Assume a codebase is far too complicated for its goals, map it to a C4 model with domain-driven contexts, and rank what to delete, collapse, deduplicate, or deepen.
  Run it as "/simplify-architecture", or when asked for an architecture review or a C4 map of a repo.
disable-model-invocation: true
---

# Simplify architecture

Assume the codebase is far more complicated than its goals need. Every container, module, seam, dependency and option must earn its place, and the burden of proof sits with the code.

The run finds the smallest architecture that meets the goals, maps it to a C4 model, and proposes the moves that get there. It changes no application code.

## Priorities

When candidates or designs conflict, decide in this order:

1. **One concept, one module.** Compare two copies of a rule on invariant, callers and change history, and merge them only when those match. The merged module must pass the deletion test too. A seam still needs two adapters.
2. **Maintainability.** Changes, bugs and tests concentrate in one module. Fewer concepts beat fewer lines.
3. **Speed.** Fewer processes, network hops, round trips and serialization steps on the hot path. Estimate cost per request at 10 times today's load.
4. **Agent mapping.** An agent finds the component that owns a task in `ARCHITECTURE.md` with one lookup. It then reads only that component's interface and tests.

Read [references/vocabulary.md](references/vocabulary.md) before the scan, and use its terms exactly.

## 1. Set the goals and the budget

Write these down before you read the directory tree, so the current shape doesn't anchor them:

- **Goals:** what the system does and for whom, in 3 to 5 lines. Ask the user if they're unclear. Anything that serves no goal is a deletion candidate.
- **Minimum architecture:** the fewest containers and components that would meet the goals if you wrote the system today.
- **Concept count:** containers, components, external systems, runtime dependencies, config options, feature flags, and abstractions with one implementation.

Then read `GLOSSARY.md` or `GLOSSARY-MAP.md`, `ARCHITECTURE.md`, and `docs/adr/` if they exist. Reopen an ADR only when the friction is real.

## 2. Scope

Simplifying a module pays off when it keeps changing, so weight recent change. If the user named a direction, take it. Otherwise, find the hot spots:

```bash
git log --since=6.months --name-only --format= | sort | uniq -c | sort -rn | head -40
```

Map the whole system at the context and container levels even when scoped. Scope narrows only the component level.

## 3. Map the current system

Build the current C4 model and path table from [references/map.md](references/map.md), then run its conformance checks. Each failed check is a candidate.

When subagents are allowed, run one read-only explorer per container with a fresh context. Brief each with the goals, the vocabulary and the checks. Each returns components, paths, interfaces, dependencies, failed checks and friction notes.

## 4. Find candidates

Hunt in this order, because removing beats rearranging:

1. **Delete:** modules, containers, dependencies, options and flags that no goal needs. Apply the deletion test.
2. **Collapse:** a service, queue or worker called by one other container, deployed with it and sharing its database. A function call in place of a network hop removes latency, a failure mode, and a deploy.
3. **Deduplicate:** the same rule, mapping, validation or query in several places. Put it behind one deep module named with a glossary term.
4. **Deepen:** clusters of shallow modules, where one concept spans many small files. Merge them behind a small interface.
5. **Re-seam:** domain logic mixed with I/O, or one external system called from several components. Move I/O to adapters at the edge, one per external system.

Also note friction the list misses, such as functions extracted for testing while the bugs live in how they're called.

Before calling anything unused, or proposing a delete or collapse, pass the gate:

- **Consumers:** search beyond app imports: re-exports, dynamic imports, root scripts, CI, scheduled jobs, infra config and its budgets, persisted data, and released clients. An unknown consumer makes the claim unknown, not clean.
- **Guarantees:** name what the thing protects (a trust zone or credential split, a failure or retry policy, a cadence) and show where that guarantee lands after the move. If it lands nowhere, the candidate is wrong.

For each candidate, record:

- the files and the C4 element it changes
- the change to the concept count
- the speed effect on the hot path, marked `MEASURED` when a quick benchmark is cheap, or `INFERRED` with how to check it
- the dependency category, and which tests it deletes, keeps or adds
- strength (`Strong`, `Worth exploring`, `Speculative`), with effort (S, M, L) beside it, never folded in

## 5. Report

Read `~/.agents/skills/vault-writing/SKILL.md` and write the report as it says: where it goes, its format, its diagrams, and the check before handing it over. Give the user the note path. The report holds, in order:

1. **Lead:** the top recommendation and what it removes.
2. **Concept count:** each count from step 1, now and after the `Strong` candidates.
3. **Current and target containers:** two diagrams side by side, with what goes away marked on the current side.
4. **One card per candidate,** ordered by strength: the move, strength and effort, the C4 element and failed check ids, files, a before-and-after diagram, the problem and the solution in one sentence each, wins in vocabulary terms, the speed effect, and any ADR it reopens.
5. **Coverage and unknowns:** collapsed. Mark each check passed, failed or inconclusive, with what was examined, list the checks not run, and say how the counts were taken.

Don't propose interfaces yet.

Ask the user: "Which of these do you want to explore?"

## 6. Grill the chosen candidate

Map the open decisions as a tree: constraints, dependencies, the shape of the deepened module, what sits behind its seam, which tests survive, and where it lands in the C4 map.

Work in rounds:

- Ask every question whose prerequisites are settled, numbered, each with your recommended answer.
- Word each question so "yes" accepts your recommendation, then wait for answers.
- Look up facts yourself, with a subagent for anything in the code. Only decisions go to the user.

Act on decisions as they settle:

- **A missing or stale `ARCHITECTURE.md`:** commit the current map from step 3.
- **A new or sharpened domain term:** update `GLOSSARY.md` right away.
- **A rejection a future run needs to know about:** offer an ADR if it passes the three tests in the map reference.
- **A wish to compare interfaces:** run 3 or more subagents in parallel, each with one constraint: 1 to 3 entry points, the common caller in one line, ports and adapters, or the fastest hot path. Compare on depth, locality, speed and seam placement, then recommend one or a hybrid.

Make these edits in a worktree and land them with the session. The grilling ends when no question is left and the user confirms. Building the change is a separate task.

## 7. File the rest

File each `Strong` or `Worth exploring` candidate the user didn't take as a tracker item awaiting approval, linked to its card. Then the run ends.

## Don'ts

- Don't change application code during the scan or the grilling.
- Don't add a seam with one adapter, a config option, or an extension point for later.
- Don't apply DDD's tactical patterns by default. Take the strategic parts listed in the vocabulary.
- Don't write `ARCHITECTURE.md` as a target. It describes the code as it is, and changes in the commit that moves the code.

Adapted from Matt Pocock's improve-codebase-architecture skill ([mattpocock/skills](https://github.com/mattpocock/skills), MIT).
