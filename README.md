# PyQPanda3 量子编程技能包（AI Skill）

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

面向 AI 编程助手的 **PyQPanda3 量子编程技能包**。为 Claude Code、Cursor、Cline 等 AI 助手提供专家级量子编程指导：现代 pyqpanda3 语法、16+ 量子算法（QAOA、Grover、VQE、QSVM 等）、API 文档导航与旧版迁移支持。

## 特性

- 🧠 **专家级指导**：AI 助手加载本技能后，可给出符合 pyqpanda3 现代语法的量子代码
- 📚 **渐进式文档**：11 大 API 模块 + 量子基础理论 + 算法模板，按需加载
- 🔄 **迁移支持**：PyQPanda 旧版代码 → pyqpanda3 的完整迁移指南
- 🔌 **多平台部署**：一键安装至 Claude Code / Cursor / VS Code / Continue.dev 等主流平台
- ☁️ **云端支持**：本源量子云（QCloud）真机与模拟器接入指南

## 安装

### 获取仓库（首次使用）

```bash
git clone https://github.com/OriginQ/pyqpanda3-skill.git
cd pyqpanda3-skill
```

### 1. 安装依赖

```bash
pip install pyqpanda3 pyqpanda_alg numpy scipy scikit-learn
```

### 2. 部署技能

```bash
# 交互模式（提示选择平台）
./install.sh

# 指定平台（最小模式 ~50KB：SKILL.md + CLAUDE.md + resources/）
./install.sh --claude      # 或 --cursor / --vscode / --continue

# 完整安装（含示例 ~200KB）
./install.sh --claude full
```

## 快速开始

```python
from pyqpanda3.core import *

def example_circuit():
    # 创建 3 量子比特程序
    prog = QProg(3)
    circuit = QCircuit()

    # 构建线路
    circuit << H(0)
    circuit << CNOT(0, 1)

    # 追加线路与测量
    prog.append(circuit)
    prog.append(measure([0, 1, 2], [0, 1, 2]))

    # 运行
    machine = CPUQVM()
    machine.run(prog, 1000)
    return machine.result().get_counts()
```

更多示例见 `examples/`（基础线路、QAOA、Grover、云服务）。

## 支持平台

| 平台 | 安装参数 |
|------|---------|
| Claude Code | `--claude` |
| Cursor IDE | `--cursor` |
| VS Code (Copilot/Cline) | `--vscode` |
| Continue.dev | `--continue` |
| OpenCode / 通用 LLM | 手动复制 |

## 文档导航

| 内容 | 位置 |
|------|------|
| Skill 使用流程 | `SKILL.md` |
| AI 助手指南 | `CLAUDE.md` |
| API 参考导航 | `resources/api_reference.md` |
| 算法模板（QAOA/Grover/VQE/…） | `resources/algo_templates.md` |
| 量子基础理论 | `resources/fundamentals/` |
| 旧版迁移指南 | `resources/migration_guide.md` |
| 最佳实践与反模式 | `resources/best_practices.md` |

## 贡献

欢迎提交 Issue 与 Pull Request，请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## License

[Apache License 2.0](LICENSE)

© 本源量子 Origin Quantum
