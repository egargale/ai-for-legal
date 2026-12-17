---
name: amendment-history
description: Reconstruct the chronology of a base agreement and its amendments or successive versions, summarize all changes, or trace one provision to its latest verifiable text while flagging conflicts and missing links. Use when the user asks what changed over time, which version is current, or how a clause evolved.
---

# Amendment history and provision trace

Adapted from Anthropic's Claude for Legal under Apache License 2.0. See `THIRD_PARTY_NOTICES.md` at the workspace root.

Read the base agreement and later amendments in chronological order. Reconstruct historical facts and current verifiable text; do not automatically decide legal priority between conflicting documents or review substantive compliance.

## AutoClaw context

1. `PROJECT_CONTEXT` identifies the current project and default `outputs` path. Follow the injected Auto Legal cross-project protocol for other projects: read only what the task requires, preserve provenance, and write another project only when the user explicitly requests that target. External bound folders remain read-only.
2. Do not scan unrelated material or modify, move, or rename source documents. Write deliverables only to a project path authorized by the shared protocol.
3. Support uploads, pasted text, and active-project files. Do not assume a CLM, repository, or drive connector exists.
4. Respond in chat by default. Save only when requested and only to the authorized `outputs` path.
5. For `.docx`, use a currently visible reliable document-reading capability. State whether tracked changes were available to the reader.

## Modes

- **Full history:** summarize every material change and the net current state.
- **Provision trace:** show only versions that touched the named clause or topic and identify its latest verifiable source.

Use provision trace when the request names a clause. Otherwise use full history. Ask only when genuinely ambiguous.

## Workflow

### 1. Collect and order documents

For every file, record filename, title, type, execution or effective date, parties, claimed relationship to the base agreement, tracked-change status, and readability.

Order by: explicit execution/effective date, internal amendment relationship, amendment number, then filename date or version. Ask for confirmation when dates or numbering conflict, parties or titles suggest different contracts, a middle amendment appears missing, or duplicate versions cannot be distinguished. Continue with a candidate chain when only part is uncertain, but label the uncertain node and its effect.

### 2. Normalize and index

Read each document in full. Record every explicit modification, addition, deletion, or restatement.

- For an executed amendment or a version confirmed as final, treat its accepted inserted text as
  current version text and exclude accepted deletions.
- For an unsigned draft or a file with unresolved tracked changes, label insertions and deletions as
  proposed changes. Do not treat either side of the markup as current or operative text unless the
  document status or user confirmation supports that conclusion.
- Use comments, authors, and revision timestamps only as location clues.
- Compare adjacent clean texts when tracked changes are absent.
- Mark `needs_review` when a final text cannot be recovered reliably.

Use change types: no change, wording change, substantive change, added, deleted, restated, or indeterminate.

### 3. Trace provisions

Do not rely only on section numbers; follow headings, defined terms, cross-references, and substance. For every change record:

- previous state and new state;
- amending file and exact location;
- practical effect on rights, obligations, or process;
- whether a later document changes it again;
- latest verifiable source.

Use exact source text. If OCR, truncation, or missing pages prevent verification, say so instead of reconstructing language.

### 4. Check conflicts and gaps

Look for amendments to missing or deleted sections, inconsistent amendments, party-name changes without supporting documents, replaced but missing schedules, broken cross-references, scope conflicts, missing pages, and missing intermediate amendments. Show conflicting text side by side. Decide legal priority only when supplied materials or verified authority support it; otherwise route the interpretation issue.

## Full-history output

```markdown
# [Agreement / counterparty] amendment history

## Scope and version chain
| Order | File | Type | Date | Ordering basis | Status |
|---|---|---|---|---|---|

## Changes by version
### [Amendment / version] — [date]
- **Purpose:** [express purpose or not stated]
- **Change:** [provision, before/after state, exact location]

## Net current state
| Provision | Current position | Current source | Last change | Verification boundary |
|---|---|---|---|---|

## Conflicts and gaps
- [issue, files, and reason for review]

## Sources and limits
- Read: [files]
- Missing or unreadable: [files]
```

## Provision-trace output

```markdown
# [Provision] evolution

## Original state
- **Source:** [base agreement, date, location]
> [exact text]

## Later changes
### [amendment / version, date, location]
- **Before:** [exact text or concise state]
- **After:** [exact text]
- **Practical change:** [effect]

## Latest verifiable text
- **Source:** [file, date, location]
> [exact text]

## Conflicts, gaps, and open questions
- [issue]
```

If no later document touches the provision, say that no amendment was found in the available chain and identify the base agreement as the latest verifiable source, subject to missing documents.

## Guardrails

- Do not treat filename order as conclusive.
- Do not rely only on revision markup while ignoring clean operative text.
- Do not treat author metadata as negotiation position or legal-effect evidence.
- Do not assume a jurisdiction or transfer document-priority rules between jurisdictions.
- Do not infer drafting motive, choose the “better” version, edit the source, or draft a new amendment.
