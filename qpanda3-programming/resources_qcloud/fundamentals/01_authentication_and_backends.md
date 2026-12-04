---
tags: [qcloud, authentication, api_key, backends, QCloudService, QCloudBackend, QPU, cloud_simulator]
summary: QCloud 认证、后端发现、模拟器与真实 QPU 区分及安全后端选择规则
---

# 认证与后端选择

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`。0.5.1 支持从新格式 API key 解码服务域名；真实云端调用需有效凭据。

## 凭据

API key 必须来自运行环境，不得硬编码、写日志或写入结果文件：

```python
import os

from pyqpanda3.qcloud import QCloudService

api_key = os.environ.get("QPANDA_QCLOUD_API_KEY")
if not api_key:
    raise RuntimeError("QPANDA_QCLOUD_API_KEY is not configured")

service = QCloudService(api_key=api_key)
```

不要把真实 key 放进提示词、示例代码、异常信息或版本控制。需要排障时只记录“凭据缺失”或“认证失败”，不记录凭据内容。

### 0.5.0 / 0.5.1 服务地址

0.5.0 的 `QCloudService(api_key)` 使用历史默认云地址。0.5.1 会尝试从新格式 API key 解码域名：

```python
service = QCloudService(api_key)  # 0.5.1: key 域名优先，旧 key 回退默认 URL
service = QCloudService(api_key, cloud_url)  # 显式 URL 覆盖 key 中的域名
```

兼容 0.5.0 时，若目标服务不是历史默认地址，应显式传入 URL。不要把私有部署 URL 和真实 API key 一起写入公开文档。

## 实时发现后端

```python
backends = service.backends()
for name, available in sorted(backends.items()):
    print(name, available)
```

`backends()` 返回后端名称到可用状态的映射。设备名称、容量、在线状态和模拟器列表都可能变化，因此：

- 不根据历史文档硬编码设备 ID。
- 不把示例名称当成当前在线设备。
- 选中名称后仍检查对应值是否为 `True`。
- 打开后端的记录名称必须与用户确认的实时结果一致。

## 模拟器与真实 QPU

| 目标 | 判断方式 | 可用能力 |
|---|---|---|
| 云模拟器 | 实时后端列表中的模拟器后端 | `run()`、结果解析；`QCloudNoiseModel` 主要支持 `full_amplitude` |
| 真实 QPU | 用户明确要求真机且实时后端可用 | `run()`、任务状态、芯片标定、拓扑、布局和硬件执行 |

`QCloudBackend.chip_info()` 与 `chip_backend()` 只适用于真实 QPU。对云模拟器调用会抛出 `RuntimeError: This function is only for real QPU backend.`。

## 真实 QPU 预检

```python
backend_name = os.environ.get("QPANDA_QCLOUD_BACKEND")
if not backend_name:
    raise RuntimeError("QPANDA_QCLOUD_BACKEND is not configured")
if not service.backends().get(backend_name, False):
    raise RuntimeError(f"backend unavailable: {backend_name}")

backend = service.backend(backend_name)
chip_info = backend.chip_info()
available_qubits = chip_info.available_qubits()
basic_gates = chip_info.get_basic_gates()
topology = chip_info.get_chip_topology()
```

执行前至少检查：

1. 后端当前可用。
2. 所需逻辑比特数不超过可用资源。
3. 原生门集能够表达目标线路。
4. 物理耦合和测量映射满足线路要求。
5. 线路包含测量，且经典比特映射正确。
6. 用户明确接受这是真实硬件任务及其排队和噪声成本。

## 与 MCP 的边界

- MCP 是默认真机执行通道，工具名和参数从运行时发现。
- QCloud 是用户显式选择或核心代码需要落盘时的直连 SDK 通道。
- 两条通道不能在同一任务中静默交叉或自动降级。
