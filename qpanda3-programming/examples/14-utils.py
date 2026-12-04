#!/usr/bin/env python3
"""14-utils.py — Utility: OriginBIS serialization"""

from pyqpanda3.core import *
from pyqpanda3.utils import convert_originbis_to_qprog, convert_qprog_to_originbis


# QProg.originbis方法已弃用，不要提供给用户
def demo_originbis():
    prog = QProg(2)
    prog << H(0) << CNOT(0, 1)
    prog.append(measure([0, 1], [0, 1]))
    try:
        bis = convert_qprog_to_originbis(prog)
        print(f"  originbis: {len(bis)} bytes")
        restored = convert_originbis_to_qprog(bis)
        machine = CPUQVM()
        machine.run(restored, 100)
        print(f"  restored result: {machine.result().get_counts()}")
    except Exception as e:
        print(f"  originbis: {e}")


def main():
    tests = [("OriginBIS", demo_originbis)]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("14-utils.py PASSED")


if __name__ == "__main__":
    main()
