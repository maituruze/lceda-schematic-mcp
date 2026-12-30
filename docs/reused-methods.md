# 可沿用的工程方法（来自豆包分享会话）

来源：用户分享的豆包会话 https://www.doubao.com/thread/xiFySjurWmKRRRrjc （2026-12-30 读取，内容为对一套 GUI/Computer-Use Agent 的实现思路与优化方法总结）。
这些方法在「模型 + 工具 + 长任务」场景通用，下面逐条映射到 LCEDA MCP 的落地位置（已实现 / 计划中）。

## 1. 方法 → 落地映射

| 原始方法 | 核心思想 | 在本项目的落地 |
| --- | --- | --- |
| 流式响应执行（模型边输出边先动鼠标，信息完整后再点击） | 降低首步延迟、渐进执行 | 工具按原子能力拆分（放器件/连线/网表/ERC），每步可独立完成并返回结果；后续对长任务（批量重建模块）在 MCP 中发 progress 通知 |
| 视觉回放（查询某区域过去 20 秒的变化） | 解决两次采样间的「时间盲区」 | 计划 M2：工程变更历史（每次写入前快照整目录 + 记录记录级 diff + 指纹），提供「最近 N 步改了什么 / 回到某步」工具。当前 R15 的整目录备份是第一步 |
| 增量存储（64×64 像素块只存变化） | 只保存增量，缓存可控 | `.eprj3` 记录按其 `type/id/ticket` 天然是增量日志；后续工程快照/模块 diff 只存变化的记录与 SHA-256，不重复存整包 |
| 预约功能（一次输出携带点击操作 + 观察区域，变化附在下一次截图） | 合并请求、减少往返 | 写入类工具返回「观察包」：写入后的器件/网络计数、校验 summary、ERC 变化（如 `validate_source` 返回 problems、`export_netlist` 返回归约网表），调用方无需再发第二次查询 |
| 任务调度（可插队/排队；等待用户操作按 3/6/12 秒递增） | 避免空转与请求风暴 | 云端桥接等待用户登录已采用 3/6/12 秒退避轮询（`cloud_bridge.find_logged_in_session`）；`invoke` 对 `NEED_SESSION/SESSION_RELOADING/REQUEST_TIMEOUT` 退避重试；计划 M2 增加每工程写会话队列/互斥 |
| 记忆系统（偏好记忆 + 7 天任务记录；**作为工具按需查询**而非塞入上下文；两步写入防提示词注入） | 长期经验可控、可审计 | `rules/agent-workflow.md` 的校准清单 = 偏好记忆，按需读取而非全量注入；规则修订采用两步：Agent 只可提出候选（R17），经人工确认后才写入规则；后续提供 `recall_rules / propose_rule` 工具 |
| 优化：画面对比替代盲等（画面已变就停止等待） | 用状态变化替代固定等待 | 用 `waitForReady` / 轮询 `getAllSchematicsInfo` / `waitForAllDocsConsistent` / `getPersistState` 等状态判断替代 `sleep`；导出/校验文件用 checksum 对比避免重复导出 |
| 优化：冗余请求取先返回（针对长尾延迟） | 降低 P90 | **只读**查询（doc / 云端列表）可加本地缓存与并行去重；写操作绝不冗余发送；超时后按 `.executionState` 判断避免重复副作用 |
| 优化：窄目标放大再定位（点击命中率 70%→93%） | 目标过难时缩小范围重试 | 走错或结果异常时缩小范围排查：单页 DRC、单器件网表核对、`lceda_doc` 先搜类再查方法；不要整包重来 |
| 优化：针对模型差异适配上下文（减少并发带图请求） | 按模型能力裁剪上下文 | `lceda_doc` 渐进查询与结果截断（problems 只回前 N 条、netlist 默认可选是否带 nets）；对外提供 Skill 说明不同模型的使用方式 |

## 2. 已实现（本仓库当前代码）

- 3/6/12 秒退避等待云端登录（`src/lceda_mcp/cloud_bridge.py`）。
- `invoke` 瞬时错误退避重试与工程树就绪探测（`src/lceda_mcp/lceda_cli.py`）。
- 状态轮询替代固定 sleep（`js/netlist.js`、`js/drc.js`、`lceda_cli._wait_project_ready`）。
- 工具返回可直接复核的观察数据（`validate_source` 的 summary/problems、`export_netlist` 的器件/网络摘要、`run_erc` 的严重度统计）。

## 2.1 SayHand 项目借鉴（https://github.com/Lenfaa/SayHand，2026-12-30 研读）

SayHand（Rust，语音操作 Windows 的 GUI Agent）中与“Agent 截图查看”相关的细节：
- **点击前再核对一次画面**：目标周围一小块与截图时不同就不点、带新截图重新判断（`executor.rs`）；
- **精确点击**：点窄小目标前先局部放大再看一次（`crops.rs`）；
- **标注跟着内容移动**：滚动/变化后叠加标注需跟随（`track.rs`）。

映射到本项目：
- `export_page_png` 导出图页 PNG + `zoom_schematic_image` 裁剪放大局部并叠加坐标网格（相当于“放大确认”），
  已写入 R19：排版视觉核对必须“局部放大 → 判断 → 修改后再导出复核”，不得只看整页缩略图下结论；
- 校验失败/网表异常时同样“缩小范围”：只放大问题区块、只查单页 DRC / 单器件网络，再决定修改；
- 后续 M2：可在 PNG 上用 Pillow 叠加器件框/pin 点标注（类似 `annotate.rs`），辅助核对文字重叠与连线。

## 3. 计划中（M2/M3）

- 工程操作历史与回放：`snapshot` / `history` / `restore` 工具（整目录备份 + 记录级 diff + checksum）。
- 规则记忆两步写入：`propose_rule`（候选，不入规则文件）→ 人工 `confirm`。
- 写入前置 `plan` 与写后 `verify`（借鉴 easyeda-agent / easyeda_mcp 的 preview→confirm→readback）。
- 每工程写会话互斥与任务队列（避免同一工程并发写入）。
