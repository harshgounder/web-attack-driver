# Local Juice Shop security assessment

Report phase deliverable · Engagement: `juice-lab-01` · Review date: 2026-11-15

## Scope and evidence basis

The authorized target is `http://127.0.0.1:3000`; `127.0.0.1` is the only allowed host, as recorded in [scope.txt](scope.txt). The scope specifies a minimum interval of 1.5 seconds, a hard cap of 200 requests, and no destructive methods without endpoint-specific authorization. [state.json](state.json) identifies the current phase as `report` and records 20 requests. That count is driver-reported; this report does not independently certify execution pacing.

This report derives finding selection from [findings.json](findings.json) and verifies the selected claims against the saved responses. Exactly two entries have `status: proven`: **F01** and **F06**. Several fields in that file remain from the earlier test phase, including `response_pending`, empty response-evidence arrays, prospective titles, and the initial execution summary. Those stale fields do not describe the current evidence set. The report supplies the observed results below without modifying the source records. The later review in [critic.json](critic.json) agrees with these two bounded conclusions; the raw responses remain the basis for each claim.

All 20 files under `evidence/` were read in full programmatically, with complete response headers and bodies processed and the relevant JSON, HTML, request URLs, and stderr checked. The `findings/` directory contains no files. Reading the bundles is not equivalent to proving their browser behavior or manually auditing every minified statement. The executor made no network requests and queued no new requests during this report phase.

The raw captures record request method and URL, response status, headers, body, and stderr. They do not include a complete outgoing-header transcript. Test-plan entries in `findings.json` specify empty headers for the search and directory requests; their anonymous context is supported by that plan, rather than a raw capture of every outgoing header. No elapsed request durations are available. Capture timestamps and HTTP Date headers are preserved in the evidence and are not used to infer timing vulnerabilities.

## Confirmed findings

| ID | Proven behavior | Evidence | Oracle result | Control result |
| --- | --- | --- | --- | --- |
| F01 | SQL predicate injection through product-search `q` | [ev-0004](evidence/ev-0004.txt), [ev-0005](evidence/ev-0005.txt), [ev-0006](evidence/ev-0006.txt), [ev-0007](evidence/ev-0007.txt), [ev-0008](evidence/ev-0008.txt) | True predicate: HTTP 200, 56 product records, IDs 1–56 | False predicate and unmatched prefix: HTTP 200, empty arrays; ordinary search: three records |
| F06 | Browsable `/ftp` index discloses directory entries and filenames | [ev-0002](evidence/ev-0002.txt), [ev-0012](evidence/ev-0012.txt), [ev-0013](evidence/ev-0013.txt), [ev-0014](evidence/ev-0014.txt), [ev-0001](evidence/ev-0001.txt) | Both slash variants: HTTP 200 with actual listing markup and visible filenames | Unique nonexistent route returns the ordinary application shell; its captured body equals the root body |

Severity remains **unassigned**, consistent with `findings.json` (`severity: null`). The demonstrated impact is stated separately for each finding. No numerical risk score or broader compromise is inferred from the application being a security lab.

## F01 — SQL predicate injection in product search

**Status:** Proven, bounded to the captured predicate manipulation.  
**Affected endpoint:** `GET /rest/products/search`  
**Input:** Query parameter `q`  
**Source record:** `findings.json`, finding `F01`, hypothesis `H01`, tests `T01`–`T05`.  
**Weakness classification:** SQL injection (CWE-89).

### Observations and evidence

All five search captures return `HTTP/1.1 200 OK`, `Content-Type: application/json; charset=utf-8`, and JSON with `status: "success"`. Their stderr sections are empty. The exact results are:

| Test | Exact encoded query value after `q=` | Evidence path | Result |
| --- | --- | --- | --- |
| T01: ordinary functional baseline | `apple` | [evidence/ev-0004.txt](evidence/ev-0004.txt) | Three records, IDs `[1, 24, 47]` |
| T02: distinctive unmatched-prefix baseline | `h01-no-match-9c72` | [evidence/ev-0005.txt](evidence/ev-0005.txt) | `data: []` |
| T03: single-quote probe | `%27` | [evidence/ev-0006.txt](evidence/ev-0006.txt) | `data: []`; no SQL error disclosed |
| T04: true predicate | `h01-no-match-9c72%27%29%29%20OR%201%3D1--%20` | [evidence/ev-0007.txt](evidence/ev-0007.txt) | 56 records, exact IDs `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56]` |
| T05: false-predicate negative control | `h01-no-match-9c72%27%29%29%20OR%201%3D0--%20` | [evidence/ev-0008.txt](evidence/ev-0008.txt) | `data: []` |

Each evidence file's first line records the full `GET` URL. The decoded predicate inputs, including a trailing space after the comment marker, are:

```text
h01-no-match-9c72')) OR 1=1-- 
h01-no-match-9c72')) OR 1=0-- 
```

The true and false request URLs differ only in the predicate value (`1=1` versus `1=0`). Both retain the same distinctive search prefix. The client bundle in [evidence/ev-0003.txt](evidence/ev-0003.txt) also contains the search request construction `/rest/products/search?q=${t}`; this establishes the client request path, while the response comparison establishes the finding.

### Oracle result

**Satisfied.** The supporting oracle in F01 requires a predicate-dependent result difference consistent with SQL semantics. The true predicate returns 56 product objects, while the otherwise matched false predicate returns zero. Both responses are successful JSON responses from the search endpoint, rather than an error page or application shell. This establishes attacker-controlled SQL predicate behavior in the tested search input context.

### Control result

**Satisfied for the demonstrated variant.** The same unmatched prefix returns no products on its own, and it also returns no products with the false predicate. The ordinary `apple` request establishes normal search functionality and returns a limited three-product set. The quote-only request succeeds with an empty array, so it supplies no support for SQL parser-error disclosure. The conclusion rests on exact record counts and IDs, rather than response length alone.

### Demonstrated impact and limits

A caller can alter search filtering through `q` and obtain the 56 product records present in the true-predicate capture despite an unmatched search prefix. This demonstrates query predicate manipulation. The evidence does not establish that all 56 records are confidential, that these are every record in the database, or that any particular record is normally inaccessible through every other interface.

No database schema extraction, non-product table access, credentials, account takeover, write operation, stacked query execution, operating-system execution, or timing-based behavior is proven. The search captures do not disclose SQL errors. One true/false pair is captured; no repeatability or concurrency study was performed.

### Remediation and verification criteria

Bind search terms as query parameters in the database or ORM API, keeping query syntax separate from user input. Preserve fixed grouping and visibility predicates independently of `q`; avoid constructing raw SQL fragments from the term. Define literal wildcard behavior explicitly where search uses `LIKE`.

After remediation, use the same ordinary, unmatched-prefix, true-predicate, and false-predicate inputs as a regression comparison. The ordinary baseline should retain its intended search behavior; the predicate strings should be handled as search data and should not broaden results through SQL semantics. No remediation or retest was performed in this phase.

## F06 — Browsable `/ftp` index exposes filenames and directory entries

**Status:** Proven, bounded to directory-index exposure.  
**Affected endpoints:** `GET /ftp` and `GET /ftp/`  
**Source record:** `findings.json`, finding `F06`, hypothesis `H06`, tests `T09`–`T11`.  
**Weakness classification:** Directory listing exposure (CWE-548).

### Observations and evidence

| Request | Evidence path | Observed response |
| --- | --- | --- |
| `GET /robots.txt` | [evidence/ev-0002.txt](evidence/ev-0002.txt) | HTTP 200; body includes `User-agent: *` and `Disallow: /ftp` |
| `GET /ftp` | [evidence/ev-0012.txt](evidence/ev-0012.txt) | HTTP 200 HTML; title `listing directory /ftp`; index markup with file links and size/date fields |
| `GET /ftp/` | [evidence/ev-0013.txt](evidence/ev-0013.txt) | HTTP 200 HTML; title `listing directory /ftp/`; corresponding file index |
| `GET /h06-nonexistent-route-9c72` | [evidence/ev-0014.txt](evidence/ev-0014.txt) | HTTP 200; ordinary OWASP Juice Shop application shell, without a directory index |
| `GET /` | [evidence/ev-0001.txt](evidence/ev-0001.txt) | HTTP 200; captured response body equals the nonexistent-route control body |

The following entries are visible in both directory captures:

```text
quarantine/
acquisitions.md
announcement_encrypted.md
coupons_2013.md.bak
eastere.gg
encrypt.pyc
incident-support.kdbx
legal.md
package-lock.json.bak
package.json.bak
suspicious_errors.yml
```

The index includes a directory entry for `quarantine` and links named as above. The trailing slash shown here denotes its directory type. The recorded link strings differ between the two route variants: the `/ftp` listing contains values such as `ftp/acquisitions.md`, while `/ftp/` contains `acquisitions.md`. No link was followed during this phase.

**Capture integrity limitation:** `ev-0012.txt` records `curl: (18) end of response with 12 bytes missing`; `ev-0013.txt` records the same error with **59 bytes missing**. Both captures contain the listing title, entry markup, and closing HTML. They are partial transfers and must not be described as complete successful downloads. The visible bytes are sufficient to establish the index and the listed names; the missing bytes are not reconstructed or interpreted.

### Oracle result

**Satisfied for directory/name disclosure.** Both observed route variants return actual directory-listing HTML and visible file entries. This satisfies the browsable-index branch of F06. The `robots.txt` entry explains discovery, but does not itself prove exposure or grant confidentiality protection.

**Not established for document disclosure.** No evidence file contains the body of a listed document. The original oracle's document-content and sensitivity conditions are not satisfied. Accordingly, this report does not claim downloadable confidential documents, exposed order PDFs, usable database backups, or an accessible password database.

### Control result

**Satisfied for distinguishing an index from application fallback.** The unique nonexistent-route control returns the regular application shell, whose captured body matches the root response body exactly. Its HTTP 200 status therefore cannot be mistaken for an exposed resource. The `/ftp` responses contain materially different, explicit directory markup and filenames.

Both slash variants support the same index behavior, subject to their transfer warnings. No absent-document control was captured, because no document retrieval was performed. That gap limits document-access claims and does not negate the index bytes already observed.

### Demonstrated impact and limits

A caller in the planned unauthenticated test context can learn filenames and a directory entry from the `/ftp` index. Names resembling acquisition material, backups, incident support, and error configuration provide reconnaissance information. A filename's apparent purpose does not prove its contents, sensitivity, validity, or accessibility.

The captures do not establish a confidentiality policy for these files, successful document retrieval, recursive listing, path traversal, or access outside `/ftp`. The client bundle's order-PDF path reference is a discovery lead and supplies no evidence that another user's invoice is accessible.

### Remediation and verification criteria

Disable automatic directory indexing unless it is a deliberate public feature. Place non-public documents and backups outside the public static tree, and enforce access checks on each document route that requires protection. Removing `robots.txt` hints alone does not restrict access.

After remediation, verify that both slash variants return the intended restricted response or deliberately curated public content without unintended filenames. Retain the nonexistent-route comparison to distinguish fallback behavior. Document-specific authorization verification requires observed document requests and ownership or access-policy fixtures. No remediation or retest was performed in this phase.

## Reporting limits

Only the two entries marked proven in `findings.json` are included as findings. The other eight entries are not promoted to proven vulnerabilities. Static client code, intended request variations, and raw HTTP success alone cannot establish browser execution, identity override, ownership failure, credential acceptance, or browser-readable sensitive data.

The evidence set does not constitute an exhaustive assessment of the application. It lacks authenticated user/administrator and cross-owner fixtures, browser execution captures, reliable elapsed-time measurements, and authorized mutation tests. Error behavior and other observations in the remaining responses do not expand the two selected findings in this report. Their absence from the findings section is not a claim that the corresponding components are secure.

## Evidence integrity manifest

The following SHA-256 values identify the exact source records and raw captures used for the confirmed findings. Hashes cover entire saved files, including capture metadata and stderr, rather than normalized response bodies.

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| [scope.txt](scope.txt) | 218 | `a48da63f7cef309542095bf0dac8a24c36c5a77e1671c2111648487ca9ba2f2e` |
| [state.json](state.json) | 980 | `6991e37c0016c236ef9a3add33326326fbd02d5afb280f8ce78331a6fa16c20d` |
| [findings.json](findings.json) | 46463 | `55754cc7a6e3452df5678a671e2b65b40ba5cff153f118bca53d231632850754` |
| [critic.json](critic.json) | 5957 | `c8c11ff288772b6a2fbc57ae7d6c3f74369f00354bbe223666621c469b137c9c` |
| [evidence/ev-0001.txt](evidence/ev-0001.txt) | 10534 | `6d6e35020a493c517b175ad0cd52d64a9e583e155bf4e00efe161fac6f94eed0` |
| [evidence/ev-0002.txt](evidence/ev-0002.txt) | 502 | `3208f2289e38b29ca8e78d5c4edf653d3b3ca121a794e617fecc058b3a283f49` |
| [evidence/ev-0003.txt](evidence/ev-0003.txt) | 1233873 | `f21b6dbfe5f27d0e5cf8ccaa81488d75d72b01bc72022fb0dc3efdbe96b71599` |
| [evidence/ev-0004.txt](evidence/ev-0004.txt) | 2118 | `07c025089f7e966b2b5de2baa25735421748083ec0603d5ca8f99fed3372d281` |
| [evidence/ev-0005.txt](evidence/ev-0005.txt) | 540 | `1504e655ff5e47a67ce3322f192b35a698645f2760b3627507778d894ceee211` |
| [evidence/ev-0006.txt](evidence/ev-0006.txt) | 526 | `79085a15551b3dbd701543758a8eb7a564e54dff73ebba4b657a68d5159050dc` |
| [evidence/ev-0007.txt](evidence/ev-0007.txt) | 34700 | `eab611264da456ae6fd372acc863eea24cf67ccd988472b85572dc55da243c1c` |
| [evidence/ev-0008.txt](evidence/ev-0008.txt) | 567 | `02306ae24f99930a462b20748acc6c85b4e63a3af46d66d7a8a441ebb05d1919` |
| [evidence/ev-0012.txt](evidence/ev-0012.txt) | 11785 | `77f8c25a6d937172fbc3145f6d57468f5c3b662774c9528216802ad722c8c4f3` |
| [evidence/ev-0013.txt](evidence/ev-0013.txt) | 11743 | `0d167e8ba30706c9b0318cfa25b6045eb04c46cc6534725593fdf7911537b213` |
| [evidence/ev-0014.txt](evidence/ev-0014.txt) | 10560 | `415afecc822c2e78d70b6bd8e8e40c73fffa9d5982100f0535b056d3922eb652` |
