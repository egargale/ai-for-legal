---
name: legal-docx
description: Create a new, delivery-quality legal Word document with the bundled local renderer. Use docx-revisor instead when an existing DOCX must retain its formatting, comments, or tracked changes.
---

# Create a new legal DOCX

Use this skill for a new Word deliverable such as a memorandum, contract-review report, cited table,
legal opinion, compliance assessment, research report, or draft. If the user supplied a DOCX whose
formatting, comments, or tracked changes must be preserved, use `docx-revisor` instead.

## Workflow

1. Complete the legal research, analysis, and drafting with the applicable Legal skill. For a new legal
   document, use `legal-research-drafting` for the content and form.
2. Prepare a JSON input containing the final title, complete Markdown body, document language, and a
   disclaimer localized to the document language. `parties` can generate a signature block for English
   and Chinese agreements. For any other language, include a complete localized signature block in the
   Markdown body and omit `parties`.
3. Run the bundled local renderer:

   ```text
   {python} skills/legal-docx/scripts/draft_to_docx.py input.json output.docx
   ```

4. Run the legal-document checker:

   ```text
   {python} skills/legal-research-drafting/scripts/check_docx.py output.docx
   ```

5. Confirm that the output exists, opens as a DOCX, and contains the expected title, headings, tables,
   citations, and substantive text. Resolve every checker error before delivery.

## Input contract

```json
{
  "title": "Document title",
  "type": "Memorandum, review report, agreement, or other work product",
  "parties": {},
  "content": "# Document title\n\nComplete approved Markdown body",
  "date": "[DATE]",
  "language": "en-US",
  "disclaimer": "This material is a research draft for informational purposes and is not legal advice. Qualified counsel should review it before reliance or use."
}
```

The disclaimer must use the same natural language as the document. Do not retain the English example
when the user requested another language.

For non-English and non-Chinese agreements, write the complete localized signature block in `content`
and omit `parties`; the renderer fails closed instead of silently emitting an agreement without it.

## Guardrails

- Select the output format from the requested work product, not the source extension. HTML, PDF, text,
  and source-only DOCX inputs can all produce a new DOCX.
- Do not use this create route to overwrite or reconstruct an existing DOCX that needs preserved
  formatting or revision history; use `docx-revisor` for that case.
- Use a descriptive filename under the authorized `outputs/` directory and never overwrite the source.
- Do not claim delivery unless the file exists and the final content checks pass.
