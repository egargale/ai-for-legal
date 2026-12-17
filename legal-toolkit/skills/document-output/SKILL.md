---
name: document-output
description: Produce contract redlines, Excel workbooks, or HTML dashboards with the bundled open-source legal-toolkit commands. Use whenever a skill needs tracked changes in .docx, an .xlsx output, or a data-heavy dashboard.
---

# Document output

Use the `legal-toolkit` commands through Bash instead of assuming an office add-in or proprietary product. They are installed with the plugin and are on PATH while it is enabled.

- **Render a deliverable .docx from a JSON work-product contract**: write a spec with `title`, `language` (`en`, `zh`, `ja`, ...), `content` (Markdown: `#`–`####` headings, `**bold**`, `[____]` placeholders, `[label](https://...)` links, lists, `|` tables), `disclaimer`, and optional `parties` (English/Chinese signature block only), then run `legal-docx render spec.json -o OUTPUT.docx`. The disclaimer goes in the `AutoLegalDisclaimer` style, the header carries the title, and the footer has localized PAGE / NUMPAGES fields.
- **Check the .docx before delivering**: run `legal-docx check OUTPUT.docx` (add `--json` for machine output; exit 1 on errors). It flags AI/assistant identity residue, disclaimers or tool names in the body, Markdown residue, links in body, blank numbering, adjacent/malformed tables, and warns on half-width quotes, today's date, verification-pending wording, and relative time anchors. Fix every ERROR; treat WARN as something to confirm or clear.
- **Tracked-changes .docx**: write an edits JSON file with `{"edits": [{"old": "...", "new": "...", "comment": "optional bound comment"}]}` and run `legal-docx redline INPUT.docx edits.json -o OUTPUT.docx`. The command reports unmatched edits; treat any unmatched edit as something to resolve, not as applied. A `comment` is attached as a native Word comment anchored to the change.
- **Anchored comments**: write `{"author": "...", "comments": [{"contains": "text in paragraph", "start_text": "anchor", "end_text": "optional end", "text": "comment"}]}` (or `"paragraph": N` instead of `contains`) and run `legal-docx comment INPUT.docx comments.json -o OUTPUT.docx`. Same JSON summary and `--strict` exit 2 on unmatched comments.
- **.xlsx workbook**: write a workbook JSON file and run `legal-xlsx create spec.json -o OUTPUT.xlsx`. Use `legal-xlsx append BOOK.xlsx SHEET rows.json` to add rows to an existing sheet. The command reopens the workbook to verify it.
- **Dashboard**: write the dashboard JSON and run `legal-dashboard render spec.json -o dashboard.html --markdown dashboard.md`. The HTML is self-contained and escapes all untrusted values.

If the required Python packages are missing, tell the user to run `pip install python-docx openpyxl lxml` — do not switch to a proprietary office integration. If a document MCP server is already connected and the user prefers it, that is fine, but the bundled helpers are the default.
