#!/usr/bin/env python3
"""pyqpanda3 变分量子线路示例：VQCircuit 和梯度计算"""

import matplotlib
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from pyqpanda3.core import CNOT, CPUQVM, RX, RY, RZ, H, I, QCircuit, QProg, S, T, X
from pyqpanda3.hamiltonian import Hamiltonian, PauliOperator
from pyqpanda3.vqcircuit import DiffMethod, ParamExpression, VQCircuit, VQCResult

# 用户显式指定 MPLBACKEND 时尊重之；否则有显示环境用交互式后端，SSH/CI 等无显示环境回退 Agg
import os
if not os.environ.get("MPLBACKEND"):
    if os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        matplotlib.use("TkAgg")
    else:
        matplotlib.use("Agg")


def generate_random_graph(n):
    g = nx.random_regular_graph(4, n)
    for u, v in g.edges:
        g[u][v]["weight"] = np.random.uniform(-1, 1)
        # g[u][v]['weight'] = 2
    return g


def test_qaoa():
    """
    <1>QAOA 的核心思想是通过在量子计算机上准备一个参数化的量子态，然后利用经典优化算法调整这些参数，使得量子态的测量结果能够以较高的概率对应于组合优化问题的近似最优解
    <2>参数化量子态可以由参数化量子线路作用在初态上得到
    <3> 此代码要解决的优化问题是：给定一张图，图上有N个顶点，给每个顶点标注0/1，使得对边的切割最大（边的切割指的是，如果一条边的顶点标注不同就算切割）
    """

    def generate_ham(g):
        # 问题编码：将优化问题编码为一个哈密顿量（Hamiltonian），其基态对应于问题的最优解。
        ham_list = []
        n = len(g.nodes)
        for u, v in g.edges:
            pauli_string = ["I"] * n
            pauli_string[u] = "Z"
            pauli_string[v] = "Z"
            ham_list.append(
                ("".join(pauli_string), list(range(n)), g.edges[u, v].get("weight", -1))
            )
        return Hamiltonian(ham_list)

    def generate_qaoa_circuit(g, layers):
        # 准备参数化量子线路
        n = len(g.nodes)
        cir = VQCircuit()
        cir.set_Param([layers, 2])
        for i in range(n):
            cir << H(i)
        for layer in range(layers):
            for edge in g.edges:
                q0, q1 = edge
                weight = g.edges[edge].get("weight", 1)
                (
                    cir
                    << CNOT(q0, q1)
                    << RZ(q1, -2 * cir.Param([layer, 0]) * weight)
                    << CNOT(q0, q1)
                )
            for q in g.nodes:
                cir << RX(q, 2 * cir.Param([layer, 1]))
        return cir

    def optimize_params(vqc, ham):
        # 参数优化：得到最右参数值确定量子线路（用于确定最优的量子态）
        # x0 = np.random.random(layers * 2)
        x0 = np.random.random(vqc.mutable_parameter_total())

        def get_expectation_and_grad(params, vqc, ham):
            params = np.reshape(params, vqc.get_Param_dims())
            exp_and_grad = vqc.get_gradients_and_expectation(
                params, ham, diff_method=DiffMethod.ADJOINT_DIFF
            )

            return exp_and_grad.data()
            # return exp_and_grad.expectation_val(), exp_and_grad.gradients() #与exp_and_grad.data()等价

        from scipy.optimize import minimize

        final_res = minimize(get_expectation_and_grad, x0, args=(vqc, ham), jac=True)
        """ 代码说明
        (1)scipy.optimize.minimize简介
            ①函数签名
                scipy.optimize.minimize(fun, x0, args=(), method=None, jac=None, hess=None, hessp=None, bounds=None, constraints=(), tol=None, callback=None, options=None)
            ②参数说明
                fun: 要最小化的目标函数。它应该接受一个数组作为输入，并返回一个标量值。
                x0: 初始猜测值，是一个数组，表示优化变量的初始值。
                args: 传递给目标函数和梯度函数的额外参数，以元组形式传递。
                method: 优化算法的字符串标识符。默认是 'BFGS'，但也可以选择其他算法，如 'Nelder-Mead'、'Powell'、'CG'、'Newton-CG'、'L-BFGS-B'、'TNC'、'COBYLA'、'SLSQP' 等。
                jac: 目标函数的梯度。如果 jac 是一个布尔值且为 True，则假定 fun 返回的元组中包含梯度。如果 jac 是一个可调用对象，则它应该返回梯度。
            ③返回值
                scipy.optimize.minimize
                <1>函数的返回值是一个OptimizeResult 对象，它包含了优化过程的详细信息以及最终结果
                <2>关键属性
                    1> 其属性x存储了优化后的参数值
                    2> success:一个布尔值，True 表示优化成功，False 表示优化失败
                    3> status:一个整数，表示优化器的终止状态。不同的优化算法可能有不同的状态码。0 通常表示成功，其他值可能表示不同的失败原因。
                    4> fun:优化后的目标函数值，即 fun(x) 的值。
                    5> message:一个字符串，描述优化器的终止消息。
                    6> nfev:目标函数的评估次数。
                    7> nit:优化器的迭代次数。
                    8> jac:优化结束时的梯度值（如果提供或计算了梯度）。
                    9> hess_inv: 优化结束时的 Hessian 矩阵的逆矩阵（如果提供或计算了 Hessian 矩阵）。
        (2)final_res = minimize(get_expectation_and_grad, x0, args=(cir, ham), jac=True)
            get_expectation_and_grad：该函数根据输入的参数（一维数组）计算得到哈密顿(相应的哈密顿量算子由args=(vqc,ham)中的ham指定)期望值(对应要返回的标量值）和梯度值（对应参数jac=True）
            x0: 参数的初值，与get_expectation_and_grad要求的数组大小相同(由函数get_expectation_and_grad使用的变分量子线路(对应args=(vqc,ham)中的vqc)决定))
            args=(vqc,ham):get_expectation_and_grad的入参分别为可变参数的数值、变分量子线路和哈密顿算子，vqc和ham分别对应变分量子线路和哈密顿算子
            jac=True: 函数get_expectation_and_grad会返回梯度值
        """
        return vqc(final_res.x.reshape((layers, 2))).at([0])

    def measure_and_sample(cir):
        # 测量与采样：在优化后的参数下，对量子态进行测量，获得经典比特的样本，这些样本对应于问题的近似解
        prog = QProg()
        prog << cir
        machine = CPUQVM()
        machine.run(prog, shots=1000)  # 采样1000次
        final_measure = machine.result().get_prob_dict()  # 获取测量结果
        return final_measure

    def post_process(measure_res):
        # 结果后处理与可视化
        final_measure = sorted(measure_res.items(), key=lambda i: i[1], reverse=True)[
            :10
        ]
        labels = dict(zip(sorted(g.nodes), [i for i in final_measure[0][0][::-1]]))
        nx.set_node_attributes(g, labels, "label")
        # print(final_res)
        # print(final_measure)
        plt.figure(figsize=(8, 6))
        pos = nx.spring_layout(g, seed=42)  # 布局算法
        # 绘制节点和边
        nx.draw_networkx_nodes(g, pos, node_color="lightblue", node_size=500)
        nx.draw_networkx_edges(g, pos, edge_color="gray", width=1.5)

        node_labels = nx.get_node_attributes(g, "label")
        nx.draw_networkx_labels(
            g, pos, labels=node_labels, font_color="darkred", font_size=12
        )
        edge_labels = {
            k: round(v, 3) for k, v in nx.get_edge_attributes(g, "weight").items()
        }
        nx.draw_networkx_edge_labels(
            g, pos, edge_labels=edge_labels, font_color="green"
        )
        plt.axis("off")
        plt.show(block=True)

    n = 8
    layers = 3
    g = generate_random_graph(
        n
    )  #  此代码要解决的优化问题是：给定一张图，图上有N个顶点，给每个顶点标注0/1，使得对边的切割最大（边的切割指的是，如果一条边的顶点标注不同就算切割）
    ham = generate_ham(
        g
    )  #  (1)问题编码：将优化问题编码为一个哈密顿量（Hamiltonian），其基态对应于问题的最优解。
    vqc = generate_qaoa_circuit(g, layers)  #  (2)准备参数化量子线路
    circuit = optimize_params(
        vqc, ham
    )  #  (3)参数优化：得到最右参数值确定量子线路（用于确定最优的量子态）
    measure_res = measure_and_sample(
        circuit
    )  #  (4)测量与采样：在优化后的参数下，对量子态进行测量，获得经典比特的样本，这些样本对应于问题的近似解
    post_process(measure_res)  #  (5)结果后处理与可视化


if __name__ == "__main__":
    test_qaoa()
