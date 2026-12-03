# Solution Architecture - Regulatory Change Implementation Accelerator (Pilot)

Version 0.1 (draft). Status: for architecture review.

## 1. Purpose and principles

This document describes the components, data flows and deployment for the pilot. It applies the following principles:

1. **Humans decide, the system proposes.** No output is used downstream without a recorded human decision.
2. **Read-only toward source systems.** The pilot reads inventory and writes only to its own store.
3. **Every output is traceable.** Each record stores its source and the versions of the prompt and model used.
4. **Synthetic data until approved.** Non-synthetic data enters only after data protection sign-off.
5. **Replaceable parts.** The model provider, the inventory connectors and the ticketing integration sit behind interfaces so they can change without rewriting the core.

## 2. Context

```
 Regulator sources ──► Circular intake ──► Accelerator core ◄── Inventory connectors
 (files uploaded                              │   │                 (API catalogue,
  manually in pilot)                          │   │                  schema metadata,
                                              │   │                  rule repository,
                                              │   │                  report definitions,
                                              │   │                  test repository)
                                              │   ▼
                                              │  Approved model deployment (Claude)
                                              ▼
                              Review workspace (SMEs, architects, BAs, QA)
                                              │
                                              ▼
                       Evidence store ──► Exports (PDF, CSV, manifest)
```

## 3. Components

| Component | Responsibility | Pilot implementation |
|---|---|---|
| Circular intake | Accept files, store originals, compute hashes, extract text | File upload with OCR for scanned files |
| Versioning | Track circular versions and detect changed clauses | Hash and clause-level comparison |
| Extraction service | Build the prompt, call the model, validate output | Prompt templates under version control |
| Inventory store | Hold inventory items, their relationships and last refresh date | Structured store loaded from exports |
| Retrieval service | Shortlist inventory candidates for an obligation | Domain tags and keyword match; semantic search as an option after the pilot |
| Impact service | Ask the model for ranked links with reasons, validate them | Same pattern as extraction |
| Change service | Draft gap analysis, change packages and test scenarios | Prompt templates; outputs stored as drafts |
| Review workspace | Show proposals, capture decisions, show the dashboard | Web interface or a controlled spreadsheet-based workflow for the first sprint (decision in section 9) |
| Decision log | Append-only record of human decisions | Append-only table with no update or delete rights |
| Evidence service | Build the evidence pack and its manifest | Scheduled and on-demand export |
| Configuration | Thresholds, model identifiers, alert rules | Version-controlled configuration file |

## 4. Data flow

1. A circular is uploaded. The original file is stored and its hash is recorded.
2. Text is extracted. The extraction service sends the text and prompt to the model.
3. Valid obligations are stored as `proposed`. The reviewer approves, edits or rejects each one.
4. Approved obligations go to the retrieval service. The shortlist and obligation are sent to the model for impact links.
5. The architect confirms or changes links.
6. Confirmed links and approved obligations feed the change service, which produces drafts.
7. Reviewers accept or reject drafts. Accepted items enter the traceability matrix and the test scope.
8. The evidence service exports the record for each circular.

Every step writes to the decision log and records the prompt version and model version used.

## 5. Model usage

- **Calls:** one extraction call per circular (or per changed clause on amendment), one impact call per approved obligation, one change package call per approved obligation.
- **Inputs:** circular text, obligation JSON, inventory excerpts. No customer records.
- **Outputs:** JSON validated against schema before storage. Invalid output is rejected.
- **Controls:** the model deployment and its data terms are approved by IT security and compliance before use. The prompt templates are versioned, and each change is recorded in the prompt changelog with the evaluation result.
- **Evaluation:** a labelled set of circulars and impact links is maintained. Precision, recall and F1 are measured for each prompt or model version before it is used on live circulars.

## 6. Data

| Data | Source | Stored where | Personal data |
|---|---|---|---|
| Circulars | Regulator publications | Document store | No |
| Inventory metadata | API catalogue, schema metadata, rule repository, report definitions, test repository | Inventory store | No (metadata only; no row data) |
| Obligations, links, drafts | Model output and reviewer edits | Pilot store | No |
| Decision log | Reviewer actions | Append-only table | Reviewer identity only |
| Evidence packs | Generated | Evidence store | No |

**Exclusions:** production customer records, row-level data and personal identifiers are not loaded. If a sample is needed to test a rule, the data is synthetic or masked before it enters the pilot.

## 7. Integration

| System | Direction | Pilot method | Post-pilot method |
|---|---|---|---|
| API catalogue | Read | Export file | Scheduled read through the catalogue's interface |
| Database metadata | Read | Export of table and column metadata | Scheduled metadata extraction |
| Rule repository | Read | Export of rule definitions | Scheduled read through the repository's interface |
| Report definitions | Read | Export | Scheduled read |
| Test repository | Read; export of drafts | Export; manual import | Two-way integration after QA approval |
| Ticketing (Jira or ServiceNow) | Export | CSV import | Two-way integration |
| Source control | Propose changes | Not used in pilot | Pull request creation after approval |

## 8. Security and access

- **Identity:** all users sign in through the institution's identity provider. Roles map to the approver roles in the business requirements.
- **Least privilege:** SMEs approve obligations; architects confirm links; engineers and BAs accept change packages; QA approves tests; auditors read the evidence store only.
- **Encryption:** data is encrypted at rest and in transit. Keys are held in the institution's key management service.
- **Secrets:** model API keys and connector credentials are stored in a secrets vault. They never appear in source control, logs or prompts.
- **Logging:** access and actions are logged with identity, timestamp and object. Logs are retained according to policy.
- **Network:** the model endpoint is reached only through approved network paths. Outbound traffic is limited to the approved deployment.
- **Testing:** penetration testing is completed before any non-synthetic data is loaded.

## 9. Deployment

| Environment | Purpose | Data |
|---|---|---|
| Development | Build and unit tests | Synthetic only |
| Pilot | Pilot users and evaluation | Synthetic, then approved pilot circulars after sign-off |
| Production (post-pilot) | Live use | Live circulars and approved inventory |

**Decision required (AD-1):** whether the review workspace is a web application built during the pilot, or a controlled spreadsheet and file workflow for the first sprint. Recommendation: the controlled workflow for weeks 1 to 3, moving to a web application if the pilot proceeds.

## 10. Quality attributes

| Attribute | Target | Source |
|---|---|---|
| Extraction time | 100-page circular within 15 minutes | NFR-01 |
| Dashboard response | 95th percentile within 3 seconds at pilot load | NFR-02 |
| Availability | 99.5% in business hours | NFR-03 |
| Explainability | Source and model version shown for each output | NFR-04 |
| Accessibility | WCAG 2.1 AA for any web interface | NFR-05 |
| Reproducibility | Same input and versions give comparable output, checked by evaluation | NFR-04, NFR-07 |

## 11. Architecture decisions

| ID | Decision | Status | Rationale |
|---|---|---|---|
| AD-1 | Review workspace form (web application or controlled file workflow) | Open | Trade-off between build effort and early SME usability |
| AD-2 | Shortlist method for impact mapping (tags, keywords or semantic search) | Open | Semantic search needs an embedding service; start with tags and keywords |
| AD-3 | Storage of obligations and links (relational tables) | Proposed | Simple to query and audit; supports append-only logs |
| AD-4 | Structured outputs validated against JSON schema before storage | Accepted | Prevents unvalidated model output entering the record |
| AD-5 | No write access to source systems during the pilot | Accepted | Keeps human approval as the only route to change |

## 12. Risks specific to architecture

| Risk | Mitigation |
|---|---|
| Inventory export is stale | Show last refresh date; block links to items missing from the current version |
| Model output format changes after a model update | Schema validation and evaluation before any model change goes live |
| Retrieval misses the right item | Evaluation of recall on the labelled impact set; manual addition by architect |
| Decision log is altered | Append-only storage with no update rights; export hashes in the evidence manifest |
