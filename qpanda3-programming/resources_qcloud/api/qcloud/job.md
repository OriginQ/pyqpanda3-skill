---
tags: [qcloud, QCloudJob, 云任务, job_status, cancel, query, result]
summary: QCloudJob 的任务状态、查询、等待结果、取消和原始字段请求说明
---

# QCloudJob

`QCloudJob` 用于跟踪、取消一个已提交的云任务，并获取任务结果。

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`。0.5.1 中，失败任务和未知状态以 `JobStatus.FAILED` 结果返回；差异见 [版本差异](version-differences.md)。

## 签名

```python
QCloudJob(job_id: str)
```

大多数情况下你会从 `QCloudBackend.run()` 或 `run_instruction()` 拿到这个对象，而不是直接构造。

## 方法

### job_id

```python
job_id() -> str
```

返回云任务 id。

### status

```python
status() -> JobStatus
```

返回最新的任务生命周期状态。

### query

```python
query(keys: str | list[str] | None = None, key: str | None = None) -> QCloudResult
```

查询任务的最新元数据，不会等待最终执行完成。

### result

```python
result(keys: str | list[str] | None = None, key: str | None = None) -> QCloudResult
```

阻塞到任务完成后返回结果。

等待逻辑只对 `WAITING`、`QUEUING`、`COMPUTING` 继续查询。任务失败或收到不支持状态时结束等待。

0.5.1 中服务端任务失败通常返回 `job_status() == JobStatus.FAILED` 的 `QCloudResult`，应读取 `error_message()`。网络、认证和参数错误仍可能抛出异常。

!!! note "额外原始字段"

    pyqpanda3 0.5.0/0.5.1 支持 `keys=` 或 `key=`。二者不能同时传入。
    常用字段包括 `mappingQprog`、`mappingQubit`、`probCount`、`convertQProg`、`srcQubits`、`targetCbits` 和 `measureQubits`。

### cancel

```python
cancel() -> bool
```

请求取消当前任务。服务接受取消请求时返回 `True`；任务已无法取消时返回 `False`。

### cancel_task

```python
cancel_task(task_id: str) -> bool
```

按任务 ID 取消任务。调用前应已创建 `QCloudService`，使 SDK 具备云服务地址和认证信息。

> **返回类型必须是 bool**：`cancel_task(task_id)` 返回单个布尔值，**不是** `(bool, message)` 元组。不要写成 `ok, message = QCloudJob.cancel_task(...)`；`True` 表示云端接受取消请求，`False` 表示拒绝或当前不可取消。

## 示例

```python
import os

from pyqpanda3.core import H, QProg, measure
from pyqpanda3.qcloud import JobStatus, QCloudService

service = QCloudService(os.environ["QPANDA_QCLOUD_API_KEY"])
backend_name = os.environ["QPANDA_QCLOUD_BACKEND"]
if not service.backends().get(backend_name, False):
    raise RuntimeError(f"backend unavailable: {backend_name}")
backend = service.backend(backend_name)

prog = QProg()
prog << H(0) << measure(0, 0)

job = backend.run(prog, shots=1000)
print(job.job_id())
print(job.status())

result = job.result(keys=["mappingQprog", "mappingQubit", "probCount"])
if result.job_status() == JobStatus.FINISHED:
    print(result.get_counts())
    print(result.mapping_qubit() if "mappingQubit" in result else "")
    print(result.timing_info())
elif result.job_status() == JobStatus.FAILED:
    print(result.error_message())
```

示例输出形态：

```text
<cloud-job-id>
JobStatus.QUEUING
{'0': 501, '1': 499}
{'totalTime': 1234, ...}
```

## 说明

- `query()` 返回任务当前元数据；`result()` 等待任务完成并返回最终结果。
- `keys` 可传字符串或字符串列表；`key` 是单字段便捷参数。调试完整服务端响应时仍可使用 `QCloudResult.origin_data()`。
- `status()` 可能返回 `WAITING`、`QUEUING`、`COMPUTING`、`FINISHED` 或 `FAILED`；当前枚举没有 `CANCELED`。
- 0.5.1 将未知 `taskState`、缺失状态和非法服务端响应明确归为 `FAILED`，而不是继续在未完成状态中轮询。

## 另见

- [QCloudResult](result.md)
- [QCloudService 与 QCloudBackend](service.md)
