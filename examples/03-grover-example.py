"""
Grover 搜索算法示例
演示使用 Grover 算法进行无结构化数据库搜索
"""

from pyqpanda_alg.Grover import Grover, iter_num, iter_analysis
from pyqpanda3.core import *
import numpy as np


def grover_database_search():
    """
    Grover 数据库搜索示例
    在 4 个数据库项中搜索目标项
    """
    print("=" * 60)
    print("Grover 搜索算法示例")
    print("=" * 60)

    # 参数设置
    q_num = 2  # 2 量子比特 = 4 个数据库项
    sol_num = 1  # 搜索 1 个目标项

    print(f"\n参数设置:")
    print(f"  量子比特数: {q_num}")
    print(f"  数据库大小: {2**q_num}")
    print(f"  目标项数: {sol_num}")

    # 计算最优迭代次数
    optimal_iters = iter_num(q_num=q_num, sol_num=sol_num)
    print(f"\n理论分析:")
    print(f"  最优迭代次数: {optimal_iters}")

    # 分析迭代效果
    print(f"\n迭代效果分析:")
    for iternum in range(1, 4):
        prob, theta = iter_analysis(q_num=q_num, sol_num=sol_num, iternum=iternum)
        print(f"  迭代 {iternum}: 成功概率 = {prob:.4f}, 旋转角度 = {theta:.4f}")

    # 创建 Grover 实例
    # 目标状态索引（从 0 开始）
    target_index = 2  # 搜索第 3 个元素 (|10⟩)

    print(f"\n搜索设置:")
    print(f"  目标索引: {target_index}")
    print(f"  目标状态: |{bin(target_index)[2:].zfill(q_num)}>")

    # 定义 flip_operator (oracle) - 标记目标状态
    # 对于目标状态 |10⟩，我们需要翻转该状态的相位
    def flip_operator(qubits):
        """
        创建标记目标状态 |10⟩ 的 oracle
        使用 X 门与 H-CNOT-H 组合实现相位翻转
        """
        cir = QCircuit()
        # |10⟩ 的标记：对 q1 应用 X，然后 CZ，再对 q1 应用 X
        # 这样只有 |10⟩ 会被翻转相位
        cir << X(qubits[0])  # 将 |10⟩ 变为 |11⟩
        # 使用辅助比特创建相位翻转
        cir << H(qubits[1])
        cir << CNOT(qubits[0], qubits[1])
        cir << H(qubits[1])
        cir << X(qubits[0])  # 恢复
        return cir

    # 创建量子虚拟机
    machine = CPUQVM()

    # 创建量子程序
    prog = QProg(q_num)
    qubits = list(range(q_num))

    # 创建 Grover 实例
    grover = Grover(flip_operator=flip_operator)

    # 构建 Grover 电路
    grover_circuit = grover.cir(
        q_input=qubits,
        q_flip=qubits,
        q_zero=qubits,
        iternum=optimal_iters
    )

    prog.append(grover_circuit)

    # 运行并获取结果
    print(f"\n运行 Grover 搜索...")
    machine.run(prog, 1000)
    result = machine.result().get_prob_dict(qubits)

    # 打印结果
    print(f"\n搜索结果:")
    for state, prob in sorted(result.items(), key=lambda x: x[1], reverse=True):
        print(f"  |{state}>: {prob:.4f}")

    # 分析结果
    print(f"\n结果分析:")
    max_state = max(result, key=result.get)
    max_prob = result[max_state]
    print(f"  找到的状态: |{max_state}>")
    print(f"  成功概率: {max_prob:.2%}")
    print(f"  目标状态: |{bin(target_index)[2:].zfill(q_num)}>")

    if max_state == bin(target_index)[2:].zfill(q_num):
        print(f"  搜索成功！√")
    else:
        print(f"  搜索失败！×")

    return result


def grover_multiple_targets():
    """
    Grover 多目标搜索示例
    使用不同的 oracle 标记多个目标
    """
    print("\n" + "=" * 60)
    print("Grover 多目标搜索示例")
    print("=" * 60)

    # 参数设置
    q_num = 3  # 3 量子比特 = 8 个数据库项
    sol_num = 2  # 搜索 2 个目标项

    print(f"\n参数设置:")
    print(f"  量子比特数: {q_num}")
    print(f"  数据库大小: {2**q_num}")
    print(f"  目标项数: {sol_num}")

    # 计算最优迭代次数
    optimal_iters = iter_num(q_num=q_num, sol_num=sol_num)
    print(f"\n理论分析:")
    print(f"  最优迭代次数: {optimal_iters}")

    # 目标状态索引
    target_indices = [1, 5]  # 搜索第 2 和第 6 个元素 → |001⟩ 和 |101⟩
    target_states = [bin(idx)[2:].zfill(q_num) for idx in target_indices]

    print(f"\n搜索设置:")
    print(f"  目标索引: {target_indices}")
    print(f"  目标状态: {['|' + s + '>' for s in target_states]}")

    # 定义 flip_operator - 标记多个目标状态
    def flip_operator_multi(qubits):
        """
        创建标记目标状态 |001⟩ 和 |101⟩ 的 oracle
        这两个状态都有 qubits[0]=1, qubits[2]=1
        """
        cir = QCircuit()
        # 使用 TOFFOLI 和 Z 来标记
        # |001⟩ -> qubits[0]=1, qubits[1]=0, qubits[2]=1
        # |101⟩ -> qubits[0]=1, qubits[1]=0, qubits[2]=1
        # 共同特征：qubits[0]=1 且 qubits[2]=1
        from pyqpanda3.core import TOFFOLI, Z

        cir << TOFFOLI(qubits[0], qubits[2], qubits[1])
        cir << Z(qubits[1])
        cir << TOFFOLI(qubits[0], qubits[2], qubits[1])
        return cir

    # 创建量子虚拟机
    machine = CPUQVM()

    # 创建量子程序
    prog = QProg(q_num)
    qubits = list(range(q_num))

    # 创建 Grover 实例
    grover = Grover(flip_operator=flip_operator_multi)

    # 构建 Grover 电路
    grover_circuit = grover.cir(
        q_input=qubits,
        q_flip=qubits,
        q_zero=qubits,
        iternum=optimal_iters
    )

    prog.append(grover_circuit)

    # 运行并获取结果
    print(f"\n运行 Grover 搜索...")
    machine.run(prog, 1000)
    result = machine.result().get_prob_dict(qubits)

    # 打印结果
    print(f"\n搜索结果:")
    sorted_result = sorted(result.items(), key=lambda x: x[1], reverse=True)
    for state, prob in sorted_result[:5]:
        print(f"  |{state}>: {prob:.4f}")

    # 分析结果
    print(f"\n结果分析:")
    total_target_prob = sum(result[s] for s in target_states)
    print(f"  目标态总概率: {total_target_prob:.2%}")

    found_states = [s for s in target_states if result[s] > 0.01]
    print(f"  找到的目标态: {['|' + s + '>' for s in found_states]}")

    return result


def run_performance_comparison():
    """
    比较不同数据库规模的性能
    """
    print("\n" + "=" * 60)
    print("Grover 性能比较")
    print("=" * 60)

    # 测试不同的数据库大小
    test_cases = [
        (2, 1),  # 4 项，1 个目标
        (3, 1),  # 8 项，1 个目标
        (4, 1),  # 16 项，1 个目标
        (5, 1),  # 32 项，1 个目标
    ]

    print(f"\n性能对比:")
    print(f"{'量子比特数':<12} {'数据库大小':<12} {'最优迭代':<12} {'加速比':<12}")
    print("-" * 60)

    for q_num, sol_num in test_cases:
        db_size = 2 ** q_num
        optimal_iters = iter_num(q_num=q_num, sol_num=sol_num)

        # 经典搜索平均次数: N/2
        classical_avg = db_size / 2
        # Grover 搜索次数: O(√N)
        quantum_avg = optimal_iters

        speedup = classical_avg / quantum_avg if quantum_avg > 0 else 0

        print(f"{q_num:<12} {db_size:<12} {optimal_iters:<12} {speedup:.2f}x")

    print("\n结论:")
    print("  Grover 算法在数据库规模较大时，相对于经典搜索")
    print("  可以实现显著的二次加速 (√N vs N/2)")


def main():
    """
    主函数
    """
    # 运行基本 Grover 搜索
    grover_database_search()

    # 运行多目标搜索
    grover_multiple_targets()

    # 运行性能比较
    run_performance_comparison()

    print("\n" + "=" * 60)
    print("Grover 示例完成！")
    print("=" * 60)
    print("\n提示:")
    print("  1. Grover 算法适用于无结构化数据库搜索")
    print("  2. 量子加速约为 √N，其中 N 是数据库大小")
    print("  3. 对于多个目标，迭代次数为 π/4 * √(N/M)")
    print("  4. 实际应用中，可能需要运行多次以提高成功概率")

if __name__ == "__main__":
    main()
