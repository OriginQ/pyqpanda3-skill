# Best Practices for pyqpanda3 Development

## Import Style

Always use modern pyqpanda3 imports:
```python
from pyqpanda3.core import *
```

Never mix with legacy PyQPanda:
```python
# WRONG
from pyqpanda import H
from pyqpanda3.core import CNOT
```

## Circuit Construction

- Use `QProg(n)` to auto-allocate n qubits
- Use `<<` operator to append gates: `prog << H(0) << CNOT(0, 1)`
- Use `QCircuit()` for reusable sub-circuits
- Keep demo circuits under 100 layers

## Simulator Selection

| Simulator | Use Case |
|-----------|----------|
| `CPUQVM()` | Default, <= 20 qubits |
| `GPUQVM()` | Medium-scale, 15-25 qubits |
| `DensityMatrixSimulator()` | Mixed states with noise |
| `Stabilizer()` | Clifford circuits only |
| `PartialAmplitudeQVM()` | Single amplitude extraction |

## Measurement

```python
prog.append(measure([0, 1], [0, 1]))
machine.run(prog, 1000)
result = machine.result().get_counts()
```

## Variational Circuits (No Var Class)

Use parameter lists instead of `Var`:
```python
def circuit_with_params(params):
    circuit = QCircuit()
    circuit << RX(0, params[0]) << RY(1, params[1])
    return circuit
```

## Error Handling

- Use try/except around cloud and network operations
- Validate qubit counts before execution
- Check simulator availability for GPU operations

## Performance Tips

- Reuse `CPUQVM` instances for multiple runs
- Batch measurements when possible
- Use `expval_hamiltonian` for expectation values instead of full simulation
- For large circuits, use transpilation to optimize gate count
