"""云端工程桥接：列出云端工程 → 下载 .epro2 → 离线转换为 .eprj3。

CLI 新起的实例默认未登录云端（sys_Environment.getUserInfo() 为空），因此云端操作需要一个
已登录的桌面客户端会话（origin:user 或已登录的 ONLINE 会话）。本模块按 3/6/12 秒退避轮询该会话，
不关闭用户窗口；导出后把原始 .epro2 与转换后的 .eprj3 都落到 `incoming/cloud/`，供模块库入库。

已验证链路（4.1.148）：本地工程 getProjectFile(epro2) → importProjectByProjectFile → 本地 .eprj3；
离线 convert_epro2_to_eprj3 生成的工程可被客户端打开且网表一致。云端列表/按 UUID 下载待登录后实测。
"""
from __future__ import annotations

import base64
import json
import subprocess
import time
from pathlib import Path

from .config import Settings, get_settings
from .epro2 import convert_epro2_to_eprj3
from .lceda_cli import CliError, LcedaCli
from .eprj3 import safe_file_stem

_JS_USER = r'''
try {
  const u = eda.sys_Environment.getUserInfo();
  return { loggedIn: !!(u && u.uuid), username: (u && u.username) || "", nickname: (u && u.nickname) || "", userUuid: (u && u.uuid) || "" };
} catch (e) { return { loggedIn: false, error: String(e && e.message || e) }; }
'''

_JS_LIST_PROJECTS = r'''
const out = { teams: [], projects: [], errors: [] };
const teams = await (async () => { try { return (await eda.dmt_Team.getAllTeamsInfo()) || []; } catch (e) { out.errors.push("teams: " + String(e && e.message || e)); return []; } })();
out.teams = teams.map((t) => ({ uuid: t.uuid, name: t.name || t.title || "" }));
const seen = new Set();
const pushProject = async (uuid, team) => {
  if (!uuid || seen.has(uuid)) return;
  seen.add(uuid);
  let info = null;
  try { info = await eda.dmt_Project.getProjectInfo(uuid); } catch (e) { out.errors.push("info: " + String(e && e.message || e)); }
  out.projects.push({
    uuid,
    friendlyName: (info && (info.friendlyName || info.name)) || "",
    name: (info && info.name) || "",
    teamUuid: (team && team.uuid) || "",
    teamName: (team && team.name) || ""
  });
};
for (const team of teams) {
  let uuids = [];
  try { uuids = (await eda.dmt_Project.getAllProjectsUuid(team.uuid)) || []; } catch (e) { out.errors.push("uuids: " + String(e && e.message || e)); }
  for (const uuid of uuids) await pushProject(uuid, team);
}
if (!out.projects.length) {
  try {
    const uuids = (await eda.dmt_Project.getAllProjectsUuid()) || [];
    for (const uuid of uuids) await pushProject(uuid, null);
  } catch (e) { out.errors.push("uuids-default: " + String(e && e.message || e)); }
}
return out;
'''

_JS_EXPORT_CHUNK = r'''
const args = __CLI__.args || {};
const key = args.projectUuid + "|" + (args.fileName || "");
globalThis.__lcedaMcpFileCache = globalThis.__lcedaMcpFileCache || {};
let file = globalThis.__lcedaMcpFileCache[key];
if (!file) {
  for (let i = 0; i < 15; i++) {
    try { file = await eda.sys_FileManager.getProjectFileByProjectUuid(args.projectUuid, args.fileName, undefined, "epro2"); } catch (e) { file = null; }
    if (file) break;
    await new Promise((r) => setTimeout(r, 1000));
  }
  if (!file) throw new Error("下载云端工程失败: 文件未返回");
  globalThis.__lcedaMcpFileCache[key] = file;
}
const size = file.size || 0;
const start = Math.max(0, args.start || 0);
const end = Math.min(size, args.end || 0);
if (end <= start) return { name: file.name || "", size, b64: "" };
const buf = new Uint8Array(await file.slice(start, end).arrayBuffer());
let s = ""; const chunk = 0x8000;
for (let i = 0; i < buf.length; i += chunk) s += String.fromCharCode.apply(null, buf.subarray(i, i + chunk));
return { name: file.name || "", size, start, end, b64: btoa(s) };
'''

_JS_EXPORT_PROJECT = r'''
const args = __CLI__.args || {};
const fileName = args.fileName || "cloud_export";
let file = null;
let lastError = null;
for (let i = 0; i < 12; i++) {
  try {
    file = await eda.sys_FileManager.getProjectFileByProjectUuid(args.projectUuid, fileName, undefined, "epro2");
  } catch (e) {
    lastError = String(e && e.message || e);
    file = null;
  }
  if (file) break;
  await new Promise((r) => setTimeout(r, 1000));
}
if (!file) throw new Error("获取云端工程文件失败：" + (lastError || "getProjectFileByProjectUuid returned undefined"));
const b64 = await new Promise((resolve, reject) => {
  const reader = new FileReader();
  reader.onload = () => resolve(String(reader.result).split(",")[1] || "");
  reader.onerror = () => reject(reader.error || new Error("FileReader error"));
  reader.readAsDataURL(file);
});
return { name: file.name || (fileName + ".epro2"), size: file.size || 0, b64 };
'''


def session_user(cli: LcedaCli, session_id: str) -> dict:
    value = cli.invoke(session_id, code=_JS_USER, timeout_ms=20000)
    return value if isinstance(value, dict) else {"loggedIn": False}


def find_logged_in_session(
    cli: LcedaCli | None = None,
    wait_seconds: float = 0.0,
    auto_launch: bool = False,
) -> dict:
    """查找可用的已登录 ONLINE 会话。

    返回 {found, logged_in, session_id, user, sessions, launched, waited_seconds, hint}。
    等待采用 3/6/12 秒退避（沿用流式/调度思路，避免高频轮询）。
    """
    cli = cli or LcedaCli()
    result: dict = {
        "found": False,
        "logged_in": False,
        "session_id": None,
        "user": {},
        "sessions": [],
        "launched": False,
        "waited_seconds": 0,
        "hint": "",
    }
    if not cli.available:
        result["hint"] = "未找到 lceda-pro / easyeda-pro 可执行文件"
        return result

    deadline = time.time() + max(0.0, wait_seconds)
    delay = 3.0
    launched = False
    start = time.time()
    while True:
        try:
            sessions = cli.list_sessions()
        except Exception:
            sessions = []
        online_alive = [
            item for item in sessions
            if isinstance(item, dict)
            and item.get("status") == "alive"
            and str(item.get("mode", "ONLINE")).upper() in ("ONLINE", "")
        ]
        result["sessions"] = [
            {k: item.get(k) for k in ("sessionId", "origin", "status", "mode", "title", "path")}
            for item in sessions if isinstance(item, dict)
        ]
        # origin:user 优先（通常是已登录的桌面窗口）
        online_alive.sort(key=lambda item: 0 if item.get("origin") == "user" else 1)
        for item in online_alive:
            sid = str(item.get("sessionId") or "")
            if not sid:
                continue
            try:
                user = session_user(cli, sid)
            except (CliError, Exception):
                user = {"loggedIn": False}
            if user.get("loggedIn"):
                result.update({
                    "found": True,
                    "logged_in": True,
                    "session_id": sid,
                    "user": user,
                    "waited_seconds": round(time.time() - start, 1),
                })
                return result

        if auto_launch and not launched and not online_alive:
            try:
                subprocess.Popen([cli.executable], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
                launched = True
                result["launched"] = True
            except OSError:
                pass

        remaining = deadline - time.time()
        if remaining <= 0:
            break
        sleep_for = min(delay, remaining)
        time.sleep(sleep_for)
        delay = min(delay * 2, 12.0)

    result["waited_seconds"] = round(time.time() - start, 1)
    if online_alive:
        result["hint"] = "已检测到桌面客户端窗口，但当前未登录嘉立创账号：请先在客户端登录（扫码/账号），再重试导出；也可从网页版下载 .epro2 后用 convert_epro2_file 离线转换"
    else:
        result["hint"] = "未检测到已登录的桌面客户端会话：请打开并登录嘉立创 EDA 专业版桌面客户端后重试；或从网页版导出 .epro2 后用 convert_epro2_file 离线转换"
    return result


def list_cloud_projects(session_id: str, cli: LcedaCli | None = None) -> dict:
    """通过已登录会话列出云端工程（团队 → 工程 UUID → 简略信息）。"""
    cli = cli or LcedaCli()
    value = cli.invoke(session_id, code=_JS_LIST_PROJECTS, timeout_ms=90000)
    if not isinstance(value, dict):
        raise CliError("CLOUD_LIST_FAILED", "云端工程列表返回格式异常")
    projects = value.get("projects") or []
    projects.sort(key=lambda item: (item.get("friendlyName") or "").lower())
    return {
        "teams": value.get("teams") or [],
        "projects": projects,
        "errors": value.get("errors") or [],
        "count": len(projects),
    }


def download_cloud_epro2(session_id: str, project_uuid: str, file_name: str, cli: LcedaCli | None = None, timeout_ms: int = 240000) -> dict:
    """按工程 UUID 下载 .epro2 归档并返回 {name, size, bytes(b64 decoded)}（不落盘）。"""
    cli = cli or LcedaCli()
    value = cli.invoke(
        session_id,
        code=_JS_EXPORT_PROJECT,
        args={"projectUuid": project_uuid, "fileName": file_name},
        timeout_ms=timeout_ms,
    )
    if not isinstance(value, dict) or not value.get("b64"):
        raise CliError("CLOUD_DOWNLOAD_FAILED", "未获取到云端工程文件内容")
    raw = base64.b64decode(value["b64"])
    return {"name": str(value.get("name") or f"{file_name}.epro2"), "size": len(raw), "bytes": raw}


def download_cloud_epro2_chunked(
    session_id: str,
    project_uuid: str,
    file_name: str,
    cli: LcedaCli | None = None,
    chunk_size: int = 3_500_000,
) -> dict:
    """分块下载 .epro2（绕过 invoke 单次结果 8MB 上限），返回 {name, size, bytes}。"""
    cli = cli or LcedaCli()
    meta = cli.invoke(session_id, code=_JS_EXPORT_CHUNK, args={"projectUuid": project_uuid, "fileName": file_name, "start": 0, "end": 0}, timeout_ms=120000)
    if not isinstance(meta, dict):
        raise CliError("CLOUD_DOWNLOAD_FAILED", "获取工程文件信息失败")
    total = int(meta.get("size") or 0)
    if total <= 0:
        raise CliError("CLOUD_DOWNLOAD_FAILED", "工程文件为空或无法获取")
    buffer = bytearray()
    start = 0
    while start < total:
        end = min(total, start + chunk_size)
        part = cli.invoke(
            session_id, code=_JS_EXPORT_CHUNK,
            args={"projectUuid": project_uuid, "fileName": file_name, "start": start, "end": end},
            timeout_ms=180000,
        )
        if not isinstance(part, dict) or not part.get("b64"):
            raise CliError("CLOUD_DOWNLOAD_FAILED", f"分块 {start}-{end} 下载失败")
        buffer.extend(base64.b64decode(part["b64"]))
        start = end
    return {"name": str(meta.get("name") or f"{file_name}.epro2"), "size": len(buffer), "bytes": bytes(buffer)}


def export_cloud_project(
    project_uuid: str,
    file_name: str | None = None,
    settings: Settings | None = None,
    session_id: str | None = None,
    auto_launch: bool = False,
    wait_seconds: float = 0.0,
) -> dict:
    """云端工程 → 原始 .epro2 + 转换后的 .eprj3（落在 incoming/cloud/）。"""
    settings = settings or get_settings()
    cli = LcedaCli()
    session = session_id
    if not session:
        found = find_logged_in_session(cli, wait_seconds=wait_seconds, auto_launch=auto_launch)
        if not found.get("logged_in"):
            return {"ok": False, "error": {"code": "NOT_LOGGED_IN", "message": found.get("hint") or "未登录云端"}, "session": found}
        session = found["session_id"]

    stem = safe_file_stem(file_name or f"cloud_{project_uuid[:8]}", f"cloud_{project_uuid[:8]}")
    cloud_dir = settings.root / "incoming" / "cloud"
    cloud_dir.mkdir(parents=True, exist_ok=True)
    try:
        downloaded = download_cloud_epro2(session, project_uuid, stem, cli=cli)
        epro2_path = cloud_dir / f"{stem}.epro2"
        epro2_path.write_bytes(downloaded["bytes"])
        converted = convert_epro2_to_eprj3(epro2_path, output_dir=cloud_dir, name=stem)
        return {
            "ok": True,
            "project_uuid": project_uuid,
            "session_id": session,
            "epro2_path": epro2_path.as_posix(),
            "epro2_bytes": len(downloaded["bytes"]),
            "eprj3": converted,
        }
    except CliError as exc:
        if exc.code != "RESULT_TOO_LARGE":
            raise
    # 大工程（base64 超过 invoke 8MB 结果上限）：分块传输 .epro2 再离线转 .eprj3
    epro2_path = cloud_dir / f"{stem}.epro2"
    downloaded = download_cloud_epro2_chunked(session, project_uuid, stem, cli=cli)
    epro2_path.write_bytes(downloaded["bytes"])
    converted = convert_epro2_to_eprj3(epro2_path, output_dir=cloud_dir, name=stem)
    return {
        "ok": True,
        "project_uuid": project_uuid,
        "session_id": session,
        "mode": "chunked_download",
        "epro2_path": epro2_path.as_posix(),
        "epro2_bytes": len(downloaded["bytes"]),
        "eprj3": converted,
    }


def convert_local_epro2(file_path: str | Path, output_dir: str | Path | None = None, name: str | None = None) -> dict:
    """离线转换本地 .epro2（网页版/客户端下载的归档）为 .eprj3，默认输出到 incoming/cloud/。"""
    settings = get_settings()
    target_dir = Path(output_dir).expanduser() if output_dir else (settings.root / "incoming" / "cloud")
    target_dir.mkdir(parents=True, exist_ok=True)
    return convert_epro2_to_eprj3(file_path, output_dir=target_dir, name=name)
