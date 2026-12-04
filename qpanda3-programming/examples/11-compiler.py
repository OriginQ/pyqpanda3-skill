#!/usr/bin/env python3
"""11-compiler.py — OriginIR and QASM conversions"""

from pyqpanda3.core import *
from pyqpanda3.intermediate_compiler import *


def demo_conversion():
    machine = CPUQVM()
    prog = QProg(2)
    prog << H(0) << CNOT(0, 1)
    prog.append(measure([0, 1], [0, 1]))
    machine.run(prog, 100)

    ir = convert_qprog_to_originir(prog)
    print(f"  OriginIR ({len(ir)} chars)")

    qasm = convert_qprog_to_qasm(prog)
    print(f"  QASM ({len(qasm)} chars)")

    prog2 = convert_originir_string_to_qprog(ir)
    print(f"  OriginIR -> QProg OK")

    prog3 = convert_qasm_string_to_qprog(qasm)
    print(f"  QASM -> QProg OK")


def main():
    tests = [("Conversion", demo_conversion)]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("11-compiler.py PASSED")


if __name__ == "__main__":
    main()
