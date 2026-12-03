# /implement-api

## Objective
Backend slice for one sprint item or governed-plan step: schema/DDL → OpenAPI → API module → **tests run**. Does not write UI.

## Arguments

Pass exactly one. If omitted, use `modules.api_language` from config (default `java`). Refuse when both flags are present.

| Argument | Stack | Templates | Check |
|----------|-------|-----------|-------|
| `--java` | Java 21 / Spring Boot 3 | `java_master_templates/` + `java_test_templates/` | `python3 tools/templates/render_check.py --lang java --vars artifacts/templates/<resource>-vars.yaml --check both` |
| `--python` | Python 3.11 / FastAPI | `python_master_templates/` + `python_test_templates/` | `python3 tools/templates/render_check.py --lang python --vars artifacts/templates/<resource>-vars.yaml --check both` |

Persist vars with no `# AMBIGUITY`. Template-owned drift is FAIL. Cited domain logic stays inside `AGENT-OWNED DOMAIN` markers.

## When to use
After `/plan-sprint` (**Approved**). Manual per SP item, or as the first execute step in the command spine.

## Orchestration
| Phase | Role | Agent / Subagent |
|-------|------|------------------|
| 1 Schema | If persistence changes | data-agent (mode ddl) / schema-migration-generator |
| 2 Contract | Always | api-agent gate 1 (design) + gate 2 (OpenAPI sync/verify) |
| 3 API slice | Primary | backend-agent renders `java_master_templates/` (`--java`) or `python_master_templates/` (`--python`), then `tools/templates/render_check.py` |
| 3b Validation | If cited validation BRs change | validation-chain-generator |
| 4a Cases | Design | test-case-generator → `docs/test-cases.md` (bodies and index) |
| 4b Coverage gate | Required | quality-agent → br-coverage-validator (`pre-script`). Only writer of `docs/test-cases-br-coverage.md`. FAIL → expand cases; do not script |
| 4c Scripts | After PASS | Registry tests from `java_test_templates/` or `python_test_templates/` |
| 4d Execute | Run | api-test-runner |

api-agent gate 2 is not optional. Every run starts with at least a contract **verify**. Full OpenAPI edit only when endpoints/DTOs/status codes change.

## Execution order
```
Plan
 → schema-migration-generator (if tables/columns/indexes/seeds change)
 → api-agent (verify; update OpenAPI if shape changes)
 → backend-agent (selected template tree + render_check.py)
 → validation-chain-generator (if cited validation BRs change)
 → test-case-generator (`docs/test-cases.md` + matrix)
 → test-cases-br-coverage gate (PASS required)
 → registry test templates (`java_test_templates/` or `python_test_templates/`)
 → api-test-runner (tests MUST run)
 → Validate → Refine (max 3)
```

Internal generate-* steps are **not** public commands.

## Runtime Inputs

### Required
- Approved plan or SP item
- `implementation_module_root` (or resolved from governed plan)

### Optional
- `governed_plan`, `plan_step`

## Plan-as-input mode
When `governed_plan` or `sprint_governed_plan` is supplied, apply `.claude/templates/plan-as-input-protocol.md` before Clarification Protocol.

## Enforce Rules
- `.claude/rules/00-global-governance.md`
- `.claude/rules/02-security-and-compliance.md`
- `.claude/rules/03-backend-springboot.mdc` when `--java`
- `.claude/rules/03-backend-python.mdc` when `--python`
- `.claude/rules/05-api-contracts.md`
- `.claude/rules/07-testing-and-quality.md`
- `.claude/rules/09-agent-orchestration.md`
- `.claude/rules/10-audit-trail.md`
- `.claude/rules/14-data-migration-integrity.md`
- `.claude/rules/22-behavior-provenance-and-anti-invention.md`
- `.claude/rules/23-test-generation.md`

## Use Templates
`backend-rest-orchestration-pattern.md`, `api-contract-template.md`, `test-cases-template.md`, `test-cases-br-coverage-template.md`, `test-results-template.md`, `feature-note-template.md`, `audit-trail-template.md`, `docs/architecture/stack-conventions.md`

## Use Skills
`.claude/skills/plan-as-input/SKILL.md`, `.claude/skills/api/SKILL.md`, `.claude/skills/jacoco-coverage/SKILL.md`, `.claude/skills/validation-chain/SKILL.md`, `.claude/skills/migration/SKILL.md`

## Clarification Protocol
After resolve-before-ask, register remaining gaps as Open DQ for bindings still TBD. Do not invent. Destructive DDL requires quoted story AC. Do not STOP for a clarification round except human gates. Still refuse when the plan is not **Approved**.

## Command-Specific Hardening
- Refuse unless the sprint/governed plan is **Approved**. **Proposed — Pending Approval** is not enough.
- **ASSUMPTION-PCC-002:** expand coverage PASS does **not** block this command. Slice cases + BR coverage + product tests still run here. Remaining FR/BR gap scripts belong to `/run-tests` after expand package Approved.
- Render the selected template tree. Run `tools/templates/render_check.py --lang java|python --vars artifacts/templates/<resource>-vars.yaml --check both` before DoD. Drift is FAIL.
- Agent-owned logic only inside `AGENT-OWNED DOMAIN` markers (cited `behavior_id` + source). Tests cite `docs/test-cases.md` IDs. `--java` also allows a cited ValidationRule type.
- Note conventions compliance in audit (packages, layering, OpenAPI alignment).
- Must NOT swallow frontend or change BR meaning without user confirmation.
- Stay in `scope.yaml` write allowlist for backend-agent / api-agent.

## Definition of Done
- [ ] Internal order complete
- [ ] api-agent contract verify recorded
- [ ] Flyway/Liquibase + JPA when persistence changed
- [ ] `docs/test-cases.md` + matrix written for the SP item
- [ ] `docs/test-cases-br-coverage.md` Status **PASS** before scripts
- [ ] `artifacts/templates/<resource>-vars.yaml` persisted (no `# AMBIGUITY`)
- [ ] `tools/templates/render_check.py` PASS for the selected `--lang`
- [ ] Registry tests cite `docs/test-cases.md` IDs
- [ ] Stack conventions compliance noted in audit
- [ ] Tests actually run; `artifacts/test-results-<date>.md` updated
- [ ] No UI files written
- [ ] `artifacts/audit/<date>-implement-api-<task>.md` written
- [ ] Harness updated (phase-changing)

## Outputs
- API module sources
- migrations (when needed)
- OpenAPI
- `artifacts/test-results-<date>.md`
- `artifacts/audit/<date>-implement-api-<task>.md`

## Next command

> ✅ `/implement-api` complete.
> **Next command:** `/implement-ui` if this item has UI; otherwise `/expand-test-coverage`.
