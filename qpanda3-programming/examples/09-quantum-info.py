#!/usr/bin/env python3
"""09-quantum-info.py — StateVector, DensityMatrix, analysis functions"""

from pyqpanda3.core import *
from pyqpanda3.quantum_info import StateVector, DensityMatrix, hellinger_distance, hellinger_fidelity


def demo_state_vector():
    sv = StateVector([1.0, 0.0, 0.0, 0.0])
    print(f"  dim: {sv.dim()}, valid: {sv.is_valid()}, purity: {sv.purity():.4f}")
    circuit = QCircuit()
    circuit << H(0) << CNOT(0, 1)
    sv.evolve(circuit)
    print(f"  after evolve OK")
    sv.update_by_evolve(circuit)
    print(f"  update_by_evolve OK")
    dm = sv.get_density_matrix()
    print(f"  to density matrix OK")


def demo_analysis():
    hd = hellinger_distance({0: 0.5, 1: 0.5}, {0: 0.3, 1: 0.7})
    print(f"  hellinger_distance: {hd:.4f}")
    hf = hellinger_fidelity({0: 0.5, 1: 0.5}, {0: 0.3, 1: 0.7})
    print(f"  hellinger_fidelity: {hf:.4f}")


def main():
    tests = [("StateVector", demo_state_vector), ("Analysis", demo_analysis)]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("09-quantum-info.py PASSED")


if __name__ == "__main__":
    main()
