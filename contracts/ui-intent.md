# Contract: UIIntent

> **Direction:** specification → interface
> **Transport:** by value — everything the interface framework needs to build is inlined; the builder resolves nothing by calling back.
> **Identity:** `intent-hash` — content hash of the payload as emitted.
> **Authored by:** the specification pillar (producer-owns, per foundation RFC 0001). **Housed:** at this contracts tier, owned by neither framework, versioning on its own axis.
> **Status:** normative.

The Reification seam's outbound artifact: the *meaning* of a UI, ready to be built — an instance of the foundation's **seam pattern** (RFC 0004) between the specification framework and an interface framework. The interface framework is a peer **framework**, not a pillar: this seam is the specification framework's UI-side socket, the structural twin of the Build seam's WorkUnit.

```
   interface framework        specification framework        execution framework
  ┌──────────────┐          ┌────────────────────┐          ┌──────────────┐
  │  builds the  │◀── UI ──▶│  spec framework     │◀─ Build ─▶│   executor   │
  │  interface   │   seam   │  (the hub)          │   seam    │              │
  └──────────────┘          └────────────────────┘          └──────────────┘
   UIIntent / ReificationReport                     WorkUnit / VerdictEvent
```

---

## Schema

```
UIIntent
  intent-ref        : string     # opaque id for this UI-intent. A label to the
                                 # builder, not a pointer into the spec graph.
  intent-hash       : string     # algo:digest content hash of the payload below,
                                 # over a declared canonical form. Identity.
  page-graph        : object     # navigation structure:
    nodes[]         :   array    #   pages, each with an id
    edges[]         :   array    #   navigate transitions {from, to} — endpoints
                                 #   MUST resolve to node ids (structural check)
    roots[]         :   array    #   node ids whose out-edges are the global
                                 #   destinations; MUST resolve (structural check)
  ui-steps          : array      # each: the What of one screen —
    projection      :   any      #   the data it surfaces
    commands        :   array    #   the actions it offers
    projection-states:  array    #   of: loading | present | empty | failed
    content-refs    :   object?  #   keyed copy, by role
    wcag-criteria   :   array    #   accessibility obligations, each
                                 #   { criterion, mode: machine|assisted|manual }
  aios-in-context   : array      # Abstract Interaction Objects to realise, each
                                 # { aio, contexts[] (platform / form-factor /
                                 # interaction-class) }. Closed-core, extensible
                                 # vocabulary defined by the emitting framework;
                                 # carried, not enumerated, by this contract.
                                 # NOT concrete controls.
  producer-extension: object?    # THE ONE OPAQUE SLOT. Spec-framework-specific.
                                 # Neither read nor mandated. `kind` recommended.
```

## Constraints the emitter MUST honor (checked before emit)

1. **Fully resolved.** Every projection, command, content-ref, and criterion is inlined; if the builder would need to ask the spec side anything mid-build, the intent is not frozen and MUST NOT be emitted.
2. **AIOs, not controls.** `aios-in-context` uses the abstract vocabulary only. A concrete control name pre-empts the interface framework's whole job and is a contract violation. (Vocabulary is open, so this is a conformance obligation, not a machine check.)
3. **`intent-hash` is the hash of the payload as emitted**, over a declared canonical form. Identity and body agree.
4. **The page-graph is internally resolved.** Every edge endpoint and every root resolves to a node id — the seam analog of the WorkUnit's no-dangling-reference rule (structural check, enforced by the harness for every encoding).

## Relationship to the Build seam

Orthogonal and composable: a WorkUnit may *carry* a UIIntent inside its context, but the two contracts are independent. Same discipline, opposite socket of the specification framework.

## References

- Foundation — [RFC 0004](https://github.com/Hafeok/ai-development-foundations/blob/main/rfcs/0004-seam-pattern.md): the seam pattern this instantiates; [RFC 0001](https://github.com/Hafeok/ai-development-foundations/blob/main/rfcs/0001-seam-ownership.md): producer-owns.
- [ReificationReport](reification-report.md) — the return contract closing the loop.
