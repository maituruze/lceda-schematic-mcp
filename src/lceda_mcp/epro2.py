"""离线转换：嘉立创 EDA 专业版 `.epro2` 归档 → `.eprj3` 文件夹工程。

`.epro2` 是 zip 归档（project2.json + project.epru 记录流 + IMAGE/）。
`project.epru` 内按 DOCHEAD 分段保存全部文档：BOARD/CONFIG（工程配置）、SCH（原理图配置）、
SCH_PAGE（原理图图页）、PCB、PANEL，以及内嵌的 SYMBOL/DEVICE/FOOTPRINT 库文档。
本模块只读 zip，不启动 EDA 即可拆分为 `.eprj3` 文件夹，用于云端/网页版导出工程入库。
"""
from __future__ import annotations

import json
import re
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from .eprj3 import safe_file_stem

LIB_DOC_TYPES = ("SYMBOL", "DEVICE", "FOOTPRINT")
CONFIG_DOC_TYPES = ("BOARD", "CONFIG")


@dataclass
class EpruDoc:
    doc_type: str
    uuid: str
    title: str
    lines: list[str]
    meta: dict = field(default_factory=dict)
    is_net_flag: bool = False


def _split_documents(records_text: str) -> list[EpruDoc]:
    """把完整记录流按 DOCHEAD 切分为文档列表（保留原始行文本）。"""
    docs: list[EpruDoc] = []
    current: EpruDoc | None = None
    for raw_line in records_text.splitlines():
        line = raw_line.strip()
        if not line or "||" not in line:
            continue
        outer_text, inner_text = line.split("||", 1)
        if inner_text.endswith("|"):
            inner_text = inner_text[:-1]
        try:
            outer = json.loads(outer_text)
            data = json.loads(inner_text) if inner_text.strip() else ""
        except Exception:
            continue
        if not isinstance(outer, dict):
            continue
        rec_type = outer.get("type")
        if rec_type == "DOCHEAD":
            if current is not None:
                docs.append(current)
            head = data if isinstance(data, dict) else {}
            current = EpruDoc(
                doc_type=str(head.get("docType") or ""),
                uuid=str(head.get("uuid") or ""),
                title="",
                lines=[line],
                meta=head,
            )
            continue
        if current is None:
            continue
        current.lines.append(line)
        if isinstance(data, dict):
            if rec_type == "META":
                current.meta = data
                if data.get("title"):
                    current.title = str(data["title"])
                tags = data.get("tags") or []
                if isinstance(tags, list) and "网络标识" in tags:
                    current.is_net_flag = True
                if str(data.get("docType")) == "18":
                    current.is_net_flag = True
    if current is not None:
        docs.append(current)
    return docs


def _doc_uuid_from_head(outer_text: str) -> str:
    try:
        outer = json.loads(outer_text)
        return str(outer.get("uuid") or "")
    except Exception:
        return ""


def convert_epro2_to_eprj3(epro2_path: str | Path, output_dir: str | Path | None = None, name: str | None = None) -> dict:
    """把 .epro2 归档转换为 .eprj3 文件夹工程并返回摘要。"""
    source = Path(epro2_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"epro2 文件不存在：{epro2_path}")
    with zipfile.ZipFile(source) as archive:
        names = archive.namelist()
        project2: dict[str, Any] = {}
        if "project2.json" in names:
            try:
                project2 = json.loads(archive.read("project2.json").decode("utf-8", "replace"))
            except Exception:
                project2 = {}
        epru_names = [n for n in names if n.lower().endswith(".epru")]
        if not epru_names:
            raise ValueError("归档内没有找到 .epru 记录流文件（可能不是 .epro2 格式）")
        records_text = archive.read(epru_names[0]).decode("utf-8", "replace")

    docs = _split_documents(records_text)
    if not docs:
        raise ValueError("project.epru 中没有解析到任何文档")

    project_title = str(name or project2.get("title") or source.stem)
    base_dir = Path(output_dir).expanduser().resolve() if output_dir else source.parent
    folder_name = safe_file_stem(project_title, safe_file_stem(source.stem, "project"))
    project_dir = base_dir / folder_name
    suffix = 2
    while project_dir.exists() and any(project_dir.iterdir()):
        project_dir = base_dir / f"{folder_name}-{suffix}"
        suffix += 1

    config_docs = [d for d in docs if d.doc_type in CONFIG_DOC_TYPES]
    lib_docs = [d for d in docs if d.doc_type in LIB_DOC_TYPES]
    sch_docs = [d for d in docs if d.doc_type == "SCH"]
    page_docs = [d for d in docs if d.doc_type == "SCH_PAGE"]
    pcb_docs = [d for d in docs if d.doc_type == "PCB"]
    panel_docs = [d for d in docs if d.doc_type == "PANEL"]

    # 按引用筛选内嵌库文档：只嵌入图页/PCB 实际引用的 SYMBOL/DEVICE/FOOTPRINT（含传递引用），
    # 避免每页都携带全部库文档导致单文件数 MB～十几 MB。
    uuid_pattern = re.compile(r"(?<![0-9a-f])[0-9a-f]{16}(?![0-9a-f])")
    lib_by_uuid = {d.uuid: d for d in lib_docs if d.uuid}

    def referenced_lib_docs(target_docs: list[EpruDoc], exclude_net_flags: bool = False) -> list[EpruDoc]:
        if not target_docs:
            return []
        frontier: set[str] = set()
        for doc in target_docs:
            for line in doc.lines:
                frontier.update(uuid_pattern.findall(line))
        selected: set[str] = set()
        for _ in range(3):
            next_frontier: set[str] = set()
            for token in frontier:
                doc = lib_by_uuid.get(token)
                if doc is None or token in selected:
                    continue
                if exclude_net_flags and doc.is_net_flag:
                    continue
                selected.add(token)
                for line in doc.lines:
                    next_frontier.update(uuid_pattern.findall(line))
            frontier = next_frontier - selected
            if not frontier:
                break
        return [d for d in lib_docs if d.uuid in selected]

    board_docs = [d for d in config_docs if d.doc_type == "BOARD"]
    board_uuid = board_docs[0].uuid if board_docs else ""
    board_title = board_docs[0].title if board_docs else "Board1"
    sch_by_uuid = {doc.uuid: doc for doc in sch_docs}

    now_ms = int(datetime.now().timestamp() * 1000)
    version_str = str(now_ms)
    profile: dict[str, Any] = {
        "boards": {},
        "schematics": {},
        "sheets": {},
        "pcbs": {},
        "panels": {},
        "blockSymbols": {},
        "owner": {},
        "simSchematics": {},
        "simulations": {},
    }
    if board_uuid:
        profile["boards"][board_uuid] = {"uuid": board_uuid, "title": board_title or "Board1", "zIndex": 1}
    else:
        board_uuid = f"board{now_ms}"
        profile["boards"][board_uuid] = {"uuid": board_uuid, "title": "Board1", "zIndex": 1}

    written: list[dict] = []
    schematics_out: list[dict] = []

    # 按原理图聚合图页
    grouped_pages: dict[str, list[EpruDoc]] = {}
    for page in page_docs:
        sch_uuid = str(page.meta.get("schematic") or "") if isinstance(page.meta, dict) else ""
        if sch_uuid not in sch_by_uuid:
            sch_uuid = sch_docs[0].uuid if sch_docs else sch_uuid or "schematic1"
        grouped_pages.setdefault(sch_uuid, []).append(page)

    for idx, sch_uuid in enumerate(grouped_pages):
        pages = grouped_pages[sch_uuid]
        sch_doc = sch_by_uuid.get(sch_uuid)
        sch_title = safe_file_stem((sch_doc.title if sch_doc else "") or ("Schematic1" if idx == 0 else f"Schematic{idx + 1}"), f"Schematic{idx + 1}")
        sch_dir = project_dir / "sch" / sch_title
        sch_dir.mkdir(parents=True, exist_ok=True)

        # 原理图配置：SCH 文档（缺失时生成最小合法 ecfg）
        if sch_doc is not None:
            ecfg_text = "\n".join(sch_doc.lines) + "\n"
        else:
            ecfg_text = (
                '{"type":"DOCHEAD","ticket":1}||{"docType":"SCH","uuid":"' + sch_uuid + '","client":"lceda-mcp"}|' + "\n"
                + '{"type":"META","ticket":1,"id":"META"}||{"title":"' + sch_title + '","board":"' + board_uuid + '","zIndex":1,"source":""}|' + "\n"
            )
        ecfg_path = sch_dir / f"{sch_title}.ecfg"
        ecfg_path.write_bytes(ecfg_text.encode("utf-8"))
        written.append({"file": ecfg_path.as_posix(), "type": "SCH"})

        version = str(sch_doc.meta.get("version") or version_str) if sch_doc else version_str
        profile["schematics"][sch_uuid] = {
            "uuid": sch_uuid,
            "name": sch_title,
            "board": board_uuid,
            "version": version,
            "updateTime": now_ms,
        }
        pages_out = []
        for page in pages:
            page_title = safe_file_stem(page.title or "P1", "P1")
            page_path = sch_dir / f"{page_title}.esch2"
            page_lib = referenced_lib_docs([page])
            page_text = "\n".join([line for doc in page_lib for line in doc.lines] + page.lines) + "\n"
            page_path.write_bytes(page_text.encode("utf-8"))
            written.append({"file": page_path.as_posix(), "type": "SCH_PAGE"})
            page_version = str(page.meta.get("version") or version_str) if isinstance(page.meta, dict) else version_str
            profile["sheets"][page.uuid] = {
                "uuid": page.uuid,
                "title": page_title,
                "schematic_uuid": sch_uuid,
                "version": page_version,
                "updateTime": now_ms,
            }
            pages_out.append({"title": page_title, "uuid": page.uuid, "file": page_path.relative_to(project_dir).as_posix()})
        schematics_out.append({"name": sch_title, "uuid": sch_uuid, "pages": pages_out})

    pcbs_out = []
    for idx, pcb in enumerate(pcb_docs):
        pcb_title = safe_file_stem(pcb.title or f"PCB{idx + 1}", f"PCB{idx + 1}")
        pcb_dir = project_dir / "pcb"
        pcb_dir.mkdir(parents=True, exist_ok=True)
        pcb_path = pcb_dir / f"{pcb_title}.epcb2"
        pcb_lib = referenced_lib_docs([pcb], exclude_net_flags=True)
        pcb_path.write_bytes(("\n".join([line for doc in pcb_lib for line in doc.lines] + pcb.lines) + "\n").encode("utf-8"))
        written.append({"file": pcb_path.as_posix(), "type": "PCB"})
        pcb_version = str(pcb.meta.get("version") or version_str) if isinstance(pcb.meta, dict) else version_str
        profile["pcbs"][pcb.uuid] = {
            "uuid": pcb.uuid,
            "title": pcb_title,
            "board": board_uuid,
            "version": pcb_version,
            "updateTime": now_ms,
        }
        pcbs_out.append({"title": pcb_title, "uuid": pcb.uuid, "file": pcb_path.relative_to(project_dir).as_posix()})

    for idx, panel in enumerate(panel_docs):
        panel_title = safe_file_stem(panel.title or f"Panel{idx + 1}", f"Panel{idx + 1}")
        panel_dir = project_dir / "panel"
        panel_dir.mkdir(parents=True, exist_ok=True)
        panel_path = panel_dir / f"{panel_title}.epan2"
        panel_path.write_bytes(("\n".join(panel.lines) + "\n").encode("utf-8"))
        written.append({"file": panel_path.as_posix(), "type": "PANEL"})
        profile["panels"][panel.uuid] = {"uuid": panel.uuid, "title": panel_title, "board": board_uuid}

    manifest = {
        "name": project_title,
        "owner_uuid": "",
        "creator_uuid": "",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "modifier_uuid": "",
        "content": "",
        "archive": False,
        "cbb_project": 1 if project2.get("cbb_project") else 0,
        "thumb": "",
        "ticket": 1,
        "g_ticket": 1,
        "boards": [],
        "block_symbol_attrs_groups": {},
        "default_sheet": "",
        "branch_uuid": "",
        "pcb_count": len(pcbs_out),
        "format": "folder",
        "config": ("\n".join(line for doc in config_docs for line in doc.lines) + "\n") if config_docs else "",
        "profile": profile,
    }
    manifest_path = project_dir / f"{safe_file_stem(project_dir.name, 'project')}.eprj3"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    written.insert(0, {"file": manifest_path.as_posix(), "type": "MANIFEST"})

    return {
        "ok": True,
        "source": source.as_posix(),
        "project_dir": project_dir.as_posix(),
        "manifest": manifest_path.as_posix(),
        "name": project_title,
        "source_uuid": project2.get("uuid", ""),
        "editor_version": project2.get("editorVersion", ""),
        "counts": {
            "boards": 1,
            "schematics": len(schematics_out),
            "pages": len(page_docs),
            "pcbs": len(pcbs_out),
            "panels": len(panel_docs),
            "symbols": sum(1 for d in lib_docs if d.doc_type == "SYMBOL"),
            "devices": sum(1 for d in lib_docs if d.doc_type == "DEVICE"),
            "footprints": sum(1 for d in lib_docs if d.doc_type == "FOOTPRINT"),
        },
        "schematics": schematics_out,
        "pcbs": pcbs_out,
        "files": written,
    }
