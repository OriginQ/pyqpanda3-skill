---
tags: [qcloud, QCloudResult, 云结果, counts, probabilities, amplitudes, timing_info, origin_data]
summary: QCloudResult 的概率、计数、振幅、时序和原始云字段读取说明
---

# QCloudResult

`QCloudResult` 保存解析后的任务输出，以及云服务可选返回的原始字段。

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`。两个版本在进制读取和失败响应处理上的差异见 [版本差异](version-differences.md)。

## 签名

```python
QCloudResult(cloud_job_id: str, result_string: str)
```

实际使用中通常直接消费 `QCloudJob.query()` 或 `QCloudJob.result()` 返回的对象。

## 常规结果接口

| 方法 | 签名 | 说明 |
|------|------|------|
| `get_probs` | `get_probs(base: DataBase = DataBase.Binary) -> dict[str, float]` | 概率字典。 |
| `get_counts` | `get_counts(base: DataBase = DataBase.Binary) -> dict[str, int]` | 计数字典。 |
| `get_probs_list` | `get_probs_list(base: DataBase = DataBase.Binary) -> list[dict[str, float]]` | 批量概率输出。 |
| `get_counts_list` | `get_counts_list(base: DataBase = DataBase.Binary) -> list[dict[str, int]]` | 批量计数输出。 |
| `get_amplitudes` | `get_amplitudes() -> dict[str, complex]` | 振幅任务结果。 |
| `get_state_fidelity` | `get_state_fidelity() -> float` | 量子态层析保真度。 |
| `get_state_tomography_density` | `get_state_tomography_density() -> list[list[complex]]` | 量子态层析密度矩阵。 |
| `origin_data` | `origin_data() -> str` | 原始 JSON 结果字符串。 |
| `job_id` | `job_id() -> str` | 任务 id。 |
| `job_status` | `job_status() -> JobStatus` | 结果中带回的任务状态。 |
| `error_message` | `error_message() -> str` | 任务失败时的错误文本。 |

先读取 `job_status()`，再决定是否消费业务结果：

```python
from pyqpanda3.qcloud import JobStatus

if result.job_status() == JobStatus.FAILED:
    print(result.error_message())
else:
    print(result.get_counts())
```

## 原始字段访问

pyqpanda3 0.5.0/0.5.1 中，`QCloudResult` 既能返回完整原始 JSON，也能读取通过 `job.result(keys=...)` / `job.query(keys=...)` 请求到的原始字段。下表展示 QCloud JSON 字段名与 Python 访问方法的映射关系。

| QCloud JSON 字段 | Python 方法 | 说明 |
|-------------------|-------------|------|
| `convertQProg` | `instructions()` | 云端转换后的指令流。 |
| `qprog` | `qprog()` | 提交到云端的原始 QProg 数据。 |
| `mappingQprog` | `mapping_qprog()` | 服务端量子比特映射后的 QProg。 |
| `mappingQubit` | `mapping_qubit()` | 虚拟比特到物理比特的映射关系。 |
| `srcQubits` | `src_qubits()` | 任务中使用的源量子比特索引。 |
| `targetCbits` | `target_cbits()` | 目标经典比特索引。 |
| `measureQubits` | `measure_qubits()` | 执行测量的量子比特索引。 |
| `probCount` | `prob_count_raw()` | 后端返回的原始概率计数数据。 |

也可以使用字段名或 snake_case 别名做通用访问：

```python
"mappingQprog" in result
raw_mapping = result["mappingQprog"]
```

需要完整排障时，继续使用 `origin_data()` 获取服务端原始 JSON 字符串。

## timing_info

```python
timing_info() -> dict[str, str]
```

返回服务端结果中与时间相关的字段，例如 `startTime`、`totalTime`、`pulseTime`、`qpuRunTime`、`compileTime`、`queueTime`。

它不是固定结构。不同 QPU、模拟器和任务类型返回的键集合不同。

## 示例

```python
import os

from pyqpanda3.core import H, QProg, measure
from pyqpanda3.qcloud import DataBase, JobStatus, QCloudService

service = QCloudService(os.environ["QPANDA_QCLOUD_API_KEY"])
backend_name = os.environ["QPANDA_QCLOUD_BACKEND"]
if not service.backends().get(backend_name, False):
    raise RuntimeError(f"backend unavailable: {backend_name}")
backend = service.backend(backend_name)
prog = QProg()
prog << H(0) << measure(0, 0)
job = backend.run(prog, shots=1000)

result = job.result(keys=["mappingQprog", "mappingQubit", "probCount"])

if result.job_status() == JobStatus.FAILED:
    raise RuntimeError(result.error_message())

print(result.get_probs(base=DataBase.Binary))
print("mappingQprog" in result)
print(result.mapping_qubit() if "mappingQubit" in result else "")
print(result.timing_info())
print(result.origin_data()[:200])
```

示例输出形态：

```text
{'0': 0.501, '1': 0.499}
True
{"0": 1}
{'totalTime': '...', 'qpuRunTime': '...'}
{"success":true,"code":10000,...
```

## 说明

- 原始字段只有在服务端实际返回时才可读取。访问缺失字段时会抛出异常；先用 `"field" in result` 判断更稳妥。
- `timing_info()` 是动态提取的，不同 QPU、模拟器和层析任务返回的键集合可能不同。
- `get_counts()` 返回整数计数，`get_probs()` 返回概率；不要混用两种结果口径。
- `QCloudResult` **没有** `hex()` 或 `binary()` 方法。读取其他进制必须调用 `get_probs(base=DataBase.Hex)`、`get_counts(base=DataBase.Binary)` 或对应 list 方法。
- `pyqpanda3 0.5.1` 中，同一结果对象可先读取 Hex 再读取 Binary，两次都返回对应进制的键。
- `pyqpanda3 0.5.0` 中，同一结果对象先后读取不同进制时，后一次返回的键可能受前一次调用影响；需要兼容时，为不同进制使用独立结果对象，或只读取一次目标进制。

## 另见

- [QCloudJob](job.md)
- [QCloudService 与 QCloudBackend](service.md)
