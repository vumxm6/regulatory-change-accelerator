# Governance and Risk - Regulatory Change Implementation Accelerator (Pilot)

Version 0.1 (draft). Status: for review by compliance, risk, internal audit and data protection.

## 1. Purpose

This document sets out how the pilot is governed: who decides what, which controls apply, how the AI components are managed as models, and how risks are recorded and reviewed.

## 2. Governance principles

1. **Accountability stays with people.** The platform proposes. The named role approves.
2. **Nothing moves forward unseen.** Each output has a recorded decision before it is used.
3. **Every output is explainable.** Source references and scores are shown with each result.
4. **Data is limited by design.** Only the data needed for the task is sent to the model.
5. **Models are managed like other models.** They are inventoried, validated, monitored and changed under control.

## 3. Roles and responsibilities (RACI)

R = responsible, A = accountable, C = consulted, I = informed.

| Activity | Compliance SME | Compliance head | Solution architect | Engineering lead | BA | QA lead | Internal audit | DPO | IT security |
|---|---|---|---|---|---|---|---|---|---|
| Approve obligation | R | A | I | | | | I | | |
| Confirm impact link | C | I | R, A | C | | | | | |
| Accept change package | C | I | C | A | R | C | | | |
| Approve test scenarios | | | C | C | C | R, A | | | |
| Approve data handling | | C | | | | | | A | C |
| Approve model deployment and terms | C | C | C | | | | C | C | A, R |
| Change prompt or model version | | A | C | R | | C | I | C | C |
| Export and review evidence pack | I | C | I | | | | R, A | | |
| Pilot go or no-go | A (sponsor) | C | C | C | I | I | C | C | C |

## 4. Human decision points

| Point | Decision | Who | Recorded as |
|---|---|---|---|
| DP-1 | Obligation approved, edited or rejected | Compliance SME | Decision log |
| DP-2 | Circular moves to reviewed | Compliance SME | Decision log |
| DP-3 | Impact link confirmed or removed | Architect | Decision log |
| DP-4 | Change package accepted, edited or rejected | Engineering lead, with BA and QA | Decision log |
| DP-5 | Test scenarios approved | QA lead | Decision log |
| DP-6 | Prompt or model version changed | Compliance head, with engineering lead | Prompt changelog and decision log |
| DP-7 | Evidence pack released to audit | Internal audit | Decision log |

No object can skip a decision point. The system enforces this through its states (see the functional specification).

## 5. Controls

### 5.1 Process controls

| ID | Control | Type | Evidence |
|---|---|---|---|
| C-01 | Obligations are not used before SME approval | Preventive | State machine; decision log |
| C-02 | Impact links are not used before architect confirmation | Preventive | State machine; decision log |
| C-03 | Every output has a source reference and score | Preventive | Schema validation at storage |
| C-04 | Rejected or edited outputs keep the reason | Detective | Decision log check |
| C-05 | Decision log is append-only | Preventive | Storage permissions; hash chain or equivalent |
| C-06 | Evidence pack manifest matches the exported files | Detective | Hash check on export |
| C-07 | Change packages are drafts until accepted | Preventive | Status field; no write path to source systems |

### 5.2 Technical controls

| ID | Control | Type | Evidence |
|---|---|---|---|
| T-01 | Model output validated against JSON schema before storage | Preventive | Validation log |
| T-02 | Personal identifiers removed or masked before any model call | Preventive | Pre-processing check; sample audit of prompts |
| T-03 | Model endpoint reached only through approved network paths | Preventive | Network configuration review |
| T-04 | Credentials held in a secrets vault | Preventive | Vault audit; secret scanning in source control |
| T-05 | Access by role; least privilege | Preventive | Access review each quarter |
| T-06 | Prompt and model versions recorded with each output | Detective | Output metadata |
| T-07 | Penetration test before non-synthetic data | Preventive | Test report |

## 6. Model risk management

The AI components are treated as models within the institution's model risk framework.

### 6.1 Model inventory

| Model component | Use | Risk tier (proposed) | Owner |
|---|---|---|---|
| Extraction model (Claude, approved deployment) | Obligation extraction | High (affects compliance interpretation) | Compliance head |
| Impact model (Claude, approved deployment) | Impact link proposals | High | Solution architect |
| Change model (Claude, approved deployment) | Draft change packages and tests | Medium (drafts only, reviewed) | Engineering lead |
| Shortlist method (rules and keywords) | Candidate selection | Medium | Solution architect |

The risk tier is confirmed by the model risk function before the pilot starts.

### 6.2 Validation

Before a component is used on live circulars:

1. **Accuracy:** measured against the labelled set. Precision, recall and F1 are recorded for obligations and impact links, overall and by action type.
2. **Stability:** the same input run three times gives outputs whose differences are recorded and reviewed.
3. **Error analysis:** the types of error are classified (missed obligation, wrong action type, wrong value, unsupported impact link). The most frequent error type has a documented mitigation.
4. **Independent review:** the model risk function reviews the validation results before go-live.

### 6.3 Monitoring

- Accuracy is re-measured on each new labelled circular set and on each prompt or model change.
- Reviewer rejection rates are tracked per circular. A rising rejection rate triggers a review of the prompt and model.
- Any change to prompt or model version follows DP-6 and is recorded in the prompt changelog.

### 6.4 Change control

A change to prompt, model version, shortlist rules or validation rules requires:
1. A written reason in the prompt changelog.
2. Re-measurement on the labelled set.
3. Approval by the compliance head and the engineering lead (DP-6).
4. A note to internal audit.

## 7. Data protection

- **Data minimisation:** only circular text, obligation records and inventory metadata are sent to the model. Row-level data and customer records are excluded.
- **Personal identifiers:** the following are excluded from any model call and from any stored output: national identifiers and similar government IDs, tax IDs, card numbers, and patient records.
- **Synthetic data:** used for development and testing until the data protection officer records approval.
- **Data residency and retention:** follow the institution's policy. The model provider's retention and training terms are confirmed in writing before live use.
- **Subject access and deletion:** no personal data is stored in the pilot, so these requests are not expected. If that changes, the data protection officer reviews the design.

## 8. Internal audit

Internal audit receives:
- this governance document and the controls list
- the decision log for each pilot circular
- the evidence pack and its manifest
- the prompt changelog and evaluation results
- the access review results

Internal audit may sample any circular and trace it from source clause to test and report.

## 9. Risk register

Likelihood and impact are rated 1 (low) to 5 (high). Score is likelihood times impact.

| ID | Risk | L | I | Score | Mitigation | Owner | Status |
|---|---|---|---|---|---|---|---|
| R-01 | Model misreads a circular and the error passes SME review | 3 | 5 | 15 | Source quote check (C-03); confidence flag; SME review (DP-1); evaluation (6.2) | Compliance head | Open |
| R-02 | Impact link missed, so a change item omits a system | 3 | 4 | 12 | Recall measured on labelled set; architect review (DP-3); manual addition | Solution architect | Open |
| R-03 | Personal data sent to the model | 2 | 5 | 10 | Masking (T-02); synthetic data until sign-off; sample audit of prompts | DPO | Open |
| R-04 | Reviewers accept drafts without proper review | 3 | 4 | 12 | Draft status (C-07); decision reasons (C-04); reviewer rejection monitoring | Engineering lead | Open |
| R-05 | Inventory export is out of date | 4 | 3 | 12 | Last refresh date shown; links blocked for items not in current version | Solution architect | Open |
| R-06 | Model update changes output without notice | 2 | 4 | 8 | Version pinning; re-measurement before any change (6.4) | Engineering lead | Open |
| R-07 | Decision log altered or lost | 1 | 5 | 5 | Append-only storage (C-05); backups; hash check in manifest (C-06) | Engineering lead | Open |
| R-08 | Low SME adoption leaves pilot without evidence | 3 | 3 | 9 | SME time committed before kickoff; short review sessions; measure review time | Compliance head | Open |
| R-09 | Scope grows beyond the pilot domain | 3 | 2 | 6 | Pilot scope locked; additional domains go to backlog | Product owner | Open |
| R-10 | Unapproved model deployment or data terms | 2 | 5 | 10 | No live circular until IT security and compliance sign-off (business constraint) | IT security | Open |

Reviewed at each sprint review and at the go or no-go decision. Risks with a score of 12 or more are escalated to the executive sponsor.

## 10. Approvals

| Approval | Approver | Status |
|---|---|---|
| Governance framework | Compliance head and Chief Risk Officer | Pending |
| Model risk tier and validation plan | Model risk function | Pending |
| Data protection design | Data protection officer | Pending |
| Controls design | Internal audit (review, not approval) | Pending |
