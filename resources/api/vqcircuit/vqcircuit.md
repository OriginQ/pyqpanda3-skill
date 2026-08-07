# VQCircuit

`VQCircuit` 是一个变分量子线路，持有参数化门并从参数值生成具体的量子线路。它是 pyqpanda3 中变分量子算法的核心构建模块。

`VQCircuit` 管理一个内部的多维 `Parameter` 数组。变分量子门引用此数组中的各个参数槽（占位符）。当通过 `__call__` 绑定参数值时，占位符会被解析为具体的数值，从而生成标准的 `QCircuit` 对象。

## 签名

```python
VQCircuit(pre_split: bool = True)
```

## 参数

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| pre_split | bool | 是否在线路生成过程中启用预分割优化。默认为 `True`。 |

## 方法

### `<<`（插入门 / 线路 / 变分门）

向变分线路中插入量子门、量子线路或变分量子门。返回 `self` 以支持链式调用。

```python
vqc << qgate       # Insert a fixed QGate
vqc << qcircuit    # Insert a fixed QCircuit
vqc << vqgate      # Insert a VariationalQuantumGate
```


| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| qgate | QGate | 具有固定参数或无参数的量子门。 |
| qcircuit | QCircuit | 其门具有固定参数或无参数的量子线路。 |
| vqgate | VariationalQuantumGate | 参数为占位符的变分量子门。 |

<strong>返回值：</strong> `VQCircuit` -- 线路本身，支持链式 `<<` 操作。

<strong>示例：</strong>

```python
from pyqpanda3.vqcircuit import VQCircuit
from pyqpanda3.core import H, CNOT, RX

vqc = VQCircuit()
vqc << H(0)            # fixed gate
vqc << CNOT(0, 1)        # fixed gate
vqc.set_Param([2])     # 2 variational parameters
vqc << RX(0, vqc.Param([0]))  # variational gate
```


---

### `__call__`

将参数值应用到变分线路，并以 `VQCResult` 对象的形式返回求值结果。

```python
result = vqc(params: numpy.ndarray) -> VQCResult
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| params | numpy.ndarray | NumPy 数组形式的参数值。元素总数必须等于 `mutable_parameter_total()`。多维数组按行主序展平。 |

<strong>返回值：</strong> `VQCResult` -- 包含生成的具体线路的对象。

<strong>示例：</strong>

```python
import numpy as np

vqc.set_Param([4])
result = vqc(np.array([0.1, 0.2, 0.3, 0.4]))
```


---

### `append`

通过占位符重映射将一个子 `VQCircuit` 追加到当前线路。来自 `sub_vqc` 的门被添加到当前线路中，但其参数占位符从子线路的参数空间重新映射到当前线路的参数空间。当当前线路的参数更新时，子线路不受影响。

```python
vqc.append(sub_vqc, placeholder_map) -> VQCircuit
```


| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| sub_vqc | VQCircuit | 要追加的子线路。 |
| placeholder_map | list[tuple[ParamExpression, ParamExpression]] | 将旧占位符映射到新占位符的元组列表。每个元组包含两个 `ParamExpression` 对象：第一个是来自 `sub_vqc` 的占位符，第二个是当前线路中对应的占位符。 |

<strong>返回值：</strong> `VQCircuit` -- 追加了子线路的当前线路实例。

---

### `get_gradients`

计算哈密顿量期望值对变分参数的梯度。

<strong>单组参数：</strong>

```python
vqc.get_gradients(params, observable, diff_method) -> ResGradients
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| params | numpy.ndarray | 参数值。元素总数必须等于 `mutable_parameter_total()`。 |
| observable | Hamiltonian | 哈密顿量可观测量。 |
| diff_method | DiffMethod | 要使用的微分方法。 |

<strong>返回值：</strong> `ResGradients` -- 计算得到的梯度值。

<strong>多组参数：</strong>

```python
vqc.get_gradients(params, observable, param_group_total, diff_method) -> ResNGradients
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| params | numpy.ndarray | 参数值。元素总数必须等于 `mutable_parameter_total() * param_group_total`。 |
| observable | Hamiltonian | 哈密顿量可观测量。 |
| param_group_total | int | 参数组的数量（N）。 |
| diff_method | DiffMethod | 要使用的微分方法。 |

<strong>返回值：</strong> `ResNGradients` -- 所有 N 组的计算梯度值。

<strong>示例：</strong>

```python
import numpy as np
from pyqpanda3.vqcircuit import VQCircuit, DiffMethod
from pyqpanda3.core import RX
from pyqpanda3.hamiltonian import Hamiltonian

vqc = VQCircuit()
vqc.set_Param([2])
vqc << RX(0, vqc.Param([0]))
vqc << RX(1, vqc.Param([1]))

hamiltonian = Hamiltonian({"Z0": 1.0+0j, "Z1": 1.0+0j})
params = np.array([0.1, 0.2])

# Single group of gradients
grads = vqc.get_gradients(params, hamiltonian, DiffMethod.ADJOINT_DIFF)
print(grads.gradients())
```

运行结果：

```
[-0.09983341664682818, -0.19866933079506127]
```


---

### `get_gradients_and_expectation`

同时计算哈密顿量的梯度和期望值。

<strong>单组参数：</strong>

```python
vqc.get_gradients_and_expectation(params, observable, diff_method) -> ResGradientsAndExpectation
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| params | numpy.ndarray | 参数值。元素总数必须等于 `mutable_parameter_total()`。 |
| observable | Hamiltonian | 哈密顿量可观测量。 |
| diff_method | DiffMethod | 要使用的微分方法。 |

<strong>返回值：</strong> `ResGradientsAndExpectation` -- 包含期望值和梯度值的结果。

<strong>多组参数：</strong>

```python
vqc.get_gradients_and_expectation(params, observable, param_group_total, diff_method) -> ResNResGradientsAndExpectation
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| params | numpy.ndarray | 参数值。元素总数必须等于 `mutable_parameter_total() * param_group_total`。 |
| observable | Hamiltonian | 哈密顿量可观测量。 |
| param_group_total | int | 参数组的数量（N）。 |
| diff_method | DiffMethod | 要使用的微分方法。 |

<strong>返回值：</strong> `ResNResGradientsAndExpectation` -- 包含所有 N 组的期望值和梯度的结果。

<strong>示例：</strong>

```python
import numpy as np
from pyqpanda3.vqcircuit import VQCircuit, DiffMethod
from pyqpanda3.core import RX
from pyqpanda3.hamiltonian import Hamiltonian

vqc = VQCircuit()
vqc.set_Param([2])
vqc << RX(0, vqc.Param([0]))
vqc << RX(1, vqc.Param([1]))

hamiltonian = Hamiltonian({"Z0": 1.0+0j, "Z1": 1.0+0j})
params = np.array([0.1, 0.2])

result = vqc.get_gradients_and_expectation(params, hamiltonian, DiffMethod.ADJOINT_DIFF)
print("Expectation:", result.expectation_val())
print("Gradients:", result.gradients())
```

运行结果：

```
Expectation: 1.9750707431192676
Gradients: [-0.09983341664682818, -0.19866933079506127]
```


---

### `display_ansatz`

显示变分量子线路（ansatz）的结构。

```python
vqc.display_ansatz() -> str
```

<strong>返回值：</strong> `str` -- 线路结构的字符串表示。

---

### `get_Param_dims`

返回内部 `Parameter` 对象的维度大小。

```python
vqc.get_Param_dims() -> list[int]
```

<strong>返回值：</strong> `list[int]` -- 维度大小。例如，`[4]` 表示大小为 4 的一维参数数组；`[2, 3]` 表示形状为 (2, 3) 的二维参数数组。

---

### `set_Param`

设置参数数组的维度大小（以及可选的标签）。

<strong>仅设置大小：</strong>

```python
vqc.set_Param(dim_size_s)
```


| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| dim_size_s | list[int] | 参数数组的维度大小。 |

<strong>设置大小和标签：</strong>

```python
vqc.set_Param(dim_size_s, dim_label_s)
```


| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| dim_size_s | list[int] | 参数数组的维度大小。 |
| dim_label_s | list[str] | 每个维度的标签。 |

<strong>示例：</strong>

```python
vqc.set_Param([4])                   # 4 parameters, 1-D
vqc.set_Param([2, 3], ["layer", "gate"])  # 6 parameters, 2-D with labels
```


---

### `Param`

获取给定多维索引处的参数占位符。返回的对象（`ParamExpression`）用于将特定参数槽连接到变分量子门。

<strong>按索引：</strong>

```python
vqc.Param(idxs: list[int]) -> ParamExpression
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idxs | list[int] | 指定多维参数数组中位置的索引。长度必须与 `set_Param` 设置的维度数匹配。 |

<strong>按索引带标签：</strong>

```python
vqc.Param(idxs: list[int], emement_label: str) -> ParamExpression
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idxs | list[int] | 指定参数数组中位置的索引。 |
| emement_label | str | 要关联到此参数元素的标签。不能为空字符串。 |

<strong>按标签：</strong>

```python
vqc.Param(emement_label: str) -> ParamExpression
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| emement_label | str | 之前已标记的参数元素的标签。 |

<strong>返回值：</strong> `ParamExpression` -- 表示参数位置句柄的对象，可传递给变分门或用于构建 `ParamExpression` 对象。

<strong>示例：</strong>

```python
vqc.set_Param([4])
placeholder_0 = vqc.Param([0])             # by index
placeholder_1 = vqc.Param([1], "theta_1")   # by index with label
placeholder_2 = vqc.Param("theta_1")        # retrieve by label
```


---

### `mutable_parameter_total`

返回线路中变分参数的总数。

```python
vqc.mutable_parameter_total() -> int
```

<strong>返回值：</strong> `int` -- 可变参数的总数。

---

### `qubits`

返回线路中涉及的量子比特索引集合。

```python
vqc.qubits() -> list[int]
```

<strong>返回值：</strong> `list[int]` -- 线路中所有门使用的量子比特索引。

---

# VQCResult

`VQCResult` 存储并管理通过将参数绑定到 `VQCircuit` 而生成的 `QCircuit` 对象集合。它还提供了在生成的线路上计算可观测量期望值的方法。

## 签名

```python
VQCResult()
```


## 方法

### `circuits`

返回所有生成的 `QCircuit` 对象列表。

```python
result.circuits() -> list[QCircuit]
```

<strong>返回值：</strong> `list[QCircuit]` -- 所有生成的线路。

---

### `at`

通过指定的多维索引访问 `QCircuit`。

```python
result.at(idxs: list[int]) -> QCircuit
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idxs | list[int] | 指定要检索的线路的多维索引。 |

<strong>返回值：</strong> `QCircuit` -- 给定索引处的线路。

---

### `qcircuit_at`

`at` 的别名。通过指定的多维索引访问 `QCircuit`。

```python
result.qcircuit_at(idxs: list[int]) -> QCircuit
```

---

### `qprog_at`

访问包装了指定索引处线路的 `QProg`（量子程序）。

```python
result.qprog_at(idxs: list[int]) -> QProg
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idxs | list[int] | 多维索引。 |

<strong>返回值：</strong> `QProg` -- 包含给定索引处线路的量子程序。

---

### `expval_at`

使用态矢量模拟计算指定索引处线路的期望值。

```python
result.expval_at(idxs: list[int]) -> float
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idxs | list[int] | 多维索引。 |

<strong>返回值：</strong> `float` -- 期望值。

---

### `expval_hamiltonian`

计算哈密顿量在生成线路上的期望值。

<strong>所有线路：</strong>

```python
result.expval_hamiltonian(hamiltonian, used_threads=4, backend="CPU") -> list[float]
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| hamiltonian | Hamiltonian | 要计算的哈密顿量。 |
| used_threads | int | 线程数。默认 `4`。 |
| backend | str | 计算后端：`"CPU"` 或 `"GPU"`。默认 `"CPU"`。 |

<strong>返回值：</strong> `list[float]` -- 所有线路的期望值。

<strong>带采样次数和噪声：</strong>

```python
result.expval_hamiltonian(hamiltonian, shots, model, used_threads=4, backend="CPU") -> list[float]
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| hamiltonian | Hamiltonian | 要计算的哈密顿量。 |
| shots | int | 测量采样次数。 |
| model | NoiseModel | 模拟用的噪声模型。 |
| used_threads | int | 线程数。默认 `4`。 |
| backend | str | 计算后端。默认 `"CPU"`。 |

<strong>返回值：</strong> `list[float]` -- 所有线路的期望值。

<strong>按索引指定项：</strong>

```python
result.expval_hamiltonian(hamiltonian, idx_s, used_threads=4, backend="CPU") -> float
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| hamiltonian | Hamiltonian | 哈密顿量。 |
| idx_s | list[int] | 要计算的哈密顿量项的索引。 |
| used_threads | int | 线程数。默认 `4`。 |
| backend | str | 计算后端。默认 `"CPU"`。 |

<strong>返回值：</strong> `float` -- 指定项的组合期望值。

<strong>指定项带采样次数和噪声：</strong>

```python
result.expval_hamiltonian(hamiltonian, idx_s, shots, model, used_threads=4, backend="CPU") -> float
```

---

### `expval_pauli_operator`

计算 Pauli 算子在生成线路上的期望值。

<strong>所有线路：</strong>

```python
result.expval_pauli_operator(pauli_operator, used_threads=4, backend="CPU") -> list[float]
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| pauli_operator | PauliOperator | 要计算的 Pauli 算子。 |
| used_threads | int | 线程数。默认 `4`。 |
| backend | str | 计算后端。默认 `"CPU"`。 |

<strong>返回值：</strong> `list[float]` -- 期望值。

<strong>带采样次数和噪声：</strong>

```python
result.expval_pauli_operator(pauli_operator, shots, model, used_threads=4, backend="CPU") -> list[float]
```

<strong>按索引指定项：</strong>

```python
result.expval_pauli_operator(pauli_operator, idx_s, used_threads=4, backend="CPU") -> float
```

<strong>指定项带采样次数和噪声：</strong>

```python
result.expval_pauli_operator(pauli_operator, idx_s, shots, model, used_threads=4, backend="CPU") -> float
```

## 另见

- [梯度结果](gradient.md) -- `get_gradients` 和 `get_gradients_and_expectation` 返回的梯度和期望结果类
- [参数](parameter.md) -- 参数和表达式类
- [微分方法](diff-method.md) -- 可用的微分方法
