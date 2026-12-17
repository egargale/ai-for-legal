# Deep-research source lanes

The first-party deep-research workflow uses only open official sources and the
bundled `legal-research` helper. No proprietary research product, no vendor
MCP, no API key.

## EU — Publications Office CELLAR and EDPB

- **CELLAR REST content negotiation** — `https://publications.europa.eu/resource/celex/{CELEX}`
  with `Accept: application/xhtml+xml` (or `application/pdf`) and a required
  `Accept-Language` (ISO-639-3, e.g. `eng`, `ita`). Returns `303` to the
  negotiated content stream; follow it. `eur-lex.europa.eu` web pages return a
  JS challenge to scripts — use Cellar.
- **CELLAR bounded SPARQL** — `https://publications.europa.eu/webapi/rdf/sparql`
  for work metadata (CELEX lookup, titles, dates). The helper holds the query;
  do not issue arbitrary SPARQL.
- **EDPB** — official documents listing and PDF attachments for data-protection
  guidance and Board decisions. The helper searches and fetches metadata/PDF
  text; scanned PDFs with no text layer return `ocrRequired` and the researcher
  stops and reports it.
- Identifiers: CELEX (`32016R0679`), ELI, Cellar resource URI. The helper
  resolves a CELEX to its canonical CELLAR work before retrieval.

## Italy — Normattiva Open Data

- **Base URL** — `https://api.normattiva.it/t/normattiva.api/bff-opendata/v1`
  (production). Do not use `www.normattiva.it` for scripts — the IPZS
  protection layer 409-blocks that host.
- **Search** — `POST /ricerca/semplice` (`testoRicerca`) or `/ricerca/avanzata`
  (title, act type, dates, number/year). Returns metadata only.
- **Act text** — `POST /atto/dettaglio-atto` with `{dataGU, codiceRedazionale, idArticolo}`
  from a search row (verified live to return the article HTML); or
  `POST /atto/dettaglio-atto-urn` (article text by URN; intermittently 404/500 — retry), or the
  async export flow: `nuova-ricerca` → `conferma-ricerca` → `check-status`
  (poll on 200; finish on `303` with `x-ipzs-location`) → download the zip.
- Normattiva is the official record for Italian acts (type, number, dates,
  validity). Scope limits: ministerial decrees (DM) are not covered; EU acts
  live in the EU lane; authority acts are outside both.
- **Gazzetta Ufficiale** (`https://www.gazzettaufficiale.it/`) for publication
  references.

## Other national jurisdictions

See `national-legislation.md` — resolve the jurisdiction, use its official
national legislation database / gazette, report a gap when uncovered.

## Web search

Public-web search may probe context (news, regulator pages, official
announcements) but is a **lead only** — the authority is the official primary
text, retrieved from the lane above.

## Verification

Use the `verify-authority` leaf (and `legal-research norm-check`) on every
authority: identity, issuer, effective date, amendments/repeals, territorial
scope, authority level. Unresolved checks stay unresolved.

## Vendored API references

The law API reference documents are vendored under `references/laws/` in this repo:

- `references/laws/eur-lex.md` — EUR-Lex / Publications Office Cellar access routes, identifiers, and measured caveats.
- `references/laws/normattiva.md` — Normattiva Open Data REST API reference (wire names, fields, endpoints).
- `references/laws/normattiva-api-research-2026-10-05.md` — verified client notes for the async export flow.
- `references/laws/openapi-bff-opendata-v0.json` — machine-readable OpenAPI descriptor for the Normattiva BFF.

Read the relevant file before writing a fetch call; do not reconstruct URLs from memory.

## Vendored Z.AI jurisdiction packs

`references/zai-packs/` holds all 37 Z.AI legal-mcp downloads with provenance in
`zai-packs/SOURCES.tsv`: 29 general packs (including the `legal-core-rules`
entry point), the EU pair (`eu-official-legal-research` + `legal-eu-official`),
and the US federal / Japan / Hong Kong pairs (`us-federal-legal-research` +
`legal-us-federal`, `jp-egov-legal-research` + `legal-jp-egov`,
`hk-official-legal-research` + `legal-hk-official`). Read them as workflow
references; call the official sources directly (never a Z.AI-hosted tool or
vendor MCP). Italy has no Z.AI pack and remains the Normattiva lane.
