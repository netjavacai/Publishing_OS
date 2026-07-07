#!/usr/bin/env python3
"""
extract_docx.py — Publishing_OS v0.1
从 .docx 文件中提取标题、正文、图片占位和图注，输出 structured Markdown。

用法:
    python3 extract_docx.py <input.docx> [--run-dir <runtime_dir>]
"""

import argparse
import datetime
import os
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


# ── 数据模型 ──────────────────────────────────────────────

class ExtractedArticle:
    """提取后的结构化文章"""

    def __init__(self):
        self.title: str = ""
        self.source: str = ""
        self.body_paragraphs: list = []
        self.images: list = []  # [{"index": N, "position": "段落描述", "caption": "图注"}]
        self.word_count: int = 0
        self.extracted_at: str = ""

    @property
    def image_count(self) -> int:
        return len(self.images)


# ── 提取逻辑 ──────────────────────────────────────────────

def extract_from_docx(filepath: str, run_dir: str) -> str:
    """
    从 docx 提取文章，输出 extracted_article.md
    返回输出文件路径
    """
    if not HAS_DOCX:
        raise ImportError("需要 python-docx 库: pip install python-docx")

    doc = Document(filepath)
    article = ExtractedArticle()
    article.source = os.path.basename(filepath)
    article.extracted_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ── 提取标题 ──
    # 策略：docx 属性 title → 第一个 Heading 1 → 文件名
    core_props = doc.core_properties
    if core_props.title:
        article.title = core_props.title.strip()
    else:
        # 尝试第一个 Heading 段落
        for para in doc.paragraphs:
            if para.style.name.startswith("Heading") and para.text.strip():
                article.title = para.text.strip()
                break

    if not article.title:
        article.title = Path(filepath).stem

    # ── 提取正文和图片 ──
    image_index = 0
    prev_para_text = ""
    para_index = 0

    for para in doc.paragraphs:
        para_text = para.text.strip()
        para_index += 1

        # 跳过标题行（已提取过）
        if para_text == article.title:
            continue

        # 跳过空行
        if not para_text:
            prev_para_text = ""
            continue

        # 检测内联图片
        has_image = False
        image_caption = ""
        for run in para.runs:
            if run._element.findall('.//' + '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}drawing'):
                has_image = True
            if run._element.findall('.//' + '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pict'):
                has_image = True

        if has_image:
            image_index += 1
            # 尝试从前后段落推断图注
            caption = ""
            # 检查下一段是否是短文本（可能是图注）
            if prev_para_text and len(prev_para_text) <= 80:
                caption = prev_para_text

            article.images.append({
                "index": image_index,
                "position": f"第{para_index}段",
                "caption": caption,
            })
            # 生成图片占位符
            placeholder = f"\n[图{image_index}: {caption if caption else '建议在此处插入图片'}]\n"
            article.body_paragraphs.append(placeholder)
            prev_para_text = ""
            continue

        article.body_paragraphs.append(para_text)
        prev_para_text = para_text

    # ── 字数统计 ──
    full_text = "".join(article.body_paragraphs)
    # 中文按字符数，英文按空格分词
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', full_text))
    english_words = len(re.findall(r'[a-zA-Z]+', full_text))
    article.word_count = chinese_chars + english_words

    # ── 还检查关系中的图片（非内联） ──
    try:
        for rel in doc.part.rels.values():
            if "image" in rel.reltype:
                image_index += 1
                article.images.append({
                    "index": image_index,
                    "position": "文档附件",
                    "caption": "",
                })
    except Exception:
        pass  # 关系提取失败不影响主流程

    # ── 写入输出文件 ──
    os.makedirs(run_dir, exist_ok=True)
    output_path = os.path.join(run_dir, "extracted_article.md")
    _write_markdown(article, output_path)

    return output_path


def _write_markdown(article: ExtractedArticle, output_path: str):
    """将提取结果写入 Markdown 文件"""
    lines = []
    lines.append("---")
    lines.append(f"title: {article.title}")
    lines.append(f"source: {article.source}")
    lines.append(f"extracted_at: {article.extracted_at}")
    lines.append(f"word_count: {article.word_count}")
    lines.append(f"image_count: {article.image_count}")
    lines.append("---")
    lines.append("")
    lines.append(f"# {article.title}")
    lines.append("")

    # 正文
    for para in article.body_paragraphs:
        lines.append(para)
        lines.append("")

    # 图片清单
    if article.images:
        lines.append("---")
        lines.append("")
        lines.append("## 图片清单")
        lines.append("")
        lines.append("| # | 位置 | 建议图注 |")
        lines.append("|---|------|----------|")
        for img in article.images:
            caption = img["caption"] if img["caption"] else "—"
            lines.append(f"| {img['index']} | {img['position']} | {caption} |")
        lines.append("")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✅ 文章提取完成: {output_path}")
    print(f"   标题: {article.title}")
    print(f"   字数: {article.word_count}")
    print(f"   图片: {article.image_count} 张")


# ── CLI ───────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Publishing_OS: 从 docx 提取文章结构化内容"
    )
    parser.add_argument("input", help="输入 docx 文件路径")
    parser.add_argument(
        "--run-dir",
        help="运行时输出目录（默认自动生成 runtime/run_YYYYMMDD_HHMMSS）",
        default=None,
    )
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"❌ 输入文件不存在: {args.input}", file=sys.stderr)
        sys.exit(1)

    if not args.input.endswith(".docx"):
        print(f"⚠️  文件不是 .docx 格式，尝试继续: {args.input}")

    # 确定运行时目录
    if args.run_dir:
        run_dir = args.run_dir
    else:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = os.path.dirname(script_dir)
        run_dir = os.path.join(project_dir, "runtime", f"run_{timestamp}")

    output_path = extract_from_docx(args.input, run_dir)
    print(f"\n📁 运行时目录: {run_dir}")
    print(f"📄 提取结果: {output_path}")


if __name__ == "__main__":
    main()
