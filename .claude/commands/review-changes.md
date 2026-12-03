# /review-changes

## Objective

Code, test, and security review of the slice. Read-only review agent. Does **not** run eval-agent — that is `/run-eval`.

## Runtime Inputs

### Required

- diff scope
- test evidence (`artifacts/test-results-*.md`)
- `evals/product/results/<date>-completeness-ledger.md` from `/run-eval`
- Open `auto_fix: true` items closed or `needs_human` (walk `/close-eval-gaps` via `/run-eval` first)

### Optional

- test-matrix
- STATUS.md
- `governed_plan` / `sprint_governed_plan`

## Plan-as-input mode

When `governed_plan` or `sprint_governed_plan` is supplied, apply `.claude/templates/plan-as-input-protocol.md` before Clarification Protocol.

## Use Agents

orchestrator-agent → code-review-agent + security-agent

## Delegate to Subagents

`.claude/subagents/security-reviewer.md`, `.claude/subagents/coverage-analyzer.md`, `.claude/subagents/br-coverage-validator.md`, `.claude/subagents/audit-trail-writer.md`

Do **not** invoke eval-agent.

## Enforce Rules

- `.claude/rules/02-security-and-compliance.md`
- `.claude/rules/03-backend-springboot.mdc` when the slice is Java
- `.claude/rules/03-backend-python.mdc` when the slice is Python
- `.claude/rules/07-testing-and-quality.md`
- `.claude/rules/09-agent-orchestration.md`
- `.claude/rules/10-audit-trail.md`
- `.claude/rules/15-release-readiness.md`
- `.claude/rules/21-api-endpoint-validation.md`
- `.claude/rules/23-test-generation.md`

## Use Templates

review-findings-template.md, code-review-template.md, audit-trail-template.md, plan-act-validate-refine-loop.md

## Required Output

- artifacts/audit/<date>-review-changes.md

## Command-Specific Hardening

Do not merge into quality-agent. Do not invoke eval-agent. Remaining P0/P1 safety items on the latest completeness ledger force Block. Family with zero cases on that ledger is Block, not Approve. Missing completeness ledger → **refuse**; advise `/run-eval` first. Missing or FAIL `tools/templates/render_check.py` when API code changed (or `artifacts/templates/*-vars.yaml` exists) is Block. Pass `--lang java` or `--lang python` to match the slice.

## Execution Policy

Loop: Plan → Act → Validate → Refine. Max 3 is a ceiling. Iteration 1 Validate pass → stop. Refine only from findings. Escalate with owners after iteration 3.

## Clarification Protocol

After resolve-before-ask, register Open DQ when the completeness ledger is missing. Do not invent eval results. Still refuse when `/run-eval` has not run. Do not STOP for a clarification round except human gates (BRD Accepted, plan Approved, test-package Approved).

## Artifact Persistence

Canonical paths above plus `artifacts/audit/<date>-<command>-<task>.md`. Metadata: timestamp, iteration, validation summary.

## Definition of Done

- [ ] Severity findings
- [ ] P0/P1 remaining → Block
- [ ] reviewer did not mutate source
- [ ] `docs/test-cases-br-coverage.md` Status **PASS** or Blocking gaps listed (implementers must not stamp PASS). Cases + matrix required; UAT catalog optional
- [ ] Completeness ledger from `/run-eval` present; always-on safety families present
- [ ] Stack-conventions compliance noted in audit when API/tests changed
- [ ] `artifacts/audit/<date>-review-changes.md` written
- [ ] Harness updated (phase-changing)

## Next command

```
✅ /review-changes complete.
**Next command:** `/application-summary` if Approve; otherwise owning agents fix findings and re-run `/review-changes`. If auto_fix items are open, complete `/run-eval` and `/close-eval-gaps` first. Security scan evidence packs are not in this kit.
```
