#!/usr/bin/env python3
"""
pipeline.py — Publishing_OS v0.1
一键运行完整发布流水线：提取 → 适配 → 清单

用法:
    python3 pipeline.py input/你的文章.docx
"""

import argparse
import datetime
import os
import subprocess
import sys
from pathlib import Path


def run_stage(script: str, args: list, stage_name: str) -> bool:
    """运行一个阶段"""
    print(f"\n{'='*60}")
    print(f"▶ 阶段 {stage_name}")
    print(f"{'='*60}")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(script_dir, script)

    cmd = [sys.executable, script_path] + args
    result = subprocess.run(cmd, capture_output=False)

    if result.returncode != 0:
        print(f"\n❌ 阶段 {stage_name} 失败 (exit code: {result.returncode})")
        return False

    print(f"✅ 阶段 {stage_name} 完成")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Publishing_OS v0.1 — 一键多平台发布流水线",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 pipeline.py input/新闻稿.docx
  python3 pipeline.py input/新闻稿.docx --run-dir runtime/my_test
        """,
    )
    parser.add_argument("input", help="输入文章文件 (.docx)")
    parser.add_argument(
        "--run-dir",
        default=None,
        help="运行时目录（默认自动生成 runtime/run_YYYYMMDD_HHMMSS）",
    )
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"❌ 文件不存在: {args.input}", file=sys.stderr)
        sys.exit(1)

    # 确定运行时目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)

    if args.run_dir:
        run_dir = os.path.join(project_dir, args.run_dir)
    else:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        run_dir = os.path.join(project_dir, "runtime", f"run_{timestamp}")

    os.makedirs(run_dir, exist_ok=True)

    print("╔══════════════════════════════════════════════════════╗")
    print("║        Publishing_OS v0.1 — 半自动发布流水线        ║")
    print("╚══════════════════════════════════════════════════════╝")
    print(f"\n📄 输入: {args.input}")
    print(f"📁 运行时: {run_dir}")

    # ── Stage 1: 提取 ──
    if not run_stage(
        "extract_docx.py",
        [args.input, "--run-dir", run_dir],
        "1/3 — 文章提取",
    ):
        sys.exit(1)

    # ── Stage 2: 平台适配 ──
    if not run_stage(
        "generate_platform_drafts.py",
        ["--run-dir", run_dir],
        "2/3 — 平台文案生成",
    ):
        sys.exit(1)

    # ── Stage 3: 生成清单 ──
    if not run_stage(
        "build_publish_checklist.py",
        ["--run-dir", run_dir],
        "3/3 — 发布确认清单",
    ):
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"🎉 发布流水线完成！")
    print(f"{'='*60}")
    print(f"\n📁 运行时目录: {run_dir}")
    print(f"    ├── extracted_article.md      # 提取结果")
    print(f"    ├── platform_drafts/          # 各平台文案")
    print(f"    ├── publish_checklist.xlsx    # 确认清单")
    print(f"    └── run_report.md             # 运行报告")
    print(f"\n📝 下一步:")
    print(f"    1. 打开 publish_checklist.xlsx 审核文案")
    print(f"    2. 逐平台手动登录、粘贴、发布")
    print(f"    3. 回填发布链接到清单")
    print(f"\n⚠️  注意：本系统不自动发布，所有发布动作需人工操作。")


if __name__ == "__main__":
    main()
