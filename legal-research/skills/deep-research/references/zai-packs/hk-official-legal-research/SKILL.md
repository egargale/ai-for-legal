---
name: hk-official-legal-research
description: Research Hong Kong legislation and legislative history using the official HKeL and Legislative Council MCP tools.
---

# Hong Kong Official Legal Research

## Required invocation path

Invoke the five Zwork tools directly with explicit JSON arguments:

- `search_hk_legislation`: `{"query":"622","language":"zh-Hant","limit":10,"offset":0}`
- `get_hk_provision`: `{"cap_no":"622","provision":"10","language":"zh-Hant"}`
- `compare_hk_legislation_versions`: `{"cap_no":"622","from_date":"2024-07-01","to_date":"2026-09-01","provision":"10","language":"zh-Hant"}`
- `search_legco_materials`: `{"query":"Companies","material_type":"all","date_from":"2020-01-01","date_to":"2026-09-01","limit":10}`
- `get_legislative_history`: `{"cap_no":"622","language":"zh-Hant","limit":20}`

Use the tool schema supplied by Zwork whenever an argument is unclear.
When `get_hk_provision` returns a non-null `nextCursor`, repeat the same source-identifying arguments
with that exact value in `cursor` until `nextCursor` is null. If a version comparison is truncated,
repeat it with a specific `provision` instead of treating the partial change list as complete.

Do not start the bundled `server.cjs` directly, create an MCP client/helper script, or send raw
JSON-RPC. If a tool call fails, preserve and report its error instead of bypassing the managed entry.

## Workflow

1. Identify the issue, governing date, requested language, forum, and required source class.
2. Search HKeL, select the exact chapter and version, then retrieve every cursor page needed for the relied-on provision.
3. Use the version-comparison tool for changes and the Legislative Council tools for bills, debates, questions, motions, votes, and factual chronology.
4. Preserve the returned official URL, language, version/effective date, status, fetch time, stale flag, and source hash.
5. Separate enacted text from legislative material and separate retrieved facts from legal analysis.

Do not pass arbitrary URLs or OData expressions, invent chapter numbers or cursors, use WebFetch as a
fallback, or claim that legislative materials determine meaning without legal analysis.
