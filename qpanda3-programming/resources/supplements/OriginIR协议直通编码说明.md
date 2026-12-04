---
tags: [comm_protocol_encode_originir_string, comm_protocol_encode_originir_file, OriginIR, 协议编码, 通信协议, CommProtocolConfig, 协议, utils, 编码协议]
summary: 说明 pyqpanda3 0.4.0 新增的 OriginIR 直通协议编码函数 comm_protocol_encode_originir_string / comm_protocol_encode_originir_file 的用法 | Usage of the direct OriginIR protocol encoders comm_protocol_encode_originir_string / comm_protocol_encode_originir_file added in pyqpanda3 0.4.0
---

# OriginIR 协议直通编码说明

## 核心规则

1. **直通入口（0.4.0 新增）**：已持有 OriginIR 文本/文件时，用 `comm_protocol_encode_originir_string` / `comm_protocol_encode_originir_file` 直接编码为通信协议二进制流，无需先转 `QProg`。
2. **失败抛 `RuntimeError`**：OriginIR 无法解析、包含协议编码器不支持的节点、文件无法打开时抛出。
3. **与既有接口的关系**：`comm_protocol_encode([prog], config)` 仍要求先构造 `QProg`；直通函数内部完成同样的编码。

## 接口签名

```
comm_protocol_encode_originir_string(
    originir: str,
    config: CommProtocolConfig = CommProtocolConfig(),
) -> bytes

comm_protocol_encode_originir_file(
    file_path: str,
    config: CommProtocolConfig = CommProtocolConfig(),
) -> bytes
```

| 参数 | 类型 | 说明 |
|------|------|------|
| `originir` | `str` | OriginIR 程序文本 |
| `file_path` | `str` | OriginIR 文件路径 |
| `config` | `CommProtocolConfig` | 要嵌入的执行配置（shots 等） |

## 完整示例

```python
from pyqpanda3.utils import (
    CommProtocolConfig,
    comm_protocol_encode_originir_string,
    comm_protocol_encode_originir_file,
)

originir = "QINIT 1\nCREG 1\nH q[0]\nMEASURE q[0],c[0]\n"

config = CommProtocolConfig()
config.shots = 2048

payload = comm_protocol_encode_originir_string(originir, config)
print(type(payload).__name__, len(payload) > 0)
```

## CommProtocolConfig 使用约束（0.4.1 实测）

`CommProtocolConfig` **只支持无参构造，不接收任何关键字参数**——传 kwargs（如 `CommProtocolConfig(shots=2000)`）抛 `TypeError: __init__(): incompatible constructor arguments`。配置项一律通过**属性赋值**修改（`open_mapping`、`open_error_mitigation`、`optimization_level`、`circuits_num`、`shots`）：

```python
from pyqpanda3.utils import CommProtocolConfig

config = CommProtocolConfig()   # ✅ 仅默认构造
config.shots = 2048             # ✅ 属性赋值
# config = CommProtocolConfig(shots=2048)  # ❌ TypeError
```

## 常见错误

❌ **错误：把 OriginIR 文本传给 comm_protocol_encode**
```python
# payload = comm_protocol_encode(originir_text)  # 该函数只接受 QProg 列表
```

✅ **正确：文本用 originir_string 变体**
```python
payload = comm_protocol_encode_originir_string(originir)
```

❌ **错误：传入非 OriginIR 文本时期待返回空 bytes**
```python
# payload = comm_protocol_encode_originir_string("THIS IS NOT ORIGINIR")  # RuntimeError: Invalid OriginIR qubit operand
# payload = comm_protocol_encode_originir_string("")                      # RuntimeError: Constructed a empty QProg object.
```

> 注意：0.4.1 实测，缺 CREG/MEASURE 的程序文本（如 `"QINIT 1\nH q[0]\n"`）**可被接受并正常编码**，是否补充测量由业务决定。

✅ **正确：传入合法完整的 OriginIR 文本，用 try/except 捕获 RuntimeError**
```python
try:
    payload = comm_protocol_encode_originir_string(originir)
except RuntimeError as e:
    print("encode failed:", e)
```
