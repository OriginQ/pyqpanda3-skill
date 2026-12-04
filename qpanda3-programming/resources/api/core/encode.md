# 编码 -- 量子态编码

`Encode` 类的 API 参考，提供将经典数据编码到量子态的方法。每种编码方法使用不同的策略将输入数据映射到量子比特上，产生一个 `QCircuit`，可通过 `get_circuit()` 获取。

## Encode

```python
class Encode:
    def __init__() -> None
```

构造新的 `Encode` 实例。

---

## 编码方法

### basic_encode

将经典二进制字符串映射到量子比特。字符串中的每个字符决定对应量子比特的基态。**比特序为大端（big-endian）**：字符串左起第一个字符对应 `qubits` 列表中**最后一个**（最高位）量子比特——例如 `basic_encode([0, 1, 2, 3], "1010")` 会施加 X(1) 与 X(3)（'1' 位于字符串的第 2、4 位，对应比特 1、3）。

#### 签名

```python
basic_encode(qubits: list[int], data: str) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `str` | 二进制字符串数据（例如 `"1010"`）。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

#### 示例

```python
from pyqpanda3.core import Encode

enc = Encode()
enc.basic_encode([0, 1, 2, 3], "1010")
circuit = enc.get_circuit()
```

---

### amplitude_encode

使用振幅编码将经典数据编码到量子态。**要求输入矢量已归一化**（$\sum_i |x_i|^2 = 1$）：实测（0.4.1）不会自动归一化，未归一化输入直接抛 `RuntimeError: data is not normalized`，请先自行归一化（如 `x / np.linalg.norm(x)`）再传入。

#### 签名

```python
amplitude_encode(qubits: list[int], data: list[float]) -> None
amplitude_encode(qubits: list[int], data: list[complex]) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` 或 `list[complex]` | 经典数据矢量。**须已归一化**（不自动归一化，未归一化抛 `RuntimeError: data is not normalized`）。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

#### 示例

```python
from pyqpanda3.core import Encode

enc = Encode()
enc.amplitude_encode([0, 1], [0.5, 0.5, 0.5, 0.5])
circuit = enc.get_circuit()
```

---

### amplitude_encode_recursive

使用递归振幅编码将经典数据编码到量子态。此方法将编码分解为更小的子问题，产生更有结构的线路。

#### 签名

```python
amplitude_encode_recursive(qubits: list[int], data: list[float]) -> None
amplitude_encode_recursive(qubits: list[int], data: list[complex]) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` 或 `list[complex]` | 经典数据矢量。**须已归一化**（实测 0.4.x 不自动归一化，未归一化抛 `RuntimeError: data is not normalized`），与 `amplitude_encode` 要求一致。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

---

### angle_encode

通过将每个值映射到对应量子比特的旋转角度来编码经典数据。常用于变分量子算法。

#### 签名

```python
angle_encode(qubits: list[int], data: list[float], gate_type: GateType = GateType.RY) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` | 用作旋转角度的数据值。 |
| gate_type | `GateType` | 旋转门类型。默认为 `GateType.RY`。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

#### 示例

```python
from pyqpanda3.core import Encode, GateType

enc = Encode()
enc.angle_encode([0, 1, 2], [0.5, 1.0, 1.5], gate_type=GateType.RX)
circuit = enc.get_circuit()
```

---

### dense_angle_encode

通过使用两个旋转轴在每个量子比特上编码两个经典数据值，提供比标准角度编码更紧凑的编码。

#### 签名

```python
dense_angle_encode(qubits: list[int], data: list[float]) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` | 要编码的数据值。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

---

### iqp_encode

使用瞬时量子多项式（IQP, Instantaneous Quantum Polynomial）编码对数据进行编码，在 Hadamard 基中应用参数化对角门。

#### 签名

```python
iqp_encode(
    qubits: list[int],
    data: list[float],
    control_list: list[tuple[int, int]] = [],
    bool_inverse: bool = False,
    repeats: int = 1,
) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` | 要编码的数据值。 |
| control_list | `list[tuple[int, int]]` | 定义量子比特交互的配对。默认为空。 |
| bool_inverse | `bool` | 是否应用 IQP 线路的逆。默认为 `False`。 |
| repeats | `int` | 编码线路的重复次数。默认为 1。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

---

### bid_amplitude_encode

使用 BID（双向）振幅编码对数据进行编码，迭代地将目标态分解为更小的块。

#### 签名

```python
bid_amplitude_encode(qubits: list[int], data: list[float], split: int = -1) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` | 表示量子态的振幅矢量。 |
| split | `int` | 迭代分解的块大小。默认为 -1（自动）。当 `qubits` 长度为 2 时，必须设为 2。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

---

### dc_amplitude_encode

使用 DC（分治法，Divide-and-Conquer，arXiv:2008.01511）振幅编码对数据进行编码。通过 CSWAP 门层级合并振幅，需要额外辅助量子比特，因此所需量子比特数多于振幅编码。

#### 签名

```python
dc_amplitude_encode(qubits: list[int], data: list[float]) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` | 表示量子态的振幅矢量。所需量子比特数为 `2^ceil(log2(len(data))) - 1`，即数据长度必须能被填充为 2 的幂，且量子比特数足够。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

#### 说明

**所需量子比特数**：DC 编码通过分治策略用 CSWAP 门合并振幅，需要的量子比特数为

```
required_qubits = 2^ceil(log2(len(data))) - 1
```

例如：

| 数据维度 | 需要 qubits |
|----------|------------|
| 3 ~ 4 | 3 |
| 5 ~ 8 | 7 |
| 16 | 15 |

**替代方案**：对于 2 个量子比特编码 4 维数据，可使用其他编码：

- `bid_amplitude_encode(qubits, data, split=2)` — 可处理 2 qubits + 4 维数据
- `amplitude_encode(qubits, data)` — 通用振幅编码
- `angle_encode(qubits, data)` / `dense_angle_encode(qubits, data)` — 角度编码

#### 示例

```python
from pyqpanda3.core import Encode

enc = Encode()

# 正确：3 qubits 编码 4 维数据
enc.dc_amplitude_encode([0, 1, 2], [0.5, 0.5, 0.5, 0.5])
circuit = enc.get_circuit()

# 正确：15 qubits 编码 16 维数据
# enc.dc_amplitude_encode(list(range(15)), [1/16**0.5] * 16)
```

---

### schmidt_encode

使用 Schmidt 分解对数据进行编码。目标态被分解为子系统的乘积，并使用截断值来截断小的奇异值。

#### 签名

```python
schmidt_encode(qubits: list[int], data: list[float], cutoff: float = 0.0) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` | 表示量子态的振幅矢量。 |
| cutoff | `float` | 截断小奇异值的阈值。默认为 0.0（不截断）。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

#### 示例

```python
from pyqpanda3.core import Encode
import numpy as np

data = np.array([0.5, 0.5, 0.5, 0.5])
enc = Encode()
enc.schmidt_encode([0, 1], data.tolist(), cutoff=1)
circuit = enc.get_circuit()
```

---

### sparse_isometry

使用等距分解（sparse isometry）制备稀疏量子态。支持四种重载：

- `(qubits, dict[str, float])` — 稀疏实振幅
- `(qubits, dict[str, complex])` — 稀疏复振幅
- `(qubits, list[float])` — 稠密实振幅
- `(qubits, list[complex])` — 稠密复振幅

#### 签名

```python
sparse_isometry(qubits: list[int], data: dict[str, float]) -> None
sparse_isometry(qubits: list[int], data: dict[str, complex]) -> None
sparse_isometry(qubits: list[int], data: list[float]) -> None
sparse_isometry(qubits: list[int], data: list[complex]) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `dict[str, float]`、`dict[str, complex]`、`list[float]` 或 `list[complex]` | 稀疏态数据。字典输入需满足：① key 为只含 `'0'`/`'1'` 的二进制字符串；② 所有 key 长度相等，且 `len(key) ≤ len(qubits)`；③ 归一化 `∑\|value\|² = 1.0`（容差 1e⁻¹³）；④ 非空。列表输入视为完整态矢量。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。

#### 示例

```python
from pyqpanda3.core import Encode
import math

enc = Encode()
enc.sparse_isometry([0, 1], {"00": 1/math.sqrt(2), "11": 1/math.sqrt(2)})
circuit = enc.get_circuit()
```

#### 常见错误

```python
from pyqpanda3.core import Encode

enc = Encode()

# 反例 1：key 长度不一致
# enc.sparse_isometry([0, 1], {"0": 0.707, "11": 0.707})  # key must have same dimension

# 反例 2：key 含非二进制字符
# enc.sparse_isometry([0, 1], {"00": 0.707, "11": 0.707, "3": 0})  # key must be binary string

# 反例 3：振幅未归一化（原始示例，0.707² + 0.707² = 0.9997 ≠ 1.0）
# enc.sparse_isometry([0, 1], {"00": 0.707, "11": 0.707})  # must satisfy the normalization condition

# 反例 4：key 长度超过 qubits 数
# enc.sparse_isometry([0], {"00": 1.0})  # map key size > qubits size
```

---

### efficient_sparse

使用高效稀疏分解（Merging 算法）制备稀疏量子态。支持四种重载：

- `(qubits, dict[str, float])` — 稀疏实振幅
- `(qubits, dict[str, complex])` — 稀疏复振幅
- `(qubits, list[float])` — 稠密实振幅
- `(qubits, list[complex])` — 稠密复振幅

#### 签名

```python
efficient_sparse(qubits: list[int], data: dict[str, float]) -> None
efficient_sparse(qubits: list[int], data: dict[str, complex]) -> None
efficient_sparse(qubits: list[int], data: list[float]) -> None
efficient_sparse(qubits: list[int], data: list[complex]) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `dict[str, float]`、`dict[str, complex]`、`list[float]` 或 `list[complex]` | 与 `sparse_isometry` 相同的格式和约束：① key 为只含 `'0'`/`'1'` 的二进制字符串；② 所有 key 长度相等，且 `len(key) ≤ len(qubits)`；③ 归一化 `∑\|value\|² = 1.0`（容差 1e⁻¹³）；④ 非空。列表输入视为完整态矢量，维度需为 2 的幂（不足自动补 0）。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。输出量子比特与输入 `qubits` **同序**返回（0.4.1 实测 `get_out_qubits()` 与输入顺序一致，无逆序），但编码后仍建议用 `get_out_qubits()` 确认实际输出比特。

#### 与 `sparse_isometry` 的对比

| | `sparse_isometry` | `efficient_sparse` |
|---|---|---|
| **算法** | Pivoting | Merging |
| **适用场景** | 任意稀疏度 | 高稀疏度（非零项较少时更高效） |
| **输出 qubits 顺序** | 与输入同序 | 与输入同序（0.5.1 实测；以 `get_out_qubits()` 为准） |

#### 注意事项

- `get_out_qubits()` 返回的量子比特顺序与输入 `qubits` **同序**（0.5.1 实测；不要按旧文档的“逆序”硬编码）
- 线路通过 `dagger()` 生成，最终线路是合成后的优化线路

#### 示例

```python
from pyqpanda3.core import Encode
import math

enc = Encode()

# 方式 1：map 稀疏（实振幅）
enc.efficient_sparse(
    [0, 1, 2],
    {"000": 0.5, "101": 0.5, "110": 0.5, "111": 0.5}
)
circ = enc.get_circuit()
out = enc.get_out_qubits()  # [0, 1, 2] ← 同序（0.5.1 实测）

# 方式 2：map 稀疏（复振幅）
enc.efficient_sparse([0, 1, 2], {
    "000": complex(0.5, 0),
    "101": complex(0.5, 0),
    "111": complex(0.5, 0.5)
})

# 方式 3：vector 稠密实振幅
enc.efficient_sparse(
    [0, 1, 2],
    [1/math.sqrt(8)] * 8
)

# 方式 4：vector 稠密复振幅
enc.efficient_sparse(
    [0, 1, 2],
    [complex(0.5, 0), complex(0, 0.5), complex(0, 0), complex(0, 0),
     complex(0, 0), complex(0.5, 0), complex(0, 0.5), complex(0, 0)]
)
```

---

### ds_quantum_state_preparation

使用双稀疏态制备（DS, Dictionary-based Synthesis，arXiv:2108.13527）制备量子态。支持四种重载：

- `(qubits, dict[str, float])` — 稀疏实振幅
- `(qubits, dict[str, complex])` — 稀疏复振幅
- `(qubits, list[float])` — 稠密实振幅
- `(qubits, list[complex])` — 稠密复振幅

#### 签名

```python
ds_quantum_state_preparation(qubits: list[int], data: dict[str, float]) -> None
ds_quantum_state_preparation(qubits: list[int], data: dict[str, complex]) -> None
ds_quantum_state_preparation(qubits: list[int], data: list[float]) -> None
ds_quantum_state_preparation(qubits: list[int], data: list[complex]) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。量子比特需求量翻倍：`len(key) * 2 ≤ len(qubits)`，即所需量子比特数为逻辑维度的 2 倍。 |
| data | `dict[str, float]`、`dict[str, complex]`、`list[float]` 或 `list[complex]` | 与 `sparse_isometry` 相同的格式和约束：① key 为只含 `'0'`/`'1'` 的二进制字符串；② 所有 key 长度相等，且 `len(key) ≤ len(qubits)`；③ 归一化 `∑\|value\|² = 1.0`（容差 1e⁻¹³）；④ 非空。列表输入视为完整态矢量，维度需为 2 的幂（不足自动补 0）。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。输出量子比特为 qubits 的后半段（内存比特 m），可通过 `get_out_qubits()` 查看。

#### 说明

**量子比特布局**（DS 算法使用查找表风格线路，将振幅存储在"内存"区域）：

| 角色 | 位置 | 说明 |
|------|------|------|
| 控制比特 u | `q[0]` | 控制位 |
| 地址比特 a | `q[1..n-1]` | 共 `key 长度 - 1` 个 |
| 内存比特 m | `q[n..2n-1]` | 输出 qubits，`get_out_qubits()` 返回 |

**数据维度与所需 qubits 对照**：

| key 长度 | 逻辑维度 | 最少需要 qubits |
|----------|----------|----------------|
| 2 | 4 | 4 |
| 3 | 8 | 6 |
| 4 | 16 | 8 |

#### 与其他编码的关键区别

| 方法 | 所需 qubits | 特点 |
|------|------------|------|
| `amplitude_encode` | `n` | 标准振幅编码，最少 qubits |
| `sparse_isometry` | `n` | Pivoting 算法，稀疏场景优化 |
| `efficient_sparse` | `n` | Merging 算法，高稀疏度更优 |
| `bid_amplitude_encode` | `(s+1)×(2^n/2^s)-1` | 深度与宽度可调（split 参数） |
| `ds_quantum_state_preparation` | `2n` | DS 算法，用 2 倍 qubits 换更浅的线路 |

#### 示例

```python
from pyqpanda3.core import Encode
import math

enc = Encode()

# 方式 1：map 稀疏实振幅 — 3-bit key 需要 6 qubits
enc.ds_quantum_state_preparation(
    [0, 1, 2, 3, 4, 5],
    {"000": 0.5, "101": 0.5, "111": 0.5, "110": 0.5}
)
circ = enc.get_circuit()
out = enc.get_out_qubits()  # [3, 4, 5]（后半段）

# 方式 2：vector 稠密实振幅 — 8 维数据需要 6 qubits
enc.ds_quantum_state_preparation(
    [0, 1, 2, 3, 4, 5],
    [1/math.sqrt(8)] * 8
)

# 方式 3：map 稀疏复振幅
enc.ds_quantum_state_preparation(
    [0, 1, 2, 3, 4, 5],
    {"000": complex(0.5, 0), "111": complex(0.5, 0.5), "101": complex(0.5, 0)}
)
```

---

### approx_mps_encode

使用近似矩阵积态（MPS, Matrix Product State）编码对数据进行编码。MPS 编码使用通过迭代扫描优化的低秩近似。

#### 签名

```python
approx_mps_encode(qubits: list[int], data: list[float], layers: int = 3, sweeps: int = 100, double2float: bool = False) -> None
approx_mps_encode(qubits: list[int], data: list[complex], layers: int = 3, sweeps: int = 100) -> None
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| qubits | `list[int]` | 要编码的量子比特索引。 |
| data | `list[float]` 或 `list[complex]` | 要编码的经典输入数据。需满足：① `∑\|value\|² = 1.0`（容差 1e⁻⁸）；② `data.size() > 2`；③ `ceil(log2(len(data))) ≤ len(qubits)`。 |
| layers | `int` | 解纠缠层数。越大线路越深但保真度越高。默认为 3。 |
| sweeps | `int` | 迭代优化轮数。默认为 100。 |
| double2float | `bool` | 编码前将 double 数据转换为 float 精度（省内存）。默认为 `False`。仅适用于 `list[float]` 重载。**注意**：因精度损失导致归一化检查无法通过，实际不可用，建议保持默认 `False`。 |

#### 返回

无。线路存储在内部，可通过 `get_circuit()` 获取。输出量子比特与输入 `qubits` 同序，可通过 `get_out_qubits()` 查看。

#### 说明

**验证规则**：

- `∑\|value\|²` 必须等于 1.0，容差 1e⁻⁸
- `data.size() > 2`（MPS 不适合 ≤ 2 维）
- `ceil(log2(data.size())) ≤ q.size()`

**参数调节指南**：

| 场景 | `layers` | `sweeps` | 说明 |
|------|----------|----------|------|
| 快速验证 | 1-2 | 20-50 | 低精度，快速出结果 |
| 平衡 | 3 | 100 | 默认，保真度通常 > 0.99 |
| 高保真 | 5-10 | 200-500 | 线路更深但逼近更精确 |

**调试技巧**：调用前打印平方和确认归一化：`print(sum(x*x for x in data))`（应 ≈ 1.0）

#### 示例

```python
from pyqpanda3.core import Encode
import math

enc = Encode()

# 反例：浮点累加可能略超容差
# data = [1/math.sqrt(32)] * 32  # 数学上平方和为 1，但浮点累加可能略超 1e⁻⁸ 容差
# enc.approx_mps_encode([0, 1, 2, 3, 4], data)  # RuntimeError: Data is not normalized

# 正例：显式归一化保证通过
raw = [1.0] * 32
norm = math.sqrt(sum(x*x for x in raw))
data = [x / norm for x in raw]

enc.approx_mps_encode([0, 1, 2, 3, 4], data, layers=3, sweeps=100)
circ = enc.get_circuit()
out = enc.get_out_qubits()  # [0, 1, 2, 3, 4]（与输入同序）

# 验证保真度
fid = enc.get_fidelity(data)
print(f"Fidelity: {fid}")

# 复振幅版本
data_c = [complex(x, 0) for x in data]
enc.approx_mps_encode([0, 1, 2, 3, 4], data_c, layers=5, sweeps=200)

# ⚠️ 反例：double2float=True 因精度丢失，归一化检查无法通过
# 数据先转为 float 损失精度，累加误差超过 1e⁻⁸ 容差
# 应走默认 double 路径
# enc.approx_mps_encode([0, 1, 2, 3, 4], data, double2float=True)
# RuntimeError: Data is not normalized
```

---

## 工具方法

### Encode.get_circuit

获取最近一次编码调用生成的量子线路。

#### 签名

```python
Encode.get_circuit() -> QCircuit
```

#### 返回

编码方法产生的 `QCircuit`。

---

### Encode.get_out_qubits

获取编码过程的输出量子比特。

#### 签名

```python
Encode.get_out_qubits() -> list[int]
```

#### 返回

表示编码输出的量子比特索引列表。

---

### Encode.get_fidelity

计算编码量子态与输入数据描述的目标态之间的保真度。

#### 签名

```python
Encode.get_fidelity(data: list[float]) -> float
Encode.get_fidelity(data: list[complex]) -> float
```

#### 参数

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| data | `list[float]` 或 `list[complex]` | 用于保真度计算的输入数据。 |

#### 返回

计算得到的保真度值，表示编码态与目标态的接近程度。

---

## 另见

- [QCircuit](./circuit.md)
- [QProg](./circuit.md)
- [模拟器](./simulator.md)
