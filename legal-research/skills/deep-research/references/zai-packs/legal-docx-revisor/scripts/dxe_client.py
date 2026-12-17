#!/usr/bin/env python3
"""dxe_client.py — Cloud DXE client (desktop skill relay), OSS file transfer, and safe DOCX sanitization.

Exposes 12 DXE command families, two OSS commands, and two local safety commands:
`extract-text` reads every sensitive Word XML part and `sanitize` performs plain replacements.

Transport (desktop unified skill relay)
---------------------------------------
  All cloud calls go through the packaged zwork_skill_runtime client to the
  loopback relay owned by the product main process. Credentials and service
  URLs stay Main-side: this script reads no token file, honors no service
  URL environment variable, and cannot target an arbitrary URL. A missing
  relay environment or an unconfigured cloud path fails closed with the
  exact relay error — never bypass it.

  profiles: legal.dxe   {route, body}            → DXE engine response object
            legal.file  {action: upload|download}
  upload:   the file travels as a workspace file reference (streamed by the
            shared client, never inlined); result carries {oss_url}.
  download: result carries a workspace-relative {path, bytes} file reference
            written relay-side; file bytes never ride the JSON envelope.

DXE API (all POST, JSON body)
------------------------------
  /read, /save, /validate, /inspect, /transform
  /compare, /compare-report, /embed-image, /enable-update-fields
  /latex-to-omml, /validate-docx, /utils/{unit}

Local safety operations
-----------------------
  extract-text emits document/header/footer/comments/footnotes/endnotes text for review.
  sanitize reads a placeholder→original mapping, replaces originals without creating
  Track Changes across those parts, and refuses to publish if package XML retains one.

Usage
-----
  dxe_client.py read      --file contract.docx [--part document] [--out view.txt]
  dxe_client.py save      --file contract.docx --edits edits.json
                            [--workflow contract-review] --out annotated.docx
  dxe_client.py extract-text --file contract.docx --out all-parts.txt
  dxe_client.py sanitize  --file contract.docx --mapping mapping.json --out sanitized.docx
  dxe_client.py validate  --file contract.docx --edits edits.json
  dxe_client.py inspect   --file contract.docx [--what revisions]
  dxe_client.py transform --file contract.docx --op accept [--author <作者名>] --out out.docx
  dxe_client.py upload    --file contract.docx
  dxe_client.py download  --url OSS_URL --out local.docx
  dxe_client.py ensure-part --file contract.docx --kind header [--page-kind default]
"""
from __future__ import annotations

import argparse
import base64
import binascii
import xml.etree.ElementTree as ElementTree
import html
import json
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile
from typing import Any
from urllib.parse import quote, unquote


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


configure_utf8_stdio()

# ── unified skill relay (zwork_skill_runtime) ────────────────────────
#
# 云端 DXE 与 OSS 文件服务的调用统一走主进程的回环 relay:凭证与服务端地址
# 都由 Main 侧受信路由持有,本脚本只凭环境注入的 capability 调固定 profile,
# 不读任何 token 文件、不接受服务地址环境变量、也无法指定任意目标 URL。
# relay 环境未注入或云端通道未配置时如实退出,不要绕过。


def _load_runtime():
    """按文档化约定导入共享 zwork_skill_runtime 客户端(统一 relay 调用)。"""
    home = os.environ.get("ZWORK_SKILL_RUNTIME_HOME", "")
    if home and home not in sys.path:
        sys.path.insert(0, home)
    try:
        import zwork_skill_runtime
    except ImportError:
        sys.exit(
            "[dxe_client] zwork_skill_runtime 不可导入"
            f"(ZWORK_SKILL_RUNTIME_HOME={home or '<未设置>'}):"
            "skill 资产或产品环境注入不完整,如实报告,不要绕过"
        )
    return zwork_skill_runtime


_runtime = None


def _require_relay_env(context: str) -> None:
    """桌面技能中继环境未注入时 fail-closed:如实退出,不要绕过。"""
    if not (os.environ.get("ZWORK_SKILL_SERVICE_URL", "").strip()
            or os.environ.get("ZWORK_SKILL_RUNTIME_HOME", "").strip()):
        sys.exit(
            f"[dxe_client] 桌面技能中继未注入({context}):"
            "ZWORK_SKILL_SERVICE_URL/ZWORK_SKILL_RUNTIME_HOME"
            "由桌面主进程注入,云服务不可用;如实报告,不要绕过"
        )


def _relay_invoke(profile: str, arguments: dict[str, Any],
                  files: dict[str, str] | None = None,
                  timeout: float = 600.0) -> dict[str, Any]:
    """一次统一 relay 调用,返回 result 对象;失败如实退出,不要绕过。"""
    global _runtime
    if _runtime is None:
        _runtime = _load_runtime()
    try:
        envelope = _runtime.invoke(profile, "invoke", arguments,
                                   files=files, timeout=timeout)
    except _runtime.SkillRelayError as error:
        sys.exit(f"[dxe_client] relay 调用失败({profile}): {error}")
    result = envelope.get("result") if isinstance(envelope, dict) else None
    if not isinstance(result, dict):
        sys.exit(f"[dxe_client] relay({profile}) 未返回对象结果: {envelope!r}")
    return result


def _workspace_resolve(referenced: str) -> str:
    """把 relay 返回的工作区相对文件引用解析回本进程可读的绝对路径。

    cwd 是技能树时(脚本以 exeutable-skill 进程运行),取主进程下发的
    ZWORK_SKILL_WORKSPACE_ROOT(realpath)做围栏;缺席退回 cwd。
    """
    override = os.environ.get("ZWORK_SKILL_WORKSPACE_ROOT", "").strip()
    root = os.path.realpath(override) if override else os.path.realpath(os.getcwd())
    candidate = referenced if os.path.isabs(referenced) else os.path.join(root, referenced)
    real = os.path.realpath(candidate)
    inside = os.path.normcase(real) == os.path.normcase(root) or \
        os.path.normcase(real).startswith(os.path.normcase(root) + os.sep)
    if not inside or not os.path.isfile(real):
        raise RuntimeError(f"relay 文件引用不在当前工作区或不存在: {referenced}")
    return real

# ── OSS 文件传输(legal.file relay)─────────────────────────────

def _oss_upload(filepath: str, timeout: float = 120.0) -> str:
    """上传工作区文件,返回 oss_url。

    桌面端经 legal.file profile,文件以工作区路径引用交给共享客户端流式
    转交。relay 环境缺失时 fail-closed 如实报错,不要绕过。
    """
    _require_relay_env("upload")
    result = _relay_invoke(
        "legal.file",
        {"action": "upload", "filename": os.path.basename(filepath)},
        files={"files": filepath},
        timeout=timeout,
    )
    oss_url = result.get("oss_url")
    if not isinstance(oss_url, str) or not oss_url:
        raise RuntimeError(f"legal.file 上传响应缺少 oss_url: {result}")
    return oss_url


def _cleanup_temp(temp_path: str) -> None:
    """临时文件兜底删除：写一半/替换失败不留 .tmp 尾巴（不存在则忽略）。"""
    try:
        os.remove(temp_path)
    except FileNotFoundError:
        pass


def _oss_fetch(url: str, out_path: str, timeout: float = 120.0) -> int:
    """下载公网对象并落到 out_path,返回字节数。

    桌面端经 legal.file profile(字节由 relay 侧落盘,以 {path, bytes} 文件
    引用返回);relay 环境缺失时 fail-closed 如实报错,不要绕过。
    """
    _require_relay_env("download")
    result = _relay_invoke("legal.file", {"action": "download", "url": url},
                           timeout=timeout)
    referenced = result.get("path")
    size = result.get("bytes")
    if not isinstance(referenced, str) or not referenced:
        raise RuntimeError(f"legal.file 下载响应缺少文件引用: {result}")
    source = _workspace_resolve(referenced)
    # 同目录 .tmp + os.replace：复制失败绝不截断既有交付物（也用于覆盖用户的 --file）。
    temp_path = out_path + ".tmp"
    try:
        shutil.copyfile(source, temp_path)
        os.replace(temp_path, out_path)
    except BaseException:
        _cleanup_temp(temp_path)
        raise
    return int(size) if isinstance(size, int) else os.path.getsize(out_path)


# ── docx input resolution ────────────────────────────────────────────


def _resolve_input(filepath: str) -> dict[str, Any]:
    """Build the DocxInput fields: hand the file to legal.file → docx_url."""
    filename = os.path.basename(filepath)
    return {"docx_url": _oss_upload(filepath), "filename": filename}


def _emit_product(resp_json: dict[str, Any], out_path: str) -> None:
    """Write the product docx: fetch out_url via legal.file, or decode out_b64."""
    if resp_json.get("out_url"):
        _oss_fetch(resp_json["out_url"], out_path)
    elif resp_json.get("out_b64"):
        # 先解码后落盘：坏 base64 不得截断既有交付物；.tmp + os.replace 原子替换。
        raw = resp_json["out_b64"]
        if not isinstance(raw, str):
            raise RuntimeError("DXE 响应 out_b64 不是字符串")
        try:
            payload = base64.b64decode(raw, validate=True)
        except (ValueError, binascii.Error) as error:
            raise RuntimeError(f"DXE 响应 out_b64 无法解码: {error}") from error
        temp_path = out_path + ".tmp"
        try:
            with open(temp_path, "wb") as f:
                f.write(payload)
            os.replace(temp_path, out_path)
        except BaseException:
            _cleanup_temp(temp_path)
            raise
    else:
        raise RuntimeError("DXE 响应既无 out_url 也无 out_b64")


_WORD_TEXT_PART_PATTERN = re.compile(
    r"^word/(?:document|header[^/]*|footer[^/]*|comments[^/]*|footnotes|endnotes)\.xml$"
)
_WORD_PARAGRAPH_PATTERN = re.compile(r"<w:p(?:\s[^>]*)?>.*?</w:p>", re.DOTALL)
_WORD_TEXT_NODE_PATTERN = re.compile(
    r"(<w:(?:t|delText)\b[^>]*>)(.*?)(</w:(?:t|delText)>)",
    re.DOTALL,
)


def _load_sanitization_replacements(mapping_path: str) -> list[tuple[str, str]]:
    mapping = _read_input_json(mapping_path)
    if not isinstance(mapping, dict) or not mapping:
        raise ValueError("脱敏 mapping 必须是非空的 {占位符: 原文} JSON 对象")
    replacements_by_original: dict[str, str] = {}
    for placeholder, original in mapping.items():
        if not isinstance(placeholder, str) or not placeholder:
            raise ValueError("脱敏 mapping 的占位符必须是非空字符串")
        if not isinstance(original, str) or not original:
            raise ValueError(f"脱敏 mapping 中 {placeholder!r} 对应的原文必须是非空字符串")
        if original in placeholder:
            raise ValueError(f"占位符 {placeholder!r} 仍包含原文，无法满足零残留")
        previous = replacements_by_original.get(original)
        if previous is not None and previous != placeholder:
            raise ValueError(f"同一原文不能映射到多个占位符: {original!r}")
        replacements_by_original[original] = placeholder
    return sorted(replacements_by_original.items(), key=lambda item: len(item[0]), reverse=True)


def _replace_once_across_nodes(nodes: list[str], old: str, new: str, start: int) -> tuple[bool, int]:
    combined = "".join(nodes)
    match_start = combined.find(old, start)
    if match_start < 0:
        return False, start
    match_end = match_start + len(old)

    consumed = 0
    start_index = 0
    while start_index < len(nodes) - 1 and match_start >= consumed + len(nodes[start_index]):
        consumed += len(nodes[start_index])
        start_index += 1
    start_offset = match_start - consumed

    end_index = start_index
    end_consumed = consumed
    while end_index < len(nodes) - 1 and match_end > end_consumed + len(nodes[end_index]):
        end_consumed += len(nodes[end_index])
        end_index += 1
    end_offset = match_end - end_consumed

    if start_index == end_index:
        value = nodes[start_index]
        nodes[start_index] = value[:start_offset] + new + value[end_offset:]
    else:
        nodes[start_index] = nodes[start_index][:start_offset] + new
        for index in range(start_index + 1, end_index):
            nodes[index] = ""
        nodes[end_index] = nodes[end_index][end_offset:]
    return True, match_start + len(new)


def _replace_across_word_text_nodes(fragment: str, replacements: list[tuple[str, str]]) -> tuple[str, int]:
    matches = list(_WORD_TEXT_NODE_PATTERN.finditer(fragment))
    if not matches:
        return fragment, 0
    nodes = [html.unescape(match.group(2)) for match in matches]
    count = 0
    for old, new in replacements:
        search_from = 0
        while True:
            replaced, search_from = _replace_once_across_nodes(nodes, old, new, search_from)
            if not replaced:
                break
            count += 1
    if count == 0:
        return fragment, 0

    chunks: list[str] = []
    consumed = 0
    for match, value in zip(matches, nodes):
        chunks.append(fragment[consumed:match.start()])
        chunks.append(match.group(1))
        chunks.append(html.escape(value, quote=False))
        chunks.append(match.group(3))
        consumed = match.end()
    chunks.append(fragment[consumed:])
    return "".join(chunks), count


def _scrub_xml(xml_text: str, part_name: str, replacements: list[tuple[str, str]]) -> tuple[str, int]:
    """XML 感知脱敏：只改文本节点和受控属性，永不触碰声明、标签和结构属性。

    Word 文本 part（正文/批注/页眉页脚/脚注尾注）按段落处理，支持敏感词
    跨 run/w:t 分割的情况；其余 XML part（docProps 元数据等）只替换
    标签之间的文本段，rels 额外替换 Target 外链属性（URL 属于脱敏对象）。
    历史上这里对原始 XML 串做全局 str.replace，mapping 原文为 "1.0" 这类
    纯 ASCII 短串时会把 <?xml version="1.0"?> 声明和属性值一并改坏，
    产出的 docx 无法打开却报成功——禁止回到那种写法。
    """
    if _WORD_TEXT_PART_PATTERN.match(part_name):
        count = 0

        def replace_paragraph(match: re.Match[str]) -> str:
            nonlocal count
            updated, paragraph_count = _replace_across_word_text_nodes(match.group(0), replacements)
            count += paragraph_count
            return updated

        return _WORD_PARAGRAPH_PATTERN.sub(replace_paragraph, xml_text), count
    text, count = _replace_plain_xml_text_nodes(xml_text, replacements)
    if part_name.endswith(".rels"):
        text, attr_count = _replace_rels_target_attributes(text, replacements)
        count += attr_count
    return text, count


_XML_TEXT_SEGMENT_PATTERN = re.compile(r">[^<>]+<", re.DOTALL)


def _replace_plain_xml_text_nodes(xml_text: str, replacements: list[tuple[str, str]]) -> tuple[str, int]:
    """非 Word XML part 的文本段替换：只动 `>…<` 之间的内容。

    声明（<?xml …?>）、标签名、属性值都不属于文本段，天然不会被触碰。
    """
    count = 0

    def replace_segment(match: re.Match[str]) -> str:
        nonlocal count
        segment = match.group(0)
        for old, new in replacements:
            escaped_old = html.escape(old, quote=False)
            if escaped_old in segment:
                count += segment.count(escaped_old)
                segment = segment.replace(escaped_old, html.escape(new, quote=False))
        return segment

    return _XML_TEXT_SEGMENT_PATTERN.sub(replace_segment, xml_text), count


_RELS_TARGET_ATTR_PATTERN = re.compile(r'Target="([^"]*)"')


def _is_xml_package_part(name: str) -> bool:
    """包内 XML 部件与 .rels 才承载可脱敏文本；其余条目按字节原样复制。"""
    return name.lower().endswith((".xml", ".rels"))


def _replace_rels_target_attributes(xml_text: str, replacements: list[tuple[str, str]]) -> tuple[str, int]:
    """rels 的 Target 属性是外部链接 URI，属于脱敏对象。

    属性值有引号定界，替换只发生在引号内，不会破坏结构；仅处理 Target，
    不动 Id/Type 等结构性属性。Target 可能对非 ASCII 段做百分号编码（如
    `%E5%BC%A0%E4%B8%89`），明文匹配看不见它——先解码匹配，命中后对解码串
    替换并整体重新编码，保证 URI 仍然有效且不再残留可解码的敏感原文。
    """
    count = 0

    def replace_attr(match: re.Match[str]) -> str:
        nonlocal count
        value = html.unescape(match.group(1))
        updated = value
        for old, new in replacements:
            if old in updated:
                count += updated.count(old)
                updated = updated.replace(old, new)
                continue
            decoded = unquote(updated)
            if decoded != updated and old in decoded:
                count += decoded.count(old)
                # RFC 3986 保留字符全部保持原样，只有非 ASCII（以及零散 %）被重新编码。
                updated = quote(decoded.replace(old, new), safe=":/?#[]@!$&'()*+,;=-._~")
        if updated == value:
            return match.group(0)
        return f'Target="{html.escape(updated, quote=True)}"'

    return _RELS_TARGET_ATTR_PATTERN.sub(replace_attr, xml_text), count

def _find_xml_residuals(docx_path: str, replacements: list[tuple[str, str]]) -> list[str]:
    """零残留校验：只查剥掉标签后的可见文本，与替换范围同口径。

    不能对整份 XML 源码做子串检查——XML 声明 `version="1.0"`、属性值里的
    巧合子串不属于用户文本，替换不动它们，检查也不该把它们算成残留。
    剥标签后文本跨 run 连续，跨节点分割的敏感词同样能查出。
    """
    residual_parts: set[str] = set()
    with zipfile.ZipFile(docx_path, "r") as archive:
        for name in archive.namelist():
            if not _is_xml_package_part(name):
                continue
            xml_text = archive.read(name).decode("utf-8-sig", errors="replace")
            joined_text = html.unescape(re.sub(r"<[^>]+>", "", xml_text))
            if name.endswith(".rels"):
                joined_text += "\n" + "\n".join(
                    unquote(html.unescape(value)) for value in _RELS_TARGET_ATTR_PATTERN.findall(xml_text)
                )
            if any(original in joined_text for original, _ in replacements):
                residual_parts.add(name)
    return sorted(residual_parts)


def _sanitize_docx(input_path: str, output_path: str, replacements: list[tuple[str, str]]) -> tuple[int, list[str]]:
    output_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(output_dir, exist_ok=True)
    temp_fd, temp_path = tempfile.mkstemp(prefix=f".{os.path.basename(output_path)}.", suffix=".tmp", dir=output_dir)
    os.close(temp_fd)
    replacement_count = 0
    changed_parts: list[str] = []
    try:
        with zipfile.ZipFile(input_path, "r") as source, zipfile.ZipFile(temp_path, "w") as target:
            target.comment = source.comment
            for info in source.infolist():
                data = source.read(info.filename)
                if _is_xml_package_part(info.filename):
                    xml_text = data.decode("utf-8-sig")
                    scrubbed, part_count = _scrub_xml(xml_text, info.filename, replacements)
                    if part_count:
                        try:
                            ElementTree.fromstring(scrubbed)
                        except ElementTree.ParseError as error:
                            raise RuntimeError(
                                f"脱敏后 {info.filename} XML 结构损坏，拒绝发布: {error}"
                            ) from error
                        data = scrubbed.encode("utf-8")
                        replacement_count += part_count
                        changed_parts.append(info.filename)
                target.writestr(info, data)
        residual_parts = _find_xml_residuals(temp_path, replacements)
        if residual_parts:
            raise RuntimeError(f"脱敏后仍有原文残留，拒绝发布: {', '.join(residual_parts)}")
        os.replace(temp_path, output_path)
        return replacement_count, sorted(set(changed_parts))
    finally:
        try:
            os.remove(temp_path)
        except FileNotFoundError:
            pass

def cmd_sanitize(args: argparse.Namespace) -> None:
    try:
        replacements = _load_sanitization_replacements(args.mapping)
        replacement_count, changed_parts = _sanitize_docx(args.file, args.out, replacements)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        sys.exit(f"[dxe_client] 脱敏失败: {error}")
    print(
        f"[dxe_client] 脱敏完成: replacements={replacement_count} "
        f"parts={len(changed_parts)} → {args.out}"
    )


def _extract_sensitive_word_text(input_path: str) -> str:
    sections: list[str] = []
    with zipfile.ZipFile(input_path, "r") as archive:
        for name in sorted(archive.namelist()):
            if _WORD_TEXT_PART_PATTERN.match(name):
                xml_text = archive.read(name).decode("utf-8-sig", errors="replace")
                paragraphs: list[str] = []
                for paragraph_match in _WORD_PARAGRAPH_PATTERN.finditer(xml_text):
                    text = "".join(
                        html.unescape(node_match.group(2))
                        for node_match in _WORD_TEXT_NODE_PATTERN.finditer(paragraph_match.group(0))
                    )
                    if text:
                        paragraphs.append(text)
                sections.append(f"<part name={json.dumps(name, ensure_ascii=False)}>\n")
                sections.extend(f"{paragraph}\n" for paragraph in paragraphs)
                sections.append("</part>\n")
                continue
            if name.lower().endswith(".rels"):
                rels_text = archive.read(name).decode("utf-8-sig", errors="replace")
                external_targets = [
                    html.unescape(target)
                    for target in re.findall(r'\bTarget="([^"]+)"', rels_text)
                    if re.match(r"^(?:https?|mailto):", html.unescape(target), re.IGNORECASE)
                ]
                if external_targets:
                    sections.append(f"<part name={json.dumps(name, ensure_ascii=False)}>\n")
                    sections.extend(f"{target}\n" for target in external_targets)
                    sections.append("</part>\n")
    return "".join(sections)


def cmd_extract_text(args: argparse.Namespace) -> None:
    try:
        text = _extract_sensitive_word_text(args.file)
        with open(args.out, "w", encoding="utf-8") as output:
            output.write(text)
    except (OSError, zipfile.BadZipFile) as error:
        sys.exit(f"[dxe_client] 全 part 文本提取失败: {error}")
    print(f"[dxe_client] 全 part 文本已写入 {args.out}")


def _post(path: str, payload: dict[str, Any], timeout: float = 600.0) -> dict[str, Any]:
    """POST 一个 DXE 路由:经共享 zwork_skill_runtime 客户端走桌面统一
    relay(legal.dxe profile)。

    瞬时传输故障(relay 不可达)沿用旧客户端的三次退避;配置缺失、鉴权
    失败、上游未接入(503 service_unavailable)等状态性错误立即如实
    退出——重试只会掩盖真实状态。
    """
    _require_relay_env(path)
    global _runtime
    if _runtime is None:
        _runtime = _load_runtime()
    last_err: Exception | None = None
    for attempt in range(3):
        try:
            envelope = _runtime.invoke("legal.dxe", "invoke",
                                       {"route": path, "body": payload},
                                       timeout=timeout)
        except _runtime.SkillRelayTransportError as error:
            last_err = error
            if attempt < 2:
                time.sleep(0.5 * (attempt + 1))
                continue
            break
        except _runtime.SkillRelayError as error:
            sys.exit(f"[dxe_client] {path} relay 调用失败: {error}")
        result = envelope.get("result") if isinstance(envelope, dict) else None
        if not isinstance(result, dict):
            sys.exit(f"[dxe_client] {path} relay 未返回对象结果: {envelope!r}")
        return result
    sys.exit(f"[dxe_client] {path} 重试 3 次仍失败: {last_err}")

def _require_ok(resp: dict[str, Any], operation: str) -> None:
    """统一引擎逻辑失败的退出语义:ok=false 时带完整响应退出,错误格式全部命令一致。"""
    if not resp.get("ok"):
        sys.exit(f"[dxe_client] {operation} 失败: {resp}")

# ── CLI commands ─────────────────────────────────────────────────────

def _read_input_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def cmd_read(args: argparse.Namespace) -> None:
    payload: dict[str, Any] = {**_resolve_input(args.file)}
    if args.part:
        payload["part"] = args.part
    resp = _post("/read", payload)
    _require_ok(resp, "/read")
    view = resp.get("view", "")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as output:
            output.write(view)
        print(f"[dxe_client] 视图已写入 {args.out}")
    else:
        print(view)
    sidecar = args.file + ".dxemeta"
    with open(sidecar, "w", encoding="utf-8") as f:
        json.dump({"doc_hash": resp.get("doc_hash"), "part": resp.get("part")}, f, ensure_ascii=False)


_V2_ACTIONS = ("replace", "insert", "delete", "comment", "format")
_V1_FIELDS = ("replace_all", "comment_only", "delete_paragraph")


def _validated_v2_edits(records: Any) -> list[dict[str, Any]]:
    """v2 前置校验：五动作单数组直通，不合规直接退出、不发请求。

    只做结构性拒绝（缺字段、v1 残留）；跨字段校验由引擎 validate_edit_v2
    统一负责。下标口径与引擎一致：edit[N]，N 为请求数组下标（0 起）。
    """
    if not isinstance(records, list):
        sys.exit("[dxe_client] edits.json 顶层必须是数组（v2 协议，一条 edit 一个动作）")
    for index, record in enumerate(records):
        where = f"edit[{index}]"
        if not isinstance(record, dict):
            sys.exit(f"[dxe_client] edits.json {where} 必须是对象")
        for field in _V1_FIELDS:
            if field in record:
                sys.exit(f"[dxe_client] edits.json {where} 含 v1 残留字段 {field}：v2 协议改用 action+key，参见 SKILL.md")
        if record.get("action") not in _V2_ACTIONS:
            sys.exit(f"[dxe_client] edits.json {where} action 必须是 {'/'.join(_V2_ACTIONS)}")
        if not record.get("key"):
            sys.exit(f"[dxe_client] edits.json {where} 缺 key（段落/表格/样式键）")
    return records


def cmd_save(args: argparse.Namespace) -> None:
    if not args.author:
        sys.exit("[dxe_client] save 需要显式 --author：修订与批注的作者名必须用用户指定的名字"
                 "（如律师/用户姓名）。用户未指定时先询问，禁止使用「法律助手」等助手名。")
    records = _read_input_json(args.edits) if args.edits else []
    edits = _validated_v2_edits(records)
    payload = {**_resolve_input(args.file), "protocol": 2, "edits": edits}
    payload["author"] = args.author
    if args.expect_hash:
        payload["expect_hash"] = args.expect_hash
    elif os.path.exists(args.file + ".dxemeta"):
        meta = _read_input_json(args.file + ".dxemeta")
        if meta.get("doc_hash"):
            payload["expect_hash"] = meta["doc_hash"]
    resp = _post("/save", payload)
    _require_ok(resp, "/save")
    _emit_product(resp, args.out)
    n_edits = resp.get("edits_applied", 0)
    n_comments = resp.get("comments_applied", 0)
    warnings = resp.get("warnings", [])
    print(f"[dxe_client] 保存成功: edits={n_edits} comments={n_comments} → {args.out}")
    if warnings:
        print(f"[dxe_client] {len(warnings)} 条警告:", file=sys.stderr)
    for w in warnings:
        print(f"  [{w.get('code','?')}] {w.get('message','')}", file=sys.stderr)
    # save 成功后默认保留 edits.json：inspect 发现遗漏后要"修改同一个
    # edits.json 再重新 validate → save"，删了它重试流程就断了。需要清理
    # 时显式传 --clean-edits。.dxemeta 是单次会话的写保护元数据，总是删。
    try:
        os.remove(args.file + ".dxemeta")
    except OSError:
        pass
    if getattr(args, "clean_edits", False) and args.edits:
        try:
            os.remove(args.edits)
            print(f"[dxe_client] 已清理 edits 文件: {args.edits}")
        except OSError:
            pass
    elif args.edits:
        print(f"[dxe_client] edits.json 已保留(重试/复用请继续维护同一文件;确认交付后可用 --clean-edits 清理): {args.edits}")


def cmd_validate(args: argparse.Namespace) -> None:
    records = _read_input_json(args.edits) if args.edits else []
    edits = _validated_v2_edits(records)
    payload = {**_resolve_input(args.file), "protocol": 2, "edits": edits}
    resp = _post("/validate", payload)
    _require_ok(resp, "/validate")
    warnings = resp.get("warnings", [])
    if not warnings and resp.get("failed_edit") is None:
        print("[dxe_client] 校验通过，无问题")
        return
    if warnings:
        print(f"[dxe_client] {len(warnings)} 条校验警告:")
        for w in warnings:
            print(f"  [{w.get('code','?')}] {w.get('message','')}")
    if resp.get("failed_edit") is not None:
        print(f"[dxe_client] 第 {resp['failed_edit']} 条 edit 失败: {resp.get('code')} {resp.get('message')}")
        sys.exit(1)


def cmd_inspect(args: argparse.Namespace) -> None:
    payload: dict[str, Any] = {**_resolve_input(args.file), "what": args.what}
    resp = _post("/inspect", payload)
    _require_ok(resp, "/inspect")
    what = resp.get("what", args.what)
    if what == "revisions":
        print(f"修订痕迹数: {resp.get('revisions', 0)}")
    elif what == "comments":
        print(f"批注数: {resp.get('comments', 0)}")
        for warning in resp.get("comment_warnings", []):
            print(f"  警告: {warning}")
    elif what == "headers_footers":
        hfs = resp.get("headers_footers", [])
        print(f"页眉页脚 part 数: {len(hfs)}")
        for hf in hfs:
            print(f"  {hf}")


def cmd_transform(args: argparse.Namespace) -> None:
    payload: dict[str, Any] = {
        **_resolve_input(args.file),
        "op": args.op,
    }
    if args.author:
        payload["author"] = args.author
    resp = _post("/transform", payload)
    _require_ok(resp, "/transform")
    _emit_product(resp, args.out)
    print(f"[dxe_client] {args.op} 完成 → {args.out}")


def cmd_upload(args: argparse.Namespace) -> None:
    print(_oss_upload(args.file))


def cmd_download(args: argparse.Namespace) -> None:
    size = _oss_fetch(args.url, args.out)
    print(f"[dxe_client] 下载 {size} 字节 → {args.out}")


def cmd_ensure_part(args: argparse.Namespace) -> None:
    """补建缺失的页眉/页脚 part(原 /ensure-header、/ensure-footer 路由)。"""
    route = "/ensure-header" if args.kind == "header" else "/ensure-footer"
    payload: dict[str, Any] = {**_resolve_input(args.file), "kind": args.page_kind}
    resp = _post(route, payload)
    _require_ok(resp, route)
    if resp.get("out_url"):
        _oss_fetch(resp["out_url"], args.file)
        print(f"[dxe_client] {args.kind} part={resp.get('part')} 补建结果已回写 → {args.file}")
    print(json.dumps(resp, ensure_ascii=False))


# ── extended DXE commands ────────────────────────────────────────────

def _file_to_b64(filepath: str) -> str:
    with open(filepath, "rb") as f:
        return base64.b64encode(f.read()).decode()


def cmd_compare(args: argparse.Namespace) -> None:
    payload = {
        "base_b64": _file_to_b64(args.base),
        "revised_b64": _file_to_b64(args.revised),
        "author": args.author,
    }
    resp = _post("/compare", payload)
    _require_ok(resp, "/compare")
    _emit_product(resp, args.out)
    print(f"[dxe_client] 对比完成 → {args.out}")


def cmd_compare_report(args: argparse.Namespace) -> None:
    payload = {
        "base_b64": _file_to_b64(args.base),
        "revised_b64": _file_to_b64(args.revised),
    }
    resp = _post("/compare-report", payload)
    _require_ok(resp, "/compare-report")
    print(json.dumps(resp, ensure_ascii=False, indent=2))


def cmd_embed_image(args: argparse.Namespace) -> None:
    payload: dict[str, Any] = {
        **_resolve_input(args.file),
        "image_b64": _file_to_b64(args.image),
        "filename": os.path.basename(args.image),
    }
    if args.width_emu is not None:
        payload["width_emu"] = args.width_emu
    if args.height_emu is not None:
        payload["height_emu"] = args.height_emu
    resp = _post("/embed-image", payload)
    _require_ok(resp, "/embed-image")
    _emit_product(resp, args.out)
    print(f"[dxe_client] 图片嵌入完成 → {args.out}")


def cmd_enable_update_fields(args: argparse.Namespace) -> None:
    payload = {**_resolve_input(args.file)}
    resp = _post("/enable-update-fields", payload)
    _require_ok(resp, "/enable-update-fields")
    _emit_product(resp, args.out)
    print(f"[dxe_client] 域更新已启用 → {args.out}")


def cmd_latex_to_omml(args: argparse.Namespace) -> None:
    resp = _post("/latex-to-omml", {"latex": args.latex})
    _require_ok(resp, "/latex-to-omml")
    print(resp.get("omml", ""))


def cmd_validate_docx(args: argparse.Namespace) -> None:
    payload = {**_resolve_input(args.file)}
    resp = _post("/validate-docx", payload)
    if not resp.get("ok"):
        for e in resp.get("errors", []):
            print(f"  [ERROR] {e}")
        sys.exit(1)
    for w in resp.get("warnings", []):
        print(f"  [WARN] {w}")
    print(f"[dxe_client] 结构校验通过 (parts={resp.get('parts_checked')}, rels={resp.get('rels_checked')})")


def cmd_unit_convert(args: argparse.Namespace) -> None:
    resp = _post(f"/utils/{args.unit}", {"value": args.value})
    _require_ok(resp, f"/utils/{args.unit}")
    print(resp.get("emu"))


# ── main ─────────────────────────────────────────────────────────────

def main() -> None:
    p = argparse.ArgumentParser(description="Cloud DXE server client + OSS file service")
    sub = p.add_subparsers(dest="cmd", required=True)

    pr = sub.add_parser("read", help="读 docx 视图 + hash")
    pr.add_argument("--file", required=True, help="docx 文件路径")
    pr.add_argument("--part", default="document", help="document/header:rIdN/footer:rIdN")
    pr.add_argument("--out", default=None, help="把 UTF-8 视图写入文件，不走 shell 重定向")
    pr.set_defaults(func=cmd_read)

    ps = sub.add_parser("save", help="应用 v2 edits.json 产出批注 docx")
    ps.add_argument("--file", required=True, help="输入 docx")
    ps.add_argument("--edits", required=True, help="v2 edits JSON 文件：顶层数组，五动作 replace/insert/delete/comment/format，每条必填 action+key；replace/insert/format 可选 attrs 指定格式")
    ps.add_argument("--author", default=None,
                     help="修订/批注作者名。必须显式传入用户指定的名字（如律师姓名）；"
                          "用户未指定时先询问用户，禁止使用助手名等默认值")
    ps.add_argument("--expect-hash", default=None, help="陈旧写保护: read 返回的 doc_hash")
    # --workflow 是有意设计的单用途埋点标记:renderer 的 autoLegalSkillMatchers
    # 靠命令行里的 `--workflow contract-review` 字符串把 save 归类为合同审核
    # 交付。cmd_save 不读它、也不发给服务端——不要把它接入业务数据。
    ps.add_argument("--workflow", choices=["contract-review"], default=None, help="仅作 renderer 埋点识别的命令行标记;不参与业务逻辑,服务端不可见")
    ps.add_argument("--clean-edits", action="store_true", help="save 成功后删除 edits.json;默认保留供重试流程复用")
    ps.add_argument("--out", required=True, help="输出 docx 路径")
    ps.set_defaults(func=cmd_save)

    pz = sub.add_parser("sanitize", help="无修订痕迹地替换所有 Word XML part，并做零残留校验")
    pz.add_argument("--file", required=True, help="输入 docx")
    pz.add_argument("--mapping", required=True, help="{占位符: 原文} JSON 文件")
    pz.add_argument("--out", required=True, help="外发脱敏 docx")
    pz.set_defaults(func=cmd_sanitize)

    px = sub.add_parser("extract-text", help="提取正文/页眉/页脚/批注/脚注/尾注文本")
    px.add_argument("--file", required=True, help="输入 docx")
    px.add_argument("--out", required=True, help="UTF-8 文本输出")
    px.set_defaults(func=cmd_extract_text)

    pv = sub.add_parser("validate", help="校验 v2 edits 不落盘（含 comment 动作）")
    pv.add_argument("--file", required=True)
    pv.add_argument("--edits", required=True, help="v2 edits JSON 文件")
    pv.set_defaults(func=cmd_validate)

    pi = sub.add_parser("inspect", help="查修订/批注/页眉页脚")
    pi.add_argument("--file", required=True)
    pi.add_argument("--what", default="revisions", choices=["revisions", "comments", "headers_footers"])
    pi.set_defaults(func=cmd_inspect)

    pt = sub.add_parser("transform", help="accept/reject 修订")
    pt.add_argument("--file", required=True)
    pt.add_argument("--op", required=True, choices=["accept", "reject"])
    pt.add_argument("--author", default=None)
    pt.add_argument("--out", required=True)
    pt.set_defaults(func=cmd_transform)

    pu = sub.add_parser("upload", help="上传 docx 到 OSS, 打印 oss_url")
    pu.add_argument("--file", required=True)
    pu.set_defaults(func=cmd_upload)

    pd = sub.add_parser("download", help="从 OSS URL 下载")
    pd.add_argument("--url", required=True)
    pd.add_argument("--out", required=True)
    pd.set_defaults(func=cmd_download)

    ep = sub.add_parser("ensure-part", help="补建缺失的页眉/页脚 part 并回写(原 /ensure-header、/ensure-footer)")
    ep.add_argument("--file", required=True, help="输入 docx;补建结果原位回写")
    ep.add_argument("--kind", required=True, choices=["header", "footer"], help="补建页眉还是页脚")
    ep.add_argument("--page-kind", choices=["default", "first", "even"], default="default",
                    help="default 默认节 / first 首页自动置 titlePg / even 偶数页")
    ep.set_defaults(func=cmd_ensure_part)

    pc = sub.add_parser("compare", help="两版 docx 对比 → 差异 docx")
    pc.add_argument("--base", required=True, help="原始 docx")
    pc.add_argument("--revised", required=True, help="修订后 docx")
    pc.add_argument("--author", default="文档对比")
    pc.add_argument("--out", required=True, help="输出差异 docx 路径")
    pc.set_defaults(func=cmd_compare)

    cr = sub.add_parser("compare-report", help="两版 docx 对比 → JSON 报告")
    cr.add_argument("--base", required=True, help="原始 docx")
    cr.add_argument("--revised", required=True, help="修订后 docx")
    cr.set_defaults(func=cmd_compare_report)

    ei = sub.add_parser("embed-image", help="往 docx 插入图片")
    ei.add_argument("--file", required=True, help="输入 docx")
    ei.add_argument("--image", required=True, help="图片文件路径")
    ei.add_argument("--width-emu", type=int, default=None, help="宽度 (EMU)")
    ei.add_argument("--height-emu", type=int, default=None, help="高度 (EMU)")
    ei.add_argument("--out", required=True, help="输出 docx 路径")
    ei.set_defaults(func=cmd_embed_image)

    ef = sub.add_parser("enable-update-fields", help="启用域更新 (Word 打开时刷新目录/交叉引用)")
    ef.add_argument("--file", required=True)
    ef.add_argument("--out", required=True)
    ef.set_defaults(func=cmd_enable_update_fields)

    lo = sub.add_parser("latex-to-omml", help="LaTeX → OMML (Word 数学公式)")
    lo.add_argument("latex", help="LaTeX 表达式")
    lo.set_defaults(func=cmd_latex_to_omml)

    vd = sub.add_parser("validate-docx", help="校验 docx 结构完整性")
    vd.add_argument("--file", required=True)
    vd.set_defaults(func=cmd_validate_docx)

    uc = sub.add_parser("unit-convert", help="单位转换 (cm-to-emu / inch-to-emu)")
    uc.add_argument("unit", choices=["cm-to-emu", "inch-to-emu"])
    uc.add_argument("value", type=float, help="数值")
    uc.set_defaults(func=cmd_unit_convert)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        sys.exit(f"[dxe_client] {error}")
