#!/usr/bin/env python3
"""实验页面的静态检查（发布前必跑，不能替代浏览器实测）。

用法:
    python check_experiment.py <实验页面.html>

检查项:
  - 文件大小不超过 20 MiB
  - 用 importmap 引入钉死版本的 three.js，且有 three/addons/ 映射
  - 没有引用本地相对资源（脚本、样式、图片），外部资源走 https 且在白名单域名
  - 显式创建 WebGL2 上下文
  - 有状态镜像 dataset.lab（自动化测试入口）
  - 带 hidden 属性的元素若被作者样式设置了 display，必须有对应的 [hidden] 规则
  - 没有残留的 __PLACEHOLDER__ 占位符
  - 有 <title>

退出码: 0 = 通过（可能有 WARN），1 = 有 FAIL，2 = 用法错误。
"""
import argparse
import re
import sys
from pathlib import Path

MAX_BYTES = 20 * 1024 * 1024
ALLOWED_HOSTS = ("cdn.jsdelivr.net", "fastly.jsdelivr.net", "cdnjs.cloudflare.com", "miaoda.feishu.cn")

results: list[tuple[str, str, str]] = []


def record(level: str, message: str) -> None:
    results.append((level, message, ""))


def check(ok: bool, label: str, detail: str = "", warn_only: bool = False) -> None:
    level = "PASS" if ok else ("WARN" if warn_only else "FAIL")
    record(level, label if ok else f"{label}{('：' + detail) if detail else ''}")


def main() -> int:
    parser = argparse.ArgumentParser(description="3D 物理实验页面静态检查")
    parser.add_argument("html", help="实验页面 HTML 文件路径")
    args = parser.parse_args()

    path = Path(args.html).expanduser()
    if not path.is_file():
        print(f"FAIL 文件不存在: {path}")
        return 1

    size = path.stat().st_size
    text = path.read_text(encoding="utf-8", errors="replace")

    check(size <= MAX_BYTES, "文件大小在 20 MiB 以内", f"{size} 字节")

    # three.js 引入
    pinned = re.search(r"three@(\d+\.\d+\.\d+)/build/three\.module\.js", text)
    check(bool(pinned), "importmap 引入钉死版本的 three.js", "未找到 three@x.y.z/build/three.module.js")
    check('"three/addons/"' in text or "'three/addons/'" in text, "有 three/addons/ 映射")
    if pinned:
        record("INFO", f"three.js 版本 {pinned.group(1)}")

    # 资源引用
    refs = re.findall(r'<(?:script|link|img|iframe|source)\b[^>]*\b(?:src|href)="([^"]+)"', text, flags=re.I)
    local = [r for r in refs if not re.match(r"^(?:https://|data:|blob:|#)", r)]
    check(not local, "没有本地相对资源", ", ".join(local[:5]))

    hosts = sorted({m.group(1).lower() for r in refs if (m := re.match(r"https://([^/]+)", r))})
    bad_hosts = [h for h in hosts if not (h in ALLOWED_HOSTS or h.endswith(".jsdelivr.net"))]
    check(not bad_hosts, "外部资源域名在白名单内", ", ".join(bad_hosts), warn_only=True)
    if hosts:
        record("INFO", "外部域名: " + ", ".join(hosts))

    # WebGL2
    check("getContext('webgl2'" in text or 'getContext("webgl2"' in text, "显式创建 WebGL2 上下文")

    # 可测试性
    check("dataset.lab" in text, "有状态镜像 dataset.lab", warn_only=True)

    # hidden 被 display 盖掉：元素带 hidden 属性、作者样式又给了 display，就必须有 [hidden] 覆盖规则
    rules = re.findall(r"([^{}]+)\{([^{}]*)\}", text)
    hidden_overrides = {
        sel.strip()
        for sel, body in rules
        if "[hidden]" in sel and re.search(r"display\s*:\s*none", body)
    }
    broken = []
    for sel, body in rules:
        selector = sel.strip()
        if "hidden" in selector or not re.match(r"^#[\w-]+$", selector):
            continue
        if not re.search(r"(^|;)\s*display\s*:", body):
            continue
        elem_id = selector[1:]
        if not re.search(rf'id="{re.escape(elem_id)}"[^>]*\bhidden\b', text):
            continue
        if f"{selector}[hidden]" in hidden_overrides or "[hidden]" in hidden_overrides:
            continue
        broken.append(selector)
    check(not broken, "带 hidden 的元素没有被 display 样式盖住", ", ".join(broken))

    # 占位符与标题（模板本身保留 __TITLE__，对它检查时跳过）
    left = sorted(set(re.findall(r"__[A-Z][A-Z0-9_]*__", text)))
    if path.name == "experiment-template.html":
        if left:
            record("INFO", "模板保留占位符: " + ", ".join(left))
    else:
        check(not left, "没有残留占位符", ", ".join(left))
    check(bool(re.search(r"<title>[^<]+</title>", text)), "有 <title>")

    fails = sum(1 for level, _, _ in results if level == "FAIL")
    warns = sum(1 for level, _, _ in results if level == "WARN")
    for level, message, _ in results:
        print(f"{level:4} {message}")
    print(f"---- {fails} FAIL, {warns} WARN")
    if fails:
        print("静态检查未通过；修好后仍需按 references/verification.md 做浏览器实测。")
    else:
        print("静态检查通过；发布前仍需做浏览器实测。")
    return 1 if fails else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(2)
