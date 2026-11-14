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
- [ ] U04 full pipeline run (in progress, job bash-8ceeed0af55d45ac) -> inspect
      every phase artifact when it lands
- [ ] U05 fix whatever U04 reveals
- [ ] U06 ledger: first real entry from U04 findings
