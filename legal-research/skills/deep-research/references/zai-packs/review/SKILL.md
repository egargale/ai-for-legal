---
name: review
description: Identify the structure of a contract package, route each agreement or attachment to currently available contract-review skills, and integrate all findings into one source-traceable report. Use when the user asks to review an MSA, NDA, SaaS agreement, order form, DPA, SLA, amendment package, or other inbound or outbound contract set.
---

# Contract review routing and integration

Adapted from Anthropic's Claude for Legal under Apache License 2.0. See `THIRD_PARTY_NOTICES.md` at the workspace root.

Map the document package before reviewing it, select capabilities that are actually visible, and return one integrated result. Prefer specialized review skills when available. When none is available, use the baseline review in this skill and state the limitation.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires, preserve provenance, and write to another workspace only when the user explicitly requests that target. Treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Do not scan unrelated material. Write requested reports or redlines only to a project path authorized by the shared protocol.
3. Use a project playbook, clause guide, approval matrix, or prior position only when it actually exists. Do not invent house standards.
4. When the supplied contract package contains a DOCX, default to a reviewed Word working copy with tracked changes and comments through `contract-review` and `docx-revisor`. Use chat-only output only when the user explicitly requests it. Save the Word deliverable only to the authorized `outputs` path.
5. Do not rely on plugin namespaces, slash commands, or unconnected contract-management systems.

## Confirm the frame

Ask only when an omission changes scope or outcome:

- file list and relationship among the agreement, schedules, orders, and amendments;
- company role and transaction side;
- desired output: issues, negotiation language, comments, redline, or a combination;
- governing jurisdiction and language-precedence terms where relevant;
- applicable playbook, approval thresholds, and deadline.

Jurisdiction is an input, not a default. If a legal-validity conclusion depends on an unknown jurisdiction, confirm it or mark the issue unresolved.

## Workflow

### 1. Inventory the package

Read titles, covers, tables of contents, and attachment names first.

| File | Role | Relationship | Version or date | Readability |
|---|---|---|---|---|

Do not infer document type from body keywords alone. A service agreement that contains confidentiality clauses is not necessarily an NDA.

### 2. Map the structure

| Document or section | Review treatment |
|---|---|
| Main services, purchase, sale, supply, consulting agreement, or SOW | primary agreement review |
| NDA or confidentiality agreement as the main document | confidentiality-focused review |
| SaaS, subscription, cloud service, software license, or recurring order | add renewal, data, service continuity, and exit analysis |
| DPA or data-processing terms | add data and privacy analysis |
| SLA | add service standard, remedy, dependency, and continuity analysis |
| Amendment or addendum | establish its relationship and current version effect first |

If the title is generic, read enough operative text to identify the transaction before drawing conclusions.

### 3. Route visible skills

Inspect `available_skills`:

- use `contract-review` as the primary substantive workflow when visible;
- add visible NDA, SaaS, data, privacy, intellectual-property, security, employment, or other specialist skills only when the package requires them;
- use `amendment-history` first when version history is central;
- use `escalation-flagger` after review when an evidenced playbook or authority boundary is exceeded.

Run every selected workflow fully, then integrate the results. Never invent or invoke a skill that is not visible.

### 4. Baseline review when no substantive skill is visible

Do not stop at routing and do not claim a full playbook review. Review the agreement against the user's stated objective and any real playbook, covering the applicable categories below:

- parties, authority, scope, deliverables, acceptance, and dependencies;
- pricing, payment, taxes, expenses, minimum commitments, and price changes;
- term, renewal, termination, suspension, transition, and data return;
- representations, warranties, disclaimers, service levels, and remedies;
- indemnity, defense procedure, liability caps, exclusions, and carve-outs;
- intellectual-property ownership, licenses, feedback, and third-party materials;
- confidentiality, permitted disclosure, survival, data use, security, and incident duties;
- compliance obligations, audit rights, records, insurance, and subcontractors;
- assignment, change of control, publicity, exclusivity, non-solicit, and restrictions;
- governing law, dispute process, notices, order of precedence, and document conflicts.

For each issue, preserve an exact quotation and stable location, explain practical impact, and offer an actionable negotiation or information request. Distinguish contract interpretation from legal enforceability. Verify law only through the active jurisdiction's authorized research tools; if those tools do not cover the issue, mark it for further research.

The baseline review is a safe fallback, not a substitute for missing specialist analysis. List topics that still require a specialist.

### 5. Integrate results

- Produce one report rather than separate skill outputs.
- De-duplicate issues while preserving every affected file and location.
- Separate contract text, user statements, internal standards, and legal conclusions.
- Show conflicting provisions side by side; do not manufacture a combined quotation or decide precedence without adequate basis.
- Propose specific counter-language when requested and supported, but do not claim a tracked-change file exists unless a real document-editing result proves it.

### 6. Check escalation and delivery state

Use a real approval matrix when one exists. If no matrix covers the issue, say the approval owner is unknown. Do not claim that a report, redline, request, reminder, or workflow was saved or sent without a file or tool result.

## Output

```markdown
# [Contract package / counterparty] review

## Scope and routing
- Reviewed: [files and versions]
- Package structure: [main agreement / schedule / amendment]
- Company role: [role or unknown]
- Workflows used: [actual skills or baseline review]
- Not covered: [missing files, law, or specialist capability]

## Executive summary
- **Status:** [Proceed subject to conditions / Changes or information required / Pause and escalate]
- **Key issues:** [up to five]

## Findings
### [Issue]
- **Location:** [file, section, page]
- **Text:** [exact short quotation]
- **Practical effect:** [impact]
- **Recommendation:** [change, information, or negotiation option]
- **Basis and boundary:** [playbook, verified authority, or unresolved item]

## Conflicts and missing material
- [conflict, missing schedule, version ambiguity, or definition issue]

## Approval and next actions
- [completed / open / unknown] [action and owner if known]
```

## Guardrails

- Do not treat routing as completed substantive review.
- Do not invent a specialist conclusion, playbook, role, jurisdiction, or approval owner.
- Do not splice text from separate clauses into a false quotation.
- Do not make final approval or signature decisions for an authorized person.
