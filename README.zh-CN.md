# LCEDA Schematic MCP

[English](README.md) | **中文**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-stdio%20%7C%20Streamable%20HTTP-6E56CF)
![JLCEDA Pro](https://img.shields.io/badge/JLCEDA%20Pro-4.1.148%20tested-0A66C2)
![Status](https://img.shields.io/badge/status-early%20development-orange)
![License](https://img.shields.io/badge/License-Apache--2.0-green)
![Contest](https://img.shields.io/badge/%E5%98%89%E7%AB%8B%E5%88%9BEDA%20AI%E7%94%9F%E6%80%81%E7%83%AD%E8%BA%AB%E8%B5%9B-2026--2027-ff6600)

> **参赛必填话题：** `#嘉立创EDA AI生态热身赛`
>
> 参赛赛道：**工具生态 — CLI / SDK / MCP**，以嘉立创 EDA 专业版内置 CLI 与 `.eprj3` 原生工程格式为底座。

一个让 AI 驱动**嘉立创 EDA 专业版原理图设计**更可靠、可复现的 MCP（Model Context Protocol）服务。

它不让模型从零“画”原理图，而是采用「**标准化模块库优先、增量绘制兜底**」：成熟电路经人工审核入库为模块资产，后续设计优先检索复用；库外新增部分绘制完成后，用编辑器原生网表与 DRC/ERC 做闭环校验。

## 解决什么问题

| 痛点 | 本项目做法 |
| --- | --- |
| AI 从零画原理图易漏器件、错引脚、布局乱 | 复用经人工审核的成熟模块，仅对新增部分增量绘制 |
| 翻手册、找参考电路、核对引脚耗时 | 库存系统选型 + EDA 器件库检索 + `.eprj3` 历史工程离线解析 |
| 大模型与 EDA 之间缺少标准入口 | 标准 MCP 服务（stdio + Streamable HTTP），兼容 Trae、Claude Code 等宿主 |
| 团队设计资产难沉淀 | SQLite 模块索引 + 审核门禁（`draft → approved → deprecated`）+ 校验和 |
| 存量工程无法进入自动化流程 | `.eprj3` 离线解析先行，`.eprj2/.eprj/.epro → .eprj3` 移植在路线图中 |

## 架构

```text
MCP 宿主（Trae / Claude Code / 其他 Agent）
        │  stdio 或 Streamable HTTP
        ▼
lceda-schematic-mcp
├── lceda_cli.py       → lceda-pro doctor / open / session / invoke / doc / format validate（强制 HALF_OFFLINE）
├── eprj3.py / epro2.py → .eprj3 离线解析 + .epro2 → .eprj3 离线转换（原理图 + PCB）
├── cloud_bridge.py    → 已登录桌面会话 → 列云端工程并导出（.epro2 → .eprj3）
├── catalog.py         → 项目库目录索引（项目/图页/器件/芯片/电路）
├── elem_client.py     → 库存系统（ELEM·库）只读客户端
├── js/                → invoke 片段（网表、原生 DRC/ERC、PNG 导出）
└── server.py          → 25 个 MCP 工具
        ▼
嘉立创 EDA 专业版桌面客户端（4.1.148）/ library/projects 下的完整 .eprj3 工程
dashboard/app.py       → Flask 测试上位机（浏览项目库、检索目录、重建索引）
```

## 当前已实现能力（M1 初始版本）

- **环境与会话**：`lceda_status`、`open_lceda_project`、`close_lceda_session`、`lceda_doc`
- **工程离线解析**：`inspect_project` 无需启动编辑器，读取结构、器件（位号/型号/立创编号/封装）、网络与统计
- **工程骨架创建**：`create_project` 离线生成可被专业版打开的最小 `.eprj3` 工程，并自动 `format validate`
- **源码校验**：`validate_source` 封装 `lceda-pro format validate`（schema、引用、CRLF 提示）
- **网表导出**：`export_netlist` 无头会话等待工程树/文档/画布屏障后导出 `JLCEDA` / `Protel2` 等网表，返回归约后的器件与网络
- **原生 ERC/DRC**：`run_erc` 逐页执行 `sch_Drc.check(true, false, true)`，按严重度统计违规
- **项目库 + 目录索引**：每个工程以完整 `.eprj3`（原理图 + PCB）存入 `library/projects/<slug>/`；`catalog.py` 生成可检索的**电路**（功能分区典型应用，如 `24V to 5V` → TPS5450DDA + 15uH + 反馈分压）、**芯片**（型号/立创编号/封装/引脚网络/相邻外围/所在分区）与器件索引，导出 SQLite + `library/index/<slug>.md` + `catalog.json`
- **目录优先工具**：`list_library_projects`、`search_catalog`、`get_circuit`、`get_chip`、`clone_page_to_project`（拷贝源图页为新工程作为微调基线）、`run_project_js`（源级微调）、`preview_library_import`（导入前查重：库中已有/多版本/重复/需确认）、`create_action_manual`（按需求先生成含工程目录/工程名/检索/排版/校验的行动手册）
- **绘制辅助**：`search_library_device`（目录无记录时搜嘉立创系统器件库）、`datasheet_links`（LCSC / Alldatasheet 手册链接）、`export_page_png` + `zoom_schematic_image`（导出图页 PNG 并自动压缩 699KB→135KB；裁剪放大 + 坐标网格核对，借自 SayHand“放大再确认”）
- **库存查询**：`search_inventory`、`inventory_stats`、`inventory_bins`（只读，已确认不开放写接口）
- **云端工程桥**：`list_cloud_projects` / `export_cloud_project`（复用已登录桌面会话 → `.epro2` → `.eprj3`，落在 `incoming/cloud/`）；网页版导出的 `.epro2` 可用 `convert_epro2_file` / `tools/cloud_sync.py convert` 完全离线转换
- **测试上位机（Flask）**：`python dashboard/app.py` → http://127.0.0.1:7860，浏览项目库、检索电路/芯片、查看详情、重建索引

## 仓库结构

详见 [docs/目录说明.md](docs/目录说明.md)。

```text
src/lceda_mcp/     MCP 服务源码（工具、CLI 封装、.eprj3/.epro2 解析、目录索引、云端桥、库存客户端）
library/projects/  完整 .eprj3 工程（原理图 + PCB）：pipe-robot、bridge-monitor、voice-agent
library/index/     生成的人读目录（<slug>.md）与 catalog.json
library/renders/   导出的原理图 PNG 渲染
dashboard/         Flask 测试上位机
skill/             Agent Skill（SKILL.md：目录优先绘制工作流）
rules/             硬规则 R1-R19 与校准记录
data/              运行时数据（gitignored）：catalog.db、网表缓存、导出、局部放大图
cases/             可复现验收案例（case-01 .. case-03）
tools/             probe_env.py、eprj3_report.py、cloud_sync.py、catalog_build.py
docs/              目录说明、架构、CLI 实测、绘制路线、校准记录、调研
reference/         官方 easyeda-cli-skill、样例 .eprj3 工程、原理图渲染图
tests/             pytest 单元测试
```

> 遗留说明：早期“按页拆模块”的 `modules/` 目录与 `module_store.py` 已废弃（被完整 `.eprj3` 工程 + 目录索引取代），暂保留待维护者确认后清理。

## 环境要求

| 项目 | 要求 |
| --- | --- |
| 嘉立创 EDA 专业版桌面客户端 | CLI v4.1.70+；**实测 4.1.140.8cc86230**（Source API 屏障与原生 DRC 已验证） |
| Python | 3.10+（实测 3.12） |
| 操作系统 | Windows 10/11（实测）；macOS/Linux 将 `easyeda-pro` / `lceda-pro` 加入 PATH 后应可用 |
| 网络 | 仅库存 API 查询时需要 |

浏览器版没有 CLI / bridge，必须使用桌面客户端。

## 安装

```bash
git clone <YOUR_REPO_URL> lceda-schematic-mcp
cd lceda-schematic-mcp
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e .              # stdio 模式零第三方依赖
pip install -e ".[http]"      # 可选：仅 Streamable HTTP 模式需要
cp .env.example .env          # 可选：填写 ELEM_API_CODE 以启用库存查询
```

环境自检：

```bash
python tools/probe_env.py --inventory
python tools/eprj3_report.py reference/samples/voice_agent_eprj3 --components
```

## 启动 MCP 服务

```bash
python -m lceda_mcp.server              # stdio（默认，零第三方依赖）
python -m lceda_mcp.server --http       # Streamable HTTP：http://127.0.0.1:8765/mcp（需 .[http]）
```

MCP 宿主配置示例（stdio，已验证无需安装任何第三方 Python 包）：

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

> 执行 `pip install -e .` 后即可省略 `PYTHONPATH`，并可用 `lceda-schematic-mcp` 命令启动。

> 使用本服务的 Agent 请先阅读 [skill/lceda-schematic-mcp/SKILL.md](skill/lceda-schematic-mcp/SKILL.md)。
> 命令与 API 签名始终以本机为准：`lceda_status` 报告已安装版本，`lceda_doc` 渐进查询本机 API / 格式文档。

## 本机实测结论

- `JLCEDA Pro 4.1.148.7025a4ca`（由 4.1.140 自动升级；两版本均已验证），bridge 已连接，全局模式 `ONLINE`
- 本地 `.eprj3` 以 `HALF_OFFLINE` 打开（4.1.148 必须：不传 `--mode half_offline` 时 headless 工程树可能一直为空）
- 无头打开 `.eprj3` → 读工程树 → `openDocument` → `waitForDocumentReady` → `waitForAllDocsConsistent` 全链路跑通
- 网表导出：样例工程 43 个器件 / 36 个网络，原始 JSON 约 135 KB
- 原生 DRC：样例图页 `sch_Drc.check(true, false, true)` 返回 0 条违规
- 离线生成的最小 `.eprj3` 通过 `format validate`（0 error），打开后可见 `Schematic1 / P1`
- 离线解析：不启动编辑器读取样例图页 59 个器件 / 34 个网络
- `.epro2 → .eprj3`：样例工程导出 `.epro2`（176 KB）后离线转换，客户端可打开且网表一致（43 器件 / 36 网络）
- 云端桥实测（2026-12-30，已登录桌面会话）：列出 31 个云端工程；导出「管道机器人」`.epro2`（4.92 MB）→ 离线拆分 `.eprj3`（6 原理图 / 10 图页 / 4 PCB / 1 panel）→ 无头打开并导出网表 216 器件 / 172 网络；另导出「桥梁路面检测」（3 原理图 / 3 PCB，含 SHT40-AD1B-R2 + ESP32-S3）
- 目录索引（4 个工程）：49 图页、2723 器件、161 芯片、267 电路；如 `温湿度` 命中 `板载温湿度采集`（SHT40-AD1B-R2 U11，C2909890，网络 IIC_SCL/IIC_SDA/3.3V/GND），`24V to 5V` 命中 TPS5450DDA + 15uH + 反馈分压；新增 `开源项目`（20 原理图/35 图页/20 PCB）
- 图页渲染与局部放大核对：`export_page_png` 成功导出 `voice-agent` P1（1600px，约 699 KB），`zoom_schematic_image` 生成 2 倍网格标注裁剪图
- Flask 测试上位机接口验证通过（`/`、`/api/search`、`/api/project/<id>`、`/api/circuit/<id>`）
- stdio MCP 握手（`initialize` / `tools/list` / `tools/call`）已验证，共 **27 个工具**；`preview_library_import` 实测正确标记库中已有/版本类工程；PNG 优化 699KB→135KB

CLI 能做什么、不能做什么及替代方案见 [docs/CLI能力实测报告.md](docs/CLI能力实测报告.md)。
社区调研、设计方法与绘制路线：[docs/社区Skill调研.md](docs/社区Skill调研.md)、[docs/可沿用方法.md](docs/可沿用方法.md)、[docs/绘制路线.md](docs/绘制路线.md)、[docs/project-calibration/管道机器人V1.md](docs/project-calibration/管道机器人V1.md)。

## 验收案例（建设中）

| 案例 | 目录 | 目标 | 状态 |
| --- | --- | --- | --- |
| 1. 多传感器环境监测节点 | `cases/case-01-env-monitor/` | STM32G030C8T6 + SHT30 / BH1750 / BMP280 + Type-C + 3.3 V LDO + CH340 | 计划中 |
| 2. 工业通信网关核心板 | `cases/case-02-industrial-gateway/` | CH32V307 + 隔离 RS485 / CAN / 百兆 ETH + 9–24 V 输入 + 5 V / 3.3 V 两级电源 | 计划中 |
| 3. 存量工程移植 + 多模块复用 | `cases/case-03-module-reuse/` | `.eprj2 → .eprj3`，复用 DC-DC / OLED / WS2812 模块并适配 ESP32-S3 | 计划中 |

目标验收表：

- [x] MCP 服务骨架（stdio / HTTP）
- [x] CLI 探测、会话生命周期、无头会话网表导出与原生 ERC
- [x] `.eprj3` 离线解析与最小工程骨架创建
- [x] 模块库与审核门禁
- [x] 库存 AI 接口客户端与只读 MCP 工具
- [x] 离线 `.epro2 → .eprj3` 转换器与云端桥工具（已用「管道机器人」「桥梁路面检测」完成真实云端导出验证）
- [x] 完整 `.eprj3` 项目库 + 电路/芯片目录索引 + Flask 测试上位机
- [x] 器件库搜索、数据手册链接、图页 PNG 导出与局部放大视觉核对
- [ ] ESP32-S3 温湿度绘制测试（下一话题，按 `docs/绘制路线.md` 执行）
- [ ] 基于 Source API 的增量绘制工具（放器件 / 连线 / 网络标签）
- [ ] 模块复用到目标工程（CBB 文件或 Source 重建）+ 一致性校验
- [ ] `.eprj2 / .eprj / .epro → .eprj3` 移植工具
- [ ] 15+ 经审核模块与 3 个可复现案例
- [ ] 演示视频与最终提交

## 路线图

1. **M1（当前）**：框架、CLI 封装、离线解析、模块库、库存工具、网表/ERC、工程骨架、Skill 初稿。
2. **M2**：Source API / CBB 文件复用与增量绘制；一致性校验；引脚几何辅助。
3. **M3**：旧格式移植；BOM / PNG / SVG 导出；数据手册辅助选型。
4. **M4**：经审核模块库、3 个验收案例、演示视频、正式发布。

## 开源协议

[Apache-2.0](LICENSE)。`reference/official-easyeda-cli-skill/` 为官方 easyeda-cli-skill 原版，保留其 Apache-2.0 协议。

---

`#嘉立创EDA AI生态热身赛`
