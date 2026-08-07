# Plugin System Utility Functions

This document describes utility functions in the PyQPanda3 plugin system for simplifying common quantum programming tasks.

---

## hadamard_circuit

Quickly create a Hadamard circuit that puts all specified qubits into superposition.

### Function Signature

```python
from pyqpanda_alg.plugin import hadamard_circuit
```

### Parameters

- `qubit_list` (list[int]): List of qubits to apply H gate to

> **Note**: Keyword calls are matched by parameter name (pybind11 binding); parameter names are as listed in this section, e.g. `hadamard_circuit([0, 1, 2])` or `hadamard_circuit(qubit_list=[0, 1, 2])`.

### Returns

- `QCircuit`: Quantum circuit containing H gates

### Example

```python
from pyqpanda_alg.plugin import hadamard_circuit
from pyqpanda3.core import *

# Create Hadamard circuit
qubits = [0, 1, 2]
circuit = hadamard_circuit(qubits)

# Use circuit
prog = QProg()
prog.append(circuit)
prog.append(measure([0, 1, 2], [0, 1, 2]))

# Execute
machine = CPUQVM()
machine.run(prog, 1000)
result = machine.result().get_counts()
print(f"Measurement results: {result}")
# Expected: All qubits have equal probability of being in |0⟩ and |1⟩
```

### Use Cases

#### 1. Create Uniform Superposition

```python
# Create |+⟩^n state
n = 3
circuit = hadamard_circuit(list(range(n)))
```

#### 2. Initialize Quantum Algorithms

```python
# Grover algorithm initialization
circuit = hadamard_circuit([0, 1, 2, 3])
```

#### 3. Quantum Random Number Generation

```python
# Generate quantum random numbers
circuit = hadamard_circuit([0, 1, 2])
prog = QProg()
prog.append(circuit)
prog.append(measure([0, 1, 2], [0, 1, 2]))
```

---

## measure_all

Measure all qubits to corresponding classical bits.

### Function Signature

```python
from pyqpanda_alg.plugin import measure_all
```

### Parameters

- `qubit_list` (list[int]): List of qubits to measure
- `cbit_list` (list[int]): Corresponding list of classical bits

> **Note**: Keyword calls are matched by parameter name (pybind11 binding); parameter names are as listed in this section, e.g. `measure_all([0, 1, 2], [0, 1, 2])` or `measure_all(qubit_list=[0, 1, 2], cbit_list=[0, 1, 2])`.

### Returns

- `QProg`: Quantum program containing measurement operations

### Example

```python
from pyqpanda_alg.plugin import measure_all
from pyqpanda3.core import *

# Create quantum program
prog = QProg()
circuit = QCircuit(3)
circuit << H(0)
circuit << CNOT(0, 1)
circuit << CNOT(1, 2)
prog.append(circuit)

# Measure all qubits
prog << measure_all([0, 1, 2], [0, 1, 2])

# Execute
machine = CPUQVM()
machine.run(prog, 1000)
result = machine.result().get_counts()
print(f"Measurement results: {result}")
```

### Use Cases

#### 1. GHZ State Measurement

```python
# Create GHZ state
circuit = QCircuit(3)
circuit << H(0)
circuit << CNOT(0, 1)
circuit << CNOT(1, 2)

# Measure all qubits
prog = QProg()
prog.append(circuit)
prog << measure_all([0, 1, 2], [0, 1, 2])
```

#### 2. Batch Measurement

```python
# No need to add measurements individually
for i in range(10):
    prog << measure(i, i)  # Tedious approach

# Use measure_all to add all at once
prog << measure_all(list(range(10)), list(range(10)))  # Concise approach
```

---

## apply_QGate

Batch apply the same quantum gate to multiple qubits.

### Function Signature

```python
from pyqpanda_alg.plugin import apply_QGate
```

### Parameters

- `qubits` (list[int]): List of target qubits
- `gate` (QGate): Quantum gate to apply

### Returns

- `QCircuit`: Quantum circuit with batch applied gates

### Example

```python
from pyqpanda_alg.plugin import apply_QGate
from pyqpanda3.core import *

# Batch apply H gate
circuit = QCircuit()
circuit << apply_QGate([0, 1, 2], H)

# Batch apply rotation gates
import numpy as np
angles = [np.pi/4, np.pi/2, np.pi]
for i, angle in enumerate(angles):
    circuit << RY(i, angle)

# Use circuit
prog = QProg()
prog.append(circuit)
```

### Use Cases

#### 1. Initialize All Qubits

```python
# Apply H gate to all qubits
circuit = QCircuit()
circuit << apply_QGate([0, 1, 2, 3], H)
```

#### 2. Parallel Rotations

```python
# Apply multiple rotation gates in parallel
circuit = QCircuit()
for i in range(5):
    circuit << RY(i, np.pi/4)

# Or use loop to batch create
rotations = []
for i in range(5):
    rotations.append(RY(i, np.pi/4))

for rot in rotations:
    circuit << rot
```

#### 3. Layered Gate Operations

```python
# Create layered circuit
circuit = QCircuit()
circuit << apply_QGate([0, 1, 2, 3], H)  # Layer 1: H gate
circuit << apply_QGate([0, 1, 2, 3], X)  # Layer 2: X gate
```

---

## parse_quantum_result_dict

Parse quantum computation results, providing flexible result processing.

### Function Signature

```python
from pyqpanda_alg.plugin import parse_quantum_result_dict
```

### Parameters

- `result` (dict): Measurement result dict — keys are bit strings, values are probabilities summing to `1.0` (e.g. from `machine.result().get_prob_dict()`; raw counts from `get_counts()` must be normalized first)
- `qubit_list` (list[int], required): List of qubits, must match the bit-string length of the result keys
- `select_max` (int, optional, default `-1`): Select top N most frequent results

> **Note**: Keyword calls are matched by parameter name (pybind11 binding); parameter names are as listed in this section, e.g. `parse_quantum_result_dict(result, [0, 1, 2], 5)` or `parse_quantum_result_dict(result=result, qubit_list=[0, 1, 2], select_max=5)`.

### Returns

- `dict`: Parsed results

### Example

```python
from pyqpanda_alg.plugin import parse_quantum_result_dict
from pyqpanda3.core import *

# Execute quantum program
prog = QProg()
circuit = QCircuit(3)
circuit << H(0)
circuit << H(1)
circuit << H(2)
prog.append(circuit)
prog.append(measure([0, 1, 2], [0, 1, 2]))

machine = CPUQVM()
machine.run(prog, 1000)
counts = machine.result().get_counts()
print(f"Raw results: {counts}")

# parse_quantum_result_dict expects probabilities (sum = 1.0), not raw counts
result = machine.result().get_prob_dict()

# Parse results
parsed = parse_quantum_result_dict(
    result,
    [0, 1, 2],
    5  # Keep only top 5 most frequent results
)
print(f"Parsed results: {parsed}")
```

### Use Cases

#### 1. Result Filtering

```python
# Keep only most frequent results
parsed = parse_quantum_result_dict(
    result,
    [0, 1, 2],
    3  # Keep only top 3
)
```

#### 2. Partial Qubit Results

```python
# qubit_list must match the measurement width: measure only the qubits you parse
prog2 = QProg()
prog2 << H(0) << H(1)
prog2.append(measure([0, 1], [0, 1]))
machine.run(prog2, 1000)
result2 = machine.result().get_prob_dict()
parsed = parse_quantum_result_dict(result2, [0, 1], -1)
```

#### 3. Result Sorting

```python
# Sort by frequency
parsed = parse_quantum_result_dict(
    result,
    [0, 1, 2],
    -1
)

# Get most frequent result
most_common = list(parsed.keys())[0]
print(f"Most frequent result: {most_common}")
```

---

## Complete Example

```python
from pyqpanda_alg.plugin import hadamard_circuit, measure_all, apply_QGate, parse_quantum_result_dict
from pyqpanda3.core import *

# 1. Create Hadamard circuit
circuit = hadamard_circuit([0, 1, 2])

# 2. Batch apply additional gates
circuit << apply_QGate([0, 1, 2], X)

# 3. Build complete program
prog = QProg()
prog.append(circuit)

# 4. Measure all qubits
prog << measure_all([0, 1, 2], [0, 1, 2])

# 5. Execute
machine = CPUQVM()
machine.run(prog, 1000)
counts = machine.result().get_counts()
result = machine.result().get_prob_dict()  # probabilities (sum = 1.0), expected by parse_quantum_result_dict

# 6. Parse results
parsed = parse_quantum_result_dict(
    result,
    [0, 1, 2],
    5
)

print(f"Raw counts: {counts}")
print(f"Parsed results: {parsed}")
```

---

## Best Practices

### 1. Use Plugin Functions to Simplify Code

```python
# Not recommended: verbose code
circuit = QCircuit()
circuit << H(0)
circuit << H(1)
circuit << H(2)
circuit << H(3)

# Recommended: use plugin functions
circuit = hadamard_circuit([0, 1, 2, 3])
```

### 2. Combine Plugin Functions

```python
# Create complex initialization circuit
circuit = hadamard_circuit([0, 1, 2, 3])
circuit << apply_QGate([0, 1, 2, 3], X)
```

### 3. Post-process Results

```python
# Use parse_quantum_result_dict for result analysis
# (requires probabilities, sum = 1.0 — use get_prob_dict, not get_counts)
result = machine.result().get_prob_dict()

# Get most frequent result
parsed = parse_quantum_result_dict(result, [0, 1, 2], 1)
most_common = list(parsed.keys())[0]

# Calculate probability
total_shots = sum(result.values())
probability = parsed[most_common] / total_shots

print(f"Most frequent result: {most_common}, probability: {probability:.2%}")
```

---

## See Also

- [Basic Gates](core/gates.md) - Basic quantum gate operations
- [Measurement Operations](core/measurement.md) - Measurement operations
- [Utilities](utils/index.md) - General utility functions
- [API Reference Index](index.md) - Complete API documentation index