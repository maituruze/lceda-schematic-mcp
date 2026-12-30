"""MCP 服务入口：对外暴露工程、项目库目录索引、校验、渲染核对与库存查询工具。"""
from __future__ import annotations

import argparse
import base64
import json
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from . import __version__
from .action_manual import write_action_manual as _write_action_manual
from .catalog import CatalogStore
from .cloud_bridge import convert_local_epro2, export_cloud_project as _export_cloud_project, find_logged_in_session, list_cloud_projects as _list_cloud_projects
from .config import Settings, get_settings
from .elem_client import ElemClient, ElemError
from .eprj3 import get_page, inspect_project as _inspect_project, load_project, resolve_project_dir, safe_file_stem, write_minimal_project
from .lceda_cli import CliError, LcedaCli, to_forward_slashes
from .mcp_core import serve_stdio

JS_DIR = Path(__file__).resolve().parent / "js"

INSTRUCTIONS = (
    "嘉立创 EDA 原理图自动化 MCP 服务。标准工作流：先 search_catalog 检索项目库目录（已有电路/芯片记录），"
    "命中则 get_circuit / get_chip 查看并用 clone_page_to_project 拷贝微调；目录无记录时用 search_library_device "
    "在嘉立创器件库搜索并用 datasheet_links 阅览数据手册典型应用，再放置绘制；最后 validate_source / export_netlist / run_erc "
    "校验，并用 export_page_png + zoom_schematic_image 做视觉核对。CLI 命令与 API 签名一律以本机 lceda-pro --help / doc 输出为准。"
)

_JS_LIB_SEARCH = r'''
const args = __CLI__.args || {};
let lastErr = null, results = null;
for (let i = 0; i < 10; i++) {
  try { results = await eda.lib_Device.search(args.keyword, undefined, undefined, undefined, args.limit || 10, 1); break; }
  catch (e) { lastErr = String((e && e.message) || e); if (!/DOCUMENT_NOT_READY/.test(lastErr)) break; await new Promise((r) => setTimeout(r, 1500)); }
}
if (!results) throw new Error(lastErr || "LIB_SEARCH_FAILED");
return (results || []).map((d) => ({
  uuid: d.uuid, libraryUuid: d.libraryUuid, name: d.name, supplierId: d.supplierId,
  symbolName: d.symbolName, symbolUuid: d.symbolUuid,
  footprintName: d.footprintName, footprintUuid: d.footprintUuid,
  manufacturer: d.manufacturer, description: d.description, classification: d.classification
}));
'''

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


def _optimize_png_file(path: Path, max_width: int = 1600, colors: int = 128) -> dict:
    """PNG 体积优化（借鉴 SayHand 的像素化/省存储思路）：限宽重采样 + 调色板量化 + optimize。"""
    try:
        from PIL import Image

        before = path.stat().st_size
        image = Image.open(path).convert("RGB")
        if image.width > max_width:
            ratio = max_width / image.width
            image = image.resize((max_width, int(image.height * ratio)), Image.LANCZOS)
        quantized = image.quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG)
        quantized.save(path, optimize=True)
        after = path.stat().st_size
        return {
            "optimized": after < before, "original_bytes": before, "saved_bytes": after,
            "width": image.width, "height": image.height,
        }
    except Exception as exc:
        return {"optimized": False, "error": str(exc)}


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
# 项目库目录索引（电路 / 芯片 / 器件记录）——先检索目录，有则拷贝微调
# ---------------------------------------------------------------------------
@_tool
def search_catalog(query: str = "", kind: str = "all", limit: int = 12) -> dict:
    """检索项目库目录索引（circuit 电路分区 / chip 芯片记录 / component 器件 / project 工程 / all）。

    绘制原理图第一步：用芯片型号（如 SHT40、ESP32-S3）或电路名称（如 温湿度、DC-BUCK、LDO）检索，
    命中后用 get_circuit / get_chip 查看详细器件与网络并拷贝微调。
    """
    try:
        with CatalogStore() as store:
            items = store.search(query=query, kind=kind, limit=limit)
            return {"ok": True, "query": query, "kind": kind, "total": len(items), "items": items}
    except Exception as exc:
        return _error(exc)


@_tool
def get_circuit(circuit_id: str) -> dict:
    """读取目录中某条电路记录：器件清单（位号/型号/封装/立创编号/坐标）、关键芯片、网络、bbox 与源工程路径。"""
    try:
        with CatalogStore() as store:
            circuit = store.get_circuit(circuit_id)
            if circuit is None:
                return {"ok": False, "error": {"code": "CIRCUIT_NOT_FOUND", "message": f"电路记录不存在：{circuit_id}"}}
            return {"ok": True, "circuit": circuit}
    except Exception as exc:
        return _error(exc)


@_tool
def get_chip(chip_id_or_mpn: str) -> dict:
    """读取芯片记录：型号/立创编号/封装/引脚连接网络/相邻外围器件/所在分区标签与源工程。"""
    try:
        with CatalogStore() as store:
            chip = store.get_chip(chip_id_or_mpn)
            if chip is None:
                return {"ok": False, "error": {"code": "CHIP_NOT_FOUND", "message": f"芯片记录不存在：{chip_id_or_mpn}"}}
            return {"ok": True, "chip": chip}
    except Exception as exc:
        return _error(exc)


@_tool
def list_library_projects() -> dict:
    """列出项目库里的完整 .eprj3 工程（原理图 + PCB）与规模统计。"""
    try:
        with CatalogStore() as store:
            projects = store.list_projects()
            return {"ok": True, "total": len(projects), "projects": projects, "stats": store.stats()}
    except Exception as exc:
        return _error(exc)


@_tool
def create_action_manual(
    title: str,
    request: str,
    project_id: str,
    project_name: str | None = None,
    directory: str | None = None,
    notes: str = "",
) -> dict:
    """根据用户需求生成/完善行动手册（含工程目录、工程名、检索关键词、复用/补齐/排版/校验计划），确认后照手册执行。"""
    try:
        info = _write_action_manual(title=title, request=request, project_id=project_id, project_name=project_name or title, directory=directory or "", notes=notes)
        return {"ok": True, **info}
    except Exception as exc:
        return _error(exc)


@_tool
def preview_library_import(query: str = "") -> dict:
    """导入项目前预检：列出云端工程并标记 库中已有 / 疑似多版本 / 疑似重复 / 需要确认，避免重复或误导入。"""
    try:
        settings = get_settings()
        with CatalogStore(settings) as store:
            library = store.list_projects()
        known_uuids = {str(p.get("source_uuid") or "") for p in library if p.get("source_uuid")}
        known_names = {(p.get("name") or "").strip().lower() for p in library}
        session = find_logged_in_session()
        if not session.get("logged_in"):
            return {"ok": False, "error": {"code": "NOT_LOGGED_IN", "message": session.get("hint") or "未登录"}, "session": session}
        listing = _list_cloud_projects(session["session_id"])
        projects = listing["projects"]
        keyword = (query or "").strip().lower()
        if keyword:
            projects = [p for p in projects if keyword in (p.get("friendlyName") or "").lower() or keyword in (p.get("uuid") or "").lower()]

        def norm(name: str) -> str:
            n = re.sub(r"(副本|备份|copy|最终稿|最终版|最新|新版|旧版|v?\d+(\.\d+)+|升级版|[-_ ]*\d+)\s*$", "", (name or "").strip(), flags=re.I)
            return re.sub(r"[\s\-_（）()【】]+", "", n).lower()

        groups: dict[str, list[dict]] = {}
        for p in listing["projects"]:
            groups.setdefault(norm(p.get("friendlyName") or ""), []).append(p)

        items = []
        for p in projects:
            name = p.get("friendlyName") or ""
            flags = []
            if p["uuid"] in known_uuids or name.strip().lower() in known_names:
                flags.append("already_in_library")
            base = norm(name)
            if len(groups.get(base, [])) > 1:
                flags.append("multi_version_or_duplicate")
            if re.search(r"(副本|备份|copy|最终|最新|v?\d+\.\d+|升级版|旧版|测试|test)", name, re.I):
                flags.append("version_like_name")
            items.append({
                "uuid": p["uuid"], "name": name, "team": p.get("teamName", ""),
                "flags": flags, "need_confirm": bool(flags),
                "suggestion": (
                    "已在库中：跳过不重复导入" if "already_in_library" in flags
                    else "存在多版本/重复：请用户确认并只导入最新版本" if "multi_version_or_duplicate" in flags
                    else "名称含版本/副本字样：导入前请确认是否为最新版本" if "version_like_name" in flags
                    else "可导入；如工程为空则跳过并询问用户"
                ),
            })
        items.sort(key=lambda x: (-len(x["flags"]), x["name"].lower()))
        return {
            "ok": True, "total": len(items),
            "need_confirm_count": sum(1 for x in items if x["need_confirm"]),
            "items": items,
            "rules": [
                "空白工程/0 图页：不导入，先询问用户",
                "疑似多版本/重复：先询问用户，只入库最新版本",
                "库中已有（同 UUID 或同名）：不重复入库",
                "导入后在 library/index 备注需人工核对，确保描述与电路内容高度贴合",
            ],
        }
    except Exception as exc:
        return _error(exc)


@_tool
def search_library_device(keyword: str, limit: int = 10, session_id: str | None = None) -> dict:
    """当目录无相关芯片时，在嘉立创 EDA 系统器件库模糊搜索（返回器件 uuid/立创编号/符号名/封装名）。"""
    try:
        cli = LcedaCli()
        owns = False
        sid = session_id
        if not sid:
            temp_dir = get_settings().tmp_dir / "lib_search_proj"
            if temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)
            info = write_minimal_project(temp_dir, name="lib_search")
            opened = cli.open_project(info["manifest"], headless=True, wait_timeout=15, wait_project=False)
            sid = opened.get("sessionId")
            if not sid:
                raise CliError("OPEN_FAILED", "无法打开临时工程会话进行器件库搜索")
            owns = True
            time.sleep(3)
        try:
            value = cli.invoke(sid, code=_JS_LIB_SEARCH, args={"keyword": keyword, "limit": max(1, min(limit, 30))}, timeout_ms=60000)
            items = value if isinstance(value, list) else []
            return {"ok": True, "keyword": keyword, "count": len(items), "items": items}
        finally:
            if owns and sid:
                try:
                    cli.close_session(sid, destroy=True)
                except Exception:
                    pass
    except Exception as exc:
        return _error(exc)


@_tool
def datasheet_links(mpn: str = "", supplier_part: str = "") -> dict:
    """给出芯片数据手册与立创商城检索链接（目录无资料时用于阅览典型应用、引脚定义与外围参数）。"""
    try:
        links = []
        if supplier_part:
            links.append({"title": "LCSC 立创商城（按立创编号搜索）", "url": f"https://www.lcsc.com/search?q={quote(supplier_part)}"})
            links.append({"title": "立创商城中文站", "url": f"https://so.szlcsc.com/global.html?k={quote(supplier_part)}"})
        if mpn:
            links.append({"title": "LCSC（按型号搜索）", "url": f"https://www.lcsc.com/search?q={quote(mpn)}"})
            links.append({"title": "Alldatasheet（数据手册）", "url": f"https://www.alldatasheet.com/view.jsp?Searchword={quote(mpn)}"})
            links.append({"title": "立创 EDA 器件搜索", "url": f"https://lceda.cn/search?keyword={quote(mpn)}"})
        return {
            "ok": True, "mpn": mpn, "supplier_part": supplier_part, "links": links,
            "note": "以原厂数据手册为准；典型应用需补齐电源去耦/上拉/I2C 地址与复位等外围，并在绘制后用 export_netlist + run_erc 复核。",
        }
    except Exception as exc:
        return _error(exc)


@_tool
def export_page_png(
    project_path: str,
    schematic: str | None = None,
    page: str | None = None,
    session_id: str | None = None,
    width: int = 2400,
    output_path: str | None = None,
) -> dict:
    """把指定原理图图页导出为 PNG（无头会话），用于视觉核对排版/连线；多页导出为 ZIP 时自动解包。"""
    try:
        result = _run_in_project(
            project_path, "export_png.js",
            args={"schematic": schematic, "page": page, "width": width},
            session_id=session_id, timeout_ms=120000,
        )
        value = result["value"] or {}
        raw = base64.b64decode(value.get("b64") or "")
        if not raw:
            return {"ok": False, "error": {"code": "EMPTY_PNG", "message": "未获取到 PNG 数据"}}
        settings = get_settings()
        default_dir = settings.root / "library" / "renders" / safe_file_stem(Path(project_path).name, "project")
        default_dir.mkdir(parents=True, exist_ok=True)
        if raw[:2] == b"PK":
            target = Path(output_path) if output_path else (default_dir / f"{safe_file_stem(Path(project_path).name, 'project')}.zip")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            extracted = []
            import zipfile
            with zipfile.ZipFile(target) as archive:
                for name in archive.namelist():
                    if name.lower().endswith(".png"):
                        out_file = target.parent / safe_file_stem(Path(name).stem, "page") + ".png"
                        out_file.write_bytes(archive.read(name))
                        extracted.append(out_file.as_posix())
            return {"ok": True, "zip": target.as_posix(), "images": extracted}
        target = Path(output_path) if output_path else (default_dir / f"{safe_file_stem(Path(value.get('name') or 'page').stem, 'page')}.png")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        optimization = _optimize_png_file(target) if target.suffix.lower() == ".png" else {}
        return {"ok": True, "image": target.as_posix(), "bytes": len(raw), "source_name": value.get("name"), "optimization": optimization}
    except Exception as exc:
        return _error(exc)


@_tool
def zoom_schematic_image(
    image_path: str,
    x: int = 0,
    y: int = 0,
    width: int | None = None,
    height: int | None = None,
    scale: float = 2.0,
    grid: int = 40,
) -> dict:
    """裁剪放大原理图渲染图局部并叠加坐标网格，输出 PNG 供视觉核对（借用 sayhand 的局部放大再确认思路）。"""
    try:
        from PIL import Image, ImageDraw

        src = Path(image_path).expanduser()
        if not src.is_file():
            return {"ok": False, "error": {"code": "FILE_NOT_FOUND", "message": f"图片不存在：{image_path}"}}
        image = Image.open(src).convert("RGB")
        full_w, full_h = image.size
        x = max(0, min(int(x), full_w - 1))
        y = max(0, min(int(y), full_h - 1))
        w = int(width) if width else (full_w - x)
        h = int(height) if height else (full_h - y)
        w = max(1, min(w, full_w - x))
        h = max(1, min(h, full_h - y))
        scale = max(0.5, min(float(scale), 6.0))
        crop = image.crop((x, y, x + w, y + h))
        out_w, out_h = max(1, int(w * scale)), max(1, int(h * scale))
        if out_w > 8000 or out_h > 8000:
            factor = min(8000 / out_w, 8000 / out_h)
            out_w, out_h = int(out_w * factor), int(out_h * factor)
            scale = scale * factor
        crop = crop.resize((out_w, out_h), Image.LANCZOS)
        if grid and grid > 0:
            draw = ImageDraw.Draw(crop)
            start_gx = ((x + grid - 1) // grid) * grid
            gx = start_gx
            while gx <= x + w:
                px = int((gx - x) * scale)
                draw.line([(px, 0), (px, out_h)], fill=(140, 170, 255), width=1)
                draw.text((px + 2, 2), str(gx), fill=(0, 0, 200))
                gx += grid
            start_gy = ((y + grid - 1) // grid) * grid
            gy = start_gy
            while gy <= y + h:
                py = int((gy - y) * scale)
                draw.line([(0, py), (out_w, py)], fill=(140, 170, 255), width=1)
                draw.text((2, py + 1), str(gy), fill=(0, 0, 200))
                gy += grid
            draw.rectangle([0, 0, out_w - 1, out_h - 1], outline=(255, 80, 80), width=2)
        out_dir = get_settings().data_dir / "renders"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"{safe_file_stem(src.stem, 'img')}_crop_{x}_{y}_{w}x{h}_x{str(round(scale, 2)).replace('.', 'p')}.png"
        crop.save(out_file)
        return {
            "ok": True, "image": out_file.as_posix(), "original_size": [full_w, full_h],
            "region": {"x": x, "y": y, "width": w, "height": h}, "scale": round(scale, 3),
            "output_size": [out_w, out_h],
        }
    except Exception as exc:
        return _error(exc)


@_tool
def clone_page_to_project(
    source_project: str,
    schematic: str,
    page: str,
    project_id: str,
    project_name: str | None = None,
    directory: str | None = None,
) -> dict:
    """把目录中某个源工程的图页整页拷贝为新的独立 .eprj3 工程（拷贝微调的起点），随后可再用 run_project_js 微调。"""
    try:
        source = load_project(source_project)
        page_info = get_page(source, schematic, page)
        source_text = page_info.file.read_text(encoding="utf-8")
        settings = get_settings()
        base_dir = Path(directory).expanduser() if directory else settings.projects_dir
        target_dir = base_dir / project_id
        if target_dir.exists() and any(target_dir.iterdir()):
            return {"ok": False, "error": {"code": "PROJECT_EXISTS", "message": f"目标目录已存在且非空：{target_dir}"}}
        info = write_minimal_project(
            target_dir,
            name=project_name or project_id,
            schematic_name=schematic,
            page_name=page_info.title,
            page_source=source_text,
        )
        return {"ok": True, "cloned_from": {"project": Path(source_project).expanduser().as_posix(), "schematic": schematic, "page": page_info.title}, "project": info}
    except Exception as exc:
        return _error(exc)


@_tool
def run_project_js(project_path: str, code: str, session_id: str | None = None, timeout_ms: int = 90000) -> dict:
    """在无头工程会话中执行 JS（async 函数体，可调用 eda.*，用于高级微调/放置/连线；写入后必须校验）。"""
    try:
        if not (code or "").strip():
            return {"ok": False, "error": {"code": "EMPTY_CODE", "message": "code 不能为空"}}
        cli = LcedaCli()
        owns = not session_id
        sid = session_id
        if owns:
            target = _resolve_open_target(project_path)
            opened = cli.open_project(target, headless=True)
            sid = opened.get("sessionId")
            if not sid:
                raise CliError("OPEN_FAILED", "无法打开工程会话")
        try:
            value = cli.invoke(sid, code=code, timeout_ms=timeout_ms)
            return {"ok": True, "session_id": sid, "result": value}
        finally:
            if owns and sid:
                try:
                    cli.close_session(sid, destroy=True)
                except Exception:
                    pass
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
