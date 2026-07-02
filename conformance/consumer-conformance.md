# Consumer Conformance — accepting WorkUnits, emitting VerdictEvents

An **execution framework** conforms to the contracts layer when it accepts any well-formed [WorkUnit](../contracts/work-unit.md) and emits [VerdictEvents](../contracts/verdict-event.md) that satisfy the contract. This is the consuming side of the seam — a conforming consumer, not a co-author of the shape.

> Source of truth: [`contracts/work-unit.md`](../contracts/work-unit.md) and [`contracts/verdict-event.md`](../contracts/verdict-event.md). Where this checklist and a contract differ, the contract governs.

## Accepting WorkUnits

- [ ] The framework accepts **any** well-formed WorkUnit, regardless of which specification framework produced it.
- [ ] It validates incoming WorkUnits against the **normative schema** for the shared encoding ([`schemas/`](../schemas/)) plus the cross-unit-edge structural check, and rejects non-conforming units.
- [ ] It **resolves nothing by calling back** into the producer: given a WorkUnit, it executes to a verdict with no further input (the Input Contract).
- [ ] It treats `unit-ref` and `parent-deliverable` as **opaque** — labels to echo, not pointers into the producer's graph.
- [ ] It matches `tier` to its resident model / mode; it reads `ladder-position` to pick the tier but does **not** own the ladder.
- [ ] It walks `cell-graph` as a sealed interior; it does not expect or require cross-unit edges.
- [ ] It does **not** require the producer to adopt an executor-specific WorkUnit format (it conforms to the published shape).

## Publishing capabilities

- [ ] The framework publishes a **CapabilityManifest** (executor-id, servable bindings, delivery modes/schemes/methods, shape languages, gate kinds) and keeps it current when its capabilities change.
- [ ] Admission is enforced at the boundary regardless of any manifest: a unit whose requirements the framework cannot cover is answered with `verdict: not-admitted` and the concrete `missing-capabilities` list — never a silent failure, never a partial run.
- [ ] `operational` data in the manifest is advisory; the framework never reports a unit inexecutable for operational reasons (capacity is a queueing concern, not a capability gap).

## Emitting VerdictEvents

- [ ] Every reached verdict is emitted as a VerdictEvent carrying all schema fields.
- [ ] Produced work is delivered **per the unit's declared `artifact-delivery` mode** — inline artifacts by value (content-hash identified), or the run landed in the declared repository per its integration method with `delivery-result` (branch, commit, PR URL) in the event.
- [ ] The framework writes **only** to the repository the WorkUnit declared; never to an undeclared location. Concurrency isolation against that repository (worktrees, clones) is the framework's own concern.
- [ ] Repository credentials and forge-API access are held by the framework under the Execution Contract's credential discipline (work-unit-scoped, short-lived); they are never read from the WorkUnit. Opening a PR is a declared capability.
- [ ] The event is **self-describing**: reconcilable by a consumer that never saw the dispatch (`unit-ref`, `parent-deliverable`, `bundle-hash` all echoed).
- [ ] `bundle-hash` echoes the exact frozen bundle the verdict ran against — provenance is reproducible.
- [ ] `verdict` maps onto the normative enum `accepted | rejected | escalate`; it is a declared artifact, not a boolean exit code.
- [ ] `next-consequence` maps onto `advance | halt | retry | escalate`.
- [ ] Emit is **fire-and-forget**: the executor does not wait, retry, or hold knowledge of any consumer.
- [ ] The executor **never re-dispatches itself** — it emits the verdict that prompts a consumer to.

## Independence

- [ ] Replacing the framework's hardware or scheduler requires **no change to the producer** — the seam versions independently of the executor.

---

## How to declare

Add a contracts-conformance section to your framework's conformance statement. State the contracts version you checked against and your autonomy level (which follows from how your `next-consequence` values may fire without human involvement).
