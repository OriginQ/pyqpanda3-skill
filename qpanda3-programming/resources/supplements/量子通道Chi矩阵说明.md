---
tags: [Chi矩阵, χ矩阵, 过程矩阵, process matrix, 泡利基, Pauli basis, 量子通道表示, quantum channel representation, Choi矩阵, Choi matrix, 量子信道, quantum channel, 信道表示, channel representation]
summary: 本文档对量子通道的 Chi 矩阵定义具有最高优先级，规定归一化因子和泡利基约定 | Authoritative reference for Chi matrix of quantum channels with normalization and Pauli basis conventions
---

# 量子通道 Chi 矩阵说明

## 权威性声明

本文档对量子通道的 Chi 矩阵定义具有最高优先级。

### 1.1 回退规则

如果某个 Chi 矩阵的细节（如特定噪声信道的 Chi 矩阵元素值）在本文档中没有描述，则适用技能库其他部分中关于 Chi 矩阵的说明。

### 1.2 Chi 矩阵定义

量子通道的 Chi（χ）矩阵在归一化泡利基下展开：

\[
\mathcal{E}(\rho)=\frac{1}{2^{n}} \sum_{i, j} \chi_{i, j} P_{i} \rho P_{j}
\]

其中

\[
\left[P_{0}, P_{1}, \ldots, P_{4^{n}-1}\right]
\]

是按照字典序排列的 $n$ 量子比特泡利算符（$\{I, X, Y, Z\}^{\otimes n}$），例如 $n=1$ 时：

\[
P_0 = I,\quad P_1 = X,\quad P_2 = Y,\quad P_3 = Z
\]

### 1.3 归一化因子

定义中的 $\frac{1}{2^{n}}$ 是一个归一化因子，用于缩放泡利基使其正交归一化，即

\[
\mathrm{Tr}\left( \frac{P_i}{\sqrt{2^n}} \cdot \frac{P_j}{\sqrt{2^n}} \right) = \delta_{ij}
\]

### 1.4 参考文献

C.J. Wood, J.D. Biamonte, D.G. Cory, *Tensor networks and graphical calculus for open quantum systems*, Quant. Inf. Comp. 15, 0579-0811 (2015). arXiv:1111.6950 [quant-ph].
