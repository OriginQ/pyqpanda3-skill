# 模拟器 -- CPUQVM, GPUQVM, DensityMatrixSimulator, Stabilizer, PartialAmplitudeQVM, SingleAmplitudeQVM, MPSQVM, SparseHeisenbergSimulator

pyqpanda3 中量子线路模拟器的 API 参考。

## 0.5.0 精度、能力注册表与状态查询

> 适用版本：pyqpanda3 >= 0.5.0。0.4.1 没有 `precision` 关键字、能力注册表与 `simd` 子模块等本节接口。

### 模拟器精度 precision

自 0.5.0 起，CPU 系列模拟器在构造时接受 `precision="float32"` 或 `"float64"`（默认 `"float64"`）：

| 属性 | 类型 | 说明 |
|------|------|------|
| `precision` | `str` | 实例构造时的算术精度；只读。 |
| `supported_precisions` | `tuple[str, ...]` | 该模拟器类支持的精度；只读。 |

- 精度在**每个实例上不可变**，只能通过构造参数选择。
- `float32` 将状态内存占用减半，并在支持 SIMD 的主机上提升内核吞吐；`float64` 保持完整精度（默认）。
- `Stabilizer` 的精度为 `"exact"`（`supported_precisions == ("exact",)`），拒绝 `float32`/`float64`。
- CUDA 构建的 `GPUQVM` 支持 `float32`/`float64`；非 CUDA 构建仅注册 `float64` 且后端 `available=False`（构造抛 `BackendUnavailableError`）。

```python
from pyqpanda3.core import CPUQVM

qvm = CPUQVM(precision="float32")
print(qvm.precision, qvm.supported_precisions)   # float32 ('float32', 'float64')
qvm64 = CPUQVM()                                 # 默认 float64
print(qvm64.precision)                           # float64
```

> 示例状态：0.5.0 实测（来源：官方《精度与能力》文档示例）。

### simulator_capabilities(name=None)

```python
simulator_capabilities(name: str | None = None) -> SimulatorCapabilities | list[SimulatorCapabilities]
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | `str` | 模拟器类名（如 `"MPSQVM"`）。 |
| `supported_precisions` | `tuple[str, ...]` | 该类支持的精度。 |
| `default_precision` | `str` | 未指定 `precision` 时使用的精度。 |
| `available` | `bool` | 该后端在当前构建/主机上能否构造。 |
| `simd_domain` | `str` | 计算域：`StateVector`、`Density`、`Tensor`、`Amplitude`、`Sparse` 或 `NotApplicable`。 |

`available` 描述的是 **wheel 的构建方式与硬件是否存在**，不能简单理解为“主机现在一定能跑”：在驱动版本低于随包 CUDA 运行时的主机上，启用 CUDA 的构建仍可能报告 `available=True`，并在构造时抛出 CUDA 运行时自身的 `RuntimeError`。

```python
from pyqpanda3.core import simulator_capabilities

caps = simulator_capabilities("CPUQVM")
print(caps.name, tuple(caps.supported_precisions), caps.default_precision, caps.available, caps.simd_domain)
# CPUQVM ('float32', 'float64') float64 True StateVector
```

> 示例状态：0.5.0 实测（来源：官方《精度与能力》文档示例）。

### simd 子模块

```python
simd.capabilities() -> SIMDCapabilities
simd.active_backend() -> str
simd.set_preference(backend: str, strict: bool = False) -> None
```

- `simd.capabilities()` 返回不可变快照：`architecture`、`compiled_backends`、`available_backends`、`default_backend`、`active_backend`、`fallback_reason`。
- `simd.active_backend()` 返回当前生效的后端。
- `simd.set_preference(backend, strict=False)`：`backend` 取 `"auto"`/`"scalar"`/`"sse2"`/`"avx2"`/`"avx512"`/`"neon"`/`"sve"`/`"sve2"`（以编译与可用为准）；`strict=True` 时对不可用后端抛 `UnsupportedSIMDBackendError`，否则记录 `fallback_reason`。

```python
from pyqpanda3.core import simd

cap = simd.capabilities()
print(cap.architecture, list(cap.available_backends), cap.active_backend)
simd.set_preference("scalar")
print(simd.active_backend())
simd.set_preference("auto")
print(simd.active_backend())
```

> 示例状态：0.5.0 实测（来源：官方 v0.5.0 发布说明示例，输出随主机而定）。

### 精度相关异常

| 异常 | 基类 | 抛出时机 |
|------|------|----------|
| `InvalidPrecisionError` | `ValueError` | 精度字符串无法识别。 |
| `UnsupportedPrecisionError` | `ValueError` | 精度名合法但该后端不支持。 |
| `PrecisionConversionError` | `ValueError` | 请求的精度转换无法执行。 |
| `UnsupportedSIMDBackendError` | `RuntimeError` | `strict=True` 且请求的 SIMD 后端不可用。 |
| `BackendUnavailableError` | `RuntimeError` | 构造当前构建缺失的模拟器（如无 CUDA 的 `GPUQVM`）。 |

### 新增的状态/统计查询（0.5.0）

| 接口 | 后端 | 行为 |
|------|------|------|
| `current_state()` | CPUQVM | 返回 `init_state(...)` 设置的初态；`run()` 后返回 `(0,)` 空数组，再次 `init_state()` 恢复；run 后态请用 `result().get_state_vector()`。 |
| `current_state()` | MPSQVM | 返回最近一次 `run()` 产生的状态。 |
| `density_matrix_native()` | DensityMatrixSimulator | 原生 dtype 的密度矩阵；`density_matrix()` 仍为 `complex128`。 |
| `stats() -> MPSRunStats` | MPSQVM | `discarded_weight`、`max_bond_dimension_seen`。 |
| `stats() -> SingleAmplitudeStats` | SingleAmplitudeQVM | `cache_hit_count`、`cache_miss_count`、`peak_workspace_bytes`。 |

## 模拟器能力速查表

> 适用版本：pyqpanda3 >= 0.5.0（8 个后端；`available` 取本构建的注册表值）。

| 后端 | 支持精度 | 默认精度 | available（本构建示例） | simd_domain |
|------|----------|----------|--------------------------|-------------|
| CPUQVM | float32, float64 | float64 | True | StateVector |
| DensityMatrixSimulator | float32, float64 | float64 | True | Density |
| GPUQVM | float64（非 CUDA 构建）/ float32, float64（CUDA 构建） | float64 | False（无 CUDA 构建） | NotApplicable |
| MPSQVM | float32, float64 | float64 | True | Tensor |
| PartialAmplitudeQVM | float32, float64 | float64 | True | Amplitude |
| SingleAmplitudeQVM | float32, float64 | float64 | True | Amplitude |
| SparseHeisenbergSimulator | float32, float64 | float64 | True | Sparse |
| Stabilizer | exact | exact | True | NotApplicable |

> 上表 available 列对应官方 v0.5.0 发布说明中的无 CUDA 构建；其他构建（如启用 CUDA 的 wheel）中 GPUQVM 可为 True。
> 示例状态：0.5.0 实测（来源：官方《精度与能力》文档能力注册表示例）。

## 概述

pyqpanda3 提供以下 8 个模拟器后端用于执行量子程序（0.5.0 覆盖全部后端接口）：

| 模拟器 | 状态表示 | 噪声支持 | 适用场景 |
|-----------|---------------------|---------------|----------|
| **CPUQVM** | 态矢量 | 是 | 通用模拟 |
| **DensityMatrixSimulator** | 密度矩阵 | 是 | 混合态、部分迹、噪声分析 |
| **MPSQVM** | 矩阵乘积态 | 是 | 弱纠缠的大规模线路 |
| **PartialAmplitudeQVM** | 态矢量（部分） | 否 | 仅需特定振幅的大规模线路 |
| **SingleAmplitudeQVM** | 张量网络 | 否 | 大规模线路中查询单个振幅 |
| **SparseHeisenbergSimulator** | 海森堡绘景（稀疏） | 否 | 快速计算泡利哈密顿量期望值（非采样、无态矢量） |
| **Stabilizer** | 稳定器（Clifford） | 是 | 大规模 Clifford 线路，高效采样 |
| **GPUQVM** | 态矢量（GPU） | 是 | 使用 CUDA 的高性能模拟 |

---

## CPUQVM

基于 CPU 的态矢量量子模拟器。这是通用量子线路模拟的主要模拟器。它存储量子系统的完整态矢量，并支持通过 `NoiseModel` 进行含噪声模拟。

### 签名

```python
class CPUQVM:
    def __init__(precision: str = "float64") -> None
    def run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
    def result() -> QResult
    def init_state(state: numpy.ndarray[complex128]) -> None    # 无参调用恢复 |0...0>（0.4.x 起）
    def current_state() -> numpy.ndarray                        # 原生精度状态，0.5.0 新增
    @property precision: str                                    # 0.5.0
    @property supported_precisions: tuple[str, ...]             # 0.5.0
```

> **init_state 用法**：`state` 长度 `2^n` 中的 `n` 为后续 `run(prog)` 中 `prog` 声明/使用的量子比特数；需要以给定初态直接运行（不做额外态制备）时，用 `I` 等不改变初态的门声明比特（如 `QProg() << I(0) << I(1)`），不要用空 `QProg`。

### CPUQVM.__init__

```python
CPUQVM(precision: str = "float64") -> None
```

> 适用版本：pyqpanda3 >= 0.5.0（`precision` 关键字）；0.4.1 只能无参构造。

构造新的 CPUQVM 实例。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| precision | `str` | 算术精度：`"float32"` 或 `"float64"`（默认）。构造后不可变，可通过 `precision` 属性读回。非法值抛出 `InvalidPrecisionError`/`UnsupportedPrecisionError`（`ValueError` 子类）。 |

#### 返回

一个新的 `CPUQVM` 实例。完整的精度家族、能力注册表与 SIMD 诊断见本文顶部「0.5.0 精度、能力注册表与状态查询」与「模拟器能力速查表」。

### CPUQVM.run

```python
CPUQVM.run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
```

执行量子程序指定次数（shots）并将结果存储在内部。每次 shot 重新初始化状态并运行完整线路。如果程序中包含测量操作，结果将在所有 shot 中聚合。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 要执行的量子程序。 |
| shots | `int` | 重复执行的次数。测量结果在所有 shot 中聚合。 |
| model | `NoiseModel` | 执行期间应用的噪声模型。默认为理想（无噪声）模型。 |

#### 返回

无。结果存储在内部，通过 `result()` 获取。

### CPUQVM.result

```python
CPUQVM.result() -> QResult
```

获取最近一次 `run()` 调用的结果。

#### 参数

无。

#### 返回

包含测量计数、态矢量和概率数据的 `QResult` 对象。

#### 示例

运行 Bell 态线路并获取测量计数：

```python
from pyqpanda3.core import CPUQVM, QProg, H, CNOT, measure

# 构建 Bell 态程序
prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)

# 在 CPU 模拟器上运行
qvm = CPUQVM()
qvm.run(prog, shots=1000)
res = qvm.result()

# 打印测量计数
counts = res.get_counts()
print(counts)
# 示例输出: {'00': 503, '11': 497}
```

运行线路后获取态矢量：

```python
from pyqpanda3.core import CPUQVM, QProg, H, CNOT

prog = QProg()
prog << H(0) << CNOT(0, 1)

qvm = CPUQVM()
qvm.run(prog, shots=1)
res = qvm.result()

state = res.get_state_vector()
print(state)
# [0.707+0j, 0+0j, 0+0j, 0.707+0j]
```

使用去极化噪声模型运行：

```python
from pyqpanda3.core import (
    CPUQVM, QProg, H, CNOT, measure,
    NoiseModel, depolarizing_error, GateType
)

prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)

noise = NoiseModel()
noise.add_all_qubit_quantum_error(depolarizing_error(0.01), [GateType.CNOT])

qvm = CPUQVM()
qvm.run(prog, shots=1000, model=noise)
res = qvm.result()
print(res.get_counts())
```

### CPUQVM.current_state

```python
CPUQVM.current_state() -> numpy.ndarray
```

> 适用版本：pyqpanda3 >= 0.5.0。

以模拟器原生精度的 NumPy 数组返回 `init_state(...)` 设置的初态：`precision="float32"` 时为 `complex64`，`"float64"` 时为 `complex128`；不发生 dtype 转换。

**使用建议**：`current_state()` 用于查看 `init_state(...)` 设置的初态。未调用 `init_state(...)` 或调用 `run()` 之后，返回 shape `(0,)` 的空数组（dtype 仍按 precision）；再次 `init_state(...)` 可恢复。需要 `run()` 之后的态，请使用 `result().get_state_vector()`。

#### 参数

无。

#### 返回

形状为 `(2^n,)` 的 `numpy.ndarray`。

#### 示例

```python
import numpy as np
from pyqpanda3.core import CPUQVM, H, CNOT, QProg

qvm = CPUQVM(precision="float32")
print("fresh:", len(qvm.current_state()))          # 0（尚未 init_state）

qvm.init_state(np.array([0.5, 0.5, 0.5, 0.5], dtype=np.complex64))
print("after init_state:", qvm.current_state().dtype, qvm.current_state().shape)  # complex64 (4,)

qvm.run(QProg() << H(0) << CNOT(0, 1), 100)
print("after run:", len(qvm.current_state()))     # 0（run 后清空）
print("run state via result():", len(qvm.result().get_state_vector()))  # 4
```

> 示例状态：0.5.0 实测（来源：官方《精度与能力》文档示例）。

#### expval_hamiltonian

计算哈密顿量的期望值。

> **已弃用**: 推荐使用模块级函数 `expval_hamiltonian()`。

```python
expval_hamiltonian(prog: QProg, hamiltonian: Hamiltonian, shots: int = 1000, noise_model: NoiseModel = NoiseModel()) -> float
```

#### expval_pauli_operator

计算 Pauli 算符的期望值。

> **已弃用**: 推荐使用模块级函数 `expval_pauli_operator()`。

```python
expval_pauli_operator(prog: QProg, pauli_operator: PauliOperator, shots: int = 1000, noise_model: NoiseModel = NoiseModel()) -> float
```

#### 另见

- [QResult](measurement.md#qresult) -- 包含计数、态矢量和概率的结果对象
- [NoiseModel](noise.md#noisemodel) -- 噪声模型配置
- [QProg](circuit.md#qprog) -- 量子程序构建
- [expval_hamiltonian](expectation.md) -- 哈密顿量期望值全局函数

---

## DensityMatrixSimulator

基于密度矩阵的量子模拟器。与态矢量模拟器不同，此后端将量子态表示为密度矩阵，支持混合态、含噪声演化和部分迹计算。它原生支持所有噪声模型操作。

### 签名

```python
class DensityMatrixSimulator:
    def __init__(precision: str = "float64") -> None                 # precision 为 0.5.0 新增
    def run(prog: QProg, model: NoiseModel = NoiseModel()) -> None
    def state_prob(index: int) -> float
    def state_prob(index: str) -> float
    def state_probs() -> list[float]
    def state_probs(qubits: list[int]) -> list[float]
    def state_probs(bin_indices: list[str]) -> list[float]
    def density_matrix() -> numpy.ndarray[complex128]
    def density_matrix_native() -> numpy.ndarray                    # 原生 dtype，0.5.0 新增
    def reduced_density_matrix(qubits: list[int]) -> numpy.ndarray[complex128]
    @property precision: str                                        # 0.5.0
    @property supported_precisions: tuple[str, ...]                 # 0.5.0
```

### DensityMatrixSimulator.__init__

```python
DensityMatrixSimulator(precision: str = "float64") -> None
```

> 适用版本：pyqpanda3 >= 0.5.0（`precision` 关键字）。

构造新的 DensityMatrixSimulator 实例。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| precision | `str` | 算术精度：`"float32"` 或 `"float64"`（默认）。构造后不可变；`float32` 时内部密度矩阵以 `complex64` 存储，内存占用约减半。 |

#### 返回

一个新的 `DensityMatrixSimulator` 实例。

### DensityMatrixSimulator.run

```python
DensityMatrixSimulator.run(prog: QProg, model: NoiseModel = NoiseModel()) -> None
```

使用可选噪声模型执行量子程序，相应地演化密度矩阵。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 要执行的量子程序。 |
| model | `NoiseModel` | 执行期间应用的噪声模型。默认为理想（无噪声）模型。 |

#### 返回

无。密度矩阵在内部更新。

### DensityMatrixSimulator.state_prob（按索引）

```python
DensityMatrixSimulator.state_prob(index: int) -> float
```

返回给定整数索引处的计算基态概率。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| index | `int` | 计算基态的整数索引。 |

#### 返回

指定状态的概率（float）。

### DensityMatrixSimulator.state_prob（按二进制字符串）

```python
DensityMatrixSimulator.state_prob(index: str) -> float
```

返回由给定二进制字符串标识的计算基态的概率。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| index | `str` | 基态的二进制字符串表示（例如 `"01"`）。 |

#### 返回

指定状态的概率（float）。

### DensityMatrixSimulator.state_probs（所有状态）

```python
DensityMatrixSimulator.state_probs() -> list[float]
```

返回所有可能计算基态的概率。

#### 参数

无。

#### 返回

每个计算基态的概率列表。

### DensityMatrixSimulator.state_probs（指定量子比特）

```python
DensityMatrixSimulator.state_probs(qubits: list[int]) -> list[float]
```

返回指定量子比特子集的边际概率分布。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要计算概率的量子比特索引。 |

#### 返回

指定量子比特的概率列表。

### DensityMatrixSimulator.state_probs（按二进制字符串）

```python
DensityMatrixSimulator.state_probs(bin_indices: list[str]) -> list[float]
```

返回由二进制字符串列表指定的状态的概率。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| bin_indices | `list[str]` | 基态的二进制字符串表示列表。 |

#### 返回

与给定状态对应的概率列表。

### DensityMatrixSimulator.density_matrix

```python
DensityMatrixSimulator.density_matrix() -> matrixXcd
```

返回当前量子态的完整密度矩阵。

#### 参数

无。

#### 返回

表示密度矩阵的复值矩阵（`matrixXcd`）。

### DensityMatrixSimulator.density_matrix_native

```python
DensityMatrixSimulator.density_matrix_native() -> numpy.ndarray
```

> 适用版本：pyqpanda3 >= 0.5.0。

以模拟器原生 dtype（`float32` 对应 `complex64`，`float64` 对应 `complex128`）返回密度矩阵；`density_matrix()` 恒返回 `complex128`。需要原生 dtype 向下游传递时使用本方法。

#### 返回

形状为 `(2^n, 2^n)` 的 `numpy.ndarray`。

#### 示例

```python
from pyqpanda3.core import DensityMatrixSimulator, QProg, H

sim = DensityMatrixSimulator(precision="float32")
sim.run(QProg() << H(0))
rho = sim.density_matrix_native()
print(rho.dtype, rho.shape)          # complex64 (2, 2)
print(sim.density_matrix().dtype)    # complex128
```

> 示例状态：待实测（本机未安装 0.5.0 环境）。

### DensityMatrixSimulator.reduced_density_matrix

```python
DensityMatrixSimulator.reduced_density_matrix(qubits: list[int]) -> matrixXcd
```

返回通过对不在指定列表中的所有量子比特求迹获得的约化密度矩阵。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要保留的量子比特索引。所有其他量子比特被求迹。 |

#### 返回

表示指定量子比特的约化密度矩阵的复值矩阵（`matrixXcd`）。

#### 示例

计算 Bell 态的密度矩阵并对一个量子比特求迹：

```python
from pyqpanda3.core import DensityMatrixSimulator, QProg, H, CNOT

prog = QProg()
prog << H(0) << CNOT(0, 1)

sim = DensityMatrixSimulator()
sim.run(prog)

# 完整密度矩阵
rho = sim.density_matrix()
print(rho)

# 量子比特 0 的约化密度矩阵（对量子比特 1 求迹）
rho_0 = sim.reduced_density_matrix([0])
print(rho_0)
# 期望值：最大混合态 [[0.5, 0], [0, 0.5]]

# 状态 |00> 的概率
p_00 = sim.state_prob(0)
print(f"P(|00>) = {p_00}")

# 通过二进制字符串获取概率
p_11 = sim.state_prob("11")
print(f"P(|11>) = {p_11}")

# 所有状态概率
probs = sim.state_probs()
print(probs)
# [0.5, 0.0, 0.0, 0.5]
```

使用振幅阻尼噪声模拟：

```python
from pyqpanda3.core import (
    DensityMatrixSimulator, QProg, H, GateType,
    NoiseModel, amplitude_damping_error
)

prog = QProg()
prog << H(0)

noise = NoiseModel()
noise.add_all_qubit_quantum_error(amplitude_damping_error(0.1), GateType.H)

sim = DensityMatrixSimulator()
sim.run(prog, model=noise)

rho = sim.density_matrix()
print(rho)
```

#### 另见

- [CPUQVM](#cpuqvm) -- 态矢量模拟器
- [NoiseModel](noise.md#noisemodel) -- 噪声模型配置
- [QProg](circuit.md#qprog) -- 量子程序构建

---

## MPSQVM

矩阵乘积态（Matrix Product State）量子模拟器。`MPSQVM` 用 MPS 后端运行量子程序，对纠缠较弱的线路在比特数较大时仍能保持较低内存占用；运行后通过 `result()` 取测量结果。

> 适用版本：pyqpanda3 >= 0.5.0（本节 `precision`、`truncation_atol`/`max_bond_dimension`、`current_state()`、`stats()` 为 0.5.0 新增；`run()`/`result()` 自 0.4.1 可用）。

### 签名

```python
class MPSQVM:
    def __init__(precision: str = "float64", truncation_atol: float | None = None, max_bond_dimension: int | None = None) -> None
    def run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
    def result() -> QResult
    def stats() -> MPSRunStats
    def current_state() -> numpy.ndarray
    @property precision: str
    @property supported_precisions: tuple[str, ...]
```

### MPSQVM.__init__

```python
MPSQVM(precision: str = "float64", truncation_atol: float | None = None, max_bond_dimension: int | None = None) -> None
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `precision` | `str` | `"float32"` 或 `"float64"`（默认）。 |
| `truncation_atol` | `float` 或 `None` | 每次 SVD 后低于该权重的奇异值被丢弃。默认依精度而定：`float32` 为 `1e-6`，`float64` 为 `1e-12`。 |
| `max_bond_dimension` | `int` 或 `None` | 截断后保留键维的硬上限；`None` 表示仅按容差驱动截断。 |

> 说明：MPSQVM 的 C++ `init_state` 未在 Python 绑定中暴露；需要设置初态时请使用 `CPUQVM.init_state` 或补充文档中的其他方案。

### MPSQVM.stats

```python
MPSQVM.stats() -> MPSRunStats
```

返回只读记录 `MPSRunStats`，描述 SVD 截断的实际行为：

| 字段 | 类型 | 说明 |
|------|------|------|
| `discarded_weight` | `float` | 截断至今丢弃的总概率权重。 |
| `max_bond_dimension_seen` | `int` | 至今物化过的最大键维。 |

### MPSQVM.current_state

```python
MPSQVM.current_state() -> numpy.ndarray
```

以模拟器原生精度（`"float32"` 为 `complex64`，`"float64"` 为 `complex128`）返回 `run()` 之后的态矢量为稠密矢量。与 `CPUQVM.current_state()`（返回 `init_state` 初态，run 后为空数组）不同，**MPSQVM 的此方法由 `run()` 填充**；量子比特数很大时建议改用 `result()` 获取测量结果。

### MPSQVM.run

```python
MPSQVM.run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
```

在 MPS 后端上运行量子程序。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `prog` | `QProg` | 需要运行的量子程序。 |
| `shots` | `int` | 采样次数。 |
| `model` | `NoiseModel` | 可选的噪声模型，默认为无噪声。 |

### MPSQVM.result

```python
MPSQVM.result() -> QResult
```

返回上次 `run()` 的测量结果；返回的 `QResult` 方法与 [CPUQVM](#cpuqvm) 一致。

### 示例

未截断与截断两种运行方式（含 `MPSRunStats` 统计）：

```python
import numpy as np
from pyqpanda3.core import MPSQVM, QProg, RY, CZ

rng = np.random.default_rng(7)
prog = QProg()
for q in range(6):
    prog << RY(q, rng.uniform(0, np.pi))
for layer in range(4):
    pairs = [(0, 1), (2, 3), (4, 5)] if layer % 2 == 0 else [(1, 2), (3, 4)]
    for a, b in pairs:
        prog << CZ(a, b) << RY(a, rng.uniform(0, np.pi)) << RY(b, rng.uniform(0, np.pi))

capped = MPSQVM(precision="float64", max_bond_dimension=2)
capped.run(prog, 1)
print(capped.stats().discarded_weight, capped.stats().max_bond_dimension_seen)

exact = MPSQVM()
exact.run(prog, 1)
print(exact.stats().discarded_weight, exact.stats().max_bond_dimension_seen)
```

> 示例状态：0.5.0 实测（来源：官方 v0.5.0 发布说明示例；输出为高精度数值，随环境可微调）。

#### 另见

- [CPUQVM](#cpuqvm) -- 通用态矢量模拟器，`QResult` 方法参考
- [QProg](circuit.md#qprog) -- 量子程序构建

---

## PartialAmplitudeQVM

部分振幅模拟器。此后端专为大规模量子线路设计，由于内存限制，计算完整态矢量是不可行的。它不返回完整态矢量，而是计算由二进制字符串指定的特定计算基态的振幅。

### 签名

```python
class PartialAmplitudeQVM:
    def __init__(precision: str = "float64") -> None
    def run(prog: QProg) -> None
    def get_state_vector(amplitudes: list[str]) -> numpy.ndarray
```

> 适用版本：pyqpanda3 >= 0.5.0（`precision`、ndarray 返回与二进制入参；0.4.1 为 `list[complex]`/十进制）；`init_state` 与 `current_state()` 仍未暴露（0.5.0 仅 CPUQVM/MPSQVM 提供 `current_state()`）。

### PartialAmplitudeQVM.__init__

```python
PartialAmplitudeQVM() -> None
```

构造新的 PartialAmplitudeQVM 实例。

#### 参数

无。

#### 返回

一个新的 `PartialAmplitudeQVM` 实例。

### PartialAmplitudeQVM.run

```python
PartialAmplitudeQVM.run(prog: QProg) -> None
```

执行量子程序并准备模拟器进行部分振幅查询。注意：此模拟器不接受 `shots` 参数——它执行单次态矢量演化。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 要执行的量子程序。 |

#### 返回

无。

### PartialAmplitudeQVM.get_state_vector

```python
PartialAmplitudeQVM.get_state_vector(amplitudes: list[str]) -> numpy.ndarray
```

获取指定计算基态的复数振幅。

> 适用版本：pyqpanda3 >= 0.5.0（入参为二进制基态串、返回 ndarray；0.4.1 为十进制入参、`list[complex]`）

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| amplitudes | `list[str]` | **二进制基态字符串列表**，每个字符串只含 `0/1`（例如 `["00", "11"]`）；按无符号二进制数解析（允许前导零，不强制长度等于比特数）；非 `0/1` 字符或数值 ≥ 2ⁿ 时抛 `RuntimeError` |

#### 返回

`numpy.ndarray`，按入参顺序排列；dtype 随 `precision`（float64→complex128，float32→complex64），每个元素是对应基态的振幅。

#### 示例

从 Bell 态获取特定振幅：

```python
from pyqpanda3.core import PartialAmplitudeQVM, QProg, H, CNOT

prog = QProg()
prog << H(0) << CNOT(0, 1)

qvm = PartialAmplitudeQVM()
qvm.run(prog)
# 获取 |00> 和 |11> 的振幅
amps = qvm.get_state_vector(["00", "11"])
print(amps)
# [0.70710678+0.j 0.70710678+0.j]

# 获取 |01> 的振幅
amp_01 = qvm.get_state_vector(["01"])
print(amp_01)
# [0.+0.j]
```

#### 另见

- [CPUQVM](#cpuqvm) -- 完整态矢量模拟器
- [QProg](circuit.md#qprog) -- 量子程序构建

---

## SingleAmplitudeQVM

单振幅模拟器。此后端基于张量网络，在不存储完整态矢量的情况下计算指定计算基态的振幅，适合大规模线路中只查询少数振幅的场景。

> 适用版本：pyqpanda3 >= 0.5.0（本节 `precision` 与 `stats()` 为 0.5.0 新增；`pmeasure_*` 自 0.4.0 可用）。

### 签名

```python
class SingleAmplitudeQVM:
    def __init__(precision: str = "float64") -> None
    def run(prog: QProg, max_rank: int = 30) -> None
    def pmeasure_bin_index(index: str) -> complex
    def pmeasure_dec_index(index: str) -> complex
    def PMeasure_bin_index(index: str) -> complex
    def PMeasure_dec_index(index: str) -> complex
    def stats() -> SingleAmplitudeStats
    @property precision: str
    @property supported_precisions: tuple[str, ...]
```

### SingleAmplitudeQVM.__init__

```python
SingleAmplitudeQVM(precision: str = "float64") -> None
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| precision | `str` | `"float32"` 或 `"float64"`（默认），构造后不可变。 |

### SingleAmplitudeQVM.run

```python
SingleAmplitudeQVM.run(prog: QProg, max_rank: int = 30) -> None
```

使用张量网络方法执行量子程序，构建内部张量网络表示供后续振幅查询。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `prog` | `QProg` | 要执行的量子程序。 |
| `max_rank` | `int` | 局部张量收缩允许的最大张量秩；默认 30，更大线路可调高。 |

### SingleAmplitudeQVM.pmeasure_bin_index

```python
SingleAmplitudeQVM.pmeasure_bin_index(index: str) -> complex
```

按二进制基态索引返回单个振幅（NumPy 复数标量；官方签名 `-> complex`）。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| index | `str` | 二进制基态索引字符串，长度必须与量子比特数匹配（如 `"0101"`）。 |

异常：`index` 含非 0/1 字符或长度与程序比特数不匹配时抛 `RuntimeError`。

### SingleAmplitudeQVM.pmeasure_dec_index

```python
SingleAmplitudeQVM.pmeasure_dec_index(index: str) -> complex
```

按十进制基态索引返回单个振幅（NumPy 复数标量；官方签名 `-> complex`）。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| index | `str` | 十进制基态索引字符串（如 `"0"`、`"3"`）。 |

异常：索引越界时抛 `RuntimeError`。

### SingleAmplitudeQVM.PMeasure_bin_index / PMeasure_dec_index

这两个方法是 `pmeasure_bin_index` 与 `pmeasure_dec_index` 的 CamelCase 别名，功能完全等同。

### SingleAmplitudeQVM.stats

```python
SingleAmplitudeQVM.stats() -> SingleAmplitudeStats
```

返回只读记录 `SingleAmplitudeStats`，描述最近一次运行的振幅求值工作区行为：

| 字段 | 类型 | 说明 |
|------|------|------|
| `cache_hit_count` | `int` | 缓存命中次数。 |
| `cache_miss_count` | `int` | 缓存未命中次数。 |
| `peak_workspace_bytes` | `int` | 工作区峰值字节数。 |

### 示例

对 Bell 态查询特定振幅：

```python
from pyqpanda3.core import SingleAmplitudeQVM, QProg, H, CNOT

prog = QProg()
prog << H(0) << CNOT(0, 1)

qvm = SingleAmplitudeQVM()
qvm.run(prog)
print(qvm.pmeasure_bin_index("00"))   # (0.7071067811865476+0j)
print(qvm.pmeasure_bin_index("11"))   # (0.7071067811865476+0j)
print(qvm.pmeasure_bin_index("01"))   # 0j
```

> 示例状态：0.5.0 实测（来源：官方 v0.5.0 文档示例）。

#### 另见

- [PartialAmplitudeQVM](#partialamplitudeqvm) -- 功能相似的批量振幅查询模拟器
- [CPUQVM](#cpuqvm) -- 完整态矢量模拟器
- [QProg](circuit.md#qprog) -- 量子程序构建

---

## SparseHeisenbergSimulator

稀疏海森堡绘景期望模拟器。`SparseHeisenbergSimulator` 用稀疏海森堡绘景计算泡利哈密顿量的期望值；它不是基于采样的 QVM、不返回态矢量，适合门集受支持、初态为直积态时快速估算 `<H>`。

> 适用版本：pyqpanda3 >= 0.5.0（本节 `precision` 与 `atol` 只读属性为 0.5.0 新增；模拟器本身自 0.4.1 可用）。

工作流程：构造模拟器 -> 设置直积初态 -> 添加可观测量（或哈密顿量）-> `evolve_backward(prog)` 反向演化线路 -> `expectation()` 取期望值。

### 签名

```python
class SparseHeisenbergSimulator:
    def __init__(num_qubits: int, max_terms: object = None, truncation_norm: str = "none", atol: float = 1e-14, precision: str = "float64")
    def set_initial_product_state(state: list[tuple[complex, complex]]) -> None
    def clear_observable() -> None
    def add_observable(pauli: str, coeff: complex = 1+0j) -> None
    def set_hamiltonian(hamiltonian: Hamiltonian) -> None
    def set_pauli_operator(pauli_operator: PauliOperator) -> None
    def evolve_backward(prog: QProg) -> None          # 或 evolve_backward(circuit: QCircuit)
    def apply_gate(gate: QGate) -> None
    def expectation() -> float
    def stats() -> SparseHeisenbergStats
```

### SparseHeisenbergSimulator.__init__

```python
SparseHeisenbergSimulator(
    num_qubits: int,
    max_terms: object = None,
    truncation_norm: str = "none",
    atol: float = 1e-14,
    precision: str = "float64",
) -> None
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `num_qubits` | `int` | 量子比特数。 |
| `max_terms` | `int` 或 `None` | 算符项数上限；`None` 表示不限制。 |
| `truncation_norm` | `str` | 截断范数：`"none"` 不截断，`"l1"` 按 L1 范数截断。 |
| `atol` | `float` | 截断时判断系数是否为零的绝对容差；构造后亦可以只读属性读回（0.5.0）。 |
| `precision` | `str` | `"float32"` 或 `"float64"`（默认），0.5.0 新增。 |

### 关键方法

- `set_initial_product_state(state)`：每比特以 `(alpha, beta)` 表示单比特态矢量（`alpha` 为 `|0>` 振幅，`beta` 为 `|1>` 振幅）。
- `add_observable(pauli, coeff)` / `set_hamiltonian(ham)` / `set_pauli_operator(op)` / `clear_observable()`：累加/整体替换/清空可观测量。
- `evolve_backward(prog or circuit)` / `apply_gate(gate)`：反向演化线路，把可观测量变换到与初态同绘景。
- `expectation()`：返回 `<H>`；`stats()`：返回 `SparseHeisenbergStats`。

`SparseHeisenbergStats` 字段：`active_terms`（截断后有效项数）、`truncated_terms`（被截断项数）、`truncated_l1`（被截断系数 L1 和）、`coefficient_l1`（截断前系数 L1 和）。

### 自由函数 sparse_heisenberg_expectation

```python
sparse_heisenberg_expectation(
    prog: QProg,
    hamiltonian: Hamiltonian,
    initial_product_state: list[tuple[complex, complex]] = [],
    max_terms: object = None,
    truncation_norm: str = "none",
) -> float
```

一步完成“构造模拟器 -> 设置初态 -> 设置哈密顿量 -> 反向演化 -> 返回期望值”的全流程。

### 示例

```python
from pyqpanda3.core import QProg, CZ, SparseHeisenbergSimulator, sparse_heisenberg_expectation
from pyqpanda3.hamiltonian import Hamiltonian

zero = (1 + 0j, 0 + 0j)   # 每比特的 (|0> 振幅, |1> 振幅)
prog = QProg() << CZ(0, 1)

sim = SparseHeisenbergSimulator(num_qubits=2)
sim.set_initial_product_state([zero, zero])
sim.add_observable("ZZ", 1.0)
sim.evolve_backward(prog)
print(round(sim.expectation(), 6))      # 1.0

ham = Hamiltonian({"Z0 Z1": 1.0})
print(round(sparse_heisenberg_expectation(prog, ham, initial_product_state=[zero, zero]), 6))  # 1.0
```

> 示例状态：0.5.0 实测（来源：官方 v0.5.0 文档示例；`<ZZ>` 在 `|00>` 上解析值为 1.0）。

#### 另见

- [Hamiltonian](../hamiltonian/index.md) -- 哈密顿量构造
- [QProg](circuit.md#qprog) -- 量子程序构建

---

## Stabilizer

基于 Clifford 群表示的稳定器模拟器。此模拟器高效地模拟仅由 Clifford 门（H、S、X、Y、Z、CNOT、CY、CZ、SWAP 和测量）组成的线路。它不存储完整态矢量，而是维护一个稳定器表，允许以多项式内存模拟大量量子比特。

### 签名

```python
class Stabilizer:
    def __init__(precision: str = "exact") -> None    # 0.5.0 提供 precision 属性；仅接受 "exact"
    def run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
    def result() -> StabilizerResult
    @property precision: str                          # 恒为 "exact"，只读
    @property supported_precisions: tuple[str, ...]   # ("exact",)，只读
```

### Stabilizer.__init__

```python
Stabilizer(precision: str = "exact") -> None
```

> 适用版本：pyqpanda3 >= 0.5.0（`precision`/`supported_precisions` 属性与精度校验）。

构造新的 Stabilizer 模拟器实例。稳定子形式化是**精确**的：`precision` 恒为 `"exact"`，`supported_precisions` 为 `("exact",)`；传入 `"float32"`/`"float64"` 等算术精度会抛 `UnsupportedPrecisionError`（`ValueError` 子类）。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| precision | `str` | 仅接受 `"exact"`（默认）。 |

#### 返回

一个新的 `Stabilizer` 实例。

### Stabilizer.run

```python
Stabilizer.run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
```

使用稳定器形式执行量子程序，进行指定次数的测量 shot。线路必须由 Clifford 门（H、S、X、Y、Z、CNOT、CY、CZ、SWAP 和测量）组成。不支持非 Clifford 门（如 T 门）。

噪声模型支持仅限于 Clifford 兼容的噪声信道（比特翻转、相位翻转、比特相位翻转、相位阻尼、去极化）。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 要执行的量子程序。必须仅包含 Clifford 门和测量。 |
| shots | `int` | 测量重复次数。 |
| model | `NoiseModel` | 可选噪声模型（仅限 Clifford 兼容）。默认为理想模型。 |

#### 返回

无。结果存储在内部，通过 `result()` 获取。

### Stabilizer.result

```python
Stabilizer.result() -> StabilizerResult
```

获取最近一次 `run()` 调用的结果。`StabilizerResult` 对象提供对测量计数和状态信息的访问。

#### 参数

无。

#### 返回

包含测量结果的 `StabilizerResult` 对象（`QResult` 的子类）。

#### 示例

使用稳定器模拟器运行 Clifford 线路：

```python
from pyqpanda3.core import Stabilizer, QProg, H, CNOT, measure

prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)

sim = Stabilizer()
sim.run(prog, shots=1000)
res = sim.result()

counts = res.get_counts()
print(counts)
# 示例输出: {'00': 501, '11': 499}
```

#### 另见

- [CPUQVM](#cpuqvm) -- 通用态矢量模拟器
- [QResult](measurement.md#qresult) -- 基础结果类
- [StabilizerResult](measurement.md#stabilizerresult) -- Stabilizer 专用结果类

---

## GPUQVM

GPU 加速的态矢量模拟器。此后端使用 CUDA 在 NVIDIA GPU 上加速量子线路模拟。它提供与 `CPUQVM` 相同的接口，但利用 GPU 并行性在多量子比特线路上实现更快的执行。

**可用性**：此模拟器需要 pyqpanda3 使用 CUDA 支持编译（`USE_CUDA` 标志）。标准 CPU 版本不包含此功能。

### 签名

```python
class GPUQVM:
    def __init__(precision: str = "float64") -> None                 # precision 为 0.5.0 新增
    def run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
    def result() -> QResult
    def init_state(state: numpy.ndarray[complex128]) -> None          # 0.5.1 新增（0.5.0 无）
    @property precision: str                                          # 0.5.0
    @property supported_precisions: tuple[str, ...]                   # 0.5.0
```

### GPUQVM.__init__

```python
GPUQVM(precision: str = "float64") -> None
```

> 适用版本：pyqpanda3 >= 0.5.0（`precision` 关键字；0.5.0 仅注册 `"float64"`，CUDA 构建的较新版本同时支持 `"float32"`/`"float64"`）。

以给定算术精度构造 GPU 模拟器。在无 CUDA 构建的主机上，`simulator_capabilities("GPUQVM").available` 为 `False`，构造会抛出 `BackendUnavailableError`（`RuntimeError` 子类）。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| precision | `str` | 算术精度。0.5.0 仅支持 `"float64"`；CUDA 构建的更新版本支持 `"float32"`/`"float64"`（以 `supported_precisions` 为准）。 |

#### 返回

一个新的 `GPUQVM` 实例。

### GPUQVM.init_state

```python
GPUQVM.init_state(state: numpy.ndarray[complex128]) -> None
```

> 适用版本：pyqpanda3 >= 0.5.1（0.5.0 无此接口）。

设置 GPU 模拟器的初始态矢量。`state` 须为长度 `2^n` 的归一化复振幅（`n` 为程序量子比特数）。无效输入按以下方式拒绝：`RuntimeError`（长度非 2 的幂、未归一化或含 NaN/Inf）；非一维输入在参数转换阶段抛 `TypeError`（GPU 绑定按向量接收，与 `CPUQVM.init_state` 的 `ValueError` 不同）；一维输入的长度/归一化校验与 `CPUQVM.init_state` 一致。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| state | `numpy.ndarray[complex128]` | 初始态矢量，包含 `2^n` 个复振幅。也接受 Python list 或 `complex128`/`complex64`/`float64` 的 NumPy 数组。 |

#### 示例

```python
import numpy as np
from pyqpanda3.core import GPUQVM, QProg, measure

qvm = GPUQVM()
qvm.init_state(np.array([0.0, 1.0], dtype=np.complex128))   # |1>
qvm.run(QProg() << measure(0, 0), 100)
print(qvm.result().get_counts())   # {'1': 100}
```

> 示例状态：待实测（本机未安装 0.5.1 环境；0.5.0 不可运行此示例）。

### GPUQVM.run

```python
GPUQVM.run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
```

在 GPU 上执行量子程序指定次数的 shot。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 要执行的量子程序。 |
| shots | `int` | 重复执行的次数。 |
| model | `NoiseModel` | 执行期间应用的噪声模型。默认为理想模型。 |

#### 返回

无。结果存储在内部，通过 `result()` 获取。

### GPUQVM.result

```python
GPUQVM.result() -> QResult
```

获取最近一次 `run()` 调用的结果。

#### 参数

无。

#### 返回

包含测量计数、态矢量和概率数据的 `QResult` 对象。

#### 示例

在 GPU 模拟器上运行线路：

```python
from pyqpanda3.core import GPUQVM, QProg, H, CNOT, measure

prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)

qvm = GPUQVM()
# 推荐：shots 用位置传参（与各版本兼容；详见 supplements/GPUQVM兼容性说明.md）
qvm.run(prog, 1000)
res = qvm.result()

counts = res.get_counts()
print(counts)
```

#### 另见

- [CPUQVM](#cpuqvm) -- 基于 CPU 的态矢量模拟器
- [QResult](measurement.md#qresult) -- 结果对象
- [NoiseModel](noise.md#noisemodel) -- 噪声模型配置

---

## QResult

由 `CPUQVM.result()` 和 `GPUQVM.result()` 返回的结果对象。包含测量结果、态矢量数据和概率分布。

### 签名

```python
class QResult:
    def get_state_vector() -> list[complex]
    def get_counts() -> dict[str, int]
    def get_prob_list(qubits: list[int] = []) -> list[float]
    def get_prob_dict(qubits: list[int] = []) -> dict[str, float]
    def shots() -> int
    def print_results() -> None
```

### QResult.get_state_vector

```python
QResult.get_state_vector() -> list[complex]
```

返回最后一次 shot 执行后的量子系统态矢量。

#### 返回

表示量子态矢量的复数列表。

### QResult.get_counts

```python
QResult.get_counts() -> dict[str, int]
```

返回聚合的测量结果，以比特串结果到其频率计数的字典形式。

#### 返回

键为比特串（例如 `"00"`、`"11"`），值为观察到该结果的次数的字典。

### QResult.get_prob_list

```python
QResult.get_prob_list(qubits: list[int] = []) -> list[float]
```

返回概率分布列表。**0.5.x 实测行为（取决于 `QResult.shots()`）**：
- `shots() == 0`（程序无 measure，或 `run(prog, 0)`）：`qubits` **生效**，返回指定比特的子集概率，列表长度为 `2^len(qubits)`；
- `shots() > 0`（有 measure 且采样）：`qubits` 被忽略，返回全量概率（0.5.0/0.5.1 实测）。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 可选量子比特索引列表。如果为空，返回所有量子比特的概率。 |

#### 返回

概率列表。

### QResult.get_prob_dict

```python
QResult.get_prob_dict(qubits: list[int] = []) -> dict[str, float]
```

返回比特串到概率的字典。**0.5.x 实测行为（取决于 `QResult.shots()`）**：
- `shots() == 0`（程序无 measure，或 `run(prog, 0)`）：`qubits` **生效**，返回指定比特的子集/边缘概率，键长度为 `len(qubits)`；
- `shots() > 0`（有 measure 且采样）：`qubits` 被忽略，返回全量概率（0.5.0/0.5.1 实测）。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 可选量子比特索引列表。如果为空，返回所有量子比特的概率。 |

#### 返回

将比特串映射到其概率的字典。

### QResult.shots

```python
QResult.shots() -> int
```

返回执行的测量 shot 总数。

#### 返回

以整数表示的 shot 数。

### QResult.print_results

```python
QResult.print_results() -> None
```

以 `比特串: 计数` 格式打印测量结果，每行一个。

#### 另见

- [CPUQVM](#cpuqvm) -- 从 `result()` 返回 QResult
- [GPUQVM](#gpuqvm) -- 从 `result()` 返回 QResult
- [StabilizerResult](measurement.md#stabilizerresult) -- Stabilizer 结果的子类

---

## StabilizerResult

由 `Stabilizer.result()` 返回的结果对象。扩展了 `QResult`，增加了额外的稳定器专用数据。

### 签名

```python
class StabilizerResult(QResult):
    def get_state_vector() -> list[complex]
    def get_counts() -> dict[str, int]
    def get_prob_list(qubits: list[int] = []) -> list[float]
    def get_prob_dict(qubits: list[int] = []) -> dict[str, float]
    def shots() -> int
    def print_results() -> None
```

完整方法文档参见 [QResult](#qresult)。

#### 另见

- [Stabilizer](#stabilizer) -- 产生此结果的模拟器
- [QResult](#qresult) -- 基类
