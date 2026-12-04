# CLAUDE.md - Quantum Programming Skill Repository

> **文件编码 / File Encoding**: 本技能库所有文本文件均为 UTF-8 编码（无 BOM）；zip 包内文件名以 UTF-8（EFS 标志位）存储，请一律按 UTF-8 读写。All text files in this skill are UTF-8 encoded (no BOM) — always read/write them as UTF-8.

> **版本 / Version**: skill **1.3.0**，要求 **pyqpanda3 >= 0.5.0**；`GPUQVM.init_state`、`random_qprog` 以及随机线路 topology 重载仅 **0.5.1** 起可用。知识条目的最早支持版本以对应文档/补充说明的“适用版本”标注为准。

> **QCloud 扩展 / QCloud extension**: 基础版只包含 `resources/`；qcloud 版追加 `resources_qcloud/`，覆盖 pyqpanda3 0.5.0/0.5.1，当前以 0.5.1 为运行时验证基准。任何真机请求先读取 `VARIANT_GUIDE.md`，默认 MCP，显式 QCloud 或核心量子代码需要落盘时使用 QCloud。

> **工具输出通道协议（channel/1）**：面向 AI 的工具输出不以 stdout/stderr 承载业务数据。`search.py`（CLI）把结果写入 UTF-8 文件并在 stdout 打印 ASCII 控制 JSON；`mcp_client.py` 仅提供 Python API（无 CLI），由调用方通过 `skill_channel.emit_result()` 落盘。读取方先解析控制行、再以 UTF-8 读取结果文件。禁止把中文业务数据直接 print 到终端。

> **示例代码执行（OS stdio）**：示例被复制到宿主脚本执行时，`print` 走操作系统 stdout，不属于 channel/1。执行前须检查目标环境编码；若输出含目标编码不可编码字符（如 Windows cp936 下的 `⟨`/`⟩`，见 `resources/fundamentals/02_quantum_basics.md`、`04_simulation.md`），须自行转换：改为 ASCII 输出（`|0>`、`<H>`），或用 UTF-8 模式（`python -X utf8` / `PYTHONUTF8=1` / `PYTHONIOENCODING=utf-8`），或重定向到文件后按 UTF-8 读。技能库内容本身为 UTF-8。

## Project Overview

**Purpose**: AI skill package for quantum programming using pyqpanda3 and pyqpanda-algorithm frameworks. Designed for AI assistants to provide expert guidance for quantum algorithm development.

**Primary Frameworks**:
- **pyqpanda3** (modern) - Always use this for new code
- **pyqpanda-algorithm** - Algorithm library (QAOA, Grover, QSVM, QSVR, QKmeans, QPCA, QmRMR, QARM, QSVD, VQE, HHL, QUBO)

**Language**: Python 3.10-3.14

**Project Type**: Documentation/skill package (no traditional build/test/lint infrastructure)

---

## Available Commands

### Running Examples
```bash
python examples/01-core-basics.py
python examples/07-hamiltonian.py
python examples/08-vqcircuit.py
python examples/09-quantum-info.py
```

### Dependency Installation | 依赖安装

| 依赖 | 必需性 | 说明 |
|---|---|---|
| `pyqpanda3` | **必需** | 核心量子计算库，本技能库要求 `>= 0.5.0` |
| `pyqpanda-alg`（导入名 `pyqpanda_alg`） | 可选 | OriginQ 算法库（QAOA / VQE / QSVM / QKmeans 等）；仅调用 `pyqpanda_alg` 接口时需要 |
| `requests` | 可选 | 仅使用 `mcp_client/` 的 MCP HTTP 客户端时需要 |
| `numpy` / `scipy` / `scikit-learn` | 可选 | 示例与算法代码常用 |

```bash
pip install pyqpanda3
pip install pyqpanda-alg      # 等价：pip install pyqpanda_alg（pip 按 PEP 503 归一化 `_` / `-`）
pip install requests          # 仅 MCP 客户端（mcp_client.py）需要
pip install numpy scipy scikit-learn
```

- PyPI 规范名为 `pyqpanda-alg`；`pip install pyqpanda_alg` 与 `pip install pyqpanda-alg` 指向同一项目；
- 安装需可访问 PyPI 或已配置镜像；当前 PyPI 2.0.0 提供 cp311 / cp312 / cp313 wheel，其他 Python 版本以 pip 实际解析结果为准；
- 验证安装（算法库为可选，未安装时只验证 pyqpanda3 即可）：

```bash
python -c "import pyqpanda3; print(pyqpanda3.__version__)"
python -c "import pyqpanda_alg; print(pyqpanda_alg.__file__)"
python -c "import requests; print(requests.__version__)"   # 仅 MCP 客户端需要
```

---

## Critical: pyqpanda3 vs PyQPanda (Legacy) Differences

### pyqpanda3 (Modern) - ALWAYS USE THIS
```python
from pyqpanda3.core import *

machine = CPUQVM()
prog = QProg(3)
prog << H(0) << CNOT(0, 1)
prog.append(measure([0, 1, 2], [0, 1, 2]))
machine.run(prog, 1000)
result = machine.result().get_counts()
```

### PyQPanda (Legacy) - DO NOT USE
```python
from pyqpanda import *
machine = init_quantum_machine(QMachineType.CPU)
q = qAlloc()
PMeasure()
finalize_quantum_machine(machine)
```

### Key Differences

| Aspect | pyqpanda3 (Modern) | PyQPanda (Legacy) |
|--------|-------------------|-------------------|
| **Import** | `from pyqpanda3.core import *` | `from pyqpanda import *` |
| **Machine init** | `CPUQVM()` | `init_quantum_machine()` |
| **Qubits** | Integer indices (`0`, `1`) | QuantumBit objects |
| **Measurement** | `measure([0,1], [0,1])` | `PMeasure()` |
| **Cleanup** | Automatic | `finalize_quantum_machine()` |
| **Var class** | Does NOT exist | `Var('theta')` - DEPRECATED |

### No Var Class in pyqpanda3

Use parameter value lists instead:
```python
def create_variational_circuit(params):
    prog = QProg(2)
    circuit = QCircuit()
    for i, theta in enumerate(params):
        circuit << RY(i, theta)
    prog.append(circuit)
    return prog
```

---

## Architecture

```
skill/
├── SKILL.md
├── CLAUDE.md
├── README.md
├── VARIANT_GUIDE.md
├── examples/
│   ├── 01-core-basics.py
│   ├── 02-simulators.py
│   └── ...（共 15 个，完整清单见 README.md）
├── resources/
    ├── fundamentals/
    ├── api/
    │   ├── core/
    │   ├── hamiltonian/
    │   └── ...
    ├── supplements/         ← 补充指南（变分线路对比/真机使用/设备ID说明/控制比特与目标比特说明/量子线路打印说明/量子门酉矩阵说明/量子测量操作说明/量子动态线路说明/量子线路转译说明/量子哈密顿量补充说明/量子通道Chi矩阵说明/GPUQVM兼容性说明/部分振幅模拟器说明/噪声模型形参名说明/量子信息模块量子态补充说明/KL散度使用限制说明/新模拟器与初态设置说明/稀疏海森堡期望计算说明/量子噪声信道Karus说明/原生指令导出与还原说明/保真度感知转译说明/拓扑感知MPS编码说明/量子态保真度说明/OriginIR协议直通编码说明）
    ├── algorithms/
    ├── algo_templates.md
    └── api_reference.md
└── resources_qcloud/
    ├── api/
    │   └── qcloud/
    ├── fundamentals/
    └── supplements/
```

> **Note**: `resources/supplements/` 包含必须加载的补充指南（变分线路两种构建方式对比、量子真机使用引导、量子设备 ID 说明、控制比特与目标比特说明、量子线路打印说明、量子门酉矩阵说明、量子测量操作说明、量子动态线路说明、量子线路转译说明、量子哈密顿量补充说明、量子通道Chi矩阵说明、GPUQVM兼容性说明、部分振幅模拟器PartialAmplitudeQVM说明、噪声模型形参名说明、量子信息模块量子态补充说明、KL散度使用限制说明、新模拟器与初态设置说明、稀疏海森堡期望计算说明、量子噪声信道Karus说明、原生指令导出与还原说明、保真度感知转译说明、拓扑感知MPS编码说明、量子态保真度说明、OriginIR协议直通编码说明、**0.5.0-精度与能力**）。
> 当用户问题涉及对应主题时，必须（MUST）在加载主资源之外额外加载这些文件。具体触发规则见 SKILL.md 的 Required Supplement Loading 章节。

---

## Key References

| User Request | Reference |
|---|---|
| Real hardware, QPU, quantum cloud channel selection | `VARIANT_GUIDE.md` |
| Explicit MCP / `qpanda3_runtime_mcp` execution | `resources/supplements/量子真机使用引导.md` |
| QCloud authentication, backends, jobs and results | `resources_qcloud/api/qcloud/index.md` |
| QCloud fundamentals | `resources_qcloud/fundamentals/00_index.md` |
| QCloud submission or troubleshooting | `resources_qcloud/supplements/00_index.md` |

`VARIANT_GUIDE.md` 是 MCP 与 QCloud 的根级聚合入口。`resources/` 与 `resources_qcloud/` 的内容域保持独立，不在 `resources/api_reference.md` 或 `resources/supplements/` 中重复 qcloud 文档。

出现任何 QCloud 公共类或 qcloud SDK 标识时，必须加载 `resources_qcloud/api/qcloud/index.md`，再按主题加载 job/result/service/version 文档；只读根指南或 MCP 真机引导不足以回答 QCloud API 问题。

---

## Supported Algorithms

| Algorithm | Problem Type | Scaling |
|-----------|-------------|---------|
| **Deutsch-Jozsa** | Constant vs balanced | Exponential speedup |
| **Bernstein-Vazirani** | Hidden string finding | Linear speedup |
| **Simon's Algorithm** | Period finding | Exponential speedup |
| **Shor's Factoring** | Integer factorization | Exponential speedup |
| **QFT** | Fourier transform | Polynomial speedup |
| **Grover** | Unstructured search | Quadratic speedup |
| **QAOA** | Combinatorial optimization | Linear in problem size |
| **QSVM** | Classification | Linear in features |
| **QSVR** | Regression | Linear in features |
| **QKmeans** | Clustering | Linear in clusters × features |
| **QPCA** | Dimensionality reduction | Quadratic in dimension |
| **QmRMR** | Feature selection | Linear in feature count |
| **QARM** | Association rules | Linear in items × transactions |
| **QSVD** | Matrix decomposition | Quadratic in dimension |
| **VQE** | Eigenvalue problems | Linear in problem size |
| **HHL** | Linear systems | Exponential in condition number |
| **QUBO** | Quadratic optimization | Linear in variables |

---

## Common Anti-Patterns

- Never mix `pyqpanda` and `pyqpanda3` imports
- Never use legacy functions: `init_quantum_machine()`, `qAlloc()`, `qFree()`, `PMeasure()`, `finalize_quantum_machine()`
- Never use `Var` class (doesn't exist in pyqpanda3; use parameter lists)
- Never hardcode API keys (use environment variables)
- Circuit depth < 100 layers for demos
- 技能库中的非 url 链接和索引禁止直接提供给用户，只能将实际的文本内容整合到给用户的回答内容中
- Never use `measure_all()` (doesn't exist in pyqpanda3; use `measure()`)
- Never use class names `QIf` / `QWhile` directly; use `qif()` / `qwhile()` / `.then()` / `.loop()` / `.qendif()` instead
- Never use `CR` / `CRX` / `CRY` / `CRZ` in `Transpiler.transpile(basic_gates=...)`; use `CP` or decompose into `RX`/`RY`/`RZ` + `CNOT` instead
- Prefer the `PauliOperator` high-level API for user-facing code; `PauliTerm` / `PauliWithQbit` are top-level exposed since 0.4.x (importable, officially documented) — obtain instances via `terms()` / `paulis()` for data reading rather than constructing them directly
- Never call `DAGQCircuit.reserve_size()` without arguments (0.4.0+ requires `size: int`)
- Never use `instructions_to_qprogs()` (removed in 0.4.1; use `instruction_to_qprog()`, which returns `QProg` or `list[QProg]`)
- Never pass keyword `offset=` to `instruction_to_qprog` (renamed `qubit_offset` in 0.4.1)
- Never silently switch between MCP and QCloud after a real-hardware failure
- Never hardcode historical backend/device IDs
- Never classify logs, JSON files or temporary MCP helper scripts as core-code persistence
- Never use non-existent `QCloudResult.hex()` / `binary()`; select output format through `DataBase`
- Never unpack `QCloudJob.cancel_task(task_id)` as a tuple; it returns one `bool`

## Backend Selection

| Backend | Use Case | Qubit Count |
|---------|----------|-------------|
| **CPUQVM** | Development, debugging | <= 20 |
| **GPUQVM** | Medium-scale simulation | 15-25 |
| **MPSQVM** | Low-entanglement large-scale simulation (memory-light) | Large scale |
| **SingleAmplitudeQVM** | Query a few amplitudes of very large circuits (no full state vector) | 100+ |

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
- [ ] API keys use environment variables
- [ ] Real-hardware channel follows `VARIANT_GUIDE.md`; MCP is the default
- [ ] QCloud is selected only by explicit request or core-code persistence
