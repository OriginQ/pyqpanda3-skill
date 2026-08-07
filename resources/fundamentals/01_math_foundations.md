# Mathematical Foundations of Quantum Computing

This document provides the essential mathematical background needed to understand quantum computing concepts. All notation and definitions are aligned with the PyQPanda3 framework.

---

## 1. Linear Algebra

### 1.1 Vectors and Vector Spaces

A **vector space** V over a field F (typically ℂ for quantum mechanics) is a set equipped with two operations:

- **Vector addition**: v + w ∈ V for all v, w ∈ V
- **Scalar multiplication**: α·v ∈ V for all α ∈ F, v ∈ V

**Standard basis vectors** in ℂⁿ:
```
|0⟩ = [1, 0, 0, ..., 0]ᵀ
|1⟩ = [0, 1, 0, ..., 0]ᵀ
...
|n-1⟩ = [0, 0, 0, ..., 1]ᵀ
```

A quantum state |ψ⟩ is a vector in a complex vector space (Hilbert space):
```
|ψ⟩ = α₀|0⟩ + α₁|1⟩ + ... + αₙ₋₁|n-1⟩
```
where αᵢ ∈ ℂ are complex amplitudes.

### 1.2 Matrices and Matrix Operations

A matrix A ∈ ℂᵐˣⁿ is a rectangular array of complex numbers:

```
A = [a₁₁  a₁₂  ...  a₁ₙ]
    [a₂₁  a₂₂  ...  a₂ₙ]
    [⋮    ⋮    ⋱   ⋮  ]
    [aₘ₁  aₘ₂  ...  aₘₙ]
```

**Key operations:**

- **Matrix addition**: (A + B)ᵢⱼ = Aᵢⱼ + Bᵢⱼ
- **Matrix multiplication**: (AB)ᵢⱼ = Σₖ Aᵢₖ Bₖⱼ
- **Scalar multiplication**: (αA)ᵢⱼ = α·Aᵢⱼ
- **Matrix transpose**: (Aᵀ)ᵢⱼ = Aⱼᵢ
- **Conjugate transpose (Hermitian adjoint)**: (A†)ᵢⱼ = (Aⱼᵢ)*

### 1.3 Inner Products and Norms

The **inner product** (Dirac notation) of two vectors |ψ⟩ and |φ⟩ is:

```
⟨ψ|φ⟩ = Σᵢ ψᵢ* · φᵢ
```

where ψᵢ* denotes the complex conjugate of ψᵢ.

**Properties of inner products:**
- Conjugate symmetry: ⟨ψ|φ⟩ = ⟨φ|ψ⟩*
- Linearity in second argument: ⟨ψ|αφ + βχ⟩ = α⟨ψ|φ⟩ + β⟨ψ|χ⟩
- Positive definiteness: ⟨ψ|ψ⟩ ≥ 0, with equality iff |ψ⟩ = 0

The **norm** of a vector is:
```
||ψ|| = √⟨ψ|ψ⟩ = √(Σᵢ |ψᵢ|²)
```

For quantum states, we require **normalization**: ||ψ|| = 1

### 1.4 Tensor Products (Kronecker Product)

The **tensor product** combines two vector spaces:

For vectors |a⟩ ∈ ℂᵐ and |b⟩ ∈ ℂⁿ:
```
|a⟩ ⊗ |b⟩ = [a₀·|b⟩, a₁·|b⟩, ..., aₘ₋₁·|b⟩]ᵀ ∈ ℂᵐ·ⁿ
```

**Example**: |+⟩ ⊗ |1⟩ = (1/√2)(|0⟩ + |1⟩) ⊗ |1⟩ = (1/√2)(|01⟩ + |11⟩)

For matrices A ∈ ℂᵐˣⁿ and B ∈ ℂᵖˣᵠ:
```
A ⊗ B = [a₁₁·B  a₁₂·B  ...  a₁ₙ·B]
        [a₂₁·B  a₂₂·B  ...  a₂ₙ·B]
        [⋮       ⋮       ⋱   ⋮   ]
        [aₘ₁·B  aₘ₂·B  ...  aₘₙ·B]  ∈ ℂᵐᵖˣⁿᵠ
```

**Key properties:**
- **Dimension**: dim(A ⊗ B) = dim(A) × dim(B)
- **Associativity**: (A ⊗ B) ⊗ C = A ⊗ (B ⊗ C)
- **Distributivity**: A ⊗ (B + C) = A ⊗ B + A ⊗ C
- **Mixed product**: (A ⊗ B)(C ⊗ D) = AC ⊗ BD (when dimensions match)

### 1.5 Eigenvalues and Eigenvectors

For a square matrix A, a nonzero vector |v⟩ is an **eigenvector** with **eigenvalue** λ if:

```
A|v⟩ = λ|v⟩
```

The eigenvalues are found by solving the **characteristic equation**:
```
det(A - λI) = 0
```

**Spectral Theorem**: Any Hermitian matrix (A† = A) has:
- Real eigenvalues
- Orthogonal eigenvectors forming a complete basis

This is crucial for quantum measurement, where observables are Hermitian operators.

---

## 2. Complex Numbers

### 2.1 Basic Definitions

A complex number z ∈ ℂ is written as:
```
z = a + ib
```
where a, b ∈ ℝ and i² = -1.

- **Real part**: Re(z) = a
- **Imaginary part**: Im(z) = b
- **Complex conjugate**: z* = a - ib

### 2.2 Euler's Formula

The most important formula in quantum mechanics:

```
e^(iθ) = cos(θ) + i·sin(θ)
```

**Corollaries**:
```
cos(θ) = (e^(iθ) + e^(-iθ))/2
sin(θ) = (e^(iθ) - e^(-iθ))/(2i)
```

### 2.3 Polar Representation

Any complex number can be written in polar form:
```
z = r·e^(iθ) = r·(cos(θ) + i·sin(θ))
```

where:
- **Modulus**: r = |z| = √(a² + b²)
- **Argument**: θ = arg(z) = arctan(b/a)

**Modulus properties**:
- |z₁·z₂| = |z₁|·|z₂|
- |z|² = z·z*
- |e^(iθ)| = 1 for any real θ (phasors have unit magnitude)

### 2.4 Quantum Phase

In quantum mechanics, the **relative phase** between amplitudes is physically meaningful:

```
|ψ⟩ = α|0⟩ + β|1⟩  and  |ψ'⟩ = e^(iθ)·|ψ⟩
```
represent the same physical state (global phase is unobservable), but:

```
|ψ⟩ = (1/√2)(|0⟩ + |1⟩)  and  |ψ'⟩ = (1/√2)(|0⟩ - |1⟩)
```
are distinct states (relative phase of π matters).

---

## 3. Hilbert Spaces

### 3.1 Definition

A **Hilbert space** ℋ is a complete inner product space. It combines:

1. **Vector space structure**: Addition and scalar multiplication
2. **Inner product**: ⟨ψ|φ⟩ ∈ ℂ with the properties in Section 1.3
3. **Completeness**: Every Cauchy sequence converges to an element in ℋ

### 3.2 Completeness Property

A sequence {|ψₙ⟩} is **Cauchy** if:
```
∀ε > 0, ∃N such that ∀m,n > N: ||ψₘ - ψₙ|| < ε
```

Completeness means every Cauchy sequence has a limit |ψ⟩ ∈ ℋ:
```
lim(n→∞) ||ψₙ - ψ|| = 0
```

This ensures we can take limits without leaving the space.

### 3.3 Orthonormal Bases

A set {|eᵢ⟩} is an **orthonormal basis** for ℋ if:
1. **Normalization**: ⟨eᵢ|eᵢ⟩ = 1 for all i
2. **Orthogonality**: ⟨eᵢ|eⱼ⟩ = 0 for i ≠ j
3. **Completeness**: Any |ψ⟩ ∈ ℋ can be written as:
   ```
   |ψ⟩ = Σᵢ ψᵢ|eᵢ⟩  where  ψᵢ = ⟨eᵢ|ψ⟩
   ```

The computational basis {|0⟩, |1⟩} is an orthonormal basis for a single qubit.

### 3.4 Dimension of Quantum State Space

For n qubits, the Hilbert space dimension is:
```
dim(ℋₙ) = 2ⁿ
```

This exponential growth is the source of quantum computational power.

| Qubits | Dimension | Basis States |
|--------|-----------|--------------|
| 1 | 2 | |0⟩, |1⟩ |
| 2 | 4 | |00⟩, |01⟩, |10⟩, |11⟩ |
| 3 | 8 | |000⟩, ..., |111⟩ |
| n | 2ⁿ | All binary strings of length n |

---

## 4. Unitary Matrices

### 4.1 Definition

A matrix U ∈ ℂⁿˣⁿ is **unitary** if:
```
U†U = UU† = I
```
where U† is the conjugate transpose and I is the identity matrix.

Equivalently, U⁻¹ = U†.

### 4.2 Properties

1. **Preserves inner products**:
   ```
   ⟨Uψ|Uφ⟩ = ⟨ψ|U†U|φ⟩ = ⟨ψ|φ⟩
   ```

2. **Preserves norms** (isometry):
   ```
   ||U|ψ⟩||² = ⟨ψ|U†U|ψ⟩ = ⟨ψ|ψ⟩ = ||ψ||²
   ```

3. **Determinant**: |det(U)| = 1, so det(U) = e^(iθ) for some θ ∈ ℝ

4. **Eigenvalues**: All eigenvalues λᵢ satisfy |λᵢ| = 1 (lie on the unit circle)

5. **Columns form orthonormal basis**: The columns of U are orthonormal vectors

### 4.3 Relation to Quantum Gates

Every quantum gate is a unitary matrix. Common gates:

**Pauli-X (NOT)**:
```
X = [0 1]    X† = X
    [1 0]
```

**Hadamard**:
```
H = (1/√2)[1  1]      H† = H
          [1 -1]
```

**Phase (S)**:
```
S = [1  0]     S† = [1  0]
    [0  i]           [0 -i]
```

**π/8 gate (T)**:
```
T = [1     0]    T† = [1     0]
    [0  e^(iπ/4)]        [0  e^(-iπ/4)]
```

### 4.4 Proof: Unitary Matrices Preserve Inner Products

**Theorem**: For any unitary U and vectors |ψ⟩, |φ⟩:
```
⟨Uψ|Uφ⟩ = ⟨ψ|φ⟩
```

**Proof**:
```
⟨Uψ|Uφ⟩ = (U|ψ⟩)†(U|φ⟩)      [Definition of inner product]
       = ⟨ψ|U†U|φ⟩           [(U|ψ⟩)† = ⟨ψ|U†]
       = ⟨ψ|I|φ⟩             [U†U = I by unitarity]
       = ⟨ψ|φ⟩               [I is identity operator]
```

∎

---

## 5. Proofs and Derivations

### 5.1 Cauchy-Schwarz Inequality

**Theorem**: For any vectors |ψ⟩, |φ⟩ in an inner product space:
```
|⟨ψ|φ⟩|² ≤ ⟨ψ|ψ⟩ · ⟨φ|φ⟩
```

**Proof**: Consider the squared norm of |ψ⟩ - λ|φ⟩ for λ ∈ ℂ:
```
0 ≤ ||ψ - λφ||² = ⟨ψ - λφ|ψ - λφ⟩
                = ⟨ψ|ψ⟩ - λ⟨ψ|φ⟩ - λ*⟨φ|ψ⟩ + |λ|²⟨φ|φ⟩
```

Choose λ = ⟨φ|ψ⟩ / ⟨φ|φ⟩ (assuming |φ⟩ ≠ 0):
```
0 ≤ ⟨ψ|ψ⟩ - (⟨φ|ψ⟩⟨ψ|φ⟩)/⟨φ|φ⟩ - (⟨ψ|φ⟩⟨φ|ψ⟩)/⟨φ|φ⟩ + (⟨φ|ψ⟩⟨ψ|φ⟩)/(⟨φ|φ⟩)² · ⟨φ|φ⟩
  = ⟨ψ|ψ⟩ - |⟨ψ|φ⟩|²/⟨φ|φ⟩
```

Rearranging:
```
|⟨ψ|φ⟩|² ≤ ⟨ψ|ψ⟩ · ⟨φ|φ⟩
```

∎

**Equality holds** iff |ψ⟩ and |φ⟩ are linearly dependent (parallel).

### 5.2 Tensor Product Dimension

**Theorem**: If dim(V) = m and dim(W) = n, then dim(V ⊗ W) = m·n.

**Proof**: Let {|vᵢ⟩}ᵢ₌₁ᵐ be a basis for V and {|wⱼ⟩}ⱼ₌₁ⁿ be a basis for W.

The set {|vᵢ⟩ ⊗ |wⱼ⟩ | i = 1...m, j = 1...n} spans V ⊗ W by construction.

To show linear independence, assume:
```
Σᵢⱼ cᵢⱼ (|vᵢ⟩ ⊗ |wⱼ⟩) = 0
```

Fix any k ∈ {1, ..., m} and consider the inner product with ⟨vₖ| ⊗ ⟨wₗ⟩:
```
⟨vₖ| ⊗ ⟨wₗ| (Σᵢⱼ cᵢⱼ |vᵢ⟩ ⊗ |wⱼ⟩) = Σᵢⱼ cᵢⱼ ⟨vₖ|vᵢ⟩ · ⟨wₗ|wⱼ⟩ = cₖₗ = 0
```

Since this holds for all k, l, all coefficients are zero, proving independence.

The set has m·n elements, so dim(V ⊗ W) = m·n.

∎

### 5.3 Spectral Decomposition Theorem

**Theorem**: Any Hermitian operator H (H† = H) can be diagonalized as:
```
H = Σᵢ λᵢ |i⟩⟨i|
```
where {λᵢ} are the eigenvalues and {|i⟩} the orthonormal eigenvectors.

**Proof Sketch**:
1. Eigenvalues of H are real (from H† = H)
2. Eigenvectors with distinct eigenvalues are orthogonal
3. The eigenvectors form a complete basis (spectral theorem)
4. Expressing H in its eigenbasis gives the diagonal form

∎

This theorem underlies quantum measurement: measurement outcomes are eigenvalues, and the state collapses to an eigenstate.

---

## 6. Key Quantum Mechanics Postulates

### 6.1 State Space Postulate
The state of a quantum system is described by a unit vector in a Hilbert space ℋ.

### 6.2 Evolution Postulate
Time evolution is unitary: |ψ(t)⟩ = U(t)|ψ(0)⟩ where U†U = I.

### 6.3 Measurement Postulate
Measurement of observable A (Hermitian) yields eigenvalue λᵢ with probability:
```
P(λᵢ) = |⟨i|ψ⟩|²
```
and the state collapses to |i⟩.

### 6.4 Composite Systems Postulate
The state space of a composite system is the tensor product of component spaces:
```
ℋ_AB = ℋ_A ⊗ ℋ_B
```

---

## 7. Common Quantum Computing Notations

| Symbol | Meaning |
|--------|---------|
| |ψ⟩ | Ket (column vector) |
| ⟨ψ| | Bra (row vector, conjugate transpose) |
| ⟨φ|ψ⟩ | Inner product |
| |φ⟩⟨ψ| | Outer product (matrix) |
| A ⊗ B | Tensor/Kronecker product |
| A† | Hermitian adjoint (conjugate transpose) |
| [A, B] | Commutator: AB - BA |
| {A, B} | Anti-commutator: AB + BA |
| Tr(A) | Trace of matrix A |
| det(A) | Determinant of matrix A |

---

## References

1. Nielsen, M. A., & Chuang, I. L. (2010). *Quantum Computation and Quantum Information* (10th Anniversary Edition). Cambridge University Press.
2. Strang, G. (2016). *Introduction to Linear Algebra* (5th Edition). Wellesley-Cambridge Press.
3. Axler, S. (2015). *Linear Algebra Done Right* (3rd Edition). Springer.
4. Shankar, R. (2012). *Principles of Quantum Mechanics* (2nd Edition). Springer.
