---
tags: [qcloud, 云服务基础, cloud_fundamentals, 认证, backend, 云任务, QPU]
summary: qcloud 独立知识域的基础文档索引，覆盖认证、后端选择、任务生命周期和结果处理
---

# qcloud 基础知识

本目录只收录 QCloud SDK 专属基础，不重复通用量子门、量子态和本地模拟器知识。

| 文档 | 内容 |
|---|---|
| [认证与后端选择](01_authentication_and_backends.md) | API key、实时后端发现、云模拟器与真实 QPU 区分 |
| [云任务生命周期与结果](02_job_lifecycle_and_results.md) | 提交、状态、等待结果、计数和排障字段 |

## 加载规则

- qcloud 版先按任务需要加载 `resources/fundamentals/` 中的通用基础。
- 只有涉及云认证、云后端、云任务或芯片元数据时，才加载本目录。
- 基础版不包含本目录，不应生成伪造的 qcloud API。
- 真机执行走 MCP 还是 QCloud 由技能根目录的 `VARIANT_GUIDE.md` 决定。

> **适用版本**：`pyqpanda3 0.5.0` / `0.5.1`。版本差异见 [qcloud API 版本差异](../api/qcloud/version-differences.md)。
