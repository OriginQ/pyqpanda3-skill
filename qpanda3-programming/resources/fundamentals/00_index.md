# 量子计算基础理论与入门 — 索引

## 如何使用本目录

本目录提供 pyqpanda3 基础教程与理论专题的模块化文档。按用户问题主题选择加载对应文件。

### 教程文档（按学习顺序编号）

| 主题 | 文件 | 何时使用 |
|------|------|----------|
| 入门指南 | `01_getting_started.md` | 安装 pyqpanda3、验证环境、编写第一个量子程序 |
| 量子计算基础 | `02_quantum_basics.md` | 量子比特、叠加、纠缠、测量等基础概念 |
| 量子线路构建 | `03_circuit_construction.md` | 用 QCircuit/QProg 构建线路、施加量子门 |
| 模拟 | `04_simulation.md` | CPUQVM 等模拟器后端、运行线路与测量结果 |
| 噪声模拟 | `05_noise_simulation.md` | 噪声模型构建、含噪仿真 |
| 动态线路 | `06_dynamic_circuits.md` | qif/qwhile 控制流、测量反馈 |
| 变分量子线路 | `07_variational_circuits.md` | VQC、参数化线路与优化器 |
| 哈密顿量与 Pauli 算子 | `08_hamiltonian.md` | PauliOperator、期望值计算、VQE 基础 |
| 量子信息 | `09_quantum_information.md` | 态矢量、密度矩阵、保真度等量子态分析 |
| 可视化 | `10_visualization.md` | 线路绘制与量子态可视化 |
| 量子线路编译 | `11_transpilation.md` | Transpiler、门分解、拓扑适配 |
| 量子态制备 | `12_state_preparation.md` | 初态与特定量子态的制备 |

### 理论专题

| 主题 | 文件 | 何时使用 |
|------|------|----------|
| 量子门理论 | `quantum-gate-theory.md` | 量子门的数学表示、酉矩阵、常见门族 |
| 噪声模型理论 | `noise-model-theory.md` | 噪声信道的数学框架与退相干模型 |
| 量子信息理论 | `quantum-information-theory.md` | 量子态、信道与信息度量的理论背景 |
| 线路编译理论 | `transpilation-theory.md` | 编译代价模型、路由与调度理论 |
| 变分量子算法 | `variational-algorithms.md` | VQE/QAOA 等变分算法原理与线路结构 |

## 按问题类型快速导航

- "怎么安装 pyqpanda3 / 跑第一个程序？" → `01_getting_started.md`
- "量子比特、叠加态是什么？" → `02_quantum_basics.md`
- "怎么构建量子线路、施加量子门？" → `03_circuit_construction.md`
- "怎么运行模拟、获取测量结果？" → `04_simulation.md`
- "怎么加噪声做含噪仿真？" → `05_noise_simulation.md`
- "qif / qwhile 测量反馈怎么写？" → `06_dynamic_circuits.md`
- "怎么计算期望值 / 用哈密顿量？" → `08_hamiltonian.md`
- "态矢量、密度矩阵、保真度怎么算？" → `09_quantum_information.md`
- "怎么编译/转译线路到目标门集？" → `11_transpilation.md`
- "VQE / QAOA 的原理是什么？" → `variational-algorithms.md`
