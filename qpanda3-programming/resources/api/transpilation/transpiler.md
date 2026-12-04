# Transpiler

`Transpiler` 类通过执行量子比特布局、路由、门转换、优化和调度，将逻辑量子程序映射到目标芯片拓扑。

## 构造

```python
Transpiler()
```

创建一个使用默认转译过程的新 `Transpiler` 实例。

## 方法

### transpile（拓扑边重载）

将量子程序映射到由耦合图边描述的芯片。

```python
Transpiler.transpile(
    prog: QProg,
    chip_topology_edges: list[list[int]] = [],
    init_mapping: dict[int, int] = {},
    optimization_level: int = 2,
    basic_gates: list[str] = [],
) -> QProg
```

#### 参数

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| prog | `QProg` | 要转译的量子程序。 |
| chip_topology_edges | `list[list[int]]` | 目标芯片的耦合图。每个元素是一个二元素列表 `[u, v]`，表示量子比特 `u` 和量子比特 `v` 之间的物理连接。默认为空列表。 |
| init_mapping | `dict[int, int]` | 从虚拟量子比特索引（键）到物理量子比特索引（值）的初始映射。默认为空字典（自动映射）。 |
| optimization_level | `int` | 转译期间应用的优化级别。`0` 强制精确合成；`>= 1` 时由近似强度参数决定双比特门是精确还是近似合成；`1` 只执行一次 `unitary_synthesis`，`2` 在此基础上迭代到不动点。默认为 `2`。 |
| basic_gates | `list[str]` | 目标门集。转译后的线路将仅包含此列表中的门。默认为空列表（使用默认门集）。 |

#### 返回值

符合指定芯片拓扑和门集的转译后 `QProg`。


### transpile（高级位置重载：execution_config）

> **适用版本：pyqpanda3 >= 0.5.0**（按 0.5.0 发布说明；`.pyi` 签名未变，位置传参的绑定支持以 0.5.x 实测为准）

在拓扑边重载之外，`transpile()` 还提供高级位置参数重载。0.5.0 起，`execution_config` 可作为**最后一个位置参数**传入（也可按关键字传入），而 `approximation_degree` 仍为仅限关键字参数。

```python
# 第 4 个重载：拓扑边 + execution_config（execution_config 必填）
Transpiler.transpile(
    prog, chip_topology_edges, init_mapping={}, optimization_level=2,
    basic_gates=[], execution_config,
) -> QProg

# 第 5 个重载：拓扑边 + 路由/优化方法（execution_config 有默认值）
Transpiler.transpile(
    prog, chip_topology_edges, init_mapping={}, optimization_level=2,
    basic_gates=[], routing_method, optimization_method,
    execution_config=TranspilationExecutionConfig(), *, approximation_degree=1.0,
) -> QProg
```

- **第 4 个重载**：`execution_config` 无默认值，必须作为最后的位置参数传入；
- **第 5 个重载**：`execution_config` 有默认值，可按位置或关键字传入；`approximation_degree` 必须用关键字传入；
- `routing_method` / `optimization_method` 仅接受小写字符串（如 `"light_sabre"`、`"default"`），传枚举成员会抛 `TypeError`；需要枚举配置时使用强类型入口 `TranspilationOptions`。

**固定 `seed` 的确定性示例（0.5.0 发布说明）**：

```python
from pyqpanda3.core import QProg, H, CNOT
from pyqpanda3.transpilation import (
    Transpiler, TranspilationExecutionConfig, generate_topology,
)

prog = QProg() << H(0) << CNOT(0, 1)
topo = generate_topology(4, "square")

config = TranspilationExecutionConfig()
config.seed = 42

transpiler = Transpiler()
a = transpiler.transpile(prog, topo, {}, 2, ["RX", "RY", "RZ", "CZ"], config)
b = transpiler.transpile(prog, topo, {}, 2, ["RX", "RY", "RZ", "CZ"], config)
print(len(a.operations()) == len(b.operations()))   # 预期：True（固定 seed 后转译确定）
```

## 示例

将量子程序转译到线性拓扑：

```python
from pyqpanda3.transpilation import Transpiler, generate_topology

# 生成 5 量子比特线性拓扑
topology = generate_topology(5, "linear")

# 注意：basic_gates传递的量子门的名称必须与pyqpanda3.core中用于构建量子门的函数名一致
# 使用核心门构建量子程序 (prog) ...
# from pyqpanda3.core import QProg, H, CNOT
# prog = QProg() << H(0) << CNOT(0, 1)

transpiler = Transpiler()
result = transpiler.transpile(
    prog,
    chip_topology_edges=topology,
    optimization_level=2,
    basic_gates=["RX", "RY", "RZ", "CNOT"],
)
```

使用拓扑边位置参数进行转译（推荐）：

```python
from pyqpanda3 import core
from pyqpanda3.transpilation import Transpiler

transpiler = Transpiler()

# 2 比特程序（init_mapping 的键必须等于程序实际使用的逻辑比特全集）
prog = core.QProg()
prog << core.H(0)
prog << core.CNOT(0, 1)
prog << core.measure([0, 1], [0, 1])

# 位置参数重载：拓扑边、初始映射、优化级别、目标门集
result = transpiler.transpile(
    prog,
    [[0, 1], [1, 2], [2, 3]],
    {0: 2, 1: 0},   # 必须为全映射，值须在拓扑中
    2,
    ["RX", "RY", "RZ", "CNOT"],
)
```

> `init_mapping` 实测约束（全映射三条件与常见报错）见
> [量子线路编译](../../fundamentals/11_transpilation.md) §2.5 与
> `../../supplements/量子线路转译说明.md`。

## 另见

- [转译选项与指标](transpilation-options.md) -- 强类型转译选项、LightSABRE 路由与指标回收（0.4.1 新增；`execution_config` 作为末位位置参数为 0.5.0 起，适用版本：pyqpanda3 >= 0.5.0）
- [generate_topology](topology.md) -- 生成芯片耦合图
- [decompose](decompose.md) -- 不含路由的门分解
