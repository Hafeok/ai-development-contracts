# Reification Seam Conformance

Both sides of the UIIntent / ReificationReport seam. A specification framework declares the **emitter** side; an interface framework declares the **builder** side.

> Source of truth: [`contracts/ui-intent.md`](../contracts/ui-intent.md) and [`contracts/reification-report.md`](../contracts/reification-report.md).

## Emitter (specification framework)

- [ ] Every emitted UIIntent validates against the normative schema and passes the page-graph resolution check (edges and roots resolve to nodes).
- [ ] The intent is **fully resolved** — projections, commands, content-refs, criteria all inlined; the builder never calls back.
- [ ] `aios-in-context` uses the abstract vocabulary only — **no concrete control names** (this pre-empts the builder's job and is a violation even though the open vocabulary makes it a review obligation, not a machine check).
- [ ] `intent-hash` is computed over a declared canonical form of the payload as emitted.
- [ ] Reports are reconciled from the stream, not polled-and-blocked; screen-seam verification is expressed as a check over the report (every emitted AIO in `reified` or `unreifiable`-with-reason; every context in `contexts-covered`; every criterion in `criteria-verdicts`).
- [ ] `unreifiable` entries are **adjudicated** (waived, or the intent revised) — never silently dropped.

## Builder (interface framework)

- [ ] Builds from a UIIntent with **no further input** from the spec side.
- [ ] Every report validates against the normative schema; `built` is claimed only when nothing is unreifiable, no criterion undischarged, no context uncovered (schema-enforced).
- [ ] Every honestly-unrealisable (aio, context) pair is **recorded with a reason** — a gap is a finding, never an omission.
- [ ] Emit is fire-and-forget; the builder holds no knowledge of any consumer.
- [ ] Every report echoes the exact `intent-hash` it was built against.
