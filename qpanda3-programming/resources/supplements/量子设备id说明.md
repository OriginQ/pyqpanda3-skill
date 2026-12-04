---
tags: [量子设备, quantum_device, device_id, qpanda3_runtime_mcp, 后端, backend, 硬件, hardware, MCP, chip, backend_name]
summary: 本技能库文档中提及的量子设备名称（如 origin_wukong 等）仅为示例说明，实际可用的设备 ID 请查阅 qpanda3_runtime_mcp 的相关技能、工具、资源和说明 | Device names in documentation (e.g. origin_wukong) are examples only; check qpanda3_runtime_mcp for actual available device IDs
---

# 量子设备 ID 说明

本技能库文档中出现的所有量子设备名称（包括但不限于 `origin_wukong`、`origin_*/` 等芯片后端名称）**仅为示例**，用于展示 API 用法和编译流程。

**这些设备可能已不可访问、已下线或名称已变更。**

如需获取当前可用的真实量子设备 ID，请查阅 **qpanda3_runtime_mcp** 的相关技能、工具、资源和说明。

## 为什么这样设计

- 量子计算硬件迭代快，设备上线下线频繁
- 文档中的示例需保持通用性，不能绑定具体设备
- 通过 qpanda3_runtime_mcp 可获取最新的可用设备信息

## 相关资源

- `../api/transpilation/transpiler.md` — 转译器使用示例（含 backend 参数）
- `../fundamentals/11_transpilation.md` — 编译流程说明（含 origin_wukong 示例）
