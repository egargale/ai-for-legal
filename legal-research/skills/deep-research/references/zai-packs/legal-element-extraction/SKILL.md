---
name: legal-element-extraction
description: Extract legally material facts from narratives and documents, separate facts from allegations and legal conclusions, and organize the result for later element-by-element analysis. Use for interviews, timelines, messages, pleadings, reports, or mixed case materials that need factual structuring before legal analysis.
---

# Legal fact and element extraction

Structure the record without deciding the legal outcome. This Skill extracts and classifies what the
materials say; `element-analysis` applies a verified legal test to those facts afterward.

## Method

1. Preserve source identity and location for every material statement. Keep different documents,
   speakers, projects, and versions distinguishable.
2. Split the material into atomic factual propositions: actor, action, object, date, place, state of
   mind, communication, consequence, and procedural event.
3. Classify each proposition as documented fact, party allegation, third-party statement, inference,
   legal characterization, opinion, or unknown.
4. Normalize names, dates, amounts, and defined terms without silently resolving contradictions.
5. Build a chronology and flag gaps, impossible sequences, duplicate events, and conflicting accounts.
6. Group facts by the claim, defense, duty, exception, remedy, or procedural question they may affect.
   If the governing elements have not been verified, use provisional issue labels rather than inventing
   an element list.
7. Identify the evidence that supports or contradicts each material fact and the minimum follow-up
   needed to resolve uncertainty.

## Output

```markdown
# Structured matter facts

## Parties and roles
| Party | Role | Source | Status |

## Chronology
| Date or range | Event | Source | Status | Conflict |

## Material facts by issue
| Issue or provisional element | Fact | Classification | Source | Support or conflict |

## Statements excluded from the fact set
| Statement | Reason: conclusion, opinion, duplication, or immateriality |

## Missing facts and follow-up
- [Missing fact, why it matters, and likely source]
```

## Guardrails

- Do not convert an allegation, label, or legal conclusion into an established fact.
- Do not infer intent, causation, consent, knowledge, or authority without supporting material.
- Do not discard contradictions; preserve both versions and their provenance.
- Do not state that an element is satisfied until the governing test has been retrieved and applied.
