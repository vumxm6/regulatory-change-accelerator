# Test package review — {{scope}}

Human gate after `/expand-test-coverage` coverage PASS. Agents set **Pending Approval** only. Orchestrator **refuses** `/run-tests` until a human sets **Approved** (or a dated waiver exists in `docs/harness/decisions.md`).

| Field | Value |
|-------|-------|
| Scope | {{sprint item / story pack / bounded context}} |
| Date (package) | YYYY-MM-DD |
| Coverage gate | `docs/test-cases-br-coverage.md` |
| Coverage status | PASS |
| Coverage ratio | mapped / in-scope (percent) |
| Cases | `docs/test-cases.md` |
| Case index | index table at the top of `docs/test-cases.md` |
| Intake manifest | `artifacts/test-intake/<date>-manifest.json` or N/A |
| **Approval** | Pending Approval \| Approved |
| Approver | (human name / role — agents leave blank) |
| Approval date | (human) |

## Package checklist (agent-filled)

- [ ] Coverage Status PASS
- [ ] Completeness validator PASS (case bodies)
- [ ] Step-quality validator PASS (case bodies)

## Step quality (replaces the separate metrics file)

| Check | Result | Gate |
|-------|--------|------|
| Denylist phrases | | 0 |
| Cases with fewer than 2 concrete steps | | 0 |
| Constraint negatives missing the sourced error code | | 0 |
| Titles that are only Verify/Reject plus the rule name | | 0 |
- [ ] Untrusted intake clean or skipped (trusted-only)
- [ ] Manual UAT catalog was not generated or refreshed

## Human notes

- 
