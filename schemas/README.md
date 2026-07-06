# Schemas

Machine-checkable schemas for the [WorkUnit](../contracts/work-unit.md) contract. An implementation validates a WorkUnit against the schema for its wire encoding and rejects anything non-conforming.

## Two normative encodings, one contract

The prose contract is encoding-neutral — it defines fields and meaning. But an implementer needs something a machine can run, and a machine schema is always encoding-specific. So this repo ships **more than one normative schema**, one per supported wire encoding:

| Encoding | Schema | Validates |
|----------|--------|-----------|
| JSON | [`work-unit.schema.json`](work-unit.schema.json) | JSON Schema (draft 2020-12) |
| RDF | [`work-unit.shacl.ttl`](work-unit.shacl.ttl) | SHACL |

Both are **normative**. A producer emitting JSON conforms by validating against the JSON Schema; a producer emitting RDF conforms by validating against the SHACL shapes. An executor accepts whichever encoding it and its producer share.

## What keeps them one contract

Multiple normative schemas are only coherent if they agree on *what is valid*. If the JSON Schema accepted a WorkUnit the SHACL shapes rejected, "the contract" would be two different things wearing one name. So the schemas are held equivalent by a **shared test-vector suite**:

- [`test-vectors/work-unit.vectors.json`](test-vectors/work-unit.vectors.json) — encoding-neutral logical WorkUnits, each with an expected verdict (`valid` / `invalid`) and the constraint it exercises.
- [`conformance_harness.py`](conformance_harness.py) — renders each vector to every normative encoding, validates, and asserts **all encodings agree with each other and with the expected verdict**. A disagreement fails as *contract incoherence*, not a schema bug to patch on one side.

Run it:

```
pip install jsonschema rdflib pyshacl
python3 schemas/conformance_harness.py
```

Adding a third normative encoding (say protobuf) means adding its schema **and making it pass every vector**. The vectors are the real contract; the schemas are its faces.

## Contracts covered

| Contract | JSON Schema | SHACL | Vectors |
|----------|------------|-------|---------|
| WorkUnit | `work-unit.schema.json` | `work-unit.shacl.ttl` | 18 |
| VerdictEvent | `verdict-event.schema.json` | pending (same vectors will govern) | 10 |
| CapabilityManifest | `capability-manifest.schema.json` | pending (same vectors will govern) | 4 |
| UIIntent | `ui-intent.schema.json` | pending (same vectors will govern) | 8 |
| ReificationReport | `reification-report.schema.json` | pending (same vectors will govern) | 7 |

## What is pinned

- **Envelope — fully.** All nine WorkUnit fields including `artifact-delivery` (`inline` or `repository`; repository mode requires url + integration method, and deliberately has no credential field — access is executor-side per the Execution Contract), enums, `ladder-position >= 0`, and the `bundle-hash` `algo:digest` shape.
- **Executability — fully.** The unit is a complete SPMC package an executor can run with no further input: **M** unit-level as a full binding (RFC 0002); **S and P per cell**, with the shape *document* and prompt *content* inline; **C** as a unit-level content-addressed fragment pool cells reference by id; every cell declares its **output artifact**. Structurally valid but unexecutable is invalid.
- **Nothing framework-specific.** Interiors allow additional fields (the `extra-framework-field-allowed` vector proves it). A second specification framework with a different internal bundle shape still conforms, as long as it meets the foundation floor. The seam does not import one framework's internals.

## Two invariants live in the harness, not the schemas

Neither JSON Schema nor SHACL can scope "this unit", so two resolution invariants are enforced structurally by the harness for **both** encodings, and an implementation MUST apply them in addition to schema validation — they are part of conformance:

1. **No cross-unit edges** — every cell `requires` id resolves to a cell within the same WorkUnit.
2. **Context resolution** — every cell `context-refs` id resolves within the same unit's `context-pool` (the frozen-input rule made checkable: nothing is fetched from outside the unit).
