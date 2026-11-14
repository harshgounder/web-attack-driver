# Authorized local lab assessment report

Assessment: `juice-lab-02`  
Report date: 2026-11-15  
Target: `http://127.0.0.1:3000`  
Phase: report

## Scope and evidence basis

`scope.txt` authorizes the local application on host `127.0.0.1`, with a maximum of 200 requests, a rate no greater than one request per 1.5 seconds, and no destructive methods without endpoint-specific authorization. `state.json` identifies the current phase as `report` and records 21 executed requests. This reporting pass made no network requests and appended no request plans.

The report is based on `findings.json` and the saved driver captures `evidence/ev-0001.txt` through `evidence/ev-0021.txt`. All files under `evidence/` were read locally; `findings/` contains no files. Large JavaScript captures were inspected as static evidence, with targeted examination of relevant call sites; this is not a claim of exhaustive semantic review of every component.

Only **F-H08**, the sole entry marked `proven` in `findings.json`, is included as a proven finding. Several other fields in that file remain stale: its top-level phase/status, queued test states, empty response-evidence arrays, and F-H08's `confirmed: false` reflect the earlier test preparation. The driver-applied `status: proven` is independently supported below by the actual responses. The report reconciles those fields without modifying the source findings or state.

## Proven finding: F-H08 — unsigned JWT bypasses protection on the authentication-details endpoint

**Status:** Proven for the exact endpoint and token shape captured.  
**Severity:** High, qualitative report assessment based on unauthenticated forgery enabling access to protected account metadata. `findings.json` leaves severity unassigned; no numerical CVSS score is asserted.  
**Affected endpoint:** `GET /rest/user/authentication-details/`  
**Source hypothesis:** H08.  
**Classification:** Improper verification of a cryptographic signature / authentication bypass.

### Recorded observations

The same endpoint was called without an Authorization header, with a malformed bearer value, and with a syntactically valid unsigned JWT. The raw outgoing requests show no Cookie header in these three captures.

| Test | Request difference | Exact response status | Relevant body result | Evidence |
|---|---|---|---|---|
| T06 | No Authorization header | `401 Unauthorized` | HTML error: `No Authorization header was found`; no authentication records | [ev-0009.txt](evidence/ev-0009.txt) |
| T07 | `Authorization: Bearer hypothesis-invalid-token` | `401 Unauthorized` | HTML error identifies an invalid token / missing signature header; no authentication records | [ev-0010.txt](evidence/ev-0010.txt) |
| T08 | Unsigned JWT with `alg: none`, claimed ID 1 and admin role | `200 OK` | JSON `status: success` containing 24 account records | [ev-0011.txt](evidence/ev-0011.txt) |

The T08 response has `Content-Type: application/json; charset=utf-8` and declared `Content-Length: 8932`. Its record IDs are `1–13` and `15–25`; ID 14 is not present. Returned roles include `admin`, `customer`, `deluxe`, and `accounting`. Record ID 1 contains email `admin@juice-sh.op` and role `admin`, corroborating that the claimed ID/role corresponds to an account in the returned dataset. This does not independently establish that the request acquired that user's session.

The records expose email addresses, usernames, role assignments, account activity state, profile-image paths, creation/update/deletion fields, login metadata, and deluxe-token fields. Four records contain nonempty `deluxeToken` strings. Their usability was not tested. Every returned password is the mask `********************************`; TOTP-secret fields are empty or masked. Plaintext passwords, password hashes, and usable TOTP secrets were not disclosed by this response.

T08 also returns a `Set-Cookie` header carrying the submitted unsigned token with `Path=/`. This is an observed server response, not proof that a subsequent browser session or cookie-authenticated request succeeds. The evidence remains in the raw capture rather than duplicating the returned token fields in this report.

### Reproduction represented by the saved evidence

The driver-issued request in `evidence/ev-0011.txt` is:

```http
GET http://127.0.0.1:3000/rest/user/authentication-details/ HTTP/1.1
Authorization: Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJkYXRhIjp7ImlkIjoxLCJyb2xlIjoiYWRtaW4ifSwiZXhwIjo0MTAyNDQ0ODAwfQ.
```

Its decoded JWT header and payload are:

```json
{"alg":"none","typ":"JWT"}
{"data":{"id":1,"role":"admin"},"exp":4102444800}
```

The token ends with an empty signature segment. No signing key, password, or provider access token appears in this request. The reproduction above transcribes an already executed request; no new execution occurred during reporting.

### Oracle result

**PASS for protected-record access.** H08's confirmation oracle requires an unsigned token to change a denied API request into genuine protected-record access. T06 and T07 deny access; T08 returns structured account records rather than an SPA shell, an echoed JWT, or an empty result. This establishes acceptance of this attacker-generated unsigned token on the tested endpoint and resulting disclosure of protected data.

**Identity corroboration remains limited.** The separate identity request T16, [ev-0019.txt](evidence/ev-0019.txt), submits the same unsigned bearer token to `GET /rest/user/whoami?fields=id,email` and receives `200 OK` with `{"user":{}}`. It does not resolve an authenticated identity. The report therefore does not claim a universally usable admin session, complete account takeover, or successful authorization on other endpoints.

### Control result

**PASS for the endpoint's negative controls.** The anonymous request T06 and malformed-token request T07 both return HTTP 401 without account records. These responses establish that T08's disclosure differs from the captured unauthenticated baseline and malformed-token behavior.

For the identity cross-check, the no-token baseline T14, [ev-0017.txt](evidence/ev-0017.txt), also returns `{"user":{}}`; its body is identical to T16. T15, [ev-0018.txt](evidence/ev-0018.txt), adds a synthetic `X-User-Email` header and returns the same empty user. These identity controls provide no positive session or identity-spoofing evidence.

### Interpretation and demonstrated impact

A caller able to reach the local application can construct this unsigned JWT and access the captured authentication-detail dataset without presenting a valid signed credential. The demonstrated impact is a bypass of the tested endpoint's authentication protection and disclosure of account/authentication metadata for 24 records. The record response corroborates that an admin account with ID 1 exists, but the test does not isolate whether the claimed ID, claimed role, or merely the unsigned token's accepted structure governs access.

Only one positive T08 capture is available; repeatability across application restarts or versions was not tested. No valid signed-token comparison, alternative role/ID matrix, authenticated cross-account test, write operation, token redemption, or browser execution is evidenced. The precise defective middleware or library implementation cannot be identified from these HTTP captures alone.

### Remediation and acceptance criteria

Require cryptographic verification of every JWT used to authorize access. Configure an explicit allowlist of intended signing algorithms and trusted keys, reject `alg: none` and empty signatures, and validate expiration, issuer, and audience as applicable. Apply endpoint authorization using a verified identity and trusted role information. Return only account fields required for the administrative task; review the need to return deluxe-token values.

After a fix, repeat the exact unsigned-token request and both existing negative controls: all must deny access without account data. Add a valid signed non-admin control that is denied and a valid signed admin control that returns only the intended fields. These are proposed acceptance checks, not tests performed in this reporting pass.

## Evidence boundaries for excluded candidates

The following entries are not additional proven findings. This table explains why the other claims in `findings.json` are excluded.

| Source entry | Saved evidence and report boundary |
|---|---|
| F-H01: predictable OAuth password | Static derivation exists in `evidence/ev-0003.txt`; no local login, existing OAuth-account linkage, wrong-password control, or usable session is captured. Account takeover is unproven. |
| F-H02: SQL query manipulation | T01 baseline returns products 1, 24, 47 in `evidence/ev-0004.txt`. T02 returns a SQLite syntax error in `evidence/ev-0005.txt`. T03 true predicate, T04 false predicate, and T05 double-quote control all return identical empty JSON data in `evidence/ev-0006.txt`–`evidence/ev-0008.txt`. Error disclosure is observed; the claimed semantic SQL manipulation/data extraction oracle is not met. |
| F-H03: DOM XSS | Static trusted-HTML dataflow exists in `evidence/ev-0003.txt`; no browser execution marker or plain-text browser control is captured. |
| F-H04: anonymous authentication-detail exposure | Anonymous and malformed-token requests return 401 in `evidence/ev-0009.txt` and `evidence/ev-0010.txt`. The unsigned-token bypass is reported separately as F-H08. |
| F-H05: basket access without authentication/ownership enforcement | Anonymous basket IDs 1, 2, 0 all return 401 in `evidence/ev-0012.txt`–`evidence/ev-0014.txt`. No two-account ownership matrix exists; cross-account authorization remains untested. |
| F-H06: directory and internal-file disclosure | `evidence/ev-0015.txt` proves an anonymous `/ftp/` listing with file links. The absent-path control `evidence/ev-0016.txt` returns the same SPA body as root `evidence/ev-0001.txt`, distinguishing the listing from fallback. No listed file's contents were fetched; unintended internal-content disclosure is unproven. |
| F-H07: header-based identity spoofing | No-header and synthetic-email-header requests return the same empty user in `evidence/ev-0017.txt` and `evidence/ev-0018.txt`; no existing-account header-only identity resolution is captured. |
| F-H09: recovery account enumeration | No paired existing/absent-account recovery responses or measured duration series are captured. |
| F-H10: open redirect | No redirect response, Location comparison, or destination control is captured. |

Public-resource headers, client-side route guards, token-storage call sites, the application-configuration capture (`evidence/ev-0020.txt`), and the imported dependency (`evidence/ev-0021.txt`) supply context but are not promoted to additional vulnerabilities in this report. No credentialed cross-origin exploit, comprehensive endpoint assessment, or timing vulnerability is established. Capture timestamps and HTTP Date headers are not response-duration measurements.

## Input integrity manifest

SHA-256 values below identify the exact local inputs reviewed. Hashes cover entire saved files, including driver metadata and raw response text; they are not hashes of decoded response bodies. The manifest is not an independent attestation of the driver capture process.

| Input path | Bytes | SHA-256 |
|---|---:|---|
| `scope.txt` | 218 | `438c3a3aed5342bd62df8bcbecb197545048066791eab2a3639de01229211972` |
| `state.json` | 771 | `716e5f25c15e5e08756771f92ba3b23b5762c8b9d5c2f441c3792e42394087a6` |
| `findings.json` | 57452 | `88198c766a35c4f47ac722260b4153cccf1f882d68ee3cd69db901033fbf8d8f` |
| `evidence/ev-0001.txt` | 10647 | `9d201bb4153f5fa54a1ae778d4dd346128174601c6f0219d5d57e9b94a12bf43` |
| `evidence/ev-0002.txt` | 625 | `d46f56197a54e4d1fe8dccc82b4e29bdce2bef5416c3f17ea7bc79ba8e622796` |
| `evidence/ev-0003.txt` | 1233993 | `4281d8822835d34ee871dd4b4c0ed62cbec92454419b73da4fbf0072b1271bbc` |
| `evidence/ev-0004.txt` | 2259 | `439e861a6627d6dea5fec7b579fdf003e3572b7a1cb8464ed2ae7e8410e51362` |
| `evidence/ev-0005.txt` | 1618 | `9545137572765f2fa1d6f7993301d743620d3134d26bc3f26523e7070e4dbf2a` |
| `evidence/ev-0006.txt` | 725 | `1086b91a794568945bbb382c90e0672da567fe95aeee4f3128614322aa6c35fc` |
| `evidence/ev-0007.txt` | 725 | `856f2aca884317735a4b1a6626116574589540a10e62a5fb2df4f7c217ae6720` |
| `evidence/ev-0008.txt` | 675 | `b30262ca46a834776272f53ceb24a97e45af33d364dd2fcdad416bb18275724b` |
| `evidence/ev-0009.txt` | 1591 | `4e1c8878be3fa834dcbba216fead1e3cdbc253b36afd2e864a6e91c6a25639df` |
| `evidence/ev-0010.txt` | 1716 | `450ca546a6c1cb634d9b71789c952e59183f53279141486b33f9d834a44aa34f` |
| `evidence/ev-0011.txt` | 9841 | `ffb5bd37a949f9c4f4a9a667f5cb71c530d2b1f74d1b8bf9a7b0d1575e7d66b8` |
| `evidence/ev-0012.txt` | 1551 | `44e769d7fd81c104fb47d4663915373b9370fc7fd5723a037f1108edaff00c50` |
| `evidence/ev-0013.txt` | 1551 | `4c849b56f7dd616f4c3c6929637717dec636ff37b824c129822edbe440691083` |
| `evidence/ev-0014.txt` | 1551 | `ee99213085f18250f01bb73386f63f5c5efc0655077da3924105f8da42ddda28` |
| `evidence/ev-0015.txt` | 11860 | `ab9dade5ed6a6345a63f41d6978fe20bccbd2f10d66cbfa25065d2dc611837ba` |
| `evidence/ev-0016.txt` | 10705 | `b155eb7071c933cd3af6a31ba9e5f0c91494641da294d5f6649e88099a3a44c0` |
| `evidence/ev-0017.txt` | 657 | `01e400fdc54d2beb1b3315e7af0545d73076b7ccdadf80243f90b2dbb0b6e824` |
| `evidence/ev-0018.txt` | 715 | `cbbaded759be4241b7d20746264bd26a7cd1a4bb22c49b98843e785263e41e9e` |
| `evidence/ev-0019.txt` | 783 | `82018fc99c82148d5eded8940ea2c179b394c1baf0d822403d868107b75fe853` |
| `evidence/ev-0020.txt` | 36814 | `0d52386dd68b5995cd3a9367684c0adb8750be0d5ddabe03f4985b4c9943672b` |
| `evidence/ev-0021.txt` | 369625 | `b9b98d5805186af4a83a6a09d61397fea0031a76880bcd76285162d3bef1a92e` |
