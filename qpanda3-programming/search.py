#!/usr/bin/env python3
"""search.py — 双语技能库内嵌检索（CLI + 文件通道 / channel-1）

用法:
  python3 search.py "<query>" [top_k] [--channel-dir DIR] [--human]

数据平面（默认）:
  检索结果写入 UTF-8 JSON 文件（ASCII 句柄），stdout 仅输出一行 ASCII 控制 JSON：
    {"protocol":"channel/1","tool":"search","ok":true,
     "result_file":"<abs path>","count":N,"size":B,"sha256":"..."}
  agent 应先读取该控制行，再按 UTF-8 读取 result_file 并 json.loads。
  失败时 stderr 输出一行 ASCII 错误控制 JSON，并以非零退出码结束。
  参数错误（含非法 top_k）同样只输出一行 ASCII 控制 JSON（exit 2）；
  Python API search() 对 top_k 做同等校验并抛 ValueError。

--human:
  保留本地终端编码（errors="replace"）直接打印人类可读文本，不写通道文件。

退出码: 0 成功 / 2 用法 / 4 通道 I/O / 5 索引或解析错误。
"""

import argparse
import json
import numbers
import os
import re
import sys

import skill_channel

if sys.version_info < (3, 9):
    sys.stderr.write("Error: Python 3.9+ required\n")
    sys.exit(1)

INDEX_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resource_index.json")


def load_index():
    if not os.path.exists(INDEX_FILE):
        raise FileNotFoundError("resource_index.json not found (run build_index.py first)")
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["index"] if isinstance(data, dict) else data


def tokenize(text):
    tokens = []
    text_lower = text.lower()
    chinese = re.sub(r"[^\u4e00-\u9fff]", "", text)
    if len(chinese) >= 2:
        tokens.extend(chinese[i:i + 2] for i in range(len(chinese) - 1))
    if len(chinese) >= 3:
        tokens.extend(chinese[i:i + 3] for i in range(len(chinese) - 2))
    for ch in chinese:
        tokens.append(ch)
    tokens.extend(re.findall(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)*", text_lower))
    tokens.extend(re.findall(r"\d+", text_lower))
    return list(set(tokens))


def score_entry(entry, query_tokens):
    score = 0.0
    kw_lower = [k.lower() for k in entry.get("keywords", [])]
    kw_weight = {w.lower(): float(wt) for w, wt in entry.get("kw_weights", [])}
    tags_lower = [t.lower() for t in entry.get("tags", [])]
    section_lower = entry.get("section", "").lower()
    summary_lower = entry.get("summary", "").lower()
    filepath_lower = entry.get("file", "").lower()
    full_text = f"{section_lower} {summary_lower} {' '.join(kw_lower)}"

    for qt in query_tokens:
        qt_lower = qt.lower()
        if qt_lower in tags_lower:
            score += 5.0
        if qt_lower in kw_lower:
            score += 3.0
            if kw_weight:
                score += kw_weight.get(qt_lower, 0.0)
        if qt_lower in section_lower:
            score += 2.0
        if qt_lower in summary_lower:
            score += 1.5
        if qt_lower in filepath_lower:
            score += 2.0
        if len(qt_lower) >= 3:
            for kw, wl in kw_weight.items():
                if qt_lower in kw:
                    score += 0.5 + 0.3 * wl
                    break

    hits = sum(1 for qt in query_tokens if qt.lower() in full_text)
    if hits >= 2:
        score += 3.0 * (hits - 1)
    return score


def _validate_top_k(top_k):
    """top_k 必须为正整数；非法时抛 ValueError（CLI 侧统一转 E_USAGE）。"""
    if isinstance(top_k, bool) or not isinstance(top_k, numbers.Integral) or top_k <= 0:
        raise ValueError("top_k must be a positive integer")
    return int(top_k)


def search(query, top_k=10):
    """检索并返回 [(score, entry)]；top_k 必须为正整数（否则 ValueError）。"""
    top_k = _validate_top_k(top_k)
    index = load_index()
    query_tokens = tokenize(query)
    if not query_tokens:
        return []
    scored = [(score_entry(e, query_tokens), e) for e in index]
    scored.sort(key=lambda x: -x[0])
    results, seen_files = [], set()
    for s, e in scored:
        if s <= 0:
            continue
        if e["file"] in seen_files:
            continue
        seen_files.add(e["file"])
        results.append((s, e))
        if len(results) >= top_k:
            break
    return results


def format_results(results):
    if not results:
        return "No results found. Try different keywords. / 未找到相关结果。请尝试其他关键词。"
    lines = [f"Found {len(results)} result(s) / 找到 {len(results)} 条:\n"]
    for i, (score, entry) in enumerate(results, 1):
        fname = entry["file"]
        section = entry["section"]
        start = entry["line_start"]
        end = entry["line_end"]
        summary = entry["summary"]
        score_str = f"{score:.1f}" if score >= 10 else f" {score:.1f}"
        lines.append(f"{i}. [{score_str}] {fname}:{start}-{end}")
        lines.append(f"   {section} — {summary}")
        lines.append("")
    return "\n".join(lines)


def build_payload(query, top_k, results):
    items = []
    for score, entry in results:
        items.append({
            "score": round(float(score), 3),
            "file": entry["file"],
            "section": entry["section"],
            "line_start": entry["line_start"],
            "line_end": entry["line_end"],
            "summary": entry["summary"],
        })
    return {
        "protocol": skill_channel.PROTOCOL,
        "tool": "search",
        "query": query,
        "top_k": top_k,
        "count": len(items),
        "results": items,
    }


def _emit_error(code, message, detail=None, root=None):
    try:
        control = skill_channel.emit_error(code, message, detail=detail, tool="search", root=root)
    except Exception:
        control = {"protocol": skill_channel.PROTOCOL, "tool": "search", "ok": False,
                   "error_code": skill_channel.sanitize_ascii(code),
                   "message": skill_channel.sanitize_ascii(message)}
    return control


class _UsageErrorParser(argparse.ArgumentParser):
    """把 argparse 的用法错误统一转为 channel/1 单行 ASCII 控制 JSON。"""

    def error(self, message):
        # 用法错误不落通道文件，只输出 channel/1 单行控制行
        control = skill_channel.build_control(
            False, "search",
            error_code="E_USAGE",
            message=skill_channel.sanitize_ascii("usage error: " + str(message)),
        )
        try:
            skill_channel.emit_control(control, sys.stderr)
        except BrokenPipeError:
            pass
        raise SystemExit(2)


def main(argv=None):
    parser = _UsageErrorParser(
        prog="search.py",
        description="Bilingual skill-library search (CLI, results via UTF-8 file channel)",
    )
    parser.add_argument("query", help="query string")
    parser.add_argument("top_k", nargs="?", type=int, default=10, help="max results (default: 10)")
    parser.add_argument("--channel-dir", default=None,
                        help="channel root (default: $QP3_CHANNEL_DIR or ./_qpanda3_channel)")
    parser.add_argument("--human", action="store_true",
                        help="print human-readable text to this terminal (local encoding, lossy fallback)")
    args = parser.parse_args(argv)

    if args.top_k <= 0:
        _emit_error("E_USAGE", "top_k must be a positive integer", root=args.channel_dir)
        return 2

    try:
        results = search(args.query, args.top_k)
    except (FileNotFoundError, ValueError, OSError) as exc:
        _emit_error("E_INDEX", "failed to read or parse resource_index.json", detail=exc,
                    root=args.channel_dir)
        return 5

    if args.human:
        try:
            sys.stdout.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
        print(format_results(results))
        return 0

    control = skill_channel.emit_result(
        build_payload(args.query, args.top_k, results),
        tool="search", root=args.channel_dir, count=len(results),
    )
    return 0 if control.get("ok") else 4


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(4)
