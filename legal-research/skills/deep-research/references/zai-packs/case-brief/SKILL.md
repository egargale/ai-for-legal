---
name: case-brief
description: Brief a single judicial opinion into a structured summary — facts, issue, holding (kept distinct from dicta), reasoning, and the portable rule — for use in legal research and answers. Use when the user asks to "brief" a case, wants "the holding" of a decision, or supplies an opinion to analyze. Work only from opinion text that was fetched or provided; never brief a case from model memory.
---

# Case brief

Turn one judicial opinion into a structured brief that a legal answer can rely on. The goal is an accurate map of what the case decides — not a loose paraphrase.

## Inputs

Work from the opinion text retrieved through an authorized tool in the active jurisdiction contract, or from text the user supplied. Identify the deciding court and the decision date. If you were given only a case name or citation and could not retrieve the text, say that the opinion could not be verified and do not produce a substantive brief from model memory.

## Brief structure

Produce these fields; keep each tight and grounded in the opinion's own language:

- **Case:** name and citation as the source gives them; mark any field the source does not supply as unverified rather than guessing.
- **Court and date:** the deciding court and the date of decision.
- **Procedural posture:** how the matter reached this court (what the lower tribunal did, and what is under review).
- **Facts:** only the facts the court relied on to decide — not every fact. A few sentences.
- **Issue:** the precise question the court answered, stated narrowly (usually a yes/no question).
- **Holding:** the court's answer to that issue in one sentence — the outcome plus the rule it rests on.
- **Reasoning:** the court's own logic linking the rule to the facts. Quote the operative language when you have the text; otherwise paraphrase and label it a synthesis.
- **Rule:** the portable rule the case stands for — stated no more broadly than the holding supports.
- **Notes:** separate opinions worth knowing, any later history visible in the text, and facts that would distinguish the case.

## Holding vs. dicta (do not blur them)

- The holding is only what was necessary to decide the issue before the court. Anything broader — hypotheticals, remarks on facts not before the court, a concurrence, or a dissent — is dicta or non-controlling and must be labeled as such, never presented as the rule.
- Do not state the rule more broadly than the holding. If the court expressly limited its ruling (to these facts, this posture, this question), carry that limit into the Rule.
- A denial of review or a summary disposition is not an endorsement of the lower court's reasoning; say only what the source actually shows.

## Provenance and verification

- Briefed from fetched or supplied opinion text → the brief is grounded in the source; tag it `[fetched — primary]` or `[user provided]`.
- If the opinion text is unavailable, identify the missing source and retrieval gap, then stop before stating facts, reasoning, a holding, or a rule from model memory. Recommend retrieving the opinion before relying on it.
- Quote only language actually present in the source. Never invent a citation, quotation, docket number, or holding.
- You cannot confirm a case is still good law without checking its later treatment. If you have not verified it, say the good-law status is unverified rather than implying the case still stands.
