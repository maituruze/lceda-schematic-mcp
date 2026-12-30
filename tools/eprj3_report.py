#!/usr/bin/env python
"""离线 .eprj3 工程报告工具：统计图页/器件/网络，或输出器件清单。

用法：
  python tools/eprj3_report.py <project_dir_or_manifest>
  python tools/eprj3_report.py <project> --components
  python tools/eprj3_report.py <project> --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lceda_mcp.eprj3 import inspect_project  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="离线解析 .eprj3 工程并输出报告")
    parser.add_argument("project", help=".eprj3 工程目录或清单文件路径")
    parser.add_argument("--components", action="store_true", help="输出器件清单")
    parser.add_argument("--json", action="store_true", help="输出完整 JSON")
    args = parser.parse_args()

    data = inspect_project(args.project)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    totals = data["totals"]
    print(f"工程: {data['name']}  ({data['root']})")
    print(f"原理图: {totals['schematics']}  图页: {totals['pages']}  器件: {totals['components']}  网络(离线): {totals['nets']}")
    for sch in data["schematics"]:
        print(f"- {sch['name']} ({sch['page_count']} 页)")
        for page in sch["pages"]:
            print(f"    * {page['title']}: 器件 {page['component_count']}, 网络 {page['net_count']}, 导线 {page['wire_count']}")
    if args.components:
        print("\n位号\t名称\t型号\t封装\t立创编号\t图页")
        for comp in data["components"]:
            print("\t".join([
                comp.get("designator") or "-",
                comp.get("name") or "-",
                comp.get("manufacturer_part") or "-",
                comp.get("footprint") or "-",
                comp.get("supplier_part") or "-",
                comp.get("page") or "-",
            ]))


if __name__ == "__main__":
    main()
