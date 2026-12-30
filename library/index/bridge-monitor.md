# 桥梁路面检测 — 目录索引

- 工程 id：`bridge-monitor`
- 完整工程（含原理图 + PCB）：`D:/Company_Code_Development/LCEDA_MCP/library/projects/bridge-monitor`（清单 `bridge-monitor.eprj3`）
- 来源：云端工程 UUID `8dbd4370dd7e4623bb1744412c581d8e`
- 规模：3 图页 / 3 PCB / 3 原理图 / 离线器件 341 / 网络 81
- 说明：桥梁路面检测：ESP32-S3 系列主控（振动加速度监测板 / 桥梁监测主板 / V2），含 TP5100 充放、MT3608B 升压、TPS5450DDA 降压、AMS1117-3.3、RS485、LoRa、ICM-42688、ADS1115 等。

## 图页

| 原理图 | 图页 | 真实器件 | 离线网络 | 分区标签（前 8 个） | 文件 |
| --- | --- | --- | --- | --- | --- |
| 振动_加速度监测板 | 振动/加速度监测板图纸 | 104 | 45 |  | `sch/振动_加速度监测板/振动_加速度监测板图纸.esch2` |
| 桥梁监测主板V2原理图 | 桥梁监测主板V2图纸 | 114 | 59 |  | `sch/桥梁监测主板V2原理图/桥梁监测主板V2图纸.esch2` |
| 桥梁监测主板原理图 | 桥梁监测主板图纸 | 123 | 49 |  | `sch/桥梁监测主板原理图/桥梁监测主板图纸.esch2` |

## 电路目录（按分区标签 + 整页）

| circuit_id | 标题 | 类型 | 器件数 | 关键芯片 | 摘要 |
| --- | --- | --- | --- | --- | --- |
| `bridge-monitor-485` | 485 | label | 4 | - | 485：主要由 F1(SMD1812-150-16)、D8(LESD5D5.0CT1G)、CN2、D7(SS54) 等外围器件组成；共 4 个器件；信号网络：无（仅电源/地） |
| `bridge-monitor-7-4v-to-12v` | 7.4V to 12V | label | 17 | U1(SS-12D00-G3)、U5(TPS5450DDA)、U9(ICM-42688P-HXY)、U6(KF301-5.0-3P) | 7.4V to 12V：关键芯片 U1(SS-12D00-G3)、U5(TPS5450DDA)、U9(ICM-42688P-HXY)、U6(KF301-5.0-3P)；共 17 个器件；信号网络：+12V、12V_EN、8.4V、A0、B+、BAT+、BATTER、SPI_ICM_CS |
| `bridge-monitor-7-4v-to-5v` | 7.4V to 5V | label | 8 | U6(KF301-5.0-3P) | 7.4V to 5V：关键芯片 U6(KF301-5.0-3P)；共 8 个器件；信号网络：+12V |
| `bridge-monitor-dc-boost` | DC-BOOST | label | 7 | U1(SS-12D00-G3)、U5(TPS5450DDA) | DC-BOOST：关键芯片 U1(SS-12D00-G3)、U5(TPS5450DDA)；共 7 个器件；信号网络：8.4V、B+、BATTER |
| `bridge-monitor-gpio19` | GPIO19高电平即可开始充电 | label | 14 | U23(TP5100) | GPIO19高电平即可开始充电：关键芯片 U23(TP5100)；共 14 个器件；信号网络：8.4V、A0、BAT+、BATTER、CHARGE_EN、CHRG、LX、STDBY |
| `bridge-monitor-ldo` | LDO | label | 12 | U5(TPS5450DDA)、U1(SS-12D00-G3) | LDO：关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；共 12 个器件；信号网络：B+、BATTER、BOOT、EN、RXD0、TXD0 |
| `bridge-monitor-lora` | Lora | label | 30 | U1(SS-12D00-G3)、U23(TP5100)、U2(AMS1117-3.3V) | Lora：关键芯片 U1(SS-12D00-G3)、U23(TP5100)、U2(AMS1117-3.3V)；共 30 个器件；信号网络：8.4V、A0、B+、BAT+、BATTER、CHRG、LX、RS485_TX |
| `bridge-monitor-rs485-ttl` | RS485转TTL | label | 14 | U18(SP485EEN-L/TR) | RS485转TTL：关键芯片 U18(SP485EEN-L/TR)；共 14 个器件；信号网络：A+、B-、RS485_RX、RS485_TX |
| `bridge-monitor-tp5100` | TP5100充放一体核心 | label | 27 | U23(TP5100) | TP5100充放一体核心：关键芯片 U23(TP5100)；共 27 个器件；信号网络：8.4V、A0、BAT+、BATTER、CHRG、CHRG_NC、EN、LX |
| `bridge-monitor-tvs` | TVS 防静电和浪涌 | label | 13 | U18(SP485EEN-L/TR) | TVS 防静电和浪涌：关键芯片 U18(SP485EEN-L/TR)；共 13 个器件；信号网络：A+、B-、RS485_RX、RS485_TX |
| `bridge-monitor-c-78e0045b` | 不必要时不焊接 | label | 23 | U23(TP5100) | 不必要时不焊接：关键芯片 U23(TP5100)；共 23 个器件；信号网络：8.4V、BAT+、CHRG、CHRG_NC、LX、STDBY、VIN、VS |
| `bridge-monitor-c-ba0e121f` | 主控 | label | 9 | U18(SP485EEN-L/TR) | 主控：关键芯片 U18(SP485EEN-L/TR)；共 9 个器件；信号网络：A+、B-、RS485_RX、RS485_TX |
| `bridge-monitor-c-9dfda16c` | 主控芯片供电 | label | 9 | U5(TPS5450DDA)、U1(SS-12D00-G3) | 主控芯片供电：关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；共 9 个器件；信号网络：8.4V、B+、BATTER |
| `bridge-monitor-c-b4a02f24` | 充电控制 | label | 27 | U1(SS-12D00-G3)、U23(TP5100) | 充电控制：关键芯片 U1(SS-12D00-G3)、U23(TP5100)；共 27 个器件；信号网络：8.4V、A0、A1、B+、BAT+、BATTER、CHRG、CHRG_NC |
| `bridge-monitor-8-4v` | 当前阻值最大输入支持8.4V | label | 9 | U5(TPS5450DDA)、U1(SS-12D00-G3) | 当前阻值最大输入支持8.4V：关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；共 9 个器件；信号网络：B+、BATTER、MD0 |
| `bridge-monitor-page-a1697c23` | 振动/加速度监测板图纸（整页） | page | 104 | U2(AMS1117-3.3V)、U9(ICM-42688P-HXY)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U6(KF301-5.0-3P) | 振动/加速度监测板图纸：整页 104 个器件，45 个离线网络；关键芯片 U2(AMS1117-3.3V)、U9(ICM-42688P-HXY)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U6(KF301-5.0-3P)、U23(TP5100) |
| `bridge-monitor-c-2124a0f1` | 模拟地 | label | 26 | U1(SS-12D00-G3)、U23(TP5100) | 模拟地：关键芯片 U1(SS-12D00-G3)、U23(TP5100)；共 26 个器件；信号网络：8.4V、A0、A3、B+、BAT+、BATTER、CHRG、CHRG_NC |
| `bridge-monitor-c-e5baba0f` | 电池 | label | 5 | - | 电池：主要由 F1(SMD1812-150-16)、SW2(TS-1088-AR02016)、C8(4.7uF)、D3(SS54) 等外围器件组成；共 5 个器件；信号网络：IO38 |
| `bridge-monitor-c-ff6ee098` | 电池充放 | label | 23 | U23(TP5100) | 电池充放：关键芯片 U23(TP5100)；共 23 个器件；信号网络：8.4V、BAT+、CHRG、CHRG_NC、LX、STDBY、VIN、VS |
| `bridge-monitor-c-52e52d29` | 电源指示灯 | label | 27 | U23(TP5100) | 电源指示灯：关键芯片 U23(TP5100)；共 27 个器件；信号网络：8.4V、BAT+、CHRG、CHRG_NC、LX、MD0、MD1、SPI_ICM_CS |
| `bridge-monitor-12v-to-5v` | 12V to 5V | label | 6 | U9(ICM-42688P-HXY)、U8(TPS5450DDA) | 12V to 5V：关键芯片 U9(ICM-42688P-HXY)、U8(TPS5450DDA)；共 6 个器件；信号网络：SPI_ICM_CS、SPI_ICM_INT、SPI_MISO、SPI_MOSI、SPI_SCK |
| `bridge-monitor-dc-buck-2` | DC-BUCK | label | 11 | U1(SS-12D00-G3)、U5(TPS5450DDA) | DC-BUCK：关键芯片 U1(SS-12D00-G3)、U5(TPS5450DDA)；共 11 个器件；信号网络：B+、BATTER |
| `bridge-monitor-dc12v-input` | DC12V-INPUT | label | 4 | U26(SS-12D00-G3) | DC12V-INPUT：关键芯片 U26(SS-12D00-G3)；共 4 个器件；信号网络：无（仅电源/地） |
| `bridge-monitor-esp32-c3-wroom-02-n8` | ESP32-C3-WROOM-02-N8 | label | 14 | U14(ADS1115IDGSR) | ESP32-C3-WROOM-02-N8：关键芯片 U14(ADS1115IDGSR)；共 14 个器件；信号网络：8.4V、A0、A1、A2、A3、IIC_SCL、IIC_SDA |
| `bridge-monitor-i2c-spi` | I2C & SPI | label | 30 | U17(ESP32-S3-WROOM-1U-N4)、U5(TPS5450DDA)、U18(SP485EEN-L/TR)、U14(ADS1115IDGSR) | I2C & SPI：关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U5(TPS5450DDA)、U18(SP485EEN-L/TR)、U14(ADS1115IDGSR)；共 30 个器件；信号网络：12V_EN、8.4V、A0、A1、A2、A3、B+、B- |
| `bridge-monitor-ldo-2` | LDO | label | 30 | U18(SP485EEN-L/TR)、U14(ADS1115IDGSR) | LDO：关键芯片 U18(SP485EEN-L/TR)、U14(ADS1115IDGSR)；共 30 个器件；信号网络：8.4V、A+、A0、A1、A2、A3、B-、IIC_SCL |
| `bridge-monitor-rs485-ttl-load-sw` | RS485-TTL&LOAD_SW | label | 30 | U5(TPS5450DDA)、U18(SP485EEN-L/TR)、U14(ADS1115IDGSR) | RS485-TTL&LOAD_SW：关键芯片 U5(TPS5450DDA)、U18(SP485EEN-L/TR)、U14(ADS1115IDGSR)；共 30 个器件；信号网络：A+、A0、A1、A2、A3、B+、B-、IIC_SCL |
| `bridge-monitor-tvs-2` | TVS 防静电和浪涌 | label | 30 | U17(ESP32-S3-WROOM-1U-N4)、U5(TPS5450DDA)、U6(KF301-5.0-3P)、U18(SP485EEN-L/TR) | TVS 防静电和浪涌：关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U5(TPS5450DDA)、U6(KF301-5.0-3P)、U18(SP485EEN-L/TR)；共 30 个器件；信号网络：+12V、12V_EN、A+、B+、B-、BAT+、BOOT、CHARGE_EN |
| `bridge-monitor-typec-otg` | TYPEC--OTG | label | 22 | U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U5(TPS5450DDA) | TYPEC--OTG：关键芯片 U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U5(TPS5450DDA)；共 22 个器件；信号网络：12V_EN、B+、BAT+、BATTER、BOOT、CHARGE_EN、CHRG_NC、EN |
| `bridge-monitor-c-2fcbd7e7` | 主控芯片供电 | label | 30 | U1(SS-12D00-G3)、U5(TPS5450DDA)、U18(SP485EEN-L/TR)、U14(ADS1115IDGSR) | 主控芯片供电：关键芯片 U1(SS-12D00-G3)、U5(TPS5450DDA)、U18(SP485EEN-L/TR)、U14(ADS1115IDGSR)；共 30 个器件；信号网络：8.4V、A+、A0、A1、A2、A3、B+、B- |
| `bridge-monitor-c-6e98e0ec` | 倾角采集 | label | 12 | U1(SS-12D00-G3)、U5(TPS5450DDA) | 倾角采集：关键芯片 U1(SS-12D00-G3)、U5(TPS5450DDA)；共 12 个器件；信号网络：B+、BATTER |
| `bridge-monitor-0-20ma` | 双路模拟量采集【0-20mA】 | label | 11 | U14(ADS1115IDGSR) | 双路模拟量采集【0-20mA】：关键芯片 U14(ADS1115IDGSR)；共 11 个器件；信号网络：8.4V、A0、A1、A2、A3、IIC_SCL、IIC_SDA |
| `bridge-monitor-page-v2` | 桥梁监测主板V2图纸（整页） | page | 114 | U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U9(ICM-42688P-HXY)、U8(TPS5450DDA)、U26(SS-12D00-G3) | 桥梁监测主板V2图纸：整页 114 个器件，59 个离线网络；关键芯片 U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U9(ICM-42688P-HXY)、U8(TPS5450DDA)、U26(SS-12D00-G3)、U18(SP485EEN-L/TR) |
| `bridge-monitor-adc` | 预留ADC | label | 30 | U1(SS-12D00-G3)、U2(AMS1117-3.3V)、U5(TPS5450DDA)、U14(ADS1115IDGSR) | 预留ADC：关键芯片 U1(SS-12D00-G3)、U2(AMS1117-3.3V)、U5(TPS5450DDA)、U14(ADS1115IDGSR)；共 30 个器件；信号网络：8.4V、A0、A1、A2、A3、B+、B-、BATTER |
| `bridge-monitor-7-4v-to-5v-2` | 7.4V to 5V | label | 30 | U1(SS-12D00-G3)、U16(MT3608B)、U5(TPS5450DDA)、U14(ADS1115IDGSR) | 7.4V to 5V：关键芯片 U1(SS-12D00-G3)、U16(MT3608B)、U5(TPS5450DDA)、U14(ADS1115IDGSR)；共 30 个器件；信号网络：+12V、12V_EN、8.4V、A0、A1、A2、A3、B+ |
| `bridge-monitor-as32-ttl-1w` | AS32-TTL-1W | label | 5 | - | AS32-TTL-1W：主要由 R5(NC)、H1(HDR-F_2.54_1x7P)、R8(NC)、R7(NC) 等外围器件组成；共 5 个器件；信号网络：LoRa_RX、LoRa_TX、MD0、MD1 |
| `bridge-monitor-dc-buck-3` | DC-BUCK | label | 30 | U1(SS-12D00-G3)、U16(MT3608B)、U26(SS-12D00-G3)、U5(TPS5450DDA)、U14(ADS1115IDGSR) | DC-BUCK：关键芯片 U1(SS-12D00-G3)、U16(MT3608B)、U26(SS-12D00-G3)、U5(TPS5450DDA)、U14(ADS1115IDGSR)；共 30 个器件；信号网络：+12V、8.4V、A0、A1、A2、A3、B+、BAT+ |
| `bridge-monitor-dc12v1a-input` | DC12V1A-INPUT | label | 6 | U26(SS-12D00-G3) | DC12V1A-INPUT：关键芯片 U26(SS-12D00-G3)；共 6 个器件；信号网络：无（仅电源/地） |
| `bridge-monitor-lora-2` | LoRa预留 | label | 5 | - | LoRa预留：主要由 R5(NC)、H1(HDR-F_2.54_1x7P)、R8(NC)、R7(NC) 等外围器件组成；共 5 个器件；信号网络：LoRa_RX、LoRa_TX、MD0、MD1 |
| `bridge-monitor-rs485-ttl-2` | RS485转TTL | label | 15 | U18(SP485EEN-L/TR) | RS485转TTL：关键芯片 U18(SP485EEN-L/TR)；共 15 个器件；信号网络：A+、B-、RS485_RX、RS485_TX |
| `bridge-monitor-rst` | RST | label | 22 | U17(ESP32-S3-WROOM-1U-N4)、U14(ADS1115IDGSR) | RST：关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U14(ADS1115IDGSR)；共 22 个器件；信号网络：12V_EN、8.4V、A0、A1、A2、A3、BAT+、BATTER |
| `bridge-monitor-tvs-3` | TVS 防静电和浪涌 | label | 20 | U16(MT3608B)、U6(KF301-5.0-3P)、U18(SP485EEN-L/TR) | TVS 防静电和浪涌：关键芯片 U16(MT3608B)、U6(KF301-5.0-3P)、U18(SP485EEN-L/TR)；共 20 个器件；信号网络：+12V、A+、B+、B-、RS485_RX、RS485_TX |
| `bridge-monitor-typec-otg-2` | TYPEC--OTG | label | 28 | U1(SS-12D00-G3)、U23(TP5100)、U16(MT3608B)、U5(TPS5450DDA)、U14(ADS1115IDGSR) | TYPEC--OTG：关键芯片 U1(SS-12D00-G3)、U23(TP5100)、U16(MT3608B)、U5(TPS5450DDA)、U14(ADS1115IDGSR)；共 28 个器件；信号网络：8.4V、A0、A1、A2、A3、B+、BAT+、BATTER |
| `bridge-monitor-c-1b05082b` | 主控 | label | 3 | U17(ESP32-S3-WROOM-1U-N4) | 主控：关键芯片 U17(ESP32-S3-WROOM-1U-N4)；共 3 个器件；信号网络：12V_EN、BOOT、CHARGE_EN、CHRG_NC、EN、IIC_SCL、IIC_SDA、IO1 |
| `bridge-monitor-c-d040ab34` | 充电控制 | label | 30 | U23(TP5100)、U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR) | 充电控制：关键芯片 U23(TP5100)、U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR)；共 30 个器件；信号网络：12V_EN、8.4V、A0、BAT+、BATTER、BOOT、CHARGE_EN、CHRG |
| `bridge-monitor-0-20ma-2` | 双路模拟量采集【0-20mA】 | label | 30 | U23(TP5100)、U17(ESP32-S3-WROOM-1U-N4)、U14(ADS1115IDGSR) | 双路模拟量采集【0-20mA】：关键芯片 U23(TP5100)、U17(ESP32-S3-WROOM-1U-N4)、U14(ADS1115IDGSR)；共 30 个器件；信号网络：12V_EN、8.4V、A0、A1、A2、A3、BAT+、BOOT |
| `bridge-monitor-c-06278130` | 备用 | label | 30 | U1(SS-12D00-G3)、U23(TP5100) | 备用：关键芯片 U1(SS-12D00-G3)、U23(TP5100)；共 30 个器件；信号网络：8.4V、A3、B+、BAT+、BATTER、CHRG、CHRG_NC、IO38 |
| `bridge-monitor-c-0785339b` | 外设供电控制 | label | 21 | U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U16(MT3608B)、U5(TPS5450DDA)、U6(KF301-5.0-3P) | 外设供电控制：关键芯片 U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U16(MT3608B)、U5(TPS5450DDA)、U6(KF301-5.0-3P)；共 21 个器件；信号网络：+12V、12V_EN、8.4V、B+、BATTER、BOOT、CHARG |
| `bridge-monitor-c-b5e45f58` | 姿态检测 | label | 18 | U9(ICM-42688P-HXY)、U14(ADS1115IDGSR) | 姿态检测：关键芯片 U9(ICM-42688P-HXY)、U14(ADS1115IDGSR)；共 18 个器件；信号网络：8.4V、A0、A1、A2、A3、BAT+、BATTER、IIC_SCL |
| `bridge-monitor-c-2c684ab4` | 板载温湿度采集 | label | 11 | U11(SHT40-AD1B-R2)、U17(ESP32-S3-WROOM-1U-N4)、U2(AMS1117-3.3V) | 板载温湿度采集：关键芯片 U11(SHT40-AD1B-R2)、U17(ESP32-S3-WROOM-1U-N4)、U2(AMS1117-3.3V)；共 11 个器件；信号网络：12V_EN、BOOT、CHARGE_EN、CHRG_NC、EN、IIC_SCL、IIC_SDA、IO1 |
| `bridge-monitor-page-9c3b7a3b` | 桥梁监测主板图纸（整页） | page | 123 | U16(MT3608B)、U17(ESP32-S3-WROOM-1U-N4)、U9(ICM-42688P-HXY)、U14(ADS1115IDGSR)、U1(SS-12D00-G3) | 桥梁监测主板图纸：整页 123 个器件，49 个离线网络；关键芯片 U16(MT3608B)、U17(ESP32-S3-WROOM-1U-N4)、U9(ICM-42688P-HXY)、U14(ADS1115IDGSR)、U1(SS-12D00-G3)、U23(TP5100) |
| `bridge-monitor-boost` | 电池Boost电路 | label | 21 | U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U16(MT3608B)、U5(TPS5450DDA)、U6(KF301-5.0-3P) | 电池Boost电路：关键芯片 U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U16(MT3608B)、U5(TPS5450DDA)、U6(KF301-5.0-3P)；共 21 个器件；信号网络：+12V、12V_EN、8.4V、B+、BATTER、BOOT、CH |

## 芯片 / 模块目录

| chip_id | 位号 | 型号/名称 | 立创编号 | 封装 | 引脚数 | 所在分区 | 文件页 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bridge-monitor-u1-ss-12d00-g3` | U1 | SS-12D00-G3 | C22355741 | SW-TH_3P-L8.8-W3.9-P2.50_SS12D00G3 | 3 | 7.4V to 12V | 振动_加速度监测板 / 振动/加速度监测板图纸 |
| `bridge-monitor-u18-sp485een-l-tr` | U18 | SP485EEN-L/TR | C6855 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | 8 | RS485转TTL | 振动_加速度监测板 / 振动/加速度监测板图纸 |
| `bridge-monitor-u2-ams1117-3-3v` | U2 | AMS1117-3.3V | C5120765 | SOT-223-4_L6.5-W3.5-P2.30-LS7.0-TR | 4 | Lora | 振动_加速度监测板 / 振动/加速度监测板图纸 |
| `bridge-monitor-u23-tp5100` | U23 | TP5100 | C379389 | TQFN-16_L4.0-W4.0-P0.65-BL-EP | 17 | TP5100充放一体核心 | 振动_加速度监测板 / 振动/加速度监测板图纸 |
| `bridge-monitor-u5-tps5450dda` | U5 | TPS5450DDA | C1355315 | SOP-8_L4.9-W3.9-P1.27-LS6.0-TL-EP-1 | 9 | 主控芯片供电 | 振动_加速度监测板 / 振动/加速度监测板图纸 |
| `bridge-monitor-u6-kf301-5-0-3p` | U6 | KF301-5.0-3P | C474882 | CONN-TH_3P-P5.00_KF301-5.0-3P | 3 | 7.4V to 5V | 振动_加速度监测板 / 振动/加速度监测板图纸 |
| `bridge-monitor-u9-icm-42688p-hxy` | U9 | ICM-42688P-HXY | C46550687 | LGA-14_L3.0-W2.5-P0.50-TL | 14 | 7.4V to 12V | 振动_加速度监测板 / 振动/加速度监测板图纸 |
| `bridge-monitor-u1-ss-12d00-g3-2` | U1 | SS-12D00-G3 | C22355741 | SW-TH_3P-L8.8-W3.9-P2.50_SS12D00G3 | 3 | 倾角采集 | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u14-ads1115idgsr` | U14 | ADS1115IDGSR | C37593 | MSOP-10_L3.0-W3.0-P0.50-LS5.0-BL | 10 | 预留ADC | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u17-esp32-s3-wroom-1u-n4` | U17 | ESP32-S3-WROOM-1U-N4 | C2980296 | WIRELM-SMD_ESP32-S3-WROOM-1U | 41 | I2C & SPI | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u18-sp485een-l-tr-2` | U18 | SP485EEN-L/TR | C6855 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | 8 | RS485-TTL&LOAD_SW | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u2-ams1117-3-3v-2` | U2 | AMS1117-3.3V | C5120765 | SOT-223-4_L6.5-W3.5-P2.30-LS7.0-TR | 4 | 预留ADC | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u26-ss-12d00-g3` | U26 | SS-12D00-G3 | C22355741 | SW-TH_3P-L8.8-W3.9-P2.50_SS12D00G3 | 3 | DC12V-INPUT | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u5-tps5450dda-2` | U5 | TPS5450DDA | C1355315 | SOP-8_L4.9-W3.9-P1.27-LS6.0-TL-EP-1 | 9 | 预留ADC | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u6-kf301-5-0-3p-2` | U6 | KF301-5.0-3P | C474882 | CONN-TH_3P-P5.00_KF301-5.0-3P | 3 | TVS 防静电和浪涌 | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u8-tps5450dda` | U8 | TPS5450DDA | C1355315 | d939a4a8087d6fdc | - | 12V to 5V | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u9-icm-42688p-hxy-2` | U9 | ICM-42688P-HXY | C46550687 | LGA-14_L3.0-W2.5-P0.50-TL | 14 | 12V to 5V | 桥梁监测主板V2原理图 / 桥梁监测主板V2图纸 |
| `bridge-monitor-u1-ss-12d00-g3-3` | U1 | SS-12D00-G3 | C22355741 | SW-TH_3P-L8.8-W3.9-P2.50_SS12D00G3 | 3 | 备用 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u11-sht40-ad1b-r2` | U11 | SHT40-AD1B-R2 | C2909890 | DFN-4_L1.5-W1.5-P0.8-TL-EP | 5 | 板载温湿度采集 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u14-ads1115idgsr-2` | U14 | ADS1115IDGSR | C37593 | MSOP-10_L3.0-W3.0-P0.50-LS5.0-BL | 10 | 姿态检测 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u16-mt3608b` | U16 | MT3608B | C19189893 | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | 6 | 电池Boost电路 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u17-esp32-s3-wroom-1u-n4-2` | U17 | ESP32-S3-WROOM-1U-N4 | C2980296 | WIRELM-SMD_ESP32-S3-WROOM-1U | 41 | 主控 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u18-sp485een-l-tr-3` | U18 | SP485EEN-L/TR | C6855 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | 8 | RS485转TTL | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u2-ams1117-3-3v-3` | U2 | AMS1117-3.3V | C5120765 | SOT-223-4_L6.5-W3.5-P2.30-LS7.0-TR | 4 | 板载温湿度采集 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u23-tp5100-2` | U23 | TP5100 | C379389 | TQFN-16_L4.0-W4.0-P0.65-BL-EP | 17 | 备用 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u26-ss-12d00-g3-2` | U26 | SS-12D00-G3 | C22355741 | SW-TH_3P-L8.8-W3.9-P2.50_SS12D00G3 | 3 | DC12V1A-INPUT | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u5-tps5450dda-3` | U5 | TPS5450DDA | C1355315 | SOP-8_L4.9-W3.9-P1.27-LS6.0-TL-EP-1 | 9 | 7.4V to 5V | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u6-kf301-5-0-3p-3` | U6 | KF301-5.0-3P | C474882 | CONN-TH_3P-P5.00_KF301-5.0-3P | 3 | TVS 防静电和浪涌 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |
| `bridge-monitor-u9-icm-42688p-hxy-3` | U9 | ICM-42688P-HXY | C46550687 | LGA-14_L3.0-W2.5-P0.50-TL | 14 | 姿态检测 | 桥梁监测主板原理图 / 桥梁监测主板图纸 |

