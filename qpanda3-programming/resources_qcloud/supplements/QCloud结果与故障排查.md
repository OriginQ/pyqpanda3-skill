---
tags: [qcloud, troubleshooting, 认证失败, backend_unavailable, QCloudResult, job_status, QPU]
summary: QCloud 认证、后端、真机专用接口、任务状态、结果计数和原始字段异常的排查顺序
---

# QCloud 结果与故障排查

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`；0.5.1 中，失败和未知状态以 `JobStatus.FAILED` 结果返回。

## 排查顺序

1. 确认用户确实选择了 QCloud，而不是默认 MCP。
2. 确认 API key 已通过环境变量提供，未写入代码或日志。
3. 调用 `backends()` 确认后端名称存在且可用。
4. 区分云模拟器和真实 QPU。
5. 确认调用方式与后端匹配：QPU 可使用 `options`，`full_amplitude` 可传入带噪声参数的 `model`，`partial_amplitude` 和 `single_amplitude` 使用对应振幅接口。
6. 检查任务状态和异常信息。
7. 最后才读取原始字段。

## `This function is only for real QPU backend`

原因：在云模拟器后端调用了 `chip_info()` 或 `chip_backend()`。

处理：

- 如果是真实 QPU 任务，先通过 `backends()` 选择当前真实 QPU。
- 如果只是云模拟，不要读取芯片拓扑或真实芯片后端。

## 后端不可用

`service.backend(name)` 可能因名称不存在或不可用而失败。

处理：

- 重新查询 `backends()`。
- 使用返回的真实名称。
- 不把 `WK_C180_2`、`origin_wukong` 等历史名称直接视为在线设备。

## 任务失败

`QCloudJob.result()` 遇到网络、认证或参数错误时可能抛出异常；服务端任务失败在 0.5.1 中通常返回 `JobStatus.FAILED` 的结果。

处理：

- 保留任务 ID。
- 优先读取异常信息，或检查 `result.job_status()` 和 `result.error_message()`。
- 需要时用 `query()` 或原始响应检查服务端错误字段。
- 未经用户确认，不对真实硬件任务自动重试。

## 结果字段缺失

原始字段只有请求且服务端返回时才存在：

```python
result = job.result(keys=["mappingQubit", "probCount"])
if "mappingQubit" in result:
    mapping = result.mapping_qubit()
```

不要直接假设 `mappingQubit`、`probCount` 或时间字段一定存在。

## 未知任务状态

0.5.1 将未知或缺失 `taskState` 归为 `FAILED`，并保留服务端错误详情，避免永久轮询。若代码依赖 0.5.0，不得假定未知状态会被安全处理；应在业务层对返回状态做白名单校验。

## 计数与概率混淆

- 概率：`get_probs()`。
- 计数：`get_counts()`。
- 多程序概率：`get_probs_list()`。
- 多程序计数：`get_counts_list()`。

总 shots 改变时计数会变化，概率应保持统计稳定但仍有采样误差。

0.5.1 可以在同一结果对象上交替读取 Binary/Hex，每次返回对应进制的键。0.5.0 在先后读取不同进制时，后一次返回的键可能受前一次调用影响；兼容时应固定一种格式或重新获取结果。
