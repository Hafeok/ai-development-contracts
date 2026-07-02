# Conformance

Two sides, two checklists. A framework declares against whichever side of the seam it sits on. A tool that does both (produces and executes) declares both.

| Side | Who | Checklist |
|------|-----|-----------|
| **Producer** | specification frameworks | [producer-conformance.md](producer-conformance.md) |
| **Consumer** | execution frameworks | [consumer-conformance.md](consumer-conformance.md) |

## Self-declared, as in the foundation

There is no central certifier. You check your framework against the relevant side, and declare it in **your own** framework's conformance statement — the same one that declares [foundation](https://github.com/Hafeok/ai-development-foundations/tree/main/conformance) conformance. Add a section stating:

- which side you conform to (producer / consumer / both),
- the **contracts version** you checked against,
- where in your framework each obligation is met.

The two declarations compose: foundation conformance says your framework honors the pillar definitions; contracts conformance says it speaks the concrete wire schemas. A framework listed in the foundation registry can note its contracts conformance in the same entry.

## The pairing guarantee

If a specification framework passes the producer checklist and an execution framework passes the consumer checklist, they interoperate — the producer emits WorkUnits the consumer accepts, and the consumer emits VerdictEvents the producer reconciles — **without either having been built against the other.** That is the swappability the whole tier exists to provide.
