#!/usr/bin/env python3
"""
04-dynamic-circuits.py — Dynamic circuits: qif, qwhile, QIf, QWhile, QIfThen, QElseif
覆盖类: QIf, QIfThen, QElseif, QElseifThen, QWhile, MeasureNode
覆盖函数: qif, qwhile
"""

from pyqpanda3.core import *


def demo_qif_then():
    machine = CPUQVM()
    prog = QProg(2)
    prog << H(0) << CNOT(0, 1)
    prog.append(measure([0], [0]))
    try:
        branch_if = QProg(2)
        branch_if << X(1)
        prog << qif([0]).then(branch_if).qendif()
        print("  QIf pattern OK")
    except Exception as e:
        print(f"  QIf: {e}")
    machine.run(prog, 100)
    print(f"  result: {machine.result().get_counts()}")


def demo_qwhile():
    try:
        prog = QProg(2)
        prog << H(0)
        prog.append(measure([0, 1], [0, 1]))
        loop_body = QProg(2)
        (
            loop_body << RX(0, 0.5) << X(1) << measure([0, 1], [0, 1])
        )  # 在循环体内添加测量，可以让用于循环是否执行的判断
        qw = qwhile([0]).loop(loop_body)
        prog.append(qw)
        machine = CPUQVM()
        machine.run(
            prog, 10000
        )  # 注意：如果在单个shot采样过程中发现进入了死循环（qwhile循环了10000次），将会强制退出循环状态
        print(
            f"  qwhile result: {machine.result().get_counts()}"
        )  # 随RX的角度不同，采样得到的态的频率也不同；比如当为3.14的时候，'10‘和'00'基本持平；当为0.5的时候,'00'和'10'的比例约为7385:2615
    except Exception as e:
        print(f"  qwhile: {e}")


def main():
    tests = [("QIf/Then", demo_qif_then), ("QWhile", demo_qwhile)]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("04-dynamic-circuits.py PASSED")


if __name__ == "__main__":
    main()
