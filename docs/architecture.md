# 架构与路线 / Architecture & Roadmap

## 设计原则（2026-12-30 用户校正版）

1. **完整工程为资产**：每个历史工程（含云端在线工程）先转换为完整 `.eprj3`（原理图 + PCB）存入 `library/projects/<slug>/`，不拆页、不丢 PCB。
2. **目录索引驱动绘制**：为工程建立电路/芯片/器件目录（SQLite + Markdown/JSON 目录文档）。画原理图时**先检索目录**有无相关电路或芯片记录，有就**拷贝微调**；目录没有才去嘉立创器件库检索、查阅数据手册典型应用。
3. **正确率优先 + 视觉闭环**：校验（`validate_source` / `export_netlist` / `run_erc`）+ 渲染局部放大核对（`export_page_png` → `zoom_schematic_image`，借自 SayHand 的“放大再确认、改后复核”）。
4. **发现优先**：CLI 命令/API 签名/格式字段一律以本机 `--help` / `doc api` / `doc format` 为准。

## 分层

```text
Agent / 大模型（Trae、Claude Code 等）
        │  MCP: stdio（零依赖）/ Streamable HTTP（可选 mcp 包）
        ▼
lceda-schematic-mcp (src/lceda_mcp/server.py)
  ├─ 环境与会话       lceda_cli.py    → lceda-pro doctor/open/session/invoke/doc/validate（本地工程强制 HALF_OFFLINE）
  ├─ 项目库与目录     catalog.py      → library/projects（完整 .eprj3）+ catalog.db + library/index/
  ├─ 离线工程解析     eprj3.py / epro2.py → .esch2 读取/生成、.epro2 → .eprj3 离线拆分
  ├─ 云端工程桥       cloud_bridge.py → 已登录桌面会话列表/下载 .epro2（incoming/cloud/）
  ├─ 校验与渲染       js/netlist.js / drc.js / export_png.js → 网表、原生 ERC、图页 PNG
  ├─ 视觉核对         zoom_schematic_image（Pillow：裁剪放大 + 坐标网格，SayHand 思路）
  ├─ 选型数据源       elem_client.py（ELEM·库库存只读）+ lib_Device 搜索 + datasheet_links
  └─ 测试上位机       dashboard/app.py（Flask：浏览项目库/检索目录/详情/重建索引）
        ▼
嘉立创 EDA 专业版桌面客户端（lceda-pro 4.1.148） / library/projects 下的 .eprj3 工程
```

## 数据流

1. **收集**：`tools/cloud_sync.py export "<云端工程名>"` → `incoming/cloud/<name>.epro2` → 离线转 `<name>/`（完整 `.eprj3`）。
2. **入库**：整理为 `library/projects/<slug>/`（`<slug>.eprj3` + `project.meta.json`）→ `python tools/catalog_build.py`：
   - 缺少网表缓存时用无头会话导出 JLCEDA 网表（`data/cache/netlists/<slug>.json`）；
   - 离线解析每页器件坐标/TEXT 标签/分区框；网表补齐型号/封装/立创编号/引脚网络；
   - 生成 `chips`（芯片记录：引脚网络 + 相邻外围 + 最近分区）、`circuits`（分区标签 + 非全局网络扩展的典型应用器件集；另有整页条目）、`components`；
   - 输出 `library/index/<slug>.md` 与 `library/index/catalog.json`，写 `data/catalog.db`。
3. **检索与拷贝**：Agent 用 `search_catalog` / `get_circuit` / `get_chip` → `clone_page_to_project` 克隆源图页为新工程 → `run_project_js` 微调/放置 → 校验 → 渲染核对。
4. **补齐**：目录无记录的器件用 `search_library_device` + `datasheet_links` + `search_inventory` 选型并核对典型应用。

## 工具清单（当前）

| 工具 | 作用 |
| --- | --- |
| `lceda_status` / `open_lceda_project` / `close_lceda_session` / `lceda_doc` | 环境探测、会话、文档渐进查询 |
| `list_library_projects` / `search_catalog` / `get_circuit` / `get_chip` | 项目库与目录索引检索 |
| `clone_page_to_project` / `run_project_js` | 拷贝源图页为独立工程、源级微调/放置（高级） |
| `search_library_device` / `datasheet_links` / `search_inventory` / `inventory_stats` / `inventory_bins` | 器件库搜索、数据手册链接、本地库存只读 |
| `create_project` / `inspect_project` / `validate_source` | 新建骨架、离线读取、格式校验 |
| `export_netlist` / `run_erc` | 网表导出、原生 ERC/DRC |
| `export_page_png` / `zoom_schematic_image` | 图页 PNG 导出、局部放大+网格视觉核对 |
| `list_cloud_projects` / `export_cloud_project` / `convert_epro2_file` | 云端工程导出桥（.epro2 → .eprj3） |

> 说明：旧“按页拆模块”方案（`modules/`、`module_store.py`、原 `search_modules` 等工具）已于 2026-12-30 废弃并从 MCP 移除，相关遗留文件待用户确认后清理。

## 目录索引设计（catalog）

- `projects`：工程元信息（名称/来源 UUID/规模/路径/标签）。
- `pages`：原理图/图页/真实器件数/离线网络/分区标签。
- `components`：真实器件（位号/型号/值/MPN/立创编号/封装/坐标/网络/最近分区）。
- `chips`：U/IC 类器件记录（引脚网络、相邻外围 Top20、最近分区标签、关键词）。
- `circuits`：`kind=label` 功能分区电路（最近分区器件 + 通过非全局、非总线网络扩展的外围器件）与 `kind=page` 整页条目；含器件清单、关键芯片、网络、bbox、源文件。

## 验收案例落位（待完成）

| 案例 | 目录 | 目标 | 状态 |
| --- | --- | --- | --- |
| 案例 1 多传感器环境监测节点 | `cases/case-01-env-monitor/` | 下一话题：ESP32-S3 采集温湿度（参考 `docs/drawing-route.md`） | 准备中 |
| 案例 2 工业通信网关核心板 | `cases/case-02-industrial-gateway/` | CH32V307 + 隔离 RS485/CAN/ETH + 9–24V 两级电源 | 待建 |
| 案例 3 存量工程移植 + 复用 | `cases/case-03-module-reuse/` | `.eprj2/.eprj → .eprj3` + 目录检索拷贝微调 | 待建 |

## 路线图

- **M1（完成）**：MCP 框架、CLI 封装、离线解析、网表/ERC、云端导出桥、完整工程入库（管道机器人/桥梁路面检测/语音智能体）、目录索引、Flask 测试上位机、渲染+放大核对工具。
- **M2（进行中）**：ESP32-S3 温湿度绘制测试（按 `docs/drawing-route.md`）；按需补齐离线区域裁剪/合成与 Source API 绘制辅助；修复 `lib_Device.search` 精确立创编号查询封装。
- **M3**：`.eprj2/.eprj/.epro → .eprj3` 离线移植；更多历史工程入库；目录语义检索增强。
- **M4**：3 个可复现案例、演示视频、GitHub 完善与提交。
