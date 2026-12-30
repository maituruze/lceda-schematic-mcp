# 目录说明 / Directory Guide

仓库目录统一使用英文名，避免跨平台与工具链的中文路径问题。原中文规划文档归档在 `docs/planning/`（内容未改动）。

```text
LCEDA_MCP/
├── README.md                 英文主页（含参赛话题 #嘉立创EDA AI生态热身赛）
├── README.zh-CN.md           中文主页（与英文页互相切换）
├── LICENSE (Apache-2.0) / .gitignore / .gitattributes / .env.example / pyproject.toml
├── src/lceda_mcp/            MCP 服务源码
│   ├── config.py             路径约定、CLI 探测、.env 读取
│   ├── lceda_cli.py          lceda-pro CLI 封装（HALF_OFFLINE 强制、工程树就绪等待）
│   ├── mcp_core.py           零依赖 MCP stdio 核心（JSON-RPC 2.0 / 2025-06-18）
│   ├── eprj3.py              .eprj3 离线解析（器件/网络/TEXT 坐标/分区框）+ 最小工程生成
│   ├── epro2.py              .epro2 归档 → .eprj3 离线拆分（按引用筛选库文档）
│   ├── cloud_bridge.py       云端工程桥（已登录会话列工程、下载 .epro2 → .eprj3）
│   ├── catalog.py            项目库目录索引（项目/图页/器件/芯片/电路 + 网表补全 + 文档导出）
│   ├── elem_client.py        元器件库存系统（ELEM·库）AI 接口客户端（只读使用）
│   ├── server.py             MCP 工具注册表与全部领域工具
│   └── js/                   invoke JS 片段（info/netlist/drc/export_png）
├── library/                  数据资产（完整工程 + 目录索引，提交 git）
│   ├── projects/             <slug>/<slug>.eprj3 完整工程（原理图 + PCB）+ project.meta.json
│   │   ├── pipe-robot/       管道机器人（25 MB，6 原理图/10 图页/4 PCB）
│   │   ├── bridge-monitor/   桥梁路面检测（12 MB，3 原理图/3 PCB，含 SHT40/ESP32-S3）
│   │   └── voice-agent/      语音智能体样例（2 MB，ESP32-S3 + Type-C + AMS1117）
│   ├── index/                人读目录 <slug>.md + catalog.json（由 catalog_build 生成）
│   └── renders/             图页 PNG 渲染（export_page_png 输出）
├── dashboard/                测试上位机（Flask）：app.py + templates/index.html
├── skill/lceda-schematic-mcp/SKILL.md   Agent Skill（工作流、工具地图、红线、排障）
├── rules/agent-workflow.md   硬规则 R1-R19 + 已校准条目 + 待确认项
├── incoming/                 运行时候选收集（gitignored）：incoming/cloud/*.epro2 与转换工程
├── data/                     运行时数据（gitignored）：catalog.db、cache/netlists、exports、renders、tmp
├── cases/                    3 个可复现验收案例（待建）
├── tools/                    独立辅助脚本
│   ├── probe_env.py          探测 CLI/bridge/模式/会话与库存 API
│   ├── eprj3_report.py       离线输出 .eprj3 工程与器件清单
│   ├── cloud_sync.py         云端 status / list / export / convert(.epro2→.eprj3)
│   └── catalog_build.py      构建项目库目录索引（网表缓存 + SQLite + Markdown/JSON 目录）
├── tests/                    pytest 单元测试（eprj3 解析；旧 module_store 测试为遗留）
├── docs/
│   ├── directory-guide.md    本文件
│   ├── architecture.md       架构、数据流、catalog 设计与路线图
│   ├── cli-capability-report.md  CLI 能力实测（4.1.148 兼容、云端导出桥、器件库搜索/渲染 API）
│   ├── component-inventory-api.md 库存系统 AI 接口记录
│   ├── community-skill-survey.md  社区/官方 Skill 与 MCP 调研（第一版）
│   ├── reused-methods.md     可沿用工程方法（豆包会话 + SayHand 借鉴）
│   ├── drawing-route.md      下一话题绘制 ESP32-S3 温湿度的行动手册与验收标准
│   ├── project-calibration/  工程校准记录（pipe-robot-v1.md 等）
│   └── planning/             原始规划资料
├── reference/                官方 CLI skill、样例工程、原理图渲染图
├── projects/                 运行时生成/克隆工程（gitignored）
├── modules/                  【已废弃】旧“按页拆模块”方案产物（未删除，待确认清理；请勿使用）
└── .scratch/                 临时探测目录（gitignored）
```

## 命名与落盘约定

| 内容 | 约定 |
| --- | --- |
| 完整工程 | `library/projects/<slug>/<slug>.eprj3` + `project.meta.json`（来源 UUID、日期、说明、标签） |
| 目录索引 | `data/catalog.db`（可重建）+ `library/index/<slug>.md` + `library/index/catalog.json` |
| 网表缓存 | `data/cache/netlists/<slug>.json`（JLCEDA 原始网表，gitignored） |
| 图页渲染 | `library/renders/<slug>/<page>.png`；局部放大 → `data/renders/`（gitignored） |
| 云端收集 | `incoming/cloud/<name>.epro2` + `<name>/`（转换后完整 `.eprj3`，gitignored） |
| 新绘制/克隆工程 | `projects/<slug>/<slug>.eprj3`（gitignored） |

## 与原始文件的对应关系

| 原路径 | 现路径 |
| --- | --- |
| `设计文档V1` | `docs/planning/design-v1.md` |
| `解决要点.txt` | `docs/planning/key-points.txt` |
| `实现思路+最终功能.txt` | `docs/planning/implementation-and-goals.txt` |
| `关于比赛参考实例.txt` | `docs/planning/contest-references.txt` |
| `easyeda-cli-skill-main/` | `reference/official-easyeda-cli-skill/` |
| `4aa3ac.../` 与同名 zip | `reference/samples/voice_agent_eprj3/`（同时入库 `library/projects/voice-agent/`） |
| `PNG_管道机器人V1原理图_2026-12-25/` | `reference/renders/pipe_robot_v1/` |
