#!/usr/bin/env python3
"""
build_publish_checklist.py — Publishing_OS v0.1
生成 Excel 人工确认清单和发布链接记录表。

用法:
    python3 build_publish_checklist.py --run-dir <runtime/run_xxx>
"""

import argparse
import datetime
import os
import sys

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False


# ── 样式 ──────────────────────────────────────────────────

HEADER_FONT = Font(name="PingFang SC", size=11, bold=True, color="FFFFFF")
HEADER_FILL = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
HEADER_ALIGNMENT = Alignment(horizontal="center", vertical="center", wrap_text=True)

CELL_FONT = Font(name="PingFang SC", size=10)
CELL_ALIGNMENT = Alignment(vertical="center", wrap_text=True)
CENTER_ALIGNMENT = Alignment(horizontal="center", vertical="center")

THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

UNCHECKED_FILL = PatternFill(start_color="FFF2F2", end_color="FFF2F2", fill_type="solid")
CHECKED_FILL = PatternFill(start_color="F2FFF2", end_color="F2FFF2", fill_type="solid")


# ── 平台数据 ──────────────────────────────────────────────

PLATFORM_LIST = [
    {"name": "知乎", "file": "zhihu.md"},
    {"name": "今日头条", "file": "toutiao.md"},
    {"name": "微博", "file": "weibo.txt"},
    {"name": "B站动态", "file": "bilibili_opus.txt"},
    {"name": "汽车之家", "file": "autohome.md"},
    {"name": "虎扑", "file": "hupu.md"},
    {"name": "Reddit", "file": "reddit.md"},
    {"name": "选车网", "file": "chooseauto.md"},
]


# ── 构建逻辑 ──────────────────────────────────────────────

def build_checklist(run_dir: str) -> tuple:
    """
    生成人工确认清单 Excel
    返回 (checklist_path, urls_path)
    """
    # 列定义
    checklist_headers = [
        "平台", "标题", "草稿文件路径",
        "是否已人工确认", "确认人", "确认时间",
        "是否已发布", "发布链接", "发布时间", "备注",
    ]

    urls_headers = [
        "平台", "标题", "发布链接", "发布时间", "备注",
    ]

    # 列宽
    checklist_widths = [12, 35, 45, 14, 10, 14, 10, 40, 14, 25]
    urls_widths = [12, 35, 45, 14, 25]

    drafts_dir = os.path.join(run_dir, "platform_drafts")

    # ── 构建 Sheet 1: 发布确认清单 ──
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "发布确认清单"

    # 标题行
    ws1.merge_cells("A1:J1")
    title_cell = ws1["A1"]
    title_cell.value = "Publishing_OS — 发布确认清单"
    title_cell.font = Font(name="PingFang SC", size=14, bold=True, color="2F5496")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")

    # 运行信息
    ws1.merge_cells("A2:J2")
    info_cell = ws1["A2"]
    run_name = os.path.basename(run_dir)
    info_cell.value = f"运行时: {run_name}  |  生成时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    info_cell.font = Font(name="PingFang SC", size=9, color="888888")
    info_cell.alignment = Alignment(horizontal="center")

    # 表头
    header_row = 4
    for col_idx, header in enumerate(checklist_headers, 1):
        cell = ws1.cell(row=header_row, column=col_idx, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = HEADER_ALIGNMENT
        cell.border = THIN_BORDER

    # 设置列宽
    for col_idx, width in enumerate(checklist_widths, 1):
        ws1.column_dimensions[get_column_letter(col_idx)].width = width

    # 数据行
    for row_idx, platform in enumerate(PLATFORM_LIST):
        data_row = header_row + 1 + row_idx
        platform_name = platform["name"]
        draft_file = platform["file"]
        draft_path = os.path.join(drafts_dir, draft_file)

        # 尝试从草稿文件提取标题
        title = ""
        if os.path.exists(draft_path):
            with open(draft_path, "r", encoding="utf-8") as f:
                first_line = f.readline().strip()
                if first_line.startswith("# "):
                    title = first_line[2:]

        rel_path = f"platform_drafts/{draft_file}"

        values = [
            platform_name,
            title,
            rel_path,
            "☐",
            "",
            "",
            "☐",
            "",
            "",
            "",
        ]

        for col_idx, value in enumerate(values, 1):
            cell = ws1.cell(row=data_row, column=col_idx, value=value)
            cell.font = CELL_FONT
            cell.border = THIN_BORDER

            if col_idx in (1, 2, 3):
                cell.alignment = CELL_ALIGNMENT
            else:
                cell.alignment = CENTER_ALIGNMENT

        # 未确认行浅红背景
        row_fill = UNCHECKED_FILL if row_idx % 2 == 0 else PatternFill()
        for col_idx in range(1, len(checklist_headers) + 1):
            if row_idx % 2 == 0:
                ws1.cell(row=data_row, column=col_idx).fill = row_fill

    # 冻结窗格
    ws1.freeze_panes = f"A{header_row + 1}"

    # ── 构建 Sheet 2: 发布链接记录 ──
    ws2 = wb.create_sheet("发布链接记录")

    # 标题
    ws2.merge_cells("A1:E1")
    title2 = ws2["A1"]
    title2.value = "Publishing_OS — 发布链接记录"
    title2.font = Font(name="PingFang SC", size=14, bold=True, color="2F5496")
    title2.alignment = Alignment(horizontal="center", vertical="center")

    # 表头
    for col_idx, header in enumerate(urls_headers, 1):
        cell = ws2.cell(row=3, column=col_idx, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = HEADER_ALIGNMENT
        cell.border = THIN_BORDER

    for col_idx, width in enumerate(urls_widths, 1):
        ws2.column_dimensions[get_column_letter(col_idx)].width = width

    # 空白数据行
    for row_idx, platform in enumerate(PLATFORM_LIST):
        data_row = 4 + row_idx
        draft_path = os.path.join(drafts_dir, platform["file"])
        title = ""
        if os.path.exists(draft_path):
            with open(draft_path, "r", encoding="utf-8") as f:
                first_line = f.readline().strip()
                if first_line.startswith("# "):
                    title = first_line[2:]

        values = [platform["name"], title, "", "", ""]
        for col_idx, value in enumerate(values, 1):
            cell = ws2.cell(row=data_row, column=col_idx, value=value)
            cell.font = CELL_FONT
            cell.border = THIN_BORDER
            cell.alignment = CELL_ALIGNMENT

    ws2.freeze_panes = "A4"

    # ── 保存 ──
    xlsx_path = os.path.join(run_dir, "publish_checklist.xlsx")
    wb.save(xlsx_path)
    print(f"✅ 发布确认清单: {xlsx_path}")

    return xlsx_path, xlsx_path  # checklist 和 urls 在同一文件的两个 sheet


def build_run_report(run_dir: str):
    """生成运行摘要"""
    report_path = os.path.join(run_dir, "run_report.md")

    extracted_md = os.path.join(run_dir, "extracted_article.md")
    drafts_dir = os.path.join(run_dir, "platform_drafts")

    # 收集信息
    title = "未知"
    word_count = 0
    if os.path.exists(extracted_md):
        with open(extracted_md, "r", encoding="utf-8") as f:
            content = f.read()
            import re
            # 解析 front matter
            fm = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
            if fm:
                for line in fm.group(1).split("\n"):
                    if line.startswith("title:"):
                        title = line.split(":", 1)[1].strip()
                    elif line.startswith("word_count:"):
                        try:
                            word_count = int(line.split(":", 1)[1].strip())
                        except:
                            pass

    drafts = []
    if os.path.isdir(drafts_dir):
        for f in sorted(os.listdir(drafts_dir)):
            draft_path = os.path.join(drafts_dir, f)
            size = os.path.getsize(draft_path)
            drafts.append({"file": f, "size": size})

    # 生成报告
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        f"# Publishing_OS — 运行报告",
        "",
        f"**运行时间**: {now}",
        f"**运行时 ID**: {os.path.basename(run_dir)}",
        f"**文章标题**: {title}",
        f"**文章字数**: {word_count}",
        f"**生成平台数**: {len(drafts)}",
        "",
        "---",
        "",
        "## 生成文件清单",
        "",
        "| 文件 | 大小 |",
        "|------|------|",
    ]
    for d in drafts:
        lines.append(f"| `platform_drafts/{d['file']}` | {d['size']} B |")

    lines.extend([
        "",
        "---",
        "",
        "## 发布状态",
        "",
        "> 请打开 `publish_checklist.xlsx` 逐项确认。",
        "",
        "| 平台 | 确认 | 发布 |",
        "|------|------|------|",
    ])
    for p in PLATFORM_LIST:
        lines.append(f"| {p['name']} | ☐ | ☐ |")

    lines.extend([
        "",
        "---",
        "",
        "## 安全声明",
        "",
        "- ✅ 未连接互联网",
        "- ✅ 未登录任何平台",
        "- ✅ 未保存任何密码",
        "- ✅ 所有输出为本地文件",
        "- ⚠️ 请人工登录平台后手动发布",
    ])

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✅ 运行报告: {report_path}")
    return report_path


# ── CLI ───────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Publishing_OS: 生成发布确认清单 Excel"
    )
    parser.add_argument(
        "--run-dir",
        required=True,
        help="运行时目录（如 runtime/run_20260707_120000）",
    )
    args = parser.parse_args()

    run_dir = os.path.abspath(args.run_dir)
    if not os.path.isdir(run_dir):
        print(f"❌ 运行时目录不存在: {run_dir}", file=sys.stderr)
        sys.exit(1)

    # 生成清单
    checklist_path, _ = build_checklist(run_dir)

    # 生成运行报告
    report_path = build_run_report(run_dir)

    print(f"\n📁 运行时目录: {run_dir}")
    print(f"📊 确认清单: {checklist_path}")
    print(f"📋 运行报告: {report_path}")
    print(f"\n📝 下一步：打开 publish_checklist.xlsx → 审核各平台文案 → 手动登录发布")


if __name__ == "__main__":
    main()
