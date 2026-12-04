#!/usr/bin/env python3
"""skill_channel.py — 技能库工具输出文件通道（channel/1，stdlib only）

设计（见 SKILL.md「工具输出通道协议」）：
  - 数据平面：UTF-8 文件（result.json / error.json），文件名与目录名一律 ASCII；
  - 控制平面：stdout/stderr 只输出单行 ASCII JSON（ensure_ascii=True）；
  - 读/写保护：唯一 run-id、原子写（临时文件 → fsync → os.replace）、
    目录 0700 / 文件 0600（POSIX）、TTL 清理、sha256/size 校验；
    严禁把 API key/headers 等敏感信息写入通道文件。

典型用法：
    import skill_channel
    control = skill_channel.emit_result({"results": [...]}, tool="search", count=n)
    if not control.get("ok"):
        sys.exit(4)
    control = skill_channel.emit_error("E_REMOTE", "call failed", detail=exc, tool="mcp")
"""

import hashlib
import json
import os
import random
import re
import shutil
import sys
import time
import traceback

PROTOCOL = "channel/1"
ENV_CHANNEL_DIR = "QP3_CHANNEL_DIR"
DEFAULT_TTL_SECONDS = 3600
RUN_ID_RE = re.compile(r"^\d{8}T\d{6}Z-\d+-[0-9a-f]{8}$")
TOOL_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")


def channel_root(explicit=None):
    """返回通道根目录（绝对路径）。优先级：参数 > QP3_CHANNEL_DIR > <cwd>/_qpanda3_channel。"""
    root = explicit or os.environ.get(ENV_CHANNEL_DIR)
    if not root:
        root = os.path.join(os.getcwd(), "_qpanda3_channel")
    return os.path.abspath(root)


def sanitize_ascii(text):
    """把任意文本压成纯 ASCII（用于控制行 message 字段）。"""
    return str(text).encode("ascii", "backslashreplace").decode("ascii")


def _tool_slug(tool):
    tool = str(tool or "tool").lower()
    return tool if TOOL_RE.match(tool) else "tool"


def _run_id():
    return "%s-%d-%08x" % (
        time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
        os.getpid(),
        random.getrandbits(32),
    )


def _makedirs(path):
    os.makedirs(path, mode=0o700, exist_ok=True)
    try:
        os.chmod(path, 0o700)
    except OSError:
        pass


def new_run_dir(tool="tool", root=None):
    """创建唯一 run 目录，返回绝对路径。"""
    base = os.path.join(channel_root(root), _tool_slug(tool))
    _makedirs(base)
    run_dir = os.path.join(base, _run_id())
    os.makedirs(run_dir, mode=0o700, exist_ok=False)
    try:
        os.chmod(run_dir, 0o700)
    except OSError:
        pass
    return run_dir


def _atomic_write_json(path, payload):
    """UTF-8 + LF 原子写；返回 (size, sha256)。"""
    data = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    os.replace(tmp, path)
    raw = open(path, "rb").read()
    return len(raw), hashlib.sha256(raw).hexdigest()


def build_control(ok, tool="tool", **fields):
    control = {"protocol": PROTOCOL, "tool": _tool_slug(tool), "ok": bool(ok)}
    control.update(fields)
    return control


def emit_control(control, stream=None):
    """输出单行 ASCII JSON 控制字符串。"""
    stream = stream or sys.stdout
    stream.write(json.dumps(control, ensure_ascii=True) + "\n")
    stream.flush()


def cleanup(root=None, ttl_seconds=DEFAULT_TTL_SECONDS):
    """尽力清理过期 run 目录（只动符合 run-id 命名的目录）。"""
    base_root = channel_root(root)
    if not os.path.isdir(base_root):
        return
    deadline = time.time() - int(ttl_seconds)
    try:
        tool_dirs = [e.path for e in os.scandir(base_root) if e.is_dir()]
    except OSError:
        return
    for tool_dir in tool_dirs:
        try:
            runs = [e.path for e in os.scandir(tool_dir) if e.is_dir()]
        except OSError:
            continue
        for run_dir in runs:
            if not RUN_ID_RE.match(os.path.basename(run_dir)):
                continue
            try:
                if os.path.getmtime(run_dir) < deadline:
                    shutil.rmtree(run_dir, ignore_errors=True)
            except OSError:
                continue


def write_result(payload, tool="tool", root=None, count=None, extra=None):
    """写入 UTF-8 结果文件并返回控制字典（不打印）。"""
    cleanup(root)
    run_dir = new_run_dir(tool, root)
    result_path = os.path.join(run_dir, "result.json")
    size, sha256 = _atomic_write_json(result_path, payload)
    fields = {"result_file": result_path, "size": size, "sha256": sha256}
    if count is not None:
        fields["count"] = int(count)
    if extra:
        fields.update(extra)
    return build_control(True, tool, **fields)


def emit_result(payload, tool="tool", root=None, count=None, extra=None):
    """写结果文件 + 输出 ASCII 控制行；失败时写错误文件并输出错误控制行。"""
    try:
        control = write_result(payload, tool=tool, root=root, count=count, extra=extra)
    except Exception as exc:  # 通道不可用：降级为仅控制行错误
        return emit_error("E_CHANNEL", "result file write failed", detail=exc, tool=tool, root=root)
    emit_control(control)
    return control


def _exception_text(detail):
    if detail is None:
        return None
    if isinstance(detail, BaseException):
        return "".join(traceback.format_exception(type(detail), detail, detail.__traceback__))
    return str(detail)


def emit_error(code, message, detail=None, tool="tool", root=None):
    """写错误文件（若可能）+ 向 stderr 输出 ASCII 错误控制行。"""
    text = _exception_text(detail)
    control = build_control(
        False, tool,
        error_code=sanitize_ascii(code),
        message=sanitize_ascii(message),
    )
    try:
        run_dir = new_run_dir(tool, root)
        error_path = os.path.join(run_dir, "error.json")
        _atomic_write_json(error_path, {
            "protocol": PROTOCOL,
            "tool": _tool_slug(tool),
            "error_code": str(code),
            "message": str(message),
            "detail": text,
        })
        control["error_file"] = error_path
    except Exception:
        pass
    try:
        emit_control(control, sys.stderr)
    except BrokenPipeError:
        pass
    return control
