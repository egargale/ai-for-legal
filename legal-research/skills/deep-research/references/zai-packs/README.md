# Z.AI legal-mcp packs (vendored)

All 37 downloadable AutoClaw skill packs linked from
<https://docs.z.ai/guides/legal-mcp> (fetched 2026-12-17; provenance and sha256
in `SOURCES.tsv`):

- **29 general packs** — jurisdiction-neutral workflows plus the shared entry
  point `legal-core-rules/`, and two local Node MCP servers (`legal-eu-official`
  is the EU one; the US / JP / HK servers are below).
- **EU packs** — `eu-official-legal-research/` (workflow) and
  `legal-eu-official/` (local Node stdio MCP server: CELLAR + EDPB).
- **US federal** — `us-federal-legal-research/` and `legal-us-federal/`
  (local Node MCP: Federal Register + eCFR, 7 tools).
- **Japan** — `jp-egov-legal-research/` and `legal-jp-egov/`
  (local Node MCP: e-Gov Laws, 2 tools).
- **Hong Kong, China** — `hk-official-legal-research/` and
  `legal-hk-official/` (local Node MCP: HKeL + LegCo, 5 tools).

## What is NOT here

- **Italy** has no pack on the Z.AI page (only Normattiva, Gazzetta Ufficiale
  and Parlamento Italiano search URLs). Italian coverage is the
  `italy-research` lane over Normattiva in this plugin.
- The docs page's **Search URL** tables (UK, France, Germany, Austria, Belgium,
  Netherlands, Ireland, Switzerland, Denmark, Norway, Canada, Australia, New
  Zealand, Singapore, India, Indonesia, Philippines, Argentina, Brazil, Chile,
  Mexico, Peru, Bermuda, Cayman Islands, BVI, Mauritius, Russia, international)
  are pointer lists, not downloads — they are recorded in
  `../national-legislation.md`.
- The hosted Z.AI DXE service (tracked changes via `dxe_*` tools) is **not**
  downloadable and is not used; tracked changes here come from
  `legal-toolkit`'s `legal-docx`.

## Licensing / provenance

The packs are published as AutoClaw skill downloads. Six of the general packs
are derivative works of `anthropics/claude-for-legal` v1.0.2 (Apache-2.0; see
each pack's `THIRD_PARTY_NOTICES.md` + `LICENSES/`). The rest carry no explicit
license in the archive; treat them as read-only reference and do not
redistribute outside this reference mirror. The MCP server packages ship only
their own `runtime/mcp-runtime.cjs`, `SHA256SUMS.txt` and `VERIFICATION.md`;
audit them before executing anything under `zai-packs/`.

## Using them

- Read each `SKILL.md` as a playbook. Where it says to call a Zwork/AutoClaw
  tool (`federal_register_search`, `ecfr_get_section`, `egov_search_laws`,
  `search_hk_legislation`, `mcp_legal_*`, `tool_search`, `tool_invoke`,
  `fetch_content`, …), call the same underlying official source with the
  `legal-research` helper, `WebFetch`, or the official API — never a Z.AI-hosted
  tool or API key, and never a vendor MCP.
- `legal-core-rules/SKILL.md` is the shared rules entry point (Chinese); its
  retrieval discipline maps to this plugin's `sources.md` and the
  `deep-research` skill.
- `legal-docx/` — a local Python renderer; its workflow is superseded by
  `legal-toolkit`'s `legal-docx` / `legal-xlsx` / `legal-dashboard`.
- `legal-docx-revisor/` — requires the hosted DXE service; **not portable**.
  Its edit protocol is reference only; tracked changes here use `legal-docx`.
- The Node MCP server packages (`legal-us-federal`, `legal-jp-egov`,
  `legal-hk-official`, `legal-eu-official`) query official public sources
  directly with no API key (Node 24.5+). They are vendored as references and
  are not installed by this plugin.
