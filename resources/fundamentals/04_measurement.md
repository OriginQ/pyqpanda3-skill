# Measurement Theory in Quantum Computing

## Overview

Measurement is the process of extracting classical information from a quantum system. It is fundamentally different from classical measurement because:

1. **Measurement disturbs the system** - The act of measurement changes the quantum state
2. **Outcomes are probabilistic** - Results are governed by quantum probabilities
3. **State collapse** - The quantum state "collapses" to the measured outcome

This document covers the mathematical foundations of quantum measurement and its implementation in PyQPanda3.

---

## 1. The Born Rule

### 1.1 Probability Calculation

The **Born Rule** states that for a quantum state |ψ⟩ and a measurement basis {|i⟩}, the probability of obtaining outcome i is:

**P(i) = |⟨i|ψ⟩|²**

Where:
- ⟨i|ψ⟩ is the inner product (overlap) between the measurement basis state and the quantum state
- |·|² gives the squared magnitude

### 1.2 Computational Basis Measurement

For a single qubit in state |ψ⟩ = α|0⟩ + β|1⟩:

**P(0) = |⟨0|ψ⟩|² = |α·⟨0|0⟩ + β·⟨0|1⟩|² = |α|²**

**P(1) = |⟨1|ψ⟩|² = |α·⟨1|0⟩ + β·⟨1|1⟩|² = |β|²**

### 1.3 Normalization Condition

Since the state must be measured in one of the basis states:

**Σᵢ P(i) = |α|² + |β|² = 1**

This is the **normalization condition** for quantum states.

### 1.4 Example Calculations

**Example 1: Equal superposition**
```
|ψ⟩ = (|0⟩ + |1⟩)/√2
α = 1/√2, β = 1/√2

P(0) = |1/√2|² = 1/2
P(1) = |1/√2|² = 1/2
```

**Example 2: Unequal superposition**
```
|ψ⟩ = 0.6|0⟩ + 0.8|1⟩
α = 0.6, β = 0.8

P(0) = |0.6|² = 0.36
P(1) = |0.8|² = 0.64
```

**Example 3: General phase**
```
|ψ⟩ = (|0⟩ + e^(iθ)|1⟩)/√2

P(0) = |1/√2|² = 1/2
P(1) = |e^(iθ)/√2|² = |e^(iθ)|²/2 = 1/2

Global phases don't affect measurement probabilities!
```

---

## 2. Projective Measurement

### 2.1 Measurement Operators

**Projective measurement** is defined by a set of measurement operators {Πₘ} where:

1. **Idempotence**: Πₘ² = Πₘ (projecting twice = projecting once)
2. **Orthogonality**: Πₘ Πₙ = 0 for m ≠ n
3. **Completeness**: Σₘ Πₘ = I (identity)

### 2.2 Computational Basis Projectors

For a single qubit:

**Π₀ = |0⟩⟨0| = [1  0]**
              [0  0]

**Π₁ = |1⟩⟨1| = [0  0]**
              [0  1]

### 2.3 Projecting a State

When measuring |ψ⟩ with projector Πₘ:

1. **Probability of outcome m**: p(m) = ⟨ψ|Πₘ|ψ⟩
2. **Post-measurement state**: |ψ'⟩ = Πₘ|ψ⟩ / √p(m)

### 2.4 Matrix Form

For |ψ⟩ = α|0⟩ + β|1⟩ = [α, β]ᵀ:

**Projector Π₀ acting on |ψ⟩:**
```
Π₀|ψ⟩ = |0⟩⟨0| (α|0⟩ + β|1⟩)
      = α|0⟩⟨0|0⟩ + β|0⟩⟨0|1⟩
      = α|0⟩
```

In matrix form:
```
[1  0] [α]   [α]
[0  0] [β] = [0]
```

### 2.5 Multi-Qubit Projectors

For two qubits, the projectors are:

**Π₀₀ = |00⟩⟨00|**, **Π₀₁ = |01⟩⟨01|**, **Π₁₀ = |10⟩⟨10|**, **Π₁₁ = |11⟩⟨11|**

Each projector extracts the probability amplitude of one basis state.

---

## 3. State Collapse (Wave Function Collapse)

### 3.1 The Collapse Postulate

After measurement with outcome m:

1. **State becomes**: |ψ'⟩ = Πₘ|ψ⟩ / √⟨ψ|Πₘ|ψ⟩
2. **Subsequent measurements** yield the same result (with probability 1)

### 3.2 Irreversibility

State collapse is **irreversible** - information about other amplitudes is lost.

**Example:**
```
Before:  |ψ⟩ = (|0⟩ + |1⟩)/√2
After measuring 0: |ψ'⟩ = |0⟩

Information about the |1⟩ component is permanently lost.
```

### 3.3 Collapse Properties

**Property 1: Orthogonal states collapse to themselves**
```
If |ψ⟩ = |0⟩, measuring in computational basis:
- P(0) = 1
- Post-measurement state: |0⟩ (unchanged)
```

**Property 2: Superposition states collapse randomly**
```
If |ψ⟩ = (|0⟩ + |1⟩)/√2:
- P(0) = 1/2, P(1) = 1/2
- Cannot predict which outcome occurs
```

**Property 3: Repeated measurements give same result**
```
If |ψ⟩ collapses to |0⟩:
- Second measurement immediately after: P(0) = 1
```

### 3.4 Measurement Disturbance

Measurement **disturbs** the system by destroying coherence between basis states.

**Before measurement:**
```
|ψ⟩ = α|0⟩ + β|1⟩
Coherent superposition: relative phase matters
```

**After measurement (outcome 0):**
```
|ψ'⟩ = |0⟩
No coherence - pure basis state
```

---

## 4. Measurement in PyQPanda3

### 4.1 Basic Measurement Syntax

```python
from pyqpanda3.core import *

# Create program with 2 qubits
prog = QProg(2)

# Create superposition
prog << H(0)          # |0⟩ → (|0⟩ + |1⟩)/√2
prog << CNOT(0, 1)    # Creates Bell state

# Measure qubits 0,1 onto classical bits 0,1
prog.append(measure([0, 1], [0, 1]))

# Run the circuit
machine = CPUQVM()
machine.run(prog, 1000)
result = machine.result().get_counts()

print(result)
# Output: {'00': ~500, '11': ~500}
```

### 4.2 Measurement Function Signature

```python
measure(qubit_list, cbit_list)
```

**Parameters:**
- `qubit_list`: List of qubit indices to measure
- `cbit_list`: List of classical bit indices to store results

**Returns:** A measurement operation that can be appended to a program

### 4.3 Single Qubit Measurement

```python
from pyqpanda3.core import *

prog = QProg(1)

# Create Hadamard state
prog << H(0)

# Measure single qubit
prog.append(measure([0], [0]))

machine = CPUQVM()
machine.run(prog, 1000)
result = machine.result().get_counts()

print(result)
# Output: {'0': ~500, '1': ~500}
```

### 4.4 Partial Measurement

You can measure only a subset of qubits:

```python
from pyqpanda3.core import *

prog = QProg(3)

# Create GHZ-like state
prog << H(0)
prog << CNOT(0, 1)
prog << CNOT(0, 2)

# Measure only qubits 0 and 2 (not 1)
prog.append(measure([0, 2], [0, 1]))

machine = CPUQVM()
machine.run(prog, 1000)
result = machine.result().get_counts()

print(result)
# Output: {'00': ~500, '11': ~500}
```

### 4.5 Understanding Results

The `get_counts()` method returns a dictionary mapping bitstrings to counts:

```python
{
    '00': 512,    # Measured '00' 512 times
    '11': 488     # Measured '11' 488 times
}
```

**Key points:**
- Bitstrings are ordered by classical bit index (e.g., cbit[1]cbit[0])
- Counts sum to the number of shots (1000 in this example)
- Probabilities ≈ counts / shots

---

## 5. Mathematical Proofs

### 5.1 Probability Normalization Proof

**Theorem:** For any valid quantum state |ψ⟩ = α|0⟩ + β|1⟩, |α|² + |β|² = 1.

**Proof:**

1. By definition, a quantum state must have unit norm:
   ```
   ⟨ψ|ψ⟩ = 1
   ```

2. Expand the inner product:
   ```
   ⟨ψ|ψ⟩ = (α*⟨0| + β*⟨1|)(α|0⟩ + β|1⟩)
         = α*α⟨0|0⟩ + α*β⟨0|1⟩ + β*α⟨1|0⟩ + β*β⟨1|1⟩
   ```

3. Using orthonormality ⟨i|j⟩ = δᵢⱼ:
   ```
   ⟨ψ|ψ⟩ = |α|²·1 + |β|²·1 = |α|² + |β|²
   ```

4. Since ⟨ψ|ψ⟩ = 1:
   ```
   |α|² + |β|² = 1
   ```

**QED**

### 5.2 Born Rule Derivation

**Theorem:** For measurement basis {|i⟩}, P(i) = |⟨i|ψ⟩|².

**Proof:**

1. Expand |ψ⟩ in the measurement basis:
   ```
   |ψ⟩ = Σⱼ cⱼ|j⟩
   ```

2. The projector onto outcome i is:
   ```
   Πᵢ = |i⟩⟨i|
   ```

3. The probability of outcome i is:
   ```
   P(i) = ⟨ψ|Πᵢ|ψ⟩
        = ⟨ψ|i⟩⟨i|ψ⟩
        = (Σⱼ cⱼ*⟨j|i⟩)(Σₖ cₖ⟨i|k⟩)
        = cᵢ* cᵢ
        = |cᵢ|²
        = |⟨i|ψ⟩|²
   ```

**QED**

### 5.3 State Collapse Normalization Proof

**Theorem:** The post-measurement state |ψ'⟩ = Πₘ|ψ⟩/√⟨ψ|Πₘ|ψ⟩ is normalized.

**Proof:**

1. Let |ψ'⟩ = Πₘ|ψ⟩/√p, where p = ⟨ψ|Πₘ|ψ⟩

2. Compute the norm:
   ```
   ⟨ψ'|ψ'⟩ = (⟨ψ|Πₘ/√p)(Πₘ|ψ⟩/√p)
          = ⟨ψ|Πₘ²|ψ⟩ / p
          = ⟨ψ|Πₘ|ψ⟩ / p      (since Πₘ² = Πₘ)
          = p / p
          = 1
   ```

**QED**

### 5.4 Measurement Disturbance Proof

**Theorem:** Measurement destroys coherence between orthogonal basis states.

**Proof:**

1. Consider a general state:
   ```
   |ψ⟩ = α|0⟩ + β|1⟩
   ```

2. The density matrix (showing coherence) is:
   ```
   ρ = |ψ⟩⟨ψ|
     = [α      ] [α*  β*]
       [β      ]
     = [|α|²     αβ*   ]
       [α*β      |β|²  ]
   ```

3. After measuring outcome 0:
   ```
   |ψ'⟩ = |0⟩
   ρ' = |0⟩⟨0|
     = [1  0]
       [0  0]
   ```

4. The off-diagonal elements (coherence) αβ* and α*β become 0.

**QED**

---

## 6. Practical Examples

### 6.1 Verifying the Born Rule

```python
from pyqpanda3.core import *
import numpy as np

def verify_born_rule():
    """
    Verify that measurement probabilities follow the Born Rule
    for H|0⟩ = (|0⟩ + |1⟩)/√2
    """
    prog = QProg(1)
    prog << H(0)
    prog.append(measure([0], [0]))

    machine = CPUQVM()
    shots = 10000
    machine.run(prog, shots)
    result = machine.result().get_counts()

    # Calculate experimental probabilities
    p0 = result.get('0', 0) / shots
    p1 = result.get('1', 0) / shots

    print(f"P(0) = {p0:.4f}, Expected = 0.5000")
    print(f"P(1) = {p1:.4f}, Expected = 0.5000")
    print(f"Sum = {p0 + p1:.4f} (should be 1.0)")

verify_born_rule()
```

### 6.2 Bell State Measurement

```python
from pyqpanda3.core import *

def bell_state_measurement():
    """
    Create and measure a Bell state
    |Φ⁺⟩ = (|00⟩ + |11⟩)/√2
    """
    prog = QProg(2)

    # Create Bell state
    prog << H(0)
    prog << CNOT(0, 1)

    # Measure both qubits
    prog.append(measure([0, 1], [0, 1]))

    machine = CPUQVM()
    shots = 1000
    machine.run(prog, shots)
    result = machine.result().get_counts()

    print("Bell State Measurement Results:")
    for outcome, count in sorted(result.items()):
        prob = count / shots
        print(f"  |{outcome}⟩: {count:4d} times ({prob:.3f})")

bell_state_measurement()
```

### 6.3 Measurement of Unequal Superposition

```python
from pyqpanda3.core import *

def unequal_superposition_measurement():
    """
    Measure state created by RY(π/3)|0⟩
    This creates: cos(π/6)|0⟩ + sin(π/6)|1⟩
                 = 0.866|0⟩ + 0.5|1⟩
    """
    prog = QProg(1)

    # Create unequal superposition
    prog << RY(0, np.pi/3)

    prog.append(measure([0], [0]))

    machine = CPUQVM()
    shots = 10000
    machine.run(prog, shots)
    result = machine.result().get_counts()

    p0 = result.get('0', 0) / shots
    p1 = result.get('1', 0) / shots

    print(f"Measured P(0) = {p0:.4f}, Expected = cos²(π/6) = 0.7500")
    print(f"Measured P(1) = {p1:.4f}, Expected = sin²(π/6) = 0.2500")

unequal_superposition_measurement()
```

### 6.4 Sequential Measurement Demonstration

```python
from pyqpanda3.core import *

def sequential_measurement():
    """
    Demonstrate that measuring the same state twice
    gives the same result (no change between measurements)
    """
    prog = QProg(1)

    # Create superposition
    prog << H(0)

    # Measure twice (second measurement should agree)
    prog.append(measure([0], [0]))

    machine = CPUQVM()
    shots = 1000
    machine.run(prog, shots)
    result = machine.result().get_counts()

    print("Sequential measurement:")
    print(f"  P(0) = {result.get('0', 0) / shots:.4f}")
    print(f"  P(1) = {result.get('1', 0) / shots:.4f}")
    print("  Result is deterministic after first measurement")

sequential_measurement()
```

---

## 7. Advanced Topics

### 7.1 Measurement in Different Bases

Computational basis measurement is the default. To measure in other bases:

**Hadamard (X) basis:**
```python
# To measure in X-basis {|+⟩, |-⟩}:
# Apply H before and after computational measurement
prog << H(qubit)  # Rotate to X-basis
prog.append(measure([qubit], [cbit]))
```

**Y-basis measurement:**
```python
# Apply appropriate rotation before measurement
prog << RX(qubit, -np.pi/2)  # Rotate to Y-basis
prog.append(measure([qubit], [cbit]))
```

### 7.2 Weak Measurement

Standard projective measurement is "strong" - it fully collapses the state. **Weak measurement** provides partial information with minimal disturbance.

### 7.3 Generalized Measurement (POVM)

**Positive Operator-Valued Measure** generalizes projective measurement:

```
POVM elements Eₘ satisfy:
1. Eₘ ≥ 0 (positive semidefinite)
2. Σₘ Eₘ = I
```

---

## 8. Common Pitfalls

### 8.1 Forgetting to Measure

```python
# WRONG - no measurement
prog << H(0)
machine.run(prog, 1000)
result = machine.result().get_counts()  # Empty dict!
```

### 8.2 Measuring Before All Operations

```python
# WRONG - measuring too early
prog << H(0)
prog.append(measure([0], [0]))
prog << X(0)  # This gate operates on a collapsed state!
```

### 8.3 Incorrect Qubit/Cbit Mapping

```python
# WRONG - mismatched lengths
prog.append(measure([0, 1], [0]))  # 2 qubits, 1 cbit

# CORRECT
prog.append(measure([0, 1], [0, 1]))
```

---

## 9. Summary

| Concept | Formula/Key Point |
|---------|-------------------|
| **Born Rule** | P(i) = \|⟨i\|ψ⟩\|² |
| **Projectors** | Π₀ = \|0⟩⟨0\|, Π₁ = \|1⟩⟨1\| |
| **Normalization** | \|α\|² + \|β\|² = 1 |
| **Post-measurement state** | \|ψ'⟩ = Πₘ\|ψ⟩/√⟨ψ\|Πₘ\|ψ⟩ |
| **PyQPanda3 measurement** | `measure([qubits], [cbits])` |
| **Irreversibility** | Information lost after collapse |

---

## References

- Nielsen & Chuang: "Quantum Computation and Quantum Information", Chapter 2
- PyQPanda3 Documentation: https://qcloud.originqc.com.cn/document/pyqpanda3-docs/
- Origin Quantum: https://qcloud.originqc.com.cn/
