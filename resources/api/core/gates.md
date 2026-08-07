# 量子门

pyqpanda3 中所有量子门函数的 API 参考。每个门函数返回一个 `QGate` 对象，可组合到 `QCircuit` 和 `QProg` 结构中。

> **注意：** 本文件所有门函数均为 pybind11 绑定（重载不暴露具名签名，`inspect.signature()` 不可用），但**接受关键字调用**——关键字必须与下方参数表列出的参数名一致（按参数名匹配）。个别绑定参数名恰为 Python 保留字（如 `U3`/`U4` 的 `lambda`），无法以关键字形式传入，此类参数请用位置调用；推荐一律使用位置调用。

## QGate 类

`QGate` 是所有门工厂函数返回的基础类型。

### 签名

```python
class QGate
```

### 方法

| 方法 | 签名 | 说明 |
|--------|-----------|-------------|
| `qubits_num` | `qubits_num() -> int` | 门作用的量子比特数 |
| `qubits` | `qubits() -> list[int]` | 门作用的所有量子比特索引 |
| `control_qubits` | `control_qubits() -> list[int]` | 控制量子比特索引 |
| `target_qubits` | `target_qubits() -> list[int]` | 目标量子比特索引 |
| `dagger` | `dagger() -> QGate` | 返回门的 dagger（共轭转置） |
| `is_dagger` | `is_dagger() -> bool` | 门是否处于 dagger 形式 |
| `power` | `power(k: float) -> QGate` | 将门提升到幂次 |
| `clear_control` | `clear_control() -> None` | 移除所有控制量子比特 |
| `control` | `control(qubit: int) -> QGate` | 添加单个控制量子比特，返回受控门 |
| `control` | `control(qubits: list[int]) -> QGate` | 添加多个控制量子比特，返回受控门 |
| `matrix` | `matrix(expanded: bool = False) -> numpy.ndarray` | 幺正矩阵表示；若 `expanded` 为 True，扩展至完整系统大小 |
| `gate_type` | `gate_type() -> GateType` | 标识门类型的枚举值 |
| `remap` | `remap(qubit_map: dict[int, int]) -> QGate` | 使用映射字典重索引量子比特 |
| `remap` | `remap(qubit_list: list[int]) -> QGate` | 使用有序列表重索引量子比特 |
| `parameters` | `parameters() -> list[float]` | 门参数 |
| `set_parameters` | `set_parameters(params: list[float]) -> None` | 设置门参数 |
| `name` | `name() -> str` | 门名称字符串 |

## 单量子比特门

### H — Hadamard 门

```python
H(qubit: int) -> QGate
```

应用 Hadamard 门，创建等概率叠加态。

$$H = \frac{1}{\sqrt{2}}\begin{bmatrix} 1 & 1 \\ 1 & -1 \end{bmatrix}$$

```python
from pyqpanda3.core import H, CPUQVM, QProg, measure

qvm = CPUQVM()
prog = QProg()
prog << H(0)
prog << measure(0, 0)
qvm.run(prog, 1000)
result = qvm.result()
print(result.get_counts())
```

运行结果：

```
{'0': 543, '1': 457}
```


### X — 泡利-X（NOT）

```python
X(qubit: int) -> QGate
```

比特翻转（NOT）门。

$$X = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$$

### Y — 泡利-Y

```python
Y(qubit: int) -> QGate
```

$$Y = \begin{bmatrix} 0 & -i \\ i & 0 \end{bmatrix}$$

### Z — 泡利-Z

```python
Z(qubit: int) -> QGate
```

相位翻转门。

$$Z = \begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}$$

### I — 恒等门

```python
I(qubit: int) -> QGate
```

恒等门（无操作）。

$$I = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$$

### S — 相位门

```python
S(qubit: int) -> QGate
```

$$S = \begin{bmatrix} 1 & 0 \\ 0 & i \end{bmatrix}$$

### T — T 门（π/8 门）

```python
T(qubit: int) -> QGate
```

$$T = \begin{bmatrix} 1 & 0 \\ 0 & e^{i\pi/4} \end{bmatrix}$$

### X1 — SX 门

```python
X1(qubit: int) -> QGate
```

$$X1 = \frac{1}{\sqrt{2}}\begin{bmatrix} 1 & -i \\ -i & 1 \end{bmatrix}$$

### Y1

```python
Y1(qubit: int) -> QGate
```

$$Y1 = \frac{1}{\sqrt{2}}\begin{bmatrix} 1 & -1 \\ 1 & 1 \end{bmatrix}$$

### Z1

```python
Z1(qubit: int) -> QGate
```

$$Z1 = \frac{1}{\sqrt{2}}\begin{bmatrix} 1-i & 0 \\ 0 & 1+i \end{bmatrix}$$

### P — 相位门（参数化）

```python
P(qubit: int, theta: float) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 目标量子比特索引 |
| theta | `float` | 旋转角度（弧度） |

$$P(\theta) = \begin{bmatrix} 1 & 0 \\ 0 & e^{i\theta} \end{bmatrix}$$

### RX — 绕 X 轴旋转

```python
RX(qubit: int, theta: float) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 目标量子比特索引 |
| theta | `float` | 旋转角度（弧度） |

$$R_X(\theta) = e^{-i\theta X/2} = \begin{bmatrix} \cos(\theta/2) & -i\sin(\theta/2) \\ -i\sin(\theta/2) & \cos(\theta/2) \end{bmatrix}$$

### RY — 绕 Y 轴旋转

```python
RY(qubit: int, theta: float) -> QGate
```

$$R_Y(\theta) = e^{-i\theta Y/2} = \begin{bmatrix} \cos(\theta/2) & -\sin(\theta/2) \\ \sin(\theta/2) & \cos(\theta/2) \end{bmatrix}$$

### RZ — 绕 Z 轴旋转

```python
RZ(qubit: int, theta: float) -> QGate
```

$$R_Z(\theta) = e^{-i\theta Z/2} = \begin{bmatrix} e^{-i\theta/2} & 0 \\ 0 & e^{i\theta/2} \end{bmatrix}$$

### RPHI — R-Phi 门

```python
RPHI(control: int, theta: float, phi: float) -> QGate
```

> **注意**: `RPhi` 是一种变分门（`VQGate`），具有不同的签名。它**并非** `RPHI` 的别名。详见[变分门](variational-gate.md)。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| control | `int` | 目标量子比特索引 |
| theta | `float` | 旋转角度 |
| phi | `float` | 相位角度 |

$$R_{\text{PHI}}(\theta, \phi) = \begin{bmatrix} \cos(\theta/2) & -i e^{-i\phi}\sin(\theta/2) \\ -i e^{i\phi}\sin(\theta/2) & \cos(\theta/2) \end{bmatrix}$$

### U1

```python
U1(qubit: int, theta: float) -> QGate
```

单参数门，等价于 $P(\theta)$。

### U2

```python
U2(qubit: int, theta: float, phi: float) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 目标量子比特索引 |
| theta | `float` | 第一个角度参数 |
| phi | `float` | 第二个角度参数 |

$$U2(\theta, \phi) = \frac{1}{\sqrt{2}}\begin{bmatrix} 1 & -e^{i\phi} \\ e^{i\theta} & e^{i(\theta+\phi)} \end{bmatrix}$$

### U3

```python
U3(qubit: int, theta: float, phi: float, lambda: float) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 目标量子比特索引 |
| theta | `float` | 旋转角度 |
| phi | `float` | 第一个相位 |
| lambda | `float` | 第二个相位 |

$$U3(\theta, \phi, \lambda) = \begin{bmatrix} \cos(\theta/2) & -e^{i\lambda}\sin(\theta/2) \\ e^{i\phi}\sin(\theta/2) & e^{i(\phi+\lambda)}\cos(\theta/2) \end{bmatrix}$$

### U4

```python
U4(qubit: int, theta: float, phi: float, lambda: float, gamma: float) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 目标量子比特索引 |
| theta | `float` | 第一个角度 |
| phi | `float` | 第二个角度 |
| lambda | `float` | 第三个角度 |
| gamma | `float` | 第四个角度 |

$$U4(\theta, \phi, \lambda, \gamma) = \begin{bmatrix}
e^{i(\theta - \phi/2 - \gamma/2)}\cos(\lambda/2) & -e^{i(\theta - \phi/2 + \gamma/2)}\sin(\lambda/2) \\
e^{i(\theta + \phi/2 - \gamma/2)}\sin(\lambda/2) & e^{i(\theta + \phi/2 + \gamma/2)}\cos(\lambda/2)
\end{bmatrix}$$

### IDLE

```python
IDLE(qubit: int, nanoseconds: float) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 目标量子比特索引 |
| nanoseconds | `float` | 延迟持续时间（纳秒） |

## 双量子比特门

### CNOT — 受控非门

```python
CNOT(qubit1: int, qubit2: int) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit1 | `int` | 控制量子比特索引 |
| qubit2 | `int` | 目标量子比特索引 |

$$\text{CNOT} = \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 1 & 0 \end{bmatrix}$$

```python
from pyqpanda3.core import H, CNOT, CPUQVM, QProg, measure

qvm = CPUQVM()
prog = QProg()
# 创建 Bell 态
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)
qvm.run(prog, 1000)
print(qvm.result().get_counts())
```

运行结果：

```
{'00': 524, '11': 476}
```


### CZ — 受控-Z 门

```python
CZ(qubit1: int, qubit2: int) -> QGate
```

$$\text{CZ} = \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & -1 \end{bmatrix}$$

### CP — 受控相位门

```python
CP(control: int, target: int, theta: float) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| control | `int` | 控制量子比特索引 |
| target | `int` | 目标量子比特索引 |
| theta | `float` | 相位角度（弧度） |

$$\text{CP}(\theta) = \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & e^{i\theta} \end{bmatrix}$$

### CR — 受控旋转（CP 的别名）

```python
CR(control: int, target: int, theta: float) -> QGate
```

等价于 `CP`。

### CRX — 受控 RX 门

```python
CRX(control: int, target: int, theta: float) -> QGate
```

### CRY — 受控 RY 门

```python
CRY(control: int, target: int, theta: float) -> QGate
```

### CRZ — 受控 RZ 门

```python
CRZ(control: int, target: int, theta: float) -> QGate
```

### SWAP

```python
SWAP(qubit1: int, qubit2: int) -> QGate
```

$$\text{SWAP} = \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \end{bmatrix}$$

### ISWAP

```python
ISWAP(qubit1: int, qubit2: int) -> QGate
```

$$\text{iSWAP} = \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 0 & i & 0 \\ 0 & i & 0 & 0 \\ 0 & 0 & 0 & 1 \end{bmatrix}$$

### SQISWAP — 平方根 iSWAP 门

```python
SQISWAP(qubit1: int, qubit2: int) -> QGate
```

$$\text{SQISWAP} = \begin{bmatrix}
1 & 0 & 0 & 0 \\
0 & \frac{1}{\sqrt{2}} & \frac{i}{\sqrt{2}} & 0 \\
0 & \frac{i}{\sqrt{2}} & \frac{1}{\sqrt{2}} & 0 \\
0 & 0 & 0 & 1
\end{bmatrix}$$

### ECHO

```python
ECHO(qubit: int, param: float = 0.0) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 目标量子比特索引 |
| param | `float` | 回波参数（默认 0.0） |

### CU — 受控 U 门

```python
CU(control: int, target: int, theta: float, phi: float, lambda: float, gamma: float) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| control | `int` | 控制量子比特索引 |
| target | `int` | 目标量子比特索引 |
| theta | `float` | 旋转角度 |
| phi | `float` | 第一个相位 |
| lambda | `float` | 第二个相位 |
| gamma | `float` | 第三个相位 |

### RXX — 绕 XX 旋转

```python
RXX(control: int, target: int, theta: float) -> QGate
```

$$R_{XX}(\theta) = e^{-i\theta X \otimes X / 2} =
\begin{bmatrix}
\cos(\theta/2) & 0 & 0 & -i\sin(\theta/2) \\
0 & \cos(\theta/2) & -i\sin(\theta/2) & 0 \\
0 & -i\sin(\theta/2) & \cos(\theta/2) & 0 \\
-i\sin(\theta/2) & 0 & 0 & \cos(\theta/2)
\end{bmatrix}$$

### RYY — 绕 YY 旋转

```python
RYY(control: int, target: int, theta: float) -> QGate
```

$$R_{YY}(\theta) = e^{-i\theta Y \otimes Y / 2} =
\begin{bmatrix}
\cos(\theta/2) & 0 & 0 & i\sin(\theta/2) \\
0 & \cos(\theta/2) & -i\sin(\theta/2) & 0 \\
0 & -i\sin(\theta/2) & \cos(\theta/2) & 0 \\
i\sin(\theta/2) & 0 & 0 & \cos(\theta/2)
\end{bmatrix}$$

### RZZ — 绕 ZZ 旋转

```python
RZZ(control: int, target: int, theta: float) -> QGate
```

$$R_{ZZ}(\theta) = e^{-i\theta Z \otimes Z / 2} =
\begin{bmatrix}
e^{-i\theta/2} & 0 & 0 & 0 \\
0 & e^{i\theta/2} & 0 & 0 \\
0 & 0 & e^{i\theta/2} & 0 \\
0 & 0 & 0 & e^{-i\theta/2}
\end{bmatrix}$$

### RZX — 绕 ZX 旋转

```python
RZX(control: int, target: int, theta: float) -> QGate
```

$$R_{ZX}(\theta) = e^{-i\theta Z \otimes X / 2} =
\begin{bmatrix}
\cos(\theta/2) & 0 & -i\sin(\theta/2) & 0 \\
0 & \cos(\theta/2) & 0 & i\sin(\theta/2) \\
-i\sin(\theta/2) & 0 & \cos(\theta/2) & 0 \\
0 & i\sin(\theta/2) & 0 & \cos(\theta/2)
\end{bmatrix}$$

## 多量子比特门

### TOFFOLI — CCX（受控-受控-非门）

```python
TOFFOLI(qubit1: int, qubit2: int, qubit3: int) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit1 | `int` | 第一个控制量子比特 |
| qubit2 | `int` | 第二个控制量子比特 |
| qubit3 | `int` | 目标量子比特 |

当且仅当两个控制量子比特都为 $|1\rangle$ 时翻转目标量子比特。

## 特殊门

### BARRIER

```python
BARRIER(qubits: list[int]) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要施加屏障的量子比特索引 |

在转译期间阻止跨屏障的优化。

### MS — Molmer-Sorensen 门

```python
MS(qubit1: int, qubit2: int) -> QGate
```

用于囚禁离子量子计算的双量子比特纠缠门。

$$\text{MS} = \frac{1}{\sqrt{2}}\begin{bmatrix}
1 & 0 & 0 & -i \\
0 & 1 & -i & 0 \\
0 & -i & 1 & 0 \\
-i & 0 & 0 & 1
\end{bmatrix}$$

### Oracle

```python
Oracle(qubits: list[int], matrix: numpy.ndarray) -> QGate
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | Oracle 作用的量子比特索引 |
| matrix | `numpy.ndarray` | 复数幺正矩阵 |

从给定的幺正矩阵创建自定义门。

```python
import numpy as np
from pyqpanda3.core import Oracle

# 从幺正矩阵创建 2 量子比特 oracle
mat = np.eye(4, dtype=complex)
gate = Oracle([0, 1], mat)
```


## 门操作

所有 `QGate` 对象支持以下操作：

### Dagger（共轭转置）

```python
from pyqpanda3.core import H

gate = H(0)
dg = gate.dagger()  # Hermitian conjugate
```


### Control（控制）

```python
from pyqpanda3.core import X

gate = X(1)
cgate = gate.control([0])  # CNOT with qubit 0 as control
```


### Power（幂）

```python
from pyqpanda3.core import S

gate = S(0)
t_gate = gate.power(2)  # S^2 = Z
```


## 另见

- [线路](circuit.md) — QCircuit 和 QProg 用于组合门
- [枚举](enums.md) — GateType 枚举
- [变分门](variational-gate.md) — 参数化门变体

---

## create_gate

通过指定名称、目标量子比特和参数来创建量子门。这是一个通用工厂函数，可以动态构造任何支持的门类型。

### 签名

```python
create_gate(gate_name: str, qubits: list[int], params: list[float]) -> QGate
```

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| gate_name | `str` | 要创建的门名称（如 `"H"`、`"RX"`、`"CNOT"`） |
| qubits | `list[int]` | 目标量子比特索引列表 |
| params | `list[float]` | 参数值列表（非参数化门传空列表） |

### 示例

```python
from pyqpanda3.core import create_gate

# 在量子比特 0 上创建 Hadamard 门
h = create_gate("H", [0], [])

# 在量子比特 1 上创建角度为 1.57 的 RX 旋转门
rx = create_gate("RX", [1], [1.57])

# 创建 CNOT 门，控制=0，目标=1
cnot = create_gate("CNOT", [0, 1], [])
```

