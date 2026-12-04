#!/usr/bin/env python3
"""pyqpanda3 哈密顿量示例：PauliOperator 和 Hamiltonian"""

from pyqpanda3.core import (
    BARRIER,
    CPUQVM,
    QProg,
    S,
    expval_hamiltonian,
    expval_pauli_operator,
)
from pyqpanda3.hamiltonian import Hamiltonian, PauliOperator


def test_expectation1():
    # Prepare the quantum simulator
    qvm = CPUQVM()
    # Prepare quantum program
    prog = QProg()
    prog << S(0)
    prog << BARRIER([0, 1, 2])
    """The qubits used in qprog should be consistent with the qubits in the Pauli operator. The simulator determines the qubits that should be included in the quantum system based on the qbits in QProg, which are three quantum #bits in this case"""
    # Prepare the Pauli operator
    Ham = PauliOperator({"X0 Z1": 2, "X1 Y2": 3})
    print("without I:\n", Ham)
    # Calculate Expectation
    try:
        # Calculate Expectation
        res = expval_pauli_operator(prog, Ham, backend="CPU")  # new interface
        print("res:", res)
    except Exception as e:
        print(e)


def test_expectation2():
    # Prepare the quantum simulator
    qvm = CPUQVM()
    # Prepare quantum program
    prog = QProg()
    prog << S(0)
    prog << BARRIER([0, 1, 2])
    """The qubits used in qprog should be consistent with the qubits in the Pauli operator. The simulator determines the qubits that should be included in the quantum system based on the qbits in QProg, which are three quantum #bits in this case"""
    # Prepare the Hamiltonian
    Ham = Hamiltonian({"X0 Z1": 2, "X1 Y2": 3})
    print("without I:\n", Ham)
    # Calculate Expectation
    try:
        # Calculate Expectation
        res2 = expval_hamiltonian(prog, Ham, backend="CPU")  # new interface
        print("res2:", res2)
    except Exception as e:
        print(e)


def test_get_observable_terms_count():
    # 注意，这里是简化合并后的项数，不是构造时的初始项数

    ## for PauliOperator
    pauliop = PauliOperator({"X0 Z1": 2, "X1 Y2": 3})
    print("without I:\n", pauliop)
    cnt1 = len(pauliop.terms())
    print("terms_count1:", cnt1)

    ## for PauliOperator
    ham = Hamiltonian({"X0 Z1": 2, "X1 Y2": 3})
    print("without I:\n", ham)
    cnt2 = len(ham.pauli_operator().terms())
    print("terms_count2:", cnt2)


if __name__ == "__main__":
    test_expectation1()
    test_expectation2()
    test_get_observable_terms_count()
