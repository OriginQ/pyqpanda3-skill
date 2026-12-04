# 随机线路生成

随机线路生成和量子基准测试工具的 API 参考。

> **适用版本**：`random_qcircuit(qubits, depth, gate_type)` 从 pyqpanda3 0.4.x 起可用；
> `random_qprog` 以及 `random_qcircuit` / `random_qprog` 的 `topology` 重载从
> pyqpanda3 0.5.1 起公开。0.5.0 没有这些 Python 绑定。

## random_qcircuit

生成具有指定量子比特、深度和门类型的随机量子线路。

### 签名

```python
random_qcircuit(qubits: list[int], depth: int, gate_type: list[str]) -> QCircuit
random_qcircuit(
    qubits: list[int],
    depth: int,
    gate_type: list[str],
    topology: list[list[int]],
) -> QCircuit
```

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 线路中包含的量子比特索引列表 |
| depth | `int` | 线路的深度（门层数） |
| gate_type | `list[str]` | 用于生成的门类型字符串列表，例如 `["H", "CNOT"]`；空列表表示使用默认门集合 |
| topology | `list[list[int]]` | 0.5.1 重载参数。允许使用芯片边列表，例如 `[[0, 1], [1, 2]]` |

### 返回

`QCircuit` — 随机生成的量子线路。

### 示例

```python
from pyqpanda3.core import random_qcircuit

# 在量子比特 [0, 1, 2] 上生成一个深度为 5、使用 H 和 CNOT 门的随机线路
circ = random_qcircuit([0, 1, 2], 5, ["H", "CNOT"])
print(f"Circuit depth: {circ.depth()}")
print(f"Gate count: {circ.count_ops()}")
```

使用 topology 时，所有双量子比特门都只能落在指定边上：

```python
from pyqpanda3.core import random_qcircuit

topology = [[2, 5], [5, 9]]
circ = random_qcircuit([2, 5, 9], 20, ["CZ"], topology)

allowed = {tuple(sorted(edge)) for edge in topology}
for gate in circ.gate_operations():
    if len(gate.qubits()) == 2:
        assert tuple(sorted(gate.qubits())) in allowed
```

## random_qprog

> **适用版本**：pyqpanda3 >= 0.5.1。返回 `QProg`；底层使用与
> `random_qcircuit` 相同的随机线路生成器。

生成具有指定量子比特、深度和门类型的随机量子程序。

### 签名

```python
random_qprog(
    qubits: list[int],
    depth: int,
    gate_type: list[str],
) -> QProg
random_qprog(
    qubits: list[int],
    depth: int,
    gate_type: list[str],
    topology: list[list[int]],
) -> QProg
```

Python 绑定没有公开 C++ 默认值，前三个参数都必须显式传入。不能省略
`gate_type`，也不能只传 `qubits` 和 `depth`。

### 参数

| 参数 | 类型 | 说明 |
|------|------|------|
| qubits | `list[int]` | 程序中使用的量子比特索引列表，不能重复 |
| depth | `int` | 随机线路的目标深度 |
| gate_type | `list[str]` | 候选门类型列表；空列表表示使用默认门集合 |
| topology | `list[list[int]]` | 可选允许边列表；所有双量子比特门只能生成在边上 |

### 返回

`QProg` — 随机生成的量子程序。

### 示例

```python
from pyqpanda3.core import QProg, random_qprog

prog = random_qprog([0, 1, 2], 5, ["H", "CNOT"])
assert isinstance(prog, QProg)
assert prog.count_ops()
```

拓扑约束示例：

```python
from pyqpanda3.core import random_qprog

qubits = [40, 49, 50]
topology = [[40, 49], [49, 50]]
prog = random_qprog(qubits, 8, ["CZ"], topology)

allowed = {tuple(sorted(edge)) for edge in topology}
double_gates = [
    gate for gate in prog.gate_operations()
    if len(gate.qubits()) == 2
]
assert double_gates
assert all(tuple(sorted(gate.qubits())) in allowed for gate in double_gates)
```

### topology 约束

- topology 使用 `[[u, v], ...]` 边列表，格式与芯片拓扑查询结果一致。
- 边中的两个量子比特都必须出现在 `qubits` 参数中。
- 边不能连接同一量子比特，量子比特索引必须为非负整数。
- 单量子比特门可以作用于 `qubits` 中的任意量子比特。
- 双量子比特门只能作用于 topology 中的边。
- 当候选门包含双量子比特门但 topology 为空时，调用会抛 `ValueError`。

### 随机性与可复现性

`random_qprog` 没有 `seed` 参数，不保证多次调用得到相同线路。需要可复现随机
线路时，应使用带 `seed` 参数的 `QV`。

## QV — 量子体积基准测试

生成给定配置的量子体积（QV, Quantum Volume）基准测试线路。

### 签名

```python
QV(num_qubit: int, depth: int, seed: int) -> QCircuit
```

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| num_qubit | `int` | QV 测试的量子比特数 |
| depth | `int` | 线路的深度（层数） |
| seed | `int` | 用于可重复性的随机种子 |

### 返回

`QCircuit` — 量子体积基准测试线路。

### 示例

```python
from pyqpanda3.core import QV

# 计算 4 量子比特、深度 4 线路的量子体积
qv = QV(num_qubit=4, depth=4, seed=42)
print(f"Quantum Volume: {qv}")
```

### 数学背景

量子体积是一个单一数值指标，用于衡量量子处理器的整体能力。它考虑了量子比特数、门保真度、连接性和软件性能。QV 协议运行宽度为 $n$、深度为 $d = n$ 的随机线路，检查重输出概率是否超过 $2/3$。

$$QV = 2^{\min(n, d)}$$

其中 $n$ 是重输出测试通过的最大量子比特数。

## direct_twirl

对量子程序执行直接旋转（随机编译），将其分解为随机泡利帧序列。

### 签名

```python
direct_twirl(
    input_circ: QProg,
    twirled_gate: str = "CNOT",
    seed: int = 0
) -> QProg
```

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| input_circ | `QProg` | 要旋转的输入量子程序 |
| twirled_gate | `str` | 用于旋转的门类型（默认 `"CNOT"`）。支持：`"CNOT"`、`"CZ"` |
| seed | `int` | 随机种子（默认 0） |

### 返回

`QProg` — 旋转后的量子程序。

### 示例

```python
from pyqpanda3.core import H, CNOT, direct_twirl, QProg

# 构建简单程序
prog = QProg()
prog << H(0) << CNOT(0, 1)

# 应用直接旋转
twirled = direct_twirl(prog, "CNOT", 42)
print(f"Original gates: {prog.count_ops()}")
print(f"Twirled gates: {twirled.count_ops()}")
```

### 数学背景

旋转通过用随机泡利算符共轭将一般量子信道转换为泡利信道。对于信道 $\mathcal{E}$：

$$\mathcal{E}_T(\rho) = \frac{1}{4^n}\sum_{P \in \{I,X,Y,Z\}^n} P\mathcal{E}(P\rho P)P$$

这简化了错误表征并支持错误缓解技术。

## 另见

- [线路](circuit.md) — QCircuit 类
- [程序](circuit.md) — QProg 类
- [量子门](gates.md) — GateType 枚举
- [模拟器](simulator.md) — 量子模拟器
