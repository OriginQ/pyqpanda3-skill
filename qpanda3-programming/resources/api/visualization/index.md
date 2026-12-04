# 可视化

`pyqpanda3.visualization` 模块提供了使用 matplotlib 可视化量子态、量子线路和概率分布的工具，包括 Bloch 球绘制、态矢量图、概率柱状图，以及带统计信息和 ASCII 艺术的线路图。

## 导入

```python
from pyqpanda3 import visualization
# or
import pyqpanda3.visualization
```

## 子主题

| 主题 | 说明 |
|------|------|
| [Bloch 球](bloch.md) | Bloch 球绘制函数 |
| [量子态](state.md) | 态矢量和密度矩阵可视化 |
| [概率](probability.md) | 概率分布绘制 |
| [量子线路](circuit.md) | 线路绘制、统计和 ASCII 艺术 |
| [时间调度](time-scheduling.md) | `draw_time_scheduling()`、`parse_instruction_schedule()` 等指令时序可视化（0.4.0 新增） |

## 依赖与环境提示

可视化模块对第三方渲染依赖的要求分两层，出现报错时按此对照处理：

| 报错 | 缺什么 | 处理 |
|---|---|---|
| `ImportError: Plotly is required for output='plotly'` | `plotly`（Python 包） | `uv pip install plotly`（或 `pip install plotly`）。仅 `draw_time_scheduling(output="plotly")` 需要；`output="mpl"` 不需要 |
| `graphviz.backend.execute.ExecutableNotFound: failed to execute PosixPath('dot')` | 系统级 **graphviz** 的 `dot` 可执行文件 | 系统包管理器安装，如 `apt install graphviz`、`brew install graphviz`。注意：`pip install graphviz` 只装 Python 前端，**不包含** `dot` 二进制 |

补充说明：`pyqpanda3` 的 pip 依赖里已声明 Python 前端包 `graphviz`，但 `dot` 二进制属于系统包，不在 pip 管辖范围内；`plotly` 则完全未声明（含 extras），需要按需安装。

## `.draw()` 方法

导入可视化模块后，`QProg` 和 `QCircuit` 对象将获得 `.draw()` 便捷方法，用于快速渲染线路：

```python
from pyqpanda3 import visualization
from pyqpanda3.core import QCircuit, H, CNOT

visualization  # triggers the monkey-patch

circuit = QCircuit(2)
circuit << H(0) << CNOT(0, 1)
print(circuit.draw())
```

## 示例

```python
from pyqpanda3 import visualization
from pyqpanda3.core import QCircuit, H, CNOT, QProg, CPUQVM
import numpy as np

# Create a simple circuit
circuit = QCircuit(2)
circuit << H(0) << CNOT(0, 1)

# Draw the circuit as ASCII art
print(circuit.draw())

# Simulate the circuit to obtain the state vector
prog = QProg(2)
prog << circuit
machine = CPUQVM()
machine.run(prog, shots=100)
state = np.asarray(machine.result().get_state_vector(), dtype=complex)

# Plot the state vector
visualization.plot_state(state, kind="city", title="Bell State")
```
