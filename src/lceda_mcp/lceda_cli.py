"""嘉立创 EDA 专业版 CLI（lceda-pro / easyeda-pro）的轻量封装。

CLI 返回统一 JSON 信封：成功 {"ok":true,"value":...}，失败 {"ok":false,"error":{...}}。
本模块只做进程调用、信封解析、会话就绪等待与 invoke 重试，不假设任何固定 API 签名。
"""
from __future__ import annotations

import json
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from .config import find_cli


class CliError(RuntimeError):
    """CLI 返回 ok=false 或无法解析输出时抛出。"""

    def __init__(self, code: str, message: str, envelope: dict | None = None):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.envelope = envelope or {}


def to_forward_slashes(path: str | Path) -> str:
    """CLI 与编辑器内 JS 都要求正斜杠路径。"""
    return str(path).replace("\\", "/")


def extract_envelope(text: str) -> dict | None:
    """从 CLI 标准输出中提取 JSON 信封（输出可能前置空行或日志）。"""
    text = (text or "").strip()
    if not text:
        return None
    start = text.find("{")
    if start == -1:
        return None
    candidates = [text[start:]]
    lines = [line for line in text[start:].splitlines() if line.strip()]
    if lines:
        candidates.append(lines[-1])
    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except Exception:
            continue
        if isinstance(data, dict):
            return data
    return None


class LcedaCli:
    def __init__(self, executable: str | None = None, default_timeout: float = 120.0):
        self.executable = executable or find_cli()
        self.default_timeout = default_timeout

    @property
    def available(self) -> bool:
        return bool(self.executable) and Path(self.executable).exists()

    def _require(self) -> str:
        if not self.available:
            raise CliError(
                "CLI_NOT_FOUND",
                "未找到 lceda-pro / easyeda-pro；请安装嘉立创 EDA 专业版桌面客户端（v4.1.70+）或设置 LCEDA_CLI_PATH",
            )
        return self.executable

    def run(self, args: list[str], timeout: float | None = None) -> dict:
        """执行 CLI 命令并返回解析后的 JSON 信封。"""
        exe = self._require()
        try:
            proc = subprocess.run(
                [exe, *args],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout or self.default_timeout,
            )
        except subprocess.TimeoutExpired as exc:
            return {
                "ok": False,
                "error": {"code": "PROCESS_TIMEOUT", "message": f"CLI 调用超时：{' '.join(args[:2])}"},
            }
        except OSError as exc:
            return {"ok": False, "error": {"code": "PROCESS_SPAWN_FAILED", "message": str(exc)}}
        envelope = extract_envelope(proc.stdout or "")
        if envelope is None:
            detail = (proc.stderr or proc.stdout or "").strip()[:2000]
            envelope = {
                "ok": proc.returncode == 0,
                "value": (proc.stdout or "").strip(),
                "error": {"code": "NON_JSON_OUTPUT", "message": detail},
            }
        envelope["_returncode"] = proc.returncode
        return envelope

    def run_checked(self, args: list[str], timeout: float | None = None) -> Any:
        envelope = self.run(args, timeout=timeout)
        if not envelope.get("ok"):
            error = envelope.get("error") or {}
            raise CliError(error.get("code", "CLI_ERROR"), error.get("message", "未知 CLI 错误"), envelope)
        return envelope.get("value")

    # ---- 基础探测 ----
    def help_text(self) -> str:
        envelope = self.run(["--help"])
        value = envelope.get("value")
        return value if isinstance(value, str) else ""

    def version_info(self) -> dict:
        """解析 --help 头部，例如 "JLCEDA Pro 4.1.140.8cc86230"。"""
        header = ""
        for line in self.help_text().splitlines():
            line = line.strip()
            if line:
                header = line
                break
        product, version = header, ""
        if " " in header:
            idx = header.rfind(" ")
            product, version = header[:idx].strip(), header[idx + 1:].strip()
        return {"product": product, "version": version, "header": header}

    def doctor(self) -> dict:
        return self.run_checked(["doctor"])

    def mode_query(self, session: str | None = None) -> dict:
        args = ["mode", "query"]
        if session:
            args += ["--session", session]
        return self.run_checked(args)

    def list_sessions(self) -> list:
        return self.run_checked(["session", "list"]) or []

    # ---- 会话管理 ----
    def open_project(
        self,
        path: str | Path | None = None,
        headless: bool = True,
        mode: str | None = None,
        wait_timeout: float = 45.0,
        wait_project: bool = True,
    ) -> dict:
        """打开工程并等待会话状态变为 alive。"""
        args = ["open"]
        if path:
            args += ["--path", to_forward_slashes(path)]
            # 本地工程统一以 HALF_OFFLINE 打开，避免 ONLINE 模式下本地工程树不加载（4.1.148 实测）
            if not mode:
                mode = "half_offline"
        args += ["--headless", "true" if headless else "false"]
        if mode:
            args += ["--mode", mode]
        value = self.run_checked(args, timeout=120)
        session_id = value.get("sessionId")
        if session_id:
            value["alive"] = self._wait_session_alive(session_id, wait_timeout)
            if path and value["alive"] and wait_project:
                # 工程树异步加载：确认 getCurrentProjectInfo / getAllSchematicsInfo 可用后再返回
                value["project_ready"] = self._wait_project_ready(session_id, min(wait_timeout, 45.0))
        return value

    def _wait_project_ready(self, session_id: str, timeout: float = 45.0) -> bool:
        """轮询等待工程树就绪（4.1.148 实测 headless 会话可能需要数秒到十余秒）。"""
        probe = """
let info = null, schs = null;
for (let i = 0; i < 20; i++) {
  try { await eda.dmt_Project.waitForReady(undefined, 1200); } catch (e) {}
  info = await eda.dmt_Project.getCurrentProjectInfo().catch(() => null);
  schs = await eda.dmt_Schematic.getAllSchematicsInfo().catch(() => null);
  if (info && info.uuid && Array.isArray(schs)) return { ready: true };
  await new Promise((r) => setTimeout(r, 500));
}
return { ready: false };
"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                value = self.invoke(session_id, code=probe, timeout_ms=int(min(30000, timeout * 1000)), retries=1)
                if isinstance(value, dict) and value.get("ready"):
                    return True
            except Exception:
                pass
            time.sleep(1.0)
        return False

    def _wait_session_alive(self, session_id: str, timeout: float) -> bool:
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                sessions = self.list_sessions()
            except Exception:
                sessions = []
            for item in sessions:
                if item.get("sessionId") == session_id and item.get("status") == "alive":
                    return True
            time.sleep(0.5)
        return False

    def close_session(self, session_id: str, destroy: bool = True) -> dict:
        args = ["session", "close", "--session", session_id]
        if destroy:
            args.append("--destroy")
        return self.run_checked(args)

    # ---- 代码执行 ----
    def invoke(
        self,
        session_id: str,
        code: str | None = None,
        code_file: str | Path | None = None,
        args: dict | None = None,
        timeout_ms: int | None = None,
        retries: int = 3,
    ) -> Any:
        """在会话内执行 JS（async 函数体）。代码过长时自动落临时文件走 --code-file。"""
        if not code and not code_file:
            raise ValueError("invoke 需要 code 或 code_file")
        temp_path: Path | None = None
        if code_file:
            source_path = Path(code_file)
        else:
            # 临时 JS 落到 data/tmp（gitignored），避免污染仓库根目录
            from .config import get_settings

            tmp_dir = get_settings().tmp_dir
            tmp_dir.mkdir(parents=True, exist_ok=True)
            fd, name = tempfile.mkstemp(prefix="invoke_", suffix=".js", dir=str(tmp_dir))
            with open(fd, "w", encoding="utf-8") as handle:
                handle.write(code or "")
            temp_path = Path(name)
            source_path = temp_path

        cmd = ["invoke", "--session", session_id, "--code-file", to_forward_slashes(source_path)]
        if args is not None:
            cmd += ["--args", json.dumps(args, ensure_ascii=False)]
        if timeout_ms:
            cmd += ["--timeout", str(int(timeout_ms))]
        process_timeout = max(45.0, ((timeout_ms or 60000) / 1000.0) + 30.0)

        try:
            last_envelope: dict = {}
            for attempt in range(max(1, retries)):
                envelope = self.run(cmd, timeout=process_timeout)
                last_envelope = envelope
                if envelope.get("ok"):
                    return envelope.get("value")
                error = envelope.get("error") or {}
                code_name = error.get("code", "")
                # 会话刚建立或切换模式时的瞬时错误，退避重试
                if code_name in ("NEED_SESSION", "SESSION_RELOADING", "REQUEST_TIMEOUT") and attempt < retries - 1:
                    time.sleep(1.0 + attempt)
                    continue
                raise CliError(code_name or "INVOKE_FAILED", error.get("message", "invoke 执行失败"), envelope)
            error = last_envelope.get("error") or {}
            raise CliError(error.get("code", "INVOKE_FAILED"), error.get("message", "invoke 执行失败"), last_envelope)
        finally:
            if temp_path is not None:
                try:
                    temp_path.unlink(missing_ok=True)
                except OSError:
                    pass

    # ---- 文档与校验 ----
    def doc_api(self, class_name: str | None = None, method_name: str | None = None, search: str | None = None) -> Any:
        args = ["doc", "api"]
        if search:
            args += ["--search", search]
        else:
            if class_name:
                args += ["--class-name", class_name]
            if method_name:
                args += ["--method-name", method_name]
        return self.run_checked(args, timeout=60)

    def doc_format(self, class_name: str | None = None, search: str | None = None) -> Any:
        args = ["doc", "format"]
        if search:
            args += ["--search", search]
        elif class_name:
            args += ["--class-name", class_name]
        return self.run_checked(args, timeout=60)

    def validate_file(self, file_path: str | Path, lenient: bool = False, max_problems: int = 100) -> dict:
        """校验 .esch2 / .epcb2 / .epan2 记录流；注意 value.ok 才是校验结论。"""
        args = ["format", "validate", "--file", to_forward_slashes(file_path), "--max-problems", str(max_problems)]
        if lenient:
            args += ["--lenient", "true"]
        return self.run_checked(args, timeout=60)
