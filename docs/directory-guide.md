# 目录说明 / Directory Guide

仓库内目录统一使用英文名，避免跨平台与工具链的中文路径问题。原中文规划文档已归档到 `docs/planning/`（内容未改动）。

```text
LCEDA_MCP/
├── README.md                 英文主页（含参赛话题 #嘉立创EDA AI生态热身赛）
├── README.zh-CN.md           中文主页（与英文页互相切换）
├── LICENSE                   Apache-2.0
├── .gitignore                忽略 .venv / .env / data 运行时文件 / projects / .scratch
├── .env.example              环境变量模板（不含密钥）
├── pyproject.toml            Python 包与入口 lceda-schematic-mcp
├── src/lceda_mcp/            MCP 服务源码
│   ├── config.py             路径约定、CLI 探测、.env 读取
│   ├── lceda_cli.py          lceda-pro CLI 封装（doctor/open/invoke/doc/validate，HALF_OFFLINE 强制与就绪等待）
│   ├── mcp_core.py           零依赖 MCP stdio 核心（JSON-RPC 2.0 / 协议 2025-06-18）
│   ├── eprj3.py              .eprj3 文件夹工程离线解析 + 最小工程/模块工程生成
│   ├── epro2.py              .epro2 归档离线拆分为 .eprj3（云端/网页导出入库用）
│   ├── cloud_bridge.py       云端工程桥接（登录会话探测、列表、下载 .epro2 → .eprj3）
│   ├── module_store.py       模块库 SQLite 索引 + modules/ 独立 .eprj3 模块落盘
│   ├── elem_client.py        元器件库存系统（ELEM·库）AI 接口客户端
│   ├── server.py             MCP 工具注册表与全部领域工具
│   └── js/                   invoke 用的 JS 片段（info.js / netlist.js / drc.js）
├── skill/lceda-schematic-mcp/
│   └── SKILL.md              Agent Skill：工具地图、标准流程、红线、排障
├── rules/
│   └── agent-workflow.md     Agent 工作流规则与待沉淀的校准清单
├── modules/                  标准化原理图模块库（每个模块 = 独立 .eprj3 工程 + module.json）
├── data/                     运行时数据（gitignored）：module_library.db、exports/、tmp/
├── cases/                    3 个可复现验收案例（case-01 / case-02 / case-03）
├── tools/                    独立辅助脚本（不依赖 MCP 运行）
│   ├── probe_env.py          探测 CLI 版本/bridge/模式/会话与库存 API
│   ├── eprj3_report.py       离线输出 .eprj3 工程与器件清单
│   └── cloud_sync.py         云端工程 status / list / export / convert(.epro2→.eprj3)
├── incoming/                 运行时收集目录（gitignored）：incoming/cloud/*.epro2 与转换后的 .eprj3
├── tests/                    pytest 单元测试（eprj3 解析、模块库）
├── docs/
│   ├── directory-guide.md    本文件
│   ├── cli-capability-report.md  CLI 能力实测报告（能做什么/不能做什么/4.1.148 兼容/云端导出桥）
│   ├── component-inventory-api.md 库存系统 AI 接口精简记录
│   ├── community-skill-survey.md 社区 Skill/规则/MCP 项目调研（第一版）
│   ├── reused-methods.md     可沿用的工程方法（豆包分享会话 → 本项目映射）
│   ├── architecture.md       架构、数据流与路线图
│   ├── project-calibration/  工程校准记录（本版：pipe-robot-v1.md，Agent 观察 + 待用户校准问题）
│   └── planning/             原始规划资料（design-v1 / key-points / implementation-and-goals / contest-references）
├── reference/
│   ├── official-easyeda-cli-skill/  官方 easyeda-cli-skill 原版（Apache-2.0，仅作参考）
│   ├── samples/voice_agent_eprj3/   样例 .eprj3 工程（语音智能体，含 43 器件）
│   └── renders/pipe_robot_v1/       历史原理图 PNG 渲染（管道机器人 V1）
├── projects/                 运行时生成的 .eprj3 工程目录（gitignored）
└── .scratch/                 临时探测目录（gitignored，验证后清理）
```

## 命名与落盘约定

| 内容 | 约定 |
| --- | --- |
| 模块资产（统一 .eprj3） | `modules/<category>/<module-id>/<module-id>.eprj3` + `sch/<原理图>/<图页>.esch2` + `<原理图>.ecfg` + `module.json`；`module-id = <category>-<slug>`；可直接用专业版打开审核 |
| 模块库索引 | `data/module_library.db`（SQLite，可由 `modules/` + 工具重建） |
| 网表 / 导出 | `data/exports/<project>_<timestamp>_netlist.json`（gitignored） |
| 云端工程收集 | `incoming/cloud/<name>.epro2`（原始归档）+ `incoming/cloud/<name>/`（转换后的 `.eprj3`，可直接被 `add_module_to_lib` 入库；gitignored） |
| 新建工程 | `projects/<slug>/<slug>.eprj3` + `sch/Schematic1/{Schematic1.ecfg, P1.esch2}` |
| 验收案例 | `cases/case-01-env-monitor/`、`case-02-industrial-gateway/`、`case-03-module-reuse/` |

## 与原始文件的对应关系

| 原路径 | 现路径 |
| --- | --- |
| `设计文档V1` | `docs/planning/design-v1.md` |
| `解决要点.txt` | `docs/planning/key-points.txt` |
| `实现思路+最终功能.txt` | `docs/planning/implementation-and-goals.txt` |
| `关于比赛参考实例.txt` | `docs/planning/contest-references.txt` |
| `easyeda-cli-skill-main/` | `reference/official-easyeda-cli-skill/` |
| `4aa3ac.../` 与同名 zip | `reference/samples/voice_agent_eprj3/`、`voice_agent_eprj3.zip` |
| `PNG_管道机器人V1原理图_2026-12-25/` | `reference/renders/pipe_robot_v1/` |
