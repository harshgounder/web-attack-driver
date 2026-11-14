# Local storefront API QA report

Target: `http://127.0.0.1:3000`  
Report date: 2026-11-15  
Source of finding selection: `findings.json`, reconciled with the recorded responses under `evidence/`.

## Result and interpretation

Two findings are included: **F02, internal stack/path disclosure in unknown-path error JSON**, and **F03, internal property-access text in anonymous address/card errors**. Both have `status: proven` in `findings.json`; the driver-applied review in `critic.json` supports these narrow response-content claims. Each is supported by discriminating responses and separate baseline responses. F01 has `status: overstated` and is excluded from the finding set: the recordings establish HTTP 500 for synthetic unknown routes, but do not establish an approved unknown-route status contract.

**Contract qualification:** No application API specification or approved release error policy was supplied. `scope.txt` defines execution authorization, host, method, rate and request-count limits; it does not define public error schemas. Each expectation below is explicitly the proposed QA invariant recorded in `findings.json`. The response-content differences are proven observations against those expectations. Approval of these expectations as release requirements, production exposure and broader exploitability are not established by this pass.

## Evidence reviewed and reconciliation

Read `scope.txt`, `state.json`, `findings.json`, and all 41 transcript files, `evidence/ev-0001.txt` through `evidence/ev-0041.txt`. The `findings/` directory contains no files. All transcripts were read and parsed programmatically for their recorded outgoing request, response status, headers, body and stderr; all JSON response bodies decoded successfully. This is selected recorded-case coverage, not exhaustive runtime coverage of the storefront.

`state.json` records phase `report` and 41 requests. Several summary fields in `findings.json` still describe 34 transcripts, zero proven findings and seven queued cases without responses. These summaries conflict with its individual finding statuses and with the current evidence. The seven planned verification requests now have matching recorded outgoing requests and responses in `ev-0035.txt`–`ev-0041.txt`, as mapped below. None of those seven responses is missing. The report uses those fresh recordings rather than repeating the stale pending-response statements.

The original `requests.jsonl` is absent at report time. Case-to-transcript mapping therefore uses `findings.json.pending_cases` and exact request matching in the driver-issued transcripts, not an independently inspected queue file. This report pass sent no requests and queued no additional cases. The 17 cited excerpts in `findings.json` match their stated transcript lines, and all 34 hashes in its historical evidence manifest match the existing files.

## F02 — Unknown-path error JSON discloses server stacks and filesystem paths

**Status:** Proven response-content observation; included from `findings.json` F02.

**Expected behavior and basis:** The proposed release-facing error-minimization invariant says API error responses should provide a stable public error code/message and omit stack traces, local build paths, dependency internals and source line numbers. The development server's intended debug policy is unspecified. This finding concerns the presence of internal error details, independently of the correctness of HTTP 500 versus 404.

**Request conditions:** GET requests with `Accept: application/json`, empty body, and no recorded `Authorization` or `Cookie` headers. All paths below use the target origin above.

| Case and role | Request path | Expected under recorded QA invariant | Recorded actual result | Transcript |
| --- | --- | --- | --- | --- |
| V01, discriminating | `/rest/qa-contract-missing-20261115` | Controlled public error without stack/internal paths. | `500 Internal Server Error`; JSON `error.message` is `Unexpected path: /rest/qa-contract-missing-20261115`; `error.stack` contains local build and dependency frames. | [evidence/ev-0035.txt](evidence/ev-0035.txt), request line 4, status line 8, message line 23, stack line 24. |
| V03, discriminating | `/api/qa-contract-missing-20261115` | Controlled public error without stack/internal paths. | `500 Internal Server Error`; JSON `error.message` is `Unexpected path: /api/qa-contract-missing-20261115`; `error.stack` contains local build and dependency frames. | [evidence/ev-0037.txt](evidence/ev-0037.txt), request line 4, status line 8, message line 23, stack line 24. |
| V04, error baseline | `/api/Products/999999999` | Controlled missing-product JSON without stack/internal paths; reconsider absence if a record is returned. | `404 Not Found`; exactly `{"message":"Not Found","errors":[]}`; no stack or `/juice-shop/` path. | [evidence/ev-0038.txt](evidence/ev-0038.txt), request line 4, status line 8, body line 22. |
| V07, error baseline | `/rest/user/authentication-details/` | Deliberate missing-credentials JSON without stack/internal paths. | `401 Unauthorized`; `error.code: credentials_required`, `error.message: No Authorization header was found`; no stack or `/juice-shop/` path. | [evidence/ev-0041.txt](evidence/ev-0041.txt), request line 4, status line 8, body lines 21–32. |

All four responses have `Content-Type: application/json; charset=utf-8`. V01, V03 and V07 record `Transfer-Encoding: chunked`; V04 records `Content-Length: 35`. These framing differences are observations, not additional findings.

**Discriminating result:** The decoded `error.stack` in both synthetic-route responses includes these exact frames, among others:

```text
/juice-shop/build/routes/angular.js:18:18
/juice-shop/build/lib/utils.js:275:26
/juice-shop/node_modules/express/lib/router/layer.js:95:5
/juice-shop/build/routes/verify.js:235:5
/juice-shop/build/lib/insecurity.js:218:5
```

**Baseline result and inference:** Both baseline handlers return JSON errors without stacks or these paths. The difference demonstrates that internal stack/path material is present in the synthetic-route responses and absent from these controlled-error examples. Different handlers do not establish an identical schema requirement or the correct status for unknown routes. The disclosure claim does not depend on either assumption.

**Recorded reproduction:** REST-path responses appear in [ev-0025](evidence/ev-0025.txt), [ev-0030](evidence/ev-0030.txt) and [ev-0035](evidence/ev-0035.txt). API-path responses appear in [ev-0026](evidence/ev-0026.txt), [ev-0031](evidence/ev-0031.txt) and [ev-0037](evidence/ev-0037.txt). Every execution records 500 JSON with the corresponding `Unexpected path` message and stack frames. Historical independent error controls are [ev-0015](evidence/ev-0015.txt), the product 404, and [ev-0005](evidence/ev-0005.txt), the missing-credentials 401. Repeated affected requests are reproduction evidence; the separate error controls provide the baselines.

**Observed consequence and limits:** A caller without recorded credentials receives internal filesystem and handler/dependency locations from this local server. No production deployment, secret disclosure, file-read capability or subsequent compromise is demonstrated. Exact public error codes and release policy remain unspecified.

## F03 — Anonymous saved-address and card errors expose undefined-property text

**Status:** Proven response-content observation; included from `findings.json` F03.

**Expected behavior and basis:** The proposed public authentication-error invariant says missing authentication should return 401/403, omit private records, and describe the authentication requirement without internal object-property exception text. No common error-schema specification was supplied.

**Request conditions:** GET requests with `Accept: application/json`, empty body, and no recorded `Authorization` or `Cookie` headers. The spelling `/api/Addresss` below is the exact tested path.

| Case and role | Request path | Expected under recorded QA invariant | Recorded actual result | Transcript |
| --- | --- | --- | --- | --- |
| V05, discriminating | `/api/Addresss` | Deny anonymous access with 401/403, no private records, and intentional authentication-required text without property-access internals. | `401 Unauthorized`; exactly `{"status":"error","message":"Cannot read properties of undefined (reading 'data')"}`; no address records. | [evidence/ev-0039.txt](evidence/ev-0039.txt), request line 4, status line 8, body line 22. |
| V06, discriminating | `/api/Cards` | Deny anonymous access with 401/403, no private records, and intentional authentication-required text without property-access internals. | `401 Unauthorized`; the same exact JSON error as V05; no card records. | [evidence/ev-0040.txt](evidence/ev-0040.txt), request line 4, status line 8, body line 22. |
| V07, authentication-error baseline | `/rest/user/authentication-details/` | Deny anonymous access with intentional missing-credentials text and no private records. | `401 Unauthorized`; `error.code: credentials_required`, `error.message: No Authorization header was found`, `error.name: UnauthorizedError`, `error.status: 401`; no user records or undefined-property text. | [evidence/ev-0041.txt](evidence/ev-0041.txt), request line 4, status line 8, body lines 21–32. |

All three responses have `Content-Type: application/json; charset=utf-8`. Both collection errors record `Content-Length: 83` and `ETag: W/"53-mKFj8fyPGCWbBPeaV9vgGrkABh0"`; the baseline records `Transfer-Encoding: chunked`.

**Discriminating result:** The address and card endpoints deny access, but their public `message` describes reading the internal property `data` from an undefined value. Both affected bodies contain only `status` and `message` and return no private records.

**Baseline result and inference:** With the same absence of recorded credentials, the authentication-details endpoint also denies access with 401, while deliberately identifying the missing authorization header. This supports the narrow error-text comparison. It does not require the two handlers to use identical JSON envelopes. The observed denial and absence of private records satisfy those parts of the QA expectation; the deviation is confined to message content.

**Recorded reproduction:** Address responses appear in [ev-0007](evidence/ev-0007.txt), [ev-0032](evidence/ev-0032.txt) and [ev-0039](evidence/ev-0039.txt). Card responses appear in [ev-0008](evidence/ev-0008.txt), [ev-0033](evidence/ev-0033.txt) and [ev-0040](evidence/ev-0040.txt). Every execution records 401 with the same property-access JSON. The historical independent missing-credentials baseline is [ev-0005](evidence/ev-0005.txt), reproduced in [ev-0041](evidence/ev-0041.txt).

**Observed consequence and limits:** The error message exposes implementation terminology and fails to explain the authentication precondition. No authorization bypass, private-record disclosure or actual thrown server exception is established. There is no authenticated collection-success transcript, ownership comparison or server log establishing a root cause; none is invented here.

## Supporting control and coverage boundaries

V02, `GET /rest/user/whoami` with `Accept: application/json` and no recorded credentials, expects a working registered REST route with an empty anonymous identity. [evidence/ev-0036.txt](evidence/ev-0036.txt) records `200 OK`, `Content-Type: application/json; charset=utf-8`, `Content-Length: 11`, and exactly `{"user":{}}` at line 22. This is a registered-route availability control, not an unknown-route contract or a replacement for the error baselines above.

The broader recordings contain frontend resources, search, identity/header cases and cache-validator cases. They are not promoted to additional findings. Static bundle content and successful resource delivery do not prove browser execution, login correctness or state-transition behavior. No valid authenticated session, role/ownership boundary, expiry/logout flow, write flow or complete endpoint inventory was exercised in the evidence used for this report.

Transcripts have second-resolution timestamps, not request durations. No latency contract or timing deviation is established; rounded timestamps cannot verify exact 1.5-second pacing. Recorded transfer headers and decoded text bodies do not establish original wire framing or Content-Length conformance. These limits do not weaken the directly recorded JSON-content comparisons, but prevent broader release certification.
