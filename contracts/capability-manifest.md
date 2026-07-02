# Contract: CapabilityManifest

> **Direction:** execution → published (queryable by any producer)
> **Authored by:** the execution side — this is the one seam artifact that is *not* producer-authored, because it is the executor's self-description. Producer-owns governs what the producer freezes and hands over; a consumer declaring its own facts is the complement, not a violation.
> **Status:** normative.

The executor's declared answer to "what can run here." A producer matches a WorkUnit's **requirements** against a manifest's **capabilities** *before dispatch*, so inexecutability is discovered at planning time, not as a runtime surprise. The same manifest makes execution targets routable for production deployment: a deploy target is an executor whose manifest covers the unit's requirements.

This instantiates the foundation's **Capabilities** building block at the seam: the Execution Contract requires every category of action to be an explicit, declared capability — this contract makes those declarations *published and matchable*.

---

## Requirements, matching, distance, reach

Four terms, precisely cut:

- **Capability** — a fact the executor declares (foundation vocabulary). "I can serve this binding, reach this forge, validate SHACL, run pytest gates."
- **Requirements** — derived from a WorkUnit *itself*, no extra declaration needed: the binding it carries, its delivery mode and URL scheme, its integration method, the shape languages its cells use, the gate kinds its cells declare.
- **Distance** — the gap: `requirements(unit) − capabilities(executor)`. **Empty distance = executable.** A `not-admitted` VerdictEvent carries this set as `missing-capabilities` — distance made concrete after the fact; the manifest lets you compute it before.
- **Reach** — a unit's portability: the set of executors whose manifests cover its requirements. A minimal inline-delivery unit reaches everywhere; a unit demanding an exotic quantization plus GitHub PR capability reaches few places. Reach is a property of how the unit was specified — a producer can widen a unit's reach by demanding less.

## Schema

```
CapabilityManifest
  executor-id        : string        # stable identity of the executing framework instance.
  emitted-at         : timestamp     # when this manifest was published. Manifests go stale;
                                      # see Staleness.
  capabilities       : object        # NORMATIVE for admission matching:
    bindings[]       :   array       #   model bindings servable, each with the same
                                      #   identity fields the WorkUnit binding pins
                                      #   (provider, model-id, revision?, quantization).
                                      #   A unit is servable iff its binding matches one.
    delivery         :   object      #   modes supported (inline | repository) and, for
                                      #   repository: url-schemes (file, https, ssh) and
                                      #   integration-methods (push-branch, pull-request),
                                      #   optionally forges reachable for PR creation.
    shape-languages[]:   array       #   shape languages the executor can validate output
                                      #   against (e.g. "JSON Schema", "SHACL").
    gate-kinds[]     :   array       #   gate kinds the executor can run (open vocabulary;
                                      #   strings matched exactly against cell gate.kind).
  operational        : object?       # ADVISORY ONLY — routing hints, never admission facts:
    capacity         :   object?     #   e.g. concurrent-units
    queue-depth      :   int?        #   units waiting
    mode             :   string?     #   executor's current operating mode
```

**The normative/advisory split is load-bearing.** `capabilities` states stable facts; matching MUST use only this section. `operational` is volatile by nature (queue depth changes by the second) and MAY inform routing among executors that all match — it MUST NOT make a unit "inexecutable." Without this split, a stale queue reading would make executability flicker.

## Matching

A WorkUnit is admissible against a manifest when every derived requirement is covered:

1. the unit's `spmc-bundle.model.binding` matches a manifest binding (provider, model-id, quantization; revision if the unit pins one),
2. the unit's `artifact-delivery.mode` is supported — and for `repository`: the URL scheme and `integration.method` are supported (and the forge is reachable, when the method is `pull-request`),
3. every cell `schema.shape-language` is in `shape-languages`,
4. every cell `gate.kind` (when gates are present) is in `gate-kinds`.

Requirements not expressible above are framework extensions and match by string equality against manifest extension entries.

## Staleness — the manifest is pre-flight, admission is authoritative

A manifest is a published snapshot; the executor's actual state at dispatch may differ. Therefore a successful match **does not guarantee** admission — the executor remains the authority at its own boundary, and a `not-admitted` verdict is still possible (and correct) after a manifest match. The manifest exists to make inexecutability *predictable*, not impossible. Producers SHOULD treat a `not-admitted` whose missing capability appears in a manifest as a signal the manifest is stale.

## Capability identifiers

`missing-capabilities` entries and manifest extension entries use prefixed string identifiers, by convention:
`binding:<provider>/<model-id>@<quantization>` · `delivery:<mode>` · `url-scheme:<scheme>` · `integration:<method>` · `forge:<host>` · `shape-language:<name>` · `gate:<kind>`.
This vocabulary is deliberately **extensible with a stable core**: the prefixes above are contract-defined; frameworks may add their own prefixed identifiers, which match by string equality. Whether this later hardens into a closed set is reserved for a future RFC.

---

## References

- Foundation — [Execution Contract](https://github.com/Hafeok/ai-development-foundations/blob/main/foundations/02-execution-contract.md): Capabilities (every action category explicit, granted or withheld); Verification (declared verdicts).
- [WorkUnit](work-unit.md) — the source the requirements are derived from.
- [VerdictEvent](verdict-event.md) — `not-admitted` + `missing-capabilities`: distance reported after the fact.
