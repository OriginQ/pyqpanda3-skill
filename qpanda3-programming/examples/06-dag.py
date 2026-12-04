#!/usr/bin/env python3
"""
06-dag.py — DAGNode, DAGQCircuit
覆盖类: DAGNode, DAGQCircuit
"""

from pyqpanda3.core import *


def demo_dagnode():
    node = DAGNode(H(0), 0)
    node2 = DAGNode(CNOT(0, 1), 1)
    print(f"  Node index: {node.get_index()}")
    node.add_pre_node(node2)
    node.add_post_node(node2)
    print(f"  Pre: {len(node.get_pre_nodes())}, Post: {len(node.get_post_nodes())}")
    node.remove_edges()
    print(f"  remove_edges OK")


def demo_dagqcircuit():
    dag = DAGQCircuit()
    circuit = QCircuit()
    circuit << H(0) << CNOT(0, 1) << RX(2, 0.5) << CNOT(1, 2)
    dag.from_circuit(circuit)
    print(f"  nodes: {len(dag.nodes())}, depth: {dag.get_depth()}, gates: {dag.get_num_gates()}")
    out = dag.to_circuit()
    print(f"  to_circuit size: {out.size()}")
    dag.clear()
    print(f"  clear OK")


def main():
    tests = [("DAGNode", demo_dagnode), ("DAGQCircuit", demo_dagqcircuit)]
    for name, fn in tests:
        print(f"[{name}]")
        fn()
        print()
    print("06-dag.py PASSED")


if __name__ == "__main__":
    main()
