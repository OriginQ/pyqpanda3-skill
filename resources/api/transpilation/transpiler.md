# Transpiler

`Transpiler` 用于把逻辑量子程序映射到目标拓扑，统一完成 layout、路由、门分解和优化。

## 创建

```python
from pyqpanda3.transpilation import Transpiler

transpiler = Transpiler()
```

## transpile 重载

### 基于边列表的重载

```python
Transpiler.transpile(
    prog: QProg,
    chip_topology_edges: list[list[int]] = [],
    init_mapping: dict[int, int] = {},
    optimization_level: int = 2,
    basic_gates: list[str] = [],
) -> QProg
```

当你想显式传入拓扑边列表和目标门集时，使用这个重载。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `prog` | `QProg` | 需要转译的量子程序。 |
| `chip_topology_edges` | `list[list[int]]` | 物理耦合边，例如 `[[0, 1], [1, 2]]`。 |
| `init_mapping` | `dict[int, int]` | 可选的初始虚拟到物理映射。 |
| `optimization_level` | `int` | 优化等级，通常为 `0`、`1` 或 `2`。 |
| `basic_gates` | `list[str]` | 分解后的目标门集，例如 `["U3", "CZ"]`。 |

### 基于 ChipBackend 的重载

```python
Transpiler.transpile(
    prog: QProg,
    backend: ChipBackend,
    init_mapping: dict[int, int] = {},
    optimization_level: int = 2,
) -> QProg
```

当目标设备已经由 `ChipBackend` 描述时，使用这个重载。

### 带 layout_method 的 ChipBackend 重载

```python
Transpiler.transpile(
    prog: QProg,
    backend: ChipBackend,
    init_mapping: dict[int, int] = {},
    optimization_level: int = 2,
    layout_method: str = "default",
) -> QProg
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `layout_method` | `str` | layout 策略。传入 `"fidelity"` 时，会根据后端拓扑和保真度数据自动计算初始映射。 |

## virtual_z

```python
virtual_z(prog: QProg) -> QProg
```

把已经分解到 `X1` / `RZ` / `CZ` / `RPhi` 门族的程序转换成 `RPhi` / `CZ` 形式，同时保留测量操作。对于需要把虚拟 Z 相位折叠进 `RPhi` 的指令导出流程，这个函数是关键桥接步骤。

## fidelity_layout

```python
fidelity_layout(
    prog: QProg,
    chip_topology_edges: list[list[int]],
    single_gate_fidelity: dict[int, float] = {},
    readout_fidelity: dict[int, float] = {},
    double_gate_fidelity: dict[tuple[int, int], float] = {},
    max_candidate_blocks: int = 32,
    max_mappings_per_block: int = 256,
    distance_penalty_weight: float = 1.0,
) -> dict[int, int]
```

计算一个虚拟到物理的初始映射，优先选择连通且单比特、读出、双比特保真度更高的物理区域。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `prog` | `QProg` | 用于驱动布局搜索的量子程序。 |
| `chip_topology_edges` | `list[list[int]]` | 物理耦合边。 |
| `single_gate_fidelity` | `dict[int, float]` | 每个物理量子比特的单门保真度。 |
| `readout_fidelity` | `dict[int, float]` | 每个物理量子比特的读出保真度。 |
| `double_gate_fidelity` | `dict[tuple[int, int], float]` | 每条物理耦合边上的双比特门保真度。 |
| `max_candidate_blocks` | `int` | 最多评估多少个候选连通区域。 |
| `max_mappings_per_block` | `int` | 每个区域最多尝试多少种映射。 |
| `distance_penalty_weight` | `float` | 非邻接交互的距离惩罚权重。 |

## ChipBackend 中的保真度字段

启用 fidelity-aware layout 时，`ChipBackend` 可以携带下面这些校准数据：

| 字段 | 类型 | 说明 |
|-------|------|-------------|
| `single_gate_fidelity` | `dict[int, float]` | 每个物理量子比特的单比特门保真度。 |
| `readout_fidelity` | `dict[int, float]` | 每个物理量子比特的读出保真度。 |
| `double_gate_fidelity` | `dict[tuple[int, int], float]` | 每条物理耦合边的双比特门保真度。 |

这些字段既可以手动填写，也可以通过 `service.backend(...).chip_info().get_chip_backend()` 从 QCloud 元数据中获取。

## LayoutMethod 枚举

`LayoutMethod` 用于 `TranspilationOptions.layout_method`，选择布局（layout）策略。

### 成员

| 成员 | 值 | 说明 |
|-----------|-----|-------------|
| `DEFAULT` | `0` | 默认布局策略。 |
| `FIDELITY` | `1` | 保真度感知布局：根据后端拓扑和保真度数据自动计算初始映射（等价于字符串重载中的 `layout_method="fidelity"`）。 |

### 用法

```python
from pyqpanda3.transpilation import LayoutMethod

print(LayoutMethod.FIDELITY)              # LayoutMethod.FIDELITY
print(LayoutMethod.FIDELITY.name)         # FIDELITY
print(LayoutMethod.FIDELITY.value)        # 1
print([m.name for m in LayoutMethod.__members__.values()])
```

运行结果：

```
LayoutMethod.FIDELITY
FIDELITY
1
['DEFAULT', 'FIDELITY']
```

注意：`TranspilationOptions` 的枚举字段只接受枚举成员，传入字符串（如 `"fidelity"`）会抛出 `TypeError`。字符串形式的 `layout_method="fidelity"` 仅在 `transpile()` 的字符串重载中可用。

## OptimizationMethod 枚举

`OptimizationMethod` 用于 `TranspilationOptions.optimization_method`，选择优化策略。

### 成员

| 成员 | 值 | 说明 |
|-----------|-----|-------------|
| `DEFAULT` | `0` | 默认优化策略。`"default"` 是字符串重载中唯一合法的取值；旧的 `"fidelity_peephole"` 和 `"default+fidelity_peephole"` 已移除，传入会抛出 `ValueError`。保真度感知的双比特窥视优化器改由 `TranspilationOptions.approximation_degree` 控制。 |

## RoutingMethod 枚举

`RoutingMethod` 用于 `TranspilationOptions.routing_method`，选择路由策略。

### 成员

| 成员 | 值 | 说明 |
|-----------|-----|-------------|
| `AUTO` | `0` | 由转译器自动选择路由策略（`TranspilationOptions` 默认值）。 |
| `DEFAULT` | `1` | 标准路由器（等价于字符串重载中的 `routing_method="default"`）。 |
| `BASIC` | `2` | 基础路由策略。 |
| `LOOKAHEAD` | `3` | 前瞻式路由策略。 |
| `DECAY` | `4` | 衰减式路由策略。 |
| `LIGHT_SABRE` | `5` | LightSABRE 路由器（等价于字符串重载中的 `routing_method="light_sabre"`）。 |

## TranspilationExecutionConfig

`TranspilationExecutionConfig` 是并行转译的执行控制参数，锚定路由尝试次数、确定性种子、线程预算和编译截止时间。字段默认取自动值，由转译器自动选择（实测默认：`max_threads=4`、`routing_trials=0`、`seed=None`、`compile_time_budget_ms=0`；其中 `0`/`None` 表示由转译器按工作量、硬件并发或随机性自动选择）。

### 字段

| 字段 | 类型 | 说明 |
|-------|------|-------------|
| `max_threads` | `int` | 最大工作线程数。`0` 表示使用硬件并发数。 |
| `routing_trials` | `int` | 每个路由阶段评估的尝试次数。`0` 表示由转译器按量子比特数和线程预算缩放。 |
| `seed` | `int` / `None` | 路由尝试的确定性随机种子。`None` 表示非确定性随机种子。 |
| `compile_time_budget_ms` | `int` | 编译的墙上时钟截止时间（毫秒）。`0` 表示不设截止时间，转译完整跑完。 |

### 与 transpile 配合

通过六参数重载传入：

```python
Transpiler.transpile(
    prog: QProg,
    chip_topology_edges: list[list[int]],
    init_mapping: dict[int, int] = {},
    optimization_level: int = 2,
    basic_gates: list[str] = [],
    execution_config: TranspilationExecutionConfig,
) -> QProg
```

```python
from pyqpanda3.core import QProg, H, CZ, measure
from pyqpanda3.transpilation import Transpiler, TranspilationExecutionConfig

prog = QProg()
prog << H(0) << CZ(0, 1) << CZ(1, 2)
prog << measure(0, 0) << measure(1, 1) << measure(2, 2)

config = TranspilationExecutionConfig()
config.max_threads = 4       # 4 个并行线程
config.routing_trials = 8    # 每个路由阶段评估 8 次
config.seed = 123            # 固定种子，结果可复现

transpiled = Transpiler().transpile(
    prog, [[0, 1], [1, 2]], {}, 2, ["RPhi", "CZ"], config
)
print("config.max_threads =", config.max_threads)
print("config.routing_trials =", config.routing_trials)
print("config.seed =", config.seed)
print("config.compile_time_budget_ms =", config.compile_time_budget_ms)
print("transpiled operations =", len(transpiled.operations()))
```

运行结果：

```
config.max_threads = 4
config.routing_trials = 8
config.seed = 123
config.compile_time_budget_ms = 0
transpiled operations = 8
```

## TranspilationOptions

`TranspilationOptions` 是后端感知转译的强类型选项。通过三参数重载传入：

```python
Transpiler.transpile(
    prog: QProg,
    backend: ChipBackend,
    options: TranspilationOptions,
) -> TranspilationResult
```

### 字段

| 字段 | 类型 | 默认值 | 说明 |
|-------|------|-----------|-------------|
| `layout_method` | `LayoutMethod` | `LayoutMethod.DEFAULT` | 布局策略。 |
| `routing_method` | `RoutingMethod` | `RoutingMethod.AUTO` | 路由策略。 |
| `optimization_method` | `OptimizationMethod` | `OptimizationMethod.DEFAULT` | 优化策略。 |
| `optimization_level` | `int` | `2` | 优化等级，通常为 `0`、`1` 或 `2`。 |
| `approximation_degree` | `float` / `None` | `1.0` | 保真度感知双比特窥视优化器的近似强度。`None` 表示选用目标双比特错误率；有限值必须在 `[0, 1]` 内（`1.0` 为精确）。NaN、无穷大或超出 `[0, 1]` 会抛出 `ValueError`。 |
| `init_mapping` | `dict[int, int]` | `{}` | 可选的初始虚拟到物理映射。 |
| `execution` | `TranspilationExecutionConfig` | 默认构造 | 并行转译的执行控制参数，见上节。 |

### 示例

```python
from pyqpanda3.core import QProg, H, CZ, measure
from pyqpanda3.transpilation import (
    Transpiler, ChipBackend, TranspilationOptions,
    LayoutMethod, OptimizationMethod, RoutingMethod,
)

prog = QProg()
prog << H(0) << CZ(0, 1) << CZ(1, 2)
prog << measure(0, 0) << measure(1, 1) << measure(2, 2)

backend = ChipBackend()
backend.chip_topology_edges = [[0, 1], [1, 2]]
backend.basic_gates = ["RPhi", "CZ"]
backend.single_gate_fidelity = {0: 0.99, 1: 0.99, 2: 0.99}
backend.readout_fidelity = {0: 0.90, 1: 0.90, 2: 0.99}
backend.double_gate_fidelity = {(0, 1): 0.90, (1, 2): 0.99}

opts = TranspilationOptions()
opts.layout_method = LayoutMethod.FIDELITY
opts.routing_method = RoutingMethod.LIGHT_SABRE
opts.optimization_method = OptimizationMethod.DEFAULT
opts.approximation_degree = 1.0
opts.execution.seed = 123
opts.execution.max_threads = 4

result = Transpiler().transpile(prog, backend, opts)
print("result.compile_time_ns > 0 =", result.compile_time_ns > 0)
print("result.metrics =", result.metrics)
print("result.program operations =", len(result.program.operations()))
```

运行结果：

```
result.compile_time_ns > 0 = True
result.metrics = {'two_qubit_gate_count': 2, 'depth': 5, 'log_expected_fidelity': -0.36633322624098613, 'fidelity_exact': 0, 'fidelity_fallback': 5, 'fidelity_unknown': 0}
result.program operations = 8
```

`compile_time_ns` 为实际编译耗时（纳秒），数值因机器而异，上例仅断言其大于 `0`。

## TranspilationResult

`TranspilationResult` 是强类型选项重载的返回类型，包含转译后的程序、编译耗时和最终指标。它没有公开构造函数，只能由 `Transpiler.transpile(prog, backend, options)` 返回。

### 字段

| 字段 | 类型 | 说明 |
|-------|------|-------------|
| `program` | `QProg` | 转译后的量子程序。 |
| `metrics` | `dict` | 最终物理线路指标，键与 `transpilation_metrics()` 的返回一致，见下节。 |
| `compile_time_ns` | `int` | 编译耗时（纳秒）。 |

## transpilation_metrics

```python
transpilation_metrics(prog: QProg, backend: ChipBackend) -> dict
```

对转译后的程序按芯片后端评估，返回其最终物理结构和预期保真度的只读摘要。保真度估计覆盖每个量子门，外加每个被测量的物理量子比特一次读出贡献。

### 指标含义

| 键 | 类型 | 说明 |
|-------|------|-------------|
| `two_qubit_gate_count` | `int` | 双比特门数量。 |
| `depth` | `int` | 线路关键路径深度。 |
| `log_expected_fidelity` | `float` / `None` | 所有门和读出贡献累加的 `log(1 - error)`。当任一门的保真度或所需读出的保真度未知时为 `None`。 |
| `fidelity_exact` | `int` | 通过逐指令保真度条目精确解析的门数。 |
| `fidelity_fallback` | `int` | 通过旧版聚合值或同算子数中位数解析的门数。 |
| `fidelity_unknown` | `int` | 没有保真度数据的门（或读出）数；其存在会使 `log_expected_fidelity` 变为 `None`。 |

如果 `backend` 的逐指令 `gate_fidelity` 条目取值超出 `[0, 1]`，会抛出 `ValueError`（与赋值 `ChipBackend.gate_fidelity` 时的校验一致）。

### 示例

```python
from pyqpanda3.core import QProg, H, CZ, measure
from pyqpanda3.transpilation import (
    Transpiler, ChipBackend, TranspilationOptions,
    LayoutMethod, transpilation_metrics,
)

prog = QProg()
prog << H(0) << CZ(0, 1) << CZ(1, 2)
prog << measure(0, 0) << measure(1, 1) << measure(2, 2)

backend = ChipBackend()
backend.chip_topology_edges = [[0, 1], [1, 2]]
backend.basic_gates = ["RPhi", "CZ"]
backend.single_gate_fidelity = {0: 0.99, 1: 0.99, 2: 0.99}
backend.readout_fidelity = {0: 0.90, 1: 0.90, 2: 0.99}
backend.double_gate_fidelity = {(0, 1): 0.90, (1, 2): 0.99}

opts = TranspilationOptions()
opts.layout_method = LayoutMethod.FIDELITY
result = Transpiler().transpile(prog, backend, opts)

metrics = transpilation_metrics(result.program, backend)
print("metrics =", metrics)
print("two_qubit_gate_count =", metrics["two_qubit_gate_count"])
print("depth =", metrics["depth"])

# 缺少保真度数据时，log_expected_fidelity 为 None
empty_backend = ChipBackend()
empty_backend.chip_topology_edges = [[0, 1], [1, 2]]
empty_backend.basic_gates = ["RPhi", "CZ"]
print("metrics (no fidelity data) =", transpilation_metrics(result.program, empty_backend))
```

运行结果：

```
metrics = {'two_qubit_gate_count': 2, 'depth': 5, 'log_expected_fidelity': -0.36633322624098613, 'fidelity_exact': 0, 'fidelity_fallback': 5, 'fidelity_unknown': 0}
two_qubit_gate_count = 2
depth = 5
metrics (no fidelity data) = {'two_qubit_gate_count': 2, 'depth': 5, 'log_expected_fidelity': None, 'fidelity_exact': 0, 'fidelity_fallback': 0, 'fidelity_unknown': 8}
```

## 可运行示例

```python
from pyqpanda3.core import QProg, H, CZ, measure
from pyqpanda3.transpilation import ChipBackend, Transpiler, fidelity_layout

prog = QProg()
prog << H(0) << CZ(0, 1) << measure(0, 0) << measure(1, 1)

backend = ChipBackend()
backend.chip_topology_edges = [[0, 1], [1, 2]]
backend.basic_gates = ["RPhi", "CZ"]
backend.single_gate_fidelity = {0: 0.99, 1: 0.99, 2: 0.99}
backend.readout_fidelity = {0: 0.90, 1: 0.90, 2: 0.99}
backend.double_gate_fidelity = {(0, 1): 0.90, (1, 2): 0.99}

mapping = fidelity_layout(
    prog,
    backend.chip_topology_edges,
    backend.single_gate_fidelity,
    backend.readout_fidelity,
    backend.double_gate_fidelity,
)

transpiled = Transpiler().transpile(
    prog,
    backend,
    {},
    1,
    "fidelity",
)

print(mapping)
print(len(transpiled.operations()) > 0)
```

## 相关页面

- [拓扑工具](topology.md)
- [门分解](decompose.md)
- [QCloud 服务](../qcloud/service.md)
