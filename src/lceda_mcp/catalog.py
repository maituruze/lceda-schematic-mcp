"""项目库与电路/芯片目录索引（catalog）。

设计目标（2026-12-30 用户校正）：
- `library/projects/<slug>/` 保存完整 `.eprj3` 工程（原理图 + PCB），作为唯一事实源；
- 不把图页拆成独立模块，而是为工程建立**目录/索引**：项目、图页、器件、芯片、电路（功能分区）——
  绘制原理图时先检索目录，有相关电路或芯片记录就拷贝微调；
- 芯片记录带型号、封装、立创编号、引脚网络、相邻外围器件与所在分区标签；
- 索引落 SQLite（data/catalog.db，可重建）+ 可读文档（library/index/<slug>.md + catalog.json）。
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import Settings, get_settings
from .eprj3 import Component, load_project

NET_FLAG_PART_ID = "pid8a0e77bacb214e"
TRIVIAL_LABELS = {"nc", "n/c", "lsi", "hsi", "1", "2", "3", "4", "5"}

_SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
  id TEXT PRIMARY KEY, name TEXT, slug TEXT, path TEXT, manifest TEXT,
  source TEXT, source_uuid TEXT, exported_at TEXT, description TEXT, tags_json TEXT,
  schematic_count INTEGER, page_count INTEGER, pcb_count INTEGER,
  component_count INTEGER, net_count INTEGER, updated_at TEXT
);
CREATE TABLE IF NOT EXISTS pages (
  id TEXT PRIMARY KEY, project_id TEXT, schematic TEXT, title TEXT, file TEXT,
  real_component_count INTEGER, component_count INTEGER, net_count INTEGER, texts_json TEXT,
  pcbs_json TEXT
);
CREATE TABLE IF NOT EXISTS components (
  id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT, schematic TEXT, page_title TEXT,
  designator TEXT, name TEXT, value TEXT, mpn TEXT, supplier_part TEXT, footprint TEXT,
  description TEXT, x REAL, y REAL, is_chip INTEGER DEFAULT 0, nets_json TEXT, nearest_label TEXT
);
CREATE TABLE IF NOT EXISTS chips (
  id TEXT PRIMARY KEY, project_id TEXT, schematic TEXT, page_title TEXT, designator TEXT,
  mpn TEXT, name TEXT, supplier_part TEXT, footprint TEXT, description TEXT, pin_count INTEGER,
  nets_json TEXT, neighbors_json TEXT, nearest_label TEXT, keywords TEXT
);
CREATE TABLE IF NOT EXISTS circuits (
  id TEXT PRIMARY KEY, project_id TEXT, schematic TEXT, page_title TEXT, title TEXT, kind TEXT,
  summary TEXT, keywords TEXT, components_json TEXT, chips_json TEXT, nets_json TEXT,
  bbox_json TEXT, source_file TEXT
);
CREATE INDEX IF NOT EXISTS idx_chips_project ON chips(project_id);
CREATE INDEX IF NOT EXISTS idx_circuits_project ON circuits(project_id);
"""


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slugify(text: str, fallback: str = "item") -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    if not slug:
        slug = fallback
    return slug[:48]


def _short_hash(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def _parse_netlist(netlist: dict) -> dict[str, list[dict]]:
    """把 JLCEDA 网表归约为按位号索引的器件信息列表（同一位号可能来自不同板/图页）。"""
    result: dict[str, list[dict]] = defaultdict(list)
    if not isinstance(netlist, dict):
        return result
    components = netlist.get("components") or {}
    if not isinstance(components, dict):
        return result
    for uid, comp in components.items():
        if not isinstance(comp, dict):
            continue
        props = comp.get("props") or {}
        designator = str(props.get("Designator") or uid)
        pins_raw = comp.get("pinInfoMap") or {}
        pins: dict[str, dict] = {}
        if isinstance(pins_raw, dict):
            for pin_no, pin in pins_raw.items():
                if not isinstance(pin, dict):
                    continue
                pins[str(pin.get("number") or pin_no)] = {
                    "name": str(pin.get("name") or ""),
                    "net": str(pin.get("net") or ""),
                }
        nets = sorted({p["net"] for p in pins.values() if p["net"]})
        result[designator].append({
            "uid": uid,
            "designator": designator,
            "name": str(props.get("DeviceName") or props.get("Name") or ""),
            "mpn": str(props.get("Manufacturer Part") or ""),
            "supplier_part": str(props.get("Supplier Part") or ""),
            "footprint": str(props.get("FootprintName") or props.get("Footprint") or ""),
            "description": str(props.get("Description") or ""),
            "pin_count": len(pins),
            "pins": pins,
            "nets": nets,
        })
    return result


def _pick_netlist_entry(entries: list[dict] | None, fallback_pin_count: int = 0) -> dict | None:
    if not entries:
        return None
    if len(entries) == 1:
        return entries[0]
    # 同位号在多块板/多页出现时，优先选引脚数接近的一个
    return min(entries, key=lambda e: abs((e.get("pin_count") or 0) - fallback_pin_count))


def _nearest_text(x: float, y: float, items: list[dict]) -> tuple[str | None, float | None]:
    best_text, best_dist = None, None
    for item in items:
        text = (item.get("text") or "").strip()
        if not text or text.lower() in TRIVIAL_LABELS:
            continue
        dist = math.hypot(float(item.get("x") or 0) - x, float(item.get("y") or 0) - y)
        if best_dist is None or dist < best_dist:
            best_text, best_dist = text, dist
    return best_text, best_dist


class CatalogStore:
    def __init__(self, settings: Settings | None = None, db_path: Path | None = None):
        self.settings = settings or get_settings()
        self.db_path = db_path or (self.settings.data_dir / "catalog.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "CatalogStore":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    # ------------------------------------------------------------------ 写
    def clear_project(self, project_id: str) -> None:
        self._conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        self._conn.execute("DELETE FROM pages WHERE project_id = ?", (project_id,))
        self._conn.execute("DELETE FROM components WHERE project_id = ?", (project_id,))
        self._conn.execute("DELETE FROM chips WHERE project_id = ?", (project_id,))
        self._conn.execute("DELETE FROM circuits WHERE project_id = ?", (project_id,))
        self._conn.commit()

    def save_project(
        self,
        project_id: str,
        project_row: dict,
        pages: list[dict],
        components: list[dict],
        chips: list[dict],
        circuits: list[dict],
    ) -> None:
        self.clear_project(project_id)
        conn = self._conn
        conn.execute(
            """INSERT INTO projects (id, name, slug, path, manifest, source, source_uuid, exported_at,
                    description, tags_json, schematic_count, page_count, pcb_count,
                    component_count, net_count, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                project_id, project_row.get("name"), project_row.get("slug"), project_row.get("path"),
                project_row.get("manifest"), project_row.get("source", ""), project_row.get("source_uuid", ""),
                project_row.get("exported_at", ""), project_row.get("description", ""),
                json.dumps(project_row.get("tags") or [], ensure_ascii=False),
                project_row.get("schematic_count", 0), project_row.get("page_count", 0),
                project_row.get("pcb_count", 0), project_row.get("component_count", 0),
                project_row.get("net_count", 0), _now(),
            ),
        )
        conn.executemany(
            """INSERT INTO pages (id, project_id, schematic, title, file, real_component_count,
                    component_count, net_count, texts_json, pcbs_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    p["id"], p["project_id"], p["schematic"], p["title"], p["file"],
                    p.get("real_component_count", 0), p.get("component_count", 0), p.get("net_count", 0),
                    json.dumps(p.get("texts") or [], ensure_ascii=False),
                    json.dumps(p.get("pcbs") or [], ensure_ascii=False),
                )
                for p in pages
            ],
        )
        conn.executemany(
            """INSERT INTO components (project_id, schematic, page_title, designator, name, value, mpn,
                    supplier_part, footprint, description, x, y, is_chip, nets_json, nearest_label)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    c["project_id"], c["schematic"], c["page_title"], c.get("designator", ""), c.get("name", ""),
                    c.get("value", ""), c.get("mpn", ""), c.get("supplier_part", ""), c.get("footprint", ""),
                    c.get("description", ""), c.get("x", 0.0), c.get("y", 0.0), 1 if c.get("is_chip") else 0,
                    json.dumps(c.get("nets") or [], ensure_ascii=False), c.get("nearest_label") or "",
                )
                for c in components
            ],
        )
        conn.executemany(
            """INSERT INTO chips (id, project_id, schematic, page_title, designator, mpn, name,
                    supplier_part, footprint, description, pin_count, nets_json, neighbors_json,
                    nearest_label, keywords) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    c["id"], c["project_id"], c["schematic"], c["page_title"], c["designator"], c.get("mpn", ""),
                    c.get("name", ""), c.get("supplier_part", ""), c.get("footprint", ""), c.get("description", ""),
                    c.get("pin_count", 0), json.dumps(c.get("nets") or [], ensure_ascii=False),
                    json.dumps(c.get("neighbors") or [], ensure_ascii=False), c.get("nearest_label") or "",
                    c.get("keywords", ""),
                )
                for c in chips
            ],
        )
        conn.executemany(
            """INSERT INTO circuits (id, project_id, schematic, page_title, title, kind, summary, keywords,
                    components_json, chips_json, nets_json, bbox_json, source_file)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    c["id"], c["project_id"], c["schematic"], c["page_title"], c["title"], c.get("kind", "label"),
                    c.get("summary", ""), c.get("keywords", ""),
                    json.dumps(c.get("components") or [], ensure_ascii=False),
                    json.dumps(c.get("chips") or [], ensure_ascii=False),
                    json.dumps(c.get("nets") or [], ensure_ascii=False),
                    json.dumps(c.get("bbox") or {}, ensure_ascii=False),
                    c.get("source_file", ""),
                )
                for c in circuits
            ],
        )
        conn.commit()

    # ------------------------------------------------------------------ 读
    def list_projects(self) -> list[dict]:
        rows = self._conn.execute("SELECT * FROM projects ORDER BY name").fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["tags"] = json.loads(item.pop("tags_json") or "[]")
            result.append(item)
        return result

    def get_project(self, project_id: str) -> dict | None:
        row = self._conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if row is None:
            row = self._conn.execute("SELECT * FROM projects WHERE slug = ? OR name = ?", (project_id, project_id)).fetchone()
        if row is None:
            return None
        item = dict(row)
        item["tags"] = json.loads(item.pop("tags_json") or "[]")
        item["pages"] = [dict(r) for r in self._conn.execute("SELECT * FROM pages WHERE project_id = ? ORDER BY schematic, title", (item["id"],)).fetchall()]
        return item

    def stats(self) -> dict:
        counts = {}
        for table in ("projects", "pages", "components", "chips", "circuits"):
            counts[table] = int(self._conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
        counts["chips_by_project"] = {
            row["project_id"]: row["c"]
            for row in self._conn.execute("SELECT project_id, COUNT(*) AS c FROM chips GROUP BY project_id").fetchall()
        }
        counts["circuits_by_project"] = {
            row["project_id"]: row["c"]
            for row in self._conn.execute("SELECT project_id, COUNT(*) AS c FROM circuits GROUP BY project_id").fetchall()
        }
        return counts

    def get_circuit(self, circuit_id: str) -> dict | None:
        row = self._conn.execute("SELECT * FROM circuits WHERE id = ?", (circuit_id,)).fetchone()
        if row is None:
            row = self._conn.execute("SELECT * FROM circuits WHERE id LIKE ? LIMIT 1", (f"%{circuit_id}%",)).fetchone()
        if row is None:
            return None
        item = dict(row)
        for key in ("components", "chips", "nets", "bbox"):
            item[key] = json.loads(item.pop(f"{key}_json") or ("{}" if key == "bbox" else "[]"))
        project = self.get_project(item["project_id"])
        if project:
            item["project_name"] = project["name"]
            item["project_path"] = project["path"]
            item["manifest"] = project["manifest"]
        return item

    def get_chip(self, query: str) -> dict | None:
        row = self._conn.execute("SELECT * FROM chips WHERE id = ?", (query,)).fetchone()
        if row is None:
            row = self._conn.execute(
                "SELECT * FROM chips WHERE lower(designator) = lower(?) OR lower(mpn) = lower(?) ORDER BY project_id LIMIT 1",
                (query, query),
            ).fetchone()
        if row is None:
            row = self._conn.execute(
                "SELECT * FROM chips WHERE lower(mpn) LIKE lower(?) OR lower(name) LIKE lower(?) OR keywords LIKE ? ORDER BY project_id LIMIT 1",
                (f"%{query}%", f"%{query}%", f"%{query}%"),
            ).fetchone()
        if row is None:
            return None
        item = dict(row)
        item["nets"] = json.loads(item.pop("nets_json") or "[]")
        item["neighbors"] = json.loads(item.pop("neighbors_json") or "[]")
        project = self.get_project(item["project_id"])
        if project:
            item["project_name"] = project["name"]
            item["manifest"] = project["manifest"]
        return item

    def search(self, query: str = "", kind: str = "all", limit: int = 12) -> list[dict]:
        """统一检索：circuits / chips / components / projects。空 query 返回最新/关键条目。"""
        query = (query or "").strip()
        tokens = [t.lower() for t in query.split() if t.strip()]
        kinds = {"all", "circuit", "chip", "component", "project"}
        kind = (kind or "all").lower()
        if kind not in kinds:
            kind = "all"
        results: list[dict] = []

        if kind in ("all", "circuit"):
            for row in self._conn.execute("SELECT * FROM circuits").fetchall():
                hay_title = (row["title"] or "").lower()
                hay_kw = (row["keywords"] or "").lower()
                hay_sum = (row["summary"] or "").lower()
                score = 0.0
                if not tokens:
                    score = 1.0
                for token in tokens:
                    if token in hay_title:
                        score += 5
                    if token in hay_kw:
                        score += 3
                    if token in hay_sum:
                        score += 1.5
                if score > 0:
                    results.append({
                        "kind": "circuit", "id": row["id"], "title": row["title"],
                        "project_id": row["project_id"], "project": row["project_id"],
                        "schematic": row["schematic"], "page": row["page_title"],
                        "summary": (row["summary"] or "")[:300], "score": round(score, 2),
                    })

        if kind in ("all", "chip"):
            for row in self._conn.execute("SELECT * FROM chips").fetchall():
                hay_mpn = (row["mpn"] or "").lower()
                hay_name = (row["name"] or "").lower()
                hay_kw = (row["keywords"] or "").lower()
                hay_dsn = (row["designator"] or "").lower()
                score = 0.0
                if not tokens:
                    score = 0.8
                for token in tokens:
                    if token in hay_mpn:
                        score += 6
                    if token in hay_name:
                        score += 4
                    if token in hay_kw:
                        score += 2
                    if token == hay_dsn:
                        score += 3
                if score > 0:
                    results.append({
                        "kind": "chip", "id": row["id"], "title": f"{row['designator']} {row['mpn'] or row['name']}".strip(),
                        "project_id": row["project_id"], "project": row["project_id"],
                        "schematic": row["schematic"], "page": row["page_title"],
                        "summary": f"封装 {row['footprint'] or '-'} | 立创 {row['supplier_part'] or '-'} | 分区 {row['nearest_label'] or '-'}",
                        "score": round(score, 2),
                    })

        if kind in ("all", "component"):
            for row in self._conn.execute(
                "SELECT project_id, schematic, page_title, designator, name, value, mpn, supplier_part, footprint, nearest_label FROM components"
            ).fetchall():
                hay = " ".join(str(row[k] or "") for k in ("designator", "name", "value", "mpn", "supplier_part", "footprint", "nearest_label")).lower()
                if not tokens:
                    continue
                score = sum(4 if token in hay else 0 for token in tokens)
                if score > 0:
                    results.append({
                        "kind": "component", "id": f"{row['project_id']}|{row['schematic']}|{row['page_title']}|{row['designator']}",
                        "title": f"{row['designator']} {row['mpn'] or row['name'] or ''} {row['value'] or ''}".strip(),
                        "project_id": row["project_id"], "project": row["project_id"],
                        "schematic": row["schematic"], "page": row["page_title"],
                        "summary": f"封装 {row['footprint'] or '-'} | 立创 {row['supplier_part'] or '-'} | 分区 {row['nearest_label'] or '-'}",
                        "score": round(score * 0.8, 2),
                    })

        if kind in ("all", "project"):
            for row in self._conn.execute("SELECT * FROM projects").fetchall():
                hay = f"{row['name']} {row['slug']} {row['description']} {row['source']}".lower()
                score = 0.0
                if not tokens:
                    score = 0.5
                for token in tokens:
                    if token in hay:
                        score += 4
                if score > 0:
                    results.append({
                        "kind": "project", "id": row["id"], "title": row["name"],
                        "project_id": row["id"], "project": row["id"],
                        "schematic": "", "page": "",
                        "summary": f"{row['page_count']} 图页 / {row['pcb_count']} PCB / {row['component_count']} 器件 / {row['net_count']} 网络",
                        "score": round(score, 2),
                    })

        results.sort(key=lambda item: (-item["score"], item["kind"], item["title"]))
        return results[: max(1, limit)]

    def circuits_for_project(self, project_id: str) -> list[dict]:
        rows = self._conn.execute(
            "SELECT id, project_id, schematic, page_title, title, kind, summary FROM circuits WHERE project_id = ? ORDER BY page_title, title",
            (project_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def chips_for_project(self, project_id: str) -> list[dict]:
        rows = self._conn.execute(
            "SELECT id, project_id, schematic, page_title, designator, mpn, name, supplier_part, footprint, pin_count, nearest_label FROM chips WHERE project_id = ? ORDER BY page_title, designator",
            (project_id,),
        ).fetchall()
        return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# 入库（离线解析 + 网表补全 + 电路/芯片索引）
# ---------------------------------------------------------------------------
def ingest_project_into_catalog(
    store: CatalogStore,
    project_dir: str | Path,
    slug: str,
    name: str | None = None,
    source: str = "",
    source_uuid: str = "",
    exported_at: str = "",
    description: str = "",
    tags: list[str] | None = None,
    netlist: dict | None = None,
) -> dict:
    """解析一个完整 `.eprj3` 工程并写入 catalog 索引。"""
    project = load_project(project_dir)
    project_dir = Path(project_dir).resolve()
    manifest = Path(project["manifest"]).resolve()
    display_name = name or project["name"] or slug
    netlist_index = _parse_netlist(netlist) if netlist else {}

    components_rows: list[dict] = []
    chip_rows: list[dict] = []
    circuit_rows: list[dict] = []
    page_rows: list[dict] = []
    all_nets: set[str] = set()
    seen_chip_ids: set[str] = set()
    seen_circuit_ids: set[str] = set()

    def unique_circuit_id(candidate: str) -> str:
        cid = candidate
        suffix = 2
        while cid in seen_circuit_ids:
            cid = f"{candidate}-{suffix}"
            suffix += 1
        seen_circuit_ids.add(cid)
        return cid

    # 供芯片邻域计算：designator -> nets
    nets_by_designator: dict[str, set[str]] = defaultdict(set)
    chips_by_designator: dict[str, dict] = {}

    for sch in project["schematics"]:
        for page in sch["pages"]:
            page_id = f"{slug}:{sch['name']}:{page.title}"
            text_items = page.text_items or [{"text": t, "x": 0.0, "y": 0.0} for t in page.texts]

            def _is_block_label(raw: str) -> bool:
                t = (raw or "").strip()
                if len(t) < 2 or len(t) > 32 or "\n" in t:
                    return False
                if t.lower() in TRIVIAL_LABELS:
                    return False
                # 排除引脚/电压类标注（如 “06 UART0 / 3.3 V”），它们不是功能分区标题
                if re.match(r"^\d{1,2}\s+\S.*/\s*[\d.]+\s*V\s*$", t, re.I):
                    return False
                if not re.search(r"[\u4e00-\u9fff]", t) and re.search(r"(/|&|\+)\s*[\d.]+\s*V\s*$", t, re.I):
                    return False
                # 排除纯接口/引脚名标注（如 UART0、I2C、GPIO1），它们不是功能分区标题
                if re.match(r"^(uart|usart|i2c|iic|spi|usb|can|swd|gpio|io|tx|rx|txd|rxd|en|boot|reset|nrst)\d*$", t, re.I):
                    return False
                return True

            meaningful_items = [it for it in text_items if _is_block_label(it.get("text") or "")]
            real_components: list[Component] = [c for c in page.components if c.part_id != NET_FLAG_PART_ID]
            page_netmap: dict[str, set[str]] = {}

            # 1) 器件 + 芯片
            for comp in real_components:
                designator = comp.designator or ""
                fallback_pins = 0
                nl_entry = _pick_netlist_entry(netlist_index.get(designator), fallback_pins) if designator else None
                nets = set(nl_entry["nets"]) if nl_entry else set()
                mpn = (nl_entry or {}).get("mpn") or comp.manufacturer_part or ""
                supplier_part = (nl_entry or {}).get("supplier_part") or comp.supplier_part or ""
                footprint = (nl_entry or {}).get("footprint") or comp.footprint or ""
                name_str = (nl_entry or {}).get("name") or comp.name or ""
                pin_count = (nl_entry or {}).get("pin_count") or 0
                nearest_label, _ = _nearest_text(comp.x, comp.y, meaningful_items)
                is_chip = bool(re.match(r"^(U|IC|MOD|M)\d+", designator or "")) and (pin_count >= 3 or pin_count == 0)
                # 排除纯电感/接线端子这类被命名为 U 的两脚件：有 3+ 引脚或属于常见功能器件名
                if is_chip and pin_count and pin_count < 3:
                    is_chip = False
                page_netmap.setdefault(designator, set()).update(nets)
                nets_by_designator[designator].update(nets)
                components_rows.append({
                    "project_id": slug, "schematic": sch["name"], "page_title": page.title,
                    "designator": designator, "name": name_str, "value": comp.value or "",
                    "mpn": mpn, "supplier_part": supplier_part, "footprint": footprint,
                    "description": comp.description or (nl_entry or {}).get("description", ""),
                    "x": comp.x, "y": comp.y, "is_chip": is_chip, "nets": sorted(nets),
                    "nearest_label": nearest_label or "",
                })
                if is_chip and designator:
                    chip_id = f"{slug}-{designator.lower()}-{_slugify(mpn or name_str or 'chip', fallback='chip')}"
                    base_id = chip_id
                    suffix = 2
                    while chip_id in seen_chip_ids:
                        chip_id = f"{base_id}-{suffix}"
                        suffix += 1
                    seen_chip_ids.add(chip_id)
                    pins = (nl_entry or {}).get("pins") or {}
                    chip = {
                        "id": chip_id, "project_id": slug, "schematic": sch["name"], "page_title": page.title,
                        "designator": designator, "mpn": mpn, "name": name_str,
                        "supplier_part": supplier_part, "footprint": footprint,
                        "description": comp.description or (nl_entry or {}).get("description", ""),
                        "pin_count": pin_count, "nets": sorted(nets), "pins": pins,
                        "neighbors": [], "nearest_label": nearest_label or "",
                        "keywords": " ".join(filter(None, [slug, display_name, designator, mpn, name_str, supplier_part, footprint, nearest_label or "", " ".join(sorted(nets))])),
                    }
                    chip_rows.append(chip)
                    chips_by_designator[designator] = chip

            all_nets.update(page.nets)
            page_rows.append({
                "id": page_id, "project_id": slug, "schematic": sch["name"], "title": page.title,
                "file": page.file.relative_to(project_dir).as_posix(),
                "real_component_count": len(real_components), "component_count": len(page.components),
                "net_count": len(page.nets), "texts": page.texts,
            })

            # 2) 按分区标签构图（每个 TEXT 标签吸纳最近的真实器件；重复标签合并）
            label_groups: list[dict] = []
            for item in meaningful_items:
                text = (item.get("text") or "").strip()
                if not text:
                    continue
                group = next((g for g in label_groups if g["title"] == text), None)
                if group is None:
                    group = {"title": text, "label_x": item.get("x", 0.0), "label_y": item.get("y", 0.0), "items": [], "labels": []}
                    label_groups.append(group)
                group["items"].append(item)
                group["labels"].append({"x": item.get("x", 0.0), "y": item.get("y", 0.0), "text": text})

            assigned: dict[int, list[Component]] = defaultdict(list)
            for comp in real_components:
                if not meaningful_items:
                    continue
                best_idx, best_dist = None, None
                for idx, group in enumerate(label_groups):
                    for item in group["items"]:
                        dist = math.hypot(float(item.get("x") or 0) - comp.x, float(item.get("y") or 0) - comp.y)
                        if best_dist is None or dist < best_dist:
                            best_idx, best_dist = idx, dist
                if best_idx is not None:
                    assigned[best_idx].append(comp)

            # 通过“非全局网络”扩展分区电路：把与种子器件通过信号/局部网络相连的外围器件纳入典型应用
            net_members: dict[str, set[str]] = defaultdict(set)
            for dsn, nset in page_netmap.items():
                for net in nset:
                    net_members[net].add(dsn)
            power_net_names = {
                "gnd", "agnd", "dgnd", "pgnd", "vss", "vcc", "vdd", "vbus", "vbus_in", "vbat",
                "3v3", "3.3v", "+3.3v", "5v", "+5v", "dc+5v", "5v_in", "5v_out", "12v", "24v", "24vin",
                "1v", "avdd", "avcc", "in",
            }
            global_nets = {
                net for net, members in net_members.items()
                if len(members) > max(8, len(real_components) // 4) or net.lower() in power_net_names
            }
            comp_by_dsn = {c.designator or "": c for c in real_components}

            bus_net_pattern = re.compile(
                r"(i2c|iic|sda|scl|spi|miso|mosi|sck|uart|usart|rs485|can_|can[tr]x|lo?ra|txd|rxd|\btx\b|\brx\b|usb|dp\b|dn\b|swclk|swdio|gpio|\bio\d)",
                re.I,
            )

            def expand_seed(seed_dsns: set[str], max_hops: int = 2, max_total: int = 30) -> set[str]:
                selected = set(seed_dsns)
                frontier = set(seed_dsns)
                for _ in range(max_hops):
                    new: set[str] = set()
                    for dsn in frontier:
                        # 引脚很多的大型主控/连接器不作为网络扩散源，避免把无关外设并入其它分区
                        if len(page_netmap.get(dsn, set())) > 10:
                            continue
                        for net in page_netmap.get(dsn, set()):
                            if net in global_nets or bus_net_pattern.search(net):
                                continue
                            members = net_members.get(net, set())
                            if len(members) > 8:
                                continue
                            new |= members
                    new -= selected
                    if not new:
                        break
                    if len(selected) + len(new) > max_total:
                        new = set(sorted(new)[: max(0, max_total - len(selected))])
                    selected |= new
                    frontier = new
                    if not new:
                        break
                return selected

            for idx, group in enumerate(label_groups):
                seed_comps = assigned.get(idx) or []
                if not seed_comps:
                    continue
                seeds = {c.designator for c in seed_comps if c.designator}
                expanded = expand_seed(seeds) if seeds else seeds
                comps = [comp_by_dsn[d] for d in expanded if d in comp_by_dsn]
                title = group["title"]
                circuit_id = unique_circuit_id(_make_circuit_id(slug, title, idx, page.title))
                comp_brief = []
                comp_dsns = []
                for comp in comps:
                    dsn = comp.designator or ""
                    comp_dsns.append(dsn)
                    nl_entry = _pick_netlist_entry(netlist_index.get(dsn)) if dsn else None
                    comp_brief.append({
                        "designator": dsn,
                        "mpn": (nl_entry or {}).get("mpn") or comp.manufacturer_part or "",
                        "name": (nl_entry or {}).get("name") or comp.name or "",
                        "value": comp.value or "",
                        "footprint": (nl_entry or {}).get("footprint") or comp.footprint or "",
                        "supplier_part": (nl_entry or {}).get("supplier_part") or comp.supplier_part or "",
                        "x": comp.x, "y": comp.y,
                    })
                chip_briefs = [
                    {"designator": dsn, "mpn": chips_by_designator[dsn].get("mpn", ""), "name": chips_by_designator[dsn].get("name", "")}
                    for dsn in comp_dsns if dsn in chips_by_designator
                ]
                nets = sorted({n for dsn in comp_dsns for n in page_netmap.get(dsn, set())})
                xs = [c.x for c in comps]
                ys = [c.y for c in comps]
                xs.append(group["label_x"])
                ys.append(group["label_y"])
                bbox = {"x1": min(xs), "y1": min(ys), "x2": max(xs), "y2": max(ys)}
                if not chip_briefs and len(comps) < 3:
                    continue
                chip_text = "、".join(f"{c['designator']}({c['mpn'] or c['name']})" for c in chip_briefs[:5])
                signal_nets = [
                    n for n in nets
                    if n.lower() not in power_net_names and not n.startswith("$")
                ]
                if chip_briefs:
                    summary_head = f"关键芯片 {chip_text}"
                else:
                    top_parts = "、".join(
                        f"{x['designator']}{('(' + (x['value'] or x['mpn'] or x['name']) + ')') if (x['value'] or x['mpn'] or x['name']) else ''}"
                        for x in comp_brief[:4]
                    )
                    summary_head = f"主要由 {top_parts} 等外围器件组成"
                signal_text = "、".join(signal_nets[:8]) if signal_nets else "无（仅电源/地）"
                circuit_rows.append({
                    "id": circuit_id, "project_id": slug, "schematic": sch["name"], "page_title": page.title,
                    "title": title, "kind": "label",
                    "summary": f"{title}：{summary_head}；共 {len(comps)} 个器件；信号网络：{signal_text}",
                    "keywords": " ".join(filter(None, [slug, display_name, sch["name"], page.title, title, " ".join(c["designator"] + " " + c["mpn"] + " " + c["name"] for c in comp_brief), " ".join(nets)])),
                    "components": comp_brief, "chips": chip_briefs, "nets": nets, "bbox": bbox,
                    "source_file": page.file.relative_to(project_dir).as_posix(),
                })

            # 3) 整页电路条目（无标签页面也能整页检索/复用）
            page_circuit_id = unique_circuit_id(f"{slug}-page-{_slugify(page.title, fallback=_short_hash(page.title))}")
            all_comp_brief = []
            for comp in real_components:
                dsn = comp.designator or ""
                nl_entry = _pick_netlist_entry(netlist_index.get(dsn)) if dsn else None
                all_comp_brief.append({
                    "designator": dsn,
                    "mpn": (nl_entry or {}).get("mpn") or comp.manufacturer_part or "",
                    "name": (nl_entry or {}).get("name") or comp.name or "",
                    "value": comp.value or "",
                    "footprint": (nl_entry or {}).get("footprint") or comp.footprint or "",
                    "supplier_part": (nl_entry or {}).get("supplier_part") or comp.supplier_part or "",
                    "x": comp.x, "y": comp.y,
                })
            page_chip_briefs = [
                {"designator": c["designator"], "mpn": c["mpn"], "name": c["name"]}
                for c in chip_rows if c["schematic"] == sch["name"] and c["page_title"] == page.title
            ]
            xs = [c.x for c in real_components] or [0]
            ys = [c.y for c in real_components] or [0]
            page_chip_text = "、".join(f"{c['designator']}({c['mpn'] or c['name']})" for c in page_chip_briefs[:6])
            circuit_rows.append({
                "id": page_circuit_id, "project_id": slug, "schematic": sch["name"], "page_title": page.title,
                "title": f"{page.title}（整页）", "kind": "page",
                "summary": f"{page.title}：整页 {len(real_components)} 个器件，{len(page.nets)} 个离线网络" + (f"；关键芯片 {page_chip_text}" if page_chip_text else ""),
                "keywords": " ".join(filter(None, [slug, display_name, sch["name"], page.title, " ".join(page.texts), " ".join(c["designator"] + " " + c["mpn"] + " " + c["name"] for c in all_comp_brief[:80])])),
                "components": all_comp_brief, "chips": page_chip_briefs, "nets": sorted(page.nets),
                "bbox": {"x1": min(xs), "y1": min(ys), "x2": max(xs), "y2": max(ys)},
                "source_file": page.file.relative_to(project_dir).as_posix(),
            })

    # 4) 芯片邻域（共享网络的器件）
    for chip in chip_rows:
        dsn = chip["designator"]
        chip_nets = set(chip.get("nets") or [])
        neighbor_scores: dict[str, int] = defaultdict(int)
        for other, other_nets in nets_by_designator.items():
            if other == dsn or not other:
                continue
            shared = chip_nets & set(other_nets)
            if shared:
                neighbor_scores[other] += len(shared)
        other_meta = {c["designator"]: c for c in components_rows if c["project_id"] == slug and c["designator"]}
        neighbors = []
        for other, shared_count in sorted(neighbor_scores.items(), key=lambda kv: -kv[1])[:20]:
            meta = other_meta.get(other, {})
            neighbors.append({
                "designator": other, "mpn": meta.get("mpn", ""), "name": meta.get("name", ""),
                "value": meta.get("value", ""), "shared_net_count": shared_count,
            })
        chip["neighbors"] = neighbors

    # 5) 落库 + 写文档
    project_row = {
        "id": slug, "name": display_name, "slug": slug, "path": project_dir.as_posix(),
        "manifest": manifest.as_posix(), "source": source, "source_uuid": source_uuid,
        "exported_at": exported_at, "description": description, "tags": tags or [],
        "schematic_count": len(project["schematics"]),
        "page_count": sum(len(s["pages"]) for s in project["schematics"]),
        "pcb_count": len(project["pcbs"]),
        "component_count": len(components_rows),
        "net_count": len(all_nets),
    }
    for row in page_rows:
        row["pcbs"] = project["pcbs"]
    store.save_project(slug, project_row, page_rows, components_rows, chip_rows, circuit_rows)
    return {
        "project": project_row, "pages": len(page_rows), "components": len(components_rows),
        "chips": len(chip_rows), "circuits": len(circuit_rows),
        "pcbs": project["pcbs"], "net_count": len(all_nets),
    }


def _make_circuit_id(slug: str, title: str, idx: int, page_title: str) -> str:
    ascii_slug = _slugify(title, fallback="")
    if not ascii_slug:
        ascii_slug = f"c-{_short_hash(title + str(idx))}"
    return f"{slug}-{ascii_slug}"


# ---------------------------------------------------------------------------
# 文档导出（library/index/<slug>.md + catalog.json）
# ---------------------------------------------------------------------------
def export_catalog_docs(store: CatalogStore, index_dir: str | Path | None = None) -> dict:
    settings = store.settings
    index_dir = Path(index_dir) if index_dir else (settings.root / "library" / "index")
    index_dir.mkdir(parents=True, exist_ok=True)
    projects = store.list_projects()
    catalog_json: dict[str, Any] = {"generated_at": _now(), "projects": [], "chips": [], "circuits": []}

    for project in projects:
        pid = project["id"]
        circuits = store.circuits_for_project(pid)
        chips = store.chips_for_project(pid)
        catalog_json["projects"].append({
            "id": pid, "name": project["name"], "path": project["path"], "manifest": project["manifest"],
            "source": project.get("source", ""), "source_uuid": project.get("source_uuid", ""),
            "page_count": project["page_count"], "pcb_count": project["pcb_count"],
            "component_count": project["component_count"], "chip_count": len(chips), "circuit_count": len(circuits),
            "chips": [c["id"] for c in chips], "circuits": [c["id"] for c in circuits],
        })
        for chip in chips:
            catalog_json["chips"].append(chip)
        for circuit in circuits:
            detail = store.get_circuit(circuit["id"]) or {}
            catalog_json["circuits"].append({
                "id": circuit["id"], "project_id": pid, "schematic": circuit["schematic"],
                "page_title": circuit["page_title"], "title": circuit["title"], "kind": circuit["kind"],
                "summary": circuit["summary"], "chips": detail.get("chips", []),
                "component_count": len(detail.get("components", [])),
            })

        lines: list[str] = []
        p = store.get_project(pid) or {}
        lines.append(f"# {project['name']} — 目录索引")
        lines.append("")
        lines.append(f"- 工程 id：`{pid}`")
        lines.append(f"- 完整工程（含原理图 + PCB）：`{project['path']}`（清单 `{Path(project['manifest']).name}`）")
        if project.get("source_uuid"):
            lines.append(f"- 来源：云端工程 UUID `{project['source_uuid']}`")
        lines.append(f"- 规模：{project['page_count']} 图页 / {project['pcb_count']} PCB / {project['schematic_count']} 原理图 / 离线器件 {project['component_count']} / 网络 {project['net_count']}")
        if project.get("description"):
            lines.append(f"- 说明：{project['description']}")
        lines.append("")
        lines.append("## 图页")
        lines.append("")
        lines.append("| 原理图 | 图页 | 真实器件 | 离线网络 | 分区标签（前 8 个） | 文件 |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for page in p.get("pages", []):
            texts = "、".join(t.replace("\n", " ")[:18] for t in (page.get("texts") or [])[:8])
            lines.append(f"| {page['schematic']} | {page['title']} | {page['real_component_count']} | {page['net_count']} | {texts} | `{page['file']}` |")
        if p.get("pages"):
            pcbs = (p["pages"][0].get("pcbs") or []) if False else None
        lines.append("")
        lines.append("## 电路目录（按分区标签 + 整页）")
        lines.append("")
        lines.append("| circuit_id | 标题 | 类型 | 器件数 | 关键芯片 | 摘要 |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for c in circuits:
            detail = store.get_circuit(c["id"]) or {}
            chip_text = "、".join(f"{x['designator']}({x['mpn'] or x['name']})" for x in detail.get("chips", [])[:5]) or "-"
            summary = (c.get("summary") or "").replace("|", "/")
            lines.append(f"| `{c['id']}` | {c['title']} | {c['kind']} | {len(detail.get('components', []))} | {chip_text} | {summary[:150]} |")
        lines.append("")
        lines.append("## 芯片 / 模块目录")
        lines.append("")
        lines.append("| chip_id | 位号 | 型号/名称 | 立创编号 | 封装 | 引脚数 | 所在分区 | 文件页 |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for ch in chips:
            lines.append(f"| `{ch['id']}` | {ch['designator']} | {ch['mpn'] or ch['name'] or '-'} | {ch['supplier_part'] or '-'} | {ch['footprint'] or '-'} | {ch['pin_count'] or '-'} | {ch['nearest_label'] or '-'} | {ch['schematic']} / {ch['page_title']} |")
        lines.append("")
        (index_dir / f"{pid}.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    (index_dir / "catalog.json").write_text(json.dumps(catalog_json, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    return {"index_dir": index_dir.as_posix(), "projects": len(projects), "catalog_json": (index_dir / "catalog.json").as_posix()}
