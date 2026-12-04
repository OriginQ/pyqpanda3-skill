---
tags: [qcloud, 真机提交, QPU, 核心代码, 代码落盘, QCloudService, QCloudBackend]
summary: QCloud 真机任务的核心代码落盘、凭据、后端、线路和结果处理完整流程
---

# QCloud 真机提交与代码落盘

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`。示例使用两版共同支持的选项设置方式；真实云端执行需有效凭据。

## 使用条件

只有以下情况使用本流程：

- 用户明确指定 QCloud 或 qcloud SDK。
- 用户没有指定通道，但核心量子程序需要作为最终交付物落盘。

如果用户只要求本次真机执行结果，且未指定 QCloud，应默认使用 MCP。

## 核心代码的判定

以下属于需要落盘的核心代码：

- 量子线路定义。
- 后端选择和凭据读取逻辑。
- 真机提交入口。
- 任务状态与结果处理。
- 可被用户继续运行或修改的脚本或模块。

日志、JSON 结果、报告、缓存和仅为调用 MCP 而创建的临时脚本不属于核心代码。

## 安全模板

```python
import os

from pyqpanda3.core import H, QProg, measure
from pyqpanda3.qcloud import QCloudOptions, QCloudService


def create_program() -> QProg:
    prog = QProg()
    prog << H(0) << measure(0, 0)
    return prog


def main() -> None:
    api_key = os.environ.get("QPANDA_QCLOUD_API_KEY")
    backend_name = os.environ.get("QPANDA_QCLOUD_BACKEND")
    if not api_key or not backend_name:
        raise RuntimeError(
            "set QPANDA_QCLOUD_API_KEY and QPANDA_QCLOUD_BACKEND"
        )

    service = QCloudService(api_key=api_key)
    if not service.backends().get(backend_name, False):
        raise RuntimeError(f"backend unavailable: {backend_name}")

    backend = service.backend(backend_name)
    options = QCloudOptions()
    options.set_mapping(True)
    options.set_optimization(True)
    options.set_amend(True)

    job = backend.run(create_program(), shots=1000, options=options)
    result = job.result()
    print(job.job_id())
    print(result.get_counts())


if __name__ == "__main__":
    main()
```

## 落盘检查

- API key 只从环境变量读取。
- 后端名称来自用户选择或环境变量，不硬编码历史设备 ID。
- 真实 QPU 专用方法只作用于真实 QPU 后端。
- 测量和经典比特映射完整。
- 不在异常处理中打印凭据。
- MCP 或 QCloud 失败后，不要静默切换到另一通道。
- 提交失败时不自动重复创建真实硬件任务。
