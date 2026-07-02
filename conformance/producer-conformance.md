# Producer Conformance — emitting WorkUnits

A **specification framework** conforms to the contracts layer when every WorkUnit it emits satisfies the [WorkUnit contract](../contracts/work-unit.md) and it reconciles [VerdictEvents](../contracts/verdict-event.md) correctly. This is the emitting/authoring side of the seam.

> Source of truth: [`contracts/work-unit.md`](../contracts/work-unit.md) and [`contracts/verdict-event.md`](../contracts/verdict-event.md). Where this checklist and a contract differ, the contract governs.

## Emitting WorkUnits

- [ ] Every emitted WorkUnit **validates against the normative schema** for its wire encoding ([`schemas/`](../schemas/): JSON Schema or SHACL), and passes the cross-unit-edge structural check.
- [ ] Every emitted WorkUnit carries all fields of the schema, with the declared types.
- [ ] `spmc-bundle` is **fully resolved** — no field requires a callback into the framework to read.
- [ ] Every emitted unit is **executable**: each cell carries its prompt content and shape document inline, all `context-refs` resolve within the unit's context-pool, and each cell declares its output artifact.
- [ ] `artifact-delivery` is declared per unit: `inline`, or `repository` with url + integration method (push-branch / pull-request); the framework never relies on an undeclared destination.
- [ ] The framework **never places credential material in a WorkUnit** — the unit is frozen, hashed, and stored; repository access is the executor's configuration.
- [ ] In repository mode the framework reconciles on `delivery-result` (branch / commit / PR ref) rather than expecting artifact payloads.
- [ ] The bundle satisfies foundation **axis precision**: Model pinned as a binding (served precision + invocation parameters), Schema pinned with its shape language.
- [ ] **Homogeneity check runs before emit**, on the specification side: every cell in `cell-graph` requires the single `tier`; a heterogeneous unit fails dispatch and is not emitted.
- [ ] `bundle-hash` is the content hash of `spmc-bundle` as emitted (identity and body agree).
- [ ] `bundle-hash` is taken over a **declared canonical form** of the bundle, so the identity is stable and reproducible (required for graph-shaped bundles with multiple syntactic serializations).
- [ ] `cell-graph` contains **no cross-unit edges** — the interior is sealed.
- [ ] `unit-ref` and `parent-deliverable` are opaque labels, not pointers the executor must dereference.
- [ ] The framework emits by value, and `bundle-hash` is present regardless (keeps by-reference migration additive).

## Matching before dispatch

- [ ] The framework derives a unit's **requirements** from the unit itself (binding, delivery mode + url-scheme + integration method, shape languages, gate kinds) and matches them against the target executor's **CapabilityManifest** before emitting.
- [ ] The manifest is treated as **pre-flight, not a guarantee**: a `not-admitted` verdict after a successful match is handled (re-route, escalate, or refresh the manifest), never assumed impossible.
- [ ] Only the manifest's `capabilities` section is used for admissibility; `operational` hints inform routing among matching executors only.

## Consuming VerdictEvents

- [ ] The framework reconciles verdicts by **observing the stream**, not by blocking on a call to the executor.
- [ ] Reconciliation matches on `unit-ref` / `bundle-hash` — no shared runtime state is required.
- [ ] On `not-admitted`, the framework does **not** advance the ladder (a higher tier does not add a missing capability) — it re-routes to an executor whose manifest covers the distance, or escalates to a human.
- [ ] On `rejected` / `escalate` with ladder remaining, the framework **re-dispatches**: a fresh WorkUnit, same `unit-ref`, same `bundle-hash` if the bundle is unchanged, `ladder-position` advanced.
- [ ] The framework honors `acceptance-class`: `auto-commit-if-green` may commit on `accepted` without human review; `needs-verdict` surfaces for a human.
- [ ] The framework tolerates **temporal decoupling** — a verdict emitted while it was not listening is correctly reconciled when it next reads the stream.

## Ownership

- [ ] The framework treats the WorkUnit shape as **authored by the specification pillar** (producer-owns) and published at the contracts tier — it does not accept an executor-specific override of the shape.

---

## How to declare

Add a contracts-conformance section to your framework's conformance statement (the same one that declares foundation conformance). State the contracts version you checked against.
