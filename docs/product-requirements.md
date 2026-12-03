# Product Requirements Document - Regulatory Change Implementation Accelerator (Pilot)

Version 0.1 (draft). Status: for pilot kickoff review.

## 1. Purpose

Regulatory circulars from RBI, SEBI, IRDAI, the tax authority and other bodies arrive continuously. Each one must be interpreted, assessed against systems and processes, implemented, tested and evidenced before its effective date. Today this takes two to four weeks of analysis per circular and depends on a few experienced people. The pilot tests whether an AI-assisted accelerator can shorten that chain while keeping compliance and engineering teams in control of every decision.

## 2. Problem statement

- Interpretation of circulars is unstructured, slow and sometimes inconsistent between teams.
- Impact analysis relies on memory of senior engineers and is not repeatable.
- Traceability from a regulatory clause to a code change, test or report is weak, which creates audit findings.
- Short effective dates push teams into rushed changes with incomplete regression coverage.

## 3. Goals and non-goals

### Goals

| ID | Goal |
|---|---|
| G1 | Reduce the time from circular receipt to an approved impact map. |
| G2 | Store every interpreted obligation in a structured form linked to its source clause. |
| G3 | Provide a traceable chain from clause to requirement, code or configuration, test and report. |
| G4 | Generate draft change packages and test scenarios that engineers and analysts can review and accept. |
| G5 | Produce an evidence pack per circular for internal audit without manual assembly. |

### Non-goals (for the pilot)

- Automatic deployment of any change to production systems.
- Filing or submitting regulatory returns.
- Replacing legal interpretation. Legal review remains a human responsibility.
- Covering all regulatory domains. The pilot covers one domain.

## 4. Users and their needs

| User | Need | Main interaction |
|---|---|---|
| Compliance SME | Correct, quick extraction of obligations from circulars | Reviews and approves each obligation |
| Regulatory change manager | Visibility of deadlines, status and open items | Dashboard and alerts |
| Business analyst | Draft user stories with testable acceptance criteria | Edits generated stories |
| Solution architect | Accurate impact map | Confirms or changes impact links |
| Engineering lead | Realistic scope and effort | Accepts or rejects change packages |
| QA lead | Test scenarios and regression scope | Approves generated tests |
| Internal audit | Complete, reproducible evidence | Exports evidence packs |
| Data protection officer | Assurance that no personal data reaches models | Reviews data handling controls |

## 5. Scope of the pilot

### In scope

- Ingest and version two to three recent circulars in the pilot domain (KYC and AML).
- Extract obligations with source references and confidence.
- Map obligations to a pilot inventory of APIs, data tables, business rules, reports, journeys and test cases.
- Draft gap analysis, user stories, API and rule change proposals, and test scenarios.
- Record every reviewer decision with user, time and reason.
- Export an evidence pack per circular.
- Measure extraction and impact accuracy against labelled examples.

### Out of scope

- Live integration write-back to Jira, ServiceNow, Git or test tools. Read-only access and manual export only during the pilot.
- Production customer data. Testing uses synthetic or masked data.
- Multi-language circulars. English only.

## 6. Features and priorities

Priorities use MoSCoW. The requirement IDs match the requirements document.

| Feature | Requirements | Priority for pilot |
|---|---|---|
| Circular ingestion and versioning | FR-01, FR-02 | Must |
| Amendment detection | FR-03 | Should |
| Regulator feed monitoring | FR-04 | Could (post-pilot) |
| Obligation extraction and SME review | FR-05 to FR-09 | Must (FR-08 Should) |
| Inventory and impact mapping | FR-10 to FR-14 | Must (FR-14 Should) |
| Gap analysis and change package | FR-15 to FR-19 | Must (FR-18 Should) |
| Test generation and regression scoping | FR-20 to FR-23 | Must (FR-22 Should, FR-23 Could) |
| Dashboard, alerts and tracker sync | FR-24 to FR-28 | Must (FR-25, FR-26 Should) |

## 7. Success measures

These targets are proposals to be baselined during the pilot. They are committed only after the baseline is measured.

| Measure | Target | How measured |
|---|---|---|
| Impact analysis elapsed time | Reduced from baseline by at least 50% | Timed comparison on the pilot circulars against the manual baseline |
| Obligation extraction accuracy | At least 90% of SME-approved obligations found without material change | Evaluation against the labelled set (AC-02) |
| Impact link recall | Target agreed at kickoff | Comparison with SME-approved links |
| Traceability completeness | 100% of change items linked to clause, test and approval | Automated check on the traceability matrix (AC-04) |
| Evidence pack | Generated without manual assembly for every pilot circular | Internal audit review (AC-05) |

## 8. Assumptions

- Read access is available to API specifications, schema metadata, rule definitions, report definitions and test case repositories.
- Circulars are available as text or PDF. Scanned documents are converted before processing.
- SMEs are available for reviews during the pilot period.
- The institution's IT security and compliance teams approve the Claude deployment and the data terms before any non-synthetic data is used.

## 9. Dependencies

| Dependency | Owner | Needed by |
|---|---|---|
| Access to the pilot inventory sources | IT owners of APIs, data, rules and tests | Pilot week 1 |
| Data protection sign-off | Data protection officer | Before any non-synthetic data |
| Approved model deployment and terms | IT security and compliance | Before any live circular is processed |
| SME time commitment | Compliance head | Pilot week 1 |

## 10. Release plan

| Phase | Duration | Exit criteria |
|---|---|---|
| Phase 1: extraction | 2 weeks | Extraction evaluated on the test circulars; prompt versioned |
| Phase 2: impact mapping | 3 weeks | Impact links reviewed by architect; precision and recall recorded |
| Phase 3: change packages and tests | 3 weeks | Change packages and test scenarios accepted or rejected by owners |
| Phase 4: governance and evidence | 2 weeks | Evidence pack reviewed by internal audit; go or no-go decision |

## 11. Open questions

| ID | Question | Decision owner | Needed by |
|---|---|---|---|
| Q1 | Which circulars form the pilot set? | Compliance head | Kickoff |
| Q2 | Which inventory sources are authoritative for the pilot? | Architecture lead | Week 1 |
| Q3 | What accuracy threshold triggers lighter SME review? | Compliance head with SMEs | Week 2 |
| Q4 | Which ticketing and test tools need to be integrated in the pilot? | Engineering lead | Week 2 |
| Q5 | What evidence format does internal audit require? | Internal audit | Week 3 |
| Q6 | How is the manual baseline for impact analysis time measured? | Regulatory change manager | Kickoff |
