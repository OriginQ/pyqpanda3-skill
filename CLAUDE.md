# CLAUDE.md - Quantum Programming Skill Repository

## Project Overview

**Purpose**: AI skill package for quantum programming using PyQPanda3 and pyqpanda-algorithm frameworks. Designed for Cline/Claude AI assistants to provide expert guidance for quantum algorithm development.

**Primary Frameworks**:
- **PyQPanda3** (modern) - Always use this for new code
- **pyqpanda-algorithm** - Algorithm library (QAOA, Grover, QSVM, QSVR, QKmeans, QPCA, QmRMR, QARM, QSVD, VQE, HHL, QUBO)

**Target Users**: Cline/Claude AI assistants helping users with quantum programming

**License**: Apache 2.0

**Language**: Python 3.10-3.14

**Project Type**: Documentation/skill package (no traditional build/test/lint infrastructure)

---

## Available Commands

### Running Examples

```bash
# Basic circuit example
python examples/01-basic-circuit.py

# QAOA algorithm example
python examples/02-qaoa-example.py

# Grover search example
python examples/03-grover-example.py

# Cloud service example
python examples/04-cloud-service.py
```

### Installation (Deployment)

Deploy the skill to AI assistants / IDEs via the bundled installer (`README.md` / `README(EN).md` list all supported platforms):

```bash
# Interactive mode (prompts for platform selection)
./install.sh

# Specific platform (minimal mode ~50KB: SKILL.md + CLAUDE.md + resources/)
./install.sh --claude      # or --cursor / --vscode
./install.sh --all         # all detected platforms

# Full install including examples (~200KB)
./install.sh --claude full
```

### Dependency Installation

```bash
pip install pyqpanda3
pip install pyqpanda_alg
pip install numpy scipy scikit-learn
```

### No Automated Tests/Linting

This repository does not have traditional test runners, linters, or CI/CD pipelines. Verification is done by manually running examples.

---

## Critical: PyQPanda3 vs PyQPanda (Legacy) Differences

**This is the most important section** - mixing legacy and modern syntax is the source of most errors.

### PyQPanda3 (Modern) - ALWAYS USE THIS

```python
from pyqpanda3.core import *

# NO .init() needed - machines are ready immediately
machine = CPUQVM()

# Qubits are integer indices, not objects
prog = QProg(3)  # Allocates 3 qubits
prog << H(0) << CNOT(0, 1)  # Use integer indices

# Measurement
prog.append(measure([0, 1, 2], [0, 1, 2]))

# Run and get results
machine.run(prog, 1000)
result = machine.result().get_counts()

# No cleanup needed - automatic resource management
```

### PyQPanda (Legacy) - DO NOT USE unless migrating

```python
# OLD CODE - requires migration
from pyqpanda import *
from pyqpanda.pyqpanda import init_quantum_machine, finalize_quantum_machine

# Manual initialization
machine = init_quantum_machine(QMachineType.CPU)

# Qubit objects (not integers)
q = qAlloc()
qvec = qAlloc_many(3)

# Manual cleanup required
finalize_quantum_machine(machine)
```

### Key Differences Summary

| Aspect | PyQPanda3 (Modern) | PyQPanda (Legacy) |
|--------|-------------------|-------------------|
| **Import** | `from pyqpanda3.core import *` | `from pyqpanda import *` |
| **Machine init** | `machine = CPUQVM()` | `init_quantum_machine(QMachineType.CPU)` |
| **Qubits** | Integer indices (`0`, `1`, `2`) | QuantumBit objects |
| **Measurement** | `measure([0, 1], [0, 1])` | `Measure(q, c)` or `PMeasure` |
| **Cleanup** | Automatic | `finalize_quantum_machine()` |
| **Var class** | Does NOT exist | `Var('theta')` - DEPRECATED |

### No Var Class in PyQPanda3

For variational circuits (VQE, QAOA), use **parameter value lists** instead of `Var`:

```python
# Correct: Parameter value lists
def create_variational_circuit(params):
    prog = QProg(2)
    circuit = QCircuit()
    for i, theta in enumerate(params):
        circuit << RY(i, theta)
    prog.append(circuit)
    return prog

# Use with different parameters
prog1 = create_variational_circuit([0.5, 1.0])
prog2 = create_variational_circuit([np.pi/4, np.pi/2])
```

---

## Architecture Overview

```
pyqpanda3-skill/
├── SKILL.md                      # Core skill definition with execution workflow
├── CLAUDE.md                     # This file - AI assistant guide
├── README.md                     # Project overview for humans
├── examples/                     # Executable Python scripts
│   ├── 01-basic-circuit.py      # Basic circuit examples
│   ├── 02-qaoa-example.py      # QAOA algorithm
│   ├── 03-grover-example.py     # Grover search
│   └── 04-cloud-service.py      # QCloud integration
├── resources/                    # Reference materials
│   ├── fundamentals/             # Quantum computing fundamentals
│   ├── api/                      # Modular API documentation (11 modules)
│   │   ├── core/                 # Gates, circuit, simulator, measurement, etc.
│   │   ├── hamiltonian/          # PauliOperator, Hamiltonian
│   │   ├── qcloud/               # Cloud service
│   │   ├── pilot_service/        # QPilotOS service
│   │   ├── quantum_info/         # StateVector, DensityMatrix, channels
│   │   ├── vqcircuit/            # Variational circuits
│   │   ├── transpilation/        # Transpiler, decompose
│   │   ├── intermediate_compiler/ # OriginIR, QASM
│   │   ├── visualization/        # Bloch, state, circuit, probability
│   │   ├── utils/                # Serialization, protocol
│   │   ├── profiling/            # Performance analysis
│   │   ├── algorithm_utils.md    # Algorithm tools (skill-specific)
│   │   └── plugin_utils.md       # Plugin tools (skill-specific)
│   ├── migration_guide.md       # PyQPanda to PyQPanda3 migration
│   ├── api_reference.md         # API navigation index
│   ├── algo_templates.md        # Algorithm implementation patterns
│   └── best_practices.md        # Anti-patterns and optimization
└── docs/                        # User-facing documentation
```

---

## Key Files to Reference

When helping users, consult these files:

| User Request | Reference File |
|--------------|----------------|
| Migrating old code | `resources/migration_guide.md` |
| Implementing algorithms | `resources/algo_templates.md` |
| Basic syntax/API navigation | `resources/api_reference.md` |
| Gate operations | `resources/api/core/gates.md` |
| Circuit construction | `resources/api/core/circuit.md` |
| Simulator backends | `resources/api/core/simulator.md` |
| Cloud service | `resources/api/qcloud/service.md` |
| Hamiltonian/Pauli operators | `resources/api/hamiltonian/pauli-operator.md` |
| Variational circuits | `resources/api/vqcircuit/vqcircuit.md` |
| Visualization | `resources/api/visualization/index.md` |
| Debugging/optimization | `resources/best_practices.md` |
| Algorithm lookup/reference | `resources/algorithm_reference.md` |
| Skill workflow | `SKILL.md` |
| Theory / Fundamentals | `resources/fundamentals/00_index.md` |

---

## Common Anti-Patterns to Avoid

### Never Mix Frameworks
```python
# WRONG - mixing imports
from pyqpanda import H
from pyqpanda3.core import CNOT

# CORRECT - use only one
from pyqpanda3.core import *
```

### Never Use Legacy Functions
```python
# WRONG - legacy functions
init_quantum_machine(QMachineType.CPU)
qAlloc()
qFree()
PMeasure()
finalize_quantum_machine()

# CORRECT - PyQPanda3 equivalents
machine = CPUQVM()
# Qubits allocated by QProg(n)
# Automatic cleanup
measure([0], [0])
# No finalize needed
```

### Never Use Var Class
```python
# WRONG - Var doesn't exist in PyQPanda3
from pyqpanda3.core import Var  # ImportError
theta = Var('theta')
circuit << RX(0, theta)

# CORRECT - use parameter lists
def circuit_with_params(params):
    circuit = QCircuit()
    circuit << RX(0, params[0])
    return circuit
```

### Never Hardcode API Keys
```python
# WRONG
api_key = "sk-1234567890"

# CORRECT
api_key = os.getenv("ORIGINQC_API_KEY")
```

### Circuit Depth for Demos
- Keep demo circuits < 100 layers
- Use `CPUQVM()` for <= 20 qubits
- Use shallow circuits for real hardware

---

## Backend Selection Guide

| Backend | Use Case | Qubit Count | When to Use |
|---------|----------|-------------|-------------|
| **CPUQVM** | Development, debugging | <= 20 | Default choice |
| **GPUQVM** | Medium-scale simulation | 15-25 | When GPU available |
| **QCloud** | Large-scale, real hardware | > 25 | For production/experiments |

**Selection Decision Tree**:
```
Need rapid iteration?
├─ Yes → CPUQVM
└─ No
    ├─ Qubits <= 20?
    │  └─ Yes → CPUQVM or GPUQVM
    └─ Qubits > 25?
       └─ Use QCloud (simulator or hardware)
```

---

## Supported Algorithms

The pyqpanda-algorithm library and this documentation cover 16+ quantum algorithms:

| Algorithm | Problem Type | Scaling |
|-----------|-------------|----------|
| **Deutsch-Jozsa** | Constant vs balanced | Exponential speedup (1 query vs 2^(n-1)+1) |
| **Bernstein-Vazirani** | Hidden string finding | Linear speedup (1 query vs n) |
| **Simon's Algorithm** | Period finding (2-to-1) | Exponential speedup (n queries vs 2^(n-1)) |
| **Shor's Factoring** | Integer factorization | Exponential speedup (polynomial vs sub-exponential) |
| **QFT** | Fourier transform | Polynomial speedup (O(n²) vs O(N log N)) |
| **Quantum Walk** | Graph search | Polynomial to quadratic speedup |
| **Durr-Høyer** | Minimum finding | Quadratic speedup (√N vs N) |
| **Grover** | Unstructured search | Quadratic speedup (√N) |
| **QAOA** | Combinatorial optimization | Linear in problem size, quadratic in depth (p) |
| **QSVM** | Classification | Linear in features (log₂ scale) |
| **QSVR** | Regression | Linear in features (log₂ scale) |
| **QKmeans** | Clustering | Linear in clusters × features |
| **QPCA** | Dimensionality reduction | Quadratic in input dimension |
| **QmRMR** | Feature selection | Linear in feature count |
| **QARM** | Association rules | Linear in items × transactions |
| **QSVD** | Matrix decomposition | Quadratic in matrix dimension |
| **VQE** | Eigenvalue problems | Linear in problem size |
| **HHL** | Linear systems | Exponential in condition number |
| **QUBO** | Quadratic optimization | Linear in variables, quadratic in constraints |

**Note**: For comprehensive coverage of 400+ quantum algorithms, see `resources/algorithm_reference.md`.

---

## Quick Code Template

```python
from pyqpanda3.core import *

def example_circuit():
    # Create program with n qubits
    prog = QProg(3)
    circuit = QCircuit()

    # Build circuit
    circuit << H(0)
    circuit << CNOT(0, 1)

    # Append circuit and measurement
    prog.append(circuit)
    prog.append(measure([0, 1, 2], [0, 1, 2]))

    # Run
    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    return result
```

---

## Verification Checklist

When generating quantum code:

- [ ] Using `pyqpanda3` imports (not legacy `pyqpanda`)
- [ ] Using `CPUQVM()` directly (no `.init()`)
- [ ] Using integer qubit indices (not QuantumBit objects)
- [ ] Using `measure()` instead of `PMeasure()`
- [ ] Not using `Var` class (use parameter lists)
- [ ] Circuit depth < 100 for demos
- [ ] API keys use environment variables

---

## Additional Resources

- [PyQPanda3 Documentation](https://qcloud.originqc.com.cn/document/pyqpanda3-docs/)
- [Origin Quantum Cloud](https://qcloud.originqc.com.cn/)
- [pyqpanda-algorithm User Manual](https://qcloud.originqc.com.cn/zh/programming/pyqpanda-algorithm)
