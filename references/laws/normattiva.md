# Normattiva Open Data — API reference

Cleaned reference for the **Normattiva Open Data** REST APIs, rewritten from the official PDF
*"Normattiva — Specifiche API Open Data"* (IPZS, document `MDL-ITSMS-00-GEN REV00`, revision 10,
10/03/2026). The source is an Italian PDF export; this file keeps every wire name (paths, fields,
enum values, error strings) verbatim and translates the prose to English. Sections in this file are
`3.x`/`3.x.y`; parenthesised `§1.x` numbers refer to the PDF sections, for cross-checking.
**Precedence**: live service (measured with the `legal-research` helper) > vendored descriptor > PDF.
What has been measured live is marked as such; everything else is what the spec says.

The machine-readable descriptor is vendored here as **`openapi-bff-opendata-v0.json`**
(OpenAPI 3.0.1, `info.version: v0`, 15 paths, 33 schemas; extracted from the dati.normattiva.it
API-docs page — see *Obtaining the source*). It is **authoritative over the PDF** where the two
differ; every such difference is flagged inline.

## Authority and precedence

**Normattiva is the official reference for Italian laws** — its data comes from the Italian
state publisher (Istituto Poligrafico e Zecca dello Stato / Poligrafico di Stato). Use
Normattiva as the **first-level ground truth** whenever a legal fact about an Italian act
is in question: act type (*tipo*), numbering, dates (emanation / GU publication / entry
into force), and current validity. In particular it is the reference for **correcting
typographical errors in legal references inside corpus markdown** (wrong act types, dates,
or numbers in retrieved act copies and in citation strings) — a retrieved copy is a reproduction,
Normattiva is the publisher's record.

Scope limits (operator-confirmed 2026-10-03):

- **Ministerial deeds (*decreti ministeriali*, DM) are NOT covered** — out of scope.
- EU acts (REG / DIR / RACC) are not on Normattiva — see `eur-lex.md`.
- Authority acts (DET-ACN-*) are outside both.

The act-type vocabulary (`denominazioneAtto`) is served by `/tipologiche/denominazione-atto`.

## Endpoints at a glance

| §      | Method | Path suffix (append to a base URL below)                                   | Purpose |
|--------|--------|----------------------------------------------------------------------------|---------|
| 1.2.1  | GET    | `/bff-opendata/v1/api/v1/tipologiche/estensioni`                           | Export formats (`formato` values) |
| 1.2.2  | GET    | `/bff-opendata/v1/api/v1/collections/collection-predefinite`               | Pre-built collection names |
| 1.2.3  | GET    | `/bff-opendata/v1/api/v1/ricerca/predefinita`                              | Predefined searches |
| 1.2.4  | GET    | `/bff-opendata/v1/api/v1/tipologiche/classe-provvedimento`                 | Act classes (`classeProvvedimento` values) |
| 1.2.5  | GET    | `/bff-opendata/v1/api/v1/tipologiche/denominazione-atto`                   | Act types (`denominazioneAtto` values) |
| 1.3.1  | POST   | `/bff-opendata/v1/api/v1/ricerca/semplice`                                 | Simple search (sync, metadata only) |
| 1.3.2  | POST   | `/bff-opendata/v1/api/v1/ricerca/avanzata`                                 | Advanced search (sync, metadata only) |
| 1.3.3  | POST   | `/bff-opendata/v1/api/v1/atto/dettaglio-atto-urn`                          | Act detail by URN (article text) |
| 1.3.5  | POST   | `/bff-opendata/v1/api/v1/ricerca-asincrona/nuova-ricerca`                  | Start async export (zip) |
| 1.3.6  | PUT    | `/bff-opendata/v1/api/v1/ricerca-asincrona/conferma-ricerca`               | Confirm export request (body = `token`) |
| 1.3.7  | GET    | `/bff-opendata/v1/api/v1/ricerca-asincrona/check-status/<ID_COLLEZIONE>`   | Poll export status; `303` returns zip URL |
| 1.3.7  | GET    | `/bff-opendata/v1/api/v1/collections/download/collection-asincrona/<token>` | Zip of an async export (from `x-ipzs-location`) |
| 1.3.8  | POST   | `/bff-mobile/v1/api/v1/atto/dettaglio-atto` (see caveat)                   | Act detail by identifiers (article text) |
| 1.3.9  | GET    | `/bff-opendata/v1/api/v1/collections/download/collection-preconfezionata`  | Download a pre-built collection (zip) |
| 1.3.10 | POST   | `/bff-opendata/v1/api/v1/ricerca/aggiornati`                               | Acts modified in a date interval |

## Base URLs

| environment | base URL |
|---|---|
| production (*esercizio*) | `https://api.normattiva.it/t/normattiva.api` |
| test (*PRE* / collaudo)  | `https://pre.api.normattiva.it/t/normattiva.api` |

Full URL = base + suffix, e.g.
`https://pre.api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/tipologiche/estensioni`.

- JSON in/out: send `Content-Type: application/json`, ask for `Accept: application/json`.
- **Auth**: none documented for the open-data endpoints — they are public. The PRE environment may
  sit behind **mutual TLS** (PDF appendix: Postman needs a `.pfx` client certificate for host
  `pre.api.normattiva.it` with SSL verification disabled). The PDF's examples occasionally carry
  `Authorization: Bearer undefined` — a placeholder artefact, not a credential.
- The PDF's OpenAPI descriptor is vendored here as `openapi-bff-opendata-v0.json` (see the top of
  this file); the Postman collection `NORMATTIVA OPENDATA.postman_collection.json` referenced by
  the appendix is still not in this repo.

## Source inconsistencies (do not propagate)

| where | spec says | note |
|---|---|---|
| BFF prefix | §1.3.8's prose/error samples say `/bff-mobile/…`; §1.3.3's `400` example even shows `path: "/bff-mobile/v1/api/v1/atto/dettaglio-atto-urn"` | the descriptor — and the PDF's own curl examples — put both detail endpoints under `/bff-opendata`; `bff-mobile` appears nowhere in it. Use `/bff-opendata` |
| error `path` fields | `/bff-opendata/api/v1/…` (missing the `/v1` segment present in every real suffix) | example artefact |
| §1.3.8 dates | text says `YYYY-DD-MM`; examples are `YYYY-MM-DD` (`1988-09-12`, `2025-02-27`) | treat `YYYY-MM-DD` as correct |
| §1.3.5 `dataVigenza` | PDF lists it as a top-level input of nuova-ricerca | descriptor: no top-level `dataVigenza`; it has top-level `richiestaExport` (`O`/`V`/`M`) and `dataVigenza` inside `parametriRicerca` |
| §1.3.5 formats | text lists "AKN, HTML, JSON, URI, XML" | live `/tipologiche/estensioni` returns 8 formats — AKN, EPUB, HTML, JSON, PDF, RTF, URI, XML — so the text was right and the PDF's response sample incomplete. Trust the endpoint |
| §1.3.5 accepted response | one example: `202` + token as plain-text body; another: `200` + empty body | treat any 2xx as accepted; read the token from the body when present |
| search response pagination | every example returns `numeroElementiPerPagina: 0` although requests send 10 | use `numeroAttiTrovati` / `numeroPagine` for counts, don't trust the echo |

---

## 3.1 Lookup endpoints (§1.2)

All are `GET`, take no input, and return JSON. Generic HTTP errors are in §3.7.

### `/tipologiche/estensioni` (§1.2.1)

Export formats; the `label` is the value to pass as `formato`. **Live values** (verified
2026-09-29 with the `legal-research` helper) — the PDF's sample omits the last four:

| label | value |
|---|---|
| `AKN` | Esporta AKN |
| `XML` | Esporta XML |
| `PDF` | Esporta PDF |
| `EPUB` | Esporta EPUB |
| `RTF` | Esporta RTF |
| `URI` | Esporta ELI |
| `JSON` | Esporta JSON |
| `HTML` | Esporta HTML |

### `/tipologiche/classe-provvedimento` (§1.2.4)

```json
[
  { "label": "1", "value": "atto normativo – senza aggiornamenti" },
  { "label": "2", "value": "atto normativo – aggiornato" },
  { "label": "3", "value": "atto normativo – abrogato" }
]
```

### `/tipologiche/denominazione-atto` (§1.2.5)

`label` → `denominazioneAtto` / `codice_tipo_provvedimento`; sample (not a closed set):

| code | act type |
|---|---|
| COS | COSTITUZIONE |
| DCT | DECRETO |
| PCG | DECRETO DEL CAPO DEL GOVERNO |
| 3NA | DECRETO DEL CAPO DEL GOVERNO, PRIMO MINISTRO SEGRETARIO DI STATO |
| PCS | DECRETO DEL CAPO PROVVISORIO DELLO STATO |
| DDD | DECRETO DEL DUCE |
| FAC | DECRETO DEL DUCE DEL FASCISMO, CAPO DEL GOVERNO |
| PCM_DPC | DECRETO DEL PRESIDENTE DEL CONSIGLIO DEI MINISTRI |
| PPR | DECRETO DEL PRESIDENTE DELLA REPUBBLICA |
| PDL | DECRETO-LEGGE |
| DLL | DECRETO-LEGGE LUOGOTENENZIALE |
| PLL | DECRETO LEGISLATIVO |
| DCS | DECRETO LEGISLATIVO DEL CAPO PROVVISORIO DELLO STATO |
| PLG | DECRETO LEGISLATIVO LUOGOTENENZIALE |
| PZP | DECRETO LEGISLATIVO PRESIDENZIALE |
| PLU | DECRETO LUOGOTENENZIALE |
| PDM | DECRETO MINISTERIALE |
| DPP | DECRETO PRESIDENZIALE |
| SNI | DECRETO REALE |
| DEL | DELIBERAZIONE |
| GRC | DETERMINAZIONE DEL COMMISSARIO PER LE FINANZE |
| DPB | DETERMINAZIONE DEL COMMISSARIO PER LA PRODUZIONE BELLICA |
| 8ZL | DETERMINAZIONE INTERCOMMISSARIALE |
| PLE | LEGGE |
| PLC | LEGGE COSTITUZIONALE |
| POR | ORDINANZA |
| PRD | REGIO DECRETO |
| PRL | REGIO DECRETO-LEGGE |
| RDL | REGIO DECRETO LEGISLATIVO |
| D10 | REGOLAMENTO |

### `/collections/collection-predefinite` (§1.2.2)

Existing pre-built collections; the descriptor's `CollezionePredefinitaDTO` carries `nomeCollezione`,
`numeroAtti`, `formatoCollezione`, `descrizioneFormatoCollezione`, `dataCreazione` (the PDF example
shows only the first two). Sample (call the endpoint for the full list):

```json
[
  { "nomeCollezione": "ATTI in MULTIVIGENZA ultimi 5 anni", "numeroAtti": 483 },
  { "nomeCollezione": "Atti vigenti ad oggi", "numeroAtti": 1284 }
]
```

### `/ricerca/predefinita` (§1.2.3)

Predefined searches mirroring the portal's form; full example:

```json
{
  "ricerchePredefinite": [
    {
      "nome": "Atti Repubblica",
      "dettagli": [
        { "nomeCampo": "EmanazioneFrom", "valoreCampo": "1946-06-20" },
        { "nomeCampo": "EmanazioneTo", "valoreCampo": "2024-12-19" }
      ],
      "dataCreazione": "2024-12-17T20:23:02"
    },
    {
      "nome": "Atti Regno d'Italia aggiornati vigenti",
      "dettagli": [
        { "nomeCampo": "EmanazioneFrom", "valoreCampo": "1861-01-01" },
        { "nomeCampo": "EmanazioneTo", "valoreCampo": "1946-06-10" },
        { "nomeCampo": "classeProvvedimento", "valoreCampo": "2" }
      ],
      "dataCreazione": "2024-12-17T20:23:02"
    }
  ]
}
```

`nomeCampo` values seen: `EmanazioneFrom`, `EmanazioneTo`, `PubblicazioneFrom`, `PubblicazioneTo`,
`classeProvvedimento`.

---

## 3.2 Search, synchronous (§1.3.1, §1.3.2, §1.3.4)

Both endpoints return **metadata only** (no act text) — use §3.3 or the async export for content.
`ricerca/semplice` and `ricerca/avanzata` share the same request/response shape; the advanced one
adds the criteria below. §1.3.4 is the same two endpoints with `filtriMap` added.

### Request body

| field | simple | advanced | meaning |
|---|---|---|---|
| `testoRicerca` | ✔ | ✔ | free-text search in body text |
| `titoloRicerca` | | ✔ | free-text search in the title |
| `denominazioneAtto` | | ✔ | act type, e.g. `DECRETO` (see §3.1) |
| `classeProvvedimento` | | ✔ | class id from `/tipologiche/classe-provvedimento` |
| `dataInizioEmanazione` / `dataFineEmanazione` | | ✔ | enactment date range, `YYYY-MM-DD` |
| `dataInizioPubProvvedimento` / `dataFinePubProvvedimento` | | ✔ | publication date range, `YYYY-MM-DD` |
| `vigenza` | | ✔ | in-force date of interest, `YYYY-MM-DD` |
| `annoProvvedimento`, `giornoProvvedimento`, `meseProvvedimento`, `numeroProvvedimento` | | ✔ | exact act identification |
| `orderType` | ✔ | ✔ | result order: `recente` (newest first) or `vecchio` |
| `paginazione.paginaCorrente` | ✔ | ✔ | page number |
| `paginazione.numeroElementiPerPagina` | ✔ | ✔ | page size |
| `limitaAnniVigenza` | ✔ | ✔ | boolean (descriptor only; absent from the PDF's prose) |
| `filtriMap` | — | — | facet filters (PDF §1.3.4 adds them to either search), see below |

`filtriMap` (the only two documented facets — descriptor types the values as **strings**, the PDF
examples send bare numbers):

| key | value |
|---|---|
| `codice_tipo_provvedimento` | denomination code, e.g. `DCT`, `PLE` (from §3.1) |
| `anno_provvedimento` | year, e.g. `2022` |

### Example

```bash
curl -X POST 'https://pre.api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/ricerca/avanzata' \
  -H 'Content-Type: application/json' \
  --data-raw '{
    "denominazioneAtto": "DECRETO", "orderType": "recente",
    "titoloRicerca": "legge", "testoRicerca": "ministro",
    "dataInizioEmanazione": "2023-01-01", "dataFineEmanazione": "2023-12-31",
    "dataInizioPubProvvedimento": "2023-01-01", "dataFinePubProvvedimento": "2023-12-31",
    "vigenza": "2025-01-09", "classeProvvedimento": "2",
    "paginazione": { "paginaCorrente": 1, "numeroElementiPerPagina": 10 },
    "filtriMap": { "codice_tipo_provvedimento": "DCT", "anno_provvedimento": 2023 }
  }'
```

Simple-search body, for reference:
`{"testoRicerca":"provvedimento","orderType":"recente","paginazione":{"paginaCorrente":1,"numeroElementiPerPagina":10}}`

### Response

```json
{
  "listaAtti": [
    {
      "numeroAtto": "209", "numeroAttoAlfanumerico": "209",
      "dataGU": "2024-12-31", "numeroGU": "305", "codiceRedazionale": "24G00231",
      "titoloAtto": "[Disposizioni integrative e correttive … (24G00231) ]",
      "giornoProvvedimento": "31", "meseProvvedimento": "12",
      "meseProvvedimentoIta": "dicembre", "meseProvvedimentoEng": "December",
      "annoProvvedimento": "2024", "numeroProvvedimento": "209",
      "denominazioneAtto": "DECRETO LEGISLATIVO",
      "numeroSupplemento": "45", "tipoSupplemento": "SO",
      "suffissoArticoloSelezionato": 1, "subArt1ArticoloSelezionato": 0,
      "hlTitoli": null, "hlArticoli": null,
      "annoDataGU": "2024", "dataGUStr": "31-12-2024",
      "tipoSupplementoIt": " - Suppl. Ordinario n. 45",
      "tipoSupplementoEn": " - Ordinary Suppl. n. 45",
      "dataEmanazione": "2024-12-31T00:00:00Z",
      "descrizioneAtto": "DECRETO LEGISLATIVO 31 dicembre 2024, n. 209"
    }
  ],
  "facetMap": {
    "anno_provvedimento":        [ { "codice": "2021", "valore": 174, "descrizione": "2021" } ],
    "codice_tipo_provvedimento": [ { "codice": "PLE", "valore": 349, "descrizione": "LEGGE" } ],
    "descrizione_emettitore":    [ { "codice": "MINISTERO DELLA GIUSTIZIA", "valore": 2,
                                     "descrizione": "MINISTERO DELLA GIUSTIZIA" } ]
  },
  "numeroPagine": 94, "numeroAttiTrovati": 931,
  "paginaCorrente": 1, "numeroElementiPerPagina": 0
}
```

Field notes:

| field | note |
|---|---|
| `dataGU` | publication date, `YYYY-MM-DD`; `dataGUStr` is the same as `dd-mm-yyyy` |
| `codiceRedazionale` | e.g. `24G00231`; together with `dataGU` it keys §3.3 (`dettaglio-atto`) |
| `denominazioneAtto` | the `value` from §3.1, e.g. `DECRETO LEGISLATIVO` |
| `tipoSupplemento` | `SO` (supplemento ordinario) / `NO` none; `numeroSupplemento` is `0` when none; readable form in `tipoSupplementoIt` / `tipoSupplementoEn` |
| `dataEmanazione` | ISO-8601 UTC |
| `descrizioneAtto` | `"<TYPE> <date>, n. <number>"` |
| `hlTitoli` | array of strings (descriptor); `null` in all PDF examples |
| `hlArticoli` | array of `HlArticoloDto`: `{key, numArticolo, artProgressivo, descNumArticolo, versione, allegato, gruppo, fragments[], header}` (descriptor); `null` in all PDF examples |
| `suffissoArticoloSelezionato` / `subArt1ArticoloSelezionato` | `1` / `0` in all examples; meaning undocumented |
| `facetMap` | facet counts for the result set; keys include `anno_provvedimento`, `codice_tipo_provvedimento`, `descrizione_emettitore`; items are `{codice, valore (int64), descrizione}` |
| `message`, `numeroFileRicerca` | two envelope fields in the descriptor's `RicercaResponseFrontEnd` that the PDF examples never show (both absent/`null` there) |

### Errors

`200` OK; `400` malformed/`Bad Request`; `404`; `500` — see §3.7.

---

## 3.3 Act detail — article text (§1.3.3, §1.3.8)

Returns the text of one article (first article if none specified) as HTML in `articoloHtml`.
Response is always the same envelope — `data.atto` for a unique match, `data.lista` when the
request matches several acts:

```json
{
  "code": null,
  "message": null,
  "data": { "atto": { "…": "…" }, "lista": null, "message": "ricerca effettuata con successo" },
  "success": true
}
```

### 3.3.1 By URN — `POST /bff-opendata/v1/api/v1/atto/dettaglio-atto-urn`

Request: `{ "urn": "urn:nir:stato:legge:2001-12-28;448~art2" }`. URN grammar:

```
urn:nir:<autorità>:<denominazioneAtto>:<estremi>[<art>][<versione>]

<estremi> ::= yyyy-mm-dd;numdocumento | yyyy;numdocumento   (e.g. 2008-11-10;180 or 2008;180)
<art>     ::= ~art<numero> | :<allegato>~art<numero>         (e.g. ~art2 or :1~art2, optional)
<versione>::= @originale | !vig=yyyy-mm-dd                   (optional)
```

- `autorità`: issuing authority, e.g. `stato`
- `denominazioneAtto`: act type, e.g. `decreto.legge`
- examples: `urn:nir:stato:legge:2001-12-28;448~art2`,
  `urn:nir:stato:decreto.legge:2008-11-10;180~art2`

Success response (single match, `articoloHtml` truncated):

```json
{
  "code": null, "message": null,
  "data": {
    "atto": {
      "titolo": "DECRETO-LEGGE 10 novembre 2008, n. 180",
      "sottoTitolo": "Disposizioni urgenti per il diritto allo studio …",
      "articoloHtml": "<div class=\"bodyTesto\">…</div>",
      "tipoProvvedimentoDescrizione": "DECRETO-LEGGE", "tipoProvvedimentoCodice": "PDL",
      "annoProvvedimento": 2008, "meseProvvedimento": 11, "giornoProvvedimento": 10,
      "numeroProvvedimento": 180, "tipoSupplementoCode": "NO", "numeroSupplemento": 0,
      "annoGU": 2008, "meseGU": 11, "giornoGU": 10, "numeroGU": 263,
      "dataPubblicazioneInGazzetta": null,
      "articoloDataInizioVigenza": "20130821", "articoloDataFineVigenza": "99999999",
      "testoInVigore": null
    },
    "lista": null,
    "message": "ricerca effettuata con successo"
  },
  "success": true
}
```

Multiple matches: `data.atto` is `null` and `data.lista` has one object per candidate (same item
shape). `articoloDataInizioVigenza` / `articoloDataFineVigenza` are `yyyymmdd` strings;
`99999999` means still in force. `testoInVigore` was `null` in every PDF example.

Errors: `200`; `400` malformed; `404`; `500` (§3.7).

### 3.3.2 By identifiers — `POST /atto/dettaglio-atto` (§1.3.8)

Path prefix: the descriptor puts this endpoint under `/bff-opendata/v1/api/v1/atto/dettaglio-atto`
(matching the PDF's curl example); the PDF's prose and error sample say `bff-mobile` — see the
inconsistency table.

Request body:

| field | required | note |
|---|---|---|
| `dataGU` | ✔ | GU publication date; text says `YYYY-DD-MM`, examples use `YYYY-MM-DD` |
| `codiceRedazionale` | ✔ | e.g. `088G0458` |
| `idArticolo` | | article number |
| `sottoArticolo`, `sottoArticolo1` | | sub-article (if any) |
| `dataVigenza` | | in-force date, examples `YYYY-MM-DD` |
| `idGruppo` | | article group id (if any) |
| `progressivo` | | article sequence number |
| `versione` | | version (`0` = original) |
| `flagTipoArticolo` | | descriptor only |
| `tipoDettaglio` | | descriptor only |

```bash
curl -X POST 'https://pre.api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/atto/dettaglio-atto' \
  -H 'Content-Type: application/json' \
  --data '{
    "dataGU": "1988-09-12", "codiceRedazionale": "088G0458",
    "idArticolo": 13, "sottoArticolo": 2, "sottoArticolo1": 0,
    "dataVigenza": "2025-02-27", "idGruppo": 6, "progressivo": 0, "versione": 0
  }'
```

Response: `{ "data": { "atto": { …same atto shape as §3.3.1… }, "message": null }, "success": true }`.

Errors: `200`; `400`; `404` (wrong URL); `404` + `{ "message": "Atto non trovato", "code": null }`
when the search finds nothing; `500` (§3.7, including the **intermittent generic failure** — retry it).

---

## 3.4 Asynchronous export (§1.3.5–1.3.7)

Exports a search result as a `.zip` of acts in the requested format. Flow:

```
POST nuova-ricerca   →  2xx + token (plain-text body) = ID_COLLEZIONE     §1.3.5
PUT  conferma-ricerca   {token}                                           §1.3.6
GET  check-status/<token>   poll until 303                                §1.3.7
        200  → keep polling
        303  → header x-ipzs-location = download URL
GET  x-ipzs-location  →  zip bytes                                        §1.3.7
```

Every export must be confirmed with its token — the token is also emailed to the user.

### 3.4.0 Live-behavior addendum (2026-10-05) — read first

Verified live + cross-checked against the two working open-source clients
(`ondata/normattiva_2_md`, `IreneBurresi/normattiva-sdk`); full evidence in
`normattiva-api-research-2026-10-05.md` alongside this file:

- **Production host is `https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1`.**
  The portal host `www.normattiva.it/bff-opendata/...` 409-blocks GETs at the
  IPZS protection layer (`{"esito":{"resultCode":"ERR_409",…}}`) and can start
  blocking POSTs too once the client is flagged. Send `Accept`,
  `Accept-Language: it-IT,it;q=0.9,en;q=0.8`, a real `User-Agent`, and (on www)
  `Referer: https://www.normattiva.it/` on every call.
- **409 is never an application state** — do not retry-shape it; fix host/headers.
- **303 + `x-ipzs-location` is the current completion signal** (PDF §1.3.7 wins
  over the OpenAPI v0 file, which omits 303); the body also carries `stato: 3`.
- **`denominazioneAtto` in the async-export filter must use the SPACED form**
  (`"DECRETO LEGISLATIVO"`). The dotted forms (`DECRETO.LEGISLATIVO`) accepted
  by `ricerca/avanzata` match ZERO acts in the export filter → `stato 3` with
  an **empty zip** (22-byte EOCD-only archive). Empty/completed-but-empty zips
  also occur transiently — restart the whole cycle with a fresh token.
- **`formato: "AKN"`** yields the Akoma Ntoso 3.0 export (~688 KB for
  DLGS-138-2024). Caveat: its text layer **degrades accents** (à → a') and
  flattens some structure — it is the metadata/structure surface (capi,
  annessi, intestazione, GU data), NOT a byte-faithful text surface.
  Byte-faithful per-comma text (proper accents) comes from
  `dettaglio-atto-urn` per-article HTML (§3.3.1), whose 500-code-1000
  "riprovare più tardi" outages are real: retry ~3 min alternating hosts.
- `/atto/dettaglio-atto-urn` accepts URNs with full date (`…:2024-09-04;138~art1`).

### 3.4.1 `POST /ricerca-asincrona/nuova-ricerca` (§1.3.5)

| field | note |
|---|---|
| `formato` | **required**; export format from §3.1, e.g. `JSON` |
| `tipoRicerca` | **required**; `S` (simple) or `A` (advanced) — descriptor pattern `S\|A` |
| `parametriRicerca` | **required**; descriptor type `RicercaAvanzataFilterDto`, see below |
| `richiestaExport` | descriptor only: `O` (originario) / `V` (vigente) / `M` (multivigente) |
| `modalita` | optional: `C` (classic) or `R` (responsive) |
| `email` | optional; descriptor validates pattern `^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$` |

`parametriRicerca` (`RicercaAvanzataFilterDto`) carries the §3.2 criteria plus fields the PDF never
describes: `numeroArticolo`, `titoloNot`, `testoNot`, `dataInizioPubblicazione` / `dataFinePubblicazione`,
`dataVigenza` (all optional). Full field list from the descriptor: `denominazioneAtto`,
`numeroProvvedimento`, `annoProvvedimento`, `meseProvvedimento`, `giornoProvvedimento`, `numeroArticolo`,
`filtriMap`, `titoloContainsType`, `titoloRicerca`, `titoloNot`, `testoContainsType`, `testoRicerca`,
`testoNot`, `dataInizioPubblicazione`, `dataFinePubblicazione`, `dataVigenza`, `dataInizioEmanazione`,
`dataFineEmanazione`, `classeProvvedimento`, `orderType`, `limitaAnniVigenza`.

`titoloContainsType` / `testoContainsType` enum: `ALL_WORDS` | `SOME_WORDS` | `ENTIRE_STRING` |
`NEITHER_WORDS`.

Note: the PDF documents `dataVigenza` as a top-level input and never mentions `richiestaExport`;
the descriptor has the opposite arrangement. Send both (`dataVigenza` inside `parametriRicerca`,
`richiestaExport` top-level) unless the live service says otherwise.

```bash
curl -X POST 'https://pre.api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/ricerca-asincrona/nuova-ricerca' \
  -H 'Content-Type: application/json' \
  --data-raw '{
    "formato": "JSON", "tipoRicerca": "A", "modalita": "C",
    "email": "username@fakedomain.com", "dataVigenza": "1990-04-27",
    "parametriRicerca": {
      "filtriMap": { "codice_tipo_provvedimento": "PLE" },
      "numeroProvvedimento": 400, "annoProvvedimento": 1988,
      "titoloContainsType": "ALL_WORDS", "testoContainsType": "ALL_WORDS",
      "limitaAnniVigenza": false, "denominazioneAtto": "LEGGE"
    }
  }'
```

Responses: `202` with the token as plain-text body (or `200` with an empty body — see the
inconsistency table); `529` (site overloaded, descriptor only); `400` malformed; `400` + `{"message":" Sono stati rilevati i seguenti
errori: formato di esportazione non consentito; ","code":"1003"}`; `404`; `500` (§3.7).

### 3.4.2 `PUT /ricerca-asincrona/conferma-ricerca` (§1.3.6)

Request: `{"token":"f1a2e1f8-95bf-434b-9575-af6bba94212d"}`.
Response: `{"stato":N,"descrizioneStato":"…","descrizioneErrore":null}`.

| `stato` | `descrizioneStato` | typically with |
|---|---|---|
| 0 | Ricerca da confermare | descriptor only |
| 1 | Ricerca confermata in attesa di elaborazione | `200` |
| 2 | Ricerca confermata e in elaborazione | `200` |
| 3 | Ricerca elaborata con successo | `200` |
| 4 | Errore durante elaborazione ricerca. | descriptor only; only state with `descrizioneErrore` set |
| 5 | Carico eccessivo. Impossibile prendere in carico la richiesta. URL di collezione predefinita equivalente fornita in uscita. | `503` |
| 6 | Nuova ricerca asincrona confermata con successo. Possibile prolungamento tempi di fornitura URL di download della collezione. | `202` |

The descriptor's `StatusRicercaAsincronaDTO` also returns progress fields (not shown in the PDF):
`totAtti`, `attiElaborati`, `percentuale`.

Errors: `404` + `{"message":"Nessuna ricerca con token [<token>] trovata","code":"1204"}` when the
URL is right but the token is unknown; `404` envelope for a wrong URL; `500` (§3.7).

### 3.4.3 `GET /ricerca-asincrona/check-status/<ID_COLLEZIONE>` (§1.3.7)

- `200` → `{"stato":3,"descrizioneStato":"Ricerca elaborata con successo","descrizioneErrore":null}`;
  keep polling while the response is `200`. The spec's own `200` example carries `stato: 3`
  ("elaborata con successo"), so **`303` is the completion signal, not `stato`**.
- `303` → completion; the zip download URL is in the **`x-ipzs-location`** response header, e.g.
  `https://pre.api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/collections/download/collection-asincrona/f1a2e1f8-95bf-434b-9575-af6bba94212d`.
  `GET` that URL to download the zip. The PDF documents this header; the descriptor documents the
  `303` response but not its headers — treat the header name as PDF-sourced.
- `404` (unknown token / wrong URL), `500` (§3.7).

---

## 3.5 Download a pre-built collection (§1.3.9)

`GET /bff-opendata/v1/api/v1/collections/download/collection-preconfezionata`

Query parameters (the PDF calls all three obligatory; the descriptor marks all three
`required: false` — send all three anyway):

| param | value |
|---|---|
| `nome` | collection name, from `/collections/collection-predefinite` (example: `Codici`) |
| `formato` | export format label from §3.1 |
| `formatoRichiesta` | `O` originario, `V` vigente, `M` multivigente |

```bash
curl -OJ 'https://pre.api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/collections/download/collection-preconfezionata?nome=Codici&formato=AKN&formatoRichiesta=O'
```

Response: `200` binary zip; `400` invalid input (`{"message":"Errore nella convalida dei dati di
input","code":"1005"}`); `400` bad `formatoRichiesta`
(`{"message":"Formato vigenza non consentito (valori consentiti O,M,V)","code":"1006"}`); `400`
bad format (`{"message":"formato di esportazione non consentito","code":"1003"}`); `404` wrong URL
or `{"message":"Risorsa non presente","code":"1200"}`; `500` (§3.7).

---

## 3.6 Acts modified in a date interval (§1.3.10)

`POST /bff-opendata/v1/api/v1/ricerca/aggiornati` —
`{"dataInizioAggiornamento":"2024-04-27T11:43:51.827Z","dataFineAggiornamento":"2024-04-29T11:43:51.827Z"}`
(both required; examples use ISO-8601 datetimes).

Response: same envelope and `listaAtti` item shape as §3.2, with `facetMap: {}` and two extra
fields per item: `dataUltimaModifica` (`YYYY-MM-DD`) and `ultimiAttiModificanti` (space-separated
codes, e.g. `"24A02110"`).

Limits and specific errors:

| HTTP | meaning | body |
|---|---|---|
| 400 | more than 12 months requested | `{"message":"periodo di esportazione superiore a 12 mesi","code":"1501"}` |
| 400 | more than 7000 acts | `{"message":" Numero di atti superiore al limite consentito di 7000, raffinare la ricerca ","code":"1502"}` |
| 400 | final date before initial date | `{"message":"La data finale è precedente alla data iniziale, correggere i parametri","code":"1503"}` |

---

## 3.8 Conservative fetch procedure (public-API budget discipline)

Normattiva is the **official public interface for Italian law**: request volume
is capped by policy and by the IPZS protection layer (ERR_409 blocks, tarpit
read-timeouts, code-1000 "riprovare piu' tardi" 500s — all measured, §3.4.0).
Every request spends shared budget. This procedure is binding for the
`legal-research` helper and any research workflow that calls Normattiva:

### Surface selection — cheapest sufficient surface, in order

| need | surface | requests | notes |
|---|---|---|---|
| what changed since <date> | `ricerca/aggiornati` (sync, §3.6) | **1** | the incremental primitive: refresh ONLY modified acts |
| act metadata / GU data | `ricerca/avanzata` (sync, §3.2) | 1 | cached per act |
| whole-act structure (capi/annessi/GU) | async export cycle (§3.4) | ~13 (nuova + conferma + ~10 polls @3s + 1 download) | zip cached per act+richiestaExport |
| whole-act TEXT, machine-readable | export `formato: JSON` | (same cycle, ~3 min) | **MEASURED degraded 2026-10-05**: à=9 vs a'=870 — the same accent-stripped CONVEX layer as the AKN XML (à=0, a'=840). No machine-readable export carries faithful text |
| byte-faithful per-comma text | `dettaglio-atto-urn` walk (§3.3.1) | 1/article (44 for DLGS-138-2024) | the ONLY measured byte-identical surface (proper accents); served sync, one article per call — `lista` in sync responses disambiguates ACTS, never carries all articles |
| bulk (whole collections) | `collection-preconfezionata` (§3.5) | **1** | e.g. `nome=Codici`; for corpus-wide refreshes |

### Caching & resume (the biggest request saving)

- Per-article HTML cache: `~/.codebuddy/legal-for/legal-research/cache/<ACT>/art<N>.json` — a walk
  fetches ONLY missing articles; `--fresh` bypasses for acceptance runs.
- Per-act export zips cached by act+formato+richiestaExport; a cached zip is
  reused unless `--fresh`.
- A killed/interrupted fetch resumes from cache — never re-burns completed
  articles (tarpit weather makes this the difference between 44 requests per
  attempt and only the remainder).

### Rate & budget discipline

- ≤ 2 req/s with jitter (SDK convention); polls at 3–4 s; **single-flight**
  (never two export cycles in parallel).
- Hard per-run budget: abort with a resume note after ~150 requests.
- One full-corpus refresh per week at most; routine updates go through
  `ricerca/aggiornati` (1 request) and touch only changed acts.
- Prefer off-peak (Italian night); the WAF flags daytime probe volume.

### Weather protocol (measured failure modes → measured responses)

| signal | response |
|---|---|
| `ERR_409` IPZS block page | hard stop for that host; cool-down ≥ 30 min; NEVER retry-storm |
| 3 consecutive 60 s read-timeouts (tarpit) | abort the run; cool-down; resume from cache later |
| 500 code 1000 ("riprovare piu' tardi") | ≤ 3 bounded retries with backoff, then cool-down |
| empty zip (stato 3, 22-byte EOCD) | restart the cycle ONCE with a fresh token, then cool-down |

Every request is logged (`~/.codebuddy/legal-for/legal-research/logs/legal-research.log` JSONL) —
the per-day request count is auditable from the log.

## 3.7 Error model (§1.3.11)

Two error shapes exist.

**HTTP/BFF envelope** — client (`4xx`) and server (`5xx`) errors:

```json
{ "timestamp": "2025-02-27T10:22:15.379+00:00", "status": 404, "error": "Not Found", "path": "/bff-mobile/api/v1/atto/dettaglio-atto/" }
```

Known variants: `400` `"Richiesta mal formata"`, `404` `"Not Found"`, `422` `"Richiesta non
processabile"`, `500` `"Errore interno del server"`.

**Domain codes** — `{"message":"…","code":"N"}`:

| code | HTTP | message | endpoint |
|---|---|---|---|
| 1003 | 400 | formato di esportazione non consentito | nuova-ricerca, collection download |
| 1005 | 400 | Errore nella convalida dei dati di input | collection download |
| 1006 | 400 | Formato vigenza non consentito (valori consentiti O,M,V) | collection download |
| 1200 | 404 | Risorsa non presente | collection download |
| 1204 | 404 | Nessuna ricerca con token [<token>] trovata | conferma-ricerca |
| 1501 | 400 | periodo di esportazione superiore a 12 mesi | aggiornati |
| 1502 | 400 | Numero di atti superiore al limite consentito di 7000, raffinare la ricerca | aggiornati |
| 1503 | 400 | La data finale è precedente alla data iniziale, correggere i parametri | aggiornati |
| 500 | 500 | Errore generico della chiamata, riprovare più tardi | any |

Generic `404` (wrong URL) body:
`{"code":"404","type":"Status report","message":"Runtime Error","description":"No matching resource found for given API Request"}`

Generic `500` body: `{"message":"Errore generico della chiamata, riprovare più tardi","code":"500"}`

### The intermittent generic failure (measured since 2026-09-17)

`/atto/dettaglio-atto` and `/atto/dettaglio-atto-urn` intermittently answer the generic body above
with HTTP `404` **or** `500` on perfectly valid requests: the status flips between calls for the
same act, and the response arrives in milliseconds where a real one takes hundreds. First flagged by
an independent client (2026-09-18: 53% `404` + 7% `500` on that endpoint, against ~5% the week
before); reproduced from here, 2026-09-29 — one smoke run lost 3 of 9 detail calls, a manual replay
answered `200`, then `500`, then `200` for the same call minutes apart, while a paced 12-call sample
passed 12/12. Bursty; no correlation with pacing or payload could be measured.

Three measured failure modes (all three are retried by the `legal-research` helper):

| mode | wire |
|---|---|
| generic 404 | `404` + `{"message":"Errore generico della chiamata, riprovare più tardi","code":"1000"}` |
| generic 500 | the same body with `500` |
| incomplete 200 | `200` with no `data.atto` / `data.lista` (or an empty body) |

**A generic 404 does not prove absence** — the fault can hit the lookup path itself. The service's
*semantic* 404s carry a different body, measured 2026-09-29: `{"message":"Atto non trovato","code":null}`
for an unknown `codiceRedazionale`/`dataGU`, and a `message` echoing the search fields
(`… idArticolo:9999 …`, `code:null`) for an unknown article of a known act. So: retry the **generic**
body with exponential backoff, never cache it as absence, and never render it as «the act/article
does not exist». Do not retry the semantic 404s — they are answers.

The BFF envelope (`{"timestamp":…,"status":…,"error":…,"path":…}`) and the `code: 1000` value
are observed bodies, not spec text: the descriptor documents the generic `500` with `code: 500`.

The descriptor additionally defines `ErrorResponseDto` (`{timestamp, status, reason, message}`) and
references Spring's internal `ErrorResponse` / `ProblemDetail` classes for some 500s (e.g.
`/collections/collection-predefinite`) — the latter are generated-framework artefacts, not a
promise about the wire body. The PDF's examples use `error` + `path` where the descriptor says
`reason` + `message`; parse defensively.

---

## Obtaining the source

- PDF: *Normattiva — Specifiche API Open Data*, IPZS, `MDL-ITSMS-00-GEN REV00`, rev. 10 (10/03/2026).
- Descriptor vendored next to this file: **`openapi-bff-opendata-v0.json`** — extracted
  (2026-09-29) from the API-docs page the portal publishes at
  `https://dati.normattiva.it/assets/come_fare_per/Normattiva%20OpenData.html`, where the spec sits
  as a JSON object literal passed to `SwaggerUIBundle({ spec: {...} })`; no separate
  `openapi-bff-opendata-<VERSION>.json` file is served (probes of the usual SpringDoc paths on
  `api.normattiva.it` all 404). To refresh: fetch that page and JSON-parse the balanced `spec: {…}`
  object; re-check the path list against this file afterwards.
- Postman collection referenced by the appendix: `NORMATTIVA OPENDATA.postman_collection.json`
  (import via Postman; for mutual-TLS PRE calls: disable SSL verification, add the `.pfx` client
  certificate for host `pre.api.normattiva.it`).
