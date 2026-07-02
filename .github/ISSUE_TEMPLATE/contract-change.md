---
name: Propose a contract change
about: Change a wire schema (WorkUnit / VerdictEvent) or add a new one
title: "RFC: <title>"
labels: rfc
---

Before opening: does this actually need to cross the seam? Most changes belong inside
a framework. The seam is two schemas and two emit-points by design.

**Which contract:** work-unit / verdict-event / new
**Additive or breaking:**
**Producing-side need it traces to:**
**If breaking, migration path sketch:**

Open a PR adding `rfcs/0000-<slug>.md` from the template, then link it here.
