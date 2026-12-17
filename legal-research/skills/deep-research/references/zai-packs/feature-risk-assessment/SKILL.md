---
name: feature-risk-assessment
description: Perform a structured legal risk assessment for one product feature, business capability, or new use case, covering concrete risk scenarios, likelihood, impact, mitigations, residual risk, regulatory landscape, relevant precedent, options, and a decision recommendation. Use for novel or high-impact features, escalated launch issues, or management option comparisons.
---

# Feature legal risk assessment

Adapted from Anthropic's Claude for Legal under Apache License 2.0. See `THIRD_PARTY_NOTICES.md` at the workspace root.

Assess one feature or use case deeply enough to support a decision. Focus on the few risks that can change the decision; do not make the final launch or risk-acceptance decision.

## AutoClaw context

1. `PROJECT_CONTEXT` identifies the current project and default `outputs` path. Follow the injected Auto Legal cross-project protocol for other projects: read only what the task requires, keep provenance distinct, and write another project only when the user explicitly requests that target. External bound folders remain read-only.
2. Do not scan unrelated material or silently combine projects. Without project context, work from the current materials and ask only for facts that could reverse the assessment.
3. Respond in chat by default. Save a formal report only when requested and only to a project path authorized by the shared protocol.

## Use this depth when

- the issue is novel or outside an existing calibration;
- a quick triage result is `needs review` or `pause`;
- the feature affects sensitive data, children or other high-impact groups, automated decisions, important transactions, or active regulatory concerns;
- leadership needs an options comparison and residual-risk decision.

Use quick triage for routine, low-impact questions.

## Confirm inputs

Identify:

- what the feature does and what changes from today;
- affected people, data, locations, and business process;
- reasonably foreseeable worst outcomes;
- current design, controls, and launch stage;
- the decision, decision owner, and timing;
- documented company policy, calibration, history, or risk appetite.

Ask only the one to three missing questions most likely to change the result. Do not present general industry practice as company policy.

## Workflow

### 1. Define scope and jurisdiction

State the feature version, decision, boundaries, governing jurisdictions, and evaluation date. Jurisdiction is an input, not a default. Analyze multiple jurisdictions separately and never transfer a conclusion between them without verified authority.

### 2. Build the evidence table

Separate verified materials, user statements, explicit assumptions, and unknowns. For each critical assumption, state how the assessment changes if it is false.

### 3. Analyze two to five decision-relevant risks

Use the same structure for each risk:

```markdown
### Risk [N]: [short name]

**Trigger scenario:** [specific facts that create the problem]
**Affected parties:** [who is affected]
**Factual basis:** [source or unknown]
**Legal basis:** [verified authority and provenance, or research needed]
**Likelihood:** [low / medium / high] — [reason]
**Impact:** [low / medium / high] — [legal, financial, operational, or reputational reason]
**Existing controls:** [controls proven to exist]
**Gap:** [what is missing]
**Residual risk:** [risk and uncertainty after controls]
**Evidence confidence:** [low / medium / high] — [material sufficiency]
```

Do not use a single color or score to hide uncertainty.

### 4. Verify law and currency

Use only the active jurisdiction's authorized legal research tools. Attach real source links, effective dates, territory, authority level, and provenance. Mark user material as user-provided. If the installed tools cannot verify the required authority, report the coverage gap and keep the issue unresolved; do not fill it from model memory or an unauthorized web source.

### 5. Add regulatory landscape when relevant

Include a separate section when regulators are actively focused on the area. Identify the regulator, current official statements or actions, why the feature may attract attention, and source dates. Omit the section when there is no verified, decision-relevant material.

### 6. Add comparable precedent when useful

Describe verified comparable products, enforcement matters, litigation, or operational incidents. Explain the similarities and differences. A competitor's lack of enforcement is not proof of safety. Label anything that is only a lead and keep it out of the recommendation until verified.

### 7. Compare options

Provide at least two executable options, such as ship as designed, add controls, narrow scope, delay, or remove a component.

| Option | Action | Risk change | Cost or timing | Preconditions | Decision owner |
|---|---|---|---|---|---|

Do not invent engineering cost, timing, ownership, or business acceptance.

### 8. Recommend and calibrate

Choose a recommendation supported by the evidence. State the residual risk, who must accept it, and what new fact triggers re-assessment. Calibrate against documented company risk posture when available; otherwise label the recommendation as uncalibrated to company-specific appetite.

### 9. Route specialized work

If an actually visible skill covers privacy, contracts, AI governance, employment, intellectual property, or another issue, execute it as needed. If not visible, list it as follow-up work without inventing a command or claiming completion.

## Output

```markdown
# [Feature / use case] legal risk assessment

## Executive summary
- **Recommendation:** [option]
- **Primary risks:** [up to three]
- **Decision conditions:** [facts or controls required]

## Scope, jurisdiction, version, and assumptions
[scope and evidence table]

## Risk analysis
[structured risks]

## Regulatory landscape (if relevant)
[verified current activity]

## Comparable precedent (if useful)
[verified comparison and limits]

## Options
[comparison table]

## Recommendation and risk acceptance
[trade-off, residual risk, decision owner]

## Follow-up actions
- [ ] [action, owner if known, timing if known]

## Sources and unresolved items
- Verified: [sources]
- Unresolved: [items]
```

## Guardrails

- Do not inventory every imaginable risk; focus on decision-changing risks.
- Do not invent company policy, risk appetite, incidents, controls, or approval.
- Do not rely on unverified law, enforcement, or precedent.
- Do not equate business inconvenience with legal risk or legal permissibility with a recommendation to launch.
- Do not claim specialized review occurred without a real result.
