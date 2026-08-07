# Circuit Concepts - Quantum Circuit Analysis and Optimization

## Overview

Quantum circuits are the fundamental representation of quantum algorithms. Understanding circuit metrics, compilation, and optimization is essential for efficient quantum computation. This document covers:

- **Circuit Depth**: Measure of circuit complexity and execution time
- **Gate Count**: Resource quantification for quantum operations
- **Circuit Transpilation**: Mapping logical circuits to physical hardware
- **SWAP Insertion**: Managing limited qubit connectivity
- **Circuit Optimization**: Reducing gate count and depth
- **PyQPanda3 Tools**: Practical implementation

## Table of Contents

1. [Circuit Depth](#circuit-depth)
2. [Gate Count](#gate-count)
3. [Circuit Transpilation](#circuit-transpilation)
4. [SWAP Insertion](#swap-insertion)
5. [Circuit Optimization](#circuit-optimization)
6. [PyQPanda3 Tools](#pyqpanda3-tools)

---

## Circuit Depth

### Definition

**Circuit Depth** is the length of the longest path of quantum gates from any input qubit to any output qubit when the circuit is represented as a directed acyclic graph (DAG).

### Formal Definition

For a quantum circuit C, the depth d(C) is defined as:

```
d(C) = max(number of gates on the longest critical path)
```

where a critical path is a sequence of gates where each gate depends on the output of the previous gate.

### Multi-Qubit Gate Depth

When counting depth for multi-qubit gates:
- **Single-qubit gate**: Counts as 1 for the qubit it operates on
- **Two-qubit gate (CNOT, CZ)**: Counts as 1 for **both** qubits involved

### Depth Calculation Examples

#### Example 1: Sequential Circuit
```
Qubit 0: ──H─────■─────
                  │
Qubit 1: ────────X─────

Depth: 2 (H:1, CNOT:1 for qubit 0; CNOT:1 for qubit 1)
```

#### Example 2: Parallel Operations
```
Qubit 0: ──H─────■─────
              │
Qubit 1: ──H───■─────

Qubit 2: ──H──────────

Depth: 2 (All H gates in parallel:1, CNOT:1)
```

#### Example 3: Dependent Operations
```
Qubit 0: ──H─────■─────■─────
              │     │
Qubit 1: ───────X─────X─────

Depth: 3 (H:1, CNOT₁:1, CNOT₂:1)
```

#### Example 4: Complex Circuit
```
Qubit 0: ──H─────■─────RY(θ)───
              │
Qubit 1: ────H─■─────RX(φ)───

Qubit 2: ──RY(α)──────────────

Depth Analysis:
- Qubit 0: H(1) → CNOT(2) → RY(3) = depth 3
- Qubit 1: H(1) → CNOT(2) → RX(3) = depth 3
- Qubit 2: RY(1) = depth 1

Circuit Depth: 3 (maximum of all qubits)
```

### Importance of Circuit Depth

1. **Decoherence**: Quantum states degrade over time. Shallower circuits experience less decoherence.
2. **Gate Errors**: Each gate has a probability of error. Fewer layers = higher success probability.
3. **Execution Time**: Depth directly correlates with execution time on real hardware.
4. **Algorithmic Complexity**: Depth characterizes the time complexity of quantum algorithms.

### Depth vs. Qubit Count Trade-off

| Algorithm | Typical Depth | Typical Qubits | Trade-off |
|-----------|--------------|----------------|-----------|
| Shor's Algorithm | O(n³) | O(n) | Deep circuit, few qubits |
| Grover's Algorithm | O(√N) | O(log N) | Moderate depth |
| VQE | O(p·n) | O(n) | Shallow, variational |
| QAOA | O(p·n) | O(n) | Shallow, parameterized |

Where p is the number of layers and n is the number of qubits.

### PyQPanda3 Depth Analysis

```python
from pyqpanda3.core import *
import numpy as np

def analyze_depth_example():
    """
    Example showing circuit depth calculation
    """
    prog = QProg(3)
    circuit = QCircuit()

    # Layer 1: Parallel gates (depth = 1)
    circuit << H(0)
    circuit << H(1)
    circuit << RY(2, np.pi/4)

    # Layer 2: CNOT (depth = 2)
    circuit << CNOT(0, 1)

    # Layer 3: Parallel rotations (depth = 3)
    circuit << RY(0, np.pi/2)
    circuit << RX(1, np.pi/4)

    prog.append(circuit)
    prog.append(measure([0, 1, 2], [0, 1, 2]))

    # Total depth: 3 layers
    return prog

# The circuit structure is:
# Q0: H(1) → CNOT(2) → RY(3)
# Q1: H(1) → CNOT(2) → RX(3)
# Q2: RY(1)
#
# Circuit Depth: 3 (longest path on Q0 or Q1)
```

---

## Gate Count

### Definition

**Gate Count** is the total number of elementary gates in a quantum circuit. This is a measure of the circuit's resource requirements.

### Single-Qubit vs Two-Qubit Gates

| Gate Type | Example | Cost Factor | Reason |
|-----------|---------|-------------|--------|
| Single-qubit | H, X, Y, Z, RX, RY, RZ | 1 | Fast, high fidelity |
| Two-qubit | CNOT, CZ, SWAP | 10-100 | Slower, lower fidelity |

**Two-qubit gates are significantly more expensive** because:
- They require precise control of qubit interactions
- Gate times are typically 10-100× longer
- Fidelity is typically 10-100× lower
- They are the bottleneck for NISQ devices

### Gate Complexity Analysis

#### Example: Bell State
```
Circuit: H(0) → CNOT(0, 1)

Gate Count:
- Single-qubit: 1 (H)
- Two-qubit: 1 (CNOT)
- Total: 2 gates

Weighted Cost: 1 × 1 + 1 × 50 = 51 units
```

#### Example: GHZ State (3 qubits)
```
Circuit: H(0) → CNOT(0, 1) → CNOT(1, 2)

Gate Count:
- Single-qubit: 1 (H)
- Two-qubit: 2 (CNOT × 2)
- Total: 3 gates

Weighted Cost: 1 × 1 + 2 × 50 = 101 units
```

#### Example: QAOA Layer (3 qubits)
```
Problem Unitary: CNOT(0,1) → RZ(1,θ) → CNOT(0,1)
               → CNOT(1,2) → RZ(2,θ) → CNOT(1,2)
Mixer Unitary: RX(0,β) → RX(1,β) → RX(2,β)

Gate Count per QAOA layer:
- Single-qubit: 3 (RX gates) + 2 (RZ gates) = 5
- Two-qubit: 4 (CNOT gates)
- Total: 9 gates

Weighted Cost per layer: 5 × 1 + 4 × 50 = 205 units
```

### Gate Count Scaling

For n qubits:

| Operation | Single-Qubit Gates | Two-Qubit Gates | Total |
|-----------|-------------------|-----------------|-------|
| Hadamard Transform | n | 0 | n |
| All-to-all Entanglement | 0 | n(n-1)/2 | O(n²) |
| Nearest-neighbor Entanglement | 0 | n-1 | O(n) |
| QAOA (p layers) | pn | 2p(n-1) | O(pn) |
| Quantum Fourier Transform | n | n(n-1)/2 | O(n²) |

### PyQPanda3 Gate Counting

```python
from pyqpanda3.core import *
import numpy as np

def count_gates_example():
    """
    Example of manual gate counting
    """
    prog = QProg(3)
    circuit = QCircuit()

    # Single-qubit gates
    single_qubit_count = 0
    two_qubit_count = 0

    # Add gates and track counts
    circuit << H(0)
    single_qubit_count += 1

    circuit << H(1)
    single_qubit_count += 1

    circuit << CNOT(0, 1)
    two_qubit_count += 1

    circuit << CNOT(1, 2)
    two_qubit_count += 1

    circuit << RY(0, np.pi/4)
    single_qubit_count += 1

    circuit << RY(1, np.pi/2)
    single_qubit_count += 1

    prog.append(circuit)

    print(f"Single-qubit gates: {single_qubit_count}")
    print(f"Two-qubit gates: {two_qubit_count}")
    print(f"Total gates: {single_qubit_count + two_qubit_count}")

    return prog

# Output:
# Single-qubit gates: 4
# Two-qubit gates: 2
# Total gates: 6
```

---

## Circuit Transpilation

### Overview

**Circuit Transpilation** is the process of transforming a high-level quantum circuit into a low-level circuit that can execute on specific quantum hardware.

### Transpilation Pipeline

```
Logical Circuit
      ↓
1. Gate Decomposition (arbitrary gates → basis set)
      ↓
2. Qubit Mapping (logical qubits → physical qubits)
      ↓
3. Routing (insert SWAPs for connectivity)
      ↓
4. Optimization (gate cancellation, merging)
      ↓
Physical Circuit
```

### Hardware Mapping: Logical to Physical Qubits

#### Problem
Quantum algorithms are written using **logical qubits** (q0, q1, q2, ...), but hardware has **physical qubits** with specific connectivity constraints.

#### Example Mapping

**Logical Circuit:**
```
q0: ──H─────■─────
            │
q1: ────────X─────
```

**Physical Qubit Layout (Linear Chain):**
```
Q0 ── Q1 ── Q2 ── Q3 ── Q4
```

**Possible Mappings:**
```
Option 1: q0 → Q0, q1 → Q1
Option 2: q0 → Q2, q1 → Q3
Option 3: q0 → Q0, q1 → Q2 (requires routing!)
```

### Topology-Aware Compilation

#### Hardware Topologies

| Topology | Description | Avg. Distance | Example Hardware |
|----------|-------------|---------------|------------------|
| **Linear** | Qubits in a line | O(n) | Early superconducting |
| **Ring** | Qubits in a circle | O(n/2) | Ion traps |
| **2D Grid** | Qubits on a grid | O(√n) | Google Sycamore |
| **Heavy-Hex** | Hexagonal with extra | O(√n) | IBM Quantum |
| **All-to-All** | Fully connected | 1 | Ion traps (ideal) |

#### Example: 2D Grid Topology

```
Q0 ── Q1 ── Q2
│     │     │
Q3 ── Q4 ── Q5
│     │     │
Q6 ── Q7 ── Q8

Connectivity: Each qubit connected to 2-4 neighbors
```

**Circuit requiring CNOT(q0, q8):**
```
Without routing: IMPOSSIBLE (q0 and q8 not connected)

With routing: Insert SWAPs
CNOT(q0,q8) → SWAP(q0,q3) → SWAP(q3,q6) → ... → CNOT(q6,q8)
```

### Gate Decomposition

#### Arbitrary Gates to Basis Set

Most hardware supports a limited **basis gate set**. Common basis sets:

1. **{H, S, CNOT}** - Clifford gates (not universal)
2. **{H, T, CNOT}** - Universal (Clifford + T)
3. **{RX, RY, RZ, CNOT}** - Universal with continuous parameters
4. **{RZ(θ), SX, XX(θ)}** - Superconducting hardware

#### Decomposition Example: Arbitrary Rotation

**Arbitrary single-qubit gate U(α, β, γ):**
```
U(α, β, γ) = RZ(α) · RY(β) · RZ(γ)
```

**In PyQPanda3:**
```python
# Arbitrary rotation decomposed into basis gates
def arbitrary_rotation(qubit, alpha, beta, gamma):
    circuit = QCircuit()
    circuit << RZ(qubit, alpha)
    circuit << RY(qubit, beta)
    circuit << RZ(qubit, gamma)
    return circuit
```

#### Decomposition Example: Two-Qubit Gate

Any two-qubit gate can be decomposed into at most **3 CNOTs**:

```
U = (A₁ ⊗ A₂) · CNOT · (B₁ ⊗ B₂) · CNOT · (C₁ ⊗ C₂) · CNOT · (D₁ ⊗ D₂)
```

Where A₁, A₂, B₁, B₂, C₁, C₂, D₁, D₂ are single-qubit gates.

### PyQPanda3 Transpilation

```python
from pyqpanda3.core import *
import numpy as np

def transpilation_example():
    """
    Example of circuit structure for transpilation
    """
    prog = QProg(4)
    circuit = QCircuit()

    # Logical circuit with arbitrary connectivity
    circuit << H(0)
    circuit << H(1)
    circuit << CNOT(0, 1)  # Adjacent - OK
    circuit << CNOT(1, 2)  # Adjacent - OK
    circuit << CNOT(0, 3)  # Non-adjacent - needs SWAP routing

    prog.append(circuit)
    prog.append(measure([0, 1, 2, 3], [0, 1, 2, 3]))

    return prog

# Note: PyQPanda3 CPUQVM handles transpilation automatically
# For real hardware, use QCloud with topology specification
```

---

## SWAP Insertion

### The Connectivity Problem

Quantum hardware typically has **limited qubit connectivity**. Two-qubit gates can only be applied to physically connected qubits.

### SWAP Gate

The SWAP gate exchanges the states of two qubits:

```
SWAP|ab⟩ = |ba⟩
```

**Decomposition into CNOTs:**
```
SWAP(a, b) = CNOT(a, b) · CNOT(b, a) · CNOT(a, b)
```

**Cost:** 3 CNOTs = 3 × 50 = 150 weighted units

### SWAP Insertion Strategy

#### Problem: CNOT Between Non-Adjacent Qubits

**Hardware Topology (Linear):**
```
Q0 ── Q1 ── Q2 ── Q3
```

**Required Operation:**
```
CNOT(Q0, Q3)  # Not directly connected!
```

**Solution: Route with SWAPs**
```
Initial: State |ψ⟩₀ on Q0, State |φ⟩₃ on Q3

Step 1: SWAP(Q2, Q3)
Q0 ── Q1 ── Q3 ── Q2
State |φ⟩₃ moves to Q2

Step 2: SWAP(Q1, Q2)
Q0 ── Q2 ── Q3 ── Q1
State |φ⟩₃ moves to Q1

Step 3: CNOT(Q0, Q1)
Now Q0 and Q1 are connected! Apply CNOT

Step 4: SWAP back (reverse of steps 2, 1)
```

### SWAP Cost Analysis

| Distance | SWAPs Needed | CNOTs Total | Weighted Cost |
|----------|--------------|-------------|---------------|
| 1 (adjacent) | 0 | 1 | 50 |
| 2 | 1 | 1 + 3 = 4 | 200 |
| 3 | 2 | 1 + 6 = 7 | 350 |
| d | d-1 | 1 + 3(d-1) | 50 + 150(d-1) |

**Example:** CNOT between qubits separated by distance 3:
- Requires 2 SWAPs
- Total: 1 CNOT + 6 CNOTs (for SWAPs) = 7 CNOTs
- Cost: 7 × 50 = 350 units

### Routing Algorithms

#### 1. Nearest-Neighbor Routing

```python
def route_cnot_linear(control, target, num_qubits):
    """
    Find SWAP path for linear topology
    Returns list of SWAPs to perform
    """
    swaps = []

    # Bring qubits together
    while abs(control - target) > 1:
        if control < target:
            # Move target left
            swaps.append((target - 1, target))
            target -= 1
        else:
            # Move target right
            swaps.append((target, target + 1))
            target += 1

    return swaps

# Example: CNOT(0, 3) on 4 qubits
# swaps = [(2, 3), (1, 2)]  # Move Q3 → Q2 → Q1
```

#### 2. Minimal Routing

Find the shortest path in the hardware graph:

```python
def find_swap_path(hardware_graph, start, end):
    """
    BFS to find shortest path
    hardware_graph: adjacency list
    """
    from collections import deque

    queue = deque([(start, [])])
    visited = {start}

    while queue:
        node, path = queue.popleft()

        if node == end:
            return path

        for neighbor in hardware_graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [(node, neighbor)]))

    return None  # No path found

# Example: Linear chain Q0-Q1-Q2-Q3
# graph = {0: [1], 1: [0, 2], 2: [1, 3], 3: [2]}
# find_swap_path(graph, 0, 3) returns [(0,1), (1,2), (2,3)]
```

### PyQPanda3 SWAP Example

```python
from pyqpanda3.core import *

def swap_routing_example():
    """
    Manual SWAP insertion for non-adjacent CNOT
    """
    prog = QProg(4)
    circuit = QCircuit()

    # Want: CNOT(0, 3) on linear topology Q0-Q1-Q2-Q3

    # Step 1: Move state from Q3 to Q2
    circuit << SWAP(2, 3)

    # Step 2: Move state from Q2 to Q1
    circuit << SWAP(1, 2)

    # Step 3: Now Q0 and Q1 are adjacent - perform CNOT
    circuit << CNOT(0, 1)

    # Step 4: SWAP back (reverse order)
    circuit << SWAP(1, 2)
    circuit << SWAP(2, 3)

    prog.append(circuit)
    prog.append(measure([0, 1, 2, 3], [0, 1, 2, 3]))

    return prog

# Total: 2 SWAPs + 1 CNOT + 2 SWAPs = 4 SWAPs + 1 CNOT
# = 4×3 + 1 = 13 CNOTs total
```

---

## Circuit Optimization

### Overview

**Circuit Optimization** reduces gate count and depth without changing the computation. This is crucial for NISQ devices where gate errors accumulate.

### Optimization Techniques

#### 1. Gate Cancellation

Remove adjacent gates that are inverses of each other:

```
H·H = I    (Hadamard is self-inverse)
X·X = I    (Pauli gates are self-inverse)
Y·Y = I
Z·Z = I
CNOT·CNOT = I
```

**Example:**
```
Before: H(0) · X(0) · H(0) · H(0)
After:  H(0) · X(0)           (H·H = I)
```

**Before and After:**
```
Before: ──H──X──H──H──
After:  ──H──X──────
```

#### 2. Gate Merging

Combine consecutive rotation gates of the same type:

```
RY(α) · RY(β) = RY(α + β)
RX(α) · RX(β) = RX(α + β)
RZ(α) · RZ(β) = RZ(α + β)
```

**Example:**
```
Before: RY(0, π/4) · RY(0, π/2)
After:  RY(0, 3π/4)
```

**Proof:**
```
RY(α) · RY(β) = exp(-iαY/2) · exp(-iβY/2)
               = exp(-i(α+β)Y/2)
               = RY(α + β)
```

#### 3. Commutation Rules

Reorder gates to enable more optimization:

**Commuting Gates:**
```
[RX(θ), RX(φ)] = 0        (same-axis rotations commute)
[RY(θ), RY(φ)] = 0
[RZ(θ), RZ(φ)] = 0
[H, Z] = 0                (H and Z on DIFFERENT qubits commute)
[CNOT(c, t₁), CNOT(c, t₂)] = 0  (same control, different targets)
```

**Non-Commuting Gates:**
```
[RX(θ), RY(φ)] ≠ 0        (different-axis rotations don't commute)
[H, X] ≠ 0                (H and X on SAME qubit don't commute)
```

**Example of Commutation:**
```
Before: H(0) · H(1) · CNOT(0, 1) · Z(0) · H(0)
Optimization:
1. H(1) commutes with CNOT(0,1) → H(0) · CNOT(0,1) · H(1) · Z(0) · H(0)
2. Z(0) commutes with CNOT(0,1) → H(0) · Z(0) · CNOT(0,1) · H(1) · H(0)
3. H·Z = X·H (identity) → H(0) · X(0) · H(0) · CNOT(0,1) · H(1) · H(0)
4. H·X·H = Z → Z(0) · CNOT(0,1) · I · H(1)
5. Result: Z(0) · CNOT(0,1) · H(1)
```

#### 4. Peephole Optimization

Examine small windows of the circuit and apply local optimizations:

**Pattern Matching:**
```
Pattern: H · CNOT · H
Replace with: CZ

Proof:
(H ⊗ H) · CNOT · (H ⊗ H) = CZ
```

**Example:**
```
Before: H(0) · H(1) · CNOT(0, 1) · H(0) · H(1)
After:  CZ(0, 1)
```

### Optimization Examples

#### Example 1: Redundant Hadamards

**Before:**
```
Q0: ──H───CNOT───H───H───
              │
Q1: ─────────X──────────
```

**After (cancel H·H):**
```
Q0: ──H───CNOT───────
              │
Q1: ─────────X──────
```

#### Example 2: Merge Rotations

**Before:**
```
Q0: ──RY(π/4)───RY(π/2)───RY(π/8)───
```

**After (merge all three):**
```
Q0: ──RY(7π/8)────────────────────────
```

Calculation: π/4 + π/2 + π/8 = 2π/8 + 4π/8 + π/8 = 7π/8

#### Example 3: CNOT Cancellation

**Before:**
```
Q0: ──■───────■───────
      │       │
Q1: ──X───────X───────
```

**After (CNOT·CNOT = I):**
```
Q0: ─────────────────────

Q1: ─────────────────────
```

#### Example 4: Complex Optimization

**Before:**
```
Q0: ──H──CNOT──H──X──H──CNOT──H──Z──H──
         │              │
Q1: ─────X──────────────X──────────────
```

**Step-by-step optimization:**

1. Pattern: H·CNOT·H on q0 = CZ(0,1)·H(0)
   ```
   Q0: ──CZ──H──X──H──CNOT──H──Z──H──
          │              │
   Q1: ────X──────────────X──────────
   ```

2. X·H = H·Z (identity)
   ```
   Q0: ──CZ──H──H──Z──CNOT──H──Z──H──
          │              │
   Q1: ────X──────────────X──────────
   ```

3. H·H = I
   ```
   Q0: ──CZ──Z──CNOT──H──Z──H──
          │          │
   Q1: ────X──────────X──────────
   ```

4. CZ·Z on control = Z·CZ
   ```
   Q0: ──Z──CZ──CNOT──H──Z──H──
              │          │
   Q1: ───────X──────────X──────
   ```

### PyQPanda3 Optimization Example

```python
from pyqpanda3.core import *
import numpy as np

def optimize_circuit_example():
    """
    Example showing manual circuit optimization
    """
    prog = QProg(2)
    circuit = QCircuit()

    # UNOPTIMIZED circuit
    circuit << H(0)
    circuit << RY(0, np.pi/4)
    circuit << RY(0, np.pi/2)  # Can merge with above
    circuit << CNOT(0, 1)
    circuit << CNOT(0, 1)      # Cancels with above
    circuit << H(0)
    circuit << H(0)            # Cancels with above

    prog.append(circuit)
    prog.append(measure([0, 1], [0, 1]))

    return prog

# OPTIMIZED version:
def optimized_circuit():
    prog = QProg(2)
    circuit = QCircuit()

    # After optimization:
    # - H(0) remains
    # - RY(0, 3π/4) (merged rotations)
    # - CNOTs canceled
    # - H(0)·H(0) canceled

    circuit << H(0)
    circuit << RY(0, 3*np.pi/4)

    prog.append(circuit)
    prog.append(measure([0, 1], [0, 1]))

    return prog
```

---

## PyQPanda3 Tools

### QCircuit vs QProg

PyQPanda3 provides two main classes for building quantum circuits:

#### QCircuit - Building Circuits

```python
from pyqpanda3.core import *
import numpy as np

# QCircuit is for building reusable circuit components
circuit = QCircuit()

# Add gates using the << operator
circuit << H(0)
circuit << CNOT(0, 1)
circuit << RY(1, np.pi/4)

# Can be nested and combined
sub_circuit = QCircuit()
sub_circuit << X(0) << Y(1)

circuit.append(sub_circuit)
```

#### QProg - Complete Programs

```python
# QProg represents a complete quantum program
prog = QProg(3)  # Allocate 3 qubits

# Build circuit
circuit = QCircuit()
circuit << H(0) << CNOT(0, 1) << CNOT(1, 2)

# Add circuit to program
prog.append(circuit)

# Add measurement
prog.append(measure([0, 1, 2], [0, 1, 2]))

# Run the program
machine = CPUQVM()
machine.run(prog, 1000)
result = machine.result().get_counts()
```

### Practical Examples

#### Example 1: Variational Circuit (VQE/QAOA pattern)

```python
from pyqpanda3.core import *
import numpy as np

def variational_layer(params, n_qubits):
    """
    Creates a variational layer for VQE/QAOA

    params: list of 2*n parameters [theta_0, ..., theta_{n-1}, beta_0, ..., beta_{n-1}]
    n_qubits: number of qubits
    """
    prog = QProg(n_qubits)
    circuit = QCircuit()

    # Problem Hamiltonian (ZZ interactions)
    for i in range(n_qubits - 1):
        circuit << CNOT(i, i + 1)
        circuit << RZ(i + 1, params[i])
        circuit << CNOT(i, i + 1)

    # Mixer Hamiltonian (X rotations)
    for i in range(n_qubits):
        circuit << RX(i, params[n_qubits + i])

    prog.append(circuit)
    return prog

# Usage: QAOA with p=2 layers
def qaoa_circuit(n_qubits, p_layers):
    prog = QProg(n_qubits)

    # Initial state: equal superposition
    circuit = QCircuit()
    for i in range(n_qubits):
        circuit << H(i)
    prog.append(circuit)

    # Alternating layers
    for layer in range(p_layers):
        params = np.random.rand(2 * n_qubits) * 2 * np.pi
        layer_prog = variational_layer(params, n_qubits)
        prog.append(layer_prog)

    # Measurement
    prog.append(measure(list(range(n_qubits)), list(range(n_qubits))))

    return prog
```

#### Example 2: Measuring Circuit Depth

```python
def calculate_circuit_depth(prog):
    """
    Manual depth calculation for a PyQPanda3 program
    Note: This is a simplified example
    """
    # For accurate depth analysis, you would need to:
    # 1. Parse the circuit structure
    # 2. Build a DAG of gate dependencies
    # 3. Find the longest path

    # This example shows the concept
    # In practice, use the framework's built-in analysis tools

    depth = 0
    # ... analysis code ...

    return depth
```

#### Example 3: Gate Counting

```python
def count_gates(circuit):
    """
    Count single and two-qubit gates in a circuit
    """
    single_qubit = 0
    two_qubit = 0

    # Iterate through circuit gates
    # (This is conceptual - actual implementation depends on PyQPanda3 internals)

    # For each gate in circuit:
    # if gate.num_qubits() == 1:
    #     single_qubit += 1
    # elif gate.num_qubits() == 2:
    #     two_qubit += 1

    return {
        'single_qubit': single_qubit,
        'two_qubit': two_qubit,
        'total': single_qubit + two_qubit
    }
```

#### Example 4: Complete Workflow

```python
from pyqpanda3.core import *
import numpy as np

def complete_workflow_example():
    """
    Complete example: Create, analyze, and run a quantum circuit
    """
    # Step 1: Create the circuit
    n_qubits = 4
    prog = QProg(n_qubits)
    circuit = QCircuit()

    # Step 2: Build the circuit (GHZ state)
    circuit << H(0)
    for i in range(n_qubits - 1):
        circuit << CNOT(i, i + 1)

    # Step 3: Add to program and measurement
    prog.append(circuit)
    prog.append(measure(list(range(n_qubits)), list(range(n_qubits))))

    # Step 4: Analyze gate count (manual tracking)
    gate_count = {
        'H': 1,
        'CNOT': n_qubits - 1,
        'total': n_qubits
    }

    # Step 5: Calculate depth (conceptual)
    # GHZ depth = n_qubits (sequential CNOTs)
    depth = n_qubits

    print(f"Circuit Statistics:")
    print(f"  Qubits: {n_qubits}")
    print(f"  Single-qubit gates: {gate_count['H']}")
    print(f"  Two-qubit gates: {gate_count['CNOT']}")
    print(f"  Total gates: {gate_count['total']}")
    print(f"  Circuit depth: {depth}")

    # Step 6: Execute
    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    print(f"\nMeasurement results:")
    for state, count in sorted(result.items()):
        print(f"  |{state}⟩: {count}")

    return prog, result

# Run the example
if __name__ == "__main__":
    complete_workflow_example()
```

### Best Practices

1. **Use QCircuit for reusable components**
   - Create sub-circuits for repeated patterns
   - Combine sub-circuits into larger programs

2. **Use QProg for complete programs**
   - Includes qubit allocation
   - Adds measurement at the end
   - Ready for execution

3. **Track gate counts manually**
   - Useful for cost estimation
   - Helps identify optimization opportunities

4. **Consider circuit depth**
   - Keep circuits shallow for NISQ devices
   - Use parallel gates when possible

5. **Minimize two-qubit gates**
   - They're the primary source of error
   - Consider circuit optimization

---

## Summary

### Key Takeaways

1. **Circuit Depth**
   - Longest path from input to output
   - Multi-qubit gates count for all involved qubits
   - Directly impacts execution time and decoherence

2. **Gate Count**
   - Single-qubit gates are cheap
   - Two-qubit gates are 10-100× more expensive
   - Weighted cost: total = single + 50×two-qubit

3. **Circuit Transpilation**
   - Decompose arbitrary gates to basis set
   - Map logical qubits to physical qubits
   - Route for hardware connectivity constraints

4. **SWAP Insertion**
   - Required for non-adjacent operations
   - Each SWAP costs 3 CNOTs
   - Cost scales linearly with distance

5. **Circuit Optimization**
   - Gate cancellation: H·H = I, X·X = I
   - Gate merging: RY(α)·RY(β) = RY(α+β)
   - Commutation: reorder to enable optimization
   - Peephole: pattern-based optimization

### Quick Reference

| Concept | Formula/Rule | Example |
|---------|--------------|---------|
| Depth | longest path | Sequential: d, Parallel: 1 |
| Weighted Cost | single + 50×two | 1H + 1CNOT = 51 |
| SWAP depth | 3 CNOTs | SWAP = 3×50 = 150 |
| Rotation merge | R(α)·R(β) = R(α+β) | RY(π/4)·RY(π/2) = RY(3π/4) |
| CNOT cancellation | CNOT·CNOT = I | Remove pairs |
| Self-inverse | H·H = X·X = Y·Y = Z·Z = I | Cancel adjacent pairs |

---

## Further Reading

- PyQPanda3 Documentation: [https://qcloud.originqc.com.cn/document/pyqpanda3-docs/](https://qcloud.originqc.com.cn/document/pyqpanda3-docs/)
- Quantum Circuit Optimization: "Synthesis of Quantum Logic Circuits" (Shende, Bullock, Markov)
- Qiskit Transpiler: [https://qiskit.org/documentation/apidoc/transpiler.html](https://qiskit.org/documentation/apidoc/transpiler.html)
- Circuit Depth and Complexity: Nielsen & Chuang, Chapter 4.5
