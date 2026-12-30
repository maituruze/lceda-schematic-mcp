# 管道机器人 — 目录索引

- 工程 id：`pipe-robot`
- 完整工程（含原理图 + PCB）：`D:/Company_Code_Development/LCEDA_MCP/library/projects/pipe-robot`（清单 `pipe-robot.eprj3`）
- 来源：云端工程 UUID `05cff8e81a54481bac1e04e342d4ef79`
- 规模：10 图页 / 4 PCB / 6 原理图 / 离线器件 565 / 网络 157
- 说明：管道机器人 V1：STM32F405 主控 + RTL8367N 五口交换 + CH9121T TTL 转以太网 + 24V 输入/多级电源 + 姿态/温湿度/气压/光照采集 + 双电机/云台/照明驱动。正式原理图=管道机器人V1原理图（导线 1227）。

## 图页

| 原理图 | 图页 | 真实器件 | 离线网络 | 分区标签（前 8 个） | 文件 |
| --- | --- | --- | --- | --- | --- |
| CH9121A-R0-1v1 | CH9121A-R0-1v1 | 61 | 27 |  | `sch/CH9121A-R0-1v1/CH9121A-R0-1v1.esch2` |
| Schematic1 | P1 | 0 | 0 |  | `sch/Schematic1/P1.esch2` |
| 管道机器人V1原理图 | 管道机器人V1图纸 | 208 | 132 |  | `sch/管道机器人V1原理图/管道机器人V1图纸.esch2` |
| 管道机器人V1原理图 | 管道机器人V1图纸2 | 15 | 50 |  | `sch/管道机器人V1原理图/管道机器人V1图纸2.esch2` |
| 管道机器人V1原理图 | 管道机器人V1图纸3 | 0 | 0 |  | `sch/管道机器人V1原理图/管道机器人V1图纸3.esch2` |
| 管道机器人V1原理图_1 | 管道机器人V1图纸 | 208 | 132 |  | `sch/管道机器人V1原理图_1/管道机器人V1图纸.esch2` |
| 管道机器人V1原理图_1 | 管道机器人V1图纸2 | 15 | 50 |  | `sch/管道机器人V1原理图_1/管道机器人V1图纸2.esch2` |
| 管道机器人V1原理图_1 | 管道机器人V1图纸3 | 0 | 0 |  | `sch/管道机器人V1原理图_1/管道机器人V1图纸3.esch2` |
| 线缆车V1PCB板原理图 | 线缆车V1图纸 | 9 | 10 |  | `sch/线缆车V1PCB板原理图/线缆车V1图纸.esch2` |
| 舍弃部分留存 | P1 | 49 | 15 |  | `sch/舍弃部分留存/P1.esch2` |

## 电路目录（按分区标签 + 整页）

| circuit_id | 标题 | 类型 | 器件数 | 关键芯片 | 摘要 |
| --- | --- | --- | --- | --- | --- |
| `pipe-robot-page-ch9121a-r0-1v1` | CH9121A-R0-1v1（整页） | page | 61 | U2(AP7361-10ER-13)、U1(MIC29302WU(UMW)) | CH9121A-R0-1v1：61 个器件，2 个芯片/模块，27 个离线网络；标签 POWER, CH9121T, XTAL, PIN, ETH |
| `pipe-robot-ch9121t` | CH9121T | label | 20 | U2(AP7361-10ER-13) | CH9121T：20 个器件；关键芯片 U2(AP7361-10ER-13)；网络 $1N102, $1N108, $1N353, $1N356, $1N359, $1N95, $2N51, $2N52, 12V, 1V, 3.3V, DC+5V |
| `pipe-robot-eth` | ETH | label | 8 | - | ETH：8 个器件；关键芯片 无 U 类芯片；网络 $1N353, $1N603, $1N604, $1N610, $1N613, $1N95, 12V, 3.3V, DC+5V, GND, RXN, RXP |
| `pipe-robot-pin` | PIN | label | 1 | - | PIN：1 个器件；关键芯片 无 U 类芯片；网络 - |
| `pipe-robot-power` | POWER | label | 3 | U1(MIC29302WU(UMW)) | POWER：3 个器件；关键芯片 U1(MIC29302WU(UMW))；网络 $1N350, 3.3V, DC+5V, GND |
| `pipe-robot-xtal` | XTAL | label | 5 | - | XTAL：5 个器件；关键芯片 无 U 类芯片；网络 $1N77, $1N86, 12V, 24V, DC+5V, GND |
| `pipe-robot-15` | 15 | label | 5 | U28(CH9121) | 15：5 个器件；关键芯片 U28(CH9121)；网络 $2N49, $2N69, 3.3V, GND, XI, XO |
| `pipe-robot-page-p1` | P1（整页） | page | 0 | - | P1：0 个器件，0 个芯片/模块，0 个离线网络；标签  |
| `pipe-robot-page-p1-2` | P1（整页） | page | 49 | U27(AMS1117-1.8V)、U28(CH9121)、U16(BMP280)、U17(DS18B20)、U25(W25Q128JVSIQ) | P1：49 个器件，5 个芯片/模块，15 个离线网络；标签 UART to RJ45, UART to RJ45, 低电平进入串口配置模式
高电平或悬空退出, 15, W5500_Module, 功率模式修改 |
| `pipe-robot-uart-to-rj45` | UART to RJ45 | label | 29 | U17(DS18B20)、U16(BMP280)、U27(AMS1117-1.8V) | UART to RJ45：29 个器件；关键芯片 U17(DS18B20)、U16(BMP280)、U27(AMS1117-1.8V)；网络 $1N580, $1N603, $1N604, $1N610, $1N613, $1N770, $1N779, $1N980, $2N2, $2N5, $2N |
| `pipe-robot-w5500-module` | W5500_Module | label | 11 | U25(W25Q128JVSIQ) | W5500_Module：11 个器件；关键芯片 U25(W25Q128JVSIQ)；网络 $1N769, 1V, 3.3V, FLASH_CS, GND, IIC1_SDA, SPI1_CLK, SPI1_MISO, SPI1_MOSI |
| `pipe-robot-c-8b0dcb4f` | 功率模式修改 | label | 8 | - | 功率模式修改：8 个器件；关键芯片 无 U 类芯片；网络 $1N603, $1N604, $1N610, $1N613, $1N966, $1N990, 3.3V, ACT, GND, LINK/RESET, NRST, RXN |
| `pipe-robot-16` | 16位电压电流采集 | label | 9 | U10(INA240A2PWR)、U14(ADS1115IDGSR) | 16位电压电流采集：9 个器件；关键芯片 U10(INA240A2PWR)、U14(ADS1115IDGSR)；网络 $1N405, 24V, 24VIN, 3.3V, A0, A1, A2, GND, IIC1_SCL, IIC1_SDA, IN |
| `pipe-robot-16-2` | 16位电压电流采集 | label | 9 | U10(INA240A2PWR)、U14(ADS1115IDGSR) | 16位电压电流采集：9 个器件；关键芯片 U10(INA240A2PWR)、U14(ADS1115IDGSR)；网络 $1N405, 24V, 24VIN, 3.3V, A0, A1, A2, GND, IIC1_SCL, IIC1_SDA, IN |
| `pipe-robot-1v1a-ldo` | 1V1A-LDO | label | 4 | U2(AP7361-10ER-13) | 1V1A-LDO：4 个器件；关键芯片 U2(AP7361-10ER-13)；网络 1V, 3.3V, GND |
| `pipe-robot-1v1a-ldo-2` | 1V1A-LDO | label | 4 | U2(AP7361-10ER-13) | 1V1A-LDO：4 个器件；关键芯片 U2(AP7361-10ER-13)；网络 1V, 3.3V, GND |
| `pipe-robot-24v-to-12v` | 24V to 12V | label | 6 | U4(TPS5450DDA) | 24V to 12V：6 个器件；关键芯片 U4(TPS5450DDA)；网络 $1N353, $1N356, $1N359, 12V, 24V, GND |
| `pipe-robot-24v-to-12v-2` | 24V to 12V | label | 6 | U4(TPS5450DDA) | 24V to 12V：6 个器件；关键芯片 U4(TPS5450DDA)；网络 $1N353, $1N356, $1N359, 12V, 24V, GND |
| `pipe-robot-24v-to-5v` | 24V to 5V | label | 6 | U5(TPS5450DDA) | 24V to 5V：6 个器件；关键芯片 U5(TPS5450DDA)；网络 $1N102, $1N108, $1N95, 24V, DC+5V, GND |
| `pipe-robot-24v-to-5v-2` | 24V to 5V | label | 6 | U5(TPS5450DDA) | 24V to 5V：6 个器件；关键芯片 U5(TPS5450DDA)；网络 $1N102, $1N108, $1N95, 24V, DC+5V, GND |
| `pipe-robot-5-phy` | 5路交换机【仅PHY，已禁用其余功能】 | label | 40 | U24(PH2.54-01-03PZD)、U14(ADS1115IDGSR) | 5路交换机【仅PHY，已禁用其余功能】：40 个器件；关键芯片 U24(PH2.54-01-03PZD)、U14(ADS1115IDGSR)；网络 $1N405, $1N769, $1N770, $1N966, $1N980, $1N983, $1N990, 24V, 3.3V, A0, A1, A |
| `pipe-robot-5-phy-2` | 5路交换机【仅PHY，已禁用其余功能】 | label | 40 | U24(PH2.54-01-03PZD)、U14(ADS1115IDGSR) | 5路交换机【仅PHY，已禁用其余功能】：40 个器件；关键芯片 U24(PH2.54-01-03PZD)、U14(ADS1115IDGSR)；网络 $1N405, $1N769, $1N770, $1N966, $1N980, $1N983, $1N990, 24V, 3.3V, A0, A1, A |
| `pipe-robot-dc-buck` | DC-BUCK | label | 3 | - | DC-BUCK：3 个器件；关键芯片 无 U 类芯片；网络 24V, GND |
| `pipe-robot-dc-buck-2` | DC-BUCK | label | 3 | - | DC-BUCK：3 个器件；关键芯片 无 U 类芯片；网络 24V, GND |
| `pipe-robot-dc24v6a-input` | DC24V6A-INPUT | label | 1 | - | DC24V6A-INPUT：1 个器件；关键芯片 无 U 类芯片；网络 GND, IN |
| `pipe-robot-dc24v6a-input-2` | DC24V6A-INPUT | label | 1 | - | DC24V6A-INPUT：1 个器件；关键芯片 无 U 类芯片；网络 GND, IN |
| `pipe-robot-flash` | FLASH | label | 40 | U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U23(RTL8367N-VB-CG) | FLASH：40 个器件；关键芯片 U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U23(RTL8367N-VB-CG)；网络 $1N1035, $1N233, $1N234, $1N689, $1N769, $1N770, $1N779, $1N966, $1N980, |
| `pipe-robot-flash-2` | FLASH | label | 40 | U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U23(RTL8367N-VB-CG) | FLASH：40 个器件；关键芯片 U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U23(RTL8367N-VB-CG)；网络 $1N1035, $1N233, $1N234, $1N689, $1N769, $1N770, $1N779, $1N966, $1N980, |
| `pipe-robot-ldo` | LDO | label | 7 | - | LDO：7 个器件；关键芯片 无 U 类芯片；网络 3.3V, DC+5V, GND |
| `pipe-robot-ldo-2` | LDO | label | 7 | - | LDO：7 个器件；关键芯片 无 U 类芯片；网络 3.3V, DC+5V, GND |
| `pipe-robot-uart4` | UART4【预留】 | label | 7 | U5(TPS5450DDA) | UART4【预留】：7 个器件；关键芯片 U5(TPS5450DDA)；网络 $1N102, $1N108, $1N95, 24V, DC+5V, GND, UART4_RX, UART4_TX |
| `pipe-robot-uart4-2` | UART4【预留】 | label | 7 | U5(TPS5450DDA) | UART4【预留】：7 个器件；关键芯片 U5(TPS5450DDA)；网络 $1N102, $1N108, $1N95, 24V, DC+5V, GND, UART4_RX, UART4_TX |
| `pipe-robot-uart5` | UART5【预留】 | label | 10 | U5(TPS5450DDA) | UART5【预留】：10 个器件；关键芯片 U5(TPS5450DDA)；网络 $1N102, $1N108, $1N95, 24V, DC+5V, GND, UART5_RX, UART5_TX |
| `pipe-robot-uart5-2` | UART5【预留】 | label | 10 | U5(TPS5450DDA) | UART5【预留】：10 个器件；关键芯片 U5(TPS5450DDA)；网络 $1N102, $1N108, $1N95, 24V, DC+5V, GND, UART5_RX, UART5_TX |
| `pipe-robot-rgb` | 两路RGB状态灯 | label | 37 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 两路RGB状态灯：37 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234,  |
| `pipe-robot-rgb-2` | 两路RGB状态灯 | label | 2 | U8() | 两路RGB状态灯：2 个器件；关键芯片 U8()；网络 - |
| `pipe-robot-c-02284628` | 两路电机驱动 | label | 38 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 两路电机驱动：38 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234, 24 |
| `pipe-robot-c-23f50cd8` | 两路电机驱动 | label | 37 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT) | 两路电机驱动：37 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT)、U19(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234, |
| `pipe-robot-ttl-to-eth` | 主控数据转换--TTL To ETH | label | 14 | U22(CH9121T) | 主控数据转换--TTL To ETH：14 个器件；关键芯片 U22(CH9121T)；网络 $1N580, $1N603, $1N604, $1N610, $1N613, 3.3V, ACT, CFG, GND, IIC1_SCL, IIC1_SDA, LINK/RESET |
| `pipe-robot-ttl-to-eth-2` | 主控数据转换--TTL To ETH | label | 14 | U22(CH9121T) | 主控数据转换--TTL To ETH：14 个器件；关键芯片 U22(CH9121T)；网络 $1N580, $1N603, $1N604, $1N610, $1N613, 3.3V, ACT, CFG, GND, IIC1_SCL, IIC1_SDA, LINK/RESET |
| `pipe-robot-c-197b207c` | 主控芯片 | label | 40 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 主控芯片：40 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N1207, $1N233, $1N |
| `pipe-robot-c-34ff8517` | 主控芯片 | label | 39 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT) | 主控芯片：39 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT)、U19(2.54-6PWT)；网络 $1N1035, $1N1206, $1N1207, $1N233,  |
| `pipe-robot-c-f76a889e` | 主控芯片供电 | label | 4 | U1(MIC29302WU(UMW)) | 主控芯片供电：4 个器件；关键芯片 U1(MIC29302WU(UMW))；网络 $1N350, 3.3V, DC+5V, GND |
| `pipe-robot-c-be3bae0c` | 主控芯片供电 | label | 4 | U1(MIC29302WU(UMW)) | 主控芯片供电：4 个器件；关键芯片 U1(MIC29302WU(UMW))；网络 $1N350, 3.3V, DC+5V, GND |
| `pipe-robot-c-1adca842` | 云台控制【垂直】 | label | 39 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U1(MIC29302WU(UMW))、U25(W25Q128JVSIQ) | 云台控制【垂直】：39 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U1(MIC29302WU(UMW))、U25(W25Q128JVSIQ)、U11(WS2812)；网络 $1N1035, $1N1206, $1N233, $1N |
| `pipe-robot-c-d87df936` | 云台控制【垂直】 | label | 38 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U1(MIC29302WU(UMW))、U25(W25Q128JVSIQ) | 云台控制【垂直】：38 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U1(MIC29302WU(UMW))、U25(W25Q128JVSIQ)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233,  |
| `pipe-robot-c-a80dec4c` | 云台控制【水平】 | label | 36 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 云台控制【水平】：36 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234,  |
| `pipe-robot-c-cc1d0cca` | 云台控制【水平】 | label | 35 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT) | 云台控制【水平】：35 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT)、U19(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N23 |
| `pipe-robot-pll` | 交换机芯片PLL供电 | label | 1 | - | 交换机芯片PLL供电：1 个器件；关键芯片 无 U 类芯片；网络 3.3V, GND |
| `pipe-robot-pll-2` | 交换机芯片PLL供电 | label | 1 | - | 交换机芯片PLL供电：1 个器件；关键芯片 无 U 类芯片；网络 3.3V, GND |
| `pipe-robot-c-b7c72380` | 光照强度检测 | label | 40 | U4(TPS5450DDA)、U21(STM32F405RGT6) | 光照强度检测：40 个器件；关键芯片 U4(TPS5450DDA)、U21(STM32F405RGT6)；网络 $1N1035, $1N1206, $1N233, $1N234, $1N353, $1N356, $1N359, 12V, 24V, 3.3V, ADC_LIGHT, AVDD |
| `pipe-robot-c-62689453` | 光照强度检测 | label | 40 | U4(TPS5450DDA)、U21(STM32F405RGT6) | 光照强度检测：40 个器件；关键芯片 U4(TPS5450DDA)、U21(STM32F405RGT6)；网络 $1N1035, $1N1206, $1N233, $1N234, $1N353, $1N356, $1N359, 12V, 24V, 3.3V, ADC_LIGHT, AVDD |
| `pipe-robot-c-a9f654b3` | 升降器 | label | 36 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 升降器：36 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234, 24V,  |
| `pipe-robot-c-e27fe68a` | 升降器 | label | 35 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT) | 升降器：35 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT)、U19(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234, 24 |
| `pipe-robot-c-c2aa5e6d` | 姿态检测 | label | 8 | U4(TPS5450DDA)、U9(ICM-42688P-HXY) | 姿态检测：8 个器件；关键芯片 U4(TPS5450DDA)、U9(ICM-42688P-HXY)；网络 $1N353, $1N356, $1N359, 12V, 24V, 3.3V, GND, SPI1_CLK, SPI1_ICM_INT, SPI1_MISO, SPI1_MOSI, SPI_IC |
| `pipe-robot-c-5b12aedc` | 姿态检测 | label | 8 | U4(TPS5450DDA)、U9(ICM-42688P-HXY) | 姿态检测：8 个器件；关键芯片 U4(TPS5450DDA)、U9(ICM-42688P-HXY)；网络 $1N353, $1N356, $1N359, 12V, 24V, 3.3V, GND, SPI1_CLK, SPI1_ICM_INT, SPI1_MISO, SPI1_MOSI, SPI_IC |
| `pipe-robot-c-13d6a836` | 摄像头电源 | label | 7 | - | 摄像头电源：7 个器件；关键芯片 无 U 类芯片；网络 $1N1217, 12V, 24V, 24VIN, GND, IN |
| `pipe-robot-c-ff183bab` | 摄像头电源 | label | 7 | - | 摄像头电源：7 个器件；关键芯片 无 U 类芯片；网络 $1N1217, 12V, 24V, 24VIN, GND, IN |
| `pipe-robot-c-b99d764a` | 气体检测【预留】 | label | 37 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 气体检测【预留】：37 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234,  |
| `pipe-robot-c-cbb89c8d` | 气体检测【预留】 | label | 36 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT) | 气体检测【预留】：36 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT)、U19(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N23 |
| `pipe-robot-c-773a2629` | 气压检测 | label | 40 | U23(RTL8367N-VB-CG)、U14(ADS1115IDGSR)、U16(BMP280) | 气压检测：40 个器件；关键芯片 U23(RTL8367N-VB-CG)、U14(ADS1115IDGSR)、U16(BMP280)；网络 $1N405, $1N689, $1N769, $1N770, $1N779, $1N966, $1N980, $1N983, $1N990, 12V, 1V, |
| `pipe-robot-c-7265f92a` | 气压检测 | label | 40 | U23(RTL8367N-VB-CG)、U14(ADS1115IDGSR)、U16(BMP280) | 气压检测：40 个器件；关键芯片 U23(RTL8367N-VB-CG)、U14(ADS1115IDGSR)、U16(BMP280)；网络 $1N405, $1N689, $1N769, $1N770, $1N779, $1N966, $1N980, $1N983, $1N990, 12V, 1V, |
| `pipe-robot-ch9121` | 测试引脚【CH9121】 | label | 40 | U21(STM32F405RGT6)、U22(CH9121T) | 测试引脚【CH9121】：40 个器件；关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；网络 $1N1035, $1N1206, $1N233, $1N234, $1N580, $1N603, $1N604, $1N610, $1N613, 3.3V, ACT, ADC_L |
| `pipe-robot-ch9121-2` | 测试引脚【CH9121】 | label | 40 | U21(STM32F405RGT6)、U22(CH9121T) | 测试引脚【CH9121】：40 个器件；关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；网络 $1N1035, $1N1206, $1N233, $1N234, $1N580, $1N603, $1N604, $1N610, $1N613, 3.3V, ACT, ADC_L |
| `pipe-robot-c-8a504605` | 测试点【硬件流控】 | label | 40 | U21(STM32F405RGT6)、U22(CH9121T) | 测试点【硬件流控】：40 个器件；关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；网络 $1N1035, $1N1206, $1N233, $1N234, $1N580, $1N603, $1N604, $1N610, $1N613, 3.3V, ACT, ADC_LIGH |
| `pipe-robot-c-c469726d` | 测试点【硬件流控】 | label | 40 | U21(STM32F405RGT6)、U22(CH9121T) | 测试点【硬件流控】：40 个器件；关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；网络 $1N1035, $1N1206, $1N233, $1N234, $1N580, $1N603, $1N604, $1N610, $1N613, 3.3V, ACT, ADC_LIGH |
| `pipe-robot-sht30-40` | 温湿度检测【SHT30/40】 | label | 3 | - | 温湿度检测【SHT30/40】：3 个器件；关键芯片 无 U 类芯片；网络 24V, 3.3V, GND, IIC1_SCL, IIC1_SDA |
| `pipe-robot-sht30-40-2` | 温湿度检测【SHT30/40】 | label | 3 | - | 温湿度检测【SHT30/40】：3 个器件；关键芯片 无 U 类芯片；网络 24V, 3.3V, GND, IIC1_SCL, IIC1_SDA |
| `pipe-robot-c-a88bcd4f` | 激光测距 | label | 7 | U5(TPS5450DDA) | 激光测距：7 个器件；关键芯片 U5(TPS5450DDA)；网络 $1N102, $1N108, $1N95, 24V, DC+5V, GND, USART2_RX, USART2_TX |
| `pipe-robot-c-8bfa14ae` | 激光测距 | label | 7 | U5(TPS5450DDA) | 激光测距：7 个器件；关键芯片 U5(TPS5450DDA)；网络 $1N102, $1N108, $1N95, 24V, DC+5V, GND, USART2_RX, USART2_TX |
| `pipe-robot-pwm` | 照明灯PWM调光 | label | 40 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 照明灯PWM调光：40 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234,  |
| `pipe-robot-pwm-3` | 照明灯PWM调光 | label | 40 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT) | 照明灯PWM调光：40 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT)、U19(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N23 |
| `pipe-robot-pwm-2` | 照明灯PWM调光2 | label | 39 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 照明灯PWM调光2：39 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N1207, $1N233 |
| `pipe-robot-pwm-2-2` | 照明灯PWM调光2 | label | 38 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT) | 照明灯PWM调光2：38 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT)、U19(2.54-6PWT)；网络 $1N1035, $1N1206, $1N1207, $1N |
| `pipe-robot-c-71d4c966` | 电源指示灯 | label | 7 | - | 电源指示灯：7 个器件；关键芯片 无 U 类芯片；网络 $1N77, $1N81, $1N86, 12V, 1V, 3.3V, DC+5V, GND |
| `pipe-robot-c-b3676855` | 电源指示灯 | label | 7 | - | 电源指示灯：7 个器件；关键芯片 无 U 类芯片；网络 $1N77, $1N81, $1N86, 12V, 1V, 3.3V, DC+5V, GND |
| `pipe-robot-page-v1` | 管道机器人V1图纸（整页） | page | 208 | U24(PH2.54-01-03PZD)、U23(RTL8367N-VB-CG)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U22(CH9121T) | 管道机器人V1图纸：208 个器件，19 个芯片/模块，132 个离线网络；标签 升降器, 测试点【硬件流控】, 24V to 5V, DC24V6A-INPUT, Ihold-5A
Itrip-10A, 两路RGB状态灯 |
| `pipe-robot-page-v1-4` | 管道机器人V1图纸（整页） | page | 208 | U21(STM32F405RGT6)、U21(STM32F405RGT6)、U5(TPS5450DDA)、U25(W25Q128JVSIQ)、U1(MIC29302WU(UMW)) | 管道机器人V1图纸：208 个器件，19 个芯片/模块，132 个离线网络；标签 主控芯片供电, LDO, Ihold-5A
Itrip-10A, DC24V6A-INPUT, 电源指示灯, DC-BUCK |
| `pipe-robot-c-29fd8486` | 设备仓温度 | label | 37 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812) | 设备仓温度：37 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U11(WS2812)、U13(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234, 24V |
| `pipe-robot-c-c4876e1f` | 设备仓温度 | label | 36 | U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT) | 设备仓温度：36 个器件；关键芯片 U17(DS18B20)、U18(2.54-6PWT)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U13(2.54-6PWT)、U19(2.54-6PWT)；网络 $1N1035, $1N1206, $1N233, $1N234,  |
| `pipe-robot-c-3ed4b995` | 预留引脚&测试焊盘 | label | 40 | U21(STM32F405RGT6)、U22(CH9121T) | 预留引脚&测试焊盘：40 个器件；关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；网络 $1N1035, $1N1206, $1N233, $1N234, $1N580, $1N603, $1N604, $1N610, $1N613, 3.3V, ACT, ADC_LIGH |
| `pipe-robot-c-dcebcde0` | 预留引脚&测试焊盘 | label | 40 | U21(STM32F405RGT6)、U22(CH9121T) | 预留引脚&测试焊盘：40 个器件；关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；网络 $1N1035, $1N1206, $1N233, $1N234, $1N580, $1N603, $1N604, $1N610, $1N613, 3.3V, ACT, ADC_LIGH |
| `pipe-robot-c-db04dcb7` | 交换机五路端口引出 | label | 15 | - | 交换机五路端口引出：15 个器件；关键芯片 无 U 类芯片；网络 $2N2, $2N49, $2N5, $2N50, $2N51, $2N52, $2N58, $2N69, $2N7, $2N8, GND, P0AN |
| `pipe-robot-c-db04dcb7-2` | 交换机五路端口引出 | label | 15 | - | 交换机五路端口引出：15 个器件；关键芯片 无 U 类芯片；网络 $2N2, $2N49, $2N5, $2N50, $2N51, $2N52, $2N58, $2N69, $2N7, $2N8, GND, P0AN |
| `pipe-robot-page-v1-2` | 管道机器人V1图纸2（整页） | page | 15 | - | 管道机器人V1图纸2：15 个器件，0 个芯片/模块，50 个离线网络；标签 交换机五路端口引出 |
| `pipe-robot-page-v1-2-2` | 管道机器人V1图纸2（整页） | page | 15 | - | 管道机器人V1图纸2：15 个器件，0 个芯片/模块，50 个离线网络；标签 交换机五路端口引出 |
| `pipe-robot-page-v1-3` | 管道机器人V1图纸3（整页） | page | 0 | - | 管道机器人V1图纸3：0 个器件，0 个芯片/模块，0 个离线网络；标签 主控芯片引脚分配表 |
| `pipe-robot-page-v1-3-2` | 管道机器人V1图纸3（整页） | page | 0 | - | 管道机器人V1图纸3：0 个器件，0 个芯片/模块，0 个离线网络；标签 主控芯片引脚分配表 |
| `pipe-robot-page-v1-5` | 线缆车V1图纸（整页） | page | 9 | - | 线缆车V1图纸：9 个器件，0 个芯片/模块，10 个离线网络；标签  |

## 芯片 / 模块目录

| chip_id | 位号 | 型号/名称 | 立创编号 | 封装 | 引脚数 | 所在分区 | 文件页 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pipe-robot-u1-mic29302wu-umw` | U1 | MIC29302WU(UMW) | C2995533 | TO-263-5_L10.1-W8.7-P1.70-LS15.2-BR | 6 | POWER | CH9121A-R0-1v1 / CH9121A-R0-1v1 |
| `pipe-robot-u2-ap7361-10er-13` | U2 | AP7361-10ER-13 | C460389 | SOT-223_L6.5-W3.5-P2.30-LS7.0-BR | 4 | CH9121T | CH9121A-R0-1v1 / CH9121A-R0-1v1 |
| `pipe-robot-u16-bmp280-3` | U16 | BMP280 | C83291 | LGA-8_L2.5-W2.0-P0.65_AMP6127 | 8 | UART to RJ45 | 舍弃部分留存 / P1 |
| `pipe-robot-u17-ds18b20-3` | U17 | DS18B20 | C5451632 | TO-92-3_L4.5-W3.5-P1.27-L | 3 | UART to RJ45 | 舍弃部分留存 / P1 |
| `pipe-robot-u25-w25q128jvsiq-3` | U25 | W25Q128JVSIQ | C97521 | SOIC-8_L5.3-W5.3-P1.27-LS8.0-BL | 8 | W5500_Module | 舍弃部分留存 / P1 |
| `pipe-robot-u27-ams1117-1-8v` | U27 | AMS1117-1.8V | C5120766 | SOT-89 | - | UART to RJ45 | 舍弃部分留存 / P1 |
| `pipe-robot-u28-ch9121` | U28 | CH9121 | C87389 | LQFP-64M(10x10) | - | 15 | 舍弃部分留存 / P1 |
| `pipe-robot-u1-mic29302wu-umw-2` | U1 | MIC29302WU(UMW) | C2995533 | TO-263-5_L10.1-W8.7-P1.70-LS15.2-BR | 6 | 主控芯片供电 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u1-mic29302wu-umw-3` | U1 | MIC29302WU(UMW) | C2995533 | TO-263-5_L10.1-W8.7-P1.70-LS15.2-BR | 6 | 主控芯片供电 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u10-ina240a2pwr` | U10 | INA240A2PWR | C129949 | TSSOP-8_L4.4-W3.0-P0.65-LS6.4-BL | 8 | 16位电压电流采集 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u10-ina240a2pwr-2` | U10 | INA240A2PWR | C129949 | TSSOP-8_L4.4-W3.0-P0.65-LS6.4-BL | 8 | 16位电压电流采集 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u11-ws2812` | U11 | WS2812 | C42417498 | LED-SMD_4P-L5.0-W5.0-TL-A | 4 | 两路RGB状态灯 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u13-2-54-6pwt` | U13 | 2.54-6PWT | C3008583 | COMM-SMD_6P-P2.50_SHOUHAN_2.54-6PWT | 8 | 照明灯PWM调光2 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u13-2-54-6pwt-2` | U13 | 2.54-6PWT | C3008583 | COMM-SMD_6P-P2.50_SHOUHAN_2.54-6PWT | 8 | 照明灯PWM调光2 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u14-ads1115idgsr` | U14 | ADS1115IDGSR | C37593 | MSOP-10_L3.0-W3.0-P0.50-LS5.0-BL | 10 | 5路交换机【仅PHY，已禁用其余功能】 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u14-ads1115idgsr-2` | U14 | ADS1115IDGSR | C37593 | MSOP-10_L3.0-W3.0-P0.50-LS5.0-BL | 10 | 5路交换机【仅PHY，已禁用其余功能】 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u16-bmp280` | U16 | BMP280 | C83291 | LGA-8_L2.5-W2.0-P0.65_AMP6127 | 8 | 气压检测 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u16-bmp280-2` | U16 | BMP280 | C83291 | LGA-8_L2.5-W2.0-P0.65_AMP6127 | 8 | 气压检测 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u17-ds18b20` | U17 | DS18B20 | C5451632 | TO-92-3_L4.5-W3.5-P1.27-L | 3 | 设备仓温度 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u17-ds18b20-2` | U17 | DS18B20 | C5451632 | TO-92-3_L4.5-W3.5-P1.27-L | 3 | 设备仓温度 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u18-2-54-6pwt` | U18 | 2.54-6PWT | C3008583 | COMM-SMD_6P-P2.50_SHOUHAN_2.54-6PWT | 8 | 两路电机驱动 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u18-2-54-6pwt-2` | U18 | 2.54-6PWT | C3008583 | COMM-SMD_6P-P2.50_SHOUHAN_2.54-6PWT | 8 | 两路电机驱动 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u19-2-54-6pwt` | U19 | 2.54-6PWT | C3008583 | COMM-SMD_6P-P2.50_SHOUHAN_2.54-6PWT | 8 | 两路电机驱动 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u19-2-54-6pwt-2` | U19 | 2.54-6PWT | C3008583 | COMM-SMD_6P-P2.50_SHOUHAN_2.54-6PWT | 8 | 两路电机驱动 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u2-ap7361-10er-13-2` | U2 | AP7361-10ER-13 | C460389 | SOT-223_L6.5-W3.5-P2.30-LS7.0-BR | 4 | 1V1A-LDO | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u2-ap7361-10er-13-3` | U2 | AP7361-10ER-13 | C460389 | SOT-223_L6.5-W3.5-P2.30-LS7.0-BR | 4 | 1V1A-LDO | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u21-stm32f405rgt6` | U21 | STM32F405RGT6 | C15742 | LQFP-64_L10.0-W10.0-P0.50-LS12.0-BL | 64 | 主控芯片 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u21-stm32f405rgt6-2` | U21 | STM32F405RGT6 | C15742 | LQFP-64_L10.0-W10.0-P0.50-LS12.0-BL | 64 | FLASH | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u21-stm32f405rgt6-3` | U21 | STM32F405RGT6 | C15742 | LQFP-64_L10.0-W10.0-P0.50-LS12.0-BL | 64 | 主控芯片 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u21-stm32f405rgt6-4` | U21 | STM32F405RGT6 | C15742 | LQFP-64_L10.0-W10.0-P0.50-LS12.0-BL | 64 | FLASH | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u22-ch9121t` | U22 | CH9121T | C45354919 | TSSOP-20_L6.5-W4.4-P0.65-LS6.4-BL | 20 | 测试引脚【CH9121】 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u22-ch9121t-2` | U22 | CH9121T | C45354919 | TSSOP-20_L6.5-W4.4-P0.65-LS6.4-BL | 20 | 测试引脚【CH9121】 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u23-rtl8367n-vb-cg` | U23 | RTL8367N-VB-CG | C2760851 | QFN-88_L10.0-W10.0-P0.40-BL-EP6.75 | 89 | FLASH | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u23-rtl8367n-vb-cg-2` | U23 | RTL8367N-VB-CG | C2760851 | QFN-88_L10.0-W10.0-P0.40-BL-EP6.75 | 89 | FLASH | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u24-ph2-54-01-03pzd` | U24 | PH2.54-01-03PZD | C7501581 | HDR-TH_3P-P2.54-V-M | 3 | 5路交换机【仅PHY，已禁用其余功能】 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u24-ph2-54-01-03pzd-2` | U24 | PH2.54-01-03PZD | C7501581 | HDR-TH_3P-P2.54-V-M | 3 | 5路交换机【仅PHY，已禁用其余功能】 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u25-w25q128jvsiq` | U25 | W25Q128JVSIQ | C97521 | SOIC-8_L5.3-W5.3-P1.27-LS8.0-BL | 8 | FLASH | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u25-w25q128jvsiq-2` | U25 | W25Q128JVSIQ | C97521 | SOIC-8_L5.3-W5.3-P1.27-LS8.0-BL | 8 | FLASH | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u4-tps5450dda` | U4 | TPS5450DDA | C1355315 | SOP-8_L4.9-W3.9-P1.27-LS6.0-TL-EP-1 | 9 | 24V to 12V | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u4-tps5450dda-2` | U4 | TPS5450DDA | C1355315 | SOP-8_L4.9-W3.9-P1.27-LS6.0-TL-EP-1 | 9 | 24V to 12V | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u5-tps5450dda` | U5 | TPS5450DDA | C1355315 | SOP-8_L4.9-W3.9-P1.27-LS6.0-TL-EP-1 | 9 | 24V to 5V | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u5-tps5450dda-2` | U5 | TPS5450DDA | C1355315 | SOP-8_L4.9-W3.9-P1.27-LS6.0-TL-EP-1 | 9 | 24V to 5V | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u8-chip` | U8 | - | - | - | - | 两路RGB状态灯 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |
| `pipe-robot-u9-icm-42688p-hxy` | U9 | ICM-42688P-HXY | C46550687 | LGA-14_L3.0-W2.5-P0.50-TL | 14 | 姿态检测 | 管道机器人V1原理图 / 管道机器人V1图纸 |
| `pipe-robot-u9-icm-42688p-hxy-2` | U9 | ICM-42688P-HXY | C46550687 | LGA-14_L3.0-W2.5-P0.50-TL | 14 | 姿态检测 | 管道机器人V1原理图_1 / 管道机器人V1图纸 |

