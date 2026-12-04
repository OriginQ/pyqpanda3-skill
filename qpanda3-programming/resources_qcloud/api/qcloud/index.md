---
tags: [qcloud, QCloud, 量子云, 本源量子云, 云服务, cloud_service, 真机, QPU, remote_execution]
summary: pyqpanda3.qcloud 独立知识域入口，覆盖认证、后端发现、云任务、结果、芯片标定和云端噪声模型
---

# qcloud 模块

`pyqpanda3.qcloud` 负责 OriginQ 云服务认证、后端发现、任务提交、任务状态、结果解析、芯片标定信息和云端噪声配置。

> **适用版本**：`pyqpanda3 0.5.0` 与 `0.5.1`。两个版本的主要差异见 [版本差异](version-differences.md)。真实云端网络调用仍需目标环境和有效凭据。

## 适用边界

本知识域用于直接调用 pyqpanda3 qcloud SDK 的请求，例如：

- 使用 `QCloudService` 打开云后端。
- 使用 `QCloudBackend` 向云端模拟器或真实 QPU 提交程序。
- 使用 `QCloudJob` 查询、取消或等待任务。
- 使用 `QCloudResult` 解析概率、计数、振幅、时序和原始字段。
- 使用芯片标定信息和 `QCloudOptions` 控制布局、映射、优化和指定比特块。

只要用户未明确选择 QCloud，或最终只要求一次性执行结果而不要求核心代码落盘，真机通道的默认选择是 MCP。完整选择规则见技能根目录的 `VARIANT_GUIDE.md`。

## 推荐工作流

1. 从环境变量读取 API key，不把凭据写入代码。
2. 调用 `backends()` 获取实时后端和可用状态，不硬编码设备 ID。
3. 明确目标是云模拟器还是真实 QPU。
4. 真实 QPU 任务先读取 `ChipInfo` 检查可用比特、拓扑、原生门和标定信息。
5. 构建并测量 `QProg`，按目标后端选择 `run()` 或 `run_instruction()`。
6. 通过 `QCloudJob` 查询状态或阻塞获取 `QCloudResult`。
7. 结果缺失时先检查服务端实际返回字段，再读取原始 JSON 排障。

## 主要类型

| 类型 | 作用 |
|------|------|
| [QCloudService](service.md#qcloudservice) | 认证、列出后端、打开后端。 |
| [QCloudBackend](service.md#qcloudbackend) | 提交程序、指令、层析任务或期望值任务。 |
| [QCloudOptions](service.md#qcloudoptions) | 控制映射、优化、修正、测点标签和指定比特块。 |
| [QCloudJob](job.md) | 查询、取消任务并获取结果。 |
| [QCloudResult](result.md) | 读取解析后的结果及可选原始服务字段。 |
| [QCloudNoiseModel](noise-model.md) | 配置 `full_amplitude` 云模拟器的噪声模型。 |
| [ChipInfo](service.md#chipinfo) | 查看芯片拓扑、时序和保真度元数据。 |
| [SingleQubitInfo](service.md#singlequbitinfo) | 单比特标定元数据。 |
| [DoubleQubitsInfo](service.md#doublequbitsinfo) | 双比特交互边保真度元数据。 |
| [BestQubitBlocks](service.md#bestqubitblocks) | 查询按质量排序的物理比特块。 |
| [0.5.0 / 0.5.1 版本差异](version-differences.md) | API key 域名、Options、失败任务和结果转换变化。 |

## 枚举

| 枚举 | 说明 |
|------|------|
| [JobStatus](enums.md#jobstatus) | 云任务生命周期状态。 |
| [DataFormat](enums.md#dataformat) | 线路导出数据格式。 |
| [DataBase](enums.md#database) | 计数结果的二进制或十六进制显示。 |
| [NOISE_MODEL](enums.md#noise_model) | 云端噪声模型类型。 |
| [LogLevel](enums.md#loglevel) | 日志详细级别。 |
| [LogOutput](enums.md#logoutput) | 控制台或文件日志输出。 |

## 版本注意事项

- 新代码统一从 `pyqpanda3.qcloud` 导入公开类型。
- `QCloudNoiseModel` 在 0.5.0/0.5.1 接受关键字构造；兼容 0.4.x 时使用位置参数。
- `chip_info()` 与 `chip_backend()` 只适用于真实 QPU，不适用于云模拟器。
- `QCloudJob.result()` 会阻塞到任务终止；0.5.1 的服务端失败通过 `JobStatus.FAILED` 和 `error_message()` 表示。
- 原始结果字段只有服务端实际返回时才存在，访问前先用字段成员判断。

## 相关资源

- [云服务基础](../../fundamentals/00_index.md)：认证、后端选择、任务生命周期。
- [qcloud 补充指南](../../supplements/00_index.md)：真机提交流程、核心代码落盘和排障。
