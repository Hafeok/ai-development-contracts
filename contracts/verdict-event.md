# Contract: VerdictEvent

> **Direction:** execution → event stream
> **Transport:** by event — fire-and-forget to a stream. The executor emits and is done; it does not wait, retry, or know who listens.
> **Self-describing:** a consumer that never observed the dispatch can reconcile it from the event alone.
> **Status:** normative.

Emitted by the execution side when a unit reaches a verdict. The return path is an **event**, which is looser than push or pull: push would name a consumer (executor knows the producer's address); pull would name a poller (producer knows the executor's location); an event names **neither**. The executor emits a verdict to a stream and is done, with no knowledge of who consumes it or whether anyone does. The producer knowing nothing about consumers is the operational definition of decoupled.

This contract instantiates the foundation's **Output Contract** (declared shape and destination), **Verification** (a declared verdict, not a boolean exit code), and **Transition Contract** (verdict → consequence).

---

## Schema

```
VerdictEvent
  event-id           : string        # unique per emitted event.
  emitted-at         : timestamp     # when the executor emitted. A verdict may sit in
                                      # the stream until a consumer next reads it; this
                                      # is temporal decoupling working as intended.
  unit-ref           : string        # echoes the WorkUnit. Lets a consumer match the
                                      # verdict to the unit without shared state.
  parent-deliverable : string        # echoes the WorkUnit lineage tag. Enables a
                                      # consumer to roll the verdict up to a deliverable.
  bundle-hash        : string        # the exact frozen bundle this verdict ran against.
                                      # Closes the loop: verdict is attributable to an
                                      # immutable input. Provenance is reproducible.
  verdict            : enum          # accepted | rejected | escalate | not-admitted
                                      # The foundation verdict vocabulary (its declared
                                      # minimum) plus the contract-tier extension
                                      # not-admitted: the unit NEVER EXECUTED because the
                                      # executor lacked required capabilities. Admission
                                      # failure is distinct from execution failure — a
                                      # higher tier will not fix a missing capability.
  missing-capabilities : string[]?   # required with not-admitted: the DISTANCE — prefixed
                                      # capability identifiers the executor lacks (see
                                      # CapabilityManifest). tier-ran and cell-results are
                                      # absent on not-admitted; nothing ran.
  tier-ran           : string        # the tier the unit actually executed at. Equals the
                                      # WorkUnit tier on a first run; on a re-dispatch it
                                      # records the escalated tier that produced this verdict.
  cell-results       : array         # per-cell results from walking the sealed cell-DAG:
    cell-id          :   string      #   echoes the WorkUnit cell id
    verdict          :   enum        #   accepted | rejected | skipped
    artifact         :   object?     #   the produced artifact, content-hash identified:
                                      #     artifact-id (echoes the cell's declared output),
                                      #     content-hash, and delivery — inline{content} or
                                      #     workspace{path, ref} — matching the WorkUnit's
                                      #     declared artifact-delivery mode
    evidence         :   object?     #   gate output / validation report; interior open
  next-consequence   : enum          # advance | halt | retry | escalate
  delivery-result    : object?       # repository mode only — where the run landed:
                                      #   branch, commit (the content hash over the produced
                                      #   tree), pr-url when integration was pull-request
                                      # The Transition Contract binding the executor applied
                                      # or recommends. On escalate, signals that a
                                      # re-dispatch one tier up is the declared next step.
```

The `verdict` vocabulary (`accepted | rejected | escalate | not-admitted`) and the `next-consequence` vocabulary (`advance | halt | retry | escalate`) are the normative enums. On `not-admitted`, `retry` against the same executor is only meaningful after its capabilities change; the expected consequences are `halt` or `escalate` (route elsewhere, or surface to a human). An execution framework MAY carry richer internal verdicts, but what crosses the seam MUST map onto these.

---

## Consumer obligations

The canonical consumer is the producing specification framework, reconciling verdicts back into its graph. Any number of other consumers (metrics, notification) may subscribe; the executor is unaware of all of them.

- **Reconcile, do not poll-and-block.** A consumer observes verdict events and updates its own state: unit-verdict → work-unit state → roll up to deliverable-done. The rollup is the specification side's business; the executor neither performs nor understands it.
- **`escalate` / re-dispatch is a fresh emit.** On a rejecting or escalating verdict whose ladder is not exhausted, the producer re-runs dispatch with `ladder-position` advanced — a new [WorkUnit](work-unit.md), same `unit-ref`, same `bundle-hash` if unchanged. The executor never re-dispatches itself.
- **Acceptance-class is honored by the consumer, not the executor.** `auto-commit-if-green` means a consumer may commit on an `accepted` verdict without human review; `needs-verdict` means it surfaces for a human. The executor emitted the same event either way.

---

## Artifact return

Produced work returns **per the WorkUnit's declared `artifact-delivery` mode**. `inline`: artifact bodies travel in the event by value, each content-hash identified. `repository`: the run landed in the WorkUnit-declared repository per its integration method, and the event is **status plus refs only** — `delivery-result` carries the branch, the resulting commit (which *is* the content hash over the produced tree; git provides the canonicalization), and the PR URL when the method was pull-request. Per-cell artifact payloads are omitted in repository mode; cell `output.path` declarations in the WorkUnit identify the files within the landed commit. The consumer never fetches from an undeclared location — either the content is in the event, or it is at the repository the *WorkUnit itself* declared.

## Guarantees this contract must uphold

1. A VerdictEvent is reconcilable by a consumer that never saw the dispatch — its `unit-ref`, `parent-deliverable`, and `bundle-hash` are sufficient.
2. Every accepted verdict is attributable to an immutable frozen bundle by `bundle-hash` — provenance is reproducible.
3. The producer (executor) holds no knowledge of any consumer.
4. Temporal decoupling holds: a verdict emitted while no consumer is listening is correctly reconciled whenever a consumer next reads the stream, with no executor-side wait.

## Out of scope

- **The transport of the event stream.** Whether the stream is a log, a bus, or a file is an implementation choice below this contract. The contract requires only that emit is fire-and-forget and that events are self-describing.

---

## References

- Foundation — [Execution Contract](https://github.com/Hafeok/ai-development-foundations/blob/main/foundations/02-execution-contract.md): Output Contract (declared shape and destination); Verification (declared verdict: accepted / rejected / escalate); Transition Contract (verdict → consequence).
- [WorkUnit](work-unit.md) — the inbound contract this verdict closes the loop on; the `bundle-hash` echoed here is that unit's identity.
