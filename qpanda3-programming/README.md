# QPanda3 Quantum Programming Skill

AI skill package for quantum programming using pyqpanda3. Designed for AI assistants to provide expert guidance for quantum algorithm development.

## Version Compatibility | 版本兼容

本技能库要求 **pyqpanda3 >= 0.5.0**。兼容基线（最低/最高 pyqpanda3 版本）以 **Release History** 为准；个别仅在更新版本中加入的接口（如 `GPUQVM.init_state`、`random_qprog` 和随机线路 topology 重载需要 0.5.1），会在对应文档中单独标注版本号。

### Release History

| 技能库版本 | 最低 pyqpanda3 | 最高 pyqpanda3（破坏性变更上界） |
|---|---|---|
| 1.3.0 | 0.5.0 | — |
| 1.2.0 | 0.5.0 | — |
| 1.1.0 | 0.4.0 | 0.4.1（0.5.0 起出现变更，请升级 1.2.0） |
| 1.0.1 | 0.3.4 | 0.3.5（0.4.0 起出现变更，请升级 1.1.0） |

> 维护说明：每次发布在本表追加一行（新版本在上）；上界列在出现破坏性变更前保持"—"。

## Dependencies | 依赖

- **必需**：`pyqpanda3 >= 0.5.0`（`pip install pyqpanda3`）；
- **可选**：`pyqpanda-alg`（导入名 `pyqpanda_alg`；PyPI 规范名 `pyqpanda-alg`，`pip install pyqpanda-alg` 与 `pip install pyqpanda_alg` 等价）——仅在调用 `pyqpanda_alg` 算法接口（QAOA / VQE / QSVM 等）时需要；
- **MCP 客户端可选依赖**：`requests`——仅使用 `mcp_client/` 的 MCP HTTP 客户端时需要（`pip install requests`）；
- **示例常用可选依赖**：`numpy`、`scipy`、`scikit-learn`。

> 安装需可访问 PyPI 或已配置镜像；如需算法库，建议先验证 `python -c "import pyqpanda_alg"`。

## Contents

- `SKILL.md` - Core skill definition
- `CLAUDE.md` - AI assistant guide
- `VARIANT_GUIDE.md` - MCP/QCloud real-hardware routing; MCP is the default
- `examples/` - Runnable Python example scripts
- `search.py` - Keyword search CLI (results written to a UTF-8 file; stdout is a single ASCII control line)
- `mcp_client/` - MCP Streamable HTTP client (Python API only, no CLI; pass results through the `skill_channel` file channel) and a config example
- `skill_channel.py` - File-channel helper (channel/1): UTF-8 result files + ASCII control lines, atomic writes and read/write protection
- `resources/` - Reference documentation
  - `api/` - Module API documentation
  - `fundamentals/` - Quantum computing fundamentals
  - `algorithms/` - Algorithm implementation guides
  - `supplements/` - Topic supplements (0.4.x–0.5.x APIs, constraints, hardware guidance; 0.5.0 precision/capabilities in `0.5.0-精度与能力.md`)
  - `algo_templates.md` - Algorithm implementation templates
  - `api_reference.md` - API navigation index
  - `best_practices.md` - Best practices guide
  - `migration_guide.md` - PyQPanda to pyqpanda3 migration
  - `validation_checklist.md` - Code validation checklist
- `resources_qcloud/` - Optional QCloud extension for pyqpanda3 0.5.0/0.5.1 (not loaded by default; runtime-verified on 0.5.1)
  - `api/qcloud/` - QCloud service, backend, job, result and noise APIs
  - `fundamentals/` - Authentication, backend discovery and cloud-job lifecycle
  - `supplements/` - Real-QPU submission, core-code persistence and troubleshooting

## Running Examples

```bash
python examples/01-core-basics.py
python examples/02-simulators.py
python examples/03-noise.py
python examples/04-dynamic-circuits.py
python examples/05-encode.py
python examples/06-dag.py
python examples/07-hamiltonian.py
python examples/08-vqcircuit.py
python examples/09-quantum-info.py
python examples/10-transpilation.py
python examples/11-compiler.py
python examples/12-visualization.py
python examples/13-profiling.py
python examples/14-utils.py
python examples/15-precision.py
```

## License

Apache License 2.0
