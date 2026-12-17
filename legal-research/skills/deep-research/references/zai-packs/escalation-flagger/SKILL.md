---
name: escalation-flagger
description: Determine whether a contract or legal issue triggers internal escalation under a real approval matrix, playbook, or authority record; identify the verified decision owner and draft a complete approval request. Use when the user asks who must approve, whether an issue needs escalation, or for a decision-ready escalation draft.
---

# Legal escalation identification and request draft

Adapted from Anthropic's Claude for Legal under Apache License 2.0. See `THIRD_PARTY_NOTICES.md` at the workspace root.

Decide whether an issue must be escalated, identify the supported decision owner, and draft the request. Do not approve, send, or invent an approval chain.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires, preserve provenance, and write to another workspace only when the user explicitly requests that target. Treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Prefer a real approval matrix, authority table, playbook, transaction record, and upstream review.
3. Without a governing matrix, do not guess names, thresholds, authority, or channels. Draft with `decision owner to be confirmed`.
4. Respond in chat by default. Save only when requested and only to the authorized `outputs` path.
5. Do not claim a message, approval, reminder, or task exists without a real tool result or user confirmation.

## Confirm inputs

Identify the upstream finding and location, transaction role, amount, duration, irreversible date, deviated rule, current handler's authority, approval record, desired decision, and deadline. If the escalation depends on a legal conclusion, use an already verified upstream conclusion or verify it through authorized tools.

## Workflow

### 1. Characterize the issue

Classify it as one or more of:

- amount, term, or resource beyond delegated authority;
- deviation outside an evidenced playbook;
- explicit automatic-escalation trigger;
- business risk acceptance rather than a pure legal call;
- cross-functional decision involving privacy, security, finance, IP, employment, or another owner;
- insufficient rule or fact for the current handler to decide.

A risk finding is not automatically an escalation. If it is clearly within documented authority and no trigger applies, report that no mandatory escalation basis was found.

### 2. Build the rule record

Use this priority:

1. explicit user instruction in this turn;
2. current project approval matrix, playbook, or authority table;
3. verified escalation requirement in the upstream review;
4. real approval data returned by an organizational tool.

Record source, version, and conditions. Custom, memory, and examples are not company policy unless confirmed.

### 3. Match the decision owner

```text
Explicit automatic trigger?
  yes -> use the owner named by that rule.
  no  -> continue.

Beyond the current handler's amount, term, or subject authority?
  yes -> use the matrix role covering that range.
  no  -> continue.

Outside every documented fallback?
  yes -> use the role authorized for non-standard exceptions.
  no  -> record no known mandatory escalation basis.
```

List separate decision questions for separate functional owners. If the matrix has a gap, state that the process owner must designate the approver; do not promote a suggested person into the final approver.

### 4. Develop options

Offer at least two executable options with benefits, residual risk, conditions, decision authority, and delay impact. Do not predict negotiation outcome, engineering cost, business acceptance, or counterparty behavior without evidence.

### 5. Draft the request

```markdown
**Suggested recipient:** [verified name/role or to be confirmed]
**Basis:** [matrix/playbook/upstream report and version]
**Channel:** [verified channel or to be confirmed]
**Decision needed by:** [real deadline or not provided]

## Decision requested
[One sentence describing the decision.]

## Background
[Matter, transaction role, and stage.]

## Issue
- **Source and location:** [file, section/page]
- **Text or verified fact:** [exact quote or fact]
- **Deviation or trigger:** [specific rule]
- **Practical effect:** [legal, business, or operational effect]

## Options
1. **[Option]** — [benefit, cost, residual risk]
2. **[Option]** — [benefit, cost, residual risk]

## Recommendation
[Recommendation and basis, or evidence gap.]

## Response requested
[Approve / reject / select / provide information.]

## Attachments and sources
- [review, contract location, rule record]
```

### 6. State the real status

Use only: `draft—not sent`, `sent—verified by tool result or user confirmation`, `responded—verified record`, or `status unknown`. If the user asks to send or register the request, show the final text and use a currently available tool; otherwise deliver the draft only.

## Guardrails

- Do not approve or present a recommendation as approval.
- Do not invent an approver, threshold, channel, deadline, or completed status.
- Do not treat an example matrix as organizational policy.
- Do not assert mandatory escalation merely because the evidence is incomplete.
- Do not send anything unless the user explicitly asks and an authorized tool is available.
