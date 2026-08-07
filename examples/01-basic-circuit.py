"""
基础量子电路示例
演示 PyQPanda3 的基本使用方法
"""

from pyqpanda3.core import *

def create_bell_state():
    """
    创建 Bell 态电路
    |ψ⟩ = (|00⟩ + |11⟩) / √2
    """
    # 创建量子电路
    circuit = QCircuit(2)
    
    # 第一步：在第一个量子比特上应用 Hadamard 门
    # 创建叠加态：|0⟩ → (|0⟩ + |1⟩)/√2
    circuit << H(0)
    
    # 第二步：应用 CNOT 门
    # 创建纠缠态：(|0⟩ + |1⟩)|0⟩ / √2 → (|00⟩ + |11⟩)/√2
    circuit << CNOT(0, 1)
    
    return circuit

def run_bell_state_example():
    """
    运行 Bell 态示例
    """
    print("=" * 50)
    print("Bell 态示例")
    print("=" * 50)
    
    # 创建量子程序
    prog = QProg()
    
    # 添加 Bell 态电路
    bell_circuit = create_bell_state()
    prog.append(bell_circuit)
    
    # 添加测量
    prog.append(measure(0, 0))
    prog.append(measure(1, 1))
    
    # 打印电路
    print("\n量子电路:")
    print(prog)
    
    # 执行程序
    machine = CPUQVM()
    machine.run(prog, 1000)
    
    # 获取测量结果
    result = machine.result().get_counts()
    
    # 打印结果
    print("\n测量结果 (1000 次):")
    for state, count in sorted(result.items()):
        probability = count / sum(result.values())
        print(f"  |{state}>: {count} 次 ({probability*100:.2f}%)")
    
    print(f"\n理论预期:")
    print("  |00>: 500 次 (50.00%)")
    print("  |11>: 500 次 (50.00%)")
    print("  |01>: 0 次 (0.00%)")
    print("  |10>: 0 次 (0.00%)")
    
    return result

def create_ghz_state(num_qubits):
    """
    创建 GHZ (Greenberger-Horne-Zeilinger) 态
    |ψ⟩ = (|00...0⟩ + |11...1⟩) / √2
    """
    circuit = QCircuit(num_qubits)
    
    # 第一步：在第一个量子比特上应用 Hadamard 门
    circuit << H(0)
    
    # 第二步：创建纠缠链
    for i in range(num_qubits - 1):
        circuit << CNOT(i, i + 1)
    
    return circuit

def run_ghz_state_example():
    """
    运行 GHZ 态示例
    """
    print("\n" + "=" * 50)
    print("GHZ 态示例 (3 量子比特)")
    print("=" * 50)
    
    num_qubits = 3
    
    # 创建量子程序
    prog = QProg()
    
    # 添加 GHZ 态电路
    ghz_circuit = create_ghz_state(num_qubits)
    prog.append(ghz_circuit)
    
    # 添加测量
    for i in range(num_qubits):
        prog.append(measure(i, i))
    
    # 执行程序
    machine = CPUQVM()
    machine.run(prog, 1000)
    
    # 获取测量结果
    result = machine.result().get_counts()
    
    # 打印结果
    print("\n测量结果 (1000 次):")
    for state, count in sorted(result.items()):
        probability = count / sum(result.values())
        if probability > 0.01:  # 只显示概率 > 1% 的态
            print(f"  |{state}>: {count} 次 ({probability*100:.2f}%)")
    
    return result

def main():
    """
    主函数
    """
    # 运行 Bell 态示例
    run_bell_state_example()
    
    # 运行 GHZ 态示例
    run_ghz_state_example()
    
    print("\n" + "=" * 50)
    print("示例完成！")
    print("=" * 50)

if __name__ == "__main__":
    main()