"""配置加载：路径约定、CLI 探测、.env 读取。"""
from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
# src/lceda_mcp/config.py -> 仓库根目录
PROJECT_ROOT = PACKAGE_DIR.parents[1]


def _load_dotenv(path: Path) -> None:
    """极简 .env 读取，避免额外依赖；不覆盖已存在的环境变量。"""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


def find_cli() -> str:
    """探测 lceda-pro / easyeda-pro 可执行文件，找不到返回空字符串。"""
    for env_name in ("LCEDA_CLI_PATH", "EASYEDA_CLI_PATH"):
        value = os.environ.get(env_name, "").strip()
        if value and Path(value).exists():
            return value
    for name in ("lceda-pro", "lceda-pro.exe", "easyeda-pro", "easyeda-pro.exe"):
        found = shutil.which(name)
        if found:
            return found
    candidates = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "lceda-pro" / "lceda-pro.exe",
        Path("C:/Program Files/lceda-pro/lceda-pro.exe"),
        Path("C:/Program Files (x86)/lceda-pro/lceda-pro.exe"),
        Path("/Applications/lceda-pro.app/Contents/MacOS/lceda-pro"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return ""


@dataclass(frozen=True)
class Settings:
    root: Path
    data_dir: Path
    modules_dir: Path
    exports_dir: Path
    projects_dir: Path
    tmp_dir: Path
    cli_path: str
    elem_base: str
    elem_code: str


def get_settings() -> Settings:
    """读取环境变量后导出工作区路径约定。"""
    _load_dotenv(PROJECT_ROOT / ".env")
    env_root = os.environ.get("LCEDA_MCP_HOME", "").strip()
    root = Path(env_root).resolve() if env_root else PROJECT_ROOT
    data_dir = root / "data"
    return Settings(
        root=root,
        data_dir=data_dir,
        modules_dir=root / "modules",
        exports_dir=data_dir / "exports",
        projects_dir=root / "projects",
        tmp_dir=data_dir / "tmp",
        cli_path=find_cli(),
        elem_base=os.environ.get("ELEM_API_BASE", "https://me.maitu.work/api/ai").rstrip("/"),
        elem_code=os.environ.get("ELEM_API_CODE", "").strip(),
    )
