# Quantum Entanglement

**Author**: Quantum Programming Skill Repository
**Framework**: PyQPanda3

## Table of Contents

1. [Separable vs Entangled States](#separable-vs-entangled-states)
2. [Bell States](#bell-states)
3. [GHZ States](#ghz-states)
4. [No-Cloning Theorem](#no-cloning-theorem)
5. [Entanglement Properties](#entanglement-properties)
6. [PyQPanda3 Examples](#pyqpanda3-examples)

---

## Separable vs Entangled States

### Separable States

A **separable state** (or product state) is a quantum state that can be written as a tensor product of individual subsystem states.

**Definition**: A state |ψ⟩ is separable if:

```
|ψ⟩ = |ψ₁⟩ ⊗ |ψ₂⟩ ⊗ ... ⊗ |ψₙ⟩
```

**Examples**:
```
|00⟩ = |0⟩ ⊗ |0⟩
|01⟩ = |0⟩ ⊗ |1⟩
|+0⟩ = (|0⟩ + |1⟩)/√2 ⊗ |0⟩
```

### Entangled States

An **entangled state** is a quantum state that **cannot** be written as a tensor product of individual subsystem states.

**Definition**: A state |ψ⟩ is entangled if:

```
|ψ⟩ ≠ |ψ₁⟩ ⊗ |ψ₂⟩ ⊗ ... ⊗ |ψₙ⟩  for any choice of |ψᵢ⟩
```

**Example**: The Bell state |Φ⁺⟩ = (|00⟩ + |11⟩)/√2 is entangled.

**Proof by contradiction**:
Assume |Φ⁺⟩ = |a⟩ ⊗ |b⟩ where:
- |a⟩ = α₀|0⟩ + α₁|1⟩
- |b⟩ = β₀|0⟩ + β₁|1⟩

Then:
```
|a⟩ ⊗ |b⟩ = α₀β₀|00⟩ + α₀β₁|01⟩ + α₁β₀|10⟩ + α₁β₁|11⟩
```

For this to equal (|00⟩ + |11⟩)/√2, we need:
```
α₀β₀ = 1/√2,  α₀β₁ = 0,  α₁β₀ = 0,  α₁β₁ = 1/√2
```

But α₀β₁ = 0 implies either α₀ = 0 or β₁ = 0.
- If α₀ = 0, then α₀β₀ = 0, contradicting α₀β₀ = 1/√2
- If β₁ = 0, then α₁β₁ = 0, contradicting α₁β₁ = 1/√2

Therefore, no such decomposition exists—the state is entangled.

### Schmidt Decomposition

Any two-qubit state can be written in **Schmidt form**:

```
|ψ⟩ = λ₀|u₀⟩|v₀⟩ + λ₁|u₁⟩|v₁⟩
```

where λ₀² + λ₁² = 1 and {|u₀⟩, |u₁⟩}, {|v₀⟩, |v₁⟩} are orthonormal bases.

- **Separable**: One coefficient is 0, the other is 1
- **Entangled**: Both coefficients are non-zero

The **Schmidt coefficients** λ₀, λ₁ quantify entanglement:
- λ₀ = 1, λ₁ = 0: Separable
- λ₀ = λ₁ = 1/√2: Maximally entangled

---

## Bell States

The **Bell states** (also called EPR pairs) are four maximally entangled two-qubit states. They form an orthonormal basis for the two-qubit Hilbert space.

### The Four Bell States

| Symbol | State | Description |
|--------|-------|-------------|
| \|Φ⁺⟩ | (|00⟩ + |11⟩)/√2 | Correlated, same phase |
| \|Φ⁻⟩ | (|00⟩ - |11⟩)/√2 | Correlated, opposite phase |
| \|Ψ⁺⟩ | (|01⟩ + |10⟩)/√2 | Anti-correlated, same phase |
| \|Ψ⁻⟩ | (|01⟩ - |10⟩)/√2 | Anti-correlated, opposite phase |

### Creation Circuit

All four Bell states can be created from the initial state |00⟩:

```
|Φ⁺⟩ = (|00⟩ + |11⟩)/√2:
    |00⟩ ──[H]───■───
              │
    |00⟩ ──────X───

|Φ⁻⟩ = (|00⟩ - |11⟩)/√2:
    |00⟩ ──[H]───■─────[Z]───
              │
    |00⟩ ──────X────────────

|Ψ⁺⟩ = (|01⟩ + |10⟩)/√2:
    |00⟩ ──[H]───■─────[X]───
              │
    |00⟩ ──────X────────────

|Ψ⁻⟩ = (|01⟩ - |10⟩)/√2:
    |00⟩ ──[H]───■─────[X]───[Z]───
              │
    |00⟩ ──────X───────────────────
```

### Circuit Diagram for |Φ⁺⟩

```
qubit[0] ───[H]───■───
                  │
qubit[1] ────────X───
```

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *

def create_bell_state(bell_type='phi_plus'):
    """
    Create a Bell state.

    Args:
        bell_type: 'phi_plus', 'phi_minus', 'psi_plus', 'psi_minus'
    """
    prog = QProg(2)
    circuit = QCircuit()

    # Start with H gate
    circuit << H(0)
    circuit << CNOT(0, 1)

    # Apply additional gates for other Bell states
    if bell_type == 'phi_minus':
        circuit << Z(0)
    elif bell_type == 'psi_plus':
        circuit << X(1)
    elif bell_type == 'psi_minus':
        circuit << X(1) << Z(0)

    prog.append(circuit)
    prog.append(measure([0, 1], [0, 1]))

    return prog

# Example usage
machine = CPUQVM()
prog = create_bell_state('phi_plus')
machine.run(prog, 1000)
result = machine.result().get_counts()

# Result: Only '00' and '11' appear (approximately equal)
print(result)  # {'00': ~500, '11': ~500}
```

### Measurement Correlations

For the Bell state |Φ⁺⟩ = (|00⟩ + |11⟩)/√2:

- Measuring qubit 0 and getting |0⟩ collapses the state to |00⟩
- Measuring qubit 0 and getting |1⟩ collapses the state to |11⟩
- The measurement outcomes are **perfectly correlated**

This correlation exists **even if the qubits are separated by light-years**—this is the famous "spooky action at a distance" (Einstein's phrase).

---

## GHZ States

**GHZ (Greenberger-Horne-Zeilinger) states** are maximally entangled multi-qubit states, generalizing Bell states to more than two qubits.

### 3-Qubit GHZ State

```
|GHZ₃⟩ = (|000⟩ + |111⟩)/√2
```

### N-Qubit GHZ State

```
|GHZₙ⟩ = (|00...0⟩ + |11...1⟩)/√2
```

### Creation Circuit

The GHZ state can be created with a simple circuit:

```
qubit[0] ───[H]───■───────■───────■─── ... ───■───
                │       │       │          │
qubit[1] ───────X───────│───────│──────────│───
                        │       │          │
qubit[2] ───────────────X───────│──────────│───
                                │          │
qubit[3] ──────────────────────X──────────│───
                                           │
...                                       ...
                                           │
qubit[n] ──────────────────────────────────X───
```

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *

def create_ghz_state(n_qubits):
    """
    Create an n-qubit GHZ state.

    Args:
        n_qubits: Number of qubits (must be >= 2)
    """
    if n_qubits < 2:
        raise ValueError("GHZ state requires at least 2 qubits")

    prog = QProg(n_qubits)
    circuit = QCircuit()

    # Create superposition on first qubit
    circuit << H(0)

    # Entangle with all other qubits
    for i in range(1, n_qubits):
        circuit << CNOT(0, i)

    prog.append(circuit)
    prog.append(measure(list(range(n_qubits)), list(range(n_qubits))))

    return prog

# Example usage
machine = CPUQVM()
prog = create_ghz_state(3)
machine.run(prog, 1000)
result = machine.result().get_counts()

# Result: Only '000' and '111' appear (approximately equal)
print(result)  # {'000': ~500, '111': ~500}
```

### GHZ vs W States

Another important multi-qubit entangled state is the **W state**:

```
|W₃⟩ = (|001⟩ + |010⟩ + |100⟩)/√3
```

**Key difference**: GHZ states are more "fragile"—losing one qubit destroys the entanglement completely, while W states retain some entanglement.

---

## No-Cloning Theorem

The **No-Cloning Theorem** is a fundamental result in quantum mechanics that states: **It is impossible to create an identical copy of an arbitrary unknown quantum state.**

### Statement

There is no unitary operator U such that for all states |ψ⟩:

```
U|ψ⟩|0⟩ = |ψ⟩|ψ⟩
```

where |0⟩ is a fixed "blank" state.

### Proof by Contradiction

Assume such a unitary U exists. For two arbitrary states |ψ⟩ and |φ⟩:

```
U|ψ⟩|0⟩ = |ψ⟩|ψ⟩      (1)
U|φ⟩|0⟩ = |φ⟩|φ⟩      (2)
```

Now consider the superposition |χ⟩ = (|ψ⟩ + |φ⟩)/√2:

**Using linearity of U**:
```
U|χ⟩|0⟩ = U((|ψ⟩ + |φ⟩)/√2)|0⟩
        = (U|ψ⟩|0⟩ + U|φ⟩|0⟩)/√2
        = (|ψ⟩|ψ⟩ + |φ⟩|φ⟩)/√2     (3)
```

**Using the cloning property**:
```
U|χ⟩|0⟩ = |χ⟩|χ⟩
        = ((|ψ⟩ + |φ⟩)/√2) ⊗ ((|ψ⟩ + |φ⟩)/√2)
        = (|ψ⟩|ψ⟩ + |ψ⟩|φ⟩ + |φ⟩|ψ⟩ + |φ⟩|φ⟩)/2     (4)
```

For (3) and (4) to be equal:
```
(|ψ⟩|ψ⟩ + |φ⟩|φ⟩)/√2 = (|ψ⟩|ψ⟩ + |ψ⟩|φ⟩ + |φ⟩|ψ⟩ + |φ⟩|φ⟩)/2
```

This requires |ψ⟩|φ⟩ + |φ⟩|ψ⟩ = 0, which is **not true** for arbitrary |ψ⟩ and |φ⟩.

**Contradiction!** Therefore, no such U exists.

### Implications

1. **Quantum Cryptography**: Enables secure key distribution (eavesdropping cannot copy qubits without detection)
2. **Quantum Computing**: Limits how information can be duplicated and processed
3. **Quantum Communication**: Explains why quantum teleportation is necessary instead of simple copying
4. **Fundamental Physics**: Distinguishes quantum from classical information

### Approximate Cloning

While perfect cloning is impossible, **approximate cloning** is possible. The optimal cloning machine (Buzek-Hillery copy machine) achieves:

```
Fidelity = 5/6 for pure states
```

This is the best possible approximation to copying unknown quantum states.

---

## Entanglement Properties

### 1. Monogamy of Entanglement

**Statement**: A qubit cannot be maximally entangled with more than one other qubit simultaneously.

**Mathematical form (Coffman-Kundu-Wootters inequality)**:

For a three-qubit system:
```
τ₁|₂₃ + τ₁|₂ + τ₁|₃ ≤ 1
```

where τ₁|₂ is the tangle (entanglement measure) between qubits 1 and 2.

**Physical meaning**: If qubits 1 and 2 are maximally entangled (τ₁|₂ = 1), then:
- τ₁|₃ = 0 (qubit 1 has no entanglement with qubit 3)
- τ₁|₂₃ = 0 (qubit 1 has no entanglement with the pair {2,3})

This prevents "quantum cheating" in cryptographic protocols.

### 2. Non-Locality

Entangled states exhibit **non-local correlations** that cannot be explained by local hidden variable theories.

**Bell's Theorem**: No local hidden variable theory can reproduce all predictions of quantum mechanics.

**CHSH Inequality**: For any local hidden variable theory:
```
|E(a,b) - E(a,b') + E(a',b) + E(a',b')| ≤ 2
```

Quantum mechanics (with maximally entangled states) can achieve:
```
|CHSH| = 2√2 ≈ 2.828 > 2
```

### 3. Measurement Correlations

For the Bell state |Φ⁺⟩ = (|00⟩ + |11⟩)/√2:

| Measurement on qubit 0 | Result | Collapsed state of qubit 1 |
|------------------------|--------|----------------------------|
| Z basis (computational) | \|0⟩ | \|0⟩ |
| Z basis (computational) | \|1⟩ | \|1⟩ |
| X basis (Hadamard) | \|+⟩ | \|+⟩ |
| X basis (Hadamard) | \|−⟩ | \|−⟩ |

The correlations are **perfect** in any basis!

### 4. Entanglement Measures

Several ways to quantify entanglement:

**a. Entanglement Entropy**:
```
S(ρ_A) = -Tr(ρ_A log₂ ρ_A)
```
where ρ_A is the reduced density matrix of subsystem A.

**b. Concurrence** (for two qubits):
```
C = |⟨ψ|σ_y ⊗ σ_y|ψ*⟩|
```
- C = 0: Separable
- C = 1: Maximally entangled

**c. Negativity**:
```
N = (||ρ^(T_A)||₁ - 1)/2
```
where ||·||₁ is the trace norm and T_A is partial transpose.

---

## PyQPanda3 Examples

### Example 1: Creating and Measuring Bell States

```python
from pyqpanda3.core import *
import numpy as np

def demonstrate_bell_states():
    """
    Create all four Bell states and verify their correlations.
    """
    machine = CPUQVM()
    bell_types = ['phi_plus', 'phi_minus', 'psi_plus', 'psi_minus']

    for bell_type in bell_types:
        prog = QProg(2)
        circuit = QCircuit()

        # Create Bell state
        circuit << H(0)
        circuit << CNOT(0, 1)

        # Modify for different Bell states
        if bell_type == 'phi_minus':
            circuit << Z(0)
        elif bell_type == 'psi_plus':
            circuit << X(1)
        elif bell_type == 'psi_minus':
            circuit << X(1) << Z(0)

        prog.append(circuit)
        prog.append(measure([0, 1], [0, 1]))

        # Run
        machine.run(prog, 1000)
        result = machine.result().get_counts()

        print(f"{bell_type}: {result}")

demonstrate_bell_states()
```

**Expected output**:
```
phi_plus: {'00': ~500, '11': ~500}
phi_minus: {'00': ~500, '11': ~500}
psi_plus: {'01': ~500, '10': ~500}
psi_minus: {'01': ~500, '10': ~500}
```

### Example 2: Verifying Entanglement with Different Bases

```python
from pyqpanda3.core import *

def measure_in_basis(prog, qubit, basis='Z'):
    """
    Add measurement in specified basis.

    Args:
        prog: QProg to add measurement to
        qubit: Qubit index to measure
        basis: 'Z' (computational) or 'X' (Hadamard)
    """
    circuit = QCircuit()
    if basis == 'X':
        circuit << H(qubit)
    prog.append(circuit)
    prog.append(measure([qubit], [qubit]))

def bell_correlations():
    """
    Demonstrate perfect correlations in different bases.
    """
    machine = CPUQVM()

    # Create Bell state |Φ⁺⟩
    prog = QProg(2)
    circuit = QCircuit()
    circuit << H(0) << CNOT(0, 1)
    prog.append(circuit)

    # Measure both qubits in Z basis
    prog_z = prog.copy()
    measure_in_basis(prog_z, 0, 'Z')
    measure_in_basis(prog_z, 1, 'Z')

    machine.run(prog_z, 1000)
    result_z = machine.result().get_counts()
    print(f"Z-basis correlations: {result_z}")
    # Should show only 00 and 11

    # Measure both qubits in X basis
    prog_x = prog.copy()
    measure_in_basis(prog_x, 0, 'X')
    measure_in_basis(prog_x, 1, 'X')

    machine.run(prog_x, 1000)
    result_x = machine.result().get_counts()
    print(f"X-basis correlations: {result_x}")
    # Should show only 00 and 11 (correlated in X basis too!)

bell_correlations()
```

### Example 3: GHZ State Creation and Verification

```python
from pyqpanda3.core import *

def create_and_measure_ghz(n_qubits, shots=1000):
    """
    Create an n-qubit GHZ state and measure.

    Args:
        n_qubits: Number of qubits
        shots: Number of measurement shots
    """
    machine = CPUQVM()

    prog = QProg(n_qubits)
    circuit = QCircuit()

    # Create GHZ state
    circuit << H(0)
    for i in range(1, n_qubits):
        circuit << CNOT(0, i)

    prog.append(circuit)
    prog.append(measure(list(range(n_qubits)), list(range(n_qubits))))

    # Run
    machine.run(prog, shots)
    result = machine.result().get_counts()

    print(f"{n_qubits}-qubit GHZ state: {result}")

    # Verify: should only have all-zeros and all-ones
    all_results = set(result.keys())
    expected_zeros = '0' * n_qubits
    expected_ones = '1' * n_qubits

    assert all_results == {expected_zeros, expected_ones}, \
        f"GHZ corrupted! Expected only {expected_zeros} and {expected_ones}"

    return result

# Test different GHZ sizes
for n in [2, 3, 4, 5]:
    create_and_measure_ghz(n)
```

### Example 4: Demonstrating the No-Cloning Theorem

```python
from pyqpanda3.core import *
import numpy as np

def attempt_clone(original_state_circuit):
    """
    Attempt to clone a quantum state (will fail!).

    This demonstrates that arbitrary quantum states cannot be cloned.
    """
    # Original system (qubit 0) + blank system (qubit 1)
    prog = QProg(3)

    # Prepare the state to be "copied" on qubit 0
    prog.append(original_state_circuit)

    # Prepare blank state |0⟩ on qubit 1
    # (already |0⟩ by default)

    # Attempt to "copy" with a CNOT (this works only for |0⟩ and |1⟩)
    circuit = QCircuit()
    circuit << CNOT(0, 1)
    prog.append(circuit)

    # Measure
    prog.append(measure([0, 1], [0, 1]))

    return prog

def demonstrate_no_cloning():
    """
    Show that CNOT only clones basis states, not superpositions.
    """
    machine = CPUQVM()

    print("Attempting to clone |0⟩ state:")
    prog_0 = QProg(2)
    # |0⟩ is the default, no preparation needed
    clone_0 = attempt_clone(QCircuit())
    machine.run(clone_0, 1000)
    result_0 = machine.result().get_counts()
    print(f"Result: {result_0}")  # {'00': 1000} - Success!

    print("\nAttempting to clone |1⟩ state:")
    prog_1 = QProg(2)
    prep_1 = QCircuit()
    prep_1 << X(0)
    clone_1 = attempt_clone(prep_1)
    machine.run(clone_1, 1000)
    result_1 = machine.result().get_counts()
    print(f"Result: {result_1}")  # {'11': 1000} - Success!

    print("\nAttempting to clone |+⟩ state:")
    prog_plus = QProg(2)
    prep_plus = QCircuit()
    prep_plus << H(0)
    clone_plus = attempt_clone(prep_plus)
    machine.run(clone_plus, 1000)
    result_plus = machine.result().get_counts()
    print(f"Result: {result_plus}")
    # Should see {'00': ~500, '11': ~500}
    # This is an entangled Bell state, NOT |+⟩|+⟩!
    # If cloning worked, we'd see {'00': ~250, '01': ~250, '10': ~250, '11': ~250}

demonstrate_no_cloning()
```

### Example 5: Entanglement Entropy Calculation

```python
from pyqpanda3.core import *
import numpy as np

def calculate_entanglement_entropy(state_vector):
    """
    Calculate the entanglement entropy of a pure two-qubit state.

    For a pure state, the entanglement entropy of subsystem A is:
    S(A) = -Tr(ρ_A * log₂(ρ_A))

    where ρ_A = Tr_B(|ψ⟩⟨ψ|) is the reduced density matrix.
    """
    # Reshape state vector into density matrix
    n_qubits = int(np.log2(len(state_vector)))
    dim = 2 ** n_qubits
    psi = state_vector.reshape(-1, 1)
    rho = psi @ psi.conj().T

    # Partial trace over qubit 1 (second qubit)
    # For two qubits: ρ_A[i,i'] = Σ_j ρ[ij, i'j]
    rho_A = np.zeros((2, 2), dtype=complex)
    for i in range(2):
        for j in range(2):
            for k in range(2):
                idx = i * 2 + k
                idx_prime = j * 2 + k
                rho_A[i, j] += rho[idx, idx_prime]

    # Calculate eigenvalues of reduced density matrix
    eigenvalues = np.linalg.eigvals(rho_A)
    eigenvalues = eigenvalues.real  # Should be real anyway

    # Calculate entropy
    entropy = 0
    for lam in eigenvalues:
        if lam > 1e-10:  # Avoid log(0)
            entropy -= lam * np.log2(lam)

    return entropy

def test_entanglement_entropy():
    """
    Compare entanglement entropy of separable vs entangled states.
    """
    # Separable state: |00⟩
    separable = np.array([1, 0, 0, 0])
    print(f"Entanglement of |00⟩: {calculate_entanglement_entropy(separable):.4f}")
    # Should be 0

    # Separable state: |+0⟩
    plus_zero = np.array([1/np.sqrt(2), 0, 1/np.sqrt(2), 0])
    print(f"Entanglement of |+0⟩: {calculate_entanglement_entropy(plus_zero):.4f}")
    # Should be 0

    # Entangled state: |Φ⁺⟩
    bell_phi_plus = np.array([1/np.sqrt(2), 0, 0, 1/np.sqrt(2)])
    print(f"Entanglement of |Φ⁺⟩: {calculate_entanglement_entropy(bell_phi_plus):.4f}")
    # Should be 1 (maximally entangled)

    # Partially entangled state
    alpha = 0.8
    beta = np.sqrt(1 - alpha**2)
    partial = np.array([alpha, 0, 0, beta])
    print(f"Entanglement of {alpha:.2f}|00⟩ + {beta:.2f}|11⟩: {calculate_entanglement_entropy(partial):.4f}")
    # Between 0 and 1

test_entanglement_entropy()
```

---

## Summary

### Key Concepts

| Concept | Definition | Key Property |
|---------|------------|--------------|
| **Separable State** | Can be written as tensor product | No quantum correlations |
| **Entangled State** | Cannot be factored | Non-classical correlations |
| **Bell States** | 4 maximally entangled 2-qubit states | Perfect correlations in any basis |
| **GHZ States** | Multi-qubit generalization | (|000...⟩ + |111...⟩)/√2 |
| **No-Cloning Theorem** | Cannot copy arbitrary quantum states | Fundamental limit on quantum information |
| **Monogamy** | Maximal entanglement is exclusive | Limits quantum correlations |

### Entanglement in Quantum Algorithms

Entanglement is a **resource** in quantum computing:

- **Superdense Coding**: Send 2 classical bits using 1 entangled qubit pair
- **Quantum Teleportation**: Transmit quantum states using entanglement
- **Shor's Algorithm**: Entanglement enables exponential speedup
- **Quantum Error Correction**: Entanglement protects information

### PyQPanda3 Quick Reference

```python
from pyqpanda3.core import *

# Create Bell state |Φ⁺⟩
prog = QProg(2)
prog << H(0) << CNOT(0, 1)
prog.append(measure([0, 1], [0, 1]))

# Create GHZ state
prog = QProg(n)
circuit = QCircuit()
circuit << H(0)
for i in range(1, n):
    circuit << CNOT(0, i)
prog.append(circuit)
prog.append(measure(list(range(n)), list(range(n))))

# Run
machine = CPUQVM()
machine.run(prog, shots)
result = machine.result().get_counts()
```

---

## Further Reading

- **Nielsen & Chuang**: "Quantum Computation and Quantum Information" - Chapter 2
- **Preskill**: Lecture notes on Quantum Information (Chapter 1-3)
- **Horodecki et al.**: "Quantum Entanglement" (Reviews of Modern Physics, 2009)
- **OriginQ Documentation**: [https://qcloud.originqc.com.cn/document/pyqpanda3-docs/](https://qcloud.originqc.com.cn/document/pyqpanda3-docs/)
