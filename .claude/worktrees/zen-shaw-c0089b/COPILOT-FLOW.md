# Copilot command flow

Operator slash surface when running this factory **in GitHub Copilot** (VS Code Chat, Copilot CLI, or Copilot coding agent). Same catalog and spine as Cursor and Claude Code; different runtime (`.github/`, `copilot-instructions.md`, prompt files, custom agents).

Human gates are mandatory. Orchestrator refuses the next phase until the gate is satisfied or a waiver is in `docs/harness/decisions.md`.

Every command writes `artifacts/audit/<YYYY-MM-DD>-<command>-<task>.md` and tells the user **Next command**. Phase-changing commands (rule 10) update `docs/harness/progress.md` via harness-updater; the board includes `/validate-kpi-metrics` between `/review-changes` and `/application-summary`.

Cursor twin: [CURSOR-FLOW.md](CURSOR-FLOW.md). Claude Code twin: [CLAUDE-FLOW.md](CLAUDE-FLOW.md).

## Locked execute spine

```
/implement-api → /implement-ui → /expand-test-coverage → [human: test-package Approved] → /run-tests → /run-eval → /review-changes → /application-summary
```

Batch: `/deliver-sprint` runs the same spine after the plan is **Approved**. **STOP** after expand Pending Approval.  
Surgical: `/apply-requirements` → `/review-changes` (run `/run-eval` first if no ledger).  
Reactive: `/fix-issue` (not a sprint SP item).

Do **not** add public `/generate-backend`, `/generate-frontend`, or `/wire-*` commands.

```mermaid
flowchart TD
  subgraph intake [1 Intake]
    US["/generate-user-story"]
    BRD["/generate-brd"]
    SK["/ingest-figma-sketch"]
    DS["/figma-to-nextjs"]
  end

  subgraph plan [2 Plan]
    PGS["/plan-governed-stories"]
    PS["/plan-sprint"]
    PBC["/plan-bounded-context"]
  end

  subgraph execute [3 Execute]
    API["/implement-api"]
    UI["/implement-ui"]
    TEST["/expand-test-coverage"]
    PKG["Human: test-package Approved"]
    RUN["/run-tests"]
    EVAL["/run-eval"]
    REV["/review-changes"]
    KPI["/validate-kpi-metrics"]
    SUM["/application-summary"]
  end

  subgraph batch [Batch]
    DEL["/deliver-sprint"]
  end

  US --> PGS
  BRD -->|"domain review"| PS
  SK --> UI
  DS --> UI
  PGS -->|"Approved"| DEL
  PS -->|"Approved"| DEL
  PBC -->|"Approved"| DEL
  DEL --> API
  API --> UI
  UI --> TEST
  TEST --> PKG
  PKG --> RUN
  RUN --> EVAL
  EVAL --> REV
  REV --> KPI
  KPI --> SUM
```

## Full map

| Stage | Command | Primary agent | Next |
|-------|---------|---------------|------|
| Intake | `/generate-user-story` | business-analyst-agent, then documentation-agent (mode `tech-spec`) | `/plan-governed-stories` |
| Intake | `/generate-brd` | requirements-agent | Domain review, then `/plan-sprint` |
| Ingest | `/ingest-figma-sketch` | frontend-agent | `/implement-ui` or `/generate-user-story` |
| Ingest | `/figma-to-nextjs` | frontend-agent (mode `design-system`) | `/implement-ui` |
| Plan | `/plan-governed-stories` | planner-agent (mode `governed`; internal gap-identifier) | `/implement-api` after **Approved** |
| Plan | `/plan-sprint` | planner-agent (mode `sprint`; internal gap-identifier) | `/deliver-sprint` or `/implement-api` after **Approved** |
| Plan | `/plan-bounded-context` | planner-agent (mode `bounded-context`; internal gap-identifier) | `/deliver-sprint` after **Approved**; prior context must be Done or waived |
| Batch | `/deliver-sprint` | orchestrator-agent | locked spine below |
| Execute 1 | `/implement-api` | backend-agent + api-agent + data-agent (ddl if needed) | `/implement-ui` |
| Execute 2 | `/implement-ui` | frontend-agent (wiring **gate**) | `/expand-test-coverage` |
| Execute 3 | `/expand-test-coverage` | quality-agent + test-agent (design only) | `/run-tests` after test-package **Approved** |
| Gate | test-package review | human | `/run-tests` |
| Execute 4 | `/run-tests` | quality-agent + backend-agent + frontend-agent | `/run-eval` |
| Execute 5 | `/run-eval` | quality-agent + eval-agent | `/review-changes` (`/close-eval-gaps` if auto_fix open) |
| Inner | `/close-eval-gaps` | orchestrator-agent + eval-agent | resume `/run-eval` |
| Execute 6 | `/review-changes` | code-review-agent + security-agent | `/validate-kpi-metrics` then `/application-summary` |
| Quality | `/validate-kpi-metrics` | quality-agent (mode `kpi`) | `/pr-assist` if GO |
| Execute 7 | `/application-summary` | documentation-agent (mode `summary`) | `/pr-assist` |
| Surgical | `/apply-requirements` | change-agent (mode `cited`) | `/review-changes` (or `/expand-test-coverage` if remaining FR/BR gaps) |
| Reactive | `/fix-issue` | backend-agent and/or frontend-agent (mode `fix`) | `/review-changes` if API/schema/security; else `/pr-assist` |
| Data | `/prepare-cutover` | data-agent (mode `cutover`) | `/compliance-check` |
| Cleanup | `/cleanup-code` | change-agent (mode `cleanup`) | `/review-code` |
| Review | `/review-code` | code-review-agent | owning agents fix |
| Live API | `/validate-api-endpoints` | test-agent (mode `live`) | `/review-changes` |
| Docs | `/generate-docs` | documentation-agent | `/pr-assist` |
| Docs | `/pr-assist` | documentation-agent (mode `pr`) | human opens PR |
| Compliance | `/compliance-check` | security-agent (mode `compliance`) | `/sprint-handoff` |
| Perf | `/performance-test` | sre-agent (mode `perf`) | `/validate-kpi-metrics` (KPI-12) |
| SAST | `/sast-scan` | security-agent (mode `sast`) | `/dast-scan` or `/review-changes` |
| DAST | `/dast-scan` | security-agent (mode `dast`) | `/threat-profile` or `/review-changes` |
| Threat | `/threat-profile` | security-agent (mode `threat`) | `/review-changes` or `/compliance-check` |
| Architecture | `/propose-architecture` | documentation-agent (mode `architecture`) | `/plan-sprint` or `/generate-infra` (optional) |
| Handoff | `/daily-handoff` | handoff-agent (mode `daily`) | `/sprint-handoff` at boundary |
| Handoff | `/sprint-handoff` | handoff-agent (mode `sprint`) | next sprint |
| Stack | `/generate-python-module` | backend-agent (mode `python`) | `/expand-test-coverage` |
| Infra | `/generate-infra` | infra-agent (mode `terraform`) | `/pr-assist` |
| Infra | `/generate-github-workflow` | infra-agent (mode `workflow`) | `/pr-assist` |

## Human gates

| After | Stop until |
|-------|------------|
| `/generate-brd` | BRD Accepted (or waiver in decisions.md) |
| `/generate-user-story` | Story pack reviewed if gaps are Blocking |
| `/plan-sprint` / `/plan-governed-stories` / `/plan-bounded-context` | Plan **Approved** |
| `/plan-bounded-context` | Prior context **Done** or waiver |
| `/fix-issue` Phase 1 | Human **proceed** on the fix plan |
| `/prepare-cutover` | Data-owner sign-off before destructive apply |
| `/deliver-sprint` | Intake Accepted **and** plan Approved; **STOP** after expand until test-package Approved |
| `/expand-test-coverage` | Test-package **Approved** before `/run-tests` |
| Release Go/No-Go | Human release owner |

## Internal order (not public commands)

`/generate-user-story`: INVEST pack (business-analyst-agent) → tech spec (documentation-agent mode `tech-spec`; cited NFRs only). Not a public `/write-tech-spec`.

`/plan-governed-stories` / `/plan-sprint` / `/plan-bounded-context`: gap-identifier (stories vs UX vs API vs data) → Proposed plan. Not a public `/gap-analysis`.

`/implement-api`: schema/DDL (data-agent ddl) → OpenAPI (api-agent gates) → Spring/Python slice → ValidationRule when BR validation changes (`validation-chain-generator`) → tests **run**.

`/implement-ui`: mockup/sketch or UX spec → components → FE↔BE wiring (required gate) → UI/e2e tests.

## Artifact chain

```
implement-api          → artifacts/test-results-<date>.md (API) + audit
implement-ui           → test-results + e2e evidence + audit
expand-test-coverage   → docs/test-cases.md + docs/test-matrix.md + docs/test-cases-br-coverage.md + docs/quality/test-package-review.md
run-tests              → generated tests + artifacts/test-results-<date>.md + defect/heal issues
run-eval               → evals/product/results + completeness ledger + fix-queue
review-changes         → artifacts/audit/<date>-review-changes.md (consumes ledger; no eval-agent)
validate-kpi-metrics   → docs/quality/kpi-validations/ + GO/NO_GO
performance-test       → docs/performance/** or artifacts/perf/** + audit
sast-scan              → artifacts/security/<date>-sast-findings.md + audit
dast-scan              → artifacts/security/<date>-dast-findings.md + audit
threat-profile         → artifacts/security/<date>-threat-profile.md + threat-hunt.md + audit
application-summary    → summary + harness progress/decisions
```

## Two Figma paths (do not merge)

| Input | Command |
|-------|---------|
| Screenshot / node image | `/ingest-figma-sketch` |
| Design-system file URL with node-id | `/figma-to-nextjs` |
| Process whiteboard | whiteboard skill — not a page |

See also [AGENTS.md](AGENTS.md). Cursor always-on: [`.cursorrules`](.cursorrules). Claude Code: [CLAUDE.md](CLAUDE.md) + [CLAUDE-FLOW.md](CLAUDE-FLOW.md). GitHub Copilot: [`.github/copilot-instructions.md`](.github/copilot-instructions.md) + [COPILOT-FLOW.md](COPILOT-FLOW.md).

## Not ported from Costco `.github/agents`

Costco Copilot extras that **conflict** with this factory's lock are omitted: docker agent, GCP workflow agent, perf agent, and any 20th primary. This drop-in is the **same 19-primary SDLC catalog** in Copilot file format.
