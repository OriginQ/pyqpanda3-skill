# QCloudService

`QCloudService` 是连接 OriginQ 云后端的入口。

## QCloudService

```python
QCloudService(api_key: str, url: str = "http://pyqanda-admin.qpanda.cn")  # 注：默认端点为 SDK 内置值，可通过 url 参数覆盖
```

### 方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `setup_logging` | `setup_logging(output: LogOutput = LogOutput.CONSOLE, file_path: str = "") -> None` | 配置客户端日志。 |
| `backends` | `backends() -> dict[str, bool]` | 列出后端名称及可用性。 |
| `best_qubit_blocks` | `best_qubit_blocks(chip_id: str, qubit_num: int, label: int = 1, qubit_block_num: int = 1) -> BestQubitBlocks` | 查询芯片的最优比特块。 |
| `backend` | `backend(backend_name: str) -> QCloudBackend` | 按名称打开一个后端。 |

## BestQubitBlocks

`BestQubitBlocks` 存储云端最优比特块查询结果。返回的块按质量排序，可直接用于 `QCloudOptions.set_specified_block(...)`。

| 属性 / 方法 | 类型 | 说明 |
|------|------|------|
| `chip_id` | `str` | 查询所用的芯片标识。 |
| `qubit_num` | `int` | 每个块请求的量子比特数。 |
| `label` | `int` | 块选择的优化标签。 |
| `qubit_block_num` | `int` | 请求的块数量。 |
| `qubit_blocks` | `list[list[int]]` | 选出的比特块，每个块是一组物理比特索引。 |
| `size()` | `int` | 选中的块数量（等价于 `len(blocks)`）。 |
| `empty()` | `bool` | 是否未选出任何块。 |
| `block(index: int)` | `list[int]` | 按索引获取一个块。越界抛出 `IndexError`。 |

`BestQubitBlocks` 支持 `__getitem__` / `__len__` / `__repr__`。

```python
from pyqpanda3.qcloud import QCloudService

service = QCloudService("your_api_key")
blocks = service.best_qubit_blocks("WK_C180_2", qubit_num=2, label=1, qubit_block_num=2)

print(blocks.chip_id)        # "WK_C180_2"
print(blocks.qubit_blocks)   # [[59, 69], [99, 108]]
print(blocks.size())         # 2
print(blocks.block(0))       # [59, 69]
print(blocks[0])             # [59, 69]  (通过 __getitem__)
print(len(blocks))           # 2         (通过 __len__)
```

## QCloudBackend

`QCloudBackend` 表示一个已选定的云后端。

```python
QCloudBackend(backend_name: str)
```

### 常用执行重载

```python
run(
    prog: QProg,
    shots: int,
    model: QCloudNoiseModel = QCloudNoiseModel(),
    batch_id: str = "",
    task_form: int = 4,
) -> QCloudJob
```

```python
run(
    prog: QProg,
    shots: int,
    options: QCloudOptions,
    enable_binary_encoding: bool = False,
    batch_id: str = "",
    task_form: int = 4,
) -> QCloudJob
```

```python
run(
    progs: list[QProg],
    shots: int,
    options: QCloudOptions,
    enable_binary_encoding: bool = False,
    batch_id: str = "",
    task_form: int = 4,
) -> QCloudJob
```

源码还支持这些额外形式：

- `run(prog, qubits=[...])`
- `run(prog, amplitudes=[...])`
- `run(prog, amplitude="0101")`
- `run_quantum_state_tomography(prog, shots, options=QCloudOptions())`

### run_instruction

```python
run_instruction(
    instruction: str | list[str],
    shots: int,
    options: QCloudOptions,
    batch_id: str = "",
    task_form: int = 4,
) -> QCloudJob
```

直接提交指令 JSON，而不是发送 `QProg`。

### 芯片与布局辅助接口

| 方法 | 签名 | 说明 |
|------|------|------|
| `chip_info` | `chip_info() -> ChipInfo` | 原始芯片元数据。 |
| `chip_backend` | `chip_backend(qubits: list[int] = []) -> ChipBackend` | `chip_info().get_chip_backend()` 的便捷包装。 |
| `best_qubit_blocks` | `best_qubit_blocks(qubit_num: int, label: int = 1, qubit_block_num: int = 1) -> BestQubitBlocks` | 查询此后端的最优比特块。 |
| `name` | `name() -> str` | 后端名称。 |

!!! note "真实 QPU 限制"

    `chip_info()` 和 `chip_backend()` 只适用于真实 QPU 后端。对 `full_amplitude`、`partial_amplitude`、`single_amplitude` 等云模拟器调用会抛出 `RuntimeError: This function is only for real QPU backend.`

### 期望值接口

```python
expval_hamiltonian(
    prog: QProg,
    hamiltonian: Hamiltonian,
    shots: int = 1000,
    noise_model: QCloudNoiseModel = QCloudNoiseModel(),
) -> float
```

```python
expval_hamiltonian(
    prog: QProg,
    hamiltonian: Hamiltonian,
    options: QCloudOptions,
) -> float
```

`expval_pauli_operator(...)` 也有对应的等价重载。

## ChipInfo

`ChipInfo` 提供硬件标定数据，并且可以直接物化成 `ChipBackend`。

| 方法 | 说明 |
|------|------|
| `qubits_num()` | 量子比特总数。 |
| `chip_id()` | 芯片标识。 |
| `available_qubits()` | 当前可用的物理量子比特。 |
| `high_frequency_qubits()` | 高频量子比特列表。 |
| `single_qubit_info()` | 单比特读出与相干信息。 |
| `double_qubits_info()` | 双比特保真度信息。 |
| `get_basic_gates()` | 原生门集。 |
| `get_compensate_angle_map()` | CZ 补偿角映射。 |
| `get_double_gate_timing()` | 双比特门时序值。 |
| `get_single_gate_timing()` | 单比特门时序值。 |
| `get_chip_topology(qubits=[])` | 耦合图。 |
| `get_chip_backend(qubits=[])` | 构造带有时序、拓扑和保真度映射的 `ChipBackend`。 |

## SingleQubitInfo

单个物理量子比特的标定与硬件元数据。实例通常由 `ChipInfo.single_qubit_info()` 返回（返回 `list[SingleQubitInfo]`，芯片上每个量子比特一项），汇总云端报告的比特标识、读出保真度、单比特门保真度、共振频率与相干时间。

该类为 pybind11 绑定类，实例通常由 `ChipInfo` 的相关属性返回。所有取值均为云端标定快照，设备重新标定后可能变化。

### 方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `get_qubit_id` | `get_qubit_id() -> str` | 量子比特 ID |
| `get_readout_fidelity` | `get_readout_fidelity() -> float` | 读出保真度 |
| `get_single_gate_fidelity` | `get_single_gate_fidelity() -> float` | 单比特门保真度 |
| `get_frequency` | `get_frequency() -> float` | 共振频率（单位：Hz） |
| `get_t1` | `get_t1() -> float` | T1 弛豫时间（单位：微秒） |
| `get_t2` | `get_t2() -> float` | T2 相干时间（单位：微秒） |

### 示例（需真机）

```python
# 需要有效 API key 与真实 QPU 后端：chip_info() 仅对真实 QPU 可用，
# 云模拟器会抛 RuntimeError。无法在本地无凭据环境构造，归入真机验证清单。
chip_info = backend.chip_info()

for info in chip_info.single_qubit_info():
    print(
        info.get_qubit_id(),
        f"readout={info.get_readout_fidelity():.3f}",
        f"gate={info.get_single_gate_fidelity():.3f}",
        f"freq={info.get_frequency():.2e}Hz",
        f"T1={info.get_t1():.0f}us T2={info.get_t2():.0f}us",
    )
```

输出形态：芯片上每个量子比特一行，形如 `0 readout=0.973 gate=0.999 freq=5.22e9Hz T1=34us T2=19us`。

## DoubleQubitsInfo

相连物理量子比特对的标定元数据。实例通常由 `ChipInfo.double_qubits_info()` 返回（返回 `list[DoubleQubitsInfo]`，每个双比特交互边一项），记录两比特交互边及其报告的门保真度。用于在选择量子比特或运行转译前检查芯片连通性。

该类为 pybind11 绑定类，实例通常由 `ChipInfo` 的相关属性返回，亦可用 `(qubit1, qubit2, fidelity)` 直接构造。取值同样来自云端标定快照，可能随设备重新标定变化。

### 方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `get_qubits` | `get_qubits() -> list[int]` | 构成该交互边的两个物理比特索引 |
| `get_fidelity` | `get_fidelity() -> float` | 双比特门保真度 |

### 示例（需真机）

```python
# 需要有效 API key 与真实 QPU 后端：chip_info() 仅对真实 QPU 可用，
# 云模拟器会抛 RuntimeError。无法在本地无凭据环境构造，归入真机验证清单。
chip_info = backend.chip_info()

for edge in chip_info.double_qubits_info():
    qubits = edge.get_qubits()
    print(f"edge {qubits[0]}-{qubits[1]} fidelity={edge.get_fidelity():.3f}")
```

输出形态：每条交互边一行，形如 `edge 0-1 fidelity=0.975`。

## 示例

```python
import os

from pyqpanda3.core import CZ, H, QProg, measure
from pyqpanda3.qcloud import QCloudOptions, QCloudService
from pyqpanda3.transpilation import Transpiler, decompose
from pyqpanda3.visualization import draw_time_scheduling

service = QCloudService(os.environ["QPANDA_QCLOUD_API_KEY"])
backend = service.backend(os.environ.get("QPANDA_QCLOUD_BACKEND", "WK_C180_2"))

chip_info = backend.chip_info()
chip_backend = backend.chip_backend([0, 10])

prog = QProg()
prog << H(0) << CZ(0, 1) << measure(0, 0) << measure(1, 1)

decomposed = decompose(prog, ["U3", "CZ"])
transpiled = Transpiler().transpile(decomposed, chip_backend, {}, 2, "fidelity")
instruction = transpiled.to_instruction(
    chip_backend,
    offset=1,
    is_scheduling=True,
    compensate_pulse=False,
)
figures = draw_time_scheduling(instruction, backend=chip_backend, output="plotly")

options = QCloudOptions()
options.set_mapping(False)
options.set_optimization(False)
options.set_amend(False)
options.set_specified_block([0, 10])

job = backend.run_instruction([instruction], 1000, options)
print(chip_backend.basic_gates)
print(chip_backend.single_gate_timing, chip_backend.double_gate_timing)
print(type(figures).__name__)
print(job.job_id())
```

示例输出形态：

```text
['RPhi', 'CZ']
25 40
Figure
JOB_ID
```

## 说明

- `chip_info().get_chip_backend()` 是从云端标定数据进入本地 transpiler API 的显式路径。返回的 `ChipBackend` 同时携带拓扑、保真度、补偿角和时序数据，可继续用于 `transpile()`、`to_instruction(is_scheduling=True)` 与时序可视化。
- `options=None` / 默认 QPU 选项这类 `run()` 便捷重载属于当前 0.4.0 源码绑定中整理出的 QCloud 工作流。
- pyqpanda3 0.4.0 源码中，`QCloudOptions()` 默认 `mapping=True`、`optimization=True`、`amend=True`、`prob_counts=True`、`point_label=1`、`specified_block=[]`。
- `QCloudService.best_qubit_blocks(chip_id, qubit_num, label=1, qubit_block_num=1)` 和 `QCloudBackend.best_qubit_blocks(qubit_num, label=1, qubit_block_num=1)` 都在 0.4.0 源码中暴露。如需手动固定物理比特，请使用 `QCloudOptions.set_specified_block([...])`，并先检查 `ChipInfo.available_qubits()` 与 `ChipInfo.get_chip_topology()`。

## 另见

- [QCloudJob](job.md)
- [QCloudResult](result.md)
- [Transpiler API](../transpilation/transpiler.md)
