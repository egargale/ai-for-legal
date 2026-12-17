---
name: is-this-a-problem
description: Triage one quick product or business legal question into proceed with preparation, needs review, or pause and escalate, while identifying the single most important missing fact and next action. Use for “is this a problem,” “can we do this,” “does Legal need to review,” “quick question,” or same-minute sanity checks.
---

# Quick legal issue triage

Adapted from Anthropic's Claude for Legal under Apache License 2.0. See `THIRD_PARTY_NOTICES.md` at the workspace root.

Give the shortest responsible answer to one decision question. This is initial triage, not final legal advice or a substitute for specialized review.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires and keep provenance distinct. Do not scan unrelated material; treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Without project context, answer from this turn. Do not require project creation.
3. Respond in chat. Do not create files, alter project state, or claim that approval or tracking occurred.
4. Apply documented company calibration, policy, contract permissions, and approval boundaries when available. If none is available, say the result is not company-calibrated.

## Triage

### 1. Restate the decision

Confirm in one sentence what the user wants to do, where, for whom, and with what data or material. Do not collapse several complex questions into one triage result.

### 2. Ask one trap question

Ask the one missing question most likely to reverse the call.

| Question sounds like | Ask |
|---|---|
| Add a vendor or integration | What data or access reaches the vendor, and what use is contractually permitted? |
| Change a default or auto-enroll users | Does it preserve existing consent, preference, and opt-out choices? |
| Use a name, logo, trademark, or content | What written permission covers this use and channel? |
| Train or build with existing data | What purpose and use rights were disclosed or agreed at collection? |
| Automate a decision or recommendation | Who is affected, how material is the outcome, and is there human review? |
| “Internal only” | Whose data is processed—employees, customers, or third parties? |
| “We already do something similar” | What is materially different this time? |

If one answer is insufficient, choose `needs review` and list the minimum fact set rather than conducting a long interview.

### 3. Do only the minimum verification

If one legal rule, effective date, or authority will resolve the question and a matching authorized lookup skill is visible, use it. Route multi-issue, multi-jurisdiction, or novel questions to a specialized skill. If the active tools cannot verify the necessary law, do not substitute a confident answer from memory.

### 4. Choose one status

#### ✅ Proceed with current preparation

Use only when critical facts are sufficient, the action fits documented policy or authorization, no specialized trigger is apparent, and any necessary authority was actually verified. This is not final approval or permission to sign or launch.

#### ⚠️ Needs review

Use when a decisive fact, current law, company position, contract right, or specialized assessment is missing. Name exactly what to review and the minimum material needed.

#### 🛑 Pause and escalate

Use when the contemplated external action is difficult to reverse and presents a reasonably supported material risk, conflicts with an explicit prohibition or choice, lacks critical material, or requires authorized risk acceptance. State which step should pause and what condition releases the pause. Do not use pause merely because the answer is uncertain.

## Output

Keep the answer to three to six lines:

```markdown
[✅ Proceed with preparation | ⚠️ Needs review | 🛑 Pause and escalate]

**Why:** [one sentence separating facts from unknowns]
**Next:** [one concrete action]
**Boundary:** [assumption, jurisdiction, calibration, or unverified item]
```

If the question is too complex, say so and route only to a skill that is currently visible.

## Guardrails

- Do not trade speed for false certainty.
- Do not turn “no issue found yet” into “no risk.”
- Do not cite law or enforcement from model memory.
- Do not invent policy, approval scope, owner, or timing.
- Do not grow the triage into a memorandum; route complex work.
