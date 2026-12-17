# National legislation routing

For a jurisdiction that is not EU-wide and not Italy, resolve the governing
jurisdiction first (never default to the US; never silently switch
jurisdictions). The hierarchy is the same as the regulatory source catalog:
official national legislation database / gazette → regulator feeds →
official secondary sources.

## Coverage

| Jurisdiction | Pack / lane | Official source | Notes |
|---|---|---|---|
| Italy | `italy-research` lane | Normattiva (`api.normattiva.it`) + Gazzetta Ufficiale + Parlamento | No Z.AI pack; see `sources.md` |
| EU | `eu-research` lane | CELLAR (EUR-Lex) + EDPB | No pack needed here; see `sources.md` |
| United States (federal) | `us-federal-legal-research` skill + `legal-us-federal` MCP (vendored under `zai-packs/`) | Federal Register (federalregister.gov), eCFR (ecfr.gov) | Federal law only; state law is not covered by the pack |
| Japan | `jp-egov-legal-research` skill + `legal-jp-egov` MCP (vendored under `zai-packs/`) | e-Gov Laws (laws.e-gov.go.jp) | Official Japanese text is controlling; translations are persuasive |
| Hong Kong, China | `hk-official-legal-research` skill + `legal-hk-official` MCP (vendored under `zai-packs/`) | HKeL (elegislation.gov.hk), LegCo (legco.gov.hk) | Use HKeL for enacted text, LegCo for legislative history |
| United Kingdom | search URL list | legislation.gov.uk, parliament.uk, supremecourt.uk, judiciary.uk, justice.gov.uk CPR, catribunal.org.uk, cps.gov.uk, HM Land Registry, OFSI | No pack; use the official sites via the national-research web lane |
| France | search URL list | legifrance.gouv.fr, assemblee-nationale.fr, conseil-etat.fr, courdecassation.fr, conseil-constitutionnel.fr, amf-france.org, cnil.fr, bofip.impots.gouv.fr | No pack |
| Germany | search URL list | gesetze-im-internet.de | No pack |
| Austria | search URL list | ris.bka.gv.at, parlament.gv.at, dsb.gv.at | No pack |
| Belgium | search URL list | codex.vlaanderen.be, dekamer.be, nbb.be, fsma.be | No pack |
| Netherlands | search URL list | wetten.overheid.nl, officielebekendmakingen.nl, rechtspraak.nl, hogeraad.nl, autoriteitpersoonsgegevens.nl, afm.nl, belastingdienst.nl | No pack |
| Ireland | search URL list | irishstatutebook.ie, courts.ie, revenue.ie | No pack |
| Switzerland | search URL list | fedlex.admin.ch, bger.ch, seco.admin.ch | No pack |
| Denmark / Norway | search URL list | ft.dk, datatilsynet.dk, finanstilsynet.dk / stortinget.no, domstol.no, finanstilsynet.no, skatteetaten.no, lovdata.no | No pack |
| Canada / Australia / New Zealand | search URL list | laws-lois.justice.gc.ca, bclaws.gov.bc.ca, ontario.ca/laws, cipo / legislation.gov.au, ato.gov.au/law, revenuesa, sro.vic.gov.au, titlesqld / legislation.govt.nz, parliament.nz, courtsofnz, fma.govt.nz, privacy.org.nz | No pack |
| Singapore / India / Indonesia / Philippines | search URL list | sso.agc.gov.sg, judiciary.gov.sg, mas.gov.sg, pdpc.gov.sg, cccs.gov.sg / indiacode.nic.in, sci.gov.in, nclat, cci.gov.in, mca.gov.in, sebi.gov.in / bi.go.id / privacy.gov.ph, bsp.gov.ph, sec.gov.ph, bir.gov.ph | No pack |
| Latin America (Argentina, Brazil, Chile, Mexico, Peru) | search URL list | boletinoficial.gob.ar, infoleg.gob.ar / lexml.gov.br, in.gov.br, cvm, cade / bcn.cl, pjud.cl, tdlc.cl / dof.gob.mx, ordenjuridico.gob.mx / elperuano.pe, tc.gob.pe, sunat.gob.pe | No pack |
| Off-shore (Bermuda, Cayman Islands, BVI, Mauritius) | search URL list | bermudalaws.bm / judicial.ky / eccourts.org / fscmauritius.org, dataprotection.govmu.org, mra.mu | No pack |
| Russia | search URL list | pravo.gov.ru, publication.pravo.gov.ru, kremlin.ru/acts/bank, government.ru/docs, pravo-minjust.ru, ksrf.ru, vsrf.ru/documents | No pack |
| International | search URL list | bis.org, worldbank.org, wipo.int, UN Security Council resolutions | No pack |
| China (other than Hong Kong) | not covered | National Laws and Regulations Database (flk.npc.gov.cn), Supreme People's Court (court.gov.cn), CAC (cac.gov.cn) | No machine API; web-search lead → official text |
| Other | — | **not covered** — report the gap, search the official national legislation database by name, or ask the user to add a source |

## Vendored Z.AI packs (`zai-packs/`)

All 37 downloads from the Z.AI legal-mcp page are vendored under `zai-packs/`
(provenance + sha256 in `zai-packs/SOURCES.tsv`): 29 general packs (entry point
`legal-core-rules/`), the EU pair (`eu-official-legal-research/` +
`legal-eu-official/`), and the three jurisdiction pairs below.

- `zai-packs/us-federal-legal-research/SKILL.md` — research workflow (Federal
  Register, eCFR); `zai-packs/legal-us-federal/` — local Node stdio MCP
  server (7 tools: `federal_register_search`, `federal_register_get_document`,
  `federal_register_find_in_document`, `ecfr_get_structure`,
  `ecfr_get_fragment`, `ecfr_get_section`, `ecfr_get_version`).
- `zai-packs/jp-egov-legal-research/SKILL.md` — e-Gov Laws workflow;
  `zai-packs/legal-jp-egov/` — local Node stdio MCP server (2 tools:
  `egov_search_laws`, `egov_get_law`).
- `zai-packs/hk-official-legal-research/SKILL.md` — HKeL + LegCo workflow;
  `zai-packs/legal-hk-official/` — local Node stdio MCP server (5 tools:
  `search_hk_legislation`, `get_hk_provision`,
  `compare_hk_legislation_versions`, `search_legco_materials`,
  `get_legislative_history`).

Where a pack says to call a Zwork tool, call the same official source via the
`national-research` web lane (`WebFetch` / web search) or the official API —
never a Z.AI-hosted tool or API key. The MCP server packages are Node 24.5+
stdio servers with no API key; they are vendored as references and are not
installed by this plugin.

## How to add a jurisdiction

Open a section here with the official national legislation database, gazette,
legislature page, and regulator feeds; keep the same columns (Jurisdiction,
Official source, URL, Covers, Notes). Mark anything unverified with ⚠️.
Internet-search leads are never the authority — the authority is the official
text fetched from the official source.
