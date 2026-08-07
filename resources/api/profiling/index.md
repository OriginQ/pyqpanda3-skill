# profiling 模块

`pyqpanda3.profiling` 模块提供了量子线路性能分析、线路特征可视化和生成性能图表的工具。

## 概述

profiling 模块帮助从性能角度分析量子线路，计算诸如连通性（Connectivity）、活跃度（Liveness）、并行度（Parallelism）、纠缠度（Entanglement）和关键深度（Critical Depth）等指标。它可以生成可视化性能配置文件和线路有向无环图（DAG）表示。

## 函数

### draw_circuit_profile

```python
draw_circuit_profile(circuit: Union[QCircuit, QProg], gate_times: dict,
                     is_show: bool = False, out_file: str = None)
```

基于门执行时间绘制量子线路的性能配置文件。该配置文件以类似于 gprof 等分析工具的调用图风格进行可视化。

!!! note "标准输出"

    当 `is_show=False` 且未设置 `out_file` 时，性能概要信息将打印到标准输出而非生成可视化图形。输出内容包括门时间分解和关键路径信息。

## 参数

| 参数 | 类型 | 默认值 | 描述 |
|-----------|------|---------|-------------|
| circuit | QCircuit 或 QProg | 必需 | 要分析的量子线路或程序 |
| gate_times | dict | 必需 | 将门名称映射到其执行时间的字典 |
| is_show | bool | False | 绘制后是否显示配置文件图 |
| out_file | str | None | 保存输出图像的文件路径（例如 "profile.png"） |

## 返回值

无。该函数生成可视化图表，并可选择保存到文件或显示。

### draw_circuit_DAG

```python
draw_circuit_DAG(circuit: QCircuit, is_show: bool = False,
                 save_fn=None)
```

绘制量子线路的有向无环图（DAG）表示，展示按层组织的门之间的依赖结构。

## 参数

| 参数 | 类型 | 默认值 | 描述 |
|-----------|------|---------|-------------|
| circuit | QCircuit | 必需 | 要可视化为 DAG 的量子线路 |
| is_show | bool | False | 绘制后是否显示 DAG 图 |
| save_fn | str | None | 保存输出图像的文件路径 |

## 返回值

无。该函数生成并可选择保存或显示 DAG 可视化。

### draw_circuit_features

```python
draw_circuit_features(circuit: Union[QCircuit, QProg], is_show: bool = False,
                      save_fn: str = None, title: str = "")
```

计算线路特征并可视化为雷达图。计算的特征包括：

!!! note "标准输出"

    当 `is_show=False` 且未设置 `save_fn` 时，特征值将以文本形式打印到标准输出而非生成雷达图。输出内容包括每个特征的数值评分。

- <strong>程序通信（Program Communication）</strong>：衡量量子比特通过门操作的连接程度
- <strong>活跃度（Liveness）</strong>：线路中活跃使用的量子比特比例
- <strong>并行度（Parallelism）</strong>：线路中门级并行的程度
- <strong>纠缠度（Entanglement）</strong>：线路中纠缠能力的度量
- <strong>关键深度（Critical Depth）</strong>：关键路径深度相对于总深度的比例

## 参数

| 参数 | 类型 | 默认值 | 描述 |
|-----------|------|---------|-------------|
| circuit | QCircuit 或 QProg | 必需 | 要分析的量子线路或程序 |
| is_show | bool | False | 是否显示雷达图 |
| save_fn | str | None | 保存雷达图图像的文件路径 |
| title | str | "" | 雷达图的标题 |

## 返回值

无。该函数生成并可选择保存或显示雷达图。

### QCircuitFeatures 模块

`QCircuitFeatures` 是计算线路特征的底层模块，提供六个 `compute_*` 特征函数与一个 `plot_benchmark` 雷达图绘图函数。`draw_circuit_features` 内部正是调用这些 `compute_*` 函数计算雷达图各维度；需要逐项取用特征数值时可直接调用本模块。

| 函数 | 签名 | 说明 |
|------|------|------|
| `compute_connectivity` | `compute_connectivity(circuit: QCircuit) -> float` | 连通性：线路中双比特交互边覆盖度（度数和 / N(N-1)，N 为比特数） |
| `compute_liveness` | `compute_liveness(circuit: QCircuit) -> float` | 活跃度：各层中活跃使用的比特占比 |
| `compute_parallelism` | `compute_parallelism(circuit: QCircuit) -> float` | 并行度：`max(1 - 深度/门数, 0)` |
| `compute_entanglement` | `compute_entanglement(circuit: QCircuit) -> float` | 纠缠度：双比特门占门总数的比例 |
| `compute_measurement` | `compute_measurement(circuit: QCircuit) -> float` | 测量度：0.4.1 为桩函数，恒返回 0 |
| `compute_depth` | `compute_depth(circuit: QCircuit) -> float` | 关键深度：关键路径上的双比特门占双比特门总数的比例 |
| `plot_benchmark` | `plot_benchmark(data, show=True, savefn=None, spoke_labels=None, legend_loc=(0.75, 0.85))` | 绘制雷达图。`data` 格式：`[标题, [标签], [特征向量, ...]]`，每个特征向量为 `[con, liv, par, mea, ent]` 五维 |

六个 `compute_*` 函数仅接受 `QCircuit`，返回 `float` 评分。

### 示例：提取线路特征数值

```python
from pyqpanda3 import core as pq
from pyqpanda3.profiling.QCircuitFeatures import (
    compute_connectivity, compute_depth, compute_entanglement,
    compute_liveness, compute_parallelism,
)

circuit = pq.QCircuit(3)
circuit << pq.H(0) << pq.CNOT(0, 1) << pq.RX(1, 1.57) << pq.CNOT(1, 2)

print(f"connectivity = {compute_connectivity(circuit):.3f}")
print(f"liveness     = {compute_liveness(circuit):.3f}")
print(f"parallelism  = {compute_parallelism(circuit):.3f}")
print(f"entanglement = {compute_entanglement(circuit):.3f}")
print(f"depth        = {compute_depth(circuit):.3f}")
```

运行结果（0.4.1 实测）：

```
connectivity = 0.667
liveness     = 0.500
parallelism  = 0.000
entanglement = 0.500
depth        = 1.000
```

!!! note "compute_measurement 为桩函数"

    0.4.1 中 `compute_measurement` 的实现直接 `return 0`，无论线路是否包含测量。对应雷达图中"测量"维度恒为 0，等待上游实现。

### 示例：对比多条线路的雷达图

```python
import matplotlib
matplotlib.use('Agg')  # 无头环境；交互环境可省略
import matplotlib.pyplot as plt

from pyqpanda3 import core as pq
from pyqpanda3.profiling.QCircuitFeatures import (
    compute_connectivity, compute_depth, compute_entanglement,
    compute_liveness, compute_measurement, compute_parallelism,
    plot_benchmark,
)

def features(circuit):
    # float() 统一为 Python float，便于打印与序列化
    return [float(compute_connectivity(circuit)), float(compute_liveness(circuit)),
            float(compute_parallelism(circuit)), float(compute_measurement(circuit)),
            float(compute_entanglement(circuit))]

c1 = pq.QCircuit(3)
c1 << pq.H(0) << pq.CNOT(0, 1) << pq.CNOT(1, 2)
c2 = pq.QCircuit(3)
c2 << pq.H(0) << pq.RX(1, 1.57) << pq.RX(2, 3.14)

print("c1 features:", features(c1))
print("c2 features:", features(c2))

data = ["Circuit Comparison", ["con", "liv", "par", "mea", "ent"],
        [features(c1), features(c2)]]
plot_benchmark(data, show=False, savefn="benchmark.png")
```

运行结果（0.4.1 实测）：

```
c1 features: [0.6666666666666666, 0.5555555555555556, 0.0, 0.0, 0.6666666666666666]
c2 features: [0.0, 1.0, 0.6666666666666667, 0.0, 0.0]
```

`benchmark.png` 中两条线路的五维雷达图对比。

## 示例

### 使用门时序分析线路性能

```python
from pyqpanda3.profiling import draw_circuit_profile
from pyqpanda3.core import QCircuit, H, CNOT

circuit = QCircuit(3)
circuit << H(0) << CNOT(0, 1) << CNOT(1, 2)

# 定义门执行时间（单位：纳秒）
gate_times = {"H": 60, "CNOT": 200}

# 生成并保存性能配置文件
draw_circuit_profile(circuit, gate_times, out_file="circuit_profile.png")
```

![](../../images/plots/zh_index_1984.png)


### 可视化线路特征

```python
from pyqpanda3.profiling import draw_circuit_features
from pyqpanda3.core import QCircuit, H, CNOT, RX

circuit = QCircuit(3)
circuit << H(0) << CNOT(0, 1) << RX(1, 1.57) << CNOT(1, 2)

# 生成线路特征雷达图
draw_circuit_features(circuit, is_show=True, title="My Circuit")
# Output: 显示雷达图（5 个维度：程序通信、活跃度、并行度、纠缠度、关键深度）
draw_circuit_features(circuit, save_fn="features.png", title="Circuit Analysis")
```

![](../../images/plots/zh_index_2320.png)


### 绘制线路 DAG

```python
from pyqpanda3.profiling.profiling import draw_circuit_DAG
from pyqpanda3.core import QCircuit, H, CNOT

circuit = QCircuit(3)
circuit << H(0) << CNOT(0, 1) << CNOT(1, 2)

# 可视化门依赖结构
draw_circuit_DAG(circuit, save_fn="circuit_dag.png")
```

![](../../images/plots/zh_index_2693.png)


## 依赖

profiling 模块需要以下 Python 包：

- `networkx` -- 用于基于图的线路分析
- `graphviz` -- 用于渲染 DAG 和性能配置文件可视化

## 另见

- [visualization 模块](../visualization/index.md) -- 线路绘制和显示选项
- [core 模块](../core/index.md) -- 核心量子计算原语，包括 QCircuit 和 QProg
