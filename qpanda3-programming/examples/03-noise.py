#!/usr/bin/env python3
"""03-noise.py — NoiseModel, noise channel functions"""

from pyqpanda3.core import *


def demo_noise():
    model = NoiseModel()
    err = depolarizing_error(0.01)
    model.add_all_qubit_quantum_error(err, [GateType.H, GateType.CNOT])
    print(f"  model.is_enabled: {model.is_enabled()}")

    machine = CPUQVM()
    prog = QProg(2)
    prog << H(0) << CNOT(0, 1)
    prog.append(measure([0, 1], [0, 1]))
    machine.run(prog, 1000, model)
    noisy = machine.result().get_counts()
    print(f"  noisy: {noisy}")

    machine.run(prog, 1000)
    clean = machine.result().get_counts()
    print(f"  clean: {clean}")


def main():
    print("[NoiseModel]")
    demo_noise()
    print()
    print("03-noise.py PASSED")


if __name__ == "__main__":
    main()
