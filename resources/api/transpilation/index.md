# transpilation 模块

`pyqpanda3.transpilation` 模块提供了线路转译（Transpilation）、拓扑生成和门分解工具。它将逻辑量子线路映射到物理硬件拓扑，优化门序列，并将高级操作分解为本机门集。

## 概述

转译是将抽象量子程序转换为可在特定量子设备上执行形式的过程。本模块提供三个核心功能：

- **拓扑生成** -- 创建描述量子芯片物理耦合图的连接图。
- **转译** -- 将虚拟量子比特映射到物理量子比特，插入 SWAP 门进行路由，将门转换为目标设备本机门集，并应用线路优化。
- **分解** -- 将复合量子操作（QProg、QCircuit 或酉矩阵）分解为目标基本门集。

典型的工作流程是先生成或获取芯片拓扑，然后构建 `Transpiler` 并调用 `transpile()` 生成兼容硬件的程序。`decompose()` 函数可以独立使用，将线路重写为特定门基集。

本模块还导出 `ChipBackend` 数据类，封装芯片拓扑、支持的门、时序信息和其他硬件属性，用于 `transpile()` 的后端重载；以及转译配置与结果类型 `TranspilationOptions`、`TranspilationExecutionConfig`、`TranspilationResult`，策略枚举 `LayoutMethod`、`OptimizationMethod`、`RoutingMethod`，和指标函数 `transpilation_metrics()`。

## 子主题

| 主题 | 描述 |
|-------|-------------|
| [Transpiler](transpiler.md) | `Transpiler` 类及其 `transpile()` 重载；`LayoutMethod`/`OptimizationMethod`/`RoutingMethod` 枚举、`TranspilationOptions`/`TranspilationExecutionConfig`/`TranspilationResult` 配置与结果、`transpilation_metrics()` 指标 |
| [拓扑](topology.md) | `generate_topology()` 函数，用于创建芯片连接图 |
| [分解](decompose.md) | `decompose()` 重载方法，用于 QProg、QCircuit 和矩阵分解 |
