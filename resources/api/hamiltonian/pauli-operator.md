# PauliOperator

`PauliOperator` 表示作用于量子比特的泡利字符串的加权和。它是 pyqpanda3 中定义量子可观测量和问题哈密顿量的主要类。算符中的每一项是特定量子比特上泡利矩阵（$I$、$X$、$Y$、$Z$）的张量积，乘以一个复系数：

$$O = \sum_i c_i \, \bigotimes_j \sigma_{ij}$$

其中 $\sigma_{ij} \in \{I, X, Y, Z\}$ 且 $c_i \in \mathbb{C}$。

四个泡利矩阵为：

$$I = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}, \quad X = \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}, \quad Y = \begin{pmatrix} 0 & -i \\ i & 0 \end{pmatrix}, \quad Z = \begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}$$

## 构造

### 默认构造函数

```python
PauliOperator() -> PauliOperator
```

构造一个空的（零）PauliOperator，没有项。

### 拷贝构造函数

```python
PauliOperator(pauli_operator: PauliOperator) -> PauliOperator
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `pauli_operator` | `PauliOperator` | 要深拷贝的现有 PauliOperator。 |

### 从字符串构造

```python
PauliOperator(pauli: str) -> PauliOperator
```

从单个泡利字符构造 PauliOperator，在量子比特 0 上创建单泡利项算符。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `pauli` | `str` | 单个泡利字符（`"X"`、`"Y"`、`"Z"` 或 `"I"`）。在量子比特 0 上创建单泡利项算符。 |

### 从字典构造

```python
PauliOperator(pauli_with_coef_s: dict[str, complex]) -> PauliOperator
```

从将泡利字符串映射到复系数的字典构造 PauliOperator。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `pauli_with_coef_s` | `dict[str, complex]` | 例如 `{"X0 Z1": 1.1, "Y2 I1": 2.1+0j}` 的字典。 |

### 从并行列表构造（稀疏表示法）

```python
PauliOperator(paulis: list[str], coefs: list[complex]) -> PauliOperator
```

从两个并行列表——泡利字符串及其系数——构造。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `paulis` | `list[str]` | 泡利字符串列表，例如 `["X0 Z1", "Y2 I1"]`。 |
| `coefs` | `list[complex]` | 系数列表，例如 `[1.1+0j, 2.1+0j]`。必须与 `paulis` 长度相同。 |

### 从并行列表构造（紧凑表示法）

```python
PauliOperator(paulis: list[str], coefs: list[complex], AB_is_A1_B0: bool) -> PauliOperator
```

使用紧凑泡利表示法从并行列表构造，其中每个字符串字符按位置映射到量子比特索引。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `paulis` | `list[str]` | 紧凑泡利字符串列表，例如 `["XZI", "IZX"]`。字符位置映射到量子比特索引。 |
| `coefs` | `list[complex]` | 系数列表，例如 `[1.1+0j, 2.1+0j]`。必须与 `paulis` 长度相同。 |
| `AB_is_A1_B0` | `bool` | 如果为 `True`，使用大端序（big-endian），字符索引 0 对应最高量子比特索引（即 A1 B0 约定）。如果为 `False`，字符索引 0 对应量子比特 0（小端序）。 |

### 从元组列表构造

```python
PauliOperator(paulis_qbits_coef__s: list[tuple[str, list[int], complex]]) -> PauliOperator
```

从元组列表构造，每个元组指定泡利字符串、量子比特索引和系数。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `paulis_qbits_coef__s` | `list[tuple[str, list[int], complex]]` | 例如 `[("XZ", [0, 4], 1.1+0j), ("YX", [1, 2], 2.1+0j)]`。每个元组为 `(泡利字符串, 量子比特索引, 系数)`。 |

### 从矩阵构造

```python
PauliOperator(mat: numpy.ndarray) -> PauliOperator
```

通过将实值矩阵分解为泡利字符串之和来构造 PauliOperator。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `mat` | `numpy.ndarray` | 实值方阵（二维，双精度）。矩阵维度必须是 2 的幂。 |

## 运算符

### 加法

```python
PauliOperator.__add__(other: PauliOperator) -> PauliOperator
PauliOperator.__add__(num: complex) -> PauliOperator
PauliOperator.__radd__(num: complex) -> PauliOperator
PauliOperator.__iadd__(other: PauliOperator) -> PauliOperator
PauliOperator.__iadd__(num: complex) -> PauliOperator
```

将两个 PauliOperator 相加或加上标量（视为恒等算子上的系数）。当两个项具有相同的泡利字符串时，它们的系数被求和。返回新的 `PauliOperator`。

### 减法

```python
PauliOperator.__sub__(other: PauliOperator) -> PauliOperator
PauliOperator.__sub__(num: complex) -> PauliOperator
PauliOperator.__rsub__(num: complex) -> PauliOperator
PauliOperator.__isub__(other: PauliOperator) -> PauliOperator
PauliOperator.__isub__(num: complex) -> PauliOperator
```

从一个 PauliOperator 减去另一个，或减去标量。对于 `num - self`，结果等价于 `PauliOperator("I") * num - self`。

### 一元取负

```python
PauliOperator.__neg__() -> PauliOperator
```

返回算符的取负，等价于 `self * (-1)`。

### 乘法

```python
PauliOperator.__mul__(other: PauliOperator) -> PauliOperator
PauliOperator.__mul__(scalar: complex) -> PauliOperator
PauliOperator.__rmul__(scalar: complex) -> PauliOperator
```

将两个 PauliOperator 相乘（遵循泡利代数规则：$X^2 = I$、$XY = iZ$ 等）或将所有系数乘以标量。返回新的 `PauliOperator`。

### 原地乘法

```python
PauliOperator.__imul__(other: PauliOperator) -> PauliOperator
```

将当前 PauliOperator 与另一个 PauliOperator 原地相乘，遵循泡利代数规则。当前对象被更新为乘积。

### 矩阵乘法（@）

```python
PauliOperator.__matmul__(other: PauliOperator) -> PauliOperator
```

等价于 `__mul__`。使用泡利代数计算两个 PauliOperator 的乘积。

### 张量积

```python
PauliOperator.tensor(other: PauliOperator) -> PauliOperator
PauliOperator.tensor(n: int) -> PauliOperator
```

计算此算符与另一个算符的张量积（Kronecker 积），或与其自身 `n-1` 次的张量积。在结果中，左操作数的量子比特索引保持不变，而右操作数的索引偏移左操作数的量子比特数。

### 拷贝

```python
PauliOperator.__copy__() -> PauliOperator
```

返回此 PauliOperator 的副本。

### 相等

```python
PauliOperator.__eq__(other: PauliOperator) -> bool
```

如果两个 PauliOperator 具有相同的项和相同的系数，则它们相等。

## 方法

### str_with_I

```python
PauliOperator.str_with_I(AB_is_A1_B0: bool = True) -> str
```

返回包含恒等（`I`）字符的格式化的字符串表示，使用紧凑泡利表示法。如果 `AB_is_A1_B0` 为 `True`，字符串中的第一个字符对应最高量子比特索引。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `AB_is_A1_B0` | `bool` | 控制量子比特到字符索引的顺序。默认 `True`。 |

<strong>返回：</strong> 格式化的字符串表示，以紧凑表示法显示泡利算符，例如 `{ qubit_total = 2, paulis = ['ZX'], coefs = [1 + 0j] }`。

### str_no_I / str_without_I

```python
PauliOperator.str_no_I() -> str
PauliOperator.str_without_I() -> str
```

返回不包含恒等项的字符串表示，格式与 `print()` 相同。

<strong>返回：</strong> 格式化的字符串表示，例如 `{ qubit_total = 2, pauli_with_coef_s = { 'X0 Z1 ':1 + 0j, } }`。

### matrix

```python
PauliOperator.matrix() -> numpy.ndarray
```

将 PauliOperator 转换为其稠密矩阵表示。

<strong>返回：</strong> 形状为 `(2^n, 2^n)` 的复值 NumPy 数组，其中 `n` 是量子比特数。

### group_commuting

```python
PauliOperator.group_commuting(qubit_wise: bool = False) -> list[PauliOperator]
```

将项分组为可交换子集。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `qubit_wise` | `bool` | 如果为 `True`，使用逐量子比特对易（同一量子比特上的泡利必须对易）。如果为 `False`，使用完全对易（对易子为零）。默认 `False`。 |

<strong>返回：</strong> PauliOperator 对象列表，每个对象代表一组互相可交换的项。

### terms

```python
PauliOperator.terms() -> list[PauliTerm]
```

返回组成此算符的各个泡利项。

<strong>返回：</strong> `PauliTerm` 对象列表。

### to_qcircuits

```python
PauliOperator.to_qcircuits() -> list[tuple[QCircuit, complex]]
```

将每一项转换为与其系数配对的量子线路。

<strong>返回：</strong> `(QCircuit, complex)` 元组列表。

### to_hamiltonian_pq2

```python
PauliOperator.to_hamiltonian_pq2() -> list[tuple[dict[int, str], complex]]
```

将 PauliOperator 转换为旧版 QPanda2 `QHamiltonian` 项表示。

<strong>返回：</strong> 与旧版 QPanda2 API 兼容的 `(dict[int, str], complex)` 元组列表。

### qubits

```python
PauliOperator.qubits() -> tuple[list[int], list[int]]
```

返回算符中涉及的量子比特，分为仅受恒等作用和受非恒等泡利作用的两组。

<strong>返回：</strong> 元组 `(仅受恒等作用的量子比特, 受非恒等泡利作用的量子比特)`。

### max_qbit_idx

```python
PauliOperator.max_qbit_idx() -> int
```

返回算符中任何项引用的最大量子比特索引。

<strong>返回：</strong> 整数量子比特索引。

### data_3tuple_list_complex_coeff

```python
PauliOperator.data_3tuple_list_complex_coeff() -> list[tuple[str, list[int], complex]]
```

以 `(泡利字符串, 量子比特索引, 复系数)` 元组列表的形式返回内部数据。

<strong>返回：</strong> 例如 `[("XXZ", [0, 1, 4], 1+2j), ("ZZ", [1, 2], -1+1j)]`。

### data_3tuple_list_float_coeff

```python
PauliOperator.data_3tuple_list_float_coeff() -> list[tuple[str, list[int], float]]
```

以 `(泡利字符串, 量子比特索引, 浮点系数)` 元组列表的形式返回内部数据。如果任何系数有非零虚部则抛出错误。

<strong>返回：</strong> 例如 `[("XXZ", [0, 1, 4], 1.0), ("ZZ", [1, 2], -1.0)]`。

### data_dict_float_coeff

```python
PauliOperator.data_dict_float_coeff() -> dict[str, float]
```

以将泡利字符串映射到浮点系数的字典形式返回算符数据。

<strong>返回：</strong> 例如 `{"Z0": 0.395, "Z1": -0.395}`。

### data_dict_complex_coeff

```python
PauliOperator.data_dict_complex_coeff() -> dict[str, complex]
```

以将泡利字符串映射到复系数的字典形式返回算符数据。

<strong>返回：</strong> 例如 `{"Z0": 0.395+0j, "Z1": -0.395+0j}`。

### data_dict_str

```python
PauliOperator.data_dict_str(is_coeff_complex: bool = True, double_quote: bool = True) -> str
```

将算符序列化为适合后续反序列化的字符串格式。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `is_coeff_complex` | `bool` | 是否将系数序列化为复数。默认 `True`。 |
| `double_quote` | `bool` | 是否对键使用双引号。默认 `True`。 |

<strong>返回：</strong> 类似 `'"Z0": 0.395, "Z1": -0.395'` 的序列化字符串。

### from_dict_str（静态）

```python
PauliOperator.from_dict_str(dict_str: str) -> PauliOperator
```

将 `data_dict_str()` 生成的字符串反序列化为 `PauliOperator`。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `dict_str` | `str` | 类似 `'"Z0": 0.395, "Z1": -0.395'` 的序列化字符串。 |

<strong>返回：</strong> 一个新的 `PauliOperator`。

## 示例

### 从字典构造

定义哈密顿量的常用模式是传递泡利字符串和系数的字典。

```python
from pyqpanda3.hamiltonian import PauliOperator

# 定义 2 量子比特哈密顿量：
# H = 0.5 * Z0 Z1 + 0.3 * X0 + 0.1 * X1
h = PauliOperator({"Z0 Z1": 0.5, "X0": 0.3, "X1": 0.1})
print(h)
```

运行结果：

```
{ qubit_total = 2, pauli_with_coef_s = { 'Z0 Z1 ':0.5 + 0j, 'X0 ':0.3 + 0j, 'X1 ':0.1 + 0j, } }
```


### 使用标志从紧凑表示法构造

```python
from pyqpanda3.hamiltonian import PauliOperator

# 紧凑字符串：字符位置映射到量子比特索引
# "XZ" 对应量子比特索引 [0, 1] 表示量子比特 0 上的 X，量子比特 1 上的 Z
h = PauliOperator(["XZ", "ZX"], [1.0+0j, -1.0+0j], True)
print(h)
```

运行结果：

```
{ qubit_total = 2, pauli_with_coef_s = { 'Z0 X1 ':1 + 0j, 'X0 Z1 ':-1 + 0j, } }
```


### 算术运算

```python
from pyqpanda3.hamiltonian import PauliOperator

a = PauliOperator({"X0": 1.0})
b = PauliOperator({"Z0": 1.0})

# 加法
s = a + b
print("a + b =", s)

# 乘法（泡利代数：X * Z = -iY）
p = a * b
print("a * b =", p)

# 标量乘法
scaled = 2.0 * a
print("2 * a =", scaled)

# 取负
neg = -a
print("-a =", neg)
```

运行结果：

```
a + b = { qubit_total = 1, pauli_with_coef_s = { 'X0 ':1 + 0j, 'Z0 ':1 + 0j, } }
a * b = { qubit_total = 1, pauli_with_coef_s = { 'Y0 ':0 -1j, } }
2 * a = { qubit_total = 1, pauli_with_coef_s = { 'X0 ':2 + 0j, } }
-a = { qubit_total = 1, pauli_with_coef_s = { 'X0 ':-1 + 0j, } }
```


### 张量积

```python
from pyqpanda3.hamiltonian import PauliOperator

a = PauliOperator({"X0": 1.0})
b = PauliOperator({"Z0": 1.0})

# 张量积：b 的量子比特被偏移
t = a.tensor(b)
print("a tensor b =", t)
# 结果：X0 Z1 系数为 1.0
```

运行结果：

```
a tensor b = { qubit_total = 2, pauli_with_coef_s = { 'X0 Z1 ':1 + 0j, } }
```


### 矩阵表示

```python
from pyqpanda3.hamiltonian import PauliOperator

h = PauliOperator({"Z0": 1.0, "X0": 0.5})
mat = h.matrix()
print(mat)
```

运行结果：

```
[[ 1. +0.j  0.5+0.j]
 [ 0.5+0.j -1. +0.j]]
```


### 分组可交换项

```python
from pyqpanda3.hamiltonian import PauliOperator

h = PauliOperator({"X0": 1.0, "Z0": 1.0, "X1": 0.5})
groups = h.group_commuting(qubit_wise=True)
for i, group in enumerate(groups):
    print(f"Group {i}: {group}")
```

运行结果：

```
Group 0: { qubit_total = 2, pauli_with_coef_s = { 'X0 ':1 + 0j, 'X1 ':0.5 + 0j, } }
Group 1: { qubit_total = 2, pauli_with_coef_s = { 'Z0 ':1 + 0j, } }
```

### 序列化与反序列化

```python
from pyqpanda3.hamiltonian import PauliOperator

h = PauliOperator({"Z0": 0.5, "X1": -0.3})
s = h.data_dict_str()
print("Serialized:", s)

h2 = PauliOperator.from_dict_str(s)
print("Deserialized:", h2)
print("Equal:", h == h2)
```

运行结果：

```
Serialized: "Z0":0.500000000000000000+0.000000000000000000j,"X1":-0.299999999999999989+0.000000000000000000j
Deserialized: { qubit_total = 2, pauli_with_coef_s = { 'Z0 ':0.5 + 0j, 'X1 ':-0.3 + 0j, } }
Equal: True
```


## 另见

- [PauliTerm](pauli-term.md) -- PauliOperator 中的单个项
- [PauliWithQbit](pauli-with-qbit.md) -- 单个量子比特上的泡利矩阵
- [Hamiltonian](hamiltonian.md) -- 高级哈密顿量封装
