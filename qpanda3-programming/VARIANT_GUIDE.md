---
tags: [variant, mcp, qcloud, 真机, QPU, 通道选择, 核心代码, code_persistence]
summary: 指导 Agent 在 MCP 与 QCloud 真机通道之间选择；默认 MCP，显式 QCloud 或核心代码落盘时选 QCloud
---

# MCP 与 QCloud 应用场景指南

本指南是无 qcloud 扩展的基础版与 qcloud 版共用的真机通道决策入口，也是 Agent 处理泛化真机请求时必须先读取的根级说明。

> **版本范围**：qcloud 扩展覆盖 pyqpanda3 `0.5.0` 与 `0.5.1`，并以 `0.5.1` 为运行时验证基准。

## 两个版本

| 版本 | 资源范围 | 适用场景 |
|---|---|---|
| 基础版 | `resources/` | 本地模拟、算法开发、离线运行、不需要直接 QCloud SDK |
| qcloud 版 | `resources/` + `resources_qcloud/` | 在基础能力上增加 QCloud 认证、云后端、云任务、芯片元数据和云端噪声 |

基础版遇到明确 QCloud 请求时，应说明该安装不包含 qcloud 扩展。qcloud 版仍按需加载 qcloud 文档，不能默认把所有量子请求都变成云请求。

## 决策优先级

按以下顺序执行，前一项匹配后不再继续：

1. 用户明确指定 QCloud、`QCloudService`、`QCloudBackend`、`QCloudJob` 或 qcloud SDK：使用 QCloud。
2. 用户明确指定 MCP、`qpanda3_runtime_mcp` 或当前平台 MCP 工具：使用 MCP。
3. 用户要求核心量子代码作为最终交付物落盘：使用 QCloud。
4. 其它真机任务：默认使用 MCP。

如果用户同时给出相互冲突的执行通道要求，以后出现的明确指令为准；仍无法判断时再请用户确认。

## 默认使用 MCP

以下请求在未指定通道、也未要求核心代码落盘时使用 MCP：

- “把这个线路提交到真机并返回结果。”
- “在可用 QPU 上运行一次。”
- “查询当前真机后端并执行。”
- “保存运行日志或结果 JSON。”

MCP 流程必须：

1. 先确认当前平台是否能调用 MCP 工具。
2. 从工具列表实时发现工具名和参数。
3. 从服务端实时查询设备与后端。
4. 不硬编码历史设备 ID。
5. 只落盘日志、结果或辅助脚本时，不因此切换到 QCloud。

## 明确使用 QCloud

以下请求直接使用 QCloud，即使没有要求代码落盘：

- “使用 QCloudService 提交真机任务。”
- “通过 pyqpanda3.qcloud 查询芯片拓扑。”
- “使用 QCloudOptions 指定映射或优化。”
- “用 QCloudJob 查询任务并读取 QCloudResult。”

QCloud 版加载顺序：

1. `resources_qcloud/api/qcloud/index.md`
2. 相关的 fundamentals 或 supplements
3. 通用线路构建 API 只按需从 `resources/` 加载

选择 QCloud 后，不因凭据缺失或连接失败静默改用 MCP。凭据缺失时说明所需环境变量，或只生成待执行代码。

## 核心代码落盘

“核心代码落盘”指用户最终需要保留、运行、修改或纳入项目的量子主程序，通常同时包含：

- 线路定义。
- 后端选择和凭据读取。
- 真机提交入口。
- 状态与结果处理。

因此以下情况选择 QCloud：

- “把真机执行代码保存到项目。”
- “修改仓库中的主程序并接入真机。”
- “交付一个可以后续自行运行的 QPU 程序。”
- “不要把代码只放进临时工具调用，要保留核心实现。”

以下情况仍然只是辅助落盘，默认 MCP：

- 保存日志、JSON、报告或截图。
- 创建一个只用于本次 MCP 调用的临时脚本。
- 用户只要求执行结果，不要求保留量子程序核心实现。

“执行通道”和“代码交付形态”是两个维度。用户明确要求 MCP 且同时要求保存核心代码时，应使用 MCP 执行，并另外生成核心代码文件，不强制改为 QCloud。

## 真机与云模拟器

- 真机、QPU 和真实硬件请求才进入本指南。
- 普通 `CPUQVM()`、`GPUQVM()` 等本地模拟不属于真机通道。
- QCloud 版也支持云模拟器，但云模拟器不是真实 QPU。
- `chip_info()`、芯片拓扑、保真度和物理比特选择只适用于真实 QPU 后端。

## 安全与可靠性

- API key 只从环境变量读取。
- 不把凭据写入代码、日志、结果文件或对话。
- 后端、设备和工具名称必须实时查询。
- 不自动重试真实 QPU 任务。
- 不在 MCP 与 QCloud 之间静默降级。
- 不臆造 qcloud 方法；结果进制使用 `get_probs()` / `get_counts()` 的 `DataBase` 参数。
- 不把 `QCloudJob.cancel_task(task_id)` 的单个 `bool` 返回值当成元组解包。
- 任务失败时保留任务 ID 和错误类别，不泄露认证信息。
