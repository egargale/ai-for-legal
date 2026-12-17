# legal-eu-official

A local MCP server for CELLAR, EDPB. It exposes 4 tools over standard input/output. Its requests use public official data sources; this package does not require an API key.


Live-check limitation (2026-10-21): CELLAR succeeded, but the EDPB source returned HTTP 403 from the validation network. The package includes the original EDPB tools; their availability in your environment is not confirmed.

## Requirements

- Node.js 24.5+ recommended. Node.js is installed separately and is not included in this ZIP.
- A local MCP client, such as Claude Code, Claude Desktop, or Codex.
- Internet access to the official sources when calling research tools.
- Extract the complete ZIP to a permanent folder. Keep the provider and runtime directories together.

The EU package includes the clawpdf JavaScript and WebAssembly runtime, its license, and third-party notices. No separate npm installation is needed. Scanned PDFs may still require a separate OCR capability.

## Quick start

Open a terminal in the extracted `legal-eu-official` folder, then run:

```text
node configure.cjs
node verify.cjs
```

The configuration helper writes three files into `generated/`, using your current Node executable and the extracted folder's absolute path. It does not edit any client settings or install anything. If you move the folder or change Node, rerun it and update the client entry.

To make small read-only requests to the official sources as well:

```text
node verify.cjs --live
```

This prints the actual outcome for each source. Source availability can change independently of the package.

## Claude Code

Merge the server entry from `generated/claude-code.json` into the `mcpServers` object in your project's `.mcp.json`. Keep other configured servers. If the file does not exist, use the generated JSON as its contents. Start a new local Claude Code session and use `/mcp` to check the server. Review the project's MCP configuration when Claude Code asks you to enable it.

## Claude Desktop

Open Settings > Developer > Edit Config. Merge the server entry from `generated/claude-desktop.json` into the `mcpServers` object in `claude_desktop_config.json`, keeping existing entries. Restart Claude Desktop and check its local MCP server status.

## Codex

Merge `generated/codex.toml` into `~/.codex/config.toml`, or into `.codex/config.toml` for a trusted project. Keep existing settings and use only one table with this server's name. Start a new local Codex session and check the MCP server in your client's MCP settings or CLI `/mcp`.

These files configure a local stdio process. Attaching the ZIP to a web chat does not install it. A remote-only client needs a separately deployed MCP endpoint.

## Manual templates

`config-templates/` contains the same formats with placeholders. Prefer the generated files. If editing templates by hand, replace every placeholder with an absolute path. For Windows paths in JSON or TOML, use forward slashes or properly escaped backslashes.

## Tools

| Tool | Capability |
|---|---|
| `cellar_search_documents` | Search official EU legal works in the Publications Office CELLAR catalogue using a fixed, bounded SPARQL query. Returns canonical CELLAR IDs, CELEX identifiers, dates, titles, and official source URLs. |
| `cellar_get_document` | Retrieve an official CELLAR legal work by canonical CELLAR UUID using server-controlled content negotiation. Returns bounded XHTML-derived text with a source-bound continuation cursor. |
| `edpb_search_documents` | Search the official EDPB documents listing. Uses the listing's supported keys filter rather than the site's disallowed generic search route, and returns opaque document IDs for detail retrieval. |
| `edpb_get_document` | Retrieve EDPB document metadata and official PDF attachments by opaque IDs returned from prior calls. When attachment_id is provided, extracts text-layer PDF pages locally without OCR and returns source-bound continuation metadata. |

Example prompt: Use `legal-eu-official` to search CELLAR for the relevant law, retrieve its official text, and cite the source URL. Report any retrieval error instead of assuming the text was read.

No special prompt wording is required to establish the connection. The client must load the configuration and expose the tools before the model can call them. Related research Skills are optional workflow instructions. Search URL catalog JSON is separate; it does not start this MCP server.

## Package origin and validation

The provider files come from the overseas Legal resource snapshot dated 2026-10-16 (source commit `6409c491c`) and retain their original bytes and bundle manifests. This delivery adds configuration templates, helpers, and documentation outside the protected provider directories. `package-info.json` records this provider's version; the retained upstream supply-chain note describes historical imports and may list earlier versions.

Do not edit or add files inside `eu-official/` or the shared `runtime/` folder: the server verifies its bundle at startup. Generated configuration stays outside those directories. `SHA256SUMS.txt` covers the delivered files other than itself. See `VERIFICATION.md` for the checks actually performed; client GUI installation and every tool's live behavior are separate from protocol checks.

## Setup references

- [Codex MCP configuration (OpenAI Docs)](https://learn.chatgpt.com/docs/extend/mcp)
- [Claude Code MCP configuration](https://code.claude.com/docs/en/mcp)
- [Claude Desktop local MCP setup](https://modelcontextprotocol.io/docs/develop/connect-local-servers)
- [Node.js TLS certificate API](https://nodejs.org/api/tls.html#tlssetdefaultcacertificatescerts)
