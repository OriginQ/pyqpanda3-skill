# API 参考

pyqpanda3 所有模块的完整 API 文档。

## 模块

| 模块 | 说明 | 关键类 |
|--------|-------------|-------------|
| [core](core/index.md) | 量子门、模拟器、线路、噪声、编码 | QProg, CPUQVM, NoiseModel |
| [hamiltonian](hamiltonian/index.md) | 泡利算符与哈密顿量构造 | PauliOperator, Hamiltonian |
| [quantum_info](quantum_info/index.md) | 量子态、量子信道与分析 | StateVector, DensityMatrix |
| [vqcircuit](vqcircuit/index.md) | 变分量子线路与梯度 | VQCircuit, Parameter |
| [transpilation](transpilation/index.md) | 线路转译与门分解 | Transpiler |
| [intermediate_compiler](intermediate_compiler/index.md) | OriginIR 与 QASM 转换 | convert 函数 |
| [utils](utils/index.md) | 协议序列化与工具 | CommProtocolConfig |
| [qcloud](qcloud/index.md) | 量子云服务 | QCloudService, QCloudJob |
| [pilot_service](pilot_service/index.md) | QPilot OS 服务集成 | QPilotService |
| [visualization](visualization/index.md) | 可视化工具 | plot 函数 |
| [profiling](profiling/index.md) | 线路性能分析 | profiling 函数 |
