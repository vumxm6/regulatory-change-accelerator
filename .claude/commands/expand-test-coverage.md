# /expand-test-coverage

## Invocation

`/expand-test-coverage` — close remaining FR/BR test-design gaps for the current slice (sprint item, story pack, or bounded context).

Optional: `/expand-test-coverage --stop-after=design` — case bodies + matrix + quality validators only; skip coverage gate and approval package.

## Objective

Factory **design** entry for intake, **case bodies**, **traceability matrix**, completeness, and the BR coverage gate. Stops at **Pending Approval**. Does **not** generate a manual UAT catalog, executable scripts, run suites, or eval.

## Use Agents

- orchestrator-agent
- quality-agent
- test-agent (generate mode — design only)

## Delegate to Subagents

- `.claude/subagents/test-intake-normalizer.md` (when untrusted inputs present)
- `.claude/subagents/automation-companion-author.md` (Phase 1; or `.claude/subagents/test-case-generator.md` with companion-quality DoD)
- `.claude/subagents/tc-traceability-mapper.md` (Phase 1b)
- `.claude/subagents/tc-completeness-validator.md`, `.claude/subagents/tc-step-quality-validator.md` (case bodies)
- `.claude/subagents/bdd-scenario-expander.md` (when Gherkin expansion is in scope)
- `.claude/subagents/br-coverage-validator.md` (`pre-script`)
- `.claude/subagents/audit-trail-writer.md`

Do **not** write `docs/test/manual/**`. Do **not** invoke `.claude/subagents/eval-agent.md` or `/close-eval-gaps`.

## Enforce Rules

- `.claude/rules/00-global-governance.md`
- `.claude/rules/07-testing-and-quality.md`
- `.claude/rules/09-agent-orchestration.md`
- `.claude/rules/10-audit-trail.md`
- `.claude/rules/11-intake-planning-governance.md`
- `.claude/rules/17-test-results-logging.md`
- `.claude/rules/22-behavior-provenance-and-anti-invention.md`
- `.claude/rules/23-test-generation.md` (test-generation)
- `.claude/rules/31-untrusted-intake.md` (untrusted intake only)

## Use Templates

`test-cases-template.md`, `test-cases-br-coverage-template.md`, `test-package-review-template.md`, `br-tc-taxonomy.md`, `generic-step-denylist.md`, `intake-manifest.schema.md`, `audit-trail-template.md`, `plan-act-validate-refine-loop.md`

## Use Skills

`.claude/skills/br-coverage/SKILL.md`, `.claude/skills/quality/SKILL.md`

## Runtime Inputs

### Required

- Accepted BRD or story pack (`evals.rule_source`) — used later by `/run-eval`; required so design cites FR/BR

### Optional

- Prior implement-api/ui audits (optional for `--stop-after=design`)
- Untrusted intake (Figma extracts, Excel, CSV)

## Command-Specific Hardening

**Intake:** Untrusted inputs go through `test-intake-normalizer` and `python3 scripts/intake-safety-scan.py`. Injection (exit 2) blocks. PII (exit 1) requires human redaction. Trusted artifacts (BRD, stories, OpenAPI, checklists) are **not** scanned.

**Phase 1–1c:** Always write case bodies (full steps/expected; not matrix-only rows) and matrix. Classify BR Type **before** authoring negatives (`.claude/templates/br-tc-taxonomy.md`). Heuristic bulk scripts are forbidden.

**Phases 2–2b:** Coverage gate then Pending Approval. FAIL → expand cases; **no** `/run-tests`. Agents **Must NOT** set package Approval to Approved.

**Out of scope:** Manual UAT catalog generation/refresh; JUnit/Vitest/Playwright script generation; suite execution; eval-agent; `/close-eval-gaps`. Those belong to `/run-tests` and `/run-eval`.

**ASSUMPTION-PCC-002:** implement-api/implement-ui are **not** blocked for missing expand-gate PASS. Slice tests remain on implement-*.

## Execution Policy

Plan → Act → Validate → Refine (max 3 ceiling). Iteration 1 Validate pass → stop. Refine only from findings. Escalate with owners after iteration 3.

## Execution flow

| Phase | Role | Artifact |
|-------|------|----------|
| **Intake** (when untrusted inputs present) | test-intake-normalizer | `artifacts/test-intake/<date>-manifest.json` |
| **1 Cases** | quality-agent → test-agent + automation-companion-author | `docs/test-cases.md` |
| **1b Matrix** | tc-traceability-mapper | the index table in `docs/test-cases.md` |
| **1c Quality** | tc-completeness-validator + tc-step-quality-validator | case bodies |
| 2 Coverage gate | quality-agent → br-coverage-validator (`pre-script`) | `docs/test-cases-br-coverage.md` — only writer; FAIL → expand cases; **no `/run-tests`** |
| 2b Human package | quality-agent | `docs/quality/test-package-review.md` **Pending Approval** (PASS only) |

If `--stop-after=design`: complete after cases + matrix + quality validators; skip Phases 2–2b.

## Decision logic

- If `evals.rule_source` missing → register Open DQ; refuse.
- If untrusted intake scan exit 2 → refuse cases until the file is cleaned.
- If untrusted intake scan exit 1 → refuse until redaction or dated waiver.
- If coverage FAIL → expand cases; do not request human approval.
- If requirements unclear → **ask user**; do not invent.

## Clarification Protocol

After resolve-before-ask, register Open DQ when `evals.rule_source` is missing or untrusted intake is blocked. Do not invent FR/BR. Do not STOP for a numbered clarification round except the human approval gate (Phase 2b) and PII-redaction halt. Still refuse when Required rule_source is absent.

## Artifact persistence

- `artifacts/test-intake/<date>-manifest.json` (when intake ran)
- `docs/test-cases.md` (Phase 1)
- the index table in `docs/test-cases.md` (Phase 1b)
- `docs/test-cases-br-coverage.md` (Phase 2)
- `docs/quality/test-package-review.md` (Phase 2b, PASS only)
- `artifacts/audit/<date>-expand-test-coverage-<task>.md` (includes Intake + companion quality metrics)

## Definition of Done

### Phases 1–1c (always; also `--stop-after=design`)

- [ ] `docs/test-cases.md` written with **full** steps + expected per case (not matrix-only)
- [ ] the index table in `docs/test-cases.md` indexes those cases
- [ ] Every distinct situation named by an in-scope FR/BR has its own case (happy path, each cited error, each cited boundary, each cited gate). One case for the whole rule is a gap. Blocked rules have one documentation case with owner and reason
- [ ] `execution_layer` ∈ {api, IT, uat, integration, blocked}
- [ ] `source_path` populated when Automated ≠ NONE / not Blocked
- [ ] Negatives and boundary cases exist for every error, invalid input, limit, and gate the source states. Do not add a situation the source does not state
- [ ] Zero generic step placeholders (denylist) in case steps
- [ ] Every Constraint negative cites the BR’s exact error code + field from Source
- [ ] Completeness + step-quality validators PASS on case bodies
- [ ] Quality metrics table in expand audit
- [ ] All cases cite source FR/BR; no invented behaviors
- [ ] Manual UAT catalog was **not** created or refreshed
- [ ] Catalog was **not** produced by a heuristic generator script

### Phases 2–2b (full run; N/A for `--stop-after=design`)

- [ ] Untrusted intake scanned or documented skipped (trusted-only)
- [ ] `docs/test-cases-br-coverage.md` Status **PASS** with coverage ratio (Phase 2)
- [ ] `docs/quality/test-package-review.md` exists with **Pending Approval** (agents did not self-approve)
- [ ] No silent BR skips
- [ ] Audit written; harness updated (phase-changing)
- [ ] Executable scripts, test runs, and eval were **not** performed

## Next command

**Next command (after human sets Approval = Approved):** `/run-tests`

After `--stop-after=design`: `/expand-test-coverage` Phases 2–2b when the gate/package is ready.

```
✅ /expand-test-coverage complete.
**Next command:** /run-tests (after test-package-review Approved)
```
