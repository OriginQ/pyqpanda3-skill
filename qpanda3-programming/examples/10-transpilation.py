#!/usr/bin/env python3
"""10-transpilation.py — Transpiler, decompose, generate_topology"""

from pyqpanda3.core import *
from pyqpanda3.transpilation import Transpiler, decompose, generate_topology


def demo_transpiler():
    machine = CPUQVM()
    prog = QProg(3)
    circuit = QCircuit()
    circuit << H(0) << CNOT(0, 1) << CNOT(1, 2) << RX(2, 0.5)
    prog.append(circuit)
    prog.append(measure([0, 1, 2], [0, 1, 2]))
    transpiler = Transpiler()
    optimized = transpiler.transpile(prog)
    machine.run(optimized, 1000)
    print(f"  transpiled result: {machine.result().get_counts()}")


def demo_topology():
    topo = generate_topology(4, "linear")
    print(f"  topology(4, linear): {topo}")


def main():
    tests = [("Transpiler", demo_transpiler), ("topology", demo_topology)]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("10-transpilation.py PASSED")


if __name__ == "__main__":
    main()
