# 语音智能体（样例） — 目录索引

- 工程 id：`voice-agent`
- 完整工程（含原理图 + PCB）：`D:/Company_Code_Development/LCEDA_MCP/library/projects/voice-agent`（清单 `voice-agent.eprj3`）
- 规模：1 图页 / 1 PCB / 1 原理图 / 离线器件 41 / 网络 34
- 说明：ESP32-S3-WROOM-1 + Type-C + AMS1117-3.3 + USB ESD + LCD/麦克风/扬声器语音交互（样例工程，旧版 4.1.117 导出）。

## 图页

| 原理图 | 图页 | 真实器件 | 离线网络 | 分区标签（前 8 个） | 文件 |
| --- | --- | --- | --- | --- | --- |
| Schematic1 | P1 | 41 | 34 |  | `sch/Schematic1/P1.esch2` |

## 电路目录（按分区标签 + 整页）

| circuit_id | 标题 | 类型 | 器件数 | 关键芯片 | 摘要 |
| --- | --- | --- | --- | --- | --- |
| `voice-agent-02-ams1117-3-3` | 02    AMS1117-3.3   /   线性稳压与去耦 | label | 20 | U1(ESP32-S3-WROOM-1) | 02    AMS1117-3.3   /   线性稳压与去耦：20 个器件；关键芯片 U1(ESP32-S3-WROOM-1)；网络 $1N39, 3V3, 5V_IN, 5V_OUT, BAT_ADC, BOOT, EN_M, GND, LCD_BL, LCD_CS, LCD_DC, LCD_M |
| `voice-agent-03-esp32-s3` | 03    ESP32-S3    /    复位与调试 | label | 17 | U1(ESP32-S3-WROOM-1) | 03    ESP32-S3    /    复位与调试：17 个器件；关键芯片 U1(ESP32-S3-WROOM-1)；网络 $1N39, 3V3, 5V_OUT, BAT_ADC, BOOT, EN_M, GND, LCD_BL, LCD_CS, LCD_DC, LCD_MOSI, LCD_R |
| `voice-agent-04-mic-max9814` | 04    MIC   /   MAX9814 | label | 19 | U1(ESP32-S3-WROOM-1)、U2(AMS1117-3.3) | 04    MIC   /   MAX9814：19 个器件；关键芯片 U1(ESP32-S3-WROOM-1)、U2(AMS1117-3.3)；网络 $1N39, 3V3, 5V_OUT, BAT_ADC, BOOT, EN_M, GND, LCD_BL, LCD_CS, LCD_DC, LCD_ |
| `voice-agent-06-uart0-3-3-v` | 06    UART0    /    3.3 V | label | 17 | U1(ESP32-S3-WROOM-1) | 06    UART0    /    3.3 V：17 个器件；关键芯片 U1(ESP32-S3-WROOM-1)；网络 $1N39, 3V3, 5V_OUT, BAT_ADC, BOOT, EN_M, GND, LCD_BL, LCD_CS, LCD_DC, LCD_MOSI, LCD_RST |
| `voice-agent-08-usb-c-ups` | 08   USB-C    /    下载与 UPS 输入 | label | 20 | U1(ESP32-S3-WROOM-1)、U5(MSUSBLC6-2SC6) | 08   USB-C    /    下载与 UPS 输入：20 个器件；关键芯片 U1(ESP32-S3-WROOM-1)、U5(MSUSBLC6-2SC6)；网络 $1N39, 3V3, 5V_OUT, BAT_ADC, BOOT, EN_M, GND, LCD_BL, LCD_CS, LCD_ |
| `voice-agent-3-5v-out-ups` | 3   5V_OUT  ←   UPS 输出+ | label | 1 | - | 3   5V_OUT  ←   UPS 输出+：1 个器件；关键芯片 无 U 类芯片；网络 3V3 |
| `voice-agent-j-tp` | J_TP 无地脚，外接触摸需另共地。 | label | 17 | U1(ESP32-S3-WROOM-1) | J_TP 无地脚，外接触摸需另共地。：17 个器件；关键芯片 U1(ESP32-S3-WROOM-1)；网络 $1N39, 3V3, 5V_OUT, BAT_ADC, BOOT, EN_M, GND, LCD_BL, LCD_CS, LCD_DC, LCD_MOSI, LCD_RST |
| `voice-agent-page-p1` | P1（整页） | page | 41 | U1(ESP32-S3-WROOM-1)、U2(AMS1117-3.3)、U5(MSUSBLC6-2SC6) | P1：41 个器件，3 个芯片/模块，34 个离线网络；标签 VOICE  /  03     语音智能体   ·   模块化母板, ESP32-S3-WROOM-1      /      P1     ·     SCHEMATIC ONLY, 01    UPS   /   输入与回供, 02 |
| `voice-agent-ups-ldo` | UPS 峰值余量与 LDO 温升待实测。 | label | 1 | - | UPS 峰值余量与 LDO 温升待实测。：1 个器件；关键芯片 无 U 类芯片；网络 GND, VBUS_IN |
| `voice-agent-vbus-in-f1-5v-in` | VBUS_IN   →   F1   →   5V_IN | label | 19 | U1(ESP32-S3-WROOM-1) | VBUS_IN   →   F1   →   5V_IN：19 个器件；关键芯片 U1(ESP32-S3-WROOM-1)；网络 $1N39, 3V3, 5V_IN, 5V_OUT, BAT_ADC, BOOT, EN_M, GND, LCD_BL, LCD_CS, LCD_DC, LCD_MOSI |
| `voice-agent-ups-usb` | 未接 UPS 时，USB 不直接给主控供电。 | label | 1 | - | 未接 UPS 时，USB 不直接给主控供电。：1 个器件；关键芯片 无 U 类芯片；网络 GND |

## 芯片 / 模块目录

| chip_id | 位号 | 型号/名称 | 立创编号 | 封装 | 引脚数 | 所在分区 | 文件页 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `voice-agent-u1-esp32-s3-wroom-1` | U1 | ESP32-S3-WROOM-1 | C9900163599 | WIRELM-SMD_ESP32-S3-WROOM-1 | 41 | 08   USB-C    /    下载与 UPS 输入 | Schematic1 / P1 |
| `voice-agent-u2-ams1117-3-3` | U2 | AMS1117-3.3 | C2891839 | SOT-223-3_L6.5-W3.4-P2.30-LS7.0-BR | 4 | 04    MIC   /   MAX9814 | Schematic1 / P1 |
| `voice-agent-u5-msusblc6-2sc6` | U5 | MSUSBLC6-2SC6 | C2830148 | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL | 6 | 08   USB-C    /    下载与 UPS 输入 | Schematic1 / P1 |

