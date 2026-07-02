# Contracts

The normative schemas that cross the seam between the two pillars. These are the entire surface area of the coupling between a specification framework and an execution framework — two schemas, two directions, nothing else.

| Contract | Direction | Transport | Instantiates (foundation) |
|----------|-----------|-----------|---------------------------|
| [WorkUnit](work-unit.md) | specification → execution | by value | Input Contract |
| [VerdictEvent](verdict-event.md) | execution → stream | by event | Output + Verification + Transition |

## What crosses, exhaustively

Outbound: **WorkUnit (by value).** Inbound: **VerdictEvent (by event).** No live call, no shared endpoint, no **undeclared** store. The one permitted store is the workspace the WorkUnit itself declares (`artifact-delivery: workspace`, e.g. a local git clone the executor writes into) — a declared transport, not a hidden channel; artifacts are content-hash identified in every mode. Both sides share these two schemas and two emit-points. If a proposed interaction is not one of these two, it does not belong at the seam — it belongs inside one of the frameworks.

## Foundation version

These contracts are defined against a specific version of [AI Development Foundations](https://github.com/Hafeok/ai-development-foundations). The current target is recorded here:

| | |
|--|--|
| **foundation_ref** | `main` (pin to a tag once the foundation cuts a release these are checked against) |
| **contracts version** | `0.1.0` |

When the foundation changes its seam vocabulary (the Input/Output/Transition contracts, the verdict enum, the SPMC axis requirements), the corresponding contract change here is correlated through this ref, so a break can always be traced to the foundation change that caused it.

## Encoding-neutral

These contracts define **fields and their meaning, not a wire format.** A framework may serialize a WorkUnit as JSON-LD, plain JSON, protobuf, or anything else and still conform, provided every field is present with its declared meaning. Mandating an encoding would couple every executor to the producer's internal representation, which this tier exists to prevent.

One illustrative encoding is included — [`examples/work-unit.example.jsonld`](examples/work-unit.example.jsonld), a JSON-LD serialization of a WorkUnit (the reference producer's WorkUnit is a graph projection, so JSON-LD is its natural form). It is an example, not the contract.

## Machine-readable schemas

The prose documents above define the contract. For validation, WorkUnit ships **normative machine-checkable schemas** — one per wire encoding — under [`schemas/`](../schemas/): JSON Schema and SHACL, held equivalent by a shared test-vector suite and CI. See [`schemas/README.md`](../schemas/README.md). VerdictEvent's schemas are a planned addition; the prose contract governs until they land.
