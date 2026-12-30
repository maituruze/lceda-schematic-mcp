# 嘉立创 EDA CLI 能力实测报告 / CLI Capability Report

实测环境：Windows 11，`lceda-pro.exe` 安装目录 `D:/86187/嘉立创EDA/lceda-pro`（已在 PATH）。
- 2026-12-28 初次实测：`JLCEDA Pro 4.1.140.8cc86230`（全局 `ONLINE`，bridge `connected:true / versionMatch:true`）。
- 2026-12-30 客户端自动升级为 **`JLCEDA Pro 4.1.148.7025a4ca`**（API schema 0.3.117）。已在 4.1.148 上复测：`lceda_status`、`export_netlist`（43 器件/36 网络）、`run_erc`（0 违规）、`create_project`+`format validate` 均通过；并发现并修复了下述 HALF_OFFLINE 兼容问题。客户端升级后需按 `lceda-pro --help` 与 `doc` 输出复核。

> **4.1.148 兼容要点（已实测）**
> 1. `open --path <本地工程>` **不带 `--mode`** 时，headless 会话的工程树可能一直为空（`getAllSchematicsInfo()` 返回 `[]`、`getCurrentProjectInfo()` 为 `undefined`）。必须显式 `--mode half_offline`；本仓库 `lceda_cli.py` 已对本地工程默认强制 `HALF_OFFLINE`，并在 `open_project` 内增加工程树就绪探测。
> 2. 4.1.148 的 `PCB_Document.importChanges(uuid?)` 移除了 `force` 参数（4.1.140 及更早需 `importChanges(schUuid, true)`）；跨版本需按 `sys_Environment.getEditorCurrentVersion` 分支。
> 3. `format validate --lenient` 对存量旧导出文件（4.1.117 样例）将 262 条 `SCHEMA_REQUIRED` 降为 warning，`value.ok=true`；新建/改写文件仍应走严格校验。
> 4. 无窗口桥接可参考 `lceda-pro --owner`（社区 skill 记录的隐藏托盘模式）；普通 `open` 冷启动会拉起完整 GUI 进程。

## 1. 已内置的 CLI 形态

`lceda-pro.exe` 同时是 GUI 与 CLI；`lceda-pro --help` 输出版本头与命令清单。当前版本命令：

| 命令 | 作用 | 实测 |
| --- | --- | --- |
| `doctor` | 探测本地 bridge 端点/版本/连接状态 | ✅ 返回 `endpoint/connected/bridgeVersion/versionMatch` |
| `mode query [--session]` / `mode switch` | 查询/切换运行模式（ONLINE / HALF_OFFLINE / OFFLINE） | ✅ `mode query` 返回 `ONLINE`；`ONLINE` 模式不支持切换 |
| `open [--path] [--headless] [--mode]` | 打开 `.eprj/.eprj2/.eprj3/.elib` 并返回 sessionId | ✅ 打开 .eprj3 无头会话，返回 `sessionId`，`mode` 降级为 `HALF_OFFLINE` |
| `session list/close/abort` | 会话管理 | ✅ `origin` 区分 `cli/user`；`close --destroy` 关闭自建窗口 |
| `invoke --session <id> --code/--code-file [--args] [--timeout]` | 在编辑器内执行 JS（async 函数体）调用 `eda.*` API | ✅ 全流程跑通（见下） |
| `functions` | 列出会话已知扩展 | 未深度使用 |
| `extension install/uninstall/set-status` | 扩展管理（需要 session） | 未使用 |
| `doc api / doc format / doc external` | 内置 API 与文件格式文档，支持 `--search / --class-name / --method-name` 渐进查询 | ✅ 查到了 DMT/SCH_Source/LIB_Device/SCH_Drc 等签名 |
| `format validate --file <path>` | 校验 `.esch2/.epcb2/.epan2` 记录流（结构/JSON/必填字段/引用） | ✅ 发现缺失 `META.source/zIndex` 与 CRLF 问题 |
| `--search <keyword>` | 模糊搜索命令 | ✅ |
| `--mcp stdio` / `--mcp http --port 3030` | 以内置 MCP Server 运行 | ✅ stdio 握手成功，暴露通用工具 `lceda-pro.help / discover / call` |
| `activate` / `stop` | 聚焦/停止本地服务 | ⚠️ 危险操作，不自动调用 |

> 官方资料：`<install>/docs/easyeda-cli.md`、`cli-for-ai.md`、`easyeda-format.md`（随客户端同版本发布）。
> 版本门槛（官方 skill 记录）：CLI ≥ 4.1.70；Source 写入 API ≥ 4.1.83；`SCH_SourcePin.getGeometry` ≥ 4.1.91；
> `waitForPersistReady` ≥ 4.1.106；`waitForAllDocsConsistent` ≥ 4.1.118。本机 4.1.140 全部满足。

## 2. 实测跑通的核心链路

### 2.1 打开 .eprj3 工程（无头）
- `open --path <工程>/project.eprj3` 返回 `{sessionId, renderId, path, headless:true, mode:"HALF_OFFLINE"}`，耗时约 3–16s。
- **异步就绪**：刚 open 完立刻 invoke 读工程树可能得到空数组或瞬时 `NEED_SESSION`。需轮询
  `dmt_Project.waitForReady()` 直到 `dmt_Schematic.getAllSchematicsInfo()` 非空（本仓库 JS 片段已内置 40×500ms 轮询与重试）。
- `.eprj3` 是文件夹工程，磁盘修改与编辑器双向同步（官方文档）。

### 2.2 文件格式解析（离线）
- `.eprj3` 文件夹结构：`<Name>.eprj3` 或 `project.eprj3` 清单 + `sch/<原理图>/<图页>.esch2` + `<原理图>.ecfg` + `pcb/*.epcb2`。
- `.esch2` 是**多文档记录流**：每个文档以 `DOCHEAD` 开头（样本里同一文件内嵌 22 个 SYMBOL、21 个 FOOTPRINT、21 个 DEVICE 以及 1 个 SCH_PAGE），每行 `{"type","id","ticket"}||{原子数据}|`。
- 观察到两代记录方言：
  - 旧导出（editVersion 4.1.117，样本 `voice_agent_eprj3`）：`COMPONENT.partId`，`ATTR.partId/key/value`；
  - 本地新版（4.1.140，`Test.eprj3`）：`COMPONENT.id`，`ATTR.parentId=COMPONENT.id`，`ATTR.key="Symbol"/"Designator"/...`，`META` 含 `zIndex`。
  本仓库 `eprj3.py` 两代都兼容；写入新内容请按 4.1.140 模板并用 `format validate` 校验。
- 最小可打开工程已实测：清单（profile 风格）+ `.ecfg` + 仅含 `DOCHEAD/META/CANVAS` 的 `.esch2`，`format validate` 通过（0 error），`open --path` 后编辑器能读到 `Schematic1 / P1`。

### 2.3 网表导出
- CLI **没有**独立的 `export netlist` 命令；正确路径是 `invoke` 调 `eda.sch_Netlist.getNetlist(type)`（或 `sch_ManufactureData.getNetlistFile`）。
- 调用前需：`dmt_EditorControl.openDocument(page.uuid)` → `waitForDocumentReady(tabId)` → `sch_Document.waitForAllDocsConsistent({timeoutMs})`（画布屏障）。
- `getNetlist('JLCEDA')` 返回 JSON 字符串，顶层键：`version, projectId, components, designRule, differentialPair, netClass, equalLengthNetGroup, differentialPairGroups`。
  - `components` 是 **对象**（不是数组），形如 `{"gge1": {"props": {"Designator":"U1","Manufacturer Part":"ESP32-S3-WROOM-1","Supplier Part":"C9900163599","FootprintName":"...","DeviceName":"..."}, "pinInfoMap": {"1": {"name":"GND","number":"1","net":"GND", ...}}}}`。
  - 样本工程：43 个器件，原始网表约 135 KB；`eprj3_report.py` 离线解析为 59 个器件（含测试点等非 BOM 器件）。
  - 其他格式（`Protel2` / `PADS` / `Allegro` / `EasyEDA` / `DISA` / `DSNET`）返回文本；`getNetlist` 已标记 deprecated，新代码可用 `sch_ManufactureData.getNetlistFile(fileName, netlistType)` 返回 `File`。

### 2.4 原生 ERC / DRC
- `eda.sch_Drc.check(strict, userInterface, includeVerboseError)` 存在且可用，**作用于当前激活原理图**。
- 详细模式 `check(true, false, true)` 返回 `ISCH_DrcError[]`（样本工程 0 条）；布尔模式 `check(true, false, false)` 返回是否通过，且 `strict=true` 时 warning 也计为不通过。
- 正确用法：逐页 `openDocument` → `waitForDocumentReady` → `waitForAllDocsConsistent` → `check`。本仓库 `run_erc` 即按此实现。

### 2.5 云端工程导出桥（.epro2 → .eprj3，2026-12-30 实测）

目标：把「仅云端在线工程」导出为本地 `.eprj3`，为模块库与数据库补充内容（用户明确要求）。

**已验证**
- `eda.sys_FileManager.getProjectFile(fileName, password?, fileType="epro"|"epro2")`：导出**当前打开工程**为 `.epro2` `File`（样例工程 176 KB，需重试直到非 `undefined`；返回值经 `FileReader.readAsDataURL` 转 base64 回传）。
- `eda.sys_FileManager.getProjectFileByProjectUuid(projectUuid, fileName?, password?, fileType?)`：按工程 UUID 导出（4.1.148 实测本地方 案工程 UUID 成功返回 `x2.epro2`）。
- `eda.sys_FileManager.importProjectByProjectFile(file, "JLCEDA Pro", undefined, {operation:"Offline Client Local Path", folderPath:"<目录>", fileFormat:"eprj3"})`：4.1.148 实测把一个 `.epro2` `File` 直接落盘为本地 `.eprj3` 文件夹（`<folderPath>/<name>/<name>.eprj3` + `sch/` + `pcb/`），返回 `{itemType:"Project", uuid, friendlyName, teamUuid}`。
- `.epro2` 结构：zip 归档，含 `project2.json`（uuid/title/editorVersion/cbb_project）、`project.epru`（完整 V3 记录流：FOOTPRINT/SYMBOL/DEVICE/BOARD/SCH/SCH_PAGE/PCB/CONFIG 等 DOCHEAD 文档）、`IMAGE/`。
- **离线转换器**（`src/lceda_mcp/epro2.py`，`tools/cloud_sync.py convert`）：拆包 `project.epru` → 写 `<name>.eprj3`（内联 BOARD+CONFIG 与 profile）+ `sch/<原理图>/<原理图>.ecfg` + `sch/<原理图>/<图页>.esch2`（内嵌全部 SYMBOL/DEVICE/FOOTPRINT 库文档）+ `pcb/<PCB>.epcb2`（内嵌库文档，排除网络标识类 Power/Ground 符号与器件）。实测转换样例工程后能被 4.1.148 客户端打开并导出网表，**43 器件 / 36 网络与原工程完全一致**。
- 完整桥接链路已写成 MCP 工具：`list_cloud_projects`、`export_cloud_project`、`convert_epro2_file` 与 CLI `tools/cloud_sync.py`（status/list/export/convert）。

**真实云端导出已验证（2026-12-30，已登录桌面会话）**
- `python tools/cloud_sync.py list` 列出个人团队 31 个云端工程（`maituruze/Yedou`，session `origin:user`、mode `ONLINE`）。
- `python tools/cloud_sync.py export "管道机器人"` 成功：4.1.148 已登录会话 → `getProjectFileByProjectUuid` 下载 `.epro2`（4.92 MB）→ 离线拆分 `.eprj3`（6 原理图 / 10 图页 / 4 PCB / 1 panel / 172 SYMBOL / 174 DEVICE / 136 FOOTPRINT），耗时约 24 秒。
- 转换后的 `.eprj3` 用 4.1.148 无头会话打开并导出 JLCEDA 网表：**216 器件 / 172 网络**（`data/exports/project_20261230-145536_netlist.json`）。

**前提与限制**
- CLI 自启的 `lceda-pro` 实例**不登录云端**：`sys_Environment.getUserInfo()` 为空、`getAllProjectsUuid()` 长度 0、`dmt_Team.getAllTeamsInfo()` 抛 null。云端列表与按 UUID 下载必须复用**已登录的桌面客户端会话**（`origin:user` 且 `getUserInfo().uuid` 非空）；未登录时 `list_cloud_projects` / `export_cloud_project` 返回 `NOT_LOGGED_IN` 提示，不关闭用户窗口、不自动登录。
- 替代路径：从**网页版**导出 `.epro2` 到本地后，用 `convert_epro2_file` / `tools/cloud_sync.py convert` 完全离线转换，无需登录或启动 EDA。
- 导出/转换生成的 `.eprj3` 若源自旧版工程，严格 `format validate` 会报旧字段缺失，请用 `--lenient` 复核（`value.ok=true`）。
- 转换器按 DOCHEAD 拆分 `project.epru`：BOARD/CONFIG → manifest 内联 `config`；SCH → `*.ecfg`；SCH_PAGE(+全部 SYMBOL/DEVICE/FOOTPRINT) → `*.esch2`；PCB(+库文档，排除 Power/Ground 网络标识器件) → `*.epcb2`；PANEL → `*.epan2`。

### 2.5.1 器件库搜索、图页渲染与视觉核对 API（2026-12-30 实测）

- `eda.lib_Device.search(keyword, libraryUuid?, classification?, symbolType?, itemsOfPage?, page?)`：模糊搜索系统器件库，实测 `SHT30` 命中 `SHT30-DIS-B2.5KS`（C77361，DFN-8，Sensirion），`SHT40` 仅返回 SHT3x 近似（需按立创编号精确查 `searchByProperties` 或改用具体型号）；返回项含 `uuid/libraryUuid/name/supplierId/symbolName/symbolUuid/footprintName/footprintUuid/manufacturer/description`。冷启动约 2 秒内可能抛 `DOCUMENT_NOT_READY`，需重试。
- `eda.sch_ManufactureData.getPngFile(fileName?, {width}|{height}?)`：按当前激活图页导出 PNG；实测对 `voice-agent` 图页导出 1600px 宽 PNG（约 699 KB）。多图页时可能返回 ZIP，需要解包。
- 视觉核对工具：`export_page_png`（调用上述 API 并保存 `library/renders/`）+ `zoom_schematic_image`（Pillow 裁剪放大 + 坐标网格叠加，借用 SayHand 的“放大再确认”思路）。
- `lib_Device.searchByProperties` 用于按 `supplierId`（立创编号）精确检索，后续可封装为参数。

### 2.6 写入与模块复用 API（已查文档，待真实写入验证）
- Source API（原理图，稳定，强制异步落盘）：
  - `eda.sch_SourcePrimitiveComponent.add({projectId, schematicName, pageName, libraryUuid, name, x, y, designator?, rotation?, properties?})`
  - `eda.sch_SourcePrimitiveWire.add({projectId, schematicName, pageName, line, net?})`
  - `eda.sch_SourcePrimitiveAttribute.addNetLabel({projectId, schematicName, pageName, net, x, y, rotation?, mirror?})`
  - `eda.sch_SourcePin.getGeometry` / `setNoConnect`
  - 写后屏障：`eda.sch_SourceDocument.waitForPersistReady({projectId})`（磁盘）、`eda.sch_Document.waitForAllDocsConsistent({timeoutMs})`（画布/网表/DRC）
  - 复用图块：`sch_SourcePrimitiveComponent.addCbbSymbolFromFile` / `addCbbCircuitFromFile`（beta，后续验证）
- 基础库：`eda.lib_Device.search(key,...)`、`batchSearchDevices`、`searchByProperties`、`getByLcscIds`
- 工程/文档管理：`dmt_Project.createProject(friendlyName, projectName?, teamUuid?, folderUuid?, description?, collaborationMode?, fileFormat?)`（beta；`fileFormat` 仅半离线/离线生效，`eprj2|eprj3`）、`dmt_Schematic.createSchematic/createSchematicPage`、`dmt_Board.*`（均 beta）
- 生产资料：`sch_ManufactureData.getNetlistFile/getBomFile/getPngFile/getSvgFile/getAltiumDesignerFile/getExportDocumentFile`
- PCB Source API 标记 alpha，`doc` 中查不到签名，不稳定；PCB 侧仍走画布 `PCB_Primitive*` / `PCB_Drc`。

## 3. 不能做 / 限制与替代路径

| 限制 | 说明 | 替代方案 |
| --- | --- | --- |
| 浏览器版 / 在线版无 CLI | 只有桌面客户端（v4.1.70+）提供 CLI 与 bridge；`ONLINE` 桌面模式也支持 | 用桌面客户端打开云端工程，另存/导出为 `.eprj3` 后再自动化 |
| 不能直接访问云端 / 开源广场工程 | 官方 FAQ 明确 CLI 不支持访问开源广场；CLI 自启实例未登录云端 | 已实现云端桥：已登录桌面会话下 `getProjectFileByProjectUuid → .epro2 → 离线转 .eprj3`；或网页版导出 `.epro2` 用 `convert_epro2_file` 离线转换 |
| 没有独立 export 命令 | 所有导出都要走 `invoke` + `ManufactureData` / `Netlist` API | 已封装 `export_netlist` / `run_erc`；后续补 BOM/PNG/SVG 导出 |
| 没有“复制区域/粘贴模块”的高层命令 | 需用 Source API 逐图元重建，或 `addCbbCircuitFromFile`（beta，需实测） | 模块库方案：存图页片段 + 图元/网络元数据，复用阶段先用 CBB 文件或 Source 重建 |
| `.epro`（旧云端备份 ZIP）不能直接 open | `open --path` 仅接受 `.eprj/.eprj2/.eprj3/.elib`；`.epro` 是旧式 ZIP（SHEET/INSTANCE/SYMBOL/PCB/FOOTPRINT） | `.epro2` 已支持（`epro2.py` / 客户端导入 API）；旧 `.epro` 需另做迁移（阶段二，暂未实现） |
| `.eprj`（V2 SQLite）与 `.eprj2`（V3 SQLite）不能直接文本编辑 | 官方要求不要越过客户端改 SQLite | 通过 `open --path` 让客户端打开后转存 `.eprj3`，或客户端 API 读取 |
| PowerShell 捕获不到 CLI stdout | 官方已知问题（帮助输出为空） | 用 Git Bash / cmd 重定向，或 PowerShell `| Out-String` |
| 沙箱内 CLI 写日志失败 | CLI 需要写 `%USERPROFILE%/OneDrive/文档/LCEDA-Pro/logs` | 在受信任环境运行（本机已验证 unsandbox 可用） |
| 无头会话没有激活文档 | netlist/DRC 前必须 `openDocument` + barrier，否则可能读到旧结果 | 已写入 `js/netlist.js`、`js/drc.js` |
| 写入是字面量、不自动吸附 | 导线端点必须精确落在引脚连接点、只能水平/垂直，交叉不自动连接 | 用 `SCH_SourcePin.getGeometry` 计算引脚坐标；写后校验网表与 ERC |
| 内置 MCP 是通用命令壳 | `lceda-pro --mcp stdio` 只暴露 `help/discover/call` 三个泛化工具，Agent 仍需理解 CLI/API 细节 | 本项目的 `lceda-schematic-mcp` 提供原理图领域级工具与模块库 |

## 4. 对 MCP 设计的影响（已落到代码）

1. 每次 `open` 后轮询就绪，`invoke` 对瞬时错误（`NEED_SESSION` / `SESSION_RELOADING` / `REQUEST_TIMEOUT`）退避重试。
2. 所有导出先打开页面并等两层屏障（`waitForDocumentReady` + `waitForAllDocsConsistent`）。
3. 写入类工具必须“校验先行”：`format validate` → 打开无头会话 → 网表/DRC 复核 → 关闭自建会话。
4. 离线解析器同时兼容两代 `.esch2` 方言，用于秒级读取工程摘要与模块入库；不替代编辑器真实网表/DRC。
5. `.eprj2/.eprj/.epro → .eprj3` 移植属于阶段二任务：优先用客户端打开后另存，再加离线转换器。
