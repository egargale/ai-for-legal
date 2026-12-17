# legal-toolkit

Shared open-source helpers for the legal plugins. Installed automatically as a dependency; you normally do not install it by hand.

The plugin puts three commands on the Bash PATH while enabled:

- `legal-docx` — render a JSON work-product contract to `.docx`, apply tracked-changes redlines (`w:ins` / `w:del`), add anchored comments, and check deliverables for residue/layout issues.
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
legal-docx render spec.json -o memo.docx
legal-docx check memo.docx
legal-docx redline contract.docx edits.json -o contract-redlined.docx
legal-docx comment contract.docx comments.json -o contract-commented.docx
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

Each match becomes a tracked deletion of the old text and a tracked insertion of the new text. An optional `"comment"` on an edit is attached as a native Word comment anchored to the change. Unmatched edits are reported in the JSON summary on stdout and are not silently skipped in the output. Run with `--strict` to exit 2 when any edit is unmatched.

### `spec.json` (render)

```json
{
  "title": "Termini di Assistenza Legale",
  "language": "it-IT",
  "parties": {"Fornitore": "Acme S.r.l."},
  "content": "## 1. Oggetto\n\nIl servizio è reso **come da allegato** ...\n\n| Voce | Importo |\n|---|---|\n| Canone | 100 |",
  "disclaimer": "Bozza per revisione legale — non costituisce parere legale."
}
```
`content` is a Markdown subset (`#`–`####` headings, `---` rules, nested lists, `|` tables, `**bold**`, `[____]` placeholders, safe `https?://` links). `parties` generates an English/Chinese signature block only when `content` has no signature section; for other languages include the signature block in `content` and omit `parties`. The disclaimer is rendered with the `AutoLegalDisclaimer` style; header shows the title; footer has localized PAGE / NUMPAGES fields.

### `comments.json` (comment)

```json
{
  "author": "Contract Review",
  "comments": [
    {"contains": "thirty (30) days", "start_text": "thirty (30) days", "text": "Playbook prefers 60 days"},
    {"paragraph": 12, "text": "Whole-paragraph note"}
  ]
}
```
Select a paragraph by `contains` (text in a top-level paragraph) or `paragraph` (0-based index), and optionally an anchor span with `start_text`/`end_text`. Unmatched comments are reported and `--strict` exits 2.

### `check`

`legal-docx check FILE.docx...` scans the document XML (skipping the `AutoLegalDisclaimer` paragraph) and reports ERROR (AI/assistant identity residue, disclaimer or internal tool names in body, Markdown residue, links in body, blank numbering, adjacent tables, missing `w:tblGrid`, bare blank signature dates) and WARN (half-width quotes, today's date, verification-pending wording, relative time anchors, short body, missing date line). Exits 1 on any ERROR; `--json` emits a machine-readable report.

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
