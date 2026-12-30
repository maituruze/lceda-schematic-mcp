#!/usr/bin/env python
"""构建项目库目录索引（catalog）。

扫描 `library/projects/<slug>/`（每个目录含 `*.eprj3` 清单 + 可选 project.meta.json），
对缺失网表缓存的项目用无头 EDA 会话导出 JLCEDA 网表，再写入 SQLite 与可读目录文档。

用法：
  python tools/catalog_build.py                     # 全量重建
  python tools/catalog_build.py --slug pipe-robot   # 只重建指定工程（可多次）
  python tools/catalog_build.py --no-netlist        # 不联网表导出（仅离线解析，芯片引脚网络为空）
  python tools/catalog_build.py --refresh-netlist   # 强制重新导出网表缓存
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lceda_mcp.catalog import CatalogStore, export_catalog_docs, ingest_project_into_catalog  # noqa: E402
from lceda_mcp.config import get_settings  # noqa: E402


def find_manifest(project_dir: Path) -> Path | None:
    manifests = sorted(project_dir.glob("*.eprj3"))
    return manifests[0] if manifests else None


def load_netlist_cache(cache_file: Path, project_dir: Path, refresh: bool) -> dict | None:
    if cache_file.is_file() and not refresh:
        return json.loads(cache_file.read_text(encoding="utf-8"))
    from lceda_mcp.server import _run_in_project

    result = _run_in_project(str(project_dir), "netlist.js", args={"netlistType": "JLCEDA"}, timeout_ms=180000)
    value = result.get("value") or {}
    raw = value.get("netlist") or ""
    if not raw:
        return None
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(raw, encoding="utf-8")
    return json.loads(raw)


def main() -> int:
    parser = argparse.ArgumentParser(description="构建 library/projects 目录索引")
    parser.add_argument("--slug", action="append", help="只处理指定工程 slug")
    parser.add_argument("--no-netlist", action="store_true", help="不导出网表（跳过芯片引脚网络补全）")
    parser.add_argument("--refresh-netlist", action="store_true", help="强制重新导出网表缓存")
    args = parser.parse_args()

    settings = get_settings()
    library_dir = settings.root / "library" / "projects"
    cache_dir = settings.data_dir / "cache" / "netlists"
    if not library_dir.is_dir():
        print(f"library projects dir not found: {library_dir}")
        return 1
    store = CatalogStore(settings)
    try:
        slugs = args.slug or [p.name for p in sorted(library_dir.iterdir()) if p.is_dir() and find_manifest(p)]
        summary = []
        for slug in slugs:
            project_dir = library_dir / slug
            manifest = find_manifest(project_dir)
            if manifest is None:
                print(f"skip {slug}: no .eprj3 manifest")
                continue
            meta_file = project_dir / "project.meta.json"
            meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.is_file() else {}
            netlist = None
            if not args.no_netlist:
                try:
                    netlist = load_netlist_cache(cache_dir / f"{slug}.json", project_dir, args.refresh_netlist)
                except Exception as exc:  # noqa: BLE001
                    print(f"warn: netlist export failed for {slug}: {exc}")
            res = ingest_project_into_catalog(
                store,
                project_dir,
                slug=slug,
                name=meta.get("name"),
                source=meta.get("source", "cloud"),
                source_uuid=meta.get("source_uuid", ""),
                exported_at=meta.get("exported_at", ""),
                description=meta.get("description", ""),
                tags=meta.get("tags") or [],
                netlist=netlist,
            )
            summary.append({
                "slug": slug, "name": res["project"]["name"], "pages": res["pages"],
                "pcbs": len(res["pcbs"]), "components": res["components"],
                "chips": res["chips"], "circuits": res["circuits"], "nets": res["net_count"],
            })
            print(f"indexed {slug}: pages={res['pages']} pcbs={len(res['pcbs'])} comps={res['components']} chips={res['chips']} circuits={res['circuits']}")
        docs = export_catalog_docs(store)
        print(f"docs: {docs['index_dir']} | projects={docs['projects']}")
        print(json.dumps({"summary": summary, "stats": store.stats()}, ensure_ascii=False, indent=2))
        return 0
    finally:
        store.close()


if __name__ == "__main__":
    sys.exit(main())
