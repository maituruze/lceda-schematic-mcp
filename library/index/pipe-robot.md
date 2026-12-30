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
| `pipe-robot-page-ch9121a-r0-1v1` | CH9121A-R0-1v1（整页） | page | 61 | U2(AP7361-10ER-13)、U1(MIC29302WU(UMW)) | CH9121A-R0-1v1：整页 61 个器件，27 个离线网络；关键芯片 U2(AP7361-10ER-13)、U1(MIC29302WU(UMW)) |
| `pipe-robot-ch9121t` | CH9121T | label | 20 | U2(AP7361-10ER-13) | CH9121T：关键芯片 U2(AP7361-10ER-13)；共 20 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-eth` | ETH | label | 8 | - | ETH：主要由 C4(ERA35V220M8X12)、J1(HR911105A)、R1(Res_0603)、R4(10K) 等外围器件组成；共 8 个器件；信号网络：RXN、RXP、TXN、TXP |
| `pipe-robot-power` | POWER | label | 3 | U1(MIC29302WU(UMW)) | POWER：关键芯片 U1(MIC29302WU(UMW))；共 3 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-xtal` | XTAL | label | 5 | - | XTAL：主要由 Y1(25M)、R5(Res_0603)、C19(ERA35V220M8X12)、R6(Res_0603) 等外围器件组成；共 5 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-15` | 15 | label | 5 | U28(CH9121) | 15：关键芯片 U28(CH9121)；共 5 个器件；信号网络：XI、XO |
| `pipe-robot-page-p1` | P1（整页） | page | 0 | - | P1：整页 0 个器件，0 个离线网络 |
| `pipe-robot-page-p1-2` | P1（整页） | page | 49 | U27(AMS1117-1.8V)、U28(CH9121)、U16(BMP280)、U17(DS18B20)、U25(W25Q128JVSIQ) | P1：整页 49 个器件，15 个离线网络；关键芯片 U27(AMS1117-1.8V)、U28(CH9121)、U16(BMP280)、U17(DS18B20)、U25(W25Q128JVSIQ) |
| `pipe-robot-uart-to-rj45` | UART to RJ45 | label | 29 | U17(DS18B20)、U16(BMP280)、U27(AMS1117-1.8V) | UART to RJ45：关键芯片 U17(DS18B20)、U16(BMP280)、U27(AMS1117-1.8V)；共 29 个器件；信号网络：ACT、IIC1_SCL、IIC1_SDA、LINK/RESET、OSC32_IN、P0LED0、P1LED0、P2LED0 |
| `pipe-robot-w5500-module` | W5500_Module | label | 11 | U25(W25Q128JVSIQ) | W5500_Module：关键芯片 U25(W25Q128JVSIQ)；共 11 个器件；信号网络：FLASH_CS、IIC1_SDA、SPI1_CLK、SPI1_MISO、SPI1_MOSI |
| `pipe-robot-c-8b0dcb4f` | 功率模式修改 | label | 8 | - | 功率模式修改：主要由 J1(HR911105A)、R38(0Ω)、C79(20pF)、R40(0Ω) 等外围器件组成；共 8 个器件；信号网络：ACT、LINK/RESET、NRST、RXN、RXP、TXN、TXP |
| `pipe-robot-16` | 16位电压电流采集 | label | 9 | U10(INA240A2PWR)、U14(ADS1115IDGSR) | 16位电压电流采集：关键芯片 U10(INA240A2PWR)、U14(ADS1115IDGSR)；共 9 个器件；信号网络：A0、A1、A2、IIC1_SCL、IIC1_SDA |
| `pipe-robot-16-2` | 16位电压电流采集 | label | 9 | U10(INA240A2PWR)、U14(ADS1115IDGSR) | 16位电压电流采集：关键芯片 U10(INA240A2PWR)、U14(ADS1115IDGSR)；共 9 个器件；信号网络：A0、A1、A2、IIC1_SCL、IIC1_SDA |
| `pipe-robot-1v1a-ldo` | 1V1A-LDO | label | 4 | U2(AP7361-10ER-13) | 1V1A-LDO：关键芯片 U2(AP7361-10ER-13)；共 4 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-1v1a-ldo-2` | 1V1A-LDO | label | 4 | U2(AP7361-10ER-13) | 1V1A-LDO：关键芯片 U2(AP7361-10ER-13)；共 4 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-24v-to-12v` | 24V to 12V | label | 6 | U4(TPS5450DDA) | 24V to 12V：关键芯片 U4(TPS5450DDA)；共 6 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-24v-to-12v-2` | 24V to 12V | label | 6 | U4(TPS5450DDA) | 24V to 12V：关键芯片 U4(TPS5450DDA)；共 6 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-24v-to-5v` | 24V to 5V | label | 6 | U5(TPS5450DDA) | 24V to 5V：关键芯片 U5(TPS5450DDA)；共 6 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-24v-to-5v-2` | 24V to 5V | label | 6 | U5(TPS5450DDA) | 24V to 5V：关键芯片 U5(TPS5450DDA)；共 6 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-5-phy` | 5路交换机【仅PHY，已禁用其余功能】 | label | 35 | U14(ADS1115IDGSR)、U24(PH2.54-01-03PZD) | 5路交换机【仅PHY，已禁用其余功能】：关键芯片 U14(ADS1115IDGSR)、U24(PH2.54-01-03PZD)；共 35 个器件；信号网络：A0、A1、A2、IIC1_SCL、IIC1_SDA、P0LED0、P0LED1、P1LED0 |
| `pipe-robot-5-phy-2` | 5路交换机【仅PHY，已禁用其余功能】 | label | 35 | U14(ADS1115IDGSR)、U24(PH2.54-01-03PZD) | 5路交换机【仅PHY，已禁用其余功能】：关键芯片 U14(ADS1115IDGSR)、U24(PH2.54-01-03PZD)；共 35 个器件；信号网络：A0、A1、A2、IIC1_SCL、IIC1_SDA、P0LED0、P0LED1、P1LED0 |
| `pipe-robot-dc-buck` | DC-BUCK | label | 3 | - | DC-BUCK：主要由 C21(0.01uF)、C19(ERA35V220M8X12)、C20(ERG50V4R7M5X11) 等外围器件组成；共 3 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-dc-buck-2` | DC-BUCK | label | 3 | - | DC-BUCK：主要由 C21(0.01uF)、C19(ERA35V220M8X12)、C20(ERG50V4R7M5X11) 等外围器件组成；共 3 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-flash` | FLASH | label | 20 | U23(RTL8367N-VB-CG)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ) | FLASH：关键芯片 U23(RTL8367N-VB-CG)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)；共 20 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-flash-2` | FLASH | label | 20 | U23(RTL8367N-VB-CG)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ) | FLASH：关键芯片 U23(RTL8367N-VB-CG)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)；共 20 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-ldo` | LDO | label | 7 | - | LDO：主要由 C4(ERA35V220M8X12)、C3(ERG50V100M8X12)、C10(ERA35V220M8X12)、C11(10uF) 等外围器件组成；共 7 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-ldo-2` | LDO | label | 7 | - | LDO：主要由 C4(ERA35V220M8X12)、C3(ERG50V100M8X12)、C10(ERA35V220M8X12)、C11(10uF) 等外围器件组成；共 7 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-uart4` | UART4【预留】 | label | 7 | U5(TPS5450DDA) | UART4【预留】：关键芯片 U5(TPS5450DDA)；共 7 个器件；信号网络：UART4_RX、UART4_TX |
| `pipe-robot-uart4-2` | UART4【预留】 | label | 7 | U5(TPS5450DDA) | UART4【预留】：关键芯片 U5(TPS5450DDA)；共 7 个器件；信号网络：UART4_RX、UART4_TX |
| `pipe-robot-uart5` | UART5【预留】 | label | 10 | U5(TPS5450DDA) | UART5【预留】：关键芯片 U5(TPS5450DDA)；共 10 个器件；信号网络：UART5_RX、UART5_TX |
| `pipe-robot-uart5-2` | UART5【预留】 | label | 10 | U5(TPS5450DDA) | UART5【预留】：关键芯片 U5(TPS5450DDA)；共 10 个器件；信号网络：UART5_RX、UART5_TX |
| `pipe-robot-rgb` | 两路RGB状态灯 | label | 3 | U11(WS2812)、U21(STM32F405RGT6) | 两路RGB状态灯：关键芯片 U11(WS2812)、U21(STM32F405RGT6)；共 3 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-rgb-2` | 两路RGB状态灯 | label | 2 | U8() | 两路RGB状态灯：关键芯片 U8()；共 2 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-c-02284628` | 两路电机驱动 | label | 6 | U21(STM32F405RGT6)、U19(2.54-6PWT)、U18(2.54-6PWT) | 两路电机驱动：关键芯片 U21(STM32F405RGT6)、U19(2.54-6PWT)、U18(2.54-6PWT)；共 6 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-23f50cd8` | 两路电机驱动 | label | 6 | U21(STM32F405RGT6)、U19(2.54-6PWT)、U18(2.54-6PWT) | 两路电机驱动：关键芯片 U21(STM32F405RGT6)、U19(2.54-6PWT)、U18(2.54-6PWT)；共 6 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-ttl-to-eth` | 主控数据转换--TTL To ETH | label | 7 | U22(CH9121T) | 主控数据转换--TTL To ETH：关键芯片 U22(CH9121T)；共 7 个器件；信号网络：ACT、CFG、IIC1_SCL、IIC1_SDA、LINK/RESET、RXD1、RXD2、RXN |
| `pipe-robot-ttl-to-eth-2` | 主控数据转换--TTL To ETH | label | 7 | U22(CH9121T) | 主控数据转换--TTL To ETH：关键芯片 U22(CH9121T)；共 7 个器件；信号网络：ACT、CFG、IIC1_SCL、IIC1_SDA、LINK/RESET、RXD1、RXD2、RXN |
| `pipe-robot-c-197b207c` | 主控芯片 | label | 1 | U21(STM32F405RGT6) | 主控芯片：关键芯片 U21(STM32F405RGT6)；共 1 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-34ff8517` | 主控芯片 | label | 1 | U21(STM32F405RGT6) | 主控芯片：关键芯片 U21(STM32F405RGT6)；共 1 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-f76a889e` | 主控芯片供电 | label | 4 | U1(MIC29302WU(UMW)) | 主控芯片供电：关键芯片 U1(MIC29302WU(UMW))；共 4 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-c-be3bae0c` | 主控芯片供电 | label | 4 | U1(MIC29302WU(UMW)) | 主控芯片供电：关键芯片 U1(MIC29302WU(UMW))；共 4 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-c-1adca842` | 云台控制【垂直】 | label | 5 | U1(MIC29302WU(UMW))、U21(STM32F405RGT6) | 云台控制【垂直】：关键芯片 U1(MIC29302WU(UMW))、U21(STM32F405RGT6)；共 5 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-d87df936` | 云台控制【垂直】 | label | 5 | U1(MIC29302WU(UMW))、U21(STM32F405RGT6) | 云台控制【垂直】：关键芯片 U1(MIC29302WU(UMW))、U21(STM32F405RGT6)；共 5 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-a80dec4c` | 云台控制【水平】 | label | 2 | U21(STM32F405RGT6) | 云台控制【水平】：关键芯片 U21(STM32F405RGT6)；共 2 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-cc1d0cca` | 云台控制【水平】 | label | 2 | U21(STM32F405RGT6) | 云台控制【水平】：关键芯片 U21(STM32F405RGT6)；共 2 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-b7c72380` | 光照强度检测 | label | 15 | U21(STM32F405RGT6)、U4(TPS5450DDA) | 光照强度检测：关键芯片 U21(STM32F405RGT6)、U4(TPS5450DDA)；共 15 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-62689453` | 光照强度检测 | label | 15 | U21(STM32F405RGT6)、U4(TPS5450DDA) | 光照强度检测：关键芯片 U21(STM32F405RGT6)、U4(TPS5450DDA)；共 15 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-a9f654b3` | 升降器 | label | 2 | U21(STM32F405RGT6) | 升降器：关键芯片 U21(STM32F405RGT6)；共 2 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-e27fe68a` | 升降器 | label | 2 | U21(STM32F405RGT6) | 升降器：关键芯片 U21(STM32F405RGT6)；共 2 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-c2aa5e6d` | 姿态检测 | label | 8 | U4(TPS5450DDA)、U9(ICM-42688P-HXY) | 姿态检测：关键芯片 U4(TPS5450DDA)、U9(ICM-42688P-HXY)；共 8 个器件；信号网络：SPI1_CLK、SPI1_ICM_INT、SPI1_MISO、SPI1_MOSI、SPI_ICM_CS |
| `pipe-robot-c-5b12aedc` | 姿态检测 | label | 8 | U4(TPS5450DDA)、U9(ICM-42688P-HXY) | 姿态检测：关键芯片 U4(TPS5450DDA)、U9(ICM-42688P-HXY)；共 8 个器件；信号网络：SPI1_CLK、SPI1_ICM_INT、SPI1_MISO、SPI1_MOSI、SPI_ICM_CS |
| `pipe-robot-c-13d6a836` | 摄像头电源 | label | 7 | - | 摄像头电源：主要由 F1(2920L500/33GR)、TP1(Test-Point)、C32(10uF)、SW1(SS-12D10L5) 等外围器件组成；共 7 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-c-ff183bab` | 摄像头电源 | label | 7 | - | 摄像头电源：主要由 F1(2920L500/33GR)、TP1(Test-Point)、C32(10uF)、SW1(SS-12D10L5) 等外围器件组成；共 7 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-c-b99d764a` | 气体检测【预留】 | label | 4 | U17(DS18B20)、U21(STM32F405RGT6) | 气体检测【预留】：关键芯片 U17(DS18B20)、U21(STM32F405RGT6)；共 4 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-cbb89c8d` | 气体检测【预留】 | label | 4 | U17(DS18B20)、U21(STM32F405RGT6) | 气体检测【预留】：关键芯片 U17(DS18B20)、U21(STM32F405RGT6)；共 4 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-773a2629` | 气压检测 | label | 22 | U23(RTL8367N-VB-CG)、U16(BMP280)、U14(ADS1115IDGSR) | 气压检测：关键芯片 U23(RTL8367N-VB-CG)、U16(BMP280)、U14(ADS1115IDGSR)；共 22 个器件；信号网络：A0、A1、A2、IIC1_SCL、IIC1_SDA、P0AN、P0AP、P0BN |
| `pipe-robot-c-7265f92a` | 气压检测 | label | 22 | U23(RTL8367N-VB-CG)、U16(BMP280)、U14(ADS1115IDGSR) | 气压检测：关键芯片 U23(RTL8367N-VB-CG)、U16(BMP280)、U14(ADS1115IDGSR)；共 22 个器件；信号网络：A0、A1、A2、IIC1_SCL、IIC1_SDA、P0AN、P0AP、P0BN |
| `pipe-robot-ch9121` | 测试引脚【CH9121】 | label | 10 | U21(STM32F405RGT6)、U22(CH9121T) | 测试引脚【CH9121】：关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；共 10 个器件；信号网络：ACT、ADC_LIGHT、BOOT0、BOOT1、CFG、DBG_RX、DBG_TX、FLASH_CS |
| `pipe-robot-ch9121-2` | 测试引脚【CH9121】 | label | 10 | U21(STM32F405RGT6)、U22(CH9121T) | 测试引脚【CH9121】：关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；共 10 个器件；信号网络：ACT、ADC_LIGHT、BOOT0、BOOT1、CFG、DBG_RX、DBG_TX、FLASH_CS |
| `pipe-robot-c-8a504605` | 测试点【硬件流控】 | label | 15 | U21(STM32F405RGT6)、U22(CH9121T) | 测试点【硬件流控】：关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；共 15 个器件；信号网络：ACT、ADC_LIGHT、BOOT0、BOOT1、CFG、DBG_RX、DBG_TX、FLASH_CS |
| `pipe-robot-c-c469726d` | 测试点【硬件流控】 | label | 15 | U21(STM32F405RGT6)、U22(CH9121T) | 测试点【硬件流控】：关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；共 15 个器件；信号网络：ACT、ADC_LIGHT、BOOT0、BOOT1、CFG、DBG_RX、DBG_TX、FLASH_CS |
| `pipe-robot-sht30-40` | 温湿度检测【SHT30/40】 | label | 3 | - | 温湿度检测【SHT30/40】：主要由 C27(ERG50V4R7M5X11)、C28(0.01uF)、CN6(XY-XH2.54-4PWT) 等外围器件组成；共 3 个器件；信号网络：IIC1_SCL、IIC1_SDA |
| `pipe-robot-sht30-40-2` | 温湿度检测【SHT30/40】 | label | 3 | - | 温湿度检测【SHT30/40】：主要由 C27(ERG50V4R7M5X11)、CN6(XY-XH2.54-4PWT)、C28(0.01uF) 等外围器件组成；共 3 个器件；信号网络：IIC1_SCL、IIC1_SDA |
| `pipe-robot-c-a88bcd4f` | 激光测距 | label | 7 | U5(TPS5450DDA) | 激光测距：关键芯片 U5(TPS5450DDA)；共 7 个器件；信号网络：USART2_RX、USART2_TX |
| `pipe-robot-c-8bfa14ae` | 激光测距 | label | 7 | U5(TPS5450DDA) | 激光测距：关键芯片 U5(TPS5450DDA)；共 7 个器件；信号网络：USART2_RX、USART2_TX |
| `pipe-robot-pwm` | 照明灯PWM调光 | label | 7 | U21(STM32F405RGT6) | 照明灯PWM调光：关键芯片 U21(STM32F405RGT6)；共 7 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-pwm-3` | 照明灯PWM调光 | label | 7 | U21(STM32F405RGT6) | 照明灯PWM调光：关键芯片 U21(STM32F405RGT6)；共 7 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-pwm-2` | 照明灯PWM调光2 | label | 6 | U21(STM32F405RGT6)、U13(2.54-6PWT) | 照明灯PWM调光2：关键芯片 U21(STM32F405RGT6)、U13(2.54-6PWT)；共 6 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-pwm-2-2` | 照明灯PWM调光2 | label | 6 | U21(STM32F405RGT6)、U13(2.54-6PWT) | 照明灯PWM调光2：关键芯片 U21(STM32F405RGT6)、U13(2.54-6PWT)；共 6 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-71d4c966` | 电源指示灯 | label | 7 | - | 电源指示灯：主要由 LED3(LED_0603-B)、R5(2K)、R7(1K)、C9(ERG50V100M8X12) 等外围器件组成；共 7 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-c-b3676855` | 电源指示灯 | label | 7 | - | 电源指示灯：主要由 LED3(LED_0603-B)、R5(2K)、R7(1K)、C9(ERG50V100M8X12) 等外围器件组成；共 7 个器件；信号网络：无（仅电源/地） |
| `pipe-robot-page-v1` | 管道机器人V1图纸（整页） | page | 208 | U24(PH2.54-01-03PZD)、U23(RTL8367N-VB-CG)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U22(CH9121T) | 管道机器人V1图纸：整页 208 个器件，132 个离线网络；关键芯片 U24(PH2.54-01-03PZD)、U23(RTL8367N-VB-CG)、U21(STM32F405RGT6)、U25(W25Q128JVSIQ)、U22(CH9121T)、U21(STM32F405RGT6) |
| `pipe-robot-page-v1-4` | 管道机器人V1图纸（整页） | page | 208 | U21(STM32F405RGT6)、U21(STM32F405RGT6)、U5(TPS5450DDA)、U25(W25Q128JVSIQ)、U1(MIC29302WU(UMW)) | 管道机器人V1图纸：整页 208 个器件，132 个离线网络；关键芯片 U21(STM32F405RGT6)、U21(STM32F405RGT6)、U5(TPS5450DDA)、U25(W25Q128JVSIQ)、U1(MIC29302WU(UMW))、U4(TPS5450DDA) |
| `pipe-robot-c-29fd8486` | 设备仓温度 | label | 4 | U21(STM32F405RGT6)、U17(DS18B20) | 设备仓温度：关键芯片 U21(STM32F405RGT6)、U17(DS18B20)；共 4 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-c4876e1f` | 设备仓温度 | label | 4 | U21(STM32F405RGT6)、U17(DS18B20) | 设备仓温度：关键芯片 U21(STM32F405RGT6)、U17(DS18B20)；共 4 个器件；信号网络：ADC_LIGHT、BOOT0、BOOT1、DBG_RX、DBG_TX、FLASH_CS、GIM_LIFT1、GIM_LIFT2 |
| `pipe-robot-c-3ed4b995` | 预留引脚&测试焊盘 | label | 13 | U21(STM32F405RGT6)、U22(CH9121T) | 预留引脚&测试焊盘：关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；共 13 个器件；信号网络：ACT、ADC_LIGHT、BOOT0、BOOT1、CFG、DBG_RX、DBG_TX、FLASH_CS |
| `pipe-robot-c-dcebcde0` | 预留引脚&测试焊盘 | label | 13 | U21(STM32F405RGT6)、U22(CH9121T) | 预留引脚&测试焊盘：关键芯片 U21(STM32F405RGT6)、U22(CH9121T)；共 13 个器件；信号网络：ACT、ADC_LIGHT、BOOT0、BOOT1、CFG、DBG_RX、DBG_TX、FLASH_CS |
| `pipe-robot-c-db04dcb7` | 交换机五路端口引出 | label | 15 | - | 交换机五路端口引出：主要由 C16(CAP_0603)、C33(CAP_0603)、R25(470R)、C40(CAP_0603) 等外围器件组成；共 15 个器件；信号网络：P0AN、P0AP、P0BN、P0BP、P0CN、P0CP、P0DN、P0DP |
| `pipe-robot-c-db04dcb7-2` | 交换机五路端口引出 | label | 15 | - | 交换机五路端口引出：主要由 C16(CAP_0603)、C33(CAP_0603)、R25(470R)、C40(CAP_0603) 等外围器件组成；共 15 个器件；信号网络：P0AN、P0AP、P0BN、P0BP、P0CN、P0CP、P0DN、P0DP |
| `pipe-robot-page-v1-2` | 管道机器人V1图纸2（整页） | page | 15 | - | 管道机器人V1图纸2：整页 15 个器件，50 个离线网络 |
| `pipe-robot-page-v1-2-2` | 管道机器人V1图纸2（整页） | page | 15 | - | 管道机器人V1图纸2：整页 15 个器件，50 个离线网络 |
| `pipe-robot-page-v1-3` | 管道机器人V1图纸3（整页） | page | 0 | - | 管道机器人V1图纸3：整页 0 个器件，0 个离线网络 |
| `pipe-robot-page-v1-3-2` | 管道机器人V1图纸3（整页） | page | 0 | - | 管道机器人V1图纸3：整页 0 个器件，0 个离线网络 |
| `pipe-robot-page-v1-5` | 线缆车V1图纸（整页） | page | 9 | - | 线缆车V1图纸：整页 9 个器件，10 个离线网络 |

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

