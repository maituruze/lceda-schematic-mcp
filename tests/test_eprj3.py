from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lceda_mcp.eprj3 import get_page, inspect_project, load_project  # noqa: E402

SAMPLE = ROOT / "reference" / "samples" / "voice_agent_eprj3"


def test_inspect_sample_project():
    data = inspect_project(SAMPLE)
    assert data["name"]
    assert data["totals"]["pages"] >= 1
    assert data["totals"]["components"] > 0
    comps = data["components"]
    assert any(comp["designator"] for comp in comps)
    assert any(comp["manufacturer_part"] for comp in comps)


def test_get_page_by_name():
    project = load_project(SAMPLE)
    page = get_page(project, schematic="Schematic1", page="P1")
    assert page.title == "P1"
    assert page.components
