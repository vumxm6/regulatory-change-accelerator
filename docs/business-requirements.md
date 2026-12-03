# Business Requirements Document - Regulatory Change Implementation Accelerator (Pilot)

Version 0.1 (draft). Status: for pilot kickoff review.

## 1. Business context

The institution receives regulatory changes from several regulators. Each change can affect KYC and AML rules, lending norms, interest and fee calculation, regulatory reporting, grievance handling and record retention. A single circular often touches APIs, data stores, business rules, reports, customer journeys and test suites at once.

The current process has four business problems:

1. **Slow and uneven interpretation.** Compliance reads circulars and records interpretations in documents and email. The results are not structured, and different teams may read the same clause differently.
2. **Impact analysis depends on individuals.** Finding affected components relies on a few senior engineers. Analysis takes two to four weeks before build starts.
3. **Weak traceability.** Auditors cannot easily follow a path from a regulatory clause to a change, test or report. This leads to findings and rework.
4. **Deadline and quality risk.** Short effective dates lead to rushed changes and incomplete regression coverage.

## 2. Business objectives

| ID | Objective | Measure of success |
|---|---|---|
| BO-1 | Shorten the time from circular receipt to an approved impact assessment | Elapsed time compared with the manual baseline |
| BO-2 | Improve consistency of interpretation | Share of obligations stored with source reference and SME approval |
| BO-3 | Strengthen audit readiness | Evidence packs produced without manual assembly |
| BO-4 | Reduce regulatory change defects | Defects traced to regulatory changes after release |
| BO-5 | Keep control with accountable people | Share of outputs with a recorded human decision |

## 3. Stakeholders

| Stakeholder | Role in the pilot |
|---|---|
| Executive sponsor (Chief Compliance Officer or equivalent) | Approves the pilot, sets the go or no-go decision |
| Compliance head | Owns interpretation and SME time |
| Regulatory change manager | Owns the pilot backlog and baseline measurement |
| Solution architect | Owns the impact map and design decisions |
| Engineering lead | Owns acceptance of change packages |
| QA lead | Owns test scenarios and regression scope |
| Internal audit | Reviews evidence packs and control design |
| Data protection officer | Approves data handling |
| IT security | Approves the deployment and data terms |

## 4. Current and target process

### 4.1 Current process (as-is)

1. Circular is received by email or downloaded from the regulator's website.
2. Compliance reads the circular and writes an interpretation in a document.
3. The interpretation is discussed in meetings.
4. Engineers and architects identify affected systems from memory and documentation.
5. Requirements and change tickets are written by hand.
6. Test cases are updated manually.
7. Evidence is assembled for audit after the change is released.

### 4.2 Target process (to-be)

1. The circular is ingested and versioned. Amendments to earlier circulars are detected.
2. The accelerator proposes a structured list of obligations, each with its source clause.
3. A compliance SME reviews, edits or rejects each obligation. Nothing is used before approval.
4. The accelerator proposes affected inventory items with a reason and an impact score.
5. An architect confirms or changes the impact links.
6. The accelerator drafts gap analysis, user stories, change proposals and test scenarios.
7. The business analyst, engineering lead and QA lead accept, edit or reject each item.
8. The evidence pack is generated. Every decision is recorded with user, time and reason.

### 4.3 Process changes

| Change | Effect on roles |
|---|---|
| Interpretation becomes a structured, reviewed record | Compliance SMEs review rather than write from scratch |
| Impact analysis starts from a ranked list | Architects confirm rather than search |
| Change packages arrive as drafts | BAs and engineers review and refine |
| Evidence is generated continuously | Internal audit reviews rather than requests |

## 5. Business rules

| ID | Rule |
|---|---|
| BR-01 | No obligation is used for impact analysis or change work until an authorised SME has approved it. |
| BR-02 | No impact link is used for build work until an architect has confirmed it. |
| BR-03 | Every AI-generated output carries its source reference (clause, quote or inventory item) and a confidence or impact score. |
| BR-04 | An AI-generated change package is marked "draft" until the accountable owner accepts it. |
| BR-05 | Reviewers can edit or reject any AI output. Each action is recorded with user, time and reason. |
| BR-06 | The system never writes to production systems during the pilot. |
| BR-07 | Customer personal data and personal identifiers are not sent to any model. |
| BR-08 | Circulars and evidence are retained according to the institution's record retention policy. |

## 6. Business constraints

- **Data protection.** Only synthetic or masked data is used until the data protection officer signs off.
- **Model deployment.** Only an approved Claude deployment is used. Data terms are confirmed by IT security and compliance before any live circular is processed.
- **Accountability.** The platform recommends; people decide. The pilot must not reduce the number of human approvals required by policy.
- **Timeline.** Pilot length is about nine weeks, with a go or no-go decision at the end.
- **Resources.** SME and architect time must be committed by the functional heads before kickoff.

## 7. Benefits and cost considerations

| Benefit | Measure |
|---|---|
| Faster impact assessment | Days saved per circular |
| Fewer rework cycles | Number of change items reopened after review |
| Better audit readiness | Audit queries answered from the evidence pack |
| Better regression coverage | Share of impacted items with a test scenario |

Costs to estimate before the go or no-go decision: model usage, SME and architect time during the pilot, integration effort for inventory sources, and governance effort for model risk and data protection.

## 8. Risks at the business level

| Risk | Business impact | Mitigation |
|---|---|---|
| Wrong interpretation accepted | Non-compliance | Mandatory SME approval (BR-01) and source references (BR-03) |
| Over-reliance on AI drafts | Quality defects | Draft marking (BR-04) and owner acceptance |
| Personal data leakage | Regulatory and reputational harm | Masking and synthetic data (BR-07) |
| Low SME adoption | Pilot does not produce evidence | Early SME involvement and time commitment |

## 9. Approvals

| Approval | Approver | Status |
|---|---|---|
| Business requirements | Compliance head | Pending |
| Data handling | Data protection officer | Pending |
| Model deployment and data terms | IT security and compliance | Pending |
| Pilot go or no-go | Executive sponsor | Pending (end of pilot) |
