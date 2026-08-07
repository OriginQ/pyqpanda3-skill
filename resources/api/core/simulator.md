# 模拟器 -- CPUQVM, GPUQVM, DensityMatrixSimulator, Stabilizer, PartialAmplitudeQVM, SingleAmplitudeQVM, MPSQVM, SparseHeisenbergSimulator

pyqpanda3 中量子线路模拟器的 API 参考。

## 概述

pyqpanda3 提供八个模拟器后端用于执行量子程序：

| 模拟器 | 状态表示 | 噪声支持 | 适用场景 |
|-----------|---------------------|---------------|----------|
| **CPUQVM** | 态矢量 | 是 | 通用模拟 |
| **DensityMatrixSimulator** | 密度矩阵 | 是 | 混合态、部分迹、噪声分析 |
| **PartialAmplitudeQVM** | 态矢量（部分） | 否 | 仅需特定振幅的大规模线路 |
| **SingleAmplitudeQVM** | 张量网络 | 否 | 大规模线路中查询单个振幅 |
| **Stabilizer** | 稳定器（Clifford） | 是 | 大规模 Clifford 线路，高效采样 |
| **GPUQVM** | 态矢量（GPU） | 是 | 使用 CUDA 的高性能模拟 |
| **MPSQVM** | 矩阵乘积态（张量网络） | 是 | 浅层线路上的大量量子比特 |
| **SparseHeisenbergSimulator** | 泡利期望值（海森堡图像） | 否 | 无采样直接计算哈密顿量期望值 |

> **注意：** 当前 pip 安装的 CPU 构建中，`GPUQVM` 为 `None`（`from pyqpanda3.core import GPUQVM` 得到 `None`），需使用 CUDA 支持编译（`USE_CUDA` 标志）的 pyqpanda3 版本方可使用。开发调试请使用 `CPUQVM`（两者接口一致），待具备 CUDA 环境后再切换。

---

## CPUQVM

基于 CPU 的态矢量量子模拟器。这是通用量子线路模拟的主要模拟器。它存储量子系统的完整态矢量，并支持通过 `NoiseModel` 进行含噪声模拟。

### 签名

```python
class CPUQVM:
    def __init__() -> None
    def run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
    def result() -> QResult
    def expval_hamiltonian(prog: QProg, hamiltonian: Hamiltonian, shots: int = 1000, noise_model: NoiseModel = NoiseModel()) -> float  # deprecated
    def expval_pauli_operator(prog: QProg, pauli_operator: PauliOperator, shots: int = 1000, noise_model: NoiseModel = NoiseModel()) -> float  # deprecated
```

### CPUQVM.__init__

```python
CPUQVM() -> None
```

使用默认参数构造新的 CPUQVM 实例。

#### 参数

无。

#### 返回

一个新的 `CPUQVM` 实例。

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

# Build a Bell state program
prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)

# Run on the CPU simulator
qvm = CPUQVM()
qvm.run(prog, shots=1000)
res = qvm.result()

# Print measurement counts
counts = res.get_counts()
print(counts)
# Example output: {'00': 503, '11': 497}
```

运行结果：

```
{'00': 504, '11': 496}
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

运行结果：

```
[(0.7071067811865476+0j), 0j, 0j, (0.7071067811865476+0j)]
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

运行结果：

```
{'11': 487, '10': 11, '00': 497, '01': 5}
```


### expval_hamiltonian

计算哈密顿量的期望值。

> **已弃用**: 推荐使用模块级函数 `expval_hamiltonian()`。

```python
expval_hamiltonian(prog: QProg, hamiltonian: Hamiltonian, shots: int = 1000, noise_model: NoiseModel = NoiseModel()) -> float
```

### expval_pauli_operator

计算 Pauli 算符的期望值。

> **已弃用**: 推荐使用模块级函数 `expval_pauli_operator()`。

```python
expval_pauli_operator(prog: QProg, pauli_operator: PauliOperator, shots: int = 1000, noise_model: NoiseModel = NoiseModel()) -> float
```

### 另见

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
    def __init__() -> None
    def run(prog: QProg, model: NoiseModel = NoiseModel()) -> None
    def state_prob(index: int) -> float
    def state_prob(index: str) -> float
    def state_probs() -> list[float]
    def state_probs(qubits: list[int]) -> list[float]
    def state_probs(bin_indices: list[str]) -> list[float]
    def density_matrix() -> numpy.ndarray[complex128]
    def reduced_density_matrix(qubits: list[int]) -> numpy.ndarray[complex128]
```

### DensityMatrixSimulator.__init__

```python
DensityMatrixSimulator() -> None
```

构造新的 DensityMatrixSimulator 实例。

#### 参数

无。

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
DensityMatrixSimulator.density_matrix() -> numpy.ndarray[complex128]
```

返回当前量子态的完整密度矩阵。

#### 参数

无。

#### 返回

表示密度矩阵的复值 NumPy 数组（`numpy.ndarray`，dtype 为 `complex128`）。

### DensityMatrixSimulator.reduced_density_matrix

```python
DensityMatrixSimulator.reduced_density_matrix(qubits: list[int]) -> numpy.ndarray[complex128]
```

返回通过对不在指定列表中的所有量子比特求迹获得的约化密度矩阵。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要保留的量子比特索引。所有其他量子比特被求迹。 |

#### 返回

表示指定量子比特的约化密度矩阵的复值 NumPy 数组（`numpy.ndarray`，dtype 为 `complex128`）。

#### 示例

计算 Bell 态的密度矩阵并对一个量子比特求迹：

```python
from pyqpanda3.core import DensityMatrixSimulator, QProg, H, CNOT

prog = QProg()
prog << H(0) << CNOT(0, 1)

sim = DensityMatrixSimulator()
sim.run(prog)

# Full density matrix
rho = sim.density_matrix()
print(rho)

# Reduced density matrix for qubit 0 (trace out qubit 1)
rho_0 = sim.reduced_density_matrix([0])
print(rho_0)
# Expected: maximally mixed state [[0.5, 0], [0, 0.5]]

# Probability of state |00>
p_00 = sim.state_prob(0)
print(f"P(|00>) = {p_00}")

# Probability via binary string
p_11 = sim.state_prob("11")
print(f"P(|11>) = {p_11}")

# All state probabilities
probs = sim.state_probs()
print(probs)
# [0.5, 0.0, 0.0, 0.5]
```

运行结果：

```
[[0.5+0.j 0. +0.j 0. +0.j 0.5+0.j]
 [0. +0.j 0. +0.j 0. +0.j 0. +0.j]
 [0. +0.j 0. +0.j 0. +0.j 0. +0.j]
 [0.5+0.j 0. +0.j 0. +0.j 0.5+0.j]]
[[0.5+0.j 0. +0.j]
 [0. +0.j 0.5+0.j]]
P(|00>) = 0.5000000000000001
P(|11>) = 0.5000000000000001
[0.5000000000000001, 0.0, 0.0, 0.5000000000000001]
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

运行结果：

```
[[0.55      +0.j 0.47434165+0.j]
 [0.47434165+0.j 0.45      +0.j]]
```


#### 另见

- [CPUQVM](#cpuqvm) -- 态矢量模拟器
- [NoiseModel](noise.md#noisemodel) -- 噪声模型配置
- [QProg](circuit.md#qprog) -- 量子程序构建

---

## PartialAmplitudeQVM

部分振幅模拟器。此后端专为大规模量子线路设计，由于内存限制，计算完整态矢量是不可行的。它不返回完整态矢量，而是计算由二进制字符串指定的特定计算基态的振幅。

### 签名

```python
class PartialAmplitudeQVM:
    def __init__() -> None
    def run(prog: QProg) -> None
    def get_state_vector(amplitudes: list[str]) -> list[complex]
```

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
PartialAmplitudeQVM.get_state_vector(amplitudes: list[str]) -> list[complex]
```

获取指定计算基态的复数振幅。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| amplitudes | `list[str]` | 二进制字符串列表，每个指定一个计算基态（例如 `["00", "11"]`）。 |

#### 返回

复数列表，每个是对应基态的振幅。

#### 示例

从单量子比特叠加态获取特定振幅：

```python
from pyqpanda3.core import PartialAmplitudeQVM, QProg, H

prog = QProg()
prog << H(0)

qvm = PartialAmplitudeQVM()
qvm.run(prog)

# Get amplitudes for specific basis states
amp_00 = qvm.get_state_vector(["00"])
amp_01 = qvm.get_state_vector(["01"])
print(f"|00>: {amp_00}")
print(f"|01>: {amp_01}")
```

运行结果：

```
|00>: [(0.7071067811865476+0j)]
|01>: [(0.7071067811865476+0j)]
```


#### 另见

- [CPUQVM](#cpuqvm) -- 完整态矢量模拟器
- [QProg](circuit.md#qprog) -- 量子程序构建

---

## SingleAmplitudeQVM

单振幅模拟器。此后端基于张量网络，能够在不存储完整态矢量的情况下高效计算指定计算基态的振幅。它特别适合大规模量子线路中只需要查询少数几个振幅的场景。

### 签名

```python
class SingleAmplitudeQVM:
    def __init__() -> None
    def run(prog: QProg, max_rank: int = 30) -> None
    def pmeasure_bin_index(index: str) -> complex
    def pmeasure_dec_index(index: str) -> complex
    def PMeasure_bin_index(index: str) -> complex
    def PMeasure_dec_index(index: str) -> complex
```

### SingleAmplitudeQVM.__init__

```python
SingleAmplitudeQVM() -> None
```

构造新的 SingleAmplitudeQVM 实例。

#### 参数

无。

#### 返回

一个新的 `SingleAmplitudeQVM` 实例。

### SingleAmplitudeQVM.run

```python
SingleAmplitudeQVM.run(prog: QProg, max_rank: int = 30) -> None
```

使用张量网络方法执行量子程序。此模拟器不存储完整态矢量，而是构建内部张量网络表示，供后续振幅查询使用。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 要执行的量子程序。 |
| max_rank | `int` | 局部张量收缩时允许的最大张量秩。默认值 30 适用于大多数线路；更大的线路可能需要调高此值。 |

#### 返回

无。模拟器状态在内部更新。

### SingleAmplitudeQVM.pmeasure_bin_index

```python
SingleAmplitudeQVM.pmeasure_bin_index(index: str) -> complex
```

按二进制基态索引返回单个振幅。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| index | `str` | 二进制基态索引字符串，长度必须与量子比特数匹配（例如 `"0101"`）。 |

#### 返回

所选计算基态的复数振幅。

#### 异常

- 如果 `index` 包含无效字符（非 0/1），抛出 `RuntimeError`。
- 如果 `index` 长度与程序量子比特数不匹配，抛出 `RuntimeError`。

### SingleAmplitudeQVM.pmeasure_dec_index

```python
SingleAmplitudeQVM.pmeasure_dec_index(index: str) -> complex
```

按十进制基态索引返回单个振幅。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| index | `str` | 十进制基态索引字符串（例如 `"0"`、`"3"`）。 |

#### 返回

所选计算基态的复数振幅。

#### 异常

- 如果 `index` 超出态空间维度，抛出 `RuntimeError`。

### SingleAmplitudeQVM.PMeasure_bin_index / PMeasure_dec_index

这两个方法是 `pmeasure_bin_index` 和 `pmeasure_dec_index` 的 CamelCase 别名，功能完全等同。

### 示例

该后端返回单精度复振幅。

对 Bell 态查询特定振幅：

```python
from pyqpanda3.core import SingleAmplitudeQVM, QProg, H, CNOT

prog = QProg()
prog << H(0) << CNOT(0, 1)

qvm = SingleAmplitudeQVM()
qvm.run(prog)

# 查询 |00> 和 |11> 振幅
amp_00 = qvm.pmeasure_bin_index("00")
amp_11 = qvm.pmeasure_bin_index("11")
amp_01 = qvm.pmeasure_bin_index("01")

print(f"|00> = {amp_00}")
print(f"|11> = {amp_11}")
print(f"|01> = {amp_01}")
```

运行结果：

```
|00> = (0.7071067690849304+0j)
|11> = (0.7071067690849304+0j)
|01> = 0j
```

大线路中使用十进制索引查询：

```python
from pyqpanda3.core import SingleAmplitudeQVM, QProg, H, X

prog = QProg()
prog << H(0) << X(1) << H(2)

qvm = SingleAmplitudeQVM()
qvm.run(prog)

# |010> 的十进制索引为 2
amp = qvm.pmeasure_dec_index("2")
print(f"|010> = {amp}")
```

运行结果：

```
|010> = (0.4999999828857291+0j)
```

#### 另见

- [PartialAmplitudeQVM](#partialamplitudeqvm) -- 功能相似的批量振幅查询模拟器
- [CPUQVM](#cpuqvm) -- 完整态矢量模拟器
- [QProg](circuit.md#qprog) -- 量子程序构建

---

## Stabilizer

基于 Clifford 群表示的稳定器模拟器。此模拟器高效地模拟仅由 Clifford 门（H、S、CNOT 和测量）组成的线路。它不存储完整态矢量，而是维护一个稳定器表，允许以多项式内存模拟大量量子比特。

### 签名

```python
class Stabilizer:
    def __init__() -> None
    def run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
    def result() -> StabilizerResult
```

### Stabilizer.__init__

```python
Stabilizer() -> None
```

构造新的 Stabilizer 模拟器实例。

#### 参数

无。

#### 返回

一个新的 `Stabilizer` 实例。

### Stabilizer.run

```python
Stabilizer.run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
```

使用稳定器形式执行量子程序，进行指定次数的测量 shot。线路必须由 Clifford 门（H、S、CNOT、X、Y、Z、SWAP 和测量）组成。不支持非 Clifford 门（如 T 门）。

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
# Example output: {'00': 501, '11': 499}
```

运行结果：

```
{'00': 504, '11': 496}
```


#### 另见

- [CPUQVM](#cpuqvm) -- 通用态矢量模拟器
- [QResult](measurement.md#qresult) -- 基础结果类
- [StabilizerResult](measurement.md#stabilizerresult) -- Stabilizer 专用结果类

---

## GPUQVM

GPU 加速的态矢量模拟器。此后端使用 CUDA 在 NVIDIA GPU 上加速量子线路模拟。它提供与 `CPUQVM` 相同的接口，但利用 GPU 并行性在多量子比特线路上实现更快的执行。

**可用性**：此模拟器需要 pyqpanda3 使用 CUDA 支持编译（`USE_CUDA` 标志）。标准 CPU 构建中 `GPUQVM` 的值为 `None`，无法直接实例化。无 GPU 或未安装 CUDA 版本时，请降级使用 `CPUQVM` 进行开发调试（两者接口一致），待具备 CUDA 环境后再切换回 `GPUQVM`。

### 签名

```python
class GPUQVM:
    def __init__() -> None
    def run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
    def result() -> QResult
```

### GPUQVM.__init__

```python
GPUQVM() -> None
```

构造新的 GPUQVM 实例。编译时需要 CUDA 支持。

#### 参数

无。

#### 返回

一个新的 `GPUQVM` 实例。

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
from pyqpanda3.core import CPUQVM, QProg, H, CNOT, measure

prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)

# Use CPUQVM (GPUQVM requires CUDA compilation)
qvm = CPUQVM()
qvm.run(prog, shots=1000)
res = qvm.result()

counts = res.get_counts()
print(counts)
```

运行结果：

```
{'00': 504, '11': 496}
```


#### 另见

- [CPUQVM](#cpuqvm) -- 基于 CPU 的态矢量模拟器
- [QResult](measurement.md#qresult) -- 结果对象
- [NoiseModel](noise.md#noisemodel) -- 噪声模型配置

---

## MPSQVM

基于矩阵乘积态（Matrix Product State, MPS）的量子模拟器。MPSQVM 将量子态压缩表示为张量网络（矩阵乘积态），内存开销随线路产生的纠缠增长，而非随量子比特数指数增长，因此适合模拟浅层线路上的大量量子比特。接口与 `CPUQVM` 一致，并支持含噪声模拟。

### 签名

```python
class MPSQVM:
    def __init__() -> None
    def run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
    def result() -> QResult
```

### MPSQVM.__init__

```python
MPSQVM() -> None
```

构造新的 MPSQVM 实例。

#### 参数

无。

#### 返回

一个新的 `MPSQVM` 实例。

### MPSQVM.run

```python
MPSQVM.run(prog: QProg, shots: int, model: NoiseModel = NoiseModel()) -> None
```

使用 MPS 模拟器后端执行量子程序指定次数的 shot，并将结果存储在内部。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 要执行的量子程序。 |
| shots | `int` | 重复执行的次数。测量结果在所有 shot 中聚合。 |
| model | `NoiseModel` | 执行期间应用的噪声模型。默认为理想（无噪声）模型。 |

#### 返回

无。结果存储在内部，通过 `result()` 获取。

### MPSQVM.result

```python
MPSQVM.result() -> QResult
```

获取最近一次 `run()` 调用的结果。

#### 参数

无。

#### 返回

包含测量计数和概率数据的 `QResult` 对象。

#### 示例

运行 4 量子比特 GHZ 态线路：

```python
from pyqpanda3.core import MPSQVM, QProg, H, CNOT, measure

prog = QProg(4)
prog << H(0)
prog << CNOT(0, 1) << CNOT(0, 2) << CNOT(0, 3)
prog << measure([0, 1, 2, 3], [0, 1, 2, 3])

qvm = MPSQVM()
qvm.run(prog, shots=1000)
res = qvm.result()

counts = res.get_counts()
print(counts)
```

运行结果：

```
{'0000': 509, '1111': 491}
```


#### 另见

- [CPUQVM](#cpuqvm) -- 接口一致的通用态矢量模拟器
- [SingleAmplitudeQVM](#singleamplitudeqvm) -- 同样基于张量网络的单振幅模拟器
- [QResult](measurement.md#qresult) -- 结果对象

---

## SparseHeisenbergSimulator

稀疏海森堡图像期望值模拟器。该模拟器在海森堡图像中直接演化泡利可观测量（而非对线路采样），从而计算乘积初始态下 Pauli 哈密顿量的期望值。它不是基于 shot 的 QVM：不返回态矢量、不执行测量，且结果不含统计噪声。支持的量子门集包含常见的单比特与双比特门（H、X、Y、Z、RX、RY、RZ、CNOT 等）。

使用流程：设置乘积初始态和哈密顿量，通过 `evolve_backward`（或 `apply_gate`）演化可观测量，最后调用 `expectation()` 获取期望值；`stats()` 可查询传播过程中的截断统计。

### 签名

```python
class SparseHeisenbergSimulator:
    def __init__(num_qubits: int, max_terms: object = None, truncation_norm: str = 'none', atol: float = 1e-14) -> None
    def set_initial_product_state(state: list[tuple[complex, complex]]) -> None
    def set_hamiltonian(hamiltonian: Hamiltonian) -> None
    def set_pauli_operator(pauli_operator: PauliOperator) -> None
    def add_observable(pauli: str, coeff: complex = 1+0j) -> None
    def apply_gate(gate: QGate) -> None
    def evolve_backward(prog: QProg) -> None
    def evolve_backward(circuit: QCircuit) -> None
    def expectation() -> float
    def stats() -> SparseHeisenbergStats
    def clear_observable() -> None
```

### SparseHeisenbergSimulator.__init__

```python
SparseHeisenbergSimulator(num_qubits: int, max_terms: object = None, truncation_norm: str = 'none', atol: float = 1e-14) -> None
```

构造新的 SparseHeisenbergSimulator 实例。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| num_qubits | `int` | 模拟器的量子比特数。 |
| max_terms | `int` 或 `None` | 可观测量传播时允许的最大项数。为 `None` 时不限制。 |
| truncation_norm | `str` | 截断使用的范数，取值为 `'none'`（不截断）或 `'l1'`（L1 范数）。 |
| atol | `float` | 截断时忽略系数的绝对容差，默认为 `1e-14`。 |

#### 返回

一个新的 `SparseHeisenbergSimulator` 实例。

### SparseHeisenbergSimulator.set_initial_product_state

```python
SparseHeisenbergSimulator.set_initial_product_state(state: list[tuple[complex, complex]]) -> None
```

设置每个量子比特的乘积初始态。每个量子比特用 `(alpha, beta)` 二元组表示，即 $|\psi\rangle = \alpha |0\rangle + \beta |1\rangle$。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| state | `list[tuple[complex, complex]]` | 长度为 `num_qubits` 的列表，第 i 个元素是量子比特 i 的 `(alpha, beta)` 振幅对。 |

#### 返回

无。

### SparseHeisenbergSimulator.set_hamiltonian

```python
SparseHeisenbergSimulator.set_hamiltonian(hamiltonian: Hamiltonian) -> None
```

设置要求期望值的哈密顿量，替换此前设置的任何可观测量。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| hamiltonian | `Hamiltonian` | 要计算期望值的哈密顿量。 |

#### 返回

无。

### SparseHeisenbergSimulator.set_pauli_operator

```python
SparseHeisenbergSimulator.set_pauli_operator(pauli_operator: PauliOperator) -> None
```

通过 `PauliOperator` 设置可观测量，替换此前设置的任何可观测量。与 `set_hamiltonian` 功能相同，输入类型不同。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| pauli_operator | `PauliOperator` | 要计算期望值的泡利算符。 |

#### 返回

无。

### SparseHeisenbergSimulator.add_observable

```python
SparseHeisenbergSimulator.add_observable(pauli: str, coeff: complex = 1+0j) -> None
```

以（泡利字符串，系数）形式向可观测量添加一项。泡利字符串为不带量子比特下标的字符串（例如 2 比特的 `"ZZ"`），长度必须等于 `num_qubits`。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| pauli | `str` | 泡利字符串，如 `"Z"`、`"ZZ"`、`"XI"`。 |
| coeff | `complex` | 该项系数，默认为 `1+0j`。 |

#### 返回

无。

### SparseHeisenbergSimulator.apply_gate

```python
SparseHeisenbergSimulator.apply_gate(gate: QGate) -> None
```

向可观测量施加单个量子门的共轭演化（海森堡图像）。与 `evolve_backward` 功能相同，用于无需构建完整线路的场景。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| gate | `QGate` | 要共轭演化的量子门。 |

#### 返回

无。

### SparseHeisenbergSimulator.evolve_backward

```python
SparseHeisenbergSimulator.evolve_backward(prog: QProg) -> None
SparseHeisenbergSimulator.evolve_backward(circuit: QCircuit) -> None
```

将线路或线路片段中的门按逆序共轭到可观测量上，实现海森堡图像演化。等效于对态矢图像中正向施加这些门。

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog / circuit | `QProg` 或 `QCircuit` | 要反向演化的量子线路（或线路片段）。 |

#### 返回

无。

### SparseHeisenbergSimulator.expectation

```python
SparseHeisenbergSimulator.expectation() -> float
```

计算当前可观测量在初始乘积态下的期望值。该结果无统计噪声（不进行采样）。

#### 参数

无。

#### 返回

`float` -- 期望值。

### SparseHeisenbergSimulator.stats

```python
SparseHeisenbergSimulator.stats() -> SparseHeisenbergStats
```

获取可观测量传播过程的统计信息，包括活跃项数与截断信息。详见 [SparseHeisenbergStats](#sparseheisenbergstats)。

#### 参数

无。

#### 返回

包含传播统计信息的 `SparseHeisenbergStats` 对象。

### SparseHeisenbergSimulator.clear_observable

```python
SparseHeisenbergSimulator.clear_observable() -> None
```

清除当前设置的可观测量（通过 `set_hamiltonian`、`set_pauli_operator` 或 `add_observable` 添加的全部项）。

#### 参数

无。

#### 返回

无。

#### 示例

单比特：初始态 $|0\rangle$ 施加 X 门后测量 $\langle Z \rangle$，期望值为 $-1$：

```python
from pyqpanda3.core import SparseHeisenbergSimulator, QProg, X
from pyqpanda3.hamiltonian import PauliOperator, Hamiltonian

sim = SparseHeisenbergSimulator(1)
sim.set_initial_product_state([(1+0j, 0j)])  # |0>
sim.set_hamiltonian(Hamiltonian(PauliOperator({'Z0': 1.0})))

prog = QProg(1)
prog << X(0)
sim.evolve_backward(prog)

print(sim.expectation())
```

运行结果：

```
-1.0
```


两比特：制备 GHZ 态后测量 $\langle Z_0 Z_1 \rangle$，期望值为 $1$，并查看传播统计：

```python
from pyqpanda3.core import SparseHeisenbergSimulator, QProg, H, CNOT
from pyqpanda3.hamiltonian import PauliOperator, Hamiltonian

sim = SparseHeisenbergSimulator(2)
sim.set_initial_product_state([(1+0j, 0j), (1+0j, 0j)])  # |00>
sim.set_hamiltonian(Hamiltonian(PauliOperator({'Z0 Z1': 1.0})))

prog = QProg(2)
prog << H(0) << CNOT(0, 1)
sim.evolve_backward(prog)

print('expectation:', sim.expectation())
st = sim.stats()
print('stats:', st.active_terms, st.coefficient_l1, st.truncated_l1, st.truncated_terms)
```

运行结果：

```
expectation: 1.0
stats: 1 1.0 0.0 0
```


使用 `add_observable` 和 `apply_gate` 的等价写法：

```python
from pyqpanda3.core import SparseHeisenbergSimulator, H
from pyqpanda3.hamiltonian import PauliOperator, Hamiltonian

sim = SparseHeisenbergSimulator(1)
sim.set_initial_product_state([(1+0j, 0j)])
sim.set_hamiltonian(Hamiltonian(PauliOperator({'Z0': 1.0})))

# 与 evolve_backward(QProg << H(0)) 等价
sim.apply_gate(H(0))
print(sim.expectation())  # <Z> 在 |+> 上为 0
```

运行结果：

```
0.0
```


#### 另见

- [SparseHeisenbergStats](#sparseheisenbergstats) -- 传播统计信息
- [sparse_heisenberg_expectation](#sparse_heisenberg_expectation) -- 一步完成的模块级函数
- [Hamiltonian](../hamiltonian/hamiltonian.md) -- 哈密顿量类
- [PauliOperator](../hamiltonian/pauli-operator.md) -- 泡利算符类

---

## SparseHeisenbergStats

`SparseHeisenbergSimulator.stats()` 返回的统计对象，描述稀疏海森堡可观测量传播的结果。所有字段均为只读属性。

### 签名

```python
class SparseHeisenbergStats:
    active_terms: int
    coefficient_l1: float
    truncated_l1: float
    truncated_terms: int
```

### 属性

| 属性 | 类型 | 说明 |
|-----------|------|-------------|
| active_terms | `int` | 传播后可观测量中保留的活跃项数。 |
| coefficient_l1 | `float` | 可观测量所有项系数绝对值的 L1 范数（包含被截断的项）。 |
| truncated_l1 | `float` | 被截断项的系数 L1 范数。无截断时为 0.0。 |
| truncated_terms | `int` | 被截断的项数。无截断时为 0。 |

#### 示例

在 2 比特、`max_terms=1` 且 L1 截断下，可观测量 $Z_0 Z_1 + 0.3 X_0$ 经过 H、CNOT 演化后发生截断：

```python
from pyqpanda3.core import SparseHeisenbergSimulator, QProg, H, CNOT
from pyqpanda3.hamiltonian import PauliOperator, Hamiltonian

sim = SparseHeisenbergSimulator(2, max_terms=1, truncation_norm='l1')
sim.set_initial_product_state([(1+0j, 0j), (1+0j, 0j)])
sim.set_hamiltonian(Hamiltonian(PauliOperator({'Z0 Z1': 1.0, 'X0': 0.3})))

prog = QProg(2)
prog << H(0) << CNOT(0, 1)
sim.evolve_backward(prog)

st = sim.stats()
print('active_terms:', st.active_terms)
print('coefficient_l1:', st.coefficient_l1)
print('truncated_l1:', st.truncated_l1)
print('truncated_terms:', st.truncated_terms)
print('expectation:', sim.expectation())
```

运行结果：

```
active_terms: 1
coefficient_l1: 1.3
truncated_l1: 0.3
truncated_terms: 1
expectation: 1.3
```

> **注意**：发生截断时（`truncated_terms > 0`），`expectation()` 返回的是近似值。同一线路不截断（`max_terms=None`）时上述期望值为 1.0。

#### 另见

- [SparseHeisenbergSimulator](#sparseheisenbergsimulator) -- 产生此统计对象的模拟器

---

## sparse_heisenberg_expectation

一步完成稀疏海森堡期望值计算的模块级函数：以程序制备的态和哈密顿量为输入，返回期望值。等价于使用 `SparseHeisenbergSimulator` 完成设置、演化和求值，免去了手动设置初始态的步骤。

### 签名

```python
sparse_heisenberg_expectation(
    prog: QProg,
    hamiltonian: Hamiltonian,
    initial_product_state: list[tuple[complex, complex]] = [],
    max_terms: object = None,
    truncation_norm: str = 'none',
) -> float
```

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 制备量子态的线路。 |
| hamiltonian | `Hamiltonian` | 要计算期望值的哈密顿量。 |
| initial_product_state | `list[tuple[complex, complex]]` | 每个量子比特的 `(alpha, beta)` 振幅对构成的乘积初始态。为空列表时使用 $|0\cdots 0\rangle$。 |
| max_terms | `int` 或 `None` | 可观测量传播时允许的最大项数。为 `None` 时不限制。 |
| truncation_norm | `str` | 截断使用的范数，取值为 `'none'`（不截断）或 `'l1'`（L1 范数）。 |

### 返回

`float` -- 期望值。

#### 示例

对 GHZ 态计算 $\langle Z_0 Z_1 \rangle$ 和 $\langle Z_0 \rangle$：

```python
from pyqpanda3.core import sparse_heisenberg_expectation, QProg, H, CNOT
from pyqpanda3.hamiltonian import PauliOperator, Hamiltonian

prog = QProg(2)
prog << H(0) << CNOT(0, 1)

init = [(1+0j, 0j), (1+0j, 0j)]  # |00>
e_zz = sparse_heisenberg_expectation(
    prog, Hamiltonian(PauliOperator({'Z0 Z1': 1.0})), init
)
print('expectation <Z0 Z1>:', e_zz)

# 省略初始态时默认 |0...0>
e_zz_default = sparse_heisenberg_expectation(
    prog, Hamiltonian(PauliOperator({'Z0 Z1': 1.0}))
)
print('expectation (default initial state):', e_zz_default)

e_z = sparse_heisenberg_expectation(
    prog, Hamiltonian(PauliOperator({'Z0': 1.0})), init
)
print('expectation <Z0>:', e_z)
```

运行结果：

```
expectation <Z0 Z1>: 1.0
expectation (default initial state): 1.0
expectation <Z0>: 0.0
```


#### 另见

- [SparseHeisenbergSimulator](#sparseheisenbergsimulator) -- 等价的模拟器 API
- [expval_hamiltonian](expectation.md#expval_hamiltonian) -- 基于采样的期望值函数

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

返回指定量子比特（如果未指定则为所有量子比特）的概率分布列表。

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

返回指定量子比特的概率分布，以比特串到概率的字典形式。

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
