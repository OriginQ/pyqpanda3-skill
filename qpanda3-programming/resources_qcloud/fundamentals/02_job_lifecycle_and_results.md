---
tags: [qcloud, QCloudJob, QCloudResult, job_status, lifecycle, counts, probabilities, error_handling]
summary: QCloud 任务提交、状态轮询、阻塞结果、计数与概率解析及失败处理
---

# 云任务生命周期与结果

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`。两个版本在状态轮询、失败结果和进制读取上的差异见 [版本差异](../api/qcloud/version-differences.md)。

## 生命周期

`QCloudJob.status()` 当前公开状态为：

| 状态 | 含义 |
|---|---|
| `WAITING` | 等待处理 |
| `QUEUING` | 排队等待资源 |
| `COMPUTING` | 后端执行中 |
| `FINISHED` | 成功完成 |
| `FAILED` | 执行失败 |

当前枚举没有 `CANCELED`。取消操作返回布尔值，不保证产生新的取消状态枚举值。

## 提交与结果

```python
from pyqpanda3.core import H, QProg, measure
from pyqpanda3.qcloud import JobStatus

prog = QProg()
prog << H(0) << measure(0, 0)

job = backend.run(prog, shots=1000)
print(job.job_id())

result = job.result()
if result.job_status() == JobStatus.FAILED:
    print(result.error_message())
else:
    counts = result.get_counts()
    probs = result.get_probs()
```

`query()` 只取当前任务信息，不等待完成；`result()` 会等待 WAITING/QUEUING/COMPUTING 结束。交互式 Agent 不应在无法控制等待时长时反复无界阻塞，应优先用 `status()` 轮询并由调用方设置总超时。

0.5.1 遇到 FAILED、未知状态或非法响应时会结束等待并返回 `job_status() == JobStatus.FAILED` 的 `QCloudResult`。服务端任务失败应读取 `error_message()` 并停止消费计数和概率；不要仅依赖捕获异常判断任务是否失败。网络、认证和参数错误仍可能由调用层抛出异常。

## 计数与概率

- `get_counts()` 返回整数计数。
- `get_probs()` 返回概率。
- `get_counts_list()` 和 `get_probs_list()` 用于批量程序。
- `get_amplitudes()` 仅适用于产生振幅的任务。
- 不要把计数值直接当概率，也不要混用二进制和十六进制键。
- 0.5.1 可以在同一结果对象上交替读取 Binary/Hex，每次返回对应进制的键。0.5.0 在先后读取不同进制时，后一次返回的键可能受前一次调用影响；兼容时应只读取一次或使用独立结果对象。

## 原始字段

需要调试云端映射时，可以请求原始字段：

```python
result = job.result(keys=["mappingQprog", "mappingQubit", "probCount"])
if "mappingQubit" in result:
    print(result.mapping_qubit())
print(result.timing_info())
```

原始字段只在服务端实际返回时存在。完整响应使用 `origin_data()`，但可能包含大量任务元数据，应避免无筛选地写入用户可见输出。

## 失败处理

1. 区分本地参数错误、认证失败、后端不可用、任务失败和结果字段缺失。
2. 任务失败优先读取异常信息；需要时再调用查询接口获取服务端字段。
3. 不自动重试真实 QPU 任务，除非用户允许重复提交并承担重复排队/计费风险。
4. 不因为 QCloud 失败而静默切换到 MCP。
