"""MCP 服务入口：对外暴露工程、模块库、校验与库存查询工具。"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from . import __version__
from .cloud_bridge import convert_local_epro2, export_cloud_project as _export_cloud_project, find_logged_in_session, list_cloud_projects as _list_cloud_projects
from .config import Settings, get_settings
from .elem_client import ElemClient, ElemError
from .eprj3 import get_page, inspect_project as _inspect_project, load_project, resolve_project_dir, write_minimal_project
from .lceda_cli import CliError, LcedaCli, to_forward_slashes
from .mcp_core import serve_stdio
from .module_store import ModuleStore

JS_DIR = Path(__file__).resolve().parent / "js"

INSTRUCTIONS = (
    "嘉立创 EDA 原理图自动化 MCP 服务。工作流：先 search_modules 检索已审核模块并复用，"
    "仅对库外部分做增量绘制；用 inspect_project 离线读取 .eprj3，用 validate_source / "
    "export_netlist / run_erc 做校验。CLI 命令与 API 签名一律以本机 lceda-pro --help / doc 输出为准。"
)

# 工具注册表：stdio 模式用内置 JSON-RPC 实现，HTTP 模式复用同一批函数注册到 FastMCP
_TOOLS: dict[str, Any] = {}


def _tool(fn):
    _TOOLS[fn.__name__] = fn
    return fn


# ---------------------------------------------------------------------------
# 内部工具函数
# ---------------------------------------------------------------------------
def _error(exc: Exception) -> dict:
    if isinstance(exc, CliError):
        return {"ok": False, "error": {"code": exc.code, "message": exc.message}}
    if isinstance(exc, ElemError):
        return {"ok": False, "error": {"code": "ELEM_API_ERROR", "message": str(exc)}}
    return {"ok": False, "error": {"code": type(exc).__name__, "message": str(exc)}}


def _resolve_open_target(project_path: str | Path) -> Path:
    """把用户传入的工程路径规范化为 CLI open --path 可接受的目标（绝对路径）。"""
    path = Path(project_path).expanduser()
    if not path.is_absolute():
        path = path.resolve()
    if not path.exists():
        raise FileNotFoundError(f"工程路径不存在：{project_path}")
    if path.is_dir() or path.suffix == ".eprj3":
        _, manifest = resolve_project_dir(path)
        return manifest
    return path


def _run_in_project(
    project_path: str,
    js_name: str,
    args: dict | None = None,
    session_id: str | None = None,
    timeout_ms: int = 90000,
) -> dict:
    """在工程会话内执行 JS 片段；未复用会话时自动 headless 打开并在结束后关闭。"""
    cli = LcedaCli()
    owns_session = not session_id
    sid = session_id
    opened: dict = {}
    if owns_session:
        target = _resolve_open_target(project_path)
        opened = cli.open_project(target, headless=True)
        sid = opened.get("sessionId")
        if not sid:
            raise CliError("OPEN_FAILED", f"未能打开工程会话：{opened}")
    try:
        value = cli.invoke(sid, code_file=JS_DIR / js_name, args=args, timeout_ms=timeout_ms)
        return {"value": value, "session_id": sid, "opened": opened, "owns_session": owns_session}
    finally:
        if owns_session and sid:
            try:
                cli.close_session(sid, destroy=True)
            except Exception:
                pass


def _designator_sort_key(designator: str) -> tuple:
    match = re.match(r"^([A-Za-z_#]+)(\d+)", designator or "")
    if match:
        return (match.group(1), int(match.group(2)), designator)
    return (designator or "", 0, designator or "")


def _summarize_jlceda_netlist(data: dict) -> dict:
    """把 JLCEDA 网表 JSON 归约为器件清单 + 网络连接映射。"""
    components_raw = data.get("components") or {}
    components: list[dict] = []
    nets: dict[str, list[str]] = {}
    if isinstance(components_raw, dict):
        items = list(components_raw.items())
    else:
        items = [(str(i), c) for i, c in enumerate(components_raw)]

    for uid, comp in items:
        if not isinstance(comp, dict):
            continue
        props = comp.get("props") or {}
        pins = comp.get("pinInfoMap") or {}
        designator = str(props.get("Designator") or uid)
        components.append({
            "uid": uid,
            "designator": designator,
            "name": str(props.get("DeviceName") or props.get("Name") or ""),
            "manufacturer_part": str(props.get("Manufacturer Part") or ""),
            "supplier_part": str(props.get("Supplier Part") or ""),
            "footprint": str(props.get("FootprintName") or ""),
            "pin_count": len(pins) if isinstance(pins, dict) else 0,
        })
        if isinstance(pins, dict):
            for pin_no, pin in pins.items():
                if not isinstance(pin, dict):
                    continue
                net = str(pin.get("net") or "").strip()
                if not net:
                    continue
                pin_label = f"{designator}.{pin.get('number') or pin_no}({pin.get('name') or ''})"
                nets.setdefault(net, []).append(pin_label)

    components.sort(key=lambda item: _designator_sort_key(item["designator"]))
    net_map = {name: sorted(labels) for name, labels in sorted(nets.items())}
    return {"components": components, "nets": net_map}


def _normalize_violation(raw: Any) -> dict:
    if isinstance(raw, dict):
        severity = str(raw.get("type") or raw.get("severity") or raw.get("level") or "unknown")
        message = str(raw.get("message") or raw.get("msg") or json.dumps(raw, ensure_ascii=False)[:400])
        return {"severity": severity, "message": message, "raw": raw}
    return {"severity": "unknown", "message": str(raw), "raw": raw}


# ---------------------------------------------------------------------------
# 环境 / 会话工具
# ---------------------------------------------------------------------------
@_tool
def lceda_status() -> dict:
    """探测嘉立创 EDA CLI、桥接状态、运行模式与当前会话；开始任何操作前先调用。"""
    try:
        cli = LcedaCli()
        settings = get_settings()
        result: dict[str, Any] = {
            "ok": True,
            "cli": {"found": cli.available, "executable": cli.executable},
            "elem": {"configured": bool(settings.elem_code), "base": settings.elem_base},
        }
        if not cli.available:
            result["hint"] = "未找到 lceda-pro / easyeda-pro；请安装嘉立创 EDA 专业版桌面客户端 v4.1.70+"
            return result
        try:
            result["cli"].update(cli.version_info())
        except Exception as exc:
            result["cli"]["version_error"] = str(exc)
        try:
            result["doctor"] = cli.doctor()
        except Exception as exc:
            result["doctor"] = {"ok": False, "error": _error(exc)["error"]}
        try:
            result["mode"] = cli.mode_query().get("mode")
        except Exception as exc:
            result["mode"] = None
            result["mode_error"] = str(exc)
        try:
            result["sessions"] = cli.list_sessions()
        except Exception as exc:
            result["sessions"] = []
            result["sessions_error"] = str(exc)
        return result
    except Exception as exc:
        return _error(exc)


@_tool
def open_lceda_project(project_path: str, headless: bool = True, mode: str | None = None) -> dict:
    """打开 .eprj3 / .eprj2 / .eprj 工程并返回 session_id；后续操作可复用该会话。"""
    try:
        target = _resolve_open_target(project_path)
        value = LcedaCli().open_project(target, headless=headless, mode=mode)
        return {"ok": True, "session": value}
    except Exception as exc:
        return _error(exc)


@_tool
def close_lceda_session(session_id: str, destroy: bool = True) -> dict:
    """关闭由本工具打开的会话；不要关闭用户手动打开的窗口。"""
    try:
        value = LcedaCli().close_session(session_id, destroy=destroy)
        return {"ok": True, "session": value}
    except Exception as exc:
        return _error(exc)


@_tool
def lceda_doc(query_type: str = "api", class_name: str | None = None, method_name: str | None = None, search: str | None = None) -> dict:
    """按需查询本机 EDA API / 文件格式文档：优先 search，再 class_name，再 method_name。"""
    try:
        cli = LcedaCli()
        kind = (query_type or "api").lower()
        if kind == "format":
            value = cli.doc_format(class_name=class_name, search=search)
        else:
            value = cli.doc_api(class_name=class_name, method_name=method_name, search=search)
        return {"ok": True, "result": value}
    except Exception as exc:
        return _error(exc)


# ---------------------------------------------------------------------------
# 工程读取 / 创建 / 校验
# ---------------------------------------------------------------------------
@_tool
def create_project(name: str, project_id: str | None = None, directory: str | None = None) -> dict:
    """离线生成最小可打开的 .eprj3 工程骨架（含一张原理图与一个空白图页），并用 CLI 校验。"""
    try:
        name = (name or "").strip()
        if not name:
            return {"ok": False, "error": {"code": "INVALID_NAME", "message": "工程名称不能为空"}}
        settings = get_settings()
        slug = re.sub(r"[^a-zA-Z0-9-]+", "-", (project_id or name)).strip("-").lower()
        if not slug or not re.search(r"[a-zA-Z]", slug):
            slug = f"proj-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        base_dir = Path(directory).expanduser() if directory else settings.projects_dir
        project_dir = base_dir / slug
        if project_dir.exists() and any(project_dir.iterdir()):
            return {"ok": False, "error": {"code": "PROJECT_EXISTS", "message": f"目标目录已存在且非空：{project_dir}"}}

        schematic_name = "Schematic1"
        page_name = "P1"
        project_info = write_minimal_project(project_dir, name=name, schematic_name=schematic_name, page_name=page_name)
        manifest_path = Path(project_info["manifest"])
        ecfg_path = Path(project_info["ecfg_file"])
        page_path = Path(project_info["page_file"])

        validation: dict[str, Any] = {}
        try:
            cli = LcedaCli()
            if cli.available:
                for key, file_path in (("page", page_path), ("ecfg", ecfg_path)):
                    value = cli.validate_file(file_path)
                    validation[key] = {"valid": bool(value.get("ok")), "summary": value.get("summary")}
        except Exception as exc:
            validation["error"] = str(exc)

        return {
            "ok": True,
            "project": {
                "name": name,
                "id": slug,
                "dir": project_dir.as_posix(),
                "manifest": manifest_path.as_posix(),
                "schematic": schematic_name,
                "page": page_name,
                "page_file": page_path.as_posix(),
            },
            "validation": validation,
        }
    except Exception as exc:
        return _error(exc)


@_tool
def inspect_project(project_path: str) -> dict:
    """离线解析 .eprj3 工程：结构、各图页器件清单（位号/型号/封装/立创编号）、网络与统计。"""
    try:
        data = _inspect_project(project_path)
        return {"ok": True, **data}
    except Exception as exc:
        return _error(exc)


@_tool
def validate_source(file_path: str, lenient: bool = False) -> dict:
    """用本机 CLI 校验 .esch2 / .epcb2 / .epan2 记录流（写入或生成源码后必须调用）。"""
    try:
        path = Path(file_path).expanduser()
        if not path.is_file():
            return {"ok": False, "error": {"code": "FILE_NOT_FOUND", "message": f"文件不存在：{file_path}"}}
        value = LcedaCli().validate_file(path, lenient=lenient)
        return {
            "ok": True,
            "valid": bool(value.get("ok")),
            "summary": value.get("summary"),
            "docs": value.get("docs"),
            "problems": (value.get("problems") or [])[:80],
        }
    except Exception as exc:
        return _error(exc)


# ---------------------------------------------------------------------------
# 网表 / ERC
# ---------------------------------------------------------------------------
@_tool
def export_netlist(
    project_path: str,
    netlist_type: str = "JLCEDA",
    session_id: str | None = None,
    timeout_ms: int = 90000,
    include_nets: bool = True,
) -> dict:
    """通过无头会话导出网表；JLCEDA 格式返回归约后的器件与网络映射，并保存原始文件。"""
    try:
        result = _run_in_project(
            project_path,
            "netlist.js",
            args={"netlistType": netlist_type},
            session_id=session_id,
            timeout_ms=timeout_ms,
        )
        value = result["value"] or {}
        raw = str(value.get("netlist") or "")
        settings = get_settings()
        settings.exports_dir.mkdir(parents=True, exist_ok=True)
        stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", Path(project_path).stem or "project").strip("_") or "project"
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        normalized_type = (netlist_type or "JLCEDA").upper()
        suffix = "json" if normalized_type == "JLCEDA" else "txt"
        saved_path = settings.exports_dir / f"{stem}_{timestamp}_netlist.{suffix}"
        saved_path.write_text(raw, encoding="utf-8")

        response: dict[str, Any] = {
            "ok": True,
            "netlist_type": value.get("netlistType", netlist_type),
            "page": {"schematic": value.get("schematic"), "name": value.get("pageName"), "uuid": value.get("pageUuid")},
            "saved_path": saved_path.as_posix(),
            "raw_bytes": len(raw.encode("utf-8")),
        }
        if normalized_type == "JLCEDA":
            try:
                data = json.loads(raw)
                summary = _summarize_jlceda_netlist(data)
                response["component_count"] = len(summary["components"])
                response["net_count"] = len(summary["nets"])
                response["components"] = summary["components"]
                if include_nets:
                    response["nets"] = summary["nets"]
            except Exception as exc:
                response["parse_error"] = str(exc)
                response["preview"] = raw[:4000]
        else:
            response["preview"] = raw[:6000]
        return response
    except Exception as exc:
        return _error(exc)


@_tool
def run_erc(project_path: str, session_id: str | None = None, timeout_ms: int = 120000) -> dict:
    """以无头会话运行嘉立创原生原理图 DRC/ERC（详细模式），返回逐页违规清单与严重度统计。"""
    try:
        result = _run_in_project(
            project_path,
            "drc.js",
            args={},
            session_id=session_id,
            timeout_ms=timeout_ms,
        )
        value = result["value"] or {}
        pages_out = []
        severity_counts: dict[str, int] = {}
        total = 0
        has_page_error = False
        for page in value.get("pages", []):
            violations = [_normalize_violation(item) for item in (page.get("violations") or [])]
            for item in violations:
                severity = item["severity"]
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            if page.get("error"):
                has_page_error = True
            total += len(violations)
            pages_out.append({
                "schematic": page.get("schematic"),
                "page_name": page.get("pageName"),
                "page_uuid": page.get("pageUuid"),
                "count": len(violations),
                "violations": violations,
                "error": page.get("error"),
            })
        return {
            "ok": True,
            "passed": total == 0 and not has_page_error,
            "total": total,
            "severity_counts": severity_counts,
            "pages": pages_out,
        }
    except Exception as exc:
        return _error(exc)


# ---------------------------------------------------------------------------
# 模块库
# ---------------------------------------------------------------------------
@_tool
def search_modules(
    query: str = "",
    category: str | None = None,
    status: str = "approved",
    limit: int = 10,
) -> dict:
    """检索标准化原理图模块库；默认只返回已审核（approved）模块，status='all' 查看全部。"""
    try:
        store = ModuleStore()
        try:
            items = store.search_modules(query=query, category=category, status=status, limit=limit)
            return {"ok": True, "total": len(items), "items": items}
        finally:
            store.close()
    except Exception as exc:
        return _error(exc)


@_tool
def get_module(module_id: str) -> dict:
    """读取单个模块的完整元数据（器件清单、网络、片段文件路径、审核信息）。"""
    try:
        store = ModuleStore()
        try:
            module = store.get_module(module_id)
            if module is None:
                return {"ok": False, "error": {"code": "MODULE_NOT_FOUND", "message": f"模块不存在：{module_id}"}}
            return {"ok": True, "module": module}
        finally:
            store.close()
    except Exception as exc:
        return _error(exc)


@_tool
def add_module_to_lib(
    project_path: str,
    schematic: str | None = None,
    page: str | None = None,
    name: str | None = None,
    category: str = "uncategorized",
    summary: str = "",
    tags: list[str] | None = None,
    status: str = "draft",
    reviewer: str = "",
    review_note: str = "",
) -> dict:
    """从 .eprj3 工程提取一个图页入库（默认 draft，需人工审核后 approved 才可检索复用）。"""
    try:
        project = load_project(project_path)
        page_info = get_page(project, schematic, page)
        page_source = page_info.file.read_text(encoding="utf-8")
        schematic_name = next(
            (sch["name"] for sch in project["schematics"] if page_info in sch["pages"]),
            schematic or "",
        )
        module_name = name or f"{schematic_name}/{page_info.title}"
        store = ModuleStore()
        try:
            module = store.add_module(
                name=module_name,
                category=category,
                summary=summary,
                tags=tags or [],
                source_project=Path(project_path).expanduser().as_posix(),
                source_schematic=schematic_name,
                source_page=page_info.title,
                page_source_text=page_source,
                components=[comp.to_dict() for comp in page_info.components],
                nets=page_info.nets,
                status=status,
                reviewer=reviewer,
                review_note=review_note,
                schematic_uuid=page_info.schematic_uuid,
                page_uuid=page_info.uuid,
            )
            return {"ok": True, "module": module}
        finally:
            store.close()
    except Exception as exc:
        return _error(exc)


@_tool
def review_module(module_id: str, decision: str, reviewer: str, note: str = "") -> dict:
    """模块入库审核：decision 取 approve / reject / deprecate；approve 必须填写审核人。"""
    try:
        mapping = {"approve": "approved", "approved": "approved", "reject": "draft", "draft": "draft", "deprecate": "deprecated", "deprecated": "deprecated"}
        target_status = mapping.get((decision or "").strip().lower())
        if target_status is None:
            return {"ok": False, "error": {"code": "INVALID_DECISION", "message": "decision 仅支持 approve / reject / deprecate"}}
        store = ModuleStore()
        try:
            module = store.set_status(module_id, target_status, reviewer=reviewer, note=note)
            return {"ok": True, "module": module}
        finally:
            store.close()
    except Exception as exc:
        return _error(exc)


# ---------------------------------------------------------------------------
# 元器件库存系统（ELEM·库）
# ---------------------------------------------------------------------------
@_tool
def search_inventory(
    q: str | None = None,
    category: str | None = None,
    status: str | None = None,
    limit: int = 20,
) -> dict:
    """查询本地元器件库存系统（型号/封装/分类/库位关键字，status 取 good/warn/bad）。"""
    try:
        payload = ElemClient().parts(q=q, category=category, status=status, limit=limit)
        if isinstance(payload, dict):
            return payload
        return {"ok": True, "result": payload}
    except Exception as exc:
        return _error(exc)


@_tool
def inventory_stats() -> dict:
    """获取库存总量、品类数、预警与缺货统计。"""
    try:
        payload = ElemClient().stats()
        return payload if isinstance(payload, dict) else {"ok": True, "result": payload}
    except Exception as exc:
        return _error(exc)


@_tool
def inventory_bins() -> dict:
    """获取料盒概览（每个盒子的元件种类、在库数、健康度）。"""
    try:
        payload = ElemClient().bins()
        return payload if isinstance(payload, dict) else {"ok": True, "result": payload}
    except Exception as exc:
        return _error(exc)


# ---------------------------------------------------------------------------
# 云端工程桥接（需已登录桌面客户端；网页导出的 .epro2 可离线转换）
# ---------------------------------------------------------------------------
@_tool
def list_cloud_projects(auto_launch: bool = False, wait_seconds: int = 0) -> dict:
    """检查登录状态并列出云端工程；未登录时返回操作提示，不关闭用户窗口。"""
    try:
        session = find_logged_in_session(wait_seconds=wait_seconds, auto_launch=auto_launch)
        if not session.get("logged_in"):
            return {"ok": False, "logged_in": False, "hint": session.get("hint"), "sessions": session.get("sessions")}
        data = _list_cloud_projects(session["session_id"])
        return {"ok": True, "logged_in": True, "session_id": session["session_id"], "user": session.get("user"), **data}
    except Exception as exc:
        return _error(exc)


@_tool
def export_cloud_project(
    project_uuid: str = "",
    project_name: str = "",
    file_name: str | None = None,
    auto_launch: bool = False,
    wait_seconds: int = 0,
) -> dict:
    """把云端工程导出为 .epro2 并离线转换为 .eprj3（落到 incoming/cloud/）；可只给工程名模糊匹配。"""
    try:
        session = find_logged_in_session(wait_seconds=wait_seconds, auto_launch=auto_launch)
        if not session.get("logged_in"):
            return {"ok": False, "error": {"code": "NOT_LOGGED_IN", "message": session.get("hint") or "未登录"}, "session": session}
        sid = session["session_id"]
        uuid_value = (project_uuid or "").strip()
        matched = None
        if not uuid_value:
            listing = _list_cloud_projects(sid)
            keyword = (project_name or "").strip().lower()
            candidates = [
                p for p in listing["projects"]
                if keyword and (keyword in (p.get("friendlyName") or "").lower() or keyword in (p.get("name") or "").lower())
            ]
            exact = [p for p in candidates if (p.get("friendlyName") or "").lower() == keyword]
            if len(exact) == 1:
                matched = exact[0]
            elif len(candidates) == 1:
                matched = candidates[0]
            elif not candidates:
                return {"ok": False, "error": {"code": "PROJECT_NOT_FOUND", "message": f"未找到匹配的云端工程：{project_name}"}, "projects": listing["projects"][:50]}
            else:
                return {"ok": False, "error": {"code": "AMBIGUOUS_PROJECT", "message": "匹配到多个云端工程，请传完整 project_uuid"}, "candidates": candidates[:10]}
            uuid_value = matched["uuid"]
        name_hint = file_name or ((matched or {}).get("friendlyName") or "") or f"cloud_{uuid_value[:8]}"
        result = _export_cloud_project(uuid_value, file_name=name_hint, session_id=sid)
        if matched:
            result["project"] = matched
        return result
    except Exception as exc:
        return _error(exc)


@_tool
def convert_epro2_file(epro2_path: str, output_dir: str | None = None, name: str | None = None) -> dict:
    """离线把本地 .epro2（如网页版导出文件）拆分为 .eprj3 文件夹工程，无需登录或启动 EDA。"""
    try:
        path = Path(epro2_path).expanduser()
        if not path.is_file():
            return {"ok": False, "error": {"code": "FILE_NOT_FOUND", "message": f"文件不存在：{epro2_path}"}}
        converted = convert_local_epro2(path, output_dir=output_dir, name=name)
        return converted
    except Exception as exc:
        return _error(exc)


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(prog="lceda-schematic-mcp", description="LCEDA Schematic MCP server")
    parser.add_argument("--http", action="store_true", help="以 Streamable HTTP 方式启动（默认 stdio）")
    parser.add_argument("--host", default="127.0.0.1", help="HTTP 监听地址")
    parser.add_argument("--port", type=int, default=8765, help="HTTP 监听端口")
    parser.add_argument("--version", action="store_true", help="打印版本号")
    args = parser.parse_args()
    if args.version:
        print(__version__)
        return
    if args.http:
        try:
            from mcp.server.fastmcp import FastMCP
        except ImportError:
            print('Streamable HTTP 需要可选依赖 mcp：pip install -e ".[http]"（stdio 模式无需任何第三方依赖）', file=sys.stderr)
            raise SystemExit(2)
        app = FastMCP("lceda-schematic-mcp", instructions=INSTRUCTIONS)
        for fn in _TOOLS.values():
            app.tool()(fn)
        app.settings.host = args.host
        app.settings.port = args.port
        app.run(transport="streamable-http")
    else:
        serve_stdio(list(_TOOLS.values()), server_name="lceda-schematic-mcp", version=__version__, instructions=INSTRUCTIONS)


if __name__ == "__main__":
    main()
