Wrote [inventory/endpoints.json](/home/liebert511/web-attack-driver/engagements/juice-lab-02/inventory/endpoints.json) and stopped at the inventory phase.

The deliverable contains:

- **103 endpoint/method records**, accounting for all **94 Angular HTTP call sites** in the captured bundle, plus document navigation, upload, redirect, crawler, and external auth references.
- Parameter names from URL construction, request bodies, forms, and callers, with unknown schemas and server-side requiredness stated explicitly.
- **29 asset references**, separating 25 concrete references from four dynamic prefixes or templates.
- **47 client route entries**, with visible route guards and query parameters recorded separately from HTTP endpoints.
- Socket.IO transport references and application events, token handling, response headers, and coverage limitations.
- Source hashes and **405 validated evidence excerpts** with exact offsets.

Only **three responses are directly observed**: unauthenticated `200` responses for `/`, `/robots.txt`, and `/main.js`. API availability, server auth enforcement, and accepted parameter schemas remain unverified. The inventory distinguishes those unknowns from static client evidence.

No network requests were made, and no request-plan lines were appended.