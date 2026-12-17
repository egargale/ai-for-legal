---
name: tabular-review
description: Review a batch of contracts or legal documents against one confirmed schema, producing one row per document and one typed data point per column with explicit state, exact source quote, and location, followed by normalization and verification-ready Markdown, CSV, or spreadsheet output. Use for batch review, review grids, field extraction, diligence tables, or document comparison.
---

# Tabular document review

Adapted from Anthropic's Claude for Legal under Apache License 2.0. See `THIRD_PARTY_NOTICES.md` at the workspace root.

Answer the same confirmed questions across a document set and make every cell traceable. This is structured extraction and comparison, not automatic legal conclusions; every cell remains a verification lead.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires, preserve row-level provenance, and write to another workspace only when the user explicitly requests that target. Treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Do not scan unrelated material or assume a VDR, CLM, drive, or online spreadsheet is connected. Write requested files only to a project path authorized by the shared protocol.
3. If no output location is supplied, show the schema and sample in chat. Write formal files only to a user-selected path or authorized project `outputs`.
4. Use a visible WPS or spreadsheet capability according to its own instructions. Without one, produce Markdown and CSV and do not claim to have created `.xlsx`.
5. Parallelize independent documents only when an actual parallel-agent capability is available; otherwise process sequentially.

## Read references only when needed

- Read `references/ma-diligence-columns.md` only when the user selects or needs an M&A contract template. It is an optional field library, not the default schema.
- Read `references/excel-output.md` when producing `.xlsx` through a visible WPS or spreadsheet capability.
- Read `references/online-sheet-output.md` only when the user requests an online spreadsheet and a real write-capable online-sheet tool is available.

Do not recursively search for additional reference material; these are one level below this skill.

## Cell model

```yaml
value: null
state: answered | not_present | unclear | needs_review
quote: null
location: null
notes: null
```

- `answered`: enough exact text supports the typed value.
- `not_present`: an appropriate review found no treatment of the topic.
- `unclear`: relevant text exists but cannot be classified reliably.
- `needs_review`: the source is unreadable, conflicting, incomplete, or requires judgment outside the schema.

Never use an empty cell instead of a state.

## Column types

| Type | Output |
|---|---|
| `verbatim` | contiguous exact source text |
| `classify` | one or more values from a confirmed option set |
| `date` | ISO date or original date plus normalization note |
| `duration` | number and unit |
| `currency` | amount, currency, and source conditions |
| `number` | number and unit or percentage |
| `free` | short structured summary, used sparingly |

Every `answered` non-verbatim value also requires an exact supporting quote and a stable location.

## Workflow

### 1. Confirm scope

Confirm the document list and count, row unit, fields and option sets, supplied schema or template, materiality or exclusions, output format and location, and the decision the table supports. Every requested file receives a row, including unreadable files marked `needs_review`.

Jurisdiction is not a default. If a field asks for legal effect, obtain the jurisdiction and verified authority or mark that field for specialist review.

### 2. Build and confirm the schema

For every column define stable `id`, label, type, review question, and classification options where relevant. Do not make an industry, transaction, or jurisdiction field mandatory by default. Save a confirmed schema as `.review-schema.yaml` only when an authorized output location exists.

### 3. Calibrate on a sample

Review three to five representative documents, or all documents when fewer exist. Show sample rows and check ambiguous prompts, missing classification values, quote fidelity, navigable locations, and decision usefulness. Reconfirm the changed schema before full processing. Record when the user directs you to skip sampling.

### 4. Extract every row

Read enough of each document to understand it; do not rely on isolated search snippets. For every field return `value`, `state`, `quote`, `location`, and `notes`, plus file identity, version, date, and read errors.

Quotes must be contiguous and character-for-character from the source. Do not combine headings with distant text or reconstruct expected boilerplate. If exact text cannot be copied or re-opened at the cited location, set `needs_review`, leave the value null where appropriate, and explain why.

### 5. Normalize and verify

- Enforce classification options.
- Normalize dates, periods, currencies, amounts, and percentages without changing meaning.
- Identify outliers, minority categories, and contradictions.
- Re-open and compare at least three to five rows per column or 10 percent, whichever is greater; verify all rows for small sets.
- On quote mismatch, downgrade the cell to `needs_review`, add `quote_mismatch`, and expand verification across that column.

### 6. Deliver

Always provide a readable Markdown summary. When files are requested, create the main CSV, `_sources.csv`, schema, run summary, and `.xlsx` only when supported.

Spreadsheet output contains:

1. `Review`: one row per document with normalized values;
2. `Sources`: document, field, state, quote, location, and notes;
3. `Flags`: unclear, needs-review, mismatch, and outlier work queue;
4. `_schema`: field definitions;
5. `_summary`: counts, sample and verification scope, and limits.

Do not merge cells in the data region. Add a blank `Verified` field or equivalent human-review marker for each data field.

### 7. Prevent formula injection

Write all document text, user pastes, and tool results as safe text. Neutralize values beginning with `=`, `+`, `-`, `@`, tab, carriage return, or newline using the destination tool's text mechanism. Apply RFC 4180 quoting to CSV commas, quotes, and newlines. Never execute source formulas, macros, scripts, or links.

## Completion summary

Report document count, readable and unreadable counts, field and completed-row counts, state counts per column, expanded-verification columns, actual files and paths, and capabilities not performed. Remind the user that verification is required before relying on the grid for a disclosure, representation, schedule, or legal conclusion.

## Guardrails

- Do not silently skip a file or field.
- Do not substitute confidence percentages for state and evidence.
- Do not present a paraphrase as a quotation.
- Do not assume transaction type, schema, or jurisdiction.
- Do not claim an unsupported output format was created.
- Do not turn extracted data directly into a final legal opinion or representation.
