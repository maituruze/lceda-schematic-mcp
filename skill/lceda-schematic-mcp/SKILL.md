---
name: lceda-schematic-mcp
description: >-
  通过 lceda-schematic-mcp 服务驱动嘉立创 EDA 专业版完成原理图工作流：先检索项目库目录索引
  （电路/芯片/器件记录，源工程为完整 .eprj3 含原理图+PCB），命中则拷贝微调；目录无记录时在嘉立创
  器件库搜索并查阅数据手册典型应用；再绘制、校验（validate/netlist/ERC）、渲染 PNG 局部放大核对。
  触发词：嘉立创EDA、lceda-pro、原理图、eprj3、项目库、目录索引、拷贝微调、ERC、网表、MCP。
  命令/API 签名以本机 lceda-pro --help 与 doc 输出为准；本文件是工作流指南。
---

# LCEDA Schematic MCP · Agent Skill

## 核心原则（按优先级）

1. **先查目录再画**：`search_catalog` 检索已有电路/芯片记录；有相关记录就 `get_circuit` / `get_chip` 查看并**拷贝微调**（`clone_page_to_project` / `run_project_js`），不要从空页硬画、不要重复造轮子。
2. **目录无记录才查库/查手册**：`search_library_device`（嘉立创器件库）→ `datasheet_links` 阅览数据手册典型应用（引脚、去耦、上拉、地址、复位）→ 再放置；不确定的引脚不得猜测。
3. **完整工程是唯一事实源**：`library/projects/<slug>/<slug>.eprj3` 保留原理图 + PCB；索引（`data/catalog.db` / `library/index/`）只做检索与引用，不拆页、不改源工程。
4. **正确性闭环**：任何绘制/修改后必须 `validate_source`（严格）→ `export_netlist` 核对网络 → `run_erc`（0 error）→ `export_page_png` + `zoom_schematic_image` 视觉核对（局部放大再确认，借自 SayHand 思路）。
5. **本地工程强制 HALF_OFFLINE**：打开 `.eprj3` 用 `--mode half_offline`（4.1.148 实测必须）；写前整目录备份，写后 `waitForPersistReady` / `save()` 并核对磁盘。
6. **会话礼貌**：只关闭自己打开的会话；不要关闭 `origin:user` 的用户窗口；不要调用 `stop` / `session abort`。
7. **库存只读**：`search_inventory` 等只读查询；不自动改库存。
8. **审核与沉淀**：新绘制的成熟电路可整理为新的 `.eprj3` 参考工程入库（由用户确认后）；不要自动改写 `rules/`，规则修订走“提出候选→用户确认”（见 R17）。

> 遗留说明：仓库中 `modules/` 与 `src/lceda_mcp/module_store.py` 是已废弃的“按页拆模块”旧方案（未删除，待用户确认清理），**不要使用**；新方案一律走 `library/` + `catalog`。

## 工具地图

| 场景 | MCP 工具 | 说明 |
| --- | --- | --- |
| 开始前探测环境 | `lceda_status` | CLI 版本、bridge、模式、会话、库存配置 |
| 看本机 API/格式文档 | `lceda_doc` | 先 `search`，再 `class_name`，再 `method_name`；`query_type=api|format` |
| 行动手册（先出计划） | `create_action_manual` | 根据用户需求生成/完善行动手册：工程目录、工程名/id、检索关键词、复用/补齐/排版/校验/验收；确认后照着手册执行 |
| 导入预检 | `preview_library_import` | 导入云端/历史工程前查重：库中已有/疑似多版本/重复/需确认，空白工程不导入 |
| 查项目库 | `list_library_projects` | 列出完整 `.eprj3` 工程与规模（图页/PCB/器件/芯片/电路） |
| 检索目录 | `search_catalog(query, kind)` | `kind=all/circuit/chip/component/project`；先搜芯片型号/功能词 |
| 看电路记录 | `get_circuit(circuit_id)` | 器件清单（位号/型号/封装/立创/坐标）、关键芯片、网络、bbox、源工程/源文件 |
| 看芯片记录 | `get_chip(chip_id_or_mpn)` | 型号/立创编号/封装/引脚网络/相邻外围器件/所在分区标签 |
| 拷贝微调的起点 | `clone_page_to_project` | 把源工程某图页复制为新的独立 `.eprj3` 工程（默认 `projects/<id>/`） |
| 源级微调/放置 | `run_project_js` | 在无头会话执行 JS（`eda.*`，Source API）；写入后必须重新校验 |
| 器件库搜索（目录无记录） | `search_library_device` | 嘉立创系统库模糊搜索：uuid/立创编号/符号名/封装名/厂商/描述 |
| 数据手册与典型应用 | `datasheet_links` | 返回 LCSC / Alldatasheet / 立创EDA 检索链接；用 WebFetch/浏览器阅览 |
| 本地库存核对 | `search_inventory` / `inventory_stats` / `inventory_bins` | 优先选本地有货器件（只读） |
| 校验源码 | `validate_source` | 新建/改写源码必须严格校验；旧版本导出文件才用 `lenient=True` |
| 离线看工程 | `inspect_project` | 不启动编辑器读取结构/器件/网络 |
| 工程骨架 | `create_project` | 离线生成最小可打开 `.eprj3` 并校验 |
| 网表 | `export_netlist` | 无头会话导出 JLCEDA 网表并归约（器件/网络） |
| 原生 ERC/DRC | `run_erc` | 逐页 `sch_Drc.check(true,false,true)` 详细结果 |
| 渲染与视觉核对 | `export_page_png` → `zoom_schematic_image` | 导出图页 PNG；裁剪放大局部 + 坐标网格后 Read 图片核对文字/引脚/连线 |
| 会话管理 | `open_lceda_project` / `close_lceda_session` | 默认 headless；只关闭自建会话 |
| 云端工程收集 | `list_cloud_projects` / `export_cloud_project` / `convert_epro2_file` | 已登录桌面会话导出 `.epro2` → 离线 `.eprj3`；网页导出 `.epro2` 可离线转换 |

## 标准工作流：从需求到可验证原理图

0. **先出行动手册**：用 `create_action_manual` 根据用户需求生成/完善带工程目录、工程名/id、检索关键词、复用/补齐、排版、校验与验收清单的**行动手册**；逻辑完整经确认后再照着手册执行，并填写执行记录表。
1. **探测与检索**：`lceda_status` → `search_catalog("ESP32-S3")` / `search_catalog("SHT40")` / `search_catalog("温湿度")` / `search_catalog("AMS1117")`。
2. **阅读记录**：`get_chip` 看引脚网络/相邻外围/所在分区；`get_circuit` 看器件清单/网络/源文件；必要时打开源工程 `inspect_project` 或导出源图页 PNG 对照排版。
3. **拷贝基线**：
   - 用 `clone_page_to_project(source_project, schematic, page, project_id)` 克隆最接近的源图页到新工程（例如 `bridge-monitor` 的主板 V2 图页或 `voice-agent` 的 P1）。
   - 用 `run_project_js` 做源级微调：删无关外设、调整器件/网络/位号；器件放置优先 `sch_SourcePrimitiveComponent.add`，连线 `sch_SourcePrimitiveWire.add`，网络标签 `sch_SourcePrimitiveAttribute.addNetLabel`；写后等 `waitForPersistReady` 与 `waitForAllDocsConsistent`。
   - 微调前先整目录备份；不要破坏原库工程（只操作克隆副本/新工程）。
4. **补齐库外器件**：`search_library_device` → 选型（立创编号/封装/库存）→ `datasheet_links` 查阅手册典型应用 → 按手册放置（去耦电容、I2C 上拉、地址脚、复位/BOOT 等）。
5. **排版规范**（对齐 `docs/绘制路线.md` / 校准记录）：A3 图框 + 标题栏字段齐全；功能分区框 + 加粗标题 TEXT；电源链在左上/上方（DC12V-INPUT → TVS/防浪涌 → DC-BUCK `12V to 5V`（TPS5450DDA+15uH）→ LDO `主控芯片供电`（MIC29302/AMS1117-3.3），模数分离 AGND/AVDD）；ESP32-S3 主控居右/中（PSRAM 占用 IO35/36/37 不得复用；晶振 12pF 可省外接电容）；I2C 温湿度 SHT40 + 4.7k 上拉 + 100nF；气体 BME680；`4.0寸TFT` + 触摸（SPI + CTP I2C）；ES8311 音频（I2S MCLK/SCLK/LRCK/DSDIN/ASDOUT + MIC/SPK）；RS485（SP485EEN，RS485_TX/RX）、ETHERNET--UART、LoRa；4 路继电器（KF301）、Button1~4 + EC11 编码器、WS2812 状态灯、预留 IO/测试焊盘；短注释紧贴模块（TVS 防静电和浪涌 / 12V to 5V / DC-BUCK / 模数分离 / NC）；100mil 网格对齐、导线只走横竖、文字不重叠；新位号统一 `R/C/U/J/TP/SW/LED` 并补齐型号/封装/立创编号。
6. **校验闭环**：`validate_source`（严格）→ `inspect_project` → `export_netlist`（核对电源/地/I2C/EN/BOOT/去耦/悬空）→ `run_erc`（0 error，warning 逐条说明）。
7. **视觉核对**：`export_page_png` → `zoom_schematic_image` 放大每个分区 + 网格检查文字/引脚/连线；改动后再次导出复核（“放大再确认、改后复核”）。
8. **交付**：给出工程路径、网表摘要（器件/网络数）、ERC 结果、PNG 路径、已解决问题与遗留项；不要声称通过除非有工具输出证据。

## 渐进式文档查询（省上下文）

```text
lceda_doc(query_type="api", search="createBoard")
lceda_doc(query_type="api", class_name="DMT_Board")
lceda_doc(query_type="api", class_name="DMT_Board", method_name="createBoard")
lceda_doc(query_type="format", class_name="TMSchComponent")
```

## 红线

- 不从空页硬画；不在目录有匹配记录时忽略记录。
- 不编造引脚、参数、立创编号；不确定就查手册/器件库/库存，或标注“待确认”。
- 不跳过 `validate_source`；新建/改写源码不得用 `lenient` 蒙混；存量旧版本导出文件才可 `lenient` 并注明。
- 不手改 `.eprj2` SQLite；不在无备份情况下批量改写用户已有工程；不关闭用户窗口。
- 不自动改库存（只读）；不把授权码/`.env` 写入仓库。
- 不声称“ERC 通过/器件齐全/排版无误”除非有工具结果与渲染核对证据；`run_erc` 的 `strict=true` 时 warning 也计不通过，要看详细 `severity`。
- Windows 路径用正斜杠；PowerShell 捕获不到 CLI stdout（用 Git Bash/cmd 或 `| Out-String`）。

## 排障速查

| 现象 | 处理 |
| --- | --- |
| `CLI_NOT_FOUND` | 安装专业版客户端 v4.1.70+ 或设置 `LCEDA_CLI_PATH` |
| `doctor.connected=false` | 打开桌面客户端；或直接 `open_lceda_project` 自建无头会话 |
| `NO_SCHEMATIC_PAGE` | 工程无图页或本地工程未以 `HALF_OFFLINE` 打开；服务已强制 `half_offline` 并等待就绪 |
| `NOT_LOGGED_IN`（云端工具） | 桌面客户端登录后重试；或网页导出 `.epro2` 用 `convert_epro2_file` 离线转换 |
| 目录检索无结果 | 换关键词（型号片段/功能词/网络名）；或 `search_library_device` + `datasheet_links` 新器件 |
| `validate_source` 报 `SCHEMA_REQUIRED` | 按 `problems[].field/hint` 修复；新文件严格要求；旧文件可用 lenient 复核 |
| `PERSIST_TIMEOUT` | 提高 timeoutMs 重试 `waitForPersistReady`；检查是否在打开文档/切页冲突 |
| 写入后网表/DRC 仍是旧结果 | 另起独立 invoke（必要时重开会话）再读；先 `waitForAllDocsConsistent` |
| 会话堆积 | `session list` 确认 `origin:cli` 后 `close_lceda_session` |

> 版本基线：`JLCEDA Pro 4.1.148.7025a4ca`（兼容 4.1.140）。API/格式变化以 `lceda_status` 与 `lceda_doc` 实查为准。
