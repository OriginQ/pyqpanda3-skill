# QPanda3 AI 量子编程技能库

QPanda3 AI 技能库是一套面向 AI 编码工具的 `pyqpanda3` 专业知识包。安装后，
你可以直接用自然语言描述量子编程任务，让 AI 帮助你生成、解释、调试和优化
基于 `pyqpanda3` 的量子程序。

技能库基于 QPanda3 文档和源码整理，覆盖从量子线路、模拟器、算法到真机任务的
主要开发流程，并包含版本兼容性、常见错误和最佳实践约束，减少 AI 生成旧版
`pyqpanda` 接口或不可用 API 的情况。

当前技能版本为 **1.3.0**，要求 **pyqpanda3 >= 0.5.0**。`GPUQVM.init_state`、
`random_qprog` 和随机线路 topology 重载等接口需要 pyqpanda3 0.5.1。

## 从 GitHub 获取

本文使用 `<OWNER>/<REPO>` 表示 GitHub 仓库路径，例如
`your-org/qpanda3-skill`。正式发布后，建议以 GitHub Release 中的固定版本资产作为
主要下载来源。

| Release 资产 | 用途 |
|--------------|------|
| `qpanda3-programming.zip` | 完整技能包，可解压到各类 AI 编码工具 |
| `prepare_qpanda3_ai_kits.py` | 一键安装脚本，可同时配置技能和 QPanda3 Runtime MCP |
| `SHA256SUMS` | 发布文件校验值，建议维护者在每次发布时生成并上传 |

Release 资产的稳定下载地址格式：

```text
https://github.com/<OWNER>/<REPO>/releases/latest/download/qpanda3-programming.zip
https://github.com/<OWNER>/<REPO>/releases/latest/download/prepare_qpanda3_ai_kits.py
https://github.com/<OWNER>/<REPO>/releases/latest/download/SHA256SUMS
```

下载并校验最新版本：

```bash
QPANDA3_GITHUB_REPO="OWNER/REPO"
QPANDA3_RELEASE_BASE="https://github.com/${QPANDA3_GITHUB_REPO}/releases/latest/download"

curl -fLO "${QPANDA3_RELEASE_BASE}/qpanda3-programming.zip"
curl -fLO "${QPANDA3_RELEASE_BASE}/prepare_qpanda3_ai_kits.py"
curl -fLO "${QPANDA3_RELEASE_BASE}/SHA256SUMS"
sha256sum -c SHA256SUMS
```

也可以克隆仓库后使用其中的最新开发版本：

```bash
QPANDA3_GITHUB_REPO="OWNER/REPO"
git clone "https://github.com/${QPANDA3_GITHUB_REPO}.git" qpanda3-skill
cd qpanda3-skill
```

生产环境优先使用带版本号的 Release，不建议直接依赖默认分支中的文件。

## 能力

| 能力 | 说明 |
|------|------|
| 量子线路构建 | 基础量子门、受控门、参数化线路、动态线路、测量、DAG、线路编码 |
| 模拟与执行 | CPUQVM、GPUQVM、MPS、单振幅、部分振幅、密度矩阵和 Stabilizer 等后端 |
| 量子算法 | QAOA、VQE、Grover、QSVM、QKmeans、QPCA、HHL，以及 Bell/GHZ 等基础算法 |
| 哈密顿量与变分线路 | Pauli/Hamiltonian、VQCircuit、参数优化、期望值与梯度计算 |
| 量子信息分析 | 态矢量、密度矩阵、量子通道、保真度、纠缠和距离度量 |
| 编译与转译 | 拓扑映射、门分解、保真度感知转译、OriginIR/QASM 转换 |
| 噪声与性能分析 | 噪声模型、量子信道、线路性能分析、可视化和资源评估 |
| 真机与量子云 | 通过 QPanda3 Runtime MCP 或 QCloud 查询后端、提交任务和读取结果 |
| 迁移与排障 | 从旧版 `pyqpanda` 迁移到 `pyqpanda3`，定位版本差异和常见 API 错误 |

## 使用场景

### 学习与理解量子编程

让 AI 结合可运行代码解释量子门、叠加、纠缠、测量和模拟器原理。例如：

> 用 pyqpanda3 解释 Bell 态如何制备，并给出带测量结果的完整示例。

### 开发与调试量子程序

描述任务目标、线路结构或报错信息，由 AI 生成代码、定位问题并给出修正建议。
例如：

> 下面的 pyqpanda3 程序运行结果不符合预期，请检查线路、测量映射和模拟器参数。

### 实现量子算法

快速搭建算法原型，并获取依赖、参数设置、结果分析和优化建议。例如：

> 使用 pyqpanda3 实现一个 4 量子比特 GHZ 态，并输出 1024 次采样的计数结果。

### 代码迁移与升级

将旧版 `pyqpanda` 代码迁移到 `pyqpanda3`，或根据版本差异修正 API。例如：

> 将这段 pyqpanda 代码迁移到 pyqpanda3 0.5.x，并说明不兼容的接口。

### 提交真机任务

在 AI 编码工具中配置 QPanda3 Runtime MCP 后，可以让 AI 查询可用设备和后端，
构建线路并提交到本源量子云真机执行。真机任务需要有效的 API Key 和对应服务权限。

## 工作原理

技能库以 `SKILL.md` 为入口，并附带 API 文档、算法教程、示例和补充说明。
AI 编码工具识别到 `pyqpanda3`、量子线路、量子算法或真机任务时，会加载相关内容，
再根据版本和任务类型生成代码。

技能库负责为 AI 提供知识；生成代码的本地执行仍需要安装 `pyqpanda3`。需要提交
真机任务时，还需要配置 QPanda3 Runtime MCP 或使用技能库中的 QCloud 能力。

## 使用方法

### 前置条件

- Python 3.11 或更高版本，用于执行生成的 Python 程序
- 一个支持 Skill 的 AI 编码工具，例如 Codex、Claude Code、OpenCode 或 Gemini CLI
- 使用一键脚本时还需要 [uv](https://docs.astral.sh/uv/)

安装 `pyqpanda3`：

```bash
python -m pip install -U "pyqpanda3>=0.5.0"
python -c "import pyqpanda3; print('pyqpanda3 ready')"
```

如需使用 `pyqpanda_alg` 提供的算法接口，可额外安装：

```bash
python -m pip install -U pyqpanda-alg
```

### 方式一：手动安装技能包

手动安装适合只需要技能知识、暂不需要 MCP 真机服务的用户。

1. 下载技能包。也可以直接使用仓库中的
   `generate_skill/release_skill/qpanda3-programming.zip`。

   ```bash
   QPANDA3_GITHUB_REPO="OWNER/REPO"
   curl -fL -o qpanda3-programming.zip \
     "https://github.com/${QPANDA3_GITHUB_REPO}/releases/latest/download/qpanda3-programming.zip"
   ```

   官方下载地址可作为备用来源：

   ```text
   https://show.originqc.com.cn/prod/qcloudai/qpanda3-skill_MCP/qpanda3-programming.zip
   ```

2. 解压到目标工具的技能目录。以 Codex 的用户级安装为例：

   ```bash
   mkdir -p ~/.codex/skills/qpanda3-programming
   unzip -q -o qpanda3-programming.zip \
     -d ~/.codex/skills/qpanda3-programming
   test -f ~/.codex/skills/qpanda3-programming/SKILL.md
   ```

3. 重启 AI 编码工具，然后直接提出量子编程需求。

其他工具的用户级技能目录：

| 工具 | 技能目录 |
|------|----------|
| Codex | `~/.codex/skills/` |
| Claude Code | `~/.claude/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| Gemini CLI | `~/.gemini/skills/` |
| CodeBuddy | `~/.codebuddy/skills/` |
| Cline | `~/.cline/skills/` |
| Codewhale | `~/.codewhale/skills/` |
| ZCode Agent | `~/.zcode/skills/` |

DeepSeek Harness（dsh）采用插件方式管理技能，建议使用下方的一键脚本安装。

### 方式二：使用 `prepare_qpanda3_ai_kits.py` 一键安装

一键脚本会同时安装脚本内置的技能库，并为目标工具配置 QPanda3 Runtime MCP。
这是需要真机能力的推荐方式。

在仓库根目录执行：

```bash
# 查看支持的 AI 编码工具
uv run user_helper_script/prepare_qpanda3_ai_kits.py list

# 为指定工具安装技能并配置 MCP（用户/全局级别）
export QPANDA3_API_KEY="YOUR_API_KEY"
uv run user_helper_script/prepare_qpanda3_ai_kits.py prepare codex -k "$QPANDA3_API_KEY"
```

将 `codex` 替换为 `list` 命令显示的其他工具名，例如 `claude`、`opencode`、
`gemini`、`codebuddy`、`cline`、`codewhale`、`zcode` 或 `dsh`。

也可以自动检测本机已安装的工具：

```bash
uv run user_helper_script/prepare_qpanda3_ai_kits.py prepare -k "$QPANDA3_API_KEY"
```

项目级安装：

```bash
uv run user_helper_script/prepare_qpanda3_ai_kits.py prepare codex \
  -k "$QPANDA3_API_KEY" -p
```

`-p` 以脚本所在目录作为项目根目录。如果希望配置其他项目，请先将脚本放到该
项目根目录再执行。Cline、Codewhale、ZCode Agent 和 dsh 目前仅支持用户级配置。

安装完成后重启 AI 编码工具。脚本的管理命令：

```bash
# 卸载指定工具的 MCP 配置和已安装技能
uv run user_helper_script/prepare_qpanda3_ai_kits.py uninstall codex

# 查看完整帮助
uv run user_helper_script/prepare_qpanda3_ai_kits.py help
```

脚本依赖由 `uv run` 根据 PEP 723 元数据自动安装。若需要自定义 MCP 地址或技能包
下载地址，可在脚本同级目录放置 JSON 配置文件，并通过 `-k config.json` 传入。
配置格式和更多示例见 [辅助脚本说明](user_helper_script/README.md)。

如果希望一键脚本直接从 GitHub Release 安装技能包，可在脚本同级目录创建
`github-config.json`，将 `skill_url` 指向 GitHub 上的 ZIP：

```json
{
  "mcp": {
    "qpanda3-runtime": {
      "url": "https://qcloud.originqc.com.cn/qpanda/runtime/mcp",
      "headers": {
        "X-Api-Key": "YOUR_API_KEY"
      }
    }
  },
  "skill_url": [
    "https://github.com/OWNER/REPO/releases/latest/download/qpanda3-programming.zip"
  ]
}
```

```bash
# 在保存脚本和 github-config.json 的目录执行
uv run ./prepare_qpanda3_ai_kits.py prepare codex -k github-config.json
```

配置文件会覆盖脚本内置的技能下载列表，因此只会安装 `skill_url` 中列出的技能包。
配置中含 API Key，请勿提交到 Git；更完整的配置说明见
[辅助脚本说明](user_helper_script/README.md)。

### 安装后如何使用

安装并重启工具后，无需记忆固定命令，直接描述目标即可。例如：

> 使用 QPanda3 技能，构建一个 3 量子比特 GHZ 态，在 CPUQVM 上运行 1000 shots，
> 输出测量计数并解释结果。

> 使用 QPanda3 技能，查询当前可用的真机后端，选择合适设备运行 Bell 态线路。

> 使用 QPanda3 技能，把这段 pyqpanda 代码迁移到 pyqpanda3，并运行验证。

AI 会按需加载技能库中的资源，生成代码、说明版本约束，并在需要时调用 MCP 工具。
真正的代码执行仍由你的 Python 环境完成。

## 常见问题

| 问题 | 处理方式 |
|------|----------|
| AI 没有调用技能 | 确认技能目录下存在 `SKILL.md`，然后重启 AI 编码工具 |
| `ModuleNotFoundError: pyqpanda3` | 在当前 Python 环境安装 `pyqpanda3>=0.5.0` |
| 真机任务无法提交 | 使用一键脚本配置 MCP，并确认 API Key 和账户权限有效 |
| 生成代码使用了旧接口 | 明确要求使用 `pyqpanda3`，并检查技能库版本 |
| 指定 API 版本不可用 | 核对技能文档中的版本标注，升级或调整 pyqpanda3 版本 |

## 维护者：GitHub 发布清单

每次发布建议创建 GitHub Release，并完成以下事项：

1. 上传 `generate_skill/release_skill/qpanda3-programming.zip`。
2. 上传 `user_helper_script/prepare_qpanda3_ai_kits.py`。
3. 为两个文件生成并上传 `SHA256SUMS`：

   ```bash
   sha256sum qpanda3-programming.zip prepare_qpanda3_ai_kits.py > SHA256SUMS
   ```

4. 在 Release 说明中标注技能版本、最低 pyqpanda3 版本和主要变更。
5. 将本文中的 `<OWNER>/<REPO>` 替换为实际 GitHub 仓库路径。
6. 如需让一键脚本默认从 GitHub 下载，维护者还需同步更新脚本中的
   `DEFAULT_SKILL_URLS`。

发布前至少验证以下内容：

```bash
python -m py_compile prepare_qpanda3_ai_kits.py
uv run prepare_qpanda3_ai_kits.py help
unzip -t qpanda3-programming.zip
```

## 相关文档

- [辅助脚本与 MCP 配置说明](user_helper_script/README.md)
- [QPanda3 技能库使用指南](doc/README_cn.md)
- [开发文档](DEVELOPMENT.md)
- [技能生成流水线](generate_skill/README.md)

## License

Apache License 2.0
