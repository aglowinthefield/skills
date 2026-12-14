# The C4 map

The map is three levels of the C4 model (context, containers, components) plus a table that assigns every source path to one component. It is what an agent reads first to find where a task belongs.

## Draw it

- Use Mermaid `flowchart` with one `subgraph` per container or context. Mermaid's `C4Context` diagrams are experimental and lay out poorly.
- Name every node with its glossary term and its real name in the code: `Billing (src/billing)`.
- Label edges with the verb and the protocol: `calls, HTTP`, `reads, SQL`, `publishes, queue`. Add a rate when you know it.
- Draw external systems and people with a dashed outline.
- Keep each diagram to about 12 nodes. Draw one component diagram per container.

## ARCHITECTURE.md

Commit the current map at the repo root. It describes the code as it is, and every change that moves code updates it in the same commit.

```md
# Architecture

## Goals
{3 to 5 lines: what the system does and for whom.}

## Context
{Mermaid: the system, its people, its external systems.}

## Containers
{Mermaid: containers, their runtimes, and how they talk.}

## Components

| Component | Container | Paths | Owns | Interface | Depends on |
| --- | --- | --- | --- | --- | --- |
| Billing | api | `src/billing/**` | **Invoice**, **Payment** | `src/billing/index.ts` | Ordering, Stripe adapter |
```

Every source path matches exactly one row, and tests go with the component they test. "Owns" lists glossary terms, so an agent can go from a word in a task to a directory.

## Conformance checks

Run each check on the current map. Each failure is a candidate. The ids are stable, and the report cites them.

| Id | Check | A failure usually means |
| --- | --- | --- |
| M1 | Every source file belongs to exactly one component. | A `utils/`, `common/` or `helpers/` folder. Move each piece to the component that owns its concept, or delete it. |
| M2 | Code is grouped by concept, not by technical role. | `controllers/`, `models/`, `services/` folders spread one concept across many directories. |
| M3 | Each component has one interface: one entry file or package export. | Callers import its internals, so the seam leaks. |
| M4 | Component names are glossary terms and match their directory names. | A name like `managers` or `core` that no goal mentions. |
| M5 | Component dependencies form an acyclic graph that follows the context map. | A cycle: the two components are one, or a concept sits in the wrong one. |
| M6 | Each external system has exactly one adapter. | Several components call the same SDK. |
| M7 | A transaction stays inside one component. | An aggregate is split across components. |
| M8 | Core code does no I/O. | Domain rules that can be tested only with a database or a network. |
| M9 | Each container has a reason to run separately: a different runtime, scaling profile, deploy schedule, or trust zone. | A container that should collapse into its only caller. |
| M10 | A container holds about 9 components or fewer. | A missing context split, or shallow components to merge. |

## GLOSSARY.md

Create it when the first term is settled. It holds domain language only, with no implementation detail.

```md
# {Context name}

{One or two sentences: what this context is for.}

## Language

**Invoice**:
A request for payment for an **Order**, sent to its **Customer** after delivery.
_Avoid_: bill, payment request
```

- Pick one word per concept and list the others under `_Avoid_`.
- Define what a term is, in one or two sentences.
- Bold other glossary terms inside a definition.
- Leave out general programming concepts such as timeouts or error types.

A repo with several contexts has a `GLOSSARY-MAP.md` at the root. It links each context's `GLOSSARY.md` and lists the relationships, for example "Ordering → Billing: Billing reads `OrderPlaced` events".

## ADRs

ADRs live in `docs/adr/` as `0001-slug.md`, numbered after the highest existing one. Create the folder with the first ADR.

```md
# {Short title of the decision}

{1 to 3 sentences: the context, the decision, and why.}
```

Add "Considered options" only when a rejected alternative is worth remembering. Offer an ADR only when all three hold:

1. **Hard to reverse:** changing your mind later costs real work.
2. **Surprising without context:** a future reader would ask why it was done this way.
3. **A real trade-off:** there were genuine alternatives and one won for a reason.

When the code moves on from an ADR, write a new one that names the old approach under "Considered options", and delete the old one. Git keeps it.
