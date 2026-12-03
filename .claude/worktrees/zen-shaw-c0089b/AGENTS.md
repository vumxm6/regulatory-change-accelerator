# Agent catalog

Commands invoke **orchestrator-agent** → primary agent → subagents. Cursor: `.cursor/agents/<name>.md`. Claude Code: `.claude/agents/<name>.md` (see [CLAUDE-FLOW.md](CLAUDE-FLOW.md)). GitHub Copilot: `.github/agents/<name>.agent.md` (see [COPILOT-FLOW.md](COPILOT-FLOW.md)). Catalogs are **flat** — no `api/` / `backend/` domain folders.

Nineteen primary agents. Commands stay; absorbed specialists are **modes or check gates**, not peer agents.

## Orchestrator

| Agent | Must NOT |
|-------|----------|
| orchestrator-agent | Write production code; write `docs/harness/**` (only harness-updater) |

## Intake and analysis

| Agent | Owns | Must NOT |
|-------|------|----------|
| requirements-agent | Transcript → BRD | Approve BRD; invent uncited FR/BR |
| business-analyst-agent | Docs/CSV → story pack; cited UX tables | Invent schema; skip INVEST; write a BRD; Figma codegen |
| reverse-engineering-agent | Evidence-backed rule catalogs | Invent fields; write modern product code |

## Planning

| Agent | Owns | Must NOT |
|-------|------|----------|
| planner-agent | `/plan-governed-stories`, `/plan-sprint`, `/plan-bounded-context` | Start execution; emit generate-* steps; invent DDL/API; auto-start the next context |

## Execution

| Agent | Owns | Must NOT |
|-------|------|----------|
| backend-agent | API module (Java or Python per config); `/fix-issue` mode `fix` | Change BR meaning; write UI; embed secrets; implement a fix before **proceed** |
| frontend-agent | UI module + wiring **gate**; `/fix-issue` mode `fix`; `/figma-to-nextjs` mode `design-system` | Change BR meaning; write API business logic; public `/wire-*`; paper over API bugs in the UI |
| api-agent | Contract design **and** OpenAPI↔DTO sync (two gates) | Implement controllers; redesign silently during implement |
| infra-agent | Terraform/cloud **and** GitHub Actions YAML | Broad IAM without escalate; embed secrets |
| data-agent | Additive SQL **and** cutover mapping | DROP without quoted story AC; destructive cutover without human gate |
| change-agent | Scaffold / cited `/apply-requirements` / cleanup | Invent uncited behavior; silent semantic change; sneak domain into scaffold |

## Quality (thin coordinator + specialists)

| Agent | Owns | Must NOT |
|-------|------|----------|
| quality-agent | Coordinate `/expand-test-coverage` (design + gate + Pending Approval), `/run-tests`, `/run-eval`; `/validate-kpi-metrics` mode `kpi` | Write product tests; lower gates; self-approve test packages; heuristic KPI scores as a gate |
| test-agent | Test cases md + matrix (design on expand); scripts/run on `/run-tests` after PASS + Approved; slice tests on implement/apply; BDD; live probes; result logs | Lower coverage floors; invent AC; fabricate counts; script gap tests before coverage PASS or package Approved; write coverage file |
| security-agent | OWASP / secrets / SCA / SAST / DAST / threat profile+hunt + non-HIPAA compliance | Ship unowned criticals; mark compliant without evidence; write exploits; scan third-party production |
| code-review-agent | Read-then-report review | Mutate source while reviewing |
| eval-agent (subagent) | Graders + completeness ledger + fix-queue on `/run-eval` only | Patch product; disable JaCoCo; treat silence as pass; skip always-on safety or agent-result families; run from expand or review |

## Docs / ops / release

| Agent | Owns | Must NOT |
|-------|------|----------|
| documentation-agent | Summary, PR packs, tech specs; `/propose-architecture` mode `architecture` | Implement features; invent NFRs; Accept ADRs |
| sre-agent | SLO, runbook, DR, `/performance-test` evidence | Invent baselines; page without runbook; load-test third-party production |
| release-agent | Go/No-Go + canary/train | GO with undocumented criticals; skip rings without decision log |
| handoff-agent | Daily and sprint handoffs | Invent work from git; include secrets |

There is **no `packs/` overlay**. Figma DS, bounded-context, data migration, ValidationRule, and KPI scorecards are core. HIPAA overlay, IBM i / DSPF, Copilot docker/perf agents, and reverse `/phase-*` wrappers are not in this factory. Figma DS is frontend-agent mode `design-system` (`/figma-to-nextjs`).

## Loop

Build/quality: **Plan → Act → Validate → Refine** (max 3 ceiling; stop when iteration 1 Validate passes).  
Intake/reverse/handoff: **Plan → Act → Observe → Reflect** (max 3 ceiling; stop when iteration 1 Observe passes).  
Audit + harness required. Ask back when inputs fail the Required checklist.
Java API/tests: templates own structure; persist vars; `tools/templates/render_check.py` must PASS. Agent-owned only per hybrid_policy.
