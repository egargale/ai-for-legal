---
name: multi-document-summarization
description: Synthesize multiple legal documents into a source-traceable chronology, issue map, obligation matrix, version history, and contradiction register without merging distinct sources into false facts. Use for matter files, contract packages, investigation records, or research collections.
---

# Multi-document legal synthesis

Build one coherent view while preserving where every statement came from and where sources disagree.

## Workflow

### 1. Inventory before synthesis

Record each document's ID, title, type, author or issuer, date, version, relationship, jurisdiction, completeness, and readability. Identify duplicates, superseded versions, amendments, and incorporated documents.

### 2. Define the synthesis question

Confirm whether the user needs chronology, obligations, issues, transaction state, litigation posture, authority comparison, or another view. Do not summarize every page when only a decision-specific synthesis is needed.

### 3. Extract with provenance

Create source-linked notes for material facts, assertions, rules, obligations, dates, decisions, and open actions. Keep user statements, document text, and independently verified authority separate.

### 4. Reconcile without inventing

Group consistent points, but retain conflicting dates, amounts, versions, positions, or legal conclusions side by side. Apply an order-of-precedence or supersession rule only when a source establishes it.

### 5. Produce decision views

Choose the useful views: chronology, issue matrix, party obligation table, amendment history, evidence map, or authority hierarchy. Attach source IDs and locations to every material conclusion.

## Output

```markdown
# Multi-document synthesis

## Scope and source inventory
| ID | Document | Date / version | Role | Completeness |

## Executive synthesis
[decision-relevant current picture]

## Chronology
| Date | Event or change | Source | Conflict / confidence |

## Issue or obligation matrix
| Topic | Current position | Source | Dependency / gap |

## Contradictions and version questions
| Topic | Source A | Source B | Resolution status |

## Missing material and next checks
[items]
```

## Guardrails

- Do not splice text from different documents into a false quotation.
- Do not silently select one conflicting source as true.
- Do not treat a later date as proof that a document legally supersedes another.
- Do not lose source IDs when compressing the result.
