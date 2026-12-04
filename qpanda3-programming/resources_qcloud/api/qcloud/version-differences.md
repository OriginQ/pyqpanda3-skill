---
tags: [qcloud, pyqpanda3, 0.5.0, 0.5.1, version_differences, compatibility, migration]
summary: pyqpanda3 qcloud 0.5.0 与 0.5.1 的构造、API key 域名、QCloudOptions、任务失败和结果转换差异
---

# qcloud 0.5.0 / 0.5.1 版本差异

## 总览

| 能力 | pyqpanda3 0.5.0 | pyqpanda3 0.5.1 |
|---|---|---|
| `QCloudService(api_key)` | 使用历史默认 URL | 从新格式 API key 解码服务域名；旧 key 回退默认 URL |
| `QCloudService(api_key, url)` | 第二参数有默认值 | 显式 URL 参数覆盖 API key 中编码的域名 |
| `QCloudOptions()` | 无参构造 | 支持完整关键字参数构造 |
| 修正模式 | `is_amend()` / `set_amend(bool)` | 新增 `amend_flag()` / `set_amend_flag(int)`，支持 `0`、`1`、`3` |
| 串扰噪声抑制 | 不支持公开选项 | 新增 `use_cz_pattern()` / `set_use_cz_pattern(bool)` |
| 自定义选项读取 | 读取非整数类型的自定义选项不可靠 | `get_custom_option(key)` 返回原存储类型 |
| `QCloudJob.result()` 待执行状态 | 反复查询直到 FINISHED/FAILED | 只对 WAITING/QUEUING/COMPUTING 继续查询 |
| 失败任务解析 | 基础错误字段解析 | 更完整地读取 `errInfo`、`message`、`errCode` |
| 未知 `taskState` | 依赖静态枚举转换 | 明确映射为 `FAILED` 并给出错误信息 |
| 结果进制读取 | 前一次 Binary/Hex 读取可能影响后一次返回的键 | 每次读取均返回所请求的进制，互不影响 |

## `QCloudService`

0.5.0：

```python
QCloudService(api_key, url=DEFAULT_URL)
```

0.5.1：

```python
QCloudService(api_key)
QCloudService(api_key, url)
```

0.5.1 的单参数形式支持新格式 API key：

1. 前 4 个十六进制字符表示服务 URL 字节长度。
2. 后续字符编码一个 `http://` 或 `https://` 服务根地址。
3. 旧格式或不含有效域名的 key 使用历史默认服务地址。
4. 显式传入 `url` 时，显式 URL 覆盖 key 中的域名。

需要兼容 0.5.0 和 0.5.1 时，应继续从环境变量取得 API key，并按部署需要显式传入 URL。

## `QCloudOptions`

0.5.0 只能无参构造，然后逐项调用 setter。

0.5.1 支持下述关键字构造：

```python
from pyqpanda3.qcloud import QCloudOptions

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

`amend_flag` 语义：

| 值 | 含义 |
|---|---|
| `0` | 关闭结果修正 |
| `1` | 全局采样修正 |
| `3` | 本地实时修正 |

`set_amend(False)` 等价于 flag `0`，`set_amend(True)` 等价于 flag `1`。`is_amend()` 只回答是否非零，`amend_flag() == 3` 仍会返回 `True`，因此需要区分三种模式时必须读取 `amend_flag()`。

非法 flag 会抛出 `ValueError`，只允许 `0`、`1`、`3`。

## 任务失败与结果

0.5.1 中，失败任务应通过结果状态处理：

```python
from pyqpanda3.qcloud import JobStatus

result = job.result()
if result.job_status() == JobStatus.FAILED:
    print(result.error_message())
```

不要仅依赖捕获 `RuntimeError` 判断任务失败。网络、参数、认证等调用错误仍可能是异常；服务端任务失败则可能返回 `JobStatus.FAILED` 的 `QCloudResult`。

0.5.1 对缺失或非法 `success`、`obj`、`taskState` 的响应更稳妥地转为失败结果，并优先保留服务端可用的错误详情。

## 结果进制

0.5.1 中，同一结果对象可按需交替读取 Binary 和 Hex：

```python
hex_probs = result.get_probs(DataBase.Hex)
binary_probs = result.get_probs(DataBase.Binary)
hex_again = result.get_probs(DataBase.Hex)
```

在 0.5.1 中，`hex_probs == hex_again`，且 `binary_probs` 的键不受前一次 Hex 调用影响。0.5.0 在同一个结果对象上先后读取不同进制时，后一次返回的键可能受前一次调用影响；需要兼容 0.5.0 时，为不同格式使用独立结果对象，或在同一个结果对象上只读取一种进制。

## `QCloudNoiseModel`

`pyqpanda3 0.5.0` 与 `0.5.1` 均支持：

```python
QCloudNoiseModel(
    model=NOISE_MODEL.DEPOLARIZING_KRAUS_OPERATOR,
    single_p=[0.001],
    double_p=[0.01],
)
```

旧 0.4.x “仅位置参数”的说明不适用于 0.5.x。需要兼容更早版本时可继续使用位置参数。
