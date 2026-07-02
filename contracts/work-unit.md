# Contract: WorkUnit

> **Direction:** specification → execution
> **Transport:** by value — the SPMC bundle is serialized into the unit in full, every reference resolved and inlined. The executor needs nothing but the unit in hand.
> **Identity:** `bundle-hash` — the content hash of the frozen SPMC bundle.
> **Authored by:** the specification pillar (producer-owns). **Depended on by:** both frameworks.
> **Status:** normative.

Emitted by the specification side's dispatch step — its last act before execution. Dispatch decomposes to work-units, assembles and fully resolves the SPMC bundle, runs its pre-emit checks, freezes, and emits the WorkUnit. Specification involvement ends at emit until a [VerdictEvent](verdict-event.md) returns.

This contract instantiates the foundation's **Input Contract**: a frozen, bounded bundle handed to a worker that is a function of that input alone.

---

## Schema

```
WorkUnit
  unit-ref           : string        # opaque id. The executor treats this as a label,
                                      # NOT a pointer into the producer's graph.
  parent-deliverable : string        # opaque lineage tag, for rollup. Opaque to the executor.
  bundle-hash        : string        # content hash (algo:digest) of the frozen spmc-bundle,
                                      # over a declared canonical form. The unit's identity.
  tier               : string        # the single worker-role tier for the whole unit
                                      # (homogeneity invariant). Matched to resident model/mode.
  acceptance-class   : enum          # auto-commit-if-green | needs-verdict (consumer-honored).
  ladder-position    : int           # escalation-ladder rung; advanced on re-dispatch.
  artifact-delivery  : object        # DECLARED destination for produced work:
                                      #   mode: inline     → artifacts return by value in the
                                      #                      VerdictEvent cell-results
                                      #   mode: repository → executor works against the declared
                                      #                      git repository { url, base-ref,
                                      #                      integration{ method: push-branch |
                                      #                      pull-request, target-ref, branch-name }}.
                                      #                      file:/// URLs cover local development;
                                      #                      remote URLs cover production. The run
                                      #                      lands per the integration method and
                                      #                      the VerdictEvent carries status + refs
                                      #                      only. NO credential material, ever.
  spmc-bundle        : object        # unit-level SPMC carriers:
    model            :   object      #   M — ONE fully-pinned binding (tier homogeneity):
                                      #       provider, model-id, quantization, invocation…
    context-pool     :   object      #   C — content-addressed fragment pool. Every fragment
                                      #       carries its content INLINE (by value) with an id
                                      #       and provenance. bundle-form-profile names the
                                      #       canonical serialization bundle-hash is over.
  cell-graph         : object        # the sealed interior DAG. Each cell is ONE discrete
    cells[]          :   array       # LLM call and carries its own S and P:
      id             :     string
      requires       :     string[]  #   intra-unit cell ids only; no cross-unit edges, ever
      schema         :     object    #   S — shape-language (RFC 0002) + the shape DOCUMENT
                                      #       inline, so output is validated locally
      prompt         :     object    #   P — the actual prompt content inline (text or
                                      #       structured messages), never a callback ref
      context-refs   :     string[]  #   C — fragment ids selected from the unit's pool;
                                      #       every id MUST resolve within this unit
      output         :     object    #   the artifact this cell produces: artifact-id,
                                      #       media-type, path (workspace mode) — the
                                      #       executor's "where to do it"
      gate           :     object?   #   optional extra gate beyond schema conformance;
                                      #       interior framework-specific
```

**How SPMC attaches.** The foundation requires all four axes per discrete LLM call. In a multi-cell unit that resolves as: **M is unit-level** (one binding, guaranteed by tier homogeneity), **S and P are per-cell** (each call has its own output shape and prompt), and **C is a unit-level content-addressed pool that each cell selects from by fragment id** — content travels once, by value, and every reference resolves inside the unit.

Field types above are the normative contract. The internal structure of `spmc-bundle` and `cell-graph` is `object` at this boundary — the executor treats `cell-graph` as a sealed DAG it walks and `spmc-bundle` as a self-contained input. Their interior shapes are the producing framework's concern, not part of the crossing contract.

---

## Encoding

**The contract is the field set and its meaning, not a wire format.** This document defines *what* a WorkUnit carries and what each field means; it does not mandate a serialization. A producing framework whose WorkUnit is graph-shaped and one whose WorkUnit is flat records both conform, so long as every field above is present with its declared meaning. Mandating one encoding would force every executor to adopt the producer's internal representation — the coupling this tier exists to prevent.

An example encoding is provided — [`examples/work-unit.example.jsonld`](examples/work-unit.example.jsonld) — as **JSON-LD**, because the reference producer's WorkUnit is a projection of an RDF graph and JSON-LD is its natural serialization. It is *one conformant encoding*, illustrative only. It is not the contract, and a framework that emits the same fields as plain JSON, protobuf, or anything else is equally conformant.

### Machine-checkable schemas

For validation, the contract ships **normative schemas** — one per supported wire encoding — under [`schemas/`](../schemas/): a JSON Schema ([`work-unit.schema.json`](../schemas/work-unit.schema.json)) and SHACL shapes ([`work-unit.shacl.ttl`](../schemas/work-unit.shacl.ttl)). Both are normative and are held equivalent by a [shared test-vector suite](../schemas/test-vectors/work-unit.vectors.json): a change that made them disagree is a contract-incoherence failure. They pin the **envelope fully** and the **interiors only to the depth the foundation requires** (all four SPMC axes; Model as a full binding; Schema with its shape-language; `cell-graph` as a ≥1-cell DAG with no cross-unit edges) — nothing framework-specific. See [`schemas/README.md`](../schemas/README.md).

### Note on `bundle-hash` and canonicalization

`bundle-hash` is only an identity if the serialization it hashes is deterministic. A graph-shaped bundle in particular has many syntactic serializations of the same logical content, so the hash must be taken over a **canonical form** (for the example's RDF bundle, an RDF dataset canonicalization such as URDNA2015 over N-Quads; the example's `context.bundle-form-profile` names the profile in use).

This contract requires that **each producer hashes over a canonical form it declares** (so that `bundle-hash` is a stable identity *within* that producer and reproducible for audit). It does **not** currently define a single cross-producer canonicalization — two producers using different canonical forms will compute different hashes for the same logical bundle. Cross-producer hash comparability is therefore **not** guaranteed by this version of the contract; it is a known boundary, reserved for a future RFC should a use case require one executor to recognize bundles from two different producers as identical. Within a single producer/executor pairing — the v0 case — a declared canonical form is sufficient, because the hash the executor echoes in the [VerdictEvent](verdict-event.md) only needs to match the one the producer emitted.

---

## Constraints the emitter MUST honor (checked before emit)

1. **The SPMC bundle is fully resolved.** No element requires a callback into the producer to read. If the executor would ever need to fetch context mid-run, the unit is not frozen and MUST NOT be emitted. (Foundation: Tools — knowledge enters at the frozen boundary, never live.)
2. **Homogeneity holds.** Every cell in `cell-graph` requires the single `tier`. A heterogeneous unit is a decomposition defect and fails dispatch. This check lives on the **specification side** — a malformed decomposition is a spec defect, not a runtime condition.
3. **`bundle-hash` is the hash of `spmc-bundle` as emitted.** Identity and body agree at emit time.
4. **The unit is executable, not merely well-formed.** Every cell carries its prompt content and shape document inline, every `context-refs` id resolves in the unit's pool, and every cell declares its output artifact. A unit an executor cannot run without further input is invalid regardless of structural validity.
5. **The destination is declared.** `artifact-delivery` states where produced work lands: `inline` (artifacts by value in the VerdictEvent — the seam stays store-free) or `repository` (a declared git repository; `file:///` for local development, remote for production). The seam forbids **undeclared** destinations; a declared repository is a transport choice, not a hidden store. In repository mode the resulting commit SHA *is* the content hash over the produced tree, so provenance is preserved with no payload — the VerdictEvent carries status and refs only.
6. **The integration method is contract material.** `push-branch` vs `pull-request` (and the target ref) travel in the unit because the producer must know what kind of ref to expect back to reconcile deliverable-done. How the executor isolates concurrent runs against one repository — worktrees, separate clones — is executor-internal and deliberately absent from the contract.
7. **No credential material, by design.** The WorkUnit is frozen, content-hashed, stored, and re-emitted on re-dispatch; a token inline would bake a secret into an immutable, logged artifact. Repository access is executor-side configuration governed by the Execution Contract's credential discipline (work-unit-scoped, short-lived, exchanged at the boundary, never standing). Opening a pull request is likewise a declared executor **capability** (a forge API call), not something the unit grants.

An emitter that cannot satisfy all three has not produced a valid WorkUnit.

## What the SPMC bundle must satisfy

`spmc-bundle` is a frozen SPMC bundle in the sense the foundation's Specification Framework defines, including the **axis-precision** requirement (foundation RFC 0002): each axis is pinned to the precision at which it affects output. In particular the Model axis is pinned as a **binding** (served precision and invocation parameters, not a bare name) and the Schema axis pins its **shape language**. A bundle that pins only labels is not frozen for the purpose of this contract, because the verdict it produces would not be attributable to an immutable input.

---

## Note on by-value + hash

The bundle travels bodily, so a single-box executor needs no shared store. `bundle-hash` is nonetheless always present, because the [VerdictEvent](verdict-event.md) needs it and because it is the unit's identity.

This makes a future migration to **by-reference additive, not breaking**: move the bundle body into a content-addressed store, leave the hash in the unit, and federation of many executors pulling one frozen bundle becomes possible without a schema change. By-value is correct for a single executor; the hash keeps the door open. By-reference transport is **not** specified by this contract — it is a reserved, additive future direction.

## Re-dispatch

On a rejecting or escalating verdict whose ladder is not exhausted, the producer re-runs dispatch for the unit with `ladder-position` advanced — producing a new WorkUnit (new run, **same `unit-ref`**, **same `bundle-hash`** if the bundle is unchanged). Escalation is unit-atomic: the whole cell-graph re-runs at the higher tier. The executor never re-dispatches itself; it only emits the verdict that prompts a consumer to.

---

## References

- Foundation — [Specification Framework](https://github.com/Hafeok/ai-development-foundations/blob/main/foundations/01-specification-framework.md): one SPMC bundle per discrete work-unit; axis precision (RFC 0002).
- Foundation — [Execution Contract](https://github.com/Hafeok/ai-development-foundations/blob/main/foundations/02-execution-contract.md): the Input Contract (frozen, bounded); Tools (knowledge enters at the frozen boundary).
- Foundation — [RFC 0001](https://github.com/Hafeok/ai-development-foundations/blob/main/rfcs/0001-seam-ownership.md): producer-owns; this contract's shape is authored by the specification pillar.
- [VerdictEvent](verdict-event.md) — the return contract that closes the loop on a WorkUnit.
