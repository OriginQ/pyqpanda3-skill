"""
QAOA (Quantum Approximate Optimization Algorithm) 示例
演示使用 QAOA 解决最大割问题
"""

import sympy as sp
from pyqpanda_alg.QAOA.qaoa import QAOA

def max_cut_problem():
    """
    定义最大割问题
    给定图 G = (V, E)，目标是找到将顶点集 V 分成两个子集的划分，
    使得跨越这两个子集的边数最大化。
    
    示例图：4 个顶点，4 条边
    顶点：0, 1, 2, 3
    边：(0,1), (1,2), (2,3), (3,0)
    """
    # 定义二进制变量
    x0, x1, x2, x3 = sp.symbols('x0 x1 x2 x3')
    
    # 最大割问题的目标函数
    # 对于每条边 (i,j)，如果 x_i ≠ x_j，则该边被切割
    # 目标是最大化被切割的边数
    f = (x0 + x1 - 2*x0*x1) + (x1 + x2 - 2*x1*x2) + \
        (x2 + x3 - 2*x2*x3) + (x3 + x0 - 2*x3*x0)

    # 注意符号约定：pyqpanda_alg 的 QAOA 将目标函数编码为 Ising 哈密顿量并
    # 【最小化】其能量期望（哈密顿量的最小本征态对应最优解）。最大割是最大化
    # 问题，若直接把 f 传入 QAOA，库会找到使割数 f 最小的退化解（全 0 / 全 1，
    # 割数为 0）。因此这里返回取负后的目标函数：最小化 -f 等价于最大化割数 f。
    return -f

def run_qaoa_example():
    """
    运行 QAOA 示例
    """
    print("=" * 60)
    print("QAOA 示例：最大割问题")
    print("=" * 60)
    
    # 定义问题
    f = max_cut_problem()
    
    print("\n问题定义：")
    print("  图：4 个顶点，4 条边")
    print("  边：(0,1), (1,2), (2,3), (3,0)")
    print("  目标：最大化被切割的边数")
    
    # 创建 QAOA 实例
    # 注意：max_cut_problem() 返回的是取负后的目标函数 -f，
    # 因此 QAOA 最小化 -f 即等价于最大化割数 f
    qaoa_solver = QAOA(f)
    
    # 运行 QAOA
    print("\n运行 QAOA...")
    print("  层数: 2")
    print("  优化器: SLSQP")
    
    result, params, loss = qaoa_solver.run(layer=2, optimizer='SLSQP')
    
    # 打印结果
    print("\n优化结果:")
    print(f"  最优解概率分布:")
    for state, prob in sorted(result.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"    |{state}>: {prob:.4f}")
    
    print(f"\n  优化参数:")
    print(f"    γ (gamma): {params[:2]}")
    print(f"    β (beta): {params[2:]}")
    
    print(f"\n  损失函数值: {loss:.6f}  (最小化 -f，故为负值；其绝对值对应最大割数)")
    
    # 解释结果
    print("\n结果分析:")
    max_state = max(result, key=result.get)
    max_prob = result[max_state]
    print(f"  最可能的状态: |{max_state}> (概率: {max_prob:.2%})")
    
    # 计算割的大小
    cut_size = calculate_cut_size(max_state)
    print(f"  割的大小: {cut_size}")
    print(f"  理论最大割: 4")
    
    return result, params, loss

def calculate_cut_size(state_str):
    """
    计算给定状态的割大小
    
    Args:
        state_str: 状态字符串，如 "0101"
    
    Returns:
        cut_size: 被切割的边数
    """
    # 将状态字符串转换为列表
    state = [int(c) for c in state_str]
    
    # 定义图的边
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    
    # 计算被切割的边数
    cut_size = 0
    for i, j in edges:
        if state[i] != state[j]:
            cut_size += 1
    
    return cut_size

def run_layer_comparison():
    """
    比较不同层数的性能
    """
    print("\n" + "=" * 60)
    print("不同层数的性能比较")
    print("=" * 60)
    
    f = max_cut_problem()
    qaoa_solver = QAOA(f)
    
    layers = [1, 2, 3, 4]
    results = {}
    
    for layer in layers:
        print(f"\n运行 QAOA (层数: {layer})...")
        result, params, loss = qaoa_solver.run(layer=layer, optimizer='SLSQP')
        results[layer] = (result, params, loss)
        
        max_state = max(result, key=result.get)
        cut_size = calculate_cut_size(max_state)
        print(f"  最优割大小: {cut_size}/4")
        print(f"  损失值: {loss:.6f}")
    
    return results

def main():
    """
    主函数
    """
    # 运行基本 QAOA 示例
    result, params, loss = run_qaoa_example()
    
    # 运行层数比较
    results = run_layer_comparison()
    
    print("\n" + "=" * 60)
    print("QAOA 示例完成！")
    print("=" * 60)
    print("\n提示:")
    print("  1. 增加层数可以提升解的质量，但会增加电路深度")
    print("  2. SLSQP 优化器适合小规模问题")
    print("  3. 对于大规模问题，可以考虑使用 SPSA 无梯度优化器")
    print("  4. 实际应用中可能需要运行多次并选择最佳结果")

if __name__ == "__main__":
    main()