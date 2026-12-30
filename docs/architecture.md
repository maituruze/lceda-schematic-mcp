# 架构与路线 / Architecture & Roadmap

## 设计原则

1. **正确率优先**：以“经人工审核的标准化原理图模块库”为底座，库内模块整段复用，AI 只做库外增量绘制。
2. **双执行路径**：在线执行走 `lceda-pro` CLI（`open → invoke → format validate`）；离线读取/入库走 `.eprj3` 原生解析。
3. **发现优先**：命令、API 签名、格式字段一律以本机 `--help` / `doc api` / `doc format` 输出为准，仓库文档只记录实测结论与工作流。
4. **可审计**：模块有 `draft → approved → deprecated` 生命周期；approve 必须实名审核人；资产与索引分离（文件在 `modules/`，SQLite 可重建）。

## 分层

> 传输层：`stdio` 由内置 `mcp_core.py`（JSON-RPC 2.0，协议 2025-06-18）实现，**零第三方依赖**；`--http`（Streamable HTTP）为可选增强，安装 `.[http]`（`mcp` SDK）后启用，两者共用同一批工具函数。

```text
Agent / 大模型（Trae、Claude Code、等）
        │  MCP: stdio / Streamable HTTP
        ▼
lceda-schematic-mcp (src/lceda_mcp/server.py)
  ├─ 环境探测与会话   lceda_cli.py  → lceda-pro doctor / open / session / invoke
  ├─ 离线工程解析     eprj3.py      → project.eprj3 / *.esch2 / *.ecfg
  ├─ 模块库引擎       module_store.py → data/module_library.db + modules/（每个模块独立 .eprj3）
  ├─ 校验             validate_source / export_netlist / run_erc（JS 片段）
  ├─ 云端工程桥       cloud_bridge.py + epro2.py → 已登录桌面会话列工程/下载 .epro2 → 离线拆 .eprj3（incoming/cloud/）
  ├─ 选型数据源       elem_client.py → ELEM·库库存 API；lceda_doc + lib_Device（后续）
  └─ 文档发现         lceda_doc     → doc api / doc format 渐进查询
        │
        ▼
嘉立创 EDA 专业版桌面客户端（lceda-pro 4.1.140）  /  本地 .eprj3 工程文件
```

## 工具清单（当前初始版本）

| 工具 | 作用 | 依赖 |
| --- | --- | --- |
| `lceda_status` | CLI 版本、bridge、模式、会话与环境配置 | CLI |
| `open_lceda_project` / `close_lceda_session` | 打开/关闭会话（记录自建会话） | CLI |
| `lceda_doc` | 渐进查询本机 API / 格式文档 | CLI |
| `create_project` | 离线生成最小可打开的 `.eprj3` 骨架并校验 | CLI（校验） |
| `inspect_project` | 离线读取工程结构、器件、网络 | 无 |
| `validate_source` | 校验 `.esch2/.epcb2` 记录流 | CLI |
| `export_netlist` | 无头导出 JLCEDA/Protel2 网表并归约 | CLI + 会话 |
| `run_erc` | 原生原理图 DRC/ERC 详细检查 | CLI + 会话 |
| `search_modules` / `get_module` | 模块检索（默认仅 approved） | 模块库 |
| `add_module_to_lib` / `review_module` | 模块入库与审核门禁 | 模块库 |
| `search_inventory` / `inventory_stats` / `inventory_bins` | 库存系统只读查询 | ELEM API |
| `list_cloud_projects` | 检查登录状态并列出云端工程 | 已登录桌面会话 |
| `export_cloud_project` | 云端工程 → `.epro2` → `.eprj3`（`incoming/cloud/`） | 已登录桌面会话 + epro2 转换 |
| `convert_epro2_file` | 离线把本地 `.epro2` 拆分为 `.eprj3` | 无（纯 Python） |

## 验收案例落位（待完成）

| 案例 | 目录 | 目标 | 状态 |
| --- | --- | --- | --- |
| 案例 1 多传感器环境监测节点 | `cases/case-01-env-monitor/` | STM32G030 + SHT30/BH1750/BMP280 + Type-C + LDO + CH340 | 待建 |
| 案例 2 工业通信网关核心板 | `cases/case-02-industrial-gateway/` | CH32V307 + RS485/CAN/ETH 隔离 + 9–24V 两级电源 | 待建 |
| 案例 3 存量工程移植 + 多模块复用 | `cases/case-03-module-reuse/` | `.eprj2 → .eprj3` + DC-DC/OLED/WS2812 复用 + ESP32-S3 适配 | 待建 |

## 路线图

- **M1（当前）**：框架、CLI 封装、离线 eprj3 解析、模块库、库存查询、网表/ERC/最小工程创建、Skill 初稿、云端桥（`.epro2 → .eprj3` 离线转换 + 已登录会话导出）。
- **M2**：模块复用落地（`addCbbCircuitFromFile` 或 Source API 重建）；Source 写入工具（放器件/导线/网络标签 + 引脚几何计算）与写前备份/写后 save 核验；模块一致性校验；云端导出登录态实测；工程变更历史/回放。
- **M3**：`.eprj2/.eprj/.epro → .eprj3` 移植工具（`.epro2` 已支持）；BOM/PNG/SVG 导出；数据手册/立创 API 选型增强。
- **M4**：首批 15–40 个经审核模块、3 个可复现案例、演示视频、GitHub 公开仓库与 README。

## 当前已知设计取舍

- 模块资产统一保存为独立的 `.eprj3` 文件夹工程（`modules/<category>/<module-id>/<module-id>.eprj3` + `sch/...` + `module.json`），可直接在专业版打开审核；当前整页入库，按区域裁剪为后续增强。
- 早期工程（`.eprj2` / `.eprj` SQLite、云端在线工程、`.epro` 备份）需先转换为 `.eprj3` 再进入模块库：优先用桌面客户端打开后另存 `.eprj3`，再在阶段二补充离线转换器。
- 离线解析的 `nets` 来自图页 `ATTR(key=NET)` 与网络标号，仅用于检索与概览；准确网络关系以 `export_netlist` 为准。
- `create_project` 采用离线脚手架（已实测可被客户端打开），不依赖 `dmt_Project.createProject`（依赖会话所在客户端工程目录与离线模式）。
