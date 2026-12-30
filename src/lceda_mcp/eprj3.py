"""`.eprj3` 文件夹工程的离线解析器。

只读解析，不启动编辑器即可读取：工程结构、原理图图页、器件清单、网络标签、文本与统计信息。
记录格式：每行 `{"type","id","ticket"}||{原子数据}|`，DOCHEAD 划分文档块；同一 .esch2 文件可内嵌
SYMBOL / FOOTPRINT / DEVICE / SCH_PAGE 多个文档块。
"""
from __future__ import annotations

import json
import re
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

# ATTR.key -> Component 字段映射（两代记录方言均使用这些键名）
_ATTR_FIELD_MAP = {
    "Designator": "designator",
    "Name": "name",
    "Value": "value",
    "Device": "device",
    "Footprint": "footprint",
    "Manufacturer Part": "manufacturer_part",
    "Supplier Part": "supplier_part",
    "Description": "description",
}


@dataclass
class Record:
    type: str
    id: str | None
    ticket: int | None
    data: Any


@dataclass
class Component:
    id: str
    part_id: str
    designator: str = ""
    name: str = ""
    value: str = ""
    device: str = ""
    footprint: str = ""
    manufacturer_part: str = ""
    supplier_part: str = ""
    description: str = ""
    x: float = 0.0
    y: float = 0.0
    rotation: float = 0.0
    mirror: bool = False
    attributes: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "part_id": self.part_id,
            "designator": self.designator,
            "name": self.name,
            "value": self.value,
            "device": self.device,
            "footprint": self.footprint,
            "manufacturer_part": self.manufacturer_part,
            "supplier_part": self.supplier_part,
            "description": self.description,
            "x": self.x,
            "y": self.y,
            "rotation": self.rotation,
            "mirror": self.mirror,
            "attributes": self.attributes,
        }


@dataclass
class PageInfo:
    file: Path
    uuid: str
    title: str
    schematic_uuid: str
    components: list[Component] = field(default_factory=list)
    nets: list[str] = field(default_factory=list)
    texts: list[str] = field(default_factory=list)
    text_items: list[dict] = field(default_factory=list)
    rects: list[dict] = field(default_factory=list)
    record_counts: dict[str, int] = field(default_factory=dict)
    wire_count: int = 0
    line_count: int = 0

    def summary(self, root: Path | None = None) -> dict:
        file_path = self.file.as_posix()
        if root is not None:
            try:
                file_path = self.file.relative_to(root).as_posix()
            except ValueError:
                pass
        return {
            "title": self.title,
            "uuid": self.uuid,
            "file": file_path,
            "component_count": len(self.components),
            "net_count": len(self.nets),
            "wire_count": self.wire_count,
            "line_count": self.line_count,
            "texts": self.texts[:30],
            "record_counts": self.record_counts,
        }


def parse_record_line(line: str) -> Record | None:
    """解析单行记录；格式不符或非 JSON 时返回 None。"""
    line = line.strip()
    if not line or "||" not in line:
        return None
    outer_text, inner_text = line.split("||", 1)
    if inner_text.endswith("|"):
        inner_text = inner_text[:-1]
    try:
        outer = json.loads(outer_text)
    except Exception:
        return None
    if not isinstance(outer, dict):
        return None
    try:
        data = json.loads(inner_text) if inner_text.strip() else ""
    except Exception:
        data = inner_text
    return Record(type=str(outer.get("type", "")), id=outer.get("id"), ticket=outer.get("ticket"), data=data)


def iter_records(path: Path) -> Iterator[Record]:
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            record = parse_record_line(line)
            if record is not None:
                yield record


def iter_documents(path: Path) -> Iterator[list[Record]]:
    """按 DOCHEAD 切分文档块。"""
    current: list[Record] = []
    for record in iter_records(path):
        if record.type == "DOCHEAD":
            if current:
                yield current
            current = [record]
        else:
            current.append(record)
    if current:
        yield current


def resolve_project_dir(path: str | Path) -> tuple[Path, Path]:
    """接受工程目录或 .eprj3 清单文件，返回 (工程目录, 清单文件路径)。"""
    candidate = Path(path).expanduser()
    if candidate.is_dir():
        manifests = sorted(candidate.glob("*.eprj3"))
        if not manifests:
            raise FileNotFoundError(f"目录中没有 .eprj3 工程清单：{candidate}")
        preferred = candidate / "project.eprj3"
        manifest = preferred if preferred.is_file() else manifests[0]
        return candidate, manifest
    if candidate.is_file() and candidate.suffix == ".eprj3":
        return candidate.parent, candidate
    raise FileNotFoundError(f"不是有效的 .eprj3 工程路径：{path}")


def read_page(page_file: str | Path) -> PageInfo:
    """解析单个 .esch2 文件里的 SCH_PAGE 文档块。"""
    page_file = Path(page_file)
    page_records: list[Record] = []
    meta: dict = {}
    head_uuid = ""

    for document in iter_documents(page_file):
        head = document[0].data if isinstance(document[0].data, dict) else {}
        if head.get("docType") != "SCH_PAGE":
            continue
        head_uuid = str(head.get("uuid", ""))
        page_records = document[1:]
        for record in page_records:
            if record.type == "META" and isinstance(record.data, dict):
                meta = record.data
        break

    if not page_records:
        # 兼容缺少 DOCHEAD 的极简文件：把全部记录当作图页内容
        page_records = list(iter_records(page_file))

    counts: dict[str, int] = {}
    texts: list[str] = []
    text_items: list[dict] = []
    rects: list[dict] = []
    nets: set[str] = set()
    components: list[Component] = []
    by_id: dict[str, Component] = {}
    by_part_id: dict[str, Component] = {}

    for record in page_records:
        counts[record.type] = counts.get(record.type, 0) + 1
        data = record.data if isinstance(record.data, dict) else None
        if data is None:
            continue
        if record.type == "COMPONENT":
            comp = Component(
                id=str(record.id or data.get("id", "")),
                part_id=str(data.get("partId", "")),
                x=float(data.get("x") or 0),
                y=float(data.get("y") or 0),
                rotation=float(data.get("rotation") or 0),
                mirror=bool(data.get("isMirror") or data.get("mirror") or False),
            )
            components.append(comp)
            if comp.id:
                by_id[comp.id] = comp
            if comp.part_id:
                by_part_id[comp.part_id] = comp
        elif record.type == "TEXT":
            value = data.get("value")
            if value:
                texts.append(str(value))
                text_items.append({
                    "text": str(value),
                    "x": float(data.get("x") or 0),
                    "y": float(data.get("y") or 0),
                    "font_size": data.get("fontSize"),
                    "bold": bool(data.get("fontWeight")),
                    "font_family": data.get("fontFamily"),
                })
        elif record.type == "RECT":
            try:
                rects.append({
                    "x1": float(data.get("dotX1") or 0),
                    "y1": float(data.get("dotY1") or 0),
                    "x2": float(data.get("dotX2") or 0),
                    "y2": float(data.get("dotY2") or 0),
                })
            except Exception:
                pass

    # 第二遍：把 ATTR 归属到器件，同时收集网络名
    for record in page_records:
        if record.type != "ATTR" or not isinstance(record.data, dict):
            continue
        data = record.data
        key = str(data.get("key") or "")
        raw_value = data.get("value")
        value_text = "" if raw_value is None else str(raw_value)
        if key == "NET":
            if value_text.strip():
                nets.add(value_text.strip())
            continue
        target = str(data.get("parentId") or data.get("partId") or "")
        comp = by_id.get(target) or by_part_id.get(target)
        if comp is None or not key:
            continue
        comp.attributes[key] = value_text
        field_name = _ATTR_FIELD_MAP.get(key)
        if field_name and not getattr(comp, field_name) and value_text:
            setattr(comp, field_name, value_text)

    # 旧版记录里 Footprint 属性可能为空，用 FootprintName / Supplier Footprint 兜底
    for comp in components:
        if not comp.footprint:
            comp.footprint = comp.attributes.get("FootprintName") or comp.attributes.get("Supplier Footprint") or ""

    return PageInfo(
        file=page_file,
        uuid=head_uuid or str(meta.get("uuid", "")),
        title=str(meta.get("title") or page_file.stem),
        schematic_uuid=str(meta.get("schematic") or ""),
        components=components,
        nets=sorted(nets),
        texts=texts,
        text_items=text_items,
        rects=rects,
        record_counts=counts,
        wire_count=counts.get("WIRE", 0),
        line_count=counts.get("LINE", 0),
    )


def load_project(path: str | Path) -> dict:
    """扫描工程目录，按原理图文件夹聚合图页。"""
    root, manifest = resolve_project_dir(path)
    manifest_data: dict = {}
    try:
        manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
    except Exception:
        manifest_data = {}
    name = str(manifest_data.get("name") or root.name)

    schematics: list[dict] = []
    sch_dir = root / "sch"
    if sch_dir.is_dir():
        grouped: dict[str, list[PageInfo]] = {}
        for page_file in sorted(sch_dir.glob("*/*.esch2")):
            grouped.setdefault(page_file.parent.name, []).append(read_page(page_file))
        for sch_name in sorted(grouped):
            pages = grouped[sch_name]
            schematics.append({
                "name": sch_name,
                "pages": pages,
                "board": next((p.schematic_uuid for p in pages if p.schematic_uuid), ""),
            })

    pcbs = sorted(p.relative_to(root).as_posix() for p in (root / "pcb").glob("*.epcb2")) if (root / "pcb").is_dir() else []

    return {
        "name": name,
        "root": root,
        "manifest": manifest,
        "manifest_data": manifest_data,
        "schematics": schematics,
        "pcbs": pcbs,
    }


def get_page(project: dict, schematic: str | None = None, page: str | None = None) -> PageInfo:
    """按原理图名/图页名（不区分大小写）定位图页；未指定时返回第一个图页。"""
    candidates: list[tuple[str, PageInfo]] = []
    for sch in project["schematics"]:
        for page_info in sch["pages"]:
            candidates.append((sch["name"], page_info))
    if not candidates:
        raise LookupError("工程中没有可用的原理图图页")
    if schematic:
        wanted = schematic.strip().lower()
        candidates = [item for item in candidates if item[0].lower() == wanted]
    if page:
        wanted_page = page.strip().lower()
        candidates = [
            item for item in candidates
            if item[1].title.lower() == wanted_page or item[1].uuid.lower() == wanted_page or item[1].file.stem.lower() == wanted_page
        ]
    if not candidates:
        raise LookupError(f"未找到指定图页：schematic={schematic!r}, page={page!r}")
    return candidates[0][1]


def record_line(outer: dict, inner: dict) -> str:
    """序列化一条 eprj3 记录（紧凑 JSON + '|' 结尾）。"""
    return (
        json.dumps(outer, ensure_ascii=False, separators=(",", ":"))
        + "||"
        + json.dumps(inner, ensure_ascii=False, separators=(",", ":"))
        + "|"
    )


def safe_file_stem(text: str, fallback: str) -> str:
    """清理文件名/目录名中不允许的字符。"""
    cleaned = re.sub(r'[\\/:*?"<>|\r\n]+', "_", (text or "").strip()).strip(" .")
    return cleaned or fallback


def write_minimal_project(
    project_dir: str | Path,
    name: str,
    schematic_name: str = "Schematic1",
    page_name: str = "P1",
    *,
    page_source: str | None = None,
    schematic_uuid: str | None = None,
    page_uuid: str | None = None,
    edit_version: str = "4.1.140",
) -> dict:
    """在 project_dir 写入一个最小可打开的 .eprj3 文件夹工程（或把已有图页封装成独立工程）。

    - page_source 为空：生成只含 DOCHEAD/META/CANVAS 的空白图页；
    - page_source 非空：原样写入已有图页源码（统一 LF），并从源码中补齐 UUID 使清单与 ecfg 对齐。
    返回 manifest / page_file / ecfg_file / 各 UUID 信息。
    """
    project_dir = Path(project_dir)
    schematic_uuid = (schematic_uuid or "").strip()
    page_uuid = (page_uuid or "").strip()

    source_text = ""
    if page_source:
        source_text = page_source.replace("\r\n", "\n")
        for line in source_text.splitlines():
            record = parse_record_line(line)
            if record is None or not isinstance(record.data, dict):
                continue
            if record.type == "DOCHEAD" and record.data.get("docType") == "SCH_PAGE" and not page_uuid:
                page_uuid = str(record.data.get("uuid") or "")
            elif record.type == "META" and record.data.get("schematic") and not schematic_uuid:
                schematic_uuid = str(record.data.get("schematic") or "")

    board_uuid = uuid.uuid4().hex[:16]
    schematic_uuid = schematic_uuid or uuid.uuid4().hex[:16]
    page_uuid = page_uuid or uuid.uuid4().hex[:16]
    client_id = uuid.uuid4().hex[:16]
    now_ms = int(time.time() * 1000)
    timestamp = str(now_ms)
    stem = safe_file_stem(project_dir.name, "project")
    safe_schematic = safe_file_stem(schematic_name, "Schematic1")
    safe_page = safe_file_stem(page_name, "P1")

    manifest = {
        "name": name,
        "format": "folder",
        "boards": [],
        "profile": {
            "boards": {board_uuid: {"uuid": board_uuid, "title": "Board1", "zIndex": 1}},
            "schematics": {
                schematic_uuid: {
                    "uuid": schematic_uuid,
                    "name": safe_schematic,
                    "board": board_uuid,
                    "version": timestamp,
                    "updateTime": now_ms,
                }
            },
            "sheets": {
                page_uuid: {
                    "uuid": page_uuid,
                    "title": safe_page,
                    "schematic_uuid": schematic_uuid,
                    "version": timestamp,
                    "updateTime": now_ms,
                }
            },
            "pcbs": {},
            "panels": {},
            "blockSymbols": {},
            "owner": {},
            "simSchematics": {},
            "simulations": {},
        },
        "config": {"defaultSheet": "", "settings": {}},
        "default_sheet": "",
    }

    ecfg_lines = [
        record_line(
            {"type": "DOCHEAD", "ticket": 1},
            {"docType": "SCH", "client": client_id, "uuid": schematic_uuid, "updateTime": now_ms,
             "version": timestamp, "editVersion": edit_version, "user": {}},
        ),
        record_line(
            {"type": "META", "ticket": 2, "id": "META"},
            {"title": safe_schematic, "board": board_uuid, "zIndex": 1, "source": ""},
        ),
    ]
    if source_text:
        page_lines_text = source_text if source_text.endswith("\n") else source_text + "\n"
    else:
        page_lines = [
            record_line(
                {"type": "DOCHEAD", "ticket": 1},
                {"docType": "SCH_PAGE", "client": client_id, "uuid": page_uuid, "updateTime": now_ms,
                 "version": timestamp, "editVersion": edit_version, "user": {}},
            ),
            record_line(
                {"type": "META", "ticket": 2, "id": "META"},
                {"title": safe_page, "schematic": schematic_uuid, "zIndex": 1, "source": ""},
            ),
            record_line(
                {"type": "CANVAS", "ticket": 3, "id": "CANVAS"},
                {"originX": 0, "originY": 0, "yAxisDirection": "up"},
            ),
        ]
        page_lines_text = "\n".join(page_lines) + "\n"

    sch_dir = project_dir / "sch" / safe_schematic
    sch_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = project_dir / f"{stem}.eprj3"
    ecfg_path = sch_dir / f"{safe_schematic}.ecfg"
    page_path = sch_dir / f"{safe_page}.esch2"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    ecfg_path.write_bytes(("\n".join(ecfg_lines) + "\n").encode("utf-8"))
    page_path.write_bytes(page_lines_text.encode("utf-8"))

    return {
        "dir": project_dir.as_posix(),
        "name": name,
        "manifest": manifest_path.as_posix(),
        "ecfg_file": ecfg_path.as_posix(),
        "page_file": page_path.as_posix(),
        "schematic": safe_schematic,
        "page": safe_page,
        "board_uuid": board_uuid,
        "schematic_uuid": schematic_uuid,
        "page_uuid": page_uuid,
    }


def inspect_project(path: str | Path) -> dict:
    """离线工程摘要：结构、图页、器件清单、网络与统计。"""
    project = load_project(path)
    root: Path = project["root"]
    all_components: list[dict] = []
    all_nets: set[str] = set()
    schematics_out: list[dict] = []

    for sch in project["schematics"]:
        pages_out = []
        for page_info in sch["pages"]:
            pages_out.append(page_info.summary(root))
            all_nets.update(page_info.nets)
            for comp in page_info.components:
                item = comp.to_dict()
                item["schematic"] = sch["name"]
                item["page"] = page_info.title
                all_components.append(item)
        schematics_out.append({
            "name": sch["name"],
            "page_count": len(sch["pages"]),
            "pages": pages_out,
        })

    return {
        "name": project["name"],
        "root": root.as_posix(),
        "manifest": project["manifest"].as_posix(),
        "schematics": schematics_out,
        "pcbs": project["pcbs"],
        "totals": {
            "schematics": len(schematics_out),
            "pages": sum(len(sch["pages"]) for sch in project["schematics"]),
            "components": len(all_components),
            "nets": len(all_nets),
        },
        "components": all_components,
        "nets": sorted(all_nets),
    }
