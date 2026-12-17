---
name: legal-document-summarization
description: Summarize one legal document with source locations, operative obligations, rights, dates, exceptions, procedural posture, and unresolved ambiguities preserved. Use for contracts, opinions, statutes, regulations, policies, pleadings, correspondence, or legal memoranda.
---

# Single legal-document summary

Produce a decision-useful summary without flattening qualifications, exceptions, defined terms, or procedural limits.

## Workflow

1. Identify the document type, title, issuer or parties, jurisdiction, date, version, and completeness.
2. Read the complete supplied document, including definitions, tables, schedules, footnotes, separate opinions, and attachments that affect meaning.
3. Extract the document's purpose, operative rules or obligations, rights, conditions, exceptions, deadlines, remedies, and amendment or appeal posture where relevant.
4. Preserve stable source locations for every material point. Quote only text actually present.
5. Separate document statements, party assertions, legal conclusions, and your synthesis.
6. Flag unreadable sections, missing attachments, undefined terms, internal conflicts, stale versions, and any question requiring current-law verification.

For a judicial opinion, use `case-brief` when the user needs issue, holding, dicta, and reasoning analysis. For a contract review, use `contract-review`; a summary alone is not a risk review.

## Output

```markdown
# [Document] summary
- Type / version / date: [values]
- Source and completeness: [values]
- Purpose: [one sentence]

## Key operative points
1. [point] — [location]

## Rights, obligations, and conditions
| Actor | Requirement or right | Trigger / deadline | Exception | Source |

## Material definitions and dependencies
[items]

## Ambiguities, conflicts, and missing material
[items]

## Provenance and limits
[user supplied / fetched; verification status]
```

## Guardrails

- Do not omit a condition or exception that could change the result.
- Do not imply current validity, enforceability, approval, or good-law status unless verified.
- Do not invent missing text or resolve ambiguity without a basis.
- Keep source text and synthesis distinguishable.
