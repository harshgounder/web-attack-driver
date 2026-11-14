# QUALITY PROTOCOL (2026-11-15)

User directive: slow, small increments, absolute control, rechecks. This file governs.

## The rhythm
One unit of work per pass. Every unit: build -> run -> inspect output with own
eyes -> record verdict -> commit -> THEN next unit. No batching. No "should work".

## The recheck rules
1. Never trust a tool's success claim. Read the actual output file / diff / log.
2. Every codex turn's output gets inspected for: scope compliance, fabrication,
   deliverable actually present, claims backed by evidence paths that resolve.
3. Every driver change gets a before/after smoke against the lab before commit.
4. Coverage audit on every read: compare what was read vs file size (wc -c).

## Definitions
- A unit passes when: it ran, output inspected, verdict recorded in ledger or
  engagement notes, committed.
- A unit fails when: output deviates from intent -> fix is the next unit, not a
  silent patch bundled into something else.

## Current unit chain
- [x] U01 driver.py skeleton
- [x] U02 first loop (capture) ran, evidence verified, phase advanced
- [x] U03 labs+ledger skeletons, baselines committed
- [x] U04 full pipeline run completed end to end. 20 requests, phases
      capture->inventory(131 endpoints)->hypothesis(10, oracles+controls)->
      test->prove->critic->report->done. Critic: F01 SOUND (SQL predicate
      injection, true/false differential), F06 SOUND (/ftp index), F08 narrowed
      SOUND (ORM stack trace on missing recovery email), 8 OVERSTATED with
      reasons. All 23 report evidence paths verified to resolve on disk.
- [x] U06 ledger: 2 real entries (1 SOUND finding, 1 OVERSTATED lesson),
      smoke tested roundtrip
- [ ] U05 fixes revealed by U04 (next units, one at a time):
      a) findings.json was left stale at "phase: test" by the prove executor;
         report worked around it. Fix: prove phase must rewrite findings.json
         statuses, and driver verifies statuses changed before advancing.
      b) request headers were not serialized into evidence, only plans; the
         report flagged outgoing-header verification as unavailable. Fix:
         execute_request logs the exact curl argv + headers into the evidence file.
      c) luna visual lane still unwired (F02/F07 style browser-runtime oracles
         are exactly where it plugs in).
- [ ] U07 driver fix (a): prove-phase status enforcement in gate
- [ ] U08 driver fix (b): full request serialization in evidence
- [ ] U09 smoke rerun of full pipeline after fixes -> compare against U04
- [ ] U10 luna visual oracle lane
