---
tags: [qcloud, QCloudService, QCloudBackend, QCloudOptions, ChipInfo, 云后端, 真机, QPU]
summary: QCloudService、QCloudBackend、QCloudOptions 和芯片标定元数据接口说明
---

# QCloudService

`QCloudService` 是连接 OriginQ 云后端的入口，`QCloudBackend` 负责提交任务，`QCloudOptions` 控制云端映射、优化和修正。

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`。0.5.1 新增 API key 域名解析和扩展 `QCloudOptions`，差异见 [版本差异](version-differences.md)。

## QCloudService

```python
# pyqpanda3 0.5.0
QCloudService(api_key: str, url: str = DEFAULT_URL)

# pyqpanda3 0.5.1
QCloudService(api_key: str)
QCloudService(api_key: str, url: str)
```

0.5.1 的单参数构造会尝试从新格式 API key 解码服务域名。旧格式 key 使用历史默认地址；显式 `url` 覆盖 key 中编码的地址，适用于测试或私有部署。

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
import os

service = QCloudService(os.environ["QPANDA_QCLOUD_API_KEY"])
backend_name = os.environ["QPANDA_QCLOUD_BACKEND"]
if not service.backends().get(backend_name, False):
    raise RuntimeError(f"backend unavailable: {backend_name}")

blocks = service.best_qubit_blocks(
    backend_name,
    qubit_num=2,
    label=1,
    qubit_block_num=2,
)

print(blocks.chip_id)
print(blocks.qubit_blocks)
print(blocks.size())
print(blocks.block(0))
print(blocks[0])
print(len(blocks))
```

输出中的芯片 ID 和物理比特块由云服务实时返回，不应写死。

## QCloudBackend

`QCloudBackend` 表示一个已选定的云后端。

```python
QCloudBackend(backend_name: str)
```

### 常用调用形式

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

还可使用以下调用形式：

- `run(prog, qubits=[...])`
- `run(prog, amplitudes=[...])`
- `run(prog, amplitude="0101")`
- `run_quantum_state_tomography(prog, shots, options=QCloudOptions())`

不同后端的 `run` 行为：

| 后端 | `run(prog, shots)` | `options=QCloudOptions()` | `model=QCloudNoiseModel()` | `model=noise` |
|---|---|---|---|---|
| 真实 QPU | 支持，无噪任务 | 支持 | 支持，但仍为无噪任务 | 抛 `RuntimeError`，不提交 |
| `full_amplitude` | 支持，无噪模拟 | 抛 `RuntimeError` | 支持，无噪模拟 | 支持带噪模拟 |
| `partial_amplitude` / `single_amplitude` | 抛 `RuntimeError` | 抛 `RuntimeError` | 抛 `RuntimeError` | 抛 `RuntimeError` |

其中 `noise` 是带单、双量子比特噪声参数的 `QCloudNoiseModel`。真实 QPU 不能应用该云噪声模型；`full_amplitude` 是支持带噪云模拟的后端。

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

`expval_pauli_operator(...)` 也支持相同的调用形式。

## QCloudOptions

`QCloudOptions` 配置云端执行策略。

| 版本 | 构造能力 |
|---|---|
| `0.5.0` | 仅无参构造，再调用 setter |
| `0.5.1` | 无参构造；支持全部字段的关键字构造 |

0.5.1 默认值为：`amend_flag=1`、`use_cz_pattern=False`、`mapping=True`、`optimization=True`、`point_label=1`、`is_prob_counts=True`、`specified_block=[]`。

```python
options = QCloudOptions(
    amend_flag=1,
    use_cz_pattern=False,
    mapping=True,
    optimization=True,
    point_label=1,
    is_prob_counts=True,
    specified_block=[],
)
```

| 方法 | 说明 |
|------|------|
| `is_mapping()` / `set_mapping(bool)` | 读取或设置量子比特映射。 |
| `is_optimization()` / `set_optimization(bool)` | 读取或设置线路优化。 |
| `is_amend()` / `set_amend(bool)` | 读取是否启用修正；布尔 setter 分别映射 flag `1` / `0`。 |
| `amend_flag()` / `set_amend_flag(int)` | 0.5.1：读取或设置修正模式 `0`、`1`、`3`。 |
| `use_cz_pattern()` / `set_use_cz_pattern(bool)` | 0.5.1：读取或设置串扰噪声抑制。 |
| `is_prob_counts()` / `set_is_prob_counts(bool)` | 读取或设置概率计数。 |
| `point_label()` / `set_point_label(int)` | 读取或设置真实芯片任务测点标签。 |
| `specified_block()` / `set_specified_block(list[int])` | 读取或设置指定物理比特块。 |
| `has_custom_option(key)` / `set_custom_option(key, value)` / `get_custom_option(key)` | 操作服务端自定义选项。 |
| `get_custom_options()` | 返回全部自定义选项。 |

如果手动指定物理比特块，应先检查 `ChipInfo.available_qubits()` 和 `ChipInfo.get_chip_topology()`。不要假设示例中的比特索引在当前芯片上可用。

`set_amend(True)` 只产生 flag `1`。需要 0.5.1 的本地实时修正（flag `3`）时，必须调用 `set_amend_flag(3)` 或使用关键字构造。`is_amend()` 不能区分 flag `1` 和 `3`。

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

实例通常由 `ChipInfo` 的相关属性返回。所有取值均为云端标定快照，设备重新标定后可能变化。

### 方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `get_qubit_id` | `get_qubit_id() -> str` | 量子比特 ID |
| `get_readout_fidelity` | `get_readout_fidelity() -> float` | 读出保真度 |
| `get_single_gate_fidelity` | `get_single_gate_fidelity() -> float` | 单比特门保真度 |
| `get_frequency` | `get_frequency() -> float` | 共振频率（单位：Hz） |
| `get_t1` | `get_t1() -> float` | T1 弛豫时间（单位：微秒） |
| `get_t2` | `get_t2() -> float` | T2 相干时间（单位：微秒） |

### 示例（需真实 QPU 和有效凭据）

```python
# 承接 backend = service.backend(backend_name) 后执行。
# chip_info() 仅对真实 QPU 可用；云模拟器会抛出 RuntimeError。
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

实例通常由 `ChipInfo` 的相关属性返回，也可使用 `(qubit1, qubit2, fidelity)` 直接构造。取值同样来自云端标定快照，可能随设备重新标定变化。

### 方法

| 方法 | 签名 | 说明 |
|------|------|------|
| `get_qubits` | `get_qubits() -> list[int]` | 构成该交互边的两个物理比特索引 |
| `get_fidelity` | `get_fidelity() -> float` | 双比特门保真度 |

### 示例（需真实 QPU 和有效凭据）

```python
# 承接 backend = service.backend(backend_name) 后执行。
# chip_info() 仅对真实 QPU 可用；云模拟器会抛出 RuntimeError。
chip_info = backend.chip_info()

for edge in chip_info.double_qubits_info():
    qubits = edge.get_qubits()
    print(f"edge {qubits[0]}-{qubits[1]} fidelity={edge.get_fidelity():.3f}")
```

输出形态：每条交互边一行，形如 `edge 0-1 fidelity=0.975`。

## 真实 QPU 提交示例

```python
import os

from pyqpanda3.core import CZ, H, QProg, measure
from pyqpanda3.qcloud import QCloudOptions, QCloudService

service = QCloudService(os.environ["QPANDA_QCLOUD_API_KEY"])
backend_name = os.environ["QPANDA_QCLOUD_BACKEND"]

available_backends = service.backends()
if not available_backends.get(backend_name, False):
    raise RuntimeError(f"backend unavailable: {backend_name}")

backend = service.backend(backend_name)
chip_info = backend.chip_info()
available_qubits = chip_info.available_qubits()
if len(available_qubits) < 2:
    raise RuntimeError("at least two physical qubits are required")

prog = QProg()
prog << H(0) << CZ(0, 1) << measure(0, 0) << measure(1, 1)

options = QCloudOptions()
options.set_mapping(True)
options.set_optimization(True)
options.set_amend(True)

job = backend.run(prog, shots=1000, options=options)
result = job.result()
print(job.job_id())
print(result.get_counts())
```

示例输出形态：

```text
<cloud-job-id>
{'00': 501, '11': 499}
```

计数和任务 ID 均会变化。真实硬件结果可能受读出误差、队列和云端修正策略影响。

## 说明

- `chip_info().get_chip_backend()` 是从云端标定数据进入本地 transpiler API 的显式路径。返回的 `ChipBackend` 同时携带拓扑、保真度、补偿角和时序数据，可继续用于 `transpile()`、`to_instruction(is_scheduling=True)` 与时序可视化。
- `QCloudService.best_qubit_blocks(chip_id, qubit_num, label=1, qubit_block_num=1)` 和 `QCloudBackend.best_qubit_blocks(qubit_num, label=1, qubit_block_num=1)` 在 0.5.0/0.5.1 中可用。
- `QProg.to_instruction()` 的导出参数仍为 `offset=`；`offset=` 与 `qubit_offset=` 的重命名规则属于 `instruction_to_qprog()`，不要混淆两个接口。

## 另见

- [QCloudJob](job.md)
- [QCloudResult](result.md)
- [云服务基础](../../fundamentals/00_index.md)
