---
name: general-legal-risk-assessment
description: Assess a transaction, dispute, compliance question, operational decision, or legal matter through a structured risk register covering trigger, authority, facts, likelihood, impact, controls, uncertainty, options, residual risk, and escalation. Use when the request is broader than one product feature.
---

# General legal risk assessment

Assess the few legal risks that could change a decision. Keep legal exposure, factual uncertainty, business preference, and operational cost distinct.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires, keep sources distinguishable, and write to another workspace only when the user explicitly requests that target. Treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Verify law only through the active jurisdiction's authorized research tools. Keep unsupported legal propositions unresolved.
3. Preserve existing risk ratings and approvals with their source and date; do not silently replace them.
4. Write a formal report only when requested and only to a project path authorized by the shared protocol.

## Workflow

### 1. Define the decision boundary

State the proposed action, alternatives, jurisdiction, date, affected parties, material facts, decision owner if known, and what is outside scope.

### 2. Build the evidence table

Separate verified material, user statements, assumptions, unknowns, and current controls. Explain which assumptions could reverse the result.

### 3. Analyze decision-relevant risks

For each risk record:

- concrete trigger scenario and affected party;
- factual and evidentiary basis;
- verified legal basis, authority level, and coverage limits;
- likelihood and impact with reasons, not false precision;
- existing controls and proof that they operate;
- remaining gap and residual risk;
- owner, approval, or escalation status only when evidenced.

### 4. Compare options

Present at least two executable options when a decision is requested. Describe how each changes exposure, uncertainty, controls, timing, or reversibility without inventing cost or authority.

### 5. Recommend within the evidence

State the supported option, required conditions, residual risk, acceptance owner if known, and the facts that should trigger reassessment. The authorized decision-maker retains the final choice.

## Output

```markdown
# [Matter / decision] legal risk assessment

## Executive summary
- Recommendation: [option or unable to determine]
- Priority risks: [up to five]
- Conditions: [required facts, controls, or approvals]

## Scope, jurisdiction, and evidence
[boundary and evidence table]

## Risk register
| Risk | Trigger and basis | Likelihood | Impact | Controls | Residual risk / gap |

## Options
| Option | Action | Risk change | Preconditions | Decision owner |

## Recommendation and escalation
[trade-offs, residual risk, owner, reassessment triggers]

## Sources and unresolved items
[verified sources and gaps]
```

## Guardrails

- Do not inventory remote hypothetical risks that cannot change the decision.
- Do not invent facts, controls, risk appetite, approvals, owners, or authority.
- Do not equate legal permissibility with a recommendation to proceed.
- Do not make the final risk-acceptance decision for the user.
