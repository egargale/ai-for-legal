---
name: argument-strength-evaluation
description: Deconstruct a legal argument into conclusions, legal and factual premises, inferences, assumptions, counterarguments, and evidence links; then evaluate its strength and identify the changes needed to improve it. Use for briefs, submissions, advice, pleadings, or proposed reasoning chains.
---

# Legal argument construction and strength evaluation

Evaluate whether the stated conclusion follows from verified authority and supported facts. The primary output is a transparent map of strengths, weaknesses, and unresolved dependencies, not a rhetorical score.

## Method

1. State the exact conclusion and the jurisdiction, forum, and date on which it depends.
2. Separate legal premises, factual premises, inferential steps, value judgments, and hidden assumptions.
3. Attach each legal premise to retrieved authority and each factual premise to supplied evidence. Mark anything else unverified.
4. Test every inference for missing elements, overbreadth, circularity, false equivalence, causation gaps, or unsupported generalization.
5. Formulate the strongest plausible counterargument and identify any procedural, jurisdictional, remedial, or evidentiary defense.
6. Compare the argument with the controlling authority and record. Verify current law only through the active jurisdiction's authorized research tools.
7. Identify the smallest additional authority, fact, evidence, or qualification needed to improve the argument.

## Evaluation dimensions

Use qualitative calibration with reasons:

| Dimension | Question |
|---|---|
| Authority | Is the rule current, applicable, and controlling or properly weighted? |
| Facts and evidence | Does each material premise have traceable support? |
| Element coverage | Are all required elements and exceptions addressed? |
| Inference | Does each step follow without an unstated leap? |
| Counterarguments | Are the strongest opposing readings answered fairly? |
| Remedy and procedure | Does the requested result follow in this forum and posture? |

Avoid numerical precision unless the user supplied an established scoring framework.

## Output

```markdown
# Argument map and evaluation

## Conclusion under review
[precise proposition and boundary]

## Reasoning chain
| Step | Type | Proposition | Support | Status |

## Strongest points
- [point and basis]

## Material weaknesses
- [weakness, consequence, and what would cure it]

## Counterarguments and responses
| Counterargument | Current response | Remaining exposure |

## Overall assessment
[strong / moderate / weak / indeterminate, with reasons and uncertainty]

## Priority improvements
1. [authority, fact, evidence, or qualification]
```

## Guardrails

- Do not strengthen an argument by inventing authority, facts, evidence, or quotations.
- Do not hide an adverse authority or contradiction.
- Do not treat persuasive authority as controlling.
- Do not present an indeterminate argument as likely to succeed.
