# Migration Guide

## When to Use This Guide

Use this guide when migrating from legacy PyQPanda to modern PyQPanda3 framework, highlighting key differences, edge cases and best practices.

## Core Architecture Differences

### API Design Philosophy

| Aspect | PyQPanda (Legacy) | PyQPanda3 (Modern) |
|---------|-------------------|----------------------|
| **Paradigm** | Procedural/Global state | Object-oriented/Encapsulated |
| **Resource Management** | Manual allocation/deallocation | Automatic lifecycle management |
| **Program Structure** | Global QProg objects | Independent QProg instances |
| **Type Safety** | Limited type hints | Full Python type hints |
| **Error Handling** | Custom exception classes | Standard Python exceptions |
| **Documentation** | Separate documentation | Integrated docstrings |

#### Key Conceptual Changes

1. **Qubit Management**: From manual allocation to automatic creation
2. **Circuit Construction**: From global operations to modular QCircuit objects
3. **Program Execution**: From direct execution to explicit machine initialization
4. **Result Handling**: From direct returns to Result object methods

## Comprehensive API Comparison

### Import Statements

**PyQPanda (Legacy)**
```python
from pyqpanda import *
from pyqpanda.pyqpanda import init_quantum_machine, finalize_quantum_machine
```

**PyQPanda3 (Modern)**
```python
from pyqpanda3.core import CPUQVM, QProg, QCircuit
from pyqpanda3.core import H, X, Y, Z, CNOT, measure
```

### Quantum Machine Initialization

**PyQPanda (Legacy)**
```python
# Initialize global quantum machine
machine = init_quantum_machine(QMachineType.CPU)
# ... use machine
# Finalize to release resources
finalize_quantum_machine(machine)
```

**PyQPanda3 (Modern)**
```python
# Create quantum machine (no initialization needed)
machine = CPUQVM()
# ... use machine directly
# Automatic cleanup, no finalize needed
```

### Qubit Allocation and Management

**PyQPanda (Legacy)**
```python
# Manual allocation
q1 = qAlloc()
q2 = qAlloc()
qvec = qAlloc_many(5)

# Use qubits
prog << H(q1) << CNOT(q1, q2)

# Manual deallocation (important!)
qFree(q1)
qFree(q2)
qFree_all(qvec)
```

**PyQPanda3 (Modern)**
```python
# Automatic allocation through QProg
prog = QProg(3)
qubits = prog.qubits()

# Use qubits (integer indices)
prog << H(0) << CNOT(0, 1)

# No manual deallocation needed
```

### Circuit Construction

**PyQPanda (Legacy)**
```python
# Global QProg
prog = QProg()

# Direct gate application
prog << H(q[0]) << CNOT(q[0], q[1])

# Circuit combination
prog2 = QProg()
prog2 << X(q[0])

# Combine programs
combined_prog = prog + prog2
```

**PyQPanda3 (Modern)**
```python
# Independent QCircuit objects
circuit1 = QCircuit()
circuit1 << H(0) << CNOT(0, 1)

circuit2 = QCircuit()
circuit2 << X(0)

# Create program and append circuits
prog = QProg()
prog.append(circuit1)
prog.append(circuit2)
```

### Measurement Operations

**PyQPanda (Legacy)**
```python
# Probabilistic measurement
prob_result = prob_run(prog, qubits)

# Sampling measurement
measure_result = run(prog, shots=1000)

# Partial measurement
partial_result = prob_run_tuple_list(prog, qubits, shots)
```

**PyQPanda3 (Modern)**
```python
# Create machine and run (no initialization needed)
machine = CPUQVM()
machine.run(prog, 1000)

# Get probability distribution
prob_result = machine.result().get_prob_dict()

# Get measurement counts
measure_result = machine.result().get_counts()

# Probability for specific qubits
partial_prob = machine.result().get_prob_dict([0, 1])
```

## Edge Case Migration Scenarios

### Edge Case 1: Qubit Index Mapping

**Challenge**: PyQPanda uses QuantumBit objects, PyQPanda3 uses integer indices

**PyQPanda (Legacy)**
```python
q = qAlloc()
prog << H(q)  # Pass QuantumBit object

# Access physical qubit
phys_qubit = q.get_phy_addr()
```

**PyQPanda3 (Modern)**
```python
prog = QProg(1)
prog << H(0)  # Direct integer index

# Physical mapping handled automatically by compiler
```

**Migration Note**: Cannot mix QuantumBit objects with integer indices

### Edge Case 2: Circuit Combination Patterns

**PyQPanda (Legacy)**
```python
prog1 = QProg()
prog1 << H(q[0])

prog2 = QProg()
prog2 << CNOT(q[0], q[1])

# Operator overloading for combination
combined = prog1 + prog2
machine.run(combined)
```

**PyQPanda3 (Modern)**
```python
# Create sub-circuits
circuit1 = QCircuit()
circuit1 << H(0)

circuit2 = QCircuit()
circuit2 << CNOT(0, 1)

# Append to program (modular approach)
prog = QProg()
prog.append(circuit1)
prog.append(circuit2)

# Or combine circuits first
combined_circuit = circuit1 + circuit2
prog.append(combined_circuit)
```

### Edge Case 3: Conditional Quantum Operations

**PyQPanda (Legacy)**
```python
from pyqpanda.pyqpanda import ClassicalCondition

c = cAlloc()
prog << H(q[0]) << Measure(q[0], c[0])

# Conditional operation
cond = ClassicalCondition(c[0], 1)
prog << RX(q[1], angle).set_cond(cond)
```

**PyQPanda3 (Modern)**
```python
prog = QProg(2)
prog << H(0)
prog.append(measure(0, 0))

# Conditional program
cond_prog = QProg()
cond_prog << RX(1, angle)

# Conditional execution
prog.append(if_measure([0], [1], cond_prog))
```

**Note**: Conditional syntax has changed significantly - check latest API documentation

### Edge Case 4: Quantum Register Operations

**PyQPanda (Legacy)**
```python
# Allocate multiple qubits
qvec = qAlloc_many(5)

# Batch operations
prog << H(qvec[0]) << H(qvec[1])

# Loop over register
for q in qvec:
    prog << RY(q, angle)
```

**PyQPanda3 (Modern)**
```python
# Create program with multiple qubits
prog = QProg(5)

# Batch operations (need explicit loop)
for i in range(5):
    prog << H(i)

# Loop operations
for i in range(5):
    prog << RY(i, angle)
```

### Edge Case 5: Custom Quantum Gates

**PyQPanda (Legacy)**
```python
import numpy as np

# Define custom unitary matrix
matrix = np.array([[1, 0], [0, 1j]], dtype=complex)
gate = SingleGate(matrix)

# Apply custom gate
prog << gate(q[0])
```

**PyQPanda3 (Modern)**
```python
# Use built-in gate combinations
circuit << RZ(0, np.pi/2) << RX(0, np.pi/2)

# Or decompose into standard gates
def custom_gate_decomposition(qubit, angle):
    circuit = QCircuit()
    circuit << RZ(qubit, angle/2)
    circuit << RX(qubit, angle)
    circuit << RZ(qubit, -angle/2)
    return circuit

prog.append(custom_gate_decomposition(0, np.pi/4))
```

### Edge Case 6: Noise Model Configuration

**PyQPanda (Legacy)**
```python
from pyqpanda.pyqpanda import NoiseModel, NOISE_GATING_GATE

noise_model = NoiseModel()
noise_model.set_noise_model(NOISE_GATING_GATE, gate_type, error_rate)
machine.set_noise_model(noise_model)
```

**PyQPanda3 (Modern)**
```python
# Use noise-specific simulator
from pyqpanda3.core import DensityMatrixSimulator

# Create noise simulator
qvm = DensityMatrixSimulator()
# Noise configuration through specific API
# (Check latest documentation for exact noise parameters)
```

### Edge Case 7: Asynchronous Execution

**PyQPanda (Legacy)**
```python
machine = init_quantum_machine()

# Submit asynchronous tasks
future1 = machine.run_async(prog1)
future2 = machine.run_async(prog2)

# Wait for results
result1 = future1.get()
result2 = future2.get()
```

**PyQPanda3 (Modern)**
```python
machine = CPUQVM()
# Ready to use directly

# Check latest async API (may differ)
# PyQPanda3 may have different async interface
# Consult official documentation for current async methods
```

### Edge Case 8: Circuit Optimization Levels

**PyQPanda (Legacy)**
```python
# Set optimization level
machine.setConfigure({OPTIMIZATION_LEVEL: 2})
```

**PyQPanda3 (Modern)**
```python
# Use cloud options or compiler settings
from pyqpanda3.qcloud import QCloudOptions

options = QCloudOptions()
options.set_optimization(True)

# Or configure through machine parameters
machine.run(prog, 1000, optimize=True)
```

### Edge Case 9: Direct State Initialization

**PyQPanda (Legacy)**
```python
from pyqpanda.pyqpanda import QStat

# Create quantum state
state = QStat(4)  # 2 qubits
state.set_value(0, 0.5)
state.set_value(1, 0.5)

# Initialize program with state
prog << initial_state(state)
```

**PyQPanda3 (Modern)**
```python
# State initialization through circuit
# Create state preparation circuit
circuit = QCircuit()
circuit << RY(0, np.arccos(0.7071))  # Initialize to specific state

prog = QProg()
prog.append(circuit)
```

### Edge Case 10: Error Handling

**PyQPanda (Legacy)**
```python
from pyqpanda import QCircuitError, RuntimeError

try:
    machine.run(prog)
except QCircuitError as e:
    print(f"Circuit error: {e}")
except RuntimeError as e:
    print(f"Runtime error: {e}")
```

**PyQPanda3 (Modern)**
```python
try:
    machine = CPUQVM()
    # Ready to use directly, no initialization needed
    machine.run(prog, 1000)
except RuntimeError as e:
    print(f"Runtime error: {e}")
except ValueError as e:
    print(f"Value error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

### Edge Case 11: 可变参数门

**Challenge**: PyQPanda3 中不存在 `Var` 类用于创建可变参数门。这是从其他量子框架迁移时的常见问题。

**常见错误：**
```python
# ❌ 错误：尝试导入不存在的 Var 类
from pyqpanda3.core import Var, ParameterOptimizer
# ImportError: cannot import name 'Var' from 'pyqpanda3.core'

# ❌ 错误：试图使用 Var 创建参数
theta = Var('theta')
circuit << RX(0, theta)
# NameError: name 'Var' is not defined
```

**PyQPanda3 (Modern - 解决方案)**

PyQPanda3 使用**参数值列表**来实现参数化电路：

```python
import numpy as np
from pyqpanda3.core import CPUQVM, QProg, QCircuit
from pyqpanda3.core import RX, RY, CNOT, measure

def create_variational_circuit(num_qubits, params):
    """
    创建参数化的变分电路
    
    Args:
        num_qubits: 量子比特数
        params: 参数值列表（每个参数是数值）
    
    Returns:
        QProg: 完整的量子程序
    """
    num_layers = len(params) // (2 * num_qubits)
    prog = QProg(num_qubits)
    circuit = QCircuit()
    
    # 每层包含旋转门和纠缠门
    for layer in range(num_layers):
        # 对每个量子比特应用参数化旋转门
        for i in range(num_qubits):
            # 从参数列表中获取参数值
            param_idx = layer * 2 * num_qubits + 2 * i
            theta_rx = params[param_idx]
            theta_ry = params[param_idx + 1]
            
            # 应用旋转门
            circuit << RX(i, theta_rx) << RY(i, theta_ry)
        
        # 应用纠缠门（线性拓扑）
        for i in range(num_qubits - 1):
            circuit << CNOT(i, i + 1)
    
    prog.append(circuit)
    prog.append(measure(list(range(num_qubits)), list(range(num_qubits))))
    
    return prog

# 使用示例
machine = CPUQVM()
num_qubits = 2

# 创建不同的参数组合
params1 = [0.5, np.pi/4, 1.0, 0.7]  # 第一组参数
prog1 = create_variational_circuit(num_qubits, params1)

params2 = [np.pi/2, 0.3, 0.8, 1.5]  # 第二组参数
prog2 = create_variational_circuit(num_qubits, params2)

# 运行并比较结果
machine.run(prog1, 1000)
result1 = machine.result().get_counts()

machine.run(prog2, 1000)
result2 = machine.result().get_counts()
```

**硬件高效 Ansatz 示例：**
```python
def create_hardware_efficient_ansatz(num_qubits, params, num_layers=2):
    """
    硬件高效 Ansatz
    
    Args:
        num_qubits: 量子比特数
        params: 参数值列表（长度为 num_layers * num_qubits）
        num_layers: 电路层数
    
    Returns:
        QProg: 完整的量子程序
    """
    prog = QProg(num_qubits)
    circuit = QCircuit()
    
    # 初始化：Hadamard门
    for i in range(num_qubits):
        circuit << H(i)
    
    # 每层结构
    for layer in range(num_layers):
        # 单量子比特参数化旋转
        for i in range(num_qubits):
            theta = params[layer * num_qubits + i]
            circuit << RY(i, theta)
        
        # 纠缠层：线性拓扑
        for i in range(num_qubits - 1):
            circuit << CNOT(i, i + 1)
        
        # 对于奇数层，添加环形纠缠
        if layer % 2 == 1 and num_qubits > 2:
            circuit << CNOT(num_qubits - 1, 0)
    
    prog.append(circuit)
    prog.append(measure(list(range(num_qubits)), list(range(num_qubits))))
    
    return prog

# 使用示例
num_qubits = 2
num_layers = 2
num_params = num_qubits * num_layers

# 网格搜索优化示例
theta_range = np.linspace(0, np.pi, 10)
best_cost = float('inf')
best_params = None

for theta0 in theta_range:
    for theta1 in theta_range:
        # 设置参数值
        current_params = [theta0, theta1, 0.5, 0.5]
        
        # 创建电路
        prog = create_hardware_efficient_ansatz(num_qubits, current_params, num_layers)
        
        # 运行
        machine.run(prog, 500)
        result = machine.result().get_counts()
        
        # 计算成本（例如：最大化 |00⟩ 概率）
        total = sum(result.values())
        prob_00 = result.get('00', 0) / total if total > 0 else 0
        cost = 1.0 - prob_00
        
        # 记录最佳参数
        if cost < best_cost:
            best_cost = cost
            best_params = (theta0, theta1)

print(f"最佳参数: θ0={best_params[0]:.3f}, θ1={best_params[1]:.3f}")
print(f"最佳成本值: {best_cost:.4f}")
```

**与 Qiskit/PennyLane 的对比：**

```python
# ❌ Qiskit/PennyLane 风格（不适用于 PyQPanda3）
from qiskit.circuit import Parameter

theta = Parameter('θ')
circuit = QuantumCircuit(2)
circuit.ry(theta, 0)
# 参数可以后续绑定： theta.bind({theta: 0.5})

# ✅ PyQPanda3 风格
# 使用数值列表，每次更新都需要创建新电路
def create_circuit(params):
    circuit = QCircuit()
    circuit << RY(0, params[0])
    return circuit

circuit1 = create_circuit([0.5])    # 第一组参数
circuit2 = create_circuit([1.0])    # 第二组参数
```

**迁移策略：**

1. **识别参数化门**：在旧代码中找到所有使用 `Var` 或 `Parameter` 的地方
2. **重构为函数**：将电路创建逻辑封装为接受参数列表的函数
3. **优化策略**：
   - 简单问题：使用网格搜索或随机搜索
   - 复杂问题：集成 Scipy 等经典优化器
4. **批量执行**：考虑并行执行多个参数组合以提高效率

**完整示例 - VQE 算法：**
```python
import numpy as np
from pyqpanda3.core import CPUQVM, QProg, QCircuit
from pyqpanda3.core import H, RX, RY, CNOT, measure

def vqe_hamiltonian_energy(params, machine, num_qubits=2):
    """
    计算哈密顿量 H = -Z0 - Z1 的期望值
    
    Args:
        params: 参数值列表
        machine: 量子虚拟机
        num_qubits: 量子比特数
    
    Returns:
        float: 期望能量
    """
    # 创建参数化电路
    prog = QProg(num_qubits)
    circuit = QCircuit()
    
    num_layers = len(params) // (2 * num_qubits)
    for layer in range(num_layers):
        for i in range(num_qubits):
            param_idx = layer * 2 * num_qubits + 2 * i
            theta_rx = params[param_idx]
            theta_ry = params[param_idx + 1]
            circuit << RX(i, theta_rx) << RY(i, theta_ry)
        
        for i in range(num_qubits - 1):
            circuit << CNOT(i, i + 1)
    
    prog.append(circuit)
    prog.append(measure(list(range(num_qubits)), list(range(num_qubits))))
    
    # 运行电路
    machine.run(prog, 1000)
    result = machine.result().get_counts()
    
    # 计算 <H> = -<Z0> - <Z1>
    total = sum(result.values())
    z0 = 0.0
    z1 = 0.0
    
    for bitstring, count in result.items():
        sign0 = 1 if bitstring[0] == '0' else -1
        sign1 = 1 if bitstring[1] == '0' else -1
        z0 += sign0 * count
        z1 += sign1 * count
    
    z0 /= total
    z1 /= total
    
    energy = -(z0 + z1)
    return energy

# 运行 VQE
machine = CPUQVM()
num_qubits = 2
num_layers = 2
num_params = 2 * num_qubits * num_layers

# 网格搜索
theta_range = np.linspace(0, 2*np.pi, 50)
best_energy = float('inf')
best_params = None

for theta in theta_range:
    # 只优化第一个参数（简化演示）
    params = np.zeros(num_params)
    params[0] = theta
    
    energy = vqe_hamiltonian_energy(params, machine, num_qubits)
    
    if energy < best_energy:
        best_energy = energy
        best_params = params.copy()

print(f"最优参数: {best_params}")
print(f"最优能量: {best_energy:.4f} Hartree")
print(f"理论最小值: -2.0000 Hartree")
print(f"误差: {abs(best_energy + 2):.4f} Hartree")
```

**关键要点：**

- ❌ PyQPanda3 **没有** `Var` 类或参数绑定机制
- ✅ 使用**参数值列表**作为函数参数
- ✅ 每次参数更新都需要创建新的电路
- ✅ 适合与经典优化器（如 Scipy）集成
- ✅ 适合实现 VQE、QAOA 等变分算法

## Step-by-Step Migration Guide

### Phase 1: Update Imports

**Before (PyQPanda)**
```python
from pyqpanda import *
from pyqpanda.pyqpanda import init_quantum_machine
```

**After (PyQPanda3)**
```python
from pyqpanda3.core import (
    CPUQVM, QProg, QCircuit,
    H, X, Y, Z,
    CNOT, CZ, SWAP,
    RX, RY, RZ,
    measure, BARRIER
)
```

### Phase 2: Refactor Machine Initialization

**Before (PyQPanda)**
```python
def run_quantum_program():
    machine = init_quantum_machine(QMachineType.CPU)
    prog = QProg()
    # ... build program
    result = run(prog, shots=1000)
    finalize_quantum_machine(machine)
    return result
```

**After (PyQPanda3)**
```python
def run_quantum_program():
    machine = CPUQVM()
    prog = QProg(3)
    # ... build program
    machine.run(prog, 1000)
    result = machine.result().get_counts()
    # Automatic cleanup
    return result
```

### Phase 3: Update Qubit Management

**Before (PyQPanda)**
```python
def create_bell_pair():
    q = qAlloc_many(2)
    c = cAlloc_many(2)
    prog = QProg()
    prog << H(q[0]) << CNOT(q[0], q[1])
    prog << MeasureAll(q, c)
    result = run(prog)
    qFree_all(q)
    cFree_all(c)
    return result
```

**After (PyQPanda3)**
```python
def create_bell_pair():
    prog = QProg(2)
    prog << H(0) << CNOT(0, 1)
    prog.append(measure([0, 1], [0, 1]))

    machine = CPUQVM()
    machine.run(prog, 1000)
    result = machine.result().get_counts()
    # No cleanup needed
    return result
```

### Phase 4: Update Measurement Operations

**Before (PyQPanda)**
```python
def get_probabilities():
    prog = QProg()
    # ... build circuit
    probs = prob_run(prog, qubits)
    return probs
```

**After (PyQPanda3)**
```python
def get_probabilities():
    prog = QProg(3)
    # ... build circuit
    
    machine = CPUQVM()
    # Ready to use directly, no initialization needed
    machine.run(prog, 1000)
    probs = machine.result().get_prob_dict()
    return probs
```

## Common Migration Errors and Solutions

| Error Message | Root Cause | Solution |
|--------------|-------------|-----------|
| `NameError: 'QProg' is not defined` | Incorrect import | Use `from pyqpanda3.core import QProg` |
| `AttributeError: 'QuantumBit' object has no attribute 'index'` | Object type mismatch | Use integer indices instead of QuantumBit objects |
| `AttributeError: 'CPUQVM' object has no attribute 'init'` | Wrong API usage | PyQPanda3 machines don't require `.init()` - they're ready to use after creation |
| `RuntimeError: Qubit index out of range` | Index out of bounds | Verify QProg creation specifies sufficient qubits |
| `AttributeError: 'QProg' object has no attribute 'prob_run'` | Method name changed | Use `machine.result().get_prob_dict()` |
| `TypeError: run() missing 1 required positional argument` | Execution API changed | Use `machine.run(prog, shots)` instead of `run(prog, shots)` |
| `NameError: 'QCircuitError' is not defined` | Exception class renamed | Use standard Python exceptions |
| `AttributeError: 'module' object has no attribute 'init_quantum_machine'` | Using old API | Replace with `CPUQVM()` (no init call needed) |
| `RuntimeError: Quantum machine not initialized` | Wrong API usage | PyQPanda3 machines are initialized automatically - no `.init()` needed |
| `ValueError: Invalid qubit number` | Wrong qubit count | Check QProg constructor parameter |
| `TypeError: RX(): incompatible function arguments` | Rotation gate parameter order wrong | Use `RX(qubit, angle)` instead of `RX(angle, qubit)` |
| `TypeError: RZ(): incompatible function arguments` | Rotation gate parameter order wrong | Use `RZ(qubit, angle)` instead of `RZ(angle, qubit)` |
| `NameError: 'QVM' is not defined` | Using non-existent class | Use `CPUQVM()` instead of `QVM()` |
| `NameError: name 'CNOT' is not defined` | Missing gate imports | Add gates to import: `from pyqpanda3.core import CNOT, RZ, RX` |
| `ImportError: cannot import name 'Var' from 'pyqpanda3.core'` | Var class doesn't exist | Use parameter value lists instead (see Edge Case 11) |
| `ImportError: cannot import name 'ParameterOptimizer' from 'pyqpanda3.core'` | ParameterOptimizer doesn't exist | Use external optimizers (e.g., Scipy) with parameter lists |
| `NameError: name 'Var' is not defined` | Trying to use Var class | Refactor to use parameter value lists (see Edge Case 11) |
| `TypeError: 'float' object is not subscriptable` | Wrong parameter usage | Parameters are values, not objects - use `params[i]` not `params[i].value` |

## Key Improvements in PyQPanda3

1. **Type Safety**: Full Python type hints for better IDE support
2. **Resource Management**: Automatic cleanup prevents memory leaks
3. **Modular Design**: QCircuit objects enable better code organization
4. **Performance**: Optimized execution engine
5. **Documentation**: Integrated docstrings with examples
6. **Error Messages**: Clearer, more descriptive errors
7. **Testing**: Better unit testing support
8. **API Consistency**: Uniform interface across all backends

## Performance Comparison

| Metric | PyQPanda | PyQPanda3 | Improvement |
|--------|-----------|-------------|-------------|
| Circuit Construction Speed | Baseline | 1.2x faster | +20% |
| Memory Usage | Baseline | 0.8x memory | -20% |
| Compilation Time | Baseline | 0.9x time | -10% |
| Error Recovery | Manual | Automatic | Significantly better |

## Compatibility Notes

### Breaking Changes

1. **Qubit objects**: QuantumBit no longer used
2. **Global QProg**: Each program is now independent
3. **Measurement API**: Different return types
4. **Manual cleanup**: No longer needed

### Backward Compatibility

- PyQPanda3 is **not** backward compatible with PyQPanda
- Requires complete code rewrite for migration
- Most algorithms require adaptation
- Cloud service APIs have been updated

### Migration Strategy

1. **Gradual migration**: Migrate one module at a time
2. **Parallel testing**: Run both versions during transition
3. **Performance validation**: Benchmark before and after
4. **Documentation updates**: Update all user-facing docs

## Migration Decision Tree

```
Encountering migration issue?
├─ Qubit related?
│  ├─ Allocation issues → Use QProg(n) instead of qAlloc
│  ├─ Index issues → Convert QuantumBit objects to integer indices
│  └─ Register issues → Use QProg.qubits() to get list
├─ Circuit construction?
│  ├─ Combination issues → Use QCircuit + append
│  ├─ Conditional ops → Find new if_measure API
│  └─ Custom gates → Use built-in gate combinations
├─ Execution related?
│  ├─ Measurement issues → Use measure() instead of PMeasure()
│  ├─ Result retrieval → Use .result().get_counts()
│  └─ Async execution → Find new async interface
├─ Parameter/Variable related?
│  ├─ Var import errors → See Edge Case 11: Use parameter value lists
│  ├─ ParameterOptimizer missing → Use external optimizers (Scipy, etc.)
│  ├─ Parameter binding issues → No binding in PyQPanda3 - create new circuits
│  └─ VQE/QAOA migration → Refactor to function-based parameter lists
└─ Other issues?
   └─ Consult latest documentation → PyQPanda3 official docs
```