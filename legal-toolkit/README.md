# legal-toolkit

Shared open-source helpers for the legal plugins. Installed automatically as a dependency; you normally do not install it by hand.

The plugin puts three commands on the Bash PATH while enabled:

- `legal-docx` — apply replacements to a `.docx` as Word tracked changes (`w:ins` / `w:del`).
- `legal-xlsx` — build or update `.xlsx` workbooks.
- `legal-dashboard` — render a self-contained, escaped HTML dashboard and a Markdown summary.

## Requirements

Python 3.9+ with:

```bash
pip install python-docx openpyxl lxml
```

These are open-source libraries. The helpers make no network calls and use no proprietary API.

## Usage

```bash
legal-docx redline contract.docx edits.json -o contract-redlined.docx
legal-xlsx create workbook.json -o review.xlsx
legal-xlsx append review.xlsx Findings findings.json
legal-dashboard render dashboard.json -o dashboard.html --markdown dashboard.md
```

### `edits.json`

```json
{
  "author": "Contract Review",
  "edits": [
    {"old": "thirty (30) days", "new": "sixty (60) days"},
    {"old": "Governed by the laws of Delaware", "new": "Governed by the laws of New York"}
  ]
}
```

Each match becomes a tracked deletion of the old text and a tracked insertion of the new text. Unmatched edits are reported in the JSON summary on stdout and are not silently skipped in the output. Run with `--strict` to exit 2 when any edit is unmatched.

### `workbook.json`

```json
{
  "sheets": [
    {
      "name": "Findings",
      "columns": [{"header": "Issue", "width": 42}, {"header": "Severity", "width": 12}],
      "rows": [["Indemnity cap missing", "High"]],
      "freeze_header": true,
      "autofilter": true
    }
  ]
}
```

### `dashboard.json`

```json
{
  "title": "Contract review",
  "subtitle": "Generated 2026-01-15",
  "summary": [{"label": "High", "value": 3, "severity": "high"}],
  "columns": ["Issue", "Severity", "Notes"],
  "rows": [["Indemnity cap missing", "High", "Compare to playbook §4"]],
  "reviewer_note": "Draft for attorney review.",
  "next_steps": ["Escalate to the approver", "Request the fallback position"]
}
```

The renderer HTML-escapes every value, embeds data as JSON with `<` escaped, and builds table cells with `textContent`. No external resources are emitted.

## License

Apache-2.0. See the repository `LICENSE`.
