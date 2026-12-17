# Online spreadsheet output specification

> Adapted and modified from Anthropic's Claude for Legal under Apache License 2.0. See
> `THIRD_PARTY_NOTICES.md` at the workspace root.

Use this only when the user requests an online spreadsheet and a currently available tool has verified create or write access. Confirm the destination, platform, and permission. Do not run login, cloud-authentication, package-installation, or API-library setup commands.

If online writing is unavailable, create `.xlsx`; if no workbook capability exists, create the main CSV and `_sources.csv` for manual import.

## Structure

Mirror the XLSX semantics:

- `Review`: one document per row with normalized values and hidden `_state` and `_source` fields or a supported equivalent;
- `Sources`: one document-field pair per row with complete state, quote, location, and notes;
- `Flags`: all unclear, needs-review, mismatch, and outlier items;
- `_schema`: field id, label, type, options, and prompt;
- `_summary`: counts, sampling and verification scope, limits, and human-review reminder.

Do not merge the data region. Freeze headers, enable filters, wrap text, and add blank `Verified` fields with `✓`, `✗`, and `?` validation when supported.

## Use platform features when supported

- Store exact quotes and locations in persistent cell notes or annotations. If the platform distinguishes notes from resolvable discussion comments, prefer the durable exportable form.
- Hyperlink a source filename only to a stable authorized location. Never expose a local path, temporary token, or unauthorized share link.
- Drive conditional formatting from hidden `_state`: default for answered, light yellow for unclear/needs-review, light gray for not-present.
- Define named ranges where useful, but do not use them instead of `_schema`.
- Default sharing to the creator and users explicitly named by the user. Do not enable public-link or broad organization access.
- Record any unsupported note, validation, formatting, or permission feature instead of claiming it was applied.

## Security and verification

- Force all document text, tool results, and user pastes to plain text when they begin with `=`, `+`, `-`, `@`, tab, carriage return, or newline. Verify after writing that nothing was evaluated.
- Do not execute macros, scripts, external data connections, or source formulas.
- Because notes may disappear in print or export, keep full evidence in `Sources` and all review items in `Flags`.
- Before returning the link, verify the workbook, permission, hyperlinks, formatting, validation, quotes, and state counts.

## Fallback statement

If online creation is unavailable, do not block the review. Deliver `.xlsx` or CSV and identify the reason for fallback, presentation features requiring manual restoration, and the recommended restricted-sharing setting.
