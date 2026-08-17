---
name: pyqpanda3
description: "Use when user asks about pyqpanda3 programming, writing quantum code with pyqpanda3, quantum computing programming (量子计算编程), pyqpanda3开发/编程/使用, quantum circuit development, migrating legacy pyqpanda to pyqpanda3, debugging quantum circuits, using QCloud quantum cloud services (本源量子云/本源量子), implementing quantum machine learning (QSVM, QKmeans, QPCA), working with variational algorithms (QAOA, VQE), or quantum computing concepts (量子, 量子比特, 量子态, 量子算法, 量子门, 量子线路, 叠加态, 纠缠, 量子测量, 量子纠错, 哈密顿量). Triggers on: 量子编程, pyqpanda3, 量子代码, 量子电路, 量子模拟, 本源."
license: Apache License 2.0
# keywords: quantum, pyqpanda, pyqpanda3, qaoa, grover, vqe, qsvm, qkmeans, qpca, migration, circuit optimization
---

This skill acts as the lead engineer for quantum development tasks. It orchestrates the usage of specific resources based on the user's intent.

## 🧠 Core Principles (Always Active)

1.  **Framework Version**: STRICTLY use **pyqpanda3** syntax. Do NOT use legacy `pyqpanda` (e.g., `init_quantum_machine`, `qAlloc`) unless specifically analyzing legacy code for migration.
2.  **Simulation Priority**:
    * Use `CPUQVM()` for development/debugging (<= 20 qubits).
    * Use `GPUQVM()` for medium-scale simulations (15-25 qubits) requiring acceleration.
    * Use `QCloud` only when explicitly requested for real hardware or > 25 qubits.
3.  **Circuit Hygiene**:
    * Prefer shallow circuits.
    * Use integer indices for qubits (e.g., `H(0)`), not objects.

## 🚦 Execution Workflow

### Step 1: Intent Analysis & Resource Loading

Analyze the user's request and load the specific resource file using `cat` or `read` tools immediately.

| User Intent | Action | Resource to Read |
| :--- | :--- | :--- |
| **Migration / Upgrade** | Converting old PyQPanda code to PyQPanda3? | `resources/migration_guide.md` |
| **Algorithm Implementation** | Coding QAOA, Grover, VQE, QSVM, QKmeans? | `resources/algo_templates.md` |
| **Basic Syntax / Cloud** | How to init machine? How to use QCloud? | `resources/api_reference.md` |
| **Fundamentals / Theory** | "What is superposition?", "How does entanglement work?" | `resources/fundamentals/00_index.md` |
| **Quantum States** | "Dirac notation?", "Bloch sphere?", "quantum state?", "ket/bra?", "量子态?" | `resources/fundamentals/02_quantum_states.md` |
| **Gate Theory** | "Matrix representation of CNOT?", "What does H gate do?" | `resources/fundamentals/03_quantum_gates.md` |
| **Entanglement** | "Bell state?", "entanglement?", "Bell 不等式?", "纠缠?" | `resources/fundamentals/05_entanglement.md` |
| **Circuit Concepts** | "circuit depth?", "gate count?", "circuit complexity?", "电路深度?", "深度分析?" | `resources/fundamentals/07_circuit_concepts.md` |
| **Basic Algorithms** | "Deutsch-Jozsa implementation", "QFT example", "Shor's algorithm" | `resources/fundamentals/06_basic_algorithms.md` |
| **Algorithm Reference** | "List all quantum algorithms", "Browse algorithms by category" | `resources/algorithm_reference.md` |
| **Math Prerequisites** | "Tensor product?", "Complex numbers in QC?" | `resources/fundamentals/01_math_foundations.md` |
| **Measurement Theory** | "Born rule?", "How does measurement work?" | `resources/fundamentals/04_measurement.md` |
| **Quantum Gates API** | "How to use H, X, CNOT, SWAP?", "Gate matrix?" | `resources/api/core/gates.md` |
| **Circuit Construction** | "How to create QProg, QCircuit?", "draw_qprog?" | `resources/api/core/circuit.md` |
| **Simulator Backends** | "CPUQVM, GPUQVM usage?", "Which simulator?" | `resources/api/core/simulator.md` |
| **MPS / 稀疏海森堡模拟** | "MPSQVM?", "SparseHeisenberg?", "sparse_heisenberg_expectation?", "张量网络模拟?" | `resources/api/core/simulator.md` |
| **Dynamic Circuits** | "QIF example", "QWHILE syntax", "conditional execution" | `resources/api/core/dynamic-circuit.md` |
| **Data Encoding** | "amplitude_encode?", "angle_encode?", "iqp_encode?" | `resources/api/core/encode.md` |
| **Noise Models** | "NoiseModel?", "depolarizing_error?", "amplitude_damping?" | `resources/api/core/noise.md` |
| **Hamiltonian** | "PauliOperator?", "Hamiltonian construction?" | `resources/api/hamiltonian/pauli-operator.md` |
| **Cloud Service** | "QCloudService?", "Submit to real chip?" | `resources/api/qcloud/service.md` |
| **QPilotOS** | "QPilotServiceBase?", "async execution?" | `resources/api/pilot_service/service.md` |
| **Quantum Info** | "StateVector?", "DensityMatrix?", "fidelity?" | `resources/api/quantum_info/state-vector.md` |
| **Variational Circuits** | "VQCircuit?", "get_gradients?", "Parameter?" | `resources/api/vqcircuit/vqcircuit.md` |
| **Transpilation** | "Transpiler?", "decompose?", "topology?", "TranspilationOptions?", "TranspilationExecutionConfig?", "TranspilationResult?", "transpilation_metrics?", "LayoutMethod?", "RoutingMethod?", "OptimizationMethod?" | `resources/api/transpilation/transpiler.md` |
| **OriginIR** | "OriginIR syntax?", "Convert to OriginIR" | `resources/api/intermediate_compiler/originir.md` |
| **QASM** | "QASM conversion?", "OpenQASM 2.0?" | `resources/api/intermediate_compiler/qasm.md` |
| **Visualization** | "plot_bloch?", "draw circuit?", "probability?" | `resources/api/visualization/index.md` |
| **Time Scheduling** | "draw_time_scheduling?", "时间调度?", "instruction schedule?" | `resources/api/visualization/time-scheduling.md` |
| **Algorithm Utils** | "QAOA iter_num?", "Grover amp_operator?" | `resources/api/algorithm_utils.md` |
| **Plugin Utils** | "hadamard_circuit?", "measure_all?" | `resources/api/plugin_utils.md` |

### Step 2: Implementation Strategy

1.  **Check Context**: If the user provides a code snippet, identify if it's Legacy or Modern.
2.  **Drafting**: Write code using the patterns found in `algo_templates.md` or `api_reference.md`.

### Step 3: Validation

Before outputting code, verify:
* [ ] Is `CPUQVM()` used without `.init()`? (Correct)
* [ ] Are qubits accessed via integers (e.g., `0, 1`)? (Correct)
* [ ] Is `measure` used instead of `PMeasure`? (Correct)

## 🛠 Tool Usage Guide

* **Analysis**: When explaining *why* a specific algorithm (like QAOA vs Grover) is chosen, briefly reference the "Algorithm Selection Guide" from `algo_templates.md`.
* **Documentation**: If the user asks for specific function parameters (e.g., `iter_num`), look up `api_reference.md`.

## ⚠️ Critical Anti-Patterns (Do NOT Do)

* Never mix `pyqpanda` and `pyqpanda3` imports.
* Never create a circuit deeper than 100 layers for a demo.
* Never hardcode API keys in the output (use placeholders).

## 📚 Resources

Detailed guides are available in the `resources/` folder:

- `migration_guide.md` - Comprehensive migration from PyQPanda to PyQPanda3
- `api_reference.md` - Framework specifications, API navigation index
- `api/` - Modular API documentation (11 modules, 60 files)
  - `core/` - Gates, circuit, simulator, measurement, dynamic circuits, encoding, DAG, noise, variational gates, expectation, random circuits, enums
  - `hamiltonian/` - PauliOperator, Hamiltonian, PauliTerm, PauliWithQbit
  - `qcloud/` - QCloudService, result, job, noise model, enums
  - `pilot_service/` - QPilotServiceBase, error codes, noise params
  - `quantum_info/` - StateVector, DensityMatrix, QuantumChannel, Matrix, Unitary, analysis
  - `vqcircuit/` - VQCircuit, Parameter, gradient, diff method
  - `transpilation/` - Transpiler, decompose, topology
  - `intermediate_compiler/` - OriginIR, QASM conversion
  - `visualization/` - Bloch sphere, state, circuit, probability
  - `utils/` - OriginBIS serialization, communication protocol
  - `profiling/` - Circuit performance analysis
  - `algorithm_utils.md` - Algorithm tools (skill-specific)
  - `plugin_utils.md` - Plugin tools (skill-specific)
- `algo_templates.md` - Algorithm implementation patterns (QAOA, Grover, QSVM, QKmeans, QPCA, QmRMR, QARM, QSVD)
- `algorithm_reference.md` - Comprehensive cross-reference to 400+ quantum algorithms
- `best_practices.md` - Debugging, optimization, error handling
- `fundamentals/` - Quantum computing fundamentals (modular files)

## 📘 Quantum Computing Fundamentals Reference

### Core Concepts Summary

**Quantum States (Dirac Notation)**
- Single qubit: |ψ⟩ = α|0⟩ + β|1⟩, where |α|² + |β|² = 1
- Basis: |0⟩ = [1, 0]ᵀ, |1⟩ = [0, 1]ᵀ
- Multi-qubit: |ab⟩ = |a⟩ ⊗ |b⟩ (tensor product)
- n-qubit system: 2ⁿ dimensional state space

**Superposition**
- Equal superposition: H|0⟩ = (|0⟩ + |1⟩)/√2
- General: α|0⟩ + β|1⟩ where both α, β ≠ 0
- Measurement: collapses to |0⟩ with prob |α|², |1⟩ with prob |β|²

**Entanglement**
- Bell state: |Φ⁺⟩ = (|00⟩ + |11⟩)/√2
- Cannot write as |ψ₁⟩ ⊗ |ψ₂⟩
- Measuring one qubit determines the other

**Quantum Gates (Matrix Summary)**
- X = [[0,1],[1,0]], Y = [[0,-i],[i,0]], Z = [[1,0],[0,-1]]
- H = (1/√2)[[1,1],[1,-1]]
- RX(θ) = [[cos(θ/2), -i·sin(θ/2)], [-i·sin(θ/2), cos(θ/2)]]
- CNOT: control qubit determines if target is flipped

**Measurement**
- Born rule: P(i) = |⟨i|ψ⟩|²
- In PyQPanda3: `measure([0,1], [0,1])` then `get_counts()`
- Measurement destroys superposition

**Key Theorems**
- No-cloning: Cannot copy arbitrary |ψ⟩
- Unitarity: All gates satisfy U†U = I
- Entanglement monogamy: Maximal entanglement is pairwise

**For detailed proofs and derivations:** See resources in `resources/fundamentals/` folder

## 🎯 Quick Start: Core Fundamentals

### Qubits and Quantum States
Use Dirac notation `|ψ⟩` to represent quantum states. Qubits default to `|0⟩` state.

### Quantum Gate Operations
* Single-qubit gates: `H(q)`, `X(q)`, `Y(q)`, `Z(q)`
* Rotation gates: `RX(q, angle)`, `RY(q, angle)`, `RZ(q, angle)` - **⚠️ Order: qubit first, then angle**
* Two-qubit gates: `CNOT(c, t)`, `CZ(c, t)`, `SWAP(q1, q2)`

### PyQPanda3 Quick Reference

```python
from pyqpanda3.core import *

# Initialization (no .init() needed)
machine = CPUQVM()

# Create program
prog = QProg(3)  # Auto-allocates 3 qubits

# Build circuit
circuit = QCircuit()
circuit << H(0) << CNOT(0, 1)

# Append and run
prog.append(circuit)
prog.append(measure([0, 1, 2], [0, 1, 2]))

machine.run(prog, 1000)
result = machine.result().get_counts()
```

## 📌 Backend Selection Guide

| Backend | Use Case | Qubit Count |
|---------|----------|--------------|
| **CPUQVM** | Development, debugging | <= 20 |
| **GPUQVM** | Medium-scale simulation | 15-25 |
| **QCloud** | Large-scale, real hardware | > 25 |

## 🔗 Algorithm Selection Summary

| Problem Type | Algorithm |
|-------------|----------|
| Combinatorial Optimization | QAOA, QUBO |
| Unstructured Search | Grover, Quantum Walk |
| Minimum Finding | Durr-Høyer |
| Factoring | Shor's Algorithm |
| Period Finding | Simon's Algorithm |
| Classification/Regression | QSVM, QSVR |
| Clustering | QKmeans |
| Dimensionality Reduction | QPCA |
| Feature Selection | QmRMR |
| Linear Systems | HHL |
| Association Rules | QARM |
| Matrix Decomposition | QSVD |
| Eigenvalue Problems | VQE |

---

**Version**: 3.1
**Last Updated**: July 2026 (PyQPanda3 0.4.0 compatible)