---
name: stakeholder-summary
description: Translate an existing contract review, legal analysis, or risk report into a short business-facing summary with a decision status, practical impact, actions, and verified approval or escalation status. Use when the user asks for a business summary, executive update, procurement explanation, plain-English brief, or a version for non-legal stakeholders.
---

# Stakeholder summary

Adapted from Anthropic's Claude for Legal under Apache License 2.0. See `THIRD_PARTY_NOTICES.md` at the workspace root.

Turn completed legal work into a concise decision aid. Compress and translate the upstream analysis; do not silently re-review the source agreement or turn a preliminary assessment into final approval.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires, preserve provenance, and write to another workspace only when the user explicitly requests that target. Treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Do not scan unrelated material or silently merge project facts.
3. If no workspace materials are available, work from the current conversation and supplied upstream report. If no upstream review exists, ask for it or route to the relevant review skill.
4. Respond in chat by default. Write a file only when the user requests one or a project deliverable is needed, and only to a project path authorized by the shared protocol.

## Confirm the frame

Extract, and ask only when an omission would materially change the summary:

- the upstream report, version, and date;
- the audience and the decision they need to make;
- the company's role in the transaction;
- the intended distribution;
- real evidence for any claimed approval, escalation, reminder, or tracking action.

If the destination may extend beyond the original confidential or protected audience, warn that distribution can affect confidentiality or legal protections. Offer an internal version, a sanitized external version, or both. Do not promise that a label alone creates or preserves privilege.

## Workflow

### 1. Lock the upstream record

Separate verified facts, legal or contractual judgments, business judgments, unknowns, and recommended-but-uncompleted actions. Surface material contradictions or unsupported citations instead of repairing them silently.

### 2. Calibrate to the audience

| Audience | Prioritize |
|---|---|
| Procurement or business owner | ability to proceed, price, term, renewal, exit, operating actions |
| Finance | total commitment, price changes, payment, credits, liability exposure |
| Security or technical team | data flow, access, vendors, retention, deletion, resilience |
| Executive | decision, material risk, resources, reputation, regulatory impact |

Carry through the upstream transaction perspective. A buyer-side summary should explain what the business receives and accepts; a seller-side summary should explain what it promises and remains exposed to.

### 3. Choose one status

Use one of:

- `Proceed subject to stated conditions`
- `Changes or more information required`
- `Pause and escalate for decision`

Use `Unable to determine from the upstream material` when none is supported. Never translate the status into “approved,” “ready to sign,” or an equivalent statement unless the record proves that an authorized person approved it.

### 4. Translate without distortion

- Explain practical consequences in plain language.
- Preserve conditions, exceptions, and time limits. Paraphrase accurately rather than truncating a conditional quotation.
- Do not add risks, authorities, owners, deadlines, or completion states absent from the upstream work.
- Retain source links and provenance for any authority that remains important to the decision.

### 5. Reconcile actions and escalations

Before saying an item was escalated, tracked, saved, sent, or scheduled, find a file, tool result, or user confirmation proving it. Otherwise state it as an open action.

De-duplicate every approver or escalation target named upstream. For each target, record one of: completed, drafted but not sent, not started, or unknown. If the upstream review names `N` targets and only `M` have evidence of routing, state `M of N routed` and list the remainder. Do not imply that routing is complete because one approval request exists.

## Output

Keep the narrative under 200 English words unless the user asks otherwise. The escalation reconciliation may sit outside that cap.

```markdown
**[Matter / counterparty]** — [Proceed subject to conditions | Changes or information required | Pause and escalate]

[One paragraph: what this is, the business purpose, and current posture.]

[One paragraph: the most important practical consequence or surprise.]

**What you need to do**
- [ ] [No more than three actions, with owner or date only when known]

**Approval and escalation status**
- [completed / draft / not started / unknown] [target or issue] — [reason]

**Basis and limits:** [upstream report/version; material gaps; review boundary]
```

Omit empty sections rather than padding the summary.

## Guardrails

- Do not re-review the contract inside this skill.
- Do not present a party's assertion as verified fact.
- Do not invent approval, tracking, timing, or ownership.
- Do not remove a limitation that could change the stakeholder's decision.
- Do not make the final decision for an authorized legal or business owner.
