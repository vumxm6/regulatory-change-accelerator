# Regulatory Change Implementation Accelerator - Pilot Documentation

This folder holds the specifications and planning documents for the pilot. Read them in the order below.

| Document | Audience | Purpose |
|---|---|---|
| [product-requirements.md](product-requirements.md) | Product owner, sponsors, delivery leads | What the pilot delivers, for whom, and how success is measured |
| [business-requirements.md](business-requirements.md) | Business sponsors, compliance, operations | Business case, process change, business rules and constraints |
| [functional-specification.md](functional-specification.md) | Analysts, engineers, QA | Detailed behaviour of each capability, data objects, states and acceptance criteria |
| [architecture.md](architecture.md) | Architects, engineers, IT security | Components, data flows, integrations and deployment |
| [governance-and-risk.md](governance-and-risk.md) | Compliance, risk, internal audit, data protection | Controls, human approvals, model risk and risk register |
| [requirements-workshop-notes.md](requirements-workshop-notes.md) | Workshop facilitators and participants | Capture template for requirement discussions, decisions and open questions |

## How the documents relate

The requirement IDs (FR-, NFR-, DR-, IR-, AC-) come from the original requirements document and are used unchanged across all documents, so a requirement can be traced from the business need through to the functional specification and the acceptance test.

## Status

| Item | Value |
|---|---|
| Version | 0.1 (draft for pilot kickoff) |
| Scope | One pilot domain (KYC and AML), two to three replayed circulars |
| Data | Synthetic only until data protection sign-off is recorded |
| Owner | Pilot product owner (to be named) |

## Conventions

- "Shall" marks a mandatory requirement. "Should" marks an expected but not mandatory behaviour. "May" marks an option.
- Items marked **TBC** are open and must be resolved at the decision point named in the document.
- Changes to these documents go through pull requests so that each change is reviewed.
