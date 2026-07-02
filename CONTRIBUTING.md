# Contributing

This repository holds the shared seam schemas. There are three ways to contribute.

## 1. Conform your framework to a contract

You don't touch this repo to do this. Build against [WorkUnit](contracts/work-unit.md)
(if you produce) or [VerdictEvent](contracts/verdict-event.md) (if you consume), check
the relevant [conformance checklist](conformance/), and declare it in your own
framework's conformance statement. Note the contracts version you checked against.

## 2. Fix docs without changing shape

Wording, links, clarifications that do not alter a schema — normal PR, PATCH.

## 3. Change a contract

Any schema change goes through the [RFC process](rfcs/), classified additive or
breaking per [GOVERNANCE.md](GOVERNANCE.md). Read the RFC README first. The bar for
adding surface to the seam is deliberately high: most things belong inside a
framework, not on the wire between them.

## Ground rules

- **Default to additive.** A breaking change hits every framework on both pillars at once.
- **A seam change should trace to a producing-side need** (contracts are producer-authored). An executor-convenience driver is a smell.
- **Prove compatibility** in the RFC — do not assert it.

## Licensing

Docs and schemas under [CC BY 4.0](LICENSE-DOCS); code under [Apache-2.0](LICENSE).
Sign off commits with `git commit -s` (DCO).
