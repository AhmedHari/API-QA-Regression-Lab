# API QA & Regression Lab

A practical junior software testing portfolio exercise using an internal inventory reservation API. Compare a deliberately defective baseline with a corrected implementation using the same reproducible black-box HTTP regression suite. Covers requirements traceability, positive/negative tests, boundary values, concurrency, defect reports and retest evidence.

```mermaid
flowchart LR
  A[Business requirements] --> B[Test cases]
  B --> C[Baseline localhost API]
  C --> D[Expected failing assertions]
  D --> E[Defect records and fixes]
  B --> F[Corrected localhost API]
  E --> F
  F --> G[Regression gate]
```

## Run (Python 3.10+, standard library)

```bash
python3 -m unittest -v
python3 regression.py
```

The first command tests the corrected release. The second executes the exact same suite against both versions and writes `regression-result.json`. Expected baseline failures are intentional; the regression gate returns success only if all three expected baseline assertions fail and every corrected test passes.

| Baseline | Corrected |
| --- | --- |
| 13 tests: 10 pass, 3 expected failures | 13 tests: 13 pass |

The actual HTTP requests use isolated localhost servers and fresh synthetic inventory state, not mocks. See `DEFECTS.md`, `test-cases.csv` and `evidence.txt`.

## Manual API practice

```bash
python3 inventory_api.py --port 8088
```

Import `postman-collection.json` into Postman or a compatible free REST client. Run Stock, Reserve 3, Invalid quantity and Cancel first reservation in order on a fresh server. Repeat Cancel and inspect stock. The optional `--baseline` flag starts the intentionally defective local implementation for comparison. The Postman collection is provided for manual practice; it was not executed via Postman.

## Independent QA assignment

Write additional test cases for concurrent cancellation, unexpected fields, response schema and request size limits. Identify which represent new requirements versus regression coverage. Change one test intentionally, review the failure, write a concise reproducible defect report with observed/expected behavior, and propose release acceptance criteria.

## Limitations

This is a toy training API with in-memory state and a minimal localhost server. It has no authentication, persistence, production error handling, full schema validation, database transactions, cloud deployment or real user data. This suite does not prove production readiness or security; performance and user acceptance testing are additional work. Two known, deliberate baseline defects are not a claim of independent real-world bug discovery. AI-assisted implementation; repeat the independent assignment yourself.
