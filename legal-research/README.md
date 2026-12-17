# Legal Research Plugin

First-party deep legal research over open official sources. Runs locally in CodeBuddy Code — no proprietary research product, no vendor MCP, no API key.

The workflow replaces the old Westlaw Deep Research connector with open source lanes:

- **EU** — Publications Office CELLAR (EUR-Lex content negotiation and bounded SPARQL) and EDPB guidance/decisions.
- **Italy** — Normattiva Open Data (search, act detail, async export) and Gazzetta Ufficiale.
- **Other national jurisdictions** — routed to the official national legislation database / gazette; uncovered jurisdictions are reported as gaps.
- **Web search** — context leads only, never the authority.

## First run

```
/legal-research:deep-research "what must a data controller disclose under GDPRs Article 13?" --jurisdiction EU
```

The skill frames the question, searches and retrieves the primary texts, verifies each authority, and writes a cited research memo to `~/.codebuddy/legal-for/legal-research/outputs/<slug>/report.md` plus a DOCX companion.

## Skills

| Skill | Does |
|---|---|
| `/legal-research:deep-research [question]` | Run the deep-research workflow end to end |

## Agents (internal)

`deep-research-coordinator` coordinates the read-only `research-plan`, `eu-research`, `italy-research`, `national-research`, `web-search`, `verify-authority` lanes, and the single writer `research-writer`.

## Helper

`legal-research` (on Bash PATH while the plugin is enabled):

```
legal-research cellar-search --query 32016R0679
legal-research cellar-celex 32016R0679 --language en
legal-research edpb-search --query "artificial intelligence"
legal-research normattiva-search --text privacy
legal-research normattiva-detail --data-gu 2026-10-08 --codice 26G00200 --art 1
legal-research norm-check --file findings.json
```

Requires only Python 3 (stdlib); live sources are public and unauthenticated (EDPB listing and some Normattiva endpoints may rate-limit or intermittently error — report those as unresolved).

**Every output is a draft for attorney review — not legal advice.**

## Vendored API references

API reference notes for the open law sources live under `references/laws/` at the repo root
(`eur-lex.md`, `normattiva.md`, `normattiva-api-research-2026-10-05.md`, `openapi-bff-opendata-v0.json`).

## Vendored Z.AI jurisdiction packs

`skills/deep-research/references/zai-packs/` contains all 37 Z.AI legal-mcp
downloads: 29 general packs (incl. `legal-core-rules`), the EU pair, and the
US federal / Japan / Hong Kong pairs (research skill + local Node MCP server
each), with `SOURCES.tsv` provenance. They are read as references; the workflow
calls the official sources directly, never a Z.AI-hosted tool.
