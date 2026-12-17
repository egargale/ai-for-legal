---
name: legal-norm-validity-check
description: Verify whether a cited statute, regulation, rule, decision, guidance document, or other legal norm is authentic, current, applicable, and authoritative for the stated jurisdiction, date, territory, subject, and forum. Use before relying on a norm or when validity, hierarchy, amendment, repeal, or conflict is disputed.
---

# Legal norm validity and applicability check

Determine what the source is, whether it is in force, and how much authority it carries in the precise context. Do not infer validity from a search result, title, unofficial copy, or model memory.

## Required frame

Identify the jurisdiction, issuing body, instrument, provision, relevant date, territory, subject, forum, and proposition for which the user wants to rely on it. A norm can be authentic yet not in force, current yet inapplicable, or relevant yet nonbinding.

## Workflow

1. Retrieve the instrument through the active jurisdiction's authorized legal research tools, preferring official and consolidated sources.
2. Confirm identity: official title, identifier, issuer, adoption or decision date, publication source, and retrieved URL.
3. Check lifecycle: commencement, effective date, amendments, correction, repeal, replacement, sunset, transition, and future changes.
4. Check scope: territory, persons, subject matter, thresholds, exceptions, temporal reach, and forum.
5. Classify authority: binding primary law, delegated rule, controlling decision, persuasive decision, official guidance, policy, draft, proposal, commentary, or other material.
6. Check conflicts and hierarchy using the active jurisdiction's rules. Do not transfer another jurisdiction's hierarchy assumptions.
7. Verify the exact cited proposition against the operative text and preserve the relevant provision and version date.

If the authorized tools cannot establish one of these points, report it as unresolved rather than filling the gap from memory.

## Output

```markdown
# Norm validity check
- Instrument: [official identity]
- Jurisdiction / issuer: [values]
- Relevant date and territory: [values]
- Source and retrieval date: [official URL]
- Status: [in force / amended / repealed / future / draft / unresolved]
- Authority: [classification and weight]
- Applicability: [applies / does not apply / unresolved, with conditions]
- Proposition verified: [yes / no / qualified]

## Lifecycle and version evidence
[details]

## Scope, exceptions, and conflicts
[details]

## Unresolved checks
[items]
```

## Guardrails

- Do not call guidance, a draft, or a proposal binding law.
- Do not rely on an unofficial source when official status remains unverified.
- Do not assume a provision applies merely because its topic matches.
- Do not cite a current consolidated text for an earlier event without checking historical effect.
