---
tags: [qcloud, QCloudNoiseModel, 云噪声, NOISE_MODEL, full_amplitude, 噪声模型]
summary: QCloudNoiseModel 的构造、参数个数、读写方法和 full_amplitude 云模拟器限制
---

# QCloudNoiseModel

`QCloudNoiseModel` 表示用于云端量子模拟的噪声模型，包含噪声类型以及单量子比特门、双量子比特门参数。

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`。两版本均支持位置参数和关键字构造；需要兼容 0.4.x 时使用位置参数。

## 签名

```python
QCloudNoiseModel()
QCloudNoiseModel(NOISE_MODEL, list[float], list[float])
```

## 参数

| 参数 | 类型 | 默认值 | 描述 |
|-----------|------|---------|-------------|
| model | NOISE_MODEL | 必填 | 噪声模型类型 |
| single_p | list[float] | 必填 | 单量子比特门噪声参数 |
| double_p | list[float] | 必填 | 双量子比特门噪声参数 |

默认构造函数创建一个禁用的噪声模型（不施加噪声）。

## 后端与调用场景

以下表格以 `noise` 表示带单、双量子比特噪声参数的模型：

```python
noise = QCloudNoiseModel(
    model=NOISE_MODEL.DEPOLARIZING_KRAUS_OPERATOR,
    single_p=[0.001],
    double_p=[0.01],
)
```

| 后端 | 调用 | 用户可观察结果 |
|---|---|---|
| 真实 QPU | `backend.run(prog, shots=1000)` | 提交普通无噪 QPU 任务 |
| 真实 QPU | `backend.run(prog, shots=1000, model=QCloudNoiseModel())` | 调用成功，但任务不应用噪声 |
| 真实 QPU | `backend.run(prog, shots=1000, model=noise)` | 抛 `RuntimeError: Run with QCloudNoiseModel is only for Full_AMPLITUDE.`，不提交任务 |
| `full_amplitude` | `backend.run(prog, shots=1000)` | 执行无噪全振幅模拟 |
| `full_amplitude` | `backend.run(prog, shots=1000, model=QCloudNoiseModel())` | 执行无噪全振幅模拟 |
| `full_amplitude` | `backend.run(prog, shots=1000, model=noise)` | 执行带噪全振幅模拟 |
| `partial_amplitude` / `single_amplitude` | `backend.run(prog, shots=1000, model=noise)` | 抛 `RuntimeError: This function is only for Full_AMPLITUDE.`；应改用对应振幅接口 |

因此，需要云端噪声模拟时选择 `full_amplitude` 并传入带噪声参数的 `QCloudNoiseModel`。在真实 QPU 上省略 `model` 或传默认 `QCloudNoiseModel()` 只表示普通任务提交，不会给硬件任务增加模拟噪声。

## 参数指南

每种噪声模型类型的推荐参数个数：

| 模型 | `single_p` 长度 | `double_p` 长度 |
|-------|-----------------|-----------------|
| `DECOHERENCE_KRAUS_OPERATOR` | 3 个 | 3 个 |
| 其他所有模型 | 1 个 | 1 个 |

对于 `DECOHERENCE_KRAUS_OPERATOR`，三个参数通常分别表示
T1 弛豫时间、T2 退相干时间和门时间。客户端在构造时不会强制校验；
服务器可能会拒绝无效的配置。

## 方法

### get_noise_model

```python
get_noise_model() -> str
```

返回噪声模型类型的字符串表示。

<strong>返回值：</strong> 噪声模型名称字符串。

### get_single_params

```python
get_single_params() -> list[float]
```

返回单量子比特门噪声参数。

<strong>返回值：</strong> 单量子比特门的浮点数噪声参数列表。

### set_single_params

```python
set_single_params(single: list[float]) -> None
```

设置单量子比特门噪声参数。

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| single | list[float] | 单量子比特噪声参数 |

### get_double_params

```python
get_double_params() -> list[float]
```

返回双量子比特门噪声参数。

<strong>返回值：</strong> 双量子比特门的浮点数噪声参数列表。

### set_double_params

```python
set_double_params(double_p: list[float]) -> None
```

设置双量子比特门噪声参数。

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| double_p | list[float] | 双量子比特噪声参数 |

### is_enabled

```python
is_enabled() -> bool
```

检查噪声模型是否已启用（即单量子比特和双量子比特参数列表均非空）。

<strong>返回值：</strong> 如果两个参数列表均非空则返回 `True`，否则返回 `False`。

### print

```python
print() -> None
```

将噪声模型类型及其参数打印到标准输出。

## 运算符

| 运算符 | 描述 |
|----------|-------------|
| `==` | 比较两个 `QCloudNoiseModel` 对象是否相等 |
| `!=` | 比较两个 `QCloudNoiseModel` 对象是否不相等 |

## 示例

```python
import os

from pyqpanda3.qcloud import QCloudNoiseModel, NOISE_MODEL, QCloudService
from pyqpanda3.core import QProg, QCircuit, H, CNOT, measure

# Create a default (disabled) noise model
no_noise = QCloudNoiseModel()
print("Enabled:", no_noise.is_enabled())  # False

# Create a depolarizing noise model
noise = QCloudNoiseModel(
    model=NOISE_MODEL.DEPOLARIZING_KRAUS_OPERATOR,
    single_p=[0.001],
    double_p=[0.01],
)
print("Enabled:", noise.is_enabled())    # True
print("Model:", noise.get_noise_model()) # DEPOLARIZING_KRAUS_OPERATOR

# Run noisy simulation on the full_amplitude backend.
# Real QPU backends do not apply this cloud noise model.
service = QCloudService(os.environ["QPANDA_QCLOUD_API_KEY"])
backend = service.backend("full_amplitude")

prog = QProg()
circ = QCircuit(2)
circ << H(0) << CNOT(0, 1)
prog << circ << measure([0, 1], [0, 1])

job = backend.run(prog, shots=1000, model=noise)
result = job.result()
print(result.get_probs())

# Modify noise parameters
noise.set_single_params([0.002])
noise.set_double_params([0.02])
noise.print()
# Output:
# Noise Model: DEPOLARIZING_KRAUS_OPERATOR
# Single Qubit Noise Parameters: 0.002
# Double Qubit Noise Parameters: 0.02
```

`QCloudBackend.run` 传入云噪声时使用关键字 `model=`；不要混用 `pyqpanda3.core.NoiseModel` 的噪声对象，也不要把该关键字写成 `noise_model=`。


## 另见

- [NOISE_MODEL](enums.md#noise_model) -- 可用的噪声模型类型
- [QCloudService](service.md) -- 用于使用噪声模型运行的云服务和后端
