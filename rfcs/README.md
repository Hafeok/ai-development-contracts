# RFCs

How the wire schemas change. Because every framework on both pillars depends on these contracts, the process centers on **compatibility**: is a proposed change additive or breaking, and if breaking, what is the migration path?

## When you need an RFC

| You want to… | Use |
|--------------|-----|
| Add a field / use reserved surface (additive) | **RFC**, MINOR |
| Remove, rename, retype, or narrow a field (breaking) | **RFC**, MAJOR, migration path, 21-day window |
| Add a whole new contract to the seam | **RFC** |
| Fix wording or a link (no shape change) | normal PR, PATCH |
| Change something inside your framework | nothing here — that is not a seam change |

The bar for adding surface to the seam is high. The seam is deliberately two schemas and two emit-points; every field is a thing both sides must agree on forever. The default answer to "should this cross the seam" is **no** — most things belong inside one framework.

## Process

1. Copy [`0000-template.md`](0000-template.md) to `rfcs/0000-my-title.md`. Open a PR.
2. Discussion on the PR. Status `draft`.
3. Author sets `proposed`, requests review.
4. Maintainers decide per [GOVERNANCE.md](../GOVERNANCE.md). Breaking changes require a migration path and the longer window.
5. On acceptance the RFC gets its number and merges `accepted`; the schema edit lands with it.

## Index

<!-- Add accepted/proposed RFCs here. -->

| RFC | Title | Contract | Compat | Status |
|-----|-------|----------|--------|--------|
| — | _none yet_ | — | — | — |

The initial schemas (WorkUnit, VerdictEvent) are the repository's starting point at `0.1.0`, imported from the working seam between the reference specification and execution frameworks. They are not retro-fitted into RFCs; RFCs govern changes from here forward.
