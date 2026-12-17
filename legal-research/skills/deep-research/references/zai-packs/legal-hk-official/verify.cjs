'use strict'
const fs = require('node:fs')
const path = require('node:path')
const os = require('node:os')
const readline = require('node:readline')
const crypto = require('node:crypto')
const { spawn } = require('node:child_process')
const { pathToFileURL } = require('node:url')
const info = JSON.parse(fs.readFileSync(path.join(__dirname, 'package-info.json'), 'utf8'))
const live = process.argv.includes('--live')
const pending = new Map()
let nextId = 1
const report = { serverId: info.serverId, version: info.version, node: process.version, platform: process.platform, live, checks: {}, sources: [] }
function assert(value, message) { if (!value) throw new Error(message) }
function verifyHashes() {
  const entries = fs.readFileSync(path.join(__dirname, 'SHA256SUMS.txt'), 'utf8').trim().split('\n')
  for (const line of entries) {
    const hash = line.slice(0, 64), relative = line.slice(66)
    const actual = crypto.createHash('sha256').update(fs.readFileSync(path.join(__dirname, relative))).digest('hex')
    assert(actual === hash, 'File digest mismatch: ' + relative)
  }
  return entries.length
}
async function main() {
  report.checks.fileDigests = verifyHashes()
  const configFile = path.join(__dirname, 'generated', 'claude-code.json')
  assert(fs.existsSync(configFile), 'Run node configure.cjs first.')
  const config = JSON.parse(fs.readFileSync(configFile, 'utf8')).mcpServers[info.serverId]
  const cache = fs.mkdtempSync(path.join(os.tmpdir(), 'legal-mcp-check-'))
  const child = spawn(config.command, config.args, { cwd: os.tmpdir(), env: { ...process.env, ...config.env, ZWORK_LEGAL_MCP_CACHE_DIR: cache }, stdio: ['pipe', 'pipe', 'pipe'] })
  let stderr = ''
  child.stderr.on('data', chunk => { stderr = (stderr + String(chunk)).slice(-4000) })
  const input = readline.createInterface({ input: child.stdout })
  input.on('line', line => {
    try {
      const message = JSON.parse(line)
      if (message.id === undefined) return
      const waiter = pending.get(message.id)
      if (waiter) { pending.delete(message.id); clearTimeout(waiter.timer); waiter.resolve(message) }
    } catch (error) { for (const waiter of pending.values()) waiter.reject(error) }
  })
  child.on('error', error => { for (const waiter of pending.values()) waiter.reject(error) })
  child.on('exit', code => {
    for (const waiter of pending.values()) waiter.reject(new Error(`Server exited (${code}): ${stderr}`))
  })
  function request(method, params) {
    const id = nextId++
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => { pending.delete(id); reject(new Error('Request timeout: ' + method)) }, method === 'tools/call' && live ? 100000 : 15000)
      pending.set(id, { resolve, reject, timer })
      child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n')
    })
  }
  try {
    const initialized = await request('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'legal-mcp-package-verifier', version: '1.0.0' } })
    assert(initialized.result?.serverInfo?.name === info.serverId, 'Incorrect initialize response')
    report.checks.initialize = 'PASS'
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) + '\n')
    const listed = await request('tools/list', {})
    const expected = JSON.parse(fs.readFileSync(path.join(__dirname, info.providerDirectory, 'tools.json'), 'utf8'))
    assert(JSON.stringify(listed.result?.tools) === JSON.stringify(expected), 'Tool list differs from the bundled contract')
    report.checks.toolsList = expected.length
    const invalid = await request('tools/call', { name: expected[0].name, arguments: { package_check_invalid_field: true } })
    assert(invalid.error?.code === -32602, 'Invalid arguments were not rejected')
    report.checks.invalidArguments = 'PASS'
    const ping = await request('ping', {})
    assert(ping.result && !ping.error, 'Ping failed')
    report.checks.ping = 'PASS'
    if (info.serverId === 'legal-eu-official') {
      const claw = await import(pathToFileURL(path.join(__dirname, info.providerDirectory, 'vendor/clawpdf/dist/index.js')).href)
      const engine = await claw.createEngine()
      const disposer = engine[Symbol.asyncDispose] || engine[Symbol.dispose] || engine.dispose
      if (disposer) await disposer.call(engine)
      report.checks.pdfWasmInitialization = 'PASS'
    }
    if (live) {
      for (const sample of info.liveSamples) {
        const response = await request('tools/call', { name: sample.tool, arguments: sample.arguments })
        const content = response.result?.content?.filter(x => x.type === 'text').map(x => x.text).join('\n') || ''
        let result
        try { result = JSON.parse(content) } catch {}
        const ok = !response.error && response.result && !response.result.isError && result?.ok !== false
        const check = { source: sample.source, tool: sample.tool, arguments: sample.arguments, ok: Boolean(ok), resultBytes: Buffer.byteLength(content), resultTopLevelKeys: result ? Object.keys(result) : [] }
        if (!ok) check.error = response.error?.message || result?.error || content.slice(0, 500) || 'No usable result'
        report.sources.push(check)
        console.error(sample.source + ': ' + (ok ? 'PASS' : 'FAILED'))
      }
    }
  } finally {
    for (const waiter of pending.values()) clearTimeout(waiter.timer)
    pending.clear()
    child.stdin.end()
    if (child.exitCode === null) {
      await new Promise(resolve => {
        const timer = setTimeout(() => { child.kill(); resolve() }, 1500)
        child.once('exit', () => { clearTimeout(timer); resolve() })
      })
    }
    input.close()
    fs.rmSync(cache, { recursive: true, force: true })
  }
  report.ok = report.sources.every(x => x.ok)
}
main().catch(error => { report.ok = false; report.error = error.message }).finally(() => {
  console.log(JSON.stringify(report, null, 2))
  if (!report.ok) process.exitCode = 1
})
