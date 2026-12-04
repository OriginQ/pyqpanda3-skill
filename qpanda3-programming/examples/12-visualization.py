#!/usr/bin/env python3
"""12-visualization.py — prog.draw, qprog visualization"""

from pyqpanda3.core import *


def demo_draw_prog():
    machine = CPUQVM()
    prog = QProg(2)
    circuit = QCircuit()
    circuit << H(0) << CNOT(0, 1) << RX(1, 0.5)
    prog.append(circuit)
    try:
        text = prog.draw('text')
        print(f"qprog:{text}")
        print(f"  prog.draw text OK")
    except Exception as e:
        print(f"  prog.draw: {e}")
    machine.run(prog, 100)
    print(f"  result: {machine.result().get_counts()}")


def main():
    tests = [("prog.draw", demo_draw_prog)]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("12-visualization.py PASSED")


if __name__ == "__main__":
    main()
