#!/usr/bin/env python3
"""15-precision.py — pyqpanda3 0.5.0 精度/能力/状态查询示例

适用版本：pyqpanda3 >= 0.5.0（GPUQVM.init_state 需 0.5.1，本示例不调用）

演示：
  - 模拟器 precision（float32 / float64；Stabilizer 为 exact）
  - simulator_capabilities() 能力查询（available 语义见补充说明）
  - core.simd 诊断子模块
  - CPUQVM.init_state / current_state（current_state 只镜像 init_state）
  - DensityMatrixSimulator.density_matrix_native（原生精度）
  - MPSQVM 截断统计 stats()
  - SingleAmplitudeQVM 统计 stats() 与 numpy 标量返回
  - PartialAmplitudeQVM 二进制基态串入参 + ndarray 返回
  - 原生 RESET
"""

import numpy as np

import pyqpanda3
from pyqpanda3 import core


def check_version():
    print(f"pyqpanda3 {pyqpanda3.__version__}")
    parts = tuple(int(x) for x in pyqpanda3.__version__.split(".")[:3])
    if parts < (0, 5, 0):
        print("SKIPPED：本示例需要 pyqpanda3 >= 0.5.0")
        return False
    return True


def demo_precision():
    print("\n[precision]")
    q32 = core.CPUQVM(precision="float32")
    q64 = core.CPUQVM()  # 默认 float64
    print("  CPUQVM(float32):", q32.precision, tuple(q32.supported_precisions))
    print("  CPUQVM(default):", q64.precision)
    st = core.Stabilizer()
    print("  Stabilizer:", st.precision, tuple(st.supported_precisions))


def demo_capabilities():
    print("\n[simulator_capabilities]")
    for cap in core.simulator_capabilities():
        print(f"  {cap.name:<26} available={cap.available} "
              f"default={cap.default_precision} "
              f"supported={tuple(cap.supported_precisions)} "
              f"simd_domain={cap.simd_domain}")


def demo_simd():
    print("\n[core.simd]")
    snap = core.simd.capabilities()
    print("  architecture:", snap.architecture, "active:", snap.active_backend)
    print("  available:", tuple(snap.available_backends))
    print("  compiled :", tuple(snap.compiled_backends))


def demo_current_state():
    print("\n[CPUQVM.init_state / current_state]")
    q = core.CPUQVM(precision="float32")
    q.init_state([1 / np.sqrt(2), 0, 0, 1 / np.sqrt(2)])
    st = q.current_state()
    print("  current_state dtype:", st.dtype, "shape:", st.shape)
    assert st.dtype == np.complex64
    prog = core.QProg() << core.H(0) << core.CNOT(0, 1) << core.measure([0, 1], [0, 1])
    q.run(prog, 200)
    print("  counts:", q.result().get_counts())


def demo_dm_native():
    print("\n[DensityMatrixSimulator.density_matrix_native]")
    dm = core.DensityMatrixSimulator(precision="float32")
    dm.run(core.QProg() << core.H(0) << core.CNOT(0, 1))
    native = np.asarray(dm.density_matrix_native())
    full = np.asarray(dm.density_matrix())
    print("  native dtype:", native.dtype, "| density_matrix dtype:", full.dtype)
    assert native.dtype == np.complex64 and full.dtype == np.complex128


def demo_mps_stats():
    print("\n[MPSQVM.stats]")
    mps = core.MPSQVM(precision="float64")
    prog = core.QProg() << core.H(0) << core.CNOT(0, 1) << core.measure([0, 1], [0, 1])
    mps.run(prog, 100)
    s = mps.stats()
    print("  discarded_weight:", s.discarded_weight,
          "| max_bond_dimension_seen:", s.max_bond_dimension_seen)
    print("  current_state dtype:", np.asarray(mps.current_state()).dtype)


def demo_single_amplitude():
    print("\n[SingleAmplitudeQVM.stats]")
    sa = core.SingleAmplitudeQVM()
    sa.run(core.QProg() << core.H(0) << core.CNOT(0, 1))
    amp = sa.pmeasure_bin_index("00")
    s = sa.stats()
    print("  amp(00):", amp, "| return type:", type(amp).__name__)
    print("  stats:", s.cache_hit_count, s.cache_miss_count, s.peak_workspace_bytes)


def demo_partial_amplitude():
    print("\n[PartialAmplitudeQVM.get_state_vector]")
    pa = core.PartialAmplitudeQVM()
    pa.run(core.QProg() << core.H(0) << core.CNOT(0, 1))
    amps = pa.get_state_vector(["00", "11"])  # 0.5.0 起：二进制基态串
    print("  amps:", amps, "| dtype:", amps.dtype, "| type:", type(amps).__name__)
    assert isinstance(amps, np.ndarray)


def demo_reset():
    print("\n[RESET]")
    prog = core.QProg() << core.X(0) << core.RESET(0) << core.measure(0, 0)
    q = core.CPUQVM()
    q.run(prog, 200)
    counts = q.result().get_counts()
    print("  RESET counts:", counts, "| GateType.RESET:", core.GateType.RESET)
    assert counts.get("0", 0) == 200


def main():
    print("[pyqpanda3 0.5.0 precision & capabilities]")
    if not check_version():
        return
    demo_precision()
    demo_capabilities()
    demo_simd()
    demo_current_state()
    demo_dm_native()
    demo_mps_stats()
    demo_single_amplitude()
    demo_partial_amplitude()
    demo_reset()
    print("\n15-precision.py PASSED")
    print("注：GPUQVM.init_state 为 0.5.1 新增，本示例（0.5.0 基线）不调用。")


if __name__ == "__main__":
    main()
