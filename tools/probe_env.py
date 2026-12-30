#!/usr/bin/env python
"""独立环境探测脚本：打印 CLI 版本、bridge 状态、运行模式、会话与库存 API 配置。

用法：
  python tools/probe_env.py
  python tools/probe_env.py --inventory   # 额外探测库存 API capabilities
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lceda_mcp.config import get_settings  # noqa: E402
from lceda_mcp.elem_client import ElemClient  # noqa: E402
from lceda_mcp.lceda_cli import LcedaCli  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="探测嘉立创 EDA CLI 与库存 API 环境")
    parser.add_argument("--inventory", action="store_true", help="额外请求库存 API capabilities")
    args = parser.parse_args()

    settings = get_settings()
    cli = LcedaCli()
    report: dict = {"settings": {"root": settings.root.as_posix(), "elem_base": settings.elem_base, "elem_configured": bool(settings.elem_code)}}
    if cli.available:
        report["cli"] = {"executable": cli.executable, **cli.version_info()}
        for key, call in (("doctor", cli.doctor), ("mode", cli.mode_query), ("sessions", cli.list_sessions)):
            try:
                report[key] = call()
            except Exception as exc:  # noqa: BLE001
                report[key] = {"error": str(exc)}
    else:
        report["cli"] = {"found": False, "hint": "未找到 lceda-pro；请安装桌面客户端并加入 PATH 或设置 LCEDA_CLI_PATH"}

    if args.inventory:
        try:
            caps = ElemClient(settings).capabilities()
            report["inventory"] = {
                "service": caps.get("service"),
                "version": caps.get("version"),
                "owner": caps.get("owner"),
                "read": len(caps.get("read") or []),
                "write": len(caps.get("write") or []),
            }
        except Exception as exc:  # noqa: BLE001
            report["inventory"] = {"error": str(exc)}

    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
