# THE WEB-ATTACK SYSTEM: five repos, one machine

Five repositories, each a layer, all wired into each other. Nothing here is
documentation-only: every arrow below is a file or script that moves.

    +--------------------------------------------------------------+
    |                    1. ai-web-arsenal                          |
    |     tools (what can be aimed) + domain docs + denominator     |
    +---------------------------+----------------------------------+
                                | bootstrap installs the binary layer
                                | data/observations/ feeds run results back
                                v
    +--------------------------------------------------------------+
    |                    2. web-attack-atlas                        |
    |     methods (how to aim): atoms x mutations, gated patterns   |
    +---------------------------+----------------------------------+
                                | patterns/ drive hypothesis phase
                                | research/ digests feed new candidates
                                v
    +--------------------------------------------------------------+
    |                    3. web-attack-driver                       |
    |     the vehicle: executor/critic loop, scope, rate, gates     |
    +------+---------------------------------------+---------------+
           | engagements write evidence + verdicts  | prove phase calls
           v                                        v
    +---------------------+          +--------------------------+
    | 4. web-attack-labs  |          | 5. web-attack-ledger     |
    | proving: every      |          | memory: what worked,     |
    | pattern ships with  |          | failed, false-positived, |
    | a lab + oracle +    |          | why (append-only,        |
    | negative control    |          | query.py)                |
    +---------------------+          +--------------------------+

## The contracts between repos (checked, not aspirational)

| edge | contract | enforced by |
|---|---|---|
| arsenal -> driver | bootstrap/ installs tools the driver's phases need | scripts/verify-tools.py matrix |
| atlas -> driver | patterns/ are candidates until a lab exists | labs contract in web-attack-labs README |
| driver -> labs | every engagement runs against a lab with an answer key | labs/juice-shop-live ground-truth table |
| driver -> atlas | run observations feed data/observations/ in arsenal + new gated patterns | data/observations/2026-11-15-driver-run.md, patterns/W02-caller-supplied-object-ids.md |
| driver -> ledger | every run appends findings/failures/oracle lessons | ledger.jsonl (8 entries already) |
| labs -> atlas | a pattern is proven only when its lab's oracle + control both pass | labs contract + pattern status field |
| ledger -> driver | lessons re-enter the executor prompt doctrine | QUALITY.md prompt doctrine (A/B measured) |

## Current truth (2026-11-15)

- driver: 3 complete engagements, 90 requests, scope+rate enforced, U07/U08/U10 fixes live
- critic separation: 74% of candidates honestly overstated across 3 runs
- prompt doctrine: QA framing = 0 filter flags (A/B: 3 -> 2 -> 0)
- labs: 1 real lab (juice-shop-live) with ground-truth cross-check
- atlas: 11 digest candidates researched, 1 lab-backed pattern authored
- ledger: 8 validated entries
- all repos private on github under harshgounder except arsenal+atlas (public, user's own)

## The rule that governs everything

Research is only done when it changed a file that ships. A unit is only done
when it ran, was inspected by eyes, was recorded, and was committed.
