# legal-jp-egov

A local MCP server for e-Gov. It exposes 2 tools over standard input/output. Its requests use public official data sources; this package does not require an API key.

## Requirements

- Node.js 24.5+ recommended. Node.js is installed separately and is not included in this ZIP.
- A local MCP client, such as Claude Code, Claude Desktop, or Codex.
- Internet access to the official sources when calling research tools.
- Extract the complete ZIP to a permanent folder. Keep the provider and runtime directories together.

## Quick start

Open a terminal in the extracted `legal-jp-egov` folder, then run:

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
| `egov_search_laws` | Search Japan's official e-Gov Laws v2 API by law title. Returns canonical law IDs, current revision metadata, dates, and official source URLs. |
| `egov_get_law` | Retrieve the current official e-Gov law revision by canonical law ID. Converts the official JSON law tree into bounded text and returns a source-bound continuation cursor. |

Example prompt: Use `legal-jp-egov` to search e-Gov for the relevant law, retrieve its official text, and cite the source URL. Report any retrieval error instead of assuming the text was read.

No special prompt wording is required to establish the connection. The client must load the configuration and expose the tools before the model can call them. Related research Skills are optional workflow instructions. Search URL catalog JSON is separate; it does not start this MCP server.

## Package origin and validation

The provider files come from the overseas Legal resource snapshot dated 2026-10-16 (source commit `6409c491c`) and retain their original bytes and bundle manifests. This delivery adds configuration templates, helpers, and documentation outside the protected provider directories. `package-info.json` records this provider's version; the retained upstream supply-chain note describes historical imports and may list earlier versions.

Do not edit or add files inside `jp-egov/` or the shared `runtime/` folder: the server verifies its bundle at startup. Generated configuration stays outside those directories. `SHA256SUMS.txt` covers the delivered files other than itself. See `VERIFICATION.md` for the checks actually performed; client GUI installation and every tool's live behavior are separate from protocol checks.

## Setup references

- [Codex MCP configuration (OpenAI Docs)](https://learn.chatgpt.com/docs/extend/mcp)
- [Claude Code MCP configuration](https://code.claude.com/docs/en/mcp)
- [Claude Desktop local MCP setup](https://modelcontextprotocol.io/docs/develop/connect-local-servers)
- [Node.js TLS certificate API](https://nodejs.org/api/tls.html#tlssetdefaultcacertificatescerts)
