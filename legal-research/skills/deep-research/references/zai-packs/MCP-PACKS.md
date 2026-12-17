# MCP server packs — validity

The four local Node stdio MCP server packs in this directory were verified
2026-12-17 with `node configure.cjs && node verify.cjs --live` (Node v26.10.0):

| Pack | Tools | Live sources | Result |
|---|---|---|---|
| `legal-us-federal/` | 7 (`federal_register_*`, `ecfr_*`) | Federal Register, eCFR | `ok: true`, initialize/toolsList/invalidArguments/ping PASS |
| `legal-eu-official/` | 4 (`cellar_*`, `edpb_*`) | CELLAR, EDPB | `ok: true` (52 file digests, PDF wasm PASS) |
| `legal-jp-egov/` | 2 (`egov_search_laws`, `egov_get_law`) | e-Gov Laws API v2 | `ok: true` |
| `legal-hk-official/` | 5 (`search_hk_legislation`, `get_hk_provision`, `compare_hk_legislation_versions`, `search_legco_materials`, `get_legislative_history`) | HKeL, LegCo | `ok: true` |

Each server's `SHA256SUMS.txt` matches its tree (digest counts 17 / 52 / 15 / 23).

## Do they use Z.AI tools?

No. The server code calls only official public sources directly over HTTPS, no
API key, no Z.AI endpoint:

- US federal: `federalregister.gov`, `ecfr.gov` (the only `z.ai` string is a
  `User-Agent` value).
- EU: `publications.europa.eu` (CELLAR SPARQL + resource negotiation),
  `edpb.europa.eu`.
- JP: `laws.e-gov.go.jp/api/2`.
- HK: `resource.data.one.gov.hk` (HKeL dataset), `app.legco.gov.hk` (LegCo
  open data).

The *skills* (e.g. `legal-core-rules/SKILL.md`, `us-federal-legal-research/SKILL.md`)
mention Zwork/hosted tool names (`mcp_legal_*`, `tool_search`, `tool_invoke`,
`fetch_content`, `search_hk_legislation`, …) — those are AutoClaw host tool names,
not endpoints used by these packs. In this repo they are substituted by the
`legal-research` helper or direct `WebFetch`/API calls (see `README.md`).

## Use in this repo

- Vendored as **reference only**; not registered in any `mcp.json`, not
  executed from this directory. They need a writable copy outside the repo if
  you want to run them (`configure.cjs` writes absolute paths under
  `generated/`), Node 24.5+, and a local MCP client entry.
- `legal-eu-official` + `legal-us-federal` + `legal-jp-egov` + `legal-hk-official`
  cover the same sources as the `legal-research` helper's CELLAR/EDPB and
  national lanes; the helper remains the default so research output is
  inspectable Python rather than an external Node server.
- The Hong Kong server needs a writable HKeL cache (`ZWORK_LEGAL_MCP_CACHE_DIR`,
  set by `configure.cjs` under `~/.cache/legal-mcp/legal-hk-official`); the
  bundled Hongkong Post CA cert is used for TLS.
