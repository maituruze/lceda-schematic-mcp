# 元器件库存系统 AI 接口记录（ELEM·库）

已有系统：**ELEM·库 元器件库存管理系统（v1.0）**，部署在 `https://me.maitu.work`，为本项目提供“本地现有元器件”数据源，用于选型时优先复用库存器件。

## 鉴权与入口

- 接口基址：`https://me.maitu.work/api/ai`
- 鉴权：请求头 `X-AI-Code: <授权码>`，或查询参数 `?code=<授权码>`（兼容无法自定义请求头的 AI 工具）
- 授权码标签：`LCEDA_MCP`；授权码等价于账号身份（当前归属管理员 `admin`），**不得提交到版本库**。本仓库只把它写入被 `.gitignore` 忽略的本地 `.env`（`ELEM_API_CODE`），`.env.example` 为空占位。
- 测试地址（把授权码替换进去）：`https://me.maitu.work/api/ai/capabilities?code=<授权码>`
- 能力清单（每次先查最新清单）：`GET /api/ai/capabilities`
- 除清单内接口外，其余 `/api/` 接口不接受授权码（需要网页 JWT 登录）。

## 只读接口

| 方法 | 路径 | 参数 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/ai/capabilities` | – | 本能力清单（服务名、权限、读写接口定义） |
| GET | `/api/ai/stats` | – | 库存总量、品类数、预警与缺货统计 |
| GET | `/api/ai/parts` | `q`（型号/封装/分类/库位关键字）、`category`、`status`（`good/warn/bad`）、`limit`（1–500，默认 100） | 查询元器件列表 |
| GET | `/api/ai/bins` | – | 料盒概览（每盒元件种类、在库数、健康度） |
| GET | `/api/ai/bins/{料盒码}` | – | 单料盒详情与盒内元器件 |
| GET | `/api/ai/suppliers` | `q`（名称/商品类型/备注）、`type`（商品类型） | 查询供应商名录 |
| GET | `/api/ai/transactions` | `limit`（1–500）、`partKey`、`username` | 最近出入库流水 |

## 写入接口（默认不在 MCP 自动流程中调用）

所有写操作都会记入出入库流水，操作人为授权码所属账号。生成原理图时**不得自动调整库存**，如需写库必须由用户明确指令。

| 方法 | 路径 | 请求体 | 权限 |
| --- | --- | --- | --- |
| POST | `/api/ai/parts/{id}/adjust` | `{delta: 非 0 整数(正入负出), reason: 调整原因}` | 所有账号 |
| POST | `/api/ai/bins/assign` | `{code: 料盒码, partIds: [ID]}` | 所有账号 |
| POST | `/api/ai/bins/remove` | `{code: 料盒码, partIds: [ID]}` | 所有账号 |
| POST | `/api/ai/bins` | `{code: 必填, name?, note?}` | 所有账号 |
| POST | `/api/ai/suppliers` | `{name 必填, link 必填, productTypes 必填(逗号分隔), note?}` | 所有账号 |
| POST | `/api/ai/parts` | `{comment 必填(型号), footprint, category, location, note, price, stock, supplier}` | 仅管理员 |
| PUT | `/api/ai/parts/{id}` | 同上（编辑） | 仅管理员 |

禁止范围（清单原文）：用户管理/审批/角色调整/禁用账号；APK 上传/激活/删除/版本管理；库存快照创建与回溯、覆盖式导入、清空库存；归档/删除元器件、删除料盒；编辑/归档供应商（仅支持新增）；修改密码、换绑邮箱、管理他人授权码；导出全量数据、打印标签等前端功能。

## 在本项目中的落地

- 客户端实现：`src/lceda_mcp/elem_client.py`（仅用标准库 `urllib`，支持全部读写方法与 `X-AI-Code` 头鉴权）。
- 已暴露 MCP 工具：`search_inventory(q, category, status, limit)`、`inventory_stats()`、`inventory_bins()`。
- 选型工作流：原理图选型时先查本地库存（优先 `status=good`），再查 EDA 器件库（`eda.lib_Device.getByLcscIds/searchByProperties`）；库存型号、立创编号（`Supplier Part`）作为关联键。
- 调用注意：`q` 覆盖型号/封装/分类/库位；不区分大小写与否以服务端为准；返回结果量用 `limit` 控制，避免把整库灌进上下文。
