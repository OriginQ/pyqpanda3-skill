# Migration Guide: PyQPanda to pyqpanda3

## Overview

This guide helps migrate code from the legacy `pyqpanda` framework to modern `pyqpanda3`.

## Import Changes

| Legacy | Modern |
|--------|--------|
| `from pyqpanda import *` | `from pyqpanda3.core import *` |

## Key API Changes

### Machine Initialization
```python
# Legacy
machine = init_quantum_machine(QMachineType.CPU)

# Modern
machine = CPUQVM()
```

### Qubit Allocation
```python
# Legacy
q = qAlloc()
qvec = qAlloc_many(3)

# Modern
# Qubits are integer indices, allocated via QProg(n)
prog = QProg(3)  # allocates qubits 0, 1, 2
prog << H(0) << CNOT(0, 1)  # use integer indices
```

### Measurement
```python
# Legacy
res = PMeasure(q, 0)

# Modern
prog.append(measure([0, 1], [0, 1]))
```

### Circuit Construction
```python
# Legacy
prog = QProg()
prog << H(q) << CNOT(q, qvec[0])

# Modern
prog = QProg(2)
prog << H(0) << CNOT(0, 1)
```

### Cleanup
```python
# Legacy - manual cleanup required
finalize_quantum_machine(machine)

# Modern - automatic resource management
# No cleanup needed
```

### Var Class (Deprecated)
```python
# Legacy - Var class
theta = Var('theta')
circuit << RX(q, theta)

# Modern - use parameter lists
def circuit_with_params(params):
    circuit = QCircuit()
    circuit << RX(0, params[0])
    return circuit
```

## Common Errors and Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `NameError: name 'CNOT' is not defined` | Wrong import | Use `from pyqpanda3.core import *` |
| `ImportError: cannot import name 'Var'` | Var removed | Use parameter lists instead |
| `AttributeError: 'CPUQVM' object has no attribute 'init'` | Calling .init() | Remove `.init()`, use `CPUQVM()` directly |
