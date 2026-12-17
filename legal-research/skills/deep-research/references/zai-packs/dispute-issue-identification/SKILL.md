---
name: dispute-issue-identification
description: Identify the legally material issues in a matter, distinguish factual disputes from legal disputes, and rank them by their effect on claims, defenses, procedure, and remedies. Use when case materials contain competing positions and the user needs a focused issue list before research or analysis.
---

# Dispute and issue identification

Convert competing narratives into neutral, answerable legal issues. An issue belongs in the final list
only when resolving it could materially affect a claim, defense, procedural step, or remedy.

## Method

1. Identify the parties, requested relief, defenses, procedural posture, governing jurisdiction, and
   relevant date. Do not assume a party's characterization is legally correct.
2. Separate agreed facts, disputed facts, unsupported allegations, and facts that are simply missing.
3. Record each party's material position and the authority or evidence offered for it.
4. Translate each material disagreement into a neutral question that a court, regulator, decision-maker,
   or adviser could answer.
5. Classify every issue as factual, legal interpretation, legal application, evidence, procedure,
   jurisdiction, or remedy. Split compound questions when different rules or facts decide them.
6. Rank issues as threshold, outcome-determinative, secondary, or background. Put jurisdiction,
   standing, limitation, preclusion, and other dispositive threshold issues first when applicable.
7. Link each issue to the facts, evidence, and authority needed to resolve it, and mark unresolved inputs.

## Output

```markdown
# Issue map

## Threshold issues
| Issue | Type | Parties' positions | Needed support | Status |

## Outcome-determinative issues
| Issue | Type | Parties' positions | Needed support | Status |

## Secondary issues
| Issue | Why it matters | Dependency |

## Agreed and background matters
- [Matter that does not require adjudication]

## Missing inputs
- [Fact, evidence, authority, jurisdiction, or date]
```

## Guardrails

- Phrase issues neutrally; do not embed the preferred answer in the question.
- Do not turn every factual inconsistency into a legal issue.
- Do not merge distinct claims, defenses, parties, or remedies into one generic issue.
- If the materials show only one side, label the opposing position as unknown rather than inventing it.
