# 社区 Skill / 规则 / MCP 项目调研（第一版）

调研日期：2026-12-30。经本机 7897 代理下载 GitHub 仓库 zip 研读（仅本地 `.scratch/` 阅读，不复制第三方源码进本仓库）。
星标/热度为搜索页面显示值，仅供参考；许可证以各仓库为准。

## 1. 项目清单

| 项目 | 定位与规模 | 对本项目最有价值的点 |
| --- | --- | --- |
| [Mouren-Lee/jlceda-board-design](https://github.com/Mouren-Lee/jlceda-board-design) | 中低速嵌入式「原理图 + 2/4 层 PCB」全流程领域 Skill。`SKILL.md` 约 128 行 + 9 份 references + `rules/constraints.json` + 20+ 脚本 + 3 个离线回归案例 + CI；基线 V4.1.148（兼容 4.1.140/4.1.128），HALF_OFFLINE | ① 强制 HALF_OFFLINE 本地工程为唯一事实源；② 写前整目录备份（不能只备份 `.eprj3` 索引）、写后 `save()` + `stat` mtime/size + `isUnSaved===0` 核验；③ 离线求解 → 断言全 0 → 一次性注入 → **下一次独立 invoke 复检**；④ 禁用 `autoRouting`；⑤ `references/api-pitfalls.md` 48 条实测坑（`lib_Device.search` 必传分页；`sch_PrimitiveWire.create` 扁平四元数组；删父导线连带删 NetLabel；`sch_PrimitivePin.modify` 标 NC 必带原坐标；网表以 `getNetlistFile` + save 后新 invoke 为准；`format validate --lenient` 对待存量文件）；⑥ `importChanges` 在 4.1.148 移除 `force` 需版本分支；⑦ 伴生 Skill 分层（领域层 / 官方 CLI / 格式 / API 层）不硬依赖；⑧ 交付必须报可核验数字并标注未验证项 |
| [easyeda/easyeda-cli-skill](https://github.com/easyeda/easyeda-cli-skill) | 官方 CLI Skill（Apache-2.0），已存于 `reference/official-easyeda-cli-skill/` | 跨平台检测安装、`doctor`、会话管理、`invoke` 规则、`doc` 渐进查询、版次门槛表、Source API 落盘/画布屏障 |
| [easyeda/easyeda-eprj3-skill](https://github.com/easyeda/easyeda-eprj3-skill) | 官方离线 `.eprj3` 设计与构建 Skill（MIT）：`design.json` → `build.js --geometry/--plan/--report`，含 `recipe/`（ldo-3v3、buck-5v、i2c-sensor、crystal、button-debounce、divider 等电路配方）、`templates/`、本地 DRC / 网表比对 / 版面检查脚本 | ① **AI 决定布局与几何、脚本只负责写入与检查** 的分工；② `--geometry` 先读真实引脚/焊盘坐标再排版；③ 经客户端用 `sch_SourcePrimitiveComponent.add` 放置官方符号后，**需重新打开工程**才进入网表引擎；④ `pcb_Document.importChanges(schUuid, true)`（4.1.140）/ 无 force（4.1.148）；⑤ 无窗口桥接可用 `lceda-pro --owner` 隐藏托盘模式，避免 `open` 冷启动弹整套 GUI；⑥ 本地检查通过 ≠ 可投产，需客户端原生 DRC/网表/截图复核 |
| [easyeda/easyeda-format-skill](https://github.com/easyeda/easyeda-format-skill) | 官方格式生成 Skill（Apache-2.0）：14 个文档域的类型索引 → 文档层 → 图元层 → 示例 / JSON Schema 渐进加载；`validate.js`（ajv）+ 零依赖 `validate-source.js` 整文件校验；`valid:true` 才允许返回 | ① 渐进式上下文加载范式（与本项目 `lceda_doc` 一致）；② 生成后强制校验；③ 同名图元在不同文档语义不同（如 `LINE` 在 SCH 是导线、在 PCB 是走线），校验/写入要带文档类型；④ 关联图元随主图元一起推断生成 |
| [easyeda/easyeda-api-skill](https://github.com/easyeda/easyeda-api-skill) | 官方 API 参考 / 扩展开发 Skill（v2.x） | v2.x 不再包含旧 WebSocket Bridge；实时交互使用客户端原生 `lceda-pro --mcp stdio|http` 或官方 `run-api-gateway` 扩展；`guide/invoke-apis.md` 说明 invoke 通道与权限边界 |
| [easyeda/easyeda-pro-format-skill](https://github.com/easyeda/easyeda-pro-format-skill) | 官方格式 Skill 的另一个发布仓库（含中文/英文 skill 包与 schema） | 与上面 format-skill 同类，可作格式字段核对来源 |
| [easyeda/extension-dev-skill](https://github.com/easyeda/extension-dev-skill) | 官方扩展开发 Skill，`recipes/` 覆盖 DMT 工程/文档管理、导出 BOM/网表、库器件搜索、PCB 图元修改等 | 需要写 EDA 插件/扩展时的入口；其中的 DMT 调用示例可验证 `getProjectFile`/`importProjectByProjectFile` 用法 |
| [zhoushoujianwork/easyeda-agent](https://github.com/zhoushoujianwork/easyeda-agent) | 社区高热度项目（搜索页约 1.7k star，MIT）：Go CLI/daemon + EDA 连接器扩展 + stdio MCP（15 个领域工具：health/actions/schematic_read/check/plan/design_verify/workflow/pcb layout lint/tidy/autoroute/project transfer 等） | ① **按读/查/写分组的领域工具设计**，而不是一个万能 JS 执行口；② 变更前 `plan` 预检 + 变更后 `verify` 回读比对；③ 缺失网表/引脚数据时保持 unknown，不冒充通过；④ 写操作走工作流门禁、审计日志与人工确认；⑤ 明确不暴露任意 JS 调试面 |
| [VLab-Software/easyeda_mcp](https://github.com/VLab-Software/easyeda_mcp) | 社区独立开源 MCP 桥（MIT，npm `@vlabsoftware/easyeda-pro-mcp`，约 78 star，32 个工具）：Node/TS MCP Server + `.eext` 扩展桥，连接已打开的 EasyEDA Pro 工程 | ① 「live 工程」桥接模式：MCP ↔ 扩展 WebSocket，适合你正开着 GUI 的场景（我们的 CLI 会话在无登录/窗口时受限，可借鉴此路线）；② 电路断言式检查（上拉/去耦/USB-C CC 5.1k）；③ 变更 preview → 精确确认 → readback，支持一键撤销；④ 原生 DRC 规则管理与制造文件导出；⑤ 配套 HEA Agent Skills（`pcb-dfm-jlcpcb`、`power-tree-and-thermal`、`mcu-strapping-and-pinout`、`schematic-review-audit`） |
| [oaslananka/easyeda-mcp-pro](https://github.com/oaslananka/easyeda-mcp-pro) | MCP + 扩展桥 + Hosted Cloud（AGPL-3.0，仅作参考不复制代码） | `CDP_BRIDGE_NOTES.md`：可用 `--remote-debugging-port=9222` 通过 CDP 连接编辑器 renderer；写方法必须逐个验证不能猜；先只读映射再写 |

## 2. 可直接沉淀到本项目的结论（已同步进 rules / skill）

1. **本地工程一律 `open --path ... --mode half_offline`**：4.1.148 实测不带 `--mode` 时工程树可能不加载（`getAllSchematicsInfo()` 为空）；已在 `lceda_cli.py` 强制默认并加入工程树就绪等待。
2. **写前整目录备份 + 写后显式保存与磁盘核验**：写工具必须整目录复制 `.eprj3`（不能只备份索引文件），`save()` 后核对 mtime/size 与未保存状态。
3. **离线求解 → 断言 → 一次性注入 → 独立 invoke 复检**：避免边写边读旧缓存；DRC/网表复检放新 invoke。
4. **校验分档**：新建/改写文件用严格 `format validate`；存量历史文件用 `--lenient`（实测旧导出样例严格报 262 条 `SCHEMA_REQUIRED`，`--lenient` 降为 warning 且 `value.ok=true`）。
5. **网表可信来源**：`sch_ManufactureData.getNetlistFile("x","JLCEDA")`（save + 新 invoke 后）；`sch_Netlist.getNetlist` 保留兼容但已 deprecated。
6. **API 参数陷阱**：`lib_Device.search` 必传分页；画布写入用 `sch_Primitive*`（扁平四元导线、Pin NC 带坐标、保留 mirror）；Source 写入等 `waitForPersistReady` + `waitForAllDocsConsistent`；`importChanges` 需按 4.1.148 版本分支。
7. **工具设计**：读 / 查 / 写分组 + `plan`（预检）/ `apply`（写入）/ `verify`（回读）+ 精确确认；缺数据保持 unknown。
8. **桥接形态**：CLI + 官方 MCP 是默认通道；GUI 扩展桥（VLab 模式）或 CDP 可作为在线会话/无 CLI 场景的备选（列入路线图，不现在引入）。
9. **上下文与生成**：渐进式文档查询（搜关键词 → 类 → 方法；type-index → 图元 → schema），生成后必须 validated 才返回。

## 3. 与本项目的差异与避坑

- 上述项目多数覆盖 PCB 与全流程 Agent；本项目聚焦**原理图 + 经审核模块库 + `.eprj3` 数据资产**，不与它们重复造 PCB 布线器；可直接把 `jlceda-board-design` 与 `easyeda-eprj3-skill` 作为用户可按需叠加的伴生 Skill。
- `easyeda-agent` 依赖其 Go daemon、连接器扩展与「允许外部交互」；`easyeda_mcp` 依赖 `.eext` 扩展与 Node 20+；`easyeda-mcp-pro` 为 AGPL。本项目保持**零第三方依赖 stdio MCP**，不复制它们的代码，仅在规则/流程层吸收经验。
- `easyeda-eprj3-skill` 的 recipe（LDO/Buck/I2C 传感器/晶振/按键/分压）可作为后续模块库首批审核模块的对照参考，但模块入库仍以实测网表 + 原生 ERC 为准。

## 4. 后续跟进

- 采集准确 star/fork 数据（GitHub API 经代理限流，当前仅有搜索页/第三方站点近似值）。
- 研读 VLab HEA 四份硬件工程 Skill（DFM/电源树/引脚 Strapping/原理图审计）并提炼为校验规则。
- 需要 GUI 实时桥或云端账号导出时，评估「VLab 扩展桥」与「CDP 连接」两条路线，与现有 CLI/云端 .epro2 桥互补。
