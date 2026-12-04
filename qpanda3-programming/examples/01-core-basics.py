#!/usr/bin/env python3
"""pyqpanda3 核心功能示例：QProg、CPUQVM、基本门和测量"""

from pyqpanda3.core import *


def main():
    machine = CPUQVM()
    prog = QProg(4)
    circuit = QCircuit()

    circuit << H(0)
    circuit << CNOT(0, 1)
    circuit << RX(2, 0.5)
    circuit << RY(3, 0.3)

    prog.append(circuit)
    prog.append(measure([0, 1, 2, 3], [0, 1, 2, 3]))

    machine.run(prog, 1000)
    result = machine.result().get_counts()
    print("测量结果:", result)


if __name__ == "__main__":
    main()
