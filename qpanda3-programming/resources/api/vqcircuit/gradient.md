# 梯度结果类

这些类保存由 `VQCircuit.get_gradients` 和 `VQCircuit.get_gradients_and_expectation` 执行的梯度和期望值计算结果。它们提供对梯度值的索引访问和批量访问，以及在适用情况下对期望值的访问。

---

# ResGradients

`ResGradients` 存储为单组参数计算的梯度值。当变分量子线路使用一组参数值 `[val_0, val_1, ..., val_n]` 时，此对象保存对应的梯度值 `[gradient_0, gradient_1, ..., gradient_n]`，其中 `gradient_i` 是期望值对 `val_i` 的导数。

## 方法

### `at`（按扁平索引）

返回与给定扁平索引处参数对应的梯度值。

```python
res.at(idx: int) -> float
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idx | int | 参数数组的扁平索引 `i`。返回的梯度对应于 `val_i`。 |

<strong>返回值：</strong> `float` -- 梯度值。

---

### `at`（按多维索引）

返回参数数组中特定多维位置的梯度值。

```python
res.at(idx_s: list[int]) -> float
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idx_s | list[int] | 多维索引 `[idx_dim0, idx_dim1, ..., idx_dimN]`，与 `VQCircuit.set_Param` 设置的形状匹配。 |

<strong>返回值：</strong> `float` -- 指定位置的梯度值。

> **注意（0.4.1 实测）**：多维 list 索引（如 `at([0, 0])`、`at([0, 1])`）当前版本会抛 `IndexError: invalid vector subscript`——库侧构造结果时把形状硬编码为 1 维（`set_data(..., {1})`，真实 `set_Param` 形状被丢弃），多维索引无法解析。请使用扁平索引 `at(i)` 或 `at([i])`（按行主序展开后的位置取值），或用 `gradients()` 一次取全部。

---

### `gradients`

以扁平列表形式返回所有梯度值。

```python
res.gradients() -> list[float]
```

<strong>返回值：</strong> `list[float]` -- 所有梯度值，形式为 `[gradient_0, gradient_1, ..., gradient_n]`。

---

### `__len__`

返回梯度值的数量，等于参数的数量。

```python
len(res) -> int
```

<strong>返回值：</strong> `int` -- 梯度值的总数。

---

### `__str__`

返回所有梯度值及其多维索引的可读字符串表示。

---

# ResNGradients

`ResNGradients` 存储 N 组参数的梯度值。当向 `VQCircuit.get_gradients` 提供 N 组参数值时，此对象保存 N 组梯度值。

> **注意（实测，重要；0.3.2/0.4.0/0.4.1 三版本一致存在）**：多组梯度当前**只有 N=2 完全正确**。N≥3 时：第 1、2 组结果正确；**从第 3 组（索引 2）起梯度整体串组**——每组取到的是后一组的计算结果（实测 N=4 时第 3 组的值恰为第 4 组的参考值），**末组读到未初始化内存**（跨进程表现为全 0、~1e-305 量级非正规数或残留堆值）；`get_gradients_and_expectation` 的 N 组重载同样受影响（末组期望值亦错误）。需要多组梯度时，**请循环逐组调用单组接口** `get_gradients(params_i, ham, DiffMethod.ADJOINT_DIFF)`，不要一次传 N 组。

### 临时规避：批量梯度辅助函数（推荐替代 N 组批量接口）

在用户代码中加入以下辅助函数，即可安全获得与"批量梯度"等价的结果（内部逐组调用单组接口，规避上述串组问题）：

```python
import numpy as np
from pyqpanda3.vqcircuit import DiffMethod


def get_gradients_batch(vqc, params_batch, hamiltonian,
                        diff_method=DiffMethod.ADJOINT_DIFF):
    """计算 N 组参数的梯度（安全实现：逐组调用单组接口）。

    Args:
        vqc: 已构建好的 VQCircuit。
        params_batch: shape 为 (N, n) 的二维数组（N 组 × 每组 n 个参数），
                      或可被 reshape 成该形状的扁平数组。
        hamiltonian: Hamiltonian 可观测量。
        diff_method: 微分方法，当前仅 ADJOINT_DIFF。

    Returns:
        np.ndarray: shape 为 (N, n) 的梯度数组。
    """
    params_batch = np.atleast_2d(np.asarray(params_batch, dtype=float))
    out = np.zeros_like(params_batch, dtype=float)
    for i in range(params_batch.shape[0]):
        r = vqc.get_gradients(params_batch[i], hamiltonian, diff_method)
        out[i, :] = np.array(r.gradients())
    return out
```

用法示例：

```python
params_batch = np.array([[0.1, 0.2], [0.3, 0.4], [0.5, 0.6], [0.7, 0.8]])
grads = get_gradients_batch(vqc, params_batch, ham)
# 结果与逐组调用一致；不要改用 vqc.get_gradients(flat, ham, N, ...) 的批量重载
```

> 库侧修复该问题后，可切回原生批量接口；届时以版本说明为准。

## 方法

### `at`

以 `ResGradients` 对象的形式返回给定索引处组的梯度值。

```python
res.at(idx: int) -> ResGradients
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idx | int | 参数组的索引（从 0 开始）。 |

<strong>返回值：</strong> `ResGradients` -- 指定组的梯度值。

---

### `data`

以嵌套列表形式返回所有梯度数据。

```python
res.data() -> list[list[float]]
```

<strong>返回值：</strong> `list[list[float]]` -- 一个列表，其中每个元素是对应一个参数组的梯度值列表。

---

### `__len__`

返回参数组的总数（N）。

```python
len(res) -> int
```

<strong>返回值：</strong> `int` -- 梯度组的数量。

---

### `__str__`

返回所有梯度组的可读字符串表示。

---

# ResGradientsAndExpectation

`ResGradientsAndExpectation` 存储为单组参数计算的梯度值和期望值。它对应于使用单个参数组调用 `VQCircuit.get_gradients_and_expectation` 的结果。

## 方法

### `expectation_val`

返回期望值。

```python
res.expectation_val() -> float
```

<strong>返回值：</strong> `float` -- 给定参数下哈密顿量的期望值。

---

### `gradients`

以扁平列表形式返回所有梯度值。

```python
res.gradients() -> list[float]
```

<strong>返回值：</strong> `list[float]` -- 所有梯度值 `[gradient_0, gradient_1, ..., gradient_n]`。

---

### `at`（按扁平索引）

返回给定扁平索引处的梯度值。

```python
res.at(idx: int) -> float
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idx | int | 参数数组的扁平索引。 |

<strong>返回值：</strong> `float` -- 梯度值。

---

### `at`（按多维索引）

返回给定多维位置处的梯度值。

```python
res.at(idx_s: list[int]) -> float
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idx_s | list[int] | 多维索引。 |

<strong>返回值：</strong> `float` -- 梯度值。

---

### `data`

以元组形式返回期望值和梯度值。

```python
res.data() -> tuple[float, list[float]]
```

<strong>返回值：</strong> `tuple[float, list[float]]` -- 第一个元素是期望值，第二个是梯度值列表。

---

### `__str__`

返回期望值和所有梯度的可读字符串表示。

---

# ResNResGradientsAndExpectation

`ResNResGradientsAndExpectation` 存储 N 组参数的梯度值和期望值。当指定 `param_group_total` 时，由 `VQCircuit.get_gradients_and_expectation` 返回。

## 方法

### `at`

以 `ResGradientsAndExpectation` 对象的形式返回给定索引处组的梯度和期望数据。

```python
res.at(idx: int) -> ResGradientsAndExpectation
```

| 参数 | 类型 | 描述 |
|-----------|------|-------------|
| idx | int | 参数组的索引（从 0 开始）。 |

<strong>返回值：</strong> `ResGradientsAndExpectation` -- 指定组的梯度和期望数据。

---

### `data`

以元组列表形式返回所有数据。

```python
res.data() -> list[tuple[float, list[float]]]
```

<strong>返回值：</strong> `list[tuple[float, list[float]]]` -- 一个列表，其中每个元素是一个元组。每个元组的第一个元素是期望值，第二个是该参数组的梯度值列表。

---

### `__len__`

返回参数组的总数（N）。

```python
len(res) -> int
```

<strong>返回值：</strong> `int` -- 梯度和期望组的数量。

---

### `__str__`

返回所有组的可读字符串表示。

## 示例

```
import numpy as np
from pyqpanda3.vqcircuit import VQCircuit, DiffMethod
from pyqpanda3.hamiltonian import Hamiltonian

vqc = VQCircuit()
# ... 构建 ansatz ...

params = np.array([0.1, 0.2, 0.3, 0.4])
hamiltonian = Hamiltonian(...)

# 单组梯度
grads = vqc.get_gradients(params, hamiltonian, DiffMethod.ADJOINT_DIFF)
print(len(grads))           # 4
print(grads.at(0))          # 对第一个参数的梯度
print(grads.gradients())    # [g0, g1, g2, g3]

# 单组梯度 + 期望值
res = vqc.get_gradients_and_expectation(params, hamiltonian, DiffMethod.ADJOINT_DIFF)
print(res.expectation_val())  # 例如 -0.5234
print(res.gradients())        # [g0, g1, g2, g3]
exp_val, grad_list = res.data()

# 多组梯度（2 组，每组 4 个参数）
params_2 = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
grads_n = vqc.get_gradients(params_2, hamiltonian, 2, DiffMethod.ADJOINT_DIFF)
print(len(grads_n))            # 2
print(grads_n.at(0).gradients())  # 第一组的梯度
print(grads_n.data())          # [[g0,g1,g2,g3], [g4,g5,g6,g7]]
```

## 另见

- [VQCircuit](vqcircuit.md) -- 产生这些梯度结果的类
- [微分方法](diff-method.md) -- 可用的微分方法
- [参数](parameter.md) -- 参数占位符系统
