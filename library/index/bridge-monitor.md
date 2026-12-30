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
| `bridge-monitor-485` | 485 | label | 4 | - | 485：4 个器件；关键芯片 无 U 类芯片；网络 $1N210, $1N401, 12V |
| `bridge-monitor-7-4v-to-12v` | 7.4V to 12V | label | 17 | U6(KF301-5.0-3P)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U9(ICM-42688P-HXY) | 7.4V to 12V：17 个器件；关键芯片 U6(KF301-5.0-3P)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U9(ICM-42688P-HXY)；网络 $1N15, $1N20, $1N26, $1N290, $1N305, $1N306, $1N309, +12 |
| `bridge-monitor-7-4v-to-5v` | 7.4V to 5V | label | 8 | U6(KF301-5.0-3P) | 7.4V to 5V：8 个器件；关键芯片 U6(KF301-5.0-3P)；网络 $1N306, $1N309, +12V, 5V, GND, IN, VCC |
| `bridge-monitor-dc-boost` | DC-BOOST | label | 7 | U5(TPS5450DDA)、U1(SS-12D00-G3) | DC-BOOST：7 个器件；关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；网络 $1N15, $1N20, $1N26, 5V, 8.4V, B+, BATTER, GND |
| `bridge-monitor-dc-buck` | DC-BUCK | label | 2 | - | DC-BUCK：2 个器件；关键芯片 无 U 类芯片；网络 3.3V, 5V, GND |
| `bridge-monitor-dc12v4-5a-input` | DC12V4.5A-INPUT | label | 1 | - | DC12V4.5A-INPUT：1 个器件；关键芯片 无 U 类芯片；网络 - |
| `bridge-monitor-gpio19` | GPIO19高电平即可开始充电 | label | 14 | U23(TP5100) | GPIO19高电平即可开始充电：14 个器件；关键芯片 U23(TP5100)；网络 $1N221, $1N226, $1N286, $1N289, $1N290, 8.4V, A0, BAT+, BATTER, CHARGE_EN, CHRG, GND |
| `bridge-monitor-ldo` | LDO | label | 12 | U5(TPS5450DDA)、U1(SS-12D00-G3) | LDO：12 个器件；关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；网络 $1N15, $1N20, $1N26, 3.3V, 5V, B+, BATTER, BOOT, EN, GND, RXD0, TXD0 |
| `bridge-monitor-lora` | Lora | label | 34 | U18(SP485EEN-L/TR)、U1(SS-12D00-G3)、U2(AMS1117-3.3V)、U5(TPS5450DDA)、U23(TP5100) | Lora：34 个器件；关键芯片 U18(SP485EEN-L/TR)、U1(SS-12D00-G3)、U2(AMS1117-3.3V)、U5(TPS5450DDA)、U23(TP5100)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N15, $1N2 |
| `bridge-monitor-rs485-ttl` | RS485转TTL | label | 14 | U18(SP485EEN-L/TR) | RS485转TTL：14 个器件；关键芯片 U18(SP485EEN-L/TR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, 5V, A+, B-, GND, RS485_RX, RS485_TX |
| `bridge-monitor-tp5100` | TP5100充放一体核心 | label | 27 | U23(TP5100) | TP5100充放一体核心：27 个器件；关键芯片 U23(TP5100)；网络 $1N221, $1N226, $1N289, $1N290, $1N330, $1N332, 12V, 3.3V, 5V, 8.4V, A0, BAT+ |
| `bridge-monitor-tvs` | TVS 防静电和浪涌 | label | 13 | U18(SP485EEN-L/TR) | TVS 防静电和浪涌：13 个器件；关键芯片 U18(SP485EEN-L/TR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, 5V, A+, B-, GND, RS485_RX, RS485_TX |
| `bridge-monitor-c-78e0045b` | 不必要时不焊接 | label | 23 | U23(TP5100) | 不必要时不焊接：23 个器件；关键芯片 U23(TP5100)；网络 $1N221, $1N226, $1N290, $1N330, $1N332, $1N398, 12V, 3.3V, 8.4V, BAT+, CHRG, CHRG_NC |
| `bridge-monitor-c-ba0e121f` | 主控 | label | 9 | U18(SP485EEN-L/TR) | 主控：9 个器件；关键芯片 U18(SP485EEN-L/TR)；网络 $1N103, $1N104, $1N109, $1N114, A+, B-, GND, RS485_RX, RS485_TX |
| `bridge-monitor-c-9dfda16c` | 主控芯片供电 | label | 9 | U5(TPS5450DDA)、U1(SS-12D00-G3) | 主控芯片供电：9 个器件；关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；网络 $1N15, $1N20, $1N26, 3.3V, 5V, 8.4V, B+, BATTER, GND |
| `bridge-monitor-c-b4a02f24` | 充电控制 | label | 27 | U1(SS-12D00-G3)、U23(TP5100) | 充电控制：27 个器件；关键芯片 U1(SS-12D00-G3)、U23(TP5100)；网络 $1N221, $1N226, $1N286, $1N289, $1N290, $1N330, $1N332, 12V, 3.3V, 8.4V, A0, A1 |
| `bridge-monitor-c-9a6e493c` | 外设供电控制 | label | 2 | - | 外设供电控制：2 个器件；关键芯片 无 U 类芯片；网络 - |
| `bridge-monitor-8-4v` | 当前阻值最大输入支持8.4V | label | 9 | U5(TPS5450DDA)、U1(SS-12D00-G3) | 当前阻值最大输入支持8.4V：9 个器件；关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；网络 $1N15, $1N20, $1N26, 3.3V, 5V, B+, BATTER, GND, MD0 |
| `bridge-monitor-page-a1697c23` | 振动/加速度监测板图纸（整页） | page | 104 | U2(AMS1117-3.3V)、U9(ICM-42688P-HXY)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U6(KF301-5.0-3P) | 振动/加速度监测板图纸：104 个器件，7 个芯片/模块，45 个离线网络；标签 模拟地, DC12V4.5A-INPUT, 电源/光伏板均可, 电池充放, DC-BOOST, 7.4V to 12V |
| `bridge-monitor-c-2124a0f1` | 模拟地 | label | 26 | U1(SS-12D00-G3)、U23(TP5100) | 模拟地：26 个器件；关键芯片 U1(SS-12D00-G3)、U23(TP5100)；网络 $1N221, $1N226, $1N289, $1N290, $1N330, $1N332, 12V, 3.3V, 8.4V, A0, A3, B+ |
| `bridge-monitor-c-0a598d80` | 烧录 | label | 2 | - | 烧录：2 个器件；关键芯片 无 U 类芯片；网络 - |
| `bridge-monitor-c-69b622fb` | 烧录引脚 | label | 2 | - | 烧录引脚：2 个器件；关键芯片 无 U 类芯片；网络 3.3V, 5V, BOOT, GND, RXD0, TXD0 |
| `bridge-monitor-c-e5baba0f` | 电池 | label | 5 | - | 电池：5 个器件；关键芯片 无 U 类芯片；网络 $1N210, $1N401, 12V, 3.3V, GND, IO38 |
| `bridge-monitor-c-ff6ee098` | 电池充放 | label | 23 | U23(TP5100) | 电池充放：23 个器件；关键芯片 U23(TP5100)；网络 $1N221, $1N226, $1N290, $1N330, $1N332, 12V, 3.3V, 5V, 8.4V, BAT+, CHRG, CHRG_NC |
| `bridge-monitor-c-0eeea571` | 电源/光伏板均可 | label | 1 | - | 电源/光伏板均可：1 个器件；关键芯片 无 U 类芯片；网络 - |
| `bridge-monitor-c-52e52d29` | 电源指示灯 | label | 27 | U23(TP5100) | 电源指示灯：27 个器件；关键芯片 U23(TP5100)；网络 $1N221, $1N226, $1N290, $1N330, $1N332, $1N83, 12V, 3.3V, 8.4V, BAT+, CHRG, CHRG_NC |
| `bridge-monitor-12v-to-5v` | 12V to 5V | label | 6 | U9(ICM-42688P-HXY)、U8(TPS5450DDA) | 12V to 5V：6 个器件；关键芯片 U9(ICM-42688P-HXY)、U8(TPS5450DDA)；网络 3.3V, 5V, GND, SPI_ICM_CS, SPI_ICM_INT, SPI_MISO, SPI_MOSI, SPI_SCK |
| `bridge-monitor-dc-buck-2` | DC-BUCK | label | 11 | U5(TPS5450DDA)、U1(SS-12D00-G3) | DC-BUCK：11 个器件；关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；网络 $1N15, $1N20, $1N26, $1N306, 5V, B+, BATTER, GND |
| `bridge-monitor-dc12v-input` | DC12V-INPUT | label | 4 | U26(SS-12D00-G3) | DC12V-INPUT：4 个器件；关键芯片 U26(SS-12D00-G3)；网络 $1N401, IN |
| `bridge-monitor-esp32-c3-wroom-02-n8` | ESP32-C3-WROOM-02-N8 | label | 14 | U14(ADS1115IDGSR) | ESP32-C3-WROOM-02-N8：14 个器件；关键芯片 U14(ADS1115IDGSR)；网络 12V, 3.3V, 8.4V, A0, A1, A2, A3, GND, IIC_SCL, IIC_SDA, IN |
| `bridge-monitor-esp32-s3-wroom-1u-n16r8` | ESP32-S3-WROOM-1U-N16R8 | label | 2 | - | ESP32-S3-WROOM-1U-N16R8：2 个器件；关键芯片 无 U 类芯片；网络 3.3V, GND |
| `bridge-monitor-i2c-spi` | I2C & SPI | label | 40 | U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR)、U5(TPS5450DDA)、U14(ADS1115IDGSR) | I2C & SPI：40 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR)、U5(TPS5450DDA)、U14(ADS1115IDGSR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N15,  |
| `bridge-monitor-ldo-2` | LDO | label | 31 | U18(SP485EEN-L/TR)、U14(ADS1115IDGSR) | LDO：31 个器件；关键芯片 U18(SP485EEN-L/TR)、U14(ADS1115IDGSR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N83, 12V, 3.3V, 5V, 8.4V, A+, A0 |
| `bridge-monitor-rs485-ttl-load-sw` | RS485-TTL&LOAD_SW | label | 39 | U18(SP485EEN-L/TR)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U14(ADS1115IDGSR) | RS485-TTL&LOAD_SW：39 个器件；关键芯片 U18(SP485EEN-L/TR)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U14(ADS1115IDGSR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N15, $1 |
| `bridge-monitor-tvs-2` | TVS 防静电和浪涌 | label | 40 | U6(KF301-5.0-3P)、U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR)、U5(TPS5450DDA) | TVS 防静电和浪涌：40 个器件；关键芯片 U6(KF301-5.0-3P)、U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR)、U5(TPS5450DDA)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N15,  |
| `bridge-monitor-typec-otg` | TYPEC--OTG | label | 25 | U17(ESP32-S3-WROOM-1U-N4)、U5(TPS5450DDA)、U1(SS-12D00-G3) | TYPEC--OTG：25 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U5(TPS5450DDA)、U1(SS-12D00-G3)；网络 $1N15, $1N20, $1N221, $1N26, $1N286, $1N289, $1N290, $1N306, $1N397 |
| `bridge-monitor-uart0` | UART0 | label | 8 | U17(ESP32-S3-WROOM-1U-N4) | UART0：8 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)；网络 $1N286, 12V_EN, 3.3V, 5V, BOOT, CHARGE_EN, CHRG_NC, EN, GND, IIC_SCL, IIC_SDA, IO1 |
| `bridge-monitor-c-4ca583f8` | 主控芯片供电 | label | 37 | U18(SP485EEN-L/TR)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U14(ADS1115IDGSR) | 主控芯片供电：37 个器件；关键芯片 U18(SP485EEN-L/TR)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U14(ADS1115IDGSR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N15, $1N20, $1N26, |
| `bridge-monitor-c-d5dc67f3` | 倾角采集 | label | 12 | U5(TPS5450DDA)、U1(SS-12D00-G3) | 倾角采集：12 个器件；关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)；网络 $1N15, $1N20, $1N226, $1N26, $1N306, 3.3V, 5V, B+, BATTER, GND |
| `bridge-monitor-0-20ma` | 双路模拟量采集【0-20mA】 | label | 11 | U14(ADS1115IDGSR) | 双路模拟量采集【0-20mA】：11 个器件；关键芯片 U14(ADS1115IDGSR)；网络 12V, 3.3V, 8.4V, A0, A1, A2, A3, GND, IIC_SCL, IIC_SDA |
| `bridge-monitor-page-v2` | 桥梁监测主板V2图纸（整页） | page | 114 | U1(SS-12D00-G3)、U17(ESP32-S3-WROOM-1U-N4)、U9(ICM-42688P-HXY)、U8(TPS5450DDA)、U26(SS-12D00-G3) | 桥梁监测主板V2图纸：114 个器件，10 个芯片/模块，59 个离线网络；标签 I2C & SPI, UART0, ESP32-S3-WROOM-1U-N16R8, 35、36、37
已被PSRAM占用, TYPEC--OTG, 主控芯片供电 |
| `bridge-monitor-adc` | 预留ADC | label | 37 | U18(SP485EEN-L/TR)、U1(SS-12D00-G3)、U2(AMS1117-3.3V)、U5(TPS5450DDA)、U14(ADS1115IDGSR) | 预留ADC：37 个器件；关键芯片 U18(SP485EEN-L/TR)、U1(SS-12D00-G3)、U2(AMS1117-3.3V)、U5(TPS5450DDA)、U14(ADS1115IDGSR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N1 |
| `bridge-monitor-7-4v-to-5v-2` | 7.4V to 5V | label | 31 | U5(TPS5450DDA)、U1(SS-12D00-G3)、U14(ADS1115IDGSR)、U16(MT3608B) | 7.4V to 5V：31 个器件；关键芯片 U5(TPS5450DDA)、U1(SS-12D00-G3)、U14(ADS1115IDGSR)、U16(MT3608B)；网络 $1N15, $1N20, $1N26, $1N290, $1N305, $1N306, $1N309, +12V, 12V |
| `bridge-monitor-as32-ttl-1w` | AS32-TTL-1W | label | 5 | - | AS32-TTL-1W：5 个器件；关键芯片 无 U 类芯片；网络 3.3V, 5V, GND, LoRa_RX, LoRa_TX, MD0, MD1 |
| `bridge-monitor-dc-buck-3` | DC-BUCK | label | 40 | U1(SS-12D00-G3)、U26(SS-12D00-G3)、U5(TPS5450DDA)、U23(TP5100)、U14(ADS1115IDGSR) | DC-BUCK：40 个器件；关键芯片 U1(SS-12D00-G3)、U26(SS-12D00-G3)、U5(TPS5450DDA)、U23(TP5100)、U14(ADS1115IDGSR)、U16(MT3608B)；网络 $1N15, $1N20, $1N210, $1N221, $1N226 |
| `bridge-monitor-dc12v1a-input` | DC12V1A-INPUT | label | 6 | U26(SS-12D00-G3) | DC12V1A-INPUT：6 个器件；关键芯片 U26(SS-12D00-G3)；网络 $1N210, $1N401, 12V, GND, IN |
| `bridge-monitor-lora-2` | LoRa预留 | label | 5 | - | LoRa预留：5 个器件；关键芯片 无 U 类芯片；网络 3.3V, 5V, GND, LoRa_RX, LoRa_TX, MD0, MD1 |
| `bridge-monitor-rs485-ttl-2` | RS485转TTL | label | 15 | U18(SP485EEN-L/TR) | RS485转TTL：15 个器件；关键芯片 U18(SP485EEN-L/TR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, 5V, A+, B-, GND, RS485_RX, RS485_TX |
| `bridge-monitor-rst` | RST | label | 28 | U17(ESP32-S3-WROOM-1U-N4)、U14(ADS1115IDGSR) | RST：28 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U14(ADS1115IDGSR)；网络 $1N286, $1N290, $1N305, 12V, 12V_EN, 3.3V, 5V, 8.4V, A0, A1, A2, A3 |
| `bridge-monitor-tvs-3` | TVS 防静电和浪涌 | label | 20 | U6(KF301-5.0-3P)、U18(SP485EEN-L/TR)、U16(MT3608B) | TVS 防静电和浪涌：20 个器件；关键芯片 U6(KF301-5.0-3P)、U18(SP485EEN-L/TR)、U16(MT3608B)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N305, $1N306, $1N309, +12V, 5V, A |
| `bridge-monitor-typec-otg-2` | TYPEC--OTG | label | 28 | U16(MT3608B)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U23(TP5100)、U14(ADS1115IDGSR) | TYPEC--OTG：28 个器件；关键芯片 U16(MT3608B)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U23(TP5100)、U14(ADS1115IDGSR)；网络 $1N15, $1N20, $1N221, $1N226, $1N26, $1N289, $1N29 |
| `bridge-monitor-uart0-2` | UART0 | label | 29 | U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR) | UART0：29 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N286, $1N305, 12V_EN, 3.3V, 5V, A+, B- |
| `bridge-monitor-c-5f2ab890` | 主控 | label | 18 | U17(ESP32-S3-WROOM-1U-N4)、U23(TP5100)、U16(MT3608B) | 主控：18 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U23(TP5100)、U16(MT3608B)；网络 $1N221, $1N226, $1N286, $1N289, $1N305, $1N306, $1N309, $1N330, $1N332, 12V_EN, 3 |
| `bridge-monitor-c-8ddd5a11` | 充电控制 | label | 40 | U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR)、U23(TP5100) | 充电控制：40 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U18(SP485EEN-L/TR)、U23(TP5100)；网络 $1N103, $1N104, $1N106, $1N109, $1N114, $1N221, $1N226, $1N286, $1N289, $ |
| `bridge-monitor-0-20ma-2` | 双路模拟量采集【0-20mA】 | label | 40 | U17(ESP32-S3-WROOM-1U-N4)、U23(TP5100)、U14(ADS1115IDGSR) | 双路模拟量采集【0-20mA】：40 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U23(TP5100)、U14(ADS1115IDGSR)；网络 $1N221, $1N226, $1N290, $1N330, $1N332, 12V, 12V_EN, 3.3V, 5V,  |
| `bridge-monitor-c-06278130` | 备用 | label | 40 | U17(ESP32-S3-WROOM-1U-N4)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U23(TP5100)、U14(ADS1115IDGSR) | 备用：40 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U23(TP5100)、U14(ADS1115IDGSR)、U16(MT3608B)；网络 $1N15, $1N20, $1N221, $1N226, $1 |
| `bridge-monitor-c-6880f86a` | 外设供电控制 | label | 29 | U17(ESP32-S3-WROOM-1U-N4)、U6(KF301-5.0-3P)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U16(MT3608B) | 外设供电控制：29 个器件；关键芯片 U17(ESP32-S3-WROOM-1U-N4)、U6(KF301-5.0-3P)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U16(MT3608B)；网络 $1N15, $1N20, $1N26, $1N286, $1N305, $1N3 |
| `bridge-monitor-c-8db22c15` | 姿态检测 | label | 18 | U14(ADS1115IDGSR)、U9(ICM-42688P-HXY) | 姿态检测：18 个器件；关键芯片 U14(ADS1115IDGSR)、U9(ICM-42688P-HXY)；网络 $1N290, 12V, 3.3V, 8.4V, A0, A1, A2, A3, BAT+, BATTER, GND, IIC_SCL |
| `bridge-monitor-c-032961f2` | 板载温湿度采集 | label | 4 | U11(SHT40-AD1B-R2)、U2(AMS1117-3.3V) | 板载温湿度采集：4 个器件；关键芯片 U11(SHT40-AD1B-R2)、U2(AMS1117-3.3V)；网络 $1N83, 3.3V, 5V, GND, IIC_SCL, IIC_SDA |
| `bridge-monitor-page-9c3b7a3b` | 桥梁监测主板图纸（整页） | page | 123 | U16(MT3608B)、U17(ESP32-S3-WROOM-1U-N4)、U9(ICM-42688P-HXY)、U14(ADS1115IDGSR)、U1(SS-12D00-G3) | 桥梁监测主板图纸：123 个器件，12 个芯片/模块，49 个离线网络；标签 备用, TYPEC--OTG, RST, UART0, A0--电池电压
A1--模拟量采集通道一
A2--模拟量采集通道二
A3--12V输入采集, 外设供电控制 |
| `bridge-monitor-boost` | 电池Boost电路 | label | 21 | U6(KF301-5.0-3P)、U17(ESP32-S3-WROOM-1U-N4)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U16(MT3608B) | 电池Boost电路：21 个器件；关键芯片 U6(KF301-5.0-3P)、U17(ESP32-S3-WROOM-1U-N4)、U1(SS-12D00-G3)、U5(TPS5450DDA)、U16(MT3608B)；网络 $1N15, $1N20, $1N26, $1N305, $1N306, $ |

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

