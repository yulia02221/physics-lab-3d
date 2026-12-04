#!/usr/bin/env python3
"""从模板新建一个实验页面。

用法:
    python new_experiment.py "实验标题" [--out 输出目录]

在输出目录生成 "<标题>.html"（单文件），模板里的 __TITLE__ 会被替换成标题。
默认输出到当前目录。
"""
import argparse
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_DIR / "assets" / "experiment-template.html"
MAX_TITLE = 40


def safe_name(title: str) -> str:
    name = re.sub(r'[\\/:*?"<>|\r\n\t]+', "", title).strip().strip(".")
    return name or "experiment"


def main() -> int:
    parser = argparse.ArgumentParser(description="从模板新建 3D 物理实验页面")
    parser.add_argument("title", help="实验标题，例如：探索平抛运动的特点")
    parser.add_argument("--out", default=".", help="输出目录，默认当前目录")
    args = parser.parse_args()

    title = args.title.strip()
    if not title:
        print("FAIL 标题不能为空")
        return 1
    if len(title) > MAX_TITLE:
        print(f"WARN 标题超过 {MAX_TITLE} 字，页头可能显示不全")
    if not TEMPLATE.is_file():
        print(f"FAIL 找不到模板: {TEMPLATE}")
        return 1

    html = TEMPLATE.read_text(encoding="utf-8")
    if "__TITLE__" not in html:
        print("FAIL 模板里没有 __TITLE__ 占位符，模板可能被改坏")
        return 1

    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{safe_name(title)}.html"
    if target.exists():
        print(f"FAIL 文件已存在，不覆盖: {target}")
        return 1

    target.write_text(html.replace("__TITLE__", title), encoding="utf-8")
    print(f"OK   已生成 {target}")
    print("下一步：按 SKILL.md 的步骤替换实验内容，然后运行 check_experiment.py 做静态检查。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
