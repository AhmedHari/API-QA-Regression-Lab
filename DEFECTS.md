# Defect and retest record

Both defects were deliberately introduced in a fictional baseline release for a reproducible training exercise, not discovered in a real employer's application.

## QA-001 — Missing positive-quantity validation
- **Severity:** High, illustrative business data-integrity impact.
- **Precondition:** Fresh isolated inventory API; stock is 10.
- **Test:** Submit quantity -2 (or 0) to the local reservation endpoint.
- **Expected:** HTTP 400; stock remains 10.
- **Baseline:** Automated test observes 201 on invalid input (negative request also increases available stock).
- **Fix:** Require a positive integer before changing state.
- **Retest:** Both negative and zero boundary tests pass on corrected release.

## QA-002 — Repeated cancellation inflates stock
- **Severity:** High, illustrative data-integrity impact.
- **Precondition:** Fresh API with stock 10, reserve 4.
- **Expected:** Cancelling the same reservation repeatedly returns the cancelled record without adding stock again.
- **Baseline:** Second cancel adds stock a second time; test observes 14 rather than 10.
- **Fix:** Restock only on the active-to-cancelled transition.
- **Retest:** Cancellation regression passes; concurrent reservation contract also remains passing.

See `evidence.txt` for the actual failed/passing assertions, and `regression-result.json` for the gate summary. No external system tested.
