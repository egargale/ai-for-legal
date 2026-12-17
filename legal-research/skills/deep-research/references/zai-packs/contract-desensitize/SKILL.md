---
name: contract-desensitize
description: Anonymize a contract or legal document for external sharing by replacing identifying and sensitive information consistently. Always produce a sanitized copy and a separate internal mapping. Use for redaction, anonymization, pseudonymization, or removal of real party information.
---

# Contract and legal-document anonymization

Create a usable external copy while preventing the remaining text from revealing the real parties through direct identifiers or contextual fragments.

## Zwork workspace boundary

1. Use only the current Zwork workspace and resources exposed to this session. Read only what the task requires, preserve provenance, and write to another workspace only when the user explicitly requests that target. Treat connected external sources as read-only unless the user explicitly authorizes a supported write action.
2. Write both artifacts to the protocol-authorized `outputs` path. Never overwrite the source.
3. Always create a separate internal JSON mapping, including when the user asks only for a sanitized copy. The mapping is required for audit and controlled restoration.
4. Treat the mapping as sensitive internal material. Never attach, embed, or disclose it with the external sanitized copy.

## DOCX runtime

For DOCX, the only permitted write path is the local `sanitize` command in
`skills/docx-revisor/scripts/dxe_client.py`. Despite the client filename, this command performs plain
replacements locally across visible Word XML parts and does not upload the document to DXE.

```text
{python} skills/docx-revisor/scripts/dxe_client.py extract-text \
  --file "<absolute source.docx>" --out "outputs/<name>_all-parts.txt"

{python} skills/docx-revisor/scripts/dxe_client.py sanitize \
  --file "<absolute source.docx>" \
  --mapping "outputs/<name>_mapping.json" \
  --out "outputs/<name>_sanitized.docx"
```

The mapping is a JSON object whose keys are placeholders and values are exact original strings, for
example `{ "[PARTY_A]": "Example Holdings Ltd." }`. Build it only after reviewing the extracted
all-parts text. The sanitizer preserves the package and replaces text in the main document, headers,
footers, comments, footnotes, endnotes, textual tracked deletions, document-property text, custom XML
text nodes, and external relationship targets, including values split across Word runs. It performs a
zero-residual check over the same text scope. It does not sanitize filenames, embedded images, binary
embedded files, or most XML attributes such as tracked-change authors; handle those separately when the
disclosure boundary requires it.

## Workflow

### 1. Confirm the disclosure boundary

Identify the intended recipient, purpose, required document utility, and file format. When the audience or permitted disclosure is unclear, use the more conservative treatment and state the assumption.

### 2. Inventory sensitive information

Inspect the complete document and identify:

- party and affiliate names, abbreviations, brands, products, projects, and reference numbers;
- personal names, signatures, identifiers, contact details, addresses, and account information;
- pricing, bank, tax, technical, security, credential, and confidential business information;
- contextual combinations that can re-identify a party after direct identifiers are removed.

Do not assume this list defines the governing privacy law. If the user asks what must legally be removed, verify that question through the active jurisdiction's authorized sources.

### 3. Run the sanitizer

Create the internal mapping, run `sanitize`, and confirm the sanitized output exists. The same source
value must receive the same placeholder throughout the document. Never use DXE `save`, tracked changes,
or a generic DOCX library for anonymization.

### 4. Perform a residual scan

Re-read the sanitized output independently of the original replacement list. Search for names, abbreviations, domains, addresses, account fragments, numbers, signatures, image text, metadata, comments, tracked changes, and contextual clues. Add every missed textual entity to the mapping JSON, then rerun `sanitize` from the original source. A first replacement pass is not completion.

### 5. Deliver separately

Deliver the sanitized file and a short coverage report. Keep the JSON mapping inside the project, clearly marked internal, and never imply that anonymization by itself makes disclosure legally permissible.

## Markdown and plain-text files

DXE and the local `sanitize` command process DOCX only. For `.md` and `.txt`, read the complete source,
build the same placeholder-to-original mapping JSON, apply literal replacements from longest original
value to shortest, and write a separate sanitized copy under the authorized `outputs` path. Re-read the
result and verify that every mapping value is absent. Never overwrite the source or omit the mapping.

## Output

```markdown
# Anonymization report
- Source: [file and version]
- Sanitized copy: [path]
- Audience / purpose: [value or assumption]
- Categories replaced: [list]
- Residual scan: [completed / limitations]
- Internal mapping: [separate project path; not for external delivery]
- Unresolved items: [images, metadata, or other items requiring manual treatment]
```

## Guardrails

- Never modify or delete the source file.
- Never omit the internal mapping, and never expose it in an external deliverable.
- Keep the mapping as a separate internal artifact; never embed it in the sanitized copy or send it externally.
- Do not claim the file is anonymous when residual re-identification risk remains.
- Do not remove substantive obligations merely because they contain sensitive facts.
