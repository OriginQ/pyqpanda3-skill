# Basic Quantum Algorithms

## Overview

This document covers seven fundamental quantum algorithms that demonstrate quantum advantage over classical approaches:

1. **Deutsch-Jozsa Algorithm** - Determining constant vs balanced functions with a single query
2. **Bernstein-Vazirani Algorithm** - Finding a hidden string with one query
3. **Quantum Fourier Transform (QFT)** - Foundation for phase estimation and period finding
4. **Simon's Algorithm** - Distinguishing 1-to-1 vs 2-to-1 functions with exponential speedup
5. **Shor's Factoring Algorithm** - Efficient integer factorization using quantum period finding
6. **Quantum Walk** - Quantum analogue of classical random walks
7. **Durr-Høyer Minimum Finding** - Grover-based search for minimum values

These algorithms showcase key quantum computing concepts: superposition, interference, and entanglement.

---

## 1. Deutsch-Jozsa Algorithm

### Problem Statement

Given a function f: {0,1}ⁿ → {0,1} that is guaranteed to be either:
- **Constant**: f(x) is the same for all inputs (f(x) = 0 or f(x) = 1 for all x)
- **Balanced**: f(x) = 0 for exactly half of inputs and f(x) = 1 for the other half

**Goal**: Determine whether f is constant or balanced.

### Classical Complexity

In the worst case, a classical deterministic algorithm requires **2^(n-1) + 1** queries to be certain (since after 2^(n-1) identical results, the function could still be balanced).

### Quantum Solution

The Deutsch-Jozsa algorithm solves this problem with **exactly 1 query**, providing exponential speedup.

#### Algorithm Steps

1. Initialize n input qubits to |0⟩ and 1 ancilla qubit to |1⟩
2. Apply Hadamard gates to all n+1 qubits
3. Apply the oracle U_f (1 query)
4. Apply Hadamard gates to the first n qubits
5. Measure the first n qubits
   - **All zeros** → f is constant
   - **Any other result** → f is balanced

#### Circuit Diagram

```
|0⟩ ──H─────●─────H─────M
|0⟩ ──H─────│─────H─────M
  ·   ·     │     ·   ·
|0⟩ ──H─────│─────H─────M
|1⟩ ──H─────X─────────── (ancilla, unmeasured)
```

### Proof of Correctness

#### Initial State

|ψ₀⟩ = |0⟩⊗ⁿ ⊗ |1⟩

#### After First Hadamard Layer

|ψ₁⟩ = (H⊗ⁿ|0⟩) ⊗ (H|1⟩) = (1/√2ⁿ) Σₓ|x⟩ ⊗ (|0⟩ - |1⟩)/√2

|ψ₁⟩ = (1/√2ⁿ⁺¹) Σₓ|x⟩ ⊗ (|0⟩ - |1⟩)

#### After Oracle Application

The oracle transforms: |x⟩|y⟩ → |x⟩|y ⊕ f(x)⟩

|ψ₂⟩ = (1/√2ⁿ⁺¹) Σₓ|x⟩ ⊗ (|0 ⊕ f(x)⟩ - |1 ⊕ f(x)⟩)

For f(x) = 0: |0⟩ - |1⟩
For f(x) = 1: |1⟩ - |0⟩ = -(|0⟩ - |1⟩)

Thus: |ψ₂⟩ = (1/√2ⁿ⁺¹) Σₓ(-1)ᶠˣ|x⟩ ⊗ (|0⟩ - |1⟩)

#### After Second Hadamard Layer

Applying H⊗ⁿ to the first n qubits:

|ψ₃⟩ = (1/2ⁿ) Σₓ Σ_z (-1)ᶠˣ (-1)ˣ⋅ᶻ|z⟩ ⊗ (|0⟩ - |1⟩)/√2

Where x⋅z is the bitwise inner product mod 2.

The amplitude of |0⟩⊗ⁿ (z = 0) is:

α₀ = (1/2ⁿ) Σₓ (-1)ᶠˣ

#### Measurement

- **If f is constant**: All (-1)ᶠˣ have the same sign, so α₀ = ±1
  - Probability of measuring |0⟩⊗ⁿ = |α₀|² = 1
  - **We always measure all zeros**

- **If f is balanced**: Half the terms are +1, half are -1
  - α₀ = 0 (perfect cancellation)
  - Probability of measuring |0⟩⊗ⁿ = 0
  - **We never measure all zeros**

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *
import numpy as np

def deutsch_jozsa(oracle_type: str, n: int = 3):
    """
    Deutsch-Jozsa Algorithm Implementation

    Args:
        oracle_type: 'constant' or 'balanced'
        n: Number of input qubits

    Returns:
        Measurement result determining if function is constant or balanced
    """
    # Create quantum program with n input + 1 ancilla qubits
    prog = QProg(n + 1)

    # Step 1: Initialize ancilla to |1⟩
    prog << X(n)

    # Step 2: Apply Hadamard to all qubits
    for i in range(n + 1):
        prog << H(i)

    # Step 3: Apply oracle U_f
    if oracle_type == 'constant':
        # Constant oracle: f(x) = 0 for all x
        # No gates needed (identity)
        pass
    elif oracle_type == 'balanced':
        # Balanced oracle: f(x) = parity of x
        # Implement using CNOTs to ancilla
        for i in range(n):
            prog << CNOT(i, n)

    # Step 4: Apply Hadamard to input qubits
    for i in range(n):
        prog << H(i)

    # Step 5: Measure input qubits
    prog.append(measure(list(range(n)), list(range(n))))

    # Execute
    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    return result

def analyze_deutsch_jozsa(result: dict, n: int) -> str:
    """
    Analyze Deutsch-Jozsa measurement results

    Args:
        result: Measurement counts dictionary
        n: Number of input qubits

    Returns:
        'constant' or 'balanced'
    """
    zero_state = '0' * n
    if zero_state in result and result[zero_state] > 0:
        return 'constant'
    return 'balanced'

# Example usage
if __name__ == "__main__":
    n = 3

    # Test constant oracle
    print("Testing constant oracle:")
    result_const = deutsch_jozsa('constant', n)
    print(f"Results: {result_const}")
    print(f"Conclusion: {analyze_deutsch_jozsa(result_const, n)}")

    # Test balanced oracle
    print("\nTesting balanced oracle:")
    result_bal = deutsch_jozsa('balanced', n)
    print(f"Results: {result_bal}")
    print(f"Conclusion: {analyze_deutsch_jozsa(result_bal, n)}")
```

### Example Oracle Implementations

```python
def create_constant_oracle(n: int, value: int = 0) -> QCircuit:
    """Create a constant oracle f(x) = value"""
    circuit = QCircuit()
    if value == 1:
        circuit << X(n)  # Flip ancilla (always adds 1)
    return circuit

def create_balanced_parity_oracle(n: int) -> QCircuit:
    """Create balanced oracle: f(x) = parity(x) = sum(x_i) mod 2"""
    circuit = QCircuit()
    for i in range(n):
        circuit << CNOT(i, n)  # Each input contributes to ancilla
    return circuit

def create_balanced_half_oracle(n: int) -> QCircuit:
    """Create balanced oracle: f(x) = 1 iff x[0] = 1"""
    circuit = QCircuit()
    circuit << CNOT(0, n)
    return circuit
```

---

## 2. Bernstein-Vazirani Algorithm

### Problem Statement

Given a function f: {0,1}ⁿ → {0,1} defined as f(x) = s⋅x (mod 2), where s is a hidden n-bit string.

**Goal**: Find the hidden string s.

Here, s⋅x = s₀x₀ ⊕ s₁x₁ ⊕ ... ⊕ sₙ₋₁xₙ₋₁ (bitwise inner product mod 2).

### Classical Complexity

A classical algorithm requires **n queries** in the worst case (querying each basis vector to extract one bit of s).

### Quantum Solution

The Bernstein-Vazirani algorithm finds s with **exactly 1 query**.

#### Algorithm Steps

1. Initialize n input qubits to |0⟩ and 1 ancilla to |1⟩
2. Apply Hadamard gates to all n+1 qubits
3. Apply the oracle U_f (1 query)
4. Apply Hadamard gates to all n+1 qubits
5. Measure the first n qubits → directly obtain s

#### Circuit Diagram

```
|0⟩ ──H─────●─────H─────M → s₀
|0⟩ ──H─────●─────H─────M → s₁
  ·   ·     │     ·   ·
|0⟩ ──H─────●─────H─────M → sₙ₋₁
|1⟩ ──H─────X─────H─────── (ancilla)
```

### Proof of Correctness

#### Initial State

|ψ₀⟩ = |0⟩⊗ⁿ ⊗ |1⟩

#### After First Hadamard Layer

|ψ₁⟩ = (1/√2ⁿ) Σₓ|x⟩ ⊗ (|0⟩ - |1⟩)/√2

#### After Oracle Application

For f(x) = s⋅x, the phase kickback gives:

|ψ₂⟩ = (1/√2ⁿ) Σₓ(-1)ˣ⋅ˢ|x⟩ ⊗ (|0⟩ - |1⟩)/√2

#### After Second Hadamard Layer

Using H⊗ⁿ|x⟩ = (1/√2ⁿ) Σ_z (-1)ˣ⋅ᶻ|z⟩:

|ψ₃⟩ = (1/2ⁿ) Σₓ Σ_z (-1)ˣ⋅(ˢ⊕ᶻ)|z⟩ ⊗ (|0⟩ - |1⟩)/√2

For a given |z⟩, the amplitude is:

α_z = (1/2ⁿ) Σₓ (-1)ˣ⋅(ˢ⊕ᶻ)

This is a sum over all x of (-1) raised to x⋅(s⊕z).

**Key Insight**: When z = s, the exponent is always 0, so α_s = 1.
When z ≠ s, the terms cancel out (equal numbers of +1 and -1).

Therefore: |ψ₃⟩ = |s⟩ ⊗ (|0⟩ - |1⟩)/√2

#### Measurement

Measuring the first n qubits always yields the hidden string s with probability 1.

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *
import numpy as np

def bernstein_vazirani(hidden_string: str):
    """
    Bernstein-Vazirani Algorithm Implementation

    Args:
        hidden_string: The hidden string s to find (e.g., '1011')

    Returns:
        Measurement result revealing the hidden string
    """
    n = len(hidden_string)

    # Create quantum program with n input + 1 ancilla qubits
    prog = QProg(n + 1)

    # Step 1: Initialize ancilla to |1⟩
    prog << X(n)

    # Step 2: Apply Hadamard to all qubits
    for i in range(n + 1):
        prog << H(i)

    # Step 3: Apply oracle U_f where f(x) = s·x mod 2
    # Oracle: For each bit s_i = 1, apply CNOT from qubit i to ancilla
    for i in range(n):
        if hidden_string[i] == '1':
            prog << CNOT(i, n)

    # Step 4: Apply Hadamard to all qubits
    for i in range(n + 1):
        prog << H(i)

    # Step 5: Measure input qubits
    prog.append(measure(list(range(n)), list(range(n))))

    # Execute
    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()

    return result

def extract_hidden_string(result: dict) -> str:
    """
    Extract the hidden string from measurement results

    Args:
        result: Measurement counts dictionary

    Returns:
        The most frequently measured string (which is the hidden string)
    """
    return max(result.items(), key=lambda x: x[1])[0]

# Example usage
if __name__ == "__main__":
    # Test with various hidden strings
    test_strings = ['1011', '0101', '1111', '0001', '1000']

    for s in test_strings:
        print(f"\nHidden string: {s}")
        result = bernstein_vazirani(s)
        print(f"Measurement results: {result}")
        found = extract_hidden_string(result)
        print(f"Extracted string: {found}")
        print(f"Success: {found == s}")
```

### General Oracle Construction

```python
def create_bv_oracle(hidden_string: str) -> QCircuit:
    """
    Create Bernstein-Vazirani oracle for hidden string s

    The oracle computes f(x) = s·x mod 2

    Args:
        hidden_string: The hidden string s

    Returns:
        Quantum circuit implementing the oracle
    """
    n = len(hidden_string)
    circuit = QCircuit()

    for i in range(n):
        if hidden_string[i] == '1':
            # CNOT from input qubit i to ancilla
            circuit << CNOT(i, n)

    return circuit
```

---

## 3. Quantum Fourier Transform (QFT)

### Definition

The Quantum Fourier Transform (QFT) is the quantum analogue of the discrete Fourier transform. It acts on an n-qubit state as:

**QFT|j⟩ = (1/√N) Σₖ₌₀ᴺ⁻¹ e^(2πijk/N)|k⟩**

where N = 2ⁿ and j, k are integers from 0 to N-1.

### Matrix Representation

For N = 2 (1 qubit):
```
QFT = 1/√2 × |1  1|
            |1 -1|
     = H (Hadamard gate)
```

For N = 4 (2 qubits):
```
QFT = 1/2 × |1   1    1    1 |
           |1   i   -1   -i |
           |1  -1    1   -1 |
           |1  -i   -1    i |
```

### Circuit Construction

The QFT circuit consists of:
1. A Hadamard gate on each qubit
2. Controlled rotation gates R_k = diag(1, e^(2πi/2ᵏ))

```
q₀ ──H─────R₂─────R₃─────...─────Rₙ─────────────
q₁ ────────●───────│─────────...─────●──────────
q₂ ────────────────●─────────────────│─────────
  ·                                      ·
qₙ₋₁ ──────────────────────────────────●───────

Where R_k = |1  0|
           |0  e^(2πi/2ᵏ)|
```

#### Algorithm Steps (for n qubits)

For qubit j (from 0 to n-1):
1. Apply H to qubit j
2. For each subsequent qubit k (from j+1 to n-1):
   - Apply controlled-R_(k-j+1) with qubit k as control, j as target
3. Apply SWAP gates to reverse qubit order (or reverse in software)

### Proof of Correctness

We prove by induction that the circuit produces the QFT transformation.

**Base Case (n=1)**: Single Hadamard gate:
H|0⟩ = (|0⟩ + |1⟩)/√2 = QFT|0⟩
H|1⟩ = (|0⟩ - |1⟩)/√2 = QFT|1⟩ ✓

**Inductive Step**: Assume the construction works for n qubits.

For the (n+1)-qubit state |j⟩ = |j⟩⊗|b⟩ where j is n bits and b is the LSB:

After H on qubit 0:
H|b⟩ = (|0⟩ + (-1)ᵇ|1⟩)/√2

The controlled rotations add phases:
|j⟩|b⟩ → (1/√2)(|j⟩|0⟩ + e^(2πi⋅j/2ⁿ)|j⟩|1⟩)

When b=0: phase = 1
When b=1: phase = e^(2πi⋅j/2ⁿ)

This matches the QFT definition where the phase is e^(2πi⋅j⋅k/2ⁿ⁺¹).

By induction, the full circuit implements QFT. ✓

### Applications of QFT

1. **Phase Estimation**: Find eigenvalue of unitary operators
2. **Period Finding**: Foundation of Shor's factoring algorithm
3. **Quantum Signal Processing**: Analogous to classical FFT
4. **Hidden Subgroup Problem**: General framework for many quantum algorithms

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *
import numpy as np

def qft(n: int, reverse_qubits: bool = True) -> QProg:
    """
    Quantum Fourier Transform Implementation

    Args:
        n: Number of qubits
        reverse_qubits: Whether to reverse qubit order at end

    Returns:
        Quantum program implementing QFT
    """
    prog = QProg(n)

    # Apply QFT circuit
    for i in range(n):
        # Hadamard on qubit i
        prog << H(i)

        # Controlled rotations from subsequent qubits
        for j in range(i + 1, n):
            # Rotation angle for controlled-R_{j-i+1}
            angle = 2 * np.pi / (2 ** (j - i + 1))
            prog << CR(j, i, angle)  # CR(control=j, target=i, angle)

    # Reverse qubit order (optional - can be done classically)
    if reverse_qubits:
        for i in range(n // 2):
            prog << SWAP(i, n - 1 - i)

    return prog

def inverse_qft(n: int, reverse_qubits: bool = True) -> QProg:
    """
    Inverse Quantum Fourier Transform

    Args:
        n: Number of qubits
        reverse_qubits: Whether to reverse qubit order at start

    Returns:
        Quantum program implementing inverse QFT
    """
    prog = QProg(n)

    # Reverse qubit order first if needed
    if reverse_qubits:
        for i in range(n // 2):
            prog << SWAP(i, n - 1 - i)

    # Apply inverse QFT circuit (reverse order, negative angles)
    for i in range(n - 1, -1, -1):
        # Controlled rotations with negative angles
        for j in range(n - 1, i, -1):
            angle = -2 * np.pi / (2 ** (j - i + 1))
            prog << CR(j, i, angle)  # CR(control=j, target=i, angle)

        # Hadamard on qubit i
        prog << H(i)

    return prog

def prepare_state(n: int, state_int: int) -> QProg:
    """
    Prepare a computational basis state |state_int⟩

    Args:
        n: Number of qubits
        state_int: Integer representation of state (0 to 2^n - 1)

    Returns:
        Quantum program preparing the state
    """
    prog = QProg(n)

    # Convert integer to binary and apply X gates for '1' bits
    binary = format(state_int, f'0{n}b')
    for i, bit in enumerate(reversed(binary)):
        if bit == '1':
            prog << X(i)

    return prog

def test_qft(n: int, test_state: int):
    """
    Test QFT on a specific state

    Args:
        n: Number of qubits
        test_state: Integer state to transform
    """
    print(f"\nTesting QFT on |{test_state}⟩ with {n} qubits")

    # Prepare state, apply QFT, measure
    prog = QProg(n)
    prog.append(prepare_state(n, test_state))
    prog.append(qft(n))
    prog.append(measure(list(range(n)), list(range(n))))

    # Execute
    machine = CPUQVM()
    machine.run(prog, 5000)
    result = machine.result().get_counts()

    print(f"Measurement results: {result}")

    # Verify: For QFT|j⟩, all outcomes should have equal probability
    expected_count = 5000 / (2 ** n)
    print(f"Expected count per outcome: ~{expected_count}")

    return result

# Example usage
if __name__ == "__main__":
    # Test QFT on different states
    print("=== Quantum Fourier Transform Tests ===")

    # Test on |0⟩ (should remain |0⟩⊗ⁿ)
    test_qft(3, 0)

    # Test on |1⟩ (should create uniform superposition)
    test_qft(3, 1)

    # Test on |4⟩ (should create uniform superposition)
    test_qft(3, 4)

    # Test QFT followed by inverse QFT (should return to original state)
    print("\n=== Testing QFT * InvQFT = Identity ===")
    n = 3
    for test_state in range(8):
        prog = QProg(n)
        prog.append(prepare_state(n, test_state))
        prog.append(qft(n))
        prog.append(inverse_qft(n))
        prog.append(measure(list(range(n)), list(range(n))))

        machine = CPUQVM()
        machine.run(prog, 1000)
        result = machine.result().get_counts()

        original_bin = format(test_state, f'0{n}b')
        recovered = max(result.keys(), key=lambda k: result[k])
        print(f"|{test_state}⟩ (|{original_bin}⟩) → |{recovered}⟩")
```

### Phase Estimation Example

```python
def phase_estimation(n_counting: int, n_target: int, phase: float):
    """
    Quantum Phase Estimation Algorithm

    Estimates the phase φ of an eigenvalue e^(2πiφ) of a unitary operator.

    Args:
        n_counting: Number of counting qubits (precision)
        n_target: Number of target qubits
        phase: The actual phase to estimate

    Returns:
        Measurement result (binary estimate of phase)
    """
    prog = QProg(n_counting + n_target)

    # Step 1: Initialize counting qubits to |+⟩
    for i in range(n_counting):
        prog << H(i)

    # Step 2: Initialize target qubit to |1⟩ (eigenstate of Z)
    prog << X(n_counting)

    # Step 3: Apply controlled-U operations
    # For this demo, we simulate U = Z with eigenvalue e^(2πi⋅φ)
    # where φ = phase
    # ⚠️  Simplified demonstration: Real phase estimation uses
    # controlled-U^(2^i) operations with proper quantum arithmetic.
    # This version uses phase rotations proportional to 2^i.
    for i in range(n_counting):
        # Phase kickback: apply rotation scaled by 2^i
        # For Z operator, this gives the correct phase accumulation
        phase_angle = 2 * np.pi * phase * (2 ** i)
        prog << CR(n_counting, i, phase_angle)  # CR(control, target, angle)

    # Step 4: Apply inverse QFT to counting qubits
    prog.append(inverse_qft(n_counting))

    # Step 5: Measure counting qubits
    prog.append(measure(list(range(n_counting)), list(range(n_counting))))

    # Execute
    machine = CPUQVM()
    machine.run(prog, 2000)
    result = machine.result().get_counts()

    return result

if __name__ == "__main__":
    # Test phase estimation
    print("\n=== Phase Estimation Tests ===")

    test_phases = [0.25, 0.125, 0.375, 0.5]
    n_counting = 3

    for phase in test_phases:
        print(f"\nEstimating phase φ = {phase}")
        result = phase_estimation(n_counting, 1, phase)
        print(f"Results: {result}")

        # Extract most likely result
        best_bin = max(result.keys(), key=lambda k: result[k])
        estimated = int(best_bin, 2) / (2 ** n_counting)
        print(f"Estimated phase: {estimated}")
```

---

## 4. Simon's Algorithm

### Problem Statement

Given a function f: {0,1}ⁿ → {0,1}ⁿ that is promised to be either:
- **1-to-1 (injective)**: Each input x maps to a unique output f(x)
- **2-to-1**: There exists a non-zero string s such that f(x) = f(x ⊕ s) for all x

**Goal**: Determine whether f is 1-to-1 or 2-to-1 (and find s if 2-to-1).

Here, ⊕ denotes bitwise XOR.

### Classical Complexity

A classical deterministic algorithm requires **O(2^(n-1))** queries in the worst case to find a collision (two inputs with the same output) or confirm injectivity.

Even with randomization, finding a collision requires **O(√(2ⁿ)) = O(2^(n/2))** queries by the birthday paradox.

### Quantum Solution

Simon's algorithm solves this problem with **O(n)** queries, providing exponential speedup.

#### Algorithm Steps

1. Initialize two n-qubit registers to |0⟩|0⟩
2. Apply Hadamard gates to the first register
3. Apply the oracle U_f: |x⟩|y⟩ → |x⟩|y ⊕ f(x)⟩
4. Apply Hadamard gates to the first register
5. Measure the first register → get a value z satisfying z⋅s = 0
6. Repeat steps 1-5 to collect n-1 linearly independent equations
7. Solve the linear system to find s (or confirm 1-to-1 if no non-zero solution)

#### Circuit Diagram

```
First Register (n qubits):
|0⟩ ──H─────●─────H─────M → z₁
|0⟩ ──H─────│─────H─────M → z₂
  ·   ·     │     ·   ·
|0⟩ ──H─────│─────H─────M → zₙ

Second Register (n qubits):
|0⟩ ────────X───────────── (stores f(x))

Oracle U_f: |x⟩|y⟩ → |x⟩|y ⊕ f(x)⟩
```

### Proof of Correctness

#### Initial State

|ψ₀⟩ = |0⟩⊗ⁿ ⊗ |0⟩⊗ⁿ

#### After First Hadamard Layer

|ψ₁⟩ = (1/√2ⁿ) Σₓ|x⟩ ⊗ |0⟩⊗ⁿ

#### After Oracle Application

|ψ₂⟩ = (1/√2ⁿ) Σₓ|x⟩|f(x)⟩

For a 2-to-1 function with hidden string s, we can rewrite:

|ψ₂⟩ = (1/√2ⁿ⁺¹) Σₓ (|x⟩|f(x)⟩ + |x ⊕ s⟩|f(x ⊕ s)⟩)
     = (1/√2ⁿ⁺¹) Σₓ |x⟩|f(x)⟩ + (1/√2ⁿ⁺¹) Σₓ|x ⊕ s⟩|f(x)⟩

#### After Second Hadamard Layer

Applying H⊗ⁿ to the first register:

|ψ₃⟩ = (1/2ⁿ) Σₓ Σ_z (-1)ˣ⋅ᶻ|z⟩|f(x)⟩ + (1/2ⁿ) Σₓ Σ_z (-1)^(x⊕s)⋅ᶻ|z⟩|f(x)⟩

For a fixed |z⟩ and |f(x)⟩, the amplitude is:

α_z = (1/2ⁿ) Σ_x (-1)ˣ⋅ᶻ + (1/2ⁿ) Σ_x (-1)^(x⊕s)⋅ᶻ
     = (1/2ⁿ) Σ_x [(-1)ˣ⋅ᶻ + (-1)ˣ⋅ᶻ(-1)ˢ⋅ᶻ]
     = (1/2ⁿ) Σ_x (-1)ˣ⋅ᶻ[1 + (-1)ˢ⋅ᶻ]

**Key Insight**:
- If s⋅z = 1 (mod 2), the amplitude cancels to 0
- If s⋅z = 0 (mod 2), we get a non-zero amplitude

Therefore, measurement always yields z such that z⋅s = 0.

#### Solving for s

Each measurement gives us one linear equation: z⋅s = 0
After n-1 linearly independent measurements, we have a system:
- The null space has dimension 1
- The unique (up to scaling) non-zero solution is s

If no non-zero solution exists, the function is 1-to-1.

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *
import numpy as np

def simons_oracle(n: int, hidden_string: str, is_injective: bool = False) -> QProg:
    """
    Create Simon's oracle for a 2-to-1 function with hidden string s

    For this implementation, we use f(x) = x if x[0]=0, f(x) = x ⊕ s if x[0]=1
    This ensures f(x) = f(x ⊕ s) for all x

    Args:
        n: Number of qubits
        hidden_string: The hidden string s (n bits)
        is_injective: If True, create a 1-to-1 oracle instead

    Returns:
        Quantum circuit implementing the oracle
    """
    prog = QProg(2 * n)  # n input + n output qubits

    if is_injective:
        # 1-to-1: f(x) = x (simple copy)
        for i in range(n):
            prog << CNOT(i, n + i)
    else:
        # 2-to-1: f(x) = x if first bit is 0, x ⊕ s if first bit is 1
        # First copy x to output
        for i in range(n):
            prog << CNOT(i, n + i)

        # Then XOR with s if first bit is 1
        # Use CNOT to control by first input qubit (qubit 0)
        for i in range(n):
            if hidden_string[i] == '1':
                # X(n + i) controlled by qubit 0 = CNOT(0, n + i)
                prog << CNOT(0, n + i)

    return prog

def simons_algorithm(n: int, hidden_string: str = None, num_measurements: int = None):
    """
    Simon's Algorithm Implementation

    Args:
        n: Number of input qubits
        hidden_string: The hidden string s (None for testing 1-to-1)
        num_measurements: Number of measurements to take (default: n-1 or n)

    Returns:
        Dictionary with measurement results and solution
    """
    if hidden_string is None:
        is_injective = True
        hidden_string = '0' * n
    else:
        is_injective = False

    if num_measurements is None:
        num_measurements = n if is_injective else n - 1

    measurements = []

    for trial in range(num_measurements):
        # Create quantum program
        prog = QProg(2 * n)

        # Step 1: Initialize both registers
        # (Already in |0⟩ state)

        # Step 2: Apply Hadamard to first register
        for i in range(n):
            prog << H(i)

        # Step 3: Apply oracle U_f
        prog.append(simons_oracle(n, hidden_string, is_injective))

        # Step 4: Apply Hadamard to first register
        for i in range(n):
            prog << H(i)

        # Step 5: Measure first register
        prog.append(measure(list(range(n)), list(range(n))))

        # Execute
        machine = CPUQVM()
        machine.run(prog, 1)  # Single shot per trial
        result = machine.result().get_counts()

        # Get the measured value
        measured_state = max(result.keys(), key=lambda k: result[k])
        measurements.append(measured_state)

    # Solve the linear system
    solution = solve_simons_system(measurements, n)

    return {
        'measurements': measurements,
        'solution': solution,
        'hidden_string': hidden_string if not is_injective else None,
        'is_injective': is_injective
    }

def solve_simons_system(measurements: list, n: int) -> str:
    """
    Solve the linear system z·s = 0 for all measured z

    Args:
        measurements: List of measured binary strings
        n: Length of solution string

    Returns:
        The hidden string s (or '0'*n if 1-to-1)
    """
    # Convert measurements to binary matrix
    matrix = []
    for m in measurements:
        row = [int(bit) for bit in m]
        matrix.append(row)

    # Perform Gaussian elimination over GF(2)
    matrix = np.array(matrix, dtype=int)
    rows, cols = matrix.shape

    # Augmented matrix for finding null space
    aug = np.concatenate([matrix, np.eye(cols, dtype=int)], axis=0)

    # Gaussian elimination
    pivot_row = 0
    for col in range(cols):
        # Find pivot
        for row in range(pivot_row, rows):
            if aug[row, col] == 1:
                aug[[pivot_row, row]] = aug[[row, pivot_row]]
                break
        else:
            continue

        # Eliminate below and above
        for row in range(rows):
            if row != pivot_row and aug[row, col] == 1:
                aug[row] = (aug[row] + aug[pivot_row]) % 2

        pivot_row += 1
        if pivot_row >= rows:
            break

    # Find non-zero vector in null space
    # If rank is n, only solution is 0 (1-to-1)
    # If rank is n-1, find the unique non-zero solution

    rank = pivot_row

    if rank == n:
        return '0' * n  # Only trivial solution (1-to-1)
    else:
        # Find vector orthogonal to all rows
        # Use the fact that null space has dimension 1
        for i in range(2**n):
            candidate = format(i, f'0{n}b')
            valid = True
            for row_idx in range(rank):
                dot_product = sum(int(matrix[row_idx][j]) * int(candidate[j])
                                 for j in range(n)) % 2
                if dot_product != 0:
                    valid = False
                    break
            if valid and candidate != '0' * n:
                return candidate

    return '0' * n

# Example usage
if __name__ == "__main__":
    print("=== Simon's Algorithm Tests ===\n")

    # Test 1: 2-to-1 function with s = 110
    n = 3
    s = "110"
    print(f"Test 1: Finding hidden string s = {s}")
    result = simons_algorithm(n, s)
    print(f"Measurements: {result['measurements']}")
    print(f"Found solution: {result['solution']}")
    print(f"Correct: {result['solution'] == s}\n")

    # Test 2: 1-to-1 function
    print("Test 2: Testing 1-to-1 function")
    result = simons_algorithm(n, None)
    print(f"Measurements: {result['measurements']}")
    print(f"Found solution: {result['solution']}")
    print(f"Correctly identified as 1-to-1: {result['solution'] == '000'}\n")

    # Test 3: Larger example
    n = 4
    s = "1011"
    print(f"Test 3: Finding hidden string s = {s}")
    result = simons_algorithm(n, s)
    print(f"Measurements: {result['measurements']}")
    print(f"Found solution: {result['solution']}")
    print(f"Correct: {result['solution'] == s}")
```

### Significance

Simon's algorithm (1994) was the first quantum algorithm to show exponential speedup over classical computation. It inspired:

1. **Shor's Algorithm**: Uses similar periodicity detection
2. **Hidden Subgroup Problem**: General framework for many quantum algorithms
3. **Collision Finding**: Foundation for quantum cryptanalysis

---

## 5. Shor's Factoring Algorithm

### Problem Statement

**Integer Factorization**: Given a composite integer N, find its prime factors.

For example, if N = 15, find that 15 = 3 × 5.

### Classical Complexity

The best known classical algorithm (General Number Field Sieve) has complexity:
- **O(exp((64/9)^(1/3) × (log N)^(1/3) × (log log N)^(2/3)))**

This is super-polynomial but sub-exponential, making large-scale factorization impractical.

### Quantum Solution

Shor's algorithm factors integers in **polynomial time**: O((log N)³).

#### Reduction to Order-Finding

The key insight: Factorizing N reduces to finding the period of a function.

**Order-Finding Problem**: Given integers a and N (coprime), find the smallest r > 0 such that:
a^r ≡ 1 (mod N)

This r is called the **order** of a modulo N.

**From Order to Factors**:
If r is even and a^(r/2) ≠ -1 (mod N), then:
- gcd(a^(r/2) - 1, N) is a non-trivial factor of N
- gcd(a^(r/2) + 1, N) is also a factor

#### Algorithm Steps

1. **Classical Preprocessing**:
   - Check if N is even (if so, return 2)
   - Check if N is a power of a prime
   - Randomly select a ∈ {2, ..., N-1}
   - Check if gcd(a, N) > 1 (if so, return gcd(a, N))

2. **Quantum Order-Finding**:
   - Use Quantum Phase Estimation to find the order r of a mod N
   - The function f(x) = a^x mod N has period r
   - Use QFT to extract this period

3. **Classical Postprocessing**:
   - Verify r is the correct order
   - If r is odd or a^(r/2) ≡ -1 (mod N), restart with different a
   - Otherwise, compute factors using gcd

#### Circuit Diagram

```
Counting Register (n qubits):
|0⟩ ──H─────U─────U²─────U⁴─────...─────U^(2^(n-1))─────InvQFT─────M
       │      │       │        │                           │
       │      │       │        │                           │
|0⟩ ──H─────U─────U²─────U⁴─────...─────U^(2^(n-1))─────InvQFT─────M

Target Register (stores state modulo N):
|1⟩ ──────────────────────────────────────────────────────────────────

Where U|y⟩ = |(a·y) mod N⟩
```

### Quantum Phase Estimation for Order-Finding

The core of Shor's algorithm uses QPE:

1. Prepare state: (1/√2ⁿ) Σₖ|k⟩|1⟩

2. Apply controlled-U^(2ʲ) operations:
   → (1/√2ⁿ) Σₖ e^(2πi·k·s/r)|k⟩|aˢ mod N⟩

3. Apply inverse QFT to extract s/r

4. Measure to get an approximation of s/r

5. Use continued fractions to extract r

### Example: Factoring N = 15

Let's factor 15 using a = 2:

1. **Classical**: gcd(2, 15) = 1 (proceed)

2. **Quantum**: Find order r of 2 mod 15
   - 2¹ = 2 (mod 15)
   - 2² = 4 (mod 15)
   - 2³ = 8 (mod 15)
   - 2⁴ = 16 ≡ 1 (mod 15) ← r = 4

3. **Extract factors**:
   - r = 4 is even ✓
   - a^(r/2) = 2² = 4 ≠ -1 (mod 15) ✓
   - gcd(4 - 1, 15) = gcd(3, 15) = 3 ✓
   - gcd(4 + 1, 15) = gcd(5, 15) = 5 ✓

Result: 15 = 3 × 5

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *
import numpy as np
from math import gcd
from fractions import Fraction

def modular_multiplication(a: int, N: int) -> callable:
    """
    Create a function for modular multiplication: (x) → (a*x mod N)

    Args:
        a: Multiplication factor
        N: Modulus

    Returns:
        Function implementing modular multiplication
    """
    def multiply(x: int) -> int:
        return (a * x) % N
    return multiply

def shors_qpe_circuit(a: int, N: int, n_counting: int):
    """
    Quantum Phase Estimation circuit for order-finding

    Args:
        a: Base for exponentiation
        N: Number to factor
        n_counting: Number of counting qubits (precision)

    Returns:
        Quantum program for phase estimation
    """
    # Need enough qubits to represent values up to N-1
    n_target = (N - 1).bit_length()
    prog = QProg(n_counting + n_target)

    # Step 1: Initialize counting qubits to |+⟩
    for i in range(n_counting):
        prog << H(i)

    # Step 2: Initialize target to |1⟩
    prog << X(n_counting)

    # Step 3: Apply controlled-U^(2^j) operations
    # U|y⟩ = |(a*y) mod N⟩
    #
    # ⚠️  IMPORTANT WARNING  ⚠️
    # This is a DEMONSTRATION VERSION only!
    # Real Shor's algorithm requires quantum modular multiplication circuits
    # which involve thousands of gates and are not practical for current simulators.
    # This implementation uses phase rotations to simulate the order-finding
    # for specific known cases (N=15, a=2).
    #
    # For actual implementation, see:
    # - Beauregard's circuit (quant-ph/0205095)
    # - Modular exponentiation using quantum adders and multipliers
    #

    # For demonstration, we use phase rotations instead
    # The order r gives phase = s/r for eigenvalue e^(2πi·s/r)
    # For N=15, a=2, we have r=4, so phases are 0, 1/4, 2/4, 3/4

    # This simulates the order-finding for known cases
    if N == 15 and a == 2:
        r = 4  # Order of 2 mod 15
        for j in range(n_counting):
            # Controlled phase rotation
            angle = 2 * np.pi / (r * (2 ** j))
            prog << CR(n_counting, j, angle)

    # Step 4: Apply inverse QFT to counting qubits
    prog.append(inverse_qft(n_counting))

    # Step 5: Measure counting qubits
    prog.append(measure(list(range(n_counting)), list(range(n_counting))))

    return prog

def continued_fraction(x: int, n: int) -> tuple:
    """
    Extract the denominator from a fraction x/2^n using continued fractions

    Args:
        x: Numerator (measurement result)
        n: Denominator power (2^n)

    Returns:
        Tuple of (numerator, denominator) in reduced form
    """
    frac = Fraction(x, 2**n)
    return frac.numerator, frac.denominator

def find_order_from_measurement(measurements: list, N: int) -> int:
    """
    Find the order r from phase estimation measurements

    Args:
        measurements: List of measurement results
        N: The modulus

    Returns:
        The order r (or best guess)
    """
    candidates = {}

    for m in measurements:
        num, den = continued_fraction(int(m, 2), len(m))

        # Try to extract order from denominator
        if den > 1 and den < N:
            # Verify: a^den ≡ 1 (mod N)?
            # For now, use the denominator as candidate
            if den not in candidates:
                candidates[den] = 0
            candidates[den] += 1

    # Return most common candidate
    if candidates:
        return max(candidates.keys(), key=lambda k: candidates[k])
    return None

def shors_algorithm(N: int, max_attempts: int = 10):
    """
    Shor's Factoring Algorithm

    Args:
        N: Integer to factor
        max_attempts: Maximum number of random a values to try

    Returns:
        Tuple of (factor1, factor2) or None if failed
    """
    # Step 1: Classical preprocessing
    if N % 2 == 0:
        return (2, N // 2)

    # Check if N is a power
    for p in range(2, int(np.sqrt(N)) + 1):
        if p ** int(np.round(np.log(N) / np.log(p))) == N:
            return (p, N // p)

    # Step 2: Try different values of a
    for attempt in range(max_attempts):
        a = np.random.randint(2, N)

        # Check if a shares factor with N
        g = gcd(a, N)
        if g > 1:
            return (g, N // g)

        print(f"Attempt {attempt + 1}: Trying a = {a}")

        # Step 3: Quantum order-finding
        n_counting = 8  # Precision
        prog = shors_qpe_circuit(a, N, n_counting)

        machine = CPUQVM()
        measurements = []

        # Collect multiple measurements
        for _ in range(50):
            machine.run(prog, 1)
            result = machine.result().get_counts()
            measured = max(result.keys(), key=lambda k: result[k])
            measurements.append(measured)

        # Find the order r
        r = find_order_from_measurement(measurements, N)

        if r is None or r == 0:
            print("  Could not determine order, retrying...")
            continue

        print(f"  Found order r = {r}")

        # Verify order
        if pow(a, r, N) != 1:
            print("  Order verification failed, retrying...")
            continue

        # Step 4: Extract factors from order
        if r % 2 == 1:
            print("  Order is odd, retrying...")
            continue

        a_half_r = pow(a, r // 2, N)
        if a_half_r == N - 1:  # a^(r/2) ≡ -1 (mod N)
            print("  a^(r/2) ≡ -1 (mod N), retrying...")
            continue

        factor1 = gcd(a_half_r - 1, N)
        factor2 = gcd(a_half_r + 1, N)

        if factor1 * factor2 == N and factor1 > 1 and factor2 > 1:
            print(f"  Success! Found factors: {factor1} × {factor2}")
            return (factor1, factor2)
        else:
            print(f"  Got {factor1} and {factor2}, retrying...")

    print("Failed to find factors after all attempts")
    return None

# Example usage
if __name__ == "__main__":
    print("=== Shor's Factoring Algorithm ===\n")

    # Example: Factor 15
    print("Factoring N = 15:")
    result = shors_algorithm(15)
    if result:
        print(f"\nResult: 15 = {result[0]} × {result[1]}")

    # Additional examples
    test_numbers = [21, 35, 39]
    for N in test_numbers:
        print(f"\nFactoring N = {N}:")
        result = shors_algorithm(N)
        if result:
            print(f"Result: {N} = {result[0]} × {result[1]}")
```

### Simplified Modular Exponentiation Circuit

For a complete implementation, here's a helper for modular exponentiation:

```python
def modular_exponentiation_circuit(a: int, power: int, N: int, base_qubit: int, target_start: int):
    """
    Create circuit for a^power mod N (simplified demonstration)

    Real implementation requires:
    - Quantum adders
    - Quantum multipliers
    - Modular reduction circuits

    Args:
        a: Base
        power: Exponent (as power of 2)
        N: Modulus
        base_qubit: Control qubit
        target_start: Starting target qubit
    """
    circuit = QCircuit()

    # This is a placeholder - real implementation is complex
    # In practice, use techniques like:
    # - Beauregard's modular multiplication
    # - Draper's QFT-based addition
    # - Approximate methods for large N

    return circuit
```

### Significance

Shor's algorithm (1994) is one of the most important quantum algorithms:

1. **Cryptographic Impact**: Breaks RSA, ECC, and other public-key cryptosystems
2. **Theoretical**: First quantum algorithm for a practically important problem
3. **Exponential Speedup**: Super-polynomial to polynomial speedup
4. **Motivation**: Primary driver for quantum computing research

---

## 6. Quantum Walk

### Problem Statement

Quantum walks are the quantum analogue of classical random walks. While classical random walks have been used extensively in algorithms (approximate counting, sampling, optimization), quantum walks can provide speedups for many of these problems.

### Classical Random Walks

A classical random walk on a graph:
- At each step, move to a random neighbor
- Probability distribution spreads as O(√t) after t steps
- Used in many randomized algorithms

### Quantum Walk - Continuous Time

The continuous-time quantum walk is governed by the Schrödinger equation:

i(d/dt)|ψ(t)⟩ = H|ψ(t)⟩

where H is typically the graph Laplacian or adjacency matrix.

The solution is: |ψ(t)⟩ = e^(-iHt)|ψ(0)⟩

### Quantum Walk - Discrete Time

Discrete-time quantum walks use two operators:

1. **Coin Operator C**: Mixes amplitudes at each vertex
   - For binary walk: C = H (Hadamard)
   - For d-dimensional walk: C is d×d unitary (e.g., Grover diffusion)

2. **Shift Operator S**: Moves amplitude between vertices
   - S|v, d⟩ = |v + e_d, d⟩ where e_d is unit vector in direction d

**Full Step**: U = S(C ⊗ I)

#### Circuit for Binary Quantum Walk on a Line

```
Coin qubit (direction):
|c⟩ ──H─────●─────H─────●─────...
          │          │

Position qubits (n qubits for 2^n positions):
|p⟩ ───────X─────......─────X─────......
│
│
|p⟩ ───────X─────......─────X─────......

Shift operator: conditional increment/decrement based on coin
```

### Algorithm Steps (Line Graph)

For a quantum walk on a line with 2^n positions:

1. Initialize: |ψ(0)⟩ = |0⟩⊗ⁿ ⊗ |0⟩ (position |0⟩, coin |0⟩)
2. For each step t = 1 to T:
   a. Apply coin operator H to coin qubit
   b. Apply shift operator:
      - If coin = |0⟩: increment position
      - If coin = |1⟩: decrement position
3. Measure position distribution

### Example: 3-Node Line

For a line with nodes {0, 1, 2}:

**Classical random walk** after t steps:
- Distribution is binomial
- Standard deviation: O(√t)

**Quantum walk** after t steps:
- Ballistic spread: O(t)
- Probability distribution has interference patterns
- Much faster mixing for some graphs

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *
import numpy as np

def quantum_walk_step(n_position: int) -> QProg:
    """
    One step of discrete-time quantum walk on a line

    Args:
        n_position: Number of position qubits

    Returns:
        Quantum program for one walk step
    """
    prog = QProg(n_position + 1)  # +1 for coin qubit

    coin_qubit = 0  # First qubit is coin
    position_start = 1  # Position qubits follow

    # Step 1: Apply coin operator (Hadamard on coin)
    prog << H(coin_qubit)

    # Step 2: Apply shift operator
    # If coin = |0⟩, increment position
    # If coin = |1⟩, decrement position

    # This is a simplified version using controlled operations
    # Real implementation requires quantum arithmetic circuits

    # For demonstration: 2-position walk (1 qubit position)
    if n_position == 1:
        # Controlled increment/decrement for single position qubit
        # CNOT with coin as control
        prog << CNOT(coin_qubit, position_start)

    # For larger walks, need quantum adder/subtractor circuits
    else:
        # Placeholder for general case
        # Would use quantum ripple-carry adder
        pass

    return prog

def quantum_walk_line(n_steps: int, n_position: int = 1):
    """
    Quantum walk on a line for specified number of steps

    Args:
        n_steps: Number of walk steps
        n_position: Number of position qubits

    Returns:
        Measurement results showing position distribution
    """
    prog = QProg(n_position + 1)

    # Start at position |0⟩, coin |0⟩
    # (default initialization)

    # Apply walk steps
    for _ in range(n_steps):
        prog.append(quantum_walk_step(n_position))

    # Measure position qubits (not coin)
    prog.append(measure(list(range(1, n_position + 1)),
                        list(range(n_position))))

    # Execute
    machine = CPUQVM()
    machine.run(prog, 5000)
    result = machine.result().get_counts()

    return result

def quantum_walk_cycle(n_nodes: int, n_steps: int):
    """
    Quantum walk on a cycle graph

    Args:
        n_nodes: Number of nodes in cycle (must be power of 2)
        n_steps: Number of walk steps

    Returns:
        Measurement results
    """
    n_position = int(np.log2(n_nodes))
    prog = QProg(n_position + 1)

    # Initialize to position |0⟩

    for _ in range(n_steps):
        # Coin operator
        prog << H(0)

        # Shift operator on cycle (modular addition/subtraction)
        # This requires quantum modular arithmetic
        # Simplified: use CNOT for 2-node cycle
        if n_nodes == 2:
            prog << CNOT(0, 1)
        else:
            # Placeholder for general modular arithmetic
            pass

    # Measure position
    prog.append(measure(list(range(1, n_position + 1)),
                        list(range(n_position))))

    machine = CPUQVM()
    machine.run(prog, 5000)
    return machine.result().get_counts()

def grover_coin(d: int) -> np.ndarray:
    """
    Create Grover diffusion coin operator for d-dimensional walk

    Args:
        d: Dimension (number of directions)

    Returns:
        d×d unitary matrix
    """
    H = 2 * np.ones((d, d)) / d - np.eye(d)
    return H

def quantum_walk_hypercube(dim: int, steps: int):
    """
    Quantum walk on a hypercube graph

    Args:
        dim: Dimension of hypercube (2^dim nodes)
        steps: Number of steps

    Returns:
        Measurement results
    """
    # Hypercube has dim qubits for position
    # Plus log2(dim) qubits for coin (direction)
    n_coin = int(np.ceil(np.log2(dim)))

    prog = QProg(dim + n_coin)

    # Implementation would use:
    # - Coin: Grover operator on n_coin qubits
    # - Shift: Edges of hypercube (bit flips)

    for _ in range(steps):
        # Coin operator (simplified)
        for i in range(n_coin):
            prog << H(i)

        # Shift operator: flip one bit based on coin
        # This is complex - requires controlled operations
        pass

    # Measure position qubits
    prog.append(measure(list(range(n_coin, dim + n_coin)),
                        list(range(dim))))

    return prog

# Example usage
if __name__ == "__main__":
    print("=== Quantum Walk Examples ===\n")

    # Example 1: Simple 2-position walk
    print("1. Quantum walk on 2-position line:")
    for steps in [1, 2, 3, 5, 10]:
        result = quantum_walk_line(steps, 1)
        print(f"  After {steps} steps: {result}")

    # Example 2: Comparison with classical
    print("\n2. Comparing quantum vs classical walk spread:")
    n_steps = [5, 10, 20]
    for steps in n_steps:
        result = quantum_walk_line(steps, 1)
        positions = list(result.keys())
        # Classical: spread ~ sqrt(steps)
        # Quantum: can spread linearly
        print(f"  Steps {steps}: visited positions {positions}")

    # Example 3: Cycle walk
    print("\n3. Quantum walk on 4-node cycle:")
    result = quantum_walk_cycle(4, 5)
    print(f"  Distribution: {result}")
```

### Quantum Walk Speedups

Quantum walks provide speedups for:

1. **Element Distinctness**: O(N^(2/3)) vs O(N^(3/4)) classically
2. **Triangle Finding**: O(N^(1.25)) vs O(N^(1.5)) classically
3. **Formula Evaluation**: Quadratic speedup for certain formulas
4. **Graph Problems**: Connectivity, bipartiteness testing

### Significance

Quantum walks are a fundamental paradigm:
- Universal for quantum computation (any quantum algorithm can be viewed as a walk)
- Natural framework for designing new algorithms
- Provide intuitive understanding of quantum speedup
- Basis for many meta-algorithms

---

## 7. Durr-Høyer Minimum Finding

### Problem Statement

Given a function f: {0, 1, ..., N-1} → ℝ and access to a quantum oracle that compares values, find the index i that minimizes f(i).

**Goal**: Find i such that f(i) = minₓ f(x) with high probability.

### Classical Complexity

Classically, finding the minimum requires **N queries** in the worst case (must examine all elements).

### Quantum Solution

The Durr-Høyer algorithm uses Grover's search as a subroutine to find the minimum with **O(√N)** queries.

#### Algorithm Outline

The algorithm maintains a current "threshold" index y and searches for any index with smaller value:

1. **Initialize**: Pick random index y uniformly from {0, ..., N-1}
2. **Repeat** for O(log N) iterations:
   a. Initialize threshold T = f(y)
   b. Use Grover's algorithm to search for index x where f(x) < T
   c. If such x is found, set y = x (new minimum found)
   d. If no such x found after √N iterations, y is the minimum
3. **Return** y as the minimum

#### Comparison Oracle

The algorithm uses a quantum oracle that compares f(x) with a threshold:

O_compare|x⟩|0⟩ = |x⟩|f(x) < T⟩

where the second qubit is |1⟩ if f(x) < T, |0⟩ otherwise.

#### Circuit Diagram

```
Index register (n qubits):
|x⟩ ──H─────●─────H─────...─────H─────M
         │
         │
Comparison qubit:
|0⟩ ──────O_compare─────────────────────

Grover iterations:
Each iteration uses O_compare to mark states with f(x) < T
```

### Algorithm Steps (Detailed)

1. **Initialize**:
   - Select random y ∈ {0, ..., N-1}
   - Set threshold = f(y)

2. **Search phase** (repeat ~22.5√N + 1.5 log₂N times):
   - Start with uniform superposition: (1/√N) Σₓ|x⟩
   - Use Grover with oracle marking {x : f(x) < threshold}
   - After iterations, measure to get candidate x
   - If f(x) < threshold: threshold = f(x), y = x
   - If f(x) ≥ threshold: no improvement, continue

3. **Verification**:
   - After sufficient repetitions without improvement, y is the minimum
   - Probability of error < 1/2

### Proof Sketch of Correctness

**Key Insight**: The expected number of candidates with value < f(y) is at most N/2 (since y is random).

Let M = {x : f(x) < f(y)} be the set of better candidates.

**Probability** |M| ≤ N/2: At least 1/2 (by symmetry).

**If |M| ≤ N/2**: Grover finds element of M with high probability in O(√(N/|M|)) iterations.

**Expected iterations**: Each round either finds a better element or confirms optimality. The expected number of rounds is O(log N) because the threshold decreases exponentially.

**Total complexity**: O(√N × log N) = O(√N log N)

With more careful analysis: O(√N) (constant factor ~22.5)

### PyQPanda3 Implementation

```python
from pyqpanda3.core import *
import numpy as np
import random

def comparison_oracle(n: int, values: list, threshold: float) -> QProg:
    """
    Create oracle that marks indices where value < threshold

    Args:
        n: Number of index qubits
        values: List of function values
        threshold: Comparison threshold

    Returns:
        Quantum circuit implementing the comparison oracle
    """
    prog = QProg(n + 1)  # n index + 1 comparison qubit

    # Mark states where values[index] < threshold
    # In practice, this requires quantum comparison circuits
    # For demonstration, we hardcode for small n

    for i, val in enumerate(values):
        if val < threshold:
            # Mark this basis state
            # Flip phase if index matches i
            binary = format(i, f'0{n}b')
            for j, bit in enumerate(binary):
                if bit == '0':
                    prog << X(j)

            # Multi-controlled Z (phase flip) using control method
            # Z = H · X · H, so controlled-Z = H · CNOT · H
            # Apply H to ancilla, multi-controlled X, then H
            prog << H(n)
            # Multi-controlled X using control method
            x_gate = X(n)
            mcnot = x_gate.control(list(range(n)))
            prog << mcnot
            prog << H(n)

            # Uncompute
            for j, bit in enumerate(binary):
                if bit == '0':
                    prog << X(j)

    return prog

def grover_search(n: int, oracle: QProg, num_iterations: int) -> int:
    """
    Grover's search algorithm

    Args:
        n: Number of qubits
        oracle: Oracle circuit
        num_iterations: Number of Grover iterations

    Returns:
        Measured index
    """
    prog = QProg(n)

    # Initialize to uniform superposition
    for i in range(n):
        prog << H(i)

    # Grover iterations
    for _ in range(num_iterations):
        # Oracle
        prog.append(oracle)

        # Diffusion operator
        for i in range(n):
            prog << H(i)
            prog << X(i)

        # Multi-controlled Z using control method
        prog << H(n - 1)
        # Multi-controlled X: X(n-1) controlled by qubits 0 to n-2
        x_gate = X(n - 1)
        mcnot = x_gate.control(list(range(n - 1)))
        prog << mcnot
        prog << H(n - 1)

        # Uncompute H-X
        for i in range(n):
            prog << X(i)
            prog << H(i)

    # Measure
    prog.append(measure(list(range(n)), list(range(n))))

    # Execute
    machine = CPUQVM()
    machine.run(prog, 1)
    result = machine.result().get_counts()

    # Return most likely result
    return int(max(result.keys(), key=lambda k: result[k]), 2)

def durr_hoyer_minimum(n: int, values: list) -> tuple:
    """
    Durr-Høyer Minimum Finding Algorithm

    Args:
        n: Number of qubits (N = 2^n)
        values: List of function values f(0), ..., f(N-1)

    Returns:
        Tuple of (minimum_index, minimum_value)
    """
    N = 2 ** n
    if len(values) != N:
        raise ValueError(f"Expected {N} values, got {len(values)}")

    # Step 1: Initialize with random index
    y = random.randint(0, N - 1)
    threshold = values[y]

    print(f"Initial: y = {y}, f(y) = {threshold}")

    # Constants for algorithm
    # Number of iterations: 22.5*sqrt(N) + 1.5*log2(N)
    max_iterations = int(22.5 * np.sqrt(N) + 1.5 * n)

    # Repeat for improving minimum
    for round_num in range(10):  # O(log N) rounds
        print(f"\nRound {round_num + 1}: threshold = {threshold}")

        # Search for value less than threshold
        oracle = comparison_oracle(n, values, threshold)

        # Estimate number of solutions
        # If few solutions, need more iterations
        # We use the maximum safe number
        num_grover_iters = int(np.pi / 4 * np.sqrt(N))

        # Run Grover search
        candidate = grover_search(n, oracle, num_grover_iters)
        candidate_value = values[candidate]

        print(f"  Candidate: {candidate}, f({candidate}) = {candidate_value}")

        if candidate_value < threshold:
            print(f"  Found better minimum!")
            threshold = candidate_value
            y = candidate
        else:
            # No improvement in this round
            print(f"  No improvement, checking if minimum found...")

            # Verify by checking if we really found the minimum
            actual_min = min(values)
            if threshold == actual_min:
                print(f"  Confirmed minimum: {threshold}")
                break

    return y, threshold

def classical_minimum(values: list) -> tuple:
    """Classical minimum finding for comparison"""
    min_idx = 0
    min_val = values[0]
    for i, val in enumerate(values):
        if val < min_val:
            min_idx = i
            min_val = val
    return min_idx, min_val

# Example usage
if __name__ == "__main__":
    print("=== Durr-Høyer Minimum Finding ===\n")

    # Example 1: Small example
    print("Example 1: Finding minimum in array of 8 values")
    n = 3
    values = [15, 7, 22, 3, 11, 19, 5, 9]
    print(f"Values: {values}")

    idx, val = durr_hoyer_minimum(n, values)
    print(f"\nQuantum result: index {idx}, value {val}")

    class_idx, class_val = classical_minimum(values)
    print(f"Classical result: index {class_idx}, value {class_val}")
    print(f"Correct: {idx == class_idx and val == class_val}")

    # Example 2: Comparison of query complexity
    print("\n\nExample 2: Query complexity comparison")
    sizes = [4, 8, 16, 32]
    for N in sizes:
        n = int(np.log2(N))
        values = [random.randint(1, 100) for _ in range(N)]

        classical_queries = N
        quantum_queries = int(22.5 * np.sqrt(N))

        print(f"N = {N}:")
        print(f"  Classical queries: {classical_queries}")
        print(f"  Quantum queries: ~{quantum_queries}")
        print(f"  Speedup: {classical_queries / quantum_queries:.1f}x")

# Helper function for phase oracle
def phase_oracle(n: int, target_indices: list) -> QProg:
    """
    Create phase oracle that flips phase for target indices

    Args:
        n: Number of qubits
        target_indices: List of indices to mark

    Returns:
        Quantum circuit implementing phase oracle
    """
    prog = QProg(n)

    for idx in target_indices:
        binary = format(idx, f'0{n}b')

        # Apply X gates for 0 bits
        for j, bit in enumerate(binary):
            if bit == '0':
                prog << X(j)

        # Multi-controlled Z using control method
        prog << H(n - 1)
        # Multi-controlled X: X(n-1) controlled by qubits 0 to n-2
        x_gate = X(n - 1)
        mcnot = x_gate.control(list(range(n - 1)))
        prog << mcnot
        prog << H(n - 1)

        # Uncompute X gates
        for j, bit in enumerate(binary):
            if bit == '0':
                prog << X(j)

    return prog
```

### Complexity Analysis

**Query Complexity**: O(√N)

More precisely: ~22.5√N queries on average

**Space Complexity**: O(n) = O(log N) qubits

**Success Probability**: ≥ 1/2 (can be boosted with repetition)

### Applications

1. **Quantum Minimum Finding**: Subroutine in many algorithms
2. **Quantum Clustering**: Finding cluster centers
3. **Quantum Optimization**: Combinatorial optimization problems
4. **Quantum Machine Learning**: Nearest neighbor search

### Significance

The Durr-Høyer algorithm (1996) demonstrates:

1. **Generic Speedup**: Quadratic speedup for unstructured search
2. **Subroutine Value**: Used as building block in many algorithms
3. **Optimality**: Cannot be improved beyond O(√N) for unstructured search
4. **Practical**: Actually useful algorithm, not just theoretical

---

## Summary and Comparison

| Algorithm | Problem | Classical Complexity | Quantum Complexity | Speedup |
|-----------|---------|----------------------|-------------------|---------|
| Deutsch-Jozsa | Constant vs balanced | 2^(n-1) + 1 queries | 1 query | Exponential |
| Bernstein-Vazirani | Find hidden string | n queries | 1 query | Linear |
| QFT | Fourier transform | O(N log N) | O(n²) | Polynomial |
| Simon's Algorithm | Period finding | O(2^(n-1)) queries | O(n) queries | Exponential |
| Shor's Algorithm | Integer factorization | O(exp((log N)^(1/3))) | O((log N)³) | Exponential |
| Quantum Walk | Graph traversal | O(N) mixing | O(√N) mixing | Quadratic |
| Durr-Høyer | Minimum finding | O(N) queries | O(√N) queries | Quadratic |

### Key Takeaways

1. **Deutsch-Jozsa**: First algorithm showing exponential quantum advantage
2. **Bernstein-Vazirani**: Simple algorithm with clear linear speedup
3. **QFT**: Fundamental building block for many advanced algorithms
4. **Simon's Algorithm**: Exponential speedup that inspired Shor's algorithm
5. **Shor's Algorithm**: Practical impact on cryptography, exponential speedup
6. **Quantum Walk**: Universal computational paradigm, provides algorithmic framework
7. **Durr-Høyer**: Quadratic speedup for fundamental search problem

All seven demonstrate the power of:
- **Superposition**: Processing multiple inputs simultaneously
- **Interference**: Combining amplitudes constructively/destructively
- **Entanglement**: Creating correlations between qubits
- **Phase Estimation**: Extracting periodicity and hidden structure

---

## Further Reading

### Foundational Papers
- Deutsch, D. & Jozsa, R. (1992). "Rapid solution of problems by quantum computation"
- Bernstein, E. & Vazirani, U. (1993). "Quantum complexity theory"
- Simon, D.R. (1994). "On the power of quantum computation"
- Shor, P.W. (1994). "Algorithms for quantum computation: discrete logarithms and factoring"
- Dürr, C. & Høyer, P. (1996). "A quantum algorithm for finding the minimum"
- Aharonov, Y. et al. (2001). "Quantum walks on graphs"

### Textbooks
- Nielsen & Chuang: "Quantum Computation and Quantum Information" - Chapters 1-2, 5-6
- Kaye, Laflamme, Mosca: "An Introduction to Quantum Computing"
- Mermin: "Quantum Computer Science: An Introduction"

### Online Resources
- Qiskit Textbook: Quantum Algorithms
- IBM Quantum Learning: Shor's Algorithm
- Lecture notes on Quantum Walks (Childs, Santha)

### Survey Papers
- Montanaro, A. & de Wolf, R. (2016). "A survey of quantum property testing"
- Ambainis, A. (2014). "Quantum walk algorithm for element distinctness"
- Childs, A.M. (2010). "On the relationship between continuous- and discrete-time quantum walks"

---

## Related Documents in This Series

- [01. Mathematical Foundations](01_math_foundations.md) - Linear algebra prerequisites
- [03. Quantum Gates](03_quantum_gates.md) - Single and multi-qubit gates
- [05. Entanglement](05_entanglement.md) - Bell states and entanglement
