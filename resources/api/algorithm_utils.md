# Algorithm-Specific Utility Functions

This document describes utility functions for various quantum algorithms in PyQPanda3, including QAOA, Grover, QSVM, QKmeans, QPCA, etc.

---

## QAOA Utility Functions

Utility functions for Quantum Approximate Optimization Algorithm (QAOA).

### iter_num(q_num, sol_num)

Calculate optimal iteration count for QAOA/Grover algorithm.

#### Parameters

- `q_num` (int): Number of qubits
- `sol_num` (int): Number of target states (solutions)

#### Returns

- `optimal_iter` (int): Optimal iteration count

#### Formula

⌊π/4 × √(2^q_num / sol_num)⌋

#### Example

```python
from pyqpanda_alg.QAOA import iter_num

q_num = 3
sol_num = 1
opt_iter = iter_num(q_num, sol_num)
print(f"Optimal iteration count: {opt_iter}")
```

### iter_analysis(q_num, sol_num, iternum=1)

Analyze iteration effect of QAOA/Grover algorithm.

#### Parameters

- `q_num` (int): Number of qubits
- `sol_num` (int): Number of target states (solutions)
- `iternum` (int, default=1): Iteration count to analyze

#### Returns

- `probability` (float): Success probability
- `angle` (float): Rotation angle (radians)

#### Example

```python
from pyqpanda_alg.QAOA import iter_analysis

q_num = 3
sol_num = 1
iternum = 1

prob, angle = iter_analysis(q_num, sol_num, iternum)
print(f"Success probability: {prob:.4f}, Rotation angle: {angle:.4f}")
```

---

## Grover Utility Functions

Utility functions for Grover search algorithm.

### iter_num(q_num, sol_num)

Calculate optimal iteration count for Grover algorithm. (Shares function with QAOA, see above)

### iter_analysis(q_num, sol_num, iternum=1)

Analyze iteration effect of Grover algorithm. (Shares function with QAOA, see above)

### amp_operator(q_input, q_flip, q_zero, in_operator, flip_operator, zero_flip)

Build Grover amplitude amplification operator (Grover diffusion operator).

#### Parameters

- `q_input` (QVec/list[int], optional): Initial circuit target qubits
- `q_flip` (QVec/list[int], optional): Flip circuit target qubits
- `q_zero` (QVec/list[int], optional): Zero reflection target qubits
- `in_operator` (callable, optional): Initial state preparation function
- `flip_operator` (callable, optional): Oracle marking function
- `zero_flip` (callable, optional): Zero reflection function

#### Returns

- `circuit`: Amplitude amplification operator quantum circuit

#### Example

```python
from pyqpanda_alg.Grover import amp_operator

# Build amplitude amplification operator
diffusion_op = amp_operator(
    q_input=[0, 1],
    q_flip=[0, 1],
    q_zero=[0, 1]
)
```

### mark_data_reflection

Build an Oracle that marks target states with phase flip.

#### Parameters

- `qubits` (list[int]): Target qubit list
- `mark_data` (str/list[str]): Target states, e.g., '101' or ['101', '001']

#### Returns

- `QCircuit`: Phase flip operator quantum circuit

#### Example

```python
from pyqpanda_alg.Grover import mark_data_reflection

# Mark single target state
oracle = mark_data_reflection(
    qubits=[0, 1, 2],
    mark_data='101'
)

# Mark multiple target states
oracle = mark_data_reflection(
    qubits=[0, 1, 2],
    mark_data=['101', '001']
)
```

---

## QSVM Utility Functions

Utility functions for Quantum Support Vector Machine (QSVM).

### QuantumKernel_vqnet Quantum Kernel Class

Used to compute quantum kernel matrix compatible with sklearn SVM.

#### Constructor

```python
from pyqpanda_alg.QSVM import QuantumKernel_vqnet

# Create quantum kernel
kernel = QuantumKernel_vqnet(
    batch_size=100,    # Batch size
    n_qbits=None       # Number of qubits (automatically inferred)
)
```

#### Parameters

- `batch_size` (int, default=100): Batch size for kernel computation
- `n_qbits` (int, default=None): Number of qubits (automatically inferred from data)

#### evaluate(x_vec, y_vec=None)

Compute quantum kernel matrix.

##### Parameters

- `x_vec` (np.ndarray): Training/test features
- `y_vec` (np.ndarray, optional): Training/test labels

##### Returns

- `kernel` (np.ndarray): Quantum kernel matrix

##### Example

```python
import numpy as np
from pyqpanda_alg.QSVM import QuantumKernel_vqnet

# Prepare data
X_train = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y_train = np.array([0, 0, 1, 1])

# Create quantum kernel
kernel = QuantumKernel_vqnet(batch_size=100)

# Compute kernel matrix
K = kernel.evaluate(X_train, X_train)
print(f"Kernel matrix:\n{K}")
```

---

## QKmeans Utility Functions

Utility functions for Quantum K-means clustering algorithm.

### QuantumKmeans Quantum K-means Clustering Algorithm

#### Constructor

```python
from pyqpanda_alg.QKmeans import QuantumKmeans

# Create quantum K-means
kmeans = QuantumKmeans(
    k=2,              # Number of clusters
    tol=0.01          # Convergence tolerance
)
```

#### Parameters

- `k` (int, default=2): Number of clusters
- `tol` (float, default=0.01): Convergence tolerance

#### fit(data)

Execute quantum K-means clustering.

##### Parameters

- `data` (np.ndarray): Input data matrix

##### Returns

- `centers_new` (np.ndarray): K cluster centers
- `clusters` (np.ndarray): Cluster labels

##### Example

```python
import numpy as np
from pyqpanda_alg.QKmeans import QuantumKmeans

# Prepare data
data = np.random.rand(100, 2)

# Create and execute quantum K-means
kmeans = QuantumKmeans(k=3)
centers, labels = kmeans.fit(data)

print(f"Cluster centers:\n{centers}")
print(f"Cluster labels: {labels}")
```

---

## QPCA Utility Functions

Utility functions for Quantum Principal Component Analysis (QPCA).

### qpca(sample_A, k)

Quantum Principal Component Analysis function.

#### Parameters

- `sample_A` (np.ndarray): Input data matrix
  - Must be 2D (n×n) or 4D (n×n×n×n)
- `k` (int): Target dimension
  - For 2D input: k=1 or k=2
  - For 4D input: usually k=2

#### Input Requirements

- **2D input**: n×n square matrix
- **4D input**: n×n×n×n tensor

#### Quantum Resource Requirements

- **2D input**: 5 qubits
- **4D input**: 8 qubits

#### Example

```python
import numpy as np
from pyqpanda_alg.QPCA import qpca

# Prepare data (2D)
data_2d = np.random.rand(4, 4)

# Execute QPCA (k=1)
result = qpca(data_2d, k=1)
```

---

## QmRMR Utility Functions

Utility functions for Quantum minimum Redundancy Maximum Relevance feature selection.

### QmRMR Quantum Minimum Redundancy Maximum Relevance Feature Selection

#### Constructor

```python
from pyqpanda_alg.QmRMR import QmRMR

# Create QmRMR
qmrmr = QmRMR(
    quadratic=np.array([[1.0, 0.5], [0.5, 1.0]]),  # Quadratic term coefficient matrix
    linear=[0.1, 0.2],                            # Linear term coefficients
    select_num=2                                   # Number of features to select
)
```

#### Parameters

- `quadratic` (np.ndarray): Quadratic term coefficient matrix
- `linear` (list[float]): Linear term coefficients
- `select_num` (int): Number of features to select

#### Circuit(qbs, para)

Build parameterized quantum circuit.

##### Parameters

- `qbs` (list[int]): Qubit list
- `para` (np.ndarray): Circuit parameters

##### Returns

- `QCircuit`: Parameterized quantum circuit

##### Example

```python
import numpy as np
from pyqpanda_alg.QmRMR import QmRMR

# Create QmRMR
qmrmr = QmRMR(
    quadratic=np.eye(3),
    linear=[0.1, 0.2, 0.3],
    select_num=2
)

# Build circuit
params = np.array([0.1, 0.2, 0.3])
circuit = qmrmr.Circuit(qbs=[0, 1, 2], para=params)
```

---

## QARM Utility Functions

Utility functions for Quantum Association Rule Mining.

### QuantumAssociationRulesMining Quantum Association Rule Mining

#### Constructor

```python
from pyqpanda_alg.QARM import QuantumAssociationRulesMining

# Create quantum association rule mining
qarm = QuantumAssociationRulesMining(
    transaction_data=[['a', 'b'], ['b', 'c'], ['a', 'c']],  # Transaction database
    min_support=0.2,                                         # Minimum support
    min_conf=0.3                                             # Minimum confidence
)
```

#### Parameters

- `transaction_data` (list[list[str/int]]): Transaction database
- `min_support` (float, default=0.2): Minimum support threshold
- `min_conf` (float, default=0.3): Minimum confidence threshold

#### run(show, file_name, machine_type="CPU", **kwargs)

Execute quantum association rule mining.

##### Parameters

- `show` (str, optional): Circuit display
- `file_name` (str, optional): Output file path
- `machine_type` (str, optional): Backend type
- `**kwargs` (dict, optional): Additional QCloud parameters

##### Returns

- Mining results (association rules)

##### Example

```python
from pyqpanda_alg.QARM import QuantumAssociationRulesMining

# Prepare transaction data
transactions = [
    ['milk', 'bread', 'butter'],
    ['beer', 'bread'],
    ['milk', 'beer'],
    ['bread', 'butter'],
    ['milk', 'bread', 'beer', 'butter']
]

# Create and execute mining
qarm = QuantumAssociationRulesMining(
    transaction_data=transactions,
    min_support=0.4,
    min_conf=0.7
)

rules = qarm.run()
print(f"Discovered association rules: {rules}")
```

---

## QSVD Utility Functions

Utility functions for Quantum Variational Singular Value Decomposition.

### SVD(matrix_in, depth=10)

Quantum variational singular value decomposition implementation.

#### Parameters

- `matrix_in` (np.ndarray): Input matrix for SVD
- `depth` (int, default=10): Circuit depth for variational optimization

#### Returns

- Singular value decomposition results (U, S, V)

#### Example

```python
import numpy as np
from pyqpanda_alg.QSVD import SVD

# Prepare matrix
matrix = np.random.rand(4, 4)

# Execute QSVD
U, S, V = SVD(matrix, depth=10)

print(f"Singular values: {S}")
```

---

## Complete Example

```python
# QAOA example
from pyqpanda_alg.QAOA import iter_num, iter_analysis

q_num = 3
sol_num = 1

# Calculate optimal iteration count
opt_iter = iter_num(q_num, sol_num)
print(f"Optimal iteration count: {opt_iter}")

# Analyze iteration effect
prob, angle = iter_analysis(q_num, sol_num, opt_iter)
print(f"Success probability: {prob:.4f}")
```

---

## See Also

- [Variational Quantum Circuits](vqcircuit/vqcircuit.md) - Variational quantum circuits
- [Hamiltonians](hamiltonian/hamiltonian.md) - Hamiltonian and Pauli operators
- [API Reference Index](index.md) - Complete API documentation index