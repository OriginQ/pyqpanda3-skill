# 概率分布绘图

用于将量子测量概率分布可视化为柱状图的函数。

## plot_probabilities

绘制概率分布的统一接口。接受将状态标签映射到概率的字典，或概率值列表/数组（自动使用狄拉克符号标记）。

### 签名

```python
plot_probabilities(
    data,
    title: str = '',
    figsize: Optional[tuple] = None,
    top_k: Optional[int] = None,
    save: Optional[str] = None
)
```

### 参数

| 参数 | 类型 | 说明 |
|------|------|------|
| data | `dict` 或 `list` 或 `array` | 概率数据。字典将状态标签（如 `'00'`、`'11'`）映射到概率值。列表/数组会自动标记为 `\|0>`、`\|1>`、... |
| title | `str` | 标题（为 API 兼容性而接受；不会转发给底层渲染器）。默认 `''`。 |
| figsize | `tuple`，可选 | 图像尺寸（为 API 兼容性而接受；不会转发给底层渲染器）。 |
| top_k | `int`，可选 | 仅显示概率最高的前 K 个结果 |
| save | `str`，可选 | 保存文件名（为 API 兼容性而接受；不会转发给底层渲染器）。 |

当 `data` 为列表或数组时，键会自动生成为 `\|0>`、`\|1>`、`\|2>` 等。当指定 `top_k` 时，仅显示概率值最大的 K 个条目。该函数内部委托给 `draw_probability_dict`。

### 返回值

`None`。该函数使用 Matplotlib 显示柱状图。

### 示例

```python
from pyqpanda3.visualization import plot_probabilities

# From a dictionary (e.g. measurement results)
plot_probabilities({'00': 0.5, '11': 0.5})

# From a list of probabilities
plot_probabilities([0.25, 0.25, 0.25, 0.25])

# Show only top 3 results
plot_probabilities({'00': 0.4, '01': 0.3, '10': 0.2, '11': 0.1}, top_k=3)
```

![](../../images/plots/zh_visualization_probabilities.png)

## draw_probability

根据量子状态标签及其概率的字典绘制概率柱状图。在绘图前，概率会被归一化，使其总和等于 1。

### 签名

```python
draw_probability(list)
```

### 参数

| 参数 | 类型 | 说明 |
|------|------|------|
| list | `dict` | 字典，键为量子状态标签，值为对应的（未归一化的）概率 |

### 返回值

`None`。该函数显示概率柱状图。

### 示例

```python
from pyqpanda3.visualization import draw_probability

# Plot raw measurement counts (will be normalized)
draw_probability({'00': 500, '01': 50, '10': 50, '11': 400})
```

![](../../images/plots/zh_visualization_draw_probability.png)

## draw_probability_dict

绘制过滤后的概率柱状图。与 `draw_probability` 不同，此函数仅显示概率严格大于零的条目。概率在绘图前会进行归一化。

### 签名

```python
draw_probability_dict(prob_dict)
```

### 参数

| 参数 | 类型 | 说明 |
|------|------|------|
| prob_dict | `dict` | 字典，键为量子状态标签，值为对应的概率 |

### 返回值

`None`。该函数显示过滤后的概率柱状图。

### 示例

```python
from pyqpanda3.visualization import draw_probability_dict

# Only non-zero probability states are displayed
draw_probability_dict({'00': 0.5, '01': 0.0, '10': 0.0, '11': 0.5})
```

![](../../images/plots/zh_visualization_draw_probability_dict.png)

## draw_probability_map 模块

`draw_probability_map` 模块封装了概率柱状图绘制功能，包含两个绘图函数：`draw_probability` 与 `draw_probability_dict`（二者同时也作为 `pyqpanda3.visualization` 包顶层导出，见上文）。典型的用法是先用 `CPUQVM` 模拟取态，再从态矢量计算各基态概率后绘图。

### 模块内容

| 名称 | 类型 | 说明 |
|------|------|------|
| `draw_probability` | 函数 | `draw_probability(list)` -- 绘制概率柱状图，绘图前自动归一化（参数名沿用上游命名） |
| `draw_probability_dict` | 函数 | `draw_probability_dict(prob_dict)` -- 绘制过滤后的概率柱状图，仅显示概率严格大于零的条目 |

两个函数均返回 `None`；绘图使用 SimHei 字体以支持中文标签，并在内部调用 `plt.show()`。

### 示例：模拟取态后绘制

```python
import matplotlib
matplotlib.use('Agg')  # 无头环境；交互环境可省略
import matplotlib.pyplot as plt

from pyqpanda3 import core as pq
from pyqpanda3.visualization.draw_probability_map import draw_probability_dict

# 1) 模拟贝尔态
prog = pq.QProg(2)
prog << pq.H(0) << pq.CNOT(0, 1)
machine = pq.CPUQVM()
machine.run(prog, 1000)
state = machine.result().get_state_vector()

# 2) 从态矢量计算各基态概率
probs = {f"{i:02b}": abs(state[i]) ** 2 for i in range(4)}
print(probs)

# 3) 绘制（无头模式下图形不弹出，保存当前图形）
draw_probability_dict(probs)
plt.savefig("bell_prob.png")
```

运行结果：

```
{'00': 0.5000000000000001, '01': 0.0, '10': 0.0, '11': 0.5000000000000001}
```

`bell_prob.png` 中显示两个等高的柱（`00` 与 `11`，各约 0.5），`01` 与 `10` 概率为 0 被过滤。

也可以直接传入测量计数（`draw_probability` 会自动归一化）：

```python
from pyqpanda3 import core as pq
from pyqpanda3.visualization.draw_probability_map import draw_probability

prog = pq.QProg(2)
prog << pq.H(0) << pq.CNOT(0, 1)
prog.append(pq.measure([0, 1], [0, 1]))
machine = pq.CPUQVM()
machine.run(prog, 1000)
draw_probability(machine.result().get_counts())
```

运行结果：显示 1000 次测量计数分布的柱状图（`00` 与 `11` 各约 500 次）。

## 另见

- [visualization 模块](index.md) -- 量子线路绘制与显示配置
- [bloch.md](bloch.md) -- Bloch 球可视化
