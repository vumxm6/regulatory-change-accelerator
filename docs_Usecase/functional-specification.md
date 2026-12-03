# Functional Specification - Regulatory Change Implementation Accelerator (Pilot)

Version 0.1 (draft). Requirement IDs follow the requirements document.

## 1. Scope of this specification

This document describes how each capability behaves: its inputs, processing, outputs, states, errors and acceptance criteria. It covers the pilot scope in the product requirements document. The business rules it implements are referenced as BR-nn from the business requirements document.

## 2. Glossary

| Term | Meaning |
|---|---|
| Circular | A regulatory document, identified by regulator and circular number, containing directions. |
| Clause | A numbered directive within a circular. |
| Obligation | One regulatory directive extracted from a clause, with action type, value and applicability. |
| Action type | One of add, change, remove, report, communicate. |
| Inventory item | An API, data table, business rule, report, journey or test case in the institution's inventory. |
| Impact link | A relationship between an approved obligation and an inventory item, with a reason and score. |
| Change package | A draft set of user stories, API changes, rule changes and test scenarios for one approved obligation. |
| Decision | A recorded action by a reviewer: approve, edit or reject, with user, time and reason. |
| Evidence pack | The exported record for one circular: its documents, obligations, decisions, links, versions and change status. |

## 3. Data objects

### 3.1 Circular

| Field | Type | Required | Description |
|---|---|---|---|
| circular_id | string | yes | Regulator and number, for example "REG-2026-014" |
| regulator | string | yes | Issuing body |
| title | string | yes | Subject of the circular |
| issue_date | date | yes | Date of issue |
| effective_date | date | yes | Date from which the directions apply |
| source_file | string | yes | Stored file reference |
| content_hash | string | yes | SHA-256 of the source text, used for amendment detection |
| version | integer | yes | Starts at 1, incremented for each amended version |
| state | enum | yes | received, extracting, awaiting_review, reviewed, archived |

### 3.2 Obligation

| Field | Type | Required | Description |
|---|---|---|---|
| obligation_id | string | yes | Unique identifier |
| circular_id | string | yes | Parent circular |
| clause_ref | string | yes | Clause number in the circular, for example "2.1" |
| obligation_text | string | yes | Obligation as stated, in plain language |
| source_quote | string | yes | Exact sentence from the circular |
| applies_to | string | no | Segment, product or geography |
| parameter | string | no | What changes, for example "re-KYC interval" |
| value | string | no | Value the obligation depends on, copied exactly |
| action_type | enum | yes | add, change, remove, report, communicate |
| confidence | enum | yes | high, medium, low |
| state | enum | yes | proposed, approved, edited, rejected |
| model_version | string | yes | Model used to propose the obligation |
| prompt_version | string | yes | Prompt file version used |

### 3.3 Impact link

| Field | Type | Required | Description |
|---|---|---|---|
| link_id | string | yes | Unique identifier |
| obligation_id | string | yes | Approved obligation |
| item_id | string | yes | Inventory item |
| category | enum | yes | apis, db_tables, business_rules, reports, journeys, test_cases |
| reason | string | yes | One sentence referring to the obligation text |
| impact_score | integer | yes | 1 (low) to 5 (high) |
| origin | enum | yes | proposed_by_model, added_by_architect |
| state | enum | yes | proposed, confirmed, removed |

### 3.4 Change package

| Field | Type | Required | Description |
|---|---|---|---|
| package_id | string | yes | Unique identifier |
| obligation_id | string | yes | Approved obligation |
| user_stories | list | yes | Title, story, acceptance criteria |
| api_changes | list | no | Item, proposed change |
| rule_changes | list | no | Item, parameter, from value, to value |
| test_scenarios | list | yes | Title, given, when, then |
| open_questions | list | no | Questions for the reviewer |
| status | enum | yes | draft, accepted_with_edits, accepted, rejected |

### 3.5 Decision log entry

| Field | Type | Required | Description |
|---|---|---|---|
| decision_id | string | yes | Unique identifier |
| object_type | enum | yes | circular, obligation, impact_link, change_package |
| object_id | string | yes | Identifier of the object decided |
| action | enum | yes | approve, edit, reject, add, remove |
| reviewer | string | yes | Authenticated user identity |
| reason | string | yes | Free text, required for reject and edit |
| timestamp | datetime | yes | UTC time of the decision |
| before | object | no | Value before the change (edit only) |
| after | object | no | Value after the change (edit only) |

The decision log is append-only. Entries are never updated or deleted.

## 4. Capabilities

### 4.1 Circular ingestion (FR-01, FR-02)

**Input:** a circular file (PDF, DOCX or HTML) and its metadata.

**Processing:**
1. Store the original file unchanged.
2. Extract the text. For scanned PDFs, run OCR before extraction.
3. Compute the content hash.
4. Record metadata. Metadata missing from the file is entered by the user and marked as user-entered.

**Output:** a circular record in state `received`.

**Rules:**
- A file with a duplicate content hash is rejected with a message that names the existing circular.
- Mandatory metadata missing after entry prevents progression past `received`.

### 4.2 Amendment detection (FR-03)

**Input:** a new circular whose title or number matches an existing circular.

**Processing:**
1. Compare clause text with the previous version, clause by clause.
2. Mark each clause as unchanged, changed or new.
3. Create a new version with a link to the previous version.

**Output:** a version record listing changed clauses. Only changed clauses are sent for re-extraction.

### 4.3 Obligation extraction (FR-05, FR-06)

**Input:** circular text and the current extraction prompt.

**Processing:**
1. Send the circular text with the prompt to the approved model deployment.
2. Parse the response as a JSON array.
3. Validate each item against the obligation schema.
4. Reject any item that fails validation, and log the rejection with its reason.
5. Store valid items as obligations in state `proposed`.

**Output:** proposed obligations, each with clause reference, source quote, action type, value, applicability and confidence.

**Rules:**
- An obligation without a source quote is rejected.
- An action type outside the five allowed values is rejected.
- Obligations are never sent onward until approved (BR-01).

### 4.4 SME review of obligations (FR-07, FR-08, FR-09)

**Input:** proposed obligations for one circular.

**Actions:**
- **Approve:** state becomes `approved`. Decision logged.
- **Edit:** the reviewer changes text, value, action type or applicability. State becomes `edited`, and the change is logged with before and after values. An edited obligation is treated as approved once the reviewer confirms it.
- **Reject:** state becomes `rejected`. A reason is required.
- **Split or merge:** a reviewer may split one obligation into two or merge two into one. Each new record is logged.
- **Add note:** a free-text note is attached to the obligation (FR-09).

**Rules:**
- Obligations with confidence `low` are flagged for review before any others (FR-08).
- A circular cannot move to `reviewed` while any obligation is still `proposed`.

### 4.5 Impact mapping (FR-10 to FR-14)

**Input:** an approved obligation and the inventory.

**Processing:**
1. Shortlist candidates from the inventory using the obligation's domain and keyword match.
2. Send the obligation and the shortlist to the model.
3. Receive links with a reason and impact score for each candidate.
4. Validate each link against the impact link schema.
5. Store valid links in state `proposed`.

**Architect actions:**
- Confirm a link (state `confirmed`).
- Remove a link (state `removed`, reason required).
- Add a link manually (origin `added_by_architect`).

**Transitive impact (FR-14):** when an item feeds another item (for example a rule that feeds a report), the system shows the downstream items as a secondary list. These are not confirmed links until an architect confirms them.

**Rules:**
- Only inventory items in the current inventory version can be linked.
- A link without a reason is rejected.
- Impact links are not used for build work until confirmed (BR-02).

### 4.6 Gap analysis (FR-15)

**Input:** an approved obligation and its confirmed impact links.

**Output:** a three-part statement per obligation:
- current behaviour, drawn from inventory descriptions and rule definitions
- required behaviour, drawn from the obligation text
- delta, the difference, with the inventory items cited

Where current behaviour cannot be found in the inventory, the field is set to "not found in inventory" and the item appears in the open questions of the change package.

### 4.7 Change package drafting (FR-16 to FR-19)

**Input:** an approved obligation and its confirmed impact links.

**Output:** a change package in state `draft` containing:
- user stories with acceptance criteria (FR-16)
- API change proposals (FR-17)
- rule change proposals with from and to values (FR-17)
- report modification specifications where a report is impacted (FR-18)
- open questions for the reviewer

**Rules:**
- The system never applies changes to any source system (FR-17, BR-06).
- Every user story links to the obligation it implements.
- The traceability matrix (FR-19) is generated from the links: clause, requirement, inventory item, test scenario, report. Any missing link is shown as a gap.

### 4.8 Test generation and regression scoping (FR-20 to FR-23)

**Input:** acceptance criteria from a change package and the inventory test cases.

**Processing:**
1. Generate one or more test scenarios per acceptance criterion, in given-when-then form.
2. Match existing test cases in the inventory whose items overlap the confirmed impact links.
3. List the gap: impacted items with no matching test case.

**Output:** test scenarios in state `draft` and a regression scope list.

**Rules:**
- Scenarios are pushed to the test management tool only after QA approval (FR-22). During the pilot, export is manual.
- Test data is synthetic or masked (DR-03).

### 4.9 Dashboard, alerts and approval workflow (FR-24 to FR-27)

**Dashboard (FR-24):** circulars grouped by state, effective date, readiness score and open items per team. Readiness score is the share of obligations reviewed, links confirmed and change packages accepted, shown as a percentage with the components visible.

**Alerts (FR-25):** raised when a circular has an effective date within a configured number of days and readiness is below the target. The threshold is set in configuration.

**Ticket synchronisation (FR-26):** during the pilot, change items are exported as CSV for import. Automatic synchronisation is a post-pilot item.

**Approval workflow (FR-27):** each object type has a named approver role. Delegation is recorded as a separate decision log entry.

### 4.10 Evidence pack (FR-28)

**Input:** one circular.

**Output:**
- a PDF summary: circular details, obligations with decisions, impact links, change packages, test scenarios, open items
- CSV files for obligations, links, decisions and traceability
- a manifest listing file hashes, the prompt version and model version used for each step, and the decision log entries

The manifest allows an auditor to check that the pack has not been changed since export.

## 5. Errors and edge cases

| Situation | Behaviour |
|---|---|
| Model returns invalid JSON | Retry once. If it fails again, mark the circular `awaiting_review` with an error and notify the operator. |
| Model returns an item that fails schema validation | Reject that item, keep the rest, and log the reason. |
| Source quote not found in circular text | Mark the obligation `low` confidence and flag it. |
| Inventory source unavailable | Use the last loaded inventory version and show its date on the dashboard. |
| Duplicate circular | Reject the upload and show the existing record. |
| Reviewer tries to approve a rejected obligation | Not allowed. The reviewer must edit and approve a new version. |

## 6. Non-functional behaviour

The non-functional requirements (NFR-01 to NFR-08) apply. Specific notes:

- **Reproducibility (NFR-04, NFR-07):** each stored output records the prompt version, model version and input hash, so the same input and versions can be re-run and compared.
- **Logging:** user and system actions are logged with timestamp, identity and before and after values (NFR-07).

## 7. Acceptance criteria

The pilot acceptance criteria (AC-01 to AC-06) apply. In addition, each capability has the following tests:

| Capability | Test |
|---|---|
| Ingestion | Duplicate file is rejected; original file is byte-identical after storage |
| Extraction | Every stored obligation has a source quote that appears in the circular text |
| Review | A circular cannot be marked reviewed while any obligation is proposed |
| Impact mapping | Every stored link references an existing inventory item and carries a reason |
| Change packages | No change package can be sent to a source system; the write path does not exist |
| Test generation | Every acceptance criterion has at least one test scenario, or a stated reason |
| Decision log | Entries are append-only; an attempt to edit an entry fails |
| Evidence pack | The manifest hashes match the exported files |

## 8. Open items

| ID | Item | Owner |
|---|---|---|
| OI-1 | Confirm the shortlist method for impact mapping (keyword, domain tags or both) | Solution architect |
| OI-2 | Confirm the readiness score components and weights | Regulatory change manager |
| OI-3 | Confirm the file formats and metadata fields internal audit requires in the evidence pack | Internal audit |
