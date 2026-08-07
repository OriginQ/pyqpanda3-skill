#!/bin/bash
# install.sh - Optimized installation script for PyQPanda3 Quantum Programming Skill
# Version: 2.0 - Lightweight deployment

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_NAME="pyqpanda3"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Essential files for deployment (minimal footprint)
ESSENTIAL_FILES=(
    "SKILL.md"
    "CLAUDE.md"
    "resources"
)

# Optional files (for full installation)
OPTIONAL_FILES=(
    "examples"
    "README.md"
    "LICENSE"
)

# Files to ALWAYS exclude
EXCLUDE_PATTERNS=(
    ".git"
    ".fuse_hidden*"
    "*.log"
    "plan.md"
    "DEPLOYMENT.md"
    "install.sh"
    ".claude"
    "__pycache__"
    "*.pyc"
    ".DS_Store"
    "Thumbs.db"
)

echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  PyQPanda3 Quantum Programming Skill - Installer v2.0${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
echo ""

# Check for rsync dependency (required for file synchronization)
if ! command -v rsync >/dev/null 2>&1; then
    echo -e "${RED}错误：未找到 rsync 命令。${NC}"
    echo "install.sh 依赖 rsync 同步技能文件。"
    echo "Windows Git Bash 用户请安装（任选其一）："
    echo "  1. MSYS2：pacman -S rsync"
    echo "  2. Git for Windows：安装 cwRsync 或将 rsync.exe 放入 PATH"
    echo "  3. 或手动复制 SKILL.md、CLAUDE.md、resources/ 到目标技能目录"
    exit 1
fi

# Create exclude args for rsync
build_exclude_args() {
    EXCLUDE_ARGS=""
    for pattern in "${EXCLUDE_PATTERNS[@]}"; do
        EXCLUDE_ARGS="$EXCLUDE_ARGS --exclude=$pattern"
    done
    echo "$EXCLUDE_ARGS"
}

# Calculate size of deployment
calc_deploy_size() {
    local target="$1"
    if command -v du &> /dev/null; then
        du -sh "$target" 2>/dev/null | cut -f1
    else
        echo "unknown"
    fi
}

# Detect installed platforms
detect_platforms() {
    PLATFORMS=()

    if [ -d "$HOME/.claude" ]; then
        PLATFORMS+=("claude-code")
    fi

    if [ -d ".cursor" ] || command -v cursor &> /dev/null || [ -d "$HOME/.cursor" ]; then
        PLATFORMS+=("cursor")
    fi

    if command -v code &> /dev/null || [ -d ".vscode" ]; then
        PLATFORMS+=("vscode")
    fi

    if [ -d ".continue" ] || [ -d "$HOME/.continue" ]; then
        PLATFORMS+=("continue")
    fi

    if [ ${#PLATFORMS[@]} -eq 0 ]; then
        echo -e "${YELLOW}No AI coding platforms detected.${NC}"
    else
        echo -e "${GREEN}Detected platforms:${NC} ${PLATFORMS[*]}"
    fi
}

# Install for Claude Code (minimal)
install_claude_code() {
    local mode="${1:-minimal}"
    echo -e "\n${BLUE}📦 Installing for Claude Code ($mode mode)...${NC}"

    local TARGET_DIR="$HOME/.claude/skills/$SKILL_NAME"

    # Create directories
    mkdir -p "$HOME/.claude/skills"
    mkdir -p "$HOME/.claude/commands"

    # Remove existing installation
    rm -rf "$TARGET_DIR"

    # Build exclude arguments
    local EXCLUDE_ARGS=$(build_exclude_args)

    if [ "$mode" = "full" ]; then
        # Full installation with examples
        rsync -av --delete $EXCLUDE_ARGS "$SCRIPT_DIR/" "$TARGET_DIR/"
    else
        # Minimal installation - only essential files
        mkdir -p "$TARGET_DIR/resources"

        # Copy essential files only
        for file in "${ESSENTIAL_FILES[@]}"; do
            if [ -e "$SCRIPT_DIR/$file" ]; then
                cp -r "$SCRIPT_DIR/$file" "$TARGET_DIR/"
            fi
        done

        # Copy resources with exclusions
        if [ -d "$SCRIPT_DIR/resources" ]; then
            rsync -av $EXCLUDE_ARGS "$SCRIPT_DIR/resources/" "$TARGET_DIR/resources/"
        fi
    fi

    # Create command shortcuts (always create)
    cat > "$HOME/.claude/commands/quantum-help.md" << 'CMD_EOF'
---
description: Show PyQPanda3 quantum programming help and examples
---

Use the pyqpanda3 skill to help with this quantum computing task. Show available algorithms, gates, and provide working code examples using PyQPanda3 syntax.
CMD_EOF

    cat > "$HOME/.claude/commands/quantum-new.md" << 'CMD_EOF'
---
description: Create a new quantum circuit with PyQPanda3
---

Create a quantum circuit using PyQPanda3 with the following requirements: {{input}}. Use modern PyQPanda3 syntax (from pyqpanda3.core import *) and include measurement and execution code.
CMD_EOF

    local SIZE=$(calc_deploy_size "$TARGET_DIR")
    echo -e "${GREEN}✅ Claude Code installed:${NC} $TARGET_DIR"
    echo -e "   Size: $SIZE"
    echo -e "   Commands: quantum-help, quantum-new"
}

# Install for Cursor (creates local files)
install_cursor() {
    local mode="${1:-minimal}"
    echo -e "\n${BLUE}📦 Installing for Cursor ($mode mode)...${NC}"

    mkdir -p ".cursor/skills"

    local TARGET_DIR=".cursor/skills/$SKILL_NAME"
    local EXCLUDE_ARGS=$(build_exclude_args)

    rm -rf "$TARGET_DIR"

    if [ "$mode" = "full" ]; then
        rsync -av --delete $EXCLUDE_ARGS "$SCRIPT_DIR/" "$TARGET_DIR/"
    else
        mkdir -p "$TARGET_DIR/resources"

        for file in "${ESSENTIAL_FILES[@]}"; do
            if [ -e "$SCRIPT_DIR/$file" ]; then
                cp -r "$SCRIPT_DIR/$file" "$TARGET_DIR/"
            fi
        done

        if [ -d "$SCRIPT_DIR/resources" ]; then
            rsync -av $EXCLUDE_ARGS "$SCRIPT_DIR/resources/" "$TARGET_DIR/resources/"
        fi
    fi

    # Create .cursorrules (small, always create)
    cat > ".cursorrules" << 'CURSOR_EOF'
# Cursor AI Rules for Quantum Programming with PyQPanda3

## Framework: PyQPanda3
Always use PyQPanda3 for quantum programming. Import from `pyqpanda3.core`.

## Correct Pattern
```python
from pyqpanda3.core import *

machine = CPUQVM()
prog = QProg(3)
circuit << H(0) << CNOT(0, 1)
prog.append(circuit)
machine.run(prog, 1000)
result = machine.result().get_counts()
```

## Legacy Patterns (NEVER USE)
- `init_quantum_machine()`, `qAlloc()`, `PMeasure()`, `finalize_quantum_machine()`

## Reference
See .cursor/skills/pyqpanda3/SKILL.md for complete documentation.
CURSOR_EOF

    local SIZE=$(calc_deploy_size "$TARGET_DIR")
    echo -e "${GREEN}✅ Cursor installed:${NC} $TARGET_DIR"
    echo -e "   Size: $SIZE"
}

# Install for VS Code
install_vscode() {
    local mode="${1:-minimal}"
    echo -e "\n${BLUE}📦 Installing for VS Code ($mode mode)...${NC}"

    mkdir -p ".github"

    # Copilot instructions (small file, always create)
    cat > ".github/copilot-instructions.md" << 'COPILOT_EOF'
# GitHub Copilot Instructions for Quantum Programming

## Framework: PyQPanda3
Always use PyQPanda3 for quantum programming tasks.

## Correct Pattern
```python
from pyqpanda3.core import *

machine = CPUQVM()
prog = QProg(2)
circuit << H(0) << CNOT(0, 1)
prog.append(circuit)
prog.append(measure([0, 1], [0, 1]))
machine.run(prog, 1000)
result = machine.result().get_counts()
```

## Avoid Legacy Patterns
Never use: `init_quantum_machine()`, `qAlloc()`, `PMeasure()`, `finalize_quantum_machine()`

## Common Gates
H, X, Y, Z, RX, RY, RZ, CNOT, CZ, SWAP
COPILOT_EOF

    # Cline rules
    cat > ".clinerules" << 'CLINE_EOF'
# Cline AI Rules for Quantum Programming
## Framework: PyQPanda3
- Import from `pyqpanda3.core`
- Use integer qubit indices
- No init/finalize needed
CLINE_EOF

    echo -e "${GREEN}✅ VS Code installed:${NC}"
    echo -e "   Files: .github/copilot-instructions.md, .clinerules"
}

# Install for Continue
install_continue() {
    echo -e "\n${BLUE}📦 Installing for Continue.dev...${NC}"

    mkdir -p ".continue"

    # Only copy resources (smaller subset)
    if [ -d "$SCRIPT_DIR/resources" ]; then
        mkdir -p ".continue/quantum_docs"
        local EXCLUDE_ARGS=$(build_exclude_args)
        rsync -av $EXCLUDE_ARGS --exclude='*.py' "$SCRIPT_DIR/resources/" ".continue/quantum_docs/"
    fi

    local SIZE=$(calc_deploy_size ".continue/quantum_docs")
    echo -e "${GREEN}✅ Continue.dev installed:${NC} .continue/quantum_docs"
    echo -e "   Size: $SIZE"
}

# Show usage
show_usage() {
    echo ""
    echo "Usage: $0 [OPTION] [MODE]"
    echo ""
    echo "Options:"
    echo "  --all          Install for all detected platforms"
    echo "  --claude       Install for Claude Code"
    echo "  --cursor       Install for Cursor IDE"
    echo "  --vscode       Install for VS Code (Copilot/Cline)"
    echo "  --continue     Install for Continue.dev"
    echo "  --help         Show this help message"
    echo ""
    echo "Modes:"
    echo "  minimal        Essential files only (default) - ~50KB"
    echo "  full           Include examples and docs - ~200KB"
    echo ""
    echo "Examples:"
    echo "  $0 --claude              # Minimal install for Claude Code"
    echo "  $0 --claude full         # Full install with examples"
    echo "  $0 --all                 # Minimal install for all platforms"
    echo "  $0 --all full            # Full install for all platforms"
}

# Main
main() {
    detect_platforms

    # Parse arguments
    local PLATFORM=""
    local MODE="minimal"

    for arg in "$@"; do
        case "$arg" in
            --all) PLATFORM="all" ;;
            --claude) PLATFORM="claude" ;;
            --cursor) PLATFORM="cursor" ;;
            --vscode) PLATFORM="vscode" ;;
            --continue) PLATFORM="continue" ;;
            --help|-h) show_usage; exit 0 ;;
            full) MODE="full" ;;
            minimal) MODE="minimal" ;;
        esac
    done

    # Interactive mode if no platform specified
    if [ -z "$PLATFORM" ]; then
        echo ""
        echo -e "${BLUE}Select installation:${NC}"
        echo "  1) Claude Code (minimal)"
        echo "  2) Claude Code (full)"
        echo "  3) Cursor IDE (minimal)"
        echo "  4) VS Code/Copilot"
        echo "  5) Continue.dev"
        echo "  6) All detected platforms (minimal)"
        echo "  7) All detected platforms (full)"
        echo ""
        if [ ! -t 0 ]; then
            echo -e "${YELLOW}非交互终端：请使用 --claude / --all 等命令行参数安装。${NC}"
            exit 1
        fi
        read -p "Enter choice [1-7]: " choice

        case $choice in
            1) install_claude_code "minimal" ;;
            2) install_claude_code "full" ;;
            3) install_cursor "minimal" ;;
            4) install_vscode "minimal" ;;
            5) install_continue ;;
            6) PLATFORM="all"; MODE="minimal" ;;
            7) PLATFORM="all"; MODE="full" ;;
            *) echo -e "${RED}Invalid choice.${NC}"; exit 1 ;;
        esac
    fi

    # Handle platform installation
    case "$PLATFORM" in
        "all")
            for platform in "${PLATFORMS[@]}"; do
                case $platform in
                    "claude-code") install_claude_code "$MODE" ;;
                    "cursor") install_cursor "$MODE" ;;
                    "vscode") install_vscode "$MODE" ;;
                    "continue") install_continue "$MODE" ;;
                esac
            done

            if [ ${#PLATFORMS[@]} -eq 0 ]; then
                echo -e "${YELLOW}No platforms detected. Installing for Claude Code as default.${NC}"
                install_claude_code "$MODE"
            fi
            ;;
        "claude")
            install_claude_code "$MODE"
            ;;
        "cursor")
            install_cursor "$MODE"
            ;;
        "vscode")
            install_vscode "$MODE"
            ;;
        "continue")
            install_continue
            ;;
    esac

    # Summary
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}  ✅ Installation Complete!${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
    echo ""
    echo "Deployed files (excluded development artifacts):"
    echo "  ✓ SKILL.md - Skill definition"
    echo "  ✓ CLAUDE.md - AI assistant guide"
    echo "  ✓ resources/ - API & algorithm documentation"
    [ "$MODE" = "full" ] && echo "  ✓ examples/ - Code examples (full mode)"
    echo ""
    echo "Commands available:"
    echo "  /quantum-help  - Show quantum programming help"
    echo "  /quantum-new   - Create new quantum circuit"
}

main "$@"
