---
name: eu-official-legal-research
description: Research an EU-law question using CELLAR and EDPB official sources while separating EU authority from Member State law.
---

# EU Official Legal Research

1. Identify the governing EU instrument, relevant date, Member State dimension, and requested output.
2. Search CELLAR by title or CELEX and retrieve the selected canonical CELLAR work.
3. For data-protection guidance or Board decisions, search EDPB, retrieve document metadata, then read
   relevant official PDF attachments. Stop and report `ocrRequired` when no text layer is available.
4. Continue all cursors until the relied-on passage is covered.
5. Verify instrument type, amendments, corrigenda, application date, transposition requirements, and
   authority weight. Use controlled web tools for other first-party sources when needed.
6. Separate verified authority, legal synthesis, assumptions, Member State questions, and open checks.

Do not run arbitrary SPARQL, pass arbitrary URLs to EDPB tools, treat guidance as legislation, or claim
complete national-law or good-law coverage from these providers.
