# API Reference

PyQPanda3 框架的完整 API 参考文档导航。

---

## API 文档导航

详细 API 文档按模块组织在 `api/` 目录中。

### Core 核心模块

| 文档 | 说明 | 内容 |
|------|------|------|
| [Gates 量子门](api/core/gates.md) | 单量子比特门、双量子比特门、多量子比特门 | H, X, Y, Z, CNOT, CZ, SWAP, RX, RY, RZ, RXX-RZX, TOFFOLI, MS 等 37+ 门 |
| [Circuit 量子线路](api/core/circuit.md) | 量子程序与线路构建 | Qubit, CBit, QGate, QCircuit, QProg, draw_qprog |
| [Simulator 模拟器](api/core/simulator.md) | 量子模拟器后端 | CPUQVM, GPUQVM, DensityMatrixSimulator, PartialAmplitudeQVM, SingleAmplitudeQVM, Stabilizer, MPSQVM, SparseHeisenbergSimulator |
| [Measurement 测量](api/core/measurement.md) | 测量操作与结果 | measure, MeasureNode, QResult, StabilizerResult |
| [Dynamic Circuit 动态线路](api/core/dynamic-circuit.md) | 控制流操作 | QIF 条件语句, QWHILE 循环语句 |
| [Encode 编码](api/core/encode.md) | 数据到量子态编码 | amplitude_encode, angle_encode, iqp_encode 等 14 种编码方法 |
| [DAG 有向无环图](api/core/dag.md) | 线路的 DAG 表示 | DAGNode, DAGQCircuit |
| [Noise 噪声](api/core/noise.md) | 噪声模型 | NoiseModel, QuantumError, pauli_error, depolarizing_error 等 |
| [Variational Gate 变分门](api/core/variational-gate.md) | 参数化量子门 | VQGate, 参数化 RX/RY/RZ/CU 等 |
| [Expectation 期望值](api/core/expectation.md) | 期望值计算 | expval_hamiltonian, expval_pauli_operator |
| [Random Circuit 随机线路](api/core/random-circuit.md) | 随机线路生成 | random_qcircuit, QV, direct_twirl |
| [Enums 枚举类型](api/core/enums.md) | 核心枚举 | GateType, OpType, PIC_TYPE, set_print_options |

> **注意：** `GPUQVM` 仅存在于使用 CUDA 编译（`USE_CUDA` 标志）的 pyqpanda3 版本中；当前 CPU 构建中其为 `None`，开发调试请用 `CPUQVM`。

### Hamiltonian 哈密顿量模块

| 文档 | 说明 | 内容 |
|------|------|------|
| [Hamiltonian 哈密顿量](api/hamiltonian/hamiltonian.md) | 哈密顿量构造与运算 | 9 种构造方法, 算术运算 |
| [PauliOperator 泡利算符](api/hamiltonian/pauli-operator.md) | 多项泡利算符 | 7 种构造方法, 算术运算, to_qcircuits |
| [PauliTerm 泡利项](api/hamiltonian/pauli-term.md) | 单项泡利算符 | coef, to_qcircuit, paulis |
| [PauliWithQbit 量子比特泡利](api/hamiltonian/pauli-with-qbit.md) | 量子比特绑定的泡利矩阵 | qbit, is_X/Y/Z, to_qgate |

### QCloud 量子云服务

| 文档 | 说明 | 内容 |
|------|------|------|
| [Service 云服务](api/qcloud/service.md) | 云服务入口 | QCloudService, QCloudBackend, QCloudOptions, ChipInfo, SingleQubitInfo, DoubleQubitsInfo |
| [Result 结果](api/qcloud/result.md) | 任务结果获取 | get_probs, get_counts, get_amplitudes, get_state_fidelity |
| [Job 任务](api/qcloud/job.md) | 任务管理 | job_id, status, query, result |
| [Noise Model 噪声模型](api/qcloud/noise-model.md) | 云端噪声配置 | QCloudNoiseModel |
| [Enums 枚举](api/qcloud/enums.md) | 云服务枚举 | JobStatus, DataFormat, DataBase, NOISE_MODEL |

### Pilot Service QPilotOS 服务

| 文档 | 说明 | 内容 |
|------|------|------|
| [Service 服务](api/pilot_service/service.md) | QPilotOS 服务 | QPilotServiceBase, 30+ 方法 |
| [Error Codes 错误码](api/pilot_service/error-codes.md) | 错误码枚举 | 35+ 错误码 |
| [Noise Params 噪声参数](api/pilot_service/noise-params.md) | 噪声参数 | PilotNoiseParams |

### Quantum Info 量子信息

| 文档 | 说明 | 内容 |
|------|------|------|
| [State Vector 态矢量](api/quantum_info/state-vector.md) | 纯量子态 | normalize, inner_product, tensor_product, measure |
| [Density Matrix 密度矩阵](api/quantum_info/density-matrix.md) | 混合量子态 | is_valid, is_hermitian, von_neumann_entropy |
| [Quantum Channel 量子信道](api/quantum_info/quantum-channel.md) | 量子信道表示 | Kraus, Chi, Choi, SuperOp, PTM |
| [Matrix 矩阵](api/quantum_info/matrix.md) | 复数矩阵 | transpose, hermitian_conjugate, L2 |
| [Unitary 酉算符](api/quantum_info/unitary.md) | 酉算符 | 从 QCircuit 提取 |
| [Analysis 分析](api/quantum_info/analysis.md) | 距离度量与保真度 | hellinger_distance, hellinger_fidelity, KL_divergence, state_fidelity |

### VQCircuit 变分量子线路

| 文档 | 说明 | 内容 |
|------|------|------|
| [VQCircuit 变分线路](api/vqcircuit/vqcircuit.md) | 变分量子线路 | __call__, get_gradients, get_gradients_and_expectation |
| [Parameter 参数](api/vqcircuit/parameter.md) | 参数系统 | Parameter, ParamExpression |
| [Gradient 梯度](api/vqcircuit/gradient.md) | 梯度结果 | ResGradients, ResGradientsAndExpectation |
| [Diff Method 求导方法](api/vqcircuit/diff-method.md) | 微分方法 | ADJOINT_DIFF |

### Transpilation 转译

| 文档 | 说明 | 内容 |
|------|------|------|
| [Transpiler 转译器](api/transpilation/transpiler.md) | 线路转译 | Transpiler, LayoutMethod, RoutingMethod, TranspilationOptions, TranspilationExecutionConfig, TranspilationResult, transpilation_metrics |
| [Decompose 分解](api/transpilation/decompose.md) | 门分解 | decompose (QProg, QCircuit, matrix) |
| [Topology 拓扑](api/transpilation/topology.md) | 芯片拓扑 | generate_topology (LINEAR, RING) |

### Intermediate Compiler 中间编译器

| 文档 | 说明 | 内容 |
|------|------|------|
| [OriginIR](api/intermediate_compiler/originir.md) | OriginIR 格式转换 | convert_originir_string/file_to_qprog, convert_qprog_to_originir |
| [QASM](api/intermediate_compiler/qasm.md) | OpenQASM 格式转换 | convert_qasm_string/file_to_qprog, convert_qprog_to_qasm |

### Visualization 可视化

| 文档 | 说明 | 内容 |
|------|------|------|
| [Bloch Sphere 布洛赫球](api/visualization/bloch.md) | 布洛赫球可视化 | plot_bloch, plot_bloch_vector, plot_bloch_multivector |
| [State 状态](api/visualization/state.md) | 量子态可视化 | plot_state, plot_state_city, plot_density_matrix |
| [Circuit 线路](api/visualization/circuit.md) | 线路绘制 | circuit_summary, draw, draw_qprog_text, draw_qprog_latex, MatplotlibDrawer, circuit_layer, get_circuit_info |
| [Probability 概率](api/visualization/probability.md) | 概率分布图 | plot_probabilities, draw_probability, draw_probability_dict, draw_probability_map |
| [Time Scheduling 时间调度](api/visualization/time-scheduling.md) | 指令时间调度可视化 | InstructionScheduleItem, parse_instruction_schedule, draw_time_scheduling |

### Utils 工具

| 文档 | 说明 | 内容 |
|------|------|------|
| [OriginBIS](api/utils/originbis.md) | 二进制序列化 | convert_qprog_to/from_originbis, convert_vqcircuit_to/from_originbis |
| [Protocol](api/utils/protocol.md) | 通信协议 | CommProtocolConfig, comm_protocol_encode/decode |

### Profiling 性能分析

| 文档 | 说明 | 内容 |
|------|------|------|
| [Profiling](api/profiling/index.md) | 线路性能分析 | draw_circuit_profile, draw_circuit_DAG, draw_circuit_features, QCircuitFeatures |

### Skill 专属文件

| 文档 | 说明 | 内容 |
|------|------|------|
| [Algorithm Utils](api/algorithm_utils.md) | 量子算法工具函数 | QAOA, Grover, QSVM, QKmeans, QPCA, QmRMR, QARM, QSVD |
| [Plugin Utils](api/plugin_utils.md) | 插件系统工具 | hadamard_circuit, measure_all, apply_QGate, parse_quantum_result_dict |

---

## Quick Start

### 1. Create Basic Circuit

```python
from pyqpanda3.core import *

prog = QProg(3)
prog << H(0)
prog << CNOT(0, 1)
prog.append(measure([0, 1, 2], [0, 1, 2]))

machine = CPUQVM()
machine.run(prog, 1000)
result = machine.result().get_counts()
print(f"Measurement results: {result}")
```

### 2. Use Cloud Platform

```python
from pyqpanda3.qcloud import QCloudService

service = QCloudService(api_key="your_api_key")
backend = service.backend("full_amplitude")
job = backend.run(prog, 1000)
result = job.result()
```

### 3. Variational Quantum Algorithms

```python
from pyqpanda3.vqcircuit import VQCircuit, DiffMethod
from pyqpanda3.core import RX
from pyqpanda3.hamiltonian import Hamiltonian

ham = Hamiltonian({'Z0 Z1': 1.0})  # dict 构造为 0.4.1 可用形式
vqc = VQCircuit()
vqc.set_Param([2])  # 声明 2 个变分参数
vqc << RX(0, vqc.Param([0]))  # 变分线路：theta0
vqc << RX(1, vqc.Param([1]))  # 变分线路：theta1
params = [0.1, 0.2]  # 示例参数（实际使用中由经典优化器维护的参数矢量）
result = vqc.get_gradients_and_expectation(
    params=params,
    observable=ham,
    diff_method=DiffMethod.ADJOINT_DIFF
)
```

---

## Documentation Structure

```
resources/
├── api_reference.md              # This document (navigation index)
└── api/                          # Detailed API documentation directory
    ├── index.md                  # Module index
    ├── core/                     # Core quantum computing
    │   ├── gates.md              # Quantum gates (37+)
    │   ├── circuit.md            # QProg, QCircuit, QGate
    │   ├── simulator.md          # CPUQVM, GPUQVM, etc.
    │   ├── measurement.md        # Measurement operations
    │   ├── dynamic-circuit.md    # QIF, QWHILE
    │   ├── encode.md             # Data encoding (14 methods)
    │   ├── dag.md                # DAG representation
    │   ├── noise.md              # Noise models
    │   ├── variational-gate.md   # Parametric gates
    │   ├── expectation.md        # Expectation values
    │   ├── random-circuit.md     # Random circuit generation
    │   └── enums.md              # Core enumerations
    ├── hamiltonian/              # Hamiltonian module
    ├── qcloud/                   # Quantum cloud service
    ├── pilot_service/            # QPilotOS service
    ├── quantum_info/             # Quantum information
    ├── vqcircuit/                # Variational circuits
    ├── transpilation/            # Circuit transpilation
    ├── intermediate_compiler/    # IR conversion
    ├── visualization/            # Visualization tools
    ├── utils/                    # Utilities
    ├── profiling/                # Performance profiling
    ├── algorithm_utils.md        # Algorithm tools (skill-specific)
    └── plugin_utils.md           # Plugin tools (skill-specific)
```

---

## Version Information

- **Document Version**: 4.0
- **Last Updated**: July 2026
- **Source**: Synced from frontend-docs main branch
- **Maintainer**: Quantum Programming Skill Team
