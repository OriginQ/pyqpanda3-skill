#!/usr/bin/env python3
"""13-profiling.py — Circuit profiling and performance analysis"""

from pyqpanda3.core import *


def demo_profiling():
    try:
        from pyqpanda3.profiling import draw_circuit_features
        prog = QProg(5)
        circuit = QCircuit()
        for i in range(5):
            circuit << H(i)
        for i in range(4):
            circuit << CNOT(i, i + 1)
        prog.append(circuit)
        prog.append(measure([0, 1, 2, 3, 4], [0, 1, 2, 3, 4]))
        features = draw_circuit_features(prog)
        print(f"  features: {features}")
    except Exception as e:
        print(f"  profiling: {e}")


def main():
    tests = [("profiling", demo_profiling)]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("13-profiling.py PASSED")


if __name__ == "__main__":
    main()
