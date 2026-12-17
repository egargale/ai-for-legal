'use strict'

const { createHash } = require('node:crypto')
const { serializedJsonBytes } = require('./contract.cjs')

const DEFAULT_TIMEOUT_MS = 15_000
const TEXT_CURSOR_VERSION = 1
const MAX_CURSOR_CHARS = 2_048
const CURSOR_CHECKSUM_DOMAIN = 'autoclaw-us-legal-text-cursor-v1\0'

/**
 * cursor 不只是字符偏移，还必须绑定法源身份、版本和完整正文 hash。否则模型一旦把
 * A 文档的偏移传给 B 文档，或 eCFR 在两次调用间更新 issue date，工具仍会返回“合法”
 * 但实际拼错的后半段。cursor 使用带校验和的 opaque token，调用方只能原样回传。
 */
function normalizeCursorIdentity(value, field) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    throw new Error(`${field} cursor has an invalid source identity.`)
  }
  const normalized = {}
  for (const key of Object.keys(value).sort()) {
    const item = value[key]
    if (!/^[a-z][a-z0-9_]*$/.test(key)
      || (typeof item !== 'string' && typeof item !== 'number')
      || (typeof item === 'string' && (!item || item.length > 256))
      || (typeof item === 'number' && !Number.isSafeInteger(item))) {
      throw new Error(`${field} cursor has an invalid source identity.`)
    }
    normalized[key] = item
  }
  if (Object.keys(normalized).length === 0) {
    throw new Error(`${field} cursor has an empty source identity.`)
  }
  return normalized
}

function cursorChecksum(payload) {
  return createHash('sha256')
    .update(CURSOR_CHECKSUM_DOMAIN)
    .update(JSON.stringify(payload))
    .digest('hex')
}

function encodeTextCursor(identity, offset) {
  const payload = { v: TEXT_CURSOR_VERSION, i: identity, o: offset }
  return Buffer.from(JSON.stringify({ ...payload, c: cursorChecksum(payload) }), 'utf8')
    .toString('base64url')
}

function parseTextCursor(cursor, field) {
  if (cursor === undefined) return null
  if (typeof cursor !== 'string'
    || cursor.length === 0
    || cursor.length > MAX_CURSOR_CHARS
    || !/^[A-Za-z0-9_-]+$/.test(cursor)) {
    throw new Error(`${field} cursor must be the exact next_cursor returned by the previous call.`)
  }
  try {
    const parsed = JSON.parse(Buffer.from(cursor, 'base64url').toString('utf8'))
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)
      || parsed.v !== TEXT_CURSOR_VERSION
      || !Number.isSafeInteger(parsed.o)
      || parsed.o < 0
      || typeof parsed.c !== 'string') {
      throw new Error('invalid cursor payload')
    }
    const identity = normalizeCursorIdentity(parsed.i, field)
    const payload = { v: parsed.v, i: identity, o: parsed.o }
    if (parsed.c !== cursorChecksum(payload)) throw new Error('cursor checksum mismatch')
    return { identity, offset: parsed.o }
  } catch {
    throw new Error(`${field} cursor must be the exact next_cursor returned by the previous call.`)
  }
}

/**
 * 在发起续页网络请求前读取 cursor 中已经冻结的版本信息。expectedIdentity 只放调用参数
 * 能确定的字段；例如 current eCFR 的 issue_date 必须从 cursor 恢复，不能重新查“当前”。
 */
function readTextCursorIdentity(cursor, field, expectedIdentity) {
  const parsed = parseTextCursor(cursor, field)
  if (!parsed) return null
  const expected = normalizeCursorIdentity(expectedIdentity, field)
  for (const [key, value] of Object.entries(expected)) {
    if (parsed.identity[key] !== value) {
      throw new Error(`${field} cursor belongs to a different source document.`)
    }
  }
  return parsed.identity
}

function buildContentCursorIdentity(sourceIdentity, content, field) {
  return normalizeCursorIdentity({
    ...sourceIdentity,
    content_sha256: createHash('sha256').update(content, 'utf8').digest('hex')
  }, field)
}

/** 创建一个同时绑定法源身份和完整正文 hash 的 opaque cursor。 */
function createContentCursor(sourceIdentity, content, offset, field) {
  if (!Number.isSafeInteger(offset) || offset < 0 || offset > content.length) {
    throw new Error(`${field} cursor offset is outside the current document.`)
  }
  return encodeTextCursor(buildContentCursorIdentity(sourceIdentity, content, field), offset)
}

/**
 * 解析正文 cursor 并验证其确实属于当前查询和当前版本正文。调用方只得到 offset，不能
 * 依赖 cursor 内部格式；后续可以在不改变 provider 契约的前提下升级 token 编码。
 */
function readContentCursor(cursor, field, sourceIdentity, content) {
  const parsed = parseTextCursor(cursor, field)
  if (!parsed) return 0
  const identity = buildContentCursorIdentity(sourceIdentity, content, field)
  if (JSON.stringify(parsed.identity) !== JSON.stringify(identity)) {
    throw new Error(`${field} cursor belongs to a different or changed source document.`)
  }
  if (parsed.offset < 0 || parsed.offset > content.length) {
    throw new Error(`${field} cursor is outside the current document.`)
  }
  return parsed.offset
}

function isHighSurrogate(codeUnit) {
  return codeUnit >= 0xD800 && codeUnit <= 0xDBFF
}

function isLowSurrogate(codeUnit) {
  return codeUnit >= 0xDC00 && codeUnit <= 0xDFFF
}

/**
 * MCP 工具最终把对象格式化为 pretty JSON 文本交给 mcporter。预算必须按这个最终文本的
 * UTF-8 字节数计算，不能使用字符串 length（UTF-16）或未格式化 JSON 的近似值。
 */
function paginateText(text, cursor, pageChars, field, sourceIdentity, options = {}) {
  const identity = buildContentCursorIdentity(sourceIdentity, text, field)
  const parsed = parseTextCursor(cursor, field)
  if (parsed && JSON.stringify(parsed.identity) !== JSON.stringify(identity)) {
    throw new Error(`${field} cursor belongs to a different or changed source document.`)
  }
  const start = parsed?.offset || 0
  if (!Number.isSafeInteger(start) || start < 0 || (text.length === 0 ? start !== 0 : start >= text.length)) {
    throw new Error(`${field} cursor is outside the current document.`)
  }
  // JavaScript 字符串下标以 UTF-16 code unit 计数。若窗口末尾正好落在代理对中间，直接
  // slice 会把一个非 BMP 字符拆成两个无效字符串。这里向后扩展一个 code unit，而不是
  // 向前收缩；这样即使 pageChars=1 也始终有进展，不会生成指向原位置的死循环 cursor。
  if (start > 0
    && isLowSurrogate(text.charCodeAt(start))
    && isHighSurrogate(text.charCodeAt(start - 1))) {
    throw new Error(`${field} cursor is not aligned to a Unicode character boundary.`)
  }
  const alignEnd = (candidate) => {
    let end = candidate
    if (end < text.length
      && isHighSurrogate(text.charCodeAt(end - 1))
      && isLowSurrogate(text.charCodeAt(end))) {
      end += 1
    }
    return end
  }

  const createPage = (end) => ({
    text: text.slice(start, end),
    range: { start, end, total: text.length },
    nextCursor: end < text.length ? encodeTextCursor(identity, end) : null
  })
  const maximumEnd = alignEnd(Math.min(start + pageChars, text.length))
  if (options.maxSerializedBytes === undefined) return createPage(maximumEnd)

  if (!Number.isSafeInteger(options.maxSerializedBytes) || options.maxSerializedBytes <= 0) {
    throw new Error(`${field} serialized page budget must be a positive integer.`)
  }
  if (typeof options.serializePage !== 'function') {
    throw new Error(`${field} serialized page budget requires serializePage.`)
  }

  const fitsSerializedBudget = (page) => {
    return serializedJsonBytes(options.serializePage(page), `${field} serialized page`)
      <= options.maxSerializedBytes
  }
  if (text.length === 0) {
    const emptyPage = createPage(0)
    if (!fitsSerializedBudget(emptyPage)) {
      throw new Error(`${field} metadata exceeds the serialized page budget.`)
    }
    return emptyPage
  }

  // mcporter 当前最多输出 64 KiB；若仅按原文字符数分页，JSON 转义后的换行、引号和
  // metadata 仍可能把结果推过上限，最终得到退出码为 0、内容却在字符串中间截断的
  // 非法 JSON。这里对“最终返回对象”的 pretty JSON 字节数做二分预算，而不是猜测
  // 原文与 JSON 的膨胀比例。cursor 的 offset 仍以原文 UTF-16 边界为准，续页不会重叠
  // 或漏字，也不会拆开代理对。
  let low = start + 1
  let high = maximumEnd
  let bestPage = null
  while (low <= high) {
    const midpoint = Math.floor((low + high) / 2)
    const candidate = createPage(alignEnd(midpoint))
    if (fitsSerializedBudget(candidate)) {
      bestPage = candidate
      low = candidate.range.end + 1
    } else {
      high = midpoint - 1
    }
  }
  if (!bestPage) {
    throw new Error(`${field} metadata exceeds the serialized page budget.`)
  }
  return bestPage
}

/**
 * 对结构化数组执行与正文相同的内容绑定分页。
 *
 * cursor 同时绑定查询身份和完整数组 hash，因此法源更新、法域参数变化或把另一个查询的
 * cursor 混入当前调用都会失败关闭。页大小按最终 pretty JSON 字节数二分，而不是按节点
 * 数猜测，确保标签较长的法规树也不会越过 mcporter 输出预算。
 */
function paginateItems(items, cursor, field, sourceIdentity, options = {}) {
  if (!Array.isArray(items)) throw new Error(`${field} items must be an array.`)
  if (!Number.isSafeInteger(options.maxSerializedBytes) || options.maxSerializedBytes <= 0) {
    throw new Error(`${field} serialized page budget must be a positive integer.`)
  }
  if (typeof options.serializePage !== 'function') {
    throw new Error(`${field} serialized page budget requires serializePage.`)
  }

  const identity = normalizeCursorIdentity({
    ...sourceIdentity,
    content_sha256: createHash('sha256').update(JSON.stringify(items), 'utf8').digest('hex')
  }, field)
  const parsed = parseTextCursor(cursor, field)
  if (parsed && JSON.stringify(parsed.identity) !== JSON.stringify(identity)) {
    throw new Error(`${field} cursor belongs to a different or changed source document.`)
  }
  const start = parsed?.offset || 0
  if (!Number.isSafeInteger(start) || start < 0 || start > items.length) {
    throw new Error(`${field} cursor is outside the current structure.`)
  }

  const createPage = (end) => ({
    items: items.slice(start, end),
    range: { start, end, total: items.length },
    nextCursor: end < items.length ? encodeTextCursor(identity, end) : null
  })
  const fits = (page) => serializedJsonBytes(
    options.serializePage(page),
    `${field} serialized page`,
  ) <= options.maxSerializedBytes

  if (items.length === 0 || start === items.length) {
    const page = createPage(start)
    if (!fits(page)) throw new Error(`${field} metadata exceeds the serialized page budget.`)
    return page
  }

  let low = start + 1
  let high = items.length
  let bestPage = null
  while (low <= high) {
    const end = Math.floor((low + high) / 2)
    const candidate = createPage(end)
    if (fits(candidate)) {
      bestPage = candidate
      low = end + 1
    } else {
      high = end - 1
    }
  }
  if (!bestPage) throw new Error(`${field} metadata exceeds the serialized page budget.`)
  return bestPage
}

async function readResponseBytes(response, maxBytes, url) {
  const body = response.body
  if (body && typeof body.getReader === 'function') {
    const reader = body.getReader()
    const chunks = []
    let totalBytes = 0
    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const chunk = Buffer.from(value)
        totalBytes += chunk.length
        if (totalBytes > maxBytes) {
          // 不能先 arrayBuffer() 再检查长度，否则恶意或异常上游仍可让进程完整接收大
          // 响应。到达上限后立即取消底层流，把内存占用约束在 maxBytes 加一个 chunk。
          await reader.cancel().catch(() => {})
          throw new Error(`Official source response exceeds ${maxBytes} bytes (${url})`)
        }
        chunks.push(chunk)
      }
      return Buffer.concat(chunks, totalBytes)
    } finally {
      reader.releaseLock?.()
    }
  }

  // 兼容测试替身或极旧 fetch 实现。正常内置 Node 路径始终提供 Web ReadableStream；
  // fallback 仍在读取后校验，至少保持协议与错误语义一致。
  const bytes = Buffer.from(await response.arrayBuffer())
  if (bytes.length > maxBytes) {
    throw new Error(`Official source response exceeds ${maxBytes} bytes (${url})`)
  }
  return bytes
}

/**
 * 官方法源请求的统一出口。
 *
 * 适配器只能把代码内固定 origin 生成的 URL 传入这里；本层负责超时、响应体上限、
 * HTTP 状态和 JSON 解析，避免两个 provider 各自实现一套略有差异的网络策略。
 * `redirect: error` 是有意的失败关闭：上游若改变域名或重定向策略，应先更新编译期
 * allowlist 并重新 review，不能让用户参数间接把本地 MCP 变成任意 URL fetcher。
 */
async function request(url, options = {}) {
  const fetchImpl = options.fetchImpl || globalThis.fetch
  if (typeof fetchImpl !== 'function') throw new Error('This Node runtime does not provide fetch().')

  const timeoutMs = options.timeoutMs || DEFAULT_TIMEOUT_MS
  const maxBytes = options.maxBytes || 2 * 1024 * 1024
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)

  try {
    const response = await fetchImpl(url, {
      method: 'GET',
      redirect: 'error',
      signal: controller.signal,
      headers: {
        accept: options.accept || 'application/json',
        'user-agent': 'AutoClaw-US-Legal-MCP/1.0 (+https://z.ai)'
      }
    })
    if (!response.ok) {
      throw new Error(`Official source request failed: HTTP ${response.status} (${url})`)
    }

    const contentType = String(response.headers?.get?.('content-type') || '')
      .split(';', 1)[0]
      .trim()
      .toLowerCase()
    if (Array.isArray(options.allowedContentTypes)
      && !options.allowedContentTypes.some((allowed) => allowed === 'application/*+json'
        ? /^application\/.+\+json$/.test(contentType)
        : contentType === allowed)) {
      await response.body?.cancel?.().catch(() => {})
      throw new Error(`Official source returned unexpected Content-Type ${contentType || '<missing>'} (${url})`)
    }

    const declaredLength = Number(response.headers?.get?.('content-length') || 0)
    if (Number.isFinite(declaredLength) && declaredLength > maxBytes) {
      await response.body?.cancel?.().catch(() => {})
      throw new Error(`Official source response exceeds ${maxBytes} bytes (${url})`)
    }
    const bytes = await readResponseBytes(response, maxBytes, url)
    return bytes.toString('utf8')
  } catch (error) {
    if (controller.signal.aborted) {
      throw new Error(`Official source request timed out after ${timeoutMs}ms (${url})`)
    }
    throw error
  } finally {
    clearTimeout(timer)
  }
}

async function requestJson(url, options = {}) {
  const text = await request(url, {
    ...options,
    accept: 'application/json',
    allowedContentTypes: ['application/json', 'application/*+json']
  })
  try {
    return JSON.parse(text)
  } catch {
    throw new Error(`Official source returned invalid JSON (${url})`)
  }
}

async function requestText(url, options = {}) {
  return request(url, {
    ...options,
    accept: options.accept || 'text/plain,application/xml;q=0.9',
    allowedContentTypes: options.allowedContentTypes || ['text/plain', 'application/xml', 'text/xml']
  })
}

module.exports = {
  createContentCursor,
  paginateText,
  paginateItems,
  readContentCursor,
  readTextCursorIdentity,
  requestJson,
  requestText,
  serializedJsonBytes
}
