# UST AI Factory — Assets Library

Portable agentic SDLC factory for Cursor, Claude Code, **and** GitHub Copilot.

## Training kit

Hands-on **12-command spine** (11 public + `/close-eval-gaps`) with master governance parity (rules, harness, hooks, product evals): [workshop/README.md](workshop/README.md).

| Kit | Path |
|-----|------|
| Cursor | [workshop/starter-kits/cursor/](workshop/starter-kits/cursor/README.md) |
| Claude Code | [workshop/starter-kits/claude/](workshop/starter-kits/claude/README.md) |
| GitHub Copilot | [workshop/starter-kits/copilot/](workshop/starter-kits/copilot/README.md) |

Teaching blueprints: [workshop/factory-anatomy/](workshop/factory-anatomy/).

## Install

### Cursor
Copy `.cursor/` **and** root [`.cursorrules`](.cursorrules) (same role as `CLAUDE.md`). Merge `config.yaml.example` → `.cursor/config.yaml`. Cursor also loads [`.cursor/rules/cursor-factory-governance.mdc`](.cursor/rules/cursor-factory-governance.mdc) (`alwaysApply`). Operator map: [CURSOR-FLOW.md](CURSOR-FLOW.md).

### Claude Code
Copy `.claude/` + root `CLAUDE.md`. Merge `config.yaml.example` → `.claude/config.yaml`. Operator map: [CLAUDE-FLOW.md](CLAUDE-FLOW.md). Rename `.mcp.json.example` if you use Figma/Playwright MCP.

### GitHub Copilot
Copy `.github/` factory paths (keep any existing Actions workflows). Merge `config.yaml.example` → `.github/config.yaml`. Copilot loads [`.github/copilot-instructions.md`](.github/copilot-instructions.md) automatically. Operator map: [COPILOT-FLOW.md](COPILOT-FLOW.md).

Shared: `java_master_templates/`, `java_test_templates/`, `docs/harness/` starters, `evals/`, `tools/figma/validate.py`, `tools/templates/render_check.py`. Enable git hooks: `git config core.hooksPath .githooks`.

## Two requirements commands (keep separate)

| Command | Agent | Input | Output |
|---------|-------|-------|--------|
| `/generate-user-story` | business-analyst-agent | Docs, BR catalog, or CSV | Techno-functional story pack + cited tech spec |
| `/generate-brd` | requirements-agent | Transcript + supporting docs | BRD draft (Pending Domain Review) |

Figma **link** (`/figma-to-nextjs`) and Figma **sketch** (`/ingest-figma-sketch`) are ingest, not a third requirements author.

## One execute spine

```
/implement-api → /implement-ui → /expand-test-coverage → [human: test-package Approved] → /run-tests → /run-eval → /review-changes → /application-summary
```

Batch: `/deliver-sprint` (same spine; **STOP** after expand Pending Approval). Surgical: `/apply-requirements` then `/review-changes`.

Satellites (not on the spine, not extra primaries): `/performance-test`, `/sast-scan`, `/dast-scan`, `/threat-profile`.

Command map: [CURSOR-FLOW.md](CURSOR-FLOW.md) (Cursor), [CLAUDE-FLOW.md](CLAUDE-FLOW.md) (Claude Code), or [COPILOT-FLOW.md](COPILOT-FLOW.md) (GitHub Copilot). Phase-by-phase operator guides: [docs/factory/pipeline-phases/](docs/factory/pipeline-phases/).

## Always-on

- Plan → Act → Validate → Refine (build/quality) or Plan → Act → Observe → Reflect (intake/reverse). Max 3, then escalate.
- Every run writes `artifacts/audit/<date>-<agent>-<task>.md`.
- Phase changes update `docs/harness/progress.md`; decisions append to `docs/harness/decisions.md`.
- Ask back when required inputs are missing. Do not invent behavior.

There is **no `packs/` overlay**. Figma DS, bounded-context, data migration, ValidationRule, and KPI scorecards are core. Not in this factory: HIPAA overlay, IBM i / DSPF, Copilot docker/perf agents, reverse `/phase-*` wrappers.

See [AGENTS.md](AGENTS.md).
