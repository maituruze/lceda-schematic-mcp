"""行动手册（Action Manual）生成：根据用户需求先出可执行的绘制计划，再照着手册实施。

用户要求（2026-12-30）：MCP 应根据用户提出的问题完善并产出行动手册（含工程创建目录、工程名、
检索关键词、复用/补齐路线、排版规范、校验闭环与验收标准），经逻辑完整后照着完成。
"""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from .config import Settings, get_settings
from .eprj3 import safe_file_stem

_POWER_WORDS = {"3.3v", "5v", "12v", "24v", "gnd", "uart", "i2c", "spi", "usb", "pcb", "mcu"}


def extract_keywords(request: str, limit: int = 12) -> list[str]:
    """从需求文本中提取检索关键词（型号片段、功能词）。"""
    text = request or ""
    tokens: list[str] = []
    # 型号类：字母数字混合、带连字符/下划线
    for token in re.findall(r"[A-Za-z][A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*(?:\+\w+)?", text):
        if len(token) >= 3 and token.lower() not in _POWER_WORDS:
            tokens.append(token)
    for token in re.findall(r"[\u4e00-\u9fff]{2,8}", text):
        tokens.append(token)
    seen: set[str] = set()
    result: list[str] = []
    for token in tokens:
        key = token.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(token)
        if len(result) >= limit:
            break
    return result


def build_manual_markdown(
    title: str,
    request: str,
    project_id: str,
    project_name: str = "",
    directory: str = "",
    notes: str = "",
) -> str:
    settings = get_settings()
    project_dir = Path(directory) if directory else (settings.projects_dir / project_id)
    display_name = project_name or title
    keywords = extract_keywords(request)
    search_lines = "\n".join(f"- `search_catalog(\"{kw}\")`" for kw in keywords) or "- `search_catalog(\"\")` 先看目录总览"
    created = datetime.now().strftime("%Y-%m-%d")
    return f"""# 行动手册：{title}

- 生成日期：{created}
- 需求原文：{request}
- 工程目录：`{project_dir.as_posix()}`
- 工程名 / 工程 id：`{display_name}` / `{project_id}`
- 目标产物：`{project_dir.as_posix()}/{project_id}.eprj3`（独立 `.eprj3` 工程，原理图 + PCB）
{("- 补充说明：" + notes) if notes else ""}

## 1. 目录检索计划（先查项目库，再决定拷贝或新画）

{search_lines}

- 命中电路：`get_circuit(circuit_id)` → 记录可复用器件/网络/源图页；
- 命中芯片：`get_chip(chip_id_or_mpn)` → 记录型号、立创编号、封装、引脚网络、相邻外围、所在分区；
- 在下方“执行记录”表中登记命中条目与复用决策。

## 2. 基线与拷贝微调

- 选择最接近的源图页作为基线：`clone_page_to_project(source_project, schematic, page, project_id="{project_id}")`（输出到 `{project_dir.as_posix()}`）；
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
"""


def write_action_manual(
    title: str,
    request: str,
    project_id: str,
    project_name: str = "",
    directory: str = "",
    notes: str = "",
) -> dict:
    settings: Settings = get_settings()
    project_dir = Path(directory) if directory else (settings.projects_dir / safe_file_stem(project_id, "project"))
    project_dir.mkdir(parents=True, exist_ok=True)
    manual_path = project_dir / "行动手册.md"
    markdown = build_manual_markdown(title, request, project_id, project_name=project_name, directory=project_dir.as_posix(), notes=notes)
    manual_path.write_text(markdown, encoding="utf-8", newline="\n")
    return {
        "manual_path": manual_path.as_posix(),
        "project_id": project_id,
        "project_name": project_name or title,
        "project_dir": project_dir.as_posix(),
        "keywords": extract_keywords(request),
    }
