#!/usr/bin/env python3
"""
generate_platform_drafts.py — Publishing_OS v0.1
根据 platforms.yaml 配置和提取的文章，生成各平台适配文案。

用法:
    python3 generate_platform_drafts.py --run-dir <runtime/run_xxx>
"""

import argparse
import os
import re
import sys
from pathlib import Path

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


# ── 数据模型 ──────────────────────────────────────────────

class PlatformConfig:
    """平台配置（从 platforms.yaml 加载）"""

    def __init__(self, key: str, data: dict):
        self.key = key
        self.name = data.get("name", key)
        self.name_en = data.get("name_en", key)
        self.category = data.get("category", "longform")
        self.title_max_chars = data.get("title_max_chars", 0)
        self.title_suggested = data.get("title_suggested", 0)
        self.body_max_chars = data.get("body_max_chars", 5000)
        self.body_suggested = data.get("body_suggested", 2000)
        self.max_tags = data.get("max_tags", 3)
        self.supports_longform = data.get("supports_longform", True)
        self.needs_summary = data.get("needs_summary", False)
        self.needs_interaction_guide = data.get("needs_interaction_guide", True)
        self.supports_images = data.get("supports_images", True)
        self.image_max_count = data.get("image_max_count", 0)
        self.output_format = data.get("output_format", "md")
        self.output_filename = data.get("output_filename", f"{key}.{data.get('output_format', 'md')}")
        self.notes = data.get("notes", "")

    @property
    def is_longform(self) -> bool:
        return self.supports_longform


# ── 文章数据 ──────────────────────────────────────────────

class ArticleData:
    """从 extracted_article.md 解析的文章数据"""

    def __init__(self):
        self.title: str = ""
        self.source: str = ""
        self.body: str = ""
        self.body_paragraphs: list = []
        self.images: list = []
        self.word_count: int = 0
        self.metadata: dict = {}


# ── 解析器 ────────────────────────────────────────────────

def load_platforms(config_path: str) -> dict:
    """加载 platforms.yaml"""
    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    platforms = {}
    for key, pdata in data.get("platforms", {}).items():
        platforms[key] = PlatformConfig(key, pdata)

    return data.get("global", {}), platforms


def parse_extracted_article(md_path: str) -> ArticleData:
    """解析 extracted_article.md"""
    article = ArticleData()

    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 解析 YAML front matter
    fm_match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
    if fm_match:
        fm_text = fm_match.group(1)
        for line in fm_text.strip().split("\n"):
            if ":" in line:
                key, _, value = line.partition(":")
                key = key.strip()
                value = value.strip()
                article.metadata[key] = value
                if key == "title":
                    article.title = value
                elif key == "word_count":
                    try:
                        article.word_count = int(value)
                    except ValueError:
                        pass

        body_start = fm_match.end()
        article.body = content[body_start:].strip()

        # 移除标题行（# Title）
        article.body = re.sub(r'^# .*\n+', '', article.body)

        # 分离图片清单和正文
        parts = re.split(r'\n---\n', article.body, maxsplit=1)
        if len(parts) > 1:
            article.body = parts[0].strip()

    # 解析段落
    article.body_paragraphs = [p.strip() for p in article.body.split("\n\n") if p.strip()]

    return article


# ── 适配器 ────────────────────────────────────────────────

def adapt_title(title: str, platform: PlatformConfig) -> str:
    """适配标题"""
    if platform.title_max_chars == 0:
        return ""  # 无标题平台

    # 移除 Markdown 标记
    clean_title = re.sub(r'[#*_\[\]]', '', title).strip()

    # 截断
    if len(clean_title) > platform.title_max_chars:
        clean_title = clean_title[:platform.title_max_chars - 1] + "…"

    return clean_title


def adapt_body(article: ArticleData, platform: PlatformConfig) -> str:
    """适配正文"""
    paragraphs = article.body_paragraphs.copy()
    lines = []

    # 摘要（如需要）
    if platform.needs_summary:
        summary = _generate_summary(paragraphs, platform)
        if summary:
            if platform.is_longform:
                lines.append(f"> **摘要**：{summary}")
                lines.append("")
            else:
                lines.append(summary)
                lines.append("")

    # 正文
    if platform.is_longform:
        # 长文平台：保留段落结构
        for p in paragraphs:
            # 保留图片占位（如果平台支持图片）
            if _is_image_placeholder(p):
                if platform.supports_images:
                    lines.append(p)
                # 不支持的跳过
                continue
            lines.append(p)
            lines.append("")
    else:
        # 短文平台：浓缩
        full_text = " ".join([p for p in paragraphs if not _is_image_placeholder(p)])
        # 截断到建议长度
        if len(full_text) > platform.body_suggested:
            # 智能截断：在标点处断
            cut_pos = platform.body_suggested
            for delimiter in ['。', '！', '？', '\n', '，', '、']:
                last = full_text[:cut_pos].rfind(delimiter)
                if last > cut_pos * 0.6:
                    cut_pos = last + 1
                    break
            full_text = full_text[:cut_pos] + "…"
        lines.append(full_text)
        lines.append("")

    # 标签
    tags = _generate_tags(article, platform)
    if tags:
        lines.append(tags)
        lines.append("")

    # 互动引导
    if platform.needs_interaction_guide:
        guide = _generate_interaction_guide(platform)
        if guide:
            lines.append("---")
            lines.append(guide)
            lines.append("")

    # 截断到最大长度
    body = "\n".join(lines)
    if len(body) > platform.body_max_chars * 3:  # Markdown 有 markup，放宽
        body = body[:platform.body_max_chars * 3]

    return body.strip()


def adapt_shortform(article: ArticleData, platform: PlatformConfig) -> str:
    """短文平台特殊处理"""
    # 取前几段精华
    text_parts = [p for p in article.body_paragraphs if not _is_image_placeholder(p)]
    summary_text = " ".join(text_parts[:3])

    # 标签
    tags = _generate_tags(article, platform)

    # 互动引导
    guide = _generate_interaction_guide(platform)

    parts = [summary_text]

    if tags:
        parts.append(tags)

    if guide:
        parts.append(guide)

    parts.append("（全文见完整文章链接）")

    return "\n\n".join(parts)


def _is_image_placeholder(text: str) -> bool:
    """判断是否为图片占位符"""
    return bool(re.match(r'^\[图\d+:', text))


def _generate_summary(paragraphs: list, platform: PlatformConfig) -> str:
    """生成摘要"""
    text_paras = [p for p in paragraphs if not _is_image_placeholder(p)]
    if not text_paras:
        return ""

    # 取前 3 段拼接
    summary_parts = text_paras[:3]
    summary = " ".join(summary_parts)

    # 截断
    max_len = 150
    if len(summary) > max_len:
        summary = summary[:max_len - 1] + "…"

    return summary


def _generate_tags(article: ArticleData, platform: PlatformConfig) -> str:
    """生成标签"""
    if platform.max_tags <= 0:
        return ""

    # 根据标题关键词推断标签
    title = article.title.lower()

    tag_map = {
        "比亚迪": "#比亚迪#",
        "天神之眼": "#天神之眼#",
        "智能驾驶": "#智能驾驶#",
        "智驾": "#智能驾驶#",
        "新能源": "#新能源汽车#",
        "l2": "#L2辅助驾驶#",
        "辅助驾驶": "#L2辅助驾驶#",
        "汽车": "#汽车技术#",
        "国标": "#新国标#",
    }

    tags = []
    for keyword, tag in tag_map.items():
        if keyword in title and len(tags) < platform.max_tags:
            if tag not in tags:
                tags.append(tag)

    # 至少有一个标签
    if not tags and platform.max_tags > 0:
        tags.append("#新能源汽车#")

    return " ".join(tags)


def _generate_interaction_guide(platform: PlatformConfig) -> str:
    """生成互动引导"""
    guides = {
        "zhihu": "💬 你觉得这个方向怎么样？欢迎在评论区交流。\n如果觉得有用，点个「赞同」支持一下 👇",
        "toutiao": "📢 关注我，第一时间获取更多汽车行业深度分析！\n你觉得呢？评论区聊聊 👇",
        "weibo": "你怎么看？评论区说说你的看法 👇",
        "bilibili_opus": "💬 你觉得这个配置够诚意吗？评论区见！\n记得三连支持一下~ 🔋",
        "autohome": "📊 你更看重智驾的哪项能力？评论区聊聊。\n更多实测数据，关注后续更新 🚗",
        "hupu": "JRs 怎么看？这波属于什么水平？打分 1-10，评论区见 👇",
        "reddit": "**TL;DR:** See summary above.\n\nWhat do you think? Drop your thoughts below.",
        "chooseauto": "🔍 想了解更多车型对比？持续关注更新。\n你对这技术有什么想问的？评论区见 ↓",
    }

    return guides.get(platform.key, "💬 欢迎在评论区交流讨论 👇")


# ── 主逻辑 ─────────────────────────────────────────────────

def generate_all(article_md_path: str, config_path: str, run_dir: str) -> list:
    """
    为所有平台生成适配文案
    返回生成的平台草稿路径列表
    """
    global_config, platforms = load_platforms(config_path)
    article = parse_extracted_article(article_md_path)

    # 创建输出目录
    drafts_dir = os.path.join(run_dir, "platform_drafts")
    os.makedirs(drafts_dir, exist_ok=True)

    results = []

    for pkey, platform in platforms.items():
        # 适配标题
        title = adapt_title(article.title, platform)

        # 适配正文
        if platform.is_longform:
            body = adapt_body(article, platform)
        else:
            body = adapt_shortform(article, platform)

        # 构建输出
        if title and platform.output_format == "md":
            output = f"# {title}\n\n{body}"
        elif title:
            output = f"{title}\n\n{body}"
        else:
            output = body

        # 写入文件
        output_path = os.path.join(drafts_dir, platform.output_filename)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(output)

        results.append({
            "platform_key": pkey,
            "platform_name": platform.name,
            "title": title,
            "output_path": output_path,
            "output_format": platform.output_format,
        })

        print(f"✅ {platform.name}: {output_path}")

    return results


# ── CLI ───────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Publishing_OS: 生成各平台适配文案"
    )
    parser.add_argument(
        "--run-dir",
        required=True,
        help="运行时目录（如 runtime/run_20260707_120000）",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="platforms.yaml 路径（默认从项目 config/ 自动推断）",
    )
    args = parser.parse_args()

    run_dir = os.path.abspath(args.run_dir)
    if not os.path.isdir(run_dir):
        print(f"❌ 运行时目录不存在: {run_dir}", file=sys.stderr)
        sys.exit(1)

    # 推断配置路径
    if args.config:
        config_path = args.config
    else:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = os.path.dirname(script_dir)
        config_path = os.path.join(project_dir, "config", "platforms.yaml")

    # 检查 extracted_article.md
    article_md = os.path.join(run_dir, "extracted_article.md")
    if not os.path.exists(article_md):
        print(f"❌ 未找到 extracted_article.md: {article_md}", file=sys.stderr)
        print("   请先运行 extract_docx.py 提取文章", file=sys.stderr)
        sys.exit(1)

    print(f"📄 文章: {article_md}")
    print(f"⚙️  配置: {config_path}")
    print(f"📁 输出: {run_dir}/platform_drafts/")
    print()

    results = generate_all(article_md, config_path, run_dir)

    print(f"\n🎉 共生成 {len(results)} 个平台文案")


if __name__ == "__main__":
    main()
