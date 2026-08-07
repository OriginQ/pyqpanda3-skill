"""
本源量子云服务示例
演示如何使用 QCloudService 连接和使用量子云服务
"""

# 注意：运行此示例需要有效的 API 密钥
# 从 https://account.originqc.com.cn/ 获取 API 密钥

from pyqpanda3.qcloud import QCloudService, JobStatus
from pyqpanda3.core import QCircuit, QProg, H, CNOT, measure
import time

def sync_job_example(api_key):
    """
    同步方式提交任务示例
    """
    print("=" * 60)
    print("同步任务提交示例")
    print("=" * 60)
    
    # 初始化云服务
    print(f"\n初始化云服务...")
    service = QCloudService(api_key=api_key)
    backend = service.backend("full_amplitude")
    print(f"  后端: full_amplitude (全振幅模拟器)")
    
    # 创建量子程序
    print(f"\n创建量子程序...")
    circuit = QCircuit(2)
    circuit << H(0) << CNOT(0, 1)
    
    prog = QProg()
    prog.append(circuit)
    prog.append(measure(0, 0)) << measure(1, 1)
    
    # 同步方式提交任务
    print(f"\n提交任务（同步方式）...")
    print(f"  测量次数: 1000")
    job = backend.run(prog, 1000)
    print(f"  任务 ID: {job.job_id()}")
    
    # 获取结果（阻塞等待）
    print(f"\n等待结果...")
    result = job.result()
    probs = result.get_probs()
    
    # 打印结果
    print(f"\n测量结果:")
    for state, prob in sorted(probs.items()):
        print(f"  |{state}>: {prob:.4f}")
    
    return result

def async_job_example(api_key):
    """
    异步方式提交任务示例
    """
    print("\n" + "=" * 60)
    print("异步任务提交示例")
    print("=" * 60)
    
    # 初始化云服务
    print(f"\n初始化云服务...")
    service = QCloudService(api_key=api_key)
    backend = service.backend("full_amplitude")
    
    # 创建量子程序
    print(f"\n创建量子程序...")
    circuit = QCircuit(3)
    circuit << H(0) << H(1) << H(2)
    
    prog = QProg()
    prog.append(circuit)
    for i in range(3):
        prog.append(measure(i, i))
    
    # 异步方式提交任务
    print(f"\n提交任务（异步方式）...")
    print(f"  测量次数: 1000")
    job = backend.run(prog, 1000)
    job_id = job.job_id()
    print(f"  任务 ID: {job_id}")
    
    # 查询任务状态
    print(f"\n查询任务状态...")
    max_wait = 60  # 最多等待 60 秒
    elapsed = 0
    
    while elapsed < max_wait:
        status = job.status()
        status_name = {
            JobStatus.WAITING: "等待中",
            JobStatus.COMPUTING: "计算中",
            JobStatus.FINISHED: "已完成",
            JobStatus.FAILED: "失败",
            JobStatus.QUEUING: "排队中",
        }.get(status, f"未知({status})")
        
        print(f"  状态: {status_name} ({elapsed}s)")
        
        if status == JobStatus.FINISHED:
            print(f"\n任务完成！")
            break
        elif status == JobStatus.FAILED:
            print(f"\n任务失败！")
            return None
        
        time.sleep(5)
        elapsed += 5
    
    # 获取结果
    if job.status() == JobStatus.FINISHED:
        result = job.result()
        probs = result.get_probs()
        
        print(f"\n测量结果:")
        for state, prob in sorted(probs.items()):
            if prob > 0.01:
                print(f"  |{state}>: {prob:.4f}")
        
        return result
    
    return None

def batch_job_example(api_key):
    """
    批量任务提交示例
    """
    print("\n" + "=" * 60)
    print("批量任务提交示例")
    print("=" * 60)
    
    # 初始化云服务
    print(f"\n初始化云服务...")
    service = QCloudService(api_key=api_key)
    backend = service.backend("full_amplitude")
    
    # 创建多个量子程序
    print(f"\n创建 2 个量子程序...")
    
    # 程序 1：Bell 态
    prog1 = QProg()
    circuit1 = QCircuit(2)
    circuit1 << H(0) << CNOT(0, 1)
    prog1.append(circuit1)
    prog1.append(measure(0, 0)) << measure(1, 1)
    
    # 程序 2：GHZ 态
    prog2 = QProg()
    circuit2 = QCircuit(3)
    circuit2 << H(0)
    circuit2 << CNOT(0, 1)
    circuit2 << CNOT(1, 2)
    prog2.append(circuit2)
    for i in range(3):
        prog2.append(measure(i, i))
    
    print(f"  程序 1: Bell 态 (2 量子比特)")
    print(f"  程序 2: GHZ 态 (3 量子比特)")
    
    # 批量提交任务
    print(f"\n批量提交任务...")
    print(f"  测量次数: 1000")
    job = backend.run([prog1, prog2], 1000)
    print(f"  任务 ID: {job.job_id()}")
    
    # 获取结果
    print(f"\n等待结果...")
    result = job.result()
    probs_list = result.get_probs_list()
    
    # 打印结果
    print(f"\n程序 1 结果 (Bell 态):")
    for state, prob in sorted(probs_list[0].items()):
        if prob > 0.01:
            print(f"  |{state}>: {prob:.4f}")
    
    print(f"\n程序 2 结果 (GHZ 态):")
    for state, prob in sorted(probs_list[1].items()):
        if prob > 0.01:
            print(f"  |{state}>: {prob:.4f}")
    
    return probs_list

def query_chip_info(api_key):
    """
    查询芯片信息示例
    """
    print("\n" + "=" * 60)
    print("芯片信息查询示例")
    print("=" * 60)
    
    # 初始化云服务
    print(f"\n初始化云服务...")
    service = QCloudService(api_key=api_key)
    backend = service.backend("full_amplitude")
    
    # 查询芯片信息
    print(f"\n查询芯片信息...")
    chip_info = backend.chip_info()
    
    # 单量子比特信息
    print(f"\n单量子比特信息:")
    single_qubit_info_list = chip_info.single_qubit_info()
    for qubit_info in single_qubit_info_list:
        qubit_id = qubit_info.get_qubits()
        single_gate_fidelity = qubit_info.get_fidelity()
        readout_fidelity = qubit_info.get_readout_fidelity()
        frequency = qubit_info.get_frequency()
        print(f"  量子比特 {qubit_id}:")
        print(f"    单门保真度: {single_gate_fidelity:.4f}")
        print(f"    读出保真度: {readout_fidelity:.4f}")
        print(f"    频率: {frequency} Hz")
    
    # 双量子比特信息
    print(f"\n双量子比特信息:")
    double_qubits_info_list = chip_info.double_qubits_info()
    for double_qubits in double_qubits_info_list:
        qubits = double_qubits.get_qubits()
        fidelity = double_qubits.get_fidelity()
        print(f"  量子比特对 {qubits}: 保真度 {fidelity:.4f}")
    
    # 拓扑结构
    print(f"\n芯片拓扑:")
    topo = chip_info.get_chip_topology()
    print(f"  拓扑结构: {topo}")

def query_backends(api_key):
    """
    查询所有可用后端
    """
    print("\n" + "=" * 60)
    print("可用后端查询")
    print("=" * 60)
    
    # 初始化云服务
    print(f"\n初始化云服务...")
    service = QCloudService(api_key=api_key)
    
    # 查询所有后端
    print(f"\n查询所有可用后端...")
    backends = service.backends()
    
    print(f"\n可用后端:")
    for backend_name in backends:
        print(f"  - {backend_name}")
    
    print(f"\n后端说明:")
    print(f"  full_amplitude: 全振幅模拟器 (33 量子比特)")
    print(f"  single_amplitude: 单振幅模拟器 (200 量子比特)")
    print(f"  partial_amplitude: 部分振幅模拟器 (64 量子比特)")
    print(f"  origin_wukong: 本源 Wukong 物理量子芯片 (72 量子比特)")

def main():
    """
    主函数
    """
    # 注意：请替换为您的真实 API 密钥
    api_key = "your_api_key_here"
    
    print("=" * 60)
    print("本源量子云服务示例")
    print("=" * 60)
    print(f"\n重要提示:")
    print(f"  1. 需要从 https://account.originqc.com.cn/ 获取 API 密钥")
    print(f"  2. 请将 'your_api_key_here' 替换为您的真实 API 密钥")
    print(f"  3. 单次任务最大数量为 200")
    
    # 检查 API 密钥
    if api_key == "your_api_key_here":
        print(f"\n错误: 请先设置有效的 API 密钥！")
        return
    
    try:
        # 查询可用后端
        query_backends(api_key)
        
        # 同步任务示例
        sync_job_example(api_key)
        
        # 异步任务示例
        async_job_example(api_key)
        
        # 批量任务示例
        batch_job_example(api_key)
        
        # 查询芯片信息
        query_chip_info(api_key)
        
        print("\n" + "=" * 60)
        print("云服务示例完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n错误: {e}")
        print(f"\n提示:")
        print(f"  1. 检查 API 密钥是否正确")
        print(f"  2. 检查网络连接")
        print(f"  3. 确认账户有足够的计算资源")

if __name__ == "__main__":
    main()