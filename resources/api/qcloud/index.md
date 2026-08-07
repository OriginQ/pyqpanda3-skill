# qcloud 模块

`pyqpanda3.qcloud` 覆盖远程执行、后端发现、标定元数据和云结果处理。

## 主要类型

| 类型 | 作用 |
|------|------|
| [QCloudService](service.md) | 认证并发现后端。 |
| [QCloudBackend](service.md#qcloudbackend) | 提交程序、指令、层析任务或期望值任务。 |
| [QCloudJob](job.md) | 跟踪任务状态并拉取结果。 |
| [QCloudResult](result.md) | 读取解析后的结果以及可选原始服务字段。 |
| [QCloudOptions](service.md) | 控制云端映射、优化、修正和自定义标志（service.md 的 `run()` 重载与说明节）。 |
| [QCloudNoiseModel](noise-model.md) | 配置含噪模拟执行。 |
| [ChipInfo](service.md#chipinfo) | 查看芯片拓扑、时序和保真度元数据。 |
| [SingleQubitInfo](service.md#singlequbitinfo) | 单比特标定元数据（ID、保真度、频率、T1/T2）。 |
| [DoubleQubitsInfo](service.md#doublequbitsinfo) | 双比特交互边保真度元数据。 |

## 0.4.0 工作流新增重点

- `QCloudJob.query()` / `QCloudJob.result()` 现在可通过 `keys=` 或 `key=` 请求额外原始字段。
- `QCloudResult` 新增 `mapping_qprog()`、`mapping_qubit()`、`src_qubits()`、`prob_count_raw()` 等原始字段接口。
- `QCloudBackend.chip_backend()` 提供了直达 `pyqpanda3.transpilation.ChipBackend` 的桥接。
- `best_qubit_blocks()` 现在同时可从 `QCloudService` 与 `QCloudBackend` 调用。

## 枚举

| 枚举 | 说明 |
|------|------|
| [JobStatus](enums.md#jobstatus) | 云任务生命周期状态。 |
| [DataFormat](enums.md#dataformat) | 线路导出数据格式。新代码不要再依赖内部的 `pyqpanda3.qcloud.qcloud` 导入路径。 |
| [DataBase](enums.md#database) | 结果态的二进制或十六进制显示。 |
| [NOISE_MODEL](enums.md#noise_model) | 云端噪声模型类型。 |
| [LogLevel](enums.md#loglevel) | 日志详细级别。 |
| [LogOutput](enums.md#logoutput) | 控制台或文件日志输出。 |

## 另见

- 云计算教程（参见 pyqpanda3 官方文档 tutorial）
- [pilot_service 模块](../pilot_service/index.md)
