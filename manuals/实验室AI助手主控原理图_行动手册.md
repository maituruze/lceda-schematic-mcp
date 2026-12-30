# 行动手册：实验室AI助手主控原理图绘制

- 生成日期：2026-12-30
- 需求原文：为实验室设计一块 ESP32-S3 主控的实验室 AI 助手主控板原理图（单页，工程名：实验室AI助手主控板）：DC12V 输入，12V→5V DC-BUCK（TPS5450DDA 方案）与 3.3V LDO 为主控和外设供电，注意模数分离；主控 ESP32-S3-WROOM-1U；I2C 温湿度采集（SHT40，含预留接口与上拉去耦）；BME680 气体检测；4.0 寸 TFT 显示与触摸；ES8311 音频编解码 + 功放 + 麦克风/喇叭；RS485（SP485EEN）、ETHERNET--UART、LoRa；4 路继电器输出（KF301 端子）、4 个按键 + EC11 编码器、WS2812 状态灯；预留 IO、测试焊盘与烧录调试接口。要求电源、主控、采集、人机交互、通信、执行分区清晰，注释规范，单页原理图整齐准确，并通过网表与 ERC 校验。
- 工程目录：`D:/Company_Code_Development/LCEDA_MCP/projects/lab-ai-assistant`
- 工程名 / 工程 id：`实验室AI助手主控板` / `lab-ai-assistant`
- 目标产物：`D:/Company_Code_Development/LCEDA_MCP/projects/lab-ai-assistant/lab-ai-assistant.eprj3`（独立 `.eprj3` 工程，原理图 + PCB）
- 补充说明：先完善行动手册再执行；新绘制先检索目录（ESP32-S3/SHT40/TPS5450DDA/ES8311/SP485EEN 等）并拷贝微调；排版与校验按手册执行。

## 1. 目录检索计划（先查项目库，再决定拷贝或新画）

- `search_catalog("ESP32-S3")`
- `search_catalog("DC12V")`
- `search_catalog("DC-BUCK")`
- `search_catalog("TPS5450DDA")`
- `search_catalog("LDO")`
- `search_catalog("ESP32-S3-WROOM-1U")`
- `search_catalog("SHT40")`
- `search_catalog("BME680")`
- `search_catalog("TFT")`
- `search_catalog("ES8311")`
- `search_catalog("RS485")`
- `search_catalog("SP485EEN")`

- 命中电路：`get_circuit(circuit_id)` → 记录可复用器件/网络/源图页；
- 命中芯片：`get_chip(chip_id_or_mpn)` → 记录型号、立创编号、封装、引脚网络、相邻外围、所在分区；
- 在下方“执行记录”表中登记命中条目与复用决策。

## 2. 基线与拷贝微调

- 选择最接近的源图页作为基线：`clone_page_to_project(source_project, schematic, page, project_id="lab-ai-assistant")`（输出到 `D:/Company_Code_Development/LCEDA_MCP/projects/lab-ai-assistant`）；
- 用 `run_project_js` 做源级微调；写入前备份整目录；写入后 `waitForPersistReady` / `waitForAllDocsConsistent`；
- 禁止修改 `library/projects/` 下的源工程；只操作克隆副本/新工程。

## 3. 目录无记录器件的补齐

- `search_library_device(关键词)`：在嘉立创系统器件库搜索，优先选正规立创编号、常用封装、本地有库存（`search_inventory`）的型号；
- `datasheet_links(mpn, supplier_part)`：获取 LCSC/Alldatasheet 链接并阅览数据手册：引脚定义、供电去耦、I2C 上拉、地址脚、复位/BOOT 等典型应用；
- 不确定的引脚/参数不得猜测，标注待确认。

## 4. 排版规范（对齐既有工程观感）

- 图框：A3；标题栏字段齐全（原理图名、板子名、图页名、创建/更新日期、绘制、审阅、公司、版本、尺寸、页码、嘉立创 EDA logo）；
- 分区：框线 + 顶部加粗大标题 TEXT；电源在左上/上方，主控居中或右侧，通信/接口靠边，传感器与去耦紧靠芯片；
- 网格：器件/导线 100mil 对齐；导线只走横竖；文字不压器件/导线；相邻器件间距均匀；
- 命名：电源 `12V/5V/3.3V/GND`、I2C `IIC_SCL/IIC_SDA`、SPI `SPI_*`、UART `UART*`/`RS485_TX/RX`；测试点 `TP*`；NC 显式标记；
- 位号：新绘制统一 `R/C/U/J/TP/SW/LED` 规范并补齐型号/封装/立创编号。

## 5. 校验闭环（缺一不可）

1. `validate_source`（严格校验新建/改写 `.esch2`）；
2. `inspect_project`（核对图页/器件/网络统计）；
3. `export_netlist`（核对电源/地/I2C/SPI/UART/EN/BOOT/去耦/悬空）；
4. `run_erc`（fatalError/error 必须为 0，warning 逐条说明）；
5. `export_page_png` → `zoom_schematic_image` 逐区放大核对文字/引脚/连线（修改后复核）。

## 6. 验收清单

- [ ] 器件齐套（主控、电源、传感器、接口、人机交互、测试点/预留）；
- [ ] 关键网络连通且无短路，上拉/去耦/地址脚/复位正确；
- [ ] `validate_source` 通过，`export_netlist` 器件/网络数与预期一致；
- [ ] `run_erc` 0 error；
- [ ] 导出 PNG 逐区放大核对通过，分区/标题/文字/连线整齐无重叠；
- [ ] 输出工程路径、网表摘要、ERC 结果、PNG 路径与遗留项。

## 7. 执行记录

| 步骤 | 工具/命令 | 结果/证据 | 备注 |
| --- | --- | --- | --- |
| 1 环境探测 | `lceda_status` | | |
| 2 目录检索 | `search_catalog` | | |
| 3 基线与微调 | `clone_page_to_project` / `run_project_js` | | |
| 4 库外器件 | `search_library_device` / `datasheet_links` | | |
| 5 校验 | `validate_source` / `export_netlist` / `run_erc` | | |
| 6 视觉核对 | `export_page_png` / `zoom_schematic_image` | | |
| 7 交付 | | | |
