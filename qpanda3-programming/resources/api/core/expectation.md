# 期望值 — 哈密顿量与泡利期望值

期望值计算函数的 API 参考。这些函数计算可观测量算符相对于量子程序制备的量子态的期望值。

## expval_hamiltonian

计算哈密顿量算符相对于给定程序制备的量子态的期望值。

### 签名

```python
expval_hamiltonian(
    prog: QProg,
    hamiltonian: Hamiltonian,
    shots: int = 1,
    model: NoiseModel = NoiseModel(),
    used_threads: int = 4,
    backend: str = "CPU",
    init_state: list[complex] = []
) -> float
```

> **适用版本：pyqpanda3 >= 0.5.0** — 新增可选参数 `init_state`（默认 `[]`，表示默认初态 `|0…0>`）。

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 制备态的量子程序 |
| hamiltonian | `Hamiltonian` | 哈密顿量算符 |
| shots | `int` | 测量 shot 数（默认 1） |
| model | `NoiseModel` | 模拟的噪声模型（默认理想） |
| used_threads | `int` | 并行线程数（默认 4） |
| backend | `str` | 计算后端：`"CPU"` 或 `"GPU"`（默认 `"CPU"`） |
| init_state | `list[complex]` | 起始态矢量，替代默认的 `\|0...0>`（默认 `[]` 即 `\|0…0>`）。长度为 `2^n` 且须归一化；`n` 为 `prog` 声明/使用的量子比特数，跳过态制备时用 `I` 等不改变初态的门声明比特，不要用空 `QProg`。**适用版本：pyqpanda3 >= 0.5.0** |

### 返回

`float` — 哈密顿量的期望值 $\langle\psi|H|\psi\rangle$。

### 示例

```python
from pyqpanda3.core import H, CNOT, RX, QProg, expval_hamiltonian
from pyqpanda3.hamiltonian import PauliOperator
from pyqpanda3.hamiltonian import Hamiltonian

# 构建态制备线路
prog = QProg()
prog << H(0) << CNOT(0, 1) << RX(0, 0.5)

# 定义哈密顿量：H = 0.5 * Z0 Z1 + 0.3 * X0
pauli_op = PauliOperator({"Z0 Z1": 0.5, "X0": 0.3})
ham = Hamiltonian(pauli_op)

# 计算期望值
exp_val = expval_hamiltonian(prog, ham, shots=1000)
print(f"Expectation value: {exp_val}")
```

### 数学背景

期望值计算如下：

$$\langle H \rangle = \langle\psi|H|\psi\rangle = \sum_i c_i \langle\psi|P_i|\psi\rangle$$

其中 $H = \sum_i c_i P_i$ 是分解为泡利项的形式。

## expval_pauli_operator

计算泡利算符相对于给定程序制备的量子态的期望值。

### 签名

```python
expval_pauli_operator(
    prog: QProg,
    pauli_operator: PauliOperator,
    shots: int = 1,
    model: NoiseModel = NoiseModel(),
    used_threads: int = 4,
    backend: str = "CPU",
    init_state: list[complex] = []
) -> float
```

> **适用版本：pyqpanda3 >= 0.5.0** — 新增可选参数 `init_state`（默认 `[]`，表示默认初态 `|0…0>`）。

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| prog | `QProg` | 制备态的量子程序 |
| pauli_operator | `PauliOperator` | 泡利算符 |
| shots | `int` | 测量 shot 数（默认 1） |
| model | `NoiseModel` | 模拟的噪声模型（默认理想） |
| used_threads | `int` | 并行线程数（默认 4） |
| backend | `str` | 计算后端：`"CPU"` 或 `"GPU"`（默认 `"CPU"`） |
| init_state | `list[complex]` | 起始态矢量，替代默认的 `\|0...0>`（默认 `[]` 即 `\|0…0>`）。长度为 `2^n` 且须归一化；`n` 为 `prog` 声明/使用的量子比特数，跳过态制备时用 `I` 等不改变初态的门声明比特，不要用空 `QProg`。**适用版本：pyqpanda3 >= 0.5.0** |

### 返回

`float` — 泡利算符的期望值。

### 示例

```python
from pyqpanda3.core import H, QProg, expval_pauli_operator
from pyqpanda3.hamiltonian import PauliOperator

prog = QProg()
prog << H(0)

# 定义泡利算符：Z0
pauli_op = PauliOperator({"Z0": 1.0})

# 计算期望值（对于 |+> 态应该约为 0）
exp_val = expval_pauli_operator(prog, pauli_op, shots=1000)
print(f"Expectation of Z on |+>: {exp_val}")
```

## init_state：指定起始态（0.5.0 新增）

> **适用版本：pyqpanda3 >= 0.5.0**

`expval_hamiltonian` 与 `expval_pauli_operator` 均新增可选参数 `init_state`，用于**跳过重复的态制备**：直接以给定态矢量作为期望值计算的起点，而不是默认的 `|0...0>`。

- 类型：`list[complex]`；默认 `[]`，表示使用默认初态 `|0…0>`；
- 长度必须为 `2^n`（`n` 为 `prog` 声明/使用的量子比特数），且应为归一化态矢量；
- **跳过态制备时**：`prog` 需声明与 `init_state` 长度一致的比特数；推荐用恒等门声明（如 `QProg() << I(0) << I(1)`，不改变初态）。不要用空 `QProg`（它不声明比特）搭配 `init_state`；
- 典型来源：先前仿真得到的态（如 `QResult.get_state_vector()` 的返回值），或手工构造的已知态；
- 两函数均为**最后一个参数**，可按位置或关键字传入；
- 模拟器实例的 `CPUQVM.expval_*` 方法使用该实例已注册的 `init_state`（与 `run` 同一初态），详见 [simulator.md](simulator.md)。

```python
import numpy as np
from pyqpanda3.core import QProg, I, expval_pauli_operator
from pyqpanda3.hamiltonian import PauliOperator

# 以 Bell 态为起点：用 I 门声明 2 个量子比特（I 门不改变初态）
bell = np.array([1, 0, 0, 1], dtype=complex) / np.sqrt(2)
op = PauliOperator({"Z0 Z1": 1.0})
prog = QProg() << I(0) << I(1)
print(expval_pauli_operator(prog, op, init_state=list(bell)))   # 约 1.0
```

## 另见

- [哈密顿量](../hamiltonian/hamiltonian.md) — Hamiltonian 类
- [泡利算符](../hamiltonian/pauli-operator.md) — PauliOperator 类
- [模拟器](simulator.md) — CPUQVM 也提供 expval 方法（已弃用）
- [VQCircuit](../vqcircuit/vqcircuit.md) — 带梯度计算的变分线路
