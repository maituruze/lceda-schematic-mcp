from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lceda_mcp.config import Settings  # noqa: E402
from lceda_mcp.module_store import ModuleStore  # noqa: E402


def _settings(tmp_path: Path) -> Settings:
    return Settings(
        root=tmp_path,
        data_dir=tmp_path / "data",
        modules_dir=tmp_path / "modules",
        exports_dir=tmp_path / "data" / "exports",
        projects_dir=tmp_path / "projects",
        tmp_dir=tmp_path / "data" / "tmp",
        cli_path="",
        elem_base="",
        elem_code="",
    )


def test_add_search_and_review_module(tmp_path: Path):
    store = ModuleStore(_settings(tmp_path))
    try:
        module = store.add_module(
            name="3.3V LDO 电源",
            category="power",
            summary="AMS1117-3.3 典型应用电路",
            tags=["ldo", "3v3", "电源"],
            source_project="demo.eprj3",
            source_schematic="Schematic1",
            source_page="P1",
            page_source_text='{"type":"DOCHEAD","ticket":1}||{"docType":"SCH_PAGE"}|',
            components=[{"designator": "U1", "name": "AMS1117-3.3"}],
            nets=["3V3", "GND"],
        )
        assert module["status"] == "draft"
        assert module["component_count"] == 1
        # 模块资产统一为可独立打开的 .eprj3 工程
        module_dir = Path(module["fragment_dir"])
        assert (module_dir / f"{module['id']}.eprj3").is_file()
        assert Path(module["page_file"]).is_file()
        assert "sch" in Path(module["page_file"]).parts

        # 默认只检索已审核模块
        assert store.search_modules("LDO") == []

        approved = store.set_status(module["id"], "approved", reviewer="tester")
        assert approved["status"] == "approved"
        hits = store.search_modules("ldo")
        assert hits and hits[0]["id"] == module["id"]
        assert store.count("approved") == 1
    finally:
        store.close()
