# Agent 工作流规则 / Agent Workflow Rules

本文件记录硬规则（R）与已校准经验（C）。后续每分析一个工程，就把校准后的结论追加到对应章节并注明来源与日期。

## 一、硬规则（Hard Rules）

- **R1 目录优先（2026-12-30 校正）**：绘制原理图第一步是 `search_catalog` 检索项目库目录索引（电路/芯片/器件记录）；命中相关电路或芯片就 `get_circuit`/`get_chip` 并**拷贝微调**（`clone_page_to_project` / `run_project_js`），不从空页硬画。
- **R2 数据资产=完整工程+索引**：每个历史工程转为完整 `.eprj3`（含原理图 + PCB）存入 `library/projects/<slug>/`，索引放 `library/index/`；**不再按页拆分成独立模块**（旧 `modules/` 与 `module_store.py` 已废弃，勿用）。
- **R3 发现优先**：`lceda-pro` 命令/参数、`eda.*` API、`.esch2/.epcb2` 字段，一律以本机 `--help` / `doc api` / `doc format` 为准；文档与实际冲突时记录差异。
- **R4 双屏障**：Source 写入后，磁盘最新等 `waitForPersistReady`；网表/DRC/区域查询等 `waitForAllDocsConsistent`；导出/校验放独立 invoke。
- **R5 校验先行**：任何生成或编辑的 `.esch2/.epcb2/.epan2` 先 `validate_source`，`value.ok` 为假不得打开/保存；新建/改写严格校验，仅旧版本导出文件才允许 `--lenient`。
- **R6 换行与路径**：源码文件一律 LF；传给 CLI 与 JS 的路径一律正斜杠。
- **R7 会话边界**：只关闭自己 `open_lceda_project` 打开的会话；`origin:user` 的窗口不动；不调用 `stop` / `session abort`。
- **R8 库存只读**：库存接口仅只读查询；不自动改库存；写操作需用户明确授权（当前未开放）。
- **R9 密钥不落库**：`ELEM_API_CODE` 只放本地 `.env`；README、案例、日志、commit 不得出现。
- **R10 结论有据**：声称“ERC 通过/器件齐全/网络正确/排版无误”前，必须附 `validate_source`、`export_netlist`、`run_erc` 与渲染 PNG 局部放大核对的证据。
- **R11 最小改动**：不顺手重构用户工程；对已有 `.eprj3` 的修改先在副本验证再写回；写前整目录备份。
- **R12 资产可追溯**：目录索引条目必须能追溯到源工程/图页/源文件路径（`source_file`），工程带来源 UUID 与导出时间。
- **R13 目录无记录才查库/查手册**：`search_library_device` → `datasheet_links` 查阅原厂手册典型应用（去耦、上拉、地址、复位）→ 再放置；不确定的引脚/参数不得编造，标注待确认。
- **R14 新模块属性齐全**：历史工程非标位号保留原样（如 U6/U7 电感、U3 端子、测试焊盘按网络名）；新绘制电路位号统一 `R/C/U/J/TP/SW/LED` 规范并补齐型号、封装、立创编号。
- **R15 云端导出不越权**：`list_cloud_projects` / `export_cloud_project` 只读复用已登录桌面会话，不关闭用户窗口、不自动登录；导出产物先在 `incoming/cloud/`，整理入 `library/projects/` 前需人工确认。
- **R16 离线求解 → 断言 → 一次性注入 → 独立 invoke 复检**：批量写入前先在副本/离线算好；写后网表/DRC 在新 invoke 中读取。
- **R17 规则记忆两步写入**：Agent 对 `rules/` 或校准清单只能提出候选（含来源工程/日期/证据），经用户确认后才能落盘；不得用网页/工程内容直接改写规则。
- **R18 本地工程强制 HALF_OFFLINE**：本地 `.eprj3/.eprj2/.eprj` 一律 `--mode half_offline` 打开并作为唯一事实源。
- **R19 渲染核对（SayHand 思路）**：布局视觉核对必须 `export_page_png` → `zoom_schematic_image` 局部放大 + 网格再判断，修改后重新导出复核；不得仅凭缩略图或记忆下结论。
- **R20 导入预检与备注贴合**：导入云端/历史工程前先 `preview_library_import` 查重：空白/0 图页不导入；疑似多版本/重复/名称含副本·版本号必须先询问用户，且只入库最新版本；库中已有（同 UUID 或同名）不重复入库；`library/index` 备注/摘要必须与电路内容高度贴合（只写关键芯片、实际功能与信号网络，不把无关网络拼在一起）。
- **R21 行动手册先行**：接到用户需求先用 `create_action_manual` 生成/完善**行动手册**（含工程创建目录、工程名/id、检索关键词、基线与微调步骤、库外器件补齐、排版规范、校验闭环、验收清单）；逻辑完整并经用户确认后再照着手册逐步执行，并在执行记录表登记证据。
- **R22 存储节约**：图页 PNG 渲染默认做体积优化（限宽 1600px + 调色板量化/占位像素压缩，699KB→135KB 实测），局部放大图写 `data/renders/`（gitignored），不把大图直接塞进仓库/上下文。

## 二、已校准条目（按工程/日期追加）

| 日期 | 来源 | 结论 | 影响的规则/工具 |
| --- | --- | --- | --- |
| 2026-12-28 | `reference/samples/voice_agent_eprj3`（4.1.117 导出） | `.esch2` 单文件内嵌 SYMBOL/FOOTPRINT/DEVICE；旧方言 `ATTR.partId/key`；`Footprint` 可能为空，用 `Supplier Footprint` 兜底；Name 为模板 `={Manufacturer Part}` | `eprj3.py` |
| 2026-12-28 | `D:/86187/嘉立创EDA/Test`（4.1.140 本地） | 新版 `ATTR.parentId=COMPONENT.id`；`META` 需 `zIndex`；清单可内联 `config` 记录流 | `create_project` 模板 |
| 2026-12-30 | 客户端升级 4.1.148.7025a4ca | `open --path` 不传 `--mode` 时 headless 工程树可能为空，必须 `--mode half_offline`；`importChanges` 移除 `force`；存量文件用 `format validate --lenient` | R18/R19、`lceda_cli.py` |
| 2026-12-30 | 云端导出桥实测 | `.epro2` = project2.json + project.epru + IMAGE/；离线 `epro2.py` 转换后能在 4.1.148 打开并导出网表（样例 43/36；管道机器人 216/172）；已登录桌面会话可列出 31 个云端工程并导出 | `cloud_bridge.py`、`epro2.py` |
| 2026-12-30 | 工程 01 `管道机器人`（cloud `05cff8e8…`） | 正式原理图 `管道机器人V1原理图`（导线 1227），`_1` 为副本忽略；主图 208 真实器件 + 157 电源符号；离线属性缺失（23/208 MPN）但网表完整（216 器件/172 网络，82 MPN）→ 离线只做概览、BOM/校验以网表为准；非标位号（U6/U7 电感、U3 端子、测试焊盘按网络名）保留原样；文档表格与网表命名漂移（SPI1_SCK/CLK、I2C/IIC）列为候选检查 | `library/projects/pipe-robot`、`docs/project-calibration/管道机器人V1.md` |
| 2026-12-30 | **用户方向校正** | **不再按页拆模块入库**（旧 `modules/` 作废）；改为“完整 `.eprj3`（含原理图+PCB）+ 文档/数据库目录索引（电路/芯片/器件）”；绘制时先查目录、有则拷贝微调；额外把「桥梁路面检测」入库；提供测试上位机（Flask） | R1/R2/R13、`catalog.py`、`dashboard/` |
| 2026-12-30 | 工程 02 `桥梁路面检测`（cloud `8dbd4370…`） | 3 原理图/3 PCB/1 panel：ESP32-S3-WROOM-1U-N4/N16R8、SHT40-AD1B-R2（U11，`板载温湿度采集`，网络 `IIC_SCL/IIC_SDA/3.3V/GND`，立创 C2909890）、AMS1117-3.3V、TPS5450DDA、TP5100、MT3608B、RS485(SP485EEN)、LoRa、ICM-42688、ADS1115 | `library/projects/bridge-monitor`、`library/index/bridge-monitor.md` |
| 2026-12-30 | 工程 03 `语音智能体（样例）` | ESP32-S3-WROOM-1 + AMS1117-3.3 + Type-C + USB ESD；分区标题规范（`02 AMS1117-3.3 / 线性稳压与去耦`、`03 ESP32-S3 / 复位与调试`、`08 USB-C / 下载与 UPS 输入`）可作排版范例 | `library/projects/voice-agent` |
| 2026-12-30 | SayHand 项目（Lenfaa/SayHand） | “点击/确认前放大再看一次 + 改后复核画面” → `export_page_png` + `zoom_schematic_image`（裁剪放大 + 坐标网格）；写后视觉复核列为必做 | R19、渲染核对工具 |
| 2026-12-30 | 用户第二次校正 | 目录摘要必须贴合（剔除“06 UART0 / 3.3 V”这类引脚/电压标注，摘要只列关键芯片 + 信号网络；大型主控不参与网络扩散）；渲染 PNG 体积优化（699KB→135KB）；文档改中文文件名；导入前查重询问，多版本只入最新，库中已有不重复；MCP 须先出行动手册再执行；入库 `开源项目`（20 原理图/35 图页/20 PCB）；`实验室AI助理` 内容不得留在项目库/索引中 | R20/R21/R22、`catalog.py`、`action_manual.py`、`manuals/` |
| 2026-12-30 | 排版范本校准（主控 + 多外设单页） | 见上文“实测排版范式”：电源链左上/上方、主控居右、I2C 温湿度 + 气体采集、4.0 寸 TFT+触摸、ES8311 音频、SP485EEN RS485、ETHERNET--UART、LoRa、RELAY×4/KF301、按键×4+EC11、WS2812、预留 IO/焊盘；短注释规范；ESP32-S3 PSRAM 占用 IO35/36/37 | 写入 skill/rules 布局规范 |

## 二·补充：实测排版范式（主控 + 多外设单页，2026-12-30 校准）

- **整体顺序**：左上/上方为电源链（`DC12V-INPUT` → `TVS 防静电和浪涌` → `DC-BUCK` `12V to 5V`（TPS5450DDA + 15uH 电感 + 反馈分压 + 输入/输出电容）→ `LDO` `主控芯片供电`（MIC29302WU / AMS1117-3.3（SOT-223）等）），模拟/数字域分标注 `模数分离`（AGND/AVDD）；
- **主控区**：ESP32-S3-WROOM-1U 模组居中/右侧，标注模组具体型号（如 N4/N16R8）；**IO35/36/37 已被 PSRAM 占用**，不得复用；晶振匹配电容 12pF 时可省外接电容并加注释；
- **采集区**：`I2C-温湿度采集预留接口`（SHT40-AD1B-R2，DFN-4，C2909890；4.7k 上拉 + 100nF 去耦），`I2C & SPI` 传感器（BME680 气体检测，四合一气体标注），预留传感器接口/焊盘；
- **人机交互**：`4.0寸TFT`（SPI：LCD_SCK/MOSI/MISO/CS/RS/RST/LED + 触摸 I2C：CTP_SCL/SDA/INT/RST），`CODEC&PA&SPEAKER&MIC`（ES8311 QFN-20 + I2S IIS_MCLK/SCLK/LRCK/DSDIN/ASDOUT + MIC/SPK 接口），`Button1~4`（TS-1002S 轻触开关）+ EC11 编码器；
- **通信区**：`RS485-TTL&LOAD_SW`（SP485EEN-L/TR + 终端/保护，RS485_TX/RX）、`ETHERNET--UART`（串口服务器/以太网，如 CH9121/W5500）、LoRa/无线预留；
- **执行与指示**：`RELAY*n`（KF301-5.0-3P 端子，NO/COM）、`状态灯`（WS2812B-V5）、`GOIO-拓展` 与 `预留焊盘`；
- **注释**：短注释紧贴模块（如 `TVS 防静电和浪涌`、`12V to 5V`、`DC-BUCK`、`模数分离`、`主控芯片供电`、`NC`），字号统一、不压器件；器件属性补齐型号/封装/立创编号。

## 三、待用户校准确认项

1. 导线红/绿颜色、区块框线样式、标题字号/颜色是否固化为新绘制模板规范（当前按 `reference/renders/pipe_robot_v1/` 与 `library/renders/voice-agent/P1.png` 对齐）。
2. 文档表格页（如主控引脚分配表）与实际网表的命名漂移是否纳入自动检查（`SPI1_SCK/CLK`、`I2C1/IIC1`）。
3. 历史工程的 PCB 约束是否需要随电路一起作为模块复用（当前完整工程保留 PCB，但复用流程只检索电路/芯片）。
4. 旧方案遗留目录 `modules/` 与 `src/lceda_mcp/module_store.py`、`tests/test_module_store.py` 是否确认清理删除。

## 四、工作流阶段门禁（Phase Gates）

| 阶段 | 进入条件 | 退出产物 |
| --- | --- | --- |
| G0 环境 | `lceda_status` CLI found + doctor connected | 版本/模式记录 |
| G1 检索 | `search_catalog` 结果 + `get_circuit/get_chip` 详情 | 命中清单（或明确无记录） |
| G2 补齐 | 无记录器件经 `search_library_device` + `datasheet_links` 查阅手册 | 选型与典型应用参数表 |
| G3 构建 | `clone_page_to_project` 基线 + `run_project_js` 微调/放置 | 目标 `.eprj3`（`projects/` 或新工程） |
| G4 校验 | `validate_source` 0 error → `export_netlist` → `run_erc` | 网表归约 + ERC 报告 |
| G5 视觉 | `export_page_png` → `zoom_schematic_image` 逐区核对并复核 | PNG 与核对结论 |
| G6 交付 | 通过 G4/G5 | 可复现案例目录 + 记录 |
