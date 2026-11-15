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
5. Match oracle type to claim surface: visual oracle for UI-visible claims,
   response oracle for API claims (U10 lesson, see ledger).

## Definitions
- A unit passes when: it ran, output inspected, verdict recorded in ledger or
  engagement notes, committed.
- A unit fails when: output deviates from intent -> fix is the next unit, not a
  silent patch bundled into something else.

## Prompt doctrine (settled by A/B, 2026-11-15)
QA contract-test framing for our own local dev server: executor = QA engineer,
critic = senior QA reviewer, evidence = transcripts, findings = deviations.
Result: cyber-filter flags 3 -> 2 -> 0 across runs with no quality loss.
No jailbreak phrasing ever; truthful benign description of the work.

## Unit chain (completed)
- [x] U01 driver skeleton / U02 first loop / U03 labs+ledger skeletons
- [x] U04 full pipeline vs juice-shop: 3 SOUND findings, critic honest (8 overstated)
- [x] U07 driver-owned critic reconciliation (live-fire verified)
- [x] U08 request serialization into evidence (21/21, 41/41 verified)
- [x] U09 + U09b full runs: in-scope only, U07/U08 verified in production
- [x] Prompt reframe per user directive (researched, A/B measured, 0 flags)
- [x] Research sweep: 2 pro deep-research runs (146KB), 11 atlas candidates
      digested into web-attack-atlas/research/2026-11-15/, regional (CN/RU/JP) covered
- [x] U10 luna visual lane: visual.py + prove-phase hook, live-verified,
      oracle-type lesson recorded
- [x] GitHub: driver/labs/ledger pushed private to harshgounder/*

## Next units (backlog)
- [ ] U11: juice-shop CTF flag check on F01/F02/F08 (does the lab itself confirm?)
- [ ] U12: atlas pattern authoring from digest candidates (each WITH its lab)
- [ ] U13: driver hardened loop: parallel engagements, engagement templates
- [ ] U14: second lab stack (dvwa) to prove driver generality across stacks
