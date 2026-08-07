# QCloudJob

`QCloudJob` 用于跟踪一个已提交的云任务。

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

任务失败时会抛出 `RuntimeError`。

!!! note "额外原始字段"

    pyqpanda3 0.4.0 源码绑定支持 `keys=` 或 `key=`。二者不能同时传入。
    常用字段包括 `mappingQprog`、`mappingQubit`、`probCount`、`convertQProg`、`srcQubits`、`targetCbits` 和 `measureQubits`。

## 示例

```python
from pyqpanda3.core import H, QProg, measure
from pyqpanda3.qcloud import JobStatus, QCloudService

service = QCloudService("your_api_key")
backend = service.backend("full_amplitude")

prog = QProg()
prog << H(0) << measure(0, 0)

job = backend.run(prog, shots=1000)
print(job.job_id())
print(job.status())

result = job.result(keys=["mappingQprog", "mappingQubit", "probCount"])
if job.status() == JobStatus.FINISHED:
    print(result.get_probs())
    print(result.mapping_qubit() if "mappingQubit" in result else "")
    print(result.timing_info())
```

示例输出形态：

```text
JOB_ID
JobStatus.QUEUING
{'0': 0.5, '1': 0.5}
{'totalTime': 1234, ...}
```

## 说明

- `query()` 返回任务当前元数据；`result()` 等待任务完成并返回最终结果。
- `keys` 可传字符串或字符串列表；`key` 是单字段便捷参数。调试完整服务端响应时仍可使用 `QCloudResult.origin_data()`。

## 另见

- [QCloudResult](result.md)
- [QCloudService 与 QCloudBackend](service.md)
