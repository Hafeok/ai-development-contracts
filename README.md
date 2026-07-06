# AI Development Contracts

**The concrete schemas that a specification framework shares with its peer frameworks.** Two seam instances live here: the Build seam (specification ⟷ execution) and the Reification seam (specification ⟷ interface) — one pattern, per foundation RFC 0004. This repository defines the wire-level contracts that cross the seam between the two pillars — the exact shape of what specification hands to execution, and what execution hands back — so that any conforming specification framework can be paired with any conforming execution framework.

> [AI Development Foundations](https://github.com/Hafeok/ai-development-foundations) defines *that* a seam exists and *who owns it*. This repository defines *what actually crosses it*, byte for byte.

---

## Where this sits

This repository is its own tier in the dependency stack, **between the foundation and the frameworks**:

```
IMPLEMENTATIONS     project specs, running pipelines           most volatile
        │ depends on
FRAMEWORKS          spec frameworks · execution frameworks
        │ depends on
CONTRACTS           this repository — the shared seam schemas
        │ depends on
FOUNDATION          ai-development-foundations — principles + definitions   most stable
```

It **depends on the foundation** — it is a concrete instantiation of the seam the [Two Pillars](https://github.com/Hafeok/ai-development-foundations/blob/main/foundations/00-two-pillars.md) foundation defines, and it uses the foundation's vocabulary (SPMC, the Input/Output Contract, the verdict vocabulary, the eight building blocks).

**Both frameworks depend on it** — a specification framework depends on it to know what shape to emit; an execution framework depends on it to know what shape to accept and return. Because both depend on it, by the **Stable Dependency Principle** it must be more stable than either, which is why it is a tier of its own beneath both and not housed inside one of them.

"Beneath the frameworks" and "above the foundation" describe the same tier from two directions. There is no contradiction: this layer depends on the foundation, and the frameworks depend on this layer.

---

## Why a shared contract makes the pillars swappable

The whole point of the two-pillars split is that you can replace either side. Replace your execution substrate with different hardware and a different scheduler, and your specification framework does not change. Replace your spec tool, and your executor does not change. That only holds if both sides agree on a contract that belongs to *neither* of them.

If the contract lived inside the specification framework, the execution framework would depend on the specification framework — binding their lifecycles and destroying the swap. So the contract lives here, on its own tier, versioning independently of both. This is the [Stable Dependency Principle](https://github.com/Hafeok/ai-development-foundations/blob/main/foundations/00-two-pillars.md#the-three-design-principles) made structural.

## Ownership: stewarded by the producing pillar, depended on by both

A subtlety the foundation settles: **authorship is directional, dependency is downward.**

- The **specification pillar authors** the shape of each contract — the side that freezes and hands over the artifact defines the artifact's shape (**producer-owns**, per [RFC 0001](https://github.com/Hafeok/ai-development-foundations/blob/main/rfcs/0001-seam-ownership.md) of the foundation).
- The contract nonetheless **lives on this independent tier** that both frameworks depend on, so neither framework contains it.

One rule says *who writes it*; the other says *where it sits*. This repository is where the producer-authored contracts are published and versioned, at the tier the dependency structure requires.

---

## The contracts

| Contract | Direction | Carried | Definition |
|----------|-----------|---------|------------|
| **WorkUnit** | specification → execution | by value (bundle inlined; hash is identity) | [contracts/work-unit.md](contracts/work-unit.md) |
| **VerdictEvent** | execution → stream | by event (self-describing; carries own lineage) | [contracts/verdict-event.md](contracts/verdict-event.md) |
| **CapabilityManifest** | execution → published | executor self-description; matched pre-dispatch | [contracts/capability-manifest.md](contracts/capability-manifest.md) |
| **UIIntent** | specification → interface | by value; the meaning of a UI, ready to build | [contracts/ui-intent.md](contracts/ui-intent.md) |
| **ReificationReport** | interface → stream | by event; built / unreifiable-with-reason / obligations | [contracts/reification-report.md](contracts/reification-report.md) |

Per run: **WorkUnit** out, **VerdictEvent** back. Out of band: the executor publishes a **CapabilityManifest** producers match against before dispatch. Nothing else crosses the seam — no live call, no shared store, no shared endpoint. Two schemas, two emit-points. That is the entire surface area of the coupling.

## Build against these

- A **specification framework** conforms by emitting WorkUnits that satisfy [the producer checklist](conformance/producer-conformance.md) and by consuming VerdictEvents to reconcile.
- An **execution framework** conforms by accepting any well-formed WorkUnit and emitting VerdictEvents that satisfy [the consumer checklist](conformance/consumer-conformance.md).

Conformance is self-declared, as in the foundation. Declare it in your framework's own conformance statement, alongside your foundation conformance.

## Changing a contract

These schemas are depended on by every framework on both sides. Changes go through the [RFC process](rfcs/) and are held to a compatibility discipline: additive changes (new optional field, reserved-then-used) are MINOR; any change that can reject a previously valid WorkUnit or VerdictEvent is MAJOR. See [GOVERNANCE.md](GOVERNANCE.md).

## Relationship to the foundation

This repo tracks a foundation version. Each contract declares the `foundation_ref` it is defined against, so a foundation change to the seam vocabulary and a contract change can be correlated. See [contracts/README.md](contracts/README.md).

## License

- **Documentation and schemas** (`contracts/`, `conformance/`, `rfcs/`): [CC BY 4.0](LICENSE-DOCS)
- **Code and machine-readable schema files**: [Apache-2.0](LICENSE)
