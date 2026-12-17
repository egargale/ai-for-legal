---
name: evidence-evaluation
description: Evaluate supplied evidence and case materials for provenance, authenticity indicators, relevance, admissibility dependencies, probative strength, contradictions, chain gaps, and collection priorities. Use for evidence lists, chat records, documents, media, witness material, or mixed case files.
---

# Evidence evaluation and material organization

Turn a mixed record into a traceable evidence map. Evaluate what each item can support, what could weaken it, and what remains missing without deciding facts that belong to a court, tribunal, investigator, or authorized reviewer.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires, keep each source's provenance distinct, and treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Do not alter original evidence. Write indexes, timelines, and reports only to a project path authorized by the shared protocol.
3. Verify jurisdiction-specific admissibility, burden, preservation, or procedure only through the active jurisdiction's authorized legal research tools.

## Workflow

### 1. Inventory the record

Assign a stable item ID. Record filename or source, date, custodian, author or sender, format, version, collection method when known, and readability. Mark duplicates and derivative copies without deleting them.

### 2. Separate fact from assertion

For each item distinguish what it directly shows, what a person asserts, what is inferred, and what is unknown. Do not treat a filename, screenshot caption, or party description as independently verified fact.

### 3. Evaluate each item

Assess:

- provenance and continuity from source to current copy;
- authenticity indicators and unresolved manipulation risk;
- relevance to a specific issue or element;
- direct versus circumstantial support;
- internal completeness and contextual completeness;
- consistency with other items and plausible competing explanations;
- jurisdiction-dependent admissibility or exclusion questions;
- preservation, privilege, confidentiality, and handling concerns.

Use `unknown` where the record does not support a conclusion. Technical authenticity requires appropriate metadata, originals, or expert analysis; visual inspection alone is not proof.

### 4. Build issue and timeline views

Create a chronology with source IDs and an issue-to-evidence matrix. Keep contradictory accounts side by side. Do not silently choose one version.

### 5. Identify gaps and next collection actions

Prioritize missing originals, surrounding messages, attachments, metadata, witnesses, system records, authority, or foundation facts. Explain which issue each action could resolve.

## Output

```markdown
# Evidence evaluation

## Record inventory
| ID | Item | Source / custodian | Date | Integrity status | Readability |

## Issue-to-evidence matrix
| Issue or element | Supporting items | Contrary items | Assessment | Gap |

## Timeline
| Date | Event | Evidence ID | Confidence / conflict |

## Priority gaps and collection plan
1. [missing item or action] — [why it matters]

## Legal and handling limits
[unverified admissibility, privilege, preservation, or technical limits]
```

## Guardrails

- Do not declare evidence authentic, admissible, or conclusive without the required basis.
- Do not invent metadata, chain of custody, witnesses, facts, or collection steps.
- Do not alter originals or conceal contradictory material.
- Keep user-provided material distinct from independently verified authority.
