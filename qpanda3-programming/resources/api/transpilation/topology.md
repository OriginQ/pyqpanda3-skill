# generate_topology

为指定数量的量子比特和拓扑类型生成芯片耦合图（拓扑）。

## 签名

```python
generate_topology(
    num_qubit: int,
    topology_type: str,
) -> list[list[int]]
```

## 参数

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| num_qubit | `int` | 拓扑中的量子比特数量。 |
| topology_type | `str` | 拓扑类型。**必须是以下三个字符串之一**：`"linear"`（链式拓扑）、`"all-to-all"`（全连接拓扑）、`"square"`（方格网格拓扑）。**传入其他字符串不会抛异常**：实测（0.4.1）仅打印 `Unknown topology type` 并返回空列表 `[]`。空拓扑传入 transpile 等于无耦合约束——请校验返回列表非空后再使用（详见 [量子线路转译说明](../../supplements/量子线路转译说明.md) 的异常现象小节）。 |

## 拓扑类型详解

### `"linear"` — 链式拓扑

所有量子比特排成一条直线，每个比特仅与左右邻居相连。

- **边数**：`num_qubit - 1`，边集为 `[0,1], [1,2], ..., [n-2, n-1]`
- **特点**：结构简单，适合浅层线路；非相邻比特需通过 SWAP 门交互
- **节点数**：与 `num_qubit` 一致

### `"all-to-all"` — 全连接拓扑

每个量子比特与所有其他比特直接相连。

- **边数**：`num_qubit × (num_qubit - 1) / 2`
- **特点**：最大连通性，无需 SWAP 即可执行任意两比特门；通常与实际硬件限制不符
- **节点数**：与 `num_qubit` 一致

### `"square"` — 方格网格拓扑

量子比特排列在二维方格网格中，每个节点连接上下左右四个邻居（边界节点除外）。

- **网格大小**：`side_length = floor(sqrt(num_qubit)) + 1`，生成 `side_length × side_length` 的网格
- **特点**：模拟二维芯片拓扑结构，适合需要局部交互的算法
- **节点数**：实际网格节点数为 `side_length²`，**可能大于 `num_qubit`**。例如 `num_qubit = 5` 时 `side_length = 3`，生成 3×3 共 9 个节点，其中索引 0-4 对应传入的 5 个量子比特，索引 5-8 为占位节点。

## 返回值

`list[list[int]]` -- 边列表，其中每条边是一个二元素列表 `[u, v]`，表示物理量子比特 `u` 和物理量子比特 `v` 之间的双向连接。

## 示例

生成 4 量子比特的线性拓扑：

```python
from pyqpanda3.transpilation import generate_topology

topology = generate_topology(4, "linear")
# topology = [[0, 1], [1, 2], [2, 3]]
```

生成 5 量子比特的方格拓扑：

```python
from pyqpanda3.transpilation import generate_topology

topology = generate_topology(5, "square")
# side_length = 3, 生成 3×3 共 9 个节点的网格
# topology = [[0,1], [0,3], [1,2], [1,4], [2,5], [3,4], [3,6], [4,5], [4,7], [5,8], [6,7], [7,8]]
```

生成 4 量子比特的全连接拓扑：

```python
from pyqpanda3.transpilation import generate_topology

topology = generate_topology(4, "all-to-all")
# topology = [[0,1], [0,2], [0,3], [1,2], [1,3], [2,3]]
```

将生成的拓扑用于 Transpiler：

```python
from pyqpanda3.transpilation import Transpiler, generate_topology

topology = generate_topology(5, "linear")
transpiler = Transpiler()
result = transpiler.transpile(prog, chip_topology_edges=topology)
```

## 另见

- [Transpiler](transpiler.md) -- 在转译中使用生成的拓扑
