# Code Validation Checklist

When generating quantum code with pyqpanda3, verify each item:

## Import Check
- [ ] Using `pyqpanda3` imports (not legacy `pyqpanda`)
- [ ] Not mixing `pyqpanda` and `pyqpanda3`

## Initialization Check
- [ ] Using `CPUQVM()` directly (no `.init()`)
- [ ] No `init_quantum_machine()` calls

## Qubit Check
- [ ] Using integer qubit indices (not QuantumBit objects)
- [ ] No `qAlloc()` or `qAlloc_many()` calls

## Measurement Check
- [ ] Using `measure()` instead of `PMeasure()`
- [ ] Correct measurement syntax: `measure([qubits], [cregs])`

## Circuit Check
- [ ] Not using `Var` class (use parameter lists)
- [ ] Circuit depth < 100 for demos
- [ ] Using `QCircuit()` for reusable sub-circuits

## Simulator Check
- [ ] CPUQVM for <= 20 qubits
- [ ] GPUQVM only when GPU available

## Security Check
- [ ] No hardcoded API keys
- [ ] Using environment variables for sensitive credentials

## Cleanup Check
- [ ] No `finalize_quantum_machine()` calls (automatic in pyqpanda3)
- [ ] No `qFree()` calls
