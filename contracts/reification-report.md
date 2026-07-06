# Contract: ReificationReport

> **Direction:** interface → event stream
> **Transport:** by event — fire-and-forget; the builder emits and is done, with no knowledge of who listens.
> **Self-describing:** reconcilable by a consumer that never observed the emission; attributable to its immutable input by `intent-hash`.
> **Status:** normative.

The Reification seam's return artifact: what was built, what could not honestly be built, and which obligations were discharged. The structural twin of the Build seam's VerdictEvent.

---

## Schema

```
ReificationReport
  report-id         : string     # unique per emitted report.
  emitted-at        : timestamp  # when the interface side emitted.
  intent-ref        : string     # echoes the UIIntent.
  intent-hash       : string     # the exact intent this report was built against.
                                 # Closes the loop; provenance is reproducible.
  reified           : array      # per (aio, context): the CIO it was realised as.
                                 # The positive coverage.
  unreifiable       : array      # per (aio, context) that could NOT honestly be
                                 # realised: { aio, context, reason } — reason
                                 # REQUIRED. A RECORDED gap, never a silent omission.
  criteria-verdicts : array      # per ingested WCAG criterion:
                                 # { criterion, verdict: discharged|not-discharged,
                                 #   basis }
  contexts-covered  : array      # per declared context: { context,
                                 #   status: covered|uncovered }
  verdict           : enum       # built | partial | rejected
                                 #   built    = every AIO reified, every context
                                 #              covered, every criterion discharged
                                 #              (schema-enforced: unreifiable empty,
                                 #              no not-discharged, no uncovered)
                                 #   partial  = some declared unreifiable/uncovered
                                 #   rejected = no reifiable path at all
                                 #              (schema-enforced: reified empty)
  builder-extension : object?    # THE ONE OPAQUE SLOT. Interface-framework-specific
                                 # evidence (component tree, token bindings, motion
                                 # specs). A consumer may ignore it. `kind` rec.
```

## Consumer obligations (the specification framework as canonical subscriber)

- **Reconcile, don't poll-and-block.** The spec side's screen-seam verification becomes a **verdict over this report**: every emitted AIO appears in `reified` or in `unreifiable`-with-reason; every context in `contexts-covered`; every criterion in `criteria-verdicts`. A cross-seam check, not an internal hand-wave.
- **`unreifiable` is a finding to adjudicate, not an error to swallow.** A recorded pair may be waived by the spec author, or may indict the UI-intent (the context should not have been demanded). The contract surfaces it; the spec side decides.
- **Attributability.** Every report ties to an immutable `intent-hash`.

## The verdict vocabulary is seam-local

`built | partial | rejected` is this seam's vocabulary, not the Build seam's. `partial` exists here because reification is legitimately divisible (a TUI context may be honestly uncoverable while GUI succeeds); a WorkUnit run is not. A `not-admitted` analog and a builder capability manifest (which AIO vocabularies and contexts a builder covers, matched pre-emission) are a natural future addition per the seam pattern — reserved, not yet specified.

## References

- [UIIntent](ui-intent.md) — the inbound contract this report closes.
- Foundation — [RFC 0004](https://github.com/Hafeok/ai-development-foundations/blob/main/rfcs/0004-seam-pattern.md): the seam pattern.
