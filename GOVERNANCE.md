# Governance

## What this repository governs

The concrete schemas that cross the seam between a specification framework and an execution framework — currently [WorkUnit](contracts/work-unit.md) and [VerdictEvent](contracts/verdict-event.md). It governs the *shape of what crosses*, not what either side does internally.

It sits on its own tier, between the [foundation](https://github.com/Hafeok/ai-development-foundations) (which it depends on) and the frameworks (which depend on it).

## Ownership: authored by the producing pillar, published here

Per foundation [RFC 0001](https://github.com/Hafeok/ai-development-foundations/blob/main/rfcs/0001-seam-ownership.md), the **specification pillar authors** the shape of each contract — the side that freezes and hands over the artifact defines it. This repository is where that producer-authored shape is **published and versioned at the tier both frameworks depend on**. Authorship is directional (spec writes it); dependency is downward (both frameworks depend on it here). A change to a contract's shape is therefore driven by the specification pillar's needs, reviewed against the compatibility discipline below, and stewarded by this repo's maintainers so that neither framework can unilaterally redefine it.

## Compatibility discipline

Every framework on both sides depends on these schemas, so compatibility is the central concern.

| Change | Semver | Examples |
|--------|--------|----------|
| **Additive** — cannot reject a previously valid artifact | **MINOR** | new optional field; a reserved capability now used; a widened enum where old values still validate |
| **Editorial** — no shape change | **PATCH** | wording, clarification, fixing a doc link |
| **Breaking** — can reject a previously valid WorkUnit or VerdictEvent | **MAJOR** | removing/renaming a field; narrowing an enum; making an optional field required; changing a field's type |

The default posture is **additive**. The by-value → by-reference path, for instance, was deliberately designed to be additive (the `bundle-hash` was reserved for exactly this), so federation can arrive without a MAJOR bump.

A MAJOR change is expensive: it can invalidate conformance on both sides at once. It requires an RFC, a stated migration path for already-conforming frameworks, and a **minimum 21-day** review window — longer than the foundation's, because a break here hits every framework on both pillars simultaneously.

## Decision types

| Change | How decided |
|--------|-------------|
| Editorial / doc fixes | single maintainer |
| Additive (MINOR) contract change | [RFC](rfcs/), maintainer consensus, 14-day window |
| Breaking (MAJOR) contract change | RFC, maintainer consensus, migration path, 21-day window |
| Governance / license / process | RFC, maintainer consensus |

## Relationship to the foundation version

Each contract is defined against a foundation version (`foundation_ref` in [contracts/README.md](contracts/README.md)). When the foundation changes seam vocabulary, a correlated contract change is opened here referencing that foundation change. The contracts version and foundation version move on independent axes but are always cross-referable.

## Versioning

Contracts are versioned together under one semver line for the repo, following the compatibility table above. Frameworks cite the contracts version they conformed against, so a MAJOR bump never silently breaks a listed framework — it marks it as checked against an older version until re-verified.

## Disputes

Resolved in the open on the relevant PR/issue thread by maintainer consensus.
