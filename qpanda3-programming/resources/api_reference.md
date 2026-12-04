# API 参考

pyqpanda3 所有模块的完整 API 文档。

## 模块

| 模块 | 说明 | 关键类 |
|--------|-------------|-------------|
| [core](api/core/index.md) | 量子门、模拟器（8 后端/0.5.0 精度与能力）、线路、噪声、编码 | QProg, CPUQVM, NoiseModel, simulator_capabilities |
| [hamiltonian](api/hamiltonian/index.md) | 泡利算符与哈密顿量 | PauliOperator, PauliTerm, PauliWithQbit, Hamiltonian |
| [intermediate_compiler](api/intermediate_compiler/index.md) | OriginIR 与 QASM 转换 | convert 函数 |
| [profiling](api/profiling/index.md) | 线路性能分析 | profiling 函数 |
| [quantum_info](api/quantum_info/index.md) | 量子态、量子信道与分析 | StateVector, DensityMatrix |
| [transpilation](api/transpilation/index.md) | 线路转译与门分解 | Transpiler |
| [utils](api/utils/index.md) | 协议序列化与工具 | CommProtocolConfig |
| [visualization](api/visualization/index.md) | 可视化工具 | plot 函数 |
| [vqcircuit](api/vqcircuit/index.md) | 变分量子线路与梯度 | VQCircuit, Parameter |

> **版本提示**：`precision`、`simulator_capabilities()`、`core.simd`、`current_state()`、`density_matrix_native()`、MPS/单振幅 `stats()`、`RESET`、`Oracle(check_unitary)`、`expval(init_state)` 为 pyqpanda3 0.5.0 新增；`GPUQVM.init_state`、`random_qprog` 以及 `random_qcircuit` / `random_qprog` 的 topology 重载从 0.5.1 起可用。各条目的最早支持版本见对应页面的“适用版本”标注。
