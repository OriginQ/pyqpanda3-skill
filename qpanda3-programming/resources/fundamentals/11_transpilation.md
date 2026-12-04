# 量子线路编译

学习如何使用 pyqpanda3 的编译模块将抽象量子线路转换为硬件可执行的形式。本教程涵盖芯片拓扑建模、线路路由、门分解以及完整的编译流程。

<strong>前置条件：</strong> [量子线路构建](03_circuit_construction.md) —— 在学习本教程之前，您应该能够熟练构建 `QProg` 和 `QCircuit` 对象。

---

## 目录

- [为什么需要编译](#为什么需要编译)
- [编译流程](#编译流程)
- [1. 芯片拓扑](#_1-芯片拓扑)
  - [1.1 什么是芯片拓扑？](#_1-1-什么是芯片拓扑)
  - [1.2 generate_topology()](#_1-2-generate-topology)
  - [1.3 拓扑类型](#_1-3-拓扑类型)
  - [1.4 自定义拓扑](#_1-4-自定义拓扑)
- [2. Transpiler 类](#_2-transpiler-类)
  - [2.1 创建 Transpiler](#_2-1-创建-transpiler)
  - [2.2 使用边列表的 transpile()](#_2-2-使用边列表的-transpile)
  - [2.3 使用后端对象的 transpile()](#_2-3-使用后端对象的-transpile)
  - [2.4 优化级别](#_2-4-优化级别)
  - [2.5 初始量子比特映射](#_2-5-初始量子比特映射)
  - [2.6 指定基本门集](#_2-6-指定基本门集)
- [3. 门分解](#_3-门分解)
  - [3.1 为什么要分解门？](#_3-1-为什么要分解门)
  - [3.2 decompose(prog, basic_gates)](#_3-2-decompose-prog-basic-gates)
  - [3.3 decompose(circuit, basic_gates)](#_3-3-decompose-circuit-basic-gates)
  - [3.4 decompose(matrix, qubits)](#_3-4-decompose-matrix-qubits)
  - [3.5 分解规则](#_3-5-分解规则)
- [4. 综合应用](#_4-综合应用)
  - [4.1 完整编译工作流](#_4-1-完整编译工作流)
  - [4.2 编译前后对比](#_4-2-编译前后对比)
  - [4.3 面向真实硬件的编译](#_4-3-面向真实硬件的编译)
- [5. 实际示例](#_5-实际示例)
  - [5.1 编译 GHZ 线路](#_5-1-编译-ghz-线路)
  - [5.2 编译随机线路](#_5-2-编译随机线路)
  - [5.3 分解酉矩阵](#_5-3-分解酉矩阵)
  - [5.4 自定义拓扑和门集](#_5-4-自定义拓扑和门集)
- [6. 性能考虑](#_6-性能考虑)
- [7. API 快速参考](#_7-api-快速参考)
- [总结](#总结)

---

## 为什么需要编译

当您在 pyqpanda3 中编写量子线路时，您使用**抽象门集**来表达计算——可以使用 `core` 模块提供的 37 种以上的门。例如，您可以使用 `CNOT(0, 3)` 在量子比特 0 和 3 之间施加受控非门，或使用 `SWAP(1, 4)` 交换量子比特 1 和 4 的状态。

然而，真实的量子硬件存在三个基本限制：

<strong>1. 原生门集。</strong> 量子处理器并不直接实现所有门。大多数超导芯片只支持一小组基本门，例如 `{U3, CZ}` 或 `{RZ, X1, CNOT}`。像 `SWAP` 或 `TOFFOLI` 这样的门必须在执行前分解为原生门的序列。

<strong>2. 量子比特连接性。</strong> 物理量子比特按特定拓扑排列。双量子比特门只能应用于物理上相邻的量子比特之间。如果您的线路包含 `CNOT(0, 3)`，但硬件只连接量子比特 0-1、1-2 和 2-3，则编译器必须插入 SWAP 操作，将逻辑交互通过物理连接进行路由。

<strong>3. 门保真度和相干性。</strong> 不同的量子比特和门类型有不同的错误率。优秀的编译器会将逻辑量子比特放置在保真度最高的物理量子比特上，并最小化双量子比特门的总数。

如果没有编译，为理想化量子计算机编写的线路无法在真实硬件上运行。编译模块通过将您的抽象线路转换为满足硬件约束的线路（同时保持其逻辑行为）来弥合这一差距。

```mermaid
flowchart LR
    subgraph "抽象线路"
        A1["H(0)"]
        A2["CNOT(0,3)"]
        A3["T(1)"]
        A4["SWAP(0,2)"]
    end

    subgraph "编译"
        T["Transpiler"]
    end

    subgraph "硬件线路"
        B1["RZ(0, pi/2)"]
        B2["X1(0)"]
        B3["CNOT(0,1)"]
        B4["CNOT(1,2)"]
        B5["CNOT(2,3)"]
        B6["CNOT(1,2)"]
        B7["CNOT(0,1)"]
        B8["RZ(1, pi/4)"]
    end

    A1 --> T
    A2 --> T
    A3 --> T
    A4 --> T
    T --> B1
    T --> B2
    T --> B3
    T --> B4
    T --> B5
    T --> B6
    T --> B7
    T --> B8

    style T fill:#50c878,color:#fff,stroke:#2d8a4e
```

---

## 编译流程

pyqpanda3 中的编译由多个阶段组成，每个阶段解决一个或多个硬件约束：

```mermaid
flowchart TD
    INPUT["输入 QProg / QCircuit"]

    subgraph "阶段 1：门分解"
        D1["非原生门<br/>分解为<br/>基本门集"]
    end

    subgraph "阶段 2：拓扑路由"
        D2["量子比特映射<br/>和 SWAP 插入<br/>使用 SABRE 算法"]
    end

    subgraph "阶段 3：优化"
        D3["门消除<br/>和线路<br/>简化"]
    end

    OUTPUT["输出 QProg"]

    INPUT --> D1
    D1 --> D2
    D2 --> D3
    D3 --> OUTPUT

    style INPUT fill:#4a90d9,color:#fff
    style OUTPUT fill:#50b86c,color:#fff
    style D1 fill:#f4a460,color:#fff
    style D2 fill:#f4a460,color:#fff
    style D3 fill:#f4a460,color:#fff
```

**门分解**将不在目标硬件原生门集中的门进行重写。例如，一个 `TOFFOLI` 门可能会被分解为六个 `CNOT` 门加上若干单量子比特旋转门。

**拓扑路由**将逻辑量子比特映射到物理量子比特，并在需要时插入 SWAP 门。pyqpanda3 使用 SABRE（SWAP-based BidiREctional 启发式搜索）算法，该算法效率高且能产生高质量的映射。

**优化**应用局部重写规则来消除冗余门对（例如，连续两个 `H` 门等价于恒等操作）并合并相邻的单量子比特旋转门。

`transpilation` 模块导出的三个函数分别对应此流程的不同部分：

| 函数 | 用途 |
|------|------|
| `generate_topology(n, type)` | 生成用于测试的合成芯片拓扑 |
| `Transpiler().transpile(...)` | 完整流程：分解、路由和优化 |
| `decompose(...)` | 独立的门分解（不进行路由） |

---

## 1. 芯片拓扑

### 1.1 什么是芯片拓扑？

芯片拓扑描述了哪些物理量子比特对可以直接执行双量子比特门。它用**边列表**表示：一组 `[qubit_a, qubit_b]` 对，表示量子比特 `a` 和 `b` 物理上相连。

例如，4 量子比特线性链的拓扑为：

```
[0, 1], [1, 2], [2, 3]
```

直观表示为：

```
q0 --- q1 --- q2 --- q3
```

4 量子比特方形（网格）拓扑增加了对角连接：

```
q0 --- q1
 |      |
q2 --- q3
```

拓扑决定了路由问题。在线性链中，非相邻量子比特之间的任何双量子比特门都需要 SWAP 门将逻辑状态移到一起。在全连接拓扑中，不需要路由，因为每个量子比特对都直接相连。

### 1.2 generate_topology()

pyqpanda3 提供 `generate_topology()` 来创建用于测试和实验的合成拓扑边列表。您无需手动构建常见拓扑的边列表。

```python
from pyqpanda3.transpilation import generate_topology

# 生成 4 量子比特的线性链拓扑
topo = generate_topology(4, "linear")
print(topo)
# [[0, 1], [1, 2], [2, 3]]
```

<strong>签名：</strong>

```
generate_topology(num_qubits: int, topology_type: str) -> list
```

<strong>参数：</strong>

| 参数 | 类型 | 说明 |
|------|------|------|
| `num_qubits` | `int` | 拓扑中物理量子比特的数量 |
| `topology_type` | `str` | 拓扑布局类型（见下文） |

<strong>返回值：</strong> 表示物理连接的 `[qubit_a, qubit_b]` 对列表。

### 1.3 拓扑类型

支持以下拓扑类型：

| 类型 | 说明 | 适用场景 |
|------|------|----------|
| `"linear"` | 链式：q0-q1-q2-...-q(n-1) | 简单测试线路 |
| `"square"` | 二维网格排列 | 基于网格的量子处理器 |
| `"all-to-all"` | 每个量子比特与其他所有量子比特相连 | 理想化测试 |

#### 线性拓扑

线性链将每个量子比特与其直接邻居相连：

```python
from pyqpanda3.transpilation import generate_topology

topo = generate_topology(5, "linear")
print(topo)
# [[0, 1], [1, 2], [2, 3], [3, 4]]
```

```mermaid
graph LR
    Q0["Q0"] --- Q1["Q1"] --- Q2["Q2"] --- Q3["Q3"] --- Q4["Q4"]

    style Q0 fill:#4a90d9,color:#fff
    style Q1 fill:#4a90d9,color:#fff
    style Q2 fill:#4a90d9,color:#fff
    style Q3 fill:#4a90d9,color:#fff
    style Q4 fill:#4a90d9,color:#fff
```

#### 方形（网格）拓扑

方形拓扑将量子比特排列为二维网格。每个量子比特与其水平和垂直方向的邻居相连：

```python
from pyqpanda3.transpilation import generate_topology

topo = generate_topology(4, "square")
print(topo)
# [[0,1], [0,3], [1,2], [1,4], [2,5],
#  [3,4], [3,6], [4,5], [4,7], [5,8],
#  [6,7], [7,8]]
```

方形拓扑模拟了许多真实的超导芯片，其中量子比特在平面衬底上制造，具有最近邻耦合。

#### 全连接（全对全）拓扑

全连接拓扑将每个量子比特与所有其他量子比特相连：

```python
from pyqpanda3.transpilation import generate_topology

topo = generate_topology(4, "all-to-all")
print(topo)
# [[0,1], [0,2], [0,3], [1,2], [1,3], [2,3]]
```

在全连接的情况下，路由不需要 SWAP 门。这种拓扑适用于独立测试分解或模拟理想化硬件。真实的离子阱量子计算机通常具有全对全连接性。

### 1.4 自定义拓扑

您也可以直接传递自定义边列表。例如，以量子比特 0 为中心的星形图：

```python
custom_topo = [[0, 1], [0, 2], [0, 3], [0, 4]]
```

或者环形（环形）拓扑：

```python
ring_topo = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0]]
```

---

## 2. Transpiler 类

`Transpiler` 类是线路编译的主要入口点。它将门分解、量子比特路由和线路优化组合为单个操作。

### 2.1 创建 Transpiler

创建 `Transpiler` 实例无需参数：

```python
from pyqpanda3.transpilation import Transpiler

transpiler = Transpiler()
```

编译器是无状态的——它在调用之间不保存持久配置。所有参数在编译时提供。

### 2.2 使用边列表的 transpile()

使用编译器最常见的方式是提供描述芯片拓扑的边列表：

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import Transpiler, generate_topology

# 构建需要路由的线路
prog = core.QProg()
prog << core.H(0)
prog << core.CNOT(0, 3)       # 在 4 量子比特链中，量子比特 0 和 3 不相邻
prog << core.measure([0, 3], [0, 3])

# 将芯片拓扑定义为边列表
chip_edges = [[0, 1], [1, 2], [2, 3]]

# 编译：通过线性链路由并分解为基本门
transpiler = Transpiler()
transpiled = transpiler.transpile(
    prog,
    chip_edges,            # 拓扑边列表
    {},                    # 初始映射（空 = 自动）
    2                      # 优化级别
)

print(transpiled)
```

在此示例中，原始线路施加 `CNOT(0, 3)`，但量子比特 0 和 3 在线性链中相隔三跳。SABRE 算法会自动寻找最优的初始映射和路由方案。例如，它可能将逻辑量子比特 0 映射到物理量子比特 3，从而无需插入 SWAP 门即可直接执行 CNOT。最终的编译结果取决于 SABRE 算法的启发式决策。

<strong>签名：</strong>

```
transpiler.transpile(
    prog,                 # QProg：要编译的线路
    chip_topology_edges,  # list of [int, int]：物理连接
    init_mapping,         # dict：初始量子比特映射（空字典表示自动）
    optimization_level,   # int：0、1 或 2
    basic_gates=None      # list of str：目标门集（可选）
) -> QProg
```

<strong>参数：</strong>

| 参数 | 类型 | 说明 |
|------|------|------|
| `prog` | `QProg` | 要编译的量子程序 |
| `chip_topology_edges` | `list[list[int]]` | 芯片拓扑的边列表 |
| `init_mapping` | `dict` | 初始逻辑到物理量子比特映射。传 `{}` 表示自动。 |
| `optimization_level` | `int` | 优化级别：`0` 强制精确合成；`1`/`2` 的近似行为由 `approximation_degree` 控制（`2` 迭代到不动点） |
| `basic_gates` | `list[str]` 或 None | 目标门集名称。如果为 `None`，使用默认门集。 |

### 2.3 指定拓扑与目标门集

面向真实硬件（如 WK_C180，原生门集 RPHI/CZ，线性耦合）编译时，直接把耦合边列表与门集名称传给 `transpile`：

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import Transpiler

# WK_C180 示例：线性耦合拓扑
chip_topology_edges = [[0, 1], [1, 2]]

# 构建线路
prog = core.QProg()
prog << core.H(0) << core.CNOT(0, 1) << core.SWAP(0, 2)
prog << core.measure([0, 1, 2], [0, 1, 2])

# 编译到 WK_C180 门集
transpiler = Transpiler()
transpiled = transpiler.transpile(prog, chip_topology_edges, {}, 2, ["RPHI", "CZ"])
```

编译器根据耦合边列表与门集名称自动完成映射、路由与门集转换。

### 2.4 优化级别

`optimization_level` 参数控制编译器的合成与优化行为（0.4.1 语义）。`level 0` 强制精确合成；`level >= 1` 时由近似强度参数（`approximation_degree`，见 [转译选项与指标](../api/transpilation/transpilation-options.md)）决定双比特门是精确还是近似合成；`level 1` 只执行一次 `unitary_synthesis`，`level 2` 在此基础上迭代到不动点。

| 级别 | 行为 | 适用场景 |
|------|------|----------|
| `0` | 强制精确合成，无近似。 | 调试；需要精确幺正对应 |
| `1` | 执行一次 `unitary_synthesis`，近似强度由 `approximation_degree` 决定。 | 快速编译 |
| `2` | 在级别 1 基础上迭代 `unitary_synthesis` 到不动点（推荐用于硬件执行）。 | 面向硬件的生产线路 |

```python
# 级别 0：强制精确合成
transpiled = transpiler.transpile(prog, chip_edges, {}, 0)

# 级别 1：单次 unitary_synthesis
transpiled = transpiler.transpile(prog, chip_edges, {}, 1)

# 级别 2：迭代到不动点（推荐用于硬件执行）
transpiled = transpiler.transpile(prog, chip_edges, {}, 2)
```

### 2.5 初始量子比特映射

`init_mapping` 参数允许您指定哪个逻辑量子比特应从哪个物理量子比特开始。这是一个将逻辑量子比特索引映射到物理量子比特索引的字典。

> **必须为全映射（实测约束，0.4.1 语义）**：`init_mapping` 只接受两种形态——
> 1. 空字典 `{}`：SABRE 自动分配初始映射（大多数情况够用）；
> 2. 完整映射，且必须同时满足三个条件：**键集合恰好等于程序中被门实际使用的逻辑比特全集**（不是线路声明的宽度，与是否 measure 无关）；**值必须是拓扑中存在的物理比特**；一键不多、一键不少。不存在"部分映射、编译器补齐其余"的能力——部分映射直接抛 `init_mapping size mismatch`。

```python
# 程序：H(0)、CNOT(0, 1)（实际使用逻辑比特 0、1）
prog2 = core.QProg()
prog2 << core.H(0)
prog2 << core.CNOT(0, 1)
prog2 << core.measure([0, 1], [0, 1])

# 将逻辑量子比特 0 映射到物理量子比特 2，逻辑量子比特 1 映射到物理量子比特 0
transpiled = transpiler.transpile(prog2, chip_edges, {0: 2, 1: 0}, 2)
```

常见报错（均为 `RuntimeError`，实测文案）：

| 报错片段 | 原因 |
|------|------|
| `logical qubit is not in program. logical_qubit=1` | 映射的键不在程序实际使用的逻辑比特中（如程序只用 0、3 却映射了 1） |
| `init_mapping size mismatch. init_mapping_size=4, prog_qubits=[0,3], size=2` | 键数不等于程序实际使用的逻辑比特数（即使键值本身是恒等映射也不行） |
| `physical qubit is not in chip topology. physical_qubit=9` | 目标物理比特不在拓扑中 |

您可能需要在以下情况下指定自定义映射：
- 您知道硬件上某些量子比特的保真度更高，希望将重要的逻辑量子比特放置在那里。
- 您要运行多个线路并希望它们使用相同的映射以便比较结果。

> **注意**：固定映射下编译输出仍可能逐次不同（路由阶段存在随机性，接口无随机种子参数），做对比实验时应比对结构而非逐字输出。

### 2.6 指定基本门集

`basic_gates` 参数限制输出线路仅使用指定门集中的门。不在该门集中的任何门都将被分解。**门名必须全大写**，与 `pyqpanda3.core` 构造函数一致（详见 `../supplements/量子线路转译说明.md`）。

> **目标门集可表达性约束（务必注意）**：目标门集必须能表达程序中的所有门。典型陷阱：程序含 `RZ` 而门集没给 `RZ`——转译器无法把 RZ 连续旋转用离散门集精确表示，转译会失败。❌ 不建议：对含 RZ 的程序传 `basic_gates=["H", "S", "T", "CNOT"]` 之类的离散门集（实测会报 `EquivalenceLibrary` 错误，且 H/S/T/CNOT 组合也无法精确合成任意旋转角）。✅ 推荐：门集至少包含一个连续旋转门（`RZ`/`RX`/`RY`/`U3`/`U4` 等），例如超导口径 `["RZ", "X1", "CNOT"]`；确需离散门集近似时，需自行引入 Solovay-Kitaev 类近似流程（pyqpanda3 未内置）。

```python
# 以 IBM 风格的门集为目标
transpiled = transpiler.transpile(
    prog, chip_edges, {}, 2,
    basic_gates=["U3", "CNOT"]
)

# 以超导原生门集为目标（含连续旋转门 RZ，可表达任意单比特旋转）
transpiled = transpiler.transpile(
    prog, chip_edges, {}, 2,
    basic_gates=["RZ", "X1", "CNOT"]
)
```

常见门集：

| 门集 | 门 | 硬件 |
|------|-----|------|
| IBM 风格 | `["U3", "CNOT"]` 或 `["RZ", "X1", "CNOT"]` | 超导 |
| OriginQ 风格 | `["U3", "CZ"]` 或 `["RZ", "X1", "CZ"]` | 超导 |
| 离子阱 | `["RXX", "RZ", "RX"]` 或 `["MS", "RZ"]` | 离子阱 |

如果未指定 `basic_gates`（或为 `None`），编译器使用默认门集。

---

## 3. 门分解

`decompose` 函数执行门分解而不进行路由。它接收线路（或矩阵）并将所有门重写为指定基本门集的形式。当您想单独查看门分解效果而不修改量子比特分配时，这非常有用。

### 3.1 为什么要分解门？

门分解有多个目的：

1. <strong>硬件兼容性：</strong> 真实的量子处理器实现一组固定的物理操作。该门集之外的任何门都必须表示为支持门的序列。

2. <strong>线路分析：</strong> 分解为标准门集使资源计数更容易（例如，实际需要多少双量子比特门）。

3. <strong>门数量优化：</strong> 像层次门 `TOFFOLI` 这样的高级门在分解时需要 6 个 CNOT 门。了解这一点有助于估算线路成本。

4. <strong>验证：</strong> 将酉矩阵分解为门，然后检查生成线路的矩阵是否与原始矩阵匹配，可以验证正确性。

分解规则遵循量子线路合成中的著名恒等式。例如：

- `SWAP(a, b)` = `CNOT(a,b)` + `CNOT(b,a)` + `CNOT(a,b)`（3 个 CNOT 门）
- `CZ(a, b)` = `H(b)` + `CNOT(a,b)` + `H(b)`（1 个 CNOT + 2 个 H 门）
- `TOFFOLI(a, b, c)` = 6 个 CNOT + 若干单量子比特门

### 3.2 decompose(prog, basic_gates)

将 `QProg` 中的所有门分解为指定的基本门集：

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import decompose

# 构建包含非原生门的线路
prog = core.QProg()
prog << core.H(0)
prog << core.SWAP(0, 1)        # SWAP 不在大多数原生门集中
prog << core.TOFFOLI(0, 1, 2)  # TOFFOLI 总是会被分解
prog << core.measure([0, 1, 2], [0, 1, 2])

# 分解为 H + CNOT + 旋转门
decomposed = decompose(prog, ["H", "CNOT", "RZ", "X1"])

print(f"原始门数量: {prog.count_ops()}")
print(f"分解后门数量: {decomposed.count_ops()}")
```

<strong>签名：</strong>

```
decompose(prog: QProg, basic_gates: list) -> QProg
```

<strong>参数：</strong>

| 参数 | 类型 | 说明 |
|------|------|------|
| `prog` | `QProg` | 输入量子程序 |
| `basic_gates` | `list[str]` | 目标门集名称 |

<strong>返回值：</strong> 一个新的 `QProg`，其中所有门都用 `basic_gates` 表示。

原始程序不会被修改。`decompose` 函数总是返回一个新的程序对象。

### 3.3 decompose(circuit, basic_gates)

分解 `QCircuit` 对象中的门：

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import decompose

# 构建线路模块
circuit = core.QCircuit()
circuit << core.SWAP(0, 1)
circuit << core.CZ(1, 2)

# 分解为 CNOT + 单量子比特门
decomposed_circuit = decompose(circuit, ["H", "CNOT", "RZ", "X1"])

print(f"原始深度: {circuit.depth()}")
print(f"分解后深度: {decomposed_circuit.depth()}")
```

<strong>签名：</strong>

```
decompose(circuit: QCircuit, basic_gates: list) -> QCircuit
```

<strong>参数：</strong>

| 参数 | 类型 | 说明 |
|------|------|------|
| `circuit` | `QCircuit` | 输入量子线路 |
| `basic_gates` | `list[str]` | 目标门集名称 |

<strong>返回值：</strong> 一个新的 `QCircuit`，其中所有门都用 `basic_gates` 表示。

此重载适用于处理可复用的线路模块而非完整程序时。分解后的线路可以嵌入到任何 `QProg` 中。

### 3.4 decompose(matrix, qubits)

将酉矩阵分解为量子线路。这是最强大的分解形式——它接收一个任意 $2^n \times 2^n$ 酉矩阵并合成为实现该矩阵的线路。

```python
import numpy as np
from pyqpanda3.transpilation import decompose

# 定义一个 2x2 酉矩阵（单量子比特门）
# 这是一个相位门：diag(1, exp(i*pi/4))
mat = np.array([
    [1, 0],
    [0, np.exp(1j * np.pi / 4)]
], dtype=complex)

# 分解为作用于量子比特 0 的线路
circuit = decompose(mat, [0])
print(f"线路深度: {circuit.depth()}")
print(f"线路大小: {circuit.size()}")
```

<strong>签名：</strong>

```
decompose(matrix: np.ndarray, qubits: list) -> QCircuit
```

<strong>参数：</strong>

| 参数 | 类型 | 说明 |
|------|------|------|
| `matrix` | `np.ndarray` | 要分解的酉矩阵。对于 `n` 个量子比特，必须是 $2^n \times 2^n$。 |
| `qubits` | `list[int]` | 线路作用的量子比特索引。长度必须为 `n`。 |

<strong>返回值：</strong> 一个 `QCircuit`，在指定量子比特上实现给定的酉操作。

<strong>双量子比特示例：</strong>

```python
import numpy as np
from pyqpanda3.transpilation import decompose

# 4x4 酉矩阵（双量子比特门）
# 创建受控相位门矩阵
cp_mat = np.array([
    [1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, 1, 0],
    [0, 0, 0, np.exp(1j * np.pi / 3)]
], dtype=complex)

# 分解为作用于量子比特 0 和 1 的线路
circuit = decompose(cp_mat, [0, 1])
print(f"双量子比特线路深度: {circuit.depth()}")
print(f"双量子比特门数量: {circuit.count_ops(only_q2=True)}")
```

<strong>验证：</strong>

您可以验证分解后的线路是否正确实现了原始矩阵：

```python
import numpy as np
from pyqpanda3 import core
from pyqpanda3.transpilation import decompose

# 原始矩阵
mat = np.array([
    [1, 0],
    [0, np.exp(1j * np.pi / 4)]
], dtype=complex)

# 分解
circuit = decompose(mat, [0])

# 计算线路的酉矩阵
circuit_matrix = circuit.matrix()

# 检查是否匹配
print("矩阵匹配:", np.allclose(mat, circuit_matrix))
# 矩阵匹配: True
```

### 3.5 分解规则

分解引擎应用著名的量子线路恒等式。以下是最重要的几个：

<strong>SWAP 分解：</strong>

$$\text{SWAP}(a, b) = \text{CNOT}(a, b) \cdot \text{CNOT}(b, a) \cdot \text{CNOT}(a, b)$$

这需要 3 个 CNOT 门。

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import decompose

swap_prog = core.QProg()
swap_prog << core.SWAP(0, 1)
result = decompose(swap_prog, ["H", "CNOT", "RZ", "X1"])
# result 现在包含：CNOT(0,1), CNOT(1,0), CNOT(0,1)
```

<strong>CZ 分解：</strong>

$$\text{CZ}(a, b) = (I \otimes H) \cdot \text{CNOT}(a, b) \cdot (I \otimes H)$$

<strong>TOFFOLI 分解：</strong>

Toffoli（CCX）门分解为 6 个 CNOT 门和 7 个单量子比特门：

$$\text{TOFFOLI}(a, b, c) = \text{6 个 CNOT + T/Tdg + H 门的序列}$$

<strong>单量子比特门分解：</strong>

任何单量子比特酉操作 $U$ 都可以使用 ZYZ 分解最多分解为 3 个旋转门：

$$U = RZ(\alpha) \cdot RY(\beta) \cdot RZ(\gamma)$$

或分解为 U3 门：

$$U = U3(\theta, \phi, \lambda)$$

---

## 4. 综合应用

### 4.1 完整编译工作流

以下是将线路从抽象表示编译为硬件就绪形式的完整工作流：

```mermaid
flowchart TD
    A["1. 使用 core 门构建<br/>抽象线路"] --> B["2. 定义芯片拓扑<br/>或从后端获取"]
    B --> C["3. 选择优化级别<br/>和基本门集"]
    C --> D["4. 调用 transpiler.transpile()"]
    D --> E["5. 验证：对比<br/>编译前后结果"]
    E --> F{结果匹配？}
    F -->|是| G["6. 在模拟器上运行<br/>或提交到硬件"]
    F -->|否| H["调试映射<br/>或分解"]
    H --> C

    style A fill:#4a90d9,color:#fff
    style G fill:#50b86c,color:#fff
    style H fill:#c0392b,color:#fff
```

完整示例：

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import Transpiler, generate_topology, decompose

# 步骤 1：构建抽象线路
prog = core.QProg()
prog << core.H(0)
prog << core.CNOT(0, 1)
prog << core.SWAP(0, 2)
prog << core.T(1)
prog << core.measure([0, 1, 2], [0, 1, 2])

print("=== 原始线路 ===")
print(f"深度: {prog.depth(only_q2=True)}")
print(f"门数: {prog.count_ops()}")
print(f"双量子比特门数: {prog.count_ops(only_q2=True)}")

# 步骤 2：定义芯片拓扑（4 量子比特线性链）
chip_edges = generate_topology(4, "linear")
print(f"\n芯片拓扑: {chip_edges}")

# 步骤 3：以优化级别 2 编译
transpiler = Transpiler()
transpiled = transpiler.transpile(
    prog,
    chip_edges,
    {},                           # 自动量子比特映射
    2,                            # 积极优化
    basic_gates=["H", "RZ", "X1", "CNOT"]
)

print("\n=== 编译后线路 ===")
print(f"深度: {transpiled.depth(only_q2=True)}")
print(f"门数: {transpiled.count_ops()}")
print(f"双量子比特门数: {transpiled.count_ops(only_q2=True)}")

# 步骤 4：在模拟器上验证正确性
machine = core.CPUQVM()
machine.run(prog, 10000)
orig_probs = machine.result().get_prob_dict()

machine.run(transpiled, 10000)
transpiled_probs = machine.result().get_prob_dict()

print("\n=== 验证 ===")
print(f"原始概率:    {orig_probs}")
print(f"编译后概率:  {transpiled_probs}")
```

### 4.2 编译前后对比

编译后，务必在模拟器上对比原始线路和编译后的线路。测量概率应在统计噪声范围内匹配。第 4.1 节中展示的工作流演示了此模式：在 `CPUQVM` 上运行两个线路并比较 `get_prob_dict()` 输出。对于 10,000 次采样，每个比特串的概率应在约 0.05 的容差范围内一致。

### 4.3 面向真实硬件的编译

面向 WK_C180（原生门集 RPHI/CZ）等真实量子处理器时，使用耦合边列表与门集名称编译：

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import Transpiler

# WK_C180 示例：线性耦合拓扑
chip_topology_edges = [[0, 1], [1, 2]]

# 构建线路
prog = core.QProg()
prog << core.H(0) << core.CNOT(0, 1) << core.CNOT(1, 2)
prog << core.SWAP(0, 2)
prog << core.measure([0, 1, 2], [0, 1, 2])

# 为目标硬件编译
transpiler = Transpiler()
transpiled = transpiler.transpile(prog, chip_topology_edges, {}, 2, ["RPHI", "CZ"])
```

编译后的线路提交到 WK_C180 真机执行时，请按「量子真机使用引导」通过 qpanda3_runtime_mcp 服务完成。

本地编译（而非依赖服务器端编译）的关键优势在于对优化级别、初始映射和基本门集的精细控制。

---

## 5. 实际示例

### 5.1 编译 GHZ 线路

GHZ（Greenberger-Horne-Zeilinger）态是一种多量子比特最大纠缠态。由于物理量子比特的连接性受限，在真实硬件上制备 GHZ 态需要编译器通过芯片拓扑路由 CNOT 门。

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import Transpiler, generate_topology

# 构建 4 量子比特 GHZ 态线路
# 逻辑线路：H(0) -> CNOT(0,1) -> CNOT(0,2) -> CNOT(0,3)
prog = core.QProg()
prog << core.H(0)
prog << core.CNOT(0, 1)
prog << core.CNOT(0, 2)
prog << core.CNOT(0, 3)
prog << core.measure([0, 1, 2, 3], [0, 1, 2, 3])

print("=== GHZ 态线路 ===")
print(f"逻辑深度: {prog.depth(only_q2=True)}")
print(f"逻辑门数: {prog.count_ops()}")

# 为线性链拓扑编译
# 量子比特 0 必须与量子比特 1、2、3 交互
# 在线性链中：0-1-2-3
# CNOT(0,2) 和 CNOT(0,3) 需要 SWAP 路由
chip_edges = generate_topology(4, "linear")
transpiler = Transpiler()
transpiled = transpiler.transpile(prog, chip_edges, {}, 2)

print("\n=== 编译后 GHZ 线路 ===")
print(f"物理深度: {transpiled.depth(only_q2=True)}")
print(f"物理门数: {transpiled.count_ops()}")
print(f"物理双量子比特门数: {transpiled.count_ops(only_q2=True)}")

# 验证
machine = core.CPUQVM()
machine.run(prog, 10000)
orig = machine.result().get_prob_dict()
machine.run(transpiled, 10000)
trans = machine.result().get_prob_dict()

print(f"\n原始 GHZ:   {orig}")
print(f"编译后 GHZ: {trans}")
```

在线性链上，编译器必须通过量子比特 1 和 2 路由 CNOT(0,3) 交互。这会引入额外的 SWAP 门，增加线路深度。在全连接拓扑上，不需要路由：

```python
# 全连接不需要路由
full_topo = generate_topology(4, "all-to-all")
transpiled_full = transpiler.transpile(prog, full_topo, {}, 2)
print(f"\n全连接深度: {transpiled_full.depth(only_q2=True)}")
```

### 5.2 编译随机线路

随机线路适用于基准测试编译性能。此示例生成一个 3 量子比特随机线路并在 100 量子比特方形拓扑上编译：

```python
import time
from pyqpanda3 import core
from pyqpanda3.transpilation import Transpiler, generate_topology

qubits = list(range(3))
circuit = core.random_qcircuit(qubits, 20, ["RX", "RY", "RZ", "H", "CNOT", "SWAP"])

prog = core.QProg()
prog.append(circuit)
for q in qubits:
    prog.append(core.measure(q, q))

topo = generate_topology(100, "square")
transpiler = Transpiler()

start = time.time()
transpiled = transpiler.transpile(prog, topo, {}, 2)
elapsed = (time.time() - start) * 1000
print(f"编译时间: {elapsed:.2f} ms")
print(f"编译前深度: {prog.depth(only_q2=True)}, 编译后深度: {transpiled.depth(only_q2=True)}")
```

### 5.3 分解酉矩阵

将酉矩阵分解为线路，然后验证生成的线路是否与原始矩阵匹配：

```python
import numpy as np
from pyqpanda3.transpilation import decompose

# 自定义 U3 矩阵
theta, phi, lam = np.pi / 5, np.pi / 7, np.pi / 11
u3_mat = np.array([
    [np.cos(theta / 2), -np.exp(1j * lam) * np.sin(theta / 2)],
    [np.exp(1j * phi) * np.sin(theta / 2),
     np.exp(1j * (phi + lam)) * np.cos(theta / 2)]
], dtype=complex)

circuit = decompose(u3_mat, [0])
print("正确:", np.allclose(u3_mat, circuit.matrix()))
```

### 5.4 自定义拓扑和门集

以下示例展示如何将自定义 T 形拓扑与特定门集结合使用：

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import Transpiler, decompose

# T 形拓扑：q0--q2--q3, q2--q1, q2--q4
t_topo = [[0, 2], [1, 2], [2, 3], [2, 4]]

prog = core.QProg()
prog << core.H(0)
prog << core.CNOT(0, 1)  # 需要路由：0->2->1
prog << core.CNOT(3, 4)  # 需要路由：3->2->4
prog << core.measure([0, 1, 2, 3, 4], [0, 1, 2, 3, 4])

transpiler = Transpiler()
transpiled = transpiler.transpile(prog, t_topo, {}, 2, basic_gates=["H", "RZ", "X1", "CNOT"])

print(f"原始: {prog.count_ops()} 个门")
print(f"编译后: {transpiled.count_ops()} 个门, {transpiled.count_ops(only_q2=True)} 个双量子比特门")

# 与仅分解（无路由）对比
decomposed_only = decompose(prog, ["H", "RZ", "X1", "CNOT"])
print(f"仅分解: {decomposed_only.count_ops()} 个门")
```

---

## 6. 性能考虑

编译时间取决于线路大小、拓扑稀疏性和优化级别。对于高达 100 个量子比特、深度 1000 的线路，编译通常在不到一秒内完成。

通过稀疏拓扑路由会增加线路深度。如果两个量子比特在拓扑图中的最短路径距离为 `d`（即需要经过 `d` 条边才能从一个量子比特到达另一个，例如相邻量子比特的距离为 1），则它们之间的 CNOT 需要插入 `2(d-1)` 个 SWAP 门，每个 SWAP 消耗 3 个 CNOT 门，因此双量子比特门数量增加 `6(d-1)`。

| 距离 | 增加的 SWAP | 双量子比特门增加量 |
|------|-------------|-------------------|
| 1（相邻） | 0 | 0 |
| 2 | 2 | 12 |
| 3 | 4 | 24 |
| `d` | `2(d-1)` | `6(d-1)` |

<strong>选择拓扑：</strong> 使用 `"all-to-all"` 进行分解测试，使用 `"linear"` 进行最坏情况路由测试，使用 `"square"` 模拟真实芯片；真实硬件的拓扑请通过 qpanda3_runtime_mcp 获取设备信息（见「量子真机使用引导」）。

<strong>选择优化级别：</strong> 调试使用 0，快速测试使用 1，生产使用 2。对于非常大的线路（>50 个量子比特），级别 1 可能比级别 2 更快。

---

## 7. API 快速参考

### generate_topology

| 签名 | 返回值 | 说明 |
|------|--------|------|
| `generate_topology(num_qubits, topology_type)` | `list[list[int]]` | 生成芯片拓扑边列表 |

<strong>拓扑类型：</strong> `"linear"`、`"square"`、`"all-to-all"`

### Transpiler

| 方法 | 返回值 | 说明 |
|------|--------|------|
| `Transpiler()` | `Transpiler` | 创建新的编译器实例 |
| `.transpile(prog, edges, init_map, opt_level)` | `QProg` | 使用边列表拓扑编译 |
| `.transpile(prog, backend, init_map, opt_level)` | `QProg` | 使用后端对象编译 |

### decompose（3 个重载）

| 签名 | 返回值 | 说明 |
|------|--------|------|
| `decompose(prog, basic_gates)` | `QProg` | 分解 QProg 中的门 |
| `decompose(circuit, basic_gates)` | `QCircuit` | 分解 QCircuit 中的门 |
| `decompose(matrix, qubits)` | `QCircuit` | 从酉矩阵合成线路 |

---

## 总结

在本教程中，您学习了：

1. **为什么需要编译** —— 真实的量子硬件具有有限的原生门集和受限的量子比特连接性。编译弥补了抽象线路与硬件约束之间的差距。

2. **芯片拓扑** —— `generate_topology(n, type)` 创建用于测试的合成拓扑。提供三种类型：`"linear"`（链式）、`"square"`（网格）和 `"all-to-all"`（全对全）。

3. **Transpiler 类** —— `Transpiler().transpile()` 执行完整的编译流程：门分解、通过 SABRE 算法进行量子比特路由以及线路优化。您可以传递边列表或云后端对象。

4. **优化级别** —— 级别 0 不做优化，级别 1 应用基本门消除，级别 2 应用积极优化规则。硬件执行推荐使用级别 2。

5. **门分解** —— `decompose` 函数将门重写为指定基本集的形式。三个重载分别处理 `QProg`、`QCircuit` 和原始酉矩阵。

6. **验证** —— 在提交到真实硬件之前，务必在模拟器上对比原始线路和编译后线路以确认正确性。

编译模块是您的量子算法与真实量子处理器之间的桥梁。理解其功能有助于您编写既正确又在硬件上高效的线路。

<strong>下一步：</strong>

- [可视化](10_visualization.md) —— 绘制和对比原始线路与编译后线路
- [噪声模拟](05_noise_simulation.md) —— 在编译后的线路上模拟噪声
- [API 参考：transpilation](../api/transpilation/index.md) —— 完整 API 文档
