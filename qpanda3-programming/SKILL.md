---
name: qpanda3-programming
description: 'Use when user asks about pyqpanda3 programming, writing quantum code with pyqpanda3, quantum computing programming (量子计算编程), pyqpanda3开发/编程/使用, quantum circuit development, migrating legacy pyqpanda to pyqpanda3, debugging quantum circuits, using QCloud/QCloudService for cloud or real-QPU tasks, implementing quantum machine learning (QSVM, QKmeans, QPCA), working with variational algorithms (QAOA, VQE), or quantum computing concepts (量子, 量子比特, 量子态, 量子算法, 量子门, 量子线路, 叠加态, 纠缠, 量子测量, 量子纠错, 哈密顿量). Triggers on: 量子编程, pyqpanda3, 量子代码, 量子电路, 量子模拟, quantum programming, quantum code, quantum circuit, quantum simulation, QCloud, QCloudService, 本源量子云, 真机, MCP.'
version: 1.3.0
license: Apache License 2.0
---

This skill is the **pyqpanda3 quantum programming skill**, helping users write, migrate, and debug quantum code, and implement quantum algorithms such as QAOA, VQE, QSVM, etc. Users simply describe the quantum computing task they want to perform, and it provides runnable code and solutions.

> **版本对应**：本技能库 **1.3.0** 对应 **pyqpanda3 >= 0.5.0**（技能库版本号采用独立语义化版本，兼容基线详见使用说明 README.md 的 Release History）。0.5.0 新增接口（precision、simulator_capabilities、simd、current_state、density_matrix_native、MPS/单振幅 stats、RESET 等）请按 Required Supplement Loading 加载对应补充说明；`GPUQVM.init_state`、`random_qprog` 以及随机线路的 topology 重载从 0.5.1 起可用。0.4.x 内容仅作迁移/历史参考。

> **版本形态 / Extension**: 基础版只包含 `resources/`；qcloud 版追加 `resources_qcloud/`，覆盖 pyqpanda3 0.5.0/0.5.1，当前以 0.5.1 为运行时验证基准。真机请求必须先按 `VARIANT_GUIDE.md` 选择 MCP 或 QCloud，默认使用 MCP。

> **版本适用性标注（必须遵守）**：每条知识/接口均标注最早支持的 pyqpanda3 版本——
> - `pyqpanda3 >= 0.4.0`：0.4.x 已有接口（迁移/历史参考）；
> - `pyqpanda3 >= 0.5.0`：0.5.0 新增/变更（precision、capabilities、RESET、current_state 等）；
> - `pyqpanda3 >= 0.5.1`：`GPUQVM.init_state`、`random_qprog`、`random_qcircuit` / `random_qprog` 的 topology 重载。
> 回答用户时先看版本标注，判断该知识是否适用于用户环境。

> **文件编码 / File Encoding**: 本技能库所有文本文件均为 UTF-8 编码（无 BOM）；zip 包内文件名以 UTF-8（EFS 标志位）存储，请一律按 UTF-8 读写。All text files in this skill are UTF-8 encoded (no BOM) — always read/write them as UTF-8.

> **工具输出通道协议（channel/1，必须遵守）**：面向 AI 的工具输出不以 stdout/stderr 承载业务数据。`search.py`（CLI）把检索结果写入 UTF-8 文件，并在 stdout 输出一行 ASCII 控制 JSON（含 `result_file`）；读取方先解析控制行，再按 UTF-8 读取文件并解析 JSON。`mcp_client.py` 仅提供 Python API（无 CLI），调用方须用 `skill_channel.emit_result()` 写 UTF-8 文件。stdout/stderr 只允许 ASCII 控制字符串，禁止把业务数据（含中文）直接 print 到终端。详见 `resources/supplements/量子真机使用引导.md`。

> **示例代码执行（OS stdio，必须遵守）**：文档示例被复制到宿主脚本执行时，`print` 输出走**操作系统 stdout**，不属于 channel/1 的文件通道。执行前必须检查目标环境的 stdout/文件编码；若示例输出含目标编码不可编码的字符（典型：Windows 默认 cp936 下的 `⟨`(U+27E8)/`⟩`(U+27E9)，见 `resources/fundamentals/02_quantum_basics.md`、`04_simulation.md`），不得直接照抄运行，须自行转换：优先把输出改为 ASCII（如 `|0>`、`<H>`），或使用 UTF-8 模式（`python -X utf8` / `PYTHONUTF8=1` / `PYTHONIOENCODING=utf-8`），或重定向到文件后按 UTF-8 读取。技能库内容本身按 UTF-8 读写，不以 GBK 存取。

## Core Principles

1. **Framework Version**: Use **pyqpanda3** syntax (requires **pyqpanda3 >= 0.5.0**; 0.5.0 adds precision/simulator_capabilities/simd/current_state/density_matrix_native/MPS stats/RESET; `GPUQVM.init_state`, `random_qprog`, and random-circuit topology overloads are 0.5.1-only; 0.4.x docs are migration/historical references). Do NOT use legacy `pyqpanda`.
2. **Simulation Priority**:
   - `CPUQVM()` for development/debugging (<= 20 qubits)
   - `GPUQVM()` for medium-scale simulations (15-25 qubits)
   - Use integer indices for qubits (e.g., `H(0)`), not objects
3. **Circuit Hygiene**: Prefer shallow circuits.
4. **Real-Hardware Channel Selection**: For every real-device, QPU, or quantum-cloud request, load `VARIANT_GUIDE.md` first. Default to MCP; use QCloud when explicitly requested or when the core quantum program must be delivered as persistent project code.

## Required Supplement Loading

When the user's question explicitly or implicitly involves the topics below, you **MUST** additionally load the corresponding supplement file alongside the Step 1 intent resources. / 当用户问题明确或隐含涉及以下主题时，**必须**（MUST）在加载 Step 1 意图资源的**同时**额外加载对应的 supplement 文件：

| Trigger Keywords (CN / EN) | Supplement to Load |
|---|---|
| 变分线路、variational circuit、VQCircuit、QProg 变分线路构建、QProg variational circuit、函数方式 vs 类对象方式、function vs object based、变分线路梯度计算、variational gradient、参数化线路两种方式对比、parameterized circuit comparison、变分线路选择建议、变分门参数传递方式 | `resources/supplements/变分线路两种构建方式对比.md` |
| 真机、real device、QPU、量子云、quantum cloud、本源量子云、真实设备、physical device、远端执行、remote execution、量子计算机上运行、run on quantum computer、芯片后端、chip backend、真机提交通道、real-hardware channel | `VARIANT_GUIDE.md` |
| qpanda3_runtime_mcp、MCP 提交任务、MCP task submission、使用 MCP 运行、run via MCP、MCP 查询设备、MCP device discovery | `resources/supplements/量子真机使用引导.md` |
| QCloudService、QCloudBackend、QCloudJob、QCloudResult、QCloudOptions、QCloudNoiseModel、ChipInfo、QCloud、qcloud SDK、云后端、云任务、云端结果 | `resources_qcloud/api/qcloud/index.md`；随后 MUST 按主题加载 `resources_qcloud/api/qcloud/service.md`、`resources_qcloud/api/qcloud/job.md`、`resources_qcloud/api/qcloud/result.md`、`resources_qcloud/api/qcloud/noise-model.md` 或 `resources_qcloud/api/qcloud/version-differences.md` |
| 设备 ID、device ID、device_id、量子设备名、quantum device name、查询可用设备、list available devices、芯片后端名称、backend name、示例设备是否真实可用、example device real or not | `resources/supplements/量子设备id说明.md` |
| 控制比特、目标比特、control qubit、target qubit、QGate 内部方法、qubits、gate_type、获取控制比特、获取目标比特、control_qubits 不可用 | `resources/supplements/控制比特与目标比特说明.md` |
| 量子线路打印、print prog、draw_qprog、prog.draw、draw('text')、终端显示线路、线路可视化、circuit printing、print QProg、展示量子线路、线路结构图 | `resources/supplements/量子线路打印说明.md` |
| 酉矩阵、unitary matrix、量子门矩阵、gate matrix、ISWAP、矩阵表示、matrix representation、量子门酉矩阵、门矩阵正确性、gate matrix correctness、block representation、模板匹配：**仅当问题涉及门的矩阵/酉矩阵表示本身时触发**（如求门矩阵、核对矩阵正确性、比特序与矩阵排布）；用户仅泛泛使用某门名而与矩阵无关时不应触发。触发格式为 `{门名}门` / `{门名}量子门` / `{门名}逻辑门` / `{gate_name} gate` / `{gate_name} quantum gate` / `{gate_name} logic gate`（且语境指向矩阵表示），门名包括但不限于 H、X、Y、Z、I、S、T、X1、Y1、Z1、P、RX、RY、RZ、RPHI、U1、U2、U3、U4、CNOT、CX、CZ、CP、CR、CRX、CRY、CRZ、SWAP、ISWAP、SQISWAP、CU、RXX、RYY、RZZ、RZX、TOFFOLI、MS、BARRIER、Oracle 等；示例：CNOT门的矩阵是什么、TOFFOLI gate matrix、H门酉矩阵核对 | `resources/supplements/量子门酉矩阵说明.md` |
| GPUQVM、GPU 模拟器、GPU simulation、shots 参数传参、`qvm.run` 调用、GPUQVM.run、GPUQVM 兼容性、GPUQVM compatibility、位置传参、关键字传参报错、CUDA 报错、GPU 不可用降级、CUDA driver insufficient | `resources/supplements/GPUQVM兼容性说明.md` |
| 模拟器精度、precision、float32、float64、simulator_capabilities、SIMD 诊断、current_state、density_matrix_native、MPS stats、SingleAmplitude stats、RESET、0.5.0 新接口、initial state 指定初态 | `resources/supplements/0.5.0-精度与能力.md` |
| PartialAmplitudeQVM、部分振幅模拟器、partial amplitude、get_state_vector、获取振幅、部分振幅、指定基态振幅、partial amplitude simulation | `resources/supplements/部分振幅模拟器PartialAmplitudeQVM说明.md` |
| Chi矩阵、χ矩阵、过程矩阵、Chi matrix、process matrix、Pauli basis、泡利基、量子通道Chi表示、quantum channel Chi representation、Chi/Choi矩阵转换、Chi/Choi conversion、Chi/Choi matrix、Chi/Choi representation | `resources/supplements/量子通道Chi矩阵说明.md` |
| 量子测量、measure、measurement、MeasureNode、测量操作、measure_all（不存在）、测量节点、添加测量、向量子线路添加测量、QProg 测量、measure qubit、get_measure_qubits_cbits、测量映射、run(prog, 0)、shots=0、counts 为空 | `resources/supplements/量子测量操作说明.md` |
| 动态线路、dynamic circuit、qif、qwhile、qelseif、then、qendif、qelse、loop、条件分支、循环、量子动态线路、条件执行、conditional execution、while loop、QIf、QWhile | `resources/supplements/量子动态线路说明.md` |
| 转译、transpile、Transpiler、basic_gates、线路转译、门分解、拓扑映射、chip topology、受控旋转门替代、CRX/CRY/CRZ 不支持、generate_topology、空拓扑、Unknown topology type | `resources/supplements/量子线路转译说明.md` |
| 哈密顿量内部类、PauliTerm、PauliWithQbit、泡利项、泡利内部类、hamiltonian internal class、PauliOperator 数据读取、terms()、paulis()、泡利数据导出 | `resources/supplements/量子哈密顿量补充说明.md` |
| 噪声模型形参名、NoiseModel 形参名、noise_model 参数、model noise_model 区别、参数名不一致、意外的关键字参数、`unexpected keyword argument 'model'`、`unexpected keyword argument 'noise_model'`、`'model'` 参数名、`'noise_model'` 参数名 | `resources/supplements/噪声模型形参名说明.md` |
| 量子态、态矢量、密度矩阵、StateVector、DensityMatrix、维度匹配、dimension mismatch、演化量子线路、evolve quantum circuit、使用量子信息模块的组件演化量子线路、量子信息模块、量子线路演化、量子比特数维度对应、qubit count dimension、StateVector evolve、DensityMatrix evolve、量子信息模块演化、线路维度不匹配、dimension not match、量子比特索引与系统比特数不匹配、I门追加指定量子比特数量、构造参数传入量子比特数量、QCircuit 构造参数 m、RuntimeError StateVector update_by_evolve、量子信息模块 quantum_info | `resources/supplements/量子信息模块量子态补充说明.md` |
| KL散度、KL_divergence、KL divergence、概率分布、零值限制、数据剔除、概率和不为1、分布平滑、量子信息模块、analysis、距离度量、禁止零值、不归一化、分布平滑处理、smooth_distribution、非归一化分布、KL 散度计算错误、KL 散度异常 | `resources/supplements/KL散度使用限制说明.md` |
| MPSQVM、矩阵乘积态模拟器、MPS simulator、SingleAmplitudeQVM、单振幅模拟器、single amplitude、张量网络、tensor network、pmeasure_bin_index、pmeasure_dec_index、查询指定基态振幅、init_state、初始量子态、设置初态、CPUQVM.init_state、initial state、恢复默认初态 | `resources/supplements/新模拟器与初态设置说明.md` |
| SparseHeisenbergSimulator、sparse_heisenberg_expectation、SparseHeisenbergStats、稀疏海森堡、海森堡绘景、Heisenberg expectation、泡利哈密顿量期望值、期望值模拟、max_terms、truncation_norm、截断 | `resources/supplements/稀疏海森堡期望计算说明.md` |
| Karus、Kraus、噪声信道、error_karus、karus_matrices、自定义噪声信道、quantum channel noise、Karus 构造、噪声信道重映射 | `resources/supplements/量子噪声信道Karus说明.md` |
| to_instruction、instruction_to_qprog、原生指令、指令流、instruction JSON、指令导出、指令还原、qubit_offset、offset 关键字报错、unexpected keyword argument 'offset'、is_scheduling、compensate_pulse、instructions_to_qprogs（已移除）、creg 占位、CREG 1、Measure 占位 | `resources/supplements/原生指令导出与还原说明.md` |
| fidelity_layout、virtual_z、保真度布局、保真度感知转译、fidelity-aware transpilation、ChipBackend 保真度、single_gate_fidelity、readout_fidelity、double_gate_fidelity、gate_fidelity、light_sabre、LIGHT_SABRE、LightSABRE | `resources/supplements/保真度感知转译说明.md` |
| topology_aware_mps_encode、拓扑感知编码、拓扑感知MPS、拓扑感知MPS编码、零SWAP编码、topology-aware encoding、拓扑约束振幅编码 | `resources/supplements/拓扑感知MPS编码说明.md` |
| state_fidelity、量子态保真度、态保真度、state fidelity、Uhlmann、两态保真度、密度矩阵保真度、态矢量保真度 | `resources/supplements/量子态保真度说明.md` |
| comm_protocol_encode_originir_string、comm_protocol_encode_originir_file、OriginIR 协议编码、OriginIR 直通编码、协议二进制、originir 转协议、OriginIR 编码为协议流、CommProtocolConfig、unexpected keyword argument 'config'、CommProtocolConfig 属性赋值 | `resources/supplements/OriginIR协议直通编码说明.md` |

> 如果用户问题同时涉及多个主题，则加载所有匹配的 supplement 文件。
> Step 1 中原有意图路由表的资源**仍然需要正常加载**，supplement 是**额外补充**而非替代。

## Execution Workflow

### Step 1: Intent Analysis & Resource Loading

| User Intent | Resource to Read |
| :--- | :--- |
| **Basic Syntax** | `resources/api_reference.md` |
| **Gate Operations** | `resources/api/core/gates.md` |
| **Circuit Construction** | `resources/api/core/circuit.md`（QProg/QCircuit 主文档；进阶子主题另见 `resources/api/core/index.md` 下的 dag.md / encode.md / dynamic-circuit.md / random-circuit.md / measurement.md） |
| **Simulator Backends** | `resources/api/core/simulator.md` |
| **Hamiltonian** | `resources/api/hamiltonian/pauli-operator.md` |
| **Quantum Info** | `resources/api/quantum_info/state-vector.md` |
| **Variational Circuits** | `resources/api/vqcircuit/vqcircuit.md` |
| **Transpilation** | `resources/api/transpilation/transpiler.md` |
| **OriginIR/QASM** | `resources/api/intermediate_compiler/originir.md` |
| **Visualization** | `resources/api/visualization/index.md` |
| **Algorithm Implementation** | `resources/algo_templates.md` |
| **Fundamentals / Theory** | `resources/fundamentals/00_index.md` |
| **Migration / Upgrade** | `resources/migration_guide.md` |
| **True Hardware / MCP vs QCloud** | `VARIANT_GUIDE.md`（默认 MCP；显式 QCloud 或核心代码落盘时 QCloud） |
| **QCloud API** | `resources_qcloud/api/qcloud/index.md`（qcloud 版；先确认版本选择已采用 QCloud） |

### Step 2: Implementation Strategy

1. Check if using Legacy or Modern syntax
2. Draft code using patterns from `resources/algo_templates.md`

### Step 3: Validation

- [ ] `CPUQVM()` used without `.init()`?
- [ ] Qubits accessed via integers (e.g., `0, 1`)?
- [ ] `measure` used instead of `PMeasure`?
- [ ] Using `from pyqpanda3.core import *`?
- [ ] For real hardware, followed `VARIANT_GUIDE.md` before choosing MCP or QCloud?
- [ ] QCloud credentials come from environment variables and backend names are discovered at runtime?

## Quick Code Template

```python
from pyqpanda3.core import *

machine = CPUQVM()
prog = QProg(3)
circuit = QCircuit()
circuit << H(0) << CNOT(0, 1)
prog.append(circuit)
prog.append(measure([0, 1, 2], [0, 1, 2]))
machine.run(prog, 1000)
result = machine.result().get_counts()
```

## Critical Anti-Patterns

- Never mix `pyqpanda` and `pyqpanda3` imports
- Never use legacy functions: `init_quantum_machine()`, `qAlloc()`, `qFree()`, `PMeasure()`, `finalize_quantum_machine()`
- Never use `Var` class (does not exist in pyqpanda3; use parameter lists)
- Never hardcode API keys (use environment variables)
- Circuit depth < 100 layers for demos
- 技能库中的非 url 链接和索引禁止直接提供给用户，只能将实际的文本内容整合到给用户的回答内容中
- Never use `measure_all()` (does not exist in pyqpanda3; use `measure()` instead)
- Never use class names `QIf` / `QWhile` directly; use `qif()` / `qwhile()` / `.then()` / `.loop()` / `.qendif()` instead
- Never use `CR` / `CRX` / `CRY` / `CRZ` in `Transpiler.transpile(basic_gates=...)`; use `CP` or decompose into `RX`/`RY`/`RZ` + `CNOT` instead
- Prefer the `PauliOperator` high-level API for user-facing code; `PauliTerm` / `PauliWithQbit` are top-level exposed since 0.4.x (importable, officially documented) — obtain instances via `terms()` / `paulis()` for data reading rather than constructing them directly
- Never call `DAGQCircuit.reserve_size()` without arguments (0.4.0+ requires `size: int`)
- Never use `instructions_to_qprogs()` (removed in 0.4.1; use `instruction_to_qprog()`, which returns `QProg` or `list[QProg]`)
- Never pass keyword `offset=` to `instruction_to_qprog` (renamed `qubit_offset` in 0.4.1)
- Never use `VQCResult.expval_at()`; use `expval_hamiltonian()` / `expval_pauli_operator()` for expectation values
- Never pass N≥3 parameter sets in one `get_gradients(..., N, ...)` / `get_gradients_and_expectation(..., N, ...)` call (from the 3rd group on, each group returns the NEXT group's gradients and the last group reads uninitialized memory; only N≤2 is safe); loop over single-set calls `get_gradients(params_i, ham, ...)` or use the `get_gradients_batch` helper from `resources/api/vqcircuit/gradient.md` instead
- Never pass `generate_topology` output to transpile without checking it is non-empty (an invalid `topology_type` silently returns `[]`, which disables coupling constraints)
- Never call `create_gate` without matching the gate's qubit/param arity (mismatch crashes the process and cannot be caught with try/except); prefer concrete constructors (`H(0)`, `RX(0, 1.57)`) or validate against the arity table in `gates.md`
- Never call `.power(k)` on a gate that already has control bits applied (control bits are lost to U4 synthesis); apply `.power()` first, then `.control()`
- Never assume `StabilizerResult.get_state_vector()` returns `[]`: since pyqpanda3 0.5.0 it **always raises `RuntimeError`**; use `get_counts()` / `get_prob_dict()` or `CPUQVM`
- Never pass decimal strings to `PartialAmplitudeQVM.get_state_vector()`: since 0.5.0 the input is a **binary** basis string list (e.g. `["00","11"]`) and the return is a **numpy ndarray**
- Never rely on `TranspilationExecutionConfig.max_threads` defaulting to 4: since 0.5.0 the default is **0 (auto)**
- Never call `GPUQVM.init_state()` on pyqpanda3 0.5.0: it is **0.5.1-only**
- Never silently switch between MCP and QCloud after a real-hardware failure; report the channel error and request direction
- Never hardcode historical QPU device IDs; query available MCP tools or QCloud backends at runtime
- Never treat helper/result/log files as “core code persistence”; only persistent runnable quantum programs trigger the QCloud override
- Never call non-existent `QCloudResult.hex()` or `QCloudResult.binary()`; use `get_probs()` / `get_counts()` with `DataBase.Hex` or `DataBase.Binary`
- Never unpack `QCloudJob.cancel_task(task_id)` as a tuple; it returns a single `bool`
- Never answer a QCloud API question after reading only the root guide or MCP supplement; the qcloud module index and topic page are mandatory

## Backend Selection Guide

| Backend | Use Case | Qubit Count |
|---------|----------|-------------|
| **CPUQVM** | Development, debugging | <= 20 |
| **GPUQVM** | Medium-scale simulation | 15-25 |
| **MPSQVM** | Low-entanglement large-scale simulation (memory-light) | Large scale |
| **SingleAmplitudeQVM** | Query a few amplitudes of very large circuits (no full state vector) | 100+ |
| **SparseHeisenbergSimulator** | Sparse Heisenberg expectation values | large sparse |
| **PartialAmplitudeQVM** | Selected basis amplitudes (binary basis strings) | large |
| **DensityMatrixSimulator** | Density-matrix simulation / noise | small-medium |
| **Stabilizer** | Clifford/stabilizer circuits (exact precision) | large Clifford |

## API Modules

| Module | Description | Key Classes |
|--------|-------------|-------------|
| [core](resources/api/core/index.md) | Gates, simulator, circuits, noise, encoding; 0.5.0 precision/capabilities/simd/RESET | QProg, CPUQVM, NoiseModel, simulator_capabilities |
| [hamiltonian](resources/api/hamiltonian/index.md) | Pauli operator & Hamiltonian | PauliOperator, Hamiltonian |
| [quantum_info](resources/api/quantum_info/index.md) | Quantum states, channels & analysis | StateVector, DensityMatrix |
| [vqcircuit](resources/api/vqcircuit/index.md) | Variational circuits & gradients | VQCircuit, Parameter |
| [transpilation](resources/api/transpilation/index.md) | Circuit transpilation & gate decomposition | Transpiler, TranspilationOptions, TranspilationResult |
| [intermediate_compiler](resources/api/intermediate_compiler/index.md) | OriginIR & QASM conversion | convert functions |
| [utils](resources/api/utils/index.md) | Protocol serialization & tools | CommProtocolConfig |
| [visualization](resources/api/visualization/index.md) | Visualization tools | plot functions, draw_time_scheduling |
| [profiling](resources/api/profiling/index.md) | Circuit performance analysis | profiling functions |
| [qcloud (extension)](resources_qcloud/api/qcloud/index.md) | QCloud authentication, backends, jobs, results, chip metadata and cloud noise | QCloudService, QCloudBackend, QCloudJob, QCloudResult, QCloudOptions |

## Algorithm Selection Summary

| Problem Type | Algorithm |
|-------------|-----------|
| Combinatorial Optimization | QAOA, QUBO |
| Unstructured Search | Grover |
| Classification/Regression | QSVM, QSVR |
| Clustering | QKmeans |
| Dimensionality Reduction | QPCA |
| Feature Selection | QmRMR |
| Linear Systems | HHL |
| Association Rules | QARM |
| Matrix Decomposition | QSVD |
| Eigenvalue Problems | VQE |

## Verification Checklist

- [ ] Using `pyqpanda3` imports (not legacy `pyqpanda`)
- [ ] Using `CPUQVM()` directly (no `.init()`)
- [ ] Using integer qubit indices (not QuantumBit objects)
- [ ] Using `measure()` instead of `PMeasure()`
- [ ] Not using `Var` class (use parameter lists)
- [ ] Circuit depth < 100 for demos
- [ ] Using `measure()` correctly (not non-existent `measure_all()`)
- [ ] Using `qif()` / `qwhile()` function API (not class names `QIf` / `QWhile`)
- [ ] Not using unsupported gates `CR`/`CRX`/`CRY`/`CRZ` in `Transpiler.transpile(basic_gates=...)`
- [ ] Obtaining `PauliTerm` / `PauliWithQbit` only via `terms()` / `paulis()` for data reading (prefer `PauliOperator` API)
- [ ] Not using removed API `instructions_to_qprogs` (use `instruction_to_qprog` with `qubit_offset=`)
- [ ] Real-hardware channel selected through `VARIANT_GUIDE.md`; default remains MCP
- [ ] QCloud used only by explicit request or core-code persistence rule
