'use strict'

const { createHash } = require('node:crypto')

function checksum(payload) {
  return createHash('sha256').update(`autoclaw-hk-official-cursor-v1\0${payload}`).digest('hex').slice(0, 24)
}

function encodeCursor(value) {
  const payload = Buffer.from(JSON.stringify(value), 'utf8').toString('base64url')
  return `${payload}.${checksum(payload)}`
}

/** cursor 同时绑定工具、文档身份和 source hash，源文件更新后旧游标必须失效。 */
function decodeCursor(token, expected) {
  if (!token) return 0
  if (typeof token !== 'string' || token.length > 4096 || !/^[A-Za-z0-9_-]+\.[a-f0-9]{24}$/.test(token)) {
    throw new Error('cursor must be the exact nextCursor returned by the previous call.')
  }
  const [payload, signature] = token.split('.')
  if (checksum(payload) !== signature) throw new Error('Hong Kong Legal cursor checksum is invalid.')
  let value
  try { value = JSON.parse(Buffer.from(payload, 'base64url').toString('utf8')) } catch {
    throw new Error('Hong Kong Legal cursor is invalid.')
  }
  for (const [key, expectedValue] of Object.entries(expected)) {
    if (value?.[key] !== expectedValue) {
      throw new Error('Hong Kong Legal cursor belongs to a different or changed source document.')
    }
  }
  if (!Number.isSafeInteger(value?.offset) || value.offset < 0) {
    throw new Error('Hong Kong Legal cursor offset is invalid.')
  }
  return value.offset
}

module.exports = { decodeCursor, encodeCursor }
