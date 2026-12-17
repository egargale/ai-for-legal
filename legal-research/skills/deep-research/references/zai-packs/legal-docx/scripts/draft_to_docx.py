#!/usr/bin/env python3
"""Render an approved Markdown legal work product as a new DOCX.

The input JSON supplies the title, optional parties, complete Markdown body,
document language, and a disclaimer already localized to the user's language.
It supports new agreements, memoranda, reports, and cited tables. Existing DOCX
files that require redlines or comments must be revised through docx-revisor
instead of this renderer.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from docx_runtime import ensure_dependencies

ensure_dependencies(["docx", "lxml", "typing_extensions"])

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Pt, RGBColor, Twips


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


configure_utf8_stdio()


# ────────────────────────────────────────────────────────────
# 常量(与 JS 版对齐,JS 用半磅,这里换算成磅)
# ────────────────────────────────────────────────────────────
FONT_CN = "仿宋"
FONT_EN = "Times New Roman"
FONT_JA = "Yu Mincho"

# JS 中 size 单位是半磅(half-points),这里直接用磅
SIZE_TITLE_PT = 18   # 36 / 2
SIZE_H1_PT = 15      # 30 / 2
SIZE_H2_PT = 14      # 28 / 2
SIZE_BODY_PT = 12    # 24 / 2
SIZE_SMALL_PT = 10.5 # 21 / 2

# JS LINE_SPACING = 360 (line in 1/240ths of a line → 1.5 倍)
LINE_SPACING = 1.5

COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_GREY_TEXT = RGBColor(0x99, 0x99, 0x99)        # 占位符/免责声明
COLOR_DARK_GREY = RGBColor(0x66, 0x66, 0x66)        # 「以下无正文」
COLOR_HEADER_BG_HEX = "E8EDF3"                       # 表头底色
DISCLAIMER_STYLE_ID = "AutoLegalDisclaimer"

# JS 用 DXA(twentieths of a point);1 cm ≈ 567 twip
PAGE_MARGIN_TWIP = 1440          # 1 英寸 = 2.54 cm
LIST_INDENT_BASE_TWIP = 480      # 与 JS 一致
LIST_INDENT_STEP_TWIP = 360


# ────────────────────────────────────────────────────────────
# 工具:行内格式解析(**加粗** / [____] / Markdown links)
# ────────────────────────────────────────────────────────────
_BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
_INLINE_TOKEN_RE = re.compile(
    r"(\[____\])|(\[([^\]\r\n]+)\]\((https?://[^\s)]+)\))",
    re.IGNORECASE,
)


def _east_asia_font(language: str) -> str:
    """按文档语言选择 East Asia 字体，避免海外模板固定落到中文字体。"""
    normalized = language.strip().lower()
    if normalized.startswith("zh"):
        return FONT_CN
    if normalized.startswith("ja"):
        return FONT_JA
    return FONT_EN


def _add_run(paragraph, text: str, *, bold: bool = False, size_pt: float = SIZE_BODY_PT,
             color: RGBColor = COLOR_BLACK, italic: bool = False, language: str = "en"):
    """向段落追加一个文字 run,统一处理西文/East Asia 字体、字号与颜色。"""
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    # Word 把 East Asia 字体作为独立槽位。这里必须跟随文档语言，不能让英文或日文
    # 合同继承国内模板的仿宋；同时保留 zh 文档的既有排版结果。
    run.font.name = FONT_EN
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), FONT_EN)
    rFonts.set(qn("w:hAnsi"), FONT_EN)
    rFonts.set(qn("w:eastAsia"), _east_asia_font(language))
    return run


def _add_hyperlink(paragraph, label: str, url: str, *, bold: bool,
                   size_pt: float, language: str):
    """Append a clickable external OOXML hyperlink without losing font settings."""
    relationship_id = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)

    run = _add_run(paragraph, label, bold=bold, size_pt=size_pt, language=language)
    run.font.color.rgb = RGBColor(0x05, 0x63, 0xC1)
    run.font.underline = True
    paragraph._p.remove(run._element)
    hyperlink.append(run._element)
    paragraph._p.append(hyperlink)


def _emit_inline_tokens(paragraph, text: str, *, bold: bool,
                        base_size_pt: float, base_color: RGBColor, language: str):
    """Render plain text, placeholders, and safe HTTP(S) Markdown links."""
    last = 0
    for m in _INLINE_TOKEN_RE.finditer(text):
        if m.start() > last:
            _add_run(paragraph, text[last:m.start()], bold=bold,
                     size_pt=base_size_pt, color=base_color, language=language)
        if m.group(1) is not None:
            _add_run(paragraph, "________", bold=bold,
                     size_pt=base_size_pt, color=COLOR_GREY_TEXT, language=language)
        else:
            _add_hyperlink(paragraph, m.group(3), m.group(4), bold=bold,
                           size_pt=base_size_pt, language=language)
        last = m.end()
    if last < len(text):
        _add_run(paragraph, text[last:], bold=bold,
                 size_pt=base_size_pt, color=base_color, language=language)


def render_inline(paragraph, text: str, *, base_size_pt: float = SIZE_BODY_PT,
                  base_color: RGBColor = COLOR_BLACK, language: str = "en"):
    """Render bold text, placeholders, and clickable HTTP(S) Markdown links.

    Bold spans are split first, then each span is tokenized so links and
    placeholders remain functional inside bold text as well as normal text.
    """
    last = 0
    for m in _BOLD_RE.finditer(text):
        if m.start() > last:
            _emit_inline_tokens(paragraph, text[last:m.start()], bold=False,
                                base_size_pt=base_size_pt, base_color=base_color,
                                language=language)
        _emit_inline_tokens(paragraph, m.group(1), bold=True,
                            base_size_pt=base_size_pt, base_color=base_color,
                            language=language)
        last = m.end()
    if last < len(text):
        _emit_inline_tokens(paragraph, text[last:], bold=False,
                            base_size_pt=base_size_pt, base_color=base_color,
                            language=language)
    if not text:
        # 空行也要有 run,保证段落正常显示
        _add_run(paragraph, "", size_pt=base_size_pt, language=language)


# ────────────────────────────────────────────────────────────
# 工具:段落空间/对齐设置
# ────────────────────────────────────────────────────────────
def _set_paragraph_format(p, *, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
                          space_before_pt: float = 0,
                          space_after_pt: float = 0,
                          line_spacing: float = LINE_SPACING,
                          indent_left_twip: int = 0):
    p.alignment = alignment
    pf = p.paragraph_format
    pf.space_before = Pt(space_before_pt)
    pf.space_after = Pt(space_after_pt)
    pf.line_spacing = line_spacing
    if indent_left_twip:
        pf.left_indent = Twips(indent_left_twip)


# ────────────────────────────────────────────────────────────
# Markdown 解析
# ────────────────────────────────────────────────────────────
def _is_table_line(line: str) -> bool:
    return line.strip().startswith("|")


def _parse_markdown_table(doc, lines, start_idx: int, language: str) -> int:
    """解析从 start_idx 起的 markdown 表格;返回结束行(不含)。

    与 JS 版规则一致:表头有底色、首行作 header、单元格均分宽度。
    """
    rows = []
    i = start_idx
    while i < len(lines) and _is_table_line(lines[i]):
        line = lines[i].strip()
        # 跳过分隔行 |---|---|
        if re.match(r"^\|[\s\-:|]+\|$", line):
            i += 1
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]
        rows.append(cells)
        i += 1

    if not rows:
        return start_idx

    is_first_row_header = len(rows) > 1
    col_count = max(len(r) for r in rows)
    # JS 表格总宽 9360 DXA ≈ A4 内容区
    col_width_twip = 9360 // col_count

    table = doc.add_table(rows=len(rows), cols=col_count)
    table.autofit = False
    for col_idx in range(col_count):
        for row_idx in range(len(rows)):
            table.cell(row_idx, col_idx).width = Twips(col_width_twip)

    for row_idx, row in enumerate(rows):
        is_header = is_first_row_header and row_idx == 0
        for col_idx in range(col_count):
            cell = table.cell(row_idx, col_idx)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell_text = row[col_idx] if col_idx < len(row) else ""
            # 清掉默认空段落,重新写
            p = cell.paragraphs[0]
            p.text = ""
            _set_paragraph_format(p,
                alignment=WD_ALIGN_PARAGRAPH.CENTER if is_header else WD_ALIGN_PARAGRAPH.LEFT)
            render_inline(p, cell_text, language=language)
            if is_header:
                _shade_cell(cell, COLOR_HEADER_BG_HEX)

    _add_table_borders(table)
    return i


def _shade_cell(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _add_table_borders(table):
    """给所有单元格加 1pt 灰色细边框。"""
    tbl = table._tbl
    tblPr = tbl.find(qn("w:tblPr"))
    if tblPr is None:
        tblPr = OxmlElement("w:tblPr")
        tbl.insert(0, tblPr)
    tblBorders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{edge}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")          # 1/2 pt → 4 当量
        b.set(qn("w:color"), "BBBBBB")
        tblBorders.append(b)
    tblPr.append(tblBorders)


def _get_indent_level(line: str) -> int:
    leading = len(line) - len(line.lstrip())
    return leading // 2


def parse_markdown(doc, content: str, language: str):
    """直接把段落追加到 doc 中,顺序与原文一致。"""
    lines = content.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # 空行
        if stripped == "":
            i += 1
            continue
        # 分隔线
        if re.match(r"^---+$", stripped):
            i += 1
            continue

        # 表格
        if _is_table_line(stripped):
            new_i = _parse_markdown_table(doc, lines, i, language)
            if new_i != i:
                i = new_i
                continue

        # 一级标题 → 合同标题
        if re.match(r"^# [^#]", stripped):
            text = stripped[2:].strip()
            p = doc.add_paragraph()
            _set_paragraph_format(p, alignment=WD_ALIGN_PARAGRAPH.CENTER,
                                  space_before_pt=20, space_after_pt=15)
            _add_run(p, text, bold=True, size_pt=SIZE_TITLE_PT, language=language)
            i += 1
            continue

        # 二级标题
        if re.match(r"^## [^#]", stripped):
            text = stripped[3:].strip()
            p = doc.add_paragraph()
            _set_paragraph_format(p, alignment=WD_ALIGN_PARAGRAPH.LEFT,
                                  space_before_pt=15, space_after_pt=10)
            _add_run(p, text, bold=True, size_pt=SIZE_H1_PT, language=language)
            i += 1
            continue

        # 三级标题
        if re.match(r"^### [^#]", stripped):
            text = stripped[4:].strip()
            p = doc.add_paragraph()
            _set_paragraph_format(p, alignment=WD_ALIGN_PARAGRAPH.LEFT,
                                  space_before_pt=10, space_after_pt=5)
            _add_run(p, text, bold=True, size_pt=SIZE_H2_PT, language=language)
            i += 1
            continue

        # 四级标题(同正文字号,加粗)
        if re.match(r"^#### [^#]", stripped):
            text = stripped[5:].strip()
            p = doc.add_paragraph()
            _set_paragraph_format(p, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
                                  space_before_pt=8, space_after_pt=4)
            _add_run(p, text, bold=True, language=language)
            i += 1
            continue

        # 有序列表(支持缩进嵌套)
        if re.match(r"^\s*\d+[.)]\s", line):
            level = _get_indent_level(line)
            p = doc.add_paragraph()
            _set_paragraph_format(p, space_before_pt=3,
                                  indent_left_twip=LIST_INDENT_BASE_TWIP + level * LIST_INDENT_STEP_TWIP)
            render_inline(p, stripped, language=language)
            i += 1
            continue

        # 无序列表
        if re.match(r"^\s*[-*]\s", line):
            level = _get_indent_level(line)
            text = re.sub(r"^[-*]\s", "", stripped)
            p = doc.add_paragraph()
            _set_paragraph_format(p, space_before_pt=3,
                                  indent_left_twip=LIST_INDENT_BASE_TWIP + level * LIST_INDENT_STEP_TWIP)
            render_inline(p, text, language=language)
            i += 1
            continue

        # 普通段落
        p = doc.add_paragraph()
        _set_paragraph_format(p, space_before_pt=3)
        render_inline(p, stripped, language=language)
        i += 1


# ────────────────────────────────────────────────────────────
# 签字盖章区域(content 里没有时自动补)
# ────────────────────────────────────────────────────────────
_SIGNATURE_PATTERNS = [
    # 章节标题里点名"签字盖章/签章"——这是独立的签署区块
    re.compile(r"^#{1,3}\s*.*签字.*盖章", re.MULTILINE),
    re.compile(r"^#{1,3}\s*.*签章", re.MULTILINE),
    # 签署栏特征:"(签字/盖章)" 带括号,或 "签字盖章:" 后跟冒号(签名行)。
    # 不匹配正文句子中的"签字盖章"(如"自双方签字盖章之日起生效"——这是生效条款,不是签署区)。
    re.compile(r"[（(]\s*签字\s*[/／]?\s*盖章\s*[）)]"),
    re.compile(r"签字\s*[/／]?\s*盖章\s*[：:]"),
    re.compile(r"(以下无正文)"),
    # 独立成行的"甲方:""乙方:"(签署栏,行尾无其他内容)
    re.compile(r"^甲方[（(]?[^）)\n]*[）)]?[：:]\s*$", re.MULTILINE),
    re.compile(r"^乙方[（(]?[^）)\n]*[）)]?[：:]\s*$", re.MULTILINE),
    # 海外合同常见签署区。标题和见证语是强信号；By 行限定为独立行，避免正文里的
    # “approved by:” 等普通短语误判为签署页。
    re.compile(r"^#{1,3}\s*(?:signatures?|signature page|execution)\s*$", re.MULTILINE | re.IGNORECASE),
    re.compile(r"^\s*IN WITNESS WHEREOF\b", re.MULTILINE | re.IGNORECASE),
    re.compile(r"^\s*By\s*:\s*(?:\[[^\n]*\]|_{2,}|[^\n]*)$", re.MULTILINE | re.IGNORECASE),
]


def has_signature_section(content: str) -> bool:
    return any(p.search(content) for p in _SIGNATURE_PATTERNS)


def add_signature_block(doc, parties: dict[str, str], language: str = "en"):
    is_zh = language.lower().startswith("zh")
    p = doc.add_paragraph()
    _set_paragraph_format(p, alignment=WD_ALIGN_PARAGRAPH.CENTER,
                          space_before_pt=30, space_after_pt=10)
    _add_run(p, "(No further text)" if not is_zh else "(以下无正文)",
             color=COLOR_DARK_GREY, language=language)

    for role in parties.keys():
        # 间隔空段
        doc.add_paragraph()

        p = doc.add_paragraph()
        _set_paragraph_format(p, space_before_pt=10)
        _add_run(p, f"{role} (signature/seal):" if not is_zh else f"{role}(签字/盖章):",
                 bold=True, language=language)

        doc.add_paragraph()

        p = doc.add_paragraph()
        _set_paragraph_format(p, space_before_pt=5)
        _add_run(p, "Authorized representative:" if not is_zh else "法定代表人/授权代表:",
                 bold=True, language=language)

        doc.add_paragraph()

        p = doc.add_paragraph()
        _set_paragraph_format(p, space_before_pt=5)
        _add_run(p, "Date:" if not is_zh else "日期:    年    月    日",
                 bold=True, language=language)


def add_disclaimer(doc, disclaimer: str, language: str):
    doc.add_paragraph()
    p = doc.add_paragraph()
    try:
        disclaimer_style = doc.styles[DISCLAIMER_STYLE_ID]
    except KeyError:
        disclaimer_style = doc.styles.add_style(DISCLAIMER_STYLE_ID, WD_STYLE_TYPE.PARAGRAPH)
    p.style = disclaimer_style
    _set_paragraph_format(p, space_before_pt=10)
    _add_run(p, disclaimer,
             size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, italic=True, language=language)


# ────────────────────────────────────────────────────────────
# 页眉/页脚
# ────────────────────────────────────────────────────────────
def setup_header_footer(doc, title: str, language: str):
    section = doc.sections[0]
    section.top_margin = Twips(PAGE_MARGIN_TWIP)
    section.right_margin = Twips(PAGE_MARGIN_TWIP)
    section.bottom_margin = Twips(PAGE_MARGIN_TWIP)
    section.left_margin = Twips(PAGE_MARGIN_TWIP)

    # 页眉
    header_p = section.header.paragraphs[0]
    header_p.text = ""
    _set_paragraph_format(header_p, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    _add_run(header_p, title, size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, language=language)

    # 页码是交付物正文的一部分，必须跟随文档语言；默认使用英语，不能因为能力源自国内
    # DOCX 工具链就在所有海外法域输出中文页码。
    footer_p = section.footer.paragraphs[0]
    footer_p.text = ""
    _set_paragraph_format(footer_p, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    normalized_language = language.strip().lower()
    if normalized_language.startswith("zh"):
        _add_run(footer_p, "第 ", size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, language=language)
        _append_page_field(footer_p, "PAGE")
        _add_run(footer_p, " 页 / 共 ", size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, language=language)
        _append_page_field(footer_p, "NUMPAGES")
        _add_run(footer_p, " 页", size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, language=language)
    elif normalized_language.startswith("ja"):
        _append_page_field(footer_p, "PAGE")
        _add_run(footer_p, " / ", size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, language=language)
        _append_page_field(footer_p, "NUMPAGES")
        _add_run(footer_p, " ページ", size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, language=language)
    else:
        _add_run(footer_p, "Page ", size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, language=language)
        _append_page_field(footer_p, "PAGE")
        _add_run(footer_p, " of ", size_pt=SIZE_SMALL_PT, color=COLOR_GREY_TEXT, language=language)
        _append_page_field(footer_p, "NUMPAGES")


def _append_page_field(paragraph, field_code: str):
    """在段落里插入 Word 字段(PAGE / NUMPAGES)。"""
    run = paragraph.add_run()
    rPr = run._element.get_or_add_rPr()
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(SIZE_SMALL_PT * 2)))  # half-points
    rPr.append(sz)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "999999")
    rPr.append(color)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run._element.append(fld_begin)

    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = field_code
    run._element.append(instr)

    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run._element.append(fld_sep)

    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._element.append(fld_end)


# ────────────────────────────────────────────────────────────
# 校验
# ────────────────────────────────────────────────────────────
def validate_input(data: dict) -> list[str]:
    if not isinstance(data, dict):
        return ["input must be a JSON object"]
    errors = []
    content = data.get("content")
    if not isinstance(content, str) or content.strip() == "":
        errors.append("content must be a non-empty string")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        errors.append("title must be a non-empty string")
    parties = data.get("parties")
    if parties is not None and not isinstance(parties, dict):
        errors.append("parties must be an object")
    language = data.get("language")
    if not isinstance(language, str) or not language.strip():
        errors.append("language must be a non-empty string")
    elif isinstance(parties, dict) and parties and not language.lower().startswith(("en", "zh")):
        errors.append(
            "parties-based signature generation supports English and Chinese only; "
            "include a localized signature block in content and omit parties for other languages"
        )
    disclaimer = data.get("disclaimer")
    if not isinstance(disclaimer, str) or not disclaimer.strip():
        errors.append("disclaimer must be a non-empty string localized to the document language")
    return errors


# ────────────────────────────────────────────────────────────
# 主流程
# ────────────────────────────────────────────────────────────
def generate(input_path: Path, output_path: Path) -> None:
    try:
        raw = input_path.read_text(encoding="utf-8")
    except OSError as e:
        sys.exit(f"Error: failed to read input file: {e}")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        sys.exit(f"Error: input is not valid JSON: {e}")

    errs = validate_input(data)
    if errs:
        sys.stderr.write("Input validation failed:\n")
        for e in errs:
            sys.stderr.write(f"  - {e}\n")
        sys.exit(1)

    doc = Document()
    language = data["language"].strip()
    setup_header_footer(doc, data.get("title", "Agreement"), language)

    # 默认字号/字体在每个 run 内设置(setup_header_footer 已写页眉页脚)
    parse_markdown(doc, data["content"], language)

    parties = data.get("parties") or {}
    # Built-in signature labels exist only for English and Chinese. Other languages must include
    # a localized signature block in the approved Markdown instead of receiving an English fallback.
    supports_generated_signature = language.lower().startswith(("en", "zh"))
    if not has_signature_section(data["content"]) and parties and supports_generated_signature:
        add_signature_block(doc, parties, language)

    add_disclaimer(doc, data["disclaimer"].strip(), language)

    doc.save(str(output_path))
    print(f"DOCX generated: {output_path}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Render an approved Markdown legal work product as .docx",
    )
    parser.add_argument("input_json", type=Path, help="Input JSON path")
    parser.add_argument("output_docx", type=Path, nargs="?", default=None,
                        help="Output .docx path (defaults to the input stem)")
    args = parser.parse_args(argv)

    output = args.output_docx or args.input_json.with_suffix(".docx")
    generate(args.input_json, output)


if __name__ == "__main__":
    main()
