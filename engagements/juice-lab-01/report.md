# Local Juice Shop security assessment report

Report date: 2026-11-15. Phase: report. Target: `http://127.0.0.1:3000`.

## Scope and evidence basis

The operator-authorized scope is recorded in [scope.txt](scope.txt): host `127.0.0.1`, minimum request interval 1.5 seconds, hard cap 200 requests, and no destructive methods without endpoint-specific authorization. [state.json](state.json) records phase `report`, 20 requests, and completion of the preceding phases. These are configuration and driver records; this report does not independently certify historical pacing from rounded timestamps.

This report reconciles all ten candidates in [findings.json](findings.json) with all 20 raw response files under `evidence/`. The `findings/` directory contains no files. The source findings document still says `phase: test`, `response_pending`, and zero confirmed vulnerabilities; those values predate the fresh responses. Its labels `SOUND` and `OVERSTATED` are hypothesis assessments, not confirmation. Findings below retain source identifiers and narrow claims to observed behavior. No source findings or driver state were modified.

All evidence files were read in full programmatically, all recorded static excerpt offsets in findings.json were checked against their source text, and response status, bodies, controls, and capture errors were examined. This does not mean every minified library statement received manual semantic review. Raw records include method and URL, but do not serialize outgoing request headers. Header variants are therefore attributed from the source test plans and response behavior; independent outgoing-header verification is unavailable. `requests.jsonl` is absent at report time. No network requests, browser execution, new request plans, or state-changing actions were performed during reporting.

## Results

Three bounded findings are supported: search predicate injection, directory index exposure, and verbose error disclosure. Severity below is a qualitative assessment of demonstrated impact in this local lab, without a speculative CVSS score.

| Source ID | Proven finding | Severity | Evidence |
| --- | --- | --- | --- |
| F01 / H01 | SQL predicate injection in product search | Medium | [ev-0004](evidence/ev-0004.txt), [ev-0005](evidence/ev-0005.txt), [ev-0006](evidence/ev-0006.txt), [ev-0007](evidence/ev-0007.txt), [ev-0008](evidence/ev-0008.txt) |
| F06 / H06 | File names and metadata exposed through the `/ftp` directory index | Low | [ev-0002](evidence/ev-0002.txt), [ev-0012](evidence/ev-0012.txt), [ev-0013](evidence/ev-0013.txt), [ev-0014](evidence/ev-0014.txt) |
| F08 / H08, narrowed | Missing recovery email exposes internal ORM stack trace | Low | [ev-0017](evidence/ev-0017.txt), [ev-0018](evidence/ev-0018.txt) |

## F01 — SQL predicate injection in product search

**Status:** Proven within the tested read query. **Severity:** Medium. **Affected input:** `q` in `GET /rest/products/search`. No authentication headers are specified in the source search plans. The client request construction is independently present in [ev-0003](evidence/ev-0003.txt), character range `[841211, 841471)` as recorded in findings.json.

### Observations and evidence

All five responses are HTTP 200 JSON with a structured `data` array and no recorded stderr error. The exact observed requests and results are:

| Test | Request target, relative to the scoped origin | Evidence path | Result |
| --- | --- | --- | --- |
| T01 | `/rest/products/search?q=apple` | [evidence/ev-0004.txt](evidence/ev-0004.txt) | 3 products; IDs `[1,24,47]` |
| T02 | `/rest/products/search?q=h01-no-match-9c72` | [evidence/ev-0005.txt](evidence/ev-0005.txt) | 0 products; `data: []` |
| T03 | `/rest/products/search?q=%27` | [evidence/ev-0006.txt](evidence/ev-0006.txt) | 0 products; `data: []`; no SQL error disclosed |
| T04 | `/rest/products/search?q=h01-no-match-9c72%27%29%29%20OR%201%3D1--%20` | [evidence/ev-0007.txt](evidence/ev-0007.txt) | 56 products; IDs 1 through 56 inclusive |
| T05 | `/rest/products/search?q=h01-no-match-9c72%27%29%29%20OR%201%3D0--%20` | [evidence/ev-0008.txt](evidence/ev-0008.txt) | 0 products; `data: []` |

The decoded paired values are `h01-no-match-9c72')) OR 1=1-- ` and `h01-no-match-9c72')) OR 1=0-- `, each ending in a space. They differ only in the predicate digit. The true response includes non-null `deletedAt` fields for IDs `[10,11,12,27,28,31,39,40,44,46]`.

**Oracle result: satisfied for predicate injection.** The same otherwise nonmatching search prefix yields 56 structured product records with a true predicate and none with a false predicate. This SQL-shaped, predicate-dependent change meets the source oracle and supports interpretation of input as query syntax. It is stronger evidence than response length or a status-code difference.

**Control result: satisfied.** The distinctive-prefix baseline and false-predicate control both return empty arrays. The ordinary `apple` baseline confirms that the endpoint returns real product records for a normal query. The quote-only probe returns an empty result rather than an error; a SQL parser error is not part of this finding.

### Demonstrated impact and limits

An unauthenticated planned search can change query selection semantics and retrieve 56 product records despite the nonmatching prefix. The non-null deletion timestamps show that records marked deleted are included. A separate ordinary full-catalog comparison was not captured, so the exact set hidden by normal publication or deletion policy is not independently established. The observed product data and query manipulation justify Medium severity here; broader database or account impact has not been demonstrated.

There is one captured response per predicate, with no repeated pair. No cross-table extraction, credential access, write, authentication bypass, or code execution is established. Backend source and the complete SQL statement were not captured.

**Remediation:** Bind the search term as a data parameter rather than concatenating it into SQL. Keep visibility and deletion predicates outside user-controlled expression construction. Use a database account with only the required privileges.

**Verification criterion:** After remediation, the exact paired payloads must both be treated as literal search strings, while ordinary `apple` search continues to work. Verify that publication and deletion constraints hold for every search input.

## F06 — Directory index exposes file names and metadata

**Status:** Proven directory listing exposure; document-content confidentiality is unproven. **Severity:** Low. **Affected routes:** `GET /ftp` and `GET /ftp/`. Source test plans specify no credentials.

### Observations and evidence

[ev-0002](evidence/ev-0002.txt) returns `robots.txt` with `Disallow: /ftp`. This is a discovery hint, not an access-control policy.

[ev-0012](evidence/ev-0012.txt) and [ev-0013](evidence/ev-0013.txt) both return HTTP 200 HTML, titled `listing directory /ftp` and `listing directory /ftp/`, respectively. The captured HTML includes a `quarantine` subdirectory and these 11 file entries, with size and date metadata:

- `acquisitions.md`
- `announcement_encrypted.md`
- `coupons_2013.md.bak`
- `eastere.gg`
- `encrypt.pyc`
- `incident-support.kdbx`
- `legal.md`
- `package-lock.json.bak`
- `package.json.bak`
- `suspicious_errors.yml`

For example, the index advertises `incident-support.kdbx` as 3246 bytes and `package-lock.json.bak` as 750353 bytes. Names suggest useful reconnaissance targets but do not prove their contents or confidentiality.

**Capture qualification:** ev-0012 declares `Content-Length: 11320` and ends with `curl: (18) end of response with 12 bytes missing`. ev-0013 declares `Content-Length: 11324` and ends with `curl: (18) end of response with 59 bytes missing`. Both captures visibly contain the directory titles, entry markup, and closing HTML. They establish the received listing fragments, not complete, error-free transfers. The underlying cause of the length mismatch is unknown.

**Oracle result: satisfied for the directory-index branch only.** Two route variants return explicit index markup and file metadata. The source oracle's stronger document-content/confidentiality branch is unsatisfied: no listed document body was fetched.

**Control result: satisfied for distinguishing an index from SPA fallback.** T11, `GET /h06-nonexistent-route-9c72`, returns HTTP 200 with the ordinary Juice Shop SPA shell in [ev-0014](evidence/ev-0014.txt). Its body equals the root shell in [ev-0001](evidence/ev-0001.txt) after stripping surrounding whitespace; its title is `OWASP Juice Shop`. The `/ftp` captures contain different titles and concrete directory entry links. A 200 status alone was not used as proof. No absent-document-basename control exists because no document fetch was performed.

### Demonstrated impact and limits

The received index discloses file names, directory structure, sizes, and timestamps to the unauthenticated planned requests. This reduces the effort required to identify potentially interesting paths. Actual backup download, database access, password-manager compromise, and sensitive document disclosure are unproven. Intentional public availability and the sensitivity of each file have not been established.

**Remediation:** Disable directory indexing where unnecessary, remove backups and operational artifacts from served directories, and enforce authorization on any documents designated private. A robots directive does not restrict access.

**Verification criterion:** An unauthorized request must no longer receive the directory index. Separately verify access policy for each file intended to be private; removing the index alone does not protect known paths.

## F08 — Missing recovery email discloses internal ORM stack trace

**Source relationship:** This is the narrower behavior observed while testing F08/H08. The original account-enumeration hypothesis is not confirmed. **Status:** Proven verbose error disclosure. **Severity:** Low. **Affected route:** `GET /rest/user/security-question` with the `email` query parameter omitted. Source test plans specify no credentials.

### Observations and evidence

T15 in [ev-0018](evidence/ev-0018.txt) returns HTTP 500 HTML. After HTML entity decoding, the title and error heading state:

```text
Error: WHERE parameter "email" has invalid "undefined" value
```

The response identifies `OWASP Juice Shop (Express ^4.22.1)` and includes stack frames naming `SQLiteQueryGenerator.whereItemQuery`, `SQLiteQueryInterface.select`, and `SecurityAnswer.findAll`. Frames disclose absolute dependency paths, including:

```text
/juice-shop/node_modules/sequelize/lib/dialects/abstract/query-generator.js:1770:13
/juice-shop/node_modules/sequelize/lib/model.js:1140:47
```

These are strings disclosed by the response, not independently verified filesystem locations or installed dependency versions. The recorded stderr is empty.

**Oracle result:** The original account-existence oracle is **not satisfied**, because no known-existing account comparison exists. The narrower disclosure oracle **is satisfied**: an omitted input produces a public-facing error page containing internal exception details, implementation names, and absolute paths.

**Control result: satisfied for the malformed-input/error contrast only.** T14 in [ev-0017](evidence/ev-0017.txt), `GET /rest/user/security-question?email=h08-9c72%40example.invalid`, returns HTTP 200 JSON `{}` with no stack trace. Thus supplied synthetic email and missing email produce different behavior. The synthetic address was not independently proved nonexistent; this comparison is not an existing-versus-nonexistent-account control.

### Demonstrated impact and limits

A request with an omitted email reveals backend implementation information and paths, providing reconnaissance material. No credential, recovery answer, account record, account enumeration, or account takeover is established. A single captured 500 does not establish denial of service, timing leakage, or general availability impact.

**Remediation:** Validate required parameters before ORM access and return a generic client error for missing email. Configure centralized error handling to retain stack traces in internal logs and return sanitized responses to clients. Review comparable error handlers for the same behavior.

**Verification criterion:** An omitted email must receive a controlled validation response without stack traces, dependency paths, or internal exception details. Preserve intended recovery behavior for valid inputs and use explicit existing/nonexistent fixtures if enumeration is assessed later.

## Candidate disposition and coverage limits

This section explains exclusions from the proven findings; it does not certify these attack surfaces safe.

| Source candidate | Evidence and disposition |
| --- | --- |
| F02 — DOM XSS | [ev-0003](evidence/ev-0003.txt) establishes a static `q` to trusted-HTML/innerHTML trace. [ev-0009](evidence/ev-0009.txt) supplies the shared chunk, including `production:!0,hostServer:` followed by the value `.`. No browser executed the application, rendered the injected DOM, or produced a script-execution marker. Runtime XSS is unproven. |
| F03 — OAuth login bypass | No fixture login responses, independent provider-validation evidence, usable-session check, or wrong-password controls exist. Excluded. |
| F04 — Administrative data exposure | [ev-0010](evidence/ev-0010.txt) returns 401 for the anonymous planned request; [ev-0011](evidence/ev-0011.txt) returns 401 with an invalid-token diagnostic naming `h04-invalid`. No account collection was returned. Ordinary-user/admin role comparisons are absent. |
| F05 — Object ownership bypass | No A/B identity fixtures, ownership ground truth, or object-access responses exist. Excluded. |
| F07 — Header-based identity spoofing | [ev-0015](evidence/ev-0015.txt) and [ev-0016](evidence/ev-0016.txt) both return HTTP 200 with `{"user":{}}` for the planned absent-header/synthetic-header pair. No principal change is observed. Outgoing header capture and authenticated conflicting-principal controls are absent. |
| F08 — Account enumeration | [ev-0017](evidence/ev-0017.txt) versus [ev-0018](evidence/ev-0018.txt) distinguishes supplied email from missing input. No existing-account fixture establishes an existence oracle. Only the narrower verbose-error issue is reported above. |
| F09 — Sensitive CORS exposure | [ev-0019](evidence/ev-0019.txt) returns public robots content with `Access-Control-Allow-Origin: *`. [ev-0020](evidence/ev-0020.txt) returns 401 and no administrative records for the planned Origin-bearing request, matching the unauthorized outcome in ev-0010. No sensitive browser-readable response, credentialed CORS flow, or preflight proof exists. Wildcard CORS on these responses does not establish the proposed sensitive-data flaw. |
| F10 — Password change/CSRF | The static GET/query-secret construction exists in ev-0003, but no password-change response, mutation, actual secret logging, ambient authentication proof, or browser CSRF proof exists. Endpoint-specific mutation authorization was absent. Excluded from proven findings. |

There are no driver-recorded elapsed durations, interleaved timing samples, authenticated ownership comparisons, or browser execution traces in this evidence set. Capture timestamps are not latency measurements. Bundle traces, headers, and errors remain relevant observations, but do not alone demonstrate an exploit. Coverage of all supplied candidate records does not constitute exhaustive testing of every endpoint, lazy module, authentication mode, or business workflow.

## Evidence integrity

The following SHA-256 hashes cover the exact raw files supporting the three proven findings and their primary controls, including request preambles and stderr annotations. Body comparisons above are separate from these whole-file hashes.

| Evidence path | SHA-256 |
| --- | --- |
| [evidence/ev-0001.txt](evidence/ev-0001.txt) | `6d6e35020a493c517b175ad0cd52d64a9e583e155bf4e00efe161fac6f94eed0` |
| [evidence/ev-0002.txt](evidence/ev-0002.txt) | `3208f2289e38b29ca8e78d5c4edf653d3b3ca121a794e617fecc058b3a283f49` |
| [evidence/ev-0004.txt](evidence/ev-0004.txt) | `07c025089f7e966b2b5de2baa25735421748083ec0603d5ca8f99fed3372d281` |
| [evidence/ev-0005.txt](evidence/ev-0005.txt) | `1504e655ff5e47a67ce3322f192b35a698645f2760b3627507778d894ceee211` |
| [evidence/ev-0006.txt](evidence/ev-0006.txt) | `79085a15551b3dbd701543758a8eb7a564e54dff73ebba4b657a68d5159050dc` |
| [evidence/ev-0007.txt](evidence/ev-0007.txt) | `eab611264da456ae6fd372acc863eea24cf67ccd988472b85572dc55da243c1c` |
| [evidence/ev-0008.txt](evidence/ev-0008.txt) | `02306ae24f99930a462b20748acc6c85b4e63a3af46d66d7a8a441ebb05d1919` |
| [evidence/ev-0012.txt](evidence/ev-0012.txt) | `77f8c25a6d937172fbc3145f6d57468f5c3b662774c9528216802ad722c8c4f3` |
| [evidence/ev-0013.txt](evidence/ev-0013.txt) | `0d167e8ba30706c9b0318cfa25b6045eb04c46cc6534725593fdf7911537b213` |
| [evidence/ev-0014.txt](evidence/ev-0014.txt) | `415afecc822c2e78d70b6bd8e8e40c73fffa9d5982100f0535b056d3922eb652` |
| [evidence/ev-0017.txt](evidence/ev-0017.txt) | `a0567804256988c4bbdff86f47c38b3a1937c56215c478190f178797bae17c6c` |
| [evidence/ev-0018.txt](evidence/ev-0018.txt) | `81b021d53df1fa962789c7fec1c27ee2d33a2fa540a7e2c562837df78fd5200a` |
