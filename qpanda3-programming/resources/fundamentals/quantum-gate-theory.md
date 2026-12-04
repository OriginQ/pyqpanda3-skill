# 量子门理论

深入探讨量子门理论，包括通用门集、Clifford 层次结构、门分解和 Solovay-Kitaev 定理。本指南将理论基础与 pyqpanda3 提供的门实现联系起来。

---

## 量子门作为幺正算符

作用于 $n$ 个量子比特的量子门表示为 $2^n \times 2^n$ 的<strong>幺正矩阵（Unitary Matrix）</strong> $U$，满足：

$$U^\dagger U = UU^\dagger = I$$

其中 $U^\dagger$ 是 $U$ 的共轭转置（伴随矩阵）。幺正性保证了：

- **概率守恒**：$\langle \psi' | \psi' \rangle = \langle \psi | U^\dagger U | \psi \rangle = \langle \psi | \psi \rangle = 1$
- **操作可逆**：给定 $|\psi'\rangle = U|\psi\rangle$，可以恢复 $|\psi\rangle = U^\dagger|\psi'\rangle$
- **变换是线性的**：量子力学是线性的，因此所有门操作都是态矢量上的线性变换

### pyqpanda3 中的门操作

pyqpanda3 中的每个 `QGate` 对象都支持以下源自幺正性的基本操作：

| 操作 | 方法 | 数学含义 |
|------|------|----------|
| 伴随（dagger） | `gate.dagger()` | $U \mapsto U^\dagger$（逆门） |
| 幂次 | `gate.power(k)` | $U \mapsto U^k$（重复施加） |
| 控制 | `gate.control(qubit)` | $U \mapsto \text{CU} = \|0\rangle\langle 0\| \otimes I + \|1\rangle\langle 1\| \otimes U$ |
| 矩阵 | `gate.matrix()` | 返回幺正矩阵 $U$ |

```mermaid
graph LR
    U[QGate U] -->|dagger| Ud[U†]
    U -->|power k| Uk[U^k]
    U -->|control| CU[CU]
    U -->|matrix| M[Matrix repr.]
    Ud -->|dagger| U
    CU -->|clear_control| U
```

---

## 单量子比特门

### Pauli 门

三个 Pauli 门是基本的单量子比特操作。它们与恒等门一起构成了单量子比特的 <strong>Pauli 群（Pauli Group）</strong>。

<strong>X 门（NOT / 比特翻转）</strong>：

$$X = \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}, \quad X|0\rangle = |1\rangle, \quad X|1\rangle = |0\rangle$$

X 门翻转计算基态，类似于经典的 NOT 门。

**Y 门**：

$$Y = \begin{pmatrix} 0 & -i \\ i & 0 \end{pmatrix}, \quad Y|0\rangle = i|1\rangle, \quad Y|1\rangle = -i|0\rangle$$

Y 门同时实现比特翻转和相位翻转：$Y = iXZ$。

<strong>Z 门（相位翻转）</strong>：

$$Z = \begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}, \quad Z|0\rangle = |0\rangle, \quad Z|1\rangle = -|1\rangle$$

Z 门翻转 $|1\rangle$ 的相位，同时保持 $|0\rangle$ 不变。

<strong>恒等门（Identity Gate）</strong>：

$$I = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}$$

恒等门保持状态不变。它常用于填充线路和表示空闲量子比特。

> **Pauli 群性质**：Pauli 矩阵满足 $X^2 = Y^2 = Z^2 = I$ 和反对易关系 $\{X, Y\} = \{Y, Z\} = \{Z, X\} = 0$。

### Hadamard 门

Hadamard 门创建等概率叠加，是大多数量子算法的核心：

$$H = \frac{1}{\sqrt{2}}\begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}$$

$$H|0\rangle = \frac{|0\rangle + |1\rangle}{\sqrt{2}} = |+\rangle, \quad H|1\rangle = \frac{|0\rangle - |1\rangle}{\sqrt{2}} = |-\rangle$$

关键性质：
- $H = \frac{1}{\sqrt{2}}(X + Z)$，连接 X 基和 Z 基
- $H^2 = I$（自逆）
- $HXH = Z$ 和 $HZH = X$（基变换）
- 从 $\{|0\rangle, |1\rangle\}$ 创建 $\{|+\rangle, |-\rangle\}$ Hadamard 基

### 相位门

相位门在 $|0\rangle$ 和 $|1\rangle$ 之间引入相对相位：

<strong>S 门（相位门，$\sqrt{Z}$）</strong>：

$$S = \begin{pmatrix} 1 & 0 \\ 0 & i \end{pmatrix} = Z^{1/2}$$

<strong>T 门（$\sqrt[4]{Z}$）</strong>：

$$T = \begin{pmatrix} 1 & 0 \\ 0 & e^{i\pi/4} \end{pmatrix} = Z^{1/4}$$

<strong>P 门（通用相位）</strong>：

$$P(\phi) = \begin{pmatrix} 1 & 0 \\ 0 & e^{i\phi} \end{pmatrix}$$

注意：$P(\pi/2) = S$，$P(\pi/4) = T$。

**S1、X1、Y1、Z1 门**（平方根变体）：

$$S^\dagger = S^{-1} = \begin{pmatrix} 1 & 0 \\ 0 & -i \end{pmatrix}$$

$$X_1 = \frac{1}{\sqrt{2}} \begin{pmatrix} 1 & -i \\ -i & 1 \end{pmatrix} = e^{-i\pi X/4} = RX(\pi/2)$$

$$Y_1 = \frac{1}{\sqrt{2}} \begin{pmatrix} 1 & -1 \\ 1 & 1 \end{pmatrix} = e^{-i\pi Y/4} = RY(\pi/2)$$

$$Z_1 = \begin{pmatrix} e^{-i\pi/4} & 0 \\ 0 & e^{i\pi/4} \end{pmatrix} = e^{-i\pi Z/4}$$

### 旋转门

旋转门提供围绕每个 Pauli 轴的连续参数单量子比特操作：

$$RX(\theta) = e^{-i\theta X/2} = \begin{pmatrix} \cos(\theta/2) & -i\sin(\theta/2) \\ -i\sin(\theta/2) & \cos(\theta/2) \end{pmatrix}$$

$$RY(\theta) = e^{-i\theta Y/2} = \begin{pmatrix} \cos(\theta/2) & -\sin(\theta/2) \\ \sin(\theta/2) & \cos(\theta/2) \end{pmatrix}$$

$$RZ(\theta) = e^{-i\theta Z/2} = \begin{pmatrix} e^{-i\theta/2} & 0 \\ 0 & e^{i\theta/2} \end{pmatrix}$$

$RPHI(\theta, \phi)$ 门是通用的参数化相位门：

$$RPHI(\theta, \phi) = R_{\phi}(\theta) = 
\begin{pmatrix}
\cos(\theta/2) & -i e^{-i\phi}\sin(\theta/2) \\
-i e^{i\phi}\sin(\theta/2) & \cos(\theta/2)
\end{pmatrix}$$

### 通用幺正门（U1、U2、U3、U4）

U 系列门提供逐渐通用的单量子比特幺正操作：

<strong>U1($\lambda$)</strong> — 等价于 $P(\lambda)$：

$$U1(\lambda) = \begin{pmatrix} 1 & 0 \\ 0 & e^{i\lambda} \end{pmatrix}$$

<strong>U2($\phi$, $\lambda$)</strong>：

$$U2(\phi, \lambda) = \frac{1}{\sqrt{2}}\begin{pmatrix} 1 & -e^{i\lambda} \\ e^{i\phi} & e^{i(\phi+\lambda)} \end{pmatrix}$$

<strong>U3($\theta$, $\phi$, $\lambda$)</strong> — 最通用的单量子比特幺正操作（除全局相位外）：

$$U3(\theta, \phi, \lambda) = \begin{pmatrix} \cos(\theta/2) & -e^{i\lambda}\sin(\theta/2) \\ e^{i\phi}\sin(\theta/2) & e^{i(\phi+\lambda)}\cos(\theta/2) \end{pmatrix}$$

<strong>U4(matrix)</strong> — 任意 $2 \times 2$ 幺正矩阵：

$$U4 = \text{任意幺正 } 2\times 2 \text{ 矩阵}$$

> **ZYZ 分解**：任何单量子比特幺正操作都可以分解为 $U = e^{i\alpha} RZ(\beta) RY(\gamma) RZ(\delta)$，其中 $\alpha, \beta, \gamma, \delta$ 为角度。这意味着 U3（或等价地，三个旋转门）足以实现任何单量子比特门。

---

## 双量子比特门

### CNOT（受控非门）

CNOT 门是最广泛使用的双量子比特门，对于创建纠缠态至关重要：

$$\text{CNOT} = |0\rangle\langle 0| \otimes I + |1\rangle\langle 1| \otimes X = \begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 1 & 0 \end{pmatrix}$$

当控制量子比特为 $|1\rangle$ 时，目标量子比特被翻转。CNOT 门可以从直积态创建 Bell 态：

$$\text{CNOT} \cdot (H \otimes I) |00\rangle = \frac{|00\rangle + |11\rangle}{\sqrt{2}}$$

### CZ（受控 Z 门）

$$\text{CZ} = |0\rangle\langle 0| \otimes I + |1\rangle\langle 1| \otimes Z = \begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & -1 \end{pmatrix}$$

CZ 门是对称的 — 控制和目标量子比特可以互换。当两个量子比特都为 $|1\rangle$ 时，它施加 $-1$ 的相位。

### 受控旋转门

pyqpanda3 提供旋转门的受控变体：

- <strong>CP($\phi$)</strong>：受控相位门 — 当控制比特为 $|1\rangle$ 时对目标施加 $P(\phi)$
- <strong>CRX($\theta$)</strong>：受控 $RX$ 旋转
- <strong>CRY($\theta$)</strong>：受控 $RY$ 旋转
- <strong>CRZ($\theta$)</strong>：受控 $RZ$ 旋转

### 参数化双量子比特旋转门

这些对称的双量子比特门由 Pauli 张量积的指数定义：

$$RXX(\theta) = e^{-i\theta X \otimes X / 2}$$

$$RYY(\theta) = e^{-i\theta Y \otimes Y / 2}$$

$$RZZ(\theta) = e^{-i\theta Z \otimes Z / 2}$$

$$RZX(\theta) = e^{-i\theta Z \otimes X / 2}$$

这些门在变分量子算法和量子模拟中尤为重要（例如，Ising 模型的 Trotter 化时间演化使用 $RZZ$ 门）。

### SWAP 系列

**SWAP**：交换两个量子比特的状态。

$$\text{SWAP} = \begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

分解：$\text{SWAP} = \text{CNOT}_{12} \cdot \text{CNOT}_{21} \cdot \text{CNOT}_{12}$（3 个 CNOT 门）。

**iSWAP**：带有附加相位的 SWAP：

$$\text{iSWAP} = \begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & 0 & i & 0 \\ 0 & i & 0 & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

**SQiSWAP**（$\sqrt{\text{iSWAP}}$）：iSWAP 的平方根，是一些超导平台的原生门。

$$\text{SQiSWAP} = \begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & 1/\sqrt{2} & i/\sqrt{2} & 0 \\ 0 & i/\sqrt{2} & 1/\sqrt{2} & 0 \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

---

## 多量子比特门与特殊门

### Toffoli 门（CCX）

Toffoli 门是双重受控非门：

$$\text{CCX}|a, b, c\rangle = |a, b, c \oplus (a \cdot b)\rangle$$

当且仅当两个控制量子比特 $a$ 和 $b$ 都为 $|1\rangle$ 时，目标量子比特 $c$ 被翻转。Toffoli 门对经典可逆计算是通用的，在许多量子算法中起关键作用。

分解：Toffoli 门分解为 {CNOT, T, H} 时需要 6 个 CNOT 门和若干单量子比特门。

### Molmer-Sorensen (MS) 门

MS 门是离子阱量子计算机的原生双量子比特门：

$$MS(\phi_1, \phi_2) = e^{-i(\phi_1 X\otimes X + \phi_2 Y \otimes Y)/2}$$

当 $\phi_1 = \phi_2 = \pi/4$ 时的标准 MS 门可以从直积态生成最大纠缠态。

### ORACLE 门

pyqpanda3 支持任意幺正 oracle 门：

$$U_f|x\rangle = (-1)^{f(x)}|x\rangle$$

其中 $f: \{0,1\}^n \to \{0,1\}$ 是布尔函数。Oracle 是 Grover 搜索和 Deutsch-Jozsa 等算法的核心。

### BARRIER、IDLE、ECHO

这些是用于线路控制的非幺正操作：

- **BARRIER**：阻止优化过程中门越过屏障重排序。在转译过程中维持线路结构时必不可少。
- **IDLE**：表示量子比特处于空闲状态（无操作）。
- **ECHO**：用于动态解耦序列。

---

## 通用门集

### 通用性定义

一个量子门集 $\mathcal{G}$ 是<strong>通用的（Universal）</strong>，如果可以使用 $\mathcal{G}$ 中的有限序列门以任意精度近似 $n$ 个量子比特上的任何幺正操作。

更形式化地说，$\mathcal{G}$ 是通用的，如果对于任何幺正矩阵 $U$ 和任何 $\epsilon > 0$，存在一个由 $\mathcal{G}$ 中门组成的线路 $C$，使得：

$$|U - C| < \epsilon$$

其中 $|\cdot|$ 是算子范数。

### 标准通用门集：{H, T, CNOT}

最常见的通用门集是 $\{H, T, \text{CNOT}\}$：

- **H**：创建叠加态，实现量子并行性
- **T**：提供非 Clifford 相位旋转（进入 Clifford 层次结构的第三层）
- **CNOT**：在量子比特之间创建纠缠

**为什么这个集合是通用的**：任何单量子比特幺正操作都可以用 $\{H, T\}$ 近似（通过 Solovay-Kitaev 定理），CNOT 实现多量子比特操作。这种组合可以近似任意数量量子比特上的任何幺正操作。

### 其他通用门集

实践中还有几个重要的替代通用门集：

| 通用门集 | 备注 |
|----------|------|
| $\{H, S, T, \text{CNOT}\}$ | 标准 Clifford+T 集合 |
| $\{RX, RY, RZ, \text{CNOT}\}$ | 基于旋转的集合（用于变分算法） |
| $\{U3, \text{CNOT}\}$ | IBM 的原生门集 |
| $\{\sqrt{X}, \text{CNOT}, T\}$ | 替代 Clifford+T |
| $\{RZ, \sqrt{X}, \text{CNOT}\}$ | 部分超导平台使用 |
| $\{RX, RZ, \text{iSWAP}\}$ | 部分架构的原生门集 |
| $\{RXX, RZ\}$ | 部分离子阱平台的原生门集 |

### 通用性证明概要

证明 $\{H, T, \text{CNOT}\}$ 是通用的过程分为三步：

1. **单量子比特通用性**：任何单量子比特幺正操作可以写成 $U = e^{i\alpha} RZ(\beta) RY(\gamma) RZ(\delta)$（ZYZ Euler 分解）。$H$ 和 $T$ 门可以以任意精度近似旋转。

2. **二阶幺正分解**：任何 $n$ 量子比特幺正操作可以分解为二阶幺正操作的乘积（仅在 2D 子空间上非平凡作用的幺正操作）。

3. **通过 CNOT 实现多量子比特分解**：每个二阶幺正操作可以用 CNOT 门和单量子比特门实现。

---

## Clifford 层次结构

<strong>Clifford 层次结构（Clifford Hierarchy）</strong> 是一组嵌套的门集合，按其共轭作用如何变换 Pauli 算符来组织：

### 第 1 层：Pauli 群 $\mathcal{C}_1$

$$\mathcal{C}_1 = \langle X, Y, Z, I \rangle / \{\pm 1, \pm i\}$$

Pauli 群由所有 Pauli 矩阵的张量积与全局相位组成。单量子比特 Pauli 群有 4 个元素（模相位）：$\{I, X, Y, Z\}$。

### 第 2 层：Clifford 群 $\mathcal{C}_2$

$$\mathcal{C}_2 = \{U : U P U^\dagger \in \mathcal{C}_1, \forall P \in \mathcal{C}_1\}$$

Clifford 群是 Pauli 群的<strong>正规化子（Normalizer）</strong> — 它通过共轭将 Pauli 算符映射为 Pauli 算符。$n$ 量子比特上的 Clifford 群由以下门生成：

$$\mathcal{C}_2 = \langle H, S, \text{CNOT} \rangle$$

**关键性质**：
- 可通过 **Gottesman-Knill 定理** 高效模拟：具有计算基输入和测量的 Clifford 线路可以在经典计算机上以多项式时间模拟
- 足以进行量子纠错（稳定子码在 Clifford 框架中定义）
- 不足以实现通用量子计算 — 仅 Clifford 线路可以被经典高效模拟

### 第 3 层及更高层 $\mathcal{C}_k$

$$\mathcal{C}_k = \{U : U P U^\dagger \in \mathcal{C}_{k-1}, \forall P \in \mathcal{C}_1\}$$

$T$ 门在 $\mathcal{C}_3 \setminus \mathcal{C}_2$ 中。层次结构的更高层提供具有越来越复杂的 Pauli 共轭模式的门。

```mermaid
graph TD
    C1["Level 1: Pauli Group<br/>{I, X, Y, Z}"] --> C2["Level 2: Clifford Group<br/>{H, S, CNOT}"]
    C2 --> C3["Level 3: Clifford + T<br/>{H, S, CNOT, T}"]
    C3 --> Ck["Level k: ..."]

    C1 -.->|Gottesman-Knill| Sim["Classically simulable"]
    C2 -.->|Gottesman-Knill| Sim
    C3 -.->|Universal| Univ["Quantum advantage"]

    style C1 fill:#e3f2fd,stroke:#1565c0
    style C2 fill:#e3f2fd,stroke:#1565c0
    style C3 fill:#fff3e0,stroke:#e65100
    style Sim fill:#c8e6c9,stroke:#2e7d32
    style Univ fill:#fce4ec,stroke:#c62828
```

### 为什么非 Clifford 门能实现量子优势

$T$ 门（$T = \text{diag}(1, e^{i\pi/4})$）是最简单的非 Clifford 门。将 T 门添加到 Clifford 群中可以实现：

1. **通用性**：$\{H, S, \text{CNOT}, T\}$ 是通用门集
2. **非稳定子态**：T 门创建稳定子形式之外的态（魔力态，Magic State）
3. **量子加速**：因式分解（Shor 算法）等问题需要非 Clifford 操作

T 门的资源开销通常是容错量子计算的瓶颈，因此引入了 <strong>T 计数（T-count）</strong>（T 门数量）作为关键线路度量。

### 魔力态蒸馏

由于 T 门在容错设置中代价昂贵，常见方法是：

1. 直接执行所有 Clifford 操作（在纠错码中代价较低）
2. 通过蒸馏协议离线制备高保真"魔力态" $|T\rangle = T|+\rangle$
3. 使用门传送注入 T 门：$T = H \cdot \text{CNOT} \cdot (I \otimes |T\rangle)$

这将问题分为 Clifford 操作（可高效实现）和魔力态制备（资源密集型）。

---

## 门分解

### Euler 分解（单量子比特）

任何单量子比特幺正操作都可以用三个旋转分解。**ZYZ 分解**为：

$$U = e^{i\alpha} RZ(\beta) RY(\gamma) RZ(\delta)$$

其中 $\alpha$ 是全局相位，$(\beta, \gamma, \delta)$ 是 Euler 角。

**ZXZ 分解**是替代方案：

$$U = e^{i\alpha} RZ(\beta) RX(\gamma) RZ(\delta)$$

pyqpanda3 的 U3 门直接实现 ZYZ 分解：

$$U3(\theta, \phi, \lambda) = RZ(\phi) \cdot RY(\theta) \cdot RZ(\lambda)$$

### KAK 分解（双量子比特）

任何双量子比特幺正操作都可以用 **KAK（Cartan）分解**：

$$U = (A_1 \otimes A_2) \cdot \exp\left(i\sum_{j} c_j \sigma_j \otimes \sigma_j\right) \cdot (A_3 \otimes A_4)$$

其中 $A_1, A_2, A_3, A_4$ 是单量子比特幺正操作，$(c_1, c_2, c_3)$ 是"相互作用系数"（Cartan 坐标）。

标准双量子比特分解需要：
- **3 个 CNOT 门**用于任意双量子比特幺正操作
- **2 个 CNOT 门**用于一些特殊情况（如受控幺正）
- **1 个 CNOT 门**用于有限类别（如 CNOT、CZ、SWAP）

### 量子 Shannon 分解

对于 $n$ 量子比特线路，<strong>量子 Shannon 分解（QSD）</strong> 递归地分解幺正操作：

1. 将 $n$ 量子比特幺正操作拆分为 $n-1$ 量子比特上的受控操作
2. 递归分解受控操作
3. 基本情况：单量子比特 Euler 分解

QSD 对 $n$ 量子比特幺正操作需要 $\frac{9}{16} \cdot 4^n - \frac{3}{2} \cdot 2^n$ 个 CNOT 门。

### 在 pyqpanda3 中使用 decompose()

pyqpanda3 提供 `decompose()` 函数将线路和幺正操作分解为基本门集：

```python
from pyqpanda3.core import QProg, QCircuit
from pyqpanda3.transpilation import decompose

# 将线路分解为 {CNOT, RZ, SX}
prog = QProg()
# ... 构建线路 ...
result = decompose(prog, basic_gates=["CNOT", "RZ", "X1"])

# 分解幺正矩阵
import numpy as np
matrix = np.array([[1, 0, 0, 0],
                   [0, 1, 0, 0],
                   [0, 0, 0, 1],
                   [0, 0, 1, 0]], dtype=complex)
circuit = decompose(matrix, qubits=[0, 1], basic_gates=["CNOT", "U3"])
```

完整 API 参考请参见 [decompose](../api/transpilation/decompose.md)。

---

## Solovay-Kitaev 定理

### 陈述

**Solovay-Kitaev 定理**保证任何单量子比特门都可以使用有限通用门集高效近似：

> <strong>定理（Solovay-Kitaev）</strong>：设 $\mathcal{G}$ 是 $SU(2)$ 中生成稠密子群的有限门集。那么对于任何 $U \in SU(2)$ 和任何 $\epsilon > 0$，存在一个由 $\mathcal{G}$ 中门组成的线路 $C$，使得 $|U - C| \leq \epsilon$，且 $C$ 的长度为 $O(\log^c(1/\epsilon))$，其中 $c \approx 3.97$。

### 近似界限

该定理意味着以精度 $\epsilon$ 近似幺正操作所需的门数按**多项式对数**尺度增长：

$$\text{门数} = O\left(\log^{3.97}\left(\frac{1}{\epsilon}\right)\right)$$

对于 Clifford+T 的特定情况：

$$\text{T 计数} = O\left(\log\left(\frac{1}{\epsilon}\right)\right) \quad \text{（使用最优合成）}$$

这比朴素网格搜索高效得多，后者需要 $O(1/\epsilon)$ 个门。

### 实际意义

1. **无精度损失**：我们可以仅以多项式开销就指数级精度近似任何门
2. **Clifford+T 编译**：T 门是唯一需要的非 Clifford 门；开销按 $O(\log(1/\epsilon))$ 缩放
3. **门集之间的权衡**：更丰富的门集（例如包含中等精度旋转门）可以减少近似开销

### Solovay-Kitaev 算法

SK 算法递归地构造近似：

```
SK(U, n):
    if n == 0:
        return U 的最佳网格近似
    else:
        U_prev = SK(U, n-1)
        Δ = U · U_prev†  (误差幺正)
        分解 Δ = V · W (群换位子)
        V_approx = SK(V, n-1)
        W_approx = SK(W, n-1)
        return U_prev · V_approx · W_approx · V_approx† · W_approx†
```

每次递归将近似误差减少一个常数因子。

---

## 总结：pyqpanda3 中的门分类

```mermaid
graph TD
    All["所有 pyqpanda3 门"] --> SQ["单量子比特门"]
    All --> TQ["双量子比特门"]
    All --> MQ["多量子比特门 / 特殊门"]

    SQ --> Pauli["Pauli: I, X, Y, Z"]
    SQ --> Had["Hadamard: H"]
    SQ --> Phase["相位: S, T, P, S†, X1, Y1, Z1"]
    SQ --> Rot["旋转: RX, RY, RZ, RPHI"]
    SQ --> Gen["通用: U1, U2, U3, U4"]

    TQ --> Ctrl["受控: CNOT, CZ, CU"]
    TQ --> CRL["受控旋转: CP, CRX, CRY, CRZ"]
    TQ --> Swp["SWAP 系列: SWAP, iSWAP, SQiSWAP"]
    TQ --> Para["参数化: RXX, RYY, RZZ, RZX"]

    MQ --> Toff["Toffoli (CCX)"]
    MQ --> MSg["MS (Molmer-Sorensen)"]
    MQ --> Ora["ORACLE"]
    MQ --> Bar["BARRIER, IDLE, ECHO"]

    Pauli --> Cliff["Clifford (第 2 层)"]
    Had --> Cliff
    Phase --> Cliff
    Ctrl --> Cliff

    Gen --> Univ["通用 (第 3 层+)"]
    Rot --> Univ
    Para --> Univ
    Toff --> Univ

    style Cliff fill:#e3f2fd,stroke:#1565c0
    style Univ fill:#fff3e0,stroke:#e65100
```

---

## 另请参阅

- [门 API 参考](../api/core/gates.md) — 所有门函数的完整 API 文档
- [GateType 枚举](../api/core/enums.md) — pyqpanda3 中所有门类型的枚举
- [变分门 API](../api/core/variational-gate.md) — VQA 的参数化门变体
- [噪声模型理论](noise-model-theory.md) — 噪声如何影响门操作
- [转译理论](transpilation-theory.md) — 门分解和线路优化
- [门分类图](../diagrams/gate-taxonomy.svg) — 所有门的可视化分类
