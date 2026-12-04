---
tags: [GPUQVM, QVM, GPU, 兼容性, shots, run, precision, float32, float64, simulator_capabilities, available, SIMD, simd, init_state, CUDA 报错, GPU 不可用降级, CUDA driver insufficient, pyqpanda3 0.5.0]
summary: GPUQVM 的 0.5.0 算术精度（float32/float64）、simulator_capabilities 的 available 语义、SIMD 诊断，以及 0.5.1 的 init_state；并保留 shots 位置传参与 GPU 不可用降级探测 | GPUQVM 0.5.0 precision, simulator_capabilities available semantics, SIMD diagnostics, and 0.5.1 init_state, plus positional shots and GPU-unavailability probing
---

# GPUQVM 兼容性说明

> 适用版本：本文标注「**适用版本：pyqpanda3 >= 0.5.0**」的条目为 0.5.0 新增/更新；`GPUQVM.init_state` 为 **0.5.1** 新增。未标注的 shots 位置传参规则自 0.4.x 起适用。

## 1. shots 位置传参（原有规则）

当涉及 `GPUQVM.run` 调用时，应使用位置传参方式传递 shots 参数，不要使用关键字传参方式：

```python
from pyqpanda3.core import GPUQVM, QProg, H, CNOT, measure

prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)

qvm = GPUQVM()

# ✅ 正确写法（通用兼容）
qvm.run(prog, 1000)

# ❌ 避免写法（部分版本不兼容）
# qvm.run(prog, shots=1000)

res = qvm.result()
counts = res.get_counts()
print(counts)
```

## 2. 算术精度 precision

**适用版本：pyqpanda3 >= 0.5.0**

`GPUQVM` 构造函数新增 `precision` 关键字（`"float32"` / `"float64"`，默认 `"float64"`），构造后不可变；并提供只读属性 `precision` 与 `supported_precisions`。

- 某次构建实际支持哪些精度，以 `supported_precisions` / `simulator_capabilities("GPUQVM").supported_precisions` 为准（不同 GPU/CUDA 构建可能不同）。
- 精度名非法时抛 `InvalidPrecisionError`（`ValueError` 子类）；后端不支持该精度时抛 `UnsupportedPrecisionError`。

```python
from pyqpanda3.core import GPUQVM

try:
    qvm = GPUQVM(precision="float32")
    print(qvm.precision)                     # float32
    print(tuple(qvm.supported_precisions))   # 依构建而定
except RuntimeError as e:                    # 驱动/CUDA 不满足（available=True 也可能发生）
    print("GPUQVM 不可用:", e)
```

> **0.5.0 实测**：本机 `simulator_capabilities("GPUQVM").available == True`，但 `GPUQVM(precision="float32")` 仍抛 `RuntimeError: CUDA driver version is insufficient for CUDA runtime version`——这正是 available 只描述构建、不保证可运行的反例。

## 3. simulator_capabilities 与 available 语义

**适用版本：pyqpanda3 >= 0.5.0**

`simulator_capabilities("GPUQVM")` 返回 `SimulatorCapabilities`（只读字段 `name` / `supported_precisions` / `default_precision` / `available` / `simd_domain`）；传未注册后端名抛 `BackendUnavailableError`。

> **available 语义（关键）**：`available` 表示**当前 wheel/构建是否包含并注册了该后端**，**不代表本机一定可以运行**。
> 即使 `available=True`，若驱动/CUDA 运行时不满足，`GPUQVM()` 构造或 `run()` 仍可能抛 `RuntimeError`（例如 `CUDA driver version is insufficient for CUDA runtime version`）。
> 反之，若构建未包含 CUDA 后端，`available=False`，此时不应尝试构造。

```python
from pyqpanda3.core import simulator_capabilities

caps = simulator_capabilities("GPUQVM")
print(caps.name, caps.available, caps.default_precision,
      tuple(caps.supported_precisions), caps.simd_domain)
```

## 4. SIMD 诊断（pyqpanda3.core.simd）

**适用版本：pyqpanda3 >= 0.5.0**

`simd` 子模块用于查询/设置 SIMD 执行后端；**只影响之后构造的模拟器**。

| 接口/字段 | 说明 |
|---|---|
| `simd.capabilities()` | 返回 `SIMDCapabilities` 快照 |
| `simd.active_backend()` | 当前为新模拟器选择的后端名 |
| `simd.set_preference(backend, strict=False)` | 设置进程级偏好；strict 且不可用时抛 `UnsupportedSIMDBackendError`，非 strict 回退 `scalar` 并记录 `fallback_reason` |
| `architecture` / `compiled_backends` / `available_backends` / `default_backend` / `fallback_reason` | 快照只读字段（含义见 `0.5.0-精度与能力.md` §3） |

```python
from pyqpanda3.core import simd

snap = simd.capabilities()
print(snap.architecture, snap.active_backend, tuple(snap.available_backends))
```

## 5. GPU 不可用时的降级探测（0.5.0 推荐流程）

**适用版本：pyqpanda3 >= 0.5.0**

推荐顺序：**先查能力，再兜底异常**。

1. 若 `simulator_capabilities("GPUQVM").available` 为 `False` → 直接用 `CPUQVM`，不要尝试构造；
2. 若为 `True` → 仍用 try/except 包住**构造与最小 run 探针**（available 只表示构建包含该后端，驱动不满足时仍可能报错）：

```python
from pyqpanda3.core import CPUQVM, GPUQVM, QProg, H, CNOT, measure, simulator_capabilities

prog = QProg()
prog << H(0) << CNOT(0, 1)
prog << measure(0, 0) << measure(1, 1)


def make_qvm():
    if not simulator_capabilities("GPUQVM").available:
        return CPUQVM()          # 构建未包含 GPU 后端
    try:
        qvm = GPUQVM()
        qvm.run(prog, 10)        # 探针：最小线路试跑
        return qvm
    except RuntimeError:
        return CPUQVM()          # 驱动/CUDA 不满足，降级 CPU


qvm = make_qvm()
qvm.run(prog, 1000)
print(qvm.result().get_counts())
```

## 6. GPUQVM.init_state

**适用版本：pyqpanda3 >= 0.5.1**

- **0.5.1 起提供**；**0.5.0 无此接口**（调用会抛 `AttributeError`）。
- 用途：为后续执行设置显式的初始态矢量（长度必须是 2 的幂）；不同精度下按该实例精度解释振幅。
- 与 `CPUQVM.init_state` 的区别：GPUQVM 的该接口为 0.5.1 新增，CPUQVM 的接口自 0.4.1 起已有（见 `新模拟器与初态设置说明.md`）。
- 非一维输入：该接口按向量接收参数，二维数组在参数转换阶段抛 `TypeError`（与 `CPUQVM.init_state` 的 `ValueError` 不同）。

```python
import numpy as np
from pyqpanda3.core import GPUQVM, QProg, measure

try:
    qvm = GPUQVM()                       # 需可用的 CUDA 运行时
except RuntimeError as e:
    qvm = None
    print("GPUQVM 不可用，降级 CPUQVM:", e)

if qvm is not None:
    if hasattr(qvm, "init_state"):          # 0.5.1+
        qvm.init_state([1 / np.sqrt(2), 0, 0, 1 / np.sqrt(2)])
    else:                                    # 0.5.0
        print("0.5.0 无 GPUQVM.init_state；请改用 CPUQVM.init_state")

    prog = QProg() << measure([0, 1], [0, 1])
    qvm.run(prog, 100)
    print(qvm.result().get_counts())
```

## 7. 版本兼容矩阵

| 能力 | 0.4.x | 0.5.0 | 0.5.1 |
|---|---|---|---|
| shots 位置传参 | 适用 | 适用 | 适用 |
| `precision` / `supported_precisions` | 无 | ✅ | ✅ |
| `simulator_capabilities` | 无 | ✅ | ✅ |
| `core.simd` 诊断 | 无 | ✅ | ✅ |
| `GPUQVM.init_state` | 无 | 无 | ✅ |

> 生成代码时请按目标版本选择能力；技能库兼容基线为 pyqpanda3 >= 0.5.0，`GPUQVM.init_state` 仅在 0.5.1 及以上可用。
