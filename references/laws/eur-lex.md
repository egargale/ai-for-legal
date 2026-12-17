# EUR-Lex / EU Publications Office "Cellar" — reference

How to fetch **EU legislation in machine-readable form** (for example CELEX `32022L2555` for Directive (EU) 2022/2555, `32016R0679` for Regulation (EU) 2016/679, …).
Written 2026-09-29 from the official pages listed under *Obtaining the source* plus **live probes
of the production services**; precedence: **live service > official pages**. Every `curl` below
was executed on that date and the measured result is what is recorded. Unverified claims are
marked *(docs only)*.

## Access routes at a glance

| route | use for | auth | verified live |
|---|---|---|---|
| **Cellar REST content negotiation** — `publications.europa.eu/resource/{ps}/{id}` | full text of one act: XHTML, PDF, RDF, Formex… | none | ✔ |
| **Cellar collection request** — same URL + `application/zip;mtype=…` / `application/list;mtype=…` | Formex XML of an OJ issue, all content streams of a manifestation | none | ✔ |
| **Cellar SPARQL endpoint** — `publications.europa.eu/webapi/rdf/sparql` | metadata graph (titles 24 languages, dates, relations, ELI/CELEX) | none | ✔ |
| **EUR-Lex SOAP webservice** | expert-search queries, XML metadata; **not** document download | registered users | docs only |
| **data.europa.eu hub search API** | discover datasets (e.g. yearly OJ lists with Formex links) | none | ✔ |
| **Data Dump** — `datadump.publications.europa.eu` | bulk: all in-force legal acts, CELEX sector 3, per language | EU Login | docs only |
| **EUR-Lex stable links / ELI web URIs** (`eur-lex.europa.eu/legal-content/...`, `data.europa.eu/eli/...`) | human-facing pages; **HTTP 202 / JS challenge for scripts** | none | ✔ (blocked) |
| RSS/Atom feeds | change notifications | none | docs only |

## Identifiers

| scheme | example | notes |
|---|---|---|
| **CELEX** | `32022L2555` | sector 3 = legislation (`3` + year + type letter `L`/`R`/`D` + number) — confirmed live via `resource_legal_id_sector = 3` |
| **ELI** | `http://data.europa.eu/eli/dir/2022/2555/oj` | persistent; redirects to the EUR-Lex web page (`301` → `https://…`), **not** to the content file |
| **Cellar resource URI** | `http://publications.europa.eu/resource/celex/32022L2555` | `{ps-name}/{ps-id}`; `celex`, `oj`, `cellar`, `uriserv`, `com`, `swd`, `join`, … are production-system names |
| Cellar expression (language) | `…/resource/celex/32022L2555.ITA` | `{work}.{expr}`; `expr` = 3-letter ISO-639-3 code (`ITA`, `ENG`, `FRA`, …) |
| Cellar manifestation | `…/cellar/<uuid>.0013.02/zip`, `…/<uuid>.0013.03/DOC_1` | `{work}.{expr}.{man}` (+ `/{cs}` content stream) |
| OJ | `…/resource/oj/JOL_2022_333_R_0002`, `uriserv/OJ.L_.2022.333.01.0080.01.ITA` | issue/doc position; `L_2022333IT.*` file naming inside Formex zips |

WEMI model (CDM): Work → Expression (per language) → Manifestation (per format) → Item/content
stream. A CELEX work, its ITA expression, its XHTML manifestation and the OJ issue are all linked
(`sameAs` in SPARQL).

## 1. Cellar REST — content negotiation

```
GET http://publications.europa.eu/resource/{ps-name}/{ps-id}
  Accept:            <mime-type>[;type=…|;mtype=…]      # one or a comma-separated list
  Accept-Language:   <ISO-639-3 code>                    # REQUIRED for documents (ita, eng, …)
  Accept-Max-Cs-Size: <bytes>                            # optional cap
```

Server replies **`303 See Other`** with the negotiated content stream URL in `Location`; follow it
(`curl -L`). Failure modes measured:

| status | body | cause |
|---|---|---|
| `400` | `Invalid content type CONTENT_STREAM for WORK […] without language` | no `Accept-Language` |
| `400` | `Illegal accept header: Invalid media type(s) "text/xml"` | unknown MIME token |
| `404` | `… does not hold a content datastream of the requested type` | valid type, not available for this act |
| `406` | `The content stream size (730529 bytes) is bigger than maximum specified in the header (100)` | `Accept-Max-Cs-Size` exceeded |

### Worked examples (all verified)

```bash
# Italian XHTML of Directive (EU) 2022/2555 — 303 → cellar/<uuid>.0013.03/DOC_1, 730 529 bytes
curl -L -H 'Accept: application/xhtml+xml' -H 'Accept-Language: ita' \
     https://publications.europa.eu/resource/celex/32022L2555 -o 32022L2555.ita.xhtml

# Italian PDF — 1 366 612 bytes, PDF 1.7
curl -L -H 'Accept: application/pdf' -H 'Accept-Language: ita' \
     https://publications.europa.eu/resource/celex/32022L2555 -o 32022L2555.ita.pdf

# RDF metadata notice for the act — 303 → cellar/<uuid>.0013/rdf/object/full
curl -L -H 'Accept: application/rdf+xml' -H 'Accept-Language: ita' \
     https://publications.europa.eu/resource/celex/32022L2555

# Formex of the OJ issue that carries the act — 303 → cellar/<uuid>.0013.02/zip, 228 631 bytes
curl -L -H 'Accept: application/zip;mtype=fmx4' -H 'Accept-Language: ita' \
     http://publications.europa.eu/resource/cellar/dfacb707-85bb-11ed-9887-01aa75ed71a1
```

The Formex zip (`L_2022333IT.*`) contained:

```
L_2022333IT.toc.xml            issue table of contents
L_2022333IT.01000101.doc.xml   per-document metadata   (position 01000101)
L_2022333IT.01000101.xml       full Formex of that document
L_2022333IT.01008001.doc.xml   ← Directive 2022/2555 (position 01 0080 01)
L_2022333IT.01008001.xml       335 746 bytes of Formex XML for the directive
```

**Manifestation availability varies per act.** `32022L2555` (the CELEX work) has **no** direct
`application/xml;type=fmx4` stream — that request 404s; its Formex lives in the OJ issue zip above.
Probe, don't assume. `application/xhtml+xml` and `application/pdf` work for the CELEX work.

### MIME types (documented catalog; measured ones marked ✔)

| Accept value | meaning |
|---|---|
| `application/xhtml+xml` ✔, `application/xhtml+xml;type=simplified` | web/ELI-style XHTML |
| `text/html` ✔ | HTML |
| `application/pdf` ✔ (`;type=pdfa1a`, `pdfa1b`, `pdfx`, …) | PDF / PDF-A |
| `application/xml;type=fmx2` / `fmx3` / `fmx4` | **Formex** XML (fmx4 current) |
| `application/zip;mtype={manifestation_type}`, `application/list;mtype={…}` | whole manifestation: zip of content streams / HTML file list |
| `application/rdf+xml` ✔, `text/turtle`, `application/n-triples` | RDF (CDM) |
| `application/xml;type=mets` / `immc` / `etsi`, `text/sgml;type=…` | METS, IMMC, ETSI, SGML dialects |
| `application/epub+zip`, `application/zip`, `text/csv`, `image/*` | other publication formats |

## 2. SPARQL endpoint (Cellar knowledge graph)

`https://publications.europa.eu/webapi/rdf/sparql` — **GET and POST both work**, no auth, standard
Virtuoso endpoint. Send `query=…` (form-encoded) and
`Accept: application/sparql-results+json`.

Verified query — all 24 language versions of one act, by CELEX:

```sparql
PREFIX cdm: <http://publications.europa.eu/ontology/cdm#>
SELECT ?lang ?title WHERE {
  ?work cdm:resource_legal_id_celex "32022L2555"^^<http://www.w3.org/2001/XMLSchema#string> .
  ?expr cdm:expression_belongs_to_work ?work ;
        cdm:expression_uses_language ?lang ;
        cdm:expression_title ?title .
} ORDER BY ?lang
```

```bash
curl -s -X POST https://publications.europa.eu/webapi/rdf/sparql \
  -H 'Accept: application/sparql-results+json' \
  --data-urlencode 'query=PREFIX cdm: <http://publications.europa.eu/ontology/cdm#> SELECT ?lang ?title WHERE { ?work cdm:resource_legal_id_celex "32022L2555"^^<http://www.w3.org/2001/XMLSchema#string> . ?expr cdm:expression_belongs_to_work ?work ; cdm:expression_uses_language ?lang ; cdm:expression_title ?title . } ORDER BY ?lang'
```

Useful `cdm:` predicates on a work (observed on `32022L2555`): `resource_legal_id_celex`,
`resource_legal_eli`, `resource_legal_id_sector`, `resource_legal_type`,
`resource_legal_year`, `resource_legal_date_signature`, `resource_legal_date_entry-into-force`,
`resource_legal_date_end-of-validity`, `resource_legal_in-force`,
`resource_legal_published_in_official-journal`, `resource_legal_amends_resource_legal`,
`resource_legal_repeals_resource_legal`, `directive_date_transposition`, `date_creation_legacy`,
`work_cites_work`, `sameAs` (language expressions and `uriserv`/`oj` equivalents). Ontology namespace:
`http://publications.europa.eu/ontology/cdm#`; controlled values come from authority tables
(`http://publications.europa.eu/resource/authority/...`), topics from **EuroVoc**.

## 3. EUR-Lex SOAP webservice *(docs only — registration required)*

- Registration (EU Login): `https://eur-lex.europa.eu/protected/web-service-registration.html`;
  WSDL link is sent on approval. The public stub lives at `https://eur-lex.europa.eu/ws/doQuery`
  and the docs' WSDL example was `http://eur-lex.europa.eu/eurlex-frontoffice/ws?wsdl`.
- Expert-search-style queries, XML result lists; **cannot download document files** — use Cellar
  for content. Daily call limits are per-user (changeable on the webservices page).
- Since **1 January 2026** a single search returns at most **10 000** results; use Data Dump or
  Cellar SPARQL for larger volumes.

## 4. Bulk and discovery

- **Data Dump** — all in-force legal acts (CELEX sector 3) per language, EU Login required:
  `https://datadump.publications.europa.eu/create-download-request`.
- **data.europa.eu** — yearly Official Journal (L and C series) lists, CSV with a Formex link per
  issue; hub search API, verified:
  `curl 'https://data.europa.eu/api/hub/search/search?q=nis2&limit=2'` → JSON (DCAT catalog).
- **RSS/Atom** — notifications for new/changed publications; can be very high volume.

## 5. Formats and structure

- **Formex** (`application/xml;type=fmx4`, files `L_YYYYNNNlang.PPPPDDDD.xml`) is the
  machine-readable XML for OJ legislation. The catalog also lists IMMC
  (`application/xml;type=immc`) and METS (`application/xml;type=mets`) *(docs only)*. XHTML is
  ELI-annotated HTML (visible in its header: `generated_on … ELI version:0.2`), PDFs are
  presentation copies.
- Cellar/AKoma-Ntoso: **not used here** — that is the *national-Italian* Normattiva standard (see
  `docs/reference/normattiva.md`); EU Formex is a different schema.
- CDM/ELI licensing metadata is carried in the RDF notice; CELEX works link `sameAs` to their
  `celex`, `oj`, `uriserv` and per-language expressions.

## 6. Reuse terms (EUR-Lex legal notice)

- Commission reuse policy per **Decision 2011/833/EU**: EUR-Lex legal documents may be reused for
  commercial or non-commercial purposes unless stated otherwise (some documents carry special
  conditions).
- Editorial content, summaries and **consolidated texts**: **CC BY 4.0** (attribution, indicate
  changes).
- **EUR-Lex metadata: CC0 1.0** (public domain).
- Source acknowledgement: "© European Union, <year>, <source>" is the conventional form.

## 7. Measured caveats

| observation | consequence |
|---|---|
| `eur-lex.europa.eu/legal-content/IT/TXT/HTML/?uri=CELEX:32022L2555` → `202`, empty body for curl | stable links are browser pages; a script gets a JS/cookie challenge. The corpus's `source_url` values of this form are provenance, not fetch endpoints — fetch with Cellar instead |
| `data.europa.eu/eli/dir/2022/2555/oj` → `301` → `https://eur-lex.europa.eu/eli/...` → `202` | ELI URIs resolve to the web page, not to files |
| no `Accept-Language` → `400` | always send the ISO-639-3 language |
| `Accept: application/xml` (no `;type=`) → `404` for this act | Formex needs the explicit `;type=fmx4` (or `;mtype=` on a collection) |
| OJ issue zip is per-language and per-issue | to isolate one act's XML, pick the `<position>` file; the `.doc.xml` files carry per-document metadata |

## 8. For this repo

- Machine fetch of an EU act = content negotiation on
  `https://publications.europa.eu/resource/celex/{CELEX}` (`application/xhtml+xml` or
  `application/pdf`, `Accept-Language: ita`); structured XML = Formex via the OJ issue zip
  (`application/zip;mtype=fmx4`) once the OJ work URI is known (SPARQL:
  `resource_legal_published_in_official-journal`); metadata = SPARQL/CDM.
- The live contract smoke test and the fetch commands in `legal-research/bin/legal-research`
  (`cellar-search`, `cellar-get`, `cellar-celex`) exercise routes 1–5 above.

## Obtaining the source

- Cellar home and data model: `https://op.europa.eu/en/web/cellar/home`,
  `…/web/cellar/cellar-data`, `…/cellar-data/publications`,
  `…/cellar-data/metadata/metadata-notices`
- EUR-Lex reuse overview: `https://eur-lex.europa.eu/content/help/data-reuse/reuse-contents-eurlex-details.html`
  (webservice: `…/data-reuse/webservice.html`; stable-link guidelines: `…/data-reuse/linking.html`)
- Machine-readable retrieval note: `https://eur-lex.europa.eu/content/tools/Retrieval_machine-readable_formats.pdf`
- Formex: `https://op.europa.eu/en/web/eu-vocabularies/formex/`
- CDM ontology: `https://publications.europa.eu/en/web/eu-vocabularies/model/-/resource/dataset/cdm`
- Webservice manuals: `…/content/tools/webservices/SearchWebserviceUserManual.pdf`,
  `…/DataExtractionUsingWebServices.pdf`, `…/WebServicesqueryMetadata.pdf`,
  webservice 10 000-result limit: `…/content/tools/webservice-limit.pdf`
- Legal notice (reuse/copyright): `https://eur-lex.europa.eu/content/legal-notice/legal-notice.html`
