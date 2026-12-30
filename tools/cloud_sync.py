#!/usr/bin/env python
"""云端工程同步 CLI：登录探测 / 列出云端工程 / 导出 .epro2 并转 .eprj3 / 离线转换 .epro2。

用法：
  python tools/cloud_sync.py status [--auto-launch] [--wait 30]
  python tools/cloud_sync.py list [--auto-launch] [--wait 30]
  python tools/cloud_sync.py export <project_uuid 或 工程名> [--file-name NAME]
  python tools/cloud_sync.py convert <本地.epro2> [--out DIR] [--name NAME]

说明：云端列表/下载需要已登录的桌面客户端窗口（CLI 自启实例默认未登录）。
网页版导出的 .epro2 可用 convert 子命令完全离线转换。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lceda_mcp.cloud_bridge import convert_local_epro2, export_cloud_project, find_logged_in_session, list_cloud_projects  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="嘉立创 EDA 云端工程 → .epro2 → .eprj3 桥接工具")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="探测已登录的桌面客户端会话")
    p_status.add_argument("--auto-launch", action="store_true", help="未检测到窗口时启动桌面客户端")
    p_status.add_argument("--wait", type=int, default=0, help="等待登录的秒数（3/6/12 秒退避轮询）")

    p_list = sub.add_parser("list", help="列出云端工程")
    p_list.add_argument("--auto-launch", action="store_true")
    p_list.add_argument("--wait", type=int, default=0)

    p_export = sub.add_parser("export", help="导出云端工程为 .epro2 并转换为 .eprj3")
    p_export.add_argument("target", help="工程 UUID，或工程名关键字")
    p_export.add_argument("--file-name", default=None, help="输出文件名（不含扩展名）")
    p_export.add_argument("--auto-launch", action="store_true")
    p_export.add_argument("--wait", type=int, default=0)

    p_convert = sub.add_parser("convert", help="离线把 .epro2 拆分为 .eprj3")
    p_convert.add_argument("file", help=".epro2 文件路径")
    p_convert.add_argument("--out", default=None, help="输出根目录（默认 incoming/cloud）")
    p_convert.add_argument("--name", default=None, help="输出工程名")

    args = parser.parse_args()

    if args.command == "status":
        session = find_logged_in_session(wait_seconds=args.wait, auto_launch=args.auto_launch)
        print(json.dumps(session, ensure_ascii=False, indent=2))
        return 0 if session.get("logged_in") else 1

    if args.command == "list":
        session = find_logged_in_session(wait_seconds=args.wait, auto_launch=args.auto_launch)
        if not session.get("logged_in"):
            print(json.dumps(session, ensure_ascii=False, indent=2))
            return 1
        data = list_cloud_projects(session["session_id"])
        print(json.dumps({"session_id": session["session_id"], "user": session.get("user"), **data}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "export":
        target = args.target.strip()
        if len(target) >= 32 and all(ch in "0123456789abcdef" for ch in target.lower()):
            result = export_cloud_project(target, file_name=args.file_name, auto_launch=args.auto_launch, wait_seconds=args.wait)
        else:
            session = find_logged_in_session(wait_seconds=args.wait, auto_launch=args.auto_launch)
            if not session.get("logged_in"):
                print(json.dumps(session, ensure_ascii=False, indent=2))
                return 1
            listing = list_cloud_projects(session["session_id"])
            keyword = target.lower()
            matches = [p for p in listing["projects"] if keyword in (p.get("friendlyName") or "").lower() or keyword in (p.get("name") or "").lower()]
            if len(matches) != 1:
                print(json.dumps({"ok": False, "error": "未找到或匹配到多个工程", "matches": matches}, ensure_ascii=False, indent=2))
                return 1
            result = export_cloud_project(matches[0]["uuid"], file_name=args.file_name or matches[0].get("friendlyName"), session_id=session["session_id"])
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get("ok") else 1

    if args.command == "convert":
        result = convert_local_epro2(args.file, output_dir=args.out, name=args.name)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
