#!/usr/bin/env python3
"""02-simulators.py — CPUQVM, QResult methods"""

from pyqpanda3.core import *


def demo_cpuqvm():
    machine = CPUQVM()
    prog = QProg(2)
    prog << H(0) << CNOT(0, 1)
    prog.append(measure([0, 1], [0, 1]))
    machine.run(prog, 1000)
    r = machine.result()
    print(f"  counts: {r.get_counts()}")
    print(f"  shots: {r.shots()}")
    print(f"  prob dict: {r.get_prob_dict()}")
    print(f"  prob list: {r.get_prob_list([0, 1])}")


def main():
    print("[CPUQVM + QResult]")
    demo_cpuqvm()
    print()
    print("02-simulators.py PASSED")


if __name__ == "__main__":
    main()
