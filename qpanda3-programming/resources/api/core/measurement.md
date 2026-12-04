# 测量 — measure, MeasureNode, QResult, StabilizerResult

pyqpanda3 中量子测量操作的 API 参考。

## measure

创建将量子比特映射到经典比特的测量操作。

### 签名

```python
measure(qubit: int, cbit: int) -> MeasureNode
measure(qubits: list[int], cbits: list[int]) -> list[MeasureNode]
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubit | `int` | 要测量的量子比特索引 |
| cbit | `int` | 存储结果的经典比特索引 |
| qubits | `list[int]` | 要测量的多个量子比特索引 |
| cbits | `list[int]` | 存储结果的多个经典比特索引 |

### 返回

`MeasureNode` 或 `list[MeasureNode]` — 要追加到 `QProg` 的测量节点。

### 示例

```python
from pyqpanda3.core import H, CNOT, CPUQVM, QProg, measure

qvm = CPUQVM()
prog = QProg()

# 单量子比特测量
prog << H(0) << measure(0, 0)

# 多量子比特测量
prog << CNOT(0, 1) << measure([0, 1], [0, 1])

qvm.run(prog, 1000)
result = qvm.result()
print(result.get_counts())
```

## MeasureNode

表示将量子比特绑定到经典比特的测量操作。

### 签名

```python
class MeasureNode
```

`MeasureNode` 对象由 `measure()` 函数创建，并通过 `<<` 运算符追加到 `QProg` 实例。

```python
from pyqpanda3.core import measure

m = measure(0, 0)
prog << m
```

## QResult

存储量子模拟的结果，包括测量计数、态矢量和概率分布。

### 签名

```python
class QResult:
    def __init__() -> None
```

### 方法

#### QResult.get_state_vector

```python
get_state_vector() -> list[complex]
```

返回模拟后的量子系统态矢量。

#### QResult.get_counts

```python
get_counts() -> dict[str, int]
```

返回将测量结果比特串映射到其计数的字典。

```python
# 示例输出: {'00': 487, '11': 513}
result.get_counts()
```

#### QResult.get_prob_list

```python
get_prob_list(qubits: list[int] = []) -> list[float]
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 量子比特索引（默认所有量子比特） |

返回概率列表。**0.5.x 实测行为（取决于 `QResult.shots()`）**：
- `shots() == 0`（程序无 measure，或 `run(prog, 0)`）：`qubits` **生效**，返回指定比特的子集概率，列表长度为 `2^len(qubits)`；
- `shots() > 0`（有 measure 且采样）：`qubits` 被忽略，返回全量概率（0.5.0/0.5.1 实测）。

#### QResult.get_prob_dict

```python
get_prob_dict(qubits: list[int] = []) -> dict[str, float]
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 量子比特索引（默认所有量子比特） |

返回比特串到概率的字典。**0.5.x 实测行为（取决于 `QResult.shots()`）**：
- `shots() == 0`（程序无 measure，或 `run(prog, 0)`）：`qubits` **生效**，返回指定比特的子集/边缘概率，键长度为 `len(qubits)`；
- `shots() > 0`（有 measure 且采样）：`qubits` 被忽略，返回全量概率（0.5.0/0.5.1 实测）。

#### QResult.shots

```python
shots() -> int
```

返回测量 shot 数。

#### QResult.print_results

```python
print_results() -> None
```

将测量结果打印到标准输出。

## StabilizerResult

Stabilizer 模拟器的结果类。继承自 `QResult`。

### 签名

```python
class StabilizerResult(QResult):
    def __init__() -> None
```

### 方法

#### StabilizerResult.get_state_vector

> 适用版本：pyqpanda3 >= 0.5.0（行为变更）

```python
get_state_vector() -> list[complex]
```

返回稳定器态的态矢量。

> **注意（0.5.0 起）**：稳定器模拟器**不保存态矢量**，本方法**总是抛出 `RuntimeError`**（`state vector unavailable for stabilizer`），不再返回空列表。需要态矢量/振幅数据时请改用 `CPUQVM`，或使用 `get_counts()` / `get_prob_dict()`。0.4.1 的“返回 `[]`”行为已不适用。

### 示例

```python
from pyqpanda3.core import H, CNOT, Stabilizer, QProg, measure, NoiseModel

qvm = Stabilizer()
prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)

qvm.run(prog, 1000, NoiseModel())
result = qvm.result()  # StabilizerResult
print(result.get_counts())
```

## 另见

- [模拟器](simulator.md) — CPUQVM、Stabilizer 和其他模拟器
- [线路](circuit.md) — QProg 用于构建量子程序
- [噪声](noise.md) — NoiseModel 用于含噪声模拟
