# 噪声 -- NoiseModel, QuantumError, NoiseOpType

pyqpanda3 中噪声建模的 API 参考。噪声框架通过在量子操作上应用错误信道来模拟真实的量子硬件。

## NoiseModel

管理模拟期间应用的量子错误和读出错误的集合。

### 签名

```python
class NoiseModel:
    def __init__() -> None
    def __init__(other: NoiseModel) -> None   # 0.5.0 新增：拷贝构造
```

> **适用版本：pyqpanda3 >= 0.5.0** — 新增拷贝构造函数 `NoiseModel(other)`。

### 方法

#### NoiseModel.is_enabled

```python
is_enabled() -> bool
```

检查噪声模型是否包含任何错误。

#### NoiseModel.copy / __copy__ / __deepcopy__

```python
copy() -> NoiseModel
__copy__() -> NoiseModel
__deepcopy__() -> NoiseModel
```

> **适用版本：pyqpanda3 >= 0.5.0**：新增拷贝构造 `NoiseModel(other)` 与 `copy()`/`__copy__`/`__deepcopy__`。

`copy()` 返回一个独立的新 `NoiseModel`（浅拷贝语义）；`copy.copy(model)` 走 `__copy__`，`copy.deepcopy(model)` 走 `__deepcopy__`。深拷贝得到的模型与原模型**互不影响**——向副本增删错误不会改变原模型；需要独立演进的副本时请用 `copy.deepcopy`。

```python
import copy
from pyqpanda3.core import NoiseModel

model = NoiseModel()
model.add_read_out_error([[0.9, 0.1], [0.2, 0.8]], 0)

snapshot = model.copy()            # 浅拷贝：新对象
duplicate = copy.deepcopy(model)   # 深拷贝：与原模型互不影响
print(snapshot is not model, duplicate is not model)   # 预期 True True

# 深拷贝独立性：给副本加噪不影响原模型
empty = NoiseModel()
clone = copy.deepcopy(empty)
clone.add_read_out_error([[0.9, 0.1], [0.2, 0.8]], 0)
print(empty.is_enabled(), clone.is_enabled())          # 预期 False True
```

#### 噪声语义约定（0.5.0 显式化）

> **适用版本：pyqpanda3 >= 0.5.0**：以下四条语义在 0.5.0 起由"推断"改为"显式约定"。

1. **Kraus 算符矩阵按行主序展平**：`QuantumError(karus_matrices=[...])` 中每个矩阵是展平后的列表，2×2 矩阵 `[[a,b],[c,d]]` 写作 `[a,b,c,d]`（行优先）；`error_karus()` / `Karus.karus_matrices()` 返回的列表同此口径。
2. **ReadoutError 混淆矩阵按 `M[true][measured]` 索引**：`M[i][j]` 表示真实态为 `i` 时测量结果为 `j` 的概率，即**行索引=真实态、列索引=测量结果**。例如 `add_read_out_error([[0.9, 0.1], [0.2, 0.8]], q)` 中 `0.9` 是真实 `|0>` 被测为 `0` 的概率。
3. **量子误差作用于其所附着的指令之后**：错误信道在目标门执行**之后**施加，而非之前。
4. **局部（按量子比特）误差覆盖默认误差，而非与之复合**：同一门同时配置了全局误差和特定量子比特的局部误差时，该量子比特使用局部误差，二者不叠加。

#### NoiseModel.add_read_out_error

```python
add_read_out_error(probs: list[list[float]], qubit: int) -> None
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| probs | `list[list[float]]` | 读出错误混淆矩阵，按 `M[true][measured]` 索引：`M[i][j]` 为真实态 `i` 被记录为 `j` 的概率（行=真实态、列=测量结果）。**适用版本：pyqpanda3 >= 0.5.0** |
| qubit | `int` | 应用读出错误的量子比特索引 |

#### NoiseModel.add_all_qubit_read_out_error

```python
add_all_qubit_read_out_error(probs: list[list[float]]) -> None
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| probs | `list[list[float]]` | 读出错误混淆矩阵，按 `M[true][measured]` 索引：`M[i][j]` 为真实态 `i` 被记录为 `j` 的概率（行=真实态、列=测量结果）。**适用版本：pyqpanda3 >= 0.5.0** |

#### NoiseModel.add_quantum_error（指定量子比特）

```python
add_quantum_error(error: QuantumError, gate_type: GateType, qubits: list[int]) -> None
add_quantum_error(error: QuantumError, gate_types: list[GateType], qubits: list[int]) -> None
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| error | `QuantumError` | 要添加的量子错误 |
| gate_type(s) | `GateType` 或 `list[GateType]` | 应用错误的门类型 |
| qubits | `list[int]` | 应用错误的量子比特索引，**扁平列表**（如 `[0, 1]`）；传嵌套列表（如 `[[0, 1]]`）会抛 `TypeError` |

> **挂载约束（0.4.1 实测）**
> - 双比特门（如 CNOT）加噪：用**单比特错误**，配 `add_all_qubit_quantum_error(err, GateType.CNOT)` 或 `add_quantum_error(err, GateType.CNOT, [0, 1])`（完整双比特列表）。
> - 单比特错误挂双比特门但只给 1 个比特（如 `add_quantum_error(err, GateType.CNOT, [0])`）抛 `RuntimeError: double gate error at least 2 qubits.`。
> - 用 `tensor()` 得到的 2 比特错误挂 CNOT **恒抛** `RuntimeError: tensor qubit num error`（`add_all_qubit_quantum_error` 与 `add_quantum_error` 两种方式都抛）。
> - 单比特门（如 H）：1 比特或 2 比特错误均可经 `add_quantum_error(err, GateType.H, [q])` 挂载。

#### NoiseModel.add_all_qubit_quantum_error

```python
add_all_qubit_quantum_error(error: QuantumError, gate_type: GateType) -> None
add_all_qubit_quantum_error(error: QuantumError, gate_types: list[GateType]) -> None
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| error | `QuantumError` | 要添加的量子错误 |
| gate_type(s) | `GateType` 或 `list[GateType]` | 应用错误的门类型 |

### 示例

```python
from pyqpanda3.core import (
    NoiseModel, GateType,
    pauli_x_error, depolarizing_error,
    CPUQVM, QProg, H, CNOT, measure
)

# 创建噪声模型
model = NoiseModel()

# 向所有 H 门添加单量子比特去极化噪声
model.add_all_qubit_quantum_error(depolarizing_error(0.01), GateType.H)

# 向所有 CNOT 门添加双量子比特泡利-X 噪声
model.add_all_qubit_quantum_error(pauli_x_error(0.02), GateType.CNOT)

# 含噪声运行
qvm = CPUQVM()
prog = QProg()
prog << H(0) << CNOT(0, 1) << measure(0, 0) << measure(1, 1)
qvm.run(prog, 1000, model)
print(qvm.result().get_counts())
```

## QuantumError

表示量子错误信道，可以通过 Kraus 矩阵或泡利错误概率指定。

### 签名

```python
class QuantumError:
    def __init__() -> None
    def __init__(karus_matrices: list[list[complex]]) -> None
    def __init__(probabilities: dict[str, float]) -> None
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| karus_matrices | `list[list[complex]]` | Kraus 矩阵列表。每个矩阵以**行主序展平**的复数列表表示（如 2×2 单位阵写作 `[[1.0, 0.0, 0.0, 1.0]]`）；**不接受 `numpy.ndarray`**（实测 0.4.1 抛 `TypeError`） |
| probabilities | `dict[str, float]` | 泡利错误标签和概率（例如 `{"X": 0.01}`） |

> **使用引导（0.4.1 实测）**：手工构造的 `QuantumError` 与工厂函数（`depolarizing_error`/`amplitude_damping_error` 等）产生的信道在**噪声施加时机语义上不一致**（判别实验：同样的 AD(0.5) 挂 X 门跑 X·X 电路，手工 Kraus P(1)≈0.50、工厂 P(1)≈0.25）。涉及噪声定量结论时，请优先使用工厂函数构造信道；确需手工 Kraus 时，先做小电路判别实验自校准。

### 方法

#### QuantumError.tensor

```python
tensor(quantum_error: QuantumError) -> QuantumError
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| quantum_error | `QuantumError` | 要进行张量积操作的量子错误 |

与另一个量子错误进行张量积操作。

#### QuantumError.expand

```python
expand(quantum_error: QuantumError) -> QuantumError
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| quantum_error | `QuantumError` | 要扩展的量子错误 |

将错误扩展到更大的量子比特系统。

> **注意（0.4.1 实测）**：两个单比特错误 `expand()` 后 `qubit_num()` **仍为 1**（与"扩展到更大系统"的直觉不符）。构造两比特乘积信道请使用 `tensor()`。

#### QuantumError.compose

```python
compose(quantum_error: QuantumError) -> QuantumError
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| quantum_error | `QuantumError` | 要组合的量子错误 |

将错误与另一个量子错误组合。

> **使用引导（0.4.1 实测）**：`expand`/`compose`/`tensor` 仅在**两个错误比特数相同**时可用——跨比特数组合（如 2q 与 1q）会抛 `RuntimeError: expand/compose qubit num error`；且两个 1 比特错误 `expand` 后比特数不变（结果非张量）。构造多比特乘积信道请统一使用 `tensor`。

#### QuantumError.qubit_num

```python
qubit_num() -> int
```

错误影响的量子比特数。

#### QuantumError.error_type

```python
error_type() -> NoiseOpType
```

错误表示的类型（Kraus 矩阵或噪声线路）。

#### QuantumError.error_circuit

```python
error_circuit(qubits: list[int]) -> QCircuit
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 应用错误线路的量子比特索引 |

错误的线路表示。

#### QuantumError.error_karus

```python
error_karus(qubits: list[int]) -> Karus
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 获取 Kraus 矩阵的量子比特索引（**必传**） |

返回单个 `Karus` 对象（通过 `karus_matrices()` 取矩阵列表、`qubits()` 取比特、`remap()` 重映射）。

### core.Karus、core.QuantumError 与 quantum_info.Kraus 的区分（勿混淆）

pyqpanda3 里有**三个名字相近但完全不同的类**：

| | `core.QuantumError` | `core.Karus` | `quantum_info.Kraus` |
|---|---|---|---|
| 模块 | `pyqpanda3.core` | `pyqpanda3.core` | `pyqpanda3.quantum_info` |
| 定位 | 面向用户的**错误对象**，可挂载到 NoiseModel | core 噪声体系的**内部数据类** | 量子信道的 **Kraus 数学表示**（QuantumChannel 子类） |
| 产生方式 | 工厂函数（`depolarizing_error` 等）、`QuantumError(karus_matrices=...)`、`QuantumError(probabilities=...)` | `QuantumError.error_karus(qubits)` 返回；虽可直接构造（但见下方限制） | `Kraus([numpy 矩阵, ...])`、`Kraus(Matrix)`、由 `Chi/Choi/SuperOp/PTM` 转换 |
| 核心能力 | 挂载到 NoiseModel 施加噪声 | 查看 / `remap` 搬运信道数据 | `evolve(state)` 态演化、表示间相互转换 |
| 可否挂 NoiseModel | ✅ | ❌ 实测三条路径（`QuantumError(k)`、两种 `add_*`）均以 `TypeError` 拒绝 Karus 实例 | ❌ 同样被 `TypeError` 拒绝 |
| 有无 `evolve` | ❌ | ❌ | ✅（作用于 `DensityMatrix`） |

**典型误连**：把 `quantum_info.Kraus`（数学表示，用于态演化计算）当成噪声信道去挂 NoiseModel，或把 `core.Karus`（内部数据类）当成可挂载错误——两者都会以 `TypeError` 失败。施加噪声的正确入口是 `QuantumError`（工厂函数或 `karus_matrices`）。

**联系**：`error_karus()` 把 `QuantumError` 内部的信道导出为 `Karus`；反过来，若要把导出的信道重新变成可挂载对象，应提取矩阵列表重建（放弃 Karus 对象本身）：

```python
from pyqpanda3.core import NoiseModel, GateType, QuantumError, depolarizing_error

model = NoiseModel()
err = depolarizing_error(0.01)   # 单比特信道示例；替换为你自己的 QuantumError 即可

k = err.error_karus([2])                                   # Karus（数据视图）
qe = QuantumError(karus_matrices=k.karus_matrices())       # 重建 QuantumError
model.add_quantum_error(qe, GateType.CNOT, [2, 3])         # 单比特 error 挂双比特门用完整比特列表

print(k.qubits(), len(k.karus_matrices()))                 # [2] 4（去极化信道含 4 个算符）
```

**构造与挂载注意事项**（0.4.1 实测）：

- `Karus.__init__` **不校验**矩阵长度与比特数匹配、嵌套规整性——错误长度会静默构造成功，失真在运行统计中才暴露。构造后应自校验 `len(m) == 4 ** len(qubits)`；
- 2 比特 error 挂 2 比特门（如 CNOT）恒抛 `tensor qubit num error`（`add_all_qubit_quantum_error` 与 `add_quantum_error(qe, gate, [q0, q1])` 均抛）；2 比特信道请拆成两个 1 比特信道分别挂载；
- 标准用法模板（Karus 形状自检工厂、Kraus 算符一致性 + TP 完备性自检工厂）见补充指南"正确使用规范与标准模板"节：[量子噪声信道Karus说明](../../supplements/量子噪声信道Karus说明.md)，生成涉及 Karus/Kraus 的代码时必须套用该模板（含 R1–R4 自检与 R5 表述口径）。

> **使用引导（0.4.1 实测）**：`error_karus()` 返回的矩阵**不要**当作模拟器实际执行信道的权威依据——实测中它与模拟器行为存在偏差（如振幅阻尼的 E1 为标准式的转置、去极化矩阵标度对应另一种参数化口径）。校验噪声信道行为时，请以模拟器实际运行结果（如带噪 `run` 后的统计量）为准。

## NoiseOpType

噪声操作表示类型的枚举。

| 值 | 说明 |
|-------|-------------|
| `KARUS_MATRIICES` | 通过 Kraus 矩阵表示的错误 |
| `NOISE` | 通过噪声线路表示的错误 |

## 错误工厂函数

### pauli_x_error

```python
pauli_x_error(prob: float) -> QuantumError
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prob | `float` | 泡利-X 错误的概率 |

创建单量子比特泡利-X（比特翻转）错误信道。以概率 $p$ 应用 $X$ 门。

$$\mathcal{E}(\rho) = (1-p)\rho + p X\rho X$$

### pauli_y_error

```python
pauli_y_error(prob: float) -> QuantumError
```

创建泡利-Y（比特相位翻转）错误信道。

$$\mathcal{E}(\rho) = (1-p)\rho + p Y\rho Y$$

### pauli_z_error

```python
pauli_z_error(prob: float) -> QuantumError
```

创建泡利-Z（相位翻转）错误信道。

$$\mathcal{E}(\rho) = (1-p)\rho + p Z\rho Z$$

### depolarizing_error

```python
depolarizing_error(prob: float) -> QuantumError
```

创建去极化错误信道。以概率 $p$ 将状态替换为最大混合态 $I/2$。

$$\mathcal{E}(\rho) = (1-p)\rho + p\frac{I}{2}$$

### amplitude_damping_error

```python
amplitude_damping_error(prob: float) -> QuantumError
```

创建振幅阻尼（T1 弛豫）错误信道，模拟能量耗散。

$$\mathcal{E}(\rho) = E_0\rho E_0^\dagger + E_1\rho E_1^\dagger$$

其中 $E_0 = \begin{bmatrix} 1 & 0 \\ 0 & \sqrt{1-\gamma} \end{bmatrix}$，$E_1 = \begin{bmatrix} 0 & \sqrt{\gamma} \\ 0 & 0 \end{bmatrix}$。

### phase_damping_error

```python
phase_damping_error(prob: float) -> QuantumError
```

创建相位阻尼（T2 去相位）错误信道，模拟相位相干性的损失。

$$\mathcal{E}(\rho) = \begin{bmatrix} \rho_{00} & (1-\lambda)\rho_{01} \\ (1-\lambda)\rho_{10} & \rho_{11} \end{bmatrix}$$

> **实测语义（0.4.1，与上式不同）**：`phase_damping_error(λ)` 的实际信道对相干性的衰减因子为 $\sqrt{1-\lambda}$ 且带相位翻转（|+⟩ 态经 λ=0.5 信道后 ρ01 由 0.5 变为 −0.354=−0.5·√(1−λ)）。做 T2 相关建模时请用判别实验自校准；需要真正的 T1 弛豫请用 `amplitude_damping_error`。

### decoherence_error

```python
decoherence_error(T1: float, T2: float, time_param: float) -> QuantumError
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| T1 | `float` | T1（振幅阻尼）弛豫时间 |
| T2 | `float` | T2（相位阻尼）去相位时间 |
| time_param | `float` | 门操作时间 |

创建组合退相干错误，同时模拟 T1（振幅阻尼）和 T2（相位阻尼）过程。

> **实测语义（0.4.1）**：相干部分按 $e^{-t/T_2}$ 每门累积，但 **T1 弛豫部分不服从朴素 $e^{-t/T_1}$ 每门累积**（实测挂 50 个门后 P(1)≈0.995，远高于朴素预期的 0.607）。做逐门退相干累加建模前，请先用自家门序列做标定实验，不要直接按教科书公式换算。

## 另见

- [模拟器](simulator.md) -- 含噪声量子模拟器
- [枚举](enums.md) -- 用于指定门类型的 GateType
- [线路](circuit.md) -- QCircuit 和 QProg
