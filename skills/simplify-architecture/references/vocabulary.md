# Vocabulary

Use these terms exactly in the map, the report and the grilling. A term used loosely makes two candidates look different when they're the same move.

## Modules

**Module**: anything with an interface and an implementation, at any scale: a function, a class, a package, or a slice across tiers. _Avoid_: unit, service, wrapper, layer.

**Interface**: everything a caller must know to use the module correctly: types, but also invariants, call order, error modes, required configuration, and performance. _Avoid_: API, signature.

**Implementation**: the code inside a module.

**Depth**: how much behaviour a caller or test can use per thing it has to learn about the interface. A module is **deep** when a lot of behaviour sits behind a small interface, and **shallow** when the interface is nearly as large as the implementation.

**Seam**: a place where behaviour can change without editing that place; where a module's interface lives. Where to put a seam is its own decision, separate from what goes behind it. _Avoid_: boundary.

**Adapter**: a concrete thing that satisfies an interface at a seam. The word names a role, not a size.

**Locality**: what maintainers get from depth. Changes, bugs and tests concentrate in one module. Fix once, fixed everywhere.

**Reuse**: what callers get from depth. One implementation serves N call sites and M tests.

## C4 levels

**System**: the whole software system being reviewed. People and external systems sit around it.

**Container**: a thing that runs or deploys separately: a web app, a server process, a worker, a CLI, a database, a queue. It need not be a Docker container.

**Component**: a module one level inside a container, named for a domain concept, with one interface. The map asks every component to be deep.

**Code**: classes and functions inside a component. The map stops above this level.

## Domain-driven design, strategic parts only

**Context**: a region of the system where each glossary term has one meaning. Most repos have one. A context covers one or more containers or a group of components, and never splits a component. _Avoid_: boundary, domain (when you mean the region).

**Context map**: the direction of dependency between contexts and between components. Dependencies point one way, with no cycles.

**Anti-corruption adapter**: the one adapter that translates an external system's model into the glossary's terms. Each external system gets exactly one.

**Aggregate**: data that changes together in one transaction, with its invariants enforced by one module. A transaction never spans two components.

**Core and edge**: inside a component, the core takes data and returns decisions, and adapters at the edge do the I/O.

Leave out the tactical patterns (a repository, factory or domain event class per entity) unless something varies across them.

## How the levels line up

| C4 level | Module terms | DDD terms |
| --- | --- | --- |
| System | the whole thing | one or more contexts |
| Container | a deployable holding modules | inside one context |
| Component | a deep module with one interface | owns glossary terms, holds whole aggregates |
| Component dependency | a call across a seam | an edge in the context map |
| External system | reached through an adapter | behind an anti-corruption adapter |

## Principles

- **Depth belongs to the interface.** A deep module can be built from small parts with their own internal seams for its own tests. Those parts stay out of its interface.
- **The deletion test.** Imagine deleting the module. If complexity vanishes, it was a pass-through. If complexity reappears across its callers, it was earning its place.
- **The interface is the test surface.** Callers and tests cross the same seam. A test that has to reach past the interface means the module has the wrong shape.
- **One adapter means a hypothetical seam; two adapters mean a real one.** Production plus an in-memory test adapter counts as two.
- **Two copies earn a comparison.** When two copies hold the same invariant for the same callers, put them behind one module. When they differ on purpose, keep both and say why.
- **Accept dependencies, don't create them.** Pass the gateway in instead of constructing it inside.
- **Return results, don't cause side effects.** `calculateDiscount(cart): Discount` tests more easily than `applyDiscount(cart): void`.

## Dependency categories

Classify a candidate's dependencies. The category decides how the simplified module is tested at its seam.

1. **In-process:** pure computation or in-memory state. Merge the modules and test through the new interface. No adapter.
2. **Local stand-in:** a dependency with a local test double, such as PGlite for Postgres or an in-memory filesystem. Test with the stand-in. The seam stays internal.
3. **Remote, owned:** your own process across a network. Define a port at the seam, with a network adapter for production and an in-memory adapter for tests. Before doing this, check whether the remote process should collapse into this one.
4. **External:** a third party you don't control. Inject it through its anti-corruption adapter, and test with a fake adapter.

## Tests: every test earns its place

- A test stays only if it proves a guarantee nothing else proves: a behavior users see, an invariant, a concurrency or ordering rule, an authorization rule, or a migration. Name that guarantee or delete the test.
- Delete tests that duplicate another test's guarantee, test past the interface, or cover deleted behavior. Once tests exist at the simplified module's interface, delete the old tests on the shallow modules it absorbed.
- The repo's verification rules beat the dependency categories above. If it requires a real database for SQL, the stand-in doesn't replace it.
- Tests assert on outcomes seen through the interface, not on internal state.
- A test that must change when the implementation changes is testing past the interface.

## Words to keep out

"Service", "API", "boundary", "layer" and "wrapper" each blur two of the terms above. "Component" and "container" mean only their C4 levels. In the report, write "locality: bugs concentrate in the Billing component", not "easier to maintain".
