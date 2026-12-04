# 线路 -- Qubit, CBit, Operation, QGate, QCircuit, QProg

pyqpanda3 中量子线路构建的 API 参考。这些类构成了描述量子计算的核心构建模块：量子比特引用、操作、门、线路和程序。

---

## Qubit

表示由数字地址标识的量子比特（qubit）。`Qubit` 对象是构建门和线路时使用的轻量级句柄。

### 签名

```python
Qubit(qubit: int)
```

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 量子比特的整数地址（索引）。 |

### 方法

| 方法 | 返回类型 | 说明 |
|--------|-------------|-------------|
| `get_qubit_addr()` | `int` | 返回此量子比特的地址（索引）。 |

### 特殊方法

- `__int__()` -- 将量子比特转换为其整数地址。
- `__repr__()` -- 返回字符串表示，例如 `Qubit(0)`。

### 示例

```python
from pyqpanda3.core import Qubit

q0 = Qubit(0)
q1 = Qubit(1)

print(q0)               # Qubit(0)
print(int(q0))          # 0
print(q0.get_qubit_addr())  # 0
```

### 另见

- [CBit](#cbit) -- 经典比特类。
- [QCircuit](#qcircuit) -- 线路操作量子比特索引。

---

## CBit

表示用于存储测量结果的经典比特。与 `Qubit` 类似，它是由数字地址标识的轻量级句柄。

### 签名

```python
CBit(addr: int)
```

> 参数为位置参数（positional-only）。

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| addr | `int` | 经典比特的整数地址（索引）。 |

### 方法

| 方法 | 返回类型 | 说明 |
|--------|-------------|-------------|
| `get_cbit_addr()` | `int` | 返回此经典比特的地址（索引）。 |

### 特殊方法

- `__int__()` -- 将经典比特转换为其整数地址。
- `__repr__()` -- 返回字符串表示，例如 `CBit(0)`。

### 示例

```python
from pyqpanda3.core import CBit

c0 = CBit(0)
c1 = CBit(1)

print(c0)               # CBit(0)
print(int(c0))          # 0
print(c0.get_cbit_addr())  # 0
```

### 另见

- [Qubit](#qubit) -- 量子比特类。
- [measure](measurement.md) -- 测量操作将量子比特映射到经典比特。


---

## QGate

表示量子门操作。`QGate` 继承自 `Operation` 基类，并添加了门特有的功能，如矩阵表示、门类型、参数、dagger 和幂运算以及控制量子比特管理。

### 签名

`QGate` 实例通过模块级门工厂函数（如 `H`、`X`、`CNOT`、`RX` 等）创建，而非直接调用 `QGate` 构造函数。

```python
# 通过工厂函数的典型构造方式
gate = H(0)                    # 单量子比特门
gate = CNOT(0, 1)              # 双量子比特门
gate = RX(0, 3.14)             # 参数化门
```

### 方法

#### qubits_num

```python
qubits_num() -> int
```

返回此门作用的总量子比特数（包括目标和控制量子比特）。

#### qubits

```python
qubits() -> list[int]
```

返回目标量子比特索引。

#### control_qubits

```python
control_qubits() -> list[int]
```

返回此门的控制量子比特索引。

#### target_qubits

```python
target_qubits() -> list[int]
```

返回目标量子比特索引。

#### dagger

```python
dagger() -> QGate
```

返回一个新的 `QGate`，是该门的厄米共轭（adjoint）。原始门不会被修改。

#### is_dagger

```python
is_dagger() -> bool
```

如果此门处于 dagger（伴随）形式则返回 `True`。

#### power

```python
power(k: float) -> QGate
```

返回一个新门，表示此门的 `k` 次幂。`k` 接受浮点数（实测 0.4.1 `rx.power(0.5)`、`H(0).power(0.5)=√H` 均可用，内部幺正合成为 `U4`）；整数指数同样支持。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| k | `int` | 指数。 |

#### clear_control

```python
clear_control() -> None
```

移除此门的所有控制量子比特。

#### control

```python
control(qubit: int) -> QGate
control(qubits: list[int]) -> QGate
```

向此门添加一个或多个控制量子比特。返回一个新的 `QGate`，原始门不会被修改。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 要添加的单个控制量子比特索引。 |
| qubits | `list[int]` | 要添加的控制量子比特索引列表。 |

#### matrix

```python
matrix(expanded: bool = False) -> numpy.ndarray
```

返回此门的矩阵表示。当 `expanded` 为 `True` 时，矩阵扩展到包含控制量子比特的完整量子比特空间。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| expanded | `bool` | 是否返回扩展矩阵（默认 `False`）。 |

#### gate_type

```python
gate_type() -> GateType
```

返回此门的 `GateType` 枚举值。

#### remap

```python
remap(mapping: dict[int, int]) -> QGate
remap(mapping: list[int]) -> QGate
```

返回**就地修改后的门自身引用**（`remapped is gate` 为 `True`），量子比特索引根据映射重新映射；调用后原门对象也会变化。0.5.1 实测与 `QProg.remap` 一致。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| mapping | `dict[int, int]` 或 `list[int]` | 将旧量子比特索引映射到新索引的字典，或位置 `i` 给出量子比特 `i` 的新索引的列表。 |

> **使用引导**：`remap` 的 list 映射按**量子比特地址**索引，映射列表长度应覆盖最大 qubit 地址 +1（即 `qubits_num()`）。❌ 不建议传长度不足的映射列表（如对高地址门传过短列表，可能引发异常）；✅ 推荐传完整长度的映射（如 `CNOT(0, 1).remap([2, 3])` 将门重映射到比特 2、3，实测正常）。跨对象批量重映射优先用 `QProg.remap`。

#### parameters

```python
parameters() -> list[float]
```

返回此门的参数列表（非参数化门为空列表）。

#### set_parameters

```python
set_parameters(params: list[float]) -> None
```

设置此门的参数。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| params | `list[float]` | 新的参数值。 |

#### name

```python
name() -> str
```

返回此门的名称。

### 示例

```python
from pyqpanda3.core import H, X, RX, CNOT

# 基本门属性
h = H(0)
print(h.gate_type())    # GateType.H
print(h.qubits())       # [0]
print(h.qubits_num())   # 1
print(h.name())         # "H"

# 参数化门
rx = RX(0, 1.57)
print(rx.parameters())  # [1.57]
rx.set_parameters([3.14])
print(rx.parameters())  # [3.14]

# Dagger（伴随）
h_dag = h.dagger()
print(h_dag.is_dagger())  # True

# 幂
rx_squared = rx.power(2)

# 控制量子比特
cnot = CNOT(0, 1)
print(cnot.control_qubits())  # []
print(cnot.target_qubits())   # [0,1]

# 向单量子比特门添加控制
controlled_h = H(0).control(2)
print(controlled_h.control_qubits())  # [2]

# 添加多个控制
controlled_x = X(0).control([2, 3])
print(controlled_x.control_qubits())  # [2, 3]

# 清除控制
controlled_x.clear_control()
print(controlled_x.control_qubits())  # []

# 矩阵表示
mat = H(0).matrix()
print(mat.shape)  # (2, 2)
```

### 另见

- [量子门](gates.md) -- 门工厂函数完整列表。
- [GateType](enums.md#gatetype) -- 门类型枚举。

---

## QCircuit

表示量子线路：一个有序的量子门操作序列。线路可以使用 `<<` 运算符组合，支持 dagger、控制、深度分析和矩阵计算等操作。

### 签名

```python
QCircuit()                    # 空线路
QCircuit(qubits_num: int)     # 具有指定寄存器大小的线路
QCircuit(circuit: QCircuit)   # 拷贝构造函数
```

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits_num | `int` | 要在线路寄存器中分配的量子比特数。 |
| circuit | `QCircuit` | 要拷贝的现有线路。 |

### 方法

#### size

```python
size() -> int
```

返回线路中的操作数量。

#### append

```python
append(gate: QGate) -> None
append(circuit: QCircuit) -> None
```

向此线路追加一个门或另一个线路。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| gate | `QGate` | 要追加的量子门。 |
| circuit | `QCircuit` | 要追加的线路。 |

#### clear

```python
clear() -> None
```

移除此线路中的所有操作。

#### matrix

```python
matrix() -> numpy.ndarray
```

返回整个线路的幺正矩阵表示。

#### qubits

```python
qubits() -> list[int]
```

返回此线路中使用的量子比特索引列表。

#### target_qubits

```python
target_qubits() -> list[int]
```

返回此线路中使用的目标量子比特索引。

#### control_qubits

```python
control_qubits() -> list[int]
```

返回此线路中使用的控制量子比特索引。

#### dagger

```python
dagger() -> QCircuit
```

返回一个新的 `QCircuit`，其中每个门被替换为其厄米共轭。原始线路不会被修改。

#### control

```python
control(qubit: int) -> QCircuit
control(qubits: list[int]) -> QCircuit
```

向整个线路添加一个或多个控制量子比特。返回一个新的 `QCircuit`，原始线路不会被修改。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 要添加的单个控制量子比特索引。 |
| qubits | `list[int]` | 要添加的控制量子比特索引列表。 |

#### clear_control

```python
clear_control() -> None
```

移除此线路的所有控制量子比特。

#### set_name

```python
set_name(name: str) -> None
```

为线路设置自定义名称。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| name | `str` | 要分配的名称。 |

#### name

```python
name() -> str
```

返回线路的名称。

#### operations

```python
operations() -> list
```

返回线路中的所有操作列表（可能包含 `QGate` 和嵌套的 `QCircuit` 对象）。

#### gate_operations

```python
gate_operations(only_q2: bool = False) -> list[QGate]
```

返回所有门级操作，展平嵌套线路。当 `only_q2` 为 `True` 时，仅返回双量子比特门。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| only_q2 | `bool` | 如果为 `True`，仅返回双量子比特门（默认 `False`）。 |

#### num_2q_gate

```python
num_2q_gate() -> int
```

返回线路中双量子比特门的数量。

#### depth

```python
depth(only_q2: bool = False) -> int
```

返回线路深度（顺序门层数）。当 `only_q2` 为 `True` 时，仅考虑双量子比特门。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| only_q2 | `bool` | 如果为 `True`，仅使用双量子比特门计算深度（默认 `False`）。 |

#### count_ops

```python
count_ops(only_q2: bool = False) -> dict[str, int]
```

返回将门名称映射到其出现次数的字典。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| only_q2 | `bool` | 如果为 `True`，仅统计双量子比特门（默认 `False`）。 |

#### get_register_size

```python
get_register_size() -> int
```

返回为此线路分配的量子比特寄存器大小。

#### expand

```python
expand() -> QCircuit
```

返回一个新线路，其中所有嵌套子线路被展平为门序列。

#### originir

```python
originir(precision: int = 8) -> str
```

返回线路的 OriginIR 字符串表示。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| precision | `int` | 参数值的浮点精度（默认 `8`）。 |

#### remap

```python
remap(mapping: list[int]) -> QCircuit
remap(mapping: dict[int, int]) -> QCircuit
```

返回**就地修改后的线路自身引用**（`remapped is circuit` 为 `True`），量子比特索引根据映射重新映射；调用后原线路对象也会变化。0.5.1 实测与 `QProg.remap` 一致。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| mapping | `list[int]` 或 `dict[int, int]` | 将旧量子比特索引映射到新索引的列表或字典。 |

> **使用引导**：`remap` 的 list 映射按**量子比特地址**索引，映射列表长度应覆盖最大 qubit 地址 +1。❌ 不建议传长度不足的映射列表；✅ 推荐传完整长度的映射（如 `circ.remap([2, 3])` 将线路重映射到比特 2、3，实测正常）。

### 运算符

#### `<<`（左移）

追加一个门或线路。返回线路本身，支持链式调用。

```python
circuit << gate         # 追加一个 QGate
circuit << other_circ   # 追加一个 QCircuit
```

### 特殊方法

- `__str__()` -- 返回基于文本的线路图。
- `__lshift__()` -- 实现 `<<` 运算符用于追加门和线路。

### 示例

#### 基本线路构建

```python
from pyqpanda3.core import QCircuit, H, X, CNOT, T

# 创建空线路
circ = QCircuit()

# 使用 << 追加门
circ << H(0) << CNOT(0, 1)

print(circ.size())   # 2
print(circ.qubits()) # [0, 1]
```

#### 带寄存器大小的线路

```python
from pyqpanda3.core import QCircuit, H, CNOT, X

circ = QCircuit(3)
circ << H(0) << CNOT(0, 1) << X(2)

print(circ.get_register_size())  # 3
print(circ.size())               # 3
```

#### 组合线路

```python
from pyqpanda3.core import QCircuit, H, CNOT, T, S

# 子线路 A
sub_a = QCircuit()
sub_a << H(0) << CNOT(0, 1)

# 子线路 B
sub_b = QCircuit()
sub_b << T(0) << S(1)

# 使用 << 组合
full = QCircuit()
full << sub_a << sub_b

print(full.size())  # 4
```

#### 分析：深度和门计数

```python
from pyqpanda3.core import QCircuit, H, CNOT, T

circ = QCircuit()
circ << H(0) << H(1) << CNOT(0, 1) << T(0) << T(1)

print(circ.depth())          # 3 (H 层, CNOT 层, T 层)
print(circ.depth(only_q2=True))  # 1 (仅 CNOT 层)
print(circ.num_2q_gate())    # 1
print(circ.count_ops())      # {'H': 2, 'CNOT': 1, 'T': 2}
```

#### Dagger 和控制

```python
from pyqpanda3.core import QCircuit, H, CNOT, RX

circ = QCircuit()
circ << H(0) << CNOT(0, 1) << RX(1, 1.57)

# 整个线路的 dagger
circ_dag = circ.dagger()

# 向整个线路添加控制量子比特
ctrl_circ = QCircuit()
ctrl_circ << H(0) << CNOT(0, 1)
ctrl_cir2 = ctrl_circ.control([2])

print(ctrl_cir2.control_qubits())  # [2]
```

#### 矩阵表示

```python
from pyqpanda3.core import QCircuit, H, X

circ = QCircuit()
circ << H(0) << X(1)

mat = circ.matrix()
print(mat.shape)  # (4, 4)
```

#### OriginIR 输出

```python
from pyqpanda3.core import QCircuit, H, CNOT, RX

circ = QCircuit()
circ << H(0) << CNOT(0, 1) << RX(1, 1.57)

print(circ.originir())
```

#### 重映射量子比特

```python
from pyqpanda3.core import QCircuit, H, CNOT

circ = QCircuit()
circ << H(0) << CNOT(0, 1)

# ✅ 推荐写法：list 映射按地址索引，长度覆盖最大 qubit 地址 +1
remapped = circ.remap([2, 3])
print(remapped.qubits())  
```

### 另见

- [QProg](#qprog) -- 量子程序（线路加测量和控制流）。
- [QGate](#qgate) -- 量子门类。
- [量子门](gates.md) -- 门工厂函数完整列表。
- [OriginIR](../intermediate_compiler/originir.md) -- OriginIR 中间表示。

---

## QProg

表示量子程序：一个完整的量子计算，可以包括门、线路、测量和动态控制流（经典条件分支和循环）。`QProg` 是提交程序到模拟器或量子硬件时使用的顶级容器。

### 签名

```python
QProg()                                       # 空程序
QProg(qubits_num: int)                        # 具有指定量子比特数的程序
QProg(prog: QProg)                            # 拷贝构造函数
QProg(originir_src: str, is_file: bool = False)  # 从 OriginIR 源码或文件
QProg(node: QCircuit)                         # 从 QCircuit
```

### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits_num | `int` | 要分配的量子比特数。 |
| prog | `QProg` | 要拷贝的现有程序。 |
| originir_src | `str` | OriginIR 源码字符串或文件路径。 |
| is_file | `bool` | 如果为 `True`，`originir_src` 被视为文件路径（默认 `False`）。 |
| node | `QCircuit` | 用于初始化程序的线路。 |

### 方法

#### qubits_num

```python
qubits_num() -> int
```

返回程序中使用的量子比特数。

#### cbits_num

```python
cbits_num() -> int
```

返回程序中使用的经典比特数。

#### qubits

```python
qubits() -> list[int]
```

返回程序中使用的量子比特索引。

#### cbits

```python
cbits() -> list[int]
```

返回程序中使用的经典比特索引。

#### operations

```python
operations() -> list
```

返回程序中的所有操作（门、测量、子程序等）。

#### gate_operations

```python
gate_operations(only_q2: bool = False) -> list[QGate]
```

返回所有门级操作，展平嵌套结构。当 `only_q2` 为 `True` 时，仅返回双量子比特门。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| only_q2 | `bool` | 如果为 `True`，仅返回双量子比特门（默认 `False`）。 |

#### name

```python
name() -> str
```

返回程序的名称。

#### get_measure_nodes

```python
get_measure_nodes() -> list
```

返回程序中的所有测量节点。

#### get_measure_qubits_cbits

```python
get_measure_qubits_cbits() -> list[tuple[Qubit, CBit]]
```

按程序顺序返回每处测量对应的（量子比特，经典比特）对象对；嵌套子程序中的测量同样包含，重复的量子比特或经典比特按原样保留。（pyqpanda3 0.4.x 起新增）

#### flatten

```python
flatten() -> QProg
```

返回一个新程序，其中所有嵌套子程序被展平为扁平序列。

#### to_circuit

```python
to_circuit() -> QCircuit
```

将程序转换为 `QCircuit`（不包括测量操作）。

#### count_ops

```python
count_ops(only_q2: bool = False) -> dict[str, int]
```

返回将操作名称映射到其计数的字典。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| only_q2 | `bool` | 如果为 `True`，仅统计双量子比特门（默认 `False`）。 |

#### depth

```python
depth(only_q2: bool = False) -> int
```

返回程序深度（顺序门层数）。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| only_q2 | `bool` | 如果为 `True`，仅使用双量子比特门计算深度（默认 `False`）。 |

#### clear

```python
clear() -> None
```

移除程序中的所有操作。

#### append

```python
append(gate: QGate) -> None
append(circuit: QCircuit) -> None
append(prog: QProg) -> None
append(measure: MeasureNode) -> None
```

向程序追加一个操作。接受门、线路、程序和测量节点。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| gate | `QGate` | 要追加的量子门。 |
| circuit | `QCircuit` | 要追加的线路。 |
| prog | `QProg` | 要追加的程序。 |
| measure | `MeasureNode` | 要追加的测量节点。 |

#### remap

```python
remap(remap_qubits: list[int], remap_cbits: list[int] = []) -> QProg   # 0.5.0 起可省略
remap(remap_qubits: dict[int, int], remap_cbits: dict[int, int] = {}) -> QProg
```

> **适用版本：pyqpanda3 >= 0.5.0** — list 重载的 `remap_cbits` 变为可选（默认 `[]`）：省略时**保持经典比特索引不变**，不再丢弃经典比特映射；非空 list 仍须覆盖程序使用的 cbit 数。

返回**就地修改后的程序自身引用**（`remapped is prog` 为 `True`），其量子比特和经典比特索引被重新映射；调用后原程序对象也会变化。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| remap_qubits | `list[int]` 或 `dict[int, int]` | 量子比特索引映射。list 按已用 qubit 排序后的位置一一对应；dict 按 key 查找，未出现的 qubit 保持不变。 |
| remap_cbits | `list[int]` 或 `dict[int, int]` | 经典比特索引映射。list 按已用 cbit 排序后的位置一一对应；dict 按 key 查找。**0.5.0 起 list 重载可省略（默认 `[]`）**：省略时保持经典比特索引不变；非空 list 须覆盖程序 cbit 数。**适用版本：pyqpanda3 >= 0.5.0** |

**0.4.1/0.5.1 实测语义**：`remap` 为**就地修改并返回自身引用**（`remapped is prog` 为 `True`，调用后原变量的 `qubits()/cbits()` 也变为新索引）。因此请始终以 `remapped = prog.remap(...)` 方式承接结果，且不要依赖调用前的原对象状态；下方示例的输出注释均以返回对象为准。

**remap 使用引导**：list 映射的长度须覆盖最大 qubit 地址 +1（`QProg.remap` 内部按 `qubits_num()` 分配，按地址索引安全）。❌ 不建议对 `QGate.remap`/`QCircuit.remap` 传长度不足的映射列表（其内部向量按已用比特数分配，映射高地址比特时可能异常）；✅ 推荐传完整长度映射或统一使用 `QProg.remap`。

**list 映射规则**：`remap_qubits` 的位置按排序后的已用 qubit 列表一一对应。

```
prog = QProg() << H(60) << X(61) << CNOT(60, 62)
# 已用 qubits = [60, 61, 62]（排序后）
# remap_qubits = [0, 1, 2]
#   位置 0 → qubit 60 → 0
#   位置 1 → qubit 61 → 1
#   位置 2 → qubit 62 → 2
```

**验证规则**：
- 无负值
- 目标值无重复
- list 重载时映射列表长度 ≥ 已用 qubit/cbit 数

**0.5.0 默认 remap_cbits 行为**（适用版本：pyqpanda3 >= 0.5.0）：

```python
prog = QProg()
prog << H(0) << CNOT(0, 1) << measure(0, 0) << measure(1, 1)

remapped = prog.remap([1, 0])          # 省略 remap_cbits（0.5.0 起合法，默认 []）
print(remapped.qubits(), remapped.cbits())   # [1, 0] [0, 1]：cbit 索引保持不变，不再被丢弃
```

#### originir

```python
originir(precision: int = 8) -> str
```

返回程序的 OriginIR 字符串表示。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| precision | `int` | 参数值的浮点精度（默认 `8`）。 |

#### to_instruction

```python
to_instruction(backend: ChipBackend, offset: int = 1, is_scheduling: bool = False, compensate_pulse: bool = True) -> str
```

将程序转换为与指定后端兼容的 JSON 指令字符串。

> **前置条件（务必遵守）**：`to_instruction` 只接受**后端原生门集**程序（原生门集为 `X1`、`RZ`、`RPHI`、`CZ`、`BARRIER`、`ECHO`、`IDLE`）。程序含 `H`、`CNOT` 等非原生门时直接调用会抛 `RuntimeError: virtual_z: The prog contains QGate other than X1, RZ, RPHI, CZ, BARRIER, ECHO and IDLE`。
>
> ✅ **正确用法**：先用 `decompose` 把程序转到原生门集，再导出：
>
> ```python
> from pyqpanda3.transpilation import decompose
> native = decompose(prog, basic_gates=["RZ", "X1", "CZ"])
> json_instr = native.to_instruction(chip_backend, offset=1)
> ```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| backend | `ChipBackend` | ChipBackend 配置对象，包含芯片拓扑、门集、时序等信息，用于指令格式化。 |
| offset | `int` | 量子比特索引偏移（默认 `1`）。 |
| is_scheduling | `bool` | 是否包含调度信息（默认 `False`）。 |
| compensate_pulse | `bool` | 是否将后端的 CZ 虚拟-Z 相位补偿折叠进指令流（默认 `True`）；需保留原始相位时显式传 `False`。 |

### 运算符

#### `<<`（左移）

追加一个门、线路、程序或测量节点。返回程序本身，支持链式调用。

```python
prog << gate          # 追加一个 QGate
prog << circuit       # 追加一个 QCircuit
prog << other_prog    # 追加一个 QProg
prog << measure_node  # 追加一个 MeasureNode
```

### 特殊方法

- `__str__()` -- 返回程序的基于文本的线路图。

### 示例

#### 带测量的基本程序

```python
from pyqpanda3.core import QProg, H, CNOT, measure

prog = QProg()
prog << H(0) << CNOT(0, 1) << measure(0, 0) << measure(1, 1)

print(prog.qubits_num())  # 2
print(prog.cbits_num())   # 2
print(prog.qubits())      # [0, 1]
print(prog.cbits())       # [0, 1]
```

#### 从 OriginIR 创建程序

```python
from pyqpanda3.core import QProg

# 从 OriginIR 字符串
ir_source = """
QINIT 2
CREG 2
H q[0]
CNOT q[0],q[1]
MEASURE q[0],c[0]
MEASURE q[1],c[1]
"""
prog = QProg(ir_source)
print(prog.originir())
```

#### 从 QCircuit 创建程序

```python
from pyqpanda3.core import QProg, QCircuit, H, CNOT, measure

circ = QCircuit()
circ << H(0) << CNOT(0, 1)

prog = QProg(circ)
prog << measure(0, 0) << measure(1, 1)
```

#### 分析：深度和门计数

```python
from pyqpanda3.core import QProg, H, CNOT, RX, T

prog = QProg()
prog << H(0) << H(1) << CNOT(0, 1) << RX(1, 0.5) << T(0)

print(prog.depth())          # 3
print(prog.depth(only_q2=True))  # 1
print(prog.count_ops())      # {'H': 2, 'CNOT': 1, 'RX': 1, 'T': 1}
```

#### 展平并转换为线路

```python
from pyqpanda3.core import QProg, QCircuit, H, CNOT

# 嵌套结构
sub = QCircuit()
sub << H(0) << CNOT(0, 1)

prog = QProg()
prog << sub << H(2)

# 展平为线性门序列
flat_prog = prog.flatten()

# 转换为线路（不包括测量）
circ = prog.to_circuit()
print(circ.qubits())  # [0, 1, 2]
```

#### 重映射量子比特和经典比特

```python
from pyqpanda3.core import QProg, H, CNOT, X, measure

# 构造使用大编号 qubit 的线路
prog = QProg()
prog << H(60) << X(61) << CNOT(60, 62)
prog << measure(60, 5) << measure(61, 6)

print('qbits:', prog.qubits())     # [60, 61, 62]
print('cbits:', prog.cbits())      # [5, 6]

# === list 映射（qubits + cbits 同时 remap）===
remapped = prog.remap([0, 1, 2], [0, 1])
# H(60)→H(0), X(61)→X(1), CNOT(60,62)→CNOT(0,2)
# measure(60,5)→measure(0,0), measure(61,6)→measure(1,1)
print('qbits:', remapped.qubits()) # [0, 1, 2]
print('cbits:', remapped.cbits())  # [0, 1]

# === dict 稀疏映射（只 remap 部分 qubit/cbit）===
prog2 = QProg()
prog2 << H(60) << CNOT(60, 62) << measure(60, 5)
remapped2 = prog2.remap({60: 0, 62: 1}, {5: 0})
print('qbits:', remapped2.qubits())    # [0, 1]
print('cbits:', remapped2.cbits())     # [0]
```

#### 导出为后端指令

```python
from pyqpanda3.core import QProg, H, CNOT, measure
from pyqpanda3.transpilation import ChipBackend, decompose

prog = QProg()
prog << H(0) << CNOT(0, 1) << measure(0, 0) << measure(1, 1)

# to_instruction 仅接受后端原生门集（X1/RZ/RPHI/CZ/BARRIER/ECHO/IDLE）程序，
# 含 H/CNOT 时必须先 decompose，否则抛 virtual_z RuntimeError
native_prog = decompose(prog, basic_gates=["RZ", "X1", "CZ"])

chip_backend = ChipBackend()
json_instr = native_prog.to_instruction(chip_backend, offset=1, is_scheduling=False)
print(json_instr)
```

#### 获取测量节点

```python
from pyqpanda3.core import QProg, H, measure

prog = QProg()
prog << H(0) << measure(0, 0)

measure_nodes = prog.get_measure_nodes()
print(len(measure_nodes))  # 1
```

### 另见

- [QCircuit](#qcircuit) -- 量子线路（仅包含门的容器）。
- [QGate](#qgate) -- 量子门类。
- [MeasureNode](measurement.md) -- 测量节点类。
- [动态线路](dynamic-circuit.md) -- `QProg` 的条件和循环构造。
- [OriginIR](../intermediate_compiler/originir.md) -- OriginIR 中间表示。
- [模拟器](simulator.md) -- 在模拟器上运行程序。

---

## 线路文本绘制

> **推荐口径**：优先使用 `QProg`/`QCircuit` 的 `draw` 方法生成线路图字符串（导入 pyqpanda3 时自动注入），需要打印到终端时用 `print`：
>
> ```python
> from pyqpanda3.core import QProg, H, CNOT
>
> prog = QProg()
> prog << H(0) << CNOT(0, 1)
>
> text_output = prog.draw('text')    # ASCII 文本线路图
> latex_output = prog.draw('latex')  # LaTeX 源码线路图
> print(text_output)
> ```
>
> 参数与输出格式的完整说明见 [visualization/circuit.md](../visualization/circuit.md) 的 draw 小节。

### draw_qprog（内部实现函数，不建议直接依赖）

`prog.draw` 的底层实现是 `pyqpanda3.core.draw_qprog`，同时接受 `QProg` 与 `QCircuit`：

```python
draw_qprog(qprog: QProg, p: PIC_TYPE = PIC_TYPE.TEXT, expend_map: dict[str, int] = {'all': 1}, param_show: bool = False, with_logo: bool = False, line_length: int = 100, output_file: str = '', encode: str = 'utf-8') -> str
draw_qprog(circuit: QCircuit, p: PIC_TYPE = PIC_TYPE.TEXT, ...) -> str
```

仅在对 `expend_map`/`with_logo`/`output_file` 等进阶参数有明确需求时才使用它；常规文本/LaTeX 输出一律用 `prog.draw('text'/'latex')`。
