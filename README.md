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
├── lceda_cli.py       → lceda-pro doctor / open / session / invoke / doc / format validate
├── eprj3.py           → offline parser for .eprj3 folders (.esch2 / .ecfg / project.eprj3)
├── module_store.py    → SQLite module index + modules/ fragments
├── elem_client.py     → ELEM inventory AI API (local stock lookup)
├── js/                → invoke snippets (project info, netlist, native DRC/ERC)
└── server.py          → FastMCP tools
        ▼
JLCEDA Pro desktop client (lceda-pro 4.1.140) / local .eprj3 projects
```

## Features (current milestone)

- **Environment & session tools**: `lceda_status`, `open_lceda_project`, `close_lceda_session`, `lceda_doc`
- **Offline project parsing**: `inspect_project` reads structure, components (designator, MPN, LCSC part, footprint), nets and statistics from `.eprj3` without launching the editor
- **Project scaffolding**: `create_project` generates a minimal `.eprj3` project that opens in JLCEDA Pro and validates with `format validate`
- **Source validation**: `validate_source` wraps `lceda-pro format validate` (schema, references, CRLF warnings)
- **Netlist export**: `export_netlist` opens a headless session, waits for project/document/canvas barriers, exports `JLCEDA` / `Protel2` … netlists and returns normalized components + nets
- **Native ERC/DRC**: `run_erc` runs `sch_Drc.check(true, false, true)` per page and reports violations by severity
- **Module library**: `search_modules`, `get_module`, `add_module_to_lib`, `review_module`; every module is stored as a standalone `.eprj3` project (`modules/<category>/<module-id>/`) and legacy projects are migrated to `.eprj3` before ingestion
- **Inventory lookup**: `search_inventory`, `inventory_stats`, `inventory_bins` (read-only, ELEM inventory API)
- **Cloud project bridge**: `list_cloud_projects` / `export_cloud_project` (reuses a logged-in desktop client session → `.epro2` → `.eprj3` in `incoming/cloud/`) and offline `convert_epro2_file` / `tools/cloud_sync.py convert` for `.epro2` archives exported from the web editor

## Repository layout

See [docs/directory-guide.md](docs/directory-guide.md) for details.

```text
src/lceda_mcp/     MCP server source (tools, CLI wrapper, .eprj3 parser, module store, inventory client)
skill/             Agent Skill (SKILL.md) describing the workflow
rules/             Hard rules + calibration checklist for agents
modules/           Module fragments (page.esch2 + module.json)
data/              Runtime SQLite index and exports (gitignored)
cases/             Reproducible acceptance cases (case-01 .. case-03)
tools/             Standalone helper scripts (probe_env.py, eprj3_report.py)
docs/              Directory guide, CLI capability report, inventory API notes, architecture, originals
reference/         Official easyeda-cli-skill, sample .eprj3 project, schematic renders
tests/             pytest unit tests
```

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
- Cloud bridge live test (2026-12-30, logged-in desktop session): listed 31 cloud projects; exported `管道机器人` (4.92 MB `.epro2`) → offline `.eprj3` (6 schematics / 10 pages / 4 PCBs / 1 panel) → opened headless and exported netlist with 216 components / 172 nets
- stdio MCP handshake (`initialize` / `tools/list` / `tools/call`) verified with 19 tools; `create_project` → `validate_source` → `inspect_project` and `add_module_to_lib` → `review_module` → `search_modules` flows pass end to end

Details and limitations (what the CLI can and cannot do) are recorded in [docs/cli-capability-report.md](docs/cli-capability-report.md).
Surveys and design notes: [docs/community-skill-survey.md](docs/community-skill-survey.md), [docs/reused-methods.md](docs/reused-methods.md).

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
- [x] Offline `.epro2 → .eprj3` converter and cloud bridge tools (live cloud export verified with the `管道机器人` project)
- [x] Module library stored as standalone `.eprj3` projects with review gate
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
