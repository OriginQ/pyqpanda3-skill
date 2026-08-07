# PyQPanda3 Quantum Programming Skill (AI Skill)

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

The **PyQPanda3 Quantum Programming Skill** for AI coding assistants. Provides expert-level quantum programming guidance to AI assistants such as Claude Code, Cursor, and Cline: modern pyqpanda3 syntax, 16+ quantum algorithms (QAOA, Grover, VQE, QSVM, etc.), API documentation navigation, and legacy migration support.

## Features

- 🧠 **Expert-level guidance**: Once AI assistants load this skill, they can produce quantum code that follows modern pyqpanda3 syntax
- 📚 **Progressive documentation**: 11 major API modules + quantum fundamentals + algorithm templates, loaded on demand
- 🔄 **Migration support**: Complete migration guide from legacy PyQPanda code to pyqpanda3
- 🔌 **Multi-platform deployment**: One-click installation to major platforms including Claude Code / Cursor / VS Code / Continue.dev
- ☁️ **Cloud support**: Guide for connecting to Origin Quantum Cloud (QCloud) real devices and simulators

## Installation

### Get the Repository (First Time)

```bash
git clone https://github.com/OriginQ/pyqpanda3-skill.git
cd pyqpanda3-skill
```

### 1. Install Dependencies

```bash
pip install pyqpanda3 pyqpanda_alg numpy scipy scikit-learn
```

### 2. Deploy the Skill

```bash
# Interactive mode (prompts for platform selection)
./install.sh

# Specific platform (minimal mode ~50KB: SKILL.md + CLAUDE.md + resources/)
./install.sh --claude      # or --cursor / --vscode / --continue

# Full install including examples (~200KB)
./install.sh --claude full
```

## Quick Start

```python
from pyqpanda3.core import *

def example_circuit():
    # Create a 3-qubit program
    prog = QProg(3)
    circuit = QCircuit()

    # Build the circuit
    circuit << H(0)
    circuit << CNOT(0, 1)

    # Append circuit and measurement
    prog.append(circuit)
    prog.append(measure([0, 1, 2], [0, 1, 2]))

    # Run
    machine = CPUQVM()
    machine.run(prog, 1000)
    return machine.result().get_counts()
```

See `examples/` for more examples (basic circuits, QAOA, Grover, cloud services).

## Supported Platforms

| Platform | Install Flag |
|----------|--------------|
| Claude Code | `--claude` |
| Cursor IDE | `--cursor` |
| VS Code (Copilot/Cline) | `--vscode` |
| Continue.dev | `--continue` |
| OpenCode / Generic LLM | Manual copy |

## Documentation Navigation

| Content | Location |
|---------|----------|
| Skill workflow | `SKILL.md` |
| AI assistant guide | `CLAUDE.md` |
| API reference navigation | `resources/api_reference.md` |
| Algorithm templates (QAOA/Grover/VQE/...) | `resources/algo_templates.md` |
| Quantum fundamentals | `resources/fundamentals/` |
| Legacy migration guide | `resources/migration_guide.md` |
| Best practices and anti-patterns | `resources/best_practices.md` |

## Contributing

Issues and Pull Requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache License 2.0](LICENSE)

© Origin Quantum
