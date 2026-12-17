---
name: legal-risk-assessment
description: Assess external regulatory, licensing, enforcement, and compliance exposure for an organization or activity. Use for regulator-facing risk screening, permit gaps, mandatory-rule compliance, enforcement history, and remediation planning. Do not use for contract-performance risk, internal control design, or final risk acceptance.
---

# External legal and regulatory risk assessment

Identify decision-relevant exposure without inventing facts, authorities, controls, or approvals.

## Zwork workspace boundary

1. Use the current Zwork workspace and its authorized output location. Read other workspaces only when the task requires it, and write to another workspace only when the user explicitly names that target.
2. Apply the active Legal jurisdiction. Verify current law and official records only through the authorized research tools for that jurisdiction.
3. Use a user-provided playbook when available; never fabricate a playbook, approval threshold, or rule.
4. Distinguish verified facts, user statements, assumptions, missing evidence, and legal conclusions.

## Workflow

### 1. Define the assessment boundary

Record the organization or activity, relevant jurisdictions, review date, business scope, requested decision, and excluded areas.

### 2. Build the evidence table

Collect provided licenses, registrations, policies, inspection records, enforcement history, and operational facts. Mark missing or unverifiable material explicitly.

### 3. Identify applicable obligations

For each business activity, identify required permits, filings, certifications, mandatory operating rules, responsible regulators, and effective dates. Record authority level and source coverage.

### 4. Assess exposure

For each issue, state:

- the concrete trigger and affected activity;
- verified legal basis and factual evidence;
- likelihood and impact with reasons;
- existing controls and evidence that they operate;
- possible enforcement or business consequence;
- remediation, owner, and deadline only when supported;
- residual uncertainty and escalation trigger.

### 5. Check enforcement and remediation history

Use accessible official sources to verify penalties, abnormal-operation listings, debarment, or similar public records. Do not request user passwords or bypass access controls. Explain source and coverage limitations.

## Output

```markdown
# External legal and regulatory risk assessment

## Executive summary
- Scope and jurisdiction:
- Priority exposures:
- Immediate conditions or escalations:

## Evidence and limitations
| Item | Status | Source | Gap / effect |

## Risk register
| Activity | Requirement | Current status | Exposure | Authority / evidence | Remediation | Residual risk |

## Enforcement and record checks
[verified results, source coverage, and unresolved items]

## Recommended next steps
[prioritized actions and reassessment triggers]
```

## Guardrails

- This is a structured risk screen, not a substitute for jurisdiction-qualified legal advice.
- Do not treat an unavailable public record as proof that no record exists.
- Do not invent penalty ranges, permit requirements, risk ratings, remediation owners, or deadlines.
- Do not make the final risk-acceptance decision for the user.
