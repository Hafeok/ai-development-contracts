---
rfc: 0000
title: <descriptive title>
status: draft   # draft | proposed | accepted | rejected | withdrawn | superseded
contract: <work-unit | verdict-event | new | process>
compatibility: <additive | breaking | editorial>
author: <name / handle>
created: YYYY-MM-DD
foundation_ref: <foundation tag/commit this is defined against>
supersedes: <rfc number, or none>
---

# RFC 0000 — <title>

## Summary

One paragraph. What changes in the wire schema, and is it additive or breaking?

## Motivation

What need on the **producing (specification) side** drives this? Contracts are producer-authored (foundation RFC 0001), so a shape change should trace to a specification-pillar need. If the driver is an executor convenience, that is a warning sign — it may belong inside the execution framework, not at the seam.

## Affected contract

Which contract, which fields. Quote the current schema block and show the proposed one.

## Compatibility analysis

State additive / editorial / breaking and **prove it**:

- Can this change cause a previously valid artifact to be rejected? If yes → breaking (MAJOR).
- Does it add only optional surface, or use previously reserved surface? → additive (MINOR).
- No shape change? → editorial (PATCH).

For a breaking change, include the **migration path**: how already-conforming frameworks on both sides move, and over what window.

## Impact on conformance

Which items in [producer-conformance](../conformance/producer-conformance.md) and/or [consumer-conformance](../conformance/consumer-conformance.md) change. Note whether existing self-declared conformance is invalidated.

## Relationship to the foundation

Does this depend on or follow from a foundation change? Cite the foundation RFC / version. The `foundation_ref` in the frontmatter pins what this was checked against.

## Alternatives considered

Including "keep it inside a framework instead of at the seam" — the most common correct answer for a proposed seam change.

## Open questions
