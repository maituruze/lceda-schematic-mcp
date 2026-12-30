"""标准化原理图模块库：SQLite 索引 + modules/ 目录下的模块片段文件。"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .config import Settings, get_settings
from .eprj3 import write_minimal_project

VALID_STATUSES = ("draft", "approved", "deprecated")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS modules (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  category TEXT NOT NULL DEFAULT 'uncategorized',
  summary TEXT NOT NULL DEFAULT '',
  tags TEXT NOT NULL DEFAULT '[]',
  status TEXT NOT NULL DEFAULT 'draft',
  version INTEGER NOT NULL DEFAULT 1,
  source_project TEXT NOT NULL DEFAULT '',
  source_schematic TEXT NOT NULL DEFAULT '',
  source_page TEXT NOT NULL DEFAULT '',
  components_json TEXT NOT NULL DEFAULT '[]',
  nets_json TEXT NOT NULL DEFAULT '[]',
  record_count INTEGER NOT NULL DEFAULT 0,
  checksum TEXT NOT NULL DEFAULT '',
  fragment_dir TEXT NOT NULL DEFAULT '',
  eprj3_manifest TEXT NOT NULL DEFAULT '',
  page_file TEXT NOT NULL DEFAULT '',
  reviewer TEXT NOT NULL DEFAULT '',
  review_note TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_modules_status ON modules(status);
CREATE INDEX IF NOT EXISTS idx_modules_category ON modules(category);
"""


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return slug[:48]


class ModuleStore:
    def __init__(self, settings: Settings | None = None, db_path: Path | None = None):
        self.settings = settings or get_settings()
        self.db_path = db_path or (self.settings.data_dir / "module_library.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._migrate()
        self._conn.commit()

    def _migrate(self) -> None:
        """兼容旧库：补齐新增列。"""
        columns = {row["name"] for row in self._conn.execute("PRAGMA table_info(modules)").fetchall()}
        for column in ("eprj3_manifest", "page_file"):
            if column not in columns:
                self._conn.execute(f"ALTER TABLE modules ADD COLUMN {column} TEXT NOT NULL DEFAULT ''")

    def __enter__(self) -> "ModuleStore":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def close(self) -> None:
        self._conn.close()

    # ---- 写入 ----
    def add_module(
        self,
        name: str,
        category: str,
        summary: str = "",
        tags: list[str] | None = None,
        source_project: str = "",
        source_schematic: str = "",
        source_page: str = "",
        page_source_text: str = "",
        components: list[dict] | None = None,
        nets: list[str] | None = None,
        status: str = "draft",
        reviewer: str = "",
        review_note: str = "",
        schematic_uuid: str = "",
        page_uuid: str = "",
    ) -> dict:
        """新增模块（默认 draft，需审核后才进入 approved）。

        模块资产统一保存为可被嘉立创 EDA 专业版直接打开的 `.eprj3` 文件夹工程：
        `modules/<category>/<module-id>/<module-id>.eprj3` + `sch/<原理图>/<图页>.esch2` + `module.json`。
        """
        if status not in VALID_STATUSES:
            raise ValueError(f"非法状态：{status}")
        if status == "approved" and not reviewer.strip():
            raise ValueError("审核通过（approved）必须提供 reviewer")
        name = name.strip()
        if not name:
            raise ValueError("模块名称不能为空")
        category = (category or "uncategorized").strip().lower()

        module_id = self._unique_id(category, name)
        fragment_dir = self.settings.modules_dir / category / module_id
        fragment_dir.mkdir(parents=True, exist_ok=True)
        # 把图页封装为独立 .eprj3 模块工程（数据库统一 eprj3 格式）
        project_info = write_minimal_project(
            fragment_dir,
            name=name,
            schematic_name=source_schematic or "Schematic1",
            page_name=source_page or "P1",
            page_source=page_source_text or None,
            schematic_uuid=schematic_uuid or None,
            page_uuid=page_uuid or None,
        )

        components = components or []
        nets = nets or []
        record_count = sum(1 for line in (page_source_text or "").splitlines() if "||" in line)
        checksum = hashlib.sha256((page_source_text or "").encode("utf-8")).hexdigest()
        now = _now()

        metadata = {
            "id": module_id,
            "name": name,
            "category": category,
            "summary": summary,
            "tags": tags or [],
            "status": status,
            "version": 1,
            "source_project": source_project,
            "source_schematic": source_schematic,
            "source_page": source_page,
            "components": components,
            "nets": nets,
            "record_count": record_count,
            "checksum": checksum,
            "reviewer": reviewer,
            "review_note": review_note,
            "created_at": now,
            "updated_at": now,
            "format": "eprj3",
            "eprj3_manifest": project_info["manifest"],
            "page_file": project_info["page_file"],
        }
        (fragment_dir / "module.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
        )

        self._conn.execute(
            """INSERT INTO modules (id, name, category, summary, tags, status, version,
                    source_project, source_schematic, source_page, components_json, nets_json,
                    record_count, checksum, fragment_dir, eprj3_manifest, page_file,
                    reviewer, review_note, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                module_id,
                name,
                category,
                summary,
                json.dumps(tags or [], ensure_ascii=False),
                status,
                source_project,
                source_schematic,
                source_page,
                json.dumps(components, ensure_ascii=False),
                json.dumps(nets, ensure_ascii=False),
                record_count,
                checksum,
                fragment_dir.as_posix(),
                project_info["manifest"],
                project_info["page_file"],
                reviewer,
                review_note,
                now,
                now,
            ),
        )
        self._conn.commit()
        return self.get_module(module_id) or metadata

    def _unique_id(self, category: str, name: str) -> str:
        base_slug = _slugify(name) or f"mod-{uuid.uuid4().hex[:8]}"
        base = f"{category}-{base_slug}"
        candidate = base
        suffix = 2
        while self._conn.execute("SELECT 1 FROM modules WHERE id = ?", (candidate,)).fetchone():
            candidate = f"{base}-{suffix}"
            suffix += 1
        return candidate

    # ---- 查询 ----
    def _row_to_public(self, row: sqlite3.Row) -> dict:
        item = dict(row)
        item["tags"] = json.loads(item.pop("tags") or "[]")
        item["component_count"] = len(json.loads(item.get("components_json") or "[]"))
        item["net_count"] = len(json.loads(item.get("nets_json") or "[]"))
        return item

    def _row_to_full(self, row: sqlite3.Row) -> dict:
        item = self._row_to_public(row)
        item["components"] = json.loads(item.pop("components_json") or "[]")
        item["nets"] = json.loads(item.pop("nets_json") or "[]")
        return item

    def get_module(self, module_id: str) -> dict | None:
        row = self._conn.execute("SELECT * FROM modules WHERE id = ?", (module_id,)).fetchone()
        if row is None:
            return None
        return self._row_to_full(row)

    def search_modules(
        self,
        query: str | None = None,
        category: str | None = None,
        status: str | None = "approved",
        limit: int = 10,
    ) -> list[dict]:
        """关键词检索模块；空查询返回最新模块列表。CJK 场景用 LIKE 兜底，不依赖分词器。"""
        sql = "SELECT * FROM modules WHERE 1=1"
        params: list = []
        if status and status != "all":
            sql += " AND status = ?"
            params.append(status)
        if category:
            sql += " AND category = ?"
            params.append(category.strip().lower())
        rows = self._conn.execute(sql, params).fetchall()

        tokens = [token.lower() for token in (query or "").split() if token.strip()]
        scored: list[tuple[float, str, dict]] = []
        for row in rows:
            item = self._row_to_public(row)
            if not tokens:
                scored.append((0.0, item["updated_at"], item))
                continue
            hay_name = item["name"].lower()
            hay_category = item["category"].lower()
            hay_tags = " ".join(item["tags"]).lower()
            hay_summary = item["summary"].lower()
            hay_components = (json.dumps(item.get("components_json", ""), ensure_ascii=False) + " " +
                              row["components_json"] + " " + row["nets_json"]).lower()
            score = 0.0
            for token in tokens:
                if token in hay_name:
                    score += 4
                if token in hay_tags:
                    score += 3
                if token in hay_category:
                    score += 2
                if token in hay_summary:
                    score += 1.5
                if token in hay_components:
                    score += 1
            if score > 0:
                scored.append((score, item["updated_at"], item))

        scored.sort(key=lambda entry: (entry[0], entry[1]), reverse=True)
        results = []
        for score, _, item in scored[: max(1, limit)]:
            item.pop("components_json", None)
            item.pop("nets_json", None)
            item["score"] = round(score, 2)
            results.append(item)
        return results

    # ---- 审核 ----
    def set_status(self, module_id: str, status: str, reviewer: str = "", note: str = "") -> dict:
        if status not in VALID_STATUSES:
            raise ValueError(f"非法状态：{status}")
        if status == "approved" and not reviewer.strip():
            raise ValueError("审核通过（approved）必须提供 reviewer")
        row = self._conn.execute("SELECT fragment_dir, version FROM modules WHERE id = ?", (module_id,)).fetchone()
        if row is None:
            raise LookupError(f"模块不存在：{module_id}")
        now = _now()
        self._conn.execute(
            "UPDATE modules SET status = ?, reviewer = ?, review_note = ?, updated_at = ? WHERE id = ?",
            (status, reviewer, note, now, module_id),
        )
        self._conn.commit()
        module = self.get_module(module_id)
        # 同步更新模块片段的 module.json
        if module is not None:
            meta_path = Path(module["fragment_dir"]) / "module.json"
            if meta_path.is_file():
                try:
                    meta = json.loads(meta_path.read_text(encoding="utf-8"))
                    meta.update({"status": status, "reviewer": reviewer, "review_note": note, "updated_at": now})
                    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
                except Exception:
                    pass
        return module or {}

    def count(self, status: str | None = None) -> int:
        if status and status != "all":
            row = self._conn.execute("SELECT COUNT(*) AS c FROM modules WHERE status = ?", (status,)).fetchone()
        else:
            row = self._conn.execute("SELECT COUNT(*) AS c FROM modules").fetchone()
        return int(row["c"]) if row else 0
