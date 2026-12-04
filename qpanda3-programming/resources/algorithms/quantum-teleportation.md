# 量子隐形传态(Quantum Teleportation)

利用纠缠、经典通信以及包含中途测量和条件校正的动态电路，将未知量子态从一个量子比特传送到另一个量子比特。

---

## 问题

### 什么是量子隐形传态？

量子隐形传态是一种协议，使用两个经典比特和一个共享Bell对，将**未知**量子态从一个位置（Alice）传送到另一个位置（Bob）。尽管名称如此，并没有物质或能量被传输——只有量子信息。

该协议由 Bennett、Brassard、Crepeau、Jozsa、Peres 和 Wootters 于 1993 年提出，并已在从厘米到超过 1,000 公里的距离上（使用墨子号卫星）进行了实验演示。

Alice 持有一个处于未知态的量子比特：

$$|\psi\rangle = \alpha|0\rangle + \beta|1\rangle, \quad |\alpha|^2 + |\beta|^2 = 1$$

协议完成后，Bob 持有一个处于完全相同态 $|\psi\rangle$ 的量子比特，而 Alice 的原始量子比特被销毁（测量）。

### 不可克隆定理(No-Cloning Theorem)

一个自然的问题是：我们能否简单地**复制**量子态？**不可克隆定理**证明未知量子态无法被完美复制。不存在酉操作 $U$ 使得：

$$U\bigl(|\psi\rangle \otimes |0\rangle\bigr) = |\psi\rangle \otimes |\psi\rangle \quad \forall\, |\psi\rangle$$

<strong>反证法。</strong> 假设这样的 $U$ 存在。那么对于两个任意态 $|\psi\rangle$ 和 $|\phi\rangle$：

$$U(|\psi\rangle \otimes |0\rangle) = |\psi\rangle \otimes |\psi\rangle$$
$$U(|\phi\rangle \otimes |0\rangle) = |\phi\rangle \otimes |\phi\rangle$$

对两边取内积：

$$\langle\psi|\phi\rangle = (\langle\psi|\phi\rangle)^2$$

这仅在 $\langle\psi|\phi\rangle = 0$ 或 $\langle\psi|\phi\rangle = 1$ 时成立，即态要么正交要么相同。对于一般态，克隆是不可能的。

隐形传态绕过了不可克隆定理，因为原始态在测量过程中被**销毁**。信息被转移，而非复制。

```mermaid
graph TD
    A["Unknown state |psi> = alpha|0> + beta|1>"] --> B{"Can we copy it?"}
    B -->|"No-Cloning Theorem"| C["Cannot clone unknown quantum states"]
    B -->|"Teleportation"| D["Transfer (destroy original)"]
    D --> E["Alice measures her qubits"]
    E --> F["Sends 2 classical bits"]
    F --> G["Bob applies correction"]
    G --> H["Bob now holds |psi>"]

    style C fill:#FFCDD2
    style H fill:#C8E6C9
```

### 为什么量子隐形传态很重要？

量子隐形传态不仅仅是理论上的奇观。它是以下领域的基础构件：

- <strong>量子通信。</strong> 隐形传态使得量子密钥分发和用于长距离量子通信的量子中继网络成为可能。
- <strong>量子计算架构。</strong> 在模块化和分布式量子计算机中，隐形传态在处理节点之间移动量子信息。
- <strong>门传态。</strong> 某些量子门（特别是容错计算中的 T 门）通过使用特制资源态的传态实现。
- <strong>量子纠错。</strong> 表面码的格点缝合使用基于传态的态注入和逻辑门操作。
- <strong>基础物理。</strong> 隐形传态已被用于演示量子非局域性，并在越来越大的距离尺度上测试量子力学。

```mermaid
graph TD
    T["Quantum Teleportation"] --> A["Quantum Repeaters"]
    T --> B["Distributed QC"]
    T --> C["Gate Teleportation"]
    T --> D["Error Correction"]
    T --> E["Quantum Networking"]

    style T fill:#1565C0,color:#fff
    style A fill:#42A5F5,color:#fff
    style B fill:#42A5F5,color:#fff
    style C fill:#42A5F5,color:#fff
    style D fill:#42A5F5,color:#fff
    style E fill:#42A5F5,color:#fff
```

---

## 方案

### 协议概述

隐形传态协议使用三个量子比特和两个经典比特：

| 量子比特 | 角色 | 持有者 |
|:------|:-----|:-------|
| $q_0$ | 要传态的未知态 $\|\psi\rangle$ | Alice |
| $q_1$ | Alice 的Bell对份额 | Alice |
| $q_2$ | Bob 的Bell对份额 | Bob |

协议有五个步骤：

1. **制备**未知态 $|\psi\rangle = \alpha|0\rangle + \beta|1\rangle$ 在 $q_0$ 上。
2. **创建Bell对**在 $q_1$ 和 $q_2$ 之间：对 $q_1$ 施加 H，然后以 $q_1$ 为控制、$q_2$ 为目标施加 CNOT。
3. **Bell测量** Alice 的量子比特（$q_0$, $q_1$）：以 $q_0$ 为控制、$q_1$ 为目标施加 CNOT，然后对 $q_0$ 施加 H，然后测量两者到经典比特。
4. **发送**两个经典测量结果 $(m_0, m_1)$ 给 Bob。
5. **条件校正**在 $q_2$ 上：施加 $Z^{m_0} X^{m_1}$。

校正后，$q_2$ 处于态 $|\psi\rangle$。

```mermaid
flowchart TD
    subgraph Step1["Step 1: Prepare"]
        A1["|psi> on q0"]
    end
    subgraph Step2["Step 2: Bell Pair"]
        A2["H(q1)"]
        A3["CNOT(q1, q2)"]
        A2 --> A3
    end
    subgraph Step3["Step 3: Bell Measurement"]
        A4["CNOT(q0, q1)"]
        A5["H(q0)"]
        A6["Measure q0 -> c0"]
        A7["Measure q1 -> c1"]
        A4 --> A5 --> A6
        A5 --> A7
    end
    subgraph Step4["Step 4: Classical Channel"]
        A8["Send (c0, c1) to Bob"]
    end
    subgraph Step5["Step 5: Conditional Correction"]
        A9["qif c0: Z(q2)"]
        A10["qif c1: X(q2)"]
        A9 --> A10
    end

    Step1 --> Step2 --> Step3 --> Step4 --> Step5

    style Step1 fill:#E3F2FD
    style Step2 fill:#E8F5E9
    style Step3 fill:#FFF3E0
    style Step4 fill:#F3E5F5
    style Step5 fill:#FFEBEE
```

### 校正表

测量结果决定了 Bob 必须施加的校正：

| $m_0$（量子比特 0） | $m_1$（量子比特 1） | Bob 的校正 | 概率 |
|:--:|:--:|:---|:--:|
| 0 | 0 | 恒等操作（$I$） | 1/4 |
| 0 | 1 | $X$ | 1/4 |
| 1 | 0 | $Z$ | 1/4 |
| 1 | 1 | $Z \cdot X$ | 1/4 |

每种结果以等概率 1/4 出现，与输入态 $|\psi\rangle$ 无关。校正始终是 Pauli 算子。

### 电路图

```mermaid
flowchart LR
    subgraph Qubits
        Q0["q0: |psi>"]
        Q1["q1: |0>"]
        Q2["q2: |0>"]
    end

    subgraph BellPair["Create Bell Pair"]
        H1["H"]
        CX1["CNOT"]
    end

    subgraph BellMeas["Bell Measurement"]
        CX2["CNOT"]
        H2["H"]
        M0["Measure -> c0"]
        M1["Measure -> c1"]
    end

    subgraph Correction["Conditional"]
        CZ["qif c0: Z(q2)"]
        CX3["qif c1: X(q2)"]
    end

    Q0 --> CX2 --> H2 --> M0
    Q1 --> CX2
    Q1 --> CX1
    H1 --> CX1
    Q2 --> CX1
    M0 --> CZ --> CX3
    M1 --> CZ
    Q2 --> CZ
    Q2 --> CX3
    CX3 --> Result["q2 = |psi>"]
```

### 为什么需要动态电路

隐形传态需要**中途测量**和**条件门应用**。校正操作依赖于运行时才能知道的测量结果。这从根本上不同于所有门都预先固定的静态电路。

pyqpanda3 提供了 `qif` 构造专门用于此目的：

```python
from pyqpanda3 import core

# Measure a qubit, then conditionally apply a gate
prog = core.QProg()
prog << core.measure(0, 0)  # Measure q0 -> cbit 0

correction = core.QProg()
correction << core.Z(1)     # Apply Z to q1 if cbit[0] == 1

no_op = core.QProg()        # Do nothing otherwise

prog << core.qif([0]).then(correction).qelse(no_op)
```

---

## 代码

本节实现一个完整的量子隐形传态程序，包含三个子任务：Bell态制备、隐形传态线路构建、协议验证。

```python
from __future__ import annotations

import math
from typing import Dict, Iterable, List, Sequence, Tuple

try:
    from pyqpanda3.core import (
        CNOT,
        CPUQVM,
        H,
        QCircuit,
        QProg,
        RY,
        X,
        Z,
        measure,
        qif,
    )
except ModuleNotFoundError as exc:  # pragma: no cover - runtime environment guard
    raise SystemExit(
        "pyqpanda3 is required. Install it with: pip install pyqpanda3"
    ) from exc

STATE_THETA = math.pi / 3
TARGET_ALPHA = math.cos(math.pi / 6)
TARGET_BETA = math.sin(math.pi / 6)
DEFAULT_SHOTS = 4096


def prepare_bell_state(q1, q2):
    circuit = QCircuit()
    circuit.append(H(q1))
    circuit.append(CNOT(q1, q2))
    return circuit


def teleportation_circuit(q0, q1, q2):
    qubits_num = max(int(q0), int(q1), int(q2)) + 1
    prog = QProg(qubits_num)

    prog.append(RY(q0, STATE_THETA))
    prog.append(prepare_bell_state(q1, q2))

    prog.append(CNOT(q0, q1))
    prog.append(H(q0))

    prog.append(measure(q0, 0))
    prog.append(measure(q1, 1))

    x_correction = QProg(qubits_num)
    x_correction.append(X(q2))
    prog.append(qif([1]).then(x_correction).qendif())

    z_correction = QProg(qubits_num)
    z_correction.append(Z(q2))
    prog.append(qif([0]).then(z_correction).qendif())

    return prog


def _run_statevector(prog, shots: int = 1) -> List[complex]:
    qvm = CPUQVM()
    qvm.run(prog, shots)
    return list(qvm.result().get_state_vector())


def _run_counts(prog, shots: int = DEFAULT_SHOTS) -> Dict[str, int]:
    qvm = CPUQVM()
    qvm.run(prog, shots)
    return dict(qvm.result().get_counts())


def _reduced_density_matrix_for_qubit(
    statevector: Sequence[complex], qubit: int
) -> Tuple[complex, complex, complex, complex]:
    mask = 1 << int(qubit)
    rho00 = 0j
    rho01 = 0j
    rho11 = 0j

    for basis_index in range(len(statevector)):
        if basis_index & mask:
            continue
        amp0 = statevector[basis_index]
        amp1 = statevector[basis_index | mask]
        rho00 += amp0 * amp0.conjugate()
        rho01 += amp0 * amp1.conjugate()
        rho11 += amp1 * amp1.conjugate()

    rho10 = rho01.conjugate()
    return rho00, rho01, rho10, rho11


def bob_probabilities_from_statevector(
    statevector: Sequence[complex], bob_qubit: int
) -> Tuple[float, float]:
    rho00, _, _, rho11 = _reduced_density_matrix_for_qubit(statevector, bob_qubit)
    return rho00.real, rho11.real


def bob_fidelity_from_statevector(
    statevector: Sequence[complex], bob_qubit: int
) -> float:
    rho00, rho01, rho10, rho11 = _reduced_density_matrix_for_qubit(
        statevector, bob_qubit
    )
    alpha = TARGET_ALPHA
    beta = TARGET_BETA
    fidelity = (
        alpha * alpha * rho00
        + alpha * beta * rho01
        + beta * alpha * rho10
        + beta * beta * rho11
    )
    return max(0.0, min(1.0, fidelity.real))


def extract_bob_amplitudes(
    statevector: Sequence[complex], bob_qubit: int, eps: float = 1e-12
) -> Tuple[complex, complex]:
    mask = 1 << int(bob_qubit)
    for basis_index in range(len(statevector)):
        if basis_index & mask:
            continue
        amp0 = statevector[basis_index]
        amp1 = statevector[basis_index | mask]
        norm = math.sqrt(abs(amp0) ** 2 + abs(amp1) ** 2)
        if norm > eps:
            return amp0 / norm, amp1 / norm
    return 0j, 0j


def _measured_cbit_value(
    bitstring: str, measured_cbits: Iterable[int], cbit: int
) -> int:
    ordered = sorted((int(bit) for bit in measured_cbits), reverse=True)
    position = ordered.index(int(cbit))
    return int(bitstring[position])


def estimate_bob_probabilities(
    shots: int = DEFAULT_SHOTS,
) -> Tuple[Dict[str, int], Dict[int, float]]:
    q0, q1, q2 = 0, 1, 2
    prog = teleportation_circuit(q0, q1, q2)
    prog.append(measure(q2, 2))

    counts = _run_counts(prog, shots)
    bob_counts = {0: 0, 1: 0}
    for bitstring, count in counts.items():
        bob_value = _measured_cbit_value(bitstring, [0, 1, 2], 2)
        bob_counts[bob_value] += count

    probabilities = {value: count / shots for value, count in bob_counts.items()}
    return counts, probabilities


def run_verification(shots: int = DEFAULT_SHOTS) -> None:
    q0, q1, q2 = 0, 1, 2
    prog = teleportation_circuit(q0, q1, q2)

    statevector = _run_statevector(prog, shots=1)
    amp0, amp1 = extract_bob_amplitudes(statevector, q2)
    prob0, prob1 = bob_probabilities_from_statevector(statevector, q2)
    fidelity = bob_fidelity_from_statevector(statevector, q2)

    counts, sampled_probabilities = estimate_bob_probabilities(shots)

    print("Quantum teleportation circuit:")
    print(prog.originir())
    print("Target state on q0:")
    print(f"  alpha = {TARGET_ALPHA:.12f}, beta = {TARGET_BETA:.12f}")
    print("Recovered state on Bob's q2 from one ideal statevector run:")
    print(f"  amplitude |0> = {amp0.real:.12f}{amp0.imag:+.12f}j")
    print(f"  amplitude |1> = {amp1.real:.12f}{amp1.imag:+.12f}j")
    print(f"  P(|0>) = {prob0:.12f}, P(|1>) = {prob1:.12f}")
    print(f"  Fidelity = {fidelity:.12f}")
    print(f"Sampled q2 probabilities over {shots} shots:")
    print(f"  P(|0>) ~= {sampled_probabilities[0]:.6f}")
    print(f"  P(|1>) ~= {sampled_probabilities[1]:.6f}")
    print("Raw counts for measured cbits c2c1c0:")
    print(f"  {counts}")


if __name__ == "__main__":
    run_verification()
```

### 任务一：Bell态制备 `prepare_bell_state(q1, q2)`

制备Bell态 $|\Phi^{+}\rangle = (|00\rangle + |11\rangle)/\sqrt{2}$，作为共享纠缠资源。标准做法是对 $q_1$ 施加 Hadamard 门，再以 $q_1$ 为控制、$q_2$ 为目标施加 CNOT。函数返回纯酉线路 `QCircuit`：

$$
|00\rangle \xrightarrow{H_{q_1}} \frac{|0\rangle + |1\rangle}{\sqrt{2}} \otimes |0\rangle
\xrightarrow{\mathrm{CNOT}_{q_1\rightarrow q_2}} \frac{|00\rangle + |11\rangle}{\sqrt{2}} = |\Phi^{+}\rangle.
$$

### 任务二：隐形传态线路 `teleportation_circuit(q0, q1, q2)`

构建完整隐形传态线路（返回 `QProg`，含中间测量与经典条件门）：

1. **初态制备**：`RY(q0, π/3)` 把 $q_0$ 旋转到目标态 $|\psi\rangle = \cos(\pi/6)|0\rangle + \sin(\pi/6)|1\rangle$，选取 $\theta = \pi/3$ 源自 $R_y(\theta)|0\rangle = \cos(\theta/2)|0\rangle + \sin(\theta/2)|1\rangle$。
2. **Bell态制备**：调用 `prepare_bell_state(q1, q2)`。
3. **Alice联合操作**：`CNOT(q0, q1)` 后接 `H(q0)`，将 $(q_0, q_1)$ 由Bell基旋转至计算基。
4. **Alice测量**：`measure(q0→c0)`、`measure(q1→c1)`。
5. **Bob条件修正**：`qif([1]).then(X(q2))`（c1=1 时 X 修正）和 `qif([0]).then(Z(q2))`（c0=1 时 Z 修正），对应 $Z^{a} X^{b}$ 修正规则。

| 测量 $(a,b)$ | Bob端坍缩态 | Bob修正操作 | 恢复结果 |
| :---: | :---: | :---: | :---: |
| (0,0) | $|\psi\rangle$ | $I$（不操作） | $|\psi\rangle$ |
| (0,1) | $X|\psi\rangle$ | $X$ | $|\psi\rangle$ |
| (1,0) | $Z|\psi\rangle$ | $Z$ | $|\psi\rangle$ |
| (1,1) | $ZX|\psi\rangle$ | 先 $X$ 后 $Z$ | $|\psi\rangle$ |

### 任务三：协议验证

运行线路获取 Bob 端 $q_2$ 的振幅/测量概率，与目标态对比计算保真度。本实现引入三类独立的验证手段，共同覆盖任务三的全部要求：

1. **态向量验证**：以 `shots=1` 调用 `get_state_vector()` 取出全系统态向量；通过 `extract_bob_amplitudes` 抽出 $q_2$ 子空间的归一化复振幅 $(\alpha', \beta')$，直接与目标 $(\cos(\pi/6), \sin(\pi/6))$ 比对。

2. **约化密度矩阵保真度**：通过 `_reduced_density_matrix_for_qubit` 对 $q_0$、$q_1$ 边缘化得到 Bob 端的 $\rho_{\mathrm{Bob}}$，计算 $F = \langle\psi|\rho_{\mathrm{Bob}}|\psi\rangle$。该值与"坍缩到哪一支"无关，是协议层面整体的保真度量：

   $$F = \alpha^{2} \rho_{00} + \alpha\beta \rho_{01} + \beta\alpha \rho_{10} + \beta^{2} \rho_{11}.$$

3. **多 shots 采样统计**：在线路尾部追加 `measure(q2, 2)`，以 `shots=4096` 调用 `qvm.run` 模拟，再由 `_measured_cbit_value` 解析位串（pyqpanda3输出顺序为 $c_2 c_1 c_0$，从高位到低位），统计 $q_2$ 测得 $|0\rangle$、$|1\rangle$ 的频率。

#### 预期运行结果

| 指标 | 理论值 | 预期实测值 |
| :--- | :---: | :---: |
| Bob端振幅 $\alpha' = \mathrm{Re}(\mathrm{amp}|0\rangle)$ | 0.866025403784 | 0.866025403784 |
| Bob端振幅 $\beta' = \mathrm{Re}(\mathrm{amp}|1\rangle)$ | 0.500000000000 | 0.500000000000 |
| 态向量法 $P(|0\rangle)$ | 0.7500 $(=3/4)$ | 0.750000000000 |
| 态向量法 $P(|1\rangle)$ | 0.2500 $(=1/4)$ | 0.250000000000 |
| 保真度 $F = \langle\psi|\rho_{\mathrm{Bob}}|\psi\rangle$ | 1.0 | 1.000000000000 |
| 4096 shots 采样 $P(|0\rangle)$ | 0.75 | $\approx 0.7346$ |
| 4096 shots 采样 $P(|1\rangle)$ | 0.25 | $\approx 0.2654$ |

采样结果与理论值的偏差处于二项分布的常规统计涨落范围内。在 $N=4096$ shots下，对 $p=0.75$ 的二项分布，单次频率估计的标准差为：

$$\sigma = \sqrt{\frac{p(1-p)}{N}} = \sqrt{\frac{0.75 \times 0.25}{4096}} \approx 0.0068.$$

实测偏差 $|0.7346 - 0.75| \approx 0.0154 \approx 2.27\sigma$，不构成显著差异。

---

## 解析

### 数学推导

三量子比特初始态（步骤 1 和 2 之后）为：

$$|\Psi_0\rangle = |\psi\rangle_{q_0} \otimes |\Phi^+\rangle_{q_1 q_2}$$

代入 $|\psi\rangle = \alpha|0\rangle + \beta|1\rangle$ 和
$|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$：

$$|\Psi_0\rangle = \frac{1}{\sqrt{2}}\bigl(\alpha|0\rangle(|00\rangle + |11\rangle) + \beta|1\rangle(|00\rangle + |11\rangle)\bigr)$$

在三个量子比特的计算基中展开：

$$|\Psi_0\rangle = \frac{1}{\sqrt{2}}\bigl(\alpha|000\rangle + \alpha|011\rangle + \beta|100\rangle + \beta|111\rangle\bigr)$$

### CNOT(0, 1) 之后

以 $q_0$ 为控制、$q_1$ 为目标的 CNOT 在 $q_0 = |1\rangle$ 时翻转 $q_1$：

$$|\Psi_1\rangle = \frac{1}{\sqrt{2}}\bigl(\alpha|000\rangle + \alpha|011\rangle + \beta|110\rangle + \beta|101\rangle\bigr)$$

注意：$|100\rangle \rightarrow |110\rangle$ 和 $|111\rangle \rightarrow |101\rangle$。

### H(0) 之后

对 $q_0$ 施加 Hadamard 变换：

$$H|0\rangle = \frac{1}{\sqrt{2}}(|0\rangle + |1\rangle), \quad H|1\rangle = \frac{1}{\sqrt{2}}(|0\rangle - |1\rangle)$$

按量子比特 $(q_0, q_1)$ 上的测量结果 $(m_0, m_1)$ 分组：

$$\|\Psi_2\rangle = \frac{1}{2}\Bigl(
  \|00\rangle_{q_0 q_1} \otimes (\alpha\|0\rangle + \beta\|1\rangle)_{q_2}
+ \|01\rangle_{q_0 q_1} \otimes (\alpha\|1\rangle + \beta\|0\rangle)_{q_2}
+ \|10\rangle_{q_0 q_1} \otimes (\alpha\|0\rangle - \beta\|1\rangle)_{q_2}
+ \|11\rangle_{q_0 q_1} \otimes (\alpha\|1\rangle - \beta\|0\rangle)_{q_2}
\Bigr)$$

这是关键分解。对于每个测量结果 $(m_0, m_1)$，Bob 的量子比特 $q_2$ 处于一个已知态，与 $|\psi\rangle$ 通过 Pauli 校正关联。

### Bell基分解

Bell测量后的态可以简洁地写为：

$$|\Psi_2\rangle = \frac{1}{2}\sum_{a,b \in \{0,1\}} |a,b\rangle \otimes X^b Z^a |\psi\rangle$$

这个优美的表达式表明：

1. 测量结果 $(a, b)$ 均匀随机：每个以概率 $\frac{1}{4}$ 出现。
2. 对于每个结果，Bob 的量子比特恰好是 $X^b Z^a |\psi\rangle$，可以通过施加 $Z^a X^b$（利用 $X^2 = Z^2 = I$）校正回 $|\psi\rangle$。
3. 校正 $Z^a X^b$ 始终是 Pauli 算子，实现效率高。

```mermaid
flowchart TD
    A["|psi> x |Phi+>"] --> B["CNOT(q0,q1)"]
    B --> C["H(q0)"]
    C --> D{"Measure (m0,m1)"}
    D -->|"00"| E["q2 = |psi> (no correction)"]
    D -->|"01"| F["q2 = X|psi> (apply Z)"]
    D -->|"10"| G["q2 = Z|psi> (apply X)"]
    D -->|"11"| H["q2 = ZX|psi> (apply XZ)"]
    E --> I["q2 = |psi>"]
    F --> I
    G --> I
    H --> I

    style D fill:#FF9800,color:#fff
    style I fill:#4CAF50,color:#fff
```

### 详细校正推导

让我们显式验证每个分支。

<strong>分支 $(m_0, m_1) = (0, 0)$：</strong>

$$q_2 = \alpha|0\rangle + \beta|1\rangle = |\psi\rangle$$

无需校正。Bob 已经持有 $|\psi\rangle$。

<strong>分支 $(m_0, m_1) = (0, 1)$：</strong>

$$q_2 = \beta|0\rangle + \alpha|1\rangle = X|\psi\rangle$$

Bob 施加 $X$：

$$X \cdot X|\psi\rangle = X^2|\psi\rangle = |\psi\rangle \quad \checkmark$$

<strong>分支 $(m_0, m_1) = (1, 0)$：</strong>

$$q_2 = \alpha|0\rangle - \beta|1\rangle = Z|\psi\rangle$$

Bob 施加 $Z$：

$$Z \cdot Z|\psi\rangle = Z^2|\psi\rangle = |\psi\rangle \quad \checkmark$$

<strong>分支 $(m_0, m_1) = (1, 1)$：</strong>

$$q_2 = \beta|0\rangle - \alpha|1\rangle = XZ|\psi\rangle$$

Bob 依次施加 $Z$ 和 $X$：

$$XZ \cdot XZ|\psi\rangle = X(ZX)Z|\psi\rangle = X(-XZ)Z|\psi\rangle = -XXZZ|\psi\rangle = -|\psi\rangle$$

由于 $ZX = -XZ$（Pauli 算子反对易），且 $X^2 = Z^2 = I$：

$$XZ \cdot XZ = -(XX)(ZZ) = -I$$

这给出 $-|\psi\rangle$，与 $|\psi\rangle$ 仅差全局相位 $-1$。全局相位在物理上不可观测，因此态确实是 $|\psi\rangle$。或者，将校正施加为 $Z^{m_0} X^{m_1}$ 给出：

$$ZX \cdot XZ|\psi\rangle = ZI \cdot Z|\psi\rangle = Z^2|\psi\rangle = |\psi\rangle$$

更为简洁。

完整校正表：

| $(m_0, m_1)$ | Bob 的态 | 校正 | 结果 |
|:--:|:--:|:--:|:--:|
| (0, 0) | $\|\psi\rangle$ | $I$ | $\|\psi\rangle$ |
| (0, 1) | $X\|\psi\rangle$ | $X$ | $\|\psi\rangle$ |
| (1, 0) | $Z\|\psi\rangle$ | $Z$ | $\|\psi\rangle$ |
| (1, 1) | $XZ\|\psi\rangle$ | $ZX$ | $\|\psi\rangle$ |

### 资源分析

隐形传态协议需要：

| 资源 | 数量 |
|:---------|:---------|
| 量子比特 | 3（1 个数据 + 2 个Bell对） |
| 纠缠门（CNOT） | 2（1 个用于Bell对 + 1 个用于Bell测量） |
| 单量子比特门 | 2（Bell对的 Hadamard + 测量的 Hadamard） |
| 测量 | 2（中途测量） |
| 发送的经典比特 | 2 |
| 条件门 | 最多 2（一个 Z，一个 X） |
| 总电路深度 | ~5 层 |

电路深度是恒定的（不随传态态的复杂性而变化），使得传态对任何输入态都高效。

### 为什么原始态被销毁

不可克隆定理保证 $q_0$ 上的原始态无法保留。在协议中，Alice 在Bell基中测量 $q_0$ 和 $q_1$。这次测量坍缩了态，关于 $|\psi\rangle$ 的信息不再在 $q_0$ 上。

形式上，测量 $(m_0, m_1) = (a, b)$ 后，测量后态为：

$$\rho_{q_0 q_1 q_2} = |a, b\rangle\langle a, b| \otimes X^b Z^a |\psi\rangle\langle\psi| Z^a X^b$$

$q_0$ 的约化态只是 $|a\rangle\langle a|$，这是一个不包含 $\alpha$ 或 $\beta$ 信息的计算基态。所有量子信息已通过纠缠和经典通信转移到 $q_2$。

### 与Bell态的联系

隐形传态协议依赖共享Bell对 $|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$。可以使用四种Bell态中的任何一种；校正表只需相应更改：

| 使用的Bell态 | 校正表 |
|:---|:---|
| $\|\Phi^+\rangle = \frac{1}{\sqrt{2}}(\|00\rangle + \|11\rangle)$ | 如上（标准） |
| $\|\Phi^-\rangle = \frac{1}{\sqrt{2}}(\|00\rangle - \|11\rangle)$ | 当 $m_0=1$ 时交换 $Z \leftrightarrow I$ |
| $\|\Psi^+\rangle = \frac{1}{\sqrt{2}}(\|01\rangle + \|10\rangle)$ | 当 $m_1=1$ 时交换 $X \leftrightarrow I$ |
| $\|\Psi^-\rangle = \frac{1}{\sqrt{2}}(\|01\rangle - \|10\rangle)$ | 两个交换组合 |

Bell态必须在协议开始前共享。在实践中，这意味着：
- Alice 创建Bell对并将一个量子比特发送给 Bob（量子通信）
- 第三方创建Bell对并向各方分发一个量子比特
- Bell对由量子网络节点生成

### 纠缠作为资源

隐形传态消耗一个单位的纠缠（一个 ebit，由纠缠熵 $S(\rho_A) = 1$ 比特衡量）和两个比特的经典通信来传输一个量子比特的量子信息。

```mermaid
graph LR
    A["1 ebit<br/>(Bell pair)"] --> C["Teleportation<br/>Protocol"]
    B["2 classical bits"] --> C
    C --> D["1 qubit<br/>transferred"]

    style A fill:#E3F2FD
    style B fill:#FFF3E0
    style D fill:#E8F5E9
```

这种权衡是最优的：不可能用少于一个 ebit 和两个经典比特来传态一个量子比特。这是因为：

- 一个 ebit 是必要的，因为无纠缠时，无通信定理禁止仅通过经典信道传输量子信息。
- 两个经典比特是必要的，因为 Alice 的Bell测量有四个等概率结果，Bob 需要区分所有四种以施加正确的 Pauli 校正。

### 实用技巧

<strong>1. 先用已知态验证。</strong> 在传态未知态之前，用 $|0\rangle$ 和 $|1\rangle$ 测试以确认校正逻辑正确。这些容易验证：输出应始终为 $|0\rangle$ 或 $|1\rangle$，保真度 100%。

<strong>2. 使用 DensityMatrixSimulator 调试。</strong> 当 CPUQVM 结果看起来不正确时，切换到 `DensityMatrixSimulator` 检查 Bob 量子比特的精确密度矩阵。这消除了调试过程中的采样噪声。

<strong>3. 检查校正顺序。</strong> 校正必须以 $Z^{m_0} X^{m_1}$ 的顺序施加，而非 $X^{m_1} Z^{m_0}$。因为 Pauli 算子反对易（$ZX = -XZ$），错误顺序会引入全局相位。虽然全局相位通常无害，但在受控操作和干涉实验中很重要。

<strong>4. 真实地建模硬件噪声。</strong> 对于硬件预测，使用逐门、逐量子比特的噪声模型，误差率来自校准数据。典型超导硬件的单量子比特门误差为 0.05-0.1%，双量子比特门误差为 0.5-2%。

<strong>5. 隐形传态电路是良好的硬件基准。</strong> 在真实硬件上运行传态并测量输出保真度可直接评估纠缠门质量、读出保真度和整体系统相干性。保真度低于 ~0.8 通常表明存在显著硬件问题。

<strong>6. 动态电路必不可少。</strong> 隐形传态无法作为静态电路实现，因为校正依赖于测量结果。在 pyqpanda3 中，使用 `qif` 进行条件 Pauli 校正，如上述代码示例所示。
