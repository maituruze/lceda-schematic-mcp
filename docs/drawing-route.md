# 原理图绘制路线（下一话题：MCP 绘制 ESP32-S3 采集温湿度）

本文件是下一次「调用 MCP 绘制原理图」测试的行动手册。目标：**先查项目库目录（电路/芯片）→ 有则拷贝微调；没有再用嘉立创器件库检索 + 数据手册典型应用补齐**，最终原理图**整齐、正确**，排版接近或优于已有工程。

## 0. 现有可复用资产（已入库 library/projects，完整 .eprj3 含原理图 + PCB）

| 工程 | 关键可复用内容（目录 id 示例） |
| --- | --- |
| `bridge-monitor` 桥梁路面检测 | ESP32-S3 主板 V2：`ESP32-S3-WROOM-1U-N16R8`、`SHT40-AD1B-R2`（U11，电路 `板载温湿度采集`，网络 `IIC_SCL/IIC_SDA/3.3V/GND`）、`AMS1117-3.3V`（U15 主控芯片供电）、`TPS5450DDA`（12V→5V）、`TYPEC--OTG`、`RS485转TTL`、`ICM-42688`、`ADS1115`、按键/BOOT/RST；振动板含 TP5100 充放、MT3608B 升压、LoRa、RS485。 |
| `voice-agent` 语音智能体 | `ESP32-S3-WROOM-1`（U1）+ `AMS1117-3.3` + `TYPE-C-31-M-12` + USB ESD；分区标签规范（`02 AMS1117-3.3 / 线性稳压与去耦`、`03 ESP32-S3 / 复位与调试`、`08 USB-C / 下载与 UPS 输入`），适合作为“排版范例”。 |
| `pipe-robot` 管道机器人 | 24V 输入/DC-BUCK 24V→12V/5V（TPS5450DDA）、LDO 3.3V/1V、SHT30/40 预留标签、DS18B20、BMP280、ICM-42688、ADS1115、INA240、双电机/云台驱动、WS2812；分区框 + 标题文字风格。 |

查询入口：`search_catalog(query, kind)`（MCP）或测试上位机 `http://127.0.0.1:7860`（`python dashboard/app.py`）。

## 1. 绘制工作流（必须按序，禁止从空页硬画）

1. **探测**：`lceda_status`（CLI/会话/模式）→ `list_library_projects`。
2. **检索目录**：
   - `search_catalog("ESP32-S3")`、`search_catalog("SHT40")`、`search_catalog("温湿度")`、`search_catalog("AMS1117")`、`search_catalog("Type-C")`、`search_catalog("LDO")`。
   - 命中后 `get_chip` / `get_circuit` 查看：器件清单（位号/型号/立创编号/封装）、引脚网络、相邻外围、所在分区、源工程路径。
3. **选基线与拷贝**（有记录则拷贝微调）：
   - 基线建议：`bridge-monitor` 的「桥梁监测主板V2原理图 / 桥梁监测主板V2图纸」（已含 ESP32-S3 + LDO + 12V→5V + Type-C + SHT40 + I2C 上拉）；或 `voice-agent` 的 P1（更简洁的 ESP32-S3 + Type-C + AMS1117）。
   - `clone_page_to_project(source_project, schematic, page, project_id)` 克隆为独立新工程（写入 `projects/<project_id>/`）。
   - 用 `run_project_js(project_path, code)` 做源级微调（删除无关外设、保持 ESP32-S3 / SHT40 / AMS1117 / Type-C / 去耦等核心电路；也可直接调用 `lceda-pro invoke`）。
   - 如需从零放置器件，优先用 Source API（官方 easyeda-eprj3-skill 同款）：`eda.sch_SourcePrimitiveComponent.add({projectId, schematicName, pageName, libraryUuid, name, x, y, designator?})` → `eda.sch_SourcePrimitiveWire.add(...)` → `eda.sch_SourcePrimitiveAttribute.addNetLabel(...)`；写后等 `waitForPersistReady` + `waitForAllDocsConsistent`；新会话再读网表。
4. **目录无记录时的器件检索与手册阅览**：
   - `search_library_device(keyword)` 搜嘉立创系统库（如 `SHT40`、`SHT30`、`ESP32-S3-WROOM-1`），优先选有正规立创编号、封装常见、本地库存有货的型号（`search_inventory`）。
   - `datasheet_links(mpn, supplier_part)` 获取 LCSC / Alldatasheet 链接，用 WebFetch/浏览器阅读原厂手册：核对引脚定义、供电范围、去耦电容、I2C 上拉（典型 4.7k–10k）、地址脚（SHT40 ADDR 接 GND/VDD）、复位/BOOT 引脚。
   - 典型应用对齐后再放置器件与连线；**不确定的引脚不得猜测**，标注待确认或查手册。
5. **布局规范（对齐既有图页风格）**：
   - 图框：A3（多图页时 A3/A4 统一），标题栏字段齐全：原理图名、板子名、图页名、创建/更新日期、绘制、审阅、公司、版本、尺寸、页码、嘉立创 EDA logo。
   - 分区：彩色框线 + 顶部加粗大标题 TEXT（如 `主控芯片`、`主控芯片供电`、`LDO`、`温湿度检测【SHT40】`、`TYPEC--OTG`、`预留引脚&测试焊盘`）；电源放上方/左方，主控居中，接口放边沿，传感器与去耦紧靠芯片。
   - 网格与对齐：器件/导线落在 10/100 mil 网格；导线只走水平/垂直；文字不压器件与导线；相邻器件间距均匀。
   - 网络命名：电源 `3.3V / DC+5V / 12V / 24V / GND`，I2C 用 `IIC1_SCL/IIC1_SDA`（或与目标工程统一），SPI `SPI1_CLK/MISO/MOSI`，UART `USART2_TX/RX`，测试点 `TP*`；跨区用网络标签，电源/地用电源符号；NC 引脚显式标记。
   - 位号：历史工程非标位号保留原样；**新绘制电路统一 `R/C/U/J/TP/SW/LED` 规范**并补齐型号、封装、立创编号。
6. **校验闭环（缺一不可）**：
   - `validate_source`（严格校验新建/改写 `.esch2`）。
   - `inspect_project` 核对器件数量/位号/网络。
   - `export_netlist` 检查：3.3V/GND 无短路、I2C 上拉与引脚、EN/BOOT、去耦、无悬空；记录器件数/网络数。
   - `run_erc`：`fatalError/error` 必须为 0；warning 逐条说明。
   - `export_page_png` 导出 PNG → `zoom_schematic_image`（局部放大 + 网格，借自 SayHand 的“点击/确认前放大再看一次”思路）逐区视觉核对文字、引脚、连线；修改后再复核一次。
7. **交付**：输出工程路径、网表/ERC 摘要、PNG 路径与未解决问题；把可复用结果整理进说明（不自动改库，除非用户确认）。

## 2. 验收标准（ESP32-S3 + 温湿度）

- 器件：ESP32-S3 模组、3.3V LDO/供电（含输入输出电容）、Type-C 或电源输入、SHT40/SHT30 温湿度传感器（含去耦、I2C 上拉）、复位/BOOT、必要测试点/排针。
- 网络：`3.3V`、`GND`、`IIC_SCL/IIC_SDA` 正确连通且上拉；无悬空关键引脚；网表器件/网络数可复核；ERC 0 error。
- 观感：分区清晰、标题规范、无文字重叠、对齐网格、导线段落干净，肉眼观感不低于 `reference/renders/pipe_robot_v1/` 与 `library/renders/voice-agent/P1.png`。

## 3. 已具备的辅助工具

`search_catalog / get_circuit / get_chip / list_library_projects`、`search_library_device`、`datasheet_links`、`clone_page_to_project`、`run_project_js`、`export_page_png`、`zoom_schematic_image`、`validate_source`、`inspect_project`、`export_netlist`、`run_erc`、`search_inventory`，以及测试上位机 `dashboard/app.py`。
