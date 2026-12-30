---
name: lceda-schematic-mcp
description: >-
  通过 lceda-schematic-mcp 服务驱动嘉立创 EDA 专业版完成原理图工作流：检索并复用经审核的标准化模块、
  离线解析 .eprj3 工程、创建工程骨架、用 lceda-pro CLI 导出网表与原生 DRC/ERC、校验 .esch2 源码、
  查询本地元器件库存。触发词：嘉立创EDA、lceda-pro、原理图、eprj3、模块库、ERC、网表、MCP。
  所有命令/API 签名以本机 lceda-pro --help 与 doc 输出为准；本文件只是工作流指南。
---

# LCEDA Schematic MCP · Agent Skill

## 核心原则（按优先级）

1. **正确率优先**：能复用模块库就复用；只对库外新增部分做增量绘制。
2. **发现优先**：CLI 命令/参数/API 签名/格式字段必须来自本机 `--help`、`doc api`、`doc format`；不要凭记忆编造。
3. **校验闭环**：任何生成的 `.esch2/.epcb2` 必须过 `validate_source`；任何“完成”的结论必须附 `export_netlist` 与 `run_erc` 结果。
4. **审核门禁**：模块 `approved` 必须有真实 `reviewer`；不得自己编造审核人；未审核模块不可被 `search_modules` 默认检索到。
5. **会话礼貌**：只关闭自己打开的会话（`close_lceda_session`）；不要关闭 `origin:user` 的用户窗口；不要调用 `stop` / `session abort`。
6. **本地工程强制 HALF_OFFLINE**：打开本地 `.eprj3/.eprj2/.eprj` 一律 `--mode half_offline`（4.1.148 实测不传时工程树可能为空）；以本地工程文件为唯一事实源。
7. **写前备份、写后核验**：任何写入前整目录备份 `.eprj3`（不能只备份索引）；写完 `save()` 并核对磁盘 mtime/size 与未保存状态，复检放在下一次独立 invoke。

## 工具地图

| 场景 | MCP 工具 | 备注 |
| --- | --- | --- |
| 开始前探测环境 | `lceda_status` | 看 CLI 版本、bridge、模式、会话、库存配置 |
| 看本机 API/格式文档 | `lceda_doc` | `query_type=api|format`；先 `search`，再 `class_name`，再 `method_name` |
| 打开/关闭工程会话 | `open_lceda_project` / `close_lceda_session` | 默认 headless；复用已有 session_id 避免多开窗口 |
| 新建空白工程 | `create_project` | 离线 `.eprj3` 骨架 + `format validate` 校验 |
| 离线看工程结构/器件 | `inspect_project` | 不启动编辑器；秒级返回图页、位号、型号、立创编号、网络 |
| 生成/改完源码后校验 | `validate_source` | 检查 `value.ok`，逐条看 `problems[].field/hint` |
| 导出网表 | `export_netlist` | 默认 `JLCEDA`，返回归约后的 `components`/`nets` 并保存原始文件 |
| 原生 ERC/DRC | `run_erc` | 逐页详细模式；`strict=true` 时 warning 也计不通过，需按 `severity` 区分 |
| 找成熟电路 | `search_modules` / `get_module` | 默认只搜 `approved`；`status="all"` 查看草稿 |
| 模块入库/审核 | `add_module_to_lib` / `review_module` | 模块统一存为独立 `.eprj3` 工程（可直接打开审核）；draft → (人工) approve → 才能复用；reject 回到 draft；旧工程先转 `.eprj3` 再入库 |
| 本地库存选型 | `search_inventory` / `inventory_stats` / `inventory_bins` | 只读；优先 `status=good`；不得自动写库 |
| 云端工程导出 | `list_cloud_projects` / `export_cloud_project` | 需已登录的桌面客户端窗口；未登录时返回操作提示，不关用户窗口 |
| 网页导出的 `.epro2` | `convert_epro2_file` | 纯离线拆分为 `.eprj3`（`incoming/cloud/`），无需 EDA |

## 标准工作流：从需求到可验证原理图

1. **探测环境**：`lceda_status`。确认 `cli.found=true`、`doctor.connected=true`；模式与版本记录在回复里。
2. **拆解需求**：按功能边界拆成模块清单（电源 / 主控最小系统 / 通信接口 / 传感器 / 人机交互…），列出每个模块的电气约束与接口网络。若素材仅在云端：`list_cloud_projects` / `export_cloud_project`（或网页版导出 `.epro2` 后 `convert_epro2_file`）先落盘为 `.eprj3`。
3. **检索模块库**：对每个功能块调用 `search_modules(query, category)`；命中后 `get_module` 查看器件、网络、接口与审核状态。
4. **复用命中模块**：
   - 读取模块器件/网络/接口，与目标工程电源网络（如 3V3/GND/5V）对齐；
   - 通过 Source API 或复用图块（`SCH_SourcePrimitiveComponent.addCbbCircuitFromFile`，需先 `lceda_doc` 查签名并实测）放入目标工程；
   - 写入后等待 `waitForPersistReady`（落盘）与 `waitForAllDocsConsistent`（画布/网表）。
5. **增量绘制库外部分**：
   - `inspect_project` 参考历史工程；`search_inventory` 优先选现有库存器件；
   - 器件符号/封装用 `lceda_doc` 查 `LIB_Device` / `LIB_Symbol.getGeometry`；
   - 用 `SCH_SourcePrimitiveComponent.add` 放器件，`SCH_SourcePrimitiveWire.add` 连线（端点必须精确落在引脚点、只走水平/垂直），`SCH_SourcePrimitiveAttribute.addNetLabel` 加网络标签；
   - 用 `SCH_SourcePin.getGeometry` 计算引脚坐标，避免相邻引脚碰撞。
6. **修改源码时**：`.esch2` 每行 `{"type","id","ticket"}||{原子数据}|`，必须 LF 换行；写完先 `validate_source`，ERROR 清零再打开/保存。
7. **全量校验**：
   - `export_netlist` 核对器件是否齐全、电源/地是否短接、总线（I2C/SPI/UART）连接是否符合预期；
   - `run_erc` 查看每页违规；`fatalError/error` 必须修复，`warn` 需说明理由；
   - 复用模块做一致性比对（器件/网络与模块原版一致）。
8. **沉淀资产**：新绘制且经人工确认的电路，用 `add_module_to_lib` 入库（draft）；由硬件工程师审核后 `review_module(approve, reviewer=...)`；补充 summary/tags 便于检索。
9. **收尾**：关闭自建会话；输出产物路径、校验结论与未解决问题。

## 红线（不可违反）

- 不直接修改 `.eprj` / `.eprj2` SQLite 文件；不手改 `.eprj3` 清单里的 UUID 引用。
- 不跳过 `validate_source` 就把生成的源码交给 EDA 打开。
- 不把 `run_erc` 的 `strict=true` 布尔结果当作“只有 error 才算失败”；要看详细数组的 `severity`。
- 不在源码/README/日志中写授权码或 `.env` 内容；库存写接口默认禁用，除非用户明确要求。
- 不编造器件参数、数据手册引脚或立创编号；不确定就查库存/EDA 库/手册，或标注“待确认”。
- 不声称“ERC 通过”除非工具返回 `passed=true` 或逐条列出并修复了违规。
- 存量旧版本导出的 `.esch2/.epcb2` 才可用 `validate_source(lenient=True)` 复核；新建/改写的源码必须严格校验通过。
- 不把 `sch_Netlist.getNetlist` 的旧缓存当作可信网表：以 `export_netlist`（save + 画布屏障后 `sch_ManufactureData.getNetlistFile` 同源数据）为准。
- 不直接写 `.eprj2` SQLite，不在编辑器打开工程时绕过 EDA API 手改 `.eprj3` 源文件；画布批量创建优先 `sch_Primitive*`（`lib_Device.search` 必传分页；导线传扁平四元数组；Pin 标 NC 必带原坐标；修改保留 mirror）。
- Windows 下路径一律正斜杠；调用 CLI 不要用 PowerShell 捕获 stdout（用 Git Bash/cmd 或 `| Out-String`）。

## 渐进式文档查询（省上下文）

```text
lceda_doc(query_type="api", search="createBoard")            # 1. 关键词找类/方法
lceda_doc(query_type="api", class_name="DMT_Board")          # 2. 看类的全部方法名
lceda_doc(query_type="api", class_name="DMT_Board", method_name="createBoard")  # 3. 看单方法签名/示例
lceda_doc(query_type="format", class_name="TMSchComponent")  # 格式字段定义
```

- 禁止把裸 `doc api` / `doc format` 全量输出灌进上下文。
- 结果与记忆/文档冲突时，以 `lceda_status` 报告的本机版本输出为准。

## 排障速查

| 现象 | 处理 |
| --- | --- |
| `CLI_NOT_FOUND` | 安装桌面客户端 v4.1.70+ 或设置 `LCEDA_CLI_PATH` |
| `doctor.connected=false` | 打开桌面客户端；或直接 `open_lceda_project` 让 CLI 自建无头会话 |
| `NEED_SESSION` / 刚 open 读不到图页 | CLI 会话仍在初始化：等待后重试（服务内部已轮询/重试） |
| `NO_SCHEMATIC_PAGE` | 工程没有原理图页，或本地工程未以 `HALF_OFFLINE` 打开（4.1.148 实测工程树为空）；服务已强制 `--mode half_offline` 并等待就绪，仍失败时 `inspect_project` 确认 |
| 云端工具返回 `NOT_LOGGED_IN` | 桌面客户端未登录：登录后重试；或网页版导出 `.epro2` 用 `convert_epro2_file` 离线转换 |
| `validate_source` 报 `SCHEMA_REQUIRED` | 按 `problems[].field/hint` 补字段；注意 META 的 `zIndex`/`source` |
| `CRLF_DETECTED` | 源码写回必须 LF（`\n`） |
| `PERSIST_TIMEOUT` | 提高 `timeoutMs`（最大 120000）重试 `waitForPersistReady` |
| 写入后网表/DRC 是旧结果 | 先 `waitForAllDocsConsistent` 再读；不要立即读 |
| 会话堆积 | `session list` 确认 `origin:cli` 的会话后 `close_lceda_session` |
| 库存 API 401/403 | 检查 `.env` 的 `ELEM_API_CODE` 是否已配置且未被删除 |

> 本 Skill 会随实测持续校准；当 `lceda-pro` 升级后，以新版本 `--help` / `doc` 输出为准并回写 `docs/cli-capability-report.md`。
