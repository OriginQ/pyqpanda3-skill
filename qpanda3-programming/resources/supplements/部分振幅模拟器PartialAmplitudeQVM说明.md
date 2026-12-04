---
tags: [PartialAmplitudeQVM, get_state_vector, 部分振幅, 基态, 二进制, binary basis, ndarray, complex64, complex128, precision, basis state, pyqpanda3 0.5.0]
summary: PartialAmplitudeQVM.get_state_vector：0.5.0 起入参为二进制基态字符串（如 "000"、"101"）、返回 numpy ndarray（complex64/128，随 precision）；并给出版本差异（0.4.1 及以前为十进制索引串 + list）与基态排序规则 | PartialAmplitudeQVM.get_state_vector: 0.5.0 takes binary basis-state strings and returns a NumPy ndarray (complex64/128 by precision), with 0.4.1-and-earlier differences and basis ordering rules
---

# 部分振幅模拟器 PartialAmplitudeQVM 说明

> **适用版本：pyqpanda3 >= 0.5.0**：入参为**二进制基态串**、返回 **numpy ndarray**。0.4.1 及以前的"十进制索引串 + `list[complex]` "已不适用（差异见 §3）。

## 1. get_state_vector 入参（0.5.0 起）

**适用版本：pyqpanda3 >= 0.5.0**

`get_state_vector(amplitudes: list[str])`：入参是一个字符串列表，每个元素对应一个**计算基态**的**二进制表示**。

- **二进制基态串**：由 `0`/`1` 组成，通常按比特数书写（例如 3 比特系统用 `"000"`、`"011"`、`"101"`）；实现按无符号二进制数解析，**允许前导零/右对齐，不强制长度等于比特数**。
- 非二进制基态（如十进制 `"0"`、`"3"`，或十六进制 `"0x3"`）会抛
  `RuntimeError: partial amplitude index must be a binary basis state (digits 0/1).`
- 基态索引超出态维度时抛 `RuntimeError`。

```python
from pyqpanda3.core import PartialAmplitudeQVM, QProg, H, CNOT

qvm = PartialAmplitudeQVM()
qvm.run(QProg() << H(0) << CNOT(0, 1))

# 2 比特系统：二进制基态串
amps = qvm.get_state_vector(["00", "11"])
print(amps, amps.dtype)     # 0.5.0 实测：ndarray, complex128
```

## 2. 返回类型（0.5.0 起为 ndarray）

**适用版本：pyqpanda3 >= 0.5.0**

- 返回**按入参顺序**排列的 **numpy ndarray**；
- dtype 随模拟器精度：float32 → `complex64`，float64 → `complex128`（默认 float64）；
- 不再是 0.4.1 及以前的 `list[complex]`。

## 3. 版本差异（务必按目标版本生成代码）

| 行为 | 0.4.1 及以前 | 0.5.0 起 |
|---|---|---|
| 入参格式 | 非负**十进制整数字符串**（`"0"`、`"3"`）；十六进制自 0.4.1 起被拒绝；二进制/八进制会被按十进制误解析 | **二进制基态串**（`"000"`、`"101"`，长度=比特数） |
| 返回类型 | `list[complex]` | **numpy ndarray**（complex64/128） |
| 非二进制/越界 | 十进制解析越界时抛 `RuntimeError: current pmeasure amplitude > max_amplitude` | 非二进制基态抛 `RuntimeError: partial amplitude index must be a binary basis state (digits 0/1).`；越界抛 `RuntimeError` |

> 生成代码时请先确认目标 pyqpanda3 版本：技能库当前兼容基线为 **>= 0.5.0**，因此默认使用**二进制基态串**写法。

## 4. 基态排序规则（0.5.0 起仍适用）

**适用版本：pyqpanda3 >= 0.5.0**

基态的表示与索引遵循**索引大的比特在左侧**的规则进行有序排列。

对于由 q0、q1 组成的量子系统，当 q1 的比特索引大于 q0 的比特索引时：
- 系统的态表示为 `|q1 q0>`
- 具体的基态有序列表依次为：`|00>`, `|01>`, `|10>`, `|11>`
- 对应的基态索引依次为：`0`, `1`, `2`, `3`

```text
q1(高位) q0(低位)
  0       0   →  |00>  → 索引 0
  0       1   →  |01>  → 索引 1
  1       0   →  |10>  → 索引 2
  1       1   →  |11>  → 索引 3
```

> 与二进制基态串的对应：`"00"`→索引 0、`"01"`→1、`"10"`→2、`"11"`→3（高位在左）。

## 5. precision（0.5.0 起）

**适用版本：pyqpanda3 >= 0.5.0**

`PartialAmplitudeQVM(precision="float32"|"float64")`，默认 `"float64"`；只读属性 `precision` / `supported_precisions`。返回数组 dtype 随该精度。

```python
from pyqpanda3.core import PartialAmplitudeQVM

qvm32 = PartialAmplitudeQVM(precision="float32")   # 变量名避开 §1 的 qvm，避免覆盖已 run 的实例
print(qvm32.precision, tuple(qvm32.supported_precisions))
```

## 6. 常见错误

**适用版本：pyqpanda3 >= 0.5.0**

> 以下两个 ✅ 示例均为自包含代码：先创建 `PartialAmplitudeQVM` 并 `run` 程序，再调用 `get_state_vector`，可单独执行。

❌ **错误：按 0.4.x 习惯传十进制索引串**
```python
# amps = qvm.get_state_vector(["0", "3"])
# → RuntimeError: partial amplitude index must be a binary basis state (digits 0/1).
```

✅ **正确：传二进制基态串（如 `"00"`、`"11"`；允许前导零，不强制长度）**
```python
from pyqpanda3.core import PartialAmplitudeQVM, QProg, H, CNOT

qvm = PartialAmplitudeQVM()
qvm.run(QProg() << H(0) << CNOT(0, 1))   # 必须先 run，get_state_vector 依赖当前程序状态
amps = qvm.get_state_vector(["00", "11"])
```

❌ **错误：把返回值当 Python list 修改**
```python
# amps.append(...)   # ndarray 无 append；需要 list 时显式 amps.tolist()
```

✅ **正确：按 ndarray 使用**
```python
import numpy as np
from pyqpanda3.core import PartialAmplitudeQVM, QProg, H, CNOT

qvm = PartialAmplitudeQVM()
qvm.run(QProg() << H(0) << CNOT(0, 1))
amps = qvm.get_state_vector(["00", "11"])
probs = np.abs(amps) ** 2
```

> 生成的代码中应包含注释说明入参规则（二进制基态串），或在回答中附加说明。

## 7. 另见

- `0.5.0-精度与能力.md` —— precision/capabilities/simd 等 0.5.0 能力总览
- `新模拟器与初态设置说明.md` —— MPSQVM/SingleAmplitudeQVM/current_state
- `../api/core/simulator.md` —— PartialAmplitudeQVM API 主文档
