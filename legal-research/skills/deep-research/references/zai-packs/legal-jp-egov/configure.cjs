'use strict'
const fs = require('node:fs')
const path = require('node:path')
const os = require('node:os')
const tls = require('node:tls')
const info = JSON.parse(fs.readFileSync(path.join(__dirname, 'package-info.json'), 'utf8'))
const entry = path.join(__dirname, info.providerDirectory, 'server.cjs')
if (!fs.existsSync(entry)) throw new Error('Extract the complete ZIP before configuring it.')
if (Number(process.versions.node.split('.')[0]) < 20) throw new Error('Node.js 20 or newer is required; Node.js 24.5+ is recommended.')
if (info.serverId === 'legal-hk-official' && typeof tls.setDefaultCACertificates !== 'function') {
  throw new Error('Hong Kong MCP requires Node.js 22.19+ or 24.5+ with tls.setDefaultCACertificates. Use Node.js 24.5+ or newer.')
}
const env = info.serverId === 'legal-hk-official'
  ? { ZWORK_LEGAL_MCP_CACHE_DIR: path.join(os.homedir(), '.cache', 'legal-mcp', info.serverId) }
  : {}
const server = { command: process.execPath, args: [entry], ...(Object.keys(env).length ? { env } : {}) }
const generated = path.join(__dirname, 'generated')
fs.mkdirSync(generated, { recursive: true })
fs.writeFileSync(path.join(generated, 'claude-code.json'), JSON.stringify({ mcpServers: { [info.serverId]: { type: 'stdio', ...server } } }, null, 2) + '\n')
fs.writeFileSync(path.join(generated, 'claude-desktop.json'), JSON.stringify({ mcpServers: { [info.serverId]: server } }, null, 2) + '\n')
const lines = [`[mcp_servers.${info.serverId}]`, `command = ${JSON.stringify(server.command)}`, `args = ${JSON.stringify(server.args)}`, 'startup_timeout_sec = 20', 'tool_timeout_sec = 120']
if (Object.keys(env).length) {
  lines.push('', `[mcp_servers.${info.serverId}.env]`)
  for (const [key, value] of Object.entries(env)) lines.push(`${key} = ${JSON.stringify(value)}`)
}
fs.writeFileSync(path.join(generated, 'codex.toml'), lines.join('\n') + '\n')
console.log('Configuration files generated in: ' + generated)
console.log('Merge the matching file into your client configuration. Existing client settings were not changed.')
console.log('Run this script again if you move this folder or change your Node.js installation.')
