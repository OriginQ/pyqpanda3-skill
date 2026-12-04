#!/usr/bin/env python3
"""
05-encode.py — Encode class: all encoding methods
覆盖类: Encode
"""

from pyqpanda3.core import *


def demo_basic_encode():
    enc = Encode()
    enc.basic_encode([0, 1], "01")
    circuit = enc.get_circuit()
    print(f"  basic_encode: size={circuit.size()}")


def demo_angle_encode():
    enc = Encode()
    enc.angle_encode([0, 1], [0.5, 0.3], GateType.RY)
    circuit = enc.get_circuit()
    print(f"  angle_encode: size={circuit.size()}")


def demo_amplitude_encode():
    enc = Encode()
    enc.amplitude_encode([0, 1], [0.6, 0.0, 0.0, 0.8])
    circuit = enc.get_circuit()
    print(f"  amplitude_encode: size={circuit.size()}, fidelity={enc.get_fidelity([0.6,0.0,0.0,0.8]):.4f}")


def demo_iqp_encode():
    enc = Encode()
    enc.iqp_encode([0, 1], [0.5, 0.3])
    print(f"  iqp_encode: size={enc.get_circuit().size()}")


def main():
    tests = [
        ("basic_encode", demo_basic_encode),
        ("angle_encode", demo_angle_encode),
        ("amplitude_encode", demo_amplitude_encode),
        ("iqp_encode", demo_iqp_encode),
    ]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("05-encode.py PASSED")


if __name__ == "__main__":
    main()
