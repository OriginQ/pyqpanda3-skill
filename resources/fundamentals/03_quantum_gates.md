# Quantum Gates - Complete Reference

## Overview

Quantum gates are unitary operations that transform quantum states. Unlike classical logic gates, quantum gates are:
- **Reversible**: Every gate has an inverse (U†U = I)
- **Linear**: They preserve the superposition principle
- **Unitary**: U†U = I, preserving the norm of quantum states

## Table of Contents

1. [Single-Qubit Gates](#single-qubit-gates)
   - [Pauli Gates](#pauli-gates)
   - [Hadamard Gate](#hadamard-gate)
   - [Rotation Gates](#rotation-gates)
   - [Phase Gates](#phase-gates)
2. [Two-Qubit Gates](#two-qubit-gates)
3. [Universal Gate Sets](#universal-gate-sets)
4. [PyQPanda3 Implementation](#pyqpanda3-implementation)

---

## Single-Qubit Gates

### Pauli Gates

The Pauli gates form a basis for single-qubit operations and correspond to rotations around the x, y, and z axes of the Bloch sphere.

#### X Gate (Quantum NOT Gate)

**Matrix Form:**
```
X = |0 1| = [[0, 1],
    |1 0|   [1, 0]]
```

**Action on Basis States:**
```
X|0⟩ = |1⟩
X|1⟩ = |0⟩
```

**Bloch Sphere Representation:**
- Rotation by π (180°) around the X-axis
- Maps the north pole to south pole and vice versa

**Properties:**
```
X² = I  (self-inverse)
X† = X  (Hermitian)
det(X) = -1
Tr(X) = 0
```

**Proof of X² = I:**
```
X² = [[0,1],[1,0]] · [[0,1],[1,0]] = [[0·0+1·1, 0·1+1·0], [1·0+0·1, 1·1+0·0]] = [[1,0],[0,1]] = I
```

**General State Transformation:**
```
X(α|0⟩ + β|1⟩) = α|1⟩ + β|0⟩ = β|0⟩ + α|1⟩
```

#### Y Gate

**Matrix Form:**
```
Y = | 0 -i| = [[0, -i],
    | i  0|   [i,  0]]
```

**Action on Basis States:**
```
Y|0⟩ = i|1⟩
Y|1⟩ = -i|0⟩
```

**Bloch Sphere Representation:**
- Rotation by π (180°) around the Y-axis

**Properties:**
```
Y² = I  (self-inverse)
Y† = Y  (Hermitian)
det(Y) = -1
Tr(Y) = 0
```

**Proof of Y² = I:**
```
Y² = [[0,-i],[i,0]] · [[0,-i],[i,0]] = [[0·0+(-i)·i, 0·(-i)+(-i)·0], [i·0+0·i, i·(-i)+0·0]]
    = [[(-i)(i), 0], [0, (i)(-i)]] = [[1, 0], [0, 1]] = I
```
where (-i)(i) = -i² = -(-1) = 1

#### Z Gate (Phase Flip Gate)

**Matrix Form:**
```
Z = |1  0| = [[1,  0],
    |0 -1|   [0, -1]]
```

**Action on Basis States:**
```
Z|0⟩ = |0⟩       (computational basis unchanged)
Z|1⟩ = -|1⟩      (phase flip)
```

**Bloch Sphere Representation:**
- Rotation by π (180°) around the Z-axis
- Adds a phase of π to the |1⟩ component

**Properties:**
```
Z² = I  (self-inverse)
Z† = Z  (Hermitian)
det(Z) = -1
Tr(Z) = 0
```

**General State Transformation:**
```
Z(α|0⟩ + β|1⟩) = α|0⟩ - β|1⟩
```

#### Pauli Gate Relationships

**Anti-commutation:**
```
{X, Y} = XY + YX = 0
{Y, Z} = YZ + ZY = 0
{Z, X} = ZX + XZ = 0
```

**Commutation Relations:**
```
[X, Y] = XY - YX = 2iZ
[Y, Z] = YZ - ZY = 2iX
[Z, X] = ZX - XZ = 2iY
```

**Proof of Anti-commutation (XY + YX = 0):**
```
XY = [[0,1],[1,0]] · [[0,-i],[i,0]] = [[i, 0], [0, -i]]
YX = [[0,-i],[i,0]] · [[0,1],[1,0]] = [[-i, 0], [0, i]]
XY + YX = [[i+(-i), 0], [0, -i+i]] = [[0, 0], [0, 0]] = 0
```

**Therefore, {X, Y} = XY + YX = 0**

---

### Hadamard Gate

The Hadamard gate creates superposition and is fundamental for quantum algorithms.

**Matrix Form:**
```
H = 1/√2 |1  1| = 1/√2 [[1,  1],
          |1 -1|        [1, -1]]
```

**Action on Basis States:**
```
H|0⟩ = (|0⟩ + |1⟩)/√2 = |+⟩
H|1⟩ = (|0⟩ - |1⟩)/√2 = |-⟩
```

These special states are called the **Plus** and **Minus** states.

**Properties:**
```
H² = I  (self-inverse)
H† = H  (Hermitian)
det(H) = -1
H|+⟩ = |0⟩, H|-⟩ = |1⟩
```

**Proof of H² = I:**
```
H² = 1/2 [[1,1],[1,-1]] · [[1,1],[1,-1]]
    = 1/2 [[1·1+1·1, 1·1+1·(-1)], [1·1+(-1)·1, 1·1+(-1)·(-1)]]
    = 1/2 [[2, 0], [0, 2]] = [[1, 0], [0, 1]] = I
```

**Important Relationship with Pauli Gates:**
```
HZH = X
```

**Proof of HZH = X:**
```
HZ = 1/√2 [[1,1],[1,-1]] · [[1,0],[0,-1]] = 1/√2 [[1, -1], [1, 1]]
HZH = 1/2 [[1,-1],[1,1]] · [[1,1],[1,-1]]
    = 1/2 [[1·1+(-1)·1, 1·1+(-1)·(-1)], [1·1+1·1, 1·1+1·(-1)]]
    = 1/2 [[0, 2], [2, 0]] = [[0, 1], [1, 0]] = X
```

**General Superposition Creation:**
```
H(α|0⟩ + β|1⟩) = α(|0⟩+|1⟩)/√2 + β(|0⟩-|1⟩)/√2
                = (α+β)|0⟩/√2 + (α-β)|1⟩/√2
```

**Bloch Sphere Representation:**
- Rotation by π around the axis (X+Z)/√2
- Maps X-axis to Z-axis and vice versa
- Transforms between computational (Z) and Hadamard (X) bases

---

### Rotation Gates

Rotation gates perform continuous rotations on the Bloch sphere. They are parameterized by an angle θ.

**General Form:**
```
R_n(θ) = exp(-iθn·σ/2)
```
where n is the rotation axis and σ = (X, Y, Z) are the Pauli matrices.

#### RX Gate (Rotation around X-axis)

**Matrix Form:**
```
RX(θ) = exp(-iθX/2) = [[cos(θ/2), -i·sin(θ/2)],
                        [-i·sin(θ/2),  cos(θ/2)]]
```

**Derivation using Taylor Series:**
```
exp(-iθX/2) = Σ(-iθX/2)^n/n!
            = I·cos(θ/2) - iX·sin(θ/2)
            = [[cos(θ/2), 0], [0, cos(θ/2)]] - i[[0,1],[1,0]]·sin(θ/2)
            = [[cos(θ/2), -i·sin(θ/2)], [-i·sin(θ/2), cos(θ/2)]]
```

**Special Cases:**
```
RX(π) = [[0, -i], [-i, 0]] = -iX  (equivalent to X up to global phase)
RX(π/2) = 1/√2 [[1, -i], [-i, 1]]
RX(0) = I
```

**Bloch Sphere:**
- Rotates the Bloch vector by angle θ around the X-axis
- Maps |0⟩ → cos(θ/2)|0⟩ - i·sin(θ/2)|1⟩

#### RY Gate (Rotation around Y-axis)

**Matrix Form:**
```
RY(θ) = exp(-iθY/2) = [[cos(θ/2), -sin(θ/2)],
                        [sin(θ/2),  cos(θ/2)]]
```

**Derivation:**
```
exp(-iθY/2) = I·cos(θ/2) - iY·sin(θ/2)
            = [[cos(θ/2), 0], [0, cos(θ/2)]] - i[[0,-i],[i,0]]·sin(θ/2)
            = [[cos(θ/2), -sin(θ/2)], [sin(θ/2), cos(θ/2)]]
```

**Special Cases:**
```
RY(π) = [[0, -1], [1, 0]] = -iY  (equivalent to Y up to global phase -i)
RY(π/2) = 1/√2 [[1, -1], [1, 1]]
RY(0) = I
```

**Important for Variational Circuits:**
RY gates are commonly used in VQE and QAOA because they have real matrix elements, making them suitable for optimization problems with real parameters.

**Action on |0⟩:**
```
RY(θ)|0⟩ = cos(θ/2)|0⟩ + sin(θ/2)|1⟩
```

This is a crucial property for parameterized quantum circuits - applying RY(θ) to |0⟩ creates a state parameterized by θ.

#### RZ Gate (Rotation around Z-axis)

**Matrix Form:**
```
RZ(θ) = exp(-iθZ/2) = [[e^(-iθ/2), 0],
                         [0,  e^(iθ/2)]]
```

**Derivation:**
```
exp(-iθZ/2) = I·cos(θ/2) - iZ·sin(θ/2)
            = [[cos(θ/2), 0], [0, cos(θ/2)]] - i[[1,0],[0,-1]]·sin(θ/2)
            = [[cos(θ/2) - i·sin(θ/2), 0], [0, cos(θ/2) + i·sin(θ/2)]]
            = [[e^(-iθ/2), 0], [0, e^(iθ/2)]]
```

**Special Cases:**
```
RZ(π) = [[e^(-iπ/2), 0], [0, e^(iπ/2)]] = [[-i, 0], [0, i]] = -iZ
RZ(0) = I
```

**Action on General State:**
```
RZ(θ)(α|0⟩ + β|1⟩) = α·e^(-iθ/2)|0⟩ + β·e^(iθ/2)|1⟩
                     = e^(-iθ/2)(α|0⟩ + β·e^(iθ)|1⟩)
```

The global phase e^(-iθ/2) can often be ignored.

#### Rotation Gate Properties

**Commutation:**
```
[RX(θ), RX(φ)] = 0  (same-axis rotations commute)
[RX(θ), RY(φ)] ≠ 0  (different-axis rotations don't commute)
```

**Composition:**
```
RX(θ) · RX(φ) = RX(θ + φ)
RX(θ) · RX(-θ) = I
```

**Euler Angle Decomposition:**
Any single-qubit unitary can be written as:
```
U = RZ(α) · RY(β) · RZ(γ)
```

---

### Phase Gates

Phase gates add relative phases between |0⟩ and |1⟩ states.

#### S Gate (Phase Gate / √Z)

**Matrix Form:**
```
S = [[1, 0],
     [0, i]]
```

**Relationship to RZ:**

The S gate is related to RZ(π/2) by a global phase factor:
```
RZ(π/2) = [[e^(-iπ/4), 0], [0, e^(iπ/4)]]

S = [[1, 0], [0, i]] = e^(iπ/4) · RZ(π/2)
```

The conventional S gate differs from RZ(π/2) by a global phase e^(iπ/4). Since global phases are unobservable, they are physically equivalent.

**Action on Basis States:**
```
S|0⟩ = |0⟩
S|1⟩ = i|1⟩
```

**Properties:**
```
S⁴ = I
S² = Z
S† = S³ = [[1, 0], [0, -i]] = S†
```

**Proof that S² = Z:**
```
S² = [[1,0],[0,i]] · [[1,0],[0,i]] = [[1, 0], [0, i²]] = [[1, 0], [0, -1]] = Z
```

#### S† Gate (S-dagger)

**Matrix Form:**
```
S† = [[1,  0],
      [0, -i]]
```

**Properties:**
```
S† · S = I
S† = S³
```

#### T Gate (π/8 Gate)

**Matrix Form:**
```
T = [[1, 0],
     [0, e^(iπ/4)]]
```

**Relationship to RZ:**
```
T = RZ(π/4) = e^(iπ/8) · [[e^(-iπ/8), 0], [0, e^(iπ/8)]]
```

**Action on Basis States:**
```
T|0⟩ = |0⟩
T|1⟩ = e^(iπ/4)|1⟩
```

**Properties:**
```
T⁸ = I
T⁴ = S
T² = √S
```

#### T† Gate (T-dagger)

**Matrix Form:**
```
T† = [[1,  0],
      [0, e^(-iπ/4)]]
```

**Properties:**
```
T† · T = I
T† = T⁷
```

#### Phase Gate Summary

| Gate | Matrix | Order | Relationship |
|------|--------|-------|--------------|
| S | [[1,0],[0,i]] | 4 | S² = Z |
| S† | [[1,0],[0,-i]] | 4 | S† · S = I |
| T | [[1,0],[0,e^(iπ/4)]] | 8 | T⁴ = S |
| T† | [[1,0],[0,e^(-iπ/4)]] | 8 | T† · T = I |

---

## Two-Qubit Gates

### CNOT Gate (Controlled-NOT / Controlled-X)

The CNOT gate is the most fundamental two-qubit gate and forms the basis of quantum entanglement.

**Matrix Form (4×4):**
```
CNOT = |1 0 0 0|
       |0 1 0 0|
       |0 0 0 1|
       |0 0 1 0|

CNOT = [[1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 0, 1],
        [0, 0, 1, 0]]
```

**Computational Basis Ordering:**
```
|00⟩ → [1, 0, 0, 0]ᵀ
|01⟩ → [0, 1, 0, 0]ᵀ
|10⟩ → [0, 0, 1, 0]ᵀ
|11⟩ → [0, 0, 0, 1]ᵀ
```

**Action on Basis States:**
```
CNOT|00⟩ = |00⟩
CNOT|01⟩ = |01⟩
CNOT|10⟩ = |11⟩
CNOT|11⟩ = |10⟩
```

**Truth Table:**
| Control | Target | Control' | Target' |
|----------|--------|-----------|---------|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 |
| 1 | 0 | 1 | 1 |
| 1 | 1 | 1 | 0 |

**PyQPanda3 Syntax:**
```python
CNOT(control, target)  # control qubit first, target second
```

**Properties:**
```
CNOT² = I  (self-inverse)
CNOT† = CNOT  (Hermitian)
det(CNOT) = -1
```

**Creating Entanglement (Bell State):**
```
(1/√2)(|00⟩ + |11⟩) = CNOT · (H ⊗ I) · |00⟩
```

**Proof:**
```
|00⟩ → H⊗I → (|0⟩+|1⟩)|0⟩/√2 = (|00⟩ + |10⟩)/√2
      → CNOT → (|00⟩ + |11⟩)/√2
```

### CZ Gate (Controlled-Z)

**Matrix Form:**
```
CZ = |1 0 0  0|
     |0 1 0  0|
     |0 0 1  0|
     |0 0 0 -1|

CZ = [[1, 0, 0,  0],
      [0, 1, 0,  0],
      [0, 0, 1,  0],
      [0, 0, 0, -1]]
```

**Action on Basis States:**
```
CZ|00⟩ = |00⟩
CZ|01⟩ = |01⟩
CZ|10⟩ = |10⟩
CZ|11⟩ = -|11⟩
```

**Relationship to CNOT:**
```
CZ = (I ⊗ H) · CNOT · (I ⊗ H)
```

**Proof:**
The Hadamard gate transforms between X and Z bases, so conjugating CNOT with H on the target qubit gives CZ.

**Properties:**
```
CZ² = I
CZ† = CZ  (Hermitian)
CZ is symmetric (commutes with SWAP)
```

### SWAP Gate

**Matrix Form:**
```
SWAP = |1 0 0 0|
       |0 0 1 0|
       |0 1 0 0|
       |0 0 0 1|

SWAP = [[1, 0, 0, 0],
        [0, 0, 1, 0],
        [0, 1, 0, 0],
        [0, 0, 0, 1]]
```

**Action on Basis States:**
```
SWAP|00⟩ = |00⟩
SWAP|01⟩ = |10⟩
SWAP|10⟩ = |01⟩
SWAP|11⟩ = |11⟩
```

**Properties:**
```
SWAP² = I
SWAP† = SWAP  (Hermitian)
SWAP is symmetric
```

**Decomposition into CNOT gates:**
```
SWAP = CNOT(0,1) · CNOT(1,0) · CNOT(0,1)
```

**Proof:**
```
|ab⟩ → CNOT₀,₁ → |a, a⊕b⟩ → CNOT₁,₀ → |a⊕(a⊕b), a⊕b⟩ = |b, a⊕b⟩ → CNOT₀,₁ → |b, a⟩
```

---

## Universal Gate Sets

A set of gates is **universal** if any unitary operation can be approximated arbitrarily well using gates from that set.

### Theorem: Universality

**Any single-qubit unitary plus entanglement is universal.**

Formally: A set of gates containing:
1. All single-qubit unitaries (or a dense subset)
2. At least one entangling two-qubit gate (e.g., CNOT)

is universal for quantum computation.

### Universal Gate Set 1: {H, S, CNOT}

**Proof Sketch:**
1. H and S generate a dense subset of single-qubit unitaries (using Solovay-Kitaev)
2. CNOT provides entanglement
3. Any n-qubit unitary can be decomposed using these gates

**Implementation in PyQPanda3:**
```python
# Create a basic universal circuit
prog << H(0) << S(0) << CNOT(0, 1)
```

### Universal Gate Set 2: {H, T, CNOT}

This is the **Clifford+T** gate set, which is:
- Universal (T provides non-Clifford operations)
- Efficient for fault-tolerant quantum computation

**T Gate's Role:**
The T gate (π/8 gate) provides the non-Clifford operation needed for universality. Clifford gates alone (H, S, CNOT) can be efficiently simulated classically (Gottesman-Knill theorem).

### Universal Gate Set 3: {RX(θ), RY(θ), CNOT}

All rotation gates with continuous parameters are universal because:
1. RX and RY can generate any single-qubit unitary
2. CNOT provides entanglement

**Euler Angle Decomposition:**
Any single-qubit unitary U can be written as:
```
U = RZ(α) · RY(β) · RZ(γ)
```

Or equivalently using RX and RY:
```
U = RX(θ) · RY(φ) · RX(ψ)
```

### Quantum Circuit Decomposition Example

**Arbitrary Two-Qubit Gate:**
Any two-qubit gate U can be decomposed as:
```
U = (A₁ ⊗ A₂) · CNOT · (B₁ ⊗ B₂) · CNOT · (C₁ ⊗ C₂)
```
where A₁, A₂, B₁, B₂, C₁, C₂ are single-qubit unitaries.

**Proof (KAK Decomposition):**
This is a consequence of the Cartan decomposition of SU(4), showing that the non-local part of any two-qubit operation consists of at most 3 CNOT gates.

---

## PyQPanda3 Implementation

### Import Convention

```python
from pyqpanda3.core import *
```

**Important:** Always use `pyqpanda3`, not the legacy `pyqpanda` package.

### Basic Gate Syntax

```python
# Single-qubit gates
prog << X(0)      # Pauli-X on qubit 0
prog << Y(1)      # Pauli-Y on qubit 1
prog << Z(2)      # Pauli-Z on qubit 2
prog << H(0)      # Hadamard on qubit 0

# Rotation gates - QUBIT FIRST, then ANGLE
prog << RX(0, np.pi/4)    # Rotate qubit 0 by π/4 around X
prog << RY(1, np.pi/2)    # Rotate qubit 1 by π/2 around Y
prog << RZ(2, 3*np.pi/4)  # Rotate qubit 2 by 3π/4 around Z

# Phase gates
prog << S(0)       # Phase gate (√Z)
prog << T(1)       # π/8 gate
prog << Sdg(0)     # S-dagger (adjoint)
prog << Tdg(1)     # T-dagger (adjoint)

# Two-qubit gates
prog << CNOT(0, 1)  # CNOT with control=0, target=1
prog << CZ(0, 1)    # Controlled-Z
prog << SWAP(0, 1)  # Swap qubits 0 and 1
```

### Common Circuit Patterns

#### Bell State Creation

```python
from pyqpanda3.core import *
import numpy as np

def create_bell_pair():
    prog = QProg(2)
    circuit = QCircuit()

    # Create superposition on first qubit
    circuit << H(0)
    # Entangle with second qubit
    circuit << CNOT(0, 1)

    prog.append(circuit)
    prog.append(measure([0, 1], [0, 1]))

    machine = CPUQVM()
    machine.run(prog, 1000)
    return machine.result().get_counts()

# Expected: ~50% |00⟩, ~50% |11⟩ (ideally exactly 50/50)
```

#### GHZ State (3-qubit entanglement)

```python
def create_ghz_state():
    prog = QProg(3)
    circuit = QCircuit()

    circuit << H(0)
    circuit << CNOT(0, 1)
    circuit << CNOT(1, 2)

    prog.append(circuit)
    prog.append(measure([0, 1, 2], [0, 1, 2]))

    machine = CPUQVM()
    machine.run(prog, 1000)
    return machine.result().get_counts()

# Expected: ~50% |000⟩, ~50% |111⟩
```

#### Variational Circuit (for VQE/QAOA)

```python
def variational_circuit(params):
    """
    params: list of angles [θ₀, θ₁, θ₂, ...]
    """
    n = len(params)
    prog = QProg(n)
    circuit = QCircuit()

    # Apply parameterized rotations
    for i, theta in enumerate(params):
        circuit << RY(i, theta)

    # Add entanglement
    for i in range(n - 1):
        circuit << CNOT(i, i + 1)

    # Second layer of rotations
    for i, theta in enumerate(params):
        circuit << RZ(i, theta)

    prog.append(circuit)
    return prog

# Usage with different parameters
prog1 = variational_circuit([np.pi/4, np.pi/2, np.pi/3])
prog2 = variational_circuit([0.5, 1.0, 0.7])
```

#### Quantum Fourier Transform (QFT)

```python
def qft_circuit(n_qubits):
    prog = QProg(n_qubits)
    circuit = QCircuit()

    for i in range(n_qubits):
        # Hadamard on qubit i
        circuit << H(i)
        # Controlled rotations
        for j in range(i + 1, n_qubits):
            angle = np.pi / (2 ** (j - i))
            circuit << CRZ(j, i, angle)  # Controlled RZ

    prog.append(circuit)
    return prog
```

### Common Pitfalls

#### 1. Wrong Qubit-Angle Order

```python
# WRONG - PyQPanda3 is NOT like Qiskit
prog << RX(np.pi/2, 0)  # Error in PyQPanda3

# CORRECT - qubit first, angle second
prog << RX(0, np.pi/2)
```

#### 2. Mixing Legacy and Modern Syntax

```python
# WRONG - don't mix
from pyqpanda import H
from pyqpanda3.core import CNOT

# CORRECT - use only pyqpanda3
from pyqpanda3.core import *
```

#### 3. Forgetting Circuit Append

```python
# WRONG - circuit not added to program
prog = QProg(3)
circuit = QCircuit()
circuit << H(0) << CNOT(0, 1)
# Missing: prog.append(circuit)

# CORRECT
prog = QProg(3)
circuit = QCircuit()
circuit << H(0) << CNOT(0, 1)
prog.append(circuit)
```

#### 4. Using Var Class (doesn't exist in PyQPanda3)

```python
# WRONG - Var is legacy
theta = Var('theta')
circuit << RX(0, theta)

# CORRECT - use parameter values
def make_circuit(theta_value):
    prog = QProg(1)
    prog << RX(0, theta_value)
    return prog
```

### Gate Reference Table

| Gate | PyQPanda3 Syntax | Matrix | Qubits |
|------|------------------|--------|--------|
| X | `X(qubit)` | [[0,1],[1,0]] | 1 |
| Y | `Y(qubit)` | [[0,-i],[i,0]] | 1 |
| Z | `Z(qubit)` | [[1,0],[0,-1]] | 1 |
| H | `H(qubit)` | 1/√2[[1,1],[1,-1]] | 1 |
| S | `S(qubit)` | [[1,0],[0,i]] | 1 |
| S† | `Sdg(qubit)` | [[1,0],[0,-i]] | 1 |
| T | `T(qubit)` | [[1,0],[0,e^(iπ/4)]] | 1 |
| T† | `Tdg(qubit)` | [[1,0],[0,e^(-iπ/4)]] | 1 |
| RX | `RX(qubit, angle)` | [[cos(θ/2), -i·sin(θ/2)], ...] | 1 |
| RY | `RY(qubit, angle)` | [[cos(θ/2), -sin(θ/2)], ...] | 1 |
| RZ | `RZ(qubit, angle)` | [[e^(-iθ/2), 0], ...] | 1 |
| CNOT | `CNOT(control, target)` | 4×4 matrix | 2 |
| CZ | `CZ(control, target)` | 4×4 matrix | 2 |
| SWAP | `SWAP(q1, q2)` | 4×4 matrix | 2 |

---

## Summary

### Key Takeaways

1. **Pauli Gates (X, Y, Z)**: Bit/phase flip operations, form a basis for rotations
2. **Hadamard (H)**: Creates superposition, self-inverse
3. **Rotation Gates (RX, RY, RZ)**: Continuous rotations, qubit-first syntax in PyQPanda3
4. **Phase Gates (S, T)**: Discrete phase shifts, S = √Z, T = π/8 gate
5. **CNOT**: Fundamental entangling gate, control-target ordering
6. **Universality**: {H, S, CNOT} or {H, T, CNOT} are universal gate sets
7. **PyQPanda3**: Always use `RX(qubit, angle)` with qubit first

### Common Equations

```
H² = X² = Y² = Z² = I
HZH = X
S² = Z, T⁴ = S
R_n(θ) = exp(-iθn·σ/2)
U(θ, φ, λ) = RZ(φ) · RY(θ) · RZ(λ)
```

---

## Further Reading

- Nielsen & Chuang: "Quantum Computation and Quantum Information", Chapter 4
- PyQPanda3 Documentation: [https://qcloud.originqc.com.cn/document/pyqpanda3-docs/](https://qcloud.originqc.com.cn/document/pyqpanda3-docs/)
- Origin Quantum Cloud: [https://qcloud.originqc.com.cn/](https://qcloud.originqc.com.cn/)
