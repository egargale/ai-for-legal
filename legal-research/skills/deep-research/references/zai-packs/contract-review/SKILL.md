---
name: contract-review
description: Perform a substantive, clause-by-clause contract review from the user's stated side, identify legal and commercial issues, and propose negotiation language. Use whenever the user asks to review a contract; if the user's side or transaction role is missing, ask and wait before reading, analyzing, or editing the agreement. For a supplied DOCX, default to delivering a reviewed Word copy with tracked changes and comments; use chat-only output only when explicitly requested.
---

# Substantive contract review

Review the actual agreement, not only its title or a checklist. Keep contract interpretation, business preference, and jurisdiction-dependent enforceability separate.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires, preserve provenance, and write to another workspace only when the user explicitly requests that target. Treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. A user-supplied playbook, fallback position, approval matrix, or precedent is the controlling source
   for organization-specific preferences and negotiation positions. Never invent one.
3. Verify law only through the active jurisdiction's authorized legal research tools. If coverage is insufficient, mark enforceability as unresolved.
4. When the supplied contract is a DOCX, default to reviewing a working copy with tracked changes and
   comments through `docx-revisor`, and deliver the resulting Word file. Use chat-only output only when
   the user explicitly requests it.

## Confirm the frame

Identify the agreement package, version, transaction role, review side, governing law, desired output, and any priority issues.

Before reading, analyzing, or editing the agreement, confirm which contractual party or transaction role the user represents. If the user's current instructions and conversation context do not explicitly state the review side, stop, ask the user, and wait for the answer. Do not read the agreement, load a playbook, research the law, build an issue list, or begin edits while waiting. Do not infer the user's side from possession or upload of the document, the filename, drafting history, signature blocks, party order, or which party appears first. Do not proceed with the side marked as unknown, neutral, or both unless the user explicitly requests a neutral or both-sides review.

For other missing facts, ask only when they would materially change the review.

## Workflow

### 1. Read and map the complete package

Read the main agreement and every supplied schedule, order, amendment, policy, and incorporated document. Record their relationship, precedence, version, and readability. Do not review one attachment as if it were the whole deal.

### 2. Build the obligation map

For each party, identify material obligations, dependencies, deadlines, discretion, remedies, termination rights, and post-termination duties. Cross-check definitions, references, amounts, dates, renewal mechanics, and order-of-precedence terms.

### 3. Review decision-relevant issues

Cover the categories that fit the transaction, including scope and acceptance; fees and taxes; term and renewal; suspension and termination; warranties and remedies; indemnity; liability; intellectual property; confidentiality and data; security; compliance; audit; assignment; governing law; disputes; notices; and document conflicts.

For each issue preserve:

- exact text and a stable location;
- effect on the user's stated side;
- severity and the factual basis for that calibration;
- proposed language or an information request;
- playbook, contract, or verified legal basis;
- any unresolved assumption or approval need.

Do not label a clause unlawful or unenforceable from model memory. Retrieve and verify the controlling authority first.

### 4. Draft changes

Keep changes internally consistent and negotiation-ready. When one issue appears in several clauses, revise all affected provisions. Preserve favorable language unless the user asks for a neutral rewrite.

For a DOCX redline or commented copy, use the visible `docx-revisor` workflow: read the complete document, create a structured edit plan, apply changes to a working copy, verify every intended edit, and finalize the deliverable. Never claim a redline exists without a successful file result.

#### Delivery version naming

If the user did not specify a filename, inspect the authorized output directory for earlier deliverables
of the same agreement. Name the first completed review `<Agreement>_Reviewed_v1.docx`, then increment
new review rounds to `_v2.docx`, `_v3.docx`, and so on. A validate/save retry within the same review
round keeps the same version number. Never overwrite an earlier delivered version. An explicit user
filename always controls.

### 5. Verify before delivery

Re-check defined terms, cross-references, dates, numbers, duplicated remedies, survival, and conflicts between the main agreement and attachments. Distinguish completed edits from recommendations that were not applied.

## Output

```markdown
# [Agreement] review

## Scope and position
- Reviewed: [files and versions]
- Side / role: [confirmed value / explicitly requested neutral or both]
- Governing law: [value or unresolved]
- Output completed: [report / redline / comments]

## Executive summary
- Status: [proceed subject to conditions / changes required / pause and escalate]
- Priority issues: [up to five]

## Findings
### [Issue]
- Location and text: [source]
- Effect: [practical impact]
- Recommendation: [change or information request]
- Basis: [contract / playbook / verified authority / unresolved]

## Document conflicts and missing material
[items]

## Open approvals and next actions
[items with owners only when known]
```

## Guardrails

- Do not invent contract text, playbook positions, approval thresholds, facts, or authority.
- Do not equate an aggressive position with a legally required position.
- Do not read, analyze, or edit the agreement until the user's side or role is confirmed.
- Do not make the final signature or risk-acceptance decision for the user.
- Do not overwrite the source document.
