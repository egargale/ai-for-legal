---
name: argument-chain-construction
description: Build a traceable legal argument from verified rules, supported facts, inferential steps, counterarguments, and a bounded conclusion. Use when drafting or reviewing a multi-step analysis, submission, advice, pleading, or rebuttal that must remain logically complete and internally consistent.
---

# Legal argument chain construction

Turn scattered research and factual material into a transparent chain of reasoning. This Skill organizes
the argument; it does not supply missing authority, evidence, or jurisdiction-specific rules.

## Method

1. State the exact proposition to be established, together with the governing jurisdiction, forum,
   date, posture, and audience.
2. List every legal premise and verify it through the active jurisdiction's authorized research tools.
   Record authority weight, currency, exceptions, and unresolved conflicts.
3. List every factual premise and connect it to user-provided material or identified evidence. Separate
   established facts, disputed facts, assumptions, and missing facts.
4. Build the chain one step at a time: rule, required element, supporting fact, inference, intermediate
   conclusion, and final consequence. Do not skip an intermediate proposition merely because it seems
   obvious.
5. Test the chain for circular reasoning, hidden assumptions, overbroad rules, causation gaps,
   inconsistent positions, omitted elements, and a remedy that does not follow from the analysis.
6. Construct the strongest plausible counterargument and an alternative chain where the record permits
   more than one interpretation.
7. Qualify the conclusion to match the weakest material premise and identify what would change it.

## Output

```markdown
# Argument objective
[Precise proposition and boundary]

## Reasoning chain
| Step | Rule or fact | Verified support | Inference | Status |

## Counterargument chain
| Step | Competing premise | Support | Consequence |

## Gaps and contradictions
- [Missing authority, fact, evidence, or inferential step]

## Bounded conclusion
[Conclusion, confidence boundary, and next verification]
```

## Guardrails

- Do not invent a premise to complete the chain.
- Do not present persuasive authority as controlling or an allegation as an established fact.
- Do not conceal adverse authority, conflicting evidence, or a viable alternative interpretation.
- If a material rule or fact is unverified, keep the affected conclusion expressly conditional.
