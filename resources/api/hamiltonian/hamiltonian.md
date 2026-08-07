# Hamiltonian

`Hamiltonian` 是围绕 `PauliOperator` 的高级封装，提供相同的代数接口以及额外的便捷方法。在内部，每个 `Hamiltonian` 存储一个 `PauliOperator`，大多数操作委托给它。

当您需要专用类型来表示量子哈密顿量，或与其他期望 `Hamiltonian` 而非原始 `PauliOperator` 的 pyqpanda3 组件互操作时，请使用 `Hamiltonian`。

## 构造

### 默认构造函数

```python
Hamiltonian() -> Hamiltonian
```

构造一个空的（零）哈密顿量。

### 拷贝构造函数

```python
Hamiltonian(other: Hamiltonian) -> Hamiltonian
```

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `other` | `Hamiltonian` | 要深拷贝的现有哈密顿量。 |

### 从 PauliOperator 构造

```python
Hamiltonian(pauli_operator: PauliOperator) -> Hamiltonian
```

从现有 `PauliOperator` 构造哈密顿量。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `pauli_operator` | `PauliOperator` | 要封装的 PauliOperator。 |

### 从字符串构造

```python
Hamiltonian(pauli: str) -> Hamiltonian
```

从表示量子比特 0 上单个泡利的字符串构造哈密顿量。字符串必须是 `"X"`、`"Y"`、`"Z"` 或 `"I"` 之一。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `pauli` | `str` | 单个泡利字符：`"X"`、`"Y"`、`"Z"` 或 `"I"`。应用于量子比特 0。 |

### 从字典构造

```python
Hamiltonian(pauli_with_coef_s: dict[str, complex]) -> Hamiltonian
```

从将泡利字符串映射到复系数的字典构造。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `pauli_with_coef_s` | `dict[str, complex]` | 例如 `{"X0 Z1": 1.1, "Y2 I1": 2.1+0j}`。 |

### 从并行列表构造（稀疏表示法）

```python
Hamiltonian(paulis: list[str], coefs: list[complex]) -> Hamiltonian
```

从两个并行列表的泡利字符串和系数构造。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `paulis` | `list[str]` | 泡利字符串，例如 `["X0 Z1", "Y2 I1"]`。 |
| `coefs` | `list[complex]` | 系数，例如 `[1.1+0j, 2.1+0j]`。必须与 `paulis` 长度相同。 |

### 从并行列表构造（紧凑表示法）

```python
Hamiltonian(paulis: list[str], coefs: list[complex], AB_is_A1_B0: bool = True) -> Hamiltonian
```

使用紧凑泡利表示法从并行列表构造，带控制索引顺序的标志。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `paulis` | `list[str]` | 紧凑泡利字符串，例如 `["XZI", "IZX"]`。 |
| `coefs` | `list[complex]` | 系数，例如 `[1.1+0j, 2.1+0j]`。 |
| `AB_is_A1_B0` | `bool` | 如果为 `True`，使用大端序（big-endian），第一个字符映射到最高索引的量子比特（即 A1 B0 约定）。如果为 `False`，字符索引 0 映射到量子比特 0（小端序）。默认 `True`。 |

### 从元组列表构造

```python
Hamiltonian(paulis_qbits_coef__s: list[tuple[str, list[int], complex]]) -> Hamiltonian
```

从 `(泡利字符串, 量子比特索引, 系数)` 元组列表构造。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `paulis_qbits_coef__s` | `list[tuple[str, list[int], complex]]` | 例如 `[("XZ", [0, 4], 1.1+0j), ("YX", [1, 2], 2.1+0j)]`。 |

### 从矩阵构造

```python
Hamiltonian(mat: numpy.ndarray) -> Hamiltonian
```

通过将实值矩阵分解为泡利字符串之和来构造哈密顿量。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `mat` | `numpy.ndarray` | 实值方阵。维度必须是 2 的幂。 |

## 运算符

### 加法

```python
Hamiltonian.__add__(other: Hamiltonian) -> Hamiltonian
Hamiltonian.__add__(num: complex) -> Hamiltonian
Hamiltonian.__radd__(num: complex) -> Hamiltonian
Hamiltonian.__iadd__(other: Hamiltonian) -> Hamiltonian
Hamiltonian.__iadd__(num: complex) -> Hamiltonian
```

将两个哈密顿量相加或加上标量（视为恒等算子上的系数）。

### 减法

```python
Hamiltonian.__sub__(other: Hamiltonian) -> Hamiltonian
Hamiltonian.__sub__(num: complex) -> Hamiltonian
Hamiltonian.__rsub__(num: complex) -> Hamiltonian
Hamiltonian.__isub__(other: Hamiltonian) -> Hamiltonian
Hamiltonian.__isub__(num: complex) -> Hamiltonian
```

从一个哈密顿量减去另一个，或减去标量。

### 一元取负

```python
Hamiltonian.__neg__() -> Hamiltonian
```

返回取负，等价于 `self * (-1)`。

### 乘法

```python
Hamiltonian.__mul__(other: Hamiltonian) -> Hamiltonian
Hamiltonian.__mul__(scalar: complex) -> Hamiltonian
Hamiltonian.__rmul__(scalar: complex) -> Hamiltonian
```

将两个哈密顿量相乘（遵循泡利代数）或乘以标量。

### 原地乘法

```python
Hamiltonian.__imul__(other: Hamiltonian) -> Hamiltonian
```

将当前哈密顿量与另一个哈密顿量原地相乘，遵循泡利代数。当前对象被更新为乘积。

### 矩阵乘法（@）

```python
Hamiltonian.__matmul__(other: Hamiltonian) -> Hamiltonian
```

等价于 `__mul__`。

### 张量积

```python
Hamiltonian.tensor(other: Hamiltonian) -> Hamiltonian
Hamiltonian.tensor(n: int) -> Hamiltonian
```

计算与另一个哈密顿量的张量积，或与其自身 `n-1` 次的张量积。右操作数的量子比特索引偏移左操作数的量子比特数。

### 原地张量积

```python
Hamiltonian.update_by_tensor(other: Hamiltonian) -> Hamiltonian
Hamiltonian.update_by_tensor(n: int) -> Hamiltonian
```

原地张量积。将 `self` 修改为 `self` 与 `other`（或与其自身 `n-1` 次）的张量积。

### 拷贝

```python
Hamiltonian.__copy__() -> Hamiltonian
```

返回此哈密顿量的副本。

### 相等

```python
Hamiltonian.__eq__(other: Hamiltonian) -> bool
```

如果两个哈密顿量的内部 PauliOperator 相等，则它们相等。

## 方法

### pauli_operator

```python
Hamiltonian.pauli_operator() -> PauliOperator
```

返回此哈密顿量内部存储的 `PauliOperator`。

<strong>返回：</strong> 一个 `PauliOperator` 对象。

### matrix

```python
Hamiltonian.matrix() -> numpy.ndarray
```

将哈密顿量转换为其稠密矩阵表示。

<strong>返回：</strong> 形状为 `(2^n, 2^n)` 的复值 NumPy 数组，其中 `n` 是量子比特数。

### str_with_I

```python
Hamiltonian.str_with_I(AB_is_A1_B0: bool = True) -> str
```

返回包含恒等字符的字符串表示。

| 参数 | 类型 | 说明 |
|-----------|------|-------------|
| `AB_is_A1_B0` | `bool` | 控制量子比特到字符的顺序。默认 `True`。 |

<strong>返回：</strong> 一个格式化的表示，显示紧凑泡利字符串，包括恒等操作符。例如：`{ qubit_total = 2, paulis = [ 'ZX', ], coefs = [ 1 + 0j, ] }`。

### to_hamiltonian_pq2

```python
Hamiltonian.to_hamiltonian_pq2() -> list[tuple[dict[int, str], complex]]
```

将哈密顿量转换为 QPanda2 兼容的表示形式。每个元素是一个元组，包含一个将量子比特索引映射到泡利字符（`'X'`、`'Y'`、`'Z'`、`'I'`）的字典和一个复系数。

<strong>返回：</strong> `(项字典, 系数)` 元组的列表。

### str_no_I / str_without_I

```python
Hamiltonian.str_no_I() -> str
Hamiltonian.str_without_I() -> str
```

返回不包含恒等项的字符串表示。

<strong>返回：</strong> 类似 `"X0 Z1"` 的字符串。

## 示例

### 从不同输入格式构造

```python
from pyqpanda3.hamiltonian import Hamiltonian

# 从字典
h1 = Hamiltonian({"Z0 Z1": 0.5, "X0 X1": 0.25})
print("From dict:", h1)

# 从并行列表
h2 = Hamiltonian(["Z0 Z1", "X0 X1"], [0.5+0j, 0.25+0j])
print("From lists:", h2)

# 从 PauliOperator
from pyqpanda3.hamiltonian import PauliOperator
op = PauliOperator({"Y0": 1.0})
h3 = Hamiltonian(op)
print("From PauliOperator:", h3)
```

运行结果：

```
From dict: { qubit_total = 2, pauli_with_coef_s = { 'X0 X1 ':0.25 + 0j, 'Z0 Z1 ':0.5 + 0j, } }
From lists: { qubit_total = 2, pauli_with_coef_s = { 'Z0 Z1 ':0.5 + 0j, 'X0 X1 ':0.25 + 0j, } }
From PauliOperator: { qubit_total = 1, pauli_with_coef_s = { 'Y0 ':1 + 0j, } }
```


### 算术运算

```python
from pyqpanda3.hamiltonian import Hamiltonian

a = Hamiltonian({"X0": 1.0})
b = Hamiltonian({"Z0": 1.0})

print("a + b:", a + b)
print("a * b:", a * b)
print("2.0 * a:", 2.0 * a)
print("-a:", -a)
```

运行结果：

```
a + b: { qubit_total = 1, pauli_with_coef_s = { 'X0 ':1 + 0j, 'Z0 ':1 + 0j, } }
a * b: { qubit_total = 1, pauli_with_coef_s = { 'Y0 ':0 -1j, } }
2.0 * a: { qubit_total = 1, pauli_with_coef_s = { 'X0 ':2 + 0j, } }
-a: { qubit_total = 1, pauli_with_coef_s = { 'X0 ':-1 + 0j, } }
```


### 张量积

```python
from pyqpanda3.hamiltonian import Hamiltonian

a = Hamiltonian({"X0": 1.0})
b = Hamiltonian({"Z0": 1.0})

# 张量积：b 的量子比特被偏移
t = a.tensor(b)
print("a tensor b:", t)
# 结果：X0 Z1 系数为 1.0

# 重复张量积
t2 = a.tensor(3)
print("a tensor 3:", t2)
```

运行结果：

```
a tensor b: { qubit_total = 2, pauli_with_coef_s = { 'X0 Z1 ':1 + 0j, } }
a tensor 3: { qubit_total = 3, pauli_with_coef_s = { 'X0 X1 X2 ':1 + 0j, } }
```


### 访问底层 PauliOperator

```python
from pyqpanda3.hamiltonian import Hamiltonian

h = Hamiltonian({"Z0": 1.0, "X1": 0.5})
op = h.pauli_operator()
print("Terms:", len(op.terms()))
for term in op.terms():
    print(f"  {term.coef()}: {term.data_2tuple_complex_coeff()}")
```

运行结果：

```
Terms: 2
  (1+0j): ('Z0', (1+0j))
  (0.5+0j): ('X1', (0.5+0j))
```


### 转换为矩阵

```python
from pyqpanda3.hamiltonian import Hamiltonian

h = Hamiltonian({"Z0": 1.0, "X0": 0.5})
mat = h.matrix()
print(mat)
```

运行结果：

```
[[ 1. +0.j  0.5+0.j]
 [ 0.5+0.j -1. +0.j]]
```


## 另见

- [PauliOperator](pauli-operator.md) -- 底层泡利算符表示
- [PauliTerm](pauli-term.md) -- 单个泡利项
- [PauliWithQbit](pauli-with-qbit.md) -- 单个量子比特上的泡利矩阵
