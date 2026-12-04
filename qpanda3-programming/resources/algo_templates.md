# 实用指南

使用 pyqpanda3 实现特定量子算法和任务的实用指南。每篇指南遵循 **问题 -> 方案 -> 代码 -> 解析** 的结构。

## 算法

| 指南 | 描述 |
|------|------|
| [Bell态制备](algorithms/bell-state.md) | 创建并验证 Bell (EPR) 态 |
| [GHZ态制备](algorithms/ghz-state.md) | 创建 Greenberger-Horne-Zeilinger 态 |
| [量子隐形传态](algorithms/quantum-teleportation.md) | 利用纠缠传态量子态 |
| [Deutsch-Jozsa算法](algorithms/deutsch-jozsa.md) | 判定函数是恒定的还是平衡的 |
| [Grover搜索算法](algorithms/grover-search.md) | 具有二次加速的非结构化搜索 |
| [VQE教程](algorithms/vqe-tutorial.md) | 变分量子本征求解器(VQE)用于寻找基态能量 |
| [QAOA教程](algorithms/qaoa-tutorial.md) | 量子近似优化算法(QAOA)用于组合优化问题 |

## 高级主题

| 指南 | 描述 |
|------|------|
| [量子体积基准测试](algorithms/quantum-volume-benchmark.md) | 使用量子体积(Quantum Volume)衡量量子计算机性能 |
| [噪声表征](algorithms/noise-characterization.md) | 表征和分析量子系统中的噪声 |
| [自定义量子门](algorithms/custom-gate.md) | 创建自定义量子门（Oracle、矩阵门） |
| [IR转换](algorithms/ir-conversion.md) | 在 OriginIR、QASM 和 QProg 表示之间转换 |
