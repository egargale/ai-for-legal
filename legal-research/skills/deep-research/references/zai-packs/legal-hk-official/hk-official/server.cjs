'use strict'

const { compareHkLegislationVersions, getHkProvision, searchHkLegislation } = require('./lib/hkel.cjs')
const { getLegislativeHistory, searchLegcoMaterials } = require('./lib/legco.cjs')
const { startMcpServer } = require('../runtime/mcp-runtime.cjs')

// Object.keys 的顺序即 tools.json 顺序，也是模型工具缓存前缀的一部分，禁止随意调整。
const HANDLERS = Object.freeze({
  search_hk_legislation: searchHkLegislation,
  get_hk_provision: getHkProvision,
  compare_hk_legislation_versions: compareHkLegislationVersions,
  search_legco_materials: searchLegcoMaterials,
  get_legislative_history: getLegislativeHistory,
})

async function startServer() {
  return startMcpServer({
    root: __dirname,
    expected: {
      serverId: 'legal-hk-official',
      version: '1.0.2',
      toolContractVersion: 'hk-official-mcp-v1',
    },
    handlers: HANDLERS,
  })
}

if (require.main === module) {
  startServer().catch((error) => {
    process.stderr.write(`[legal-hk-official] ${error instanceof Error ? error.message : String(error)}\n`)
    process.exitCode = 1
  })
}

module.exports = { HANDLERS, startServer }
