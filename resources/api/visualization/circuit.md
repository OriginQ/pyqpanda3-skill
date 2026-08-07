# 电路可视化

电路绘制、统计和汇总函数的 API 参考。提供量子电路的文本、图像和 LaTeX 输出，以及门/层分布分析。

## circuit_summary

生成量子电路的统计摘要，包括按类别分类的门计数和层计数。

### 签名

```python
circuit_summary(prog, show: bool = True) -> CircuitSummary
```

### 参数

| 参数 | 类型 | 说明 |
|------|------|------|
| prog | `QProg` 或 `QCircuit` | 要分析的量子电路 |
| show | `bool` | 是否立即显示饼图可视化（默认 `True`） |

### 返回值

`CircuitSummary` -- 包含电路统计信息和可视化方法的对象。

### 示例

```python
from pyqpanda3 import core as pq
from pyqpanda3.visualization import circuit_summary

q = pq.Qubit(0)
prog = pq.QProg()
prog << pq.H(q) << pq.CNOT(q, pq.Qubit(1))

summary = circuit_summary(prog, show=False)
print(summary)
print(f"Total gates: {summary.info.node_num}")
print(f"Total layers: {summary.info.layer_num}")
```

运行结果：

```
ProgInfo(single_gate_num=1, double_gate_num=1, multi_control_gate_num=0, node_num=2, single_gate_layer_num=1, double_gate_layer_num=1, layer_num=2)
Total gates: 2
Total layers: 2
```

## CircuitSummary

由 `circuit_summary` 返回的电路统计信息容器。包含一个 `ProgInfo` 数据类并提供显示方法。

### 签名

```python
class CircuitSummary
```

### 属性

| 属性 | 类型 | 说明 |
|------|------|------|
| info | `ProgInfo` | 包含门和层统计数据的数据类 |

#### ProgInfo 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| single_gate_num | `int` | 单量子比特门的数量 |
| double_gate_num | `int` | 双量子比特门的数量 |
| multi_control_gate_num | `int` | 多控制门的数量 |
| node_num | `int` | 门节点的总数 |
| single_gate_layer_num | `int` | 单门层的数量 |
| double_gate_layer_num | `int` | 双门层的数量 |
| layer_num | `int` | 层的总数 |

### 方法

#### show()

显示门和层分布的饼图。

```python
summary.show()
```

#### \_\_str\_\_()

返回 `ProgInfo` 数据类的字符串表示形式，显示按类别分类的门和层计数。

```python
print(summary)
```

## show_prog_info_count

显示量子电路中门节点和层分布的饼图。

### 签名

```python
show_prog_info_count(prog) -> None
```

### 参数

| 参数 | 类型 | 说明 |
|------|------|------|
| prog | `QProg` 或 `QCircuit` | 要分析的量子电路 |

### 说明

使用 matplotlib 渲染两个饼图：

- **上方图表** -- 节点分布：单门节点、双门节点、多控制门节点、其他节点
- **下方图表** -- 层分布：单门层、双门层、其他层

### 示例

```python
from pyqpanda3 import core as pq
from pyqpanda3.visualization import show_prog_info_count

q = pq.Qubit(0)
prog = pq.QProg()
prog << pq.H(q) << pq.CNOT(q, pq.Qubit(1))

show_prog_info_count(prog)
```

运行结果：

显示两个饼图：上方图表显示节点分布（单门节点、双门节点、多控制门节点、其他节点），下方图表显示层分布（单门层、双门层、其他层）。

![](../../images/plots/zh_visualization_circuit_summary.png)

## draw（QProg / QCircuit 方法）

以文本、图像或 LaTeX 格式绘制量子电路。在导入时注入到 `QProg` 和 `QCircuit` 上。

### 签名

```python
prog.draw(output='text', filename=None, scale=0.7, fold=30,
          with_logo=False, with_gate_params=False, line_length=100,
          NodeIter_first=None, NodeIter_second=None,
          console_encode_type='utf8') -> str | None
```

### 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| output | `str` | `'text'` | 输出格式：`'text'`（ASCII）、`'pic'`（matplotlib 图像）或 `'latex'` |
| filename | `str` 或 `None` | `None` | 输出文件路径。对于 `'pic'` 默认为 `QCircuit_pic.jpg`。对于 `'latex'` 默认为 `QCircuit_latex.tex`。对于 `'text'`，如果指定则将文本保存到文件 |
| scale | `float` | `0.7` | 图像缩放因子（仅用于 `'pic'` 输出） |
| fold | `int` | `30` | 以门为单位的图像最大宽度（仅用于 `'pic'` 输出） |
| with_logo | `bool` | `False` | 是否包含 logo（仅用于 `'latex'` 输出） |
| with_gate_params | `bool` | `False` | 是否显示门参数 |
| line_length | `int` | `100` | `'text'` 输出的行长度 |
| NodeIter_first | 迭代器或 `None` | `None` | 部分绘制的电路起始位置 |
| NodeIter_second | 迭代器或 `None` | `None` | 部分绘制的电路结束位置 |
| console_encode_type | `str` | `'utf8'` | `'text'` 输出的控制台编码类型。支持的值：`'utf8'`、`'gbk'` |

### 返回值

- `'text'` 和 `'latex'` -- 返回 `str`
- `'pic'` -- 返回 `None`（图像保存到文件）

### 示例

```python
from pyqpanda3 import core as pq

q = pq.Qubit(0)
prog = pq.QProg()
prog << pq.H(q) << pq.CNOT(q, pq.Qubit(1))

# ASCII text output
text = prog.draw()
print(text)

# Save to image file
prog.draw('pic', filename='my_circuit.png')

# LaTeX source
latex = prog.draw('latex')
print(latex)

# Show gate parameters in text output
prog.draw('text', with_gate_params=True)
```

文本输出（可能因控制台编码略有不同）：

```

          ┌─┐        
q_0:  |0>─┤H├ ───*── 
          └─┘ ┌──┬──┐ 
q_1:  |0>──── ┤CNOT├ 
              └──┴──┘ 
 c :   / ═══════════
```

LaTeX 输出：

```latex
\documentclass[border=2px]{standalone}
\usepackage[braket, qm]{qcircuit}
\usepackage{graphicx}
\begin{document}

\scalebox{1.0}{
\Qcircuit @C = 1.0em @R = 0.5em @!R { \\
\nghost{} & \lstick{\ket{q_0}} & \gate{\mathrm{H}} & \ctrl{1} & \rstick{}\qw & \nghost{} \\
\nghost{} & \lstick{\ket{q_1}} & \qw & \targ\qw & \rstick{}\qw & \nghost{} \\
}}
\end{document}
```

## draw_qprog_text

以 ASCII 文本形式绘制量子线路。与 `prog.draw('text')` 等价，但作为独立函数调用，可直接用于 `QProg` 或 `QCircuit`。

### 签名

```python
draw_qprog_text(prog, line_length: int = 100, output_file: str = '',
                b_with_gate_params: bool = False) -> str
```

### 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| prog | `QProg` 或 `QCircuit` | -- | 要绘制的量子线路 |
| line_length | `int` | `100` | 文本行长度 |
| output_file | `str` | `''` | 输出文件路径。指定时将文本写入文件（同时仍返回字符串） |
| b_with_gate_params | `bool` | `False` | 是否显示门参数 |

### 返回值

`str` -- 线路的 ASCII 文本表示。

### 示例

```python
from pyqpanda3 import core as pq
from pyqpanda3.visualization import draw_qprog_text

prog = pq.QProg()
prog << pq.H(0) << pq.CNOT(0, 1)

text = draw_qprog_text(prog)
print(text)

# 写入文件（同时返回字符串）
draw_qprog_text(prog, output_file='circuit.txt')

# 显示门参数
draw_qprog_text(prog, b_with_gate_params=True)
```

运行结果（控制台编码不同可能略有差异）：

```

          ┌─┐        
q_0:  |0>─┤H├ ───*── 
          └─┘ ┌──┴─┐ 
q_1:  |0>──── ┤CNOT├ 
              └────┘ 
 c :   / ═══════════
                    
```

## draw_qprog_latex

以 LaTeX 源码形式绘制量子线路。与 `prog.draw('latex')` 等价，输出可直接嵌入 LaTeX 文档（需 `qcircuit` 宏包）。

### 签名

```python
draw_qprog_latex(prog, line_length: int = 100, output_file: str = '',
                 with_logo: bool = False, b_with_gate_params: bool = False) -> str
```

### 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| prog | `QProg` 或 `QCircuit` | -- | 要绘制的量子线路 |
| line_length | `int` | `100` | 文本行长度（为兼容性保留；不影响 LaTeX 输出） |
| output_file | `str` | `''` | 输出文件路径。指定时将 `.tex` 源码写入文件（同时仍返回字符串） |
| with_logo | `bool` | `False` | 是否在文档头部包含 QPanda3 logo/标题 |
| b_with_gate_params | `bool` | `False` | 是否显示门参数 |

### 返回值

`str` -- 线路的 LaTeX 源码。0.4.1 实测：即使指定了 `output_file`，返回值仍是完整的 LaTeX 字符串。

### 示例

```python
from pyqpanda3 import core as pq
from pyqpanda3.visualization import draw_qprog_latex

prog = pq.QProg()
prog << pq.H(0) << pq.CNOT(0, 1)

latex = draw_qprog_latex(prog)
print(latex)

# 写入 .tex 文件（同时返回字符串）
draw_qprog_latex(prog, output_file='circuit.tex')

# 带 logo
draw_qprog_latex(prog, with_logo=True)
```

运行结果：

```latex
\documentclass[border=2px]{standalone}
\usepackage[braket, qm]{qcircuit}
\usepackage{graphicx}
\begin{document}

\scalebox{1.0}{
\Qcircuit @C = 1.0em @R = 0.5em @!R { \\
\nghost{} & \lstick{\ket{q_0}} & \gate{\mathrm{H}} & \ctrl{1} & \rstick{}\qw & \nghost{} \\
\nghost{} & \lstick{\ket{q_1}} & \qw & \targ\qw & \rstick{}\qw & \nghost{} \\
}}
\end{document}
```

## MatplotlibDrawer

使用 matplotlib 将量子线路渲染为彩色图像的低层绘制器。它是 `prog.draw('pic')` 的后端实现。通常配合 `circuit_layer` 使用：先用 `circuit_layer` 将线路转换为分层结构，再构造本类并调用 `draw()` 保存图像。

### 签名

```python
MatplotlibDrawer(qregs, cregs, ops, scale: float = 1.0, style=None,
                 plot_barriers: bool = True, reverse_bits: bool = False,
                 layout=None, fold: int = 25, ax=None,
                 b_with_gate_params: bool = False)
```

### 构造参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| qregs | `list[int]` | -- | 用到的量子比特索引（由 `circuit_layer` 返回） |
| cregs | `list[int]` | -- | 用到的经典比特索引（由 `circuit_layer` 返回） |
| ops | `list[list[Gate]]` | -- | 分层门列表（由 `circuit_layer` 返回的 `layers`） |
| scale | `float` | `1.0` | 图像缩放因子（乘以内置默认缩放） |
| style | 任意 | `None` | 样式配置。0.4.1 中接受但内部固定使用默认样式 |
| plot_barriers | `bool` | `True` | 是否绘制线路分栏线 |
| reverse_bits | `bool` | `False` | 是否反转比特显示顺序 |
| layout | 任意 | `None` | 布局对象。0.4.1 中接受但暂未参与渲染 |
| fold | `int` | `25` | 图像每行最大门数（`< 2` 时不折行） |
| ax | matplotlib Axes 或 `None` | `None` | 已有坐标轴。为 `None` 时自动创建新图 |
| b_with_gate_params | `bool` | `False` | 是否在图中显示门参数 |

### 方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `draw` | `draw(filename=None, verbose=False) -> matplotlib.figure.Figure` | 渲染线路。`filename` 指定时保存图像文件（如 `.png`、`.jpg`）；返回 matplotlib `Figure` 对象。`verbose` 为兼容性保留，0.4.1 中不产生额外输出 |

### 示例（无头模式）

```python
import matplotlib
matplotlib.use('Agg')  # 无头环境（如服务器、CI）必须使用 Agg 后端
import matplotlib.pyplot as plt

from pyqpanda3 import core as pq
from pyqpanda3.visualization import MatplotlibDrawer, circuit_layer

prog = pq.QProg()
prog << pq.H(0) << pq.CNOT(0, 1)

# 1) 转换为分层结构
layers, qregs, cregs = circuit_layer(prog)

# 2) 构造绘制器并保存图像
qcd = MatplotlibDrawer(qregs=qregs, cregs=cregs, ops=layers, scale=0.7, fold=30)
fig = qcd.draw('circuit.png', verbose=True)
print(type(fig).__name__)
```

运行结果：

```
Figure
```

`circuit.png` 已保存到当前目录（无头模式 `Agg` 下不弹窗）。

也可以嵌入已有 matplotlib 图（适合组合排版）：

```python
fig, ax = plt.subplots(figsize=(8, 3))
qcd = MatplotlibDrawer(qregs=qregs, cregs=cregs, ops=layers, ax=ax)
qcd.draw()
fig.savefig('circuit_embedded.png')
```

## circuit_layer

将量子线路转换为用于可视化的分层结构。采用顺序分层以保持测量操作的正确时序，每个门放置在独立层中以保证顺序正确。

### 签名

```python
circuit_layer(prog) -> tuple[list[list[Gate]], list[int], list[int]]
```

### 参数

| 参数 | 类型 | 说明 |
|------|------|------|
| prog | `QProg` 或 `QCircuit` | 输入线路 |

### 返回值

`(layers, qregs, cregs)` 三元组：

| 元素 | 类型 | 说明 |
|------|------|------|
| layers | `list[list[Gate]]` | 分层门列表（含测量节点） |
| qregs | `list[int]` | 用到的量子比特索引 |
| cregs | `list[int]` | 用到的经典比特索引 |

### 示例

```python
from pyqpanda3 import core as pq
from pyqpanda3.visualization import circuit_layer

prog = pq.QProg()
prog << pq.H(0) << pq.CNOT(0, 1)

layers, qregs, cregs = circuit_layer(prog)
print(f"layers: {len(layers)}")
print(f"qregs: {qregs}")
print(f"cregs: {cregs}")
```

运行结果：

```
layers: 2
qregs: [0, 1]
cregs: []
```

## get_circuit_info

分析量子线路并输出详细信息：量子比特数、各门类型计数、门总数、参数化门数量及其参数总数。

### 签名

```python
get_circuit_info(circ: QCircuit) -> str
```

### 参数

| 参数 | 类型 | 说明 |
|------|------|------|
| circ | `QCircuit` | 要分析的量子线路 |

### 返回值

`str` -- 线路信息摘要。注意：0.4.1 源码实际返回该字符串（而非文档字符串声称的打印后返回 `None`），建议用 `info = get_circuit_info(circ)` 接收。

### 示例

```python
from pyqpanda3 import core as pq
from pyqpanda3.visualization import get_circuit_info

circuit = pq.QCircuit(3)
circuit << pq.H(0) << pq.CNOT(0, 1) << pq.RX(1, 1.57) << pq.CNOT(1, 2)

info = get_circuit_info(circuit)
print(info)
```

运行结果（0.4.1 实测）：

```
############################## Circuit Information ##############################
Qubits: 3
Gates info: {}
Gates: 4
Paramterized gates: 0
Args: 0
#################################################################################
```

!!! note "0.4.1 上游限制"

    0.4.1 中 `Gates info` 映射与参数化门计数恒为空/0：`count_qgate_num` 依赖 DAG 门的 `m_gate_type` 属性，而该属性在 0.4.1 的 DAG 门对象上已不存在。`Qubits` 与 `Gates` 总数仍准确。请勿依赖门类型分布字段，等待上游修复。

## 另见

- [可视化概述](./index.md) -- 完整的可视化模块概述
- [QGate](../core/gates.md) -- 量子门 API 参考
