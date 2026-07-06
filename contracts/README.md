# Contracts

The normative schemas that cross the seam between the two pillars. These are the entire surface area of the coupling between a specification framework and an execution framework — two per-run schemas, one published out of band, nothing else.

| Contract | Direction | Transport | Instantiates (foundation) |
|----------|-----------|-----------|---------------------------|
| [WorkUnit](work-unit.md) | specification → execution | by value | Input Contract |
| [VerdictEvent](verdict-event.md) | execution → stream | by event | Output + Verification + Transition |
| [CapabilityManifest](capability-manifest.md) | execution → published | published, matched before dispatch | Capabilities |

## What crosses, exhaustively

Per run — outbound: **WorkUnit (by value)**; inbound: **VerdictEvent (by event)**. Out of band: **CapabilityManifest (published by the executor)** — not part of any run, but the pre-flight the producer matches a unit's requirements against, and the routing surface for production deploys. No live call, no shared endpoint, no **undeclared** store. The one permitted destination is the git repository the WorkUnit itself declares (`artifact-delivery: repository`; `file:///` for local development, remote for production) — a declared transport, not a hidden channel; provenance holds in every mode (inline artifacts are content-hash identified; a landed run's commit SHA is the content hash over its tree). Both sides share these three schemas and two per-run emit-points. If a proposed interaction is not one of these, it does not belong at the seam — it belongs inside one of the frameworks.

## The other seam housed here: reification

The three contracts above are the **Build seam** — the pillar-to-pillar coupling (specification ⟷ execution). This tier also houses a second instance of the same seam pattern (foundation [RFC 0004](https://github.com/Hafeok/ai-development-foundations/blob/main/rfcs/0004-seam-pattern.md)): the **Reification seam**, between the specification framework and an *interface framework* — a peer framework, not a pillar. One pattern, two instances.

| Contract | Direction | Transport | Twin on the Build seam |
|----------|-----------|-----------|------------------------|
| [UIIntent](ui-intent.md) | specification → interface | by value | WorkUnit |
| [ReificationReport](reification-report.md) | interface → stream | by event | VerdictEvent |

Same discipline — fully-resolved outbound artifact, self-describing inbound event, content-hash identity — applied to the specification framework's UI-side socket. See [`conformance/reification-conformance.md`](../conformance/reification-conformance.md) for the emitter and builder checklists.

## Foundation version

These contracts are defined against a specific version of [AI Development Foundations](https://github.com/Hafeok/ai-development-foundations). The current target is recorded here:

| | |
|--|--|
| **foundation_ref** | `main` (pin to a tag once the foundation cuts a release these are checked against) |
| **contracts version** | `0.3.0` |

When the foundation changes its seam vocabulary (the Input/Output/Transition contracts, the verdict enum, the SPMC axis requirements), the corresponding contract change here is correlated through this ref, so a break can always be traced to the foundation change that caused it.

## Encoding-neutral

These contracts define **fields and their meaning, not a wire format.** A framework may serialize a WorkUnit as JSON-LD, plain JSON, protobuf, or anything else and still conform, provided every field is present with its declared meaning. Mandating an encoding would couple every executor to the producer's internal representation, which this tier exists to prevent.

One illustrative encoding is included — [`examples/work-unit.example.jsonld`](examples/work-unit.example.jsonld), a JSON-LD serialization of a WorkUnit (the reference producer's WorkUnit is a graph projection, so JSON-LD is its natural form). It is an example, not the contract.

## Machine-readable schemas

The prose documents above define the contract. For validation, WorkUnit ships **normative machine-checkable schemas** — one per wire encoding — under [`schemas/`](../schemas/): JSON Schema and SHACL, held equivalent by a shared test-vector suite and CI. See [`schemas/README.md`](../schemas/README.md). VerdictEvent's schemas are a planned addition; the prose contract governs until they land.
