# Research: How real GitHub clients use the Normattiva.it `bff-opendata` async export flow

## Summary

The most-starred, most complete open-source client of the `bff-opendata` async API is **`ondata/normattiva_2_md`** (20★, Python, last push 2026-06-05); it contains a complete, working `nuova-ricerca → conferma-ricerca → check-status → collection-asincrona download` flow. The most *precise* secondary reference is **`IreneBurresi/normattiva-sdk`** (0★, but a purpose-built SDK that documents the state machine, the `303 + x-ipzs-location` completion signal, and the meaning of HTTP 409). The 409 mystery is solved: **409 is not an application state — it is the IPZS (Poligrafico e Zecca) protection layer blocking the request**, and my live probes show it happens on the `www.normattiva.it` host while the official host `api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1` answers normally. The official IPZS PDF confirms both the production base URL and the "poll on 200, finish on 303 with `x-ipzs-location` header" semantics — so the `normattiva.md` "303" claim is right and the OpenAPI v0 spec (200/202 only) is incomplete.

---

## 1. Ranked repos (GitHub search `q=normattiva` sorted by stars + `topic:normattiva`, fetched via GitHub REST API this run)

| # | Repo | ★ | Last push (`pushed_at`) | Language | Async `ricerca-asincrona` flow present? |
|---|------|---|--------------------------|----------|------------------------------------------|
| 1 | [ondata/normattiva_2_md](https://github.com/ondata/normattiva_2_md) | 20 | 2026-06-05 | Python | **YES — verified in source code (winner)** |
| 2 | [SimonBerg255/gov-it-legal-mcp](https://github.com/SimonBerg255/gov-it-legal-mcp) | 11 | 2026-03-24 | Python | No (README: fetches Akoma Ntoso XML/HTML directly, no async endpoints evident) |
| 3 | [ahmeabd/italia-corpus-script](https://github.com/ahmeabd/italia-corpus-script) | 6 | 2026-06-21 | Python | Partial: only `collections/collection-predefinite` + `collection-preconfezionata` (code read) |
| 4 | [capazme/VisuaLexAPI](https://github.com/capazme/VisuaLexAPI) | 5 | 2026-10-05 (most recent activity) | Python | Unverified (code not inspected) |
| 5 | [ioggstream/normattiva-cad-formatter](https://github.com/ioggstream/normattiva-cad-formatter) | 4 | 2023-08-08 | Python | Stale; unverified |
| 6 | [adellorto/normattiva-mcp](https://github.com/adellorto/normattiva-mcp) | 3 | 2026-09-30 | Jupyter Notebook | Unverified |
| 7 | [Eugenix94/OpenNormattiva](https://github.com/Eugenix94/OpenNormattiva) | 3 | 2026-06-12 | Python | Unverified |
| 8 | [FValerio96/NormattivaCrawling](https://github.com/FValerio96/NormattivaCrawling) | 2 | 2025-06-06 | Python | HTML scraper, not the API |
| 9 | [RAAS-Impact/normattiva-claude-mcb](https://github.com/RAAS-Impact/normattiva-claude-mcb) | 2 | 2026-03-31 | JavaScript | Implements all 15 endpoints incl. async per its `docs/AUDIT.md` (doc read; code not read) |
| 10 | [lucadra/normattiva_scraper](https://github.com/lucadra/normattiva_scraper) | 2 | 2022-11-08 | Python | Stale |
| 11 | [cirolosapio/normattiva-mcp](https://github.com/cirolosapio/normattiva-mcp) | 1 | 2026-05-29 | PHP | Unverified |
| 12 | [gterranova/normaplus](https://github.com/gterranova/normaplus) | 1 | 2026-09-11 | Go | Unverified |
| 13 | [IreneBurresi/normattiva-sdk](https://github.com/IreneBurresi/normattiva-sdk) | 0 | 2026-08-31 | Python | **YES — full async SDK (secondary reference, code read)** |
| 14 | [GoryNickel9/Lexia-Italian-Law-LLM](https://github.com/GoryNickel9/Lexia-Italian-Law-LLM) | 0 | 2026-09-01 | TypeScript | Uses `collection-preconfezionata` + `dettaglio-atto-urn` (code read); README references `collection-asincrona` |

Notes:
- `aborruso/normattiva_2_md` (seen in a DeepWiki result) **redirects to `ondata/normattiva_2_md`** — same repo, moved to the `ondata` org (verified: GitHub API redirect returned the ondata repo JSON).
- **Winner: `ondata/normattiva_2_md`** — highest stars, complete async flow verified in source. **Runner-up / spec-grade reference: `IreneBurresi/normattiva-sdk`** — its code encodes the exact state machine and the 409/303 semantics.
- Ranking method limitation: GitHub *code* search requires auth, so repos were ranked from repository/topic search (name, description, topics, readme) and "async flow present" was only *confirmed* for repos whose source I actually fetched.

---

## 2. Winner: `ondata/normattiva_2_md` — verbatim async flow

File: [`src/normattiva2md/normattiva_api.py`](https://github.com/ondata/normattiva_2_md/blob/main/src/normattiva2md/normattiva_api.py) (function `download_akoma_ntoso_via_opendata`)

### 2a. Base URL, headers, `nuova-ricerca` request body

```python
    headers = {
        "User-Agent": f"Akoma2MD/{VERSION} (https://github.com/ondata/akoma2md)",
        "Accept": "application/json",
        "Accept-Language": "it-IT,it;q=0.9,en;q=0.8",
    }
```

```python
    base_url = "https://api.normattiva.it/t/normattiva.api/bff-opendata/v1"
    nuova_ricerca_url = f"{base_url}/api/v1/ricerca-asincrona/nuova-ricerca"

    payload = {
        "formato": "AKN",
        "richiestaExport": "M",
        "modalita": "C",
        "tipoRicerca": "A",
        "parametriRicerca": {
            "dataInizioPubblicazione": f"{export_meta['dataGU_human']}T00:00:00.000Z",
            "dataFinePubblicazione": f"{export_meta['dataGU_human']}T23:59:59.999Z",
            "numeroProvvedimento": int(numero),
            "annoProvvedimento": int(anno),
        },
    }

    relaxed_payload = {
        "formato": "AKN",
        "richiestaExport": "M",
        "modalita": "C",
        "tipoRicerca": "A",
        "parametriRicerca": {
            "numeroProvvedimento": int(numero),
            "annoProvvedimento": int(anno),
        },
    }
```

(Two-attempt strategy: strict payload first, then the relaxed payload without the date window.)

### 2b. POST → token extraction → PUT `conferma-ricerca` → poll `check-status`

```python
        try:
            ricerca_response = session.post(
                nuova_ricerca_url,
                headers={**headers, "Content-Type": "application/json"},
                data=json.dumps(search_payload),
                timeout=DEFAULT_TIMEOUT,
            )
            ricerca_response.raise_for_status()
        except requests.RequestException as e:
            print(f"❌ Errore avvio ricerca OpenData: {e}", file=sys.stderr)
            return None, None, None

        token = ricerca_response.text.strip().strip('"')
        if not token:
            print("❌ ERRORE: token ricerca OpenData non valido.", file=sys.stderr)
            return None, None, None

        # Conferma ricerca (opzionale)
        conferma_url = f"{base_url}/api/v1/ricerca-asincrona/conferma-ricerca"
        try:
            session.put(
                conferma_url,
                headers={**headers, "Content-Type": "application/json"},
                data=json.dumps({"token": token}),
                timeout=DEFAULT_TIMEOUT,
            )
        except requests.RequestException:
            pass

        status_url = f"{base_url}/api/v1/ricerca-asincrona/check-status/{token}"
        stato = None
        status_data = None
        ...
        for _ in range(60):
            try:
                status_response = session.get(
                    status_url, headers=headers, timeout=DEFAULT_TIMEOUT
                )
                if status_response.status_code == 303:
                    stato = 3
                    break
                status_response.raise_for_status()
                status_data = status_response.json()
                stato = status_data.get("stato")
                if stato == 3:
                    break
            except requests.RequestException:
                pass

            if not quiet:
                print(".", end="", file=sys.stderr, flush=True)
            time.sleep(2)
```

Poll semantics used by the winner: **terminate on HTTP 303 (treated as stato 3) or on JSON body field `stato == 3`**; every HTTP error (including 409) is swallowed and retried; cadence **2 s × 60 attempts (~120 s max)**. `conferma-ricerca` failure is deliberately ignored ("opzionale").

### 2c. Result check + ZIP download (no URL from the DTO — separate endpoint keyed by token)

```python
        if status_data and status_data.get("totAtti") == 0:
            ...  # retry without date filter / fail
        download_url = (
            f"{base_url}/api/v1/collections/download/collection-asincrona/{token}"
        )
        try:
            download_response = session.get(
                download_url, headers=headers, timeout=DEFAULT_TIMEOUT
            )
            download_response.raise_for_status()
        ...
        with zipfile.ZipFile(BytesIO(download_response.content)) as zf:
            target_date = _parse_yyyymmdd(export_meta.get("dataVigenza"))
            selected = _select_akoma_file_from_zip(zf, target_date)
            ...
            with zf.open(selected) as src, open(output_path, "wb") as dst:
                dst.write(src.read())
```

So: **the download URL never comes from a DTO field in this client** — it is always `GET {base}/api/v1/collections/download/collection-asincrona/{token}`; `status_data` is only read for `stato` and `totAtti`.

### 2d. `dettaglio-atto-urn` per-article walk

**Not present in the winning repo** (it converts one act at a time via legacy HTML/`caricaAKN` endpoints; no `dettaglio-atto-urn` in its source). The per-article pattern was found in `GoryNickel9/Lexia-Italian-Law-LLM`, file [`backend/scripts/recover_missing_rd.py`](https://github.com/GoryNickel9/Lexia-Italian-Law-LLM/blob/main/backend/scripts/recover_missing_rd.py):

```python
BASE = 'https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/atto/dettaglio-atto-urn'

def fetch_articolo_html(urn):
    req = urllib.request.Request(BASE, data=json.dumps({'urn': urn}).encode(),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as resp:
        d = json.loads(resp.read())
    atto = d.get('data', {}).get('atto') or {}
    return atto.get('articoloHtml') or '', atto.get('titolo') or ''
```

with per-call pacing `time.sleep(0.3)` inside the loop, skip-if-already-ingested idempotence (`act_exists_complete`), and a `try/except` that records failures instead of aborting. (Its `sync.py` similarly uses `curl -4` with a cookie jar for `collection-preconfezionata`, retrying 5× with `time.sleep(15 * attempt)` because "il server Normattiva restituisce spesso zip vuoti".)

---

## 3. Runner-up reference: `IreneBurresi/normattiva-sdk` (spec-grade semantics)

File: [`src/normattiva/_http.py`](https://github.com/IreneBurresi/normattiva-sdk/blob/main/src/normattiva/_http.py)

```python
PRODUZIONE = "https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1"
USER_AGENT = "normattiva-sdk (+https://github.com/ireneburresi/normattiva-sdk)"
RITENTABILI = frozenset({400, 500, 502, 503, 504})
```

Module docstring (verbatim, this is the 409 answer):

> "Ogni chiamata di questa libreria è una lettura, e ripeterla è sicuro, quindi un 400 viene ritentato qui. **Un 409 no: è lo strato di protezione che rifiuta la forma della richiesta, e la rifiuterebbe anche al tentativo successivo.**"

Defaults: `timeout=30.0`, `retries=2`, `requests_per_second=2.0`, exponential backoff `min(0.5 * 2**n, 8) + uniform(0, 0.3)` s, headers `User-Agent` + `Accept: application/json`, `follow_redirects=False` except for downloads.

File: [`src/normattiva/esporta.py`](https://github.com/IreneBurresi/normattiva-sdk/blob/main/src/normattiva/esporta.py)

```python
ATTESA_FRA_CONTROLLI = 4.0
TIMEOUT = 600.0
POSIZIONE = "x-ipzs-location"

class ExportStatus(IntEnum):
    TO_CONFIRM = 0
    WAITING = 1
    PROCESSING = 2
    COMPLETED = 3
    FAILED = 4
    OVERLOADED = 5
    CONFIRMED_WITH_DELAY = 6

    @property
    def done(self) -> bool:
        return self in (
            ExportStatus.COMPLETED,
            ExportStatus.FAILED,
            ExportStatus.OVERLOADED,
        )
```

```python
def _stato_da(risposta, posizione):
    if risposta.status == 303:
        posizione = risposta.intestazioni.get(POSIZIONE) or posizione
    corpo = risposta.json() if risposta.contenuto else {}
    ...
    grezzo = _numero(corpo.get("stato"))
    if grezzo is not None and grezzo in {s.value for s in ExportStatus}:
        stato = ExportStatus(grezzo)
    elif risposta.status == 303:
        stato = ExportStatus.COMPLETED
    else:
        stato = ExportStatus.PROCESSING
    if stato is ExportStatus.FAILED:
        raise ExportFailedError(_descrizione(corpo.get("descrizioneErrore")))
    if stato is ExportStatus.OVERLOADED:
        raise OverloadedError(_descrizione(corpo.get("descrizioneStato")))
    return stato, posizione, _avanzamento_da(corpo)
```

```python
    def refresh(self) -> ExportStatus:
        risposta = self._trasporto.get(
            f"ricerca-asincrona/check-status/{self._token}", attesi=(200, 202, 303)
        )
        stato, posizione, avanzamento = _stato_da(risposta, self._posizione)
        ...

    def wait(self, *, timeout: float = TIMEOUT) -> ExportStatus:
        limite = self._clock() + timeout
        prorogato = False
        while True:
            stato = self.refresh()
            if stato.done:
                return stato
            if stato is ExportStatus.CONFIRMED_WITH_DELAY and not prorogato:
                limite = self._clock() + timeout   # one extension only
                prorogato = True
            if self._clock() >= limite:
                raise ExportFailedError(...)
            self._sleep(ATTESA_FRA_CONTROLLI)

    def _scarica(self) -> bytes:
        percorso = self._posizione or f"collections/download/collection-asincrona/{self._token}"
        return self._trasporto.get(percorso, segui_redirect=True).contenuto
```

Progress fields read from the DTO: `percentuale`, `attiElaborati`, `totAtti`.

File: [`src/normattiva/client.py`](https://github.com/IreneBurresi/normattiva-sdk/blob/main/src/normattiva/client.py)

```python
def _corpo_export(coordinate, format, mode, esclusioni) -> dict:
    return {
        "formato": str(Format(format)),
        "tipoRicerca": "A",
        "richiestaExport": _LETTERA_MODALITA[ExportMode(mode)],   # "O" | "V" | "M"
        "modalita": "C",
        "parametriRicerca": {
            **_campi_avanzati(coordinate, per_export=True),
            **_senza_vuoti(esclusioni),
            "limitaAnniVigenza": False,
        },
    }
```

```python
        risposta = self._trasporto.post("ricerca-asincrona/nuova-ricerca", corpo, attesi=(200, 202))
        token = risposta.testo
        self._trasporto.put(
            "ricerca-asincrona/conferma-ricerca", {"token": token}, attesi=(200, 202, 204)
        )
        return Export(token, self._trasporto, format=Format(format), ...)
```

Critical field-name trap documented verbatim in `client.py`:

```python
_NOMI_EXPORT = {
    "vigenza": "dataVigenza",
    "dataInizioPubProvvedimento": "dataInizioPubblicazione",
    "dataFinePubProvvedimento": "dataFinePubblicazione",
}
"""... Mandare all'esportazione il nome usato dalla ricerca non produce un errore,
produce un filtro che non filtra. Verificato il 2026-08-24 ..."""
```

`dettaglio-atto-urn` in the SDK (also `client.py`):

```python
        risposta = self._trasporto.post(
            "atto/dettaglio-atto-urn", {"urn": str(_urn_con_vigenza(urn, vigenza))}
        )
```
Docstring: "**Il comma viene rimosso automaticamente, perché il servizio lo rifiuta in ingresso**" (URN comma stripped). Gazzetta-coordinate fallback: `POST atto/dettaglio-atto` with `{codiceRedazionale, dataGU}` (and per the cross-source audit, `dataGU` is *required* there — omitting it ⇒ HTTP 500 code 1000).

---

## 4. Reconciling the 409 mystery (and the 303 vs 200/202 contradiction)

### 4.1 Direct live evidence from this run (probes, GET only)

| Probe | Result |
|---|---|
| `GET https://www.normattiva.it/bff-opendata/v1/api/v1/ricerca-asincrona/check-status/probe-token` | **409-class block page**, body verbatim: `{"esito": {"result": "KO", "resultCode": "ERR_409", "resultDescription": "La pagina richiesta è stata bloccata dai sistemi di protezione del Poligrafico e Zecca dello Stato Italiano. ... supportID": "9128345039508891640"}}` |
| `GET https://www.normattiva.it/bff-opendata/v1/api/v1/collections/collection-predefinite` | **same `ERR_409` IPZS block** (different supportID) |
| `GET https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/ricerca-asincrona/check-status/probe-token` | **normal app error**: `{"message":"Nessuna ricerca con token [probe-token] trovato","code":"1204"}` |
| `GET https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1/collections/collection-predefinite` | **normal 200 JSON array** of 60+ collections |

**Support:** direct evidence. **Confidence: high.**

### 4.2 Explanation

1. **409 = protection layer, not state conflict.** The body names it: IPZS "sistemi di protezione" (`resultCode: ERR_409`). `normattiva-sdk`'s `_http.py` states the same rule in code comments (409 = "lo strato di protezione che rifiuta la forma della richiesta" → never retried, raised as `RequestBlockedError`). It has nothing to do with token state, poll cadence, or double-conferma.
2. **Wrong host is the dominant factor.** The official IPZS PDF §1.1 says the production address is `https://api.normattiva.it/t/normattiva.api` (test: `https://pre.api.normattiva.it/t/normattiva.api`). Both working clients hard-code exactly that base URL. The `www.normattiva.it/bff-opendata/...` path (used in earlier probes, where POST/PUT worked but GET `check-status` 409'd) is the portal host and its GETs hit the IPZS WAF.
3. **Headers/fingerprint matter too.** Official curl examples in the PDF send a full browser header set (`Accept: application/json, text/plain, */*`, `Accept-Language`, `Origin: https://pre.dati.normattiva.it`, `Sec-Fetch-*`, `sec-ch-ua*`, `User-Agent`); the Postman collection does the same. `RAAS-Impact/normattiva-claude-mcb/docs/AUDIT.md` records: "The WAF blocks requests that lack these headers with HTTP 400" (their observed code) — i.e. the same protection layer, different status code than we observed. (See Contradictions.)
4. **The doc's "303 → x-ipzs-location" is NOT an old API version — it is the official current spec.** Official PDF §1.3.7 verbatim: "Finché il fruitore riceve in risposta uno status code pari a **200**, occorre continuare a controllare in modalità polling… Nel momento in cui si riceve uno status code **303**, occorre recuperare dalla header '**x-ipzs-location**' del messaggio di risposta la URI da utilizzare per effettuare il download in GET del file zippato". Its status table: 200 = success (JSON), 303 = success + download URL (JSON body e.g. `{"stato": 3, ...}`), 404, 500; stato 6 ⇒ HTTP **202** ("possibile prolungamento tempi"); stato 5 ⇒ HTTP **503** ("Carico eccessivo … URL di collezione predefinita equivalente fornita in uscita"). The repo's OpenAPI v0 (200/202, no 303) is an incomplete/earlier generation of the spec. Both real clients therefore accept `(200, 202, 303)` and read `stato` from the JSON body, falling back to `x-ipzs-location` on 303.
5. **Why POST/PUT on `www` worked but GET 409'd:** not fully explained. Most likely method/path-specific WAF rules on the portal host, or the block triggering after several requests (the earlier sequence did POST, PUT, then repeated GETs). *Researcher inference, medium confidence* — the safe conclusion is "don't use the www host at all; use `api.normattiva.it`".

---

## 5. "Copy this flow" — reimplementation recipe (no further guessing needed)

Base URL (both production hosts, official is the first):
```
https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1
```

Headers on every request:
```
Accept: application/json
Accept-Language: it-IT,it;q=0.9,en;q=0.8
User-Agent: <your-app-name/version (repo url)>          # NOT a default lib UA
Content-Type: application/json                           # POST/PUT only
```
Rate limit ≤ 2 req/s; retry on {400, 500, 502, 503, 504} with exponential backoff (0.5 s base, 8 s cap, jitter); **never retry-shape a 409 — treat it as "blocked", fix host/headers, wait, re-issue**.

1. **POST `/ricerca-asincrona/nuova-ricerca`** with JSON body:
   ```json
   {
     "formato": "AKN",
     "richiestaExport": "M",          // or "V" vigente / "O" originale
     "modalita": "C",
     "tipoRicerca": "A",
     "email": "...",                  // optional (per official PDF/Postman)
     "parametriRicerca": {
       "annoProvvedimento": 1990,
       "numeroProvvedimento": 241,
       "dataInizioPubblicazione": "1990-08-07T00:00:00.000Z",   // export field names!
       "dataFinePubblicazione":   "1990-08-07T23:59:59.999Z",
       "dataVigenza": "...",         // NOT "vigenza" — export schema uses dataVigenza
       "testoNot": "...", "titoloNot": "..."   // exclusion filters only exist in async schema
     }
   }
   ```
   Expect **200/202 + plain-text token**; strip whitespace *and* surrounding quotes: `token = resp.text.strip().strip('"')`.
2. **PUT `/ricerca-asincrona/conferma-ricerca`** body `{"token": "<token>"}` → 200/202/204. Treat failure as retryable (both clients tolerate/ignore it once, but confirmation is required before polling works).
3. **GET `/ricerca-asincrona/check-status/{token}`**, poll every **2–4 s**, max ~60–150 s (SDK uses 4 s/600 s with one extension on stato 6):
   - Accept statuses **200, 202, 303** (503 also possible for stato 5).
   - Read JSON body field **`stato`**: 0 = to confirm, 1 = confirmed/waiting, 2 = processing, **3 = done (download)**, 4 = failed (`descrizioneErrore`), 5 = overload (503, alternative collection URL in DTO), 6 = confirmed w/ delay (202, extends deadline).
   - **On 303:** completion — capture header **`x-ipzs-location`** = full zip URL (header only, standard `Location` may be absent; that's why requests/httpx with redirects off still surface the 303). Body may still contain `{"stato": 3, ...}`.
   - Also read `totAtti` (0 = empty result) and `percentuale`/`attiElaborati` for progress.
   - **409 ⇒ not a state**: you are blocked by the IPZS protection layer (`esito.resultCode == "ERR_409"`); switch to the `api.normattiva.it` base, verify headers/UA, back off, retry.
4. **Download the zip:**
   - Preferred (spec): `GET x-ipzs-location` value, follow redirects.
   - Fallback (both clients): `GET /collections/download/collection-asincrona/{token}` → 200 zip (`StreamingResponseBody` on the server). Expect intermittent empty/0-byte zips — Lexia retries 5× with 15 s×attempt backoff and re-requests the URL.
5. **Per-article walk (optional):** `POST /atto/dettaglio-atto-urn` body `{"urn": "<urn without the ';' comma-revision suffix>"}` → `data.atto.articoloHtml`, `data.atto.titolo`, `data.lista[]`. Pace ≥ 0.3 s/request (SDK enforces 2 req/s), 60 s timeout, idempotent skip of already-fetched URNs, catch-and-continue on errors. For non-URN-verifiable act types use `POST /atto/dettaglio-atto` with **both** `codiceRedazionale` and `dataGU` (required in practice).

---

## Contradictions

1. **OpenAPI v0 (repo) says check-status returns 200/202; official IPZS PDF says poll on 200 and finish on 303 + `x-ipzs-location`.** Sources: [openapi-bff-opendata-v0.json in parent repo] vs [API_Normattiva_OpenData.pdf §1.3.7](https://dati.normattiva.it/assets/come_fare_per/API_Normattiva_OpenData.pdf). Resolution: the PDF (rev 10, 10/03/2026) + both real clients (303 handling) confirm 303 is current behavior; the OpenAPI v0 file is an incomplete earlier generation (it does map stato 6 → 202, stato 5 → 503).
2. **Status code for WAF rejection: 409 (observed live + earlier report) vs 400 (RAAS-Impact AUDIT.md).** Both refer to the IPZS protection layer; code may differ by endpoint/request shape. Recorded, not resolved.
3. **PDF §1.3.7 wording says the token is passed "in 'query string'" while its own URL template shows it as a path segment `/check-status/<ID_COLLEZIONE>`.** All clients use the path form successfully. Minor doc inconsistency.
4. **Parent's flow: POST/PUT succeeded on `www.normattiva.it` but GET check-status always 409.** My probes show *all* GETs (incl. a non-token endpoint) 409-blocked on www from this client, and everything normal on `api.normattiva.it`. Whether the www-WAF rule is method-specific is unresolved (researcher inference: method/path rule or request-count trigger).

## Missing evidence

- **No end-to-end live cycle re-run in this run** — my tools only do GET; POST `nuova-ricerca`/PUT `conferma` and a real token poll were not re-executed. Parent's live results (202/200/409) plus code/PDF evidence are combined, not re-validated by me.
- Whether a *real* token polled on the `api.normattiva.it` host ends with 200→303 or straight 303 was not observed here.
- `capazme/VisuaLexAPI` (5★, most recently pushed) and other unverified repos: async-flow usage unknown (GitHub code search needs auth).
- `source_check` automated semantic validation returned "unclear (confidence 0.30)" — so the 409/base-URL claims rest on my direct live probes + the official PDF quotes + source code, not on the automated checker (validation limitation disclosed).

## Sources

**Kept:**
- [ondata/normattiva_2_md — normattiva_api.py](https://github.com/ondata/normattiva_2_md/blob/main/src/normattiva2md/normattiva_api.py) — winner's complete verbatim async flow (read in full).
- [IreneBurresi/normattiva-sdk — esporta.py](https://github.com/IreneBurresi/normattiva-sdk/blob/main/src/normattiva/esporta.py), [_http.py](https://github.com/IreneBurresi/normattiva-sdk/blob/main/src/normattiva/_http.py), [client.py](https://github.com/IreneBurresi/normattiva-sdk/blob/main/src/normattiva/client.py) — exact state machine, 303/`x-ipzs-location`, 409 policy, rate limits.
- [IPZS official API_Normattiva_OpenData.pdf](https://dati.normattiva.it/assets/come_fare_per/API_Normattiva_OpenData.pdf) — authoritative base URL, polling note (200/303), header examples (quoted via answer-mode extraction).
- [RAAS-Impact/normattiva-claude-mcb — AUDIT.md](https://github.com/RAAS-Impact/normattiva-claude-mcb/blob/main/docs/AUDIT.md) — cross-source audit (PDF vs OpenAPI vs Postman): WAF headers, base URL, stato table, `dataGU` requirement.
- [GoryNickel9/Lexia — recover_missing_rd.py](https://github.com/GoryNickel9/Lexia-Italian-Law-LLM/blob/main/backend/scripts/recover_missing_rd.py) + sync.py — `dettaglio-atto-urn` walk, 0.3 s pacing, zip retry patterns.
- [ahmeabd/italia-corpus-script — normattiva.py](https://github.com/ahmeabd/italia-corpus-script/blob/main/src/italia_corpus/normattiva.py) — predefined-collection download (rankings context).
- Live GET probes of both hosts (this run; bodies quoted in §4.1).

**Rejected/deprioritized:**
- DeepWiki pages for `normattiva_2_md` — auto-generated summaries, rate-limited (HTTP 429), superseded by reading the actual source.
- Generic 409-explainer pages (MDN/Kinsta/etc.) returned by `source_check` — not about Normattiva.
- `FValerio96/NormattivaCrawling`, `lucadra/normattiva_scraper`, `ustlntz/italy-regional-laws-pdf-scraper` — HTML/Selenium scrapers, not `bff-opendata` clients; two are stale.
- Forum/SEO pages (forum.italia.it, context7 mirror) — discovery only, no flow evidence.

## Next steps

1. Re-run the full cycle against `https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1` (POST → PUT → poll with browser-like headers) and record whether completion arrives as 200-then-303 or straight 303, and whether `x-ipzs-location` is populated.
2. If 409 persists on `api.normattiva.it`, diff a working client's exact header set (Postman collection: [openapi-bff-opendata.postman_collection.json](https://dati.normattiva.it/assets/come_fare_per/openapi-bff-opendata.postman_collection.json)) against the failing request.
3. Inspect `capazme/VisuaLexAPI` (5★, pushed 2026-10-05) to see whether the most recently active project uses the async endpoints.
