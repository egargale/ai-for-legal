---
name: document-output
description: Produce contract redlines, Excel workbooks, or HTML dashboards with the bundled open-source legal-toolkit commands. Use whenever a skill needs tracked changes in .docx, an .xlsx output, or a data-heavy dashboard.
---

# Document output

Use the `legal-toolkit` commands through Bash instead of assuming an office add-in or proprietary product. They are installed with the plugin and are on PATH while it is enabled.

- **Tracked-changes .docx**: write an edits JSON file with `{"edits": [{"old": "...", "new": "..."}]}` and run `legal-docx redline INPUT.docx edits.json -o OUTPUT.docx`. The command reports unmatched edits; treat any unmatched edit as something to resolve, not as applied.
- **.xlsx workbook**: write a workbook JSON file and run `legal-xlsx create spec.json -o OUTPUT.xlsx`. Use `legal-xlsx append BOOK.xlsx SHEET rows.json` to add rows to an existing sheet. The command reopens the workbook to verify it.
- **Dashboard**: write the dashboard JSON and run `legal-dashboard render spec.json -o dashboard.html --markdown dashboard.md`. The HTML is self-contained and escapes all untrusted values.

If the required Python packages are missing, tell the user to run `pip install python-docx openpyxl lxml` — do not switch to a proprietary office integration. If a document MCP server is already connected and the user prefers it, that is fine, but the bundled helpers are the default.
