# Test cases — {{scope}}

Designed cases only. Not scripts. Cite FR/BR/AC. Do not invent steps or expected results. Full bodies required (steps + expected). Lean/matrix-only rows are FAIL.

This index is the only matrix. Do not write `docs/test-matrix.md`.

| case_id | title | rule_ids (FR/BR) | AC | execution_layer | type | status | script_path | last_result | source_path |
|---------|-------|------------------|----|-----------------|------|--------|-------------|-------------|-------------|

`execution_layer` ∈ {api, IT, uat, integration, blocked}.

## Situations

One row per `situations` item in `artifacts/templates/<resource>-vars.yaml`. The same list drives the registry test methods. Do not write a second prose case for the same row.

| case_id | rule_id | kind | target | input | path | expected | source_path |
|---------|---------|------|--------|-------|------|----------|-------------|
| TC-001 | FR-001 | positive | controller | cited data | GET /api/v1/resource | 200 | BRD § |

`kind` is positive, negative, boundary, or gate. `target` is controller or service. `expected` names a status, field, or the source error code. Denylist phrases are a fail.

Do not stop at one row per FR/BR. Follow `br-tc-taxonomy.md`. Do not add a situation the source does not state. Coverage is recorded in `docs/test-cases-br-coverage.md`. Do not generate gap scripts until coverage is **PASS** and (for `/run-tests`) the test package is **Approved**.

**Must NOT:** emit matrix-only rows without steps/expected; write or refresh `docs/test/manual/**` on default expand.
