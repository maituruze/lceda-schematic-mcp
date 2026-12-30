# LCEDA Schematic MCP

**English** | [中文](README.zh-CN.md)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-stdio%20%7C%20Streamable%20HTTP-6E56CF)
![JLCEDA Pro](https://img.shields.io/badge/JLCEDA%20Pro-4.1.148%20tested-0A66C2)
![Status](https://img.shields.io/badge/status-early%20development-orange)
![License](https://img.shields.io/badge/License-Apache--2.0-green)
![Contest](https://img.shields.io/badge/%E5%98%89%E7%AB%8B%E5%88%9BEDA%20AI%E7%94%9F%E6%80%81%E7%83%AD%E8%BA%AB%E8%B5%9B-2026--2027-ff6600)

> **Contest entry topic (required):** `#嘉立创EDA AI生态热身赛`
>
> Track: **Tool Ecosystem — CLI / SDK / MCP**. Built on the built-in CLI of JLCEDA Pro desktop and the native `.eprj3` project format.

An MCP (Model Context Protocol) server that makes AI-driven **JLCEDA Pro / EasyEDA Pro schematic design** reliable and repeatable.

Instead of letting a model draw a schematic from scratch, it follows a **"verified module library first, incremental drawing second"** strategy: mature circuits are reviewed once, stored as reusable module assets, retrieved by later designs, and any newly drawn part is verified with the editor's native netlist export and DRC/ERC engine.

## Why

| Pain point | What this project does |
| --- | --- |
| AI-drawn schematics miss parts, mis-wire pins and produce messy layouts | Reuse human-reviewed schematic modules; only draw the delta |
| Hardware docs, reference circuits and pin definitions take time to look up | Inventory API lookup + EDA library lookup + `.eprj3` history parsing |
| No standard bridge between LLMs and EDA tools | Standard MCP server (stdio + Streamable HTTP), works with Trae, Claude Code and other MCP hosts |
| Design assets are hard to accumulate | SQLite module index + review gate (`draft → approved → deprecated`) + checksummed fragments |
| Legacy projects cannot enter the automated flow | `.eprj3` native offline parsing and a planned `.eprj2/.eprj/.epro → .eprj3` migration path |

## Architecture

```text
MCP host (Trae / Claude Code / other agents)
        │  stdio or Streamable HTTP
        ▼
lceda-schematic-mcp
├── lceda_cli.py       → lceda-pro doctor / open / session / invoke / doc / format validate (HALF_OFFLINE enforced)
├── eprj3.py / epro2.py → offline .eprj3 reader + .epro2 → .eprj3 converter (schematics + PCBs)
├── cloud_bridge.py    → logged-in desktop session → list/export cloud projects (.epro2 → .eprj3)
├── catalog.py         → project library catalog index (projects / pages / components / chips / circuits)
├── elem_client.py     → ELEM inventory AI API (read-only stock lookup)
├── js/                → invoke snippets (netlist, native DRC/ERC, PNG export)
└── server.py          → 25 MCP tools
        ▼
JLCEDA Pro desktop client (4.1.148) / library/projects/*.eprj3 (schematics + PCBs)
dashboard/app.py       → Flask test console (browse library, search circuits/chips, reindex)
```

## Features (current milestone)

- **Environment & session tools**: `lceda_status`, `open_lceda_project`, `close_lceda_session`, `lceda_doc`
- **Offline project parsing**: `inspect_project` reads structure, components (designator, MPN, LCSC part, footprint), nets and statistics from `.eprj3` without launching the editor
- **Project scaffolding**: `create_project` generates a minimal `.eprj3` project that opens in JLCEDA Pro and validates with `format validate`
- **Source validation**: `validate_source` wraps `lceda-pro format validate` (schema, references, CRLF warnings)
- **Netlist export**: `export_netlist` opens a headless session, waits for project/document/canvas barriers, exports `JLCEDA` / `Protel2` … netlists and returns normalized components + nets
- **Native ERC/DRC**: `run_erc` runs `sch_Drc.check(true, false, true)` per page and reports violations by severity
- **Project library + catalog index**: each captured project is stored as a complete `.eprj3` (schematic + PCB) under `library/projects/<slug>/`; `catalog.py` builds a searchable index of **circuits** (functional blocks, e.g. `24V to 5V` → TPS5450DDA + 15uH + feedback divider), **chips** (MPN, LCSC part, footprint, pin nets, neighbors, nearest block label) and components, exported to SQLite + `library/index/<slug>.md` + `catalog.json`
- **Catalog-first tooling**: `list_library_projects`, `search_catalog`, `get_circuit`, `get_chip`, `clone_page_to_project` (copy a source page into a new project as a tweak baseline), `run_project_js` (advanced source-level tweaks), `preview_library_import` (duplicate / multi-version / already-in-library guard before import), `create_action_manual` (draft a Chinese action manual with project dir/name, search keywords, layout and verification plan before drawing)
- **Drawing aids**: `search_library_device` (JLCEDA system library search when the catalog has no record), `datasheet_links` (LCSC / Alldatasheet links for reading typical applications), `export_page_png` + `zoom_schematic_image` (export schematic PNG with automatic size optimization 699 KB → 135 KB, then inspect zoomed crops with a coordinate grid — crop-before-confirm idea borrowed from SayHand)
- **Inventory lookup**: `search_inventory`, `inventory_stats`, `inventory_bins` (read-only, ELEM inventory API)
- **Cloud project bridge**: `list_cloud_projects` / `export_cloud_project` (reuses a logged-in desktop client session → `.epro2` → `.eprj3` in `incoming/cloud/`) and offline `convert_epro2_file` / `tools/cloud_sync.py convert` for `.epro2` archives exported from the web editor
- **Test console (Flask)**: `python dashboard/app.py` → http://127.0.0.1:7860 to browse projects, search circuits/chips, view details and rebuild the index

## Repository layout

See [docs/目录说明.md](docs/目录说明.md) for details.

```text
src/lceda_mcp/     MCP server source (tools, CLI wrapper, .eprj3/.epro2 parsing, catalog, cloud bridge, inventory client)
library/projects/  Complete .eprj3 projects (schematics + PCBs): pipe-robot, bridge-monitor, voice-agent
library/index/     Generated human-readable catalogs (<slug>.md) and catalog.json
library/renders/   Exported schematic PNG renders
dashboard/         Flask test console (browser for catalog + quick reindex)
skill/             Agent Skill (SKILL.md): catalog-first drawing workflow
rules/             Hard rules R1-R19 + calibration log for agents
data/              Runtime data (gitignored): catalog.db, netlist cache, exports, renders
cases/             Reproducible acceptance cases (case-01 .. case-03)
tools/             probe_env.py, eprj3_report.py, cloud_sync.py, catalog_build.py
docs/              Directory guide, architecture, CLI report, drawing route, calibration notes, surveys
reference/         Official easyeda-cli-skill, sample .eprj3 project, schematic renders
tests/             pytest unit tests
```

> Legacy note: the earlier page-splitting `modules/` directory and `module_store.py` are deprecated (superseded by complete `.eprj3` projects + catalog index) and are kept only until the maintainer confirms cleanup.

## Requirements

| Item | Requirement |
| --- | --- |
| JLCEDA Pro desktop client | v4.1.70+ CLI; **tested on 4.1.140.8cc86230** (Source API barriers, native DRC verified) |
| Python | 3.10+ (tested on 3.12) |
| OS | Windows 10/11 (tested); macOS/Linux should work with `easyeda-pro` / `lceda-pro` on PATH |
| Network | Only needed for the optional inventory API |

The browser edition of JLCEDA has no CLI/bridge; the desktop client is required.

## Install

```bash
git clone <YOUR_REPO_URL> lceda-schematic-mcp
cd lceda-schematic-mcp
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e .              # stdio mode has zero third-party dependencies
pip install -e ".[http]"      # optional: only needed for Streamable HTTP mode
cp .env.example .env          # optional: fill ELEM_API_CODE for inventory lookup
```

Verify the environment:

```bash
python tools/probe_env.py --inventory
python tools/eprj3_report.py reference/samples/voice_agent_eprj3 --components
```

## Run the MCP server

```bash
python -m lceda_mcp.server              # stdio (default, zero dependencies)
python -m lceda_mcp.server --http       # Streamable HTTP at http://127.0.0.1:8765/mcp (needs .[http])
```

Example MCP host configuration (stdio, tested without any third-party Python package):

```json
{
  "mcpServers": {
    "lceda-schematic-mcp": {
      "command": "python",
      "args": ["-m", "lceda_mcp.server"],
      "env": {
        "PYTHONPATH": "D:/Company_Code_Development/LCEDA_MCP/src",
        "LCEDA_MCP_HOME": "D:/Company_Code_Development/LCEDA_MCP"
      }
    }
  }
}
```

> After `pip install -e .` the `PYTHONPATH` entry is no longer needed; the `lceda-schematic-mcp` console script starts the same server.

> Every agent using this server should first read [skill/lceda-schematic-mcp/SKILL.md](skill/lceda-schematic-mcp/SKILL.md).
> Built-in CLI discovery remains the source of truth: `lceda_status` reports the installed version, and `lceda_doc` queries the local API/format reference progressively.

## Verified in this environment

- `JLCEDA Pro 4.1.148.7025a4ca` (auto-updated from 4.1.140; both verified), bridge connected, global mode `ONLINE`
- Local `.eprj3` projects open in `HALF_OFFLINE` (mandatory on 4.1.148: without `--mode half_offline` the headless project tree may stay empty)
- Headless `.eprj3` open → project tree → `openDocument` → `waitForDocumentReady` → `waitForAllDocsConsistent`
- Netlist export: 43 components / 36 nets (135 KB raw JSON) on the sample project
- Native DRC: `sch_Drc.check(true, false, true)` returned 0 violations on the sample page
- Minimal offline-scaffolded `.eprj3` passes `format validate` (0 error) and opens with `Schematic1 / P1`
- Offline parser: 59 components / 34 nets read from the sample page without the editor
- `.epro2 → .eprj3`: sample exported to `.epro2` (176 KB) was converted offline, opened in EDA and produced the same 43 components / 36 nets
- Cloud bridge live test (2026-12-30, logged-in desktop session): listed 31 cloud projects; exported `管道机器人` (4.92 MB `.epro2`) → offline `.eprj3` (6 schematics / 10 pages / 4 PCBs / 1 panel) → opened headless and exported netlist with 216 components / 172 nets; also exported `桥梁路面检测` (3 schematics / 3 PCBs, contains SHT40-AD1B-R2 + ESP32-S3)
- Catalog index (4 projects): 49 pages, 2723 components, 161 chips, 267 circuits; e.g. `温湿度` → `板载温湿度采集` (SHT40-AD1B-R2 U11, C2909890, nets IIC_SCL/IIC_SDA/3.3V/GND), `24V to 5V` → TPS5450DDA + 15uH + feedback divider; added `open-source-collection` (20 schematics / 35 pages / 20 PCBs)
- Import preview tool flags already-in-library and version-like cloud projects before any import; page renders are palette-optimized (699 KB → 135 KB)
- Rendering + zoom-grid inspection: `export_page_png` exported `voice-agent` P1 at 1600 px (~699 KB) and `zoom_schematic_image` produced a 2× annotated crop
- Flask test console verified (`/`, `/api/search`, `/api/project/<id>`, `/api/circuit/<id>`)
- stdio MCP handshake (`initialize` / `tools/list` / `tools/call`) verified with **27 tools**

Details and limitations (what the CLI can and cannot do) are recorded in [docs/CLI能力实测报告.md](docs/CLI能力实测报告.md).
Surveys and design notes: [docs/社区Skill调研.md](docs/社区Skill调研.md), [docs/可沿用方法.md](docs/可沿用方法.md), [docs/绘制路线.md](docs/绘制路线.md), [docs/project-calibration/管道机器人V1.md](docs/project-calibration/管道机器人V1.md).

## Acceptance cases (in progress)

| Case | Directory | Target | Status |
| --- | --- | --- | --- |
| 1. Multi-sensor environmental node | `cases/case-01-env-monitor/` | STM32G030C8T6 + SHT30 / BH1750 / BMP280 + Type-C + 3.3 V LDO + CH340 | Planned |
| 2. Industrial gateway core board | `cases/case-02-industrial-gateway/` | CH32V307 + isolated RS485 / CAN / 100M ETH + 9–24 V input + 5 V / 3.3 V rails | Planned |
| 3. Legacy migration + module reuse | `cases/case-03-module-reuse/` | `.eprj2 → .eprj3`, reuse DC-DC / OLED / WS2812 modules on ESP32-S3 | Planned |

Acceptance checklist (target):

- [x] MCP server skeleton with stdio / HTTP transports
- [x] CLI detection, session lifecycle, netlist export and native ERC via headless sessions
- [x] Offline `.eprj3` parser and minimal project scaffolding
- [x] Module library with review gate
- [x] Inventory AI API client and read-only MCP tools
- [x] Offline `.epro2 → .eprj3` converter and cloud bridge tools (live cloud export verified with `管道机器人` and `桥梁路面检测`)
- [x] Complete `.eprj3` project library + circuit/chip catalog index + Flask test console
- [x] Device library search, datasheet links, PNG export and zoom-grid visual checks
- [ ] ESP32-S3 temperature/humidity drawing test (next topic, see `docs/绘制路线.md`)
- [ ] Source-API based incremental drawing tools (place component / wire / net label)
- [ ] Module reuse into an existing project (CBB file or Source rebuild) + consistency check
- [ ] `.eprj2 / .eprj / .epro → .eprj3` migration tool
- [ ] 15+ reviewed modules and 3 reproducible cases
- [ ] Demo video and final submission

## Roadmap

1. **M1 (current)**: framework, CLI wrapper, offline parser, module library, inventory tools, netlist/ERC, project scaffold, skill draft.
2. **M2**: incremental drawing and module reuse via Source APIs / CBB files; consistency checks; pin geometry helpers.
3. **M3**: legacy format migration; BOM / PNG / SVG exports; datasheet-aware selection.
4. **M4**: reviewed module library, 3 acceptance cases, demo video, release.

## License

[Apache-2.0](LICENSE). The official `easyeda-cli-skill` vendored under `reference/official-easyeda-cli-skill/` keeps its own Apache-2.0 license.

---

`#嘉立创EDA AI生态热身赛`
