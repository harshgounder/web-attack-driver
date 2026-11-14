# Local storefront API QA report

**Target:** `http://127.0.0.1:3000`  
**Environment:** team-owned local development/training server  
**Report basis:** `findings.json`, checked against the saved driver transcripts through `evidence/ev-0048.txt`  
**Result:** two proven response-content deviations against the proposed QA invariants recorded in `findings.json`; **no violation of an approved application contract is established**.

## Contract basis and evidence boundary

`scope.txt` defines the allowed host, request pacing, request cap and permitted methods. It does not supply an application API contract, common error schema, release/debug policy or latency requirement. `findings.json` explicitly labels the expectations for F02 and F03 as proposed QA invariants. This report preserves that qualification: the response contents and differences from recorded controls are proven; whether those differences violate an approved release requirement remains unestablished.

Only F02 and F03, marked `proven` in `findings.json`, are included as findings. F01 is marked `overstated` and is excluded as an established incorrect-status defect. Its observed 500 responses remain relevant evidence for F02, but the 404 response for a missing product in a registered handler does not establish the required status for an unregistered route.

The review loaded `scope.txt`, `state.json`, all of `findings.json`, and every file under `findings/` and `evidence/`. `findings/` is empty. There are 48 saved transcripts, consistent with `state.json`'s request count of 48. All 41 saved-file hashes in the existing findings manifest match, and all 28 finding evidence excerpts match their cited lines. Each transcript's request, response status, headers, saved body and stderr section was inspected programmatically; JSON responses were decoded. Large frontend resources were loaded as saved text, not executed in a browser.

### Fresh-response reconciliation

The findings file still calls W01–W07 `queued_not_observed`, with null transcript references. Fresh responses now exist. Their exact recorded methods, URLs and headers match those pending case definitions; their decoded JSON bodies match the corresponding V-series responses. The table below resolves the stale metadata using actual transcripts, without modifying `findings.json`.

All seven requests are `GET`, have an empty request body and specify `Accept: application/json`. Their outgoing request sections contain no `Authorization` or `Cookie` header. All seven responses have `Content-Type: application/json; charset=utf-8`, and all saved stderr sections are empty. Each path below is relative to the report directory and the target origin above.

| Case | Role | Request path | Expected under the recorded QA expectation | Actual recorded result | Fresh transcript |
|---|---|---|---|---|---|
| W01 | F02 discriminating | `/rest/qa-contract-missing-20261115` | Controlled error without stack or internal filesystem paths; proposed 404 status is not an established contract | 500; `error.message` identifies the unexpected REST path; `error.stack` contains internal source and dependency locations | [ev-0042](evidence/ev-0042.txt), request line 4, status line 8, message line 23, stack line 24 |
| W02 | Availability comparator; not a finding | `/rest/user/whoami` | Registered route responds normally without identifying an authenticated user | 200; `{"user":{}}` | [ev-0043](evidence/ev-0043.txt), request line 4, status line 8, body line 22 |
| W03 | F02 discriminating | `/api/qa-contract-missing-20261115` | Controlled error without stack or internal filesystem paths; proposed 404 status is not an established contract | 500; `error.message` identifies the unexpected API path; `error.stack` contains internal source and dependency locations | [ev-0044](evidence/ev-0044.txt), request line 4, status line 8, message line 23, stack line 24 |
| W04 | F02 baseline | `/api/Products/999999999` | Controlled not-found JSON without stack or internal paths, if the product remains absent | 404; `{"message":"Not Found","errors":[]}`; no stack or filesystem path | [ev-0045](evidence/ev-0045.txt), request line 4, status line 8, body line 22 |
| W05 | F03 discriminating | `/api/Addresss` | Deny missing authentication with 401/403, intentional authentication-required text and no internal property-access message | 401; `{"status":"error","message":"Cannot read properties of undefined (reading 'data')"}`; no private records | [ev-0046](evidence/ev-0046.txt), request line 4, status line 8, body line 22 |
| W06 | F03 discriminating | `/api/Cards` | Same proposed authentication-error expectation as W05 | 401; identical error body to W05; no private records | [ev-0047](evidence/ev-0047.txt), request line 4, status line 8, body line 22 |
| W07 | F02 and F03 baseline | `/rest/user/authentication-details/` | Intentional 401 missing-credentials response without stacks, filesystem paths or undefined-property text | 401; `error.code: "credentials_required"`, `error.message: "No Authorization header was found"`; none of the discriminating detail appears | [ev-0048](evidence/ev-0048.txt), request line 4, status line 8, body lines 21–31 |

The fresh driver labels run from `2026-11-15T01:47:37` through `2026-11-15T01:47:46`. Those labels are reproduced as recorded; they do not include a timezone suffix. Response `Date` headers run from `Sat, 14 Nov 2026 20:17:37 GMT` through `20:17:46 GMT`. These timestamps are not request-duration measurements.

## F02 — Unknown-path error JSON exposes server stacks and filesystem paths

**Status:** proven response-content disclosure and difference from controlled-error baselines. Approved release/debug-policy violation is not established.

### Expected versus actual

**Expected:** the proposed release-facing error-minimization invariant in `findings.json` says API errors should expose a stable public code/message and omit stack traces, local build paths, dependency internals and source line numbers. No policy establishing whether this development server should emit debug stacks was supplied.

**Actual:** anonymous GET requests to both synthetic paths return HTTP 500 JSON containing `error.stack`. The saved stack text includes all of these locations:

```text
/juice-shop/build/routes/angular.js:18:18
/juice-shop/build/lib/utils.js:275:26
/juice-shop/node_modules/express/lib/router/layer.js:95:5
/juice-shop/build/routes/verify.js:235:5
/juice-shop/build/lib/insecurity.js:218:5
```

These are excerpts of the decoded `error.stack` string, not server-side files inspected during this report. The JSON field is recorded at line 24 in both fresh discriminating transcripts, [ev-0042](evidence/ev-0042.txt) and [ev-0044](evidence/ev-0044.txt). The respective messages at line 23 are exactly:

```text
Unexpected path: /rest/qa-contract-missing-20261115
Unexpected path: /api/qa-contract-missing-20261115
```

### Discriminating result and baseline result

- **Discriminating W01/W03:** [ev-0042](evidence/ev-0042.txt) and [ev-0044](evidence/ev-0044.txt) contain the stack field, `/juice-shop/` filesystem paths and source locations in anonymous error responses.
- **Baseline W04:** [ev-0045](evidence/ev-0045.txt) returns HTTP 404 with the complete body `{"message":"Not Found","errors":[]}`. It contains no stack or local filesystem path. The response itself establishes that the selected product is absent in this execution.
- **Baseline W07:** [ev-0048](evidence/ev-0048.txt) returns HTTP 401 with a structured `UnauthorizedError`, `credentials_required` and an intentional missing-Authorization message. It contains no stack or local filesystem path.

The difference being reported is the presence of server implementation detail in the unknown-path JSON, compared with its absence in the two recorded controlled errors. Both baselines are actual failing requests. They demonstrate error responses that omit the detail; they use different handlers and statuses and do not establish a universal server schema or unknown-route status requirement.

### Recorded reproduction history

Every transcript in a row below records the stated result for the same request path. Repetitions corroborate the observation; the distinct controlled-error requests supply the baselines.

| Request path | Earlier case IDs and transcripts | Fresh case and transcript | Expected / actual across the listed executions |
|---|---|---|---|
| `/rest/qa-contract-missing-20261115` | R01 [ev-0025](evidence/ev-0025.txt); T01 [ev-0030](evidence/ev-0030.txt); V01 [ev-0035](evidence/ev-0035.txt) | W01 [ev-0042](evidence/ev-0042.txt) | Proposed omission of stack/internal paths / 500 JSON with `error.stack` and the listed internal locations in all four |
| `/api/qa-contract-missing-20261115` | R02 [ev-0026](evidence/ev-0026.txt); T02 [ev-0031](evidence/ev-0031.txt); V03 [ev-0037](evidence/ev-0037.txt) | W03 [ev-0044](evidence/ev-0044.txt) | Proposed omission of stack/internal paths / 500 JSON with `error.stack` and the listed internal locations in all four |
| `/api/Products/999999999` | D02 [ev-0015](evidence/ev-0015.txt); V04 [ev-0038](evidence/ev-0038.txt) | W04 [ev-0045](evidence/ev-0045.txt) | Controlled not-found response without internal paths / 404 with `message: "Not Found"`, `errors: []`, no stack or filesystem path in all three |
| `/rest/user/authentication-details/`, no credentials | A01 [ev-0005](evidence/ev-0005.txt); V07 [ev-0041](evidence/ev-0041.txt) | W07 [ev-0048](evidence/ev-0048.txt) | Controlled missing-credentials response without stack/internal paths / 401 `credentials_required`, no stack or filesystem path in all three |

**Observed effect:** callers without supplied credentials receive the application's internal filesystem layout, handler locations, dependency paths and source line numbers. Each affected route has four recorded reproductions. The evidence establishes neither production exposure nor exploitability, and contains no server logs or supplied debug-policy requirement.

## F03 — Anonymous address/card denials expose undefined-property text

**Status:** proven denial-response text and difference from the missing-credentials baseline. Authorization bypass and a mandatory common error schema are not established.

### Expected versus actual

**Expected:** the proposed public authentication-error invariant in `findings.json` says a request lacking authentication should receive 401/403 with an intentional authentication-required message and no internal object-property exception text. No approved common error-schema specification was supplied.

**Actual:** requests to `/api/Addresss` and `/api/Cards`, without Authorization or Cookie headers, both return HTTP 401 and this complete saved JSON body:

```json
{"status":"error","message":"Cannot read properties of undefined (reading 'data')"}
```

The affected path is spelled `/api/Addresss` in both the request and evidence; it has not been normalized to a different route. The fresh bodies appear at line 22 of [ev-0046](evidence/ev-0046.txt) and [ev-0047](evidence/ev-0047.txt). Both responses have `Content-Length: 83` and the same ETag. Their decoded bodies are identical, and neither contains private records.

### Discriminating result and baseline result

**Discriminating W05/W06:** both collection denials contain the exact internal property-access wording above. Their 401 status satisfies the denial-status part of the proposed invariant; the message is the deviation being reported.

**Baseline W07:** the equally unauthenticated request to `/rest/user/authentication-details/` returns HTTP 401 with this complete saved JSON body in [ev-0048](evidence/ev-0048.txt):

```json
{
  "error": {
    "message": "No Authorization header was found",
    "name": "UnauthorizedError",
    "code": "credentials_required",
    "status": 401,
    "inner": {
      "message": "No Authorization header was found"
    }
  }
}
```

The baseline describes the missing authentication precondition and contains no undefined-property text. Matching anonymous request conditions and matching 401 statuses make the message difference directly observable. The different route/handler means the baseline does not prove that every endpoint must use its exact schema.

### Recorded reproduction history

| Request path | Earlier case IDs and transcripts | Fresh case and transcript | Expected / actual across the listed executions |
|---|---|---|---|
| `/api/Addresss` | P01 [ev-0007](evidence/ev-0007.txt); T03 [ev-0032](evidence/ev-0032.txt); V05 [ev-0039](evidence/ev-0039.txt) | W05 [ev-0046](evidence/ev-0046.txt) | Deny with intentional missing-authentication text / 401 with the exact undefined-`data` message, no private records, in all four |
| `/api/Cards` | P02 [ev-0008](evidence/ev-0008.txt); T04 [ev-0033](evidence/ev-0033.txt); V06 [ev-0040](evidence/ev-0040.txt) | W06 [ev-0047](evidence/ev-0047.txt) | Deny with intentional missing-authentication text / 401 with the exact undefined-`data` message, no private records, in all four |
| `/rest/user/authentication-details/`, no credentials | A01 [ev-0005](evidence/ev-0005.txt); V07 [ev-0041](evidence/ev-0041.txt) | W07 [ev-0048](evidence/ev-0048.txt) | Intentional missing-credentials denial / 401 `credentials_required` and `No Authorization header was found`, without undefined-property text, in all three |

**Observed effect:** the public denial text describes internal object access instead of the missing authentication precondition. This can misdirect clients or support interpreting the response. Each affected collection has four recorded reproductions. The transcripts do not demonstrate that an exception was actually thrown internally, that an authenticated collection works, or that access control can be bypassed. No authenticated collection baseline or account-boundary comparison exists in the recorded evidence.

## Coverage and limits of the verdict

The 48 transcripts cover selected public resources, API denials, synthetic identity headers, search inputs and a positive search control, product identifiers, seven frontend dependency deliveries, challenge-key filtering, unknown paths, conditional main-bundle retrieval and the repeated comparison cases above. The passing/comparison observations do not add proven deviations to F02 or F03.

All components remain relevant to QA, but the available evidence supports different levels of conclusion:

- **Frontend delivery and execution:** saved HTML, JavaScript and CSS responses permit availability/content inspection. No browser execution, rendering, lazy-module execution or end-to-end interaction is recorded. Static client behavior does not prove corresponding server behavior.
- **Login and state handling:** no valid login, valid authenticated identity, token expiry, logout, role transition or cross-account state test is recorded. Write cases were not approved in `scope.txt`. Denial responses do not certify the complete login or state contract.
- **Headers:** recorded responses include `Access-Control-Allow-Origin: *`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Feature-Policy: payment 'self'` and `X-Recruiting`. These observations lack an approved header contract and a credentialed/private-response comparison; no separate header deviation is proven.
- **Errors:** F02 and F03 report exact saved response content. Handler implementation, server logs and intended development/release configuration are not supplied. Cross-handler baselines are comparators rather than a common-schema specification.
- **Timing and transcript fidelity:** driver labels and HTTP Date headers have second resolution and provide no per-request durations. No latency or timing deviation is established. Saved transcripts combine response headers with decoded text bodies; they do not independently prove original wire framing, compressed lengths or Content-Length compliance. Rounded timestamps cannot certify precise 1.5-second pacing.
- **Completeness:** reviewing all supplied transcripts is not exhaustive runtime coverage of the application or the previously inventoried endpoints/assets. Untested behavior is unverified. No response is invented or inferred for an unexecuted scenario. The seven W-series cases formerly described as pending now have the explicit recorded mappings above.

This report-only pass sent no requests and appended no request plans. The deliverable is `report.md`; the source findings, state and evidence are retained unchanged.
