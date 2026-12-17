---
name: matter-briefing
description: Produce a concise briefing for one legal matter or project covering current posture, recent changes, deadlines, exposure or materiality where recorded, ownership, source gaps, risk re-assessment prompts, and open decisions. Use before a management update, internal meeting, outside-counsel call, or when the user asks where a matter stands.
---

# Matter briefing

Adapted from Anthropic's Claude for Legal under Apache License 2.0. See `THIRD_PARTY_NOTICES.md` at the workspace root.

Build a source-grounded briefing for one matter. Report project state and decision needs; do not predict outcomes or choose strategy for the user.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires and keep each source workspace's facts distinguishable. Treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Treat project metadata and memory as context, not conclusive evidence. Read only relevant recent deliverables.
3. Do not scan unrelated material or silently combine matters. Write to another workspace only when the user explicitly requests that target. If no workspace materials are available, use supplied materials and label the result as limited when necessary.
4. Respond in chat by default. Save only when requested and only to a project path authorized by the shared protocol.

## Minimum record

Try to identify:

- matter name, type, stage, and status;
- most recent reliable update and its date;
- the last three to five material events;
- next deadline, milestone, or meeting;
- recorded risk rating and its source;
- open questions, owners, and missing documents.

For disputes, investigations, or other exposure-driven matters, also look for recorded forum or docket, outside counsel, exposure range, reserve, materiality, conflicts or authorization status, and internal owners. Treat these as optional fields: report `not provided` rather than blocking the briefing or inventing values.

## Workflow

### 1. Build the source inventory

Record every file, version, and update date actually used. Distinguish project metadata, memory, formal work product, user statements, and external read-only material.

### 2. State the current posture

Answer: what stage is this in, what is happening, why, and who is waiting for whom? If sources conflict, show both versions and identify what must be confirmed.

### 3. Identify changes

List three to five material changes in reverse chronological order. Include date, event, source, and effect on the next step. Do not manufacture history to fill the section.

### 4. Separate dates

Classify dates as:

- hard deadline supported by a document or verified rule;
- internal target;
- unverified date.

If calculating a deadline or relying on current law, use only the active jurisdiction's authorized research tools and show the calculation basis. If coverage is insufficient, flag the gap.

### 5. Check staleness and risk

- Measure staleness from the latest reliable update. Flag information older than 30 days unless the project specifies another cadence.
- Preserve an existing risk rating and cite its source. Do not silently re-rate.
- Ask whether new facts require re-assessment. Route to a risk skill only when the user requests re-assessment.
- For exposure, reserve, and materiality, report recorded values and the last update date; do not estimate missing amounts.

### 6. Check governance and ownership

Report available conflicts, authorization, approval, confidentiality, service, internal-owner, and outside-counsel records. Absence of a record means `not found—owner confirmation required`, not failure or completion. A separate matter-intake workflow is not a prerequisite.

## Output

```markdown
# [Matter] — briefing as of [date and time]

**Stage / status:** [value or not provided]
**Risk:** [recorded rating and source / not rated]
**Last reliable update:** [date and source] [staleness warning]

## One-line conclusion
[The most important current-state statement, without predicting outcome.]

## Current posture
[What is happening, why, and who is waiting for whom.]

## Recent changes
- [date] [event] — [effect] (source: [file/user])

## Next steps and deadlines
- **Nearest hard deadline:** [date, event, basis]
- **Internal milestone:** [event]
- **Waiting on:** [person/role and material, if known]

## Exposure and ownership (when relevant)
- **Exposure / reserve / materiality:** [recorded value, date, source, or not provided]
- **Internal owner / outside counsel:** [recorded names or not provided]
- **Conflicts / authorization:** [recorded status or not found]

## Risk re-assessment prompts
- [Does the recorded rating still fit the new facts?]

## Open decisions
1. [question, known owner, required material]

## Sources and gaps
- Used: [files and versions]
- Missing or unreadable: [materials]
```

Add meeting questions only when the meeting purpose is known.

## Guardrails

- Do not predict success, sanctions, liability, or settlement outcome.
- Do not treat an old rating, reserve, or owner as current without a date.
- Do not modify project metadata or memory; this skill is read-only by default.
- Do not merge facts from different matters.
- Do not invent deadlines, counsel, owners, approvals, exposure, or conflicts status.
