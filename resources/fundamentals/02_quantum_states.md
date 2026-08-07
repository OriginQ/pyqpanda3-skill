# Quantum States - Fundamental Concepts

**Module**: Quantum Fundamentals
**Document**: 02 - Quantum States
**Frameworks**: PyQPanda3, pyqpanda-algorithm

---

## Table of Contents

1. [Dirac Notation](#dirac-notation)
2. [Single-Qubit States](#single-qubit-states)
3. [Bloch Sphere](#bloch-sphere)
4. [Multi-Qubit States](#multi-qubit-states)
5. [Superposition Principle](#superposition-principle)
6. [Mathematical Proofs](#mathematical-proofs)
7. [PyQPanda3 Implementation](#pyqpanda3-implementation)
8. [Exercises and Examples](#exercises-and-examples)

---

## Dirac Notation

Dirac notation (bra-ket notation) is the standard formalism for describing quantum states. It provides a compact and elegant way to represent vectors and linear operations in Hilbert space.

### Ket Vectors |ψ⟩

A **ket** represents a column vector (state vector) in Hilbert space:

```
|ψ⟩ = [ψ₀]      |ψ⟩ = [α]
      [ψ₁]  or       [β]
```

**Matrix representation for a single qubit:**

```
|0⟩ = [1]      |1⟩ = [0]
      [0]            [1]
```

**General single-qubit state:**

```
|ψ⟩ = α|0⟩ + β|1⟩ = [α]
                       [β]
```

where α, β ∈ ℂ are complex amplitudes.

### Bra Vectors ⟨φ|

A **bra** represents a row vector (dual vector) - the Hermitian conjugate of a ket:

```
⟨φ| = |φ⟩† = [φ₀* φ₁* ... φₙ*]
```

For a single qubit:

```
⟨0| = [1  0]      ⟨1| = [0  1]
```

For a general state:

```
⟨ψ| = |ψ⟩† = [α*  β*]
```

### Inner Product ⟨φ|ψ⟩

The **bra-ket** (inner product) yields a complex scalar:

```
⟨φ|ψ⟩ = |φ⟩†|ψ⟩ = [φ₀* φ₁*] [ψ₀] = φ₀*ψ₀ + φ₁*ψ₁
                              [ψ₁]
```

**Properties:**
- **Conjugate symmetry**: ⟨φ|ψ⟩ = ⟨ψ|φ⟩*
- **Linearity**: ⟨φ|(a|ψ₁⟩ + b|ψ₂⟩) = a⟨φ|ψ₁⟩ + b⟨φ|ψ₂⟩
- **Positive definiteness**: ⟨ψ|ψ⟩ ≥ 0
- **Normalization**: ⟨ψ|ψ⟩ = 1 for valid quantum states

**Orthogonality of basis states:**

```
⟨0|0⟩ = 1    ⟨1|1⟩ = 1    (normalization)
⟨0|1⟩ = 0    ⟨1|0⟩ = 0    (orthogonality)
```

### Outer Product |ψ⟩⟨φ|

The **outer product** yields an operator (matrix):

```
|ψ⟩⟨φ| = [ψ₀] [φ₀* φ₁*] = [ψ₀φ₀*  ψ₀φ₁*]
        [ψ₁]               [ψ₁φ₀*  ψ₁φ₁*]
```

**Projector onto |0⟩:**

```
|0⟩⟨0| = [1] [1  0] = [1  0]
         [0]          [0  0]
```

**Projector onto |1⟩:**

```
|1⟩⟨1| = [0] [0  1] = [0  0]
         [1]          [0  1]
```

**Completeness relation:**

```
|0⟩⟨0| + |1⟩⟨1| = [1  0] + [0  0] = [1  0] = I
                   [0  0]   [0  1]   [0  1]
```

---

## Single-Qubit States

### Computational Basis States

The two orthonormal basis states form the computational basis:

**|0⟩ State (Ground State):**

```
|0⟩ = [1]
      [0]
```

- Physical interpretation: Qubit in "0" state (like classical bit 0)
- Energy ground state for most quantum systems
- North pole on Bloch sphere

**|1⟩ State (Excited State):**

```
|1⟩ = [0]
      [1]
```

- Physical interpretation: Qubit in "1" state (like classical bit 1)
- Energy excited state
- South pole on Bloch sphere

### General Single-Qubit State

Any valid single-qubit state can be expressed as:

```
|ψ⟩ = α|0⟩ + β|1⟩ = [α]
                       [β]
```

**Constraints:**
1. **Normalization**: |α|² + |β|² = 1
2. **Complex amplitudes**: α, β ∈ ℂ
3. **Global phase irrelevant**: |ψ⟩ and e^(iθ)|ψ⟩ represent the same physical state

**Parameterization with phases:**

```
α = r₀e^(iφ₀)    β = r₁e^(iφ₁)
```

where r₀, r₁ ≥ 0 are real amplitudes and φ₀, φ₁ are phases.

### Probability Interpretation

The Born rule states that measurement probabilities are given by:

```
P(0) = |⟨0|ψ⟩|² = |α|²
P(1) = |⟨1|ψ⟩|² = |β|²
```

The state **collapses** to |0⟩ with probability |α|² or to |1⟩ with probability |β|².

### Standard Single-Qubit States

| State | Dirac Notation | Vector Form | Description |
|-------|---------------|-------------|-------------|
| |0⟩ | Computational basis | [1, 0]ᵀ | Ground state |
| |1⟩ | Computational basis | [0, 1]ᵀ | Excited state |
| |+⟩ | Plus state | [1/√2, 1/√2]ᵀ | Equal superposition (X eigenstate +1) |
| |-⟩ | Minus state | [1/√2, -1/√2]ᵀ | Equal superposition (X eigenstate -1) |
| |+i⟩ | Plus-i state | [1/√2, i/√2]ᵀ | Equal superposition (Y eigenstate +1) |
| |-i⟩ | Minus-i state | [1/√2, -i/√2]ᵀ | Equal superposition (Y eigenstate -1) |

---

## Bloch Sphere

The Bloch sphere provides a beautiful geometric representation of single-qubit states.

### Spherical Parameterization

Any single-qubit state (up to global phase) can be written as:

```
|ψ⟩ = cos(θ/2)|0⟩ + e^(iφ)sin(θ/2)|1⟩
```

**Parameters:**
- **θ (theta)**: Polar angle, 0 ≤ θ ≤ π
- **φ (phi)**: Azimuthal angle, 0 ≤ φ < 2π

### Key Points on Bloch Sphere

```
North Pole (θ = 0):     |ψ⟩ = |0⟩ = [1]
                                            [0]

South Pole (θ = π):     |ψ⟩ = |1⟩ = [0]
                                            [1]

Equator (θ = π/2):
  - φ = 0:      |+⟩ = (|0⟩ + |1⟩)/√2
  - φ = π:      |-⟩ = (|0⟩ - |1⟩)/√2
  - φ = π/2:    |+i⟩ = (|0⟩ + i|1⟩)/√2
  - φ = 3π/2:   |-i⟩ = (|0⟩ - i|1⟩)/√2
```

### Geometric Interpretation

The Bloch sphere coordinates relate to Pauli operator expectations:

```
x = sin(θ)cos(φ) = ⟨X⟩
y = sin(θ)sin(φ) = ⟨Y⟩
z = cos(θ) = ⟨Z⟩
```

where ⟨X⟩, ⟨Y⟩, ⟨Z⟩ are expectation values of Pauli operators.

**Visual representation:**

```
                |0⟩ (North Pole)
                   +Z
                   |
                   |
        -Y -------+------- +Y
                 /|
                / |
      |-i⟩    /  |
            /   |
      |+i⟩    |
                  (Equator: |+⟩, |-⟩, |+i⟩, |-i⟩)
               /
              /
             /
            |1⟩ (South Pole)
            -Z
```

### Measurement on Bloch Sphere

Measurement along the Z-axis (computational basis):
- Projects state onto |0⟩⟨0| or |1⟩⟨1|
- Collapses to north or south pole
- Probability depends on distance from poles

**Measurement probability:**

```
P(0) = cos²(θ/2) = (1 + cos(θ))/2
P(1) = sin²(θ/2) = (1 - cos(θ))/2
```

---

## Multi-Qubit States

### Tensor Product

The state space of multiple qubits is the tensor product of individual qubit spaces.

**Definition:**

```
|ab⟩ = |a⟩ ⊗ |b⟩
```

**Two-qubit basis states:**

```
|00⟩ = |0⟩ ⊗ |0⟩ = [1] ⊗ [1] = [1·1]   [1]
                       [0]   [0]   [1·0] = [0]
                                 [0·1]   [0]
                                 [0·0]   [0]

|01⟩ = |0⟩ ⊗ |1⟩ = [1] ⊗ [0] = [1·0]   [0]
                       [0]   [1]   [1·1] = [1]
                                 [0·0]   [0]
                                 [0·1]   [0]

|10⟩ = |1⟩ ⊗ |0⟩ = [0] ⊗ [1] = [0·1]   [0]
                       [1]   [0]   [0·0] = [0]
                                 [1·1]   [1]
                                 [1·0]   [0]

|11⟩ = |1⟩ ⊗ |1⟩ = [0] ⊗ [0] = [0·0]   [0]
                       [1]   [1]   [0·1] = [0]
                                 [1·0]   [0]
                                 [1·1]   [1]
```

### General Multi-Qubit State

An n-qubit system has 2ⁿ basis states:

```
|ψ⟩ = Σₓ αₓ|x⟩ = α₀|00...0⟩ + α₁|00...1⟩ + ... + α_{2ⁿ-1}|11...1⟩
```

**Constraint**: Σₓ |αₓ|² = 1 (normalization)

### System Dimensionality

| Qubits (n) | Basis States | State Space Dimension |
|------------|--------------|----------------------|
| 1 | |0⟩, |1⟩ | 2 |
| 2 | |00⟩, |01⟩, |10⟩, |11⟩ | 4 |
| 3 | 8 states | 8 |
| n | 2ⁿ states | 2ⁿ |

**Exponential growth**: n qubits require 2ⁿ complex amplitudes to describe.

---

## Superposition Principle

### Definition

The superposition principle states that if |ψ₁⟩ and |ψ₂⟩ are valid quantum states, then any linear combination:

```
|ψ⟩ = α|ψ₁⟩ + β|ψ₂⟩
```

is also a valid quantum state (provided normalization).

### Creating Superposition with Hadamard Gate

The Hadamard gate H creates equal superposition from basis states:

```
H|0⟩ = (|0⟩ + |1⟩)/√2 = |+⟩
H|1⟩ = (|0⟩ - |1⟩)/√2 = |-⟩
```

**Matrix form of Hadamard:**

```
H = 1/√2 [1  1]
         [1 -1]
```

**Verification:**

```
H|0⟩ = 1/√2 [1  1] [1] = 1/√2 [1] = (|0⟩ + |1⟩)/√2
              [1 -1] [0]         [1]
```

### General Superposition

For an n-qubit system, applying Hadamard to all qubits creates uniform superposition:

```
H⊗ⁿ|0...0⟩ = (1/√(2ⁿ)) Σₓ|x⟩
```

**Example for 2 qubits:**

```
(H⊗H)|00⟩ = 1/2 (|00⟩ + |01⟩ + |10⟩ + |11⟩)
```

All 4 basis states have equal probability 1/4.

### Measurement and Collapse

**Before measurement**: State exists in superposition of all basis states.

**After measurement**: State collapses to a single basis state with probability |αₓ|².

**Example**: For |ψ⟩ = (|0⟩ + |1⟩)/√2:
- P(measure |0⟩) = |1/√2|² = 1/2
- P(measure |1⟩) = |1/√2|² = 1/2

After measuring |0⟩, the state becomes |0⟩ (collapse).

### Destructive Nature of Measurement

Measurement is irreversible and destroys the superposition:

```
|ψ⟩ = α|0⟩ + β|1⟩  →→  Measure →→  |0⟩ or |1⟩
       (superposition)              (collapsed)
```

Repeating the measurement immediately yields the same result (state has collapsed).

---

## Mathematical Proofs

### Proof 1: Bloch Sphere Representation

**Theorem**: Any single-qubit state can be written (up to global phase) as:

```
|ψ⟩ = cos(θ/2)|0⟩ + e^(iφ)sin(θ/2)|1⟩
```

**Proof**:

1. Start with general normalized state:
   ```
   |ψ⟩ = α|0⟩ + β|1⟩
   |α|² + |β|² = 1
   ```

2. Express amplitudes in polar form:
   ```
   α = r₀e^(iφ₀)    β = r₁e^(iφ₁)
   r₀² + r₁² = 1
   ```

3. Since global phase is irrelevant, factor out e^(iφ₀):
   ```
   |ψ⟩ = e^(iφ₀)[r₀|0⟩ + r₁e^(i(φ₁-φ₀))|1⟩]
   ```

4. Define r₀ = cos(θ/2) and r₁ = sin(θ/2):
   ```
   r₀² + r₁² = cos²(θ/2) + sin²(θ/2) = 1 ✓
   ```

5. Define relative phase φ = φ₁ - φ₀:
   ```
   |ψ⟩ = e^(iφ₀)[cos(θ/2)|0⟩ + e^(iφ)sin(θ/2)|1⟩]
   ```

6. Global phase e^(iφ₀) doesn't affect measurements, so:
   ```
   |ψ⟩ ≈ cos(θ/2)|0⟩ + e^(iφ)sin(θ/2)|1⟩
   ```

**QED**

### Proof 2: Conservation of Normalization

**Theorem**: Unitary operators preserve normalization.

**Proof**:

1. A unitary operator U satisfies U†U = I (identity)

2. For normalized state |ψ⟩:
   ```
   ⟨ψ|ψ⟩ = 1
   ```

3. Apply unitary transformation |ψ'⟩ = U|ψ⟩:
   ```
   ⟨ψ'|ψ'⟩ = ⟨ψ|U†U|ψ⟩ = ⟨ψ|I|ψ⟩ = ⟨ψ|ψ⟩ = 1
   ```

4. Therefore, |ψ'⟩ is also normalized.

**QED**

### Proof 3: Tensor Product Dimension

**Theorem**: The tensor product of an n-dimensional space with an m-dimensional space has dimension n×m.

**Proof**:

1. Let { |aᵢ⟩ } for i = 1 to n be a basis for space A
2. Let { |bⱼ⟩ } for j = 1 to m be a basis for space B

3. The tensor product basis is:
   ```
   { |aᵢ⟩ ⊗ |bⱼ⟩ } for all i, j
   ```

4. Number of basis vectors = n × m

5. Any state in the combined space:
   ```
   |ψ⟩ = Σᵢⱼ cᵢⱼ (|aᵢ⟩ ⊗ |bⱼ⟩)
   ```

6. For qubits: each qubit has dimension 2, so n qubits have dimension 2ⁿ.

**QED**

---

## PyQPanda3 Implementation

### Creating Basic States

```python
from pyqpanda3.core import *

def create_zero_state():
    """
    Create and verify |0⟩ state
    """
    # Single qubit in |0⟩ state
    prog = QProg(1)

    # No gates needed - qubits initialize to |0⟩
    prog.append(measure([0], [0]))

    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    # Should get 100% |0⟩
    print(f"|0⟩ state measurement: {result}")
    # Expected: {'0': 1000}
    return result


def create_one_state():
    """
    Create |1⟩ state using X gate
    """
    prog = QProg(1)

    # X gate flips |0⟩ to |1⟩
    prog << X(0)
    prog.append(measure([0], [0]))

    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    # Should get 100% |1⟩
    print(f"|1⟩ state measurement: {result}")
    # Expected: {'1': 1000}
    return result


def create_plus_state():
    """
    Create |+⟩ = (|0⟩ + |1⟩)/√2 using Hadamard
    """
    prog = QProg(1)

    # H|0⟩ = (|0⟩ + |1⟩)/√2
    prog << H(0)
    prog.append(measure([0], [0]))

    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    # Should get ~50% |0⟩ and ~50% |1⟩
    print(f"|+⟩ state measurement: {result}")
    # Expected: {'0': ~500, '1': ~500}
    return result


def create_minus_state():
    """
    Create |-⟩ = (|0⟩ - |1⟩)/√2
    """
    prog = QProg(1)

    # H|1⟩ = (|0⟩ - |1⟩)/√2 = |-⟩
    prog << X(0)
    prog << H(0)
    prog.append(measure([0], [0]))

    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    # Should get ~50% |0⟩ and ~50% |1⟩
    print(f"|-⟩ state measurement: {result}")
    return result
```

### Multi-Qubit States

```python
def create_bell_state():
    """
    Create Bell state: |Φ⁺⟩ = (|00⟩ + |11⟩)/√2
    Maximum entanglement example
    """
    prog = QProg(2)

    # Create superposition on first qubit
    prog << H(0)

    # Entangle with second qubit using CNOT
    prog << CNOT(0, 1)

    # Measure both qubits
    prog.append(measure([0, 1], [0, 1]))

    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    # Should get ~50% |00⟩ and ~50% |11⟩
    # |01⟩ and |10⟩ should never appear (entanglement)
    print(f"Bell state measurement: {result}")
    # Expected: {'00': ~500, '11': ~500}
    return result


def create_ghz_state(n=3):
    """
    Create GHZ state: (|000...0⟩ + |111...1⟩)/√2
    Generalized entanglement for n qubits
    """
    prog = QProg(n)

    # Put first qubit in superposition
    prog << H(0)

    # Entangle with all other qubits
    for i in range(1, n):
        prog << CNOT(0, i)

    # Measure all qubits
    prog.append(measure(list(range(n)), list(range(n))))

    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    # Should get ~50% all-zeros and ~50% all-ones
    print(f"GHZ({n}) state measurement: {result}")
    return result


def create_uniform_superposition(n=3):
    """
    Create uniform superposition over all 2ⁿ basis states
    (1/√(2ⁿ)) Σₓ|x⟩
    """
    prog = QProg(n)

    # Apply Hadamard to all qubits
    circuit = QCircuit()
    for i in range(n):
        circuit << H(i)
    prog.append(circuit)

    # Measure all qubits
    prog.append(measure(list(range(n)), list(range(n))))

    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    # All 2ⁿ basis states should appear with ~equal probability
    print(f"Uniform superposition ({n} qubits): {result}")
    return result
```

### Bloch Sphere Visualization

```python
def demonstrate_bloch_points():
    """
    Demonstrate key points on Bloch sphere
    """
    points = {
        'North Pole (|0⟩)': [],
        'South Pole (|1⟩)': [],
        'Equator +X (|+⟩)': [],
        'Equator -X (|-⟩)': [],
    }

    machine = CPUQVM()

    for name, circuit_func in [
        ('North Pole (|0⟩)', lambda p: p),
        ('South Pole (|1⟩)', lambda p: p << X(0)),
        ('Equator +X (|+⟩)', lambda p: p << H(0)),
        ('Equator -X (|-⟩)', lambda p: p << X(0) << H(0)),
    ]:
        prog = QProg(1)
        prog = circuit_func(prog)
        prog.append(measure([0], [0]))

        machine.run(prog, 1000)
        result = machine.result().get_counts()
        points[name] = result

    return points
```

---

## Exercises and Examples

### Exercise 1: Verify Orthogonality

**Problem**: Show that |+⟩ and |-⟩ are orthogonal.

**Solution**:

```
⟨+|-⟩ = (⟨0| + ⟨1|)/√2 · (|0⟩ - |1⟩)/√2
      = 1/2 (⟨0|0⟩ - ⟨0|1⟩ + ⟨1|0⟩ - ⟨1|1⟩)
      = 1/2 (1 - 0 + 0 - 1)
      = 0
```

### Exercise 2: Hadamard Eigenstates

**Problem**: Show that |+⟩ and |-⟩ are eigenstates of the X gate.

**Solution**:

```
X|+⟩ = X(|0⟩ + |1⟩)/√2 = (X|0⟩ + X|1⟩)/√2 = (|1⟩ + |0⟩)/√2 = |+⟩

X|-⟩ = X(|0⟩ - |1⟩)/√2 = (X|0⟩ - X|1⟩)/√2 = (|1⟩ - |0⟩)/√2 = -|-⟩
```

Therefore:
- |+⟩ is eigenstate with eigenvalue +1
- |-⟩ is eigenstate with eigenvalue -1

### Exercise 3: Entanglement Verification

**Problem**: Show that the Bell state |Φ⁺⟩ = (|00⟩ + |11⟩)/√2 cannot be written as a tensor product.

**Solution**:

Assume |Φ⁺⟩ = (α|0⟩ + β|1⟩) ⊗ (γ|0⟩ + δ|1⟩):
```
|Φ⁺⟩ = αγ|00⟩ + αδ|01⟩ + βγ|10⟩ + βδ|11⟩
```

For this to equal (|00⟩ + |11⟩)/√2:
```
αγ = 1/√2    αδ = 0
βγ = 0       βδ = 1/√2
```

From αδ = 0: either α = 0 or δ = 0
- If α = 0, then αγ = 0 ≠ 1/√2 ✗
- If δ = 0, then βδ = 0 ≠ 1/√2 ✗

Contradiction! Therefore, |Φ⁺⟩ is entangled.

---

## Summary

**Key Concepts:**

1. **Dirac Notation**: Elegant formalism for quantum states and operators
2. **Single-Qubit States**: Two-dimensional complex vector space with normalization constraint
3. **Bloch Sphere**: Geometric representation of single-qubit states
4. **Multi-Qubit States**: Tensor products create exponentially large state spaces
5. **Superposition**: Quantum states can exist in linear combinations of basis states

**For Further Reading:**
- `01_quantum_gates.md` - How gates transform quantum states
- `03_measurement.md` - How measurement collapses superpositions
- `04_entanglement.md` - Multi-qubit correlations and non-separability
