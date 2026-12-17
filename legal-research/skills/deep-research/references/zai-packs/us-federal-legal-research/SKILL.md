---
name: us-federal-legal-research
description: Research a United States federal-law question using primary sources, authority-weight analysis, and verifiable citations. Use only for federal law; do not use for state, tribal, territorial, local, or foreign law.
---

# US Federal Legal Research

## Inputs

Identify the legal issue, relevant facts, governing date, forum, procedural posture, and requested
deliverable. If the question turns on state or other unsupported law, isolate the federal portion and
state the boundary.

## Workflow

1. Classify the question before retrieval. Phase 1 can verify Federal Register publications and eCFR
   regulations; it cannot verify statutes, cases, dockets, state law, or arbitrary websites.
2. Invoke the Zwork tools directly with explicit JSON arguments. Preserve string identifiers such as
   eCFR `part: "60"`; do not coerce them to numbers.
3. For rulemaking discovery, call `federal_register_search` with, for example,
   `{"query":"...","per_page":10,"page":1,"order":"relevance"}`.
4. Retrieve metadata and the first official-text page for every relied-on document by calling
   `federal_register_get_document`, for example `{"document_number":"2024-00366"}`. For a large
   document, call `federal_register_find_in_document` with an exact phrase before sequential paging.
   If the match response has a `next_cursor`, repeat that tool with the same source arguments and the
   returned cursor to reach later occurrences.
5. For regulations, call `ecfr_get_structure` to locate the provision, for example
   `{"title":40,"part":"60","depth":2}`.
   If `next_cursor` is present, continue the structure call before concluding that a later provision is
   absent. Add `subpart` when its exact identifier is known. Then use
   `legal-us-federal.ecfr_get_section` for section text, `legal-us-federal.ecfr_get_version` for a dated
   section, or `legal-us-federal.ecfr_get_fragment` with the exact structure identifier for a subpart,
   appendix, or table.
6. For document, match, structure, section, and fragment tools, if `next_cursor` is not null, repeat
   the same tool call with that exact cursor until the relevant passage is covered or the final page
   is returned. Never describe a partial page as the complete source.
7. Validate authority type, currency, effective date, amendments, and the relationship between the
   Federal Register publication and codified eCFR text.
8. Apply facts to the governing elements. Separate verified authority from synthesis and assumptions.
9. Deliver a concise answer, supporting analysis, practical implications, research gaps, links, and the
   required legal-information disclaimer.

## Failure rules

- Never infer a holding, statutory text, or current status from a search snippet.
- Never treat an empty search as proof that authority does not exist.
- Never convert persuasive or nonprecedential authority into binding authority.
- Never provide unsupported state-law analysis under the federal label.
- If a structured provider is unavailable or does not cover the source class, controlled
  `web_search_law` and `web_fetch` may locate and read an independent first-party source. Do not use
  search snippets, another MCP server, or model memory as a substitute, and keep unresolved coverage,
  currency, and good-law limitations explicit.
