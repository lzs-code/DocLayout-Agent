import os
import re
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
NSMAP = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

# 候选标题的识别模式
_TITLE_PATTERNS = [
    re.compile(r'^第[一二三四五六七八九十百千万\d]+章'),          # 第X章
    re.compile(r'^[一二三四五六七八九十]+[、，]'),                # 中文数字+顿号
    re.compile(r'^\d+(\.\d+)*\s'),                             # 阿拉伯数字+点号（如 1.1 或 2.）
    re.compile(r'^(摘要|Abstract|目录|参考文献|致谢|前言|绪论|附录|结语|后记|关键词|引言)'),  # 关键词
]


def _is_candidate_title(text: str) -> bool:
    """判断段落文本是否匹配候选标题模式"""
    stripped = text.strip()
    if not stripped:
        return False
    for pat in _TITLE_PATTERNS:
        if pat.match(stripped):
            return True
    return False


def analyze_docx(docx_path: str, skip_empty: bool = True) -> str:
    """
    分析 Word 文档的段落格式信息。

    参数:
        docx_path: Word 文档 (.docx) 的文件路径
        skip_empty: 是否跳过空段落，默认 True

    返回:
        一个格式化的字符串报告，包含每个段落的格式信息。
    """
    if not os.path.exists(docx_path):
        return f"错误：文件 {docx_path} 不存在"

    doc = Document(docx_path)

    alignment_map = {
        WD_ALIGN_PARAGRAPH.LEFT: "左对齐",
        WD_ALIGN_PARAGRAPH.CENTER: "居中",
        WD_ALIGN_PARAGRAPH.RIGHT: "右对齐",
        WD_ALIGN_PARAGRAPH.JUSTIFY: "两端对齐",
    }

    report_parts = []
    skipped_count = 0
    current_section = "文档开头"

    for i, para in enumerate(doc.paragraphs, start=1):
        text = para.text

        # --- 跳过空段落 ---
        if skip_empty and not text.strip():
            skipped_count += 1
            continue

        # --- 文本预览 ---
        stripped = text.strip()
        if stripped:
            preview = stripped[:20]
        else:
            preview = "[空段落]"

        # --- 字体信息（取第一个 run） ---
        if para.runs:
            first_run = para.runs[0]
            font_name = first_run.font.name or "未指定"
            if first_run.font.size:
                font_size = f"{first_run.font.size / 12700:.1f}磅"
            else:
                font_size = "未指定"
            bold = first_run.font.bold
            if bold is True:
                is_bold = "是"
            elif bold is False:
                is_bold = "否"
            else:
                is_bold = "继承"
        else:
            font_name = "无run"
            font_size = "无run"
            is_bold = "无run"

        # --- 对齐方式 ---
        alignment = para.alignment
        alignment_str = alignment_map.get(alignment, "未指定") if alignment is not None else "未指定"

        # --- 行距 ---
        line_spacing = para.paragraph_format.line_spacing
        if line_spacing is not None:
            if isinstance(line_spacing, float):
                line_spacing_str = f"{line_spacing:.1f}倍行距"
            else:
                line_spacing_str = f"{line_spacing / 12700:.1f}磅"
        else:
            line_spacing_str = "未指定"

        # --- 首行缩进 ---
        first_line_indent = para.paragraph_format.first_line_indent
        if first_line_indent is not None:
            emu_val = int(first_line_indent)
            if emu_val == 0:
                indent_str = "无"
            elif emu_val % 360000 == 0:
                indent_str = f"{emu_val / 360000:.2f}厘米"
            else:
                indent_str = f"{emu_val / 12700:.1f}磅"
        else:
            indent_str = "未指定"

        # --- 大纲级别（从 XML 中读取） ---
        pPr = para._element.find('w:pPr', NSMAP)
        if pPr is not None:
            outline_lvl_elem = pPr.find('w:outlineLvl', NSMAP)
            if outline_lvl_elem is not None:
                val = outline_lvl_elem.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val')
                outline_level = int(val) if val is not None else 0
            else:
                outline_level = 0
        else:
            outline_level = 0

        if outline_level == 0:
            outline_str = "正文"
        else:
            outline_str = f"{outline_level}级标题"

        # --- 候选标题识别 ---
        is_candidate = _is_candidate_title(stripped) if stripped else False

        # --- 确定所在章节 ---
        section = current_section

        # 如果当前段落是候选标题，更新 current_section 供后续段落使用
        if is_candidate:
            current_section = stripped[:50]

        # --- 组装第一行 ---
        first_line = f"段落 {i}"
        if outline_level > 0:
            first_line += f" [{outline_str}]"
        if is_candidate:
            first_line += " [候选标题]"
        first_line += f"：{stripped[:30] if stripped else '[空段落]'}"

        # --- 组装段落信息 ---
        para_info = (
            f"{first_line}\n"
            f"  所在章节：{section}\n"
            f"  文本预览: {preview}\n"
            f"  字体: {font_name} | 字号: {font_size} | 加粗: {is_bold}\n"
            f"  对齐方式: {alignment_str}\n"
            f"  行距: {line_spacing_str}\n"
            f"  首行缩进: {indent_str}\n"
            f"  大纲级别: {outline_str}"
        )
        report_parts.append(para_info)

    # --- 组装报告头 ---
    header = ""
    if skip_empty and skipped_count > 0:
        header = f"已跳过 {skipped_count} 个空段落\n\n"

    return header + "\n\n".join(report_parts)


def modify_docx(
    docx_path: str,
    paragraph_index: int,
    font_name: str | None = None,
    font_size: int | None = None,
    bold: bool | None = None,
    alignment: str | None = None,
    first_line_indent: str | None = None,
) -> str:
    """
    修改 Word 文档中指定段落的格式。

    参数:
        docx_path: Word 文档 (.docx) 的文件路径
        paragraph_index: 段落序号（从 1 开始）
        font_name: 字体名称，None 表示不改
        font_size: 字号（磅值），None 表示不改
        bold: 是否加粗，None 表示不改
        alignment: 对齐方式，可选 "LEFT"/"CENTER"/"RIGHT"/"JUSTIFY"，None 表示不改
        first_line_indent: 首行缩进，如 "2字符" 或 "0.74厘米"，None 表示不改

    返回:
        修改结果字符串。
    """
    from docx.shared import Pt, Cm

    if not os.path.exists(docx_path):
        return f"错误：文件 {docx_path} 不存在"

    doc = Document(docx_path)

    if paragraph_index < 1 or paragraph_index > len(doc.paragraphs):
        return f"错误：段落序号 {paragraph_index} 超出范围（共 {len(doc.paragraphs)} 个段落）"

    para = doc.paragraphs[paragraph_index - 1]
    changes = []

    # --- 对齐方式 ---
    if alignment is not None:
        alignment_map = {
            "LEFT": WD_ALIGN_PARAGRAPH.LEFT,
            "CENTER": WD_ALIGN_PARAGRAPH.CENTER,
            "RIGHT": WD_ALIGN_PARAGRAPH.RIGHT,
            "JUSTIFY": WD_ALIGN_PARAGRAPH.JUSTIFY,
        }
        key = alignment.upper()
        if key in alignment_map:
            para.alignment = alignment_map[key]
            align_names = {"LEFT": "左对齐", "CENTER": "居中", "RIGHT": "右对齐", "JUSTIFY": "两端对齐"}
            changes.append(align_names[key])
        else:
            return f"错误：无效的对齐方式 '{alignment}'，可选值：LEFT/CENTER/RIGHT/JUSTIFY"

    # --- 首行缩进 ---
    if first_line_indent is not None:
        indent_str = first_line_indent.strip()
        if indent_str.endswith("厘米"):
            try:
                cm_val = float(indent_str[:-2].strip())
                para.paragraph_format.first_line_indent = Cm(cm_val)
                changes.append(f"首行缩进{indent_str}")
            except ValueError:
                return f"错误：无法解析首行缩进值 '{first_line_indent}'"
        elif indent_str.endswith("字符"):
            try:
                char_val = float(indent_str[:-2].strip())
                # 字符缩进需要通过 XML 设置 firstLineChars
                pPr = para._element.find('w:pPr', NSMAP)
                if pPr is None:
                    from lxml import etree
                    pPr = etree.SubElement(
                        para._element,
                        '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pPr',
                    )
                ind_elem = pPr.find('w:ind', NSMAP)
                if ind_elem is None:
                    from lxml import etree
                    ind_elem = etree.SubElement(
                        pPr,
                        '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}ind',
                    )
                # 移除可能存在的 firstLine 属性，避免冲突
                fl_attr = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}firstLine'
                if fl_attr in ind_elem.attrib:
                    del ind_elem.attrib[fl_attr]
                # firstLineChars 单位为 1/100 字符
                ind_elem.set(
                    '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}firstLineChars',
                    str(int(char_val * 100)),
                )
                changes.append(f"首行缩进{indent_str}")
            except ValueError:
                return f"错误：无法解析首行缩进值 '{first_line_indent}'"
        else:
            return f"错误：首行缩进格式不正确，需要以'厘米'或'字符'结尾，实际值：'{first_line_indent}'"

    # --- 字体相关修改 ---
    if font_name is not None or font_size is not None or bold is not None:
        if not para.runs:
            para.add_run("")

        for run in para.runs:
            if font_name is not None:
                # 确保 rPr 和 rFonts 元素存在，然后设置所有字体属性
                rPr = run._element.find('w:rPr', NSMAP)
                if rPr is None:
                    from lxml import etree
                    rPr = etree.SubElement(
                        run._element,
                        '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr',
                    )
                rFonts = rPr.find('w:rFonts', NSMAP)
                if rFonts is None:
                    from lxml import etree
                    rFonts = etree.SubElement(
                        rPr,
                        '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts',
                    )
                # 设置西文、中文、高ANSI、复杂脚本四种字体
                for attr in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
                    rFonts.set(
                        f'{{http://schemas.openxmlformats.org/wordprocessingml/2006/main}}{attr}',
                        font_name,
                    )
            if font_size is not None:
                run.font.size = Pt(font_size)
            if bold is not None:
                run.font.bold = bold

        if font_name is not None:
            changes.append(f"字体改为{font_name}")
        if font_size is not None:
            changes.append(f"字号改为{font_size}磅")
        if bold is True:
            changes.append("加粗")
        elif bold is False:
            changes.append("取消加粗")

    # --- 保存 ---
    doc.save(docx_path)

    if not changes:
        return f"第 {paragraph_index} 段未做任何修改"

    return f"已修改第 {paragraph_index} 段：{'，'.join(changes)}"


# ========== 格式规范库 ==========
_FORMATTING_RULES = {
    "thesis": {
        "论文题目":   "黑体, 二号, 加粗, 居中",
        "一级标题":   "黑体, 三号, 加粗, 居中",
        "二级标题":   "黑体, 四号, 加粗, 左对齐",
        "三级标题":   "黑体, 小四, 加粗, 左对齐",
        "正文":       "宋体, 小四, 两端对齐, 首行缩进2字符, 1.5倍行距",
        "摘要标题":   "黑体, 三号, 加粗, 居中",
        "摘要正文":   "宋体, 小四, 两端对齐",
        "关键词":     "宋体, 小四",
        "目录标题":   "黑体, 三号, 加粗, 居中",
        "参考文献":   "宋体, 五号, 两端对齐",
        "致谢标题":   "黑体, 三号, 加粗, 居中",
        "致谢正文":   "宋体, 小四, 两端对齐",
        "附录标题":   "黑体, 三号, 加粗, 居中",
        "页眉":       "宋体, 小五, 居中",
        "页码":       "Times New Roman, 小五",
    },
    "general": {
        "一级标题":   "黑体, 三号, 加粗, 居中",
        "二级标题":   "黑体, 四号, 加粗, 左对齐",
        "三级标题":   "黑体, 小四, 加粗, 左对齐",
        "正文":       "宋体, 小四, 两端对齐, 首行缩进2字符, 1.5倍行距",
        "摘要标题":   "黑体, 三号, 加粗, 居中",
        "摘要正文":   "宋体, 小四, 两端对齐",
        "关键词":     "宋体, 小四",
        "目录标题":   "黑体, 三号, 加粗, 居中",
        "参考文献":   "宋体, 五号, 两端对齐",
        "页眉":       "宋体, 小五, 居中",
        "页码":       "Times New Roman, 小五",
    },
}


def lookup_formatting_rules(rule_type: str, item: str) -> str:
    """
    查询格式规范，返回指定项目的排版规则文本。

    参数:
        rule_type: 规范类型，可选 "thesis"（大连理工学位论文规范）或 "general"（通用规范）
        item: 格式项目名称，如 "一级标题"、"正文"、"摘要标题" 等

    返回:
        格式规则文本，如 "黑体, 三号, 加粗, 居中"；查不到时返回 "未找到该规则"
    """
    rules = _FORMATTING_RULES.get(rule_type)
    if rules is None:
        return f"未找到该规则（未知的规范类型 '{rule_type}'，可选：thesis / general）"
    result = rules.get(item)
    if result is None:
        return f"未找到该规则（规范 '{rule_type}' 中没有项目 '{item}'）"
    return result
