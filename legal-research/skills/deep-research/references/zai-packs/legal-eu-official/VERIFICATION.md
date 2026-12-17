# Validation

Validation date: 2026-10-21. Runtime: v26.0.0 on macOS (`darwin`).

The ZIP was extracted into a folder containing spaces and Unicode characters. Configuration was generated in that extracted copy. The verifier launched the server using the generated Node executable and absolute server path, with a different working directory.

| Check | Result |
|---|---|
| Provider files compared with the original exported snapshot | PASS (41 files) |
| ZIP CRC and SHA-256 file checks | PASS |
| MCP initialization and provider bundle integrity | PASS |
| Tool list matches the bundled schema | PASS (4 tools) |
| Invalid tool arguments rejected | PASS |
| MCP ping | PASS |
| Bundled PDF WebAssembly engine initialization | PASS |

## Live official-source checks

| Source | Tool called | Result |
|---|---|---|
| CELLAR | `cellar_search_documents` | PASS |
| EDPB | `edpb_search_documents` | FAILED: Official source returned HTTP 403. |

Only the listed representative requests were made. PASS means the tool returned a non-error response for that request; it does not certify every query, full document retrieval, or all tool behavior. See `validation.json` for inputs and result metadata. No account credentials were supplied to the MCP services.

Not run: installation through Claude/Codex graphical settings, native Windows/Linux execution, all tool functions, and all date/language combinations. Configuration formats were checked against the linked official client documentation. Generated JSON/TOML templates were parsed and compared. Source availability and access rules may change; rerun `node verify.cjs --live` from your own network.
