---
tags: [topology_aware_mps_encode, Encode, 拓扑感知, MPS编码, 振幅编码, 拓扑, 编码, state preparation, 状态制备]
summary: 说明 pyqpanda3 0.4.0 新增的 Encode.topology_aware_mps_encode 拓扑感知 MPS 振幅编码的用法与数据约束 | Usage of Encode.topology_aware_mps_encode topology-aware MPS amplitude encoding added in pyqpanda3 0.4.0
---

# 拓扑感知 MPS 编码说明

## 核心规则

1. **`Encode.topology_aware_mps_encode`（0.4.0 新增）**：拓扑保持的 MPS 近似振幅编码，仅在拓扑边列表指定的物理连接量子比特对之间生成双比特门，实现零 SWAP 开销。
2. **数据硬约束**：`data` 必须已归一化、长度为 2 的幂且 `>= 16`；`topology` 必须连通。违反抛出 `RuntimeError`。
3. **线路经 `get_circuit()` 获取**，编码质量用 `get_fidelity(data)` 评估，`depth`（解纠缠遍数）越大保真度越高。

## `topology_aware_mps_encode` 接口

```
topology_aware_mps_encode(qubits: list[int], data: list[float], topology: list[list[int]], depth: int = 3) -> None
topology_aware_mps_encode(qubits: list[int], data: list[complex], topology: list[list[int]], depth: int = 3) -> None
```

| 参数 | 类型 | 说明 |
|------|------|------|
| `qubits` | `list[int]` | 可用于编码的量子比特 |
| `data` | `list[float]` 或 `list[complex]` | 目标振幅矢量；必须已归一化，长度为 2 的幂且 >= 16 |
| `topology` | `list[list[int]]` | 芯片拓扑边列表，每个元素为 `[qubit_a, qubit_b]`（如 4 比特线性链 `[[0, 1], [1, 2], [2, 3]]`） |
| `depth` | `int` | 解纠缠遍数，默认 3 |

**返回**: 无。线路存储在 `Encode` 对象内部，用 `get_circuit()` 取出。

## 完整示例

```python
from pyqpanda3.core import Encode

data = [0.25] * 16
topology = [[0, 1], [1, 2], [2, 3]]

encoder = Encode()
encoder.topology_aware_mps_encode([0, 1, 2, 3], data, topology, depth=3)

circuit = encoder.get_circuit()
fidelity = round(encoder.get_fidelity(data), 6)
print(type(circuit).__name__, fidelity)
```

## 常见错误

❌ **错误：数据长度不足或未归一化**
```python
# data = [0.5] * 8                       # 长度 < 16，抛 RuntimeError
# data = [1.0] * 16                      # 未归一化，抛 RuntimeError
```

✅ **正确：使用归一化的 2 的幂且 >= 16 长度数据**
```python
data = [0.25] * 16
```

❌ **错误：把 topology 当作邻接矩阵传入**
```python
# topology = [[0, 1, 0], [1, 0, 1], [0, 1, 0]]  # 应传入边列表
```

✅ **正确：传入边列表**
```python
topology = [[0, 1], [1, 2], [2, 3]]
```
